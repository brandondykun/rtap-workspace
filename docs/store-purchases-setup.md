# Store purchases: setup (RevenueCat, App Store, Google Play)

Checked against the RevenueCat, Apple and Google docs on 2026-11-30. Menu labels move; when one
differs, look for the nearest match.

How it fits together: the app buys through RevenueCat's SDK, and **the server decides access**.
After a purchase or restore the app asks the server to refresh (`POST /api/v1/subscriptions/refresh/`),
and the server fetches the customer from RevenueCat and mirrors it. The webhook does the same for
changes that happen away from the phone (renewals, refunds, expiry). The RevenueCat customer id
is the user's public ID.

There are three stages. Only stage 1 is needed to keep testing locally.

| Stage | What it gives | Needs a deployed server? |
|---|---|---|
| 1. RevenueCat + Test Store | Buy, restore and share on a development build against the local server | No: the local server calls RevenueCat; nothing calls in |
| 2. App Store + Google Play | Real store sandbox purchases (TestFlight, Play internal testing) | No for buying (refresh works); the webhook needs a public HTTPS URL |
| 3. Production | Live purchases, renewals and refunds arriving by webhook | Yes |

## Product ids (must match `api/subscriptions/store.py`)

| What | App Store product id | Google Play |
|---|---|---|
| Squad monthly / annual | `rtap.squad.monthly`, `rtap.squad.annual` | subscription `rtap.squad`, base plans `monthly`, `annual` |
| Platoon monthly / annual | `rtap.platoon.monthly`, `rtap.platoon.annual` | subscription `rtap.platoon`, base plans `monthly`, `annual` |
| Company monthly / annual | `rtap.company.monthly`, `rtap.company.annual` | subscription `rtap.company`, base plans `monthly`, `annual` |
| Battalion monthly / annual | `rtap.battalion.monthly`, `rtap.battalion.annual` | subscription `rtap.battalion`, base plans `monthly`, `annual` |
| Op Pass Squad / Platoon / Company | `rtap.pass.squad`, `rtap.pass.platoon`, `rtap.pass.company` (Consumable) | one-time products with the same ids |

Product ids can never be reused, even after deleting a product, in either store. Type them
carefully.

Prices (starting values from the plan): Battalion $49.99/mo, $499.99/yr. Set the other tiers'
prices as decided; the app shows whatever the store returns.

## Stage 1: RevenueCat and the Test Store (do this now)

1. **Create the account and project.** Sign up at https://app.revenuecat.com, then create a
   project named `RTAP`. A Test Store is created with every new project.
2. **Create the test products.** In the project's sidebar, go to **Product catalog > Products**
   and pick the **Test Store**. Add all 11 products above, using the App Store ids
   (`rtap.squad.monthly`, …, `rtap.pass.company`):
   - Subscriptions: duration 1 month or 1 year, with a price.
   - Op Passes: a one-time / consumable product, with a price.
   - Id, duration and price can't be edited after saving. To change one, make a new product.
3. **Create the offering.** Go to **Product catalog > Offerings > + New**. Use identifier
   `default` and description "All plans". Mark it as the **current** (default) offering if it
   isn't already. Inside it, use **+ Add package** for each product, with a custom identifier
   equal to the product id without the `rtap.` prefix (`squad.monthly`, …, `pass.company`), and
   attach the Test Store product.
   - Entitlements are **not needed**: the server decides access. Skip them.
4. **Get the keys.**
   - **Test Store public key:** under **Apps and providers > Test configuration** (or **Project
     settings > API keys**), copy the Test Store API key.
   - **Secret key:** under **Project settings > API keys**, click **+ New secret API key** (named
     `rtap-server`, with v1 access if it asks) and copy the `sk_...` value. It's shown once.
