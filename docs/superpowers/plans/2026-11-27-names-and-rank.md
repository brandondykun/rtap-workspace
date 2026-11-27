# Names and Rank Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Accounts get an optional first name, last name and free-text rank. Teammates see them on Team; approvers see
a requester's; an invitee sees the inviter's.

**Architecture:** The three fields live on `User`. They are copied onto every `MissionMember` row, as the callsign
already is, and kept current by the existing `post_save` signal. They sync to a mission's members through the existing
PowerSync rule. Join requests and invitations read them from the user on the server. In the app, one helper formats
`rank first last`. Team, the invites card and the Account screen show it, and a form sheet edits it.

**Tech Stack:** Django 6 + DRF + drf-spectacular, PowerSync sync config (YAML); Expo SDK 57 / expo-router, NativeWind,
PowerSync JS, zustand, jest + RNTL.

**Spec:** `docs/superpowers/specs/2026-11-27-names-and-rank-design.md`

## Global Constraints

- Limits:
  - `first_name` up to 40 characters, `last_name` up to 40, `rank` up to 24.
  - All are optional, blank by default (`""`).
  - Values are trimmed, and case is kept as typed.
- Over-length messages (exact):
  - `Rank can be up to 24 characters.`
  - `First name can be up to 40 characters.`
  - `Last name can be up to 40 characters.`
