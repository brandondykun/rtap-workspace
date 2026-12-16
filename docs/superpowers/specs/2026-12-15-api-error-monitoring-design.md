# Error monitoring for the API (Sentry): design

Spans `api/` and the root `docs/`. Agreed in the conversation of 2026-12-15.

## Why

The API has no error monitoring. A 500, a failed email, a live-locations failure or a RevenueCat webhook that
breaks is only seen by reading DigitalOcean's logs. The app already reports to Sentry; the server should too, so
the owner is told when something breaks instead of finding out from users.

## Goals

1. Unhandled errors in the API (web, gunicorn) and the live-locations server (live, uvicorn/Channels) reach Sentry.
2. Lines the code already logs with `logger.exception` / `logger.error` reach Sentry as events (the live consumer,
   clean-up hooks, account purge and email failures catch their errors and log them; today they vanish into logs).
3. Each event says which environment (staging / production) and which code version it came from.
4. Off unless a DSN is set: local runs and tests send nothing.

## Non-goals

- Performance monitoring. Traces default to 0 (off); the rate is a setting so it can be turned up later.
- Uptime, database and cache alerts: DigitalOcean's (`docs/deploy.md` step 7) cover those.
- Alert rules in Sentry: the owner sets them in Sentry's console (the doc says which).

## Anti-goals (privacy)

Nothing that identifies a person or says where they are leaves the server, matching the app's Sentry setup
(`map/src/lib/monitoring/redact.ts`, the published Privacy policy's "Crash and performance reports"):

- no default PII (`send_default_pii=False`): no IP address, no user, no cookies;
- no request bodies (positions, passwords and Terms bodies travel in them);
- no stack-frame local variables (they can hold a position, a password or a token);
- request headers cut to an allow-list (no `Authorization`, no cookies, no RevenueCat webhook auth);
- in every message, exception value and breadcrumb: grids and decimal coordinates replaced as the app does
  (`[grid]`, `[coord]`), email addresses (`[email]`) and JWT-like tokens (`[token]`) too.

## Approaches considered

- **Sentry (chosen)** vs DigitalOcean log forwarding to a log service vs Django's `ADMINS` error emails. Sentry
  groups errors, alerts on new ones, ties app and server errors in one account the owner already uses, and has a
  free tier. Log forwarding needs a second service and searching by hand; `ADMINS` emails send whole request
  details (PII) and don't cover the live server or caught-and-logged errors.

## Design

- `sentry-sdk` added to `api/`. Set up once from `config/settings.py`, so the web server, the live server and the
  jobs (migrate, purge) all report.
- Settings (env vars): `SENTRY_DSN` (empty: off), `SENTRY_ENVIRONMENT` (default `development`), `SENTRY_RELEASE`
  (default empty: none), `SENTRY_TRACES_SAMPLE_RATE` (default `0`).
- The live server's websocket side is wrapped in Sentry's ASGI middleware so uncaught errors in a consumer report.
- Noise: `django.security.DisallowedHost` (bots hitting the IP) is not reported. 4xx responses aren't errors and
  never report.
- A management command `sentry_check` sends one test message, so a deploy can be checked from the DigitalOcean
  console.
- Docs: the env vars in both App Platform specs and `.env.example` / `docker-compose.yml`; `docs/deploy.md` says
  how to create the Sentry project, where to set the DSN, the org setting that stops IP storage, the alerts to
  set, and the check.

## Left to the builder

- Where in `core/` the setup lives (named in the plan); test mechanics for capturing events.

## Owner steps outside the code

- Create the Sentry project (`rtap-api`, Django) and paste its DSN into both apps' settings.
- The Privacy policy's "Crash and performance reports" paragraph says release builds of the app report; it should
  say the server reports errors too. That goes into the pending Privacy update (memory: privacy-update-pending),
  not this work.
