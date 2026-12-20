# Batch 2: mission code, leaving and offline, automated

Status: draft for the owner's review, 2026-12-19.

## Why

Same goal as batch 1 (`2026-12-19-team-menu-live-e2e-design.md`): every release check one Android device can run
becomes a Maestro flow, so the hand pass keeps only what needs a person, and the flows later run on the iOS Simulator.
This batch takes the mission code, joining by code, leaving (including the account's other device, played by the
API), and the offline cases around ending and starting a mission. Landscape is checked where the layout changes:
the code boxes fitting the sheet, and tall sheets scrolling.

## Rows this batch automates (docs/release-checks.md)

Asking to join with the mission code:
- Code on the ⋯ sheet: a shared mission's ⋯ sheet (host or member) shows MISSION CODE with Copy and Share; a mission
  only on this device has none, and no Manage team row; Manage team opens Team.
- Copy and Share: Copy puts the code on the clipboard and the button turns to Copied. (Share opening the system
  share sheet stays Hand: it is the system's screen.)
- Mission code works offline.
- Tall sheets scroll (landscape): a shared mission's ⋯ sheet and the Missions menu (☰) scroll to their last row with
  the title and ✕ in place. (Start with… waits for batch 3, which sets up passes.)
- Join sheet: signed in, Join a mission opens a sheet with Scan QR code and Enter code (not the camera); Enter code
  opens in its place. Signed out it says joining needs an account.
- Code boxes: eight boxes; typing fills them in capitals; pasting "k7mq-4xrt" or "K7MQ 4XRT" fills all eight;
  backspace clears from the end; portrait and landscape, all eight on screen.
- Type the code, the rest: typed with the dash, "Request sent to <mission>", the request under JOINED.
- Request to join, the words: "Waiting for approval" with Cancel under JOINED, and on the host's Team the
  requester's name and rank. (The card's look stays Hand.)
- Reset code, the rest: the green hint "Code reset. The old code no longer works." until the sheet closes; an open
  mission code on a member's device switches by itself; a request sent before the reset still waits and can be
  approved.

Leaving, removing, deleting; one account on two devices:
- Leave while offline: "Couldn't reach the server, so leaving … was unsuccessful. Make sure you're online, then try
  again." and nothing changes.
- Gone while open, the rest: deleted with a copy, Open my copy opens the copy; without a copy, Go to Missions alone;
  Android's back button goes to Missions; the notice doesn't show again on Missions.
- Leave on one device: the account leaves on its other device (the API, keeping a copy) while this device has the
  map open: it switches to the copy with no popup, and there is one copy, not two.
- Queued edits on the other device: this device offline adds a unit; the account leaves elsewhere keeping a copy;
  back online, the unit is in this device's copy.

Starting and ending a mission:
- End, the member's side (the rest of what flow 28 doesn't check): the toast saying it isn't running any more, and
  the device's live position leaves the server.
- Start again picks up: the same members, items and Activity; the member can add again; live locations come back.
- Edits made while stopped: offline while the host ends it, a unit added, back online: "<name> (copy)" holds the
  unit on this device only, and the sync problem says "Changed while the mission wasn't running."
- Activity dot red: red while that problem needs fixing.

## Flows

Numbers follow 73. Setups as in batch 1: fresh signed-out install, both users reset, user 1 signed in on the device,
user 2 hosting "Maestro Host" through the API unless the row needs user 1 as host (then user 1 gets a Battalion test
plan and hosts on the device).

**74 Mission code on the ⋯ sheet** — Code on the ⋯ sheet (member, then personal: no code, no Manage team), Copy
(the clipboard pasted into Missions search reads the code; "Copied" shows, then "Copy" again), offline (airplane
mode: the code still shows), landscape: the ⋯ sheet and the ☰ menu scroll to Leave and the last menu row with the
title and ✕ still visible.

**75 Joining by code** — Signed out: the join sheet says an account is needed. Signed in: the sheet has Scan QR code
and Enter code; Enter code shows eight boxes; typing fills capitals left to right; backspace clears from the end;
pasting "k7mq-4xrt" then "K7MQ 4XRT" fills all eight; in landscape all eight boxes are on screen. Typing user 2's code
with the dash: "Request sent to Maestro Host", the request under JOINED with Waiting for approval and Cancel; on user
2's side the request carries user 1's name and rank (read through the API).

**76 Reset code, the rest** — User 1 hosts on the device; user 2 asks to join with the code (API). User 1 resets the
code on Team: the green hint until the sheet closes; the earlier request still waits on Team and Approve adds user 2.
Then the member's side: a mission of user 2's with user 1 as member, its mission code open on the device; user 2
resets the code through the API (new api.js `resetCode`): the device's open code switches by itself.

**77 Leaving offline and from the other device** — Leave while offline (the message, nothing changes). Then, with
the map open, the account leaves through the API keeping a copy: the map switches to the copy with no popup; one copy.
Then rejoin, go offline, add a unit, leave through the API keeping a copy, back online: the unit is in the copy.

**78 Gone while open, the rest** — Deleted with a copy while the map is open: Open my copy opens the copy. Force
removed while the map is open (no copy): Go to Missions alone; Android back goes to Missions. On Missions no notice
for what the map already said.

**79 Ended and started, the member's side** — Map open; user 2 ends it: the toast, and the device's position leaves
the server. User 2 starts it again: the same items and Activity, Add unit works, the position returns. Then offline
while user 2 ends it, add a unit, online: "Maestro Host (copy)" with the unit, the sync problem's words, and the
Activity dot red.

## Changes outside the flows

- api.js: `resetCode` (MISSION_ID → `output.joinCode`, the new code) calling `missions/<id>/join-code/reset/`; the
  rest exists (`leave`, `endMission`, `startMission`, `removeMember`, `deleteMission`, `requestJoin`, `approve`).
- No app change, no server change.

## Calls I made (check these)

- **Share** stays Hand: it opens Android's own share sheet, which differs by device.
- **The camera** (Scan QR code opening the scanner) stays out: this batch only checks the sheet offers it; scanning
  stays Hand with the camera rows.
- **"End" row wording:** it still says "End mission asks 'End this mission?'", but the app now says End sharing
  everywhere (row "Start sharing wording"). The host's confirm is already flow 36's; this batch rewords the row to
  End sharing and automates the member's side.
- **The other device** is the API signed in as the same account; what it would show on its own screen isn't
  checked (only this device's side).

## Not in this batch

The request card's look, Share, scanning, Start with… (batch 3), anything drawn on the map.
