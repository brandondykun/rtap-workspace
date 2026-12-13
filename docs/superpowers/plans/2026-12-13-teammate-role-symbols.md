# Teammate role symbols Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Each member of a shared mission picks a dismounted individual role and a leader mark, and other members see
them on the map and in the Team menu as that friendly 2525D symbol. The facing cone stays.

**Architecture:**
- `MissionMember` gets `mission_role` (a 6-digit entity, `''` meaning Unspecified) and `mission_leader`. These are set
  through the existing PATCH `/missions/{id}/me/` and synced through the `mission_members` stream.
- The app builds each teammate's SIDC from those two fields with `teammateSidc`.
- The SIDC is drawn by the existing runtime symbol images, so the map, the Team menu and the sheet's preview all use one
  code path.

**Tech Stack:** Django 6 + DRF + drf-spectacular (`api/`); Expo / React Native, @rnmapbox/maps, milsymbol, PowerSync,
Jest (`map/`).

**Spec:** `docs/superpowers/specs/2026-12-13-teammate-role-symbols-design.md` (root repo).

## Global Constraints

- **Branches:**
  - `api/`: a new branch `feature/teammate-roles` from `main`.
  - `map/`: a new branch `feature/teammate-roles` from `feature/more-unit-point-types`, not from `main`.
- **Order:** backend first. The API commits land before the `map/` ones, with one commit per repo per task. Never stage
  files across repos.
