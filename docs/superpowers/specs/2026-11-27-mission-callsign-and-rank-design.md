# Callsign and rank per mission — design

Status: draft for approval (2026-11-27). Spans `api/` and `map/`.

## Why

A person's callsign and rank are set once, on their account, and show in every mission. Someone may be known by a
different callsign, or hold a different rank, in one team than in another. A member can now set a callsign and a rank for
one mission; everywhere else they keep their account's. Callsigns in a mission must be unique, so two members can't be
confused.

## Goals

- In each shared mission, a member can set their own **mission callsign** and **mission rank**, shown only in that
  mission. Left empty, each falls back to the account's ("the default").
- Only the member sets their own. Nobody else can change them, the owner included.
- **Callsigns are unique within a mission** among its active members. Clashes that the person didn't choose are settled
  automatically, and the person is told why (see "Clashes").
- **Outside a mission, the account callsign is used:** invites and join requests (both who sent them and who they're to),
  the invite cards on Missions and the approver's view of a request.
- **It's explained on screen:** where the mission values are set, where the account values are set (Account,
  the Name and rank sheet), and in a new About section.
- Activity in a mission shows the callsign used in that mission.

## Non-goals

- Per-mission first and last names (they stay account-wide).
- An owner setting someone else's mission callsign or rank.
- Per-mission values on a mission that doesn't sync (there's no team to show them to).
- Setting "no rank" in one mission while the account has one (an empty mission rank means "use the account's").

## Anti-goals

- A join that fails or stalls because of a callsign clash.
- A callsign changing in a mission without the person, and their team, being able to see why.
- Two active members of one mission showing the same callsign.
- An account change silently overwriting a mission callsign the person chose.

## Approaches

1. **Override fields on the membership row (chosen).** Each `MissionMember` row already carries the callsign and rank
   that teammates' phones read, and it is already synced only to that mission's members. Two override fields
   (mission callsign, mission rank) win over the account's when set. Screens keep reading the member row. This is the
   path the names-and-rank design prepared ("Ready for per-mission rank").
2. A separate table of mission identities. Rejected: its own sync rule and privacy checks for the same result.
3. Writing the chosen values straight into the existing copied fields, with no record that they were set by hand.
   Rejected: the next account change can't tell an override from a copy and would overwrite it.

## Design

### Server: data (`MissionMember`)

New columns (each nullable or with `db_default`, per the migrations rule):
- `mission_callsign` (max 16, default ''): the member's chosen callsign for this mission; '' = none.
- `mission_rank` (max 24, default ''): the member's chosen rank for this mission; '' = none.
- `callsign_note` (default ''): why the shown callsign isn't one they chose, so the app can explain it:
  - `numbered`: their account callsign was taken in this mission when they joined, so they got a number ("HAWK 2").
  - `kept`: their new account callsign was taken in this mission, so they kept their previous one here.
  - '': nothing to explain (their account callsign, or a mission callsign they set).
- An auto-assigned callsign (`numbered` or `kept`) is stored in `mission_callsign` with its note.
- `callsign_note_at` (null without a note, added 2026-11-28): when the note was set; kept while the same note stands,
  cleared with it; existing notes took the join time. A phone tells the person about a note only when it was set after
  the account reached that phone (its first check there), so signing in on another phone doesn't repeat old notices.

The existing `callsign` and `rank` columns keep meaning "what this mission shows":
- `callsign` = `mission_callsign` if set, else the account callsign.
- `rank` = `mission_rank` if set, else the account rank.

The `save()` that copies identity from the user and the `sync_member_identity` signal follow those rules (today they
always copy the account's).

### Server: the request to set them

A new request for the signed-in member's own row in a mission (exact path and method are the builder's call, e.g. `PATCH
/api/v1/missions/{id}/me/`), taking `callsign` and `rank`:
- Active members only (the owner too). Same callsign rules as the account (`normalize_callsign`); rank as the account's
  rank field.
