# Test sign-in link for Maestro (design)

Approved by the owner 2026-12-27 (the tokens-in-the-link version, after asking why the script's own sign-in couldn't
be used). Changed 2026-12-28, with the owner's OK, to carry only the refresh token (see "Link format").

## Why

After steps 1 and 2 (shorter guard checks; detail checks moved to jest), a full Maestro run is about 3.9 h on the
iOS Simulator. Setup is about 55 min of that: most flows sign test user 1 in by typing an email and password on Sign in
(about 50 s each, plus the wait for the password-save prompt). That path is also the least reliable part of the suite
(keyboard, password-save prompts, ignored taps). The goal is the whole suite under 2 h eventually; this is the largest
single cut.

## Goals

- A flow that only needs "signed in as test user 1" gets there in seconds, without the Sign in screen.
- The Sign in screen keeps its own on-device tests: m01, m07, the user 4 account flows (m08–m10), and m13's ask before
  the device's missions join (`sign-in-user1-typed.yaml`).
- JS only: an OTA to the preview channel or a new preview build carries it.

## Anti-goals

- Never works on the production channel or against the production API.
- No change to how a real user signs in.
- The link (which holds a session) never reaches Sentry.

## Approaches considered

1. **The script's sign-in in the link (chosen).** `api.js` already signs in on staging. It signs in once more (a
   session of the app's own, so a sign-out on the device doesn't end the script's) and opens
   `map-preview://e2e-sign-in?refresh=<that session's refresh token>`. No API change, no staging deploy.
2. A one-time code from a new staging endpoint, swapped by the app for a session. Nothing usable left in a log, but an
   API change and a deploy to protect staging test accounts. Rejected by the owner as more than this needs.
3. Launch arguments: a native module and a new native build. Rejected.

## Design

**App (`map/`)**

- Route `src/app/e2e-sign-in.tsx` → `features/dev/E2eSignInScreen`. Does nothing and goes home on the production
  channel (`Updates.channel`), against `api.rtap.app`, or without an API URL (`e2eLinksAllowed`).
- Otherwise it reads the refresh token (`readE2eRefresh`: a JWT, else an error on screen), trades it for a pair of its
  own (`auth/refresh/`) and reads the account with it (`me/`; `fetchE2eSession`, straight to the server, around the
  session client): the same `{ user, tokens }` that `auth/login/` answers. Both stay allowed for an account behind on
  the Terms. Then it marks the welcome seen and finishes through `afterSignIn(res, 'welcome', 2, confirm)`: the same path as Sign in, with
  the same ask before the device's missions join (`useCombineConfirm`); 2 screens to leave (the link's and the
  welcome's), so Missions is the bottom screen. A failure stays on screen in words (`Test sign-in link failed: …`).
- Sentry: any breadcrumb or performance event mentioning `e2e-sign-in` is dropped (`redactBreadcrumb`,
  `redactTransaction`). Sentry is off on the iOS Simulator anyway; this covers the Pixel.

**Maestro (`map/.maestro`)**

- `api.js` `ACTION: signInLink` → `output.signInLink` (`map-dev` / `map-preview` from `APP_ID`, none for the store
  app). A JWT is letters, digits, `-`, `_` and `.` only, so it passes through adb's shell, simctl and iOS unchanged.
- `sign-in-user1.yaml`: reset user 1 (PLAN / PASS as before), `signInLink`, `openLink`, then wait for the link's
  screen to go. The typed version is kept as `sign-in-user1-typed.yaml` (m13).
- The flows themselves don't change: they already reach `sign-in-user1` signed out on Missions.

## Link format

The first versions carried the whole sign-in response (JSON, %-encoded, then base64url, because iOS decodes some of a
%-encoded link on its way to the app). Both failed on the Simulator: iOS cuts a link off at about 2048 characters, and
the response is about 2050 characters of JSON (two tokens of about 710 each), 2740 in base64url. The app got the first
2016 characters of the value. Only the refresh token goes now: about 750 characters in all, and the app builds the rest
with two staging requests. The screen's error says which step failed and the length that arrived, never a value.

## Reset past the first run (added 2026-12-29)

`<scheme>://e2e-reset?ready=1` (`&callsign=…`) clears the app as the plain reset does, then records the first run as
its taps would (`features/dev/first-run`: the Terms agreed to the newer of the copy fetched before the reset and the
bundled one, the welcome seen, the callsign sheet answered with Not now or the callsign saved), and shows
`e2e-reset-done` instead of restarting. `fresh-signed-out` waits for that mark, restarts the app itself and waits for
Missions. Saves the Terms gate, welcome and callsign sheet before every flow (about 20-40 s each), and the app's own
reload, which raced the flow's checks on the Simulator. The first run's screens stay tested where they are the subject
(m01, m06, m10). A build without `ready` ignores it (a plain reset): the flow taps through as before.

## Later (not in this change)

- `sign-in-user2` / `sign-in-user4` stay typed (few uses; user 4's flows are about accounts).

## Rollout

App commit → an OTA to the preview channel (or new preview builds) with the owner's OK → run the flows that use
`sign-in-user1` on both devices → commit the Maestro side.