- **Generated types:** API types in `map/` come from `npm run gen:api` and are never hand-written.
- **Commits:** no `Co-Authored-By` or other trailer (the user's rule).
- **Role format:** `''`, or six digits starting `11` or `12`. Anything else is a 400 from the API.
- **Teammate SIDC:** `1003` `27` `00` `EE` `NNNNNN` `0000`.
  - `EE` is `71` when leader is on, otherwise `00`.
  - `NNNNNN` is the role entity, or `000000` when the role is Unspecified or unknown to this app.
- **Teammates are always friend (`03`).** Your own map marker (self arrow and cone) is unchanged.
- **No non-2525 marking** on teammates, and no dashed frame. The background state stays as row text only.
- **Copy:** user-facing text says "device", never "phone". Every new or changed string goes on the copy list,
  `docs/superpowers/specs/2026-11-25-sharing-copy.md`.
- **No flash of a wrong state:** a teammate is drawn only once their member row (and so their role) is known.
- **Before calling a task done:**
  - `api/`: `uv run ruff check .`, `uv run ruff format --check .`,
    `uv run python manage.py makemigrations --check --dry-run` and `uv run pytest`.
  - `map/`: `npx jest`, `npx tsc --noEmit` and `npm run lint`.

## Review Focus

1. **A role from a newer app version** (an entity this app doesn't list) must draw Unspecified and read as no role, not
   a broken or blank symbol. Tests are in Tasks 2 and 5.
2. **A member row synced before this change** has `mission_role` and `mission_leader` as `NULL`. It must read as
   Unspecified and not leader, never crash. The test is in Task 3.
3. **Saving only the callsign must not reset the role**, and saving only the role must not touch the callsign or log a
   callsign change. Tests are in Tasks 1 and 6.
4. **Stale teammates:** symbol dimmed, cone hidden, age under the callsign. This must hold with the new icon. The test is
   in Task 4.
5. **Leader with role Unspecified:** the symbol has the leader mark, and the row reads "Leader". Tests are in Tasks 2
   and 5.

---

### Task 1 (api/): role and leader on the member, settable and synced

**Files:**
- Modify: `api/missions/models.py` (MissionMember, next to `mission_rank`)
- Create: the next migration in `api/missions/migrations/`, via `makemigrations`
- Modify: `api/missions/serializers.py` (`MissionIdentityRequestSerializer`, `MissionIdentitySerializer`)
- Modify: `api/missions/views/identity.py` (patch, and the description text: "callsign, rank, role and leader")
- Modify: `api/powersync/sync-config.yaml` (the `mission_members` select: add `mission_role, mission_leader` after
  `mission_rank`)
- Test: `api/missions/tests/test_mission_identity.py`, `api/missions/tests/test_sync_config.py`

**Interfaces:**
- Produces: the model fields `mission_role: CharField(max_length=6, blank=True, default="", db_default="")` and
  `mission_leader: BooleanField(default=False, db_default=False)`.
- Produces: the request fields `role` (optional string) and `leader` (optional bool).
- Produces: `mission_role` and `mission_leader` in the response. The synced columns have the same names.

- [ ] **Step 1: Write the failing tests** in `test_mission_identity.py`:
  - `test_a_member_sets_role_and_leader`: PATCH `{"role": "110102", "leader": True}` gives 200. The JSON includes
    `"mission_role": "110102", "mission_leader": True`, and the DB row matches.
  - `test_role_and_leader_default_to_unspecified`: a fresh member has `mission_role == ""` and `mission_leader is False`.
  - `test_a_callsign_only_change_keeps_the_role`: set the role, then PATCH `{"callsign": "GHOST"}`. The role and leader
    are unchanged.
  - `test_a_role_only_change_logs_nothing`: no new `MissionEvent`, mirroring `test_a_rank_only_change_logs_nothing`.
  - `test_bad_roles_are_field_errors`, parametrized over `"1101"`, `"130101"`, `"11010a"`, `"1101011"` and `"abc"`:
    each gives 400 with an error on `role`. `""` is accepted.
  - Update `test_a_member_sets_and_clears_their_mission_callsign_and_rank` so its expected JSON includes
    `"mission_role": "", "mission_leader": False`.
- In `test_sync_config.py`, extend `test_stream_syncs_the_member_s_mission_identity` to cover `mission_role` and
  `mission_leader`.

- [ ] **Step 2: Run and confirm they fail.** Run: `cd api && uv run pytest missions/tests/test_mission_identity.py
  missions/tests/test_sync_config.py -q`. Expected: FAIL, because the fields don't exist.
- [ ] **Step 3: Implement.**
  - Add the fields and run `uv run python manage.py makemigrations missions`.
  - In the request serializer, `role` is a `CharField(required=False, allow_blank=True)` validated with the regex
    `^1[12]\d{4}$`. The error message is "Pick a role from the list." `leader` is a `BooleanField(required=False)`.
  - The view sets each field present in `validated_data`.
  - Update the sync-config select.
- [ ] **Step 4: Run all the checks.** Run `uv run pytest`, then ruff, then the `makemigrations --check` from Global
  Constraints. Expected: all PASS, no pending migrations.
- [ ] **Step 5: Commit (api/).** `feat: members set a role and leader mark per mission`

### Task 2 (map/): role list and teammate SIDC

**Files:**
- Modify: `map/src/features/symbology/presets.ts`
- Test: `map/src/features/symbology/presets.test.ts`

**Interfaces:**
- Produces 16 new `UnitType` ids, all `set: 'dismounted'`:

  | Id | Label | Entity | Keywords |
  | --- | --- | --- | --- |
  | `dismounted-eod` | Explosive ordnance disposal | 110201 | EOD |
  | `dismounted-forward-observer` | Forward observer | 110202 | FO |
  | `dismounted-joint-fire-support` | Joint fire support | 110203 | JTAC |
  | `dismounted-liaison` | Liaison | 110204 | |
  | `dismounted-messenger` | Messenger | 110205 | runner |
  | `dismounted-security` | Security | 110208 | |
  | `dismounted-designated-marksman` | Designated marksman | 110211 | DMR |
  | `dismounted-close-protection` | Close protection | 110216 | PSD |
  | `dismounted-demolition` | Demolition | 110219 | |
  | `dismounted-commander` | Commander | 110220 | CDR |
  | `dismounted-second-in-command` | Second in command | 110221 | 2IC |
  | `dismounted-rifleman` | Rifleman | 110301 | |
  | `dismounted-grenadier` | Grenadier | 110309 | grenade launcher |
  | `dismounted-mortar` | Mortar | 110314 | |
  | `dismounted-rocket-launcher` | Rocket launcher | 110315 | |
  | `dismounted-antitank` | Antitank | 110316 | AT |

- Produces `export const DISMOUNTED_ROLES: readonly UnitType[]`: every `set: 'dismounted'` type in `UNIT_TYPES` order.
  Unspecified comes first.
- Produces `export function roleOfEntity(entity: string | null | undefined): UnitType`. It returns the dismounted type
  with that entity, or `'dismounted-unspecified'` for `''`, null or an unknown code.
- Produces `export function entityOfRole(role: UnitType): string`. It returns `''` for Unspecified, otherwise the
  6-digit entity.
- Produces `export function teammateSidc(entity: string | null | undefined, leader: boolean | null | undefined): string`,
  in the format from Global Constraints.

- [ ] **Step 1: Write the failing tests:**
  - `it.each` over the 16 rows: each is in `UNIT_TYPES` with its label and `set: 'dismounted'`, and
    `composeSidc('friend', id)` is `` `1003270000${entity}0000` `` (the form of the existing `'10062700001102090000'`).
  - `teammateSidc('110102', false) === '10032700001101020000'`.
  - `teammateSidc('110102', true) === '10032700711101020000'`.
  - `teammateSidc('', true) === '10032700710000000000'`.
  - `teammateSidc('119999', false)` and `teammateSidc(null, null)` are both `'10032700000000000000'`.
  - Every `DISMOUNTED_ROLES` entity, with leader both on and off, gives a SIDC where
    `new ms.Symbol(sidc).isValid()` is true.
  - `roleOfEntity` and `entityOfRole` round-trip for every role.
  - Update `lists 176 unique presets` to `240` (60 types × 4).

- [ ] **Step 2: Run and confirm they fail.** Run: `cd map && npx jest src/features/symbology/presets.test.ts`.
  Expected: FAIL.
- [ ] **Step 3: Implement** in `presets.ts`. Add the 16 rows next to the existing dismounted entries, keeping
  `PresetUnitType` in sync. Add the four helpers.
- [ ] **Step 4: Run and confirm they pass.** Run the same command, plus `npx jest src/features/map-items` (the unit form
  lists). Expected: PASS. Update any unit-form list snapshot or label-list test that enumerates the dismounted types.
- [ ] **Step 5: Commit (map/).** `feat: 16 more dismounted individual roles and teammateSidc`

### Task 3 (map/): synced role on the member

**Files:**
- Run: `npm run gen:api` (needs Task 1 checked out in `../api`). This regenerates `map/src/lib/api/schema.d.ts`.
- Modify: `map/src/lib/db/schema.ts` (members table: `mission_role: column.text`, `mission_leader: column.integer`)
- Modify: `map/src/features/sharing/roles.ts` (`Member`, `Row`, `ACCESS_SQL`, `accessOf`)
- Modify: `map/src/features/sharing/team-fixtures.ts`, `map/src/features/dev/team-samples.ts` (the new fields)
- Test: `map/src/features/sharing/roles.test.ts`

**Interfaces:**
- Consumes: the columns from Task 1.
- Produces: `Member.missionRole: string`, which is `''` when unset or null, and `Member.missionLeader: boolean`, which is
  true only when the column is 1.

- [ ] **Step 1: Write the failing tests** in `roles.test.ts`:
  - A member row with `mission_role='110102', mission_leader=1` reads as `missionRole: '110102', missionLeader: true`.
  - A row with both columns NULL reads as `''` and `false`. This is Review Focus 2.
- [ ] **Step 2: Run and confirm they fail.** Run: `npx jest src/features/sharing/roles.test.ts`. Expected: FAIL.
- [ ] **Step 3: Implement.** Run `npm run gen:api`, then add the columns, the fields and the SQL.
- [ ] **Step 4: Run all the checks.** Run `npx tsc --noEmit && npx jest src/features/sharing`. Expected: PASS.
- [ ] **Step 5: Commit (map/).** `feat: read members' synced role and leader mark`

### Task 4 (map/): teammates drawn as their symbol, with the cone

**Files:**
- Modify: `map/src/features/map/layers/teammate-features.ts`
  - The second parameter becomes
    `members: ReadonlyMap<string, { name: string; sidc: string }>`, replacing `names`.
  - Each feature gets `sidc`. Drop `background` from the properties.
- Modify: `map/src/features/map/layers/TeammatesLayer.tsx`. Build the map from `access.members`, with
  `{ name: memberName(m), sidc: teammateSidc(m.missionRole, m.missionLeader) }`.
- Create: `map/src/features/map/layers/use-teammate-sidcs.ts`, exporting
  `useTeammateSidcs(missionId: string): string[]`. It returns the distinct SIDCs of the mission's other active members.
  It reads access the same remembered way `TeammatesLayer` does, so both share one cache key.
- Modify: `map/src/features/map/MissionMap.tsx`. Merge `useTeammateSidcs(missionId)` into `symbolSidcs`, de-duplicated,
  so the images are registered before a teammate is drawn.
- Modify: `map/src/features/map/layers/styles.ts`:
  - `makeTeammateIconStyle(scale)` becomes `iconImage: ['get', 'sidc']`, with the unit `iconSize`
    (`iconSizeByCategory(scale)`, as `makePointIconStyle` uses) and the stale `iconOpacity` 0.5 kept.
  - `makeTeammateHeadingStyle` uses the new image `MAP_IMAGE_IDS.teammateRoleHeading`.
  - `TEAMMATE_LABEL_GAP_PT` becomes the unit label gap (15.6, the same constant `makePointLabelStyle` uses for units), so
    the callsign clears the frame.
- Modify: `map/scripts/build-map-images.ts` and `map/src/features/map/images/map-image-specs.ts`.
  - Add `teammate-role-heading`: today's `viewCone`, with radius `TEAMMATE_ROLE_CONE_RADIUS` on a canvas big enough for
    it.
  - Start the radius at about 1.6 × the unit symbol's half-height at scale 1. It is one named constant, to be tuned on a
    device.
  - Run the script, and register the image in `map-images.ts`.
  - Remove `teammate` and `teammate-hollow` from the map's use only if nothing else uses them. `TeamMarkerIcon` does
    until Task 5, so keep the files.
- Test: `teammate-features.test.ts`, `TeammatesLayer.test.tsx`, `styles.test.ts`, `MapScreen.test.tsx` (or wherever
  `symbolSidcs` is asserted).

**Interfaces:**
- Consumes: `teammateSidc` (Task 2) and `Member.missionRole`/`missionLeader` (Task 3).
- Produces: teammate feature properties
  `{ sidc: string; hasHeading: boolean; heading: number; label: string; stale: boolean }`, and `useTeammateSidcs`.

- [ ] **Step 1: Write the failing tests:**
  - `teammateFeatures` carries each member's `sidc`.
  - A teammate with no member entry isn't drawn (unchanged).
  - Stale gives `stale: true`, and the label still carries the age (Review Focus 4).
  - `TeammatesLayer`: a member with role `110102` and leader on gives a feature with `sidc` `'10032700711101020000'`. The
    icon layer's style has `iconImage` equal to `['get', 'sidc']`. The heading layer's filter still excludes stale
    teammates.
  - `styles.test.ts`: the teammate icon style dims stale to 0.5, and the heading style's `iconImage` is
    `teammate-role-heading`.
  - `useTeammateSidcs`: it returns the teammates' distinct SIDCs and leaves out your own.
- [ ] **Step 2: Run and confirm they fail.** Run: `npx jest src/features/map`. Expected: FAIL on the new assertions.
- [ ] **Step 3: Implement** as listed under Files.
- [ ] **Step 4: Run all the checks.** Run `npx jest && npx tsc --noEmit`. Expected: PASS.
- [ ] **Step 5: Commit (map/).** `feat: teammates show on the map as their role's dismounted symbol, with the facing
  cone`

### Task 5 (map/): Team menu shows the symbol and the role in words

**Files:**
- Modify: `map/src/features/team/roster.ts`. `RosterRow` gains `sidc: string` and `roleText: string`, filled in
  `rosterRows` from the member.
- Add to `roster.ts`:
  `export function roleText(entity: string | null | undefined, leader: boolean | null | undefined): string`.
- Modify: `map/src/features/team/TeamMarkerIcon.tsx`. It takes `{ state, sidc? }`. For a teammate (any state but
  `'you'`), it draws `<SymbolImage sidc={sidc} …>` at `MARKER_DISC` height, contained. The opacity is
  `STALE_OPACITY` for `stale-*` and `none`.
- Modify: `map/src/features/team/menus/TeamMenu.tsx`. The teammate row title is
  `roleText ? `${name} · ${roleText}` : name`, and the `accessibilityLabel` is the same with ` · ` read as `, `. Your
  own row is unchanged (self arrow, no role text).
- Copy: in `docs/superpowers/specs/2026-11-25-sharing-copy.md` (root), add the Team menu row form to the Team menu
  section.
- Test: `roster.test.ts`, `TeamMarkerIcon.test.tsx`, `TeamMenu.test.tsx`

**Interfaces:**
- Consumes: `teammateSidc`, `roleOfEntity` and `UNIT_TYPES` labels (Task 2), and the Member fields (Task 3).
- Produces: `roleText`. Task 6 doesn't need it, but the About copy uses the same wording.

- [ ] **Step 1: Write the failing tests:**
  - `roleText('110102', false) === 'Medic'`.
  - `roleText('110102', true) === 'Medic, leader'`.
  - `roleText('', true) === 'Leader'`.
  - `roleText('', false) === ''`.
  - `roleText('119999', false) === ''`, and `roleText('119999', true) === 'Leader'` (Review Focus 1 and 5).
  - `TeamMenu`: a teammate HAWK with medic and leader shows the title `HAWK · Medic, leader` and the label
    `HAWK, Medic, leader`. A teammate with no role shows `HAWK` only.
  - `TeamMarkerIcon`: a teammate state renders `symbol-<sidc>`, and `stale-live` and `none` have opacity 0.5.
- [ ] **Step 2: Run and confirm they fail.** Run: `npx jest src/features/team`. Expected: FAIL.
- [ ] **Step 3: Implement** as listed under Files.
- [ ] **Step 4: Run all the checks.** Run `npx jest && npx tsc --noEmit`. Expected: PASS.
- [ ] **Step 5: Commit (map/ and root separately).**
  - map: `feat: Team menu shows each teammate's role symbol and role`
  - root: `docs: copy for the teammate role in the Team menu`

### Task 6 (map/): set role and leader, with a preview

**Files:**
- Modify: `map/src/features/sharing/MissionIdentityScreen.tsx`. Below Rank, add:
  - `<MenuSelect<UnitType> label="Role" options={…DISMOUNTED_ROLES with labels and keywords…}>`. It renders inline
    here, because a sheet has no `PanelPageContext`.
  - `<MenuToggle label="Leader" …>`.
  - A preview: `<SymbolImage sidc={teammateSidc(entityOfRole(role), leader)} …>` with the caption "How your team sees
    you". The size is left to the builder.
  - Prefill both from `mine.missionRole` and `mine.missionLeader` once, as callsign and rank are.
  - Save sends `role: entityOfRole(role), leader` along with the existing fields.
  - The sheet title becomes `Callsign, rank and role`.
- Modify: `map/src/features/sharing/TeamScreen.tsx`.
  - The section label becomes `Mission callsign, rank and role`.
  - The Edit label becomes `Edit your callsign, rank and role in this mission`.
- Modify: `map/src/features/about/about-help.ts` and `AboutScreen.tsx`. Rename to "Callsign, rank and role".
  - The help becomes: "A mission can have its own: tap Edit under Mission callsign, rank and role on its Team screen.
    Only that mission's team sees them, and your role sets the symbol they see you as. Leave callsign and rank empty to
    use your defaults."
- Copy: update every changed string in `docs/superpowers/specs/2026-11-25-sharing-copy.md`.
- Release checks: add rows to `docs/release-checks.md` (root):
  - Teammate symbol + cone on the map.
  - Stale teammate dimmed.
  - Leader mark.
  - Team menu row text.
  - Preview matches what a teammate's device shows (two devices).
- Test: `MissionIdentityScreen.test.tsx`, `TeamScreen.test.tsx`, `AboutScreen.test.tsx`

**Interfaces:**
- Consumes: `DISMOUNTED_ROLES`, `entityOfRole`, `roleOfEntity` and `teammateSidc` (Task 2), the Member fields (Task 3),
  and the generated `SetMissionIdentityBody` with `role` and `leader` (Task 3's `gen:api`).

- [ ] **Step 1: Write the failing tests:**
  - The sheet is titled `Callsign, rank and role`.
  - Role and leader are prefilled from the mission row.
  - Picking Medic and turning Leader on updates the preview to `symbol-10032700711101020000`.
  - Save sends `{ callsign, rank, role: '110102', leader: true }`.
  - Changing only the callsign sends the existing role and leader unchanged (Review Focus 3).
  - Unspecified sends `role: ''`.
  - Update the existing title and label assertions in the Team and About tests.
- [ ] **Step 2: Run and confirm they fail.** Run: `npx jest src/features/sharing src/features/about`. Expected: FAIL.
- [ ] **Step 3: Implement** as listed under Files.
- [ ] **Step 4: Run all the checks.** Run `npx jest && npx tsc --noEmit && npm run lint`. Expected: PASS.
- [ ] **Step 5: Commit (map/ and root separately).**
  - map: `feat: set your mission role and leader mark, with a preview of your symbol`
  - root: `docs: copy and release checks for teammate roles`