- Display rule: `rank first last`, blanks skipped, single spaces between. Nothing at all when all three are blank.
- Who sees the names:
  - teammates (via synced member rows);
  - approvers of a join request;
  - the invitee on an invitation (the inviter's fields).
- Who doesn't:
  - lookup by Public ID (`PublicUserSerializer`, unchanged);
  - the inviter's lists of invites (no invitee fields);
  - the members API (`/api/v1/missions/{id}/members/`, unchanged).
- The callsign stays the primary label and the source of the initials.
- The API owns the contract: serializers → OpenAPI → `npm run gen:api` in `map/`. Never hand-write API types.
- Migrations are additive.
- `map/` local tables: only add columns.
- Repos and commits:
  - One commit series per repo; the api tasks land before the map tasks.
  - No `Co-Authored-By` or other trailers on commits.
  - Never push.
  - Don't run prettier.
- Branches:
  - Before Task 1, create `feat/names-and-rank` in `api/` from its current branch (`feat/dev-accounts`).
  - Before Task 4, do the same in `map/` from `feat/team-screen`.
  - Both hold unmerged work this builds on.
- API checks before a task is done:
  - `uv run ruff check .`
  - `uv run ruff format --check .`
  - `DJANGO_DEBUG=1 uv run python manage.py makemigrations --check --dry-run`
  - `uv run pytest`
- Map checks: `npx tsc --noEmit`, `npx eslint src`, `npx jest`.
  - Under full-suite load, these time out but pass alone: EditUnitMenu, AddUnitMenu.failure, departures, MissionsScreen.roles.
- Every `Pressable` className contains `active:opacity-60` written literally.
- Sheets are routes with the `missionSheet` options in `src/app/_layout.tsx`, their content in `FormSheet` + `SheetButtons`.

## Review Focus

1. **A user cached on the phone from before this update** has no `first_name` / `last_name` / `rank` keys, which is
   possible since `useAccount` persists the user. Expected: everything treats a missing field as blank, with no crash
   and no "undefined" text. Pinned in Task 4 (helper) and Task 6 (sheet prefill).
2. **Whitespace-only input** (`"   "`). Expected: saved as blank, so the row shows "Add your name and rank". Pinned in
   Task 1.
3. **A PATCH that sends only one field** (or only the callsign, as callsign sync does). Expected: the other fields are
   untouched. Pinned in Task 1.
4. **A member with no callsign but a name.** Expected: the label falls back to the public ID as today, and the name
   line still shows. Pinned in Task 5.
5. **Saving the sheet offline or on a server error.** Expected: the sheet stays open with the reason, and the typed
   values are kept. Pinned in Task 6.

---

### Task 1: Account fields (api `accounts`)

**Files:**
- Modify:
  - `api/accounts/models.py` (`User`)
  - `api/accounts/serializers.py` (the `/me/` serializer)
  - `api/accounts/admin.py` (`UserAdmin` list/search/fieldsets)
  - `api/accounts/management/commands/dev_accounts.py` (`USER_FIELDS`)
- Create: `api/accounts/migrations/0005_user_names_and_rank.py` (via `makemigrations`)
- Test:
  - `api/accounts/tests/test_me.py`
  - `api/accounts/tests/test_dev_accounts.py`

**Interfaces:**
- Produces:
  - `User.first_name`, `User.last_name` (`CharField(max_length=40, blank=True)`).
  - `User.rank` (`CharField(max_length=24, blank=True)`).
  - `/me/` GET returns `first_name`, `last_name`, `rank`, and PATCH accepts them.

- [ ] **Step 1: Write the failing tests** in `test_me.py`:

```python
def test_patch_names_and_rank_trimmed(auth_client, user):
    resp = auth_client.patch(reverse("me"), {"first_name": " John ", "last_name": "Smith", "rank": " Lt Cmdr "}, format="json")
    assert resp.status_code == 200
    assert (resp.data["first_name"], resp.data["last_name"], resp.data["rank"]) == ("John", "Smith", "Lt Cmdr")

def test_patch_whitespace_clears(auth_client, user):
    user.rank = "SGT"; user.save()
    resp = auth_client.patch(reverse("me"), {"rank": "   "}, format="json")
    assert resp.status_code == 200 and resp.data["rank"] == ""

def test_patch_one_field_leaves_the_others(auth_client, user):
    user.first_name, user.last_name, user.rank = "John", "Smith", "SGT"; user.save()
    auth_client.patch(reverse("me"), {"preferred_callsign": "ALPHA"}, format="json")
    auth_client.patch(reverse("me"), {"rank": "SSG"}, format="json")
    user.refresh_from_db()
    assert (user.first_name, user.last_name, user.rank) == ("John", "Smith", "SSG")

@pytest.mark.parametrize("field,limit,label", [("rank", 24, "Rank"), ("first_name", 40, "First name"), ("last_name", 40, "Last name")])
def test_patch_too_long(auth_client, field, limit, label):
    resp = auth_client.patch(reverse("me"), {field: "x" * (limit + 1)}, format="json")
    assert resp.status_code == 400
    assert f"{label} can be up to {limit} characters." in str(resp.data)

def test_get_me_has_blank_names_by_default(auth_client):
    data = auth_client.get(reverse("me")).data
    assert (data["first_name"], data["last_name"], data["rank"]) == ("", "", "")
```

In `test_dev_accounts.py`, extend `test_save_then_load_puts_accounts_back_as_they_were`: set
`user.first_name, user.last_name, user.rank = "John", "Smith", "SGT"` before saving, and assert them on `back`.

- [ ] **Step 2: Run them to verify they fail.** Run `uv run pytest accounts/tests/test_me.py accounts/tests/test_dev_accounts.py -q`.
  Expected: FAIL (unknown fields / KeyError).
- [ ] **Step 3: Implement.**
  - Add the fields and run `DJANGO_DEBUG=1 uv run python manage.py makemigrations accounts -n user_names_and_rank`.
  - Add them to the `/me/` serializer's `fields`, with `max_length` error messages giving the exact strings above
    (DRF `CharField` trims by default).
  - Admin: show them in the user page's fieldset and add them to `search_fields`.
  - `dev_accounts`: add the three to `USER_FIELDS`.
- [ ] **Step 4: Run the tests to verify they pass**, then run the API checks.
- [ ] **Step 5: Commit:** `git commit -m "feat: optional first name, last name and rank on the account"`

### Task 2: Member rows carry them, and they sync (api `missions` + PowerSync)

**Files:**
- Modify:
  - `api/missions/models.py` (`MissionMember` fields + `save()`)
  - `api/missions/signals.py` (`sync_member_callsign`)
  - `api/powersync/sync-config.yaml` (the `synced_mission_members` query)
- Create: `api/missions/migrations/0010_missionmember_names_and_rank.py`
- Test:
  - `api/missions/tests/test_sharing_models.py`
  - `api/missions/tests/test_sync_config.py`

**Interfaces:**
- Consumes: `User.first_name/last_name/rank` (Task 1).
- Produces:
  - `MissionMember.first_name/last_name/rank`, the same types and limits as on `User`.
  - The synced columns `first_name`, `last_name`, `rank` on `synced_mission_members`.

- [ ] **Step 1: Write the failing tests:**

```python
# test_sharing_models.py
def test_member_row_carries_names_and_rank():
    owner = make_user("a@example.com")
    owner.first_name, owner.last_name, owner.rank = "John", "Smith", "SGT"; owner.save()
    mission = make_mission(owner)
    row = MissionMember.objects.get(mission=mission, user=owner)
    assert (row.first_name, row.last_name, row.rank) == ("John", "Smith", "SGT")

def test_name_and_rank_change_updates_every_member_row():
    owner, other = make_user("a@example.com"), make_user("b@example.com")
    make_mission(owner, members=[other], name="One"); make_mission(owner, members=[other], name="Two")
    other.first_name, other.last_name, other.rank = "Jane", "Doe", "CPT"; other.save()
    rows = MissionMember.objects.filter(user=other)
    assert {(r.first_name, r.last_name, r.rank) for r in rows} == {("Jane", "Doe", "CPT")}
```

In `test_sync_config.py`, add `"first_name"`, `"last_name"`, `"rank"` to the columns asserted in
`test_stream_syncs_members_without_user_id`. Leave the `WHERE` assertions as they are.

- [ ] **Step 2: Run them to verify they fail.** Run `uv run pytest missions/tests/test_sharing_models.py missions/tests/test_sync_config.py -q`.
- [ ] **Step 3: Implement.**
  - `MissionMember`: add the fields; `save()` copies them from `self.user` and adds them to `update_fields` beside
    `callsign`.
  - Run `makemigrations missions -n missionmember_names_and_rank`.
  - Signal: one `update()` that sets callsign and all three fields on the user's rows where any of the four differs
    (use a `Q` of the four inequalities). Keep `dispatch_uid`, and rename the function to `sync_member_identity`.
  - `sync-config.yaml`: add `first_name, last_name, rank` after `callsign` in the members `SELECT`.
- [ ] **Step 4: Run the tests to verify they pass**, then run the API checks. The publication already covers all
  columns of `mission_members`, so no publication change is needed; `test_powersync_publication` must still pass.
- [ ] **Step 5: Commit:** `git commit -m "feat: member rows carry names and rank, and sync them"`

### Task 3: Join requests and invitations show them (api)

**Files:**
- Modify: `api/missions/serializers.py` (`MissionJoinRequestSerializer`, `InviteSerializer`)
- Test:
  - `api/missions/tests/test_join_requests.py`
  - `api/missions/tests/test_invites.py`

**Interfaces:**
- Consumes: `User.first_name/last_name/rank` (Task 1).
- Produces:
  - `MissionJoinRequest` (the approvers' list) gains `first_name`, `last_name`, `rank`, read-only, sourced from
    `user.*`.
  - `Invite` gains `invited_by_first_name`, `invited_by_last_name`, `invited_by_rank`, read-only, `default=""`,
    sourced from `invited_by.*`.
  - `invited_user` / `invited_by` stay `PublicUser`.

- [ ] **Step 1: Write the failing tests.**
  - `test_join_requests.py`:
    - `test_approvers_see_requester_name_and_rank`: a requester with `first_name="Jane", last_name="Doe", rank="CPL"`
      sends a request. The owner's `GET` of the mission's join-requests list returns a row whose
      `(first_name, last_name, rank) == ("Jane", "Doe", "CPL")`.
  - `test_invites.py`:
    - `test_invitee_sees_inviter_name_and_rank`: the owner (`rank="SGT", first_name="John", last_name="Smith"`)
      invites another user. That user's `GET /api/v1/invites/` row has
      `invited_by_rank == "SGT"`, `invited_by_first_name == "John"`, `invited_by_last_name == "Smith"`.
    - `test_inviter_list_has_no_invitee_names`: with the invitee's `first_name="Jane"`, the owner's list of the
      mission's invites has no key containing `first_name`, `last_name` or `rank` under `invited_user`. Also check that
      `"Jane"` does not appear in the response body.
  - Reuse each file's existing helpers for creating requests and invites.
- [ ] **Step 2: Run them to verify they fail.**
- [ ] **Step 3: Implement** the serializer fields as in Interfaces, and add them to each `Meta.fields`.
- [ ] **Step 4: Run the tests and the API checks.** Also run `uv run python manage.py spectacular --file /dev/null`
  with the env from `map/scripts/gen-api.sh` to confirm the schema builds without warnings.
- [ ] **Step 5: Commit:** `git commit -m "feat: approvers see a requester's name and rank; invitees see the inviter's"`

### Task 4: App types, local schema and the display helper (map)

**Files:**
- Modify:
  - `map/src/lib/api/schema.d.ts` (generated: `npm run gen:api`)
  - `map/src/lib/db/schema.ts` (`missionMembers` columns)
  - `map/src/features/sharing/roles.ts` (`Row`, `Member`, the query, the mapping)
- Create: `map/src/features/account/name-and-rank.ts`
- Test:
  - `map/src/features/account/name-and-rank.test.ts`
  - `map/src/features/sharing/roles.test.ts` (or the existing test of `observeMissionAccess`)

**Interfaces:**
- Consumes: Task 1–3 schema.
- Produces:
  - `export type NameAndRank = { first_name?: string | null; last_name?: string | null; rank?: string | null }`.
  - `export function nameAndRank(p: NameAndRank): string`, which returns `''` when all are blank or missing.
  - `Member` gains `firstName: string; lastName: string; rank: string`. Each is `''` when the column is null.

- [ ] **Step 1: Write the failing tests:**

```ts
it.each([
  [{ rank: 'SGT', first_name: 'John', last_name: 'Smith' }, 'SGT John Smith'],
  [{ rank: 'SGT' }, 'SGT'],
  [{ first_name: 'John', last_name: 'Smith' }, 'John Smith'],
  [{ rank: ' Lt Cmdr ', last_name: 'Doe' }, 'Lt Cmdr Doe'],
  [{}, ''],                                   // a user cached before the update
  [{ rank: null, first_name: '  ', last_name: undefined }, ''],
])('nameAndRank(%j) is %j', (p, out) => expect(nameAndRank(p)).toBe(out));
```

  In `roles` tests, a synced member row inserted with `first_name 'Jane', last_name 'Doe', rank 'CPL'` yields
  `Member` `{ firstName: 'Jane', lastName: 'Doe', rank: 'CPL' }`, and a row without them yields `''` for each.
- [ ] **Step 2: Run them to verify they fail.** Run `npx jest src/features/account/name-and-rank src/features/sharing/roles`.
- [ ] **Step 3: Implement.** Run `npm run gen:api`. Add the three `column.text` entries after `callsign` in
  `missionMembers`, and update its doc comment. Select them in `roles.ts` and map them with `?? ''`.
- [ ] **Step 4: Run the tests to verify they pass**, then run the map checks.
- [ ] **Step 5: Commit:** `git commit -m "feat: names and rank in the app's types, member rows and one display rule"`

### Task 5: Team and the invites card show them (map)

**Files:**
- Modify:
  - `map/src/features/sharing/ui/team-parts.tsx` (`PersonRow`)
  - `map/src/features/sharing/TeamScreen.tsx` (member rows and request rows)
  - `map/src/features/sharing/InvitesSection.tsx` (`InviteCard`)
- Test:
  - `map/src/features/sharing/TeamScreen.test.tsx`
  - `map/src/features/sharing/InvitesSection.test.tsx`

**Interfaces:**
- Consumes: `nameAndRank`, `Member.firstName/lastName/rank` (Task 4), and the generated `MissionJoinRequest` and
  `Invite` fields (Task 3).
- Produces: `PersonRow({ name, detail?, tags?, children? })`. When `detail` is a non-empty string, it shows on its own
  line under the name: `testID="person-detail"`, `numberOfLines={1}`, `text-sm text-text-muted`.

- [ ] **Step 1: Write the failing tests.**
  - `TeamScreen.test.tsx`:
    - A member row with `rank 'SGT', first_name 'John', last_name 'Smith'` shows `SGT John Smith` under the callsign.
    - A member with no names shows no `person-detail`.
    - A member with callsign `''` and `first_name 'Jane'` is labelled by public ID and shows `Jane`.
    - A pending request from the API with `rank 'CPL', first_name 'Jane', last_name 'Doe'` shows `CPL Jane Doe` in
      the Requests card.
  - `InvitesSection.test.tsx`:
    - An invite with `invited_by_callsign 'HAWK'`, `invited_by_rank 'SGT'`, `invited_by_first_name 'John'` and
      `invited_by_last_name 'Smith'` reads `Invited by HAWK · SGT John Smith · 3 members`.
    - With all three blank, it reads `Invited by HAWK · 3 members`, as today.
- [ ] **Step 2: Run them to verify they fail.**
- [ ] **Step 3: Implement.**
  - `PersonRow` stacks the existing name/tags row over the optional detail line.
  - Team passes `detail={nameAndRank({ first_name: m.firstName, last_name: m.lastName, rank: m.rank })}` for members
    and `nameAndRank(r)` for requests.
  - `InviteCard` builds `Invited by ${from}`, then `· ${line}` when the inviter's line is non-empty, then
    `· ${members(n)}`.
- [ ] **Step 4: Run the tests to verify they pass**, then run the map checks.
- [ ] **Step 5: Commit:** `git commit -m "feat: Team and invites show rank and name under the callsign"`

### Task 6: Edit them on Account (map) + wording doc (root)

**Files:**
- Create:
  - `map/src/features/account/NameAndRankScreen.tsx`
  - `map/src/app/account/name.tsx`
- Modify:
  - `map/src/app/_layout.tsx` (register `account/name` with `missionSheet`)
  - `map/src/features/account/AccountScreen.tsx` (a `Detail` row in `account-details`)
  - `docs/superpowers/specs/2026-11-25-sharing-copy.md` (root repo)
- Test:
  - `map/src/features/account/NameAndRankScreen.test.tsx`
  - `map/src/features/account/AccountScreen.test.tsx`

**Interfaces:**
- Consumes: `nameAndRank` (Task 4), `/me/` PATCH (Task 1), `useAccount().setUser`, `request` / `failureMessage`.
- Produces: the route `/account/name`.

- [ ] **Step 1: Write the failing tests.**
  - `AccountScreen.test.tsx`:
    - The details card has a row labelled `Name and rank` showing `SGT John Smith`. Its `Edit` button
      (`accessibilityLabel="Edit name and rank"`) pushes `/account/name`.
    - With none set, the row shows `Add your name and rank`.
  - `NameAndRankScreen.test.tsx`:
    - The sheet is titled `Name and rank`, with fields `Rank`, `First name`, `Last name` prefilled from the user, and
      the hint `Only people on your missions see these, and anyone you invite or ask to join.`
    - A user cached without the keys opens with empty fields and no crash.
    - Save PATCHes `/api/v1/me/` with all three trimmed values, calls `setUser` with the answer, then
      `router.back()`.
    - A failed PATCH keeps the sheet open, shows `failureMessage(...)`, keeps the typed values, and doesn't call
      `back`.
    - Cancel calls `back` without a PATCH.
- [ ] **Step 2: Run them to verify they fail.**
- [ ] **Step 3: Implement.**
  - The sheet: `FormSheet title="Name and rank"`, three `TextField`s in the order Rank, First name, Last name.
    - Names use `autoCapitalize="words"`; Rank uses `autoCapitalize="none"` (typed as the person writes it).
    - `maxLength` is 24 / 40 / 40.
    - Then the hint, the error, and `SheetButtons submitLabel="Save" busy`.
  - Route file and `_layout` entry as `account/code` does.
  - Account: add a `Detail` with key `name` after Public ID. The label is `Name and rank`; the value is the line, or
    muted `Add your name and rank`; the action is `CardButton title="Edit" accessibilityLabel="Edit name and rank"
    icon="pencil-outline"`.
  - In the root repo, add the spec's "Wording to add" rows to the sharing copy doc.
- [ ] **Step 4: Run the tests to verify they pass**, then run the map checks.
- [ ] **Step 5: Commit** the map work and the root doc separately:
  - map: `git commit -m "feat: edit name and rank from Account"`
  - root: `git commit -m "docs: sharing copy: name and rank"`
