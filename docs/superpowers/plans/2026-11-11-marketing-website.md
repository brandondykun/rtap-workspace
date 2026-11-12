# RTAP Marketing Website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the RTAP marketing site (landing page plus Privacy, Terms and Support) as a Next.js app in a new local git repo at `rtap/web/`. It must build locally and be ready to import into Vercel.

**Architecture:** Next.js App Router with `src/`. The marketing pages live in the `src/app/(marketing)/` route group with their own layout (nav and footer). A future `(app)` group can be added next to it. All copy and screenshot metadata live in typed content modules under `src/content/`, and the components render from them. Design tokens mirror `map/src/theme/tokens.ts` in one Tailwind v4 `@theme` block. Every page is statically prerendered.

**Tech Stack:** Next.js 16 (current stable), React, TypeScript, Tailwind CSS v4, `next/font/google` (JetBrains Mono, Inter), `next/image`, Vitest with Testing Library (unit tests), Playwright (smoke and layout tests), npm.

**Spec:** `docs/superpowers/specs/2026-11-11-marketing-website-design.md` (umbrella repo). Executors read the spec first: it holds the exact copy for every section, and this plan does not repeat it.

## Global Constraints

- Every path below is relative to `rtap/web/` unless it starts with `rtap/`. `web/` is its own git repo. Never stage `web/` files in the umbrella repo or the reverse.
- **Commit messages: no `Co-Authored-By` or any other trailer** (owner rule; it applies to subagents too). Do not add a git remote.
- Before using any Next.js API, check the installed major version (`npx next --version`) and read the bundled docs or `AGENTS.md` that `create-next-app` generates. Don't rely on memory.
- Copy is taken word for word from the spec's "Page: `/`" section. Wording may be polished, but meaning must not change.
- The app is not live. No visible text anywhere says "Download". The only call to action is `StoreBadge`. Pre-launch it shows "Coming soon on iOS" with no Apple logo, glyph or App Store mark.
- V2 features (cloud sync, shared maps, team positions) are only ever described as coming soon or in development.
- Dark only. Value colors are used only for their meaning: friendly grid/ME `friendly` #7dd3fc, distance `value-distance` #f59e0b, accuracy muted. Affiliation colors are used only for unit symbols.
- Training/simulation wording: footer "Training & simulation only."; Terms "Not for real-world military use or targeting." No disclaimer in the hero.
- Support email: `support@eratas.dev`. Company: `Eratas Software LLC`.
- Respect `prefers-reduced-motion`: no auto-advance and no scroll animations when it is set.
- Before calling any task done, run `npm run lint`, `npm run typecheck` and `npm test`. Add `npm run build` and `npm run e2e` from Task 7 onward.

## Review Focus

1. **Narrow phones (360 px):** no horizontal scrolling on any page. Phone frames, the mono wordmark and grid readouts must not overflow. Owned by Task 7 (`no horizontal overflow` e2e at 360 and 390 px).
2. **Reduced motion:** with `prefers-reduced-motion: reduce`, the feature switcher never auto-advances. Owned by Task 4 (`does not auto-advance with reduced motion`).
3. **Keyboard-only users:** the feature switcher is fully operable with Tab, arrow keys and Enter/Space, and the focus ring is visible. Owned by Task 4 (`arrow keys move selection`).
4. **Crawlers and link previews with no domain configured:** the sitemap, robots file and OG image still use an absolute URL (Vercel production URL, or localhost in dev), never `undefined`. Owned by Task 1 (`siteUrl` tests) and Task 6 (`sitemap lists all pages with absolute URLs`).
5. **The launch switch:** setting `appStoreUrl` turns the badge into a real link and removes "Coming soon" everywhere at once. Owned by Task 1 (`StoreBadge renders a link when appStoreUrl is set`).

---

## File Structure

