# Live Locations Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Members of a shared mission see each other's live positions (callsign and facing arrow) on that mission's
map while it's open, sent over a websocket, with a Share my location switch.

**Architecture:** A new `live` Django app: Django Channels consumer at `/ws/v1/live/`, served by a second App Platform
component from the same image under an ASGI server; Redis holds each phone's last position (15 min expiry) and the
per-person holder, and is the channel layer. The app opens one socket per open shared map, sends throttled GPS fixes,
and draws teammates in a new map layer from an in-memory store.

**Tech Stack:** Django 6, DRF, Django Channels 4, channels-redis, uvicorn, redis-py, fakeredis (tests); Expo / React
Native (built-in `WebSocket`), zustand, Mapbox layers.

**Spec:** `docs/superpowers/specs/2026-11-29-live-locations-design.md`

## Global Constraints

- Branches: `feat/live-locations` in `api/` and `map/`, each created from that repo's `feat/mission-identity`. One
  commit per repo per change, backend first. Never push. No `Co-Authored-By` or any trailer in commits.
- API checks before any task is done: `uv run ruff check .`, `uv run ruff format --check .`,
  `uv run python manage.py makemigrations --check --dry-run`, `uv run pytest`.
- App checks before any task is done: `npm run typecheck`, `npm run lint`, `npm test` (check the exit code; never
  chain the commit with `;`). Don't run prettier. API types only via `npm run gen:api`.
- Positions never reach Postgres or PowerSync. Redis only, each phone's position expiring 15 minutes after its last
  update.
- Only active members (`active_membership`) with an active subscription (`active_subscription`) send or receive.
- Rates: the server ignores more than one position per second per phone. The app sends at most every 2 s, when moved
  ≥ 5 m or turned ≥ 10°, and at least every 15 s while still.
- One person, one marker: the first phone to share holds it; handover when the holder stops, closes, signs out or is
  silent for 60 s; a returning phone doesn't take it back; `gone` only when none of the person's phones has a position.
- Stale: a teammate older than 60 s is dimmed with its age. Gone after 15 minutes.
- `LIVE_LOCATIONS_ENABLED` setting: off by default, on in `docker-compose.yml`. Off: the socket closes
  `live_unavailable`, HTTPS endpoints answer 503 `live_unavailable`, `/me/` reports `live_locations: false`, and the app
  shows no switch and connects to nothing.
- Copy (exact): setting `Share my location`, under it `Your team sees where you are while you have a shared mission
  open.`; ages `<N> s ago`, `<N> min ago`, `<N> h ago`.
- Teammate markers: callsign label in the readout outline style (1 px outline, no dark backing); drawn above map items,
  below your own position and the crosshair; follow the symbol and label size settings; tapping does nothing.

## Review Focus

1. The app goes to the background and comes back: the socket closes, and on reconnect the snapshot **replaces** the
   teammates shown (no duplicates, nobody left over who went while away).
2. Phones with wrong clocks: a teammate's age must not come out negative or hours off. Ages are measured on the
   receiving phone from `ageMs` the server sends, never by comparing two phones' clocks.
3. Switching sharing off then on quickly, or off while offline then on again before reconnecting: the pending delete
   runs before the new position, so the new position isn't wiped.
4. Opening a different mission, signing out, or switching accounts: no teammate from the previous mission or account
   stays on the map.
5. Being removed from the mission or the subscription ending while the map is open: teammates disappear and the app
   doesn't reconnect in a loop.

---

## API (`api/`)

### Task 1: Live app, settings, ASGI routing and local services

**Files:**
- Create: `live/__init__.py`, `live/apps.py`, `live/routing.py`, `live/tests/__init__.py`, `live/tests/test_setup.py`
- Modify: `pyproject.toml`, `uv.lock`, `config/settings.py`, `config/asgi.py`, `docker-compose.yml`,
  `accounts/serializers.py` (`UserSerializer`), `accounts/tests/test_me.py`

