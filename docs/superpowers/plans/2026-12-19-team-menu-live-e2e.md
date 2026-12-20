# Batch 1: Team menu and live locations, automated — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Maestro flows 68–73 that check the Team menu and the one-device live-location rows, with landscape where the layout changes.

**Architecture:** Flows in `map/.maestro/flows/` drive the Pixel 7a as test user 1 while test user 2 acts through
`map/.maestro/scripts/api.js` against staging. The Team menu stands in for the map's markers; the CTR readout shows
whether the map moved; `expectPositions` reads the device's own position on the server. No app or server change.

**Tech Stack:** Maestro 2.14 (YAML, GraalJS scripts), staging API.

**Spec:** `docs/superpowers/specs/2026-12-19-team-menu-live-e2e-design.md`

## Global Constraints

- Run every flow with `OTA=1 scripts/e2e.sh .maestro/flows/<flow>` from `map/` (helper:
  `/private/tmp/claude-501/s/831168488111/scratchpad/run.sh <flow.yaml>`); a flow counts as done after passing twice.
- Flows start like 52/66/67: `fresh-signed-out`, `reset-both`, `sign-in-user1`, wait "No missions yet" and
  `notVisible: ".*from your account"`, `myPublicId` as needed, user 2 `createMission` (START "true"), `join-host-mission`.
- User-facing words are copied from `src/features/live/messages.ts` (`TEAM_MENU`), never retyped from memory.
- Sydney for user 2's position: `LAT: "-33.8688"`, `LON: "151.2093"`; the CTR grid then starts with "56H".
- Landscape is `setOrientation: LANDSCAPE_LEFT`; every flow that turns ends with `setOrientation: PORTRAIT`.
- Airplane mode is `setAirplaneMode: enabled|disabled`, always turned off before the flow ends.
- Never print `map/.maestro/.env.local` values. Commits carry no trailer. No push, OTA or deploy without the owner's OK.

## Review Focus

- A flow passing because a wait is too generous (e.g. `expectPositions ""` passing before the device ever shared):
  each "goes" check is preceded by a check that it was there.
- Leftover state between flows: airplane mode or landscape left on after a failure; flows end in portrait and online,
  e2e.sh turns airplane mode off.
- Ambiguous text matches: user 2's callsign appearing both in a row and the search field; use row ids or
  `index` where a text repeats.
