# Agreeing to the Terms and Privacy Policy: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nobody uses RTAP, signed in or not, without agreeing to the current Terms and Privacy Policy; a newly published version brings the prompt back.

**Architecture:** The server works out `needs_terms` for an account and refuses every signed-in request (and the live socket) with `terms_needed` until it agrees through a new endpoint. The app keeps the device's agreed versions in a persisted store, fetches the current documents from the public legal endpoints (falling back to a copy bundled in the build), and shows one full-screen gate over the whole app whenever the device or the account is behind.

**Tech Stack:** Django REST Framework + Channels (`api/`), Expo / React Native, zustand + `expo-sqlite/kv-store`, openapi-fetch, jest + RNTL (`map/`).

**Spec:** `docs/superpowers/specs/2026-12-15-terms-agreement-design.md` (root repo).

## Global Constraints

- Backend first: the `api/` tasks land (one commit each) before the `map/` tasks; `map/` types come from `npm run gen:api`, never hand-written.
- Work on a branch `terms-agreement` in `api/` and in `map/` (both are on `main` now; check before branching). Root-repo docs go on root `main`.
- No `Co-Authored-By` or any other trailer on commits.
- api tests run in the live container: `cd api && docker compose exec -T -e REDIS_URL= live pytest <paths> -q`.
- map tests: `cd map && npx jest <paths>`; finish each map task with `npx tsc --noEmit`.
- Copy says "device", never "phone"; every message says what happened and what to do next.
- With no published version of the Terms or of the Privacy Policy, nothing is asked and nothing is refused (matches sign-up's `terms_unavailable` case and keeps today's tests valid).
- Never lock someone out for lack of signal: the device is only asked about a version it holds the text of (fetched or bundled).
- No flash: the app's normal screens never show for a frame before a needed gate, and the gate never flashes when nothing is needed.

## Review Focus

1. A version published while the person is reading the gate: Agree must refuse (409) and the gate must show the new text, never record the old version as the new one.
2. First launch with no connection: the gate shows from the bundled copy and Agree opens the app.
3. An account behind on a device whose own record is current (the admin-made review account): the gate shows right after sign-in, and Agree calls the server.
4. A background request (sync token, invites refresh) is the first to hit `terms_needed`: the gate must appear without the person doing anything.
5. The gate opening while a native sheet or modal is up, and the Android back button: neither may leave the app usable under or over the gate.

---

## File Structure