5. **Put the keys locally.** These files are git-ignored. Never commit either key.
   - In `map/.env.development.local`, add `EXPO_PUBLIC_REVENUECAT_TEST_KEY=<Test Store key>`.
   - In `api/.env`, add `REVENUECAT_API_KEY=sk_...`. Then run `docker compose up -d web` in
     `api/` so the server picks it up.
6. **Build.** When I tell you the code is ready, make a new development build. The purchases
   library is native, so Metro alone won't load it.

Test Store notes:
- Buying shows RevenueCat's own sheet with Success / Failure / Cancel, not Apple's or Google's.
- A monthly plan renews every 5 minutes and cancels after 5 renewals (about 25 minutes). An
  annual plan renews hourly.
- The Test Store key **crashes any release build on purpose**. The app only uses it in the
  development variant (`APP_VARIANT=development`). Never put it in EAS preview or production
  environments.
- Test Store purchases are mirrored only while `SUBSCRIPTION_TEST_GRANTS` is on, which is
  local development only.

## Stage 2a: App Store Connect (for TestFlight sandbox purchases)

Store products belong to one bundle id. Ours are the production app `com.eratas.rtap` (the
`.dev` and `.preview` variants have no products), so real store purchases are tested on a
TestFlight build of the production variant.

1. **Agreements (Account Holder only):** go to **Business > Agreements** and accept the **Paid
   Apps** agreement. Under **Tax** and **Banking**, finish the forms until their status reads
   *Clear*. RevenueCat says purchases can't be tested until then.
2. **Subscriptions:** open the app, then **Monetization > Subscriptions > +**.
   - Create **one** subscription group, reference name `RTAP plans`. Under the group's
     localization, set the display name `RTAP` and a description.
   - In the group, create the 8 subscriptions (reference name like "Squad Monthly", product id
     from the table). For each, set:
     - **Subscription Duration** (1 month or 1 year)
     - **Subscription Prices**
     - **Availability** (all countries)
     - a localization (display name like "Squad", plus a description)
     - **Review Information**: a screenshot of the paywall (it can be added once the screen
       exists)
   - **Levels** (group > **Edit Order**): Battalion at level 1, then Company, Platoon, Squad.
     Monthly and annual of a tier share a level. Higher level = upgrade.
