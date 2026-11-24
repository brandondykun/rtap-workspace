# Activity history: design

## Intent

The Activity panel shows what still needs the person (Needs fixing, Waiting to upload). They expected a log of what
happened as well: "You moved Alpha Platoon · 2 min ago". It answers "what changed in this mission recently, and who did
it". Everyone sees their own history, subscribed or not, so they understand it before they ever see a team's; with a
subscription it becomes the whole team's, from every device. Built before sharing because it stands on its own;
teammates' names show automatically once sharing lands.

## Goals

- A "Recent changes" section in the Activity panel, below Needs fixing and Waiting to upload, for every mission.
- Without a subscription (never subscribed, or lapsed): the person's own changes on this device, offline too.
- With a subscription: everyone's changes from the server, merged with this device's own.
- After a subscription ends: the server still gives what it received while the person was subscribed, nothing after,
  so a lapsed member can't keep watching a mission that is still going on (the user's call). Enforced by the server.
- History goes back 30 days, on the device and on the server.
- Infinite scroll: older entries load as the list nears its end. No "Show older" button.

## Non-goals

- History older than 30 days, export, or an after-action record (a separate feature if wanted).
- Filters, search, notifications or "new since you last looked" badges.
- Members and invites (they appear with sharing; their rows are worded then).
- Undo or restoring an old version from history.
- A device learning about another device's changes without sync.

## Approaches

1. **Device history plus the server's event log (chosen).** The device records its own changes; the server already
   writes one event per uploaded change (who, when, which row, which fields, the new values) and serves them at
   `GET /api/v1/missions/<id>/events/` (newest first, cursor paged, active members only). Covers the unsubscribed case,
   which the server alone can't: without a subscription nothing uploads, so the server has nothing.
2. Server log only: simplest, but someone who never subscribed would see nothing, and a lapsed person would never see
   their newer edits.
3. Sync the event log to devices through PowerSync: offline and live, but a large table in every device's bucket and
   still nothing for the unsubscribed.

## Server

- **Who sees what.** An active member with an active subscription gets every event, as now. An active member without
  one gets only events the server received while they had a subscription (received during any of their subscription
  periods); none if they never had one. Not a 403: the app treats an empty or shortened server history like any other.
- **Callsign.** Each event gains `actor_callsign`: the acting account's current callsign (empty when it has none or the
  account is gone), read at request time, not stored. Through the serializer, so the app's types are generated.
- **30 days.** A new site setting, `event_retention_days` (default 30, editable in the admin like the other site
  settings), and the daily cleanup job deletes events received longer ago than that, alongside
  `prune_deleted_rows` (in `.do/app.yaml` too). This also settles how large the event log may grow.

## App

- **Device history.** A local-only table in each account's file (never synced; it stays when a file switches to
  synced). Every command that changes a mission, item, overlay or overlay link writes one entry in the same write:
  subject, subject id, action, the fields changed, the name and kind at the time, and the edit time (the same `now`
  the change writes as its `updated_at`). Only this device's own commands record; changes arriving from the server
  don't. Entries older than 30 days are dropped (when the panel opens is enough), with a high safety cap per mission
  so one huge mission can't grow it without bound. Adding the table must not change any existing local-only table.
- **What the section shows.**
  - Not subscribed: the device history only.
  - Subscribed, or the mission has synced before: the server's events merged with the device history, newest first.
    An own device entry that matches a server event (same subject id, action and edit time) shows once. A server
    "added" by the person for an item the device has its own "added" entry for is hidden (the first copy uploads
    everything as new at the moment of subscribing; the device's entry has the real time).
  - Offline or the server can't be reached: the device history, with a line saying team changes need a connection.
- **Rows:** actor, verb, subject, time ago.
  - Actor: "You" for the device's entries and for server events by the signed-in account; else the callsign; else
    "Someone".
  - Verb from the subject, action and changed fields: created → "added"; deleted → "deleted"; updated with the
    position → "moved"; the name → "renamed … to <new name>"; notes → "edited notes on"; anything else (symbol, style,
    ranges) → "changed". Several kinds at once: the first in that order.
  - Subject: the name at the time; an item with no name uses its kind ("a point", "a line"). Overlay links: "added
    Alpha Platoon to Fires" / "removed Alpha Platoon from Fires". The mission: "renamed the mission to Op Iron".
  - Time: "just now", "2 min ago", "3 h ago", then the date ("7 Dec, 14:05"), from the edit time.
- **Grouping:** consecutive entries by the same person on the same item within 10 minutes of each other are one row
  with a count: "You moved Alpha Platoon (4×)".
- **Tap:** selects the item on the map and opens its card, as the Needs fixing rows do. A row whose item no longer
  exists on the device isn't tappable.
- **Loading:** the newest 50; more load as the list nears its end, with a small spinner; pulling down refreshes.
- **States, each saying what happened and what to do:**
  - Offline or unreachable (for a mission that syncs): "Showing your changes on this device. Connect to the internet and
    pull down to see your team's."
  - Nothing yet: "No changes yet."
  - The end of the list: "Changes older than 30 days aren't kept."

## Left to the builder

Component, table and file names, the exact loading indicator, how the list scrolls inside the panel, the safety cap's
value, and the grouping and merging helpers' shapes, following the app's existing patterns. The panel can be
redesigned later from the user's designs.
