# Background Location Sharing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Keep a member's live location going to their team while the device is locked or another app is open, show teammates whether each person is live or in the background, and give the owner a one-press "Stop everyone's location sharing".

**Architecture:** The server's live store gains a per-position `source` and the mission a synced `location_stopped_at`; positions carry the device's `ack_stop` so a stop reaches devices that haven't synced. The app moves "Share location" to a per-mission store readable outside React, and runs an `expo-location` background task that posts fixes to the existing HTTPS endpoint while the open mission's map is in the background.

**Tech Stack:** Django 6 / DRF / Channels / Redis (api), Expo SDK, expo-location + expo-task-manager, zustand, PowerSync, rnmapbox (map).

**Spec:** `docs/superpowers/specs/2026-12-09-background-location-sharing-design.md` (root repo)

## Global Constraints

- One commit per repo per task, `api/` before `map/` for any contract change; no `Co-Authored-By` or other trailer; never push.
- api checks before each commit: `uv run ruff check .`, `uv run ruff format --check .`, `DJANGO_DEBUG=1 uv run python manage.py makemigrations --check --dry-run`, `uv run pytest`.
- map checks before each commit: `npx tsc --noEmit`, `npx expo lint`, `npx jest`. API types only via `npm run gen:api` (never hand-written), except the websocket protocol in `src/features/live/protocol.ts`, which mirrors `api/live/protocol.py` by hand.
- Background rate: GPS `Location.Accuracy.High`, `distanceInterval: 15` (m), keepalive send every `45_000` ms while still. Foreground policy (`send-policy.ts`) unchanged.
- Background sends never call `note_activity`.
- New per-mission sharing defaults **on**.
- User copy says "device", never "phone"; every message says what happened and what to do next. Exact strings:
  - Owner confirm title `Stop everyone's location sharing?`, message `Everyone's location sharing in <Mission> will turn off. They can turn it back on themselves.`, button `Stop sharing`.
  - Member notice: `The mission owner stopped location sharing for everyone.` detail `To share yours again, turn on Your location on this mission's Team screen.`
  - Team row label `Your location`; statuses `Shared, also in the background` / `Shared while the map is open. Allow Always in Settings to share in the background.` (button `Open Settings`) / `Not shared`.
  - Explanation sheet: title `Share in the background`, message `Keep sharing your location when RTAP is in the background, so your team can still see you with your device in your pocket.`, buttons `Continue` / `Not now`.
  - Android notification: title `Sharing your location`, body `With <Mission>. Open RTAP to stop.`
  - iOS Always purpose string: `RTAP shares your location with your mission's team while it runs in the background, so they can still see you with your device in your pocket.`
  - Settings > Location > Team line (replaces the switch): `Location sharing is set for each mission, on its Team screen.`
- Markers: background = today's teammate disc with a hollow centre (centre radius 5 at @1x on the 11/9 disc, the map shows through); today's cone kept on both; stale dimming unchanged and stays hollow when the last position was background.

## Review Focus

1. A device whose clock is wrong turns sharing back on after an owner stop → it must stay on (compare server times only). Test in Task 3 and Task 6.
2. The owner stop reaches a device that is offline at the moment and syncs later → switch off and the notice on next open, once. Test in Task 7.
3. A member turns sharing off in mission A while sharing in mission B → their marker leaves A at once and stays in B. Test in Task 2 and Task 7.
4. The background task outlives its reason (mission stops running, sign-out, account switch, another mission opened) → it stops. Test in Task 10 (pure decision function, every case).
5. An app from before this release (no `source`, no `ack_stop`) → treated as `live`; after an owner stop it is refused like any device that hasn't acknowledged it. Test in Task 1 and Task 3.

---

### Task 1: Position source in the live protocol and store (api)

**Files:**
- Modify: `api/live/protocol.py`, `api/live/store.py`, `api/live/consumers.py`
- Test: `api/live/tests/test_store.py`, `api/live/tests/test_consumer.py`

**Interfaces:**
- Produces: `protocol.SOURCES = ("live", "background")`; `PositionIn.source: str` (default `"live"` when absent); `PositionIn.ack_stop: str | None` (parsed here, used in Task 3); `store.Position.source: str = "live"` (stored in the phone JSON; JSON without it reads as `"live"`); `protocol.member()` adds `"source"`.

