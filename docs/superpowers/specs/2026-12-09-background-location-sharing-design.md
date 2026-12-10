# Background location sharing: design

Status: draft for approval, 2026-12-09. Spans `api/` and `map/` (one commit per repo per step, backend first).

## Intent

Teammates move tactically with their device in a pocket. Today their live location stops the moment the app leaves
the screen: the live socket closes in the background (`map/src/features/live/use-live-locations.ts`) and the marker
goes stale. The next big release should keep a member's location going to their team while the device is locked or
another app is open, show the team whether each person is looking at the map or sharing from the background, and give
the mission owner a one-press way to turn everyone's sharing off after an operation.

## Goals

1. **Automatic background sharing.** While a running shared mission is open and the member's location sharing for
   that mission is on, locking the device or leaving the app keeps sharing. No extra button.
2. **Accuracy 10–30 m in the background**, with the direction of travel.
3. **Teammates see the state.** Live (looking at the map) vs background vs stale, on the marker itself.
4. **Per-mission sharing switch**, on by default for every mission.
5. **Owner's "Stop everyone's location sharing"**: a one-shot trigger that turns every member's switch off on their
   own device, with a message. Not a lock: anyone can turn theirs back on.
6. **Ending a mission wipes positions at once** (today they sit on the server up to 24 h).
7. **About gets a "Team locations" section** explaining all of this.

## Non-goals

- Sharing after the user swipes the app away (iOS ends location updates then; Android is stopped to match).
- Motion detection or other battery smarts beyond the send rates below (possible later with approach 2).
- An offline queue of positions: an old position is worth little; only the latest matters.
- Any change to who may see live locations (members of a running mission, as today) or to the 24 h position TTL.
- Real purchases or anything about plans.

## Anti-goals (failure even if it "works")

- Location shared without the member knowing: the system indicators (Android notification, iOS blue indicator) must
  show whenever background sharing runs, and the switch must be visible on the Team screen.
- Background sharing that outlives the mission's run, the member's switch, the owner's stop, sign-out or an account
  switch.
- Nagging: a member who refuses "Always" is asked once with an explanation, then left with foreground sharing and a
  one-line note.
