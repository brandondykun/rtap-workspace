# Live locations in a mission

Status: design, 2026-11-29. Spans `api/` and `map/`.

## Intent

Members of a shared mission see where their teammates are on that mission's map, updating live, so the team knows
where everyone is without calling it out. This is part of sharing, so it's a subscription feature like the rest of it.

The first version shares only while the app is open on the mission's map (foreground). Sharing while the phone is
locked (background) comes later; this design leaves room for it without building it.

## Goals

- While a member has a shared mission's map open, their position is shared with that mission's other active members,
  by default.
- Each teammate shows on the map with their callsign and, when their phone reports one, an arrow for the way they're
  facing.
- A position that stops updating (app closed or in the background, map closed, connection lost) stays where it was,
  dimmed, with its age; it disappears after a while. While a teammate has the map open it never dims, even standing
  still or without GPS (decided with the user, 2026-11-29): dimmed means "not on the map", not "not moving".
- A **Share my location** switch turns sharing off. Off means you vanish from teammates' maps at once and the server
  forgets your last position.
- The server accepts positions both over a live connection (now) and over a plain HTTPS request (for background, later).

## Non-goals (this version)

- Background sharing, the "Always" permission, a background-sharing switch. (The switch comes with background.)
- Tapping a teammate: no card, distance, bearing or centring on them. A tap on a teammate does nothing.
- Trails, history, or positions in Activity. Positions are never written to Postgres.
- Live positions on any screen but the map (Team, Missions).
- Changing how your own position shows: you stay the blue dot and the ME readout.

## Anti-goals

- A position visible to anyone who isn't an active member of that mission with an active subscription, even briefly.
- A position that lingers after its owner turned sharing off, left, was removed, or the mission was deleted.
- Positions reaching Postgres or PowerSync (database churn, and a record of where people went).
- A noticeable battery cost beyond what the open map already spends (it already watches GPS every second).

## Decisions made with the user

- Foreground first; background later, as a second way of sending positions to the same server.
- Shared by default; a switch turns it off; a separate background switch later.
- Teammates show callsign and facing direction only.
- **Approach A** (below): websockets inside the existing Django app, with Redis.
- A position that stops updating stays on the map, dimmed, for 24 hours after its last update, then disappears.
- The API runs locally in development and will be deployed on DigitalOcean App Platform.

## Approaches considered

- **A. Websockets in the Django app (chosen).** Django Channels; a second App Platform component runs the same code
  under an ASGI server for the live connection only, while the REST API stays on gunicorn. Redis passes positions
  between processes and holds each person's last position with an expiry. Reuses the sign-in tokens, membership and
  subscription checks: one codebase, one place for access rules. Costs a component, Redis, and the ASGI setup.
- **B. A separate realtime service** (hosted, like Ably or Pusher, or our own). Less in Django, but the membership and
  subscription rules would be copied to another system and kept in step; hosted services charge per message.
- **C. A positions table synced by PowerSync.** No new infrastructure, but each update is a Postgres write that
  PowerSync replicates and keeps; sending would have to be rare (10–15 s), which defeats "live".

## How it works

### Server (`api/`)

