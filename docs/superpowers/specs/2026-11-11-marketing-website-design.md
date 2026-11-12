# RTAP marketing website: design

Date: 2026-11-11
Status: approved by owner to build (2026-11-11)

## Intent

RTAP (Realtime Team Awareness Platform) is an iOS tactical map app that has not shipped yet. It needs a public
website that, within a few seconds of landing, makes a visitor:

1. understand what the app is for (plotting and tracking military-style units on real terrain),
2. want to try it, and
3. trust it. Most of that trust comes from one message: **built by military and geospatial professionals.**

The site is also the home for the pages the App Store requires (privacy policy, support URL) and the start of a
future web version of the app, which is why it is built on Next.js rather than a static-site tool.

## Audience and tone

- **Audience, deliberately vague.** Anyone who wants to plot and track military-type units: active-duty training use and
  milsim/airsoft are obvious groups, but the site never names or targets one. No "for soldiers", no "for airsoft".
- **Tone.** Calm, precise, technical. The style should match the mobile app and may lean a little military. Credibility
  comes from accuracy and restraint (real screenshots, real grid readouts, mono type), not from camo, skulls, fake
  classification stamps or "tactical-bro" copy.
- **Not for real-world combat.** The app is for training and simulation. This appears in the footer
  ("Training & simulation only.") and in full in the Terms page ("Not for real-world military use or targeting.",
  the app's own wording). It does not appear as a disclaimer in the hero.

## Goals

- A sleek, modern, fast single landing page plus Privacy, Terms and Support pages.
- Looks like the mobile app: same palette, same mono readout font, same brand lockup and tagline.
- Showcases what V1 actually does, using the real screenshots, with 3D and OP mode given the most prominence.
- Honest about status: the app is **coming soon** to the App Store; V1 is local-only; V2 adds sync and sharing.
- Satisfies App Store requirements: public privacy policy URL and support URL.
- Laid out so a logged-in web app can later be added to the same Next.js project without restructuring.

## Non-goals (for this version)

- Email signups, waitlists, or any form that collects data. There are none right now.
- Accounts, auth, or any call to the `api/` backend.
- Blog, changelog, docs.
- Android mention (the app is iOS only for now).
- Universal links (`apple-app-site-association`). Not needed yet; the structure must just not block adding it later.
- A custom domain. Vercel's default URL is fine until one is chosen. **My call:** the site's absolute URL (used by
  metadata, Open Graph, sitemap and robots) comes from configuration, using Vercel's production URL when no domain is
  set, so adding a domain later is a settings change only.

## Anti-goals (failure even if it technically works)

- Claiming V2 features (cloud sync, shared maps, team positions) work today.
- A "Download" button or App Store link that implies the app is available before it is.
- A generic SaaS template look, or a costume-military look.
- Using the app's value colors for anything other than their meaning (see Visual system).
- Copy that implies real-world combat or targeting use.

## Decisions made with the owner

- **Framework:** Next.js, deployed on Vercel. Chosen over Astro specifically to keep a full web version of the app possible.
- **Repo:** a new child repo `web/` under the `rtap` umbrella, with its own git history (like `map/` and `api/`).
- **Hero direction:** "Instrument panel" (clean modern product layout, military feel coming from the app itself), plus a
  large map/terrain feature section.
- **Tagline:** "Locate. Communicate. Dominate." with "Dominate." in amber, exactly as in the app's landing screen.
- **Who built it:** only "Built by military and geospatial professionals." No names, branches or bios.
- **Local-first section:** included (copy below).
- **Status:** not on the App Store yet; "Coming soon". V1 = local only. V2 = cloud sync + sharing (both in development).
- **Screenshots:** the owner's real screenshots, shown whole (no partial crops). The ME grid in them does not need hiding.
- **No email signup.** The only call to action is a "Coming soon" badge (see Call-to-action badge).
- **Support contact:** support@eratas.dev.

## Call-to-action badge

Apple doesn't allow home-made App Store badges and has no official "Coming soon" badge, and the Apple logo glyph used
in the mockup only renders on Apple devices. So, **my call:** before launch, the badge is the site's own design, a
bordered pill reading **"Coming soon on iOS"**, with no Apple logo and no App Store mark. It is one component in one
place, with the App Store URL in config. At launch, it switches to Apple's official "Download on the App Store"
badge linking to the listing, with no other page changes. Everywhere this document says "Coming soon to the App
Store" badge, it means this component.

## Page: `/` (landing)

Sections in order. Copy below is the approved mockup copy; small wording polish is fine, meaning changes are not.

### 1. Nav
Logo mark + "RTAP" (mono, bold, wide tracking) left. Links: Features, 3D & OP, Roadmap, Support. Right: small amber
mono "COMING SOON" label (not a button). On mobile, collapse links into a simple menu.

### 2. Hero
- Eyebrow: `◆ TACTICAL MAPPING` (mono bold, amber, wide tracking).
- Logo mark + `RTAP` wordmark, large, mono bold, wide tracking.
- `Realtime Team Awareness Platform` (mono, small, muted).
- `Locate. Communicate. Dominate.` (mono bold; "Dominate." amber).
- Lead: "An offline-first tactical map for plotting units, routes and objectives on real terrain, in 2D, 3D, or from
  the ground. Built by military and geospatial professionals."
- Actions: "Coming soon to the App Store" badge; secondary "See features ↓" anchor link.
- Visual: two phone frames, the satellite map (`IMG_4080`) in front and the 3D view (`IMG_4084`) angled behind.
- Subtle amber radial glow behind the phones.

### 3. See the ground (3D and OP)
- Eyebrow `◆ SEE THE GROUND`. Heading: "Explore in 3D. Plot from where you stand."
- Lead: "A flat map only tells you half the story. Tilt into real terrain to read the hills and valleys, or drop into
  OP mode and see what you'd see from the ground."
- Two columns, each a phone + text:
  - **3D · Explore the terrain** (`IMG_4084`): "Tilt and turn the map to see ridgelines, draws and dead ground, with
    every unit and control measure still in place."
  - **OP MODE · See it from the ground** (`IMG_4085`): "Pick an observation post and set your eye height. Look out
    over the terrain as you'd see it, line up the crosshair on a target, and plot it with its grid, range and direction
    from the OP."

### 4. Capabilities (feature switcher)
- Eyebrow `◆ CAPABILITIES`. Heading: "Built for the way units plan and move."
- Desktop: a list of features on the left; one full, uncropped phone screenshot on the right that changes to match the
  selected feature. The selected item has an amber left bar and shows its description; the others show only their
  title. Auto-advances every few seconds with a cross-fade; stops auto-advancing once the user interacts.
- Mobile: a horizontally swipeable row of full screenshots, each with its title and description.
- Items (tag · title · description · screenshot):
  1. UNITS · Units in MIL-STD-2525C · "Friendly, hostile, neutral and unknown units with real symbology. Tap one for
     its grid, distance, direction and ALT." · `IMG_4086`
  2. QUICK PLOT · Quick plot a grid · "Type in a grid to drop it on the map and check where it is, with its distance and
     direction from you. Save it as a unit or point, or clear it." · `IMG_4083`
  3. MEASURE · Range and direction · "Distance and direction between any two places, in mils or degrees. Tap either
     end to move it." · `IMG_4082`
  4. LINES & AREAS · Lines and areas · "Phase lines, routes, engagement areas and boundaries, with perimeter and area."
     · `IMG_4087`
  5. OVERLAYS · Overlays and layers · "Group items by phase or element, like Enemy, Fires and Friendly, and show only
     what matters right now." · `IMG_4088`
  6. MISSIONS · Missions · "Keep every operation separate and pick up right where you left off." · `IMG_4079`
- Footnote: "Plus GPS averaging, satellite, hybrid and topo maps, and labels on or off."

### 5. Who built it
- Eyebrow `◆ WHO BUILT IT`. Heading: "Built by military and geospatial professionals."
- One line: "The grids, symbols and readouts work the way people trained on them expect."
- Four stat tiles (mono, amber value + muted caption): MGRS / grid reference, 2525C / symbology, MILS / or degrees,
  0 bars / still works.

### 6. Local-first
- Eyebrow `◆ LOCAL-FIRST`. Heading: "Works with no signal. Your data stays on your phone."
- Lead: "Everything you plot is saved on your phone the moment you do it, so the map never waits on a connection. No
  servers to set up, no networking, no IT team."
- Three points with an amber left rule:
  - **No servers to set up**: "Nothing to host, install or maintain."
  - **No networking**: "No radios to pair, no IP addresses, no IT team."
  - **Just your phone's service**: "When sync arrives in V2, it rides the cell signal you already have."

### 7. Roadmap
- Eyebrow `◆ ROADMAP`. Heading: "Your team, on the same map."
- Two cards:
  - **V1 · AT LAUNCH: Local-first** (solid amber border): everything above, saved on your phone; works fully offline;
    no account needed.
  - **V2 · IN DEVELOPMENT: Sync and sharing** (dashed border): cloud sync when you have service; shared maps (plan
    once, the whole team sees it); see your team's positions live.
- No dates.

### 8. Closing call to action
Landing-screen screenshot (`IMG_4077`) in a phone frame beside "Locate. Communicate. **Dominate.**" and the
"Coming soon to the App Store" badge.

### 9. Footer
"© Eratas Software LLC · Training & simulation only." Links: Privacy, Terms, Support.

## Pages: `/privacy`, `/terms`, `/support`

Plain, readable text pages in the site's styling (same nav and footer).

- **Privacy:** draft from what the app actually does. The builder must confirm each claim against `map/` before
  writing it. Expected: missions, map items, settings and location stay on the device; V1 has no account; crash and
  performance reports go to Sentry (check `map/` for what is sent and whether any personal data is scrubbed); map
  tiles are loaded from Mapbox. Contact: support@eratas.dev. Mark the page as needing owner review before launch.
- **Terms:** training and simulation only; not for real-world military use or targeting; provided as is. Eratas Software
  LLC as the operator. Mark as needing owner review.
- **Support:** how to get help: email support@eratas.dev (mailto link). A short FAQ is welcome (offline use,
  where data is stored, what's coming in V2).

## Visual system

Match the mobile app. Source of truth is `map/src/theme/tokens.ts` and `map/AGENTS.md`.

- **Dark only.** Background stone-950 `#0c0a09`; surfaces stone-900 `#1c1917`, raised stone-800 `#292524`;
  borders stone-700 `#44403c`; text stone-50 `#fafaf9`; muted stone-400 `#a8a29e`.
- **Accent:** amber-500 `#f59e0b` is the single highlight (eyebrows, primary actions, active states). Text on amber is
  neutral-950.
- **Value colors** (from `map/AGENTS.md`) wherever the site shows readouts: friendly grids/ME sky-300 `#7dd3fc`;
  other grids white; distance amber; direction white; altitude white and always prefaced ALT; accuracy muted.
  Affiliation colors (hostile red-400, neutral green-300, unknown yellow-300) only for unit symbols.
- **Type:** JetBrains Mono 500/700 for the brand, eyebrows, tags, readouts and the tagline (the app's font). A clean
  sans for body text. Inter is the mockup choice (builder's call to keep or swap for a similar sans).
- **Shapes:** 8 px radius buttons, 12 px radius cards, 1 px stone borders, glass panels (dark translucent + blur) where
  something sits over imagery.
- **Brand assets:** logo mark `map/assets/images/logo-mark.png`; app icon `map/assets/images/icon.png` (favicon,
  Apple touch icon, OG image base). Copy them into `web/`; don't reference across repos at build time.
- **Motion:** subtle (fade/slide on scroll, the feature switcher cross-fade). Respect `prefers-reduced-motion`.
- **Responsive:** must work from 360 px phones up. Hero stacks (text, then phones); 3D/OP columns stack; capabilities
  switcher becomes a swipe row.

The approved mockups are in `.superpowers/brainstorm/36308-1794455054/content/` (latest: `page-layout-v6.html`).
They are a reference for layout and copy, not code to port.

## Screenshots

Source: `rtap/screenshots/` (iPhone, 1179×2556 PNG). Copy the ones used into `web/` (e.g. `public/screenshots/`)
with descriptive names and serve them through `next/image`. `IMG_4081` is not used (near-duplicate of `IMG_4088`).
Show screenshots whole inside a phone frame (CSS frame, no device-photo mockups needed). Every screenshot needs
meaningful alt text.

## Technical constraints

- **Next.js** (current stable, App Router), TypeScript, Tailwind CSS. Use npm (matches `map/`).
- **Rendering:** the marketing pages are fully static (prerendered). No server data, no API calls.
- **Future web app:** keep marketing routes in a route group (e.g. `app/(marketing)/`) with their own layout, so a
  later `app/(app)/` group can have its own layout, auth and data. Put design tokens in one place (Tailwind theme /
  CSS variables) so both groups share them. When the web app arrives, API types must be generated from the `api/`
  OpenAPI schema, never hand-written (umbrella rule); nothing needed now.
- **Tokens:** copy the palette values from `map/src/theme/tokens.ts`; note in `web/AGENTS.md` that they mirror the
  app and must be updated together.
- **SEO:** page titles and descriptions, Open Graph/Twitter card image, `sitemap.xml`, `robots.txt`, favicon and
  Apple touch icon.
- **Accessibility:** semantic headings, alt text, visible focus, keyboard-operable feature switcher, AA contrast
  (muted text on the dark surfaces included).
- **Deploy:** Vercel, Git-connected, preview deploy per PR. The builder runs `git init` in `rtap/web/` and commits
  locally, with **no remote**. The owner creates the GitHub repo, adds the remote and connects it to Vercel. "Done"
  for the builder means it builds locally with `next build` and is ready to import into Vercel with default settings.
- **Checks before done:** lint, typecheck and `next build` pass; pages verified visually at phone and desktop widths.

## Umbrella wiring

- `web/` is its own git repo. Add `/web/` to the umbrella `.gitignore` (like `/map/` and `/api/`) and add
  `.superpowers/` too.
- Add a `web/` row to the repo table in the umbrella `AGENTS.md`.
- Create `web/AGENTS.md` (with `web/CLAUDE.md` pointing at it, as in the other repos): stack, commands, the token
  mirroring rule, the value-color rule, the "coming soon / V1 vs V2 honesty" rule, and the anti-goals above.
- Decide where `rtap/screenshots/` lives long-term (builder's call: once copied into `web/`, ignore or remove the
  umbrella copy, with the owner's OK before deleting).

## Left to the builder

- Exact component breakdown, file layout inside the route group, animation library (or none).
- Body font choice within "clean sans similar to Inter".
- Image sizes/formats, OG image design (brand lockup + tagline on the dark background is the expected look).
- Feature-switcher timing and the mobile swipe implementation.
- FAQ content on the Support page, within what the app actually does.
- Whether to add Vercel Analytics (default: no, since the privacy policy would need to mention it).
