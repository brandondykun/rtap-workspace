# API Error Monitoring (Sentry) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Unhandled and logged errors in the API and the live-locations server reach Sentry, tagged by environment and version, with nothing that identifies a person or says where they are.

**Architecture:** `core/monitoring.py` owns the setup (`init_sentry`) and the scrubbing (`before_send`, `before_breadcrumb`, `redact`). `config/settings.py` calls `init_sentry` at its end from four env vars; with no DSN it does nothing. `config/asgi.py` wraps the websocket router in Sentry's ASGI middleware. A `sentry_check` management command proves a deploy reports.

**Tech Stack:** Django 6.1, DRF, Channels 4 (uvicorn), gunicorn, `sentry-sdk` 2.x, pytest + pytest-django, uv, DigitalOcean App Platform.

**Spec:** `docs/superpowers/specs/2026-12-15-api-error-monitoring-design.md`

## Global Constraints

- Off unless `SENTRY_DSN` is set; tests and local runs never send.
- Env vars: `SENTRY_DSN` (default `""`), `SENTRY_ENVIRONMENT` (default `"development"`), `SENTRY_RELEASE` (default `""` → no release), `SENTRY_TRACES_SAMPLE_RATE` (default `"0"`).
- `sentry_sdk.init` options fixed: `send_default_pii=False`, `include_local_variables=False`, `max_request_body_size="never"`, `before_send=before_send`, `before_breadcrumb=before_breadcrumb`.
- `django.security.DisallowedHost` is ignored (`sentry_sdk.integrations.logging.ignore_logger`).
- Redaction markers, exactly: `[grid]`, `[coord]`, `[email]`, `[token]`. Grid and coordinate patterns match the app's (`map/src/lib/monitoring/redact.ts`):
  - MGRS: `\b\d{1,2}\s?[C-HJ-NP-X]\s?[A-HJ-NP-Z]{2}(?:\s?\d{1,10})?(?:\s\d{1,5})?\b`, case-insensitive
  - decimal coordinate: `-?\b\d{1,3}\.\d{4,}\b`
- Request headers kept (allow-list, case-insensitive): `User-Agent`, `Content-Type`, `Content-Length`, `Accept`, `Host`. Everything else dropped.
- A new env var goes in `config/settings.py`, `.env.example`, `docker-compose.yml`, `.do/app.yaml` and `.do/staging.yaml` together (`api/AGENTS.md`).
- api tests run in the container: `docker compose exec -T -e REDIS_URL= live pytest …`, one run at a time. Known pre-existing failure: `accounts/tests/test_me.py::test_me_reports_live_locations_setting`.
- Commits: no Co-Authored-By or other trailers. Don't push.

## Review Focus

1. A position inside an exception message (e.g. `ValueError: bad lat 38.8977123`) or a log line: replaced before sending, in the exception value, the log message and its formatted params.
2. An `Authorization: Bearer eyJ…` or RevenueCat webhook header on a failing request: absent from the event.
3. An event with no `request`, no `exception` or no `breadcrumbs` (a plain `capture_message`, a job): `before_send` returns it unchanged in shape, never raises.
4. `SENTRY_TRACES_SAMPLE_RATE` empty or not a number in the console: settings still load (treated as 0), the app still starts.
5. Bots hitting the bare IP (`DisallowedHost`): no event.

Each is pinned by a test in Task 1 or Task 2.

---

### Task 1: Scrubbing (`core/monitoring.py`)

**Files:**
- Create: `api/core/monitoring.py`
- Test: `api/core/tests/test_monitoring.py`

**Interfaces:**
- Produces:
  - `redact(text: str) -> str`: grids → `[grid]`, decimal coordinates → `[coord]`, emails → `[email]`, JWT-like tokens (`eyJ[\w-]+\.[\w-]+\.[\w-]*`) → `[token]`.
  - `before_send(event: dict, hint: dict) -> dict`: returns the scrubbed event (never `None`).
  - `before_breadcrumb(crumb: dict, hint: dict) -> dict`: `message` and string values of `data` redacted.

`before_send` does, each only when the key is present:
- `event["request"]`: delete `data`, `cookies`, `env`; `headers` cut to the allow-list; `query_string` and `url` redacted.
- delete `event["user"]`.
- `event["exception"]["values"][*]["value"]` redacted.
- `event["logentry"]["message"]`, `["formatted"]` and each string in `["params"]` redacted; `event["message"]` redacted.
- `event["breadcrumbs"]["values"][*]` through `before_breadcrumb`.

- [ ] **Step 1: Write the failing tests** in `api/core/tests/test_monitoring.py` (plain functions; no database):

