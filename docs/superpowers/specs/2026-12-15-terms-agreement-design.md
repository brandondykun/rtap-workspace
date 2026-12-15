# Agreeing to the Terms and Privacy Policy: design

Spans `api/` and `map/`. Approved approach from the conversation of 2026-12-15.

## Why

Today the server records the Terms and Privacy versions someone agreed to only at sign-up, and
nothing checks it again. So:

- publishing a new version (the Privacy update for accounts and sync is already pending) leaves
  every existing account agreed only to the old one;
- an account made in Django admin (the App Store / Play review accounts) has never agreed;
- someone using the app signed out has never agreed to anything.

The owner's rule: **without agreeing to the current versions, a person can't do anything.**

## Goals

1. Signed out: before the app opens the first time, the person agrees. The device remembers the
   versions agreed to.
2. Signed in: an account that hasn't agreed to the current versions can't use anything until it
   agrees. The server records the agreement against the account, as sign-up does.
3. A new published version brings the prompt back, on the device and for every account.
4. The server enforces the account rule, so an app version without the prompt is blocked too.

## Non-goals

- No server record for signed-out agreement (no anonymous device id: that's new data collection
  the Privacy policy would have to describe). The device's own note is the record.
- No changes to how documents are written or published (admin, `LegalDocument`, immutable
  published rows stay as they are).

## Anti-goals

- **Never lock someone out for lack of signal.** The app is used in the field offline. A device
  is only asked about a version it has actually fetched; offline it keeps working on what it
  agreed to.
- No asking twice for the same documents (device and account behind at once: one Agree covers
  both).
- No flash of the app before the prompt, or of the prompt when nothing is needed (memory: no flash
  of wrong state).

## Approaches considered

- **Account rule enforced by the server (chosen)** vs only in the app. App-only is less work, but
  any app version without the prompt, or a direct API call, would skip it. The owner wants "can't
  do anything", so the server refuses.
- **Signed-out record on the device only (chosen)** vs an anonymous device id logged on the server.
  The server log would prove agreement for people with no account, at the cost of collecting
  data from them. Device-only is the normal practice for apps usable without an account.
- **Offline first launch from text bundled in the build (chosen)** vs requiring a connection on
  first launch. Requiring signal contradicts the anti-goal.

## Design

### Server (`api/`)

- **`needs_terms` on `/me`:** true when the account's latest `TermsAcceptance` isn't for both the
  current published Terms and current published Privacy (`LegalDocument.objects.current`). With no
  published version of one of them, false (nothing to agree to).
- **New endpoint to agree** (e.g. `POST /me/agree-terms/`): records a `TermsAcceptance` for the
  current versions, never versions sent by the app. Body carries the versions the person was
  shown; if they no longer match the current ones (a version was published in between), refuse
  with 409 so the app shows the new text. 503 `terms_unavailable` as at sign-up when one isn't
  published.
- **Refusal everywhere else:** every signed-in API request from an account with `needs_terms`
  gets `403 terms_needed` with a message that says what happened and what to do (memory: messages
  explain + next step). Enforced centrally, not view by view. Allowed while behind:
  - `GET /me/`, the agree endpoint;
  - the public legal endpoints (already need no sign-in);
  - `auth/refresh/`, `auth/logout/`;
  - `me/delete/` and `auth/restore/` (deletion must always be reachable, Apple 5.1.1(v));
  - `auth/confirm-email/` and its resend (harmless; builder may decide).
- **Sync and live:** `POST sync/token/` refuses with `terms_needed`, so no new sync pass is
  issued. A pass already issued keeps working until it expires (`SYNC_TOKEN_MINUTES`); that's
  accepted. The live-locations websocket refuses to connect for an account behind on terms.
- **Sign-up** is unchanged: it records the current versions.
- OpenAPI schema updated; `map/` regenerates its types (never hand-written).

### App (`map/`)

- **Device record:** the device stores the Terms and Privacy versions it agreed to (persisted
  storage, not per account DB). Signed-out and signed-in both use it.
- **Bundled versions:** the build carries the current Terms and Privacy (version, title, body) so
  first launch works offline. A script fetches them from the API into a checked-in file; it is
  run before a release when a version changes (add to `docs/release-checks.md`).
- **Checking for new versions:** at launch and on returning to the foreground, when online, the
  app fetches the current versions from the public legal endpoints. If either is newer than the
  device's record, the prompt shows. Offline or failed fetch: no prompt (bundled or last fetched
  versions stand).
- **The prompt:** a full screen that replaces the app. It shows the documents' titles and dates,
  opens each document to read (the fetched or bundled text, so it works offline), and **Agree**.
  When signed in it also offers **Sign out** and **Delete account**. Copy says what changed and
  what to do; says "device", never "phone".
- **Account behind:** when `/me` says `needs_terms`, or any request returns `terms_needed`, the
  same prompt shows (signed in variant). Agree calls the server endpoint and updates the device
  record in one step; then the app carries on where it was.
- **Order:** at launch the device check comes first. When device and account are both behind,
  one Agree covers both.
- **No flash:** the app does not render its normal screens until it knows whether a prompt is
  needed (device record read synchronously or before first paint; for accounts, a cached
  `needs_terms` from the last `/me`).

## Left to the builder

- Exact endpoint path and name; where the central refusal lives (authentication class,
  permission, or middleware) given views set their own `permission_classes`.
- Storage used for the device record; the screen's layout, which follows the existing account
  screens (`PageChrome` header, existing styles; memory: standard page header, styling
  consistency).
- How the prompt renders the Markdown body.

## Checks to add to `docs/release-checks.md`

- Fresh install offline: the prompt shows with bundled text; Agree opens the app.
- Publish a new Privacy version in admin: a signed-out device online gets the prompt; a signed-in
  device gets it and can't use sharing or sync until it agrees.
- Admin-created account: first sign-in shows the prompt.
- Behind on terms: Sign out and Delete account still work.
