# Account checks e2e Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Automate the Group 6 rows in `docs/release-checks.md`:
- the account checks;
- the sign-in sheet's swipe and its other entry points;
- Stopping sharing while behind;
- the sharer's side of Share off hides you.

**Architecture:**
- Three more staging-only endpoints go in `api/testsetup/`:
  - a throwaway account, made fresh or purged;
  - an email-code swap;
  - a live-positions read.
- They sit behind the existing guards.
- `map/.maestro/scripts/api.js` gets one action per endpoint.
- New flows 60–68 drive the device through the real account endpoints.

**Tech Stack:** Django REST Framework, pytest, fakeredis (`api/`); Maestro 2.14 YAML and its JavaScript `runScript` (`map/.maestro/`).

**Spec:** `docs/superpowers/specs/2026-12-19-account-checks-e2e-design.md`. It builds on
`docs/superpowers/specs/2026-12-17-staging-test-setup-design.md`.

## Global Constraints

- **Guards:** every new endpoint goes under `TestSetupView`. That means 404 when off (before auth) and 404 for a caller not in `TEST_SETUP_ACCOUNTS`. Each new view also carries `@extend_schema(exclude=True)`. Routes are registered only via `testsetup/urls.py`.
- **Targets:** an endpoint that names another account by `email` answers 404 unless that email (lower-cased) is in `TEST_SETUP_ACCOUNTS` and is not the caller's own.
- **Code swap:** the swap edits the newest unused `EmailCode` for that purpose in place, replacing only `code_hash`. No new row; `expires_at`, `attempts` and `created_at` are unchanged. It answers 404 when there is no unused code.
- **No `accounts/` changes:** nothing in `accounts/` changes, apart from two additions to `ALLOWED_WHILE_BEHIND`:
  - `test-setup-email-code`;
  - `test-setup-positions` (GET).

  `test-setup-accounts` isn't added: the caller is user 1, who is never behind at that point, because reset agrees.
- **API checks:** before each api commit, run `uv run ruff check .`, `uv run ruff format --check .`, `uv run python manage.py makemigrations --check --dry-run` and `uv run pytest`, all from `api/`.
- **Commits:** no Co-Authored-By or any trailer. Each repo is committed separately, backend first. Nothing is pushed, deployed or sent as an OTA without the owner's OK.
- **Test accounts:** `TEST_ANDROID_4_*` (`support+test-android-4@eratas.dev`) and `TEST_ANDROID_5_EMAIL` (`support+test-android-5@eratas.dev`) are already in `.env.local`. Flows see them as `USER4_*` and `USER5_EMAIL`. Never print `.env.local` values.
- **Flow copy:** a flow asserts the app's exact copy, taken from the release-checks row or the app source. The API is never `api.rtap.app`. Say "device" in any new text.
- **Flow passes:** a flow counts as done after passing twice in a row with `OTA=1 scripts/e2e.sh <flow>` on the preview build.

## Review Focus

1. **Codes from an earlier send:** an older unused code for the same purpose never gets swapped. Only the newest does, because `verify_code` checks only the newest. (Task 2: `test_swaps_only_the_newest`.)
2. **Cross-purpose swaps:** a `confirm_email` swap never touches a `reset_password` code. (Task 2: `test_other_purpose_untouched`.)
3. **Accounts in odd states:** a fresh-account call on an account that is mid-deletion, or not confirmed, still purges it and makes a clean one. (Task 1: `test_fresh_replaces_account_pending_deletion`.)
4. **Mixed-case target emails:** `Support+Test-Android-4@...` passed as the target matches the lower-cased list and the stored email. (Task 1: `test_target_email_case_insensitive`.)
5. **Positions read by an outsider:** a caller who isn't an active member gets 404, not a list. (Task 3: `test_positions_not_member_404`.)

---

### Task 1: `test-setup/accounts/`, a throwaway account made fresh or purged

**Files:**
- Modify: `api/testsetup/services.py`, `api/testsetup/serializers.py`, `api/testsetup/views.py`, `api/testsetup/urls.py`
- Modify: `api/testsetup/tests/test_guard.py` (add the new names to `NAMES`)
- Create: `api/testsetup/tests/test_accounts.py`
- Modify: `api/AGENTS.md` (the `testsetup/` line lists the new endpoints and links this spec too)

