# Batch 2: mission code, leaving and offline, automated — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Maestro flows 74–79 for the mission code, joining by code, leaving (with the API as the account's other
device) and the offline cases around ending and starting a mission, with landscape where the layout changes.

**Architecture:** As batch 1: flows in `map/.maestro/flows/` drive the Pixel 7a as test user 1; test user 2 (and test
user 1's "other device") act through `map/.maestro/scripts/api.js` against staging. No app or server change.

**Tech Stack:** Maestro 2.14, staging API.

**Spec:** `docs/superpowers/specs/2026-12-19-mission-code-leaving-e2e-design.md`

## Global Constraints

- Everything in batch 1's plan's Global Constraints holds (run with `OTA=1`, twice; standard start; words copied from
  `src/features/**/messages.ts`; flows that rotate or go offline get `onFlowComplete` that turns them back; never
  print `.env.local`; no trailers; no push without the owner's OK).
- Lists in a panel scroll with swipes inside the panel (`repeat … while notVisible`), never `scrollUntilVisible`.
- A "goes" or "not again" check is preceded by its "there" check, and a not-visible check after a load waits first.
- User 2 runs one mission at a time: end the first before starting another.
- Where flow 19, 20, 21, 28 or 51 already checks something, don't repeat it; reference it in the flow's header.

## Review Focus

- The clipboard check proving nothing (pasting into a field that already holds the code).
- Landscape checks that pass in portrait too (assert the orientation-specific placement, not just visibility).
- "One copy, not two" counted while sync is still settling (wait for the count to be stable).
- An offline unit that never reached the device's database (check it shows before going online).
- The "Request sent" toast matching an earlier toast.

---

### Task 1: `resetCode` and flow 74, the mission code on the ⋯ sheet
**Files:** Modify `map/.maestro/scripts/api.js` (`resetCode`: MISSION_ID → `output.joinCode`, POST
`missions/<id>/join-code/reset/`); create `map/.maestro/flows/74-mission-code-sheet.yaml`.
- [ ] Write flow 74 per the spec; run twice → `[Passed]` both; commit `e2e: flow 74, the mission code on the ⋯ sheet;
  resetCode`.

### Task 2: Flow 75, joining by code
**Files:** create `map/.maestro/flows/75-join-by-code.yaml`.
- [ ] Write per the spec (signed-out sheet; sheet offers; boxes typing/backspace/paste both forms; landscape all
  eight `code-box-0..7` visible; with the dash → "Request sent to Maestro Host" and the request card). Run twice;
  commit `e2e: flow 75, joining by code: the sheet, the code boxes, the dash, landscape`.

### Task 3: Flow 76, reset code, the rest
**Files:** create `map/.maestro/flows/76-reset-code-rest.yaml`.
- [ ] Write per the spec; run twice; commit `e2e: flow 76, reset code: the hint, an earlier request approved, a
  member's open code switches`.

### Task 4: Flow 77, leaving offline and from the other device
**Files:** create `map/.maestro/flows/77-leave-offline-and-elsewhere.yaml`.
- [ ] Write per the spec; run twice; commit `e2e: flow 77, leave offline; leaving on the account's other device;
  queued edits land in the copy`.

### Task 5: Flow 78, gone while open, the rest
**Files:** create `map/.maestro/flows/78-gone-while-open.yaml`.
- [ ] Write per the spec; run twice; commit `e2e: flow 78, gone while the map is open: Open my copy, no copy, back`.

### Task 6: Flow 79, ended and started, the member's side
**Files:** create `map/.maestro/flows/79-ended-and-started-member.yaml`.
- [ ] Write per the spec; run twice; commit `e2e: flow 79, ended and started as a member; edits while stopped go to a
  copy; the Activity dot`.

### Task 7: Release checks rows
**Files:** modify `docs/release-checks.md`.
- [ ] Mark the spec's rows Automated with flow numbers, split what stays Hand, reword "End"; commit
  `docs: release checks automated by flows 74-79`.
