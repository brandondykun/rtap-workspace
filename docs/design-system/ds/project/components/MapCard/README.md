# MapCard

The card that floats over the map with a header, shown here as Quick plot. Every card over the map follows its rules (16 pt corners, an 8 pt inset, 40 pt compact buttons). The place, draw and measure bars are not map cards: they are MapHintBar, one row with no header.

- The card: `surface-glass` with a 1 pt `border` edge and 16 pt corners (`radius-2xl`). Content is inset 8 pt (`space-2`).
- The header: at least 36 pt tall on `accent-selected`, with an `accent` line under it. A 16 pt `accent` icon leads, then the title, UPPERCASE in `tag` type with 1 pt tracking in `accent`. At the right sits a muted mono note ("not saved") or a muted 18 pt ✕.
- Quick plot has two states: TEMP POINT (`target`) with Clear and Save, and SAVE TEMP POINT AS (`content-save-outline`) with ✕ and Unit / Point. Button icons are 16 pt.
- The grid line: `card-grid` type in the grid's value color, with ALT in the muted `caption` mono and its number in `value-altitude`.
- Buttons: 40 pt tall (`control-height`) with 8 pt corners (`radius-lg`), sharing the row evenly with an 8 pt gap. Three looks: filled (`accent` with `on-accent`, bold) for the main action, outline (`accent` border on `accent-selected`) for a mode, and plain (`surface-raised`).
- In portrait the card spans the width, up to 520 pt. In landscape it sits clear of the readout dock.

Source: `map/src/features/quick-plot/QuickPlotCard.tsx`.
