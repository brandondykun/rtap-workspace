# Activity History Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A "Recent changes" section in the Activity panel: the mission's history from the synced server event log, the
upload queue and (for missions that never synced) a device log, merged, grouped and infinitely scrolled.

**Architecture:** The server stores the actor's callsign on each event, prunes events after 30 days, applies a
"last subscription end" cutoff on its events endpoint, and adds `mission_events` to the PowerSync publication and
stream. The app adds a synced read-only `mission_events` table, a local-only `activity_log` written by commands while
a file doesn't sync, pure functions that turn the three sources into rows, a live repository with a growing limit, and
the Activity panel as a FlashList with the existing sections as its header.

**Tech Stack:** Django 6 / DRF / drf-spectacular, PowerSync service 1.29 (Sync Streams edition 3); Expo / React
Native, `@powersync/common` 2.4.0 (local-only and synced tables), FlashList through the panel's `ownScroll`, Jest with
the PowerSync Node SDK test database.

**Spec:** `docs/superpowers/specs/2026-11-24-activity-history-design.md`

## Global Constraints

- Branches: `api/` on `feat/subscriptions-sync`, `map/` on `feat/sync`. One commit per repo per change, backend first.
- Commits: no `Co-Authored-By` or any trailer. Never push. Don't run prettier (`ruff format` in `api/` is fine).
- API types in `map/` are generated (`npm run gen:api`), never hand-written.
- Local-only table keys in `map/src/lib/db/schema.ts` never change (renaming or removing one deletes its rows); only add.
- `api/` config changes touch every place: `config/settings.py`, `.env.example`, `docker-compose.yml`, `.do/app.yaml`.
- Never `docker compose down -v` or delete local database volumes.
- 30 days everywhere: `event_retention_days` default 30; the app's window `HISTORY_DAYS = 30`.
- Page size 50 (`HISTORY_PAGE = 50`); grouping window 10 minutes (`GROUP_WINDOW_MS = 600_000`).
- Exact copy:
  - Empty: `No changes yet.`
  - End of list (mission created more than 30 days ago only): `Changes older than 30 days aren't kept.`
  - Not syncing, on a synced file: `Your team's changes stop at <date>, when syncing stopped. Turn your subscription back on to catch up.`
    (`<date>` as `7 Dec, 14:05`; without a known time: `Your team's changes stop when syncing stopped. Turn your subscription back on to catch up.`)
- Row copy: actor `You` / the callsign / `Someone`; verbs `added`, `deleted`, `moved`, `renamed … to <name>`,
  `edited notes on`, `changed`; group suffix ` (4×)`; times `just now`, `2 min ago`, `3 h ago`, `7 Dec, 14:05`.
- Checks before a task is done: `api/`: `uv run ruff check .`, `uv run ruff format --check .`,
  `DJANGO_DEBUG=true uv run python manage.py makemigrations --check --dry-run`, `uv run pytest`. `map/`:
  `npx tsc --noEmit -p .`, `npx eslint <changed files>`, `npx jest`.

## Review Focus

1. A mission that switches from never-synced to synced: its device log stays, stops growing, and the first copy's
   server "added" rows don't duplicate it (Task 6 test `hides the first copy's added events`).
2. History of an item that has since been deleted: the row shows with its name at the time and isn't tappable; nothing
   throws on the missing item (Task 8 test `a deleted item's row is not tappable`).
3. A large mission (5,000 events): only `limit` rows per source are read, never the whole log (Task 7 test
   `reads at most limit rows per source`).
4. A wrong phone clock: an edit time in the future shows `just now`, never a negative age (Task 6 test
   `future times read just now`).
5. Queue rows from other missions, and a queued mission DELETE, never appear in this mission's history (Task 7 test
   `queue rows are scoped to the mission`).

---

## API

### Task 1: Events carry the actor's callsign; the endpoint cuts off at the last subscription end

**Files:**
- Modify: `api/missions/models.py` (`MissionEvent`), `api/missions/events.py` (`record`), `api/missions/serializers.py`
  (`EventSerializer`), `api/missions/views/events.py`
- Create: `api/missions/migrations/0006_missionevent_actor_callsign.py` (makemigrations names it)
- Test: `api/missions/tests/test_events.py`

**Interfaces:**
- Produces: `MissionEvent.actor_callsign: CharField(max_length=16, blank=True, default="")`; `EventSerializer` field
  `actor_callsign`; `subscriptions.access.history_cutoff(user) -> datetime | None` (None = no cutoff, i.e. subscribed
  now; a datetime = events received before it only).