**Stack.** Django Channels with `channels-redis`. A new ASGI app in `config/asgi.py` routes `/ws/v1/live/` to a
consumer; everything else still goes through `config.wsgi` on gunicorn. The `live` component runs the same image with
an ASGI server (uvicorn or daphne, builder's choice) and only serves `/ws/`. Redis also takes over the cache in
production (settings already accept a `redis://` `CACHE_URL`).

**Connecting.** The app opens `wss://<api>/ws/v1/live/?mission=<mission id>`. Its first message is
`{"type": "auth", "token": "<access token>"}` (not in the URL, which ends up in logs). The server checks it exactly as
`BearerAuthentication` does (access token, live session, user allowed to use sessions), then that the user is an
active member of the mission (`active_membership`) and has an active subscription (`active_subscription`). Any failure
closes the connection with a reason code the app can act on: `token_invalid`, `session_revoked`, `not_a_member`,
`subscription_required`. No auth message within 10 s closes it too.

Access tokens last 15 minutes. A connection opened with a valid token stays open past the token's expiry, but the
server re-checks the session, membership and subscription at least every 60 s and on each position it receives, and
closes with the matching reason when one fails.

**Messages from the app.**

- `{"type": "position", "lat", "lon", "heading" (true degrees or null), "accuracy" (m), "at" (ms since epoch, the fix
  time)}`
- `{"type": "stop"}`: sharing turned off. The server deletes this member's position and tells the others they're gone.
  The connection stays open, so they still see their teammates.

The server ignores positions faster than one a second per member, and positions with an `at` in the future (beyond a
little clock skew) or older than the stored one.

**Messages to the app.**

- On joining: `{"type": "snapshot", "members": [...]}`, every other member's stored position.
- `{"type": "position", "publicId", "lat", "lon", "heading", "accuracy", "at"}` for each update from someone else.
- `{"type": "gone", "publicId"}`: they turned sharing off, left, were removed, or their position expired.

Positions carry the member's `public_id` only. The app already has every member's callsign (the mission callsign when
set) from the synced `mission_members` rows, so no names travel on this connection, and a callsign change shows
without anything new here.

**Storage.** Redis only: one key per mission and **session** (one phone) holding that phone's last position, with a
24-hour expiry from its last update (raised from 15 minutes with the user, 2026-11-29, so a teammate who
went quiet stays on the map, dimmed with its age, for a day). No Postgres table, no PowerSync change. When a key expires, the members still connected get `gone`.
(Builder's choice how: keyspace notifications, or a periodic sweep in the consumer.)

**One account on two phones** (decided with the user). Only one phone's position is shown for a person, so the marker
never jumps between devices:

- Each phone has its own key, its own switch and its own `stop` (which deletes only that phone's position).
- The first phone to share **holds** the marker. While it holds it, the account's other phones' positions are stored
  but not sent to teammates.
- The holder hands over when it stops sharing: its switch goes off, its map closes, it signs out, or it sends nothing
  for **60 s** (the same point a teammate's marker dims). Then the most recently updated other phone, if it has a fresh
  position, becomes the holder, and teammates get its position: the marker moves once.
- A phone that comes back doesn't take the marker back. The holder keeps it until it stops.
- `gone` goes out only when none of the person's phones has a position left. The snapshot shows the holder's position.
- The phone that isn't shown sees no difference on screen in this version. Its own phone never shows the account as a
  teammate (it's you).
- Builder's choice how the holder is tracked (for example a per-mission, per-person holder key in Redis with the
  holder's session and last update), as long as two phones connecting at the same moment can't both become holder.

**Ending access.** When a member leaves, is removed or force removed, the mission is deleted, or the account's
deletion is requested (not 30 days later, when it's purged), the server deletes their stored positions, sends `gone` to the others, and closes that member's connection
(`not_a_member`). This hooks into the existing membership and mission lifecycle code, not only the 60 s re-check.

**Turning off without a live connection** (my call, so "off" always means gone). `DELETE /api/v1/live/position/`
deletes every position the calling phone (its session) has in any mission, and sends `gone` where that leaves the
person with none. Signing out, a revoked session (password change, deleted account, admin) and a removed session do
the same on the server. So turning sharing off off the map, or signing out, takes effect at once.

**HTTPS for later.** `POST /api/v1/missions/<id>/position/` takes the same position body with the normal bearer
token, applies the same checks and rate limit, stores it, and sends it to connected members. It's built and tested now
so background sharing only needs the phone side. The app doesn't call it in this version.

**Local development.** `docker-compose.yml` gains a `redis` service and a `live` service (same image, the ASGI server
on its own port). Tests use the in-memory channel layer.

**Deployment (App Platform).** A `live` component from the same image with the ASGI command, routed at `/ws`; a
managed Redis/Valkey database for the channel layer and the cache. The builder writes the `.do/app.yaml` changes and a
short deploy note like the PowerSync one.

### App (`map/`)

**When it connects.** On a shared mission's map (role owner or member, the file syncing, the subscription active, not
locked), the app opens one connection for that mission and closes it when the map closes or the app goes to the
background. It reconnects with backoff while the map is open, and when the app comes back to the front. Offline, it
simply waits. A close for `subscription_required` or `not_a_member` doesn't retry; the existing lapsed and departure
flows take over. `token_invalid` refreshes the token once and retries.

**Sending.** With **Share my location** on and a GPS position (not a manual one, not an OP), the app sends its position
from the existing location watch: at most every 2 s, when it has moved 5 m or more or turned 10° or more, and at least
every 15 s while still, resending the last GPS fix however old it is (a still phone's GPS reports nothing new), so
the server sees the map is open. Heading comes from the existing compass heading (true degrees), or null. Turning the switch off
sends `stop` when connected, and also calls `DELETE /api/v1/live/position/`. Offline, the phone remembers it still has
to, and calls it once back online (before sending anything else). Turning it on sends the current position at once. A manual position is never shared (it isn't where the
person is). Builder's call whether GPS averaging changes anything (it shouldn't).

**Showing teammates.** A new map layer draws each teammate in the connection's snapshot and updates:

- your own position icon at 80% size without the arrow in the disc: the blue disc with its white ring, and your
  translucent blue view cone behind it, turned the way they face when there is a heading (chosen by the user,
  2026-11-29, after trying a fuchsia dot and then the dismounted infantry symbol); and their callsign as a label in the readout outline style (1 px outline, no dark backing);
- older than 60 s: dimmed, with its age under the callsign ("4 min ago"), and no cone (their heading is old news, and
  it would show through the dimmed disc);
- removed on `gone`, or when the connection closes for good.

Teammates follow the map's symbol and label size settings. They're drawn above map items but below the crosshair and
your own position. The symbol must read in every basemap and in both themes.

**The switch.** Settings → Location: **Share my location**, on by default, kept on the phone with the other settings
(one switch for every mission). Under it: "Your team sees where you are while you have a shared mission open." Shown
only when signed in. The future background switch goes under it.

### Copy (proposed, for sign-off)

- Setting: `Share my location` / `Your team sees where you are while you have a shared mission open.`
- Age under a stale teammate: `<N> s ago`, `<N> min ago`, `<N> h ago`.
- The privacy policy must say positions are shared with mission members while a mission is open and aren't stored
  beyond 24 hours. That's part of the already-pending Privacy update.

## Constraints

- **Branch** (my call): built on new `feat/live-locations` branches stacked on `feat/mission-identity` in both repos,
  since teammate labels use mission callsigns, which only exist there. It merges after mission identity.
- **Privacy and release** (my call): the feature ships behind a server setting, `LIVE_LOCATIONS_ENABLED` (off by
  default; on in development). Off, the live connection refuses with `live_unavailable`, the HTTPS endpoints answer 503
  `live_unavailable`, and the app shows no switch and connects to nothing. It's turned on in production only after the
  Privacy update that covers accounts, sync and live locations is published.

- Server rules from `api/AGENTS.md` (additive migrations, generated API types: run `npm run gen:api` for the HTTPS
  endpoint). App rules from `map/AGENTS.md`.
- The app never shows a teammate from a mission other than the one whose map is open.
- One live connection per phone at most (one open map).
- Foreground only: no new permission, no native build beyond what adding packages needs.

## Testing

- Server: two phones on one account (only the holder's positions reach teammates; handover on stop, map closed, sign
  out and 60 s silence; no taking back; `gone` only when both are off; two phones connecting at once); DELETE and sign out
  or session revoke clearing positions; deletion requested; the setting off. Consumer tests with the in-memory channel layer for auth failures and each close reason; snapshot on join;
  updates reaching only the same mission's members; `stop`; rate limit and stale or future `at`; expiry sending
  `gone`; leave, remove, force remove, mission deleted and subscription ended each closing and sending `gone`; the
  HTTPS endpoint's checks.
- App: connection state (when it connects, reconnects, gives up), send throttling, the switch, and the layer's
  rendering of fresh, stale and gone teammates, with a mocked socket.
- Release checks: add a Live locations section to `docs/release-checks.md` (two phones: positions appear and move,
  heading arrow, stale dimming and age, switch off and on, removal and lapsed subscription make positions vanish).

## Left to the builder

- uvicorn or daphne; how expiry turns into `gone`; marker art and colour; the reconnect backoff; module layout.
