# Deploying the API: staging and production

Two App Platform apps from the same repo (`brandondykun/rtap-api`), each with its own database:

| | Production | Staging |
|---|---|---|
| Spec | `api/.do/app.yaml` | `api/.do/staging.yaml` |
| App name | `rtap-api` | `rtap-api-staging` |
| Deploys from | `main` (on push) | `staging` (on push) |
| Runs | always | only when you turn it on (`api/scripts/staging.sh up`) |
| Postgres | managed cluster (`rtap-db`) | managed cluster (`rtap-staging-db`, smallest single node) |
| Valkey (live locations) | managed cluster (`rtap-valkey`) | a container inside the app |
| PowerSync | PowerSync Cloud, Free plan (50 devices online at once) at launch; upgraded in place to Pro ($49/month, 1,000) as the cap nears | PowerSync Cloud, Free plan (50) |
| Test grants (`SUBSCRIPTION_TEST_GRANTS`) | off | on |
| Live locations | off until the Privacy update | on |
| Used by | production builds of the app | preview builds of the app |

Each app has its own secrets (Django key, JWT signing key, RevenueCat webhook value): never copy production's into
staging.

**Cost.** Staging off (archived): only its database, about $15/month. Staging on: about $15/month more, charged per
second, so a few hours of testing costs cents (web, live and Valkey $5 each, per month; PowerSync's Free plan costs
nothing). Production: web and live $5 each, Postgres and Valkey about $15 each, PowerSync nothing on Free (Pro, once
upgraded, $49). App
Platform doesn't charge for archived apps today, but DigitalOcean says it may for apps archived for a long time
(e.g. over 3 months).

## Day to day

```bash
cd api
scripts/staging.sh up        # turn staging on (a new deploy: a few minutes) and print its URL
scripts/staging.sh down      # turn it off
scripts/staging.sh status
```

- **Test a change on staging:** push it to the `staging` branch (`git push origin main:staging`, or a feature
  branch: `git push origin <branch>:staging --force`). Staging deploys it if it's on; if it's off, the next `up`
  deploys it.
- **Release to production:** merge to `main` and push. Production deploys on push; migrations run first.
- **Before building the app for release:** when a Terms or Privacy version was published since the last build, run
  `npm run fetch:legal -- https://<production api>` in `map/` and commit `src/features/terms/bundled-legal.json`
  before building.
- **Errors:** the API's and the live server's show in Sentry's `rtap-api` project (the app's are in `rtap`),
  tagged `staging` or `production` and with the commit they came from. Setup: step 7, "Errors (Sentry)".
- The script needs `doctl` signed in: `brew install doctl`, then `doctl auth init` with an API token from the
  DigitalOcean console (API > Tokens, read and write).

### Terms and Privacy: deploy order and publishing

- **Deploy order.** Deploy the API with the Terms check only together with, or after, an app build or OTA update
  that has the Terms gate. An older app gets `terms_needed` refusals it can't explain and has no Agree to clear them.
- **Publishing a new version.** Don't publish a new Terms or Privacy version (Django admin, Core > Legal documents,
  Publish) until the gated build is widely installed: from then on every account is refused until it agrees, and an
  older app can't agree.
- **Store review.** Before submitting a store build, sign in to the review accounts on a device and tap Agree, or say
  in the review notes that the reviewer taps Agree on the "Terms and Privacy" screen after signing in. An account
  made in the admin starts behind, so a reviewer would otherwise meet the gate unexplained.
- **After publishing.** The server caches the current pair for up to 60 seconds, so for that long it may still serve
  (and accept agreement to) the old pair.

## First-time setup

Do staging first, then production the same way. Staging is set up (2026-12-09); production isn't: none of its
clusters or its app exist yet. Its order, with what can be ready beforehand, is the checklist below.

### Production: getting ready, then the day it goes on

Production costs money from the moment its clusters exist (about $40 a month at launch: Postgres and Valkey about
$15 each, web and live $5 each, PowerSync Free), so it goes on just before the production build. The build itself
only needs the address (already set: `EXPO_PUBLIC_API_URL=https://api.rtap.app` in EAS `production`); the server
must be up before the build for `fetch:legal`, and for TestFlight / Play testing and App Review.

