# Subscriptions (mocked) and sync with PowerSync

## Intent and why

rtap v2 adds team features. A subscription unlocks them: all of the user's missions sync to the server and to their
other phones, and (in the next step) they can share missions. This step builds sync, and the subscription it depends
on, entirely on the developer's machine: a local PowerSync service in Docker beside the API and Postgres. Nothing is
deployed. Sharing in the app (invites, members, leaving) is the step after this one.

Subscriptions are mocked, but in the shape real ones will have, so that when App Store / Google Play purchases arrive
they fill the same record and nothing else changes (the user's request: "model this close to how subscriptions will
work").

## Decided by the user

- **All local for now.** PowerSync runs in `api/docker-compose.yml`; nothing is deployed.
- **Sync first, then sharing.**
- **Syncing is tied to a subscription, not to signing in** (2026-11-18). Signed in without a subscription stays
  local-only. A subscriber's sync covers all their missions, not only shared ones. Never signed in: local-only, as v1.
- **The subscription mock:** a real subscription record per user on the server (plan, source, expiry date), one
  "active right now?" check used everywhere, created and edited in the admin with source "admin". The app reads the
  status from the account details and shows it on the Account screen. A development-only "Start test subscription"
  action creates a short one (10 minutes) to test the in-app flow and expiry.
- **When a subscription expires:** syncing stops and the missions stay on the phone, local-only, like signing out.
  Nothing is deleted. Changes made meanwhile wait and upload if they renew.
- **Approach A (below):** a short-lived sync pass from the API, issued only to active subscribers.
- **Never lose a user's data** (from the missions design; it governs every choice here).

## Goals

- A subscribed, signed-in user's missions (items, overlays, overlay links) upload to the server and download to every
  phone they sign in on, without the user doing anything.
- Offline edits queue and upload when the phone is back online; the server's responses (set aside, refused, too big)
  are handled as the missions design requires.
- Subscription status is visible on the Account screen; an admin can grant, extend and end subscriptions.
- An expired or missing subscription stops sync on the server side (no app-only gate), and never deletes anything from
  the phone.
- Everything runs with `docker compose up` in `api/`, and a phone on the same network can sync against it.

## Non-goals

- Sharing UI: invites, members, leave/remove, and handling departures (copy then acknowledge). Departures only arise
  from sharing, so the app's `mission_departing` handling lands with sharing. The sync rules include departing members
  now, so nothing in them changes then.
- Real purchases (StoreKit / Play Billing / RevenueCat), store notifications, receipts.
- Deploying PowerSync (App Platform or Droplet, undecided) or turning it on in preview/production builds.
- Live location, orders, messages.
- Conflict review or merge UI beyond the activity panel's "needs fixing" list, and the mission change history (the
  sharing step).

## Anti-goals

- **Deleting missions from a phone** because a subscription lapsed, a sync pass was refused, the user signed out, or
  they switched account.
- A non-subscriber reading or writing synced data by any path, including presenting their normal access token to
  PowerSync.
- One account's missions syncing into another account's file on the same phone.
- The first upload of a large local library stalling, or being refused for size.
- An upload that can never succeed blocking the queue forever.

## Constraints

- Repo rules: `api/AGENTS.md` (DRF, `IsAuthenticated` by default, additive migrations, new env vars in every place:
  `config/settings.py`, `.env.example`, `docker-compose.yml`, `.do/app.yaml`), `map/AGENTS.md`. The API contract flows
  serializers → OpenAPI → generated TS in `map/` (`src/lib/api/schema.d.ts`); never hand-written. One commit per repo,
  backend first.
- Server tables already match the device (`api/missions/models.py`: `missions`, `map_items`, `overlays`,
  `map_item_overlays`, `mission_members`; device schema `map/src/lib/db/schema.ts`). Server-only columns (`owner`,
  `deleted_at`, `field_times`) are not synced to devices.
- The server stamps `created_by` / `updated_by` with the user's `public_id` on upload (`missions/upload.py`).
- Upload contract and the app's duties: `api/docs/superpowers/specs/2026-11-17-missions-design.md`, sections "Sync
  upload" and "What the sync project must do".
