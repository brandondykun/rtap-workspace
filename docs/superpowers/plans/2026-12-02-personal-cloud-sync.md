# Personal Cloud Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A subscriber can sync a personal mission to the server to use it on all their devices; any mission a user keeps on the server freezes when they stop paying and, 30 days later, comes off the server with every device keeping its own copy.

**Architecture:** A synced personal mission is an ordinary server `Mission` with only its owner, marked `sync_only` (every mission the upload creates starts `sync_only`; `/start/` clears it). "Covered" (subscription, or the mission's Op Pass) gates the owner's edits; a daily sweep stamps `uncovered_since` and, after the grace, takes the mission off the server through the departure path, whose departing rows now stay 30 days so each device copies.

**Tech Stack:** Django 6 / DRF / drf-spectacular / PowerSync sync streams (`api/`); Expo / React Native / PowerSync SQLite / Jest (`map/`).

**Spec:** `docs/superpowers/specs/2026-12-02-personal-cloud-sync-design.md`

## Global Constraints

- One commit per repo per task, backend first; never push; no Co-Authored-By or any trailer (memory `no-commit-attribution`).
- Branches: `api` on `store-refresh`, `map` on `purchases` (check before committing; memory `check-subrepo-branch`).
- api checks: `uv run ruff check .`, `uv run ruff format --check .`, `DJANGO_DEBUG=1 uv run python manage.py makemigrations --check --dry-run`, `uv run pytest`.
- map checks: `npx tsc --noEmit`, `npx expo lint`, `npx jest`. Commit only if lint output is empty and jest output has no "failed". Never run Prettier.
- Contract: api serializers → OpenAPI → `npm run` type generation in `map/` (whatever script regenerates `src/lib/api/schema.ts`); never hand-write API types.
- Migrations additive first. New env var: none. New SiteSettings field: `uncovered_grace_days` = 30.
- Copy: "device", never "phone"; every message says what happened and the next step; "members", never "players".
- Sheets: `FormSheet` routes. No flash of wrong state: tags and rows render only once their data is read.
- Op Pass does not cover a sync-only mission; grace and copy window are both 30 days; Keep on this device only has no grace.

## Review Focus

- A host on an Op Pass with no subscription taps Start sharing: the upload must not be frozen before `/start/` binds the pass (Task 2 test `test_unused_pass_covers_never_started`).
- A device offline when the sweep runs, back on day 20: it still copies the mission (Task 3 test `test_ack_keeps_row_for_copy_window`).
- Resubscribing during the grace: `uncovered_since` clears and nothing is removed (Task 3 test `test_sweep_clears_when_covered_again`).
- Edits queued offline on a device when the mission is frozen: set aside with a next step, never silently lost (Task 2 + Task 6 message test).
- A sync-only mission the user then shares: it moves from Personal to Hosting and never back (Task 1 test `test_start_clears_sync_only`, Task 5 grouping test).

---

### Task 1: `sync_only` and `uncovered_since` on missions (api)

**Files:**
- Modify: `api/missions/models.py` (Mission; `MissionMember.Reason`; `MissionDeparture.Reason`)
- Create: `api/missions/migrations/0020_sync_only.py` (fields, then RunPython: `sync_only = started_at IS NULL` for existing rows)
- Modify: `api/core/models.py` (`uncovered_grace_days`, default 30, min 1) + migration `core/0012_uncovered_grace_days.py`
- Modify: `api/missions/sharing.py:111` `start_mission` (sets `sync_only=False`)
- Modify: `api/powersync/sync-config.yaml` (add `sync_only, uncovered_since` to the missions query)
- Test: `api/missions/tests/test_sharing_lifecycle.py`, `api/missions/tests/test_sync_config.py`, `api/missions/tests/test_upload_missions.py`

**Interfaces:**
- Produces: `Mission.sync_only: BooleanField(default=True)` ("on the server only to sync its owner's devices; never shared yet"), `Mission.uncovered_since: DateTimeField(null=True)`, reasons `"not_covered"` and `"kept_on_device"` on both Reason enums, `SiteSettings.uncovered_grace_days`.

- [ ] **Step 1: Write failing tests**
  - `test_upload_creates_sync_only`: a PUT that creates a mission → `Mission.sync_only is True`.
  - `test_start_clears_sync_only`: `start_mission(host, id)` → `sync_only is False`; `end_mission` after → still `False`.
  - `test_sync_config_sends_sync_only`: the missions query in `sync-config.yaml` selects `sync_only` and `uncovered_since` (follow the existing column assertions in `test_sync_config.py`).
- [ ] **Step 2: Run** `uv run pytest missions/tests/test_upload_missions.py missions/tests/test_sharing_lifecycle.py missions/tests/test_sync_config.py -q` → FAIL.
- [ ] **Step 3: Implement** the fields, reasons, setting, migrations, `start_mission` change and sync-config columns. Restart note stays in the yaml header.
- [ ] **Step 4: Run** the same tests → PASS; then all api checks.
- [ ] **Step 5: Commit** `git commit -m "Missions: sync_only and uncovered_since"`.

### Task 2: Covered, and the owner's frozen edits (api)

**Files:**
- Modify: `api/subscriptions/entitlements.py` (new `is_covered`, `NOT_COVERED`; `edit_counts` owner branch)
- Modify: `api/missions/upload.py` (`set_aside_if_not_running` uses the new reason for the owner; `MissionHandler._put` on an existing mission checks it too)
- Modify: `api/missions/upload_serializers.py` (`SET_ASIDE_REASONS` + help text)
- Test: `api/subscriptions/tests/test_entitlements.py`, `api/missions/tests/test_host_pays.py`

**Interfaces:**
- Produces: `is_covered(mission: Mission, at: datetime | None = None) -> bool` — True when the owner has `hosting_subscription(owner, at)`; or the mission is started and its Op Pass lasts (`pass_until > at`); or it was never started (`started_at is None`) and the owner has an unused Op Pass (`unused_passes(owner).exists()`). `NOT_COVERED = "not_covered"`.
- `edit_counts(mission, at, owner=True)` now returns `is_covered(mission)`; the set-aside reason for the owner is `NOT_COVERED`, for members unchanged (`MISSION_NOT_RUNNING`).

- [ ] **Step 1: Write failing tests**
  - `test_covered_by_subscription`, `test_covered_by_running_pass`, `test_not_covered_after_lapse` (ended mission, subscription expired → False).
  - `test_unused_pass_covers_never_started`: no subscription, one unused pass, `started_at=None` → True.
  - `test_owner_edit_set_aside_when_not_covered`: lapsed owner PATCHes a map item on an ended mission → response `set_aside` `[{index: 0, reason: "not_covered"}]`, row unchanged.
  - `test_owner_mission_put_set_aside_when_not_covered`: same for a PUT renaming the existing mission.
  - `test_member_edit_reason_unchanged`: a member's edit to a stopped mission → `mission_not_running`.
- [ ] **Step 2: Run** `uv run pytest subscriptions/tests/test_entitlements.py missions/tests/test_host_pays.py -q` → FAIL.
- [ ] **Step 3: Implement** as in Interfaces.
- [ ] **Step 4: Run** → PASS; all api checks (the whole suite: existing owner-edit tests that assumed "always counts" may need a subscription in their setup — give them one, don't weaken the rule).
- [ ] **Step 5: Commit** `"Owner edits need cover: set aside as not_covered"`.

### Task 3: Off the server: sweep, Keep on this device only, copy window (api)

**Files:**
- Modify: `api/missions/lifecycle.py` (new `take_off_server`; `acknowledge_departure` keeps rows for the two reasons)
- Create: `api/missions/cover.py` (`sweep_uncovered`)
- Create: `api/missions/management/commands/sweep_uncovered_missions.py`
- Modify: `api/missions/management/commands/prune_deleted_rows.py` (drop departing rows with the two reasons older than `ENDED_DAYS`, before the mission prune)
- Modify: `api/missions/views/sharing.py` + `api/missions/urls.py` (`POST missions/<uuid>/keep-on-device/`, name `mission-keep-on-device`)
- Modify: `api/missions/views/dev.py` + urls (`POST missions/dev/sweep/`, dev-only like the others: 404 unless `SUBSCRIPTION_TEST_GRANTS`; runs `sweep_uncovered(user=request.user, grace_days=0)`)
- Modify: departures serializer's `reason` choices (wherever `MissionDeparture.Reason` is exposed in `missions/views/departures.py` / serializers)
- Modify: `api/.do/app.yaml` (append `python manage.py sweep_uncovered_missions` to the daily job, with its own exit status), `api/AGENTS.md` (Layout: missions + scheduled work)
- Test: `api/missions/tests/test_cover_sweep.py` (new), `api/missions/tests/test_departures.py`

**Interfaces:**
- Consumes: `is_covered` (Task 2); fields and reasons (Task 1).
- Produces:
  - `take_off_server(mission: Mission, reason: str) -> None` — in one transaction: soft delete (`deleted_at`), drop invites and join requests, every member row (owner included) → `departing` with `reason`, a `MissionDeparture` and fresh token each, `live_hooks.mission_ended`. Never hard deletes.
  - `sweep_uncovered(at: datetime | None = None, *, user=None, grace_days: int | None = None) -> int` — for each not-deleted mission (of `user` if given): covered → clear `uncovered_since`; else set it if null; else if `uncovered_since <= at - grace` → `take_off_server(m, "not_covered")`. Returns how many were taken off. Grace defaults to `uncovered_grace_days`.
  - `POST /missions/{id}/keep-on-device/` → 204; owner only (403 otherwise); 409 `mission_shared` ("This mission has been shared. Delete it instead.") when `not sync_only`; runs `take_off_server(m, "kept_on_device")`.
  - `acknowledge_departure`: for rows whose `departure_reason` is `not_covered` or `kept_on_device`, does nothing (the prune removes them after `ENDED_DAYS`).

- [ ] **Step 1: Write failing tests**
  - `test_sweep_stamps_then_removes`: lapsed owner, ended mission; sweep at t → `uncovered_since == t`, not deleted; sweep at t+31 d → `deleted_at` set, owner row `departing`/`not_covered`, members' rows too.
  - `test_sweep_clears_when_covered_again`: stamped, then a subscription granted, sweep → `uncovered_since is None`, not deleted.
  - `test_sweep_leaves_covered`: subscribed owner → untouched.
  - `test_ack_keeps_row_for_copy_window`: after removal, `POST` the departure ack → owner row still `departing`.
  - `test_prune_drops_copy_window_rows_after_30_days`: at +31 d after departure, `prune_deleted_rows` removes those rows and then the mission.
  - `test_keep_on_device`: sync-only → 204, row `departing`/`kept_on_device`; shared once → 409 `mission_shared`; a member → 403.
  - `test_dev_sweep_404_without_flag` and `test_dev_sweep_removes_now` (grace 0).
- [ ] **Step 2: Run** `uv run pytest missions/tests/test_cover_sweep.py missions/tests/test_departures.py -q` → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** → PASS; all api checks; `DJANGO_DEBUG=1 uv run python manage.py spectacular` (or the repo's schema check) shows the new endpoint.
- [ ] **Step 5: Commit** `"Missions off the server when not paid for; Keep on this device only"`.

### Task 4: App schema, types and the new departure and set-aside reasons (map)

**Files:**
- Modify: `map/src/lib/api/schema.ts` (regenerate)
- Modify: `map/src/lib/db/schema.ts` (missions: `sync_only: column.integer`, `uncovered_since: column.text`; both in `SERVER_OWNED_COLUMNS`)
- Modify: `map/src/features/sharing/api.ts` (`keepOnDevice(missionId): Promise<SharingResult<null>>`, `devSweep(): Promise<SharingResult<null>>`)
- Modify: `map/src/features/sharing/notices.ts`, `map/src/features/sharing/messages.ts` (notice lines for the two reasons)
- Modify: `map/src/lib/sync/problem-messages.ts` (`not_covered`)
- Test: `map/src/features/sharing/notices.test.ts`, `map/src/lib/sync/problem-messages.test.ts`, `map/src/features/sharing/departures.test.ts`

**Interfaces:**
- Produces: `NoticeReason` gains `'not_covered' | 'not_covered_member' | 'kept_on_device'` (owner vs member decided from `is_owner` where the notice is made).
- Copy (exact):
  - not_covered (owner): `"{name} is no longer in the cloud: your subscription ended. Each of your devices kept its own copy. See plans to sync again."`
  - not_covered (member): `"{name} is no longer shared by its host. Your copy is kept on this device."`
  - kept_on_device (the account's other devices): `"{name} is no longer synced. This device kept its own copy."`
  - set aside `not_covered`: `"Not saved to the cloud: your subscription ended. Your change is kept on this device. See plans to sync again."`

- [ ] **Step 1: Write failing tests** for each copy line, and `departures.test.ts` `copies a not_covered departure as the owner and hides the original` (follow the existing `mission_deleted` departure test).
- [ ] **Step 2: Run** `npx jest src/features/sharing src/lib/sync` → FAIL.
- [ ] **Step 3: Implement.** The departure watcher already copies any departing row of the user's own with a token; check `noteGone`'s `is_owner === 1` skip doesn't drop the owner's notice.
- [ ] **Step 4: Run** → PASS; map checks.
- [ ] **Step 5: Commit** `"Sync only missions: schema, types, notices"`.

### Task 5: Personal group with SYNCED / ON DEVICE (map)

**Files:**
- Modify: `map/src/features/missions/MissionsScreen.tsx:221-240` (grouping), group/filter labels, `KINDS`
- Modify: `map/src/features/missions/list/RunTag.tsx` or `MissionCard.tsx` (the tag)
- Modify: `map/src/features/onboarding/steps.ts` (`Missions on this device` help section → Personal wording), any "On this device" heading strings (`grep -rn "On this device\|ON THIS DEVICE" src`)
- Modify: the query feeding `shares`/role so it carries `sync_only` (`src/features/sharing/roles.ts` or `observeMissionSummaries`)
- Test: `map/src/features/missions/MissionsScreen.test.tsx` (or the grouping test file in use), `map/src/features/missions/list/cards.test.tsx`

**Interfaces:**
- Grouping rule: `role === 'owner' && syncOnly` → `'local'` group (renamed in UI to **Personal**); `role === 'owner' && !syncOnly` → `'hosting'`; rest unchanged.
- Tag: a Personal card shows `SYNCED` when it's on the server (`role === 'owner'`), `ON DEVICE` otherwise; styled like RunTag's muted tag. No run tag on Personal cards.
- Heading `PERSONAL · n`; the filter chip "Personal".

- [ ] **Step 1: Write failing tests**: `a synced personal mission sits in Personal with SYNCED`; `a device-only one shows ON DEVICE`; `once started it is in Hosting`; `never a flash: no tag before the role is read`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS, map checks.
- [ ] **Step 5: Commit** `"Missions: Personal group with SYNCED and ON DEVICE"`.

### Task 6: Sync to cloud, Keep on this device only, Delete everywhere, frozen warning (map)

**Files:**
- Modify: `map/src/features/sharing/start-mission.ts` (extract the personal path)
- Create: `map/src/features/sharing/sync-to-cloud.ts`
- Modify: `map/src/features/missions/MissionActionsSheet.tsx` (rows, confirms, warning)
- Modify: `map/src/features/sharing/messages.ts` (copy below)
- Modify: `map/src/features/dev/MissionsDevMenu.tsx` ("Remove unpaid missions now" → `devSweep`)
- Test: `map/src/features/sharing/sync-to-cloud.test.ts`, `map/src/features/sharing/start-mission.test.ts`, `map/src/features/missions/MissionActionsSheet.test.tsx`

**Interfaces:**
- `uploadPersonal(ctx, missionId, deps): Promise<SharingResult<null>>` — the block now in `startMission` (cap check → `mission_limit`, `checkRows` → `needs_fixing`, `shareMission`, wait for upload → `not_uploaded`). `startMission` calls it.
- `syncToCloud(ctx, missionId, deps = appDeps): Promise<SharingResult<null>>` — refuses `no_subscription` unless `activeSubscription(user, now)` (after one `refreshMe`); then `uploadPersonal`.
- Sheet rows:
  - device-only, signed in: `Sync to cloud` / `Use it on your other devices` (icon `cloud-upload-outline`). No subscription → opens `/plans`. Signed out → the existing Sign in step.
  - synced personal: `Keep on this device only` / `Stop syncing it` (icon `cellphone-arrow-down`), confirm title `Keep on this device only?`, message `"{name} stops syncing. Each of your devices keeps its own copy, and changes on one no longer reach the others."`, confirm `Keep on device` (accent). Calls `keepOnDevice`; failures via `sharingMessage`.
  - Delete confirm for a synced personal mission: `"Delete {name}{counts} from all your devices? This can't be undone."`
  - Frozen (`uncovered_since` set, owner): a warning line above the rows: `"Your subscription ended. Synced until {date}, then each device keeps its own copy."` with `See plans`; `{date}` = `uncovered_since + 30 days` via `formatDateTime`.
- Cap message: `"Max missions in the cloud reached. Delete an old mission, then try again."` (the existing `mission_limit` message is reworded to this for both Start and Sync).
- Success toast for Sync to cloud: `"{name} is syncing to your other devices."`

- [ ] **Step 1: Write failing tests**: syncToCloud refuses without a subscription and with only a pass; succeeds and never calls `/start/`; at the cap → `mission_limit`; sheet rows for each case (device-only: `['Sync to cloud', 'Rename', 'Delete', 'Start sharing']`; synced: `['Keep on this device only', 'Rename', 'Delete', 'Start sharing']`); Keep on device confirm text and call; Delete confirm says "from all your devices"; frozen warning with its date.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS, full map checks.
- [ ] **Step 5: Commit** `"Sync to cloud and Keep on this device only"`.

### Task 7: Docs (root)

**Files:**
- Modify: `docs/superpowers/specs/2026-11-25-sharing-copy.md` (glossary: Personal, SYNCED, ON DEVICE, Sync to cloud, Keep on this device only)
- Modify: `docs/release-checks.md` (rows: Sync to cloud on two devices; Personal grouping; lapse freeze + warning; dev sweep → every device copies, members too; device offline on sweep day copies within 30 days; Keep on this device only; Delete from all devices)
- Modify: `docs/superpowers/specs/2026-12-02-personal-cloud-sync-design.md` (note: abandoned Starts now show as SYNCED in Personal, since every uploaded mission starts sync_only — superseding the builder-check call)

- [ ] **Step 1:** Write the rows and glossary. **Step 2: Commit** `"docs: personal cloud sync"`.