- [ ] **Step 1: Write the failing tests** in `test_events.py`:
  - `test_event_stores_the_actor_callsign_at_the_time`: upload a PUT as a user with callsign `VIPER 1`, change their
    callsign to `VIPER 2`, then `MissionEvent.objects.get().actor_callsign == "VIPER 1"` and the endpoint returns
    `"actor_callsign": "VIPER 1"`.
  - `test_event_by_public_id_string_looks_up_the_callsign`: `events.record(mission, user.public_id, ...)` stores the
    user's callsign; an unknown public ID stores `""`.
  - `test_lapsed_member_sees_events_received_before_their_last_subscription_ended`: subscription A ends, an event, a
    second subscription B (starts and ends later), an event during B, then an event after B ended; GET as the lapsed
    member returns the first two (including the one received between A and B), not the third.
  - `test_never_subscribed_member_sees_no_events`: 200 with an empty list (not 403).
  - `test_subscribed_member_sees_every_event`: unchanged behaviour.
- [ ] **Step 2: Run** `uv run pytest missions/tests/test_events.py -q`; expect the new tests to FAIL.
- [ ] **Step 3: Implement.** Add the field (migration, `db_default=""` so the old code keeps working during the
  pre-deploy migration). `record` stores `actor.preferred_callsign` for a `User`, or looks the public ID up (`""` if
  none). `history_cutoff(user)`: `None` when `active_subscription(user)` exists; else the latest `expires_at` of the
  user's subscriptions that have ended; else `timezone.now()`-independent "nothing" (return the epoch, so the filter
  `received_at__lt=cutoff` returns no rows). The view filters `received_at__lt=cutoff` when a cutoff applies. Update
  the endpoint description to say so.
- [ ] **Step 4: Run** the full checks; expect PASS.
- [ ] **Step 5: Commit** `feat(missions): events keep the actor's callsign; lapsed members see events up to their last subscription`.

### Task 2: Events are kept 30 days

**Files:**
- Modify: `api/core/models.py` (`SiteSettings`), `api/missions/events.py`, `api/.do/app.yaml`, `api/README.md`,
  `api/AGENTS.md`
- Create: `api/core/migrations/0005_sitesettings_event_retention_days.py`,
  `api/missions/management/commands/prune_events.py`
