# Activity history: design

## Intent

The Activity panel shows what still needs the person (Needs fixing, Waiting to upload). They expected a log of what
happened as well: "You moved Alpha Platoon · 2 min ago". It answers "what changed in this mission, and who did it",
which matters most once teammates share missions, but is worth having for one person on several devices now. Built
before sharing because it stands on its own; teammates' names show automatically once sharing lands.

## Goals

- A "Recent changes" section in the Activity panel, below Needs fixing and Waiting to upload, for a mission that syncs.
- Plain rows: who, what, when. Tapping a row goes to the item.
- Only while the account has an active subscription: a lapsed account can't keep watching a mission that is still
  going on (the user's call). Enforced by the server, not only hidden in the app.

## Non-goals

- Keeping history on the device or showing it offline.
- Filters, search, notifications or "new since you last looked" badges.
- Members and invites (they appear with sharing; rows for them are worded then).
- Undo or restoring an old version from history.

## Approaches

1. **Read the server's event log (chosen).** The server already writes one event per change, in the same transaction,
   with who, when, which row, which fields and the new values, and has `GET /api/v1/missions/<id>/events/` (newest
   first, cursor paged, active members only). The app reads it when the panel opens. Cost: online only.
2. Sync the event log to the device through PowerSync: works offline and updates live, but adds a large table to every
   device's bucket and a schema change for a list people glance at. Not worth it now.
3. Log changes on the device: works offline, but only knows this device's own edits, which is the opposite of what
   history is for.

## Server

- The events endpoint requires an active subscription: 403 `subscription_required` otherwise, the same as sync and
  sharing. Membership rules stay as they are.
- Each event gains `actor_callsign`: the acting account's current callsign (empty when it has none or the account is
  gone). Read at request time, not stored. Through the serializer, so the app's types are generated.

## App

- **Where:** a "Recent changes" section at the bottom of the Activity panel, laid out like its other sections. Only for
  a mission that syncs; a mission that stays on the device keeps its current message and no history.
- **Rows:** actor, verb, subject, time ago.
  - Actor: "You" when the event's public ID is the signed-in account's; else the callsign; else "Someone".
  - Verb from the subject, action and changed fields: created → "added"; deleted → "deleted"; updated with the
    position → "moved"; the name → "renamed … to <new name>"; notes → "edited notes on"; anything else (symbol, style,
    ranges) → "changed". Several kinds of change at once: the first in that order.
  - Subject: the event's `subject_name`; an item with no name uses its kind ("a point", "a line"). Overlay links:
    "added Alpha Platoon to Fires" / "removed Alpha Platoon from Fires". The mission: "renamed the mission to Op Iron".
  - Time: "just now", "2 min ago", "3 h ago", then the date ("7 Dec, 14:05"), from the edit time.
- **Grouping:** consecutive events by the same person on the same item, within 10 minutes of each other, are one row
  with a count: "You moved Alpha Platoon (4×)". Grouping happens on what is loaded.
- **Tap:** selects the item on the map and opens its card, as the Needs fixing rows do. A row whose item no longer
  exists on the device isn't tappable.
- **Loading:** the 50 newest when the panel opens; "Show older" loads the next 50; the section can be refreshed by
  pulling down. While loading: the app's usual loading state.
- **States, each saying what happened and what to do:**
  - Offline or the server can't be reached: "Can't load recent changes. Connect to the internet and pull down to try
    again."
  - No active subscription (the app knows, or the server answers 403): "Recent changes need a subscription. Turn it
    back on to see them."
  - Nothing yet: "No changes yet."

## Left to the builder

Component and file names, the exact loading indicator, how the list scrolls inside the panel, and the grouping helper's
shape, following the app's existing patterns. The panel can be redesigned later from the user's designs.