**Interfaces:**
- Produces: `settings.LIVE_LOCATIONS_ENABLED: bool` (env `LIVE_LOCATIONS_ENABLED`, default `false`);
  `settings.REDIS_URL: str | None` (env `REDIS_URL`); `CHANNEL_LAYERS` (channels-redis when `REDIS_URL` is set, else
  `channels.layers.InMemoryChannelLayer`); `live.routing.websocket_urlpatterns` with `ws/v1/live/`; `config.asgi.application`
  (a `ProtocolTypeRouter`: `http` → Django, `websocket` → `AllowedHostsOriginValidator(URLRouter(...))`);
  `UserSerializer` field `live_locations: bool` (read-only, = the setting).

- [ ] **Step 1:** `git checkout feat/mission-identity && git checkout -b feat/live-locations`. Add runtime deps
  `channels`, `channels-redis`, `redis`, `uvicorn[standard]`; dev deps `fakeredis`, `pytest-asyncio`. Add `channels` and `live` to `INSTALLED_APPS` (uvicorn serves
  ASGI, so not `daphne`).
- [ ] **Step 2: Failing tests** in `live/tests/test_setup.py` and `accounts/tests/test_me.py`:
  - `test_me_reports_live_locations_setting` (`override_settings(LIVE_LOCATIONS_ENABLED=True)` → `live_locations is True`;
    default → `False`).
  - `test_asgi_routes_live_websocket`: `WebsocketCommunicator(application, "/ws/v1/live/?mission=<uuid>")` connects
    (accept happens before auth; see Task 3) — for now a stub consumer that accepts then closes `live_unavailable`
    (code 4005) when the setting is off.
- [ ] **Step 3:** Run `uv run pytest live accounts/tests/test_me.py` → FAIL.
- [ ] **Step 4:** Implement settings, `asgi.py`, routing with a placeholder consumer (replaced in Task 3), the
  serializer field. `docker-compose.yml`: add `redis` (`redis:7`), set `REDIS_URL: redis://redis:6379/0` and
  `LIVE_LOCATIONS_ENABLED: "true"` on `web`, and a `live` service from the same build running
  `uvicorn config.asgi:application --host 0.0.0.0 --port 8081` on port `8081:8081`, depending on `db` and `redis`.
- [ ] **Step 5:** Run the API checks → PASS. Commit `feat(live): live app, ASGI routing, Redis and the live setting`.

### Task 2: Position store with the holder rule

**Files:**
- Create: `live/store.py`, `live/tests/test_store.py`

**Interfaces:**
- Consumes: `settings.REDIS_URL` (tests pass a `fakeredis.FakeRedis` client).
- Produces (all sync; `now_ms` injected for tests):
  - `@dataclass(frozen=True) Position(lat: float, lon: float, heading: float | None, accuracy: float, at: int, received_ms: int)`
  - `@dataclass(frozen=True) Shown(public_id: str, position: Position)` and `Gone(public_id: str)`;
    `Change = Shown | Gone`
  - `class LiveStore(client)` with:
    - `put(mission_id: str, public_id: str, session_id: str, position: Position, now_ms: int) -> Change | None`:
      stores the phone's position (TTL 900 s); returns `Shown` when this phone is (or just became) the holder, else
      `None`. Returns `None` and stores nothing when the phone's last stored `received_ms` is under 1000 ms ago, or the
      new `at` is older than its stored `at`.
    - `stop(mission_id, public_id, session_id, now_ms) -> Change | None`: deletes that phone's position; if it was the
      holder, hands over (→ `Shown` of the freshest other phone updated within 60 s) or `Gone`.
    - `clear_member(mission_id, public_id) -> Change | None`: every phone of that person in that mission → `Gone`
      if anything was shown.
    - `clear_session(session_id) -> list[tuple[str, Change]]`: that phone in every mission it shared in, with each
      mission's resulting change.
    - `clear_mission(mission_id) -> None`.
    - `snapshot(mission_id, now_ms) -> list[Shown]`: each person's holder position.
    - `sweep(mission_id, now_ms) -> list[Change]`: holders silent ≥ 60 s hand over (or stay shown if no fresher
      phone); people whose phones have all expired → `Gone`. Each state change is reported once even when several
      consumers sweep at the same time.
  - Holder election and handover are atomic (a Lua script or `WATCH`/`MULTI`); key layout is the builder's choice.
