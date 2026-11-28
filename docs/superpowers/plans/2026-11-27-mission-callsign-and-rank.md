# Callsign and Rank per Mission Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A member can set a callsign and rank for one mission (defaulting to the account's); callsigns are unique within a mission, with clashes settled automatically and explained.

**Architecture:**
- **Server:** override columns on `MissionMember` (`mission_callsign`, `mission_rank`, `callsign_note`). The existing synced `callsign` and `rank` keep meaning "shown in this mission".
  - One server module, `missions/identity.py`, owns the rules: what's shown, numbering, joins, account changes.
  - A new request sets the member's own values.
- **App:** reads the new synced columns. It adds:
  - a Team sheet to set them;
  - notes on Team and one-time notices on Missions;
  - Activity wording for automatic changes;
  - explanation lines and an About section.

**Tech Stack:** Django REST Framework + PowerSync (api), Expo SDK 57 / expo-router, NativeWind, PowerSync, jest + RNTL (map).

**Spec:** `docs/superpowers/specs/2026-11-27-mission-callsign-and-rank-design.md` (root repo)

## Global Constraints

- **Branches:** check each repo's branch first.
  - `api/`: create `feat/mission-identity` from the current HEAD (`feat/names-and-rank`).
  - `map/`: create `feat/mission-identity` from the current HEAD (`feat/settings-screen`).
- **Commits:**
  - One per repo per task; all api tasks land before any map task.
  - Root-repo doc changes are committed in the root repo.
  - No commit trailers. Never push. Don't run prettier.
- **Migrations:** new columns have `db_default` (api migrations skill). Never remove or rename app local-table keys; only add.
- **API types:** never hand-write them. Run `npm run gen:api` in `map/` after the api is up with Task 3.
- **Checks:**
  - **api:** `docker compose exec -T web python -m pytest -q` and `docker compose exec -T web ruff check .`
  - **map:** `npx tsc --noEmit`, `npx eslint src`, `npx jest`
  - Known load-flaky map suites that pass alone: departures, sync-controller, primitives, CreateMissionScreen, EditUnitMenu, AddUnitMenu.failure, MissionsScreen.roles.
- **Callsign rules:**
  - Max 16 characters, `[A-Z0-9][A-Z0-9 -]*`.
  - Normalized means trimmed, capitals, and runs of spaces collapsed to one.
  - Rank max 24.
- **Numbering:**
  - The lowest free `"<base> <n>"` for n ≥ 2.
  - `base` is the account callsign, cut (and right-trimmed) so the whole result fits 16 characters.
- **Notes:** `callsign_note` ∈ {`''`, `'numbered'`, `'kept'`}.
- **Uniqueness:** among the mission's **active** members only. Blank callsigns never clash and are never numbered.
- **Pressables:** every `Pressable` className contains `active:opacity-60` literally.
- **Messages:** every message says what happened and what to do next.
- **Copy (exact):**
  - Sheet title: `Callsign and rank`
  - Menu item: `Callsign and rank in this mission`
  - Sheet note: `Only in <mission>. Leave a field empty to use your account's: <CALLSIGN> · <RANK>.`
    - Drop ` · <RANK>` when the account has no rank.
  - Taken: `Another member of this mission already goes by <CALLSIGN>. Choose another.`
  - Team own-row notes:
    - numbered: `Another member already goes by <ACCOUNT>, so you're <SHOWN> here. Tap ⋯ to change it.`
    - kept: `Another member already goes by <ACCOUNT>, so you're still <SHOWN> here. Tap ⋯ to change it.`
    - set: `Set for this mission. Tap ⋯ to change it.`
  - Missions notices:
    - numbered: `Another member of <mission> already goes by <ACCOUNT>, so you're <SHOWN> there. Change it on its Team screen.`
    - kept: `Another member of <mission> already goes by <ACCOUNT>, so you're still <SHOWN> there. Change it on its Team screen.`
  - Default line (Settings Callsign, Account Callsign card, Name and rank sheet): `Your default. You can set a different callsign and rank in each mission on its Team screen.`
  - Activity, automatic numbering: actor `<OLD>`, text `is now <NEW> here: another member already goes by <OLD>`

## Review Focus