- [ ] **Step 1: Write the failing tests**
  - `test_parse_position_source_defaults_live`: `parse('{"type":"position","lat":1,"lon":2,"heading":null,"accuracy":5,"at":1}').source == "live"` and `.ack_stop is None`.
  - `test_parse_position_source_background`: `"source":"background"` parses; `"source":"x"` raises `BadMessage`; `"ackStop":"2026-12-09T10:00:00Z"` gives that string; `"ackStop":5` raises.
  - `test_store_keeps_source`: `put(...)` a `Position(..., source="background")`, then `snapshot()` holds a `Shown` whose position has `source == "background"`; a stored JSON without `source` loads as `"live"`.
  - `test_broadcast_member_has_source`: `protocol.member(...)["source"] == "background"`.
  - `test_socket_position_is_live`: a socket position is stored with `source == "live"` even if the message says `background`.
- [ ] **Step 2: Run** `uv run pytest live -q` — the new tests fail.
- [ ] **Step 3: Implement.** The socket always stores `"live"` (a socket is only open with the map on screen). Update the module docstrings' message lists (`source` on `position` in and out, `ackStop` in).
- [ ] **Step 4: Run** `uv run pytest live -q` — pass.
- [ ] **Step 5: Commit** `Live positions carry their source (live or background)`.

### Task 2: HTTPS position endpoint: background, no activity, per-mission clear (api)

**Files:**
- Modify: `api/live/views.py`, `api/live/urls.py` (if needed), `api/live/serializers.py` (or wherever `PositionSerializer` lives)
- Test: `api/live/tests/test_views.py`

**Interfaces:**
- Consumes: Task 1 `source`.
- Produces: `POST /api/v1/missions/{id}/position/` accepts `source` (`live`|`background`, default `live`) and `ack_stop` (string or null); `DELETE /api/v1/missions/{id}/position/` → 204, clears the calling session's position in that mission only (`store.stop(mission, public_id, session, now)` + broadcast), 404 when not a member, 503 `live_unavailable`. The existing `DELETE /api/v1/live/position/` stays (sign-out uses it).

- [ ] **Step 1: Write the failing tests**
  - `test_background_post_does_not_note_activity`: patch `live.views.note_activity`; a `source: "background"` post → 204 and not called; a `live` post → called once.
  - `test_background_post_stored_as_background`: the broadcast `position` has `source == "background"`.
  - `test_delete_mission_position_clears_only_that_mission`: same session shares in A and B; `DELETE /missions/A/position/` → 204; A's snapshot has no entry for the user, B's still has it; a `gone` broadcast for A only.
  - `test_delete_mission_position_not_member_404`.
- [ ] **Step 2: Run** — fail.
- [ ] **Step 3: Implement.** Schema (`extend_schema`) documents both fields and the new DELETE.
- [ ] **Step 4: Run** `uv run pytest live -q` — pass; `uv run python manage.py spectacular --validate --fail-on-warn` shows no new warnings.
- [ ] **Step 5: Commit** `Position endpoint: background source skips activity; per-mission clear`.

### Task 3: Owner's stop: `location_stopped_at`, endpoint, wipe and refusal (api)

**Files:**
- Modify: `api/missions/models.py` (+ migration `0021_location_stopped_at.py`), `api/missions/sharing.py`, `api/missions/views/sharing.py`, `api/missions/urls.py`, `api/missions/serializers.py` (`MissionSharingSerializer` gains the field), `api/powersync/sync-config.yaml` (add `location_stopped_at` to the missions SELECT), `api/live/hooks.py`, `api/live/access.py`, `api/live/consumers.py`, `api/live/views.py`, `api/live/protocol.py`
- Test: `api/missions/tests/test_sharing_lifecycle.py`, `api/missions/tests/test_sync_config.py`, `api/live/tests/test_hooks.py`, `api/live/tests/test_views.py`, `api/live/tests/test_consumer.py`

**Interfaces:**
- Produces:
  - `Mission.location_stopped_at = DateTimeField(null=True, blank=True)`, synced.
  - `sharing.stop_locations(host, mission_id) -> Mission`: owner only (`not_mission_owner`), sets `location_stopped_at = now` whether or not running, then `live_hooks.locations_stopped(mission.pk, stopped_at)` on commit.
  - `POST /api/v1/missions/{id}/stop-locations/` → 200 `MissionSharingSerializer`.
  - `live.hooks.locations_stopped(mission_id, stopped_at)`: `clear_member` for every person, broadcasting each `Gone`, then sends every open phone on the mission `{"type": "location_stopped", "at": <ISO>}` (no close).
  - `live.access.stop_acknowledged(mission, ack_stop: str | None) -> bool`: true when `mission.location_stopped_at is None`, or `ack_stop` parses (ISO 8601, `parse_datetime`) to a time `>= location_stopped_at`. Unparseable = not acknowledged.
  - Refusal: HTTPS 409 `{"code": "location_stopped", "message": "...", "stopped_at": "<ISO>"}`; socket: send `location_stopped` message and drop the position (stays connected). New `protocol.LOCATION_STOPPED = "location_stopped"`.
  - The consumer reads `location_stopped_at` at connect and on every recheck (keep it on the grant).

