# Names and rank — design

Status: draft for approval (2026-11-27). Spans `api/` (first) and `map/`.

## Why

Today a teammate is only a callsign. On a real team that isn't enough to know who someone is, especially when
deciding whether to approve a stranger who scanned the mission code. Each account gets an optional first name, last
name and rank, shown to the people who need them: teammates, and the people on either side of an invitation or a join
request.

## Goals

- An account has three optional fields: **first name**, **last name**, **rank**. Rank is free text, so any service or
  organisation's ranks work (`SGT`, `Capt`, `Lt Cmdr`, `Firefighter II`).
- The owner of the account edits them on the Account screen.
- **Team screen:** each member row shows rank and name under the callsign.
- **Join requests:** the people who can approve a request (the owner, or every member while Members can add people is on)
  see the requester's rank and name.
- **Invitations:** someone invited to a mission sees the inviter's rank and name.
- Works offline: teammates' names arrive with the mission through sync, like callsigns today.

## Non-goals (now)

- **Per-mission rank.** Later, a member may set a different rank for one mission, overriding their account rank there.
  The member sets it themselves. This design must make that a small addition (see "Ready for per-mission rank"); it
  doesn't build it.
- Names or rank anywhere else: the activity history, map labels, the missions list, the toast after joining.
- Requiring names, or asking for them at sign-up.

## Anti-goals

- **Names leak to people outside your missions.** Only these see them:
  - members of a mission you're in (active members, as the sync already decides);
  - approvers of a join request you sent, for that request;
  - the person you invited, on that invitation.

  In particular:
  - Looking someone up by Public ID (Invite by ID) stays callsign only.
  - An inviter's own list of pending invites doesn't show the invitee's name; the invitee isn't on the map yet.
  - Your name stops reaching a mission's phones once you leave it; the sync already stops sending departed members'
    rows to others.
- Rank or name ever replaces the callsign. The callsign stays the primary label and the source of the initials.

## Constraints

- The API owns the contract: serializer fields → OpenAPI → `npm run gen:api` in `map/`. No hand-written types.
- Migrations are additive (new columns with a blank default).
- In `map/`: only add columns to local tables; never rename or remove keys.
- Every message says what happened and the next step.
- The Privacy Policy is already due an update before accounts ship (it says there are no accounts). That update must
  also cover names and rank: what's collected, that it's optional, and who sees it. Shipping this feature depends on
  that update; writing the policy is not part of this work.

## Approaches considered

- **A. Copy onto membership rows (chosen).** `mission_members` already carries a copy of each member's callsign, kept
  current when the account changes, and the sync sends a mission's member rows only to its members. Names and rank
  ride along the same way. Privacy comes from the existing sync rule. Per-mission rank later is one more column on the
  same row.
- B. A separate synced "people" table, one row per person. One copy per person, but the sync rule ("people I share any
  mission with") is harder in PowerSync, and per-mission rank would still need a per-membership column. Rejected.
- C. Fetch names from the API when Team opens. Not offline. Rejected.

The user picked A.

## Design

### Account (api)

- `User` gains `first_name`, `last_name` (each up to 40 characters) and `rank` (up to 24), all `blank=True`, default
  `""`.
- `/me/` returns them and accepts them in PATCH. Values are trimmed; blank clears. Case is kept as typed (`Lt Cmdr`
  stays `Lt Cmdr`). Over-length values fail validation with a message that names the limit.
- The admin shows and searches them. `dev_accounts` saves and loads them.

### Membership rows (api + sync)

- `MissionMember` gains `first_name`, `last_name`, `rank`, copied from the user in `save()` exactly as `callsign` is
  (and added to `update_fields` the same way).
- The `post_save` signal on `User` that keeps member callsigns current also keeps these three current, on every
  membership of that user, in one update.
- The PowerSync sync rule for `synced_mission_members` selects the three new columns. No change to who receives the
  rows.

### Join requests and invitations (api)

- The approvers' list of a mission's pending join requests (`MissionJoinRequestSerializer`) adds the requester's
  `first_name`, `last_name`, `rank`.
- An invitation as the invitee sees it adds the inviter's `first_name`, `last_name`, `rank` (alongside the existing
  `invited_by_callsign`). The invitee's own fields are not added to anything the inviter sees.
- `PublicUserSerializer` (lookup by Public ID) is unchanged.

### App (map)

- Local schema: `mission_members` gains `first_name`, `last_name`, `rank` (text). Types from `gen:api`.
- **Account screen:** a "Name and rank" row (showing the current values, or "Add your name and rank") opens a form
  sheet (the app's standard `FormSheet` + `SheetButtons`, like New mission) with three fields: Rank, First name,
  Last name, and Save. A hint says who sees them: "Only people on your missions see these, and anyone you invite or
  ask to join." Save PATCHes `/me/`; a failure keeps the sheet open with the reason and Try again.
- **One display rule everywhere:** `rank first last`, skipping blanks and joined by single spaces (`SGT John Smith`,
  `SGT`, `John Smith`). Nothing at all when all three are blank.
- **Team:** each member row shows that line under the callsign, muted, one line, truncated. The same applies to the
  pending join requests shown on Team to approvers.
- **Invites card (Missions):** `Invited by HAWK · SGT John Smith · 3 members`; when the inviter has no name or rank,
  it stays as today.
- Signed out, or a file that doesn't sync, has no names: nothing new shows.

### Ready for per-mission rank

The design keeps that later change small:
- The `rank` on a membership row always means "the rank shown in this mission". Today it's always the account's rank.
- Every screen reads a teammate's rank from the membership row, never from the account.
- Later, the member sets a rank for one mission; a new nullable column on their row holds it and wins over the account
  rank. The signal stops overwriting that row's rank while the override is set. Screens don't change.

## Left to the builder

- Exact field order and keyboard settings in the sheet (words capitalised for names, not for rank).
- Whether the signal update is one `update()` call or several, provided a user with many memberships is handled
  without loading each row.
- Test names and fixtures.

## Wording to add to the sharing copy doc

- Account row: `Name and rank`; empty: `Add your name and rank`.
- Sheet title `Name and rank`; fields `Rank`, `First name`, `Last name`; hint above.
- Over-length: `Rank can be up to 24 characters.` / `First name can be up to 40 characters.` /
  `Last name can be up to 40 characters.`
