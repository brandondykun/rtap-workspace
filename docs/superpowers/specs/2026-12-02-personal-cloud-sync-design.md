# Personal missions synced to the cloud (design)

Date: 2026-12-02. Spans `api/` and `map/` (one commit per repo per step, backend first).

## Why

Today a mission that was never shared lives only on the device it was made on. A user who wants the same mission on another device (a tablet and a phone, a new phone) has no way to get it there short of sharing it, which needs a team, a running mission and a plan or Op Pass. Keeping a mission on the server uses server resources, so it should be paid, like sharing.

## What it is

- **Per mission.** A personal mission stays on the device unless its owner chooses **Sync to cloud** for it. Nothing syncs automatically.
- **Needs a subscription.** An active subscription (any tier, including comp and test grants, and billing grace / `RENEWAL_WAIT` as for sharing). An Op Pass does not cover it: a pass is 72 hours of sharing for one mission, not storage.
- **Counts toward `max_hosted_missions`** (100), the same cap as hosted missions: it is a mission the user keeps on the server.
- **On every device of the account.** Signing in to the same account on another device brings it, as sync already does for shared missions. Edits from any of the user's devices sync both ways.
- **Still personal.** It has no team, no code to join, and is never running. Members can't see it.
- **Sharing it later.** Start sharing works on a synced personal mission as on a device-only one (skipping the copy and upload it already had). Once it has been started, it is a hosted mission for good: it moves to Hosting and stays there after sharing ends (its members and history are attached).
- **When the subscription ends** (the same rule for hosted missions, below): the mission is **frozen** at once (the server sets aside the owner's edits to it), and after a **30-day grace** it is taken off the server. Each device of the account (and, for a hosted mission, each member's) keeps a device-only copy. Resubscribing within the 30 days keeps everything as it was, team included. After that the cloud copy is gone; the user chooses Sync to cloud (or Start sharing) again, and a team rejoins with the new code.
- **Stop syncing by choice.** A synced personal mission's ⋯ sheet has **Keep on this device only**: the same copy-then-remove path, for that one mission, at once (no grace). This also frees a place under the cap.
- **Delete** on a synced personal mission removes it from all the user's devices; its confirm says so.

## Goals

- A user with a subscription can put any personal mission on the server and use it on all their devices.
- The Missions list keeps three groups; synced personal missions sit with the other personal ones.
- A lapse never loses data on any device.
- No flash of wrong state (memory `no-flash-of-wrong-state`): a card's SYNCED / ON DEVICE tag is right from the first frame.

## Non-goals

- Automatic sync of all of a subscriber's missions.
- Restoring the cloud copy after the 30-day grace has passed.
- Backup or history beyond what sync already does.
- A web view of personal missions.

## Anti-goals

- Anything a free account can use to keep missions on the server.
- A lapse that removes a mission from a device before it has been copied there (the reason approach B was dropped). A device that stays offline for the whole copy window (below) is the one accepted loss.
- Personal missions showing in Hosting, or anywhere a member could see them.

## Approaches

- **A. Reuse the server's mission and the departure copy (chosen).** A synced personal mission is an ordinary server `Mission` with only its owner as member, never started, marked personal. Sync to cloud is the first half of Start sharing (copy to synced tables, upload) without `/start/`. On lapse the server makes the owner's member row `departing` with a new reason; every device of the account copies it locally (each device gives its copy its own random ids, recorded on that device so later updates land in the same copy) and acknowledges, exactly as a member who leaves with "Keep a copy". Reuses uploads, the stream, the cap, Delete and copy-on-departure.
- **B. Filter lapsed missions out of the sync stream.** Dropped: when the stream stops sending a mission, PowerSync deletes it from every device, and the app has no reliable signal to copy it first.
- **C. Separate storage and stream for personal missions.** Dropped: duplicates the whole sync and copy path for no user-visible gain.

## Decided

### Missions list

```
PERSONAL · 3
  Range day      SYNCED        ← on all your devices
  Sketch AO      ON DEVICE
HOSTING · 2
  Op Iron        LIVE
  Recon 2        ENDED
JOINED · 1
```

- The group "On this device" is renamed **Personal** (heading, filter chip, empty-state copy, Help, onboarding `steps.ts`).
- Grouping rule: a mission is **Personal** when it is device-only, or it is the user's own on the server and has **never been started** (`started_at` null). **Hosting** is the user's own that has been started at least once. Joined is unchanged.
- Each Personal card carries a tag: **SYNCED** or **ON DEVICE**. Wording goes in the glossary in `docs/superpowers/specs/2026-11-25-sharing-copy.md`.

### ⋯ sheet