- Test: `api/missions/tests/test_events.py`, `api/core/tests/` (the existing site settings tests' file)

**Interfaces:**
- Produces: `SiteSettings.event_retention_days` (default `DEFAULT_EVENT_RETENTION_DAYS = 30`, minimum
  `MIN_EVENT_RETENTION_DAYS = 7`, `db_default` like `deleted_ids_retention_days`); `events.prune(retention_days: int) -> int`;
  `python manage.py prune_events`.

- [ ] **Step 1: Write the failing tests:** `test_prune_deletes_events_received_before_the_cutoff` (events received 31
  and 29 days ago, `prune(30)` deletes only the first and returns 1); `test_prune_events_command_uses_the_site_setting`
  (setting 10, an 11-day-old event goes, output `Pruned 1 events.`); `test_event_retention_has_a_minimum` (`clean()`
  rejects 6 with `At least 7.`).
- [ ] **Step 2: Run** them; expect FAIL.
- [ ] **Step 3: Implement** the setting (follow `deleted_ids_retention_days` exactly, including `db_default` and
  `clean`), `prune` (by `received_at`), the command, and add `python manage.py prune_events` to the scheduled job's
  `run_command` in `.do/app.yaml` the same way as `prune_deleted_rows` (each exit code checked). README "Purging"
  section and AGENTS.md "Scheduled work" mention it.
- [ ] **Step 4: Run** the full checks; expect PASS.
- [ ] **Step 5: Commit** `feat(missions): mission events are pruned after event_retention_days (30)`.

### Task 3: Events sync through PowerSync

**Files:**
- Create: `api/missions/migrations/0007_powersync_publication_events.py`
- Modify: `api/powersync/sync-config.yaml`, `api/powersync/README.md`
- Test: `api/missions/tests/test_end_to_end.py` or a new `api/missions/tests/test_powersync_publication.py`

**Interfaces:**
- Produces: the stream table `synced_mission_events` with columns `id` (text), `mission_id`, `actor_public_id`,
  `actor_callsign`, `occurred_at`, `subject`, `subject_id`, `action`, `changed_fields` (from `fields`, JSON text),
  `new_values` (from `values`, JSON text), `subject_name`, `item_kind`, `sidc`.

- [ ] **Step 1: Write the failing test** (Postgres only, skipped on SQLite like `0005`'s callers):
  `test_publication_includes_mission_events` asserts `pg_publication_tables` has `mission_events` for `powersync`.
- [ ] **Step 2: Run** it against the compose database (`docker compose exec web python -m pytest ...` or the repo's
  usual way for Postgres-only tests); expect FAIL.
- [ ] **Step 3: Implement.** Migration: `ALTER PUBLICATION powersync ADD TABLE mission_events` when the publication
  exists and the table isn't in it (reverse: drop it). Add a query to the `my_missions` stream:
  `SELECT <id as text> AS id, mission_id, actor_public_id, actor_callsign, occurred_at, subject, subject_id, action, fields AS changed_fields, values AS new_values, subject_name, item_kind, sidc FROM mission_events AS synced_mission_events WHERE mission_id IN mine`.
  The event id is a bigint: find the cast Sync Streams accept (`CAST(id AS TEXT)` first) by restarting the service
  (`docker compose restart powersync`) and reading its log; record which form worked in `powersync/README.md`.
- [ ] **Step 4: Verify live:** with the stack up and a subscribed user, curl the stream as in `powersync/README.md`
  and see `object_type: synced_mission_events` data lines with a text `id`. Run the full checks.
- [ ] **Step 5: Commit** `feat(powersync): mission events sync to members`.

## App

### Task 4: Tables, generated types and the device log

**Files:**
- Modify: `map/src/lib/db/schema.ts`, `map/src/lib/api/schema.d.ts` (generated), `map/src/lib/db/schema-switch.test.ts`
- Create: `map/src/features/history/device-log.ts`, `map/src/features/history/device-log.test.ts`

**Interfaces:**
- Produces:
  - `Tables.missionEvents = 'mission_events'` (synced table keyed `synced_mission_events`, view name `mission_events` in
    both schemas, no `trackPrevious`, index on `mission_id`; the app never writes it) with the Task 3 columns.
  - `Tables.activityLog = 'activity_log'` (local-only) columns: `mission_id`, `subject` (`mission` | `map_item` |
    `overlay` | `map_item_overlay`), `subject_id`, `action` (`created` | `updated` | `deleted`), `changed_fields` (JSON
    text array), `new_values` (JSON text object), `subject_name`, `item_kind`, `sidc`, `occurred_at`; index on
    `mission_id`.
  - `type DeviceChange = { missionId: string; subject: 'mission' | 'map_item' | 'overlay' | 'map_item_overlay'; subjectId: string; action: 'created' | 'updated' | 'deleted'; fields?: string[]; values?: Record<string, SqlValue>; subjectName?: string | null; itemKind?: string | null; sidc?: string | null; at: number }`
  - `recordChange(tx: AppDbTx, ctx: CommandContext, change: DeviceChange): Promise<void>`: inserts one row; does
    nothing when `ctx.synced`. `subjectName` for a link is `"<item name> → <overlay name>"`, as the server writes it.
  - `pruneDeviceLog(db: AppDb, now: number): Promise<void>`: deletes entries older than `HISTORY_DAYS`, then keeps at
    most `DEVICE_LOG_CAP = 5000` newest per mission.
  - `HISTORY_DAYS = 30` exported from `device-log.ts`.

- [ ] **Step 1: Regenerate** API types (`npm run gen:api`) and check `actor_callsign` appears on `Event`.
- [ ] **Step 2: Write the failing tests:** `recordChange writes one entry on a file that doesn't sync`;
  `recordChange does nothing on a synced file` (a `makeTestContext({ synced: true })`); `pruneDeviceLog drops entries
  older than 30 days and keeps the newest 5000 per mission`; in `schema-switch.test.ts`, `existing local-only keys are
  unchanged` (the set of local-only keys before this task is a subset of the new schema's, with the same view names)
  and `mission_events reads the same in both schemas`.
- [ ] **Step 3: Run** them; expect FAIL.
- [ ] **Step 4: Implement** the tables in `makeSchema` (add, never rename) and `device-log.ts`.
- [ ] **Step 5: Run** the full map checks; expect PASS.
- [ ] **Step 6: Commit** `feat(history): mission_events and activity_log tables, and the device log`.

### Task 5: Commands record into the device log

**Files:**
- Modify: `map/src/features/missions/commands.ts`, `map/src/features/map-items/commands.ts`,
  `map/src/features/overlays/commands.ts`
- Test: their existing test files (add a `describe('device log')` block in each)

**Interfaces:**
- Consumes: `recordChange` (Task 4).
- Covers every command that changes a shared row: `createMission` (mission created), `renameMission` (updated
  `['name']`), `deleteMission` (deleted); item place/update/delete for points, lines and polygons (created; updated
  with exactly the columns written, e.g. `['geometry']` for a move, `['name']`, `['notes']`, `['sidc', 'style']`;
  deleted, with the name and kind before deleting); `createOverlay`, `renameOverlay`, `deleteOverlay`;
  `setItemInOverlay`, `addItemToOverlays`, `moveItemToBase` and overlay deletion's links (`map_item_overlay` created /
  deleted, one per link). View-state commands (hidden, show ring, camera, snapshot, opened) record nothing.
- `at` is the same `now` the change writes as its `updated_at` (or `created_at` for links). A command that writes
  outside a transaction today moves into one so the change and its entry are one write.

- [ ] **Step 1: Write the failing tests**, one per command family, on a test DB: e.g. `placing a point records added
  with its name, kind and sidc`; `moving an item records updated ['geometry'] at the item's new updated_at`;
  `renaming an overlay records updated ['name'] with the new name in new_values`; `adding an item to an overlay records
  a link created named "Alpha → Fires"`; `deleting a mission records the mission deleted`; `hiding an item records
  nothing`; `a synced context records nothing`.
- [ ] **Step 2: Run** them; expect FAIL.
- [ ] **Step 3: Implement** the calls in each command.
- [ ] **Step 4: Run** the full map checks; expect PASS.
- [ ] **Step 5: Commit** `feat(history): commands record changes in the device log while a file doesn't sync`.

### Task 6: History rows (pure)

**Files:**
- Create: `map/src/features/history/rows.ts`, `map/src/features/history/rows.test.ts`

**Interfaces:**
- Produces:
  - `type HistoryEntry = { key: string; source: 'server' | 'queue' | 'device'; self: boolean; callsign: string; missionId: string; subject: 'mission' | 'map_item' | 'overlay' | 'map_item_overlay'; subjectId: string; action: 'created' | 'updated' | 'deleted'; fields: string[]; values: Record<string, unknown>; subjectName: string; itemKind: string | null; sidc: string | null; at: number }`
  - `type HistoryRow = { key: string; actor: string; text: string; count: number; at: number; waiting: boolean; subject: HistoryEntry['subject']; subjectId: string; category: ItemCategory | 'overlay' | 'mission' }`
  - `mergeEntries(server: HistoryEntry[], queue: HistoryEntry[], device: HistoryEntry[]): HistoryEntry[]`: newest
    first; drops a server `created` by `self` whose `subjectId` has a device `created` entry (the first copy); a
    device entry with the same `subjectId`, `action` and `at` as a server entry shows once (the server's).
  - `describe(e: HistoryEntry): { actor: string; text: string }`.
  - `groupRows(entries: HistoryEntry[]): HistoryRow[]`: consecutive entries with the same actor, subject id and verb,
    each within `GROUP_WINDOW_MS` of the next, become one row with `count`; waiting (queue) entries only group with
    waiting entries.
  - `timeAgo(at: number, now: number): string`.

- [ ] **Step 1: Write the failing tests** with exact strings:
  - actor: `You` (self), `VIPER 1` (callsign), `Someone` (neither).
  - `added Alpha Platoon`; `added a unit` (no name, unit sidc); `deleted Bridge`; `moved Alpha Platoon` (fields
    `['geometry']`); `renamed a unit to Bravo 2` (fields `['name']`, values `{name: 'Bravo 2'}`, unit); `edited notes on
    Bridge`; `changed Alpha Platoon` (fields `['sidc']`); fields `['name', 'geometry']` reads `moved …` (order: position,
    name, notes, anything else).
  - overlays: `added the overlay Fires`; `renamed the overlay to Fires 2`; `deleted the overlay Fires`.
  - links: `added Alpha Platoon to Fires`; `removed Alpha Platoon from Fires`; an unnamed item `added a point to Fires`.
  - mission: `created the mission`; `renamed the mission to Op Iron`; `deleted the mission`.
  - grouping: four moves 3 min apart → one row, `count` 4, text `moved Alpha Platoon (4×)`; two moves 11 min apart → two
    rows; a waiting move next to an uploaded move → two rows.
  - `hides the first copy's added events`; `a device entry matching a server entry shows once`.
  - times: `just now` (30 s), `2 min ago`, `3 h ago`, `7 Dec, 14:05` (local time, more than 24 h), and `future times read
    just now`.
- [ ] **Step 2: Run** them; expect FAIL.
- [ ] **Step 3: Implement** `rows.ts` (reuse `itemCategory` and `ITEM_COPY` for kinds and nouns; split link names on
  ` → `).
- [ ] **Step 4: Run** the full map checks; expect PASS.
- [ ] **Step 5: Commit** `feat(history): history entries become rows: who, what, when, grouped`.

### Task 7: History repository (live, growing limit)

**Files:**
- Create: `map/src/features/history/repository.ts`, `map/src/features/history/repository.test.ts`

**Interfaces:**
- Consumes: Task 4 tables, Task 6 `mergeEntries` / `groupRows`.
- Produces:
  - `observeHistory(db: AppDb, missionId: string, opts: { limit: number; selfPublicId: string | null; now: number }): Observable<{ rows: HistoryRow[]; more: boolean; missionOlderThanWindow: boolean }>`:
    watches `mission_events`, `ps_crud` and `activity_log` (and `missions` for its `created_at`); reads at most `limit`
    newest rows from each source within `HISTORY_DAYS`, merges, groups, and reports `more` when any source had more.
    Queue rows: `PUT` → created, `PATCH` → updated (fields = keys of `data` minus `updated_at`, `created_at`,
    `created_by`, `updated_by`, `mission_id`), `DELETE` → deleted; mission placed as `observeWaiting` does in
    `features/sync/repository.ts` (reuse its join); a queued mission DELETE is skipped; `self` true.
  - `lastSyncedAt(db: AppDb): Promise<number | null>`: from PowerSync's persisted last sync time
    (`SELECT powersync_last_synced_at()`, verify it works in the Node test SDK; return null when unavailable).

- [ ] **Step 1: Write the failing tests** on a synced test DB: `merges server, queue and device entries newest first`;
  `queue rows are scoped to the mission` (queue rows of another mission and a queued mission DELETE are absent);
  `reads at most limit rows per source` (5,000 events inserted; spy or count shows `LIMIT` applied and `more` true);
  `entries older than 30 days are left out`; `missionOlderThanWindow is true only for a mission created more than 30
  days ago`; `re-emits when a synced event arrives`.
- [ ] **Step 2: Run** them; expect FAIL.
- [ ] **Step 3: Implement.** Writing to `synced_mission_events` in tests goes through PowerSync's internal tables the way
  `features/sync/repository.test.ts` or `first-copy.test.ts` already fake server rows (find and reuse that helper).
- [ ] **Step 4: Run** the full map checks; expect PASS.
- [ ] **Step 5: Commit** `feat(history): observeHistory merges the event log, the upload queue and the device log`.

### Task 8: Recent changes in the Activity panel

**Files:**
- Modify: `map/src/features/sync/menus/ActivityMenu.tsx`, `map/src/features/sync/menus/ActivityMenu.test.tsx`,
  `map/README.md` (Sync section: one line on Recent changes), `map/AGENTS.md` (sync layering: the history module)

**Interfaces:**
- Consumes: `observeHistory`, `lastSyncedAt` (Task 7); `usePanelListProps` and the menu's `ownScroll` (as
  `LayersMenu` uses them); `openItemMenu`; `shouldSync` with the account and open phone account for "not syncing".

- [ ] **Step 1: Write the failing tests:** `shows Recent changes below Waiting to upload` (section label
  `Recent changes`); `rows read "You moved Alpha Platoon (4×)" with "2 min ago"`; `a waiting row is marked Waiting to
  upload`; `tapping a row opens the item`; `a deleted item's row is not tappable`; `loads 50 more near the end of the
  list` (onEndReached grows the limit to 100); `No changes yet.` when empty; `Changes older than 30 days aren't kept.`
  only for a mission created more than 30 days ago; the not-syncing line with the date on a synced file whose account
  isn't syncing; the existing Needs fixing / Waiting tests still pass.
- [ ] **Step 2: Run** them; expect FAIL.
- [ ] **Step 3: Implement.** Define the menu with `ownScroll`; a FlashList with the panel's list props, the header
  holding the current sections and the not-syncing line, items as history rows in the `ActivityListRow` style (kind
  icon, `actor text` on one line, time under it, a `SyncMarkLabel`-style amber `Waiting to upload` when waiting),
  `onEndReached` adding `HISTORY_PAGE` to the limit while `more`, a small `ActivityIndicator` footer while loading
  more, then the end line when applicable. The old "Everything is synced." / "stays on this device" empty texts stay
  for the top sections. `pruneDeviceLog` runs when the panel opens.
- [ ] **Step 4: Run** the full map checks; expect PASS.
- [ ] **Step 5: Commit** `feat(history): Recent changes in the Activity panel, with infinite scroll`.
