# Batch 1: Team menu and live locations, automated

Status: draft for the owner's review, 2026-12-19.

## Why

The owner wants every release check that a single Android device can run to be a Maestro flow, so the hand
pass before a release only holds what really needs a person. Later the same flows run on the iOS Simulator for the
iPhone. This batch takes the Team menu on the map and the live-location rows that can be seen from one device, with
test user 2 acting as the teammate through the API. Where the layout changes in landscape, the flow checks the
landscape behaviour too.

## Rows this batch automates (docs/release-checks.md)

Map → Team menu:
- Team menu on shared missions only (TEAM on a shared mission, not on a personal one).
- Team menu statuses: Active · map open, Active · in the background, Last seen N min ago · had the map open / was
  in the background, Not sharing their location; your row: Active · sharing your location / Not sharing your
  location.
- Team menu tap centers: tapping a member with a position centers the map on them; the menu stays open.
- Team menu untappable rows: Not sharing members and the You row do nothing.
- Team menu search: filters by callsign, rank or name; your row only while it matches; "No members match "…"."
- Team menu, your card: first, YOU pill, read as "<callsign> (you)".
- Team menu header: TEAM alone (no count), Search and Manage team on the right.
- Team menu, mission not running: "Locations show while the mission is running." and every member Not sharing.
- Team menu, Manage team: opens the Team screen.
- Team menu closes when sharing stops (see Calls: tested as being removed with the menu open).
- Team menu layouts: a sheet in portrait, a drawer in landscape, both scrolling a long member list.