- A device-only personal mission gets a **Sync to cloud** row (subtitle along the lines of "Use it on your other devices"). With no subscription it opens Plans, as Start sharing does without a plan. At the cap it says the cap message (adapted from "Max shared missions reached…").
- A synced personal mission shows no Team row (as now for personal missions) and no code card, and has **Keep on this device only** (asks first: it stops syncing on all your devices, each keeps its own copy).
- Delete on a synced personal mission asks first that it goes from all your devices.

### Server

- `Mission` gains a field marking it personal (never offered for joining). A personal mission refuses join requests by code and invites, and `/start/` on it is allowed (that's how it becomes shared).
- Creating a mission on the server by upload: today `can_share_new_mission` (subscription or unused Op Pass). A personal one needs an active subscription; a pass alone isn't enough.
- **Grouping comes from the personal mark,** not from `started_at` (builder check). Missions uploaded for sharing but never started (an abandoned Start) stay in Hosting, as today.
- **Covered** means: the owner has an active subscription (with grace / `RENEWAL_WAIT`, as for sharing), or, for a started mission, its bound Op Pass still lasts. This is the rule for **every** mission the user keeps on the server: personal synced, hosted (running, ended or never started).
- **Freeze:** an upload from the owner to a mission that isn't covered is set aside (new reason, e.g. `not_covered`), as members' edits to a stopped mission are now. Today `entitlements.edit_counts` accepts the owner's edits always; that changes. Closes today's gap where a lapsed host keeps editing an ended mission and members keep getting the changes.
- **Removal sweep** (daily job, next to `end_idle_missions`): a mission uncovered for 30 days (grace, a SiteSettings value) is taken off the server like Delete today (soft deleted; every member row, the owner's included, turns `departing` with a new reason, e.g. `not_covered`; a `MissionDeparture` is recorded), so every device of every member copies it.
- **Copy window:** for this reason (and Keep on this device only), a device's acknowledgement does **not** remove the account's departing row: the row (and so the mission in the stream) stays for **30 days**, so each of the account's devices that comes online in that time makes its own copy. (Today the first device's ack removes the row and the others only get a "not here" notice.) The daily prune then removes the rows and the mission.
- **Keep on this device only** (new endpoint, owner, personal missions): the same departure at once, no grace.
- `/me/`'s count against `max_hosted_missions` includes personal synced missions (it already counts every owned, not deleted mission).

### App

- Sync to cloud = Start sharing's personal path (`checkRows` problems check, `shareMission` copy, wait for upload) without calling `/start/`.
- The departure handler (`src/features/sharing/departures.ts`) handles the new reasons: copy, then a notice that says what happened and the next step (subscription ended → See plans; a member: the host's mission is no longer shared, your copy is kept).
- Set-aside `not_covered` edits show the way other set-asides do, with a next step (See plans).
- A warning while frozen, before removal (e.g. on the card or the ⋯ sheet: "Your subscription ended. Synced until <date>, then kept on each device only"), so the removal is never a surprise.
- Dev menu: a way to run the removal sweep for the signed-in account now, skipping the grace (dev-only endpoint behind `SUBSCRIPTION_TEST_GRANTS`), so lapse can be tested without waiting 30 days.

## Constraints

- Contract lives in `api/` (serializers → OpenAPI → generated types in `map/`). Migrations additive first.
- Copy says "device", never "phone"; messages say what happened and what to do next.
- Sheets are `FormSheet` routes.
- Release checks in root `docs/release-checks.md` get new rows.

## Left to the builder

- The personal field's name and shape (boolean vs. a `kind`), and whether "never started" is derived from `started_at` or stored.
- How the server tells a personal upload from a shared one (a field on the mission row the app uploads, most likely).
- Exact copy for the tag, the row, the notice and the cap message (following the glossary).
- How the sweep batches and how it's logged.

## Decided after the builder check (owner, 2026-12-02)

- Every device that comes online within 30 days gets its copy (the copy window above), not only the first.
- Keep on this device only exists; Delete removes from all devices.
- The freeze-then-remove rule covers hosted missions too (ended, or never started), not only personal ones: the server keeps a user's missions only while they pay.

## Calls made for the owner to check

- Op Pass doesn't cover personal sync.
- 30 days for both the grace and the copy window.
- Keep on this device only has no grace.
- A frozen-mission warning with its removal date.

## Update (2026-12-02, after Task 4)

- Abandoned Starts (uploaded for sharing but never started) now show as **SYNCED** in Personal, not in Hosting. This supersedes the builder-check call under Server ("stay in Hosting, as today"): every uploaded mission starts `sync_only`, and Start sharing clears it, so grouping follows that mark.