- One database file per account on the phone (`map/src/lib/db/app-database.ts`, `stores/phone-accounts.ts`).
- The managed Postgres in production has `wal_level = logical` (`api/docs/superpowers/notes/2026-11-17-postgres-wal-level.md`).
- PowerSync deletes rows from a phone as soon as they leave that user's sync data.

## Approaches considered

Where the server checks for a subscription before a phone gets its missions:

- **A. A separate sync pass (chosen by the user).** The app asks the API for a short-lived token for PowerSync. The
  API issues it only to an active subscriber, valid ~5 minutes and never past the subscription's expiry. PowerSync
  accepts only these passes. On expiry the next pass is refused, the phone stops syncing, and it keeps everything.
  The sync rules only decide membership.
- **B. The normal access token, with the subscription check in the sync rules.** Rejected: the rules can't compare
  against the current time, so a scheduled job would have to flip an "active" flag; and when the rules stop matching,
  PowerSync deletes those missions from the phone, which breaks "never lose data".
- **C. The app decides whether to sync.** Rejected: easy to get around; the check must be on the server.

## Design

### Server: subscriptions (`api/subscriptions/`, new app)

- `Subscription`: `id`, `user` (FK), `plan` (text choices; one plan for now, e.g. `team`), `source` (`admin`,
  `dev`; later `app_store`, `google_play`), `starts_at`, `expires_at`, `created_at`, `note` (admin's free text).
  Several rows per user are allowed (renewals, purchases from two stores); later store fields (original transaction
  id, product id) are added then, additively.
- **The one check:** `active_subscription(user, at=now) -> Subscription | None`: a row with `starts_at <= now <
  expires_at`, the latest-expiring if several. Every gate calls it: the sync pass, the upload endpoint, and `CanShare`
  (invites/accepting) for the sharing step.
- **Account details:** `GET /api/v1/me/` gains `subscription: {plan, source, expires_at} | null` (active only).
- **Admin:** a Subscriptions list (user email/public ID, plan, source, starts, expires, active yes/no), add/edit, and
  an inline on the user page. Ending one early = setting `expires_at` to now.
- **Dev grant:** `POST /api/v1/subscriptions/test/` creates a `source=dev` subscription for the caller, starting now,
  `SUBSCRIPTION_TEST_MINUTES` long (default 10). Only when the setting `SUBSCRIPTION_TEST_GRANTS` is on (env var, on
  in `docker-compose.yml`, off by default and in `.do/app.yaml`); otherwise 404. If one is already active it extends
  nothing and returns the active one.

### Server: the sync pass (`missions/` or `subscriptions/`, builder's choice)

- `POST /api/v1/sync/token/` (confirmed email required): `200 {token, expires_at, endpoint}` or `403
  subscription_required`. `endpoint` is the PowerSync URL from a new env var `POWERSYNC_URL`, so the app needs no
  separate setting and follows the API host it already uses.
- The token: RS256 with the existing key and `kid` (same JWKS), `sub` = user id (the same id the access token uses
  and `mission_members.user_id` stores), its own audience `JWT_SYNC_AUDIENCE` (e.g. `rtap-sync`), `exp` =
  min(now + `SYNC_TOKEN_MINUTES` (5), subscription `expires_at`).
- **PowerSync accepts only the sync audience.** Today's access tokens carry `JWT_AUDIENCE` "rtap", whose comment says
  PowerSync accepts it (`accounts/tokens.py`); that comment and any config relying on it change, so a non-subscriber's
  access token is useless to PowerSync.
- PowerSync ends a stream when its token expires and asks the app for a new one. So a subscription that runs out
  stops syncing at its expiry time exactly (the last pass ends then), and one ended early (in the admin, or later a
  store refund) stops within `SYNC_TOKEN_MINUTES` at most. Either way nothing leaves the phone.

### Server: upload endpoint

`POST /api/v1/sync/upload/` also requires an active subscription: `403 subscription_required`, nothing stored (unlike
422 refusals). The app keeps the batch queued (below).

### Server: PowerSync service (local)

- `docker-compose.yml`: Postgres started with `wal_level=logical`; a `powersync` service (the official self-hosted
  image, pinned version) on its own port, replicating from the `rtap` database and keeping its bucket storage in
  Postgres (a separate database or schema in the same container, so no MongoDB). Its config file and sync rules live in
  `api/powersync/`. It reads the API's JWKS (`/api/v1/auth/jwks.json`) and accepts audience `rtap-sync`.
- A migration creates the publication PowerSync replicates from (the four mission tables and `mission_members`), so
  production gets the same publication when it migrates. The replication role and permissions it needs are the
  builder's to settle and record.
- The dev phone reaches it on the Mac's LAN address, like the API today.

### Server: sync rules

One bucket per mission the user belongs to, **active or departing**:

- Parameter: `mission_members` where `user_id` = the token's `sub` and `state` in (`active`, `departing`) → `mission_id`.
- Data: `missions` (that id), `map_items`, `overlays`, `map_item_overlays` (that `mission_id`), with exactly the device's
  columns and names; ids as text. Soft-deleted missions (`deleted_at` set) still sync to departing members, since
  that is how they copy them; the owner's member row is removed when they delete, so it leaves their phones.
- Whether to write these as Sync Rules or the newer Sync Streams is the builder's call: whichever the pinned service
  version supports as stable.

### App: which file syncs, and when

- PowerSync connects only for **the open file, when it belongs to the signed-in account and `/me` says that account
  has an active subscription.** Anything else (signed out, another account's file open, no subscription, a refused
  pass) disconnects, never `disconnectAndClear`. The account and subscription state already come from the account
  stores; `/me` is refreshed at app start, on return to the foreground, and after the test subscription action.
- A refused pass (`403 subscription_required`) disconnects and refreshes `/me`, so the Account screen shows the
  change.

### App: local-only → synced, once per file

- The schema gains synced versions of the four shared tables, following PowerSync's documented local-only → synced
  switch (two definitions per table, swapped by view name). View names stay `missions`, `map_items`, `overlays`,
  `map_item_overlays`, so every repository and command is unchanged. View-state tables stay local forever
  (`sync-config.ts`).
- The first time a file connects, its rows are copied from the local-only tables into the synced ones, in one write
  transaction per mission (large missions split into chunks under the server's caps), missions → overlays → map
  items → links. A per-file flag (kv store, keyed by file) records that the switch is done; it never goes back
  (expiry just disconnects). An interrupted copy resumes on next connect.
- **The first copy must never lose a row from the phone** (builder check, settled by "never lose data"). Once a row is
  in the synced tables, a server refusal makes PowerSync drop it from the phone, so:
  - **Check before copying.** Every row is checked against the server's upload limits and formats (name lengths,
    geometry/style/notes sizes, valid JSON in geometry and style; the same rules as `missions/upload_serializers.py`
    and `SiteSettings`, read from a small endpoint or the generated schema). If any row fails, nothing is switched:
    the phone stays local-only for that file and tells the user which mission and item to fix. Sync starts once it
    passes.
  - **Keep the originals until confirmed.** The local-only rows are kept (hidden, under their swapped view names) until
    every copied transaction has uploaded with `200` and no `set_aside`; only then are they emptied. If a copied
    transaction is refused or set aside anyway, the affected rows are restored from the originals into the synced
    tables under new ids as the user's own mission data, and the user is told. My call.
- **Every such message says what happened and how to fix it** (the user's request), e.g. "Mission "Alpha": the item
  "North ridge" has a name longer than 256 characters. Shorten it to sync this mission." The same applies to refused
  and set-aside changes after the first copy.
- Once a file is synced, new records are stamped with the account's `public_id` instead of the device id (the server
  overwrites them anyway; this keeps the phone's own copy consistent). My call.

### App: the connector

- `fetchCredentials`: `POST sync/token/` through the existing API client (its token refresh included) → `{endpoint,
  token, expiresAt}`.
- `uploadData`: sends one local transaction at a time to `sync/upload/`, per the missions design:
  - `200`: complete; any `set_aside` entries → an error toast naming what wasn't applied and why.
  - `413 batch_too_large`: split and resend.
  - `422` (refused, stored on the server): complete the transaction (drop it) and tell the user what was refused.
  - `422 mission_departing`: cannot occur before sharing; until then treat as refused-and-kept: leave it queued and log
    (the sharing step implements copy-then-acknowledge).
  - `403 subscription_required`: leave it queued, disconnect, refresh `/me`.
  - Network errors / 5xx: leave it queued; PowerSync retries.

### App: what the user sees

The user's direction: the Account screen shows account and subscription status only; sync state is shown per mission
and per item, plus an activity panel. **The builder designs every piece below in the app's existing patterns; the
user reviews it on the phone and sends designs to tweak what needs it.**

- **Three states:** **synced** (everything on the server), **waiting to upload** (amber: changed on this phone, not on
  the server yet) and **needs fixing** (red: the server refused or set it aside). Mission rows and the item card show
  all three, synced included (the user's call). The map never marks a symbol, in any state, to keep the map
  readable; the Activity button's badge is the map's only sync mark. "Synced" means on the server ("others can get this"), not on a teammate's phone. Files that don't sync (no
  subscription, signed out) show no marks.
- **Where the state comes from:** PowerSync's upload queue (`ps_crud`) names the table and row of every pending change,
  so waiting-to-upload is derived per row and rolled up per mission. Needs-fixing rows are recorded locally (a
  local-only table) from the `422` / `set_aside` responses, with the server's code, the field, and the fix-it message,
  and cleared when a later change to that row uploads cleanly.
- **Account screen:** the subscription line shows "No subscription" or the plan with "Active until <date>". No sync
  line.
- **Missions list:** each mission row shows synced, or an amber or red mark when anything in it is waiting or needs
  fixing (needs fixing wins over waiting).
- **Item card:** a line for the selected item: "Synced", "Waiting to upload", or "Needs fixing: <what>. <how to fix>".
- **Activity button:** a new icon in the map's top bar beside the menu icon (not on the UNIT/POINT/... tools, which
  start placing items). It carries an amber or red badge, following the menu icon's existing dot, while anything in
  the mission is waiting or needs fixing.
- **Activity panel:** a side panel in the style of the existing menus, opened by the Activity button, with two
  sections:
  - "Needs fixing": each refused change with its fix-it message; tapping one selects that item on the map and opens
    its card.
  - "Waiting to upload": counts by kind ("2 units, 1 line") and the items, tappable the same way.
  - An empty state when everything is synced (or that this mission doesn't sync, and why).
  - The mission's change history ("VIPER 1 moved Alpha Platoon, 2 min ago", from the server's events endpoint) is
    **the sharing step**; the panel is laid out so it can be added below these sections.
- **Fix-it messages:** every message names what happened and how to fix it (the user's request), for the first copy
  and for later refusals alike.
- **Dev menu:** "Start test subscription" (calls the test grant, refreshes `/me`, toasts the expiry time).
- Refused and set-aside changes also raise the existing error toast when they happen, with the same fix-it text.

## Testing

- API: pytest for the subscription check (boundaries at `starts_at` / `expires_at`), `/me`, the test grant (on/off),
  the sync pass (refused without subscription, `exp` capped at expiry, audience), the upload gate, the publication
  migration.
- App: jest for the connector's response handling, the connect/disconnect decision, and the local → synced copy
  (chunking, resume, nothing lost) against real SQLite as today; the waiting / needs-fixing state per item and per
  mission, the badge, the panel's sections and tapping through to an item's card.
- End to end, by hand on the developer's phone: subscribe with the dev action, see missions appear in Postgres and on a
  second phone/account sign-in, let the 10 minutes run out and confirm sync stops with everything still on the phone.

## Left to the builder

- PowerSync image version, config layout, bucket storage choice (Postgres preferred), Sync Rules vs Streams.
- Replication role/permissions, and recording what production will need in a note.
- Exact chunk sizes for the first copy, from the server's upload caps in `SiteSettings`.
- Where the sync-pass view lives, and the connector's file layout in `map/src/lib/`.
- Whether PowerSync's client SDK needs more native setup for streaming (it is already installed, local-only).