Live locations:
- Closing the app dims (the viewer's side: after 60 s without updates the Team menu says Last seen).
- Removed, left or stopped, the rest: the mission going idle or being deleted.
- Share off while offline.
- Owner stop, offline device; and Joined after an owner stop, the marker.
- Off in one mission only.
- Manual position (switching to Manual hides you; back to GPS shows you).

Each row's last column becomes **Automated** (flow numbers) once its flow passes twice; a row only partly covered is
split, the rest staying Hand, as before.

## What a test can and can't see

- The Team menu is the test's window onto the map's markers: it lists each teammate in the states the markers are
  drawn in. What the marker looks like stays by hand.
- Whether the map moved is read from the CTR readout (`readout-coordinate`, index 0), as flow 48 does: user 2's
  position is sent far from the device (Sydney, grid zone 56H), so after tapping user 2 the CTR grid starts with
  "56H".
- The device's own position going to or leaving the server is read back with `expectPositions` (as flows 66 and 67).
- Ages come from when the server got the fix, so "Last seen" needs a real wait of just over a minute; one wait per
  flow at most.
- Airplane mode is Maestro's `setAirplaneMode` (as flow 07); e2e.sh already turns it off if a flow fails.
- Landscape is `setOrientation: LANDSCAPE_LEFT` and back to `PORTRAIT` (as flows 46 and 57).

## Approaches

1. **A few flows by theme, landscape inside the flows where it matters** (chosen). Each flow sets up one mission
   and walks a group of rows, turning to landscape for the parts whose layout changes. Fewer setups (each costs
   about a minute) and the landscape checks sit next to the portrait ones they mirror.
2. One flow per row. Clear failures, but about 20 setups, roughly doubling the run time.
3. A separate landscape pass re-running every flow rotated. Doubles the run for little: most rows look the same in
   landscape; only some have their own layout.

## Flows

Numbers follow the last one (67). Each starts like the others: fresh signed-out install, both test users reset,
user 1 signed in on the device, user 2 hosting "Maestro Host" through the API (running), user 1 joining.

**68 Team menu, rows and search** (portrait)
- A personal mission's map has no TEAM; the shared one's does.
- Header: TEAM with no count, Open search and Manage team.
- Your card first: the YOU pill, "<callsign> (you)", Active · sharing your location (map open).
- User 2 with no position: Not sharing their location, and the row is not tappable (disabled); the You row is not
  tappable either.
- User 2 sends a position at Sydney: Active · map open, and the row becomes tappable. Tapping it: the CTR grid
  starts with "56H", and the menu is still open.
- Search: user 2's name and rank set through the API; searching by callsign, by rank and by name each finds user 2;
  your own row shows only while it matches too; a search matching nobody reads "No members match "zzz"."; Close search
  clears it.
- Manage team opens the Team screen.

**69 Team menu, statuses over time**
- User 2 sends from the background: Active · in the background.
- No more updates for 65 s: "Last seen 1 min ago · was in the background".
- User 2 sends from the map: Active · map open; then silent for 65 s: "Last seen 1 min ago · had the map open".
- User 2 turns Your location off: Not sharing their location at once.

**70 Team menu in landscape**
- Rotated, the menu opens as a drawer at the side, not a sheet (see App change).
- With a long team (placeholder members to 20, `fillSeats`), the list scrolls to the last member, in the drawer and,
  turned back, in the sheet.
- Search in landscape: the field and the results stay visible with the keyboard up.
- Tapping user 2 (at Sydney) with the drawer open: the CTR grid starts with "56H" (the crosshair is in the middle of
  the map beside the drawer, so the map centered on user 2 there).
- Back to portrait at the end.

**71 Team menu, the mission stops or goes**
- The mission goes idle (`makeIdle`): the menu reads "Locations show while the mission is running.", everyone Not
  sharing, and the server holds no positions for it.
- Started again: user 2's next position shows as Active again, and the device's own position returns.
- With the menu open, user 2 removes user 1: the menu closes, the Removed from mission sheet shows, TEAM is gone.
- A second mission, which user 2 deletes while user 1 has its map open: the Mission deleted sheet, and the server
  holds no position.

**72 Your location, one mission and manual**
- User 1 in two of user 2's missions. Your location off in the first: the server shows no position for user 1 there.
  Opening the second's map: the server shows user 1 there.
- In the second mission, switching the device's position to Manual: user 1's position leaves the server; back to
  GPS, it returns.

**73 Your location while offline**
- Airplane mode on, Your location off on Team, airplane mode off: the position leaves the server once back online.
- Your location on again. Airplane mode on; user 2 stops everyone's sharing; airplane mode off: Your location is off
  on the device; on the next open of the mission, "The mission owner stopped location sharing for everyone." with
  "To share yours again, turn on Your location on this mission's Team screen." shows once, and not on the open after.
  Turning Your location on: it stays on and the position returns.
- Joined after an owner stop: a new mission where user 2 stops everyone's sharing before user 1 joins; user 1 joins
  and opens the map: the server shows user 1's position.

## Changes outside the flows

- **api.js `sendPosition`** takes optional `LAT`, `LON` (default the current spot) and `SOURCE` (`live` or
  `background`, default live). The server already accepts both sources.
- **App: test hooks on the menu panel.** The menu host gets `testID="menu-sheet"` in portrait and
  `testID="menu-drawer"` in landscape, so flow 70 can tell the two layouts apart. No visible change. It goes out in
  a preview update like the last one.
- No server change.

## Calls I made (check these)

- **"Team menu closes when sharing stops"** reads as if ending sharing closed the menu, but TEAM shows on any shared
  mission, running or not (and the not-running row shows the menu open on an ended mission). What does close it is
  losing the mission: being removed, or it being deleted. The flow tests that, and the row's wording changes to say
  so.
- **Plan lapse** (in "Removed, left or stopped, the rest") waits for batch 4, which adds a way to end a plan on
  staging; that part stays Hand until then.
- **Team menu statuses with hours** ("1 hr 20 min ago") stay covered by the unit tests; a flow can't wait an hour.
- **Placeholder members** from `fillSeats` are taken to show in the Team menu like any member; if they don't, flow 70
  makes its long list from real invites instead.
- **iPhone:** these flows will run on the simulator later; the airplane-mode steps (flow 73) are Android only and get
  an iPhone version or a skip then.

## Not in this batch

Anything drawn on the map (marker looks, cones, labels), two moving devices, background sharing from a locked
device, the Team screen's own states (batch 3 with plans), mission code and leaving (batch 2).
