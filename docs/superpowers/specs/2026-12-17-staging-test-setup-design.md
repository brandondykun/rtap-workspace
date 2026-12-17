# Staging test setup: a second person for the Maestro tests

Status: draft for review, 2026-12-17. Spans `api/` (new staging-only endpoints) and `map/` (Maestro helpers and the
first flows that use them).

## Why

`docs/release-checks.md` has about 75 checks tagged **E2E + API**: one device, with a second account acting through
the server (inviting, asking to join, approving, removing, ending a plan, a new Terms version). Today they're done by
hand with two devices. The Maestro tests run on one Android device (a Pixel 7a, plugged into the Mac) against the
**staging** API, signed in as test user 1. This work lets a test make **test user 2** act through the server mid-test,
so those checks can run on that one device.

Staging is used only by the owner and the test accounts (no beta testers before launch), so test data and new
Terms versions there affect no one else.

## Goals

- A Maestro test can, mid-flow, make user 2 do anything the app's users do through the API: invite user 1, accept or
  decline, ask to join with a mission code, approve or decline a request, remove a member, leave, start and end a
  mission, get or end a test plan or Op Pass.
- A test can make user 2 **host** a mission (owned by user 2, optionally running and shareable) without a device.
- A test can **publish a new Terms or Privacy version** on staging.
- Each two-person test starts from a **clean, known state** for both users, whatever the previous run left behind.
- The first two-person flows prove it end to end (see "First flows").

## Non-goals

- Production. The new endpoints must not exist there (see "Safety").
- A general admin API, a UI, or use by the app itself.
- iOS automation, and running two devices at once.
- Faking what the server does: everything except the three gaps below goes through the real endpoints.

## Anti-goals (a failure even if it works)

- Any path by which the setup endpoints answer in production, or answer for a real (non-test) account.
- The endpoints showing up in the OpenAPI schema, and so in `map/`'s generated types.
- Tests that pass because the setup did the work the app should do (e.g. adding user 1 to a mission directly
  instead of user 1 accepting the invite on the device).

## Approaches considered

- **A. Normal API only**, called from Maestro scripts as user 2, plus the existing dev endpoints. No server work,
  but user 2 can't host a mission (missions are created through sync uploads), Terms can only be published in the
  admin, and nothing cleans up between runs. Covers about half the checks.
- **B. A plus three staging-only setup endpoints** for exactly those gaps. **Chosen** by the owner: smallest addition
  that covers nearly every check, and everything else still runs through the real endpoints.