**api/**
- Create `accounts/terms.py`: current versions (cached), `needs_terms`, `record_agreement`, the exempt-route rule.
- Modify `accounts/serializers.py`: `needs_terms` on `UserSerializer`; `AgreeTermsSerializer`.
- Create `accounts/views/terms.py`: `AgreeTermsView`. Modify `accounts/urls.py`.
- Modify `accounts/authentication.py`: refuse when behind.
- Modify `accounts/views/auth.py`: sign-up uses `record_agreement`.
- Modify `core/models.py`: `LegalDocument.save` clears the cached current versions.
- Modify `live/protocol.py`, `live/access.py`: `terms_needed` close.
- Tests: `accounts/tests/test_terms.py` (extend), `accounts/tests/test_terms_gate.py` (new), `live/tests/test_consumer.py` (extend).

**map/**
- Create `scripts/fetch-legal.mjs` and `src/features/terms/bundled-legal.json`; add `"fetch:legal"` to `package.json`.
- Create `src/stores/terms.ts` (persisted device record + last fetched documents).
- Create `src/features/terms/terms-state.ts` (pure: what the gate must ask).
- Create `src/features/terms/refresh-legal.ts` and `use-legal-refresh.ts`.
- Create `src/features/terms/markdown-blocks.ts`.
- Create `src/features/terms/agree.ts` (the Agree action), `TermsGate.tsx`, `messages.ts`.
- Modify `src/lib/api/client.ts` (`onTermsNeeded`), `src/features/live/protocol.ts`, `src/features/live/live-socket.ts`, `src/app/_layout.tsx`, `src/stores/account.ts` (registers the handler).

**root:** `docs/release-checks.md`, `docs/deploy.md`.

---

### Task 1: `needs_terms` on the server

**Files:**
- Create: `api/accounts/terms.py`
- Modify: `api/accounts/serializers.py` (`UserSerializer`), `api/accounts/views/auth.py:86-102`, `api/core/models.py:224` (`LegalDocument.save`)
- Test: `api/accounts/tests/test_terms.py`

**Interfaces:**
- Produces:
  - `current_versions() -> tuple[LegalDocument, LegalDocument] | None`: (terms, privacy), the current published of each; None when either has none. Cached in Django's cache under `"legal:current"` for 60 s; `LegalDocument.save` and `.delete` call `cache.delete("legal:current")`.
  - `needs_terms(user) -> bool`: True when `current_versions()` is not None and the user has no `TermsAcceptance` with exactly that terms and privacy pair.
  - `record_agreement(user, terms: LegalDocument, privacy: LegalDocument) -> TermsAcceptance`.
  - `UserSerializer.needs_terms`: read-only boolean (so `/me/`, sign-up and sign-in responses carry it).

- [ ] **Step 1: Write the failing tests** (in `test_terms.py`, reusing its publish helpers)

```python
def test_no_published_documents_needs_nothing(user): assert needs_terms(user) is False
def test_an_account_with_no_agreement_needs_terms(user, published_pair): assert needs_terms(user) is True
def test_agreeing_to_the_current_pair_clears_it(user, published_pair):
    record_agreement(user, *published_pair); assert needs_terms(user) is False
def test_a_new_privacy_version_brings_it_back(user, published_pair):
    record_agreement(user, *published_pair); publish(PRIVACY, date(2027, 1, 1))
    assert needs_terms(user) is True   # also proves the cache was cleared on publish
def test_me_reports_needs_terms(auth_client, published_pair):
    assert auth_client.get(reverse("me")).json()["needs_terms"] is True
def test_sign_up_records_the_pair_and_needs_nothing(api_client, published_pair):
    assert register(api_client).json()["user"]["needs_terms"] is False
```

`published_pair` is a fixture publishing one Terms and one Privacy version and returning (terms, privacy). Task 3 keeps `GET /me/` allowed, so this test stays valid after it.

- [ ] **Step 2: Run, expect FAIL** (`ImportError: needs_terms`)

Run: `cd api && docker compose exec -T -e REDIS_URL= live pytest accounts/tests/test_terms.py -q`

- [ ] **Step 3: Implement** `accounts/terms.py`, the serializer field, the cache clear in `LegalDocument.save`/`delete`, and switch `RegisterView` to `current_versions()` + `record_agreement` (its 503 `terms_unavailable` stays).

- [ ] **Step 4: Run, expect PASS**, then the whole `accounts` and `core` suites.

Run: `cd api && docker compose exec -T -e REDIS_URL= live pytest accounts core -q`

- [ ] **Step 5: Commit** `git commit -m "accounts: needs_terms from the current Terms and Privacy"`

### Task 2: Agreeing from the app

**Files:**
- Create: `api/accounts/views/terms.py`
- Modify: `api/accounts/urls.py`, `api/accounts/serializers.py`
- Test: `api/accounts/tests/test_terms.py`

**Interfaces:**
- Consumes: Task 1's `current_versions`, `record_agreement`.
- Produces: `POST /api/v1/me/agree-terms/`, url name `me-agree-terms`. Body `{"terms": "YYYY-MM-DD", "privacy": "YYYY-MM-DD"}` (the versions the person was shown). Answers:
  - 200 with `UserSerializer` data (`needs_terms` false); agreeing again to the same pair is fine (records nothing new if that pair is already the latest).
  - 409 `terms_changed`, `data: {"terms": "<current>", "privacy": "<current>"}`, detail: "The Terms or Privacy Policy changed while you were reading. Read the new version, then agree."
  - 503 `terms_unavailable` (same detail as sign-up) when none is published.
  - `@extend_schema` tag Account, summary "Agree to the current Terms and Privacy".

- [ ] **Step 1: Write the failing tests**

```python
def test_agree_records_the_current_pair(auth_client, user, published_pair):
    t, p = published_pair
    resp = auth_client.post(reverse("me-agree-terms"), {"terms": str(t.version), "privacy": str(p.version)}, format="json")
    assert resp.status_code == 200 and resp.json()["needs_terms"] is False
    assert user.terms_acceptances.get().terms == t
def test_agree_refuses_a_version_that_is_no_longer_current(auth_client, published_pair):
    t, p = published_pair; publish(TERMS, date(2027, 1, 1))
    resp = auth_client.post(reverse("me-agree-terms"), {"terms": str(t.version), "privacy": str(p.version)}, format="json")
    assert resp.status_code == 409 and resp.json()["code"] == "terms_changed"
    assert resp.json()["data"]["terms"] == "2027-01-01"
def test_agree_with_nothing_published_is_503(auth_client): ...  # code terms_unavailable
def test_agree_twice_keeps_one_row(auth_client, user, published_pair): ...
```

- [ ] **Step 2: Run, expect FAIL** (`NoReverseMatch: me-agree-terms`)
- [ ] **Step 3: Implement** the serializer (two `DateField`s), the view (`IsAuthenticated` only: no `IsEmailConfirmed`), the url.
- [ ] **Step 4: Run, expect PASS** (`pytest accounts/tests/test_terms.py -q`)
- [ ] **Step 5: Commit** `git commit -m "accounts: agree to the current Terms and Privacy"`

### Task 3: Refuse everything else while behind

**Files:**
- Modify: `api/accounts/authentication.py`, `api/accounts/terms.py`
- Test: `api/accounts/tests/test_terms_gate.py`

**Interfaces:**
- Consumes: `needs_terms`.
- Produces: `terms_needed_error() -> ApiError` (`"terms_needed"`, 403, detail "Your account needs to agree to the current Terms and Privacy Policy. Open RTAP and agree to them, then try again."); `ALLOWED_WHILE_BEHIND: set[tuple[str, str | None]]` of (url name, method or None for any):
  `("me", "GET")`, `("me-agree-terms", None)`, `("auth-logout", None)`, `("me-delete", None)`, `("auth-refresh", None)`, `("auth-restore", None)`. The legal endpoints need no entry (they have no authentication). Email confirm/resend and `PATCH /me/` are refused.
- `BearerAuthentication.authenticate`, after the session checks: if `needs_terms(session.user)` and `(request.resolver_match.url_name, request.method)` matches no allowed entry, `raise terms_needed_error()`. (Raising an `APIException` that isn't `AuthenticationFailed` from `authenticate` keeps its 403; check that with the first test.)

- [ ] **Step 1: Write the failing tests** (an account with no agreement and a published pair)

```python
def test_a_behind_account_is_refused_everywhere(auth_client, published_pair):
    resp = auth_client.post(reverse("sync-token"))           # use the real url name from missions/urls.py
    assert resp.status_code == 403 and resp.json()["code"] == "terms_needed"
    assert auth_client.get(reverse("missions-list")).status_code == 403   # likewise the real name
    assert auth_client.patch(reverse("me"), {"preferred_callsign": "X"}, format="json").status_code == 403
def test_a_behind_account_can_still_read_me_agree_sign_out_and_delete(auth_client, published_pair): ...
    # GET me 200; agree 200; then sync-token no longer terms_needed
    # (separate client) logout 2xx; me-delete reaches its own checks (not terms_needed)
def test_an_admin_made_account_is_behind(published_pair):
    User.objects.create_user("review@x.com", PASSWORD)  # then sign in and hit sync-token: terms_needed
def test_nothing_published_refuses_nothing(auth_client): assert auth_client.post(reverse("sync-token")).json().get("code") != "terms_needed"
def test_legal_documents_open_with_a_behind_accounts_header(auth_client, published_pair):
    assert auth_client.get(reverse("legal-current", args=["terms"])).status_code == 200
```

- [ ] **Step 2: Run, expect FAIL** (200/other codes instead of 403 `terms_needed`)

Run: `cd api && docker compose exec -T -e REDIS_URL= live pytest accounts/tests/test_terms_gate.py -q`

- [ ] **Step 3: Implement** in `authentication.py`.
- [ ] **Step 4: Run the gate tests, then the full suite** (`pytest -q`; all pass, since no other test publishes legal documents without agreeing; fix any that do by agreeing in their setup).
- [ ] **Step 5: Commit** `git commit -m "accounts: refuse a signed-in account behind on the Terms"`

### Task 4: Live locations close for a behind account

**Files:**
- Modify: `api/live/protocol.py` (`TERMS_NEEDED = "terms_needed"`, close code `4009`), `api/live/access.py` (`_may_share` refuses first with `Refused(TERMS_NEEDED)` when `needs_terms(user)`; this covers `check` and `recheck`)
- Test: `api/live/tests/test_consumer.py`

- [ ] **Step 1: Write the failing test** `test_a_behind_account_is_closed_with_terms_needed` in the file's existing connect/auth style: published pair, member of a running mission, no agreement → close code 4009, reason `terms_needed`. Plus `test_publishing_a_new_version_closes_an_open_connection_on_recheck`.
- [ ] **Step 2: Run, expect FAIL** (connection granted)
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `pytest live -q`, then the full suite. Expected: PASS.
- [ ] **Step 5: Commit** `git commit -m "live: close with terms_needed while the account is behind"`

### Task 5: App types, bundled copy, and the device record

**Files:**
- Run: `cd map && npm run gen:api` (updates `src/lib/api/schema.d.ts`)
- Create: `map/scripts/fetch-legal.mjs`, `map/src/features/terms/bundled-legal.json`, `map/src/stores/terms.ts`, `map/src/features/terms/terms-state.ts`
- Modify: `map/package.json` (`"fetch:legal": "node scripts/fetch-legal.mjs"`)
- Test: `map/src/features/terms/terms-state.test.ts`, `map/src/stores/terms.test.ts`

**Interfaces:**
- `type LegalDoc = { kind: 'terms' | 'privacy'; version: string; title: string; body: string }`; `type LegalPair = { terms: LegalDoc; privacy: LegalDoc }`; `type Agreed = { terms: string; privacy: string }` (version dates).
- `bundled-legal.json`: `LegalPair | null`. `fetch-legal.mjs <apiBaseUrl>` GETs `/api/v1/legal/terms/` and `/api/v1/legal/privacy/`, writes the pair (only the four fields), fails loudly if either is missing. Generate the committed file from the local API (`http://localhost:8000`) for now; Task 10 adds the release step to regenerate it from production.
- `useTerms` store (zustand `persist`, `expo-sqlite/kv-store`, synchronous hydration exactly like `src/stores/settings.ts`, key `terms`): `{ agreed: Agreed | null; latest: LegalPair | null; setLatest(pair: LegalPair): void; agree(pair: LegalPair): void }`. Device-wide, not per account.
- `currentDocs(latest: LegalPair | null, bundled: LegalPair | null): LegalPair | null`: the newer of the two per kind (by version string), so a stale fetched copy never beats a newer build.
- `deviceBehind(agreed: Agreed | null, current: LegalPair | null): boolean`: false when `current` is null; true when `agreed` is null or either agreed version `<` the current one.
- `type Gate = 'none' | 'first' | 'updated' | 'account'`; `gateFor({ agreed, current, accountNeedsTerms }): Gate`: `first` when `current` and `agreed` is null; `updated` when the device is behind otherwise; `account` when only the account is behind; else `none`.

- [ ] **Step 1: Write the failing tests** for `currentDocs`, `deviceBehind`, `gateFor` (each branch above, including `current === null` → `none` even with `agreed === null`, and account behind + device behind → `updated`), and the store (`agree` stores both versions; persists).
- [ ] **Step 2: Run, expect FAIL** (`Cannot find module './terms-state'`)

Run: `cd map && npx jest src/features/terms src/stores/terms.test.ts`

- [ ] **Step 3: Implement**, run `npm run fetch:legal -- http://localhost:8000` (local API up, documents published) to produce the JSON.
- [ ] **Step 4: Run, expect PASS**; `npx tsc --noEmit` clean.
- [ ] **Step 5: Commit** (in `map/`) `git commit -m "terms: device record, bundled copy, what the gate asks"`

### Task 6: Hearing `terms_needed` from anywhere

**Files:**
- Modify: `map/src/lib/api/client.ts`, `map/src/stores/account.ts`, `map/src/features/live/protocol.ts`, `map/src/features/live/live-socket.ts`
- Test: `map/src/lib/api/client.test.ts`, `map/src/features/live/live-socket.test.ts` (or the file that tests close reasons)

**Interfaces:**
- `onTermsNeeded(handler: (() => void) | null): void` in `client.ts`, same pattern as `onSessionEnded`. In `authFetch`, a 403 whose JSON body has `code === 'terms_needed'` calls the handler (read from `response.clone()`; the response is still returned unchanged).
- The account store registers `markNeedsTerms`: sets `user.needs_terms = true` on the stored user (no request), so the gate shows at once.
- Live: `terms_needed: 4009` in the close codes, in `CloseReason` and `STOP_REASONS`; on that close the socket code calls the same `markNeedsTerms`.

- [ ] **Step 1: Write the failing tests**: `a 403 terms_needed calls the handler and returns the response`; `another 403 does not`; live: `a terms_needed close stops reconnecting and marks the account`.
- [ ] **Step 2: Run, expect FAIL**
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run, expect PASS** (`npx jest src/lib/api src/features/live src/stores`), `npx tsc --noEmit`.
- [ ] **Step 5: Commit** `git commit -m "terms: any terms_needed answer marks the account"`

### Task 7: Fetching the current documents

**Files:**
- Create: `map/src/features/terms/refresh-legal.ts`, `map/src/features/terms/use-legal-refresh.ts`
- Modify: `map/src/app/_layout.tsx` (mount `useLegalRefresh()` next to `useMeRefresh()`)
- Test: `map/src/features/terms/refresh-legal.test.ts`

**Interfaces:**
- `refreshLegal(): Promise<'ok' | 'failed'>`: GETs both kinds through `api` (as `RegisterScreen.useLegalDates` does); only when both answer does it call `useTerms.getState().setLatest(pair)`. Offline, an error or a 404 for either: `'failed'`, store untouched.
- `useLegalRefresh()`: on mount and on every return to `active`, like `use-me-refresh.ts`.

- [ ] **Step 1: Write the failing tests**: both answered → `latest` set; one fails → unchanged and `'failed'`; offline throw → `'failed'`.
- [ ] **Step 2: Run, expect FAIL**
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run, expect PASS**; `npx tsc --noEmit`.
- [ ] **Step 5: Commit** `git commit -m "terms: fetch the current Terms and Privacy on launch and return"`

### Task 8: Reading the documents offline

**Files:**
- Create: `map/src/features/terms/markdown-blocks.ts`
- Test: `map/src/features/terms/markdown-blocks.test.ts`

**Interfaces:**
- `type Block = { kind: 'heading' | 'paragraph' | 'bullet'; text: string }`; `markdownBlocks(body: string): Block[]`. `#`–`###` lines → heading; `- ` / `* ` / `1. ` lines → bullet; blank-line-separated runs → one paragraph (lines joined with a space). Inline: `**x**`/`*x*` → `x`, `[text](url)` → `text (url)`. No new dependency.

- [ ] **Step 1: Write the failing tests** with a sample in the shape of a published Terms body (heading, two paragraphs, a list, a link).
- [ ] **Step 2: Run, expect FAIL**
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run, expect PASS**
- [ ] **Step 5: Commit** `git commit -m "terms: show the Markdown documents as plain blocks"`

### Task 9: The gate

**Files:**
- Create: `map/src/features/terms/messages.ts`, `map/src/features/terms/agree.ts`, `map/src/features/terms/TermsGate.tsx`
- Modify: `map/src/app/_layout.tsx` (render `<TermsGate />` after `<ThemedStack />`, inside `ThemeProvider`)
- Test: `map/src/features/terms/agree.test.ts`, `map/src/features/terms/TermsGate.test.tsx`

**Interfaces:**
- Consumes: Tasks 5–8.
- `agree(gate: Gate, shown: LegalPair): Promise<'ok' | 'changed' | 'offline' | 'failed'>`:
  - signed in and the account is behind (`user.needs_terms`): POST `me-agree-terms` with `shown`'s versions; 200 → `setUser(data)` and `useTerms.agree(shown)` → `'ok'`; 409 `terms_changed` → `await refreshLegal()` → `'changed'`; network failure → `'offline'`; anything else → `'failed'`.
  - otherwise: `useTerms.agree(shown)` → `'ok'` (no request; works offline).
- `TermsGate`: computes `gateFor` from `useTerms`, `currentDocs(latest, bundled)` and `useAccount(s => s.user?.needs_terms === true)`. `none` → renders nothing. Otherwise an absolutely positioned full-screen view over the stack, built from the account screens' `AuthScreen` (no back), which:
  - on opening, closes any open sheet or modal (`if (router.canDismiss()) router.dismissAll()`), and holds the Android back button (`BackHandler` returns true) while open;
  - is hidden (renders nothing) while the path is `/account/delete`, so Delete account works from it;
  - lists the two documents (title, "Updated <version>"); tapping one shows its `markdownBlocks` in a scroll view with a "Back" to the list;
  - **AGREE** (`AuthButton`) runs `agree`; `'changed'` and `'offline'` and `'failed'` show the messages below under the button;
  - when signed in, also **SIGN OUT** (`useAccount.signOut`) and a "Delete account" link (`router.push('/account/delete')`).
- `messages.ts` (exact copy):
  - `TITLE = 'Terms and Privacy'`
  - `EYEBROW = { first: 'Before you start', updated: 'Updated', account: 'Your account' }`
  - `SUBTITLE.first = "Read RTAP's Terms and Privacy Policy, then agree to start using the app."`
  - `SUBTITLE.updated = 'The Terms or Privacy Policy changed. Read them, then agree to keep using RTAP.'`
  - `SUBTITLE.account = "Your account hasn't agreed to the current Terms and Privacy Policy. Read them, then agree to keep using it."`
  - `CHANGED = 'The Terms or Privacy Policy changed while you were reading. Read the new version, then agree.'`
  - `OFFLINE = "Couldn't reach RTAP. Check your connection, then tap Agree again."`
  - `FAILED = "Couldn't record your agreement. Try again in a moment."`

- [ ] **Step 1: Write the failing tests**
  - `agree.test.ts`: device-only gate records locally with no request; account gate posts the shown versions and stores the user and the device record; 409 refreshes the documents and returns `'changed'` without touching the device record; offline returns `'offline'`.
  - `TermsGate.test.tsx`:
    - `nothing agreed and documents bundled: the gate shows the first-launch copy` (no network mocked: proves offline first launch);
    - `device current, account needs_terms: the gate shows the account copy and Agree posts`;
    - `nothing published anywhere: no gate`;
    - `agreed and current: renders nothing on the first render` (no flash);
    - `hidden on /account/delete`;
    - `signed out: no Sign out button`;
    - `opening dismisses open modals` (mock `router.canDismiss` true → `dismissAll` called);
    - `changed: the new text and the CHANGED message show`.
- [ ] **Step 2: Run, expect FAIL**

Run: `cd map && npx jest src/features/terms`

- [ ] **Step 3: Implement**, following the account screens' layout and styles (`AuthScreen`, `AuthButton`, `FormError`).
- [ ] **Step 4: Run, expect PASS**; then the whole suite `npx jest` and `npx tsc --noEmit`. Report any failure by name (the known flaky `callsign-notices.test.ts` included).
- [ ] **Step 5: Commit** `git commit -m "terms: the gate over the whole app until the device and account agree"`

### Task 10: Release docs

**Files:**
- Modify (root repo): `docs/release-checks.md`, `docs/deploy.md`

- [ ] **Step 1:** Add to `docs/release-checks.md` the spec's four checks, each with steps and the expected result:
  1. A fresh install with no connection shows the gate from the bundled text, and Agree opens the app.
  2. After a new Privacy version is published in admin, a signed-out device that's online gets the gate. A signed-in device gets it too, and sharing and sync stop until it agrees.
  3. An account made in the admin gets the gate on its first sign-in.
  4. While behind, Sign out and Delete account still work.
- [ ] **Step 2:** Add a release step to `docs/deploy.md`: "When a Terms or Privacy version was published since the last build, run `npm run fetch:legal -- https://<production api>` in `map/` and commit `bundled-legal.json` before building."
- [ ] **Step 3: Commit** (root) `git commit -m "docs: Terms agreement checks and the bundled copy release step"`