```python
from core.monitoring import before_breadcrumb, before_send, redact

def test_redact_grids_coordinates_emails_and_tokens():
    assert redact("at 18S UJ 23480 06470 now") == "at [grid] now"
    assert redact("lat 38.8977123, lng -77.0365298") == "lat [coord], lng [coord]"
    assert redact("for viper1@ridgeline.team") == "for [email]"
    assert redact("token eyJhbGciOi.eyJzdWIiOi.sig-part") == "token [token]"
    assert redact("took 1.5 s, version 2.3") == "took 1.5 s, version 2.3"

def test_before_send_drops_body_user_cookies_and_unlisted_headers():
    event = {
        "request": {
            "url": "https://api/x?email=a@b.co",
            "query_string": "email=a@b.co",
            "data": {"lat": 38.8977123},
            "cookies": {"s": "1"},
            "env": {"REMOTE_ADDR": "1.2.3.4"},
            "headers": {"Authorization": "Bearer eyJa.eyJb.c", "X-Revenuecat-Auth": "x", "User-Agent": "RTAP/1", "Content-Type": "application/json"},
        },
        "user": {"id": "u1", "ip_address": "1.2.3.4"},
    }
    out = before_send(event, {})
    assert "data" not in out["request"] and "cookies" not in out["request"] and "env" not in out["request"]
    assert out["request"]["headers"] == {"User-Agent": "RTAP/1", "Content-Type": "application/json"}
    assert out["request"]["query_string"] == "email=[email]"
    assert "user" not in out

def test_before_send_redacts_exception_values_log_messages_and_breadcrumbs():
    event = {
        "exception": {"values": [{"type": "ValueError", "value": "bad lat 38.8977123"}]},
        "logentry": {"message": "Failed for %s", "params": ["viper1@ridgeline.team"], "formatted": "Failed for viper1@ridgeline.team"},
        "message": "at 18S UJ 23480 06470",
        "breadcrumbs": {"values": [{"message": "moved to 38.8977123", "data": {"to": "a@b.co", "n": 3}}]},
    }
    out = before_send(event, {})
    assert out["exception"]["values"][0]["value"] == "bad lat [coord]"
    assert out["logentry"] == {"message": "Failed for %s", "params": ["[email]"], "formatted": "Failed for [email]"}
    assert out["message"] == "at [grid]"
    assert out["breadcrumbs"]["values"][0] == {"message": "moved to [coord]", "data": {"to": "[email]", "n": 3}}

def test_before_send_leaves_a_bare_event_alone():
    assert before_send({"level": "info", "message": "Sentry check"}, {}) == {"level": "info", "message": "Sentry check"}
    assert before_send({}, {}) == {}

def test_before_breadcrumb_redacts_message_and_data():
    assert before_breadcrumb({"message": "a@b.co", "data": {"q": "38.8977123"}}, {}) == {"message": "[email]", "data": {"q": "[coord]"}}
```

- [ ] **Step 2: Run them to see them fail**

Run: `docker compose exec -T -e REDIS_URL= live pytest core/tests/test_monitoring.py -q`
Expected: FAIL, `ModuleNotFoundError: No module named 'core.monitoring'` (or import error).

- [ ] **Step 3: Implement `redact`, `before_send`, `before_breadcrumb` in `api/core/monitoring.py`** with the patterns and allow-list from Global Constraints. Order in `redact`: tokens, emails, grids, coordinates (so a token's digits aren't read as coordinates). The module imports nothing from `sentry_sdk` yet.

- [ ] **Step 4: Run them to see them pass**

Run: `docker compose exec -T -e REDIS_URL= live pytest core/tests/test_monitoring.py -q`
Expected: 5 passed.

- [ ] **Step 5: Commit** (in `api/`)

```bash
git add core/monitoring.py core/tests/test_monitoring.py
git commit -m "monitoring: scrub events for Sentry (no bodies, users, cookies, unlisted headers; grids, coordinates, emails, tokens redacted)"
```

---

### Task 2: Set up Sentry from settings; the live server's websockets; the check command

**Files:**
- Modify: `api/pyproject.toml`, `api/uv.lock` (via `uv add sentry-sdk`)
- Modify: `api/core/monitoring.py` (add `init_sentry`, `traces_rate`)
- Modify: `api/config/settings.py` (end of file, after `LOGGING`)
- Modify: `api/config/asgi.py`
- Create: `api/core/management/commands/sentry_check.py` (create `management/` and `commands/` with `__init__.py` if missing)
- Test: `api/core/tests/test_monitoring.py`, `api/core/tests/test_sentry_check.py`

