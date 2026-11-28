# Sharing missions: invites, join requests, members, departures

Date: 2026-11-25. Spans `api/` and `map/` (backend first, one commit per repo).

## Intent and why

A subscription's main job is letting a team work on the same mission. The server already has membership, invites,
leave/remove and departures (`api/docs/superpowers/specs/2026-11-17-missions-design.md`), and sync already carries a
subscriber's missions to their phones (`docs/superpowers/specs/2026-11-23-subscriptions-and-sync-design.md`). None of
it is reachable from the app. This step makes sharing usable: people find each other by QR code or typed ID, join
with approval, see who is in, and leave or get removed without losing their work.

Live location ("every member sees every other member on the map") is the **next** project, designed separately. It
builds on the synced member list from this one. Push notifications are out of scope for now.

## Decided by the user

- **Two ways in, both need a yes from the other side:**
  - **Invite (person → mission):** every user has a personal QR code (and their typed 9-character public ID, as today).
    An inviter scans the code or types the ID; the invitee accepts or declines.
  - **Join request (mission → person):** every mission has a QR code. Someone scans it **in the app** and that sends a
    request to join; an approver approves or declines. **Scanning the mission's QR code is the only way to request to
    join** (no typed mission code, no link).
- **Who can invite and approve:** the owner, plus every active member when the owner turns on a per-mission switch
  "Members can add people". Off by default.