- '' clears it: back to the account's. So does a value equal to the account's (it's stored as '' and keeps following
  the account). *(My call: otherwise Team would say "Set for this mission" for a value that looks like the default.)*
- Setting a callsign clears any `callsign_note`.
- Allowed for any active member, with the same base checks as Leave, not the subscription and site-wide sharing checks
  of accept or approve. *(My call: it's the person's own label; a lapsed member's mission is view-only, but what their
  team calls them isn't mission data.)*
- A callsign another active member of the mission shows is refused with a new error code (`callsign_taken`, 409).
  The member's own account callsign is always allowed back unless another member shows it.
- Runs with the mission locked, like the other membership changes, so two people can't take the same callsign at once.
- Returns the member row (as the sync sends it), so the app can show it before sync does.

### Clashes

Uniqueness is checked against the other **active** members of the mission (departing members don't count). Callsigns
are compared normalized. The server's `normalize_callsign` today trims and capitalizes but keeps repeated spaces, which
the app collapses: it now collapses them too, so "HAWK  2" and "HAWK 2" are the same. Stored values with repeated spaces
are tidied by the migration. *(My call.)*

- **Setting a mission callsign:** refused if taken (above). The person chose it, so they pick another.
- **Joining** (an invite accepted, a request approved, a departing member reactivated): if their account callsign is
  taken, they get the lowest free `<callsign> <n>` from 2 up, with note `numbered`. When the result would be longer than
  16 characters, the callsign is shortened before the number is added.
- **Changing the account callsign:** in each mission where they have no mission callsign of their own, the new one is
  used, unless another member shows it there: then that mission keeps their previous callsign, note `kept`.
- **An auto-assigned callsign follows the account:** when the account callsign changes, a `numbered` or `kept` mission
  callsign is replaced by the new account callsign (or numbered again if that is taken too). A callsign the person set
  themselves never changes with the account. *(My call: an automatic one was never their choice.)*
- **Rejoining** (a departing member reactivated): a mission callsign they set themselves is kept if it's still free. If
  another member took it meanwhile, it's dropped and the join rule applies to their account callsign (used if free,
  else numbered, `numbered`), so the notes and notices name the right clash. Their mission rank is kept. *(My call,
  revised in the build: numbering from the hand-set callsign made the explanation name the wrong callsign.)*
- **A blank account callsign** (cleared after joining) never clashes and is never numbered: blanks are skipped.
  Sharing already needs a callsign to join.
- **A clash going away changes nothing:** if the other HAWK leaves, HAWK 2 stays HAWK 2 until its owner changes it or
  clears it. *(My call: callsigns shouldn't shift under a team mid-operation.)*
- **Existing duplicates:** the migration settles them per mission. The owner and then the earliest-joined keep the
  callsign; each later one is numbered (`numbered`). This is logged in Activity like any other change of shown callsign.

### Server: events

- `member`/`callsign_changed` is logged in a mission whenever the callsign **shown in that mission** changes, from any
  cause: setting or clearing a mission callsign, an account change that reaches it, or a migration or auto numbering of
  an existing member. Not for a new member's first callsign (their `joined` event carries it).
- A change of account callsign no longer logs in missions where the shown callsign doesn't change (it has a mission
  callsign of its own).
- Only an automatic **numbering** is logged as automatic: its `values` carry `"note": "numbered"`, with the member as
  actor (their old callsign). Activity words it so it doesn't read as their choice: another member's row reads
  `<OLD> is now <NEW> here: another member already goes by <OLD>`, and the phone's own numbered row reads
  `You are now <NEW> here: another member already goes by <OLD>`. A `kept` change (the shown callsign doesn't change)
  logs nothing in Activity; the Missions notice and the Team note explain it. A change the person made reads as today:
  `VIPER changed callsign from ~~HAWK~~ to VIPER`. *(My call.)*
- Every event's `actor_callsign`, and a member event's `subject_name`, use the callsign shown in that mission (the
  member row's `callsign`), not the account's. Someone acting in a mission they aren't in (none today) falls back to the
  account callsign.
- Rank changes aren't logged (as today).

### Sync

`synced_mission_members` adds `mission_callsign`, `mission_rank`, `callsign_note` and `callsign_note_at`. They're needed for the member's
own row (to fill the sheet and explain a note), and harmless on others' (they only repeat what's shown). Nothing else
changes.

### App

**Setting them (Team).** A **Mission rank and callsign** card sits above the Members list (in the open, not in a menu;
revised 2026-11-27 from an item in the own row's ⋯). It shows the callsign and rank you have here, a line under them
(below), and **Edit**, which opens a sheet like Name and rank. The own row's ⋯ keeps only Leave mission (the owner's
row has none).

```
CALLSIGN AND RANK                                  ✕
[ Callsign    HAWK          ]   (placeholder: the account callsign)
[ Rank        SGT  Optional ]   (placeholder: the account rank; "Optional" while empty)
Set a different callsign and rank for Op Northfield.
This will not affect your account callsign and rank.
Leave empty to use HAWK · SGT.
                         [Cancel]  [Save]
```

- Empty fields save as '' (back to the account's).
- A taken callsign keeps the sheet open: `The callsign HAWK is already taken in this mission. Callsigns within a mission must be unique. Choose another.`
- Other failures say what happened and what to do, as other sharing requests do (offline: try again once connected).
- In landscape it follows Name and rank: the ✕, and the fields in one row.

**Team, Mission rank and callsign.** The line under your callsign and rank:
- `numbered`: `Another member already goes by HAWK, so you're HAWK 2 here. Tap Edit to change it.`
- `kept`: `Another member already goes by VIPER, so you're still HAWK here. Tap Edit to change it.`
- A mission callsign or rank you set: `Set for this mission. Tap Edit to change it.`
- Nothing set: `Set a different callsign and rank for this mission.`

**One-time notice on Missions.** The first time the phone sees its own row in a mission with a `numbered` or `kept`
note, a notice joins the others at the top of Missions, dismissible like the departure notices:
- `numbered`: `Another member of Op Northfield already goes by HAWK, so you're HAWK 2 there. Change it on its Team screen.`
- `kept`: `Another member of Op Northfield already goes by VIPER, so you're still HAWK there. Change it on its Team screen.`

It's shown once per mission and note. Which ones were shown is kept on the phone in a new local table (local keys are
only ever added).

**Explaining the defaults.** One line where the account values are set:
- Account (Callsign card, Name and rank sheet). Settings no longer has a callsign field (removed 2026-11-28: the
  account callsign is edited on Account, a mission's on its Team screen):
  `Your default. You can set a different callsign and rank in each mission on its Team screen.`

**About.** A new About section, **Callsign and rank**, covering:
- The account callsign and rank are your defaults, used in every mission and in invites and requests.
- Each mission can have its own: set them from your row on its Team screen. Only that mission's team sees them.
- Callsigns are unique in a mission: when yours is taken as you join, you get a number (HAWK 2), and you're told. Change
  it any time.
- Activity shows each person by the callsign they had in that mission at the time, and logs callsign changes.

**Activity.** Your own rows' initials use your callsign in that mission (today: the phone's account callsign).

**Copy.** New strings go in the sharing copy doc, exact where marked.

## Constraints

- The API contract comes from the server: regenerate the app's types (`npm run gen:api`), never hand-write them.
- One commit per repo, backend first. Migrations add columns with `db_default`; never remove local-only keys.
- Every message says what happened and what to do next.
- Standard page header and the app's form sheet (`FormSheet`, a `formSheet` route) for the new sheet.

## Left to the builder

- The request's path and method, and the exact shape of its response.
- The local table's name and columns for shown notices.
- How the numbering and the lock fit into `join_mission` and the signal (one helper is expected).
- Whether the migration's settling is a data migration or a one-off step run by it.
- Test layout; the About section's order among the others.
