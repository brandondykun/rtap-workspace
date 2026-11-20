# Accounts in the app — design

Date: 2026-11-19
Scope: `map/` (most of the work) and two small additions in `api/`. First V2 step.

## Why

RTAP 1.0 is free and local-only. V2 adds team features: syncing missions and sharing them. Those need an account. This
step lets people create an account and sign in from the app, so the subscription and sync steps that follow have
something to stand on.

The rule that shapes everything: **an account never gets in the way of using the app locally.** People can skip it,
sign out, or lose signal for weeks, and their maps are never touched.

## How accounts, subscriptions and sync relate (the user's decision)

- **No account:** the app works exactly as 1.0.
- **Signed in, no subscription:** still local-only. The account holds the email, public ID and callsign, and is where a
  subscription is bought later.
- **Signed in with a subscription:** all of the user's missions sync, and they can share and join missions. Not in this
  step.

Signing in alone never syncs anything.

**When it ships:** this lives on `map/` `main` and reaches users with 2.0 (branched to `release/2.x` once subscriptions
and sync are done), per the release workflow in `map/README.md`. It is never released on its own, so the Sign in screen
and the one-time note won't lead to an empty feature.

## Goals

1. Create an account, confirm the email with a 6-digit code, sign in and sign out.
2. Forgot password and reset password by emailed code.
3. An Account screen: email and whether it's confirmed, public ID, callsign, subscription status (always "No
   subscription" in this step), change password, sign out, delete account.
4. Delete account (30 days to restore) and restore an account scheduled for deletion.
5. The account's callsign and the phone's callsign stay in step.
6. Sign-in survives being offline: the app never signs anyone out because it can't reach the server.

**Non-goals:**
- Subscriptions and purchases (the next step).
- Sync, sharing, invites, PowerSync.
- Changing a confirmed account's email.
- Social sign-in.
- Changing who records are stamped with (the device id stays the author until sync).

**Anti-goals:**
- Any account state (signed out, expired, deleted, offline) hiding, changing or deleting local missions.
- New users pushed into an account to use the app.
- A password the app shows as "Good" that the server then refuses.
- API types written by hand in `map/`.

## Where people see it (the user's decisions)

- **First launch:** Welcome → Sign in. From Sign in:
  - **Continue without an account** → the missions screen, exactly as today (the callsign card follows as today).
  - **Sign in** → the missions screen. If the account has a callsign, the callsign card is skipped.
  - **Create account** → Confirm email → the missions screen, then the callsign card as today.
- **Later:** an **Account** row in the app menu (Menu → next to Settings). Signed out, it opens Sign in; signed in, the
  Account screen. On Sign in opened this way, "Continue without an account" and the back arrow just close it.
  - *My call:* the row sits in the app menu beside Settings rather than inside the Settings page, since Settings holds
    display options and this is where people already look for app-level things.
- **People updating from 1.0** don't see Sign in (they've seen Welcome). They get a **one-time note**:
  - an amber dot on the Menu button;
  - a short card at the top of the app menu: "New: accounts. Sign in to get ready for team sharing." (wording my call);
  - tapping the card opens Sign in; closing it or opening Account clears the dot and card for good.
  - New installs never see the note, including a 1.0 user installing fresh on a new phone (they see Sign in on first
    launch anyway). "Existing install" means `landingSeen` is already true the first time the new build runs; a
    persisted "accounts note answered" flag keeps it one-time.

## Screens