- **No push notifications** in this step. In-app badges only.
- **Approach B (below):** membership syncs to the phone; invites, requests and every action are direct API calls.
- **Earlier decisions carried in (2026-11-24):**
  - The server refuses inviting, requesting, accepting and approving without a callsign, with the fix-it message "Set
    a callsign so your team can see who you are". The callsign screen stops offering an empty callsign while signed in.
  - A member whose subscription has ended gets **view-only** shared missions (missions they don't own), with a fix-it
    message and "Make a copy". The server refuses uploads whose edits were made while lapsed on missions they don't
    own. Subscribed-but-offline edits keep latest-edit-wins. Owners stay editable.
- **Order:** the two parked sync bugs are fixed first (see "Before sharing").
- From the missions design, unchanged: nobody is added without accepting or being approved; any active member can
  edit everything; only the owner renames or deletes; remove keeps the member's copy, force remove deletes it from their
  phone; the owner deletes rather than leaves; no ownership transfer; **never lose a user's data**.

## Goals

- From a mission, an approver can invite by scanning a person's QR code or typing their ID, see pending invites and
  cancel them, see and answer join requests, see members, and (owner) remove or force remove a member, reset the
  mission's QR code, and turn "Members can add people" on or off.
- Anyone signed in can show their own QR code, scan a mission's QR code to request to join, see their pending
  requests and cancel them, and see and answer invites, with a badge when something waits.
- The phone knows, offline, who is in each synced mission, whether you own it, and whether you are departing.
- A departure (removed, or owner deleted the mission) automatically keeps a copy on the phone and tells the user. Leave
  keeps a copy first. A force remove deletes it and tells the user.
- A lapsed member can't edit shared missions they don't own, and can make an editable copy.

## Non-goals

- Live location (next project), push notifications, invite links, ownership transfer, roles beyond owner / member
  (+ the switch), per-mission callsigns, the mission change history in the Activity panel (it may come here or later;
  not required).
- Real purchases. Deploying PowerSync.

## Anti-goals

- Anyone joining a mission without the owner (or, with the switch on, a member) saying yes.
- A request reaching a mission by any path other than an in-app scan of its current QR code.
- A member (even with the switch on) removing people, resetting the code, or changing the switch.
- A departure, leave, lapse or switch change deleting anything from a phone, except a force remove.
- A pending invite or request silently disappearing (they end only by an answer, a cancel, the mission's deletion, or
  the person joining another way).

## Constraints

- Repo rules: `api/AGENTS.md`, `map/AGENTS.md`. API contract: serializers → OpenAPI → generated TS in
  `map/src/lib/api/schema.d.ts`; never hand-written. Additive migrations.
- Existing server pieces: `api/missions/models.py` (`Mission.owner` server-only, `MissionMember` with `state`
  `active`/`departing` and `departure_reason`, `MissionInvite`), views in `api/missions/views/` (`invites.py`,
  `members.py`, `departures.py`), `CanShare` (`missions/permissions.py`: site switch + subscription),
  `SiteSettings` (`core/models.py`: `sharing_enabled`, `max_mission_seats`, `rate_mission_invite`). Callsign is
  `User.preferred_callsign`.
- Sync: `api/powersync/sync-config.yaml` (one stream; member rows are the parameter, not synced today). The phone has
  synced tables named `synced_<name>` behind the same view names; adding a synced table follows the same pattern
  (`map/src/lib/db/schema.ts`). PowerSync deletes rows from a phone as soon as they leave the user's sync data.
- The app has no camera or QR libraries today (`map/package.json`). Scanning and drawing QR codes needs native modules,
  so this step needs a **new native build** (not an OTA update). v2 work stays off `release/1.x`.
- `422 mission_departing` handling in the connector was left for this step (sync design, "the connector").

## Approaches considered

How the phone learns who is in a mission and what its own role and state are:

- **A. Ask the server each time** (Team panel, invites, departure checks fetch on open). Least work, but offline the
  phone can't tell owner from member (owner-only menus and lapsed view-only would guess), and a removal is noticed
  only when the app asks, so the automatic copy can be late.
- **B. Sync the membership; direct calls for everything else (chosen by the user).** Member rows (with role and state)
  and the mission's "Members can add people" switch come down with the mission through sync, so roles are right offline
  and a departure is seen as soon as it syncs. Invites, join requests and all actions are API calls, because an
  invitee or requester isn't a member yet and may have no subscription, so sync can't reach them. Live location will
  also use the synced member list.
- **C. Sync invites and requests too.** Rejected: someone without a subscription must see an invite before deciding to
  subscribe, and sync runs only for subscribers.

**Freshness today (a stopgap, to replace):** invites and the user's own requests are fetched at launch, on foreground,
when Missions opens, every 15 s while Missions is on screen, and on pull-down; Team asks for its requests and pending
invites every 15 s while open (pull-to-refresh on Android only: in the iOS modal card it stopped the screen taking
taps). **Future:** move these to a push, a websocket (works without a subscription, so it reaches invitees and
requesters) or sync for those it can reach, and drop the polling. The badge on the map's Back to missions row then
stays current too; today it updates on foreground and when Missions is opened.

## Before sharing: the two parked sync bugs

Fixed first, each with its own diagnosis (they are bugs, not design):

1. The `PROTECTS_SQL` lineage clause (`map/src/lib/sync/problems.ts`) together with `clearConfirmedOriginals`
   (`map/src/lib/sync/first-copy.ts`) can leave a "someone deleted it" problem that can't be dismissed.
2. An innocent restored PUT in a refused range is marked `restore_refused`. A `restore_refused` mission has no in-app
   recovery today; the fix must leave the user a way out (never lose data).

**Restores are invisible to the user (decided 2026-11-25).** The user found the "restored copy" confusing: a mission
vanishing and coming back as "Op Alpha (restored)". The safety net stays (the engine deletes refused rows, so the app
puts them back under a new internal id), but the user never sees it:

- A restored mission keeps its name (no " (restored)"); a restored item keeps its place and name. New ids are never
  shown.
- A row refused even after being restored (`restore_refused`) is listed in Activity as: "<lead> didn't sync. It's
  saved on this phone." / "Tap Try again. If it still doesn't sync, we've been told and an update will fix it." with a
  **Try again** button (replacing Got it). Try again puts it back from the hidden originals and uploads it again
  right away. The automatic retry after an app update stays.
- While refused, it can't be on the map: the engine would delete it again, and putting it back each time would loop
  uploads. It stays saved on the phone, hidden, and listed in Activity until Try again succeeds.
- **A refused whole mission** has no Activity to open (Activity lives inside a mission). It stays in the Missions list
  where it was, as a card built from its hidden originals (name, counts): dimmed, "Didn't sync. It's saved on this
  phone.", with **Try again**. It can't be opened until it syncs. This closes a gap that exists today too.

## Design

### Server: data

- `Mission` gains:
  - `members_can_invite` (bool, default false). **Synced** to members.
  - `join_code` (**synced** to members, changed only through the API; 2026-11-27, was server-only: the QR then shows at once and offline, and a reset reaches every member's phone): a random, URL-safe code with enough entropy
    that guessing is impractical (≥ 128 bits; builder picks the encoding), unique, created with the mission (backfill
    existing ones). Reset replaces it; the old code stops working at once.
- `MissionMember` gains denormalized, synced columns so a phone can show members without another call:
  `public_id`, `callsign` (kept current when the user changes `preferred_callsign`), `is_owner`. The builder picks how
  they stay current (signals or save hooks) and backfills.
- New `MissionJoinRequest`: `id`, `mission`, `user`, `created_at`, `state` (`pending` or `declined`), `answered_by`,
  `answered_at`; unique `(mission, user)`. Approval turns the request into a membership and deletes the request.
  **Declined requests are kept** until the requester dismisses them, so the requester can see "Declined" (my call:
  otherwise a decline is indistinguishable from "still waiting" on a phone that missed it). A declined requester may
  scan again; that turns the row back to `pending`.
- Seats: `max_mission_seats` counts active members + pending invites + **pending requests**.
- New `MissionDeparture` record (server-only), written whenever a membership ends: on leave, on force remove, and on
  a departure's acknowledgement (which still deletes the member row as today). It holds `mission`, `user`, `reason`
  (`left`, `removed`, `force_removed`, `mission_deleted`), `at`. It exists for an account's **other phones** (see
  "One account on several phones"). Removed when the user rejoins; pruned after a long window (builder picks, e.g.
  180 days, like `prune_deleted_rows`).

### Server: who may do what (changes in bold)

| Action | Who |
| --- | --- |
| Invite a user (scan or typed ID) | **owner, or any active member when `members_can_invite`** |
| Cancel a pending invite | the member who sent it, or the owner (unchanged) |
| See the mission's pending invites | **same as invite** |
| See the mission's QR code (join code) | **any active member** (showing it is harmless: every request still needs a yes) — my call |
| Reset the join code | **owner** |
| Turn "Members can add people" on/off | **owner** |
| Request to join (by join code) | **any signed-in user with a subscription and a callsign, not already a member** |
| See / cancel / dismiss my own requests | **the requester** |
| See the mission's join requests; approve / decline | **owner, or any active member when `members_can_invite`** |
| Accept / decline an invite | the invited user (accept needs subscription + callsign) |
| Remove / force remove | owner (unchanged) |
| Leave | any active member except the owner (unchanged) |

- **Callsign rule:** inviting, accepting, requesting and approving each refuse a user with an empty callsign:
  `403 callsign_required`, message "Set a callsign so your team can see who you are".
- Turning the switch off leaves pending invites and requests valid; members just can't send or answer new ones (my
  call, from "nothing silently disappears").