- **C. A Django command run before each test** (through DigitalOcean's console). Can't act mid-test (Maestro can't
  run shell commands mid-flow) and remote console calls are slow. Rejected.

## How it works today (what this builds on)

- Normal actions are plain endpoints under `/api/v1/`: `auth/login/` (body `{email, password, device_label?}`,
  response `tokens.access`), then `Authorization: Bearer <access>`. Invites: `missions/<id>/invites/`,
  `invites/<id>/accept/` / `decline/`. Join requests: `join-requests/` (by code), `missions/<id>/join-requests/<id>/
  approve/` / `decline/`. Members: `missions/<id>/members/<public_id>/remove/`, `missions/<id>/leave/`. Running:
  `missions/<id>/start/`, `end/`, `op-pass/`. Mission code: `missions/<id>/join-code/`. Terms:
  `me/agree-terms/`.
- Existing staging test endpoints sit behind `SUBSCRIPTION_TEST_GRANTS` (true on staging, false in production;
  `DevOnlyView` in `subscriptions/views.py` answers 404 when off): test plans and Op Passes for the caller
  (`subscriptions/test/`, `subscriptions/test/pass/`), and per-mission idle / seats / sweep (`missions/views/dev.py`).
- A mission is created by a sync upload (`missions/upload.py` `MissionHandler._put`): a `Mission` row owned by the
  user plus the owner's `MissionMember`, and a `CREATED` event. `missions/tests/conftest.py` `make_mission` does the
  same for tests. Starting goes through `missions/sharing.py` `start_mission` (entitlement, seats, one running
  mission per host).
- Deleting: `missions/lifecycle.py` `delete_mission` (hard delete when only the owner is a member; otherwise a soft
  delete that turns members into departing). Invites, join requests, members, departures and events cascade from
  `Mission`.
- Terms: `LegalDocument` (`core/models.py`): unique per (kind, version date); a published version is frozen and
  can't be deleted; `publish()` refuses a version not later than the current one. Publishing today is only the
  admin's Publish action. Once a newer version is current, signed-in requests answer 403 `terms_needed` until the
  account agrees (`accounts/authentication.py`), except the `ALLOWED_WHILE_BEHIND` routes (`accounts/terms.py`).
- Sign-in is throttled (`rate_auth_login`, 10/min by default, editable in the admin's site settings).

## The design

### 1. Staging-only setup endpoints (`api/`)

Three endpoints under `/api/v1/test-setup/`, for the signed-in caller only. Owner's decisions in **bold**; the rest are
proposals the builder may refine.

| Endpoint | Does |
|---|---|
| `POST test-setup/missions/` | Create a mission **owned by the caller**, the same rows a sync upload makes. Body: `name`, `start` (bool, default false). With `start`, give the caller a test plan if they have none and start it through `start_mission` (so all the normal rules apply). Answers the mission's id, join code and sharing status. |
| `POST test-setup/reset/` | Put the caller back to a clean state: delete missions they own, leave missions they're in, remove invites and join requests they sent or received, clear their departures and live position, end their test plans and Op Passes, and **agree to the current Terms and Privacy** (so a failed Terms test can't leave later tests stuck on the gate). Idempotent. |
| `POST test-setup/legal/` | **Publish a new version** of `terms`, `privacy` or both: a copy of the current text with a version date later than the current one (today, or the day after the current version if that's today or later). Answers the new versions. |

- **Reset removes missions completely** (no 30-day departing rows), so the next run sees nothing, and devices drop
  them through sync as for any deleted mission. This is safe because **every two-person flow starts from a fresh
  install** (`subflows/fresh-signed-out.yaml` clears the app's data), so no device holds last run's copies or
  departure notices. (My call, 2026-12-17.) The builder picks how (e.g. `delete_mission` then removing any
  soft-deleted remains), reusing the existing lifecycle code where it fits.
- `test-setup/reset/` and `test-setup/legal/` must work while the caller is behind on Terms (add them to
  `ALLOWED_WHILE_BEHIND`), since a test may publish a version and then reset.
- New Terms versions accumulate on staging (published versions can't be deleted). That's accepted: staging is the
  owner's alone. The version date may run into the future after several runs in one day; that's fine on staging.

### 2. Safety: never in production

All of these, so no single mistake opens it:

- **Its own switch,** `TEST_SETUP_ENABLED` (default false), separate from `SUBSCRIPTION_TEST_GRANTS`. Off: every
  `test-setup/` endpoint answers 404 to everyone, before authentication (like `DevOnlyView`).
- **Only the test accounts:** `TEST_SETUP_ACCOUNTS`, a comma-separated list of emails (staging secret). A caller not
  on it gets 404. On with an empty list is a startup error.
- **Only on staging:** the server refuses to start with `TEST_SETUP_ENABLED` on unless `SENTRY_ENVIRONMENT` is
  `staging` (hardened 2026-12-17 from "refused in production", so production losing that name can't let it on).
- **No routes when off:** the `test-setup/` URLs are only registered when the switch is on at startup, so a server
  with it off answers exactly as for a path that never existed (added 2026-12-17 after the final review).
- **Deploy specs:** `api/.do/staging.yaml` turns it on and sets the account list; `api/.do/app.yaml` sets it to
  `"false"` explicitly. `.env.example` and `docker-compose.yml` get the new variables (repo rule).
- **Hidden from the schema** (`extend_schema(exclude=True)`), so `map/`'s generated types never see them.
- **Tests** for each guard: 404 when off, 404 for an account not on the list, startup refusal in production.

### 3. Maestro helpers (`map/.maestro/`)

- **`scripts/`**: small JavaScript files run with Maestro's `runScript`, using its built-in `http` to call the API.
  One script per action (`user2-invite.js`, `user2-approve.js`, …) or one script with an `ACTION` variable; the
  builder picks. Each signs in once per flow and passes the token on through Maestro's `output`, to stay under the
  sign-in limit.
- **API address:** `API_URL` in `.maestro/.env.local`, defaulting to staging's address in `scripts/e2e.sh`. Never
  production.
- **Values a test needs from the device**, like user 1's mission code, are read off the screen (Maestro's
  `copyTextFrom`) and handed to the script.
- **`subflows/reset-both.yaml`**: resets user 1 and user 2 on the server at the start of every two-person flow.
- **`subflows/sign-in-user1.yaml`** (used by the existing single-device flows too) resets user 1 first, which also
  agrees to the current Terms. So a new Terms version left behind by a failed run never blocks flows 01–14. The
  Terms flow publishes its version *after* its reset. (My call, 2026-12-17.)
- If sign-in limits still get in the way, raise `rate_auth_login` on staging in the admin's site settings (not in
  code).

### 4. First flows (to prove it)

1. **Invite:** user 2 hosts a running mission and invites user 1 (by public ID); on the device user 1 sees the
   invite, accepts it, and the mission opens with user 2 on its Team screen.
2. **Ask to join:** user 1 hosts and starts a mission (user 1 gets a test plan first); the test reads its mission
   code; user 2 asks to join with it; user 1 approves on the device and sees user 2 on Team.
3. **New Terms version:** publish one; the signed-in device shows the "Terms and Privacy" gate; Agree opens the app.

The rest of the **E2E + API** checks follow in later work, a section at a time, marked **Automated** in
`release-checks.md` as they land.

### 5. Planned next additions (not in this build)

**Owner's decision (2026-12-17): leave room for these now, build them later.** Several E2E + API checks need user 2
to do things the three endpoints and the normal API can't do from a Maestro script:

- **Change a mission's contents** (add, move or delete items; set a mission callsign and rank), which reaches the
  server through sync uploads. Needed by Activity, "callsign at the time", and mission identity checks.
- **Share a live position**, which goes over the live connection a script can't open. Needed by Live locations.

Each would be one more `test-setup/` endpoint under the same switch and safety rules (e.g. "user 2 adds this item",
"user 2 is at this position"). This build should lay out the endpoints and the scripts so adding them is a small
change. Until then those checks stay manual.

## Left to the builder

- Module layout in `api/` (e.g. a small `testsetup` app vs. views in `core/`), serializer shapes, and exact response
  fields beyond those named.
- How reset removes soft-deleted remains, as long as nothing is left for the next run.
- Script layout in `.maestro/scripts/` and how tokens are passed between steps.
- Whether the first flows need small app changes (e.g. `testID`s); if so, JS-only changes reach the preview build by
  OTA update, native ones need a new build.