**Interfaces:**
- Produces:
  - `target_email(caller: User, email: str) -> str` in `views.py`. It lower-cases and strips the email, and raises `Http404` unless the email is listed and isn't the caller's. Task 2 uses it.
  - `fresh_account(email: str, password: str, *, confirmed: bool) -> User` in `services.py`.
  - `purge_account(email: str) -> None` in `services.py`.
- URL name `test-setup-accounts`, at path `test-setup/accounts/`:
  - POST takes `{email, password, confirmed=true}` and answers 201 `{public_id}`.
  - DELETE takes the query `?email=` and answers 204.

- [ ] **Step 1: Write the failing tests.** These go in `test_accounts.py`. `ON = override_settings(TEST_SETUP_ENABLED=True, TEST_SETUP_ACCOUNTS=frozenset({"t1@x.dev", "t4@x.dev"}))`, and the caller is `make_user("t1@x.dev")`.
  - `test_fresh_creates_confirmed_account_agreed_to_terms`:
    - POST `{email:"t4@x.dev", password:"Pw-12345678!"}` answers 201.
    - `User.objects.get(email="t4@x.dev")` has `check_password("Pw-12345678!")`, `email_confirmed` and `not needs_terms(user)`.
    - Its `preferred_callsign` is `"MAESTRO 4"`.
    - The answer's `public_id == user.public_id`.
  - `test_fresh_unconfirmed`: with `confirmed: false`, `email_confirmed_at is None`.
  - `test_fresh_replaces_existing`: an existing t4 with a mission and a session. After the POST there is a new pk, the old `public_id` is in `RetiredPublicId`, the old sessions are gone, and the old mission has no member rows for the old user.
  - `test_fresh_replaces_account_pending_deletion`: t4 after `schedule_deletion`. The POST answers 201, and the new user has `deletion_due_at is None`.
  - `test_purge_removes_and_is_idempotent`: DELETE `?email=t4@x.dev` answers 204 and the user is gone. A second DELETE also answers 204.
  - `test_target_not_listed_404`: POST for `other@x.dev` answers 404, and no user is created.
  - `test_target_self_404`: POST and DELETE for `t1@x.dev` both answer 404, and t1 still exists.
  - `test_target_email_case_insensitive`: POST for `T4@X.dev` answers 201, and the stored email is `t4@x.dev`.
  - `test_password_required`: POST without `password` answers 400.
- [ ] **Step 2: Run the tests and watch them fail.** Run `uv run pytest testsetup/tests/test_accounts.py -q`. Expected: they fail with a 404 or a NoReverseMatch for `test-setup-accounts`.
- [ ] **Step 3: Implement.**
  - `FreshAccountSerializer` has `email` (EmailField), `password` (CharField, min 8) and `confirmed` (Boolean, default True).
  - `purge_account(email)` calls `accounts.lifecycle.purge(user)` with no `due_by`, if the user exists.
  - `fresh_account` runs `purge_account`, then `User.objects.create_user(email, password, email_confirmed_at=now if confirmed else None, preferred_callsign="MAESTRO 4")`, then `record_agreement(user, *current_versions())`.
  - In the view, `delete` reads `request.query_params["email"]` and gives 400 if it's missing.
  - Add `"test-setup-accounts"` to `NAMES` in `test_guard.py`.
- [ ] **Step 4: Run the api checks.** Run `uv run pytest testsetup -q`, then the full set from Global Constraints. Expected: all pass.
- [ ] **Step 5: Commit** in `api/`: `git commit -m "test setup: test-setup/accounts/ makes or purges a throwaway test account"`.

### Task 2: `test-setup/email-code/`, the code swap

**Files:**
- Modify: `api/testsetup/services.py`, `serializers.py`, `views.py`, `urls.py`
- Modify: `api/accounts/terms.py` (`ALLOWED_WHILE_BEHIND` gets `("test-setup-email-code", None)`)
- Create: `api/testsetup/tests/test_email_code.py`
- Modify: `api/testsetup/tests/test_guard.py` (`NAMES`)

**Interfaces:**
- Consumes: `target_email` from Task 1.
- Produces:
  - `swap_code(user: User, purpose: str) -> str | None` in `services.py`. It returns the new code, or None when there is no unused code.
  - URL name `test-setup-email-code`, at path `test-setup/email-code/`: POST `{email, purpose}` answers 200 `{code}`. The code is six digits.
