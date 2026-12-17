# Staging Test Setup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Staging-only API endpoints plus Maestro helpers, so a test on one Android device (test user 1) can have test user 2 act through the server, proven by three two-person flows.

**Architecture:** A new Django app `testsetup` in `api/` with three endpoints under `/api/v1/test-setup/` (create a mission, reset, publish a legal version). They're behind their own switch and an account list, refused in production, and hidden from the schema. In `map/.maestro/`, one JavaScript helper run with `runScript` calls the API (setup endpoints and normal ones) as user 1 or user 2, and new flows use it.

**Tech Stack:** Django 5 + DRF + drf-spectacular, pytest (`uv run pytest`); Maestro 2.14 (`runScript`, built-in `http`, `output`), run by `map/scripts/e2e.sh` on a USB-connected Pixel 7a against staging.

**Spec:** `docs/superpowers/specs/2026-12-17-staging-test-setup-design.md`

## Global Constraints

- Switch `TEST_SETUP_ENABLED` (default false), separate from `SUBSCRIPTION_TEST_GRANTS`. Off: every `test-setup/` endpoint answers 404 to everyone, before authentication.
- `TEST_SETUP_ACCOUNTS`: comma-separated emails. A caller not on it gets 404. On with an empty list is a startup error.
- The server refuses to start when `TEST_SETUP_ENABLED` is on and `SENTRY_ENVIRONMENT` is `production`.
- `api/.do/staging.yaml` turns it on and sets the account list (secret); `api/.do/app.yaml` sets it to `"false"` explicitly. `.env.example` and `docker-compose.yml` get the new variables.
- Endpoints hidden from the schema (`extend_schema(exclude=True)`); `map/` types are never regenerated for them.
- Everything except the three gaps (host a mission, reset, publish legal) goes through the real endpoints. Setup never does what the app should do in a flow (e.g. never adds user 1 to a mission directly).
- Every two-person flow starts from a fresh install (`subflows/fresh-signed-out.yaml`).
- Commits: one per repo per change, backend first; **no `Co-Authored-By` or any trailer**. Pushes and deploys only with the owner's OK.
- `map/.maestro/.env.local` holds passwords: never print its values. API address never production (`api.rtap.app`).
- api checks: `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest` (full suite ~6 min: run it in the background); `DJANGO_DEBUG=1 uv run python manage.py makemigrations --check`.
- User-facing words say "device", never "phone".

## Review Focus

1. Reset must never touch store purchases (RevenueCat subscriptions) or accounts outside the list: only `source=DEV` subscriptions go. Test in Task 3.
2. Resetting user 1 and user 2 in either order, when each is in the other's mission, must not error. Test in Task 3.
3. Email matching ignores case and spaces in `TEST_SETUP_ACCOUNTS` (" Support+Test@X.dev "). Test in Task 1.
4. Publishing twice on one day gives two increasing versions, the second dated after the first (future dates are fine). Test in Task 4.
5. Creating with `start` while the caller already runs a mission answers the normal 409 `other_mission_running`, not a 500. Test in Task 2.

---

### Task 1: Settings, guard and the `testsetup` app

**Files:**
- Create: `api/config/test_setup.py`, `api/testsetup/__init__.py`, `api/testsetup/apps.py`, `api/testsetup/views.py`, `api/testsetup/urls.py`, `api/testsetup/tests/__init__.py`, `api/testsetup/tests/test_guard.py`
- Modify: `api/config/settings.py` (after `SENTRY_ENVIRONMENT`, ~line 466; `INSTALLED_APPS`), `api/config/urls.py`

**Interfaces:**
- Produces: `config.test_setup.parse_accounts(raw: str) -> frozenset[str]` (strip, lowercase, drop empties); `config.test_setup.validate(enabled: bool, accounts: frozenset[str], environment: str) -> None` (raises `RuntimeError`); settings `TEST_SETUP_ENABLED: bool`, `TEST_SETUP_ACCOUNTS: frozenset[str]`; `testsetup.views.TestSetupView(APIView)`, the base every endpoint subclasses (`permission_classes = [IsAuthenticated]`, `@extend_schema(exclude=True)` on subclasses); URL names `test-setup-missions`, `test-setup-reset`, `test-setup-legal` under `api/v1/test-setup/` (`missions/`, `reset/`, `legal/`).