```
web/
  AGENTS.md, CLAUDE.md            repo instructions (CLAUDE.md = "@AGENTS.md")
  vitest.config.ts, vitest.setup.ts, playwright.config.ts
  e2e/smoke.spec.ts
  public/badges/                  (empty until launch; README says where Apple's badge goes)
  src/
    app/
      layout.tsx                  root: <html>, fonts, globals.css, base metadata
      globals.css                 Tailwind import + @theme tokens
      icon.png, apple-icon.png    from map/assets/images/icon.png
      opengraph-image.tsx         generated OG image
      sitemap.ts, robots.ts
      (marketing)/
        layout.tsx                Nav + main + Footer
        page.tsx                  landing: composes sections
        privacy/page.tsx, terms/page.tsx, support/page.tsx
    config/site.ts                site constants + siteUrl()
    content/screenshots.ts        screenshot imports + alt text
    content/features.ts           feature switcher items
    assets/screenshots/*.png      copied from rtap/screenshots
    assets/logo-mark.png
    components/
      StoreBadge.tsx, PhoneFrame.tsx, Eyebrow.tsx, Section.tsx
      Nav.tsx, Footer.tsx, FeatureSwitcher.tsx
      sections/Hero.tsx, SeeTheGround.tsx, Capabilities.tsx, WhoBuiltIt.tsx,
               LocalFirst.tsx, Roadmap.tsx, ClosingCta.tsx
      legal/Prose.tsx             shared text-page wrapper
    **/*.test.tsx                 tests next to their code
```

---

### Task 1: Scaffold, tokens, site config and StoreBadge

**Files:**
- Create: the `web/` scaffold, `AGENTS.md`, `CLAUDE.md`, `vitest.config.ts`, `vitest.setup.ts`, `src/app/globals.css`, `src/app/layout.tsx`, `src/config/site.ts`, `src/config/site.test.ts`, `src/components/StoreBadge.tsx`, `src/components/StoreBadge.test.tsx`, `public/badges/README.md`

**Interfaces:**
- Produces:
  - `site` (from `@/config/site`): `{ name: 'RTAP'; fullName: 'Realtime Team Awareness Platform'; tagline: 'Locate. Communicate. Dominate.'; description: string; company: 'Eratas Software LLC'; supportEmail: 'support@eratas.dev'; appStoreUrl: string | null }`. `appStoreUrl` is `null` before launch.
  - `siteUrl(env?: Record<string, string | undefined>): URL`, which defaults to `process.env`.
  - `<StoreBadge className?: string />`
  - Tailwind color utilities: `bg`, `surface`, `surface-raised`, `border`, `border-subtle`, `text`, `text-muted`, `accent`, `on-accent`, `friendly`, `hostile`, `neutral`, `unknown`, `value-distance`. For example `bg-surface`, `text-accent`, `border-border`.
  - Font utilities: `font-mono` (JetBrains Mono 500/700) and `font-sans` (Inter).

- [ ] **Step 1: Scaffold**
  - Run `cd rtap && npx create-next-app@latest web --ts --tailwind --eslint --app --src-dir --import-alias "@/*" --use-npm`, then `cd web && git init` if create-next-app didn't already.
  - Add the scripts `typecheck` (`tsc --noEmit`), `test` (`vitest run`) and `e2e` (`playwright test`).
  - Install the dev dependencies `vitest @vitejs/plugin-react jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom vite-tsconfig-paths`.
  - In `vitest.setup.ts`, mock `next/image` as a plain `<img>` that passes through `src` (or `src.src`) and `alt`.

- [ ] **Step 2: Tokens and fonts**
  - In `globals.css`, after `@import "tailwindcss";`, add an `@theme` block with `--color-<name>` for each token listed above. Use the hex values from `map/src/theme/tokens.ts`: bg stone-950 #0c0a09, surface #1c1917, surface-raised #292524, border #44403c, border-subtle #292524, text #fafaf9, text-muted #a8a29e, accent #f59e0b, on-accent #0a0a0a, friendly #7dd3fc, hostile #f87171, neutral #86efac, unknown #fde047, value-distance #f59e0b.
  - Set `body` to `bg-bg text-text font-sans`.
  - Delete the scaffold's light/dark CSS variables.
  - In `layout.tsx`, load the fonts with `next/font/google` and expose them as `--font-mono` and `--font-sans`.