- Cross-cleanup: approving a request deletes any pending invite for that user on that mission; accepting an invite
  deletes that user's request on that mission. Deleting a mission deletes its pending requests (as with invites).
  A departing user may request again; approval turns their row back to `active` (same as re-invite today).
- Errors follow the existing style (stable `code`, human `message`, 404 for missions the caller can't see). New codes
  at least: `callsign_required`, `join_code_invalid` (unknown or reset code; same answer for both),
  `already_member`, `already_requested` (or return the existing pending request; builder's call), `mission_full`
  (existing seats code if there is one), `not_allowed_to_invite`.
- Rate limits: request-to-join throttled like invites (a new `rate_mission_join_request` site setting, default
  matching `rate_mission_invite`).

### Server: endpoints (new unless noted)

- `POST missions/{id}/invites/` (existing): permission per the table; callsign rule.
- `POST join-requests/` body `{code}` → the request (mission name, member count, state). `CanShare` + callsign.
- `GET join-requests/` → my requests (pending and declined) with mission name.
- `DELETE join-requests/{id}/` → cancel (pending) or dismiss (declined).
- `GET missions/{id}/join-requests/` → pending requests: requester public ID, callsign, when.
- `POST missions/{id}/join-requests/{id}/approve/`, `.../decline/`. Approve needs `CanShare` + callsign for the
  approver, and a seat.
- `GET missions/{id}/join-code/` → `{code}` for any active member. `POST missions/{id}/join-code/reset/` (owner) →
  the new code.
- `PATCH missions/{id}/settings/` body `{members_can_invite}` (owner). Not through the upload endpoint: it's a
  server-owned column, and the upload refuses unknown owner-only columns today.
- `GET invites/` (existing) stays available **without** a subscription, so a non-subscriber sees the invite that
  gives them a reason to subscribe. Its response gains whatever the app needs to show the inviter's callsign.
- Every change writes a mission event where the existing event log has a matching kind (member joined, left,
  removed); request created/approved/declined are added as event kinds only if cheap (builder's call).
- The admin lists join requests alongside invites.

### Server: sync

- The stream adds:
  - `missions.members_can_invite` and an `owner_public_id` (or equivalent) column on the synced `missions` row.
  - `mission_members` rows for each mission in `mine`, as `synced_mission_members`: `id`, `mission_id`,
    `public_id`, `callsign`, `is_owner`, `state`, `departure_reason`, `joined_at`. **Other people's departing rows are
    not sent**; the user's own row is sent in either state (the departing state is how the phone learns to copy).
    The builder writes this filter in whatever form the stream syntax accepts.
- The publication gains any new columns; a migration keeps production in step.
- `user_id` is never synced (members are shown by public ID, as today).

### Server: lapsed edits

- The upload endpoint already refuses everything without an active subscription (`403 subscription_required`, kept
  queued). New: when an upload is accepted, operations on missions the uploader **doesn't own** whose edit time falls
  in a stretch when the uploader had no active subscription are **set aside per operation** (`200` with a `set_aside`
  entry, code `edited_while_lapsed`), so the rest of the batch, including edits to the user's own missions, still
  applies. The edit time is the row's client `updated_at` (client clocks are trusted as they are for
  latest-edit-wins today). The app also blocks such edits; this guards the case it can't (a stale `/me` offline).
- The app keeps those edits (never lose data): on an `edited_while_lapsed` set-aside, the connector runs the copy
  routine for that mission **before** completing the transaction, so the copy ("Op Northfield (copy)") holds them,
  and records the problem with the fix-it message "Changed while your subscription had ended. Your changes are in
  Op Northfield (copy); shared missions can't be changed without a subscription." My call.

### App: data

- A synced table `mission_members` (view name) from `synced_mission_members`, read-only on the phone (never uploaded:
  the connector skips it; changes go through the API). The synced `missions` row gains `members_can_invite` and
  the owner's public ID; local-only files have neither and behave as today.
- Helpers: `myRole(missionId)` → `owner` | `member` | `departing` | `local` (not shared / file doesn't sync), and
  `canInvite(missionId)`. Lapsed = last known `/me` has no active subscription.

### App: what the user sees

The builder lays out every new piece (Team panel, My code, scanner, invites and requests, notices, view-only banner)
in the app's existing patterns. Once it's built, the user reviews the pieces on the phone, makes proper designs, and
hands them back for final styling (the user's plan, 2026-11-25). Function first; no pixel polish in this step.

### App: Team panel

Opened from the mission's menu ("Team"), in the existing side-panel style, following the map card standards
(16 pt card, 8 pt inset, 40 pt rounded-lg buttons) and the app's colors:

```
 TEAM · Op Northfield
 ┌──────────┐  Scan to request to join
 │ ▓▓ QR ▓▓ │  [Reset code]              (owner)
 └──────────┘
 Members can add people  [ off ]             (owner; others see the state as text)
 REQUESTS (1)      K9-ALPHA     [Decline] [Approve]      (approvers)
 MEMBERS           RAVEN (owner) · K9-BRAVO  [⋯]  (owner: Remove / Force remove)
 PENDING INVITES   HAWK          [Cancel]               (approvers)
 [ Invite: scan code | type ID ]                        (approvers)
 [ Leave mission ]                                      (members, not owner)
```

- Members come from the synced table; requests and pending invites are fetched when the panel opens and refreshed
  while it is open (every 15 s) and on pull-to-refresh (Android only; see Freshness today).
- Missions that aren't shared yet show the panel too (the owner is the only member), so sharing starts here. A mission
  in a file that doesn't sync shows why (signed out / no subscription) and how to fix it, instead of the controls.
- Force remove and Reset code ask for confirmation, saying what happens ("deletes it from their phone" / "the old code
  stops working").
- All failures use fix-it messages (callsign missing, subscription needed, mission full, sharing turned off site-wide).

### App: personal QR code and scanning

- The Account screen shows "My code": the user's QR code and their typed ID beneath it.
- One in-app scanner (camera permission asked on first use, with a fix-it message if denied) reads both kinds of code.
  Payloads are versioned and typed so the app tells them apart and ignores anything else, e.g. `rtap:u1:<public_id>`
  and `rtap:j1:<join_code>` (exact format is the builder's call). The scanner opened from **Invite** accepts only person
  codes; the one opened from **Scan to join** (Missions screen) accepts only mission codes, and says so if you scan the
  wrong kind.
- A mission code scanned with the phone's own camera does nothing useful (it isn't a link). My call; consistent with
  "only in-app scan".

### App: invites and requests on the Missions screen

- An **Invites** section at the top of Missions when anything waits: each invite shows mission name, who invited
  (callsign), member count, Accept / Decline. Below it, **My requests**: "Waiting for approval" (Cancel) or "Declined"
  (Dismiss). A badge on the Missions entry while invites wait.
- Fetched on app start, on return to the foreground, when Missions opens, and on pull-to-refresh (no push).
- Accepting (or being approved) makes the mission arrive through sync; the row appears when it does. A "Scan to join"
  button sits with the existing create-mission action.

### App: departures, leaving, lapsing

- **One copy routine** (new): copies a mission (items, overlays, links) into a new mission owned by the user, in the
  open file (synced files queue it for upload; local files keep it local). Used by departures, Leave, "Make a copy"
  and `edited_while_lapsed`. It copies what the phone shows, including changes still waiting to upload. Naming: a
  departure or leave copy keeps the mission's name (the original goes away); "Make a copy" and lapsed-edit copies
  are named "<name> (copy)" (the original stays). My call.
- **Departure copies have deterministic ids** (UUIDv5 of the original mission/row id and a fixed per-purpose
  namespace, builder's details), so every phone of the account that makes the departure copy writes **the same**
  mission and rows. Their uploads merge by latest-edit-wins instead of making duplicates. My call.
- **Departure:** when the user's own synced member row turns `departing`, the app runs the copy, then calls
  `POST departures/{id}/ack/`; PowerSync then removes the shared mission. The user sees a notice (below): "You were
  removed from Op Northfield. Your copy is kept on this phone." (or "…was deleted by its owner…"). The copy is checked
  as done before the ack, so a crash between them repeats the ack, not the copy. Departures are also checked on app
  start via `GET departures/` (in case sync missed the state, e.g. a lapsed member).
- **A lapsed member's departure:** found via `GET departures/` while the phone isn't syncing, so PowerSync can't remove
  the original after the ack. The app records the mission as departed locally (per file) and hides it; when sync
  resumes PowerSync removes it and the record is dropped. My call.
- **`422 mission_departing`** in the connector: make sure the departure copy exists (run it if not), then complete
  the transaction (the copy holds those edits).
- **Notices:** departure, force-remove and leave-from-another-phone messages appear as dismissible notices at the top of
  the Missions screen, kept in a small local per-file table until dismissed (the activity log stops growing once a
  file syncs, so it can't hold them). My call.
- **Force remove:** the mission disappears from sync. The phone learns the reason from the server (`GET departures/`
  gains ended memberships from `MissionDeparture`, or a small companion endpoint; builder's call) and shows "Op
  Northfield was removed from this phone by its owner." If it can't tell, a neutral "Op Northfield is no longer on
  this phone" rather than a wrong reason.
- **Leave:** confirm, run the copy, then `POST missions/{id}/leave/`. Online only (it's an API call).

### One account on several phones

The member row is per account, but an account's file syncs to every phone it's signed in on. After one phone acks or
leaves, the row is gone, so another phone never sees `departing`. Without care, that phone's queued edits to the
mission would be refused as plain `forbidden` and lost when PowerSync removes the mission. So:

- The upload endpoint answers operations on a mission the user has a `MissionDeparture` record for with
  `422 mission_departing` (not `forbidden`), so the late phone takes the same path: copy (same deterministic ids,
  merging with the first phone's copy, including its own pending edits), then complete. PowerSync applies no download
  while uploads are queued, so the mission is still on the phone when the copy runs.
- A late phone with nothing queued just sees the mission go and shows the notice with the recorded reason ("You left
  Op Northfield on another phone. Your copy is kept." etc.), and gets the copy through sync from the first phone.
- This replaces the deferred "per-device departure acks" item: no per-device acks are needed.
- **Lapsed:** a mission the user doesn't own is **locked** (changed 2026-11-28 from a view-only map with a banner).
  Sync stops at the subscription's end, so its map would be a frozen snapshot that looks live. Its Missions card is
  dimmed with a lock and "Locked: your subscription has ended"; a tap opens a popup ("<name> is locked … Make a copy to
  keep using what this phone has, from its last sync.") with **Make a copy** (opens the copy) and Cancel. Leave stays on
  the swipe. If it ends while the map is open, the map goes back to Missions and shows the same popup. The map's editing
  tools stay disabled for a lapsed member as a safety net until it has gone. Owned missions stay editable.

### App: callsign

- While signed in, the callsign screen doesn't accept an empty callsign. Signed out stays as today.

## Testing

- API (pytest): every row of the permission table, both switch states; callsign refusals; join code reset invalidates
  the old code; request lifecycle (pending, declined, re-request, cancel, dismiss, approve deletes invite and vice
  versa, seats include requests); `GET invites/` without a subscription; lapsed-edit refusal at the period edges;
  sync stream returns members (own departing row yes, others' no) and the new mission columns; callsign change updates
  member rows.
- App (jest): role helpers; Team panel per role and switch state; scanner accepting only the right kind; invites /
  requests lists; departure → copy → ack (crash between them); `mission_departing` handling; leave; lapsed view-only
  and Make a copy; callsign screen while signed in.
- By hand on two phones with two accounts: invite by scan and by typed ID, request by scan, approve/decline, switch
  on/off, reset code, remove (copy kept), force remove (deleted, noted), owner deletes mission, leave, lapse a
  member's test subscription (view-only, Make a copy), offline role checks.

## Left to the builder

- Join code encoding and QR payload format; QR and camera libraries (Expo-compatible; note the new native build).
- How denormalized member columns stay current; the stream filter syntax for "own departing row only".
- Request refresh intervals; whether `already_requested` is an error or returns the existing request.
- Exact event kinds for requests; admin layout.
- File layout in both repos.

## Revision 2026-11-26: leave asks about the copy; a fresh copy per departure; clear messages; shared missions stand out

Decided by the user after the build's final review found that a refused Leave deleted its copy, which left a server
tombstone on the departure copy's id, so a later departure's copy was refused and lost.

- **Leave asks.** Tapping Leave asks "Leave <name>? You won't see your team's changes any more." with **Keep a copy**,
  **Leave without a copy** and **Cancel**. Keep: copy, then leave. Without a copy: no copy, just leave; the mission
  goes from the phone. Leave is only possible online and signed in: checked first, before any copy, with a message
  saying so ("You're offline. Connect to the internet, then tap Leave again."). If the server still refuses after a
  copy was made, the copy is **kept** (never deleted) and the message says what happened and what to do.
- **The account's other phones follow the choice.** The server records it; a phone that later gets `mission_departing`
  for that leave copies its unsent edits into the copy if the user kept one, and drops them with the mission if not,
  with a notice saying which ("You left <name> on another phone and kept a copy." / "...without keeping a copy.").
- **A fresh copy per departure.** Each departure has a server-issued departure token (a UUID). For a removal or a
  deleted mission the server makes it when the membership ends; for a leave the phone makes it and sends it with the
  leave. The departure copy id is UUIDv5 of `departure:<public_id>:<token>:<original id>`, so every phone of the
  account still builds one shared copy for that departure, and a copy deleted after an earlier departure can never
  block a later one. The token reaches phones through the synced member row (departing), `GET departures/` and the
  `mission_departing` error data. Lapsed copies have per-mission ids for each lapse: UUIDv5 of
  `lapsed:<public_id>:<lapse>:<original id>`, the lapse being when the account's latest ended subscription ended
  (`subscription_ended_at` on `GET /me/`, in ms; `none` if none has), so a copy deleted after one lapse never swallows
  the next lapse's edits.
- **Messages.** Every message, especially failures, says plainly what happened and the next step. No bare codes.
- **Shared missions stand out on the Missions list**: a clear shared mark with the member count (e.g. "Shared · 4"),
  and "Owner" or "Member", so they are easy to tell from missions only on this phone. The builder picks the visual in
  existing patterns; the user restyles later.
