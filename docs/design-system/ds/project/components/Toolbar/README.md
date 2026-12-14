# Toolbar and map buttons

The bar of tools at the top of the map, and the single map buttons (compass, follow).

- The bar: `surface-glass` with 16 pt corners and no border. It is 46 pt tall with toolbar text on (the default) and 42 pt with icons only.
- Every tool sits 4 pt in from the bar's top and bottom (and its left end), so a highlight's 12 pt corners are concentric with the bar's 16 pt ones. A tool never runs flush to the bar's edge.
- Fixed icons come first: Menu and Activity, each 22 pt in a square tool. A `divider` line follows (28 pt tall, 6 pt from the icons), brightening to `divider-lit` while tools are scrolled out of sight. Then the scrolling tools, 6 pt from the line with 4 pt between them.
- A tool: at least 48 pt wide with 8 pt sides and 12 pt corners. An 18 pt icon sits over an UPPERCASE 9 pt semibold label (LAYERS, POINT, MEASURE), or a 22 pt icon alone when toolbar text is off. Both are `text` with the soft glass halo.
- Active tool: `accent` icon and label on an `accent-selected` fill.
- A dot at a fixed icon's top right flags news: `accent` for waiting, `danger` for needs fixing, `unseen` for new changes. Each dot is 10 pt with a `surface` edge.
- TEAM (shared missions only, after LAYERS) gets the same `accent` dot on its icon while join requests wait for this user to answer; it's read as "TEAM, requests waiting". The Team menu's Manage team button shows how many.
- Map button: 40 × 40 pt (`control-height`), `surface-glass`, 16 pt corners.

Source: `map/src/features/toolbar/Toolbar.tsx`, `ToolButton.tsx` (`dot`), `map/src/features/map/layout.ts` (TOOL_INSET, TOOLBAR_HEIGHT), `map/src/features/map/controls/MapButton.tsx`.