Designs exist (portrait and landscape) for **Sign in**, **Create account** and **Confirm email**; build them to match
(image paths kept by the user; they'll be attached to the plan). The user will send designs for the rest a few at a
time; build those to their designs when they arrive, and until then in the same style.

Shared look (from the designs, matching the welcome screen): JetBrains Mono, near-black background with faint contour
lines and grid, amber eyebrow with a diamond ("◆ WELCOME BACK"), large white title, grey subtitle, uppercase grey field
labels, rounded outlined fields with an amber focus ring, a full-width amber button with a right arrow, and an outlined
secondary button. Landscape splits the screen: title, links and the RTAP mark ("Realtime Team Awareness Platform —
Locate. Coordinate. Dominate.") on the left, the form on the right.

| # | Screen | Contents and behaviour |
|---|---|---|
| 1 | Sign in | Email, password (show/hide eye), Forgot?, SIGN IN, OR, CONTINUE WITHOUT AN ACCOUNT, "New to RTAP? Create account". |
| 2 | Create account | Email, password with a 4-step strength meter (its eye shows what was typed; no confirm field, the user's decision 2026-11-20: a second password field made iOS reload the keyboard), Terms + Privacy Policy checkbox, CREATE ACCOUNT, "Already have an account? Sign in". No callsign field: the phone's callsign, if any, is sent with it. |
| 3 | Confirm email | Six digit boxes (paste and the phone's one-time-code autofill fill all six), the address with **Change**, VERIFY (dimmed until six digits), "Didn't get it? Check your spam folder." and RESEND CODE. |
| 4 | Forgot password | Email → sends a code. Always says "If that email has an account, we sent a code" (the server never reveals whether it exists). |
| 5 | Reset password | Code + new password (with the same meter). Success signs the user in. 4 and 5 may be one screen in two steps. |
| 6 | Account | See Goals 3. Unconfirmed accounts show a "Confirm your email" prompt that opens screen 3. The public ID can be copied. The callsign can be edited here. |
| 7 | Change password | Current and new password. |
| 8 | Delete account | Explains: signed out everywhere, deleted after 30 days, sign in within 30 days to restore, **maps on this phone are kept**. Asks for the password. |
| 9 | Restore account | Shown when Sign in or Create account hits an account scheduled for deletion, with the deletion date. From Sign in, the email and password are already entered: RESTORE. From Create account (*my call*): "This email has an account scheduled for deletion on <date>. Enter its password to restore it", with a password field (the one just typed was for a new account) and Forgot? (a reset also restores). Register already reveals that an email is taken, so this shows nothing new. |

**Behaviour details:**
- **Strength meter** reflects the server's real rules (Django's validators: at least 8 characters, not a common password,
  not all numbers, not too like the email), so "Good" always passes. *My call:* the app bundles Django's own
  common-password list (about 20,000 entries, roughly 100 KB compressed), copied from the installed Django by a script
  next to the type generator, and mirrors the similarity check, so the meter works offline. Below the minimum it reads as not allowed and
  CREATE ACCOUNT stays off. The server still decides; its refusal is shown under the field.
- **Errors** show in red text under the field they're about (or under the button when they're about the whole form),
  in the same style, until designs for them arrive. Server messages are shown as given where they're written for
  people; known codes get the app's own wording.
- **No connection:** buttons that need the server say so ("No connection. Try again when you have signal.") and keep
  what was typed.
- **Rate limits (429):** say how long to wait; RESEND CODE counts down.
- **Unconfirmed accounts** can sign in on any phone (the server allows it); cloud features stay locked until confirmed.
- **Leaving Confirm email** is fine: the user stays signed in but unconfirmed; the Account screen prompts them to finish.
- **Change** on Confirm email opens a field to fix the email (new server endpoint below) and sends a new code there.
- Terms and Privacy Policy links open the website's `/terms` and `/privacy` pages. Next to the checkbox the app shows
  each one's "Updated" date, fetched from the server (left out if it can't be fetched). Both pages exist in `web/` but
  are marked draft for owner review; before 2.0 ships they must be final and cover accounts and account deletion (a
  `web/` task, with a new published version in the admin, not part of this step).

## Callsign

- The phone's callsign stays the one the map uses.
- **Create account** sends the phone's callsign, if set, as the account's.
- **Sign in:** if the account has a callsign, the phone uses it; if only the phone has one, it is saved to the account.
  *My call:* the account wins when both are set and differ, so a person is the same name on every phone. It isn't
  silent: a short toast says "Callsign set to <name> from your account". Nothing is shared yet, so no teammate sees
  the change.
- **Changing the callsign while signed in** saves it on the phone at once and to the account; if offline, it's sent
  the next time the app reaches the server. *My call:* a pending phone edit wins over the account's value when it is
  finally sent: it's the person's latest deliberate choice on the phone they're holding.
- Signing out leaves the phone's callsign as it is.

## Sign-in mechanics (approach A, the user's pick)

- **API types are generated** from the server's OpenAPI schema with `openapi-typescript` into one checked-in file in
  `map/`, regenerated by a script whenever the API changes. Never edited by hand.
- **Requests** go through `openapi-fetch` with a small wrapper that adds the access token, and on an expired access
  token refreshes once and retries. Concurrent requests share one refresh.
- **Tokens** live in the phone's secure storage (`expo-secure-store`, a new native module, so V2 needs a new build;
  it would anyway). User details (email, public ID, confirmed, callsign) are kept in a persisted zustand store so the
  Account screen works offline.
- **Refresh rules** (from the server): access tokens last 15 minutes; refresh tokens rotate on every use; a session
  ends after 180 days without a refresh. The app refreshes when it next needs the server, not on a timer.
- **Ending a sign-in:**
  - Offline or the server unreachable → stay signed in, try again later.
  - The server says the session is over (401 on refresh) → signed out on this phone, with a one-time note: "Your
    sign-in ended. Sign in again to use your account." Local data untouched.
  - Sign out → tell the server (if reachable), then forget the tokens either way.
- **Device label** sent with sign-in, register, reset and restore so sessions are recognisable in the admin
  (e.g. "iPhone 15 Pro"; exact source left to the builder).