- [ ] **Step 1: Failing tests** (fakeredis), one per behaviour:
  - `test_first_phone_holds`, `test_second_phone_stored_not_shown`, `test_returning_phone_does_not_take_back`
  - `test_stop_holder_hands_over_to_fresh_other`, `test_stop_holder_without_fresh_other_is_gone`,
    `test_stop_non_holder_changes_nothing`
  - `test_silent_holder_hands_over_after_60s` (sweep at +59 999 ms → `[]`; +60 000 → `[Shown(other)]`)
  - `test_expired_after_15_minutes_is_gone_once` (two sweeps → one `Gone`)
  - `test_rate_limit_one_per_second`, `test_older_at_ignored`
  - `test_two_phones_put_at_once_one_holder` (threads, same instant)
  - `test_clear_session_spans_missions`, `test_clear_member`, `test_snapshot_lists_holders_only`
- [ ] **Step 2:** `uv run pytest live/tests/test_store.py` → FAIL. **Step 3:** implement. **Step 4:** API checks → PASS.
- [ ] **Step 5:** Commit `feat(live): Redis position store with one holder per person`.

### Task 3: The live consumer and its protocol

**Files:**
- Create: `live/access.py`, `live/consumers.py`, `live/protocol.py`, `live/tests/test_consumer.py`, `live/tests/conftest.py`
- Modify: `live/routing.py`

**Interfaces:**
- Consumes: `LiveStore` (Task 2); `accounts.tokens.decode`, `accounts.sessions.user_can_use_sessions`,
  `missions.access.active_membership`, `subscriptions.access.active_subscription`.
- Produces:
  - `live.access.check(token: str, mission_id: str) -> Granted | Refused` where `Granted(user, session_id, public_id)`
    and `Refused(reason)`; `recheck(session_id, user_id, mission_id) -> Refused | None`.
  - Close codes (exact): `4001 token_invalid`, `4002 session_revoked`, `4003 not_a_member`,
    `4004 subscription_required`, `4005 live_unavailable`, `4006 auth_timeout`, `4007 bad_message`. The reason string
    is sent as the close reason.
  - Groups: `live.mission.<mission_id>` (positions), `live.session.<session_id>` (to close one phone).
  - Messages in: `{"type":"auth","token"}` (first, within 10 s), `{"type":"position","lat","lon","heading","accuracy","at"}`,
    `{"type":"stop"}`. Validation: lat −90..90, lon −180..180, heading null or 0 ≤ h < 360, accuracy ≥ 0, `at` an int
    not more than 30 s ahead of server time. Invalid → close 4007.
  - Messages out: `{"type":"snapshot","members":[{publicId, lat, lon, heading, accuracy, ageMs}]}`,
    `{"type":"position", publicId, lat, lon, heading, accuracy, ageMs}`, `{"type":"gone","publicId"}`. `ageMs` = server
    now − `received_ms` (0 for a live update). A phone never receives its own person's positions.
  - On disconnect (map closed, app backgrounded, signal lost), the consumer calls `store.stop` for that phone and
    broadcasts the result, so the holder hands over at once rather than after 60 s.
  - Timers per connection: recheck access every 60 s and on each position; `store.sweep` every 10 s, broadcasting its
    changes to the mission group.
- [ ] **Step 1: Failing tests** (`WebsocketCommunicator`, in-memory channel layer, fakeredis store fixture):
  `test_no_auth_within_10s_closes_4006`, `test_bad_token_4001`, `test_revoked_session_4002`, `test_not_member_4003`,
  `test_no_subscription_4004`, `test_setting_off_4005`, `test_snapshot_on_join_excludes_self`,
  `test_position_reaches_other_member_not_other_mission`, `test_own_second_phone_not_sent_own_positions`,
  `test_stop_sends_gone`, `test_stop_hands_over_to_second_phone`, `test_invalid_position_4007`,
  `test_future_at_rejected`, `test_disconnect_hands_over`, `test_recheck_closes_when_subscription_ends`, `test_sweep_handover_broadcast`.
