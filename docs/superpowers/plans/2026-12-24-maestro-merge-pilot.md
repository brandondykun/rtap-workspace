# Maestro merge pilot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Merge three groups of flows (Quick plot, Team menu, Plan display: 10 flows → 3), prove no check was lost, and measure how much time merging saves on the iOS Simulator and the Pixel, so the owner can decide on the rest.

**Architecture:** Each merged flow has one setup at the top and sections (one per old flow) separated by a cheap reset through `scripts/api.js`. A Node script compares the checks in the old flows (git, baseline 21f0cd7f) with the merged ones. A second Node script splits a run's time into setup, resets, checks and Maestro overhead from Maestro's `commands.json`.

**Tech Stack:** Maestro 2.14 YAML flows, Node (plain `.mjs`, no dependencies, `node:test` for the scripts' tests), `scripts/e2e.sh`.

**Spec:** `docs/superpowers/specs/2026-12-24-maestro-suite-merge-design.md`

## Global Constraints

- Lose no check: every check in the old flows is in a merged flow, or named as moved/dropped with a reason.
- Each merged flow: about 6–10 checks' worth of old flows, under ~12 minutes on iOS.
- Every merged flow passes twice in a row on the iOS Simulator and twice on the Pixel before it counts.
- One device runs at a time (shared test users); delete `build/maestro/**/device-*.log` during iOS runs.
- No app changes. Staging only. No commit trailer. Pushes and OTAs need the owner's OK.
- Commits: flows and scripts in `map/`; docs in root, separately.
- Nothing past the pilot is built before the owner decides.

## Review Focus

- A section passing only because the one before it left state behind (a mission, a plan, landscape): each section's heading names its start state, and the reset makes it so.
- The coverage script matching a check by accident (a short pattern like "Save" found elsewhere): it compares whole checks (command + selector), not substrings.
- A merged flow failing early hides later sections' checks: the timing report counts how many old flows' sections ran.
- `onFlowComplete` (flow 70's landscape undo) only runs at the end of the merged flow: the landscape section goes last.
- Timing skewed by one stalled step (the Mac asleep: a 61-minute tap on 2026-12-23): the timing script reports the median as well as the total, and flags any step over 120 s.

---

### Task 1: Check-coverage script

**Files:**
- Create: `map/scripts/e2e-coverage.mjs`
- Test: `map/scripts/e2e-coverage.test.mjs`

**Interfaces:**
- Produces: `checksOf(yamlText: string): string[]` — one normalized string per check: `assertVisible`, `assertNotVisible`, `extendedWaitUntil` (visible/notVisible with its selector), `assertTrue`, and `runScript` of `api.js` whose `ACTION` starts with `expect`. Normalized = command name + selector fields sorted by key, whitespace collapsed; `${…}` kept as written.
- Produces: CLI `node scripts/e2e-coverage.mjs --base 21f0cd7f --old 04,11,43 --new flows/m02-quick-plot.yaml [--allow allowed.txt]` → prints each old check missing from the new file(s) as `NN: <check>`; exit 1 if any are missing and not listed in `--allow` (one normalized check per line, with `# reason`).

- [ ] **Step 1: Write the failing tests** (`node:test`):
  - `checksOf` on a snippet with `assertVisible: "Easting"` and an `extendedWaitUntil: {visible: {id: "x"}, timeout: 5000}` returns two checks, and the timeout doesn't change the second (timeouts may differ after merging).
  - Same check written as `assertVisible: "A"` and `- assertVisible:\n    text: "A"` normalize equal.
  - A `tapOn` and a `runScript` with `ACTION: reset` produce no checks; `ACTION: expectPositions` produces one including its env other than `AS`.
  - CLI on two temp files: an old check absent from new → exit 1 and it's printed; listed in `--allow` → exit 0.
- [ ] **Step 2:** `cd map && node --test scripts/e2e-coverage.test.mjs` → FAIL (module missing).
- [ ] **Step 3:** Implement. Parse YAML with a small line-based reader of the flow subset the suite uses (top-level `- command:` items and their indented maps), since the repo has no YAML dependency for scripts; reading old files with `git show <base>:map/.maestro/flows/<NN>-*.yaml` (glob by `git ls-tree`).
- [ ] **Step 4:** `node --test scripts/e2e-coverage.test.mjs` → PASS.
- [ ] **Step 5:** Commit `map`: `e2e: e2e-coverage script lists old flows' checks missing from merged flows`.

### Task 2: Timing script

**Files:**
- Create: `map/scripts/e2e-timing.mjs`
- Test: `map/scripts/e2e-timing.test.mjs`

**Interfaces:**
- Produces: CLI `node scripts/e2e-timing.mjs <run dir> <runner output .txt>` → per flow: wall time (from the `[Passed]/[Failed] name (Xm Ys)` lines), time in `fresh-signed-out`, `sign-in-user*`, `reset-*` and `take-update` subflows (setup), time in subflows named `section-reset*` (resets), other steps (checks and actions), and wall minus steps (Maestro overhead); totals, medians, and any single step over 120 s flagged.
- Consumes: Maestro's `<run dir>/<flow name>/commands.json` (entries with `command` and `metadata.duration` ms; nested `runFlowCommand` has `sourceDescription`).

- [ ] **Step 1: Failing tests** on a fixture run dir (two flows, hand-written `commands.json`, a runner `.txt`): setup, resets and steps sum as expected; nested subflow time is counted once (only the outermost named subflow); a 130 s step is flagged.
- [ ] **Step 2:** `node --test scripts/e2e-timing.test.mjs` → FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** → PASS.
- [ ] **Step 5:** Commit `map`: `e2e: e2e-timing script splits a run's time into setup, resets, steps and Maestro overhead`.

### Task 3: Baseline timing of the 10 old flows

- [ ] **Step 1:** On the Simulator, with the old flows 04 11 43 68 69 70 71 83 84 85 in `.maestro/rerun/flows/`: `cd map && OTA=1 PLATFORM=ios MAESTRO_DRIVER_STARTUP_TIMEOUT=180000 caffeinate -i scripts/e2e.sh .maestro/rerun` (with the device-log cleaner). Expected: 10 pass (they passed on 2026-12-23). A failure is rerun once; a flow failing twice is reported, not fixed here.
- [ ] **Step 2:** `node scripts/e2e-timing.mjs <run dir> <output>` → saved to `build/e2e-timing/old-ios.txt`.
- [ ] **Step 3:** Same on the Pixel (`PLATFORM=android`), Simulator shut down first → `old-android.txt`. If the Pixel's preview build can't take the current OTA (fingerprint), run without `OTA=1` and note that flows 83–85 then test the build's embedded JS.

### Task 4: Shared section reset

**Files:**
- Create: `map/.maestro/subflows/section-reset-signed-in.yaml`

**Interfaces:**
- Produces: a subflow, from any screen of a signed-in user 1: close what is open (`go-back.yaml` until `missions-screen` or LAYERS; from a map: menu → Back to missions), `reset-both.yaml` (server: users 1 and 2 reset, plans ended, missions deleted), optional env `PLAN` (`testPlan` for user 1); then the app asked again (`pressKey: home` + `launchApp: {stopApp: false}`, as flows already do to refresh `/me`) and wait until `No missions yet` (timeout 45 s). Ends on Missions, signed in as user 1, nothing on the device or server.

- [ ] **Step 1:** Write it. Verified in Task 6 (the Team menu flow uses it between every section).

### Task 5: Merged flow m02 Quick plot (04, 11, 43)

**Files:**
- Create: `map/.maestro/flows/m02-quick-plot.yaml` (`name: Quick plot`)
- Delete: `flows/04-*.yaml`, `flows/11-*.yaml`, `flows/43-*.yaml`

- [ ] **Step 1:** Setup once: `fresh-signed-out`, `open-new-mission`. Sections 04, 11, 43 in that order, each starting with Quick plot closed on the map (between sections: `hide-keyboard` then Cancel / ✕ until `quick-plot-entry` is gone), each opening it with `open-quick-plot.yaml`. Each section's heading: `# ── 04 Mission and quick plot (release checks: …) · starts: on the map, Quick plot closed`. Flow 04's own mission-create checks stay in section 04 (the setup's `open-new-mission` is that check).
- [ ] **Step 2:** `node scripts/e2e-coverage.mjs --base 21f0cd7f --old 04,11,43 --new .maestro/flows/m02-quick-plot.yaml` → exit 0.
- [ ] **Step 3:** Run m02 on the Simulator twice in a row → both `[Passed] Quick plot`.
- [ ] **Step 4:** Commit `map`: `e2e: Quick plot flows 04, 11 and 43 merged into m02`.

### Task 6: Merged flow m20 Team menu (68, 69, 71, 70)

**Files:**
- Create: `map/.maestro/flows/m20-team-menu.yaml` (`name: Team menu`, `onFlowComplete: setOrientation PORTRAIT` from 70)
- Delete: `flows/68-*.yaml` … `flows/71-*.yaml`

- [ ] **Step 1:** Setup once: `fresh-signed-out`, `reset-both`, `sign-in-user1`, the two waits (`No missions yet`, callsign toast gone). Sections 68, 69, 71, 70 (landscape last), with `section-reset-signed-in.yaml` between them; each section then does its own old steps after its old setup (user 2's name and rank, `myPublicId`, user 2 creating "Maestro Host", `join-host-mission`).
- [ ] **Step 2:** Coverage `--old 68,69,70,71 --new .maestro/flows/m20-team-menu.yaml` → exit 0.
- [ ] **Step 3:** Simulator twice → both `[Passed] Team menu`.
- [ ] **Step 4:** Commit `map`: `e2e: Team menu flows 68-71 merged into m20, with a shared section reset`.

### Task 7: Merged flow m31 Plan display (84, 83, 85)

**Files:**
- Create: `map/.maestro/flows/m31-plan-display.yaml` (`name: Plan display`)
- Delete: `flows/83-*.yaml`, `flows/84-*.yaml`, `flows/85-*.yaml`

- [ ] **Step 1:** Setup once: `fresh-signed-out`, `reset-both`. Section 84 first (it starts signed out and signs in itself), then `section-reset-signed-in` (no plan) → 83 (starts with nothing; it adds the pass and the plan through the API itself), then `section-reset-signed-in` with `PLAN: squad` → 85.
- [ ] **Step 2:** Coverage `--old 83,84,85` → exit 0.
- [ ] **Step 3:** Simulator twice → both `[Passed] Plan display`.
- [ ] **Step 4:** Commit `map`: `e2e: Plan display flows 83-85 merged into m31`.

### Task 8: Pilot timing and the Pixel

- [ ] **Step 1:** m02, m20, m31 on the Simulator (the second of Step 3's passes may be this run) → `node scripts/e2e-timing.mjs …` → `build/e2e-timing/new-ios.txt`.
- [ ] **Step 2:** Simulator off; the three on the Pixel twice in a row (same OTA note as Task 3) → both passes `[Passed]` ×3; timing → `new-android.txt`.
- [ ] **Step 3:** Root `docs/release-checks.md`: the rows citing 04, 11, 43, 68–71, 83–85 now cite m02, m20, m31; the intro's "Automated (NN)" line also names `mNN` merged flows. Commit root: `docs: release checks cite the merged pilot flows m02, m20 and m31`.

### Task 9: Report to the owner

- [ ] **Step 1:** Report, per platform: old vs new total for the 10 flows' checks, split into setup, resets, steps, Maestro overhead; whether Maestro's overhead scaled with flows or with steps; the projected full-suite and `ios-quick` times if every group merges the same way; the further levers costed with those numbers. Then stop for the owner's decision (spec: "Nothing past the pilot is built before that").
