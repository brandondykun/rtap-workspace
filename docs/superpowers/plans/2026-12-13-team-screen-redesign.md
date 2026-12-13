# Team screen redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Rebuild Team (`map/src/features/sharing/TeamScreen.tsx`) to the redesign: status, problems, You, Mission settings, Teammates.

**Architecture:** TeamFrame becomes one scrolling column in both orientations. SharingSection renders the title's status line and the status panel. New parts in `ui/`: `YouCard`, `TeammatesSection`. Two new form sheet routes: Invite choice and Learn more.

**Tech Stack:** Expo Router, NativeWind, jest + RNTL.

**Spec:** `docs/superpowers/specs/2026-12-13-team-screen-redesign-design.md`

## Global Constraints

- Copy only from `messages.ts` / `live/messages.ts`; the new lines are exactly as in the spec.
- Sheets are formSheet routes + FormSheet (`missionSheet` options), never a hand-built Modal.
- Say "device", never "phone". No flash of a wrong state: render nothing until read.
- Branch `feature/team-redesign` off map `feature/teammate-roles`.

## Review Focus

- A member who can add people (not owner): Invite, requests and pending invites, but no Mission settings or ⋯ Remove.
- Personal mission (role local): title, ON DEVICE, Start; no You or Teammates.
- Run state still loading: spinner, no Start / End flash.
- Your location switch while not running shows the paused / once-started line, not nothing.
- Over seats while stopped: red card, no Start, count red.

---

### Task 1: Copy
Files: `messages.ts`, `live/messages.ts`, their tests.
- [ ] Tests for `youDetail(rank, role, leader)` parts and the new constants; watch them fail.
- [ ] Add `YOUR_LOCATION_STATUS.notStarted|ended|stopped`, `STOP_LOCATIONS.help {title, body}`, `INVITE_CHOICE {title}`, `NO_ROLE`, `ADD_RANK_AND_ROLE`, `hostedBy`.
- [ ] Commit.

### Task 2: Status line and panel (SharingSection)
- [ ] Tests (TeamScreen sharing/seats describes): tag + members line under the title; each panel state; caption for ended/stopped; member card lines.
- [ ] Restructure SharingSection to take `title` and render title + status line + panel.
- [ ] Commit.

### Task 3: You card
- [ ] Tests: symbol, second-line variants, note only numbered/kept, Edit, Add rank and role opens Edit, Your location lines (incl. not running), Leave row for members.
- [ ] Build `ui/YouCard.tsx` (moves YourLocationCard in). Commit.

### Task 4: Mission settings + Learn more sheet
- [ ] Tests: owner-only section; Learn more opens `/team/stop-help`; sheet text.
- [ ] Route `src/app/team/stop-help.tsx` + `StopHelpSheet`. Commit.

### Task 5: Teammates, requests, invites, errors
- [ ] Tests: count excludes you; role symbols; + Invite opens `/team/invite-choice/[missionId]`; choice sheet opens scanner / Invite by ID; pending invites rows + updating line inside Teammates; requests after the panel; load error card.
- [ ] Build `ui/TeammatesSection.tsx`, `InviteChoiceSheet` + route. Commit.

### Task 6: One column in landscape
- [ ] Test: landscape renders `team-portrait`-style single scroll. Drop the two-column frame. Commit.

### Task 7: Docs
- [ ] Root `docs/superpowers/specs/2026-11-25-sharing-copy.md` and `docs/release-checks.md`. Commit root.
