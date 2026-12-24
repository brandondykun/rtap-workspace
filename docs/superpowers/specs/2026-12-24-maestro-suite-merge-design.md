# Maestro suite: fewer, longer flows

Approved approach: (a), merge by area. Status: draft for the owner's review.

## Why

A full run takes about 8 hours on the iOS Simulator (about 5 min a flow) and about 3.5 hours on the Pixel 7a.
Measured on 39 iOS flows (2026-12-23): only about 1 min of each flow is the checks themselves. The rest is setup
(clearing the app, the Terms gate, GET STARTED, the OTA relaunch: ~1.5 min; resetting test users and typing a
sign-in: up to ~1.2 min) and Maestro's own per-flow overhead (~2.4 min: device logs, screenshots, the driver). 88 of
the 105 flows start with the same setup. The owner wants runs short enough to do routinely.

## Goals

- Merge the 105 flows into about 35–40, each covering one area with about 6–10 checks, so setup and per-flow
  overhead are paid about 40 times, not 105.
- Lose no check: every check in today's flows is in a merged flow, or is named as moved/dropped with a reason.
- An `ios-quick` tag marking the merged flows that cover iOS-sensitive areas, for routine iOS runs.
- Shorter runs, measured rather than promised. Estimate from the numbers above: merging alone takes a full iOS run
  from about 8 hours to about 3.5–4 (the ~1 min of checks per old flow stays) and `ios-quick` to about 75 min,
  unless Maestro's ~2.4 min overhead is per flow rather than per step, in which case merging saves more.

## Non-goals (this round)

- No app changes: no test sign-in shortcut, no change to how the app resets.
- The OTA relaunch stays (testing a build made from the commit needs a ~20 min build after every change).
- No parallel devices (the devices share test accounts).
- Moving logic-only checks down to jest: not in this round (it needs new jest tests per check). The merge keeps them
  as Maestro checks; a later round can move them. (My call.)

## Anti-goals

- A merged flow so long that one ignored tap hides most of an area's checks: keep each under ~12 minutes on iOS and
  about 10 checks.
- Sections that only pass in one order because an earlier one left state they quietly rely on.
- Release checks pointing at flows that no longer exist.

## Constraints

- Maestro stops a flow at its first failure (the suite continues with the next flow: `continueOnFailure: true`).
- Every merged flow must pass on the iOS Simulator and on the Pixel, twice in a row each, before it counts (as for
  every flow so far).
- One device runs at a time (the Pixel and the Simulator share test users 1–5).
- Staging only; `scripts/api.js` test-setup calls as today. Rate limits are 300/hour on staging.
- `android-only` stays a tag: an Android-only check inside a mixed flow is a `when: platform: Android` section,
  as today in flows 19, 54, 57, 74. A flow that is all Android-only keeps the tag.
- Flows that delete or freshly make an account (user 4: 61, 63, 65, 94) and flows that use two accounts on the
  device (27, 58) keep their own setups.
- Repo rules: commits in `map/` (flows) and root (docs) separately; no commit trailer; pushes and OTAs need the
  owner's OK.

## Measure first (owner's decision, 2026-12-24)

1. **Pilot:** merge three groups that cover the three kinds of setup: 2 Quick plot (signed out), 20 Team menu (user 1
   and user 2), 31 Plan display (user 1 on Squad). Run them on the Simulator and time them against their old flows,
   splitting the time into setup, between-section resets, checks and Maestro's overhead.
2. **Report** the projected full iOS, full Pixel and `ios-quick` times to the owner, with the further levers
   costed: a slimmer `ios-quick` of short iOS-only flows, moving logic-only checks to jest, longer flows.
3. **The owner decides** whether to carry on with the merge as designed, add levers, or stop. Nothing past the
   pilot is built before that.

## How a merged flow is built

- **One setup at the top**, the same subflows as today (`fresh-signed-out`, `reset-both`, `sign-in-user1` with
  `PLAN`).