- A flash of the wrong state (see the project's no-flash rule): markers, the switch and the status line only ever
  show what's true.
- A store rejection caused by vague permission copy: purpose strings and the explanation screen must say plainly why
  "Always" is needed.

## Constraints

- Expo SDK app with dev / preview / production variants (`map/app.config.ts`); this needs a **new native build**
  (no OTA to existing installs).
- `expo-location` is already used; `app.json` currently sets `locationAlwaysAndWhenInUsePermission` and
  `locationAlwaysPermission` to `false`.
- Sign-in tokens are in `expo-secure-store` with the default keychain accessibility (readable only while unlocked on
  iOS). Access tokens last `AUTH_ACCESS_TOKEN_MINUTES`; the background task must be able to refresh.
- The API owns the contract: protocol and serializer changes land in `api/` first, then generated types in `map/`.
- Live locations are off in production until the pending Privacy update; that update must now also cover background
  location (and the App Store privacy label / Play data-safety form).
- All user-facing copy says "device", never "phone"; every message says what happened and what to do next; copy goes
  in the sharing copy list (`docs/superpowers/specs/2026-11-25-sharing-copy.md`) and checks in
  `docs/release-checks.md`.
- Sheets use the app's formSheet routes; non-map screens use the standard page header.

## Approaches considered

1. **Expo's background location (`expo-location` `startLocationUpdatesAsync` + `expo-task-manager`)**: free, in the
   Expo stack, its config plugin sets up the iOS background mode and Android foreground service. No motion detection;
   some Android makers may need a battery-optimisation exemption. **Chosen.**
2. **Transistor `react-native-background-geolocation`**: motion detection (better battery), proven on aggressive
   Android makers, its own HTTP layer. Paid licence for Android release builds, a large dependency, an offline queue
   that doesn't suit live positions. Kept as the fallback if battery or Android reliability disappoints on devices;
   switching engines wouldn't change the rest of this design.
3. **Our own native module**: full control, far more work, nothing 1 and 2 don't give. Rejected.

## Decisions (made with the owner)

### When it runs

- Starts when all hold: signed in; the mission is shared and running (synced `started_at` / `ended_at` /
  `runs_until`); the member is active in it; their switch for that mission is on; the app has "Always" permission;
  that mission's map is the one open (one open map at a time, as today) and the app leaves the foreground.
- Stops when any of those stops holding: leaving or being removed from the mission, opening another mission, the
  mission ending or stopping running (idle, cover lapse), the member's switch off, the owner's stop reaching the
  device, sign-out, account switch, or the app being swiped away. Returning to the foreground hands over to the
  existing live socket.
- Background fixes go over the existing HTTPS endpoint `POST /api/v1/missions/{id}/position/`
  (`api/live/views.py`), which already applies the socket's checks (member, running, rate limit). A refusal that
  means "stop" (404 not a member, 409 `mission_not_running`, the new owner-stop refusal below, 401 that a refresh
  can't fix) stops the background task.

### Background positions don't keep a mission running

- Background sends do **not** count as activity: `PositionView` (and anything else receiving a `background` position)
  skips `note_activity`. Only the open map's live connection and uploads keep a mission from going idle. If nobody
  opens the map or edits for `idle_end_hours` (24), the mission stops running and every device's background sharing
  stops with it. Decided by the owner: the idle end stays the safety net for forgotten missions; an operation over
  24 h where nobody opens the app once is accepted as a risk.

### Rates and accuracy

- Foreground: today's policy unchanged (`send-policy.ts`: 2 s minimum, 5 m / 10°, 15 s keepalive).
- Background: GPS at about 10 m accuracy (Expo `Accuracy.High`), a fix after moving about 15 m, and a send at least
  every 45 s while still (so the 60 s stale threshold in `teammate-features.ts` isn't crossed).
- Direction in the background is the GPS course (direction of travel), not the compass; none when still.

### Live vs background state

- Each position carries a source: `live` (from the open map) or `background`. Added to the position message in the
  socket protocol and the HTTPS endpoint, stored with the position (`live/store.py` `Position`), and included in
  `snapshot` and `position` broadcasts; generated types follow. Absent from an older app = `live`.
- **Markers (approved mockup):** live = today's solid disc; background = the same disc with a **dark centre dot** (as in the mockup).
  Today's direction cone is kept on both (compass on live, course on background; no cone when there's none).
  Stale (over 60 s) keeps today's dimming and age line, and stays hollow if the last position was from the
  background. Needs a `teammate-hollow` image next to `teammate` in `scripts/build-map-images.ts`.

### Per-mission switch (on by default)

- "Share location" becomes per mission on this device, default **on** for every mission. The app-wide
  `shareLocation` setting goes away (migrate: a device that had it off keeps sharing off for missions it already
  has, in every account's missions, since settings are device-wide; new ones default on). Each mission's entry
  records the newest `location_stopped_at` it had synced when the member turned it on (`ackStop`, a server time, so
  device clocks never matter), for the owner's stop below.
- **Team screen** (`team/[missionId]`), shown once the mission is shared: a "Your location" row with the switch and a
  status line:
  - "Shared, also in the background"
  - "Shared while the map is open. Allow Always in Settings to share in the background." + a button to Settings
  - "Not shared"
- Settings > Location > Team loses the switch; a line says location sharing is set on each mission's Team screen.

### Permission flow

- Asked at the first moment it's useful: a running shared mission's map is open with the switch on and the app has
  only "While Using". A short explanation screen first ("Keep sharing your location when RTAP is in the background,
  so your team can still see you with your device in your pocket."), then the system request. On Android 11+ the
  button opens the app's Settings page instead (the system doesn't allow the request from a dialog).
- Refused or "While Using": foreground sharing as today, the Team-screen note above, no repeat prompts.
- iOS purpose string for Always and the Android notification text are new copy ("Sharing your location with
  *Mission*").

### Owner's "Stop everyone's location sharing"

- On the Team screen, owner only, beside the other owner actions; confirm sheet in the existing Team confirm route:
  "Everyone's location sharing in *Mission* will turn off. They can turn it back on themselves."
- Server: a new owner-only endpoint sets a new mission field `location_stopped_at` (synced to every member through
  the missions stream) and wipes every current position for the mission (as `live/hooks.py` `mission_ended` does, but
  without ending anything), telling open phones to drop the markers.
- Device: when a synced `location_stopped_at` is newer than that mission's `ackStop`, the switch turns off and the
  member sees (on a locked device: the next time the app opens; no notification library is added): "The mission owner stopped location sharing for everyone. To share yours again, turn on Your location
  on this mission's Team screen." Turning it back on records the current stop as `ackStop`, so it stays on.
- Positions carry the device's `ackStop`; the server refuses one older than `location_stopped_at` with a distinct
  code, which tells a device that hasn't synced yet (including a background task) to turn off too. The owner's own
  device is stopped like everyone else's.

### Ending a mission

- `end_mission` also wipes the mission's positions straight away and closes its live phones, instead of leaving
  positions to expire. The idle and cover stops have no event at the moment they happen: their positions are wiped
  lazily (the next send or connection to a non-running mission clears them; nobody can read them meanwhile, since
  live needs the mission running) and by the daily job. No new scheduled infrastructure.

### Turning one mission's switch off

- The marker disappears at once in that mission only: a per-mission clear (the existing `DELETE` clears the
  session's position in every mission, which no longer fits a per-mission switch). An API addition.
- One person on two devices: the store's existing holder rule decides which position teammates see.

### Tokens on a locked device

- Save tokens with "after first unlock" keychain accessibility, re-saving existing ones on first launch of the new
  build, so a locked device's background task can read and refresh them.

### About

- New "Team locations" section in `AboutScreen` (and its contents list): the three marker states and what the cone
  shows in each; that sharing continues in the background and the indicators that show it; the per-mission switch on
  the Team screen; the owner's stop.

## Store and policy work (owner, outside the code)

- App Store: "Always" purpose string, review notes explaining the team-location use, possibly a demo video.
- Google Play: the background location permission declaration (with a short video of the explanation screen and the
  feature), foreground-service type "location".
- Privacy policy update (already pending) to cover background location; App Store privacy label and Play data-safety.

## Left to the builder

- Where the per-mission switch state lives (it must be readable by the background task without the React tree, e.g.
  the persisted settings store keyed by mission id) and the migration from `shareLocation`.
- How the background task learns the open mission and stops (persisted state plus `stopLocationUpdatesAsync` calls
  from the same places that close the live socket today).
- Exact field and code names (`source`, `ack_stop`, `location_stopped_at`, the refusal code), following existing
  protocol and error naming.
- The explanation screen's layout (formSheet, standard patterns) and the Android notification channel.
- Tests: protocol and store round-trips; endpoint refusals; the owner stop (wipe, sync field, refusal of older
  `enabled_at`); end-mission wipe; marker feature properties for source; the per-mission switch and its migration;
  the background task's start/stop decisions as pure functions; the per-mission clear. Device checks added to `docs/release-checks.md`
  (locked-device walk on both platforms, denied and While-Using paths, owner stop reaching a locked device).