- Uses `accounts.codes._hash` (a private function of the same project). Importing it is preferred over copying the HMAC.

- [ ] **Step 1: Write the failing tests.** Same `ON` as Task 1. t4 is `make_user("t4@x.dev", confirmed=False)`.
  - `test_swapped_code_verifies`: `issue_code(t4, "confirm_email")`, then POST. The answer's `code` matches `^\d{6}$`, and `verify_code(t4, "confirm_email", code)` doesn't raise.
  - `test_emailed_code_stops_working`: the issued code `old` raises `ApiError` in `verify_code` after the swap. This holds unless it is the same six digits; build the test so that `old != code`, e.g. by repeating the swap until they differ.
  - `test_no_new_row_and_limits_unchanged`: `EmailCode` count, `expires_at`, `attempts` and `created_at` are the same before and after. `can_send` gives the same answer.
  - `test_swaps_only_the_newest`: two `issue_code` calls. The second call cancels the first (its `used_at` is set), and only the newest row's hash changes.
  - `test_other_purpose_untouched`: issue both purposes and swap `confirm_email`. The `reset_password` row's hash is unchanged.
  - `test_no_unused_code_404`: POST with no code issued answers 404.
  - `test_unknown_account_404`: a listed email with no user answers 404.
  - `test_bad_purpose_400`: `purpose: "other"` answers 400.
  - `test_works_while_caller_behind`: after `publish_next(["terms"])`, the caller's POST answers 200.
- [ ] **Step 2: Run the tests and watch them fail.** Run `uv run pytest testsetup/tests/test_email_code.py -q`. Expected: they fail (404 or NoReverseMatch).
- [ ] **Step 3: Implement.**
  - `swap_code` runs inside `transaction.atomic()` and uses `select_for_update` on the newest unused row for the user and purpose. It makes a new code with `f"{secrets.randbelow(10**6):06d}"`, sets `code_hash=_hash(user, purpose, code)`, and saves with `update_fields=["code_hash"]`.
  - `EmailCodeSerializer` takes `purpose` as a ChoiceField of `EmailCode.Purpose.choices`.
- [ ] **Step 4: Run the api checks** (all of them). Expected: they pass.
- [ ] **Step 5: Commit**: `git commit -m "test setup: test-setup/email-code/ swaps a test account's newest code for one it returns"`.

### Task 3: `test-setup/missions/<id>/positions/`, who the live store shows

**Files:**
- Modify: `api/testsetup/views.py`, `urls.py`
- Modify: `api/accounts/terms.py` (`("test-setup-positions", "GET")`)
- Create: `api/testsetup/tests/test_positions.py`
- Modify: `api/testsetup/tests/test_guard.py`. The positions name needs a URL kwarg, so give it its own guard tests (off → 404 and not listed → 404) with `reverse(..., args=[uuid4()])` rather than adding it to `NAMES`.

**Interfaces:**
- Consumes: `live.store.get_store()` and `LiveStore.snapshot(mission_id, now_ms) -> list[Shown]` (`Shown` has `public_id` and `position`), and `live.store.Position`.
- Produces: URL name `test-setup-positions`, at path `test-setup/missions/<uuid:mission_id>/positions/`. GET answers 200 `[{public_id, source, at}]`, sorted by `public_id`.

- [ ] **Step 1: Write the failing tests.**
  - The tests use a fakeredis `LiveStore`, monkeypatched into `testsetup.views.get_store`. A member's position goes in with `store.put(...)`, in the same way `live/tests` do.
  - Every test runs with `LIVE_LOCATIONS_ENABLED=True`.
  - The tests:
    - `test_lists_shown_members`: the caller t1 and member t2 are on a running mission, and t2 has a position. The answer is `[{"public_id": t2.public_id, "source": "live", "at": <ms>}]`.
    - `test_empty_after_stop`: after `store.stop(...)` for t2, the answer is `[]`.
    - `test_positions_not_member_404`: a listed caller who isn't a member answers 404.
    - `test_unknown_mission_404`.
- [ ] **Step 2: Run the tests and watch them fail.** Run `uv run pytest testsetup/tests/test_positions.py -q`. Expected: they fail.
- [ ] **Step 3: Implement.**
  - The caller must have a `MissionMember` row with state ACTIVE on that mission; otherwise 404.
  - If the store is unavailable (`LiveUnavailable`), answer 503.
  - `now_ms = int(time.time()*1000)`.
