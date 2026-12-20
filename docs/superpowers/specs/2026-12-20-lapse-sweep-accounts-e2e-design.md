# Batch 4: lapse, the sweep, limits and account leftovers, automated

Status: draft for the owner's review, 2026-12-20.

## Why

Same goal as batches 1–3: every release check one Android device can run becomes a Maestro flow, so the hand pass
keeps only what needs a person, a store or a second device, and the flows later run on the iOS Simulator. This batch
takes what needs a plan or pass to end, the daily sweep, the hosted-missions limit and the account rows that need
staging to set up a state the app can't (an account made without the Terms, counting agreements). It needs a few
staging-only test-setup additions in `api/` first; production never has them (the test-setup app is off there, as
today).

## Staging additions (api/, test-setup only, backend first)

1. **End a pass now:** `DELETE subscriptions/test/pass/?in_use=true` (or a new `test-setup/passes/end/`): the user's
   test passes in use get `expires_at = now`, as if their 72 hours ran out; unused ones are left. (Today's DELETE
   removes passes outright, which isn't how a pass ends.)
2. **The hosted-missions limit:** `PATCH test-setup/limits/ {max_hosted_missions}` sets the site setting; the
   existing reset puts it back to 100. Flows that change it put it back in `onFlowComplete`.
3. **The sweep's stamp:** `POST missions/dev/sweep/?grace_days=30` runs the sweep's first half for the user (stamps
   `uncovered_since`, removes nothing), so the ⋯ sheet's warning with its removal date shows; without the parameter
   it stays as today (grace 0, removes).
4. **An account made in the admin:** `test-setup/accounts/` takes `agreed: false` (no Terms agreement recorded).
5. **Counting agreements:** `GET test-setup/agreements/` → how many Terms agreements the user has for the current
   version.

Each gets its test in `api/` (test-setup is staging-only: 404 when `TEST_SETUP` is off), and an action in `api.js`.

## Rows this batch automates (docs/release-checks.md)

Starting and ending a mission; Team; Purchases:
- Lapse: the host's plan ends while the mission runs. Host (device): Team's red card "Stopped: your subscription or
  Op Pass has ended…" with See plans only; renewed, Start sharing appears beside See plans. Member (device, user 2
  hosts): the map turns view only within seconds and Team reads "Stopped: its host's subscription or Op Pass has
  ended…"; the member's live position leaves the server.
- Over the seats: Squad plan, started with a Platoon pass, filled past 9, the pass ends: stopped for everyone; Team
  says "Too many members to start: n, and your plan allows 9…", no Start, See plans.
- Every sharing state, plan ran out; Run tag "Op Pass ran out"; Op Passes on Account, used up; Avatar badge ending.
- Hosted missions limit: limit 2, two hosted, a third refused with "Max shared missions reached…", nothing shared;
  one deleted, the third shares.
- Lapse freeze and warning, one device: synced personal and hosted missions; the plan ends; an edit to each is set
  aside into "<mission> (copy)" with the message; after the stamp, each ⋯ sheet shows its warning with the date;
  resubscribed, the warning goes at once and edits save.
- Dev sweep, this device: the sweep takes the synced personal mission off; this device keeps its own copy and shows
  "… is no longer in the cloud because you're not subscribed. This device kept its own copy…".
- Offline on sweep day: the device offline while the sweep runs; online again, it still makes its copy and notice.
- Keep on this device only, this device: ON DEVICE, no notice; on a mission that was ever shared, the "stays in the
  cloud as a hosted mission" answer.

Accounts and Terms:
- Account made in the admin: an account with no agreement signs in and gets the Terms gate first.
- Agreement recorded once: agreeing twice (two taps, or agree then reopen) records one agreement.
- Sync pass and live connection while behind: after a new Terms version, the app's sync pass and live connection are
  refused until it agrees (server side via `expectTermsNeeded`), and work after.
- Delete account while behind: Delete account works from the gate.
- Email already used, Account deleted row: as their rows say, with the API making the other account.

## Stays by hand

Anything on a second device (B's copy after the sweep, B's notice, Keep on device as B sees it), store renewals and
refunds, and the looks.

## Flows

Numbers follow 87. Setup as before; a flow that changes the limit or publishes Terms restores it in `onFlowComplete`.

**88 Lapse, host and member** · **89 Over the seats and a pass running out** (also plan ran out, Op Pass ran out tag,
used-up pass, badge ending) · **90 Hosted missions limit** · **91 Lapse freeze and warning** · **92 Sweep, online and
offline** · **93 Keep on this device only** · **94 Accounts behind the Terms** (made in the admin, agreement once,
sync pass and live while behind, delete while behind) · **95 Email already used and the deleted row**.

## Left to the builder

Exact waits and names; whether a flow splits further past about 8 minutes; the exact shape of each staging addition,
following test-setup's existing views.
