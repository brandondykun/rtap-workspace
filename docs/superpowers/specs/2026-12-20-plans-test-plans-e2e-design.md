# Batch 3: plans, passes and sharing states, automated

Status: draft for the owner's review, 2026-12-20.

## Why

Same goal as batches 1 and 2: every release check one Android device can run becomes a Maestro flow, so the hand
pass keeps only what needs a person or a store, and the flows later run on the iOS Simulator. This batch takes what
the staging test plans and test Op Passes can set up (`testPlan`, `testPass`, `fillSeats`, `makeIdle`): Start with…,
the Op Pass end line, a full mission, the Team sharing card's states, the plan chip and avatar badge, the empty
Hosting and Joined cards, run tags, and Sync to cloud on one device. Landscape is checked where the layout changes:
the Start with… sheet (deferred from batch 2) and Team's single column.

## Rows this batch automates (docs/release-checks.md)

Purchases:
- Start with…: with Squad and a Platoon pass, Start opens Start with (Squad picked, Platoon Op Pass listed); starting
  with the pass reads n / 30 and Account shows the pass in use. Only a subscription that fits: Start starts at once.
  A pass alone: Start with opens. Two Squad passes: listed once, "2 unused". Landscape: the sheet's button reachable.
- Pass end on Team: started with a pass alone, "Sharing stops <date>, when your Platoon Op Pass ends."; with a
  subscription that fits, "Platoon Op Pass until <date>. Your subscription covers the mission after that."; filling
  past the subscription's seats switches it to the first line. (The member's "its" line: user 2 as host, the device
  as member.)
- Full mission: at n / n the count is red (its label), "No seats left…" with See plans (opens Plans); with a bigger
  unused pass, Use an Op Pass → Use pass gives the new seats ("Platoon Op Pass in use…", n / 30).
- Op Passes on Account: "Not used yet. Bought …", then "In use on <mission>. Expires …"; no row without passes.
- Plan chip: FREE; SQUAD · 9 with a plan; unused passes shown; tapping opens Plans.
- Avatar badge: ticket with an Op Pass alone, star with a subscription, none with neither (by the badges' test ids;
  the unconfirmed ! is flow 57's). Colours stay Hand.
- Empty Hosting and Joined: signed out Sign in; no plan or pass See plans; able to share Start sharing naming the
  mission; no mission of your own Create; Joined's Join a mission opens the join sheet; hidden while searching.
- Buy then share, the parts before the store: Start sharing on a free account opens "Sharing needs a plan or pass";
  See plans opens Plans with "To start sharing, pick a plan or an Op Pass…". (Buying stays Hand.)
- Run tag on Missions: NOT STARTED, LIVE, ENDED By you, STOPPED By itself on the host's cards; a member's card
  follows the host's Start and End through sync.
- Sync to cloud, one device: ON DEVICE → Sync to cloud → "Uploading…", then SYNCED, and the server has it; no
  subscription (an Op Pass alone too) shows "Sync needs a subscription" with Not now and See plans. (The second
  device stays Hand.)
- Personal grouping: a SYNCED mission started moves to Hosting, and stays there after End sharing.
- Delete from all devices: deleting a synced personal mission takes it off the server.

Team screen:
- Every sharing state, as one device can reach them: Not started, Live, full (amber card, Use an Op Pass / See
  plans), Op Pass card, Ended (By you), Stopped (By itself, through makeIdle), too many members (red, See plans, no
  Start); the member's line for each, with user 2 hosting. (Plan ran out waits for batch 4's ending a plan.)
- Landscape: Team is one scrolling column (its sections stacked, the last one reached by scrolling).

## Stays by hand

The store: prices, buying, switching, cancelling, restoring, renewing, refunds. Colours and looks (status pills,
badge colours, card styling). Lapse, the sweep and Keep on this device only's copies on other devices: batch 4 (they
need a plan ended) or two devices. Sync to cloud and Delete as seen on a second device.

## Flows

Numbers follow 79. Setup as before: fresh signed-out install, both users reset, user 1 signed in on the device; a
plan or pass from `testPlan` / `testPass` before sign-in (so `/me` has it at once) unless the row needs it to change
mid-flow.

**80 Start with…** — Squad + Platoon pass: the sheet, its choices, landscape reach, start with the pass (n / 30,
Account in use); a second mission with Squad alone starts at once (after ending the first); then pass alone and two
Squad passes ("2 unused").
**81 Pass end and a full mission** — the pass-alone line; a Squad subscription added, the "until" line; fillSeats
past 9 switches it back; a Squad-started mission filled to 9: red count, No seats left, See plans opens Plans; a
Platoon pass added: Use an Op Pass → Use pass, n / 30.
**82 Team sharing states** — the host's card through Not started, Live, Ended, Stopped (makeIdle), too many members
(fillSeats past the plan, then End); then user 2 hosts and the device as member reads each state's line.
**83 Plan chip, badge and Op Passes on Account** — FREE and no badge; a pass: ticket, pass shown, Account's "Not used
yet"; started: "In use on"; a plan: star, SQUAD · 9; the chip opens Plans.
**84 Empty Hosting and Joined** — each Hosting card state (signed out, no plan, a plan with a mission, no mission of
its own), Joined's Join a mission, hidden while searching; Buy then share's sheet and Plans' line.
**85 Run tags** — host: NOT STARTED, LIVE, ENDED By you, STOPPED By itself; member: the card follows the host.
**86 Sync to cloud on one device** — no subscription, then an Op Pass alone: the sheet; with a plan: Uploading…,
SYNCED, on the server; started: moves to Hosting, stays after End; a second synced mission deleted: off the server.
**87 Team in landscape** — the host's Team rotated: one column, scrolled to the last section.

## Staging additions

None: every setup above uses actions api.js already has. `testPass` with a PLAN gives a Platoon pass; a second call
gives a second pass.

## Left to the builder

Exact waits, which mission names to use, and whether a row's flow splits further if it runs over about 8 minutes.