- **Server address** comes from `EXPO_PUBLIC_API_URL`.
  - *The user's decision:* in this step everything is tested against the docker server on the Mac. A development build
    on a phone reaches it over the home Wi-Fi at the Mac's LAN address (e.g. `http://192.168.x.x:8080`), set in the
    local `.env`; the Android emulator uses `10.0.2.2`. Plain `http` is allowed in development builds only.
  - The API is not deployed yet (its database in `.do/app.yaml` is a placeholder). Deploying it, and pointing preview
    and production at it, happens when subscriptions or sync need it. Until then preview/production have no value
    and the account screens say the service isn't available.

## Server additions (`api/`, landed before the app work)

1. **Change email while unconfirmed.** New endpoint (e.g. `POST /api/v1/auth/change-email/`, access token required).
   - Only for an unconfirmed account; a confirmed one gets 400.
   - The new email must be free (same rules and wording as register).
   - Sends a new code to the new address and cancels the old one; same rate limits as resend.
   - Returns the updated user.
2. **Terms and Privacy Policy stored on the server, with versions; record exactly which ones were agreed to**
   (the user's decision).
   - **Each version is a record** holding the full text: kind (Terms or Privacy Policy), version, title, the text in
     Markdown, and when it was published. Terms and Privacy Policy have separate versions.
   - **A version is a date** (e.g. `2026-11-11`), shown as "Updated 2026-11-11" wherever the text is shown, so a
     stored version can be matched by eye. One version per kind per date.
   - **Published versions are never edited or deleted.** Changing the text means publishing a new version; old ones
     stay as they were, so what someone agreed to can always be shown word for word.
   - **Admin flow:** write a new version as a draft (editable), then publish it (it becomes read-only). A new version's
     date must be later than the current one's.
   - **Current = the newest published version** of each kind. There's nothing to keep in step by hand.
   - Register takes a required `accepted_terms: true`. The server records the **current published Terms and Privacy
     Policy records** at that moment, never a version sent by the app (an old app could claim a version the person
     never saw).
   - **Each agreement is its own record** (`TermsAcceptance`: user, the Terms version record, the Privacy Policy
     version record, accepted at), so a future re-agreement adds a row instead of overwriting. One row per account in
     this step; deleted with the account. A version someone agreed to can't be deleted. Shown read-only on the user's
     admin page.
   - **Public endpoints** (no sign-in) serve the current version of each kind, any older version, and the list of
     versions. The app uses them to show the "Updated" date on Create account; the website will use them later.
   - **Seeded:** a data migration loads today's website Terms and Privacy Policy text, converted to Markdown, as
     published version `2026-11-11` of each. If the owner changes the text before 2.0 ships, they publish a new
     version (no one has registered yet, so nothing is lost).
   - Asking existing users to agree again when a version changes is not in this step; this keeps it possible.
   - **The website (later, a `web/` task):** keeps its own copy of the pages until the API is deployed, then reads the
     current text from these endpoints, so publishing in the admin updates the website too. Until then, an edit to
     the website's copy must also be published in the admin; that's the one temporary gap.

Both get tests, accurate OpenAPI docs (tags, summaries, descriptions, like the rest), and a regenerated schema. Then
`map/` regenerates its types.

## Constraints

- `map/` work on `feat/accounts` from `main`; never on `release/1.x`. `api/` changes land first, on their own branch,
  one commit series per repo.
- Follow `map/AGENTS.md` and `api/AGENTS.md`. Match existing patterns (menus, stores, theme tokens, `Icon`).
- Large text and both orientations work on every screen (the designs show both).

## Approaches considered

| | Approach | Verdict |
|---|---|---|
| **A** | **Generated types + `openapi-fetch` + a small hand-written auth layer** (picked) | Small, nothing hand-typed, matches the app's zustand style. Loading and retry are per screen, which is little work for nine screens. |
| B | Orval + React Query (generated hooks with caching) | Rejected: two large libraries and a cache the app doesn't need; mission data will come from PowerSync, not requests. |
| C | Hand-written requests with only generated types | Rejected: URLs and response handling unchecked; more drift for no saving. |

## Tests the change must have

- Auth layer: concurrent requests trigger one refresh; offline refresh failure keeps the user signed in; a 401 on
  refresh signs out and keeps local data; sign out forgets tokens even when the server can't be reached.
- Each screen: the happy path and its main error (wrong password, email taken, wrong code, rate limited, no connection).
- First-launch routing: Continue without an account reaches the missions as today; Sign in with an account callsign
  skips the callsign card.
- One-time note: shows for an existing 1.0 install, never for a new install, gone after it's opened or closed.
- Callsign rules above.
- Server: change email (unconfirmed only, taken email, new code sent, old code dead, rate limit); register refuses
  without `accepted_terms`, and records an acceptance row pointing at the current published Terms and Privacy Policy
  versions and the time; published versions can't be edited or deleted; drafts aren't current or public; the public
  endpoints return the current, a given and the list of versions; the seed migration loads `2026-11-11`.

## Left to the builder

- File and folder layout, component split, store shape.
- The exact strength-meter scoring, as long as it never shows a passing level for a password the server refuses.
- Where the device label comes from.
- How Confirm email's "Change" field is laid out until a design arrives.