- Timing of "Last seen": the age counts from the server's receipt; waits are 65 s, never less than 61.
- `fillSeats` placeholders not showing in the Team menu (the spec's fallback: real invites).

---

### Task 1: `sendPosition` takes a place and a source, and flow 68 (rows and search)

**Files:**
- Modify: `map/.maestro/scripts/api.js` (the `sendPosition` case)
- Create: `map/.maestro/flows/68-team-menu-rows-and-search.yaml`

**Interfaces:**
- Produces: `sendPosition` with optional env `LAT`, `LON` (strings, parsed as numbers; default 38.9 / -77.03) and
  `SOURCE` (`live` default, or `background`). Used by Tasks 2–4.

- [ ] **Step 1:** Change `sendPosition` to read `LAT`, `LON`, `SOURCE` (defaults as above); update its comment.
- [ ] **Step 2:** Write flow 68 as the spec lists it:
  - a personal mission (New mission on the device) has no TEAM (`assertNotVisible: "TEAM"`);
  - on "Maestro Host": TEAM → header text "TEAM" with no member count; "Open search" and "Manage team" present;
  - `team-you-card` holds "YOU" and "<USER1_CALLSIGN> (you)" and "Active · sharing your location";
  - user 2's row "Not sharing their location", tapping it changes nothing (`enabled: false`), the You row too;
  - `sendPosition AS 2` at Sydney → "Active · map open"; tap user 2's row → `copyTextFrom id readout-coordinate index 0`
    starts with "56H"; the menu (`menu-panel`) still visible;
  - `setNameAndRank AS 2` (FIRST "Mae", LAST "Stro", RANK "SGT") before opening the menu; search finds user 2 by
    callsign, "SGT" and "Stro"; a search for your own callsign shows the You row, one for "Stro" doesn't; "zzz" shows
    `No members match "zzz".`; "Close search" clears it;
  - "Manage team" opens the Team screen.
- [ ] **Step 3:** Run it. Expected: `[Passed]`. On a failure, read `fail.png`, fix the flow (or report an app bug), rerun.
- [ ] **Step 4:** Run it again. Expected: `[Passed]`.
- [ ] **Step 5:** Commit in `map/`: `e2e: flow 68, Team menu rows and search; sendPosition takes a place and a source`.

### Task 2: Flow 69, statuses over time

**Files:** Create `map/.maestro/flows/69-team-menu-statuses.yaml`

**Interfaces:** Consumes `sendPosition` SOURCE from Task 1.

- [ ] **Step 1:** Write flow 69: map open, TEAM open; `sendPosition SOURCE background` → "Active · in the background";
  wait until "Last seen 1 min ago · was in the background" (timeout 90 s); `sendPosition` live → "Active · map open";
  wait until "Last seen 1 min ago · had the map open" (timeout 90 s); `stopPosition AS 2` → "Not sharing their location".
- [ ] **Step 2–3:** Run twice. Expected: `[Passed]` both times.
- [ ] **Step 4:** Commit: `e2e: flow 69, Team menu statuses over time`.

### Task 3: Flow 70, Team menu in landscape

**Files:** Create `map/.maestro/flows/70-team-menu-landscape.yaml`

- [ ] **Step 1:** Write flow 70: `fillSeats AS 2 PLAYERS "20"` (fallback in Review Focus); map open; portrait TEAM:
  "Resize panel" visible (the sheet), `scrollUntilVisible` to the last member; close; `LANDSCAPE_LEFT`, TEAM:
  "Resize panel" not visible and "Hide menu" visible (the drawer); scroll to the last member; Open search, type user 2's
  callsign: the field and user 2's row visible with the keyboard up; `hideKeyboard`; `sendPosition AS 2` at Sydney;
  tap user 2 → CTR grid starts with "56H"; `PORTRAIT`.
- [ ] **Step 2–3:** Run twice. Expected: `[Passed]` both times.
- [ ] **Step 4:** Commit: `e2e: flow 70, Team menu in landscape: drawer, long list, search, centering beside the drawer`.

### Task 4: Flow 71, the mission stops or goes

**Files:** Create `map/.maestro/flows/71-team-menu-mission-stops.yaml`

- [ ] **Step 1:** Write flow 71: map open, own position on the server (`retry` `expectPositions` publicId1), TEAM open;
  `makeIdle AS 2` → "Locations show while the mission is running.", user 2 "Not sharing their location",
  `expectPositions ""`; `startMission AS 2` → `sendPosition AS 2` → "Active · map open" and `expectPositions` back to
  publicId1; with TEAM open, `removeMember AS 2` (user 1) → "Removed from mission" sheet, TEAM gone; Go to Missions;
  second mission "Maestro Two" (createMission, join), its map open, `deleteMission AS 2` → "Mission deleted" sheet,
  `expectPositions` for it is "" (a 404 for a gone mission counts: use the call that succeeds, else assert as user 2's
  own read refuses).
- [ ] **Step 2–3:** Run twice. Expected: `[Passed]` both times.
- [ ] **Step 4:** Commit: `e2e: flow 71, Team menu when the mission stops, the member is removed or the mission is deleted`.

### Task 5: Flow 72, one mission, and manual

**Files:** Create `map/.maestro/flows/72-your-location-one-mission-and-manual.yaml`

- [ ] **Step 1:** Write flow 72: user 2 hosts "Maestro Host" and "Maestro Two", user 1 joins both; on Host: Team → Your
  location off (`checked: false`), `expectPositions` Host ""; open Two's map → `expectPositions` Two publicId1; switch
  the position to Manual as flow 47 does → `expectPositions` Two ""; back to GPS → publicId1.
- [ ] **Step 2–3:** Run twice. Expected: `[Passed]` both times.
- [ ] **Step 4:** Commit: `e2e: flow 72, Your location off in one mission only; Manual hides you`.

### Task 6: Flow 73, Your location while offline

**Files:** Create `map/.maestro/flows/73-your-location-offline.yaml`

- [ ] **Step 1:** Write flow 73: map open, own position on the server; airplane on; Team → Your location off; airplane
  off → `expectPositions ""`; Your location on, position back; airplane on; `stopLocations AS 2`; airplane off → Your
  location off on Team; reopen the mission → the owner-stop notice (exact text from `messages.ts`) once; reopen again →
  not shown; Your location on → stays on, `expectPositions` publicId1; new mission "Maestro Two" where `stopLocations
  AS 2` runs before user 1 joins; join, open the map → `expectPositions` Two publicId1. Airplane mode off at the end.
- [ ] **Step 2–3:** Run twice. Expected: `[Passed]` both times.
- [ ] **Step 4:** Commit: `e2e: flow 73, Your location while offline, the owner's stop while offline, joining after a stop`.

### Task 7: Release checks rows

**Files:** Modify `docs/release-checks.md` (root)

- [ ] **Step 1:** Mark each spec row **Automated** (flow numbers); split a partly covered row, the rest Hand
  (plan lapse stays Hand; "Team menu closes when sharing stops" reworded to being removed or the mission deleted).
- [ ] **Step 2:** Commit in the root repo: `docs: release checks automated by flows 68-73`.