- [ ] **Step 1: Write the failing tests**
  - `test_stop_locations_owner_only` (member → 403 `not_mission_owner`), `test_stop_locations_sets_time_and_returns_it`.
  - `test_stop_locations_wipes_positions_and_tells_phones`: two members sharing; after the call the snapshot is empty, `gone` broadcast per person, open sockets receive `location_stopped` with `at`, and stay open.
  - `test_post_without_ack_refused_after_stop`: 409 `location_stopped` with `stopped_at`; `ack_stop` equal to it → 204; an earlier one → 409.
  - `test_socket_position_without_ack_after_stop`: gets `location_stopped`, nothing stored; with the ack → stored.
  - `test_sync_config_has_location_stopped_at`.
- [ ] **Step 2: Run** — fail.
- [ ] **Step 3: Implement** (migration additive; `makemigrations --check` clean).
- [ ] **Step 4: Run** full `uv run pytest` — pass.
- [ ] **Step 5: Commit** `Owner's stop for everyone's location sharing: synced stop time, wipe, refusal until acknowledged`.

### Task 4: Wipe positions when a mission stops running (api)

**Files:**
- Modify: `api/missions/sharing.py` (`end_mission`, `end_idle_missions`), `api/live/hooks.py`, `api/live/views.py`, `api/live/access.py`
- Test: `api/missions/tests/test_sharing_lifecycle.py`, `api/live/tests/test_views.py`

**Interfaces:**
- Produces: `live.hooks.mission_stopped(mission_id)`: `clear_mission` + close phones with `MISSION_NOT_RUNNING` (after commit). Called by `end_mission` when it sets `ended_at`, and by `end_idle_missions` for each mission it ends. Lazy: a `PositionView.post` or socket connect refused with `mission_not_running` calls `store.clear_mission(mission)` before answering.

- [ ] **Step 1: Write the failing tests**: `test_end_mission_wipes_positions`, `test_end_idle_missions_wipes_positions`, `test_post_to_stopped_mission_wipes_lazily` (runs_until in the past, positions present → 409 and snapshot empty).
- [ ] **Step 2: Run** — fail. **Step 3: Implement.** **Step 4: Run** full suite — pass.
- [ ] **Step 5: Commit** `Positions are wiped when a mission stops running`.

### Task 5: App contract: types, protocol, synced column, teammate source (map)

**Files:**
- Modify: `map/src/lib/api/schema.d.ts` (generated: `npm run gen:api` against the local server), `map/src/features/live/protocol.ts`, `map/src/lib/db/schema.ts` (missions `location_stopped_at: column.text`, and in `SERVER_OWNED_COLUMNS`), `map/src/stores/teammates.ts`, `map/src/features/sharing/mission-run.ts` (`MissionRun.locationStoppedAt: number | null` via `parseServerTime`)
- Test: `map/src/features/live/protocol.test.ts`, `map/src/stores/teammates.test.ts`, `map/src/lib/db/db.test.ts`

**Interfaces:**
- Produces: `ServerMember.source: 'live' | 'background'` (missing → `'live'` when parsed); `ServerMessage` adds `{ type: 'location_stopped'; at: string }`; `ClientMessage` position adds `source: 'live'; ackStop: string | null`; `Teammate.source`; `MissionRun.locationStoppedAt`.

- [ ] **Step 1: Failing tests** for parsing `source` (absent → live), `location_stopped`, `Teammate.source` from a member, and the new column round-trip.
- [ ] **Step 2–4:** run, implement, run.
- [ ] **Step 5: Commit** `Live protocol: position source, owner stop message; synced location_stopped_at`.

### Task 6: Per-mission location sharing store (map)

**Files:**
- Create: `map/src/stores/location-sharing.ts`, `map/src/stores/location-sharing.test.ts`
- Modify: `map/src/stores/settings.ts` (drop `shareLocation`; keep reading it once for the migration)