- [ ] **Step 1: Write failing tests** in `testsetup/tests/test_guard.py`:

```python
def test_parse_accounts_ignores_case_and_spaces():
    assert parse_accounts(" Support+Test@X.dev , ,b@y.dev") == frozenset({"support+test@x.dev", "b@y.dev"})

def test_validate_refuses_empty_list_when_on():
    with pytest.raises(RuntimeError): validate(True, frozenset(), "staging")

def test_validate_refuses_production():
    with pytest.raises(RuntimeError): validate(True, frozenset({"a@b.dev"}), "production")

def test_validate_allows_off_anywhere():
    validate(False, frozenset(), "production")  # no error

@override_settings(TEST_SETUP_ENABLED=False, TEST_SETUP_ACCOUNTS=frozenset({"t@x.dev"}))
@pytest.mark.parametrize("name", ["test-setup-missions", "test-setup-reset", "test-setup-legal"])
def test_off_is_404_even_unauthenticated(name):
    assert APIClient().post(reverse(name), {}, format="json").status_code == 404

@override_settings(TEST_SETUP_ENABLED=True, TEST_SETUP_ACCOUNTS=frozenset({"t@x.dev"}))
@pytest.mark.parametrize("name", [...same three...])
def test_account_not_listed_is_404(name):
    other = make_user("other@x.dev")
    assert client_for(other).post(reverse(name), {}, format="json").status_code == 404

def test_listed_account_matches_case_insensitively():  # user "T@X.dev" stored lowercase; list {"t@x.dev"} → not 404 on test-setup-reset

def test_endpoints_hidden_from_schema():
    body = APIClient().get(reverse("schema")).content.decode()
    assert "test-setup" not in body
```