- [ ] **Step 2:** `uv run pytest live/tests/test_consumer.py` → FAIL. **Step 3:** implement (store calls via
  `sync_to_async`). **Step 4:** API checks → PASS.
- [ ] **Step 5:** Commit `feat(live): websocket consumer: auth, positions, stop, snapshot, re-checks`.

### Task 4: Ending access clears positions

**Files:**
- Create: `live/hooks.py`, `live/tests/test_hooks.py`
- Modify: `missions/lifecycle.py` (`end_mission`, `remove_member`, `leave_mission`), `accounts/sessions.py`
  (`revoke`, `revoke_all`)

**Interfaces:**
- Produces: `live.hooks.member_left(mission_id, public_id)`, `live.hooks.mission_ended(mission_id)`,
  `live.hooks.sessions_ended(session_ids: list[str])`. Each runs via `transaction.on_commit`, updates the store,
  `group_send`s the resulting `gone`/`position` to `live.mission.<id>`, and closes affected phones through
  `live.session.<id>` (or the member's sessions) with 4003 (`member_left`, `mission_ended`) or 4002 (`sessions_ended`).
  No-ops when the setting is off.
- [ ] **Step 1: Failing tests:** `test_leave_clears_and_closes`, `test_remove_clears_and_closes`,
  `test_force_remove_clears_and_closes`, `test_end_mission_clears_everyone`, `test_sign_out_clears_that_phone_only`,
  `test_password_change_clears_other_phones`, `test_deletion_requested_clears_all_phones`,
  `test_rolled_back_transaction_clears_nothing`.
- [ ] **Step 2:** FAIL. **Step 3:** implement and call the hooks from the lifecycle functions. **Step 4:** API checks
  → PASS (the whole suite: lifecycle code is shared).
- [ ] **Step 5:** Commit `feat(live): leaving, removal, mission deletion and ended sessions clear positions`.

### Task 5: HTTPS endpoints

**Files:**
- Create: `live/views.py`, `live/serializers.py`, `live/urls.py`, `live/tests/test_views.py`
- Modify: `config/urls.py`

**Interfaces:**
- Produces: `POST /api/v1/missions/<uuid:mission_id>/position/` (body as the socket's position message without `type`;
  204; same checks, codes `not_a_member` 404 as other mission endpoints, `subscription_required` 403, 429 over the
  rate, 503 `live_unavailable`), and `DELETE /api/v1/live/position/` (204; clears the calling session via
  `store.clear_session` and broadcasts). Both documented in the OpenAPI schema.
- [ ] **Step 1: Failing tests:** `test_post_position_broadcasts`, `test_post_not_member_404`,
  `test_post_no_subscription_403`, `test_post_rate_limited_429`, `test_delete_clears_this_phone_everywhere`,
  `test_endpoints_503_when_off`.
- [ ] **Step 2:** FAIL. **Step 3:** implement. **Step 4:** API checks → PASS.
- [ ] **Step 5:** Commit `feat(live): HTTPS position and delete endpoints`.

### Task 6: App Platform

**Files:**
- Modify: `.do/app.yaml`
- Create: `docs/superpowers/notes/2026-11-29-live-locations-production.md`

- [ ] **Step 1:** Add a `live` service component (same `Dockerfile`, `run_command`
  `uvicorn config.asgi:application --host 0.0.0.0 --port ${PORT:-8080}`, route `/ws`, health check TCP), a managed
  Redis/Valkey database, `REDIS_URL` on `web`, `live` and the jobs, and `LIVE_LOCATIONS_ENABLED: "false"`.
- [ ] **Step 2:** The note: what to create, the env vars, that the setting stays false until the Privacy update is
  published, and how to check (`wss://<host>/ws/v1/live/?mission=…` refuses with 4001 for a bad token).
- [ ] **Step 3:** API checks → PASS. Commit `chore(live): App Platform live component and Redis`.

---

## App (`map/`)

### Task 7: API types, the setting and the switch

**Files:**
- Modify: `src/lib/api/schema.d.ts` (generated), `src/stores/settings.ts`, `src/features/location/LocationSettings.tsx`,
  tests beside them; `docs/superpowers/specs/2026-11-25-sharing-copy.md` (root repo, separate commit)

**Interfaces:**
- Produces: settings `shareLocation: boolean` (default `true`) with `setShareLocation(on: boolean)`, and
  `liveDeletePending: boolean` (default `false`) with `setLiveDeletePending(v: boolean)`; both persisted (pick +
  partialize like `keyboardSuggestions`). `LIVE_SWITCH_LABEL = 'Share my location'`,
  `LIVE_SWITCH_HINT = 'Your team sees where you are while you have a shared mission open.'` in
  `src/features/live/messages.ts`.
- [ ] **Step 1:** `git checkout feat/mission-identity && git checkout -b feat/live-locations`; with the API running,
  `npm run gen:api` (adds `live_locations` and the two endpoints).
- [ ] **Step 2: Failing tests:** settings default/persist/restore for both fields; Location group shows the switch
  with the exact label and hint only when signed in and `user.live_locations` is true; toggling calls
  `setShareLocation`.
- [ ] **Step 3:** FAIL. **Step 4:** implement. **Step 5:** app checks → PASS. Commit
  `feat(live): Share my location setting`. Root: add the copy lines to the sharing copy doc, commit
  `docs: sharing copy: live locations`.

### Task 8: Protocol, socket client and teammates store

**Files:**
- Create: `src/features/live/protocol.ts`, `src/features/live/live-socket.ts`, `src/stores/teammates.ts`, tests beside
  them

**Interfaces:**
- Consumes: `getApiUrl()` (`src/lib/api/config.ts`), `loadTokens()`, `refreshOnce()`.
- Produces:
  - `parseServerMessage(raw: string): ServerMessage | null` (types mirror Task 3's messages out); `CloseReason` union of
    the Task 3 reasons and `closeReasonOf(code: number): CloseReason | null`.
  - `liveUrl(apiUrl: string, missionId: string): string` (`http`→`ws`, `https`→`wss`, path `/ws/v1/live/?mission=`).
  - `openLiveSocket({ missionId, onMessage, onFinalClose }): LiveSocket` with `send(msg: ClientMessage): boolean`,
    `close(): void`. It authenticates first; reconnects with backoff (1, 2, 5, 10, 30 s) on drops; on 4001 refreshes
    once and retries, then gives up; on 4002, 4003, 4004, 4005 calls `onFinalClose(reason)` and doesn't retry.
  - `useTeammates` store: `{ byPublicId: Record<string, Teammate>, missionId: string | null, replace(missionId,
    members, nowMs), upsert(missionId, p, nowMs), remove(publicId), clear() }`, where
    `Teammate = { publicId, lat, lon, heading: number | null, accuracy, seenAtMs }` and `seenAtMs = nowMs − ageMs`
    (local clock). Updates for a `missionId` other than the store's are ignored.
- [ ] **Step 1: Failing tests:** parse rejects malformed and unknown messages; `liveUrl` both schemes; socket sends
  auth first, reconnects on drop with the backoff, refreshes once on 4001, stops on 4003/4004; store: snapshot replaces
  (Review Focus 1), `ageMs` sets `seenAtMs` from the local clock (Review Focus 2), other-mission updates ignored and
  `clear` empties (Review Focus 4). Use a fake `WebSocket` class.
- [ ] **Step 2:** FAIL. **Step 3:** implement. **Step 4:** app checks → PASS. **Step 5:** Commit
  `feat(live): live socket client and teammates store`.

### Task 9: When to connect and what to send

**Files:**
- Create: `src/features/live/send-policy.ts`, `src/features/live/use-live-locations.ts`, tests beside them
- Modify: `src/features/map/MissionMap.tsx` (call `useLiveLocations(missionId)` beside `useSelfLocation()`)

**Interfaces:**
- Consumes: Tasks 7–8; `useMissionAccess(missionId)` (role, `viewOnly`), `useCommandContext().synced`, `useLapsed()`,
  `useAccount` (`user.live_locations`, `public_id`), `usePresence` (`selfPosition` with `manual`, `selfHeading`),
  `AppState`, `useIsFocused`, `api.DELETE('/api/v1/live/position/')`.
- Produces: `shouldSend(last: SentFix | null, next: { lat, lon, heading, at }, nowMs): boolean` (rules from Global
  Constraints: ≥ 2000 ms since last and (≥ 5 m or heading change ≥ 10°), or ≥ 15 000 ms since last, or no last).
  `useLiveLocations(missionId: string): void`.
- Connects only when all hold: `user.live_locations`, `ctx.synced`, role `owner` or `member`, not lapsed, the map
  focused, the app active. Closes and `useTeammates.clear()` when any stops holding, on mission change, sign out or
  account switch, and on `onFinalClose`.
- Sends: on each new `selfPosition` that isn't `manual`, when `shareLocation` is on and `shouldSend` says so; heading
  from `selfHeading`. Switch off → `send({type:'stop'})` if open, set `liveDeletePending`, call DELETE; clear the flag
  on 204. While the flag is set, nothing is sent; on reconnect or coming back online the DELETE runs first. Switch on →
  send the current fix at once (after any pending DELETE succeeds).
- [ ] **Step 1: Failing tests:** `shouldSend` table (first fix; 1999 ms; 2 s + 4 m; 2 s + 5 m; 2 s + 10° turn;
  15 s still); hook: no socket for local, departing, lapsed, signed-out or `live_locations: false`; closes on
  background and reopens on active; manual position never sent; off sends stop + DELETE; off while offline then on
  runs DELETE before the first position (Review Focus 3); final close `not_a_member` clears teammates and doesn't
  reopen (Review Focus 5); mission change clears teammates (Review Focus 4).
- [ ] **Step 2:** FAIL. **Step 3:** implement. **Step 4:** app checks → PASS. **Step 5:** Commit
  `feat(live): share position from the open shared map`.

### Task 10: Teammates on the map

**Files:**
- Create: `src/features/map/layers/TeammatesLayer.tsx`, `src/features/live/age.ts`, tests beside them
- Modify: `src/features/map/MissionMap.tsx` (render `<TeammatesLayer missionId={missionId} />` immediately before
  `<SelfLayer …/>`)

**Interfaces:**
- Consumes: `useTeammates`; the mission's members from `observeMissionAccess` (label = the callsign Team shows for that
  member: see `PersonRow` in `src/features/sharing/ui/team-parts.tsx`); settings symbol size and label size.
- Produces: `formatAge(ms: number): string` → `'<N> s ago'` under 60 s, `'<N> min ago'` under 60 min, else
  `'<N> h ago'` (floored). `TeammatesLayer` re-renders ages every 10 s.
- Marker: a dot distinct from your own and from unit symbols, an arrow rotated to `heading` when not null, the
  callsign label in the readout outline style; dimmed with the age line under the callsign when older than 60 s; a
  teammate with no member row (not synced yet) isn't drawn. No press handler. Art and colour are the builder's, readable
  on every basemap and theme.
- [ ] **Step 1: Failing tests:** `formatAge` (0, 59 999, 60 000, 3 599 999, 3 600 000 ms); layer renders one feature per
  teammate with the right label and rotation, no arrow for null heading, stale ones dimmed with the age text, unknown
  member skipped.
- [ ] **Step 2:** FAIL. **Step 3:** implement. **Step 4:** app checks → PASS. **Step 5:** Commit
  `feat(live): teammates on the map`.

### Task 11: Release checks

**Files:**
- Modify: `docs/release-checks.md` (root repo)

- [ ] **Step 1:** Add a **Live locations** section (two phones): teammate appears and moves within seconds; heading
  arrow turns with them; closing the app dims them after 60 s with the age, and they're gone after 15 min; Share my
  location off makes you vanish at once (also when off the map, and when turned off offline once back online);
  one account on two phones shows one marker and hands over 60 s after the holder stops; removal, leaving and a lapsed
  subscription make positions vanish; the switch is hidden when the server has live locations off. Tag each as in the
  file (most are Hand; the off/hidden ones E2E + API).
- [ ] **Step 2:** Commit `docs: release checks: live locations`.