- [ ] **Step 3: Write the failing tests**

```ts
// src/config/site.test.ts
it('uses NEXT_PUBLIC_SITE_URL when set', () =>
  expect(siteUrl({ NEXT_PUBLIC_SITE_URL: 'https://rtap.example' }).href).toBe('https://rtap.example/'));
it('falls back to the Vercel production URL with https', () =>
  expect(siteUrl({ VERCEL_PROJECT_PRODUCTION_URL: 'rtap.vercel.app' }).href).toBe('https://rtap.vercel.app/'));
it('falls back to localhost', () => expect(siteUrl({}).href).toBe('http://localhost:3000/'));
it('is pre-launch', () => expect(site.appStoreUrl).toBeNull());

// src/components/StoreBadge.test.tsx
it('shows Coming soon on iOS with no link and no Apple branding before launch', () => {
  render(<StoreBadge />);
  expect(screen.getByText(/coming soon on ios/i)).toBeInTheDocument();
  expect(screen.queryByRole('link')).toBeNull();
  expect(document.body.textContent).not.toMatch(/|App Store|Download/);
});
it('StoreBadge renders a link when appStoreUrl is set', () => {
  // vi.doMock('@/config/site', ...) with appStoreUrl: 'https://apps.apple.com/app/id1', then dynamically import StoreBadge
  render(<StoreBadge />);
  expect(screen.getByRole('link', { name: /download on the app store/i })).toHaveAttribute('href', 'https://apps.apple.com/app/id1');
  expect(screen.queryByText(/coming soon/i)).toBeNull();
});
```

- [ ] **Step 4: Run `npm test`. Expected: FAIL (modules missing).**

- [ ] **Step 5: Implement `site`, `siteUrl` and `StoreBadge`**
  - Pre-launch badge: a bordered pill (border-border, rounded-lg, mono uppercase label "Coming soon on iOS", small amber dot), with no link.
  - Launched badge: `<a>` to `appStoreUrl` containing `<img src="/badges/app-store.svg" alt="Download on the App Store">`.
  - `public/badges/README.md` says: put Apple's official "Download on the App Store" badge SVG here as `app-store.svg` at launch (from Apple's marketing resources), then set `appStoreUrl`.

- [ ] **Step 6: Write `AGENTS.md`**
  - Cover: the stack and commands; the route groups (`(marketing)` now, `(app)` later); tokens mirroring `map/src/theme/tokens.ts`, to be updated together; the value-color rule (link to `../map/AGENTS.md`); V1/V2 honesty and pre-launch badge rules; the anti-goals from the spec; and future API types generated from the `api/` OpenAPI schema, never hand-written.
  - `CLAUDE.md` contains `@AGENTS.md`.

- [ ] **Step 7: Run `npm test && npm run lint && npm run typecheck`. Expected: all pass.**

- [ ] **Step 8: Commit** `git add -A && git commit -m "chore: scaffold Next.js site with app tokens, site config and store badge"`

---

### Task 2: Assets, screenshot content and PhoneFrame

**Files:**
- Create: `src/assets/screenshots/*.png`, `src/assets/logo-mark.png`, `src/app/icon.png`, `src/app/apple-icon.png`, `src/content/screenshots.ts`, `src/content/screenshots.test.ts`, `src/components/PhoneFrame.tsx`, `src/components/PhoneFrame.test.tsx`

**Interfaces:**
- Produces:
  - `type ScreenshotKey = 'map' | 'threeD' | 'op' | 'unit' | 'quickPlot' | 'measure' | 'polygon' | 'overlays' | 'missions' | 'landing'`
  - `type Screenshot = { src: StaticImageData; alt: string }`
  - `screenshots: Record<ScreenshotKey, Screenshot>`
  - `<PhoneFrame shot={Screenshot} sizes: string; priority?: boolean; className?: string />`

