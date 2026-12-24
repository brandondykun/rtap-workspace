# Maestro full merge Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Merge the remaining 95 flows into the spec's groups (m01–m34 with the pilot's m02, m20, m31), lose no check, prove each merged flow on both devices, then measure full runs and report.

**Architecture:** Same shape as the pilot (`docs/superpowers/plans/2026-12-24-maestro-merge-pilot.md`): one setup at the top of each `mNN` flow, one section per old flow (a heading comment naming the old flow, its release-check rows and its start state), a cheap reset between sections. Work goes in waves by setup kind; each wave's flows are verified on the Simulator, then the Pixel, while the next wave is written.

**Tech Stack:** Maestro YAML flows, `scripts/e2e.sh`, `scripts/e2e-coverage.mjs` (+ `.maestro/coverage-allow.txt`), `scripts/e2e-timing.mjs`, `.maestro/scripts/api.js`.

**Spec:** `docs/superpowers/specs/2026-12-24-maestro-suite-merge-design.md` (owner's go-ahead for the full merge: 2026-12-24, after the pilot report).

## Global Constraints

- Lose no check: `node scripts/e2e-coverage.mjs --base 21f0cd7f --old <NN,…> --new .maestro/flows/mNN-*.yaml --allow .maestro/coverage-allow.txt` exits 0 for every merged flow; each allow line has a `# reason`.
- Each merged flow under ~12 minutes on the iOS Simulator; a flow over it on its first passing run is split in two (`mNNa`, `mNNb`).
- Every merged flow passes twice in a row on the iOS Simulator and twice on the Pixel before it is committed as done.
- One device runs at a time (shared test users 1–5); delete `build/maestro/**/device-*.log` during runs.
- iOS: `MAESTRO_DRIVER_STARTUP_TIMEOUT=180000 OTA=1 PLATFORM=ios caffeinate -i scripts/e2e.sh .maestro/rerun`. Pixel: `PLATFORM=android caffeinate -i scripts/e2e.sh .maestro/rerun`. (Both builds are from 2026-12-24 and carry today's JS.)
- `android-only` stays a tag; an Android-only old flow inside a mixed group becomes a `when: platform: Android` section.
- No app changes. Staging only. No commit trailer. Pushes need the owner's OK: ask once, at the end.
- Commits: flows in `map/` (one commit per merged flow, after its passes, message lists old → new); docs in root.
- Old flow files are deleted in the same commit as their merged flow.

## Review Focus

- A section passing only because an earlier one left state (a mission, a plan, a signed-in account, a toast): each heading names its start state and the reset before it makes it so; signed-out sections use mission names unique to the section.
- Device-wide state leaking into the next section (airplane mode, landscape, location permission off): the section undoes it as its own last steps, and the flow's `onFlowComplete` holds the union of the old flows' undo steps for a failure mid-section.
- A section that needs a fresh install (first run, the Terms gate, an empty Missions list signed out) placed after another section: it goes first, or keeps `fresh-signed-out` at its top.
- User 4 sections (create, confirm, change password, delete): each old flow's own account setup stays at its section's top, so order inside the group doesn't matter.
- Server-side settings changed by a section (hosted-missions limit, published Terms version, plans, passes): the section-reset's `reset-both` puts them back; a section that changes one not covered by `reset-both` undoes it itself and in `onFlowComplete` (flow 90's `setLimit 100`).

---

### Task 1: Tooling for the rest

**Files:**
- Create: `map/.maestro/subflows/section-reset-signed-out.yaml`
- Modify: `map/scripts/e2e.sh` (an `ios-quick` option)

**Interfaces:**
- Produces: `section-reset-signed-out.yaml` — from any screen, signed out: the same close-what's-open loop as `section-reset-signed-in.yaml` (map → menu → Back to missions; else go-back while `Close|Back` shows), then waits for `id: missions-screen`. Nothing else (no data cleared).
- Consumes (unchanged): `section-reset-signed-in.yaml` with optional `PLAN`.
- Produces: `QUICK=1 scripts/e2e.sh …` adds `--include-tags ios-quick` to Maestro's arguments.

- [ ] **Step 1:** Write `section-reset-signed-out.yaml` by taking the close loop from `section-reset-signed-in.yaml`.
- [ ] **Step 2:** Add `QUICK` to `scripts/e2e.sh` (documented in its header comment with the other options). Check: `QUICK=1 PLATFORM=ios bash -x scripts/e2e.sh .maestro/rerun 2>&1 | grep -m1 include-tags` shows `--include-tags ios-quick` (stop the run after the line appears).
- [ ] **Step 3:** Commit `map`: `e2e: section reset for signed-out merged flows; QUICK=1 runs the ios-quick flows`.

### Task 2: Wave 1, signed out

Groups (spec numbering; flow file `mNN-<area>.yaml`, `name:` the area):

| mNN | Old flows | Order and notes |
|---|---|---|
| m01 Welcome and accounts | 01, 02, 60, 62, 64, 03 | 01 first (it clears state itself); 03 last as a `when: platform: Android` section; user 4 sections keep their own server setup |
| m03 Units and points | 06, 49, 44, 45 | split if over 12 min (49 is long) |
| m04 Map tools | 99, 102, 100 | 100 last (location off) |
| m05 Layers | 12, 50, 13 | |
| m06 Missions list and settings | 96, 09, 14, 48, 97, 47 | 96 first (first run needs a fresh install), its landscape undone before 09 |
| m07 Offline | 07 | `git mv` to `m07-offline.yaml` only (unchanged, already passing; no reruns) |

Tags: `ios-quick` on m01, m03, m04.

For each merged flow (not m07):
- [ ] **Step 1:** Write it: setup = the old first section's setup; sections in the order above, `section-reset-signed-out` between them; each old flow's steps after its own setup lines (drop only the setup the flow already did).
- [ ] **Step 2:** Coverage command (Global Constraints) → exit 0.
- [ ] **Step 3:** Put the wave's flows in `.maestro/rerun/flows/`; Simulator run. Fix failures by reading the failed step's screenshot and `commands.json` (Simulator ignored taps → the retry subflows; a section relying on earlier state → fix the reset or the order). Rerun until each flow has two passes in a row.
- [ ] **Step 4:** Pixel, same until two passes in a row each.
- [ ] **Step 5:** Commit each flow with its old files deleted: `e2e: <area> flows NN, NN… merged into mNN`. `git mv` for m07.

### Task 3: Wave 2, user 4 and user 1 without a plan

| mNN | Old flows | Order and notes |
|---|---|---|
| m08 Confirm email and password | 61, 63 | each keeps `sign-in-user4` and its account setup |
| m09 Delete and restore | 65 | `git mv` only |
| m10 Accounts behind the Terms | 94 | `git mv` only; tag `ios-quick` (one-line tag edit, then 2 Simulator passes) |
| m11 Account and callsign | 05, 10, 56, 55, 46 | 10 signs out: give the next section `sign-in-user1`; 46 last (landscape) |
| m12 Personal missions and Terms | 08, 53, 17, 42 | 17 publishes a Terms version: reset-both after it; 42 last, Android section |
| m13 Two accounts on one device | 27, 58 | each keeps its full setup (two accounts on the device) |

Signed-in groups use `section-reset-signed-in` between sections. Tags: `ios-quick` on m10, m11.

- [ ] **Steps 1–5:** as Task 2.

### Task 4: Wave 3, user 1 with user 2, no plan

| mNN | Old flows | Order and notes |
|---|---|---|
| m14 Invites | 15, 18, 24 | |
| m15 Join requests | 19, 75, 74 | 75 starts signed out: first, then sign-in; 74 last (landscape, Android airplane) |
| m16 Leaving and removal | 20, 21, 78, 77, 79 | 77, 79 last as Android sections, each turning airplane mode off as its last step |
| m17 Mission identity | 22, 23, 32, 40 | |
| m18 Not live and sharing basics | 28, 30, 35, 98 | |
| m19 Location sharing | 41, 59, 66, 67, 73 | 59 signs out; 73 last, Android section |
| m21 Map labels | 105 | `git mv` only |

Tags: `ios-quick` on m15.

- [ ] **Steps 1–5:** as Task 2.

### Task 5: Wave 4, user 1 on Battalion

| mNN | Old flows | Order and notes |
|---|---|---|
| m22 Asking to join and approving | 16, 31, 76, 51 | |
| m23 Host and members | 25, 26, 95 | |
| m24 Running missions | 29, 37, 38 | |
| m25 Activity | 39, 54 | |
| m26 Team and locations | 52, 72, 87, 103 | 87 then 103 last (landscape; Android section) |
| m27 Account on a plan | 57, 90 | 90's `setLimit 100` in its own last steps and in `onFlowComplete` |
| m28 Long lists | 101, 104 | |

Every `section-reset-signed-in` here passes `PLAN: battalion`. Tags: `ios-quick` on m26.

- [ ] **Steps 1–5:** as Task 2.

### Task 6: Wave 5, user 1 on Squad

| mNN | Old flows | Order and notes |
|---|---|---|
| m29 Seats | 33, 34 | |
| m30 Starting to share | 36, 82, 80 | 36's setup has no reset-both: the merged setup has it; 80 last (landscape, `PASS: platoon` at its sign-in) |
| m32 Passes | 81, 89 | |
| m33 Cloud sync | 86, 93 | |
| m34 Lapse and sweep | 88, 91, 92 | 92 last (Android airplane) |

Resets pass `PLAN: squad`. Tags: `ios-quick` on m30.

- [ ] **Steps 1–5:** as Task 2.

### Task 7: Release checks, full runs, report

- [ ] **Step 1:** `docs/release-checks.md`: every "Automated (NN)" naming an old flow names its `mNN`; the intro says releases need the full suite on both platforms and `QUICK=1` is for routine iOS runs. Check: `grep -oE 'Automated \([^)]*\)' docs/release-checks.md | grep -E '\b[0-9]{2,3}\b'` lists nothing. Commit root.
- [ ] **Step 2:** Full suite once on the Simulator and once on the Pixel (all `mNN` flows) → `node scripts/e2e-timing.mjs <run>/<ts>/ <output>` → `build/e2e-timing/full-ios.txt`, `full-android.txt`. Also one `QUICK=1` Simulator run → `quick-ios.txt`.
- [ ] **Step 3:** Coverage over everything: `--old` all 105 old numbers, `--new` all `mNN` files → exit 0.
- [ ] **Step 4:** Final whole-branch review (fresh reviewer), its fix pass, then report to the owner: full iOS, full Pixel and quick times against the old ~8 h / ~3.5 h; every ruling; deferred minors; ask to push.
