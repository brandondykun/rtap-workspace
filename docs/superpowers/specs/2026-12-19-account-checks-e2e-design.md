# Group 6: account checks and the last live-location checks, automated

Status: approved approach (code swap) 2026-12-19; addresses set. Spans `api/` (three more staging-only `test-setup/` endpoints) and
`map/.maestro/` (helpers and about nine flows). Builds on
`docs/superpowers/specs/2026-12-17-staging-test-setup-design.md`; every safety rule there applies unchanged.

## Why

The last **E2E + API** rows in `docs/release-checks.md` that are still done by hand are the account ones (Create
account, Confirm email, Forgot password, Change password, Too many tries, Delete account, Restore, the sign-in
sheet's swipe and its other entry points) and two live-location rows (Stopping sharing while behind, and the
sharer's side of Share off hides you). They can't be automated with what exists for three reasons:

1. **Email codes can't be read back.** `accounts/codes.py` stores only a keyed hash of each six-digit code, and the
   code goes out by email. A test has no way to learn it.
2. **These flows wreck the account they run on.** They change its password, delete it, or need a brand-new one.
   Running them on test user 1 or 2 would break every other flow whenever one fails halfway. Registering a fresh
   account through `auth/register/` for each flow also runs into its limit of 10 an hour.
3. **Live positions can't be read back.** Positions go over the live connection and sit in Valkey, and no HTTP
   endpoint returns them. So a test can't see that the device's position disappeared from the server.

## Goals

- Every row listed above becomes **Automated**, apart from what only eyes can judge (look, iPhone autofill).
- The device does the real thing each time: it registers, sends, resends, verifies, changes, deletes and restores
  through the real endpoints. The setup only stands in for **reading the inbox** and for **getting a throwaway
  account into a known state**.
- Test users 1, 2 and 3 are never changed by these flows except through the existing reset.

## Non-goals

- Reading the real email inbox. IMAP from Maestro isn't possible.
- Checking what the emails look like. That stays Hand (the admin's email preview already exists).
- Production. Nothing new in `api/` gets past the existing guards.

## Anti-goals

- A flow that passes because setup did the app's work. For example, the setup confirming the email instead of the
  device typing the code.
- Any way to make a code for, or delete, an account that isn't in `TEST_SETUP_ACCOUNTS`.

## Approaches for the email codes (the main choice)

- **A. Swap the code (recommended).** The device first asks for a code the normal way (Create account, Resend,
  Forgot password, Change). Then `test-setup/email-code/` replaces the newest unused code's hash with one for a new
  code and returns that code.
  - The email still goes out, though the code in it no longer works.
  - The send limits, the 60 s cooldown, the attempt count and the expiry all stay exactly as the app made them,
    because no new code row is created.
  - Nothing in `accounts/` changes.
- **B. Keep the last code on staging.** `issue_code` would also write the plain code to Valkey for listed accounts,
  and an endpoint would read it back.
  - This proves the *emailed* code is the one that works.
  - But it puts a staging branch inside the production sign-in code. The 12-17 design avoids that.
- **C. Read the inbox.** Gmail's API from a Mac-side helper. Maestro can't call it mid-flow without a local server
  in between, and it would need Google credentials. Rejected.

**Owner chose A (2026-12-19), to keep test code out of production.**  It's the only one that leaves the real code path untouched, and the part B adds (the emailed code
matching the stored one) is already covered by `accounts/tests`.

## The design

### 1. Three more `test-setup/` endpoints (`api/testsetup/`)

These are under the same switch, account list, startup refusal, route registration and schema exclusion as the
existing three, and are added to `ALLOWED_WHILE_BEHIND`. The caller is test user 1, as now. The **target** email
must be in `TEST_SETUP_ACCOUNTS` and must not be the caller's own email; otherwise the endpoint answers 404, the
same as for a caller not on the list.

| Endpoint | Does |
|---|---|
| `POST test-setup/accounts/` `{email, password, confirmed=true}` | **A fresh throwaway account.** If an account with that email exists, it is purged first through `accounts/lifecycle.py` `purge`, whatever its deletion state. Then a new one is created with the given password, a callsign, the email confirmed or not, and the current Terms and Privacy agreed. Not throttled. Answers `{public_id}`. |
| `DELETE test-setup/accounts/?email=` | Purges that account if it exists. Answers 204 either way. |
| `POST test-setup/email-code/` `{email, purpose}` | `purpose` is `confirm_email` or `reset_password`. Finds the account by its current email, takes its newest unused code for that purpose, replaces the hash with one for a new random code, and answers `{code}`. Expiry, attempts and the sending history stay as they were. If there is no unused code, it answers 404, so a flow that forgot to send one fails instead of passing. |
| `GET test-setup/missions/<id>/positions/` | Who the live store is showing on that mission right now: `[{public_id, source, at}]`, using the same "shown" rule the live connection uses. The caller must be a member of the mission. |

`purge` retires the public ID, so retired IDs pile up on staging. That's accepted, the same as the Terms versions.

### 2. Throwaway accounts (`map/.maestro/.env.local`, staging secret)

- Two new test accounts follow the existing convention:
  - **`TEST_ANDROID_4`**: `support+test-android-4@eratas.dev`, with a password and callsign in `.env.local`.
  - **`TEST_ANDROID_5`**: `support+test-android-5@eratas.dev`, email only. It's the address Confirm email's Change
    switches to.

  The flows see them as `USER4_*` and `USER5_EMAIL`. Each throwaway flow starts and ends with `test-setup/accounts/` for user 4, so a failed run leaves nothing
  behind that matters.
- Both emails are added to **`TEST_SETUP_ACCOUNTS`** in `api/.do/staging.yaml` and in the staging secret.
- The real emails (confirm and reset codes) go to these addresses: a few per full run.

### 3. Maestro helpers

These are new actions in `scripts/api.js`:

- `freshAccount`: EMAIL, PASSWORD, CONFIRMED.
- `purgeAccount`: EMAIL.
- `emailCode`: EMAIL and PURPOSE; it puts the code in `output.code`.
- `expectPositions`: MISSION_ID, plus PUBLIC_IDS for who should be shown. It retries, like `expectOnServer`.
- `expectSignedOut`: sign in as user 4 in the script first; then `me/` answers 401 after the device changes the
  password. This is the "second device" for Change password.

All of them run as user 1 (`AS: "1"`), so only one sign-in per flow counts toward the login limit.

### 4. Flows (proposed; the builder may merge or split)

| # | Flow | Covers |
|---|---|---|
| 60 | Create account | Create account starts with the device's callsign. The strength meter moves. Create stays disabled until the box is ticked. Terms and Privacy open with their Updated dates. Success goes to Confirm email, where a wrong code shows "That code didn't work." and the code from `emailCode` confirms. Account shows CONFIRMED. Ends by purging user 4. |
| 61 | Confirm email later | User 4 starts not confirmed. The avatar's red !, "Not confirmed yet." and Confirm are all there. Resend counts down 60 s. Change to `USER5_EMAIL` sends a new code, and that code confirms. The code is pasted (`setClipboard`) to cover paste. |
| 62 | Forgot password | An unknown email and user 4's both get "If that email has an account, we sent a code." A wrong code shows "That code didn't work." Resend counts down. Reset password with the right code signs in. "Remembered it? Sign in" goes back. With a mission on the device, the same "Add this device's missions…" sheet comes up, and a **swipe down** on it acts like Cancel. |
| 63 | Change password | A wrong current password goes back to step 1. Success shows its message, and the script's own sign-in for user 4 is now refused. Android's back button acts like the back arrow. |
| 64 | Too many tries | Wrong passwords for user 4 until "Too many tries. Wait N s.", then the flow waits until Sign in works again. |
| 65 | Delete account | DELETE ACCOUNT shows the 30-day timeline. "Keep my account" backs out. Deleting with the password shows "Account deleted. Sign in within 30 days to restore it.", and the missions stay on the device. |
| 66 | Restore | User 4 is deleted on the device. Signing in asks "Restore account?" with the date. Sign out leaves it deleted (the next sign-in asks again). Restore account brings the mission back, and the same sheet comes up for a device mission. |
| 67 | Stopping sharing while behind | User 1 shares in user 2's running mission, and `expectPositions` sees user 1. A new Terms version is published. Turning Your location off before agreeing makes `expectPositions` see nobody within seconds. |
| 68 | Share off hides you (sharer) | User 1 shares with the map open and turns it off, and `expectPositions` sees nobody at once. Then the same with the map closed (background sharing). |

Flows 64–66 use only user 4, so the throttling and the deletion never touch users 1–3.

### 5. Too many tries and the login limit

Anonymous throttles key on the client's IP (`DRF_NUM_PROXIES` decides which). The device and the Mac's scripts
probably share one public IP, so while flow 64 has the limit tripped, the scripts can't sign in either.

- Flow 64 does its script sign-in first.
- It finishes by waiting out the countdown, so the next flow starts clean.
- The builder confirms on staging that the device and the scripts really do share the bucket. If they don't,
  nothing changes.

## Rows that stay Hand

- What the emails look like.
- Autofill and the keyboard on iPhone.
- "Account fields don't jump" (iOS).
- Delete account from the Terms gate.

## Left to the builder

- Serializer shapes and the exact error bodies, apart from the 404 rules above.
- How the callsign for a fresh account is picked (a fixed "MAESTRO 4" is fine).
- Whether any flow needs a `testID`. A JS-only change reaches the preview build by OTA, with the owner's OK.
- Flow numbering and merging, as long as each row above ends up covered or is named as staying Hand.

## Rollout

1. `api/`: endpoints and tests, test-first. One commit.
2. Staging: add the two emails to `TEST_SETUP_ACCOUNTS` and deploy, **with the owner's OK**.
3. `map/.maestro/`: helpers and flows, each passing twice on the preview build, then the `release-checks.md` rows.