**Interfaces:**
- Produces (zustand, persisted with the same storage as settings, usable via `getState()` outside React):
  - `type MissionSharing = { on: boolean; ackStop: string | null; lastStop: string | null }` (`lastStop`: the newest stop time seen, from sync, a socket message or a 409)
  - state `byMission: Record<string, MissionSharing>`, `legacyOffBefore: number | null` (ms; set by migration when the old `shareLocation` was `false`).
  - `sharingOn(missionId: string, missionCreatedAtMs: number): boolean` — the entry's `on`; no entry → `false` if `legacyOffBefore !== null && missionCreatedAtMs < legacyOffBefore`, else `true`.
  - `setMissionSharing(missionId: string, on: boolean, knownStop: string | null): void` — turning on records `ackStop = latest(knownStop, entry.lastStop, entry.ackStop)`.
  - `noteStop(missionId: string, stoppedAt: string): boolean` — if `stoppedAt` is later than the entry's `ackStop` (or there's none) and sharing is on: set `on = false`, keep `ackStop` unchanged, return `true` (caller shows the notice). Always remembers `stoppedAt` as `lastStop` so the next turn-on acknowledges it. Idempotent: the same `stoppedAt` again returns `false`.
  - Comparisons are on parsed server times (`parseServerTime`), never `Date.now()`.

- [ ] **Step 1: Failing tests:** default on; legacy-off applies only to missions created before the migration; `noteStop` turns off once and returns true once; turning on after a stop then `noteStop` with the same time → stays on (Review Focus 1, with `Date.now` mocked to a year earlier); a newer stop turns off again.
- [ ] **Step 2–4:** run, implement, run.
- [ ] **Step 5: Commit** `Location sharing per mission, on by default`.

### Task 7: Live hook and settings use the per-mission switch (map)

**Files:**
- Modify: `map/src/features/live/use-live-locations.ts`, `map/src/features/live/sharing-switch.ts`, `map/src/features/live/use-live-delete-retry.ts`, `map/src/features/location/LocationSettings.tsx`, `map/src/features/live/messages.ts`
- Create: `map/src/features/live/use-owner-stop.ts` (+ test)
- Test: `use-live-locations.test.tsx`, `use-owner-stop.test.tsx`, `LocationSettings.test.tsx`

**Interfaces:**
- Consumes: Task 5, Task 6.
- Produces:
  - Sending gated by `sharingOn(missionId, createdAt)`; socket positions send `source: 'live'` and the entry's `ackStop`.
  - `setSharing(missionId, on)` in `sharing-switch.ts`: off → `DELETE /missions/{id}/position/`, retried with the existing backoff, pending per mission (`liveClearPending: string[]` replaces `liveDeletePending`).
  - `useOwnerStop(missionId)`: watches `MissionRun.locationStoppedAt` and `location_stopped` socket messages / 409 `location_stopped`; on `noteStop(...) === true` shows the toast (`info`, member notice strings from Global Constraints).
  - Settings > Location > Team shows the one line instead of the switch.

- [ ] **Step 1: Failing tests:** sending off in A only stops A (Review Focus 3); stop time synced while offline → toast on next mount, once (Review Focus 2); `location_stopped` message → switch off and toast; Settings shows the line, no switch.
- [ ] **Step 2–4.** **Step 5: Commit** `Live sharing follows each mission's switch; owner stop notice`.

### Task 8: Hollow marker for background teammates (map)

**Files:**
- Modify: `map/scripts/build-map-images.ts` (new `teammate-hollow` at @1x/@2x/@3x), `map/src/features/map/images/map-images.ts`, `map/src/features/map/layers/teammate-features.ts` (property `background: boolean`), `map/src/features/map/layers/styles.ts` (`iconImage: ['case', ['get','background'], 'teammate-hollow', 'teammate']`)
- Test: `teammate-features.test.ts`, `map-images.test.ts`

- [ ] **Step 1: Failing tests:** a `background` teammate's feature has `background: true`; stale keeps it; the image list includes `teammate-hollow`.
- [ ] **Step 2–4** (regenerate images with the script). **Step 5: Commit** `Background teammates show a hollow marker`.

### Task 9: Tokens readable on a locked device (map)

**Files:** Modify `map/src/lib/api/tokens.ts`; Test `tokens.test.ts`
**Interfaces:** every `setItemAsync` passes `{ keychainAccessible: SecureStore.AFTER_FIRST_UNLOCK }`; `migrateTokenAccessibility()` (called once at start-up) re-saves existing tokens with it, recorded by a flag so it runs once.

- [ ] Steps 1–5 (tests: options passed; migration re-saves once). Commit `Tokens readable after first unlock, for background sharing`.

### Task 10: Background location task (map)

