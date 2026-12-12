RTAP is a field map app for small teams: MGRS grids, a crosshair, points and lines, and shared missions. It is used outdoors, often in gloves and bright light, so everything is dark, high-contrast and legible at a glance. The code in `map/` is the source of truth. This system mirrors it, and its components are static web renditions of the React Native ones.

## Designing a screen

- Phone artboards are 390 × 844 (`phone-width`, `phone-height`). Don't draw a fake status bar. Leave the top 59 pt and bottom 34 pt for the system bars.
- There are three kinds of screen. Pick the right one first:
  - **The map**, the home screen: the map fills the screen, with the Toolbar at the top, the ReadoutDock at the bottom, the crosshair in the centre, and MapCards and map buttons floating on `surface-glass`. While the user places something by tapping (a unit, a point, a line, a measure), the amber-outlined MapHintBar shows what to tap with CTR and Cancel / Undo; every tap mode uses it. Menus open in the MapPanel: a bottom sheet in portrait (opening at 42% of the screen), a left drawer in landscape. It is `surface` with a 16 pt hide rail and a MenuHeader pinned at its top, and the map, toolbar and readouts stay visible around it. Most map designs include it; see MapPanel for the full layout.
  - **A form sheet**: every sheet is a FormSheet (a native form-sheet route), never a hand-built modal. Every sheet follows one of five patterns: a form (FormSheet), an actions list (SheetActions), a code display (SheetQr), a picker (SheetChoices) or a confirm (SheetPoints). FormSheet lists which of the app's sheets use which pattern.
  - **The Missions list** (MissionsScreen, MissionCard): the home before a mission opens. It starts with MissionsAccount (the callsign chip or NOT SIGNED IN pill, ☰, and the account details or sign-in prompt that fold under them), never a bare RTAP row. In landscape the account area is a column on the left that folds to a rail (MissionsLandscape). Missions has the topographic Backdrop too: behind the whole screen in portrait, and behind the account column only in landscape.
  - **A full page** (account, Team, About): PageChrome, with the RTAP top bar, an amber ◆ eyebrow and a mono title over the topographic Backdrop (the exported grid-and-contour art in `assets/Backdrop/`, placed full-bleed; never behind the map, a panel or a sheet). The Missions list is the other screen that shows it.
- Load `tokens.css` and `components/bundle.css`, and build from the `rt-` classes in the component previews instead of restyling by hand.
- Choosing a button or a tag: the **Buttons** and **TagsBadges** cards say which one belongs where. Don't make a new style; if none fits, say so in a note.
- Recurring parts have their own cards: Avatar, CardRows (Account-style rows), ItemView (a selected unit or point), MemberRow (Team), PlanOption, PageForm (page fields and buttons). Use them rather than rebuilding them.
- Match what exists. Every map card has 16 pt corners, an 8 pt inset and 40 pt rounded-lg buttons. Every sheet has 16 pt sides and a 40 pt top. Every tap target is at least 44 pt (`touch-target`). If a design needs to differ, say so in a note.

## Content fundamentals

- Say **device**, never "phone".
- Heights are **ALT** or **Altitude**, never "elevation". An altitude value is always prefaced ALT.
- Every message, and especially every failure, says what happened and what to do next. For example: "Couldn't sync. No connection. Changes are kept and send when you're back online."
- Titles are sentence case ("New mission", "Delete this mission?"). Menu header titles, section labels, tags and eyebrows are UPPERCASE.
- Short military shorthand is the app's voice, used where users expect it: CTR (the crosshair), ME, OP, AVG, HELD, ALT, MN/GN/TN (north references).
- Callsigns, codes and grids are set in mono. Grids read `18S UJ 23812 05625`.
- Speak to the user as "you". No exclamation marks, no emoji.

## Color

The app is dark only, with one theme: warm stone neutrals and amber as the single highlight.