3. **Op Passes:** go to **Monetization > In-App Purchases > +**, type **Consumable**. Create the
   3 passes, each with a price, a localization ("Op Pass: Squad, 72 hours of sharing for one
   mission") and a review screenshot.
4. **In-App Purchase key** (Account Holder or Admin):
   - In App Store Connect, go to **Users and Access > Integrations > In-App Purchase**, then
     **Generate In-App Purchase Key**. Download the `.p8`; it can only be downloaded once.
     Note the **Issuer ID** shown on that page. If it's missing, create any App Store Connect
     API key once and it appears.
   - In RevenueCat, go to **Apps and providers > + New > App Store**, bundle id
     `com.eratas.rtap`. On its **In-app purchase key configuration** tab, upload the `.p8`,
     enter the Issuer ID, and save. It should read *Valid credentials*.
   - Import the 11 products into this app (**Product catalog > Products > Import**), and attach
     each to the matching package of the `default` offering, alongside the Test Store product.
5. **Server notifications:** in RevenueCat's App Store app, use **Apple Server to Server
   notification settings > Apply in App Store Connect**. This sets Apple's Production and
   Sandbox URLs to RevenueCat's, so refunds reach RevenueCat.
6. **Copy the App Store public key** (`appl_...`) from **Project settings > API keys**. It goes
   in the EAS **production** environment as `EXPO_PUBLIC_REVENUECAT_IOS_KEY` (not preview: preview builds are
   a different app with no products, see `deploy.md` step 6).
   I'll wire it up.
7. **Sandbox testers:** go to **Users and Access > Sandbox > +**. Use an email that has never
   been an Apple Account. On the iPhone, with Developer Mode on, sign in under **Settings >
   Developer > Sandbox Apple Account**. TestFlight purchases are always sandbox (free).
8. **First submission:** the first subscription group, its subscriptions and the first
   consumable must be submitted **with an app version** (**Add for Review** on each, in the
   same submission as the build). Until then they can still be bought in sandbox.

## Stage 2b: Google Play Console

1. **Payments profile:** set up the payments (merchant) profile in Play Console if it asks.
2. **Upload a build with billing:** once the purchases library is in, upload a production-variant
   build (`com.eratas.rtap`) to **Internal testing**. Play only allows creating products after
   a build with the billing permission is uploaded. The library adds that permission.
3. **Subscriptions:** go to **Monetize with Play > Products > Subscriptions > Create
   subscription**. Make 4 of them: ids `rtap.squad`, `rtap.platoon`, `rtap.company`,
   `rtap.battalion`, each with a name and benefits.
   - In each, use **Add base plan** twice: ids `monthly` (auto-renewing, 1 month) and `annual`
     (auto-renewing, 1 year), with prices. Then **Activate**.
   - Leave the grace period on (sharing stays on during grace).
   - On the `monthly` plan's overflow menu, set **Use for deprecated billing methods**.
4. **Op Passes:** go to **Monetize with Play > Products > One-time products > Create one-time
   product**, ids `rtap.pass.squad`, `rtap.pass.platoon`, `rtap.pass.company`. Add a purchase
   option of type **Buy**, set the prices, then **Activate**.
5. **Service account for RevenueCat:**
   - In Google Cloud, enable the **Google Play Android Developer API**, the **Google Play
     Developer Reporting API** and **Pub/Sub**.
   - Create a service account (`revenuecat-service-account`) with the roles **Pub/Sub Editor**
     and **Monitoring Viewer**, and create a **JSON** key for it.
   - In Play Console, go to **Users and permissions > Invite user** and enter the service
     account's email. Add the app, and grant: *View app information and download bulk reports*,
     *View financial data, orders, and cancellation survey responses*, *Manage orders and
     subscriptions* and *Manage store presence*.
   - In RevenueCat, go to **Apps and providers > + New > Play Store**, package
     `com.eratas.rtap`, and upload the JSON. Validation can take up to 36 hours.
   - Then delete your local copy of the JSON.
6. **Real-time notifications:**
   - In RevenueCat's Play app settings, click **Connect to Google** and copy the topic.
   - In Play Console, go to **Monetize with Play > Monetization setup > Real-time developer
     notifications**. Paste the topic, set the content to *Subscriptions, voided purchases, and
     all one-time products*, then **Send test notification**.
7. **Import and attach products** in RevenueCat, as for the App Store. Copy the Play public key
   (`goog_...`) for `EXPO_PUBLIC_REVENUECAT_ANDROID_KEY`, in the EAS **production** environment.
8. **License testers** (Play Console settings, **License testing**): add your Google accounts.
   Their purchases are free test purchases, and monthly plans renew every 5 minutes.

## Stage 3: Production server and webhook

1. Deploy the API (App Platform) and set `REVENUECAT_API_KEY` (the `sk_` key) and
   `REVENUECAT_WEBHOOK_AUTH` (a long random value such as `Bearer <openssl rand -hex 32>`) as
   secrets.
2. In RevenueCat, go to **Integrations > Webhooks > Add new configuration**:
   - URL: `https://<api host>/api/v1/subscriptions/revenuecat/`
   - Authorization header value: exactly the `REVENUECAT_WEBHOOK_AUTH` value
   - Environment: both production and sandbox (App Review buys in sandbox)
   - Apps: all
3. Send a test event from the webhook page. The admin's **Store events** list should show a
   `TEST` event, processed, with "No account matches this customer".
4. Webhooks may need RevenueCat's Pro plan. Without them, purchases still work through the app's
   refresh, but renewals and refunds only show up when the app next refreshes.
5. Publish the Privacy update (pending) and Terms covering purchases before release.
