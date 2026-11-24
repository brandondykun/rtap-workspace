# Subscriptions (mocked) and Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A subscribed, signed-in user's missions sync through a local self-hosted PowerSync service, with a mocked
(admin/dev granted) subscription gating it on the server, and the app showing synced / waiting / needs-fixing state.

**Architecture:** The API gains a `subscriptions` app (record + one `active_subscription` check), a short-lived sync
pass (`POST /api/v1/sync/token/`, own JWT audience) and the same check on upload and sharing. Docker Compose adds a
PowerSync service (Postgres bucket storage, Sync Streams). The app gains synced copies of the four shared tables
(PowerSync's view-name swap), a guarded one-time copy, a connector for the existing upload endpoint, a controller that
connects only the open, signed-in, subscribed account's file, and sync-state UI.

**Tech Stack:** Django 6 / DRF 3.18 / drf-spectacular, PyJWT; `journeyapps/powersync-service:1.29.1`; Expo SDK 57,
`@powersync/react-native` 2.3.3, `@powersync/common` 2.4.0, `@powersync/node` 1.2.0 (tests), zustand, NativeWind.

**Spec:** `docs/superpowers/specs/2026-11-23-subscriptions-and-sync-design.md` (umbrella repo). Also binding: the
upload contract in `api/docs/superpowers/specs/2026-11-17-missions-design.md` ("Sync upload", "What the sync project
must do").

## Global Constraints

- Two repos: tasks 1–4 in `api/` on branch `feat/subscriptions-sync`; tasks 5–14 in `map/` on branch `feat/sync`.
  Check each repo's current branch before branching (map/ may be on another branch). One commit per task, per repo;
  backend lands first.
- **Commits carry no `Co-Authored-By` or any other trailer.** Never push.
- Never run prettier. Map: `npm run lint`, `npm run typecheck`, `npm test` green before each commit. API: `uv run ruff
  check .`, `uv run ruff format --check .`, `uv run python manage.py makemigrations --check --dry-run`, `uv run pytest`.
- Never hand-write API types in `map/`: after any API change, `npm run gen:api` in `map/` and commit
  `src/lib/api/schema.d.ts` with the map task that first needs it (Task 5).
- A new env var goes in `api/config/settings.py`, `api/.env.example`, `api/docker-compose.yml` and `api/.do/app.yaml`
  together. `.do/app.yaml`: `SUBSCRIPTION_TEST_GRANTS` off, `POWERSYNC_URL` empty.
- Never call `disconnectAndClear()`; nothing in this plan deletes user rows from a phone except confirmed-uploaded
  originals (Task 7).
- `src/lib/**` never imports `src/stores/**` or `src/features/**`; only `src/lib/**` imports `@powersync/*` (existing
  ESLint rule). Callbacks are injected, as `src/lib/api/client.ts` does with `onSessionEnded`.
- Exact values: sync audience `rtap-sync`; `SYNC_TOKEN_MINUTES` 5; `SUBSCRIPTION_TEST_MINUTES` 10; error codes
  `subscription_required` (403), `sync_unavailable` (503); test-grant source `dev`, admin source `admin`; plan `team`.
- Sync marks: amber = waiting to upload (`warning` token family), red = needs fixing (`danger`). Files that don't sync
  show no marks. The map never marks symbols.
- Every user-facing problem message says what happened **and** how to fix it (copy table in Task 8).

## Review Focus

1. **Switching account while connected:** the old file must be disconnected before another account's file opens;
   one account's upload queue is never sent with another account's pass. → Task 10 test.
2. **Subscription lapses with changes queued (offline or 403):** the changes stay in the queue and upload after a
   renewal; nothing leaves the phone. → Task 9 and Task 10 tests.
3. **App killed during the first copy:** resuming copies each mission exactly once, never resurrects a row the user
   deleted after it was copied, never loses one. → Task 7 test.
4. **Preview/production API without PowerSync (`POWERSYNC_URL` empty):** the app quietly stays local; no error toasts,
   no retry storm. → Task 3 and Task 9 tests.
5. **A v1 row over the server's limits:** the switch doesn't happen, the user is told which mission/item and how to fix
   it, and after fixing it the switch happens on the next check. → Task 7 and Task 10 tests.

---

## API (repo `api/`)

### Task 1: Subscriptions app

**Files:**
- Create: `api/subscriptions/{__init__,apps,models,access,admin}.py`, `api/subscriptions/migrations/0001_initial.py`
  (generated), `api/subscriptions/tests/{__init__,helpers,test_access,test_admin}.py`
- Modify: `api/config/settings.py` (INSTALLED_APPS: `"subscriptions"` after `"missions"`), `api/accounts/admin.py`
  (Subscription inline on the user page)

**Interfaces:**
- Produces: `Subscription` model; `active_subscription(user, at: datetime | None = None) -> Subscription | None`;
  `require_subscription(user) -> Subscription` (raises `ApiError("subscription_required", "A subscription is needed to
  sync and share missions.", 403)`); test helper `subscribe(user, *, minutes=60*24*365, starts_at=None, source="admin")
  -> Subscription` in `subscriptions/tests/helpers.py`.

- [ ] **Step 1: Write failing tests** in `test_access.py`:

```python
def test_no_subscription(user): assert active_subscription(user) is None
def test_active_inside_window(user):
    s = subscribe(user, minutes=10); assert active_subscription(user) == s
def test_expiry_is_exclusive(user):
    s = subscribe(user, minutes=10); assert active_subscription(user, at=s.expires_at) is None
def test_not_started_yet(user):
    subscribe(user, starts_at=timezone.now() + timedelta(hours=1)); assert active_subscription(user) is None
def test_latest_expiring_wins(user):
    subscribe(user, minutes=10); later = subscribe(user, minutes=60); assert active_subscription(user) == later
def test_require_subscription_raises_403(user):
    with pytest.raises(ApiError) as e: require_subscription(user)
    assert e.value.status_code == 403 and e.value.get_codes() == "subscription_required"
```

`test_admin.py`: the changelist loads for a superuser and shows an "Active" yes/no column; the user change page shows
the inline.

- [ ] **Step 2:** `uv run pytest subscriptions -q` → FAIL (module missing).
- [ ] **Step 3: Implement.** Model fields: `id` UUID pk default uuid4; `user` FK (`related_name="subscriptions"`,
  CASCADE); `plan` CharField choices `Plan.TEAM = "team"`; `source` choices `admin`, `dev` (later `app_store`,
  `google_play` are added then); `starts_at`, `expires_at` DateTimeField; `created_at` auto_now_add; `note` TextField
  blank. Index on `(user, expires_at)`. `db_table = "subscriptions"`. Admin (unfold, like `missions/admin.py`): list
  user email/public ID, plan, source, starts, expires, active (boolean display); search by email and public ID; filter
  by source. `active` uses `starts_at <= now < expires_at`.
- [ ] **Step 4:** run the API checks (Global Constraints) → all pass.
- [ ] **Step 5: Commit** `feat: subscription record and active check`.

### Task 2: Subscription on `/me/` and the test grant

**Files:**
- Create: `api/subscriptions/{serializers,views,urls}.py`, `api/subscriptions/tests/test_api.py`
- Modify: `api/accounts/serializers.py` (UserSerializer), `api/config/urls.py`, `api/config/settings.py`,
  `api/.env.example`, `api/docker-compose.yml` (`SUBSCRIPTION_TEST_GRANTS: "true"`), `api/.do/app.yaml` (`"false"`),
  `api/AGENTS.md` (Layout: the new app)

**Interfaces:**
- Consumes: Task 1.
- Produces: `GET /api/v1/me/` field `subscription: {plan, source, expires_at} | null` (component `Subscription`);
  `POST /api/v1/subscriptions/test/` (url name `subscription-test`) → 201 `Subscription` (new) or 200 (already active,
  unchanged); 404 when `SUBSCRIPTION_TEST_GRANTS` is off. Settings `SUBSCRIPTION_TEST_GRANTS` (env_bool, default
  False), `SUBSCRIPTION_TEST_MINUTES` (int, default 10).

- [ ] **Step 1: Failing tests** (`test_api.py`, using `auth_client`/`user` fixtures from `accounts/tests`):
  `test_me_subscription_null`, `test_me_subscription_active` (body `subscription == {"plan": "team", "source":
  "admin", "expires_at": <iso>}`), `test_me_expired_is_null`, `test_test_grant_off_404` (`@override_settings(
  SUBSCRIPTION_TEST_GRANTS=False)`), `test_test_grant_creates_10_minutes` (201, source `dev`, `expires_at - starts_at
  == 10 min`), `test_test_grant_keeps_active` (second call 200, same `expires_at`, one row), `test_test_grant_needs_confirmed_email` (403).
- [ ] **Step 2:** run → FAIL.
- [ ] **Step 3: Implement.** `SubscriptionSerializer` (ModelSerializer, read-only fields plan, source, expires_at).
  UserSerializer `subscription = SerializerMethodField()` annotated with `@extend_schema_field(SubscriptionSerializer(
  allow_null=True))`, returning `active_subscription(obj)`. View `TestSubscriptionView` (permissions `IsAuthenticated,
  IsEmailConfirmed`; `Http404` when the setting is off; `extend_schema` tag "Account", described as development only).
- [ ] **Step 4:** API checks → pass; `curl /api/schema/` shows `Subscription` and `subscription` nullable on `User`.
- [ ] **Step 5: Commit** `feat: subscription on account details and a test grant`.

### Task 3: Sync pass, upload and sharing gates

**Files:**
- Create: `api/missions/views/sync_token.py`, `api/missions/tests/test_sync_token.py`, `api/missions/tests/test_subscription_gates.py`
- Modify: `api/accounts/tokens.py` (`encode_sync`; fix the `audience()` docstring: access tokens are *not* for
  PowerSync), `api/missions/upload_serializers.py` (`field_limits()`), `api/missions/views/upload.py`,
  `api/missions/permissions.py`, `api/missions/urls.py`, `api/missions/tests/conftest.py`, settings / `.env.example` /
  `docker-compose.yml` / `.do/app.yaml`

**Interfaces:**
- Consumes: `require_subscription`, `active_subscription`, `subscribe` (Task 1).
- Produces:
  - `encode_sync(user, cap: datetime) -> tuple[str, datetime]`: RS256 with `keys.signing_key()` and its `kid`; claims
    `sub=str(user.id)`, `typ="sync"`, `iat`, `exp=min(now + SYNC_TOKEN_MINUTES, cap)`, `iss=JWT_ISSUER`,
    `aud=JWT_SYNC_AUDIENCE`.
  - `POST /api/v1/sync/token/` (name `sync-token`, `IsAuthenticated, IsEmailConfirmed`, tag "Sync") → 200
    `SyncToken {token, expires_at, endpoint, limits}`; 403 `subscription_required`; 503 `sync_unavailable` ("Sync isn't
    available on this server.") when `POWERSYNC_URL` is empty. `limits = {max_upload_bytes, max_upload_operations,
    fields}` where `fields` is `field_limits()`: `{"missions": {"name": 256}, "map_items": {"kind": 32, "geometry":
    1000000, "sidc": 32, "name": 256, "notes": 20000, "style": 20000}, "overlays": {"name": 256}}`, **computed** from
    the data serializers' `max_length`, never retyped.
  - Settings `JWT_SYNC_AUDIENCE` ("rtap-sync"), `SYNC_TOKEN_MINUTES` (5), `POWERSYNC_URL` ("").
  - Upload: `require_subscription` runs first in `SyncUploadView.post`, before the body is read, so nothing is stored.
  - `CanShare`: after the sharing switch, `require_subscription(request.user)`; update its docstring.
  - `conftest.make_user(email, confirmed=True, subscribed=True)`: subscribed users get `subscribe(user)`, so existing
    missions tests keep passing unchanged.

- [ ] **Step 1: Failing tests.** `test_sync_token.py`: `test_refused_without_subscription` (403 code),
  `test_unavailable_without_url` (`override_settings(POWERSYNC_URL="")` → 503 `sync_unavailable`), `test_token_claims`
  (decode with the public key, `audience="rtap-sync"`: `sub == str(user.id)`, `typ == "sync"`, `exp - iat == 300`),
  `test_exp_capped_at_subscription` (subscription 2 minutes → `exp == expires_at` to the second),
  `test_access_token_audience_differs` (decoding the token with `audience="rtap"` raises `InvalidAudienceError`),
  `test_limits_match_serializers` (`body["limits"]["fields"]["map_items"]["geometry"] == 1_000_000`,
  `["max_upload_operations"] == get_site_settings().max_upload_operations`), `test_endpoint_is_setting`.
  `test_subscription_gates.py`: upload without subscription → 403 `subscription_required` and
  `RefusedUpload.objects.count() == 0`; creating an invite without subscription → 403 `subscription_required`;
  accepting one without subscription → 403.
- [ ] **Step 2:** run → FAIL.
- [ ] **Step 3: Implement** per Interfaces. `SyncTokenSerializer` / `SyncLimitsSerializer` with
  `fields = DictField(child=DictField(child=IntegerField()))`.
- [ ] **Step 4:** API checks → pass (whole suite: existing upload/invite tests rely on the conftest default).
- [ ] **Step 5: Commit** `feat: sync pass for subscribers; subscription gates on upload and sharing`.

### Task 4: Local PowerSync service

**Files:**
- Create: `api/powersync/service.yaml`, `api/powersync/sync-config.yaml`, `api/powersync/README.md`,
  `api/missions/migrations/00NN_powersync_publication.py`,
  `api/docs/superpowers/notes/2026-11-23-powersync-production.md`
- Modify: `api/docker-compose.yml`, `api/.env.example`, `api/AGENTS.md`

**Interfaces:**
- Consumes: the sync pass (Task 3), JWKS at `/api/v1/auth/jwks.json`.
- Produces: PowerSync on host port **8081** (container 8080). Client table names it sends: `synced_missions`,
  `synced_map_items`, `synced_overlays`, `synced_map_item_overlays` (the app's synced tables, Task 6), each with exactly
  the device columns listed in the missions spec "Constraints", ids as text.

- [ ] **Step 1: Migration.** `RunPython` that does nothing unless `connection.vendor == "postgresql"`; there it runs
  `CREATE PUBLICATION powersync FOR TABLE missions, mission_members, map_items, overlays, map_item_overlays` if
  `pg_publication` has no `powersync` (reverse: `DROP PUBLICATION IF EXISTS powersync`). Test: on SQLite the migration
  applies (whole suite runs it).
- [ ] **Step 2: Compose.** `db` gets `command: postgres -c wal_level=logical -c max_wal_senders=10 -c
  max_replication_slots=10`. A one-shot `powersync-setup` service (`postgres:17` image, `depends_on: db healthy`) runs
  idempotent psql: create database `powersync_storage` if missing. `powersync` service: image
  `journeyapps/powersync-service:1.29.1`, mounts `./powersync`, depends on `web` and `powersync-setup`, port
  `8081:8080`. `web` gets `POWERSYNC_URL: ${POWERSYNC_URL:-http://localhost:8081}`; `.env.example` documents setting it
  to `http://<mac-lan-ip>:8081` for a phone.
- [ ] **Step 3: `service.yaml`.** Replication: `postgresql://rtap:rtap@db:5432/rtap`, `sslmode: disable` (local).
  Storage: `type: postgresql`, `postgresql://rtap:rtap@db:5432/powersync_storage`, `sslmode: disable`. `client_auth`:
  `jwks_uri: http://web:8080/api/v1/auth/jwks.json`, `audience: ['rtap-sync']` (if the service refuses a local/http
  JWKS URI, use its documented local-JWKS allowance, or else static `jwks` keys from the dev key; record which in
  `powersync/README.md`). `sync_config: path: sync-config.yaml`.
- [ ] **Step 4: `sync-config.yaml`** (Sync Streams, edition 3):

```yaml
config:
  edition: 3
streams:
  my_missions:
    auto_subscribe: true
    with:
      mine: SELECT mission_id FROM mission_members WHERE user_id = auth.user_id() AND state IN ('active', 'departing')
    queries:
      - SELECT id, name, created_by, created_at, updated_at FROM missions AS synced_missions WHERE id IN mine
      - SELECT id, mission_id, kind, geometry, sidc, name, notes, style, elevation_m, threat_range_m, horizontal_range_m, vertical_range_ft, created_by, updated_by, created_at, updated_at FROM map_items AS synced_map_items WHERE mission_id IN mine
      - SELECT id, mission_id, name, sort_order, created_by, created_at, updated_at FROM overlays AS synced_overlays WHERE mission_id IN mine
      - SELECT id, mission_id, map_item_id, overlay_id, created_at FROM map_item_overlays AS synced_map_item_overlays WHERE mission_id IN mine
```

  `mission_members.user_id` holds the same UUID as the token's `sub` (both `user.id`). If the service rejects `AS`
  renaming of the output table, stop and report: the app's table naming (Task 6) depends on it.
- [ ] **Step 5: Verify by hand** (`docker compose up --build`): service logs show the config valid and replication
  started; with a subscribed user owning one uploaded mission, `POST /api/v1/sync/token/` then the service's sync
  stream request (command recorded in `powersync/README.md`) returns a checkpoint containing that mission's rows under
  `synced_missions`; an unsubscribed user gets no token. Also note whether the service ends a stream at the token's
  `exp` (record it; Task 10 disconnects on a refused pass either way).
- [ ] **Step 6: Notes.** `powersync/README.md`: how to run, the verify command, the phone URL. The production note:
  publication comes from the migration; a replication role (`REPLICATION BYPASSRLS`, `SELECT` on the five tables), a
  storage database and user, `wal_level` already `logical`.
- [ ] **Step 7: Commit** `feat: local PowerSync service with mission sync streams`.

---

## App (repo `map/`)

### Task 5: Account subscription, `/me` refresh, test subscription action

**Files:**
- Modify: `map/src/lib/api/schema.d.ts` (`npm run gen:api`), `map/src/features/account/AccountScreen.tsx` (Subscription
  row; move the `/me` effect out), `map/src/app/_layout.tsx`, `map/src/features/dev/MissionsDevMenu.tsx` (+ test)
- Create: `map/src/features/account/refresh-me.ts` (+ test), `map/src/features/account/use-me-refresh.ts`,
  `map/src/features/account/subscription.ts` (+ test)

**Interfaces:**
- Produces: `refreshMe(): Promise<void>` (the AccountScreen effect's logic, guards unchanged); `useMeRefresh()` (root:
  on mount and on foreground, signed in only); `activeSubscription(user: User | null, now: number) ->
  Subscription | null` (null when missing or `Date.parse(expires_at) <= now`); `subscriptionText(sub, now) -> {title:
  string; detail: string | null}`.

- [ ] **Step 1: Failing tests.** `subscription.test.ts`: `subscriptionText(null)` → `{title: 'Free', detail: null}`
  (Ruling: the row already says "Free", the user's approved copy, rather than the spec's "No subscription");
  active team sub expiring 2026-12-07T14:05 local → `{title: 'Team', detail: 'Active until 7 Dec 2026, 14:05'}`;
  expired → Free. `AccountScreen.test.tsx`: the Subscription row shows "Team" and the detail for a user with one.
  `MissionsDevMenu.test.tsx`: "Start test subscription" calls `POST /api/v1/subscriptions/test/`, then `refreshMe`, and
  toasts info `Test subscription active until 14:15.` (emphasis the time).
- [ ] **Step 2:** `npx jest src/features/account src/features/dev` → FAIL.
- [ ] **Step 3: Implement.** `npm run gen:api` first (API running). Dates: use the app's existing date formatting in
  `features/missions/format.ts` if it fits, else `Intl` with day-month-year and 24-hour time.
- [ ] **Step 4:** lint, typecheck, full `npm test` → pass.
- [ ] **Step 5: Commit** `feat: show the subscription; refresh account details; dev test subscription`.

### Task 6: Synced tables and per-file sync flag

**Files:**
- Modify: `map/src/lib/db/schema.ts`, `map/src/lib/db/sync-config.ts`, `map/src/lib/db/powersync-db.ts`,
  `map/src/lib/db/app-database.ts`, `map/src/lib/db/sql-test-db.ts`, `map/src/lib/db/db.test.ts`
- Create: `map/src/lib/db/synced-files.ts` (+ test), `map/src/lib/db/schema-switch.test.ts`

**Interfaces:**
- Produces:
  - `makeSchema(synced: boolean): Schema`. The existing local-only tables keep their schema keys (`missions`,
    `map_items`, `overlays`, `map_item_overlays`) **so their stored rows are never dropped**; they get `viewName` =
    the plain name when `!synced`, else `inactive_local_<name>`. New synced tables keyed `synced_<name>` (same columns
    and indexes), `viewName` = the plain name when `synced`, else `inactive_synced_<name>`. View-state tables
    unchanged. New local-only tables: `sync_problems` (Task 8) and `sync_copied_missions (mission_id text, copied_at
    integer)` (Task 7). `appSchema` stays as `makeSchema(false)` for existing callers.
  - `SYNCED_TABLE_NAMES: Record<'missions'|'map_items'|'overlays'|'map_item_overlays', string>` (`synced_` names) and
    `deviceTable(syncedName: string): string | null` in `sync-config.ts`.
  - `isFileSynced(file: string): boolean`, `markFileSynced(file: string): void` (kv-store, key `synced-files`).
  - `createPowerSyncAppDb(file, { synced }): { db: AppDb; powerSync: AbstractPowerSyncDatabase; close }`;
    `app-database.ts` opens each file with `isFileSynced(file)` and exports `getOpenPowerSync():
    AbstractPowerSyncDatabase` and `switchOpenFileToSynced(): Promise<void>` (`powerSync.updateSchema(makeSchema(true))`
    then `markFileSynced`; no data copy here).
  - `createSqlTestDb({ synced })` and `makeTestContext` accept the same option; tests can reach the PowerSync instance
    through a test-only accessor.

- [ ] **Step 1: Failing tests** (`schema-switch.test.ts`, real Node PowerSync): rows written to `missions` before the
  switch are readable from `inactive_local_missions` after `updateSchema(makeSchema(true))`, and `missions` is empty;
  after the switch, `INSERT INTO missions` creates one `ps_crud` row whose `json_extract(data,'$.type')` is
  `synced_missions`; before the switch, writes create no `ps_crud` rows; opening a synced file with `makeSchema(true)`
  again keeps both tables' rows. `synced-files.test.ts`: unknown file → false; marked → true; survives a store reload.
- [ ] **Step 2:** run → FAIL.
- [ ] **Step 3: Implement** per Interfaces.
- [ ] **Step 4:** full suite (all existing repository tests must pass unchanged on the unsynced schema).
- [ ] **Step 5: Commit** `feat: synced tables beside the local-only ones, switched per file`.

### Task 7: Pre-check and the guarded first copy

**Files:**
- Create: `map/src/lib/sync/first-copy.ts` (+ test), `map/src/lib/sync/limits.ts` (+ test)

**Interfaces:**
- Consumes: Task 6 schema names; `SyncLimits` = the generated `components['schemas']['SyncLimits']`.
- Produces:
  - `checkRows(db: AppDb, limits: SyncLimits): Promise<RowProblem[]>`, `RowProblem = {table: 'missions'|'map_items'|
    'overlays'; rowId: string; missionId: string; field: string; code: 'too_long'|'invalid_json'}`. Reads the
    *visible* tables (before the switch they are the local-only ones). Checks every `limits.fields` column by
    character length, and `geometry` / `style` parse as JSON (null `style` ok). Also a mission whose single largest
    row JSON exceeds `limits.max_upload_bytes` → `too_long` on its largest field.
  - `copyMissions(db: AppDb): Promise<number>`: for each mission in `inactive_local_missions` not in
    `sync_copied_missions`, one write transaction: insert the mission, then its overlays, items, links into the synced
    views (`missions`, ...), then record it in `sync_copied_missions`. Returns missions copied.
  - `clearConfirmedOriginals(db: AppDb): Promise<void>`: for each copied mission with no `ps_crud` entry and no
    `sync_problems` row for any of its rows, delete its originals from the `inactive_local_*` tables.
  - `restoreOriginals(db: AppDb, rowIds: string[]): Promise<void>`: re-inserts those original rows (and, for a
    mission, its children) into the synced views under new ids (`newId()`), the restored mission named
    `<name> (restored)`.

- [ ] **Step 1: Failing tests** (synced test DB with rows seeded into the local-only tables before the switch):
  - `checkRows` finds a 257-character item name (`{table:'map_items', field:'name', code:'too_long'}`), invalid
    geometry JSON (`invalid_json`), and returns `[]` for the fixtures in `features/dev/fixtures/missions.json`.
  - `copyMissions` copies all 5 fixture missions with identical rows; a second call copies 0.
  - Resume: copy, simulate a kill by deleting one mission from `sync_copied_missions` *and* its synced rows, call
    again → that mission copied once, others untouched.
  - No resurrection: copy, delete an item from the synced `map_items`, call `copyMissions` again → still deleted.
  - `clearConfirmedOriginals` keeps originals while `ps_crud` has entries and after a `sync_problems` row exists; clears
    them once the queue is empty (empty it with the SDK's `getNextCrudTransaction()` + `complete()`).
  - `restoreOriginals` brings back a refused item under a new id with identical fields.
- [ ] **Step 2:** run → FAIL.
- [ ] **Step 3: Implement.** Column lists come from the schema (one source), not retyped.
- [ ] **Step 4:** full suite.
- [ ] **Step 5: Commit** `feat: pre-check and guarded first copy into the synced tables`.

### Task 8: Sync problems and fix-it messages

**Files:**
- Create: `map/src/lib/sync/problems.ts` (+ test), `map/src/lib/sync/problem-messages.ts` (+ test)

**Interfaces:**
- Produces: `recordProblems(db, problems: SyncProblem[])`, `clearProblem(db, rowId)`, `SyncProblem = {rowId; table:
  device table name; missionId; code; field: string | null; detail: string | null; createdAt}` (stored in
  `sync_problems`, id = rowId); `problemMessage(p: SyncProblem, names: {mission: string; item: string | null}): {what:
  string; fix: string}`.

- [ ] **Step 1: Failing tests** for the exact copy (`{noun}` = unit/point/line/polygon/overlay/mission, from `ITEM_COPY`
  semantics passed in by the caller as `item`):

| code | field | what | fix |
|---|---|---|---|
| `too_long` | `name` | `The {noun} "{item}" in "{mission}" has a name over {max} characters.` | `Shorten its name to sync it.` |
| `too_long` | `notes` | `… has notes over {max} characters.` | `Shorten its notes to sync it.` |
| `too_long` | `geometry` | `… has too many points to sync.` | `Simplify its shape, or split it into smaller ones.` |
| `too_long` | `style` | `… has a style too large to sync.` | `Reset its style to sync it.` |
| `invalid_json` | any | `… has damaged {field} data.` | `Delete it and draw it again.` |
| `row_deleted` | – | `Your change to "{item}" wasn't saved: someone deleted it.` | `Add it again if you still need it.` |
| `mission_deleted` | – | `Your change wasn't saved: "{mission}" was deleted.` | `Your copy is kept on this phone.` |
| `linked_row_deleted` | – | `"{item}" wasn't added to the overlay: the overlay or item was deleted.` | `Add it to another overlay.` |
| any other 422 | – | server `detail` | `Your change is kept on the server. Try the change again, or contact support if it keeps happening.` |

  (`{max}` from the limits; `…` = the same lead as the `name` row.) Plus: `recordProblems` then `clearProblem` round
  trip.
- [ ] **Step 2–4:** fail, implement, pass.
- [ ] **Step 5: Commit** `feat: sync problem records and fix-it messages`.

### Task 9: The connector

**Files:**
- Create: `map/src/lib/sync/connector.ts` (+ test)

**Interfaces:**
- Consumes: `api` client; `deviceTable`; Task 8; Task 7 `restoreOriginals`.
- Produces: `createConnector(hooks: { onSubscriptionLost(): void; onUnavailable(): void; onProblems(p: SyncProblem[]):
  void; onLimits(l: SyncLimits): void }): PowerSyncBackendConnector`.
  - `fetchCredentials`: `POST /api/v1/sync/token/` → `{endpoint, token, expiresAt: new Date(expires_at)}` and
    `onLimits(limits)`; 403 `subscription_required` → `onSubscriptionLost()`, return `null`; 503 `sync_unavailable` →
    `onUnavailable()`, return `null`; offline/5xx → throw (SDK retries).
  - `uploadData(db)`: `getNextCrudTransaction()`; map each `CrudEntry` to `{op, type: deviceTable(table), id, data:
    opData}`; `POST /api/v1/sync/upload/`:
    - 200 → `complete()`; each `set_aside` → a `SyncProblem` (code = reason) → `onProblems`; rows of a mission still
      in `sync_copied_missions` with originals → `restoreOriginals`.
    - 413 `batch_too_large` → send the operations in two halves (recursively), then `complete()`.
    - 422 (any code but `mission_departing`) → problem from `data.index` / `code` / `detail` → `onProblems`, restore
      originals as above, `complete()`.
    - 422 `mission_departing` → throw (kept queued; the sharing step handles it), log once.
    - 403 `subscription_required` → `onSubscriptionLost()`, throw (kept queued).
    - anything else → throw (kept queued).
  - A successful upload of a row clears its `sync_problems` entry.

- [ ] **Step 1: Failing tests** with the API mocked at `fetch` and a synced test DB: each branch above (assert
  `ps_crud` is empty after complete and unchanged after throw); 413 splits a 4-op transaction into 2+2 calls;
  `type` sent is `map_items` for `synced_map_items`; 503 token → `null` and `onUnavailable` once, no toast.
- [ ] **Step 2–4:** fail, implement, pass.
- [ ] **Step 5: Commit** `feat: PowerSync connector for the sync pass and upload endpoint`.

### Task 10: Sync controller

**Files:**
- Create: `map/src/features/sync/sync-controller.ts` (+ test), `map/src/features/sync/use-sync.ts`
- Modify: `map/src/app/_layout.tsx`, `map/src/lib/db/app-command-context.ts` (actor), `map/src/lib/db/app-database.ts`
  (disconnect hook before a switch)

**Interfaces:**
- Consumes: Tasks 5–9.
- Produces: `shouldSync(s: {user: User | null; openAccount: PhoneAccount | null; now: number}): boolean` (signed in,
  `activeSubscription` non-null, `openAccount?.userId === user.id`); `runSync(deps)` that, when `shouldSync`: fetch a
  pass (limits) → if the file isn't synced: `checkRows`; problems → `recordProblems` + one error toast with the first
  problem's what + fix ("and N more in Activity" when more), stop; else `switchOpenFileToSynced()` → `copyMissions` →
  `connect(createConnector(...))`; then `clearConfirmedOriginals` after each upload. When not: `disconnect()`. Re-runs
  on: account/user change, open file change, foreground, and a timer at the subscription's `expires_at`.
  `onSubscriptionLost` → `disconnect()` + `refreshMe()`. `onProblems` → `recordProblems` + one error toast
  (what + fix of the first, "and N more in Activity" when more). Before `app-database` switches files it awaits the
  controller's `disconnect()`. Actor: for a synced file, `actorId()` returns the open account's `publicId` (my call,
  spec).

- [ ] **Step 1: Failing tests:** `shouldSync` table (signed out / other account's file / expired / active); switching
  phone account while connected calls `disconnect()` before the new file opens and never `connect`s the new file
  without a new pass; lapse → `disconnect`, rows and `ps_crud` intact, a renewed subscription reconnects and the queue
  uploads; pre-check failure leaves the file unsynced and toasts the fix; after the row is fixed, the next run
  switches; `onUnavailable` → no toast, no further runs until foreground.
- [ ] **Step 2–4:** fail, implement, pass.
- [ ] **Step 5: Commit** `feat: connect only the open, signed-in, subscribed account's file`.

### Task 11: Sync state

**Files:**
- Create: `map/src/features/sync/repository.ts` (+ test)

**Interfaces:**
- Produces (all emit nothing-to-show when the open file isn't synced and has no problems):
  - `type SyncMark = 'synced' | 'waiting' | 'fixing'`.
  - `observeMissionMarks(db): Observable<Map<string, SyncMark>>`: per mission; `fixing` beats `waiting`.
  - `observeItemMark(db, itemId): Observable<{ mark: SyncMark; problem: SyncProblem | null }>`.
  - `observeMissionActivity(db, missionId): Observable<{ fixing: ActivityRow[]; waiting: ActivityRow[]; waitingByKind:
    Record<ItemCategory, number> }>`, `ActivityRow = { itemId: string; category: ItemCategory | 'overlay' | 'mission';
    name: string; problem: SyncProblem | null }`.
  - `observeMissionBadge(db, missionId): Observable<SyncMark | null>` (null when nothing to show).
  - Waiting rows come from `ps_crud` (`json_extract(data,'$.type')`, `'$.id'`), mapped with `deviceTable`; overlays and
    links roll up to their mission. Watch tables include `ps_crud` and `sync_problems`; if PowerSync's watch doesn't
    fire on `ps_crud`, also re-query on the SDK's upload status changes (record which in the file's doc comment).
- [ ] **Step 1: Failing tests** on a synced test DB: a new item → `waiting`; after `complete()` → `synced`; a problem
  row → `fixing` for the item and mission; mission rollup; counts by kind; unsynced file → nothing.
- [ ] **Step 2–4:** fail, implement, pass.
- [ ] **Step 5: Commit** `feat: per-item and per-mission sync state`.

### Task 12: Marks on mission rows and the item card

**Files:**
- Create: `map/src/features/sync/ui/SyncMarkLabel.tsx` (+ test)
- Modify: `map/src/features/missions/list/MissionCard.tsx` (and `CurrentMissionCard.tsx` if it renders the same row),
  `map/src/features/missions/MissionsScreen.tsx` (feed marks), `map/src/features/map-items/menus/EditItemPanel.tsx`,
  their tests

**Interfaces:**
- Consumes: Task 11.
- Produces: `<SyncMarkLabel mark size="sm|md" />`: icon + text, `synced` = `cloud-check-outline` + "Synced"
  (`text-muted`), `waiting` = `cloud-upload-outline` + "Waiting to upload" (warning), `fixing` = `alert-circle-outline`
  + "Needs fixing" (danger); accessible label = the text. Follow the card's existing meta-line typography (font-mono,
  small caps style used by `CategoryCounts`); add theme tokens only if no warning/danger text token exists.
- [ ] **Step 1: Failing tests:** MissionCard shows "Synced" / "Waiting to upload" / "Needs fixing" for each mark and
  nothing without one; the item card shows "Synced", "Waiting to upload", or "Needs fixing" plus the problem's what +
  fix text.
- [ ] **Step 2–4:** fail, implement, pass.
- [ ] **Step 5: Commit** `feat: sync marks on mission rows and the item card`.

### Task 13: Activity button and panel

**Files:**
- Create: `map/src/features/sync/menus/ActivityMenu.tsx` (+ test)
- Modify: `map/src/features/toolbar/Toolbar.tsx` (+ test), `map/src/features/menus/params.ts`,
  `map/src/features/menus/registry.ts`, `map/src/features/menus/menu-icons.test.ts` if it enumerates menus, the map
  screen wiring that passes toolbar props, `map/src/features/toolbar/toolbar-help.ts`

**Interfaces:**
- Consumes: Task 11 (`observeMissionBadge`, `observeMissionActivity`), `openItemMenu(itemId, item, { drill: true })`.
- Produces: Toolbar props `onActivity?: () => void; activity?: SyncMark | null`. When `onActivity` is set, a `BarIcon`
  (`icon="history"`, label "Activity") sits after Menu in `toolbar-lead`; its badge is an amber dot for `waiting`, red
  for `fixing`, none otherwise (extend `BarIcon`'s `dot` to a colour; accessible label "Activity, changes waiting" /
  "Activity, needs fixing"). Shown only when the file syncs or has problems. Menu id `activity` (params `{}`): title
  "Activity"; sections "Needs fixing" (rows: item name, what + fix) and "Waiting to upload" (summary "2 units, 1 line",
  then rows); empty state "Everything is synced." (synced file) or "This mission stays on this phone. Subscribe to sync
  it." (problems only, unsynced); tapping an item row drills into its item menu; a mission/overlay row is not tappable.
  Room left below for the history section (the sharing step).
- [ ] **Step 1: Failing tests:** the button appears only when syncing; badge colours; opening shows both sections;
  tapping a "Needs fixing" row opens that item's edit menu with Back returning to Activity; empty states.
- [ ] **Step 2–4:** fail, implement, pass.
- [ ] **Step 5: Commit** `feat: Activity button and panel for waiting and refused changes`.

### Task 14: Docs and the on-phone check

**Files:**
- Modify: `map/README.md` (a "Sync (local)" section: run `api` compose, `POWERSYNC_URL` with the LAN IP, test
  subscription), `map/AGENTS.md` (sync layering: `src/lib/sync` engine, `src/features/sync` UI/controller)

- [ ] **Step 1:** write the docs.
- [ ] **Step 2:** full checks in both repos.
- [ ] **Step 3: Commit** (map) `docs: running sync locally`.
- [ ] **Step 4: Hand the user this checklist** (they have no simulator; they run it on their phone):
  1. Signed in, no subscription: nothing syncs, no marks, no Activity button.
  2. Dev menu → Start test subscription: Account shows Team / active until; missions show "Synced" after a moment;
     they appear in the admin.
  3. Airplane mode, move a unit: item card and mission show waiting; Activity badge amber; back online → synced.
  4. Sign in on a second phone (or after Fresh install) with the same account + subscription: the missions download.
  5. Let the 10 minutes run out: syncing stops, everything stays, edits show waiting; start another test subscription
     → they upload.
  6. Make an item name of 257+ characters on a fresh unsynced account, then subscribe: the toast names it and says how
     to fix it; nothing switches until it's shortened.