- [ ] **Step 1: Copy the assets**
  - From `rtap/screenshots/`, copy them under these names: `IMG_4080→map.png`, `4084→3d.png`, `4085→op.png`, `4086→unit.png`, `4083→quick-plot.png`, `4082→measure.png`, `4087→polygon.png`, `4088→overlays.png`, `4079→missions.png`, `4077→landing.png`. Leave out 4081.
  - Copy `rtap/map/assets/images/logo-mark.png` to `src/assets/`, and `rtap/map/assets/images/icon.png` to both `src/app/icon.png` and `src/app/apple-icon.png`.

- [ ] **Step 2: Write the failing tests**

```ts
it('has a screenshot with descriptive alt text for every key', () => {
  for (const [key, s] of Object.entries(screenshots)) {
    expect(s.src, key).toBeTruthy();
    expect(s.alt.length, key).toBeGreaterThan(20);
  }
});
it('PhoneFrame renders the screenshot whole with its alt', () => {
  render(<PhoneFrame shot={screenshots.op} sizes="200px" />);
  expect(screen.getByAltText(screenshots.op.alt)).toBeInTheDocument();
});
```

- [ ] **Step 3: Run `npm test`. Expected: FAIL.**

- [ ] **Step 4: Implement**
  - `screenshots.ts` uses static imports. Each alt text says what the screenshot shows, for example: "RTAP OP mode: 3D view from an observation post with hostile units on the hillside and the crosshair on a target".
  - `PhoneFrame` is a CSS phone: `rounded-[2rem]`, a 6 px `surface` border, a 1 px `border` ring and a large dark shadow. It renders `next/image` at full width with height auto and no cropping. It passes `sizes` and `priority` through.

- [ ] **Step 5: Run `npm test && npm run lint && npm run typecheck`. Expected: pass.**

- [ ] **Step 6: Commit** `"feat: add app screenshots, icons and phone frame"`

---

### Task 3: Marketing layout: Nav, Footer, Section primitives

**Files:**
- Create: `src/app/(marketing)/layout.tsx`, `src/app/(marketing)/page.tsx` (placeholder `<h1>`), `src/components/Nav.tsx`, `src/components/Footer.tsx`, `src/components/Eyebrow.tsx`, `src/components/Section.tsx`, `src/components/Nav.test.tsx`, `src/components/Footer.test.tsx`
- Delete: the scaffold's `src/app/page.tsx` and its assets

**Interfaces:**
- Consumes: `site`.
- Produces:
  - `<Eyebrow>{children}</Eyebrow>` renders `◆ ` plus the uppercase children in mono bold amber with wide tracking.
  - `<Section id?: string; className?: string>`: a section with standard padding (64 px vertical desktop, 48 px mobile; a 16 px side gutter on mobile; 1000–1100 px max width) and a top `border-subtle` rule.
  - Section anchor ids: `features`, `3d-op`, `roadmap`.

- [ ] **Step 1: Write the failing tests**

```ts
it('Nav links to the section anchors and support', () => {
  render(<Nav />);
  for (const [name, href] of [['Features', '/#features'], ['3D & OP', '/#3d-op'], ['Roadmap', '/#roadmap'], ['Support', '/support']])
    expect(screen.getAllByRole('link', { name })[0]).toHaveAttribute('href', href);
  expect(screen.getByText('COMING SOON')).toBeInTheDocument();
});
it('Nav menu opens and closes on mobile with an accessible toggle', async () => {
  render(<Nav />);
  const toggle = screen.getByRole('button', { name: /menu/i });
  expect(toggle).toHaveAttribute('aria-expanded', 'false');
  await userEvent.click(toggle);
  expect(toggle).toHaveAttribute('aria-expanded', 'true');
});
it('Footer has the company, training note and legal links', () => {
  render(<Footer />);
  expect(screen.getByText(/Eratas Software LLC/)).toBeInTheDocument();
  expect(screen.getByText(/Training & simulation only\./)).toBeInTheDocument();
  for (const [name, href] of [['Privacy', '/privacy'], ['Terms', '/terms'], ['Support', '/support']])
    expect(screen.getByRole('link', { name })).toHaveAttribute('href', href);
});
```

