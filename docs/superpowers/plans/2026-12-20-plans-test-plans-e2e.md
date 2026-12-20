# Batch 3: plans, passes and sharing states, automated — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Maestro flows 80–87 for Start with…, the Op Pass end line, a full mission, Team's sharing states, the plan
chip and badge, the empty Hosting and Joined cards, run tags, Sync to cloud on one device, and Team in landscape.

**Architecture:** As batches 1 and 2: flows in `map/.maestro/flows/` drive the Pixel 7a as test user 1; test user 2
acts through `map/.maestro/scripts/api.js` against staging, and test plans and passes come from `testPlan` /
`testPass` (and `PLAN` / `PASS` on `sign-in-user1.yaml`). No app or server change.

**Tech Stack:** Maestro 2.14, staging API.

**Spec:** `docs/superpowers/specs/2026-12-20-plans-test-plans-e2e-design.md`

## Global Constraints

- Everything in batch 1's and 2's Global Constraints holds (run with `OTA=1`, twice; standard start; words copied
  from `src/features/**/messages.ts` and `src/features/purchases/messages.ts`; flows that rotate or go offline get
  `onFlowComplete` that turns them back; in-panel swipes, never `scrollUntilVisible`; a "goes" check after its
  "there" check; never print `.env.local`; no trailers; no push without the owner's OK).
- One running mission per host: end the first before starting another.
- A plan or pass given after sign-in reaches the app only after `/me` is asked again (reopen Account or Plans, or
  Start, which asks again); prefer giving it before sign-in.
- Where flows 08, 28, 29, 33–38, 53 or 57 already check something, don't repeat it; reference them in the header.

## Review Focus

- A Start with… check passing because the sheet never opened and the mission started on the subscription (assert
  the sheet's title before choosing, and the seat count after).
- The two "Sharing stops" lines matched by a pattern loose enough to match each other.
- A badge or chip check reading a stale `/me` (wait for the new state, then assert the old one gone).
- Run tags read before sync delivers the host's change to the member (wait for the new tag).
- Sync to cloud's SYNCED read before the upload finished (check the server with `expectOnServer`).

---

### Task 1: Flow 80, Start with…
**Files:** create `map/.maestro/flows/80-start-with.yaml`.
- [ ] Write per the spec: Squad + Platoon pass (sheet title "Start with", both options, landscape button reachable,
  start with the pass → "/30", Account "In use on"); end it; Squad alone on a second mission starts at once; reset
  with a pass alone → sheet; two Squad passes → " · 2 unused". Run twice; commit `e2e: flow 80, Start with…`.

### Task 2: Flow 81, pass end and a full mission
**Files:** create `map/.maestro/flows/81-pass-end-and-full.yaml`.
- [ ] Write per the spec (both pass lines, the switch past 9; full: count, "No seats left…", See plans → Plans;
  Use an Op Pass → Use pass → n / 30). Run twice; commit `e2e: flow 81, the Op Pass end line and a full mission`.

### Task 3: Flow 82, Team sharing states
**Files:** create `map/.maestro/flows/82-team-sharing-states.yaml`.
- [ ] Write per the spec (host: Not started, Live, Ended By you, Stopped By itself via `makeIdle`, too many members
  via `fillSeats` past the plan then End; member: each state's line with user 2 hosting). Run twice; commit
  `e2e: flow 82, Team's sharing states, host and member`.

### Task 4: Flow 83, plan chip, badge and Op Passes on Account
**Files:** create `map/.maestro/flows/83-plan-chip-badge-passes.yaml`.
- [ ] Write per the spec (`plan-chip` label; `account-badge-op_pass` / `account-badge-subscription` / none; Account's
  Op Passes row before and after a start; the chip opens Plans). Run twice; commit `e2e: flow 83, the plan chip, the
  avatar badge and Op Passes on Account`.

### Task 5: Flow 84, empty Hosting and Joined
**Files:** create `map/.maestro/flows/84-empty-hosting-joined.yaml`.
- [ ] Write per the spec (each Hosting card state; Join a mission opens the join sheet; hidden while searching;
  "Sharing needs a plan or pass" → See plans → `PLANS_SUBTITLE_TO_START`). Run twice; commit `e2e: flow 84, the
  empty Hosting and Joined cards; See plans to start sharing`.

### Task 6: Flow 85, run tags
**Files:** create `map/.maestro/flows/85-run-tags.yaml`.
- [ ] Write per the spec (host cards NOT STARTED, LIVE, ENDED By you, STOPPED By itself; the member's card follows
  user 2's Start and End). Run twice; commit `e2e: flow 85, run tags on Missions`.

### Task 7: Flow 86, Sync to cloud on one device
**Files:** create `map/.maestro/flows/86-sync-to-cloud.yaml`.
- [ ] Write per the spec (no subscription, then pass alone: "Sync needs a subscription", Not now, See plans; with a
  plan: Uploading…, SYNCED, `expectOnServer`; started → Hosting, stays after End; a synced mission deleted → off the
  server). Run twice; commit `e2e: flow 86, Sync to cloud on one device; grouping; delete from the cloud`.

### Task 8: Flow 87, Team in landscape
**Files:** create `map/.maestro/flows/87-team-landscape.yaml`.
- [ ] Write per the spec (host's Team rotated: sections stacked, the last section reached by swiping; portrait on
  complete). Run twice; commit `e2e: flow 87, Team in landscape`.

### Task 9: Release checks rows
**Files:** modify `docs/release-checks.md`.
- [ ] Mark the spec's rows Automated with flow numbers, split what stays Hand (store, looks, second device, lapse);
  commit `docs: release checks automated by flows 80-87`.
