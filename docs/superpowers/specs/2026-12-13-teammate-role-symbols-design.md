# Teammate role symbols — design

Status: draft for approval (2026-12-13). Spans `api/` and `map/`.

## Why

On a shared mission, every teammate shows on the map as the same small blue disc. You can see where people are, but not
who does what. Each member will now pick a **role** for the mission (rifleman, medic, forward observer…) and can mark
themselves as a **leader**. Everyone else sees them on the map as the matching MIL-STD-2525D **dismounted individual**
symbol, so the map shows the team's make-up at a glance.

## Goals

- In each shared mission, a member sets their own **role** and **leader** on/off. Both are per mission. A new member
  starts at role Unspecified, leader off.
- Only the member sets their own. Nobody else can change them, the owner included.
- **Other members' maps** draw each teammate as a friendly (blue) dismounted individual symbol for their role, with the
  2525D leader mark when leader is on.
- **Your own map keeps your current marker** (the self arrow and view cone), unchanged.
- **Preview:** where you set your role, a live preview shows the symbol others will see you as.
- **The facing cone stays on the map:** it is drawn under the teammate's symbol, centred on their position and turned to
  their heading, long enough to show past the symbol's frame. As today, it's left out when there is no heading or the
  position is stale.
- **Stale positions are dimmed**, as the disc is today, with the age under the callsign.
- Roles are only valid dismounted individual types, and there are more of them than the unit form offers today (see "Role
  list").
- **The Team menu** shows each teammate's symbol in place of the disc, and their role in words on the row.
- **A teammate looks exactly like a placed friendly dismounted unit of the same role.** This was decided: the 2525
  reading is the honest one, and the callsign label (and the cone while live) tells them apart. No extra marking is
  added.

## Non-goals

- A role for someone not in a shared mission (personal missions have no team to show it to).
- An account-wide default role (rank and callsign have one; role doesn't, for now).
- Showing on the map that a position came from the background. That cue lives only in the Team menu. Its row
  text already says "Active · in the background" and "was in the background".
- Showing the heading as a number in the Team menu ("Facing 045°"). Deferred.
- A hostile, neutral or unknown teammate. Teammates are always friendly.
- Any non-2525 marking that sets teammates apart from placed units (a glow, a ring, a backing).
- The role in words anywhere other than the Team menu row (the Team screen's member list is unchanged).
- Activity log entries for role changes.
- Changing your own marker on your own map.

## Anti-goals

- A dashed frame, or any other 2525 modifier used for something it doesn't mean (a dashed frame means planned or
  suspected).
- Someone on an older app version seeing a broken or missing teammate because the role is new to their app.
- The preview showing something different from what teammates actually see.
- A teammate flashing as a disc, or as Unspecified, before their role loads (see the "no flash of wrong state" rule).

## Approaches

The map already draws any symbol from its code at runtime (`useSymbolImages`), so the three differ only in where the
role lives and how it reaches others.

- **A. Role and leader saved on the member's mission row (picked).** Two new fields on `MissionMember`, next to
  `mission_callsign` and `mission_rank`, synced to every member like those are. It shows as soon as it's set, even
  before the member moves and while they're offline, and survives restarts. Each device builds the symbol from the
  role. Cost: a backend field, a migration and a sync-config change.
- **B. Store the finished symbol code.** One text field, but the backend can't easily check it's a friendly dismounted
  code, and changing how symbols are built later means rewriting stored codes. Rejected.
- **C. Send the role with each live location.** No database change, but the role wouldn't show until the member next
  moves, would vanish when they stop sharing, and the Team menu and preview would have nothing to read. Rejected.

The user picked A.

## Design

### Backend (`api/`), first commit

- `MissionMember` gains:
  - `mission_role`: a 6-digit 2525D dismounted individual entity code, `''` meaning Unspecified. Max 6 characters, with
    `default=""` and `db_default=""`, like `mission_rank`.
  - `mission_leader`: a boolean, `default=False` and `db_default=False`.
  Both are on the row whatever its state. A member who leaves and rejoins gets the row's values back, as their mission
  callsign does.
- The existing **PATCH mission identity** endpoint (`missions/views/identity.py`) accepts `role` and `leader` alongside
  `callsign` and `rank`, any of them optional. The response (`MissionIdentitySerializer`) adds `mission_role` and
  `mission_leader`.
- Validation is on format only: `''`, or six digits starting `11` or `12` (the dismounted individual entity ranges).
  Anything else is a 400. The backend doesn't keep the role list, so adding a role later needs no backend change.
  *(My call: it keeps the list in one place, the app.)*
- `api/powersync/sync-config.yaml`: add `mission_role` and `mission_leader` to the `mission_members` select.
- OpenAPI schema regenerated. `map/` regenerates its types from it (never hand-written).

### App (`map/`), second commit

**The role list.** It lives in `src/features/symbology/presets.ts`, as the dismounted set of `UNIT_TYPES` that the unit
form already uses. *(My call: one list, so the new roles also appear under the unit form's Dismounted set.)* That set
today:

- Unspecified (000000), Infantry (110101), Medic (110102), Reconnaissance (110103), Signal (110104)
- Military police (110206), Observer (110207), Sniper (110209), Special operations forces (110210)
- Machine gun (110305), Police (120101)

To add, each checked valid with milsymbol:

| Role | Entity |
| --- | --- |
| Explosive ordnance disposal | 110201 |
| Forward observer | 110202 |
| Joint fire support | 110203 |
| Liaison | 110204 |
| Messenger | 110205 |
| Security | 110208 |
| Designated marksman | 110211 |
| Close protection | 110216 |
| Demolition | 110219 |
| Commander | 110220 |
| Second in command | 110221 |
| Rifleman | 110301 |
| Grenadier | 110309 |
| Mortar | 110314 |
| Rocket launcher | 110315 |
| Antitank | 110316 |

The many short, intermediate and long range variants of these weapons are left out.

**The symbol.** A teammate's code is `1003 27 00 EE NNNNNN 0000`:

- `03` is friend.
- `EE` is `71` (Leader individual) when leader is on, otherwise `00`.
- `NNNNNN` is the role, or `000000` when it is Unspecified or a role this app version doesn't know.

milsymbol draws the leader mark above the frame, which makes the symbol about 20 units taller. The symbol's anchor is
the frame centre (milsymbol `getAnchor`), and that is what sits on the position. This needs a pure helper, for example
`teammateSidc(role: string, leader: boolean): string`, next to `composeSidc`.

**Sync and the roster.** `src/lib/db/schema.ts` gets `mission_role` and `mission_leader` columns on the members table.
`src/features/sharing/roles.ts` reads them into `MissionAccess` members as `missionRole` and `missionLeader`.

**The map (`TeammatesLayer`, `teammate-features.ts`, `styles.ts`).**

- Each teammate feature gets a `sidc` property. Teammates' codes join the runtime symbol images in `MissionMap`, so
  they're registered like unit symbols. They scale with the symbol size setting, like units.
- The icon layer draws the symbol, anchored at its frame centre, with `iconOpacity` dimmed when stale. The disc and
  hollow images are no longer used for teammates on the map. The self marker still uses its own images.
- The cone layer stays under the symbol, as a longer version of today's teammate cone. Its length and opacity are
  constants that are easy to tune on a device.
- The callsign label moves down to clear the symbol frame.
- There's no flash: until a member's row (and so their role) is known, they aren't drawn, as today (`names` gates it).

**The Team menu (`TeamMenu`, `TeamMarkerIcon`).**

- Each teammate row draws their symbol at the list's marker size, dimmed when stale.
- Each teammate row also says their role in words, after the callsign: "HAWK · Medic", "HAWK · Medic, leader". With
  role Unspecified it shows only "Leader" when leader is on, and nothing when it's off. A role this app doesn't know
  reads as Unspecified. The screen reader's label for the row says the same. *(My call on the exact form; it is new
  wording, so it goes on the root docs' sharing copy list for the user to review.)*
- The background state stays in the row text, as today.
- A member who isn't sharing their location shows their symbol dimmed. *(My call: it keeps the role visible without
  looking live.)*
- Your own row keeps the self arrow.

**Where it's set (`MissionIdentityScreen`).** The sheet opened from Team gets, below callsign and rank:

- **Role:** a picker of the role list. It uses the app's existing searchable option list, like the unit form's type
  field.
- **Leader:** a switch.
- **Preview:** the symbol as others will see it, updating as the role and leader change.

Saving sends all of them in the one PATCH. The sheet title and the Team row label that open it become "Callsign, rank
and role". *(My call: the root docs' sharing copy list is updated to match, for the user to review.)*

### Where it's built

`map/` is on `feature/more-unit-point-types` (unmerged), which already changes `presets.ts` and the map styles. This
work branches from it, so it ships only after that branch merges. `api/` branches from `main`.

### Older app versions

An older app ignores the new synced columns and keeps drawing discs. A newer app that meets a role it doesn't know
draws Unspecified, with the leader mark if it's set.

### Testing

- **Backend:** the field defaults; PATCH with role and leader, alone and with callsign; format validation (400); the
  sync-config select.
- **App:** `teammateSidc`, including leader, Unspecified and unknown roles, and every listed role being valid to
  milsymbol; the role list and labels; `teammateFeatures` carrying `sidc`; the map layers' styles (stale opacity, the
  cone under the icon); the Team menu marker and the role words on the row (and its screen reader label); the sheet's role picker, leader switch, live preview and the body it sends.
- **Device:** the cone's length past the frame, the label gap, the leader mark, and the dimmed stale symbol. These are
  added as rows to `docs/release-checks.md`.

## Left to the builder

- The exact cone length, opacity and label gap. Start from today's numbers scaled to the symbol, then tune on a device.
- The preview's size on the sheet.
- How the Team list crops a symbol to its marker size. Fit the frame, ignoring the leader mark's extra height, so rows
  stay aligned.