- [ ] **Step 2: Run `npm test`. Expected: FAIL.**

- [ ] **Step 3: Implement**
  - `Nav` is a client component and sticky, over a glass background (`bg/80` with backdrop blur).
  - Left: the logo mark and "RTAP" in mono bold with wide tracking. Right: an amber mono "COMING SOON" label.
  - Below `md`, the links collapse behind a Menu toggle.
  - The footer row follows the spec.

- [ ] **Step 4: Run `npm test && npm run lint && npm run typecheck`. Expected: pass.**

- [ ] **Step 5: Commit** `"feat: add marketing layout with nav and footer"`

---

### Task 4: FeatureSwitcher

**Files:**
- Create: `src/content/features.ts`, `src/components/FeatureSwitcher.tsx`, `src/components/FeatureSwitcher.test.tsx`

**Interfaces:**
- Consumes: `screenshots`, `ScreenshotKey`, `PhoneFrame`.
- Produces:
  - `type Feature = { id: string; tag: string; title: string; description: string; shot: ScreenshotKey }`
  - `features: Feature[]`: the six items, in the spec's order, with its exact text.
  - `<FeatureSwitcher features: Feature[]; intervalMs?: number />`, where `intervalMs` defaults to 6000.

- [ ] **Step 1: Write the failing tests** (use `vi.useFakeTimers()`; stub `matchMedia`)

```ts
it('shows the first feature and its screenshot', ...)        // first tab aria-selected, its description visible, img alt = screenshots.unit.alt
it('clicking a feature selects it and swaps the screenshot', ...) // click "Quick plot a grid" → img alt = screenshots.quickPlot.alt
it('auto-advances every intervalMs', ...)                     // advanceTimersByTime(6000) → 2nd selected
it('stops auto-advancing after the user interacts', ...)      // click 3rd, advance 20000 → still 3rd
it('does not auto-advance with reduced motion', ...)          // matchMedia('(prefers-reduced-motion: reduce)').matches = true → after 20000 still 1st
it('arrow keys move selection', ...)                          // focus tab 1, {ArrowDown} → tab 2 selected and focused; wraps at ends
```

- [ ] **Step 2: Run `npm test`. Expected: FAIL.**

- [ ] **Step 3: Implement**
  - This is a client component and an ARIA tablist: vertical tabs (`role="tablist"`, `aria-orientation="vertical"`) and one `tabpanel` holding the `PhoneFrame`.
  - Only the selected item shows its description. It gets an amber left bar and a faint amber gradient.
  - Cross-fade between screenshots by layering all the images and changing their opacity, so there's no layout shift. Only the first image is `priority`.
  - Below `md`, it is a horizontal scroll-snap row of cards, each with its full screenshot, tag, title and description. Tabs and auto-advance are off there.

- [ ] **Step 4: Run `npm test && npm run lint && npm run typecheck`. Expected: pass.**

- [ ] **Step 5: Commit** `"feat: add capabilities feature switcher"`

---

### Task 5: Landing page sections

**Files:**
- Create: `src/components/sections/{Hero,SeeTheGround,Capabilities,WhoBuiltIt,LocalFirst,Roadmap,ClosingCta}.tsx`, `src/app/(marketing)/page.test.tsx`
- Modify: `src/app/(marketing)/page.tsx`

**Interfaces:**
- Consumes: `site`, `screenshots`, `PhoneFrame`, `StoreBadge`, `Eyebrow`, `Section`, `FeatureSwitcher`, `features`.

- [ ] **Step 1: Write the failing tests** (render the page component)