- **Sections**, each a comment heading naming the old flow and its release-check rows, then that flow's steps.
- **Between sections, a cheap reset** instead of a fresh install: the server side through `api.js` (reset users,
  end plans, delete missions), then back to a known screen (Missions, signed in). Each section starts from that
  screen and says so in its heading. A section that needs a different plan sets it through the API and makes the app
  see it the way flows already do mid-run (foreground refresh), or goes in a flow with that plan.
- **Unique names per section** for missions and items it makes, so leftovers never match a later section's checks.
- **Order inside a flow:** sections that change device-wide state (location off, landscape, sign-out, account
  switch) go last in their flow, or undo it before the next section.

## Proposed grouping (the builder may move a section where its setup fits better)

Signed out, no account:
1. Welcome and accounts: 01, 02, 60, 62, 64 (+ 03 Android-only section)
2. Quick plot: 04, 11, 43
3. Units and points: 06, 49, 44, 45
4. Map tools: 99, 102, 100 (location off last)
5. Layers: 12, 50, 13
6. Missions list and settings: 09, 14, 48, 96, 97, 47
7. Offline (Android-only): 07

User 4 (own account each time):
8. Confirm email and password: 61, 63
9. Delete and restore: 65
10. Accounts behind the Terms: 94

User 1, no plan:
11. Account and callsign: 05, 10, 56, 46, 55
12. Personal missions and Terms: 08, 53, 17 (+ 42 Android-only section)
13. Two accounts on one device: 27, 58

User 1 with user 2, no plan:
14. Invites: 15, 18, 24
15. Join requests: 19, 75, 74
16. Leaving and removal: 20, 21, 78 (+ 77, 79 Android-only sections)
17. Mission identity: 22, 23, 32, 40
18. Not live and sharing basics: 28, 30, 35, 98
19. Location sharing: 41, 59, 66, 67 (+ 73 Android-only section)
20. Team menu: 68, 69, 70, 71
21. Map labels: 105

User 1 on Battalion:
22. Asking to join and approving: 16, 31, 76, 51
23. Host and members: 25, 26, 95
24. Running missions: 29, 37, 38
25. Activity: 39, 54
26. Team and locations: 52, 72, 87 (+ 103 Android-only section)
27. Account on a plan: 57, 90
28. Long lists: 101, 104

User 1 on Squad:
29. Seats: 33, 34
30. Starting to share: 36, 80, 82
31. Plan display: 83, 84, 85
32. Passes: 81, 89
33. Cloud sync: 86, 93
34. Lapse and sweep: 88, 91, 92

About 34 flows. Some groups above are guesses from flow names; the builder confirms each by reading the flows.

## `ios-quick`

A tag on the merged flows covering: typing in forms (grid fields, passwords), sheets and pages (Account, Delete,
Mission code, Plans), location on and off, the Terms gate, Team, and enough map opens to catch native crashes.
Expected: groups 1, 2, 3, 4, 10, 11, 15, 20, 26, 30 (about 10 flows). Run with `--include-tags ios-quick`
(`scripts/e2e.sh` gets an option for it).

## Checking nothing was lost

A small script lists every check (`assertVisible`, `assertNotVisible`, `extendedWaitUntil`, `assertTrue`, `api.js`
expect actions) in the old flows (from git at the baseline commit, map 21f0cd7f) and in the new ones, and reports
any old check missing from the new flows. It must report none, or each one must be in a "moved/dropped" list with
its reason.

## Release checks doc

`docs/release-checks.md` rows say "Automated (NN)". After the merge they name the new flow numbers; the intro line
says how flows are named and that releases need the full suite on both platforms (`ios-quick` is for routine runs
only). The old→new mapping goes in the commit message.

## Done when

- The pilot measured and reported, and the owner's go-ahead for the rest.
- About 34 merged flows, each passing twice in a row on the iOS Simulator and twice on the Pixel.
- The check-coverage script reports nothing missing.
- Full-run times measured and reported against the targets.
- `docs/release-checks.md` updated; flows and docs committed (map, root).

## Left to the builder

The exact section order in each flow, what the between-section reset does in each flow, any group that turns out
to need splitting, and the flow file names.
