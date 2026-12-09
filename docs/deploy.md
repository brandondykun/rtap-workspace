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
| PowerSync | a service in the app, at `/powersync` | the same |
| Test grants (`SUBSCRIPTION_TEST_GRANTS`) | off | on |
| Live locations | off until the Privacy update | on |
| Used by | production builds of the app | preview builds of the app |

Each app has its own secrets (Django key, JWT signing key, RevenueCat webhook value): never copy production's into
staging.

**Cost.** Staging off (archived): only its database, about $15/month. Staging on: about $35/month more, charged per
second, so a few hours of testing costs cents (web and live $5 each, Valkey $5, PowerSync $12, per month). App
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
- The script needs `doctl` signed in: `brew install doctl`, then `doctl auth init` with an API token from the
  DigitalOcean console (API > Tokens, read and write).

## First-time setup

Do staging first, then production the same way (production's Postgres cluster already exists, the one `SHOW
wal_level` was checked on: use its name in `app.yaml`).

### 1. Clusters (console: Databases > Create)

- **Staging:** PostgreSQL 17, region NYC (same as the app), the smallest single-node size ($15/month), named
  `rtap-staging-db`.
- **Production:** set `cluster_name` under `databases` in `api/.do/app.yaml` to the existing cluster's name if it
  isn't `rtap-db`. Create a Valkey cluster named `rtap-valkey` (single node is fine to launch).
- On each Postgres cluster, check `SHOW wal_level;` says `logical` (PowerSync needs it; DigitalOcean's default).
- On each Postgres cluster, add PowerSync's storage database (console: the cluster's Users & Databases tab > Add
  database, or `doctl databases db create <cluster-id> powersync_storage`). Name it exactly `powersync_storage`.

### 2. The app

1. In the console, connect DigitalOcean to GitHub (Apps > Create > GitHub) and allow the `rtap-api` repo.
2. Push the branch it deploys from: `git push origin main:staging` (production: `main`).
3. Create it: `doctl apps create --spec .do/staging.yaml` (from `api/`). The first deploy will fail or the
   PowerSync service won't start: the secrets aren't set yet.
4. In the console, open the app > Settings, and set these as **encrypted** values on each component that lists
   them:

   | Secret | Where | Value |
   |---|---|---|
   | `DJANGO_SECRET_KEY` | web, live, migrate, purge job | `python3 -c "import secrets; print(secrets.token_urlsafe(50))"` |
   | `JWT_PRIVATE_KEY` | web, live, migrate, purge job | `openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048` (paste the whole PEM) |
   | `EMAIL_HOST_PASSWORD` | web | a Resend API key (`re_...`, sending access; one per app). Also check `DEFAULT_FROM_EMAIL` is on the domain verified in Resend |
   | `REVENUECAT_API_KEY` | web | RevenueCat secret key (`sk_...`) |
   | `REVENUECAT_WEBHOOK_AUTH` | web | `Bearer <openssl rand -hex 32>` (see step 5) |
   | `PS_DATA_SOURCE_URI` | powersync | the replication user's URI (step 3 below) |

   Use the same `DJANGO_SECRET_KEY` and `JWT_PRIVATE_KEY` on every component of one app, and different ones for
   staging and production.
5. Change `DJANGO_ADMIN_PATH` from `admin/` to something less obvious (keep the trailing slash).
6. Let the database accept the app: the cluster's Settings > Trusted sources > add the app (App Platform usually
   does this when it attaches the cluster).

### 3. PowerSync's replication user

After the first deploy that ran migrations (the tables and the `powersync` publication exist), connect to the
cluster as `doadmin` (console: the cluster's Overview > Connection details > psql) and run:

```sql
CREATE ROLE powersync_role WITH LOGIN PASSWORD '<a long random password>' REPLICATION BYPASSRLS;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO powersync_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO powersync_role;
```

Then set `PS_DATA_SOURCE_URI` on the powersync component to
`postgresql://powersync_role:<password>@<host>:25060/defaultdb` (host and database as in the cluster's connection
details) and redeploy. Run the SQL connected to `defaultdb` (not `powersync_storage`; `\c defaultdb` switches), and
make the password hex (`openssl rand -hex 24`) so it needs no escaping in the URI. DigitalOcean allowed `REPLICATION`
for the new role on staging (PostgreSQL 18, 2026-12-09).

### 4. Check it

```bash
curl https://<app host>/api/v1/health/              # {"status": "ok"}
curl https://<app host>/powersync/probes/liveness   # 200
```

- In the console, create an admin user: the app > Console tab > web > `python manage.py createsuperuser`.
- Sign in from a preview build (step 6), give the account a subscription in the admin (Subscriptions > Add: a tier
  and a length; preview builds have no dev menu, which is development builds only), sync a mission, and check it
  arrives on a second device. A development build pointed at staging (`EXPO_PUBLIC_API_URL` in `map/.env`) has the
  dev menu's test subscriptions too, since staging has `SUBSCRIPTION_TEST_GRANTS` on.
- If sync never finishes its first pass, App Platform may be buffering the stream:
  note it here and we'll look at the connection method.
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

## Changing a spec

The spec files are the record of each app. After editing one, apply it with
`doctl apps update <app-id> --spec .do/<file>.yaml`, then check in the console that the encrypted values are still
set (set any that came back empty). A new env var goes in both specs (see `api/AGENTS.md`).
