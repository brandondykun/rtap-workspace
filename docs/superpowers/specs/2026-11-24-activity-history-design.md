# Activity history: design

## Intent

The Activity panel shows what still needs the person (Needs fixing, Waiting to upload). They expected a log of what
happened as well: "You moved Alpha Platoon · 2 min ago". It answers "what changed in this mission recently, and who did
it". Everyone sees their own history, subscribed or not, so they understand it before they ever see a team's; with a
subscription it becomes the whole team's, from every device. Built before sharing because it stands on its own;
teammates' names show automatically once sharing lands.

## Goals

- A "Recent changes" section in the Activity panel, below Needs fixing and Waiting to upload, for every mission.
- With a subscription: everyone's changes, from every device, synced to the device like the missions: offline and live.
- After a subscription ends: everything the server received up to the moment the last subscription ended, including any
  gaps between earlier subscriptions; nothing after. The only cutoff is the most recent end (the user's rule), so a
  lapsed member can't keep watching a mission that is still going on.
- Without ever subscribing: the person's own changes on this device.
- History goes back 30 days, on the server and so on devices.
- Infinite scroll: older entries load as the list nears its end. No "Show older" button.
- No needless copies: history the server has reaches the device by sync; the device records history itself only for
  changes the server can never have.

## Non-goals

- History older than 30 days, export, or an after-action record (a separate feature if wanted).
- Filters, search, notifications or "new since you last looked" badges.
- Members and invites (they appear with sharing; their rows are worded then).
- Undo, restoring an old version, or saying when someone's change was overwritten by a newer one.
- View-only shared missions for lapsed members (decided for the sharing step, not built here).

## Approaches

1. **Sync the server's event log to devices; the upload queue for unsent changes; a device log only for missions that
   never synced (chosen).** The server already writes one event per uploaded change, in the same transaction. Synced
   down through PowerSync it works offline and live, and the subscription cutoff falls out of how sync works: the
   device only syncs while subscribed, so it keeps everything up to the last time it synced and gets the gap when the
   person subscribes again. The 30 days falls out too: events the server deletes leave the devices.
2. Fetch the event log on demand plus a device copy of every own change: online only for the team's history, and the
   device keeps a second copy of what the server has. Dropped after the user asked why the copy was needed.
3. Server log only: nothing for someone who never subscribed (nothing of theirs reaches the server).

## Server

- **Events sync.** `mission_events` joins the PowerSync publication (a new migration, the same way as `0005`) and the
  `my_missions` stream (`synced_mission_events`, for the missions the person is an active or departing member of).
  PowerSync needs a text `id`; the event id is a bigint, so the stream casts it (or the builder finds the supported
  form). Sync only runs while subscribed, which gives the cutoff rule.
- **Callsign at the time.** Each event stores `actor_callsign`, the acting account's callsign when the event was
  written (empty when it had none): synced rows can't look it up when read. Purged accounts keep the old events as
  they are. In the events API's serializer too, so the app's types are generated.
- **The events endpoint follows the same rule:** an active member with an active subscription gets every event; without
  one, only events received before their latest subscription ended; none if they never had one. Not a 403.
- **30 days.** A new site setting, `event_retention_days` (default 30, editable in the admin like the other site
  settings, with a sensible minimum), and the daily cleanup job deletes events received longer ago than that,
  alongside `prune_deleted_rows` (in `.do/app.yaml` too). The deletions sync to devices. This also settles how large
  the event log may grow.

## App

- **Three sources, one list, newest first:**
  1. **Synced events** (`synced_mission_events`): everything the server has, from every device. Read-only on the device;
     the app never writes to it.
  2. **The upload queue** (synced files): the person's own changes not on the server yet (offline, or lapsed), shown
     as their rows marked "Waiting to upload". Read from the same queue that feeds the Waiting section; no copy. Once
     uploaded, the server's event takes its place (or, if the change lost to a newer edit, it simply goes).
  3. **A device log, for missions that have never synced.** A local-only table in each account's file. Every command
     that changes a mission, item, overlay or overlay link writes one entry in the same write while the file doesn't
     sync: subject, subject id, action, the fields changed, the name and kind at the time, and the edit time. Once the
     file syncs, it stops growing and stays as the record of what happened before. Adding the table must not change
     any existing local-only table.
- **The first copy.** Subscribing uploads every existing row as new, so the server's history would open with "You
  added …" for everything at that moment. A synced "added" by the person for an item the device log has its own
  "added" entry for is hidden; the device log's entry has the real time.
- **30 days on the device:** anything older isn't shown; device log entries older than that are deleted (when the
  panel opens is enough), with a high safety cap per mission.
- **Rows:** actor, verb, subject, time ago.
  - Actor: "You" for the person's own (device log, queue, or a synced event by the signed-in account); else the
    event's callsign; else "Someone".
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
- **Loading:** the newest 50; more load as the list nears its end, with a small spinner. Everything is on the device,
  so there is no pull to refresh; new synced events appear on their own.
- **Messages:**
  - Nothing yet: "No changes yet."
  - The end of the list, only when the mission was created more than 30 days ago: "Changes older than 30 days aren't
    kept." Creating the mission is itself in its history, so an older mission has had entries dropped; a newer one
    hasn't, and its list simply ends at its first entry. No extra tracking.
  - A mission that syncs while the account isn't syncing (lapsed or signed out): a line above the list, "Your team's
    changes stop at <date>, when syncing stopped. Turn your subscription back on to catch up."

## Left to the builder

Component, table and file names, the exact loading indicator, how the list scrolls inside the panel, the safety cap's
value, how the event id is cast for PowerSync, and the grouping and merging helpers' shapes, following the app's
existing patterns. The panel can be redesigned later from the user's designs.
