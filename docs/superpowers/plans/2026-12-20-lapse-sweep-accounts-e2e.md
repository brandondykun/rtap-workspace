# Batch 4: lapse, the sweep, limits and account leftovers — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Five staging-only test-setup additions in `api/`, then Maestro flows 88–95 for lapse, the sweep, the
hosted-missions limit and the account rows behind the Terms.

**Architecture:** The additions live in `api/testsetup` (404 unless `TEST_SETUP_ENABLED` and the caller is a listed
test account) and `missions/views/dev.py` (DevOnlyView); each gets an `api.js` action. Flows as in batches 1–3.

**Tech Stack:** Django REST Framework (pytest in the live container), Maestro 2.14, staging API.

**Spec:** `docs/superpowers/specs/2026-12-20-lapse-sweep-accounts-e2e-design.md`

## Global Constraints

- Batches 1–3's constraints hold (OTA=1, two runs per flow, exact words from the app's messages, `onFlowComplete`
  clean-up, no trailers, never print `.env.local`).
- api: backend commits first; the full suite stays green (`docker compose exec web pytest`, blank `REDIS_URL` caveat);
  formatting as the repo's (ruff). Deploy to staging by pushing `main` to `staging` (owner approved 2026-12-20).
- Test-setup never exists in production: every new endpoint 404s with `TEST_SETUP_ENABLED` off (tested).
- A flow that changes the hosted-missions limit or publishes Terms puts it back in `onFlowComplete`.

## Review Focus

- A lapse check passing because the mission was already stopped for another reason (idle): check it was Live first.
- The limit left at 2 after a failed flow, breaking later flows: reset and `onFlowComplete` both restore it.
- "Agreement recorded once" counting before the app's second tap reached the server: wait, then count.
- The sweep's warning date read from a mission the sweep removed instead of stamped.
- Offline-on-sweep-day passing because the copy was made before going offline.

---

### Task 1: Staging additions (api/)
**Files:** `api/testsetup/{views,urls,serializers,services}.py`, `api/missions/views/dev.py`,
`api/testsetup/tests/test_*.py`, `api/missions/tests/test_dev*.py`.
- [ ] Tests first, each failing: `POST test-setup/passes/end/` sets the caller's in-use test passes' `expires_at` to
  now (unused passes untouched) and calls `host_cover_changed`; `PATCH test-setup/limits/ {max_hosted_missions}` sets
  the site setting, and `reset_user` puts it back to `DEFAULT_MAX_HOSTED_MISSIONS`; `POST missions/dev/sweep/?grace_days=30`
  stamps `uncovered_since` and removes nothing (no parameter: as today); `test-setup/accounts/` with `agreed: false`
  records no agreement; `GET test-setup/agreements/` → `{"count": n}` for the current Terms version. Each new
  test-setup endpoint 404s when off.
- [ ] Implement; full suite green; commit `test-setup: end a pass now, the hosted-missions limit, the sweep's stamp,
  an account without the Terms, counting agreements`.

### Task 2: Deploy and api.js
- [ ] Push api `main` and `staging`; wait for the deploy to be ACTIVE. Add `endPass`, `setLimit`, `sweepStamp`
  (`sweep` with GRACE), `freshAccount AGREED`, `agreements` to `map/.maestro/scripts/api.js`; reset restores the limit.

### Tasks 3–10: Flows 88–95 (one task each, per the spec's Flows section)
- [ ] Write; run twice → `[Passed]`; commit `e2e: flow <n>, …`.

### Task 11: Release checks rows
- [ ] Mark the spec's rows Automated with flow numbers; split what stays Hand; commit.