**Beforehand (free):**
- Production's own secrets, kept in a password manager: `DJANGO_SECRET_KEY`, `JWT_PRIVATE_KEY`,
  `REVENUECAT_WEBHOOK_AUTH` (commands in step 2's table), a production Resend API key, RevenueCat's secret key
  (`sk_…`).
- RevenueCat's public app keys in EAS `production` (step 6).
- `api/.env.powersync.production` from `powersync-cloud/production.env.example`, everything but the cluster host,
  `powersync_role`'s password and the instance id.
- Store products, RevenueCat offering, store listing and the location notes, which don't need the server.

**The day (in order):**
1. Clusters: `rtap-db` (Postgres 18, NYC, smallest single node) and `rtap-valkey` (step 1).
2. The app from `api/.do/app.yaml`, its secrets (including `SENTRY_DSN`), `DJANGO_ADMIN_PATH`, the `api.rtap.app`
   CNAME and the database's trusted sources (step 2).
3. `powersync_role`, then the PowerSync instance on the **Free** plan, deployed, and `POWERSYNC_URL` on web (step 3).
4. Checks: health, an admin user, a test email (step 4), and `sentry_check` saying "(production)" (step 7).
5. In production's admin, Site settings > Scaling check devices: **40** while PowerSync is on Free (step 7).
6. RevenueCat webhook (step 5); uptime check and the cluster alerts (step 7).
7. The store review accounts: create them, sign in on a device, tap Agree.
8. In `map/`: `npm run fetch:legal -- https://api.rtap.app`, commit `bundled-legal.json`, then build.

Don't create the PowerSync instance more than a few days before devices use it: a Free instance with no devices
connecting for 7 days is deprovisioned (step 3).

### 1. Clusters (console: Databases > Create)

- **Staging:** PostgreSQL 18 (what staging runs; 17 also works), region NYC (same as the app), the smallest single-node size ($15/month), named
  `rtap-staging-db`.
- **Production:** PostgreSQL 18, region NYC, the smallest single-node size, named `rtap-db` (the `cluster_name`
  under `databases` in `api/.do/app.yaml`), and a Valkey cluster named `rtap-valkey` (single node is fine to
  launch).
- On each Postgres cluster, check `SHOW wal_level;` says `logical` (PowerSync needs it; DigitalOcean's default).

### 2. The app

1. In the console, connect DigitalOcean to GitHub (Apps > Create > GitHub) and allow the `rtap-api` repo.
2. Push the branch it deploys from: `git push origin main:staging` (production: `main`).
3. Create it: `doctl apps create --spec .do/staging.yaml` (from `api/`). The first deploy will fail: the secrets
   aren't set yet.
4. In the console, open the app > Settings, and set these as **encrypted** values on each component that lists
   them:

   | Secret | Where | Value |
   |---|---|---|
   | `DJANGO_SECRET_KEY` | web, live, migrate, purge job | `python3 -c "import secrets; print(secrets.token_urlsafe(50))"` |
   | `JWT_PRIVATE_KEY` | web, live, migrate, purge job | `openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048` (paste the whole PEM) |
   | `EMAIL_HOST_PASSWORD` | web | a Resend API key (`re_...`, sending access; one per app). Also check `DEFAULT_FROM_EMAIL` is on the domain verified in Resend |
   | `REVENUECAT_API_KEY` | web | RevenueCat secret key (`sk_...`) |
   | `REVENUECAT_WEBHOOK_AUTH` | web | `Bearer <openssl rand -hex 32>` (see step 5) |
   | `POWERSYNC_URL` | web | the PowerSync Cloud instance's URL (step 3 below; until then sync is off) |
   | `DJANGO_ADMIN_PATH` | the app (Settings > App-Level Environment Variables) | a hidden path with a trailing slash, different for staging and production, e.g. `python3 -c "import secrets; print('console-' + secrets.token_hex(4) + '/')"`. Every component needs it: a server refuses to start at `admin/` (`api/config/security.py`). Keep it somewhere safe: it's the admin's address |
   | `TEST_SETUP_ACCOUNTS` | web (staging only; production never sets it) | the test accounts' emails, comma-separated, for the Maestro tests |
   | `SENTRY_DSN` | web, live, migrate, purge job | the `rtap-api` Sentry project's DSN (Sentry > Settings > Projects > rtap-api > Client Keys). One project for both apps: `SENTRY_ENVIRONMENT` (set in the spec) tells staging from production. Empty: nothing is reported |

   Staging only, for the Maestro tests: in staging's admin, Site settings, set **Rate mission invite** and **Rate mission join
   request** to `300/hour` (30/hour stops repeat runs: test user 2 sends about 8 invites a run). Production
   keeps the defaults.

   Use the same `DJANGO_SECRET_KEY` and `JWT_PRIVATE_KEY` on every component of one app, and different ones for
   staging and production.
5. Point the domain at the app: the spec sets it (`api.rtap.app`, `staging-api.rtap.app`); the app's Settings >
   Domains shows the CNAME to add at the domain's DNS provider. Until it resolves, the API doesn't answer (it only
   accepts its own domain).
6. Open the admin at `https://<domain>/<DJANGO_ADMIN_PATH>` to check the path works. `/admin/` answers 404.
7. Let the database accept the app: the cluster's Settings > Trusted sources > add the app. Check it's there: once
   the list has any entry, only listed sources can connect.

### 3. PowerSync's replication user

After the first deploy that ran migrations (the tables and the `powersync` publication exist), connect to the
cluster as `doadmin` (console: the cluster's Overview > Connection details > psql) and run:

```sql
CREATE ROLE powersync_role WITH LOGIN PASSWORD '<a long random password>' REPLICATION BYPASSRLS;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO powersync_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO powersync_role;
```

Run it connected to `defaultdb` (`\c defaultdb` switches), and make the password hex (`openssl rand -hex 24`).
DigitalOcean allowed `REPLICATION` for the new role on staging (PostgreSQL 18, 2026-12-09).

Then the PowerSync Cloud instance, one per app: **both start on the Free plan**; production is
upgraded to Pro in the dashboard, in place, when devices online near the Free cap (see step 7). Its config lives in
`api/powersync-cloud/` (`service.yaml`: connection and auth; `sync-config.yaml`: a link to the one in
`api/powersync/`, shared with local development) and is deployed with the PowerSync CLI through
`api/scripts/powersync-cloud.sh staging|production <command>`, which loads that environment's settings and asks
before touching production.

1. **Account and instance.** Sign up at [dashboard.powersync.com](https://dashboard.powersync.com), create a project,
   and in it a new instance (name `rtap-staging` or `rtap-production`, region **US**; Free plan for both).
   Creating the instance is the only step done in the dashboard: everything else is deployed from the repo. Create a
   personal access token there too (account > Access tokens).
2. **Settings.** In `api/`, copy `powersync-cloud/staging.env.example` to `.env.powersync.staging` (git-ignored)
   and fill it in: the token, the instance id (in the instance's URL, `https://<id>.powersync.journeyapps.com`), the
   cluster's public host and port, `powersync_role`'s password, and the path to the cluster's CA certificate
   (the cluster's Overview > Connection details > Download CA certificate; keep it outside the repo).
3. **Trusted sources** (the cluster's Settings > Trusted sources). Careful: a cluster with none accepts any address,
   and adding even one blocks everything not listed. So the list must hold **the app** (choose `rtap-api-staging` /
   `rtap-api` from the App entries; without it the migrate job fails with "server closed the connection
   unexpectedly"), **your own IP** if you use psql from your Mac, and PowerSync Cloud's US addresses: 50.19.5.255, 34.193.39.149, 18.234.18.91, 18.233.128.219, 34.202.251.156 (check the current list in
   PowerSync's docs: Source database > Security and IP filtering).
4. **Deploy:** from `api/`,

   ```bash
   scripts/powersync-cloud.sh staging validate          # config, connection and sync streams
   scripts/powersync-cloud.sh staging deploy            # service config and sync streams
   scripts/powersync-cloud.sh staging status
   ```

   The service config sets the database connection (`verify-full` with the cluster's CA) and client auth (the API's
   JWKS, plus the audience `rtap-sync` that the API's sync passes carry; access tokens, audience `rtap`, can't open
   sync).
5. Set `POWERSYNC_URL` on web (encrypted value) to `https://<instance id>.powersync.journeyapps.com` and redeploy the
   app.

**Changing the sync streams** (`api/powersync/sync-config.yaml`): restart the local service to try it, commit, then
`scripts/powersync-cloud.sh staging deploy sync-config`, check staging, then the same with `production`. Use
`deploy service-config` only for connection or auth changes.

**Replication slots.** PowerSync keeps a logical replication slot on the cluster. A slot nothing reads holds on to
the database's change log (WAL) until the disk fills and writes stop. After moving an existing self-hosted setup to
Cloud, and again if the Free instance has been deprovisioned (below), check from psql as `doadmin`:

```sql
SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS held
FROM pg_replication_slots;
SELECT pg_drop_replication_slot('<slot_name>');   -- for each inactive PowerSync slot
```

Never drop the slot the running instance uses (`active` is true while it replicates). After the move, drop the old
`powersync_storage` database too, if it still exists (`\l` lists them; staging's was already gone). Never touch
`pghoard_local`: it's DigitalOcean's backup slot.

The Free plan deprovisions an instance after 7 days with no client connections or deploys; deploying it again
(`scripts/powersync-cloud.sh staging deploy`) brings it back, replicating from scratch, so devices sync again. Check
for a leftover slot afterwards.

### 4. Check it

```bash
curl https://<app host>/api/v1/health/              # {"status": "ok"}
```

- In the console, create an admin user: the app > Console tab > web > `python manage.py createsuperuser`.
- Sign in from a preview build (step 6), give the account a subscription in the admin (Subscriptions > Add: a tier
  and a length; preview builds have no dev menu, which is development builds only), sync a mission, and check it
  arrives on a second device. A development build pointed at staging (`EXPO_PUBLIC_API_URL` in `map/.env`) has the
  dev menu's test subscriptions too, since staging has `SUBSCRIPTION_TEST_GRANTS` on.
- In the PowerSync dashboard, the instance shows replication running and, once a device syncs, a connected client.
- Check email: the app's Console tab > web > `python manage.py send_test_email <your address>`.

### 5. RevenueCat webhooks

Production only (Integrations > Webhooks > Add new configuration): `https://<production host>/api/v1/subscriptions/revenuecat/`,
environment production and sandbox (App Review and TestFlight buy in sandbox), with production's
`REVENUECAT_WEBHOOK_AUTH`. See `store-purchases-setup.md` (Stage 3) for the test event.

Staging needs no webhook: nothing buys against it (see step 6), so its `REVENUECAT_API_KEY` and
`REVENUECAT_WEBHOOK_AUTH` can stay empty.

### 6. The app's builds (EAS environment variables)

The `preview` build profile uses the EAS `preview` environment; `production` uses `production`
(`map/eas.json`). Set the API address for each (from `map/`):

```bash
eas env:create --environment preview --name EXPO_PUBLIC_API_URL --value https://<staging host> --visibility plaintext
eas env:create --environment production --name EXPO_PUBLIC_API_URL --value https://<production host> --visibility plaintext
```

**Purchases.** Store products belong to the production app (`com.eratas.rtap`); preview builds are a different app
(`com.eratas.rtap.preview`) with no products, so they can't buy and the preview environment gets no RevenueCat key
(Plans says purchases aren't available). On staging, give accounts a plan in the admin instead. Real purchases are
tested in sandbox on a TestFlight / Play internal-testing build of the production app, against production. Set
RevenueCat's public app keys (`appl_…`, `goog_…`, from Project settings > API keys once the store apps are added) in
`production`:

```bash
eas env:create --environment production --name EXPO_PUBLIC_REVENUECAT_IOS_KEY --value appl_… --visibility plaintext
eas env:create --environment production --name EXPO_PUBLIC_REVENUECAT_ANDROID_KEY --value goog_… --visibility plaintext
```

Leave `EXPO_PUBLIC_LIVE_URL` unset in both: live locations are served on the API's own host (`/ws`). A preview
build or update made after this talks to staging; while staging is off it behaves as if the server is down.

### 7. Monitoring (production)

The production spec (`api/.do/app.yaml`) already carries App Platform alerts, emailed to the account: a failed
deploy, a broken domain, and for web and live CPU over 80% or memory over 80% for 10 minutes, or any restart. The
rest is set up once in the consoles:

- **rtap-db** (Databases > rtap-db > Insights > Create alert): CPU over 70% for 10 minutes, memory over 80% for 10
  minutes, and **disk over 75%** (a full disk stops writes).
- **rtap-valkey** (Databases > rtap-valkey > Insights > Create alert): memory over 75%, CPU over 80% for 10 minutes.
- **Uptime** (Monitoring > Uptime > Create check): `https://<api host>/api/v1/health/`, alerts for down (more than
  one region), latency over 2 seconds and SSL certificate expiring within 14 days.

- **Errors (Sentry).** The API reports crashes and the errors it logs (live locations, emails, account purges,
  RevenueCat) to Sentry, without request bodies, users, cookies, IP addresses or code variables, and with grids,
  coordinates, emails and tokens replaced (`api/core/monitoring.py`). Once:
  1. In Sentry (the organisation the app's `rtap` project is in): a project `rtap-api`, platform Django, with Error
     Monitoring only (no Logging, Tracing, Profiling or Metrics).
  2. Organisation settings > Security & Privacy: **Prevent storing of IP addresses** on, and **Data scrubber** on
     with the default scrubbers (a second layer behind the server's own).
  3. Two alerts (Alerts > Create Alert > Issues; project `rtap-api`): **new error**: When "A new issue is created",
     no If filters, Then email; **repeating error**: When nothing ticked, If "Number of events in an issue is more
     than 20 in one hour", Then email, action interval 1 hour. Environment: all, or production once it's live.
  4. Set `SENTRY_DSN` on web, live, migrate and the purge job (step 2's table), for staging and production.
     An app created before these settings were in its spec file doesn't have them (the console runs the app's
     stored spec, not the file): add `SENTRY_ENVIRONMENT` (`staging` / `production`), `SENTRY_RELEASE`
     (`${_self.COMMIT_HASH}`) and `SENTRY_TRACES_SAMPLE_RATE` (`0`) on the same four, run time, not encrypted.
     Without `SENTRY_ENVIRONMENT`, `sentry_check` says "(development)".
  5. Check it after the next deploy: the app > Console on **web** → `python manage.py sentry_check`. "Sentry check
     from staging" (or production) shows in Sentry within a minute. If the event's release reads
     `${_self.COMMIT_HASH}` instead of a commit, remove `SENTRY_RELEASE` from both specs (events still arrive,
     without a version).
  `SENTRY_TRACES_SAMPLE_RATE` (0 in the specs) turns on performance tracing for that share of requests; leave it at 0
  unless you need it (it uses the plan's quota).
- **PowerSync Cloud:** its dashboard's usage page shows peak concurrent clients, data synced and data hosted against
  the plan (Pro: 1,000 clients, 30 GB synced a month, 10 GB hosted; overage is billed at the month's end and there's
  no spending cap yet). Production starts on Free: upgrade it to Pro in the dashboard (in place, nothing to
  redeploy) when peak clients near 50, or when synced or hosted data nears the Free limits the usage page shows.
  Free also deprovisions an instance after 7 days with no devices connecting, so don't create production's more
  than a few days before its first devices use it.

The admin dashboard's Activity row shows **Devices online now** (apps open in the last 20 minutes: one PowerSync
client each). Site settings > Scaling check devices turns that card orange when reached: check PowerSync's usage
page and web and live in DigitalOcean. **While production is on Free, set it to 40** in production's admin (the
default, 800, is for Pro): orange means it's time to upgrade to Pro. After upgrading, set it back to 800 (on Pro:
past 1,000, each 1,000 more costs $30 a month; 3,000 needs the Team plan).

## Changing a spec

The spec files are the record of each app. After editing one, apply it with
`doctl apps update <app-id> --spec .do/<file>.yaml`, then check in the console that the encrypted values are still
set (set any that came back empty). A new env var goes in both specs (see `api/AGENTS.md`).