(Use `make_user` / `client_for` from `missions/tests/conftest.py` as other apps' tests do.)

- [ ] **Step 2: Run, expect failures** — `uv run pytest testsetup -q` → import/URL errors.
- [ ] **Step 3: Implement.** `config/test_setup.py` has no Django imports. In `settings.py`: `TEST_SETUP_ENABLED = env_bool("TEST_SETUP_ENABLED", False)`, `TEST_SETUP_ACCOUNTS = parse_accounts(os.environ.get("TEST_SETUP_ACCOUNTS", ""))`, then `validate(TEST_SETUP_ENABLED, TEST_SETUP_ACCOUNTS, SENTRY_ENVIRONMENT)`, placed after `SENTRY_ENVIRONMENT`, with a comment "Staging only: see docs/superpowers/specs/2026-12-17-staging-test-setup-design.md". `TestSetupView.check_permissions`: raise `Http404` if off (before `super()`), then `super()`, then `Http404` if `request.user.email.lower()` isn't listed (pattern: `subscriptions/views.py` `DevOnlyView`). Add `"testsetup"` to `INSTALLED_APPS`, include `testsetup.urls` under `api/v1/`. The three views can be stubs answering 501 until Tasks 2–4.
- [ ] **Step 4: Pass** — `uv run pytest testsetup -q`; `uv run ruff check . && uv run ruff format --check .`.
- [ ] **Step 5: Commit** (api): `test setup: staging-only switch, account list and production refusal`.

### Task 2: `POST test-setup/missions/`

**Files:** Create `api/testsetup/services.py`, `api/testsetup/serializers.py`, `api/testsetup/tests/test_missions.py`; modify `api/testsetup/views.py`.

**Interfaces:**
- Consumes: `TestSetupView` (Task 1); `missions.sharing.start_mission(host, mission_id)`; the `CREATED` event logging used by `missions/upload.py` `MissionHandler._put` (~line 344); `missions.sharing.sharing_status` + `MissionSharingSerializer`.
- Produces: `testsetup.services.create_mission(owner: User, name: str, *, start: bool) -> Mission`; `testsetup.services.ensure_test_plan(user: User) -> None` (a `Subscription(source=DEV, plan="battalion", kind=SUBSCRIPTION)` running 10 years, unless one is already running, as `TestSubscriptionView` does). Response `201 {"id": str, "join_code": str, "sharing": <MissionSharingSerializer>}`. Body `{"name": str (1–100), "start": bool = false}`.

- [ ] **Step 1: Failing tests** (`override_settings(TEST_SETUP_ENABLED=True, TEST_SETUP_ACCOUNTS=frozenset({"t2@x.dev"}))`, user made with `subscribed=False`):
  - `test_creates_mission_owned_by_caller`: 201; `Mission` with that id has `owner == user`, `name == "Op Two"`; one `MissionMember` (`is_owner`); `body["join_code"] == mission.join_code`; not running (`entitlements.is_running` false).
  - `test_start_gives_test_plan_and_runs`: `start: true` → running; user has an active `source=DEV` subscription; `sync_only` is False.
  - `test_start_while_another_runs_is_409` (Review Focus 5): second create with `start: true` → 409, error code `other_mission_running`.
  - `test_name_required`: empty name → 400.
- [ ] **Step 2: Run, expect failures.**
- [ ] **Step 3: Implement** `create_mission` in a transaction: `Mission(id=uuid4(), owner, created_by=owner.public_id, created_at/updated_at=now ms, name)`, the owner's `MissionMember`, the `CREATED` event as the upload logs it; when `start`, `ensure_test_plan` then `start_mission` (let its `ApiError`s propagate as normal API errors).
- [ ] **Step 4: Pass** — `uv run pytest testsetup -q`.
- [ ] **Step 5: Commit** (api): `test setup: create a mission for the caller, optionally started`.

### Task 3: `POST test-setup/reset/`

**Files:** Modify `api/testsetup/services.py`, `api/testsetup/views.py`, `api/accounts/terms.py` (`ALLOWED_WHILE_BEHIND`); create `api/testsetup/tests/test_reset.py`.

**Interfaces:**
- Consumes: `missions.lifecycle.delete_mission`; `live` store `clear_member(mission_id, public_id)`; `missions.sharing.players_changed(mission_id)`; `accounts.terms.current_versions` / `record_agreement` (or `needs_terms`).
- Produces: `testsetup.services.reset_user(user: User) -> None`, idempotent. Response `204`. `ALLOWED_WHILE_BEHIND` gains `("test-setup-reset", None)` and `("test-setup-legal", None)`.

- [ ] **Step 1: Failing tests** (two listed users `u1`, `u2`; helpers from `missions/tests/conftest.py`, `accounts/tests/helpers.py`):
  - `test_removes_owned_missions_completely`: `u1` owns two missions (one with `u2` as member, one soft-deleted via `delete_mission`) → after reset no `Mission` rows with those ids (`Mission.objects` including soft-deleted), and a `DeletedRow` exists for each id (devices drop them).
  - `test_leaves_others_missions`: `u1` member of `u2`'s mission → after resetting `u1`, no `MissionMember` for `u1` there (any state), no `MissionDeparture` for `u1`; the mission itself remains for `u2`.
  - `test_clears_invites_and_requests`: invites `u1` sent and received, and join requests `u1` made, are gone.
  - `test_keeps_store_purchases` (Review Focus 1): a `Subscription` with a non-DEV source survives; DEV subscriptions and Op Passes are gone.
  - `test_either_order_no_error` (Review Focus 2): `u1` in `u2`'s mission and `u2` in `u1`'s; reset `u1` then `u2` → both 204; then reverse on a fresh setup → both 204.
  - `test_agrees_to_current_terms_even_when_behind`: publish a newer Terms (`accounts.tests.helpers.publish`) so `u1` needs terms → reset answers 204 (not 403) and `needs_terms(u1)` is False.
  - `test_idempotent`: reset twice → 204 both.
- [ ] **Step 2: Run, expect failures.**
- [ ] **Step 3: Implement** `reset_user`: for each owned mission, `delete_mission(mission, actor=user)` then delete any remains of that id so nothing is left; for each other membership, clear the live position, delete the member row, call `players_changed`; delete the user's departures, invites sent/received, join requests; delete the user's `source=DEV` subscriptions (signals recompute cover); record agreement to the current pair if `needs_terms`. Add the two `ALLOWED_WHILE_BEHIND` entries with a comment.
- [ ] **Step 4: Pass** — `uv run pytest testsetup accounts -q`.
- [ ] **Step 5: Commit** (api): `test setup: reset the caller to a clean state`.

### Task 4: `POST test-setup/legal/`

**Files:** Modify `api/testsetup/services.py`, `api/testsetup/serializers.py`, `api/testsetup/views.py`; create `api/testsetup/tests/test_legal.py`.

**Interfaces:**
- Consumes: `LegalDocument.objects.current(kind)`, `LegalDocument.publish()` (`core/models.py`).
- Produces: `testsetup.services.publish_next(kinds: list[str]) -> dict[str, date]`. Body `{"kinds": ["terms"|"privacy", ...]}` (non-empty, no duplicates). Response `201 {"terms": "YYYY-MM-DD", "privacy": "..."}` (only the kinds asked).

- [ ] **Step 1: Failing tests** (use `captureOnCommitCallbacks(execute=True)` so the cache clears):
  - `test_publishes_copy_with_later_version`: new current Terms has the old title and body and `version == max(today, old + 1 day)`; Privacy untouched.
  - `test_twice_same_day_increases` (Review Focus 4): two calls → second version is the first + 1 day.
  - `test_other_users_now_behind`: an agreed user has `needs_terms` True afterwards.
  - `test_works_while_behind`: caller behind on Terms → 201, not 403.
  - `test_bad_kind_is_400`: `{"kinds": ["eula"]}` → 400; `{"kinds": []}` → 400.
- [ ] **Step 2: Run, expect failures.**
- [ ] **Step 3: Implement** `publish_next` per kind in a transaction: create the draft copy, `publish()`.
- [ ] **Step 4: Pass** — `uv run pytest testsetup -q`, then the full suite in the background (`uv run pytest`), ruff, `makemigrations --check` (no migrations expected).
- [ ] **Step 5: Commit** (api): `test setup: publish a new legal version`.

### Task 5: Configuration and docs

**Files:** Modify `api/.env.example`, `api/docker-compose.yml`, `api/.do/staging.yaml` (web service envs, next to `SUBSCRIPTION_TEST_GRANTS`), `api/.do/app.yaml` (same place), `api/AGENTS.md` (a line under the dev/test endpoints rule), `docs/deploy.md` (staging: set the `TEST_SETUP_ACCOUNTS` secret).

- [ ] **Step 1:** `.env.example` and `docker-compose.yml`: `TEST_SETUP_ENABLED=false`, `TEST_SETUP_ACCOUNTS=` with a one-line comment each. `staging.yaml`: `TEST_SETUP_ENABLED: "true"` and `TEST_SETUP_ACCOUNTS` as `type: SECRET` (no value in the repo). `app.yaml`: `TEST_SETUP_ENABLED: "false"` with comment "never on in production (the server refuses to start)".
- [ ] **Step 2: Verify** — `doctl apps spec validate api/.do/staging.yaml` and `api/.do/app.yaml` both valid; `uv run pytest testsetup -q` still passes.
- [ ] **Step 3: Commit** (api, then root for `docs/deploy.md`): `test setup: config for staging (on) and production (off)`.
- [ ] **Step 4: STOP — owner checkpoint.** Ask the owner to OK pushing `api` and updating staging's live spec (also carrying the pending `prune_records` job change). The owner sets `TEST_SETUP_ACCOUNTS` on staging to the four test emails (from `map/.maestro/.env.local`; don't print them). After deploy, verify: `curl -s -o /dev/null -w "%{http_code}" -X POST https://staging-api.rtap.app/api/v1/test-setup/reset/` → `401` (on, unauthenticated) and the same against production's address, once it exists, → `404`.