- Grounds: `surface` (sheets, panels, pages), `surface-raised` (buttons, rows, cards, dialogs), `surface-sunken` (cards set into a panel), `surface-input` (fields, segmented wells). Over the map, `surface-glass` (see-through; its alpha follows the user's Panel background setting).
- Text: `text` first, `text-body` for running text under a title, `text-muted` for second lines, labels, units and chevrons.
- Edges: a 1 pt `border` on every control and card. `border-subtle` inside panels. `divider` on glass.
- Amber (`accent`) is THE highlight: primary buttons, the selected or active state (`accent` border on `accent-selected`, label in `accent`), focused fields, and the crosshair dot. Put `on-accent` text on an amber fill, a weight heavier.
- Red: `danger` for destructive text, icons and borders, `danger-strong` for red button fills, and `danger-subtle` behind destructive actions and error toasts.
- Affiliation colors (`friendly`, `hostile`, `neutral`, `unknown`) are for map symbols. Never use them for anything else.

### Value colors

Each kind of value keeps one color everywhere it shows: on the map, in readouts, cards, forms, lists and bars. Labels and units still name every value, so color is never the only cue.

| Value | Token | Example |
| --- | --- | --- |
| Friendly grid (ME, your manual position, friendly units) | `friendly` (sky) | 18S UJ 23812 05625 |
| Any other grid (CTR, the OP, other units, points, shapes) | `text` (white) | 18S UJ 24000 06250 |
| Distance (range, measure, segments, radius, perimeter) | `value-distance` (amber) | 653 m |
| Direction (bearings, with their north reference) | `value-bearing` (white) | 298° MN |
| Altitude, always prefaced ALT | `value-altitude` (white) | ALT 104 m |
| Accuracy (GPS ±) | `value-accuracy` (muted) | ±3 m |

- In cards and forms, color only the number. Its label (DIST, ALT) and small unit stay `text-muted`. In readouts, bars and map chips, the whole value is colored, unit and label included. A missing value (—) stays muted.
- Values outside the table (area, counts, angles) use `text`.
- A distance never sits on an amber fill.
- `averaged` (orange) marks Average mode only. It is a state, never a value.

## Type

- Interface text is the system sans (SF Pro on iOS, Roboto on Android): `sheet-title`, `title-lg`, `body`, `button`, `button-primary`, `button-sm`, `caption`, `section-label`, `header-title`.
- Data and identity are JetBrains Mono (500, 700, 800): grids (`readout-grid`, `card-grid`), list titles (`list-title`), tags (`tag`: CTR, ME, AVG), details (`detail`), counts (`mono-sm`), page titles (`mono-display`), the eyebrow (`eyebrow`) and the RTAP top bar (`page-top`).
- Load JetBrains Mono from Google Fonts. The sans needs no font file.

## Spacing, shape and depth

- Spacing steps: `space-1` (4), `space-1-5` (6), `space-2` (8), `space-2-5` (10), `space-3` (12), `space-4` (16), `space-5` (20), `space-6` (24), `space-8` (32) and `space-10` (40). Screen and sheet sides are `space-4`.
- Corners: `radius-lg` (8) for compact and card buttons, list column buttons and segment options. `radius-xl` (12) for buttons, fields, rows, tiles, group cards and the segmented well. `radius-2xl` (16) for map cards, the dock, the toolbar, link groups and dialogs. `radius-toast` (14) for toasts.
- Heights: `control-height` 40 (compact, card and map buttons), `header-button-height` 32, `field-height` 48, `touch-target` 44, `list-column` 52, `readout-row` 48.
- No drop shadows. Depth comes from the surface steps and 1 pt borders. Over the map, depth comes from glass.
- States: pressed is 60% opacity (`opacity-pressed`), the app's one press feedback. Disabled is 40%, and a dimmed row 50%.

## Over the map

- Everything floating over the map sits on `surface-glass`, never a solid fill.
- Readout text and icons (CTR, ME, OP) get a crisp 1-device-pixel dark outline (`point-symbol-halo`) plus a soft 3 pt glass halo (`surface-chrome`), with no dark backing behind them. Other text and icons on glass get the soft halo only.
- The crosshair is always CrosshairGlyph: white arms with an amber dot, outlined over the map. Crosshair actions show the glyph and the text CTR (CenterButton).

## Map content

- Draw the map's content from the app's own images; never invent symbols. Units and points are real MIL-STD-2525 symbols (`assets/MapSymbols/`, see MapSymbols). Your location, teammates, the draft ring and the vertex dots are the app's marker PNGs (`assets/MapMarkers/`, see MapMarkers).
- Unit frames are filled in their affiliation color. Points, lines and shapes are all `friendly` blue with a dark casing; the only exception is an Impact area shape (`hostile`). Measuring and drafting are `accent`.
- Labels on the map sit on small dark chips (MapLabels). A draft's label is an amber chip ("RLY BRAVO · NEW"). Distances on the map follow the value colors.
- The base map is satellite imagery by default. In a mockup, use a muted stand-in or real imagery, and draw the MGRS grid only when the design is about it (MapGrid).

## Iconography

- The only icon set is Material Design Icons (MaterialCommunityIcons), outline variants where they exist. `assets/Icons/icons.json` has the path for every icon the app uses. Draw them as inline SVG with `fill="currentColor"`.
- Sizes are 16, 18, 20, 22, and 28 to 32 (see Icons). Icons are `text` by default, `accent` when on, `text-muted` for chevrons.
- No emoji. The ◆ in eyebrows is the only decorative glyph.

## Logo

- The mark (`assets/Logos/logo-mark.png`): an amber point over a light stone chevron, as on the welcome screen. Place it on the app's dark grounds. Never recolor or redraw it.
- The wordmark is RTAP in UPPERCASE with wide tracking: in mono `page-top` (`text-muted`) on page top bars, and in the sans at 36 pt bold with 1 pt tracking in `accent` on About.
- The app icon is `assets/Logos/icon.png`.