```ts
it('renders the hero brand lockup and tagline', ...)   // h1 contains "RTAP"; "Realtime Team Awareness Platform"; "Dominate." has class text-accent
it('renders every section heading from the spec in order', () => {
  const headings = screen.getAllByRole('heading', { level: 2 }).map((h) => h.textContent);
  expect(headings).toEqual([
    'Explore in 3D. Plot from where you stand.',
    'Built for the way units plan and move.',
    'Built by military and geospatial professionals.',
    'Works with no signal. Your data stays on your phone.',
    'Your team, on the same map.',
  ]);
});
it('marks V2 as in development and V1 as at launch', ...) // "V1 · AT LAUNCH", "V2 · IN DEVELOPMENT", "No account needed"
it('never says Download before launch', () => expect(document.body.textContent).not.toMatch(/download/i));
it('has the section anchors the nav links to', ...)     // #features, #3d-op, #roadmap exist
it('shows the badge in the hero and the closing call to action', () =>
  expect(screen.getAllByText(/coming soon on ios/i)).toHaveLength(2));
```

- [ ] **Step 2: Run `npm test`. Expected: FAIL.**

- [ ] **Step 3: Implement each section with the spec's copy and layout.** Notes the spec doesn't pin down:
  - **Hero:** the only `h1` is the wordmark ("RTAP"), and the logo mark image is decorative (`alt=""`). The wordmark scales from about 48 px at 360 px wide to 72 px on desktop. Desktop has two phones (map in front, 3D behind, rotated −4°, at 90% opacity) and an amber radial glow behind them. Mobile stacks the phones under the text and shows only the front one. The map phone is `priority`.
  - **SeeTheGround** (`id="3d-op"`): two columns, each a phone and its text, stacking on mobile. The tags are "3D" and "OP MODE".
  - **Capabilities** (`id="features"`): heading, then `<FeatureSwitcher features={features} />`, then the footnote.
  - **WhoBuiltIt:** heading, one line, and a 2×2 grid of stat tiles.
  - **LocalFirst:** heading, lead text, and three points with an amber left rule.
  - **Roadmap** (`id="roadmap"`): the V1 card has a solid amber border, and the V2 card has a dashed border.
  - **ClosingCta:** the landing phone, the tagline with "Dominate." in amber, and the badge.
  - Fade sections in on scroll with an IntersectionObserver plus a CSS class, or not at all. They must stay visible when reduced motion is on or JavaScript is off.

- [ ] **Step 4: Run `npm test && npm run lint && npm run typecheck`. Expected: pass.**

- [ ] **Step 5: Run `npm run dev`. Compare the page to `rtap/.superpowers/brainstorm/36308-1794455054/content/page-layout-v6.html` at 1280 px and 390 px, and fix obvious differences.**

- [ ] **Step 6: Commit** `"feat: build landing page sections"`

---

### Task 6: Privacy, Terms, Support pages and SEO

**Files:**
- Create: `src/components/legal/Prose.tsx`, `src/app/(marketing)/{privacy,terms,support}/page.tsx`, `src/app/sitemap.ts`, `src/app/robots.ts`, `src/app/opengraph-image.tsx`, `src/app/seo.test.ts`, `src/app/(marketing)/pages.test.tsx`
- Modify: `src/app/layout.tsx` (`metadataBase: siteUrl()`, a title template `%s · RTAP`, a default description, and Open Graph/Twitter fields)

**Interfaces:**
- Consumes: `site`, `siteUrl`.
- Produces: `<Prose title: string; updated: string>{children}</Prose>`. `updated` is an ISO date shown as "Last updated".

- [ ] **Step 1: Check the facts in `map/`** before writing the privacy policy:
  - `map/src/lib/monitoring/sentry.ts`: release builds only; `sendDefaultPii: false`; no replay; no console breadcrumbs; grids and coordinates in messages are redacted; 20% of sessions send performance traces.
  - Mapbox loads the map tiles.
  - Missions, settings and the profile are stored on the device (PowerSync local-only tables and `expo-sqlite/kv-store`).
  - Grep `map/src` for any other network calls, analytics or `fetch(` before claiming there are none.

- [ ] **Step 2: Write the failing tests**