**Files:**
- Modify: `map/app.json` (`expo-location` plugin: `isIosBackgroundLocationEnabled: true`, `isAndroidBackgroundLocationEnabled: true`, `isAndroidForegroundServiceEnabled: true`, `locationAlwaysAndWhenInUsePermission: <iOS string>`), `map/package.json` (`npx expo install expo-task-manager`)
- Create: `map/src/features/live/background/decide.ts` (+ test), `map/src/features/live/background/task.ts`, `map/src/features/live/background/controller.ts` (+ test); register the task at module scope from `map/src/app/_layout.tsx` (import for side effect)
- Modify: `map/src/features/live/use-live-locations.ts` (hand over on AppState change)

**Interfaces:**
- `type BackgroundInputs = { signedIn: boolean; accountId: string | null; missionId: string | null; role: 'owner'|'member'|'local'|null; running: boolean; sharingOn: boolean; permission: 'always'|'whenInUse'|'denied'; mapOpen: boolean; appState: 'active'|'background'|'inactive' }`
- `shouldRunInBackground(i: BackgroundInputs): boolean` — true only when signed in, member or owner, running, sharing on, permission `always`, the map open and the app in the background.
- `controller.sync(i: BackgroundInputs)`: starts `Location.startLocationUpdatesAsync(TASK, { accuracy: High, distanceInterval: 15, deferredUpdatesInterval: 0, pausesUpdatesAutomatically: false, showsBackgroundLocationIndicator: true, foregroundService: { notificationTitle, notificationBody } })` or stops it; persists `{ missionId, accountId, ackStop }` for the task.
- `task.ts`: on each batch, takes the newest fix; sends when moved ≥15 m since the last send or ≥45 s passed (keepalive timer via the location callback plus `timeInterval: 45_000` on Android); `POST /missions/{id}/position/` with `source: 'background'`, heading = `coords.heading` when `speed > 0.5` else `null`; on 404, 409 `mission_not_running` / `location_stopped` (records `noteStop`), or a 401 the refresh can't fix → stop updates.
- Swipe-away: Android `killServiceOnDestroy: true` to match iOS.

- [ ] **Step 1: Failing tests:** `shouldRunInBackground` table covering every input (Review Focus 4); controller starts/stops on input changes; task stops on each refusal code; send cadence (15 m / 45 s).
- [ ] **Step 2–4.** **Step 5: Commit** `Share location in the background with expo-location`.

### Task 11: Team screen "Your location" row and the permission flow (map)

**Files:**
- Modify: `map/src/features/sharing/TeamScreen.tsx`
- Create: `map/src/app/team/background/[missionId].tsx` (formSheet route), `map/src/features/live/background/BackgroundExplainSheet.tsx` (+ test), `map/src/features/live/background/permission.ts` (+ test)
- Test: `TeamScreen.test.tsx`

**Interfaces:**
- `backgroundPermission(): Promise<'always'|'whenInUse'|'denied'>`; `askForAlways(): Promise<void>` (iOS `requestBackgroundPermissionsAsync`; Android 11+ `Linking.openSettings()`).
- Prompt once: a persisted `askedForAlways` flag; shown when a running shared mission's map is open, its switch on, permission `whenInUse`.
- Row shown once the mission is shared: switch + one of the three statuses (+ `Open Settings`).

- [ ] Steps 1–5 (tests: statuses per permission; prompt shown once; row hidden for an unshared mission). Commit `Team screen: your location switch and background permission`.

### Task 12: Owner's "Stop everyone's location sharing" in the app (map)

**Files:** Modify `map/src/features/sharing/TeamScreen.tsx`, `map/src/features/sharing/TeamConfirmSheet.tsx` (kind `stop_locations`), `map/src/app/team/confirm/[missionId].tsx` (`KINDS`), `map/src/features/sharing/messages.ts`; Test `TeamConfirmSheet.test.tsx`, `TeamScreen.test.tsx`
**Interfaces:** owner-only button with the other owner actions → confirm → `POST /missions/{id}/stop-locations/`; failures through `sharingMessage`.

- [ ] Steps 1–5. Commit `Team: owner stops everyone's location sharing`.

### Task 13: About section, copy list and release checks

**Files:** Modify `map/src/features/about/AboutScreen.tsx` (contents entry `{ id: 'locations', title: 'Team locations', summary: 'Who can see you, background sharing and the markers' }` and its section); root `docs/superpowers/specs/2026-11-25-sharing-copy.md` (all strings above), `docs/release-checks.md` (locked-device walk on iOS and Android; denied and While-Using; owner stop reaching a locked device and an offline device; swipe-away stops; markers live/hollow/stale)
- [ ] Map commit `About: team locations`; root commit `docs: background location copy and release checks`.