- [ ] **Step 4: Run the api checks** (all of them). Expected: they pass.
- [ ] **Step 5: Commit**: `git commit -m "test setup: test-setup/missions/<id>/positions/ reads who the live store shows"`. Also update the `testsetup/` line in `api/AGENTS.md`, if Task 1 didn't already name all three.

### Task 4: Staging, the owner's checkpoint (stop and ask)

- [ ] **Step 1: Ask the owner** to OK two things:
  1. Adding `support+test-android-4@eratas.dev,support+test-android-5@eratas.dev` to the staging console secret `TEST_SETUP_ACCOUNTS`. The owner does it, or does it via `doctl` with their OK.
  2. Pushing `api/` main and deploying staging.

  Do nothing until they answer.
- [ ] **Step 2: After the deploy, smoke test.** `runScript` `api.js` with `ACTION: freshAccount`, `AS: "1"`, `TARGET: "4"` answers 201 (this needs Task 5's action). An unlisted target answers 404.

### Task 5: `api.js` actions

**Files:**
- Modify: `map/.maestro/scripts/api.js`

**Interfaces:**
- Produces these actions. All of them run `AS: "1"` unless noted. `TARGET` is a test-user number, and its email comes from `eval('USER'+TARGET+'_EMAIL')`.
  - `freshAccount`: TARGET and CONFIRMED (`"true"` by default). Uses `USER<TARGET>_PASSWORD` and answers `output.publicId<TARGET>`.
  - `purgeAccount`: TARGET.
  - `emailCode`: TARGET and PURPOSE (`confirm_email` or `reset_password`). Answers `output.code`, plus `output.wrongCode`, a six-digit string that isn't `output.code`, for the wrong-code steps.
  - `signIn` is AS any user. It only signs in and keeps `output.token<AS>`. It's the "second device" for Change password.
  - `expectSignedOut` is AS the same user. A GET `me/` with the kept token must answer 401, retried up to 10 times, a second apart.
  - `expectPositions`: MISSION_ID, and PUBLIC_IDS (comma-separated, may be ""). It retries up to 10 times, a second apart, until the sorted ids equal the expected list, and throws with the last list otherwise.
- [ ] **Step 1:** Add the actions, following the existing `case` style and the one-line comment per action. Update the header comment: "AS picks USER<n>_*".
- [ ] **Step 2: Verify** against staging, after Task 4. A scratch flow calls `freshAccount`, `emailCode` (expect a 404 failure, since no code was sent), then `purgeAccount`. Expected: the first and last pass, and the middle fails with "answered 404". Delete the scratch flow.
- [ ] **Step 3: Commit** in `map/`: `git commit -m "e2e: api.js actions for a throwaway test account, email codes and live positions"`.

### Tasks 6–10: Flows

Each flow file is `map/.maestro/flows/<nn>-<slug>.yaml`, with a header comment naming its release-checks rows. It starts with `fresh-signed-out.yaml`, and with `reset-both.yaml` where users 1 or 2 take part. Throwaway flows start with `freshAccount TARGET 4` and end with `purgeAccount TARGET 4`. Each assertion below is the exact copy from `docs/release-checks.md` unless the app's source says otherwise; read the screen's source first. Each task ends with the flow passing twice on the OTA, then a commit in `map/` (`e2e: flow <nn> <name>`).

**Task 6: Flows 60 Create account and 61 Confirm email later.**
- **Flow 60:**
  - Purge 4 first, since Create account makes the account itself.
  - The Create account form: Callsign starts as the device's callsign, the strength meter shows, and Create is disabled until "I agree to the Terms and Privacy Policy" is ticked.
  - Terms and Privacy open with "Updated".
  - After Create, the Confirm email screen comes up. `000000`-style wrong code (`output.wrongCode`) shows "That code didn't work." Then `emailCode` with `confirm_email`, and `output.code` confirms.
  - Account shows CONFIRMED.
- **Flow 61:**
  - Starts with `freshAccount CONFIRMED "false"`, then sign in as 4 on the device.
  - Account shows "Not confirmed yet." and Confirm.
  - Confirm sends a code, and Resend counts down from 60 s.
  - Change sets `USER5_EMAIL`. This is allowed by the 60 s wait only after the countdown, so wait it out with a 65 s `extendedWaitUntil` on the Resend button being enabled.
  - `emailCode` with TARGET 5, then paste it (`setClipboard` + paste) to cover paste. Then CONFIRMED.
  - Ends with `purgeAccount` for both 4 and 5.

**Task 7: Flow 62, Forgot password with the sheet's swipe.**
- An unknown email (`support+nobody@eratas.dev` is not listed and doesn't exist) and user 4's email both show "If that email has an account, we sent a code."
- Wrong code shows "That code didn't work.", and Resend counts down.
- The flow makes a signed-out mission on the device before it opens Forgot.
  - Reset with `emailCode reset_password` and new password `USER4_PASSWORD`, so the account ends where it began.
  - The "Add this device's missions…" sheet comes up. A swipe down on it acts like Cancel: the device stays signed out on Sign in, and the mission stays on it.
  - Sign in normally as 4. The sheet shows again; Add and sign in.
- "Remembered it? Sign in" goes back.
- Rows: Forgot password, and The same sheet elsewhere, the rest (swipe and Forgot).

**Task 8: Flows 63 Change password and 64 Too many tries.**
- **Flow 63:**
  - `freshAccount 4`, then `signIn AS 4` (the second device). Then the device signs in as 4.
  - Change password: a wrong current password goes back to step 1, and the back button acts like the back arrow.
  - Success shows "Password changed. This device stays signed in; any other device signed in to this account was signed out."
  - Then `expectSignedOut AS 4`.
  - The new password is set to `USER4_PASSWORD + "x"`; it doesn't matter, because the purge comes next.
- **Flow 64:**
  - `freshAccount 4` first, while sign-in isn't throttled.
  - Wrong passwords until "Too many tries. Wait N s." Read the exact copy from the app.
  - Then wait until it's gone (up to 70 s), and sign in correctly.
  - `purgeAccount` last.

**Task 9: Flows 65 Delete account and 66 Restore.**
- **Flow 65:**
  - The device as 4, with a mission.
  - Account, then Delete account: the 30-day timeline, and "Keep my account" backs out.
  - Delete with the password shows "Account deleted. Sign in within 30 days to restore it.", and the mission is still on the device.
- **Flow 66:**
  - 4 deleted on the device as in flow 65, with a signed-out device mission afterwards.
  - Sign in shows "Restore account?" with the date. Sign out leaves it deleted, and signing in asks again.
  - Restore account: the account's mission is back, and the "Add this device's missions…" sheet comes up (the Restore entry point).
- Rows: Delete account, Restore, and The same sheet elsewhere (Restore).

**Task 10: Flows 67 Stopping sharing while behind and 68 Share off hides you (sharer).**
- **Flow 67:**
  - User 2 hosts a running Maestro Host, and user 1 joins (`join-host-mission.yaml`).
  - The device turns on Your location; `expectPositions AS 2` shows user 1's public ID.
  - `publishLegal terms`. Then, on the device, before agreeing, Your location goes off.
  - Whether the Terms gate covers the Team screen decides the path. Read `map/src/features/terms`. If the gate blocks the screen, the row's case is the switch on the map's quick toggle, or the gate's own Stop sharing; follow what the app offers, and record the path in the flow header.
  - `expectPositions AS 2` shows "".
- **Flow 68:**
  - The same setup as flow 67.
  - With the map open, Your location goes off, and `expectPositions` shows "" at once (one retry window).
  - On again. Then leave the map for Missions (sharing goes on in the background) and turn it off from the Team screen, reached from Missions if possible; otherwise via the notification's action. `expectPositions` shows "".
  - If background sharing can't be driven on the device (a permission prompt), mark the map-closed half Hand and say so.

### Task 11: Release-checks rows and the memory note

**Files:**
- Modify: `docs/release-checks.md` (root)

- [ ] **Step 1:** Mark each covered row **Automated** (nn). A row with a part that stays by hand is split into an Automated row and a "…, the rest" Hand row, the same way the existing rows were split. Name the email look, iPhone autofill and "fields don't jump" as Hand.
- [ ] **Step 2: Commit** in the root repo: `git commit -m "docs: release checks automated by flows 60-68"`.