### Task 6: Maestro API helper and reset subflows

**Files:** Create `map/.maestro/scripts/api.js`, `map/.maestro/subflows/reset-both.yaml`, `map/.maestro/subflows/reset-user1.yaml`; modify `map/.maestro/subflows/sign-in-user1.yaml`, `map/scripts/e2e.sh`.

**Interfaces:**
- Produces: `scripts/api.js`, run as `runScript: {file: ../scripts/api.js, env: {ACTION, AS, ...}}`. `AS` is `1` or `2` (picks `USER1_*` / `USER2_*`). It signs in once per user per flow (token kept in `output.token1` / `output.token2`). Actions and their env: `reset`; `createMission` (`NAME`, `START`) → `output.missionId`, `output.joinCode`; `invite` (`MISSION_ID`, `PUBLIC_ID`); `myPublicId` → `output.publicId1|2`; `requestJoin` (`CODE`) → `output.requestId`; `approve` (`MISSION_ID`, `REQUEST_ID`); `missionIdByName` (`NAME`, for missions user 1 made on the device) → `output.missionId`; `publishLegal` (`KINDS`, comma list); `agreeTerms`; `testPlan` (POST `subscriptions/test/` `{plan: "battalion"}`, the existing staging endpoint). On any non-2xx: throw with the status and body (Maestro fails the step).
- `e2e.sh` passes `-e API_URL=...` from `.env.local` `API_URL`, default `https://staging-api.rtap.app`, and exits with a message if the host is `api.rtap.app`.

