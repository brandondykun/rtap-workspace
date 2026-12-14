# Invites and requests: a synced change stamp instead of polling

Approved by the owner 2026-12-14 (chose the change stamp over syncing the full lists).

## Why

Missions polls the user's invites and join requests every 15 s, and Team polls a mission's pending requests and
invites every 15 s (the stopgap in `2026-11-25-sharing-design.md`, "Freshness today"). Every signed-in device on those
screens hits the API four times a minute, and changes still take up to 15 s to show.

## Approaches

- **Change stamp through sync (chosen).** A synced row per user says when something about their invites or requests
  last changed; the app fetches the lists (the existing endpoints, unchanged) when it moves. Instant, no polling, the
  server's rules and payloads stay as they are. Lists don't show offline beyond what was last fetched (as today).
- **Full lists through sync.** Invites and requests as synced tables. Shows offline, but the rows would need copies
  of names, ranks, mission names and member counts kept up to date, and a permission rule in the sync config. 3–4 days
  against 1–1½.
- **App-wide websocket.** The live socket exists only while a mission's map is open; a second, always-on socket is new
  realtime infrastructure for the same result.

## Design

Server (`api/`):
- `missions.Inbox` (table `user_inboxes`): one row per user, keyed by the user's id, `changed_at`. Added to the
  `powersync` publication.
- Stream `my_inbox` (auto-subscribed): the signed-in user's own row only.
- Saving or deleting a `MissionInvite` or `MissionJoinRequest` stamps (`missions/inbox.py`, by signal) everyone whose
  lists it changes: the invitee or requester, and the mission's approvers (its owner, and every active member while
  members can invite: the same people `can_invite` allows). Done in the same transaction as the change. Deletes that
  cascade from a user or mission (not the invite or request itself) stamp nobody.

App (`map/`):
- A read-only synced table `synced_inbox`, read as `inbox`.
- Missions' lists (the invites store) are fetched when the stamp moves, as well as on launch, on return to the app and
  on account change. Team's lists, while Team is open for an approver, are fetched when it moves.
- The two 15 s timers go.

Not covered on purpose: a mission renamed or its member count changing doesn't stamp anyone; those details refresh on
the next fetch (opening Missions or Team, or returning to the app). An account whose email isn't confirmed doesn't
sync, and keeps the launch and return fetches.

Deploy: the sync config goes to each PowerSync Cloud instance by hand (staging, then production with the owner's OK).
Until it does, the app just gets no stamps and fetches as above.