```ts
it('sitemap lists all pages with absolute URLs', () => {
  const urls = sitemap().map((e) => e.url);
  expect(urls).toEqual(['/', '/privacy', '/terms', '/support'].map((p) => new URL(p, siteUrl()).href));
});
it('robots allows all and points at the sitemap', () =>
  expect(robots().sitemap).toBe(new URL('/sitemap.xml', siteUrl()).href));
it('Support has a mailto link to support@eratas.dev', ...)
it('Terms says not for real-world military use or targeting', ...)
it('Privacy names Sentry and Mapbox and says missions stay on the device', ...)
it('Privacy and Terms are marked for owner review', ...) // their <article> has data-review="owner" (remove once the owner signs off)
```

- [ ] **Step 3: Run `npm test`. Expected: FAIL.**

- [ ] **Step 4: Implement the pages**
  - All three pages use `Prose`, a readable column (max width about 68ch) with muted body text and mono `h2` labels.
  - The privacy policy covers only the facts from Step 1.
  - Support has the mailto link and a short FAQ: offline use, where data is stored, what's coming in V2.
  - Each page exports `metadata` with its own title.
  - The OG image is 1200×630 on the bg color: the logo, the "RTAP" wordmark in mono, and the tagline with "Dominate." in amber.

- [ ] **Step 5: Run `npm test && npm run lint && npm run typecheck`. Expected: pass.**

- [ ] **Step 6: Commit** `"feat: add privacy, terms and support pages, sitemap, robots and OG image"`

---

### Task 7: Build, e2e layout checks and visual verification

**Files:**
- Create: `playwright.config.ts` (`webServer: npm run build && npm run start`, port 3000), `e2e/smoke.spec.ts`

- [ ] **Step 1: Write the e2e tests** after running `npm i -D @playwright/test && npx playwright install chromium`.

```ts
for (const path of ['/', '/privacy', '/terms', '/support'])
  for (const width of [360, 390, 1280])
    test(`${path} at ${width}px: loads and has no horizontal overflow`, async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      const res = await page.goto(path);
      expect(res?.status()).toBe(200);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(overflow).toBeLessThanOrEqual(0);
    });
test('every image on / loads', ...)       // all img: naturalWidth > 0 after scrolling to bottom
test('no console errors on /', ...)
test('nav anchors scroll to their sections', ...) // click Roadmap → #roadmap in viewport
```

- [ ] **Step 2: Run `npm run e2e`.** Expected: all pass. Fix any overflow at its source; don't use `overflow-x: hidden` on `body`.

- [ ] **Step 3: Take full-page screenshots at 390 and 1280 px** with Playwright (`page.screenshot({ fullPage: true })`) into the scratchpad. Look at them and fix anything that is broken or clearly off the mockup.

- [ ] **Step 4: Run `npm run lint && npm run typecheck && npm test && npm run build && npm run e2e`.** Expected: all pass, and the build output shows every route as static (○).

- [ ] **Step 5: Commit** `"test: add e2e smoke and layout checks"`

---

### Task 8: Umbrella wiring (umbrella repo)

**Files (in `rtap/`, the umbrella repo):**
- Modify: `.gitignore` (add `/web/` and `.superpowers/`), `AGENTS.md` (repo table row)
- Add: `docs/superpowers/specs/2026-11-11-marketing-website-design.md`, `docs/superpowers/plans/2026-11-11-marketing-website.md`

- [ ] **Step 1: Add the `AGENTS.md` table row:** `` | `web/` | Next.js marketing site (and future web app), deployed on Vercel | `web/AGENTS.md` | ``

- [ ] **Step 2: Verify the ignores.** `cd rtap && git status --short` should list only `.gitignore`, `AGENTS.md`, `docs/`, and `screenshots/`. Leave `screenshots/` unstaged and ask the owner whether to delete it or ignore it.

- [ ] **Step 3: Commit in the umbrella repo** `git add .gitignore AGENTS.md docs && git commit -m "docs: add web repo, marketing site spec and plan"`