- [ ] **Step 1:** Write `api.js` (Maestro `http.post/get` with `Authorization: Bearer`, JSON bodies; look up the normal endpoints' exact bodies in `api/missions/serializers.py` and the schema at `/api/docs/`). `reset-both.yaml` runs `reset` as 1 then 2. `reset-user1.yaml` runs `reset` as 1. `sign-in-user1.yaml` starts with `runFlow: reset-user1.yaml`.
- [ ] **Step 2: Verify on the Pixel** (ask the owner to plug it in): `scripts/e2e.sh .maestro/flows/05-signed-in-account.yaml` passes, and a scratch flow that runs `reset-both.yaml` then `createMission` as 2 passes and prints a join code (`runScript` + `evalScript` with `console.log`).
- If sign-ins start answering 429, raise `rate_auth_login` on staging in the admin's site settings (not in code) and note it in `docs/deploy.md`.
- [ ] **Step 3: Commit** (map): `test: Maestro API helper for test users; reset before signing in`.

### Task 7: Flow 15, invite

**Files:** Create `map/.maestro/flows/15-invite.yaml`; modify `docs/release-checks.md` (root).

- [ ] **Step 1:** Flow: `fresh-signed-out` → `reset-both` → `sign-in-user1` → `myPublicId` as 1 → `createMission` as 2 (`NAME: "Maestro Host"`, `START: "true"`) → `invite` as 2 → on the device, user 1 sees the invite (the inbox stamp syncs; allow up to 30 s), accepts it in the app, the mission opens, and Team shows user 2's callsign (`USER2_CALLSIGN`). Find the selectors on the device (screenshots), as the earlier flows did; add `testID`s only if needed (a JS-only change: ship to preview by OTA).
- [ ] **Step 2: Verify** — `scripts/e2e.sh .maestro/flows/15-invite.yaml` passes twice in a row.
- [ ] **Step 3:** Mark the checks it fully covers in `release-checks.md` as `**Automated** (15)` (Android only); fix any wording the run shows is out of date.
- [ ] **Step 4: Commit** (map, then root).

### Task 8: Flow 16, ask to join with the mission code

**Files:** Create `map/.maestro/flows/16-ask-to-join.yaml`; modify `docs/release-checks.md`.

- [ ] **Step 1:** Flow: `fresh-signed-out` → `reset-both` → `testPlan` as 1 (the existing staging endpoint) → `sign-in-user1` → user 1 creates a mission on the device and starts sharing it (Manage team → Start sharing) → user 1 opens the mission code; `copyTextFrom` the code (or `missionIdByName` + `GET missions/<id>/join-code/` if reading it off the screen is unreliable; say which in a comment) → `requestJoin` as 2 → on the device user 1 sees the request, approves it, Team shows `USER2_CALLSIGN`.
- [ ] **Step 2: Verify** — passes twice in a row.
- [ ] **Step 3:** Mark covered checks `**Automated** (16)`.
- [ ] **Step 4: Commit** (map, then root).

### Task 9: Flow 17, new Terms version

**Files:** Create `map/.maestro/flows/17-new-terms-version.yaml`; modify `docs/release-checks.md`.

- [ ] **Step 1:** Flow: `fresh-signed-out` → `sign-in-user1` (resets and agrees) → back on Missions → `publishLegal` as 2 (`KINDS: "privacy"`) → bring the app back to the foreground or relaunch (whatever makes it check Terms; find out how `use-legal-refresh` triggers) → the "Terms and Privacy" gate shows with Sign out and Delete account (signed in) → Agree → Missions.
- [ ] **Step 2: Verify** — passes twice in a row; then run flows 05 and 08 to confirm the leftover version doesn't block them (sign-in reset agrees).
- [ ] **Step 3:** Mark `New version, signed in` `**Automated** (17)` if it fully matches; add the full suite run time to the commit message.
- [ ] **Step 4: Full suite** — `scripts/e2e.sh` (all 17 flows, ~35 min, run in the background) passes; airplane mode off afterwards.
- [ ] **Step 5: Commit** (map, then root).