1. **Two members join one after the other with the same account callsign.** Expected: HAWK, then HAWK 2, then HAWK 3. Never two HAWKs. Pinned in Task 2.
2. **A 16-character callsign is numbered.** Expected: `ABCDEFGHIJKLMNOP` becomes `ABCDEFGHIJKLMN 2`, 16 characters. Pinned in Task 1.
3. **An account callsign change while the member set a callsign in one mission.** Expected: that mission is unchanged and logs nothing; their other missions follow. Pinned in Task 2.
4. **Saving the sheet offline or with a taken callsign.** Expected: the sheet stays open with the message and what was typed. Pinned in Task 5.
5. **The owner's own row.** Expected: a ⋯ with only "Callsign and rank in this mission", no Leave. Pinned in Task 5.

Plan ruling (deviation from the spec's event wording):
- A `kept` change leaves the shown callsign as it was, so it logs no event, following the spec's own rule ("logged whenever the callsign shown in that mission changes").
- The "stays … here" Activity wording is therefore never needed. The Missions notice and the Team note still explain `kept`.

---

### Task 1 (api): The columns, what's shown, and numbering

**Files:**
- Modify: `api/accounts/identity.py` (`normalize_callsign` collapses runs of spaces)
- Modify: `api/missions/models.py` (`MissionMember` fields; `save()` copies what's shown)
- Create: `api/missions/identity.py`
- Create: `api/missions/migrations/00NN_member_mission_identity.py` (generated)
- Test: `api/missions/tests/test_identity.py`, `api/accounts/tests/test_identity.py` (add a case)

**Interfaces:**
- Produces, in `missions/identity.py`:
  - `NUMBERED = "numbered"`, `KEPT = "kept"`.
  - `shown_callsign(member: MissionMember) -> str`: `member.mission_callsign or member.user.preferred_callsign`.
  - `shown_rank(member: MissionMember) -> str`: `member.mission_rank or member.user.rank`.
  - `taken_callsigns(mission: Mission, *, excluding_user) -> set[str]`: shown callsigns of other active members, blanks dropped.
  - `numbered(base: str, taken: set[str]) -> str`: see Global Constraints.
- `MissionMember` gains:
  - `mission_callsign = CharField(max_length=16, blank=True, default="", db_default="")`;
  - `mission_rank = CharField(max_length=24, blank=True, default="", db_default="")`;
  - `callsign_note = CharField(max_length=16, blank=True, default="", db_default="")`.
- `MissionMember.save()` sets `callsign = shown_callsign(self)` and `rank = shown_rank(self)`. First and last names are still copied from the account.

- [ ] **Step 1: Write the failing tests**

```python
# missions/tests/test_identity.py
def test_numbered_takes_the_lowest_free_number():
    assert numbered("HAWK", {"HAWK"}) == "HAWK 2"
    assert numbered("HAWK", {"HAWK", "HAWK 2", "HAWK 4"}) == "HAWK 3"

def test_numbered_shortens_a_long_callsign_to_fit_16():
    assert numbered("ABCDEFGHIJKLMNOP", {"ABCDEFGHIJKLMNOP"}) == "ABCDEFGHIJKLMN 2"
    assert numbered("ABCDEFGHIJKLM OP", {"ABCDEFGHIJKLM OP"}) == "ABCDEFGHIJKLM 2"  # trailing space trimmed

def test_a_member_row_shows_its_mission_values_else_the_account_s():
    owner, m = make_user("o@x.com", callsign="RAVEN"), make_user("m@x.com", callsign="HAWK")
    m.rank = "SGT"; m.save()
    mission = make_mission(owner, members=[m])
    row = MissionMember.objects.get(mission=mission, user=m)
    assert (row.callsign, row.rank) == ("HAWK", "SGT")
    row.mission_callsign, row.mission_rank = "GHOST", "LT"; row.save()
    row.refresh_from_db()
    assert (row.callsign, row.rank) == ("GHOST", "LT")

def test_taken_callsigns_counts_other_active_members_only():
    # owner RAVEN, member HAWK active, member KITE departing, member with blank callsign
    assert taken_callsigns(mission, excluding_user=hawk) == {"RAVEN"}

# accounts/tests/test_identity.py
def test_normalize_callsign_collapses_spaces():
    assert normalize_callsign("  hawk   2 ") == "HAWK 2"
```

- [ ] **Step 2:** Run `docker compose exec -T web python -m pytest -q missions/tests/test_identity.py accounts/tests/test_identity.py`. Expected: FAIL (module, fields and functions missing).
- [ ] **Step 3: Implement.**
  - The fields and `makemigrations missions`.
  - `missions/identity.py`.
  - `save()` uses the shown values.
  - `normalize_callsign` collapses spaces.
- [ ] **Step 4:** Run the same tests, then the full api checks. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: mission callsign and rank columns; what a mission shows; numbering`

### Task 2 (api): Clashes, account changes, events, and settling existing duplicates

**Files:**
- Modify: `api/missions/identity.py`
- Modify: `api/missions/membership.py` (`join_mission` settles the joiner)
- Modify: `api/missions/signals.py` (`sync_member_identity` uses `follow_account`; the callsign event moves there)
- Modify: `api/missions/events.py`:
  - `record` takes the actor's shown callsign in that mission;
  - `record_member` uses the member's shown callsign;
  - `record_callsign_changed(mission, user, old, new, note="")`.
- Create: `api/missions/migrations/00NN_settle_duplicate_callsigns.py` (data migration, after Task 1's)
- Test: `api/missions/tests/test_identity.py`, `api/missions/tests/test_events.py` (update the earlier callsign-change cases)

**Interfaces:**
- Consumes: Task 1.
- Produces, in `missions/identity.py`:
  - `settle_join(member: MissionMember) -> None`. Call with the mission locked, before `joined` is logged.
    - A hand-set `mission_callsign` (note '') is kept if free; otherwise it's numbered from it.
    - With none, the account callsign is used; if taken, it's numbered.
    - Numbered results get note `numbered`.
    - No event (the `joined` event carries the shown callsign).
  - `follow_account(user, old_callsign: str) -> None`, called by the signal for each active membership in a live mission:
    - a hand-set callsign (note '' and `mission_callsign` set): unchanged, no event;
    - no override, new account callsign free: shown = the account's (clear `mission_callsign`/note);
    - no override, taken: `mission_callsign = <previous shown>`, note `kept`, no event (shown unchanged);
    - an automatic one (note set): the new account callsign if free, else `numbered(new)` with note `numbered`;
    - logs `callsign_changed` only where the shown callsign changed. `values` holds `{"callsign": new}`, plus `"note": "numbered"` when it was numbered.
- `events.record(...)` resolves `actor_callsign` from the actor's `MissionMember` row in that mission when it exists, else the account callsign.

- [ ] **Step 1: Write the failing tests**

```python
def test_joining_with_a_taken_callsign_is_numbered_in_order():
    # owner HAWK; a and b both HAWK accept invites one after the other
    assert shown(a_row) == ("HAWK 2", "numbered"); assert shown(b_row) == ("HAWK 3", "numbered")
    assert [e.subject_name for e in joined_events] == ["HAWK 2", "HAWK 3"]

def test_rejoining_keeps_a_free_hand_set_callsign_and_numbers_a_taken_one(): ...

def test_an_account_change_follows_where_free_and_keeps_the_old_one_where_taken():
    # m: HAWK in missions A and B; B has another member VIPER; m renames account to VIPER
    assert shown(m_in_A) == ("VIPER", ""); assert shown(m_in_B) == ("HAWK", "kept")
    assert events_in(A) == [("callsign_changed", "HAWK", {"callsign": "VIPER"})]
    assert events_in(B) == []

def test_a_hand_set_mission_callsign_ignores_account_changes():
    # m set GHOST in A; account HAWK -> VIPER
    assert shown(m_in_A) == ("GHOST", ""); assert events_in(A) == []

def test_an_automatic_callsign_follows_the_account():
    # m is HAWK 2 (numbered) in A; account HAWK -> KITE (free) -> shown KITE, note ''
    # event values {"callsign": "KITE"}; then account -> RAVEN (taken in A) -> "RAVEN 2", note numbered,
    # event values {"callsign": "RAVEN 2", "note": "numbered"}

def test_events_name_the_actor_by_their_callsign_in_that_mission():
    # m has mission callsign GHOST in A; m adds an item in A
    assert item_event.actor_callsign == "GHOST"

def test_settling_existing_duplicates_keeps_owner_then_earliest():
    # run the migration's function on a mission with owner HAWK, m1 HAWK (joined first), m2 HAWK
    assert [shown(r) for r in (owner, m1, m2)] == [("HAWK", ""), ("HAWK 2", "numbered"), ("HAWK 3", "numbered")]
    # one callsign_changed per renumbered member, values note "numbered"
```

- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3: Implement.**
  - Lock with `missions.lifecycle._lock` where a membership changes (join already runs locked; the signal locks each mission it changes).
  - The data migration calls a plain function (`settle_duplicates(apps, schema_editor)`) that orders by `is_owner` desc, `joined_at`, `pk`. It also tidies stored callsigns with repeated spaces.
- [ ] **Step 4:** Run the full api checks. Expected: PASS (update the earlier `test_a_callsign_change_is_logged…` to the new rules).
- [ ] **Step 5:** Commit: `feat: unique mission callsigns: number on join, keep on a clashing account change, log what's shown`

### Task 3 (api): The request to set them, and sync

**Files:**
- Create: `api/missions/views/identity.py` (`MissionIdentityView`)
- Modify: `api/missions/urls.py`, `api/missions/serializers.py`, `api/powersync/sync-config.yaml`
- Test: `api/missions/tests/test_mission_identity.py`, `api/missions/tests/test_sync_config.py`

**Interfaces:**
- Produces:
  - `PATCH /api/v1/missions/{mission_id}/me/`, body `MissionIdentityRequest {callsign?: str, rank?: str}`. Either may be omitted; '' clears.
  - Response `200 MissionIdentity {callsign, rank, mission_callsign, mission_rank, callsign_note}`.
  - Errors:
    - `404 not_found` (not an active member);
    - `409 callsign_taken`;
    - `400` with field errors (bad callsign or rank).
  - Permissions: `BASE_PERMISSIONS` only (no `CanShare`).
  - Rules:
    - Normalized with `normalize_callsign`.
    - A value equal to the account's is stored as ''.
    - Setting a callsign clears `callsign_note`.
    - Logs `callsign_changed` (no note) when the shown callsign changes.
    - Runs locked.
- The sync rule's member query adds `mission_callsign, mission_rank, callsign_note`.

- [ ] **Step 1: Write the failing tests**

```python
def test_a_member_sets_and_clears_their_mission_callsign_and_rank():
    res = mc.patch(url, {"callsign": " ghost ", "rank": "lt"}, format="json")
    assert res.status_code == 200
    assert res.json() == {"callsign": "GHOST", "rank": "lt", "mission_callsign": "GHOST", "mission_rank": "lt", "callsign_note": ""}
    assert mc.patch(url, {"callsign": "", "rank": ""}, format="json").json()["callsign"] == "HAWK"

def test_a_taken_callsign_is_refused():
    assert mc.patch(url, {"callsign": "RAVEN"}, format="json").json()["code"] == "callsign_taken"  # status 409

def test_the_account_s_own_value_is_stored_as_following_the_account():
    assert mc.patch(url, {"callsign": "HAWK", "rank": "SGT"}, format="json").json()["mission_callsign"] == ""

def test_setting_a_callsign_clears_a_note_and_logs_the_change(): ...
def test_only_active_members_can_set_theirs():  # outsider and departing -> 404; owner -> 200
def test_a_lapsed_subscriber_can_still_set_theirs(): ...

# test_sync_config.py
def test_stream_syncs_the_member_s_mission_identity():
    columns = _one("mission_members AS synced_mission_members").split(" FROM ")[0]
    for c in ("mission_callsign", "mission_rank", "callsign_note"):
        assert c in columns
```

- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement the view, serializers (`MissionIdentityRequestSerializer`, `MissionIdentitySerializer`, OpenAPI components `MissionIdentityRequest` and `MissionIdentity`), the url (`name="mission-me"`) and the sync columns.
- [ ] **Step 4:** Run the full api checks. Then `docker compose exec web python manage.py migrate` and `docker compose restart powersync`. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: a member sets their callsign and rank for one mission; sync sends them`

### Task 4 (map): Types, columns and the request

**Files:**
- Modify (generated): `map/src/lib/api/schema.d.ts` via `npm run gen:api`
- Modify: `map/src/lib/db/schema.ts` (`mission_members` adds `mission_callsign`, `mission_rank`, `callsign_note`)
- Modify: `map/src/features/sharing/roles.ts`:
  - `Member` adds `missionCallsign: string`, `missionRank: string`, `callsignNote: '' | 'numbered' | 'kept'`;
  - the query reads them, with null read as ''.
- Modify: `map/src/features/sharing/api.ts` (`setMissionIdentity`)
- Modify: `map/src/features/sharing/messages.ts`:
  - `SharingAction` adds `'missionIdentity'`;
  - `callsignTaken(callsign: string): string`;
  - `CALLSIGN_DEFAULT_LINE`.
- Modify: `map/src/features/sharing/team-fixtures.ts` (`serverMember` accepts the new fields)
- Test: `map/src/features/sharing/roles.test.ts`, `map/src/features/sharing/api.test.ts`

**Interfaces:**
- Produces:
  - `setMissionIdentity(missionId: string, body: { callsign: string; rank: string }): Promise<SharingResult<MissionIdentity>>`, where `MissionIdentity` is the generated component type;
  - `callsignTaken(c)` returns the exact Taken copy;
  - `CALLSIGN_DEFAULT_LINE` is the exact default line.

- [ ] **Step 1: Write the failing tests**
  - `roles.test.ts`: a synced member row with `mission_callsign: 'GHOST'`, `callsign_note: 'numbered'` reads as `{ missionCallsign: 'GHOST', callsignNote: 'numbered' }`. A row without them reads `''`.
  - `api.test.ts`: add `['setMissionIdentity', () => setMissionIdentity(M, { callsign: 'GHOST', rank: '' }), 'PATCH', \`/api/v1/missions/${M}/me/\`, { callsign: 'GHOST', rank: '' }]` to the request table.
- [ ] **Step 2:** Run `npx jest src/features/sharing/roles src/features/sharing/api`. Expected: FAIL.
- [ ] **Step 3:** Implement. `npm run gen:api` with the api running.
- [ ] **Step 4:** Run the map checks. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: mission callsign and rank in the app's data and API`

### Task 5 (map): The sheet, and Team's own row

**Files:**
- Create:
  - `map/src/features/sharing/MissionIdentityScreen.tsx`
  - `map/src/app/team/identity/[missionId].tsx`
  - `map/src/features/sharing/MissionIdentityScreen.test.tsx`
- Modify:
  - `map/src/app/_layout.tsx` (route with `missionSheet`)
  - `map/src/features/sharing/TeamScreen.tsx` and its test

**Interfaces:**
- Consumes: Task 4.
- Produces: the route `/team/identity/[missionId]`.
- The sheet copies `NameAndRankScreen` (FormSheet `closeButton`, landscape fields in one row, ref guard against double taps):
  - fields `Callsign` (max 16, `autoCapitalize="characters"`, placeholder the account callsign) and `Rank` (max 24, placeholder the account rank or `Rank`);
  - prefilled from the own row's `missionCallsign` / `missionRank`;
  - on success, `router.back()`.

- [ ] **Step 1: Write the failing tests**
  - Sheet:
    - Shows the note `Only in Op Northfield. Leave a field empty to use your account's: K9-BRAVO · SGT.`
    - Save sends the normalized callsign and the rank, then goes back.
    - A `callsign_taken` failure keeps the sheet open with `Another member of this mission already goes by RAVEN. Choose another.` and the typed text.
    - Offline keeps it open with the `sharingMessage(err, 'missionIdentity')` line.
    - An invalid callsign shows `CALLSIGN_RULE` and sends nothing.
  - Team:
    - The member's own row's ⋯ lists `Callsign and rank in this mission` before `Leave mission` and pushes `{ pathname: '/team/identity/[missionId]', params: { missionId: M } }`.
    - The owner's own row has a ⋯ with only that item.
    - Own-row notes, exact for `numbered`, `kept` and set (mission callsign or rank set, note '').
    - Others' rows show no note.
- [ ] **Step 2:** Run `npx jest src/features/sharing/MissionIdentityScreen src/features/sharing/TeamScreen`. Expected: FAIL.
- [ ] **Step 3:** Implement. The ⋯ uses the existing `MemberMenu`; the note sits in the existing `PersonRow` detail area.
- [ ] **Step 4:** Run the map checks. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: set your callsign and rank for one mission from Team`

### Task 6 (map): One-time notices on Missions

**Files:**
- Modify:
  - `map/src/lib/db/schema.ts` (`sharing_notices` adds `callsign` and `other_callsign`: added keys only)
  - `map/src/features/sharing/notices.ts`:
    - `NoticeReason` adds `'callsign_numbered' | 'callsign_kept'`;
    - `noticeText` builds the exact notice copy from `callsign` (shown) and `other_callsign` (account);
    - dedupe for these is per `(mission_id, reason, callsign)`.
- Create: `map/src/features/sharing/callsign-notices.ts`:
  - `watchCallsignNotes(db: AppDb, myPublicId: string, accountCallsign: () => string): () => void`;
  - adds a notice when the own active row in a mission has a note and no notice exists for it.
- Modify: `map/src/features/missions/MissionsScreen.tsx` (starts the watch while signed in)
- Test: `map/src/features/sharing/callsign-notices.test.ts`, `map/src/features/sharing/notices.test.ts`

- [ ] **Step 1: Write the failing tests**
  - A synced own row with note `numbered`, callsign `HAWK 2`, account `HAWK` adds one notice reading `Another member of Op Northfield already goes by HAWK, so you're HAWK 2 there. Change it on its Team screen.`
  - Seen again (re-emit or restart), nothing is added. Dismissed, it doesn't come back.
  - A `kept` row adds the kept text.
  - Another member's note adds nothing.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run the map checks. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: tell a member once when their callsign was numbered or kept in a mission`

### Task 7 (map): Activity

**Files:**
- Modify:
  - `map/src/features/history/rows.ts` (a `callsign_changed` with `values.note === 'numbered'`: actor = `subjectName`, the automatic text)
  - `map/src/features/sync/menus/ActivityMenu.tsx` (your own rows' initials use your shown callsign in this mission, from `observeMissionAccess`; the phone's callsign when the mission doesn't sync)
- Test: `map/src/features/history/rows.test.ts`, `map/src/features/sync/menus/ActivityMenu.test.tsx`

- [ ] **Step 1: Write the failing tests**
  - `describe(member('callsign_changed', { callsign: 'HAWK 2', subjectName: 'HAWK', values: { callsign: 'HAWK 2', note: 'numbered' } }))` returns `{ actor: 'HAWK', text: 'is now HAWK 2 here: another member already goes by HAWK' }`. `HAWK 2` is styled `name`.
  - A self row's initials are `GH` when your row in the mission shows `GHOST` and the phone's callsign is `HAWK`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run the map checks. Expected: PASS.
- [ ] **Step 5:** Commit: `feat: Activity explains a numbered callsign; your rows use your mission callsign`

### Task 8 (map + root docs): Explaining it

**Files:**
- Modify:
  - `map/src/features/profile/CallsignSetting.tsx`: help line under the field becomes `CALLSIGN_DEFAULT_LINE` when there's no error.
  - `map/src/features/account/AccountScreen.tsx`: Callsign card line becomes `CALLSIGN_DEFAULT_LINE`.
  - `map/src/features/account/NameAndRankScreen.tsx`: adds `CALLSIGN_DEFAULT_LINE` under the privacy line.
  - `map/src/features/menus/menus/settings-help.ts`: the Callsign entry adds the same sentence.
  - `map/src/features/about/about-help.ts` and `AboutScreen.tsx`:
    - a new section `{ id: 'identity', title: 'Callsign and rank', summary: 'Your defaults, and a different callsign or rank in each mission' }` after `missions`;
    - `IDENTITY_HELP` with the four points from the spec's About section.
- Modify (root): `docs/superpowers/specs/2026-11-25-sharing-copy.md` (a "Callsign and rank per mission" section listing every exact string above)
- Test: the tests asserting the old lines (`AccountScreen.test.tsx`, `CallsignScreen`/`SettingsScreen` tests); `AboutScreen` tests (the contents lists the new section and its entries render)

- [ ] **Step 1:** Write the failing tests:
  - the new lines (exact);
  - the About contents includes `Callsign and rank` after `Missions`;
  - `IDENTITY_HELP` titles: `Your defaults`, `Per mission`, `Unique in a mission`, `In Activity`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. The About help text, one entry per point:
  - `Your defaults`: `Your account callsign and rank are used in every mission, and in invites and requests to join.`
  - `Per mission`: `A mission can have its own: tap ⋯ on your row on its Team screen. Only that mission's team sees them. Leave them empty to use your defaults.`
  - `Unique in a mission`: `No two members of a mission share a callsign. If yours is taken when you join, you get a number (HAWK 2) and a notice saying so. Change it any time.`
  - `In Activity`: `Activity shows each person by the callsign they had in that mission at the time, and notes when it changes.`
- [ ] **Step 4:** Run the map checks. Expected: PASS.
- [ ] **Step 5:** Commit:
  - map: `feat: explain per-mission callsign and rank in Settings, Account and About`;
  - root: `docs: sharing copy: callsign and rank per mission`.