**Interfaces:**
- Consumes: `before_send`, `before_breadcrumb` (Task 1).
- Produces:
  - `traces_rate(raw: str) -> float`: `float(raw)` clamped to 0–1; empty or not a number → `0.0`.
  - `init_sentry(dsn: str, environment: str, release: str, traces_sample_rate: float) -> bool`: `False` and no init when `dsn` is empty; otherwise calls `sentry_sdk.init` with the fixed options from Global Constraints plus `environment`, `release or None`, `traces_sample_rate`, calls `ignore_logger("django.security.DisallowedHost")`, returns `True`.
  - settings: `SENTRY_DSN`, `SENTRY_ENVIRONMENT`, `SENTRY_RELEASE`, `SENTRY_TRACES_SAMPLE_RATE` (float via `traces_rate`), then `init_sentry(...)`.
  - `python manage.py sentry_check`: when Sentry is active, `capture_message(f"Sentry check from {SENTRY_ENVIRONMENT}")`, `flush(timeout=5)`, prints `Sent a check event to Sentry (<environment>).`; when not, prints `Sentry is off: set SENTRY_DSN.` and exits with status 1 (`CommandError`).

- [ ] **Step 1: Add the dependency and rebuild the container**

Run (in `api/`): `uv add sentry-sdk` then `docker compose up -d --build live web`
Expected: `uv.lock` gains `sentry-sdk`; `docker compose exec -T live python -c "import sentry_sdk; print(sentry_sdk.VERSION)"` prints a 2.x version.

- [ ] **Step 2: Write the failing tests**

In `core/tests/test_monitoring.py`, a fixture `sentry_events` that calls `init_sentry("https://public@example.invalid/1", "test", "abc123", 0.0)` with a capturing transport (pass `transport=` through a keyword-only test hook, or patch `sentry_sdk.init` to add one; the implementer picks), yields the list of captured events, and afterwards restores an inactive client (`sentry_sdk.init()` with no DSN, or the SDK's documented reset). Tests:

```python
def test_init_without_dsn_does_nothing():
    assert init_sentry("", "test", "", 0.0) is False
    assert not sentry_sdk.get_client().is_active()

def test_init_sets_the_fixed_privacy_options(sentry_events):
    opts = sentry_sdk.get_client().options
    assert opts["send_default_pii"] is False
    assert opts["include_local_variables"] is False
    assert opts["max_request_body_size"] == "never"
    assert opts["environment"] == "test" and opts["release"] == "abc123"
    assert opts["traces_sample_rate"] == 0.0

@pytest.mark.parametrize("raw, rate", [("", 0.0), ("abc", 0.0), ("0.2", 0.2), ("5", 1.0), ("-1", 0.0)])
def test_traces_rate(raw, rate):
    assert traces_rate(raw) == rate

@pytest.mark.django_db
def test_a_500_reports_scrubbed(sentry_events, client, settings):
    # A view that raises with a position in its message; mount it with a test urlconf (settings.ROOT_URLCONF)
    # or override an existing view to raise. Request it with an Authorization header and a JSON body.
    ...
    event = sentry_events[-1]
    assert event["exception"]["values"][-1]["value"] == "bad lat [coord]"
    assert "Authorization" not in event["request"].get("headers", {})
    assert "data" not in event["request"]
    assert "user" not in event
    assert all("vars" not in f for f in event["exception"]["values"][-1]["stacktrace"]["frames"])

def test_a_logged_exception_reports(sentry_events):
    try:
        raise RuntimeError("purge failed for viper1@ridgeline.team")
    except RuntimeError:
        logging.getLogger("accounts").exception("Failed to purge account %s.", "u1")
    assert sentry_events[-1]["exception"]["values"][-1]["value"] == "purge failed for [email]"

def test_disallowed_host_is_not_reported(sentry_events):
    logging.getLogger("django.security.DisallowedHost").error("Invalid HTTP_HOST header: '1.2.3.4'")
    assert sentry_events == []
```

In `core/tests/test_sentry_check.py`:

```python
def test_sentry_check_off_without_dsn():
    with pytest.raises(CommandError, match="Sentry is off: set SENTRY_DSN."):
        call_command("sentry_check")

def test_sentry_check_sends_one_message(sentry_events, capsys):  # share the fixture via core/tests/conftest.py
    call_command("sentry_check")
    assert sentry_events[-1]["message"] == "Sentry check from test"
    assert "Sent a check event to Sentry (test)." in capsys.readouterr().out
```

Move `sentry_events` to `core/tests/conftest.py` so both files use it. `sentry_check` reads the environment from the active client's options, so it says `test` here.

- [ ] **Step 3: Run them to see them fail**

Run: `docker compose exec -T -e REDIS_URL= live pytest core/tests/test_monitoring.py core/tests/test_sentry_check.py -q`
Expected: FAIL on `ImportError: cannot import name 'init_sentry'` / unknown command `sentry_check`.

- [ ] **Step 4: Implement `traces_rate` and `init_sentry`, the settings block, the command, and the ASGI wrap**

- `config/settings.py`, after `LOGGING`: read the four env vars per Global Constraints, then `init_sentry(SENTRY_DSN, SENTRY_ENVIRONMENT, SENTRY_RELEASE, SENTRY_TRACES_SAMPLE_RATE)`. The test settings (pytest-env / CI) leave `SENTRY_DSN` unset; check `pyproject.toml`'s `[tool.pytest.ini_options]` env and add `SENTRY_DSN=` there so a developer's shell DSN can't leak into tests.
- `config/asgi.py`: wrap the websocket router: `"websocket": SentryAsgiMiddleware(URLRouter(websocket_urlpatterns))` (`from sentry_sdk.integrations.asgi import SentryAsgiMiddleware`). With Sentry off the middleware passes through.

- [ ] **Step 5: Run them to see them pass, then the whole suite**

Run: `docker compose exec -T -e REDIS_URL= live pytest core/tests -q`
Expected: all pass.
Run: `docker compose exec -T -e REDIS_URL= live pytest -q -p no:cacheprovider`
Expected: all pass except the known `test_me_reports_live_locations_setting`. `live/` tests still pass with the ASGI wrap.

- [ ] **Step 6: Commit** (in `api/`)

```bash
git add pyproject.toml uv.lock core config
git commit -m "monitoring: report API and live-server errors to Sentry when SENTRY_DSN is set; sentry_check command"
```

---

### Task 3: Env vars in every place; deploy docs

**Files:**
- Modify: `api/.env.example`, `api/docker-compose.yml`, `api/.do/app.yaml`, `api/.do/staging.yaml`
- Modify: `docs/deploy.md` (root repo)

**Interfaces:**
- Consumes: the four env var names (Task 2).

- [ ] **Step 1: Local files.** `.env.example`: `SENTRY_DSN=` (empty, with a comment: "Empty: errors aren't reported. Staging and production set it in DigitalOcean."). `docker-compose.yml`: pass `SENTRY_DSN: ${SENTRY_DSN:-}` to the services that run Django (match how other optional vars are passed).

- [ ] **Step 2: Both App Platform specs.** On **web, live, migrate and purge-deleted-accounts** (staging has no purge job if absent; match what each spec has):
  - `SENTRY_DSN`: `type: SECRET`, no value (set in the console).
  - `SENTRY_ENVIRONMENT`: `staging` in `staging.yaml`, `production` in `app.yaml`.
  - `SENTRY_RELEASE`: `${_self.COMMIT_HASH}` (App Platform's bindable variable for the deployed commit).
  - `SENTRY_TRACES_SAMPLE_RATE`: `"0"`.
  Validate both: `doctl apps spec validate .do/app.yaml` and `.do/staging.yaml` (if `doctl` isn't available, `python -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))"` on each).

- [ ] **Step 3: `docs/deploy.md`.**
  - Step 2's secrets table: a row `SENTRY_DSN` | web, live, migrate, purge job | the `rtap-api` Sentry project's DSN (Settings > Client Keys); one project, the environment tells staging from production.
  - A new subsection in step 7 (Monitoring), "Errors (Sentry)":
    1. In Sentry (the organisation the app's `rtap` project is in): create a project `rtap-api`, platform Django.
    2. Organisation settings > Security & Privacy: **Prevent storing of IP addresses** on, and **Data scrubber** on with default scrubbers (a second layer behind the server's own).
    3. Alerts (project `rtap-api`): "A new issue is created" (environment production) → email; "Number of events in an issue > 20 in 1 hour" (production) → email.
    4. After deploying with the DSN set, check it: App Platform > the app > Console on **web** → `python manage.py sentry_check`. The message "Sentry check from staging" (or production) shows in Sentry within a minute. If `release` shows as the literal `${_self.COMMIT_HASH}`, remove `SENTRY_RELEASE` from the specs (events still report, without a version).
  - Under "Day to day", one line: errors in the API show in Sentry's `rtap-api` project; the app's are in `rtap`.

- [ ] **Step 4: Commit each repo.**

```bash
# api/
git add .env.example docker-compose.yml .do/app.yaml .do/staging.yaml
git commit -m "monitoring: SENTRY_* env vars for local, staging and production"
# root repo
git add docs/deploy.md
git commit -m "docs: Sentry for the API (project, privacy settings, alerts, deploy check)"
```

---

## After the code (owner)

- Create the `rtap-api` project, set the org privacy settings, paste the DSN into both apps (Task 3's doc).
- Deploy to staging, run `sentry_check`, confirm the event and its environment and release.
- Privacy update (pending): the "Crash and performance reports" paragraph should say the server also reports errors to Sentry, with the same protections.
