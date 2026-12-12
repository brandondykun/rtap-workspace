# Icons

The app's only icon set is Material Design Icons (`MaterialCommunityIcons` from `@expo/vector-icons`). These are the 114 icons the app uses, by their MDI names.

- Draw an icon as inline SVG on a 24 × 24 viewBox, filled with `currentColor`, using the path for its name from `assets/Icons/icons.json`.
- Sizes: 16 (compact buttons, counts), 18 (buttons), 20 (rows, chevrons, toasts), 22 (tiles, list columns, toolbar, fields), 28 to 32 (page top bar).
- Color: `text` by default, `accent` when on or for a group or link icon, `text-muted` for chevrons and field icons, `danger` for destructive actions.
- Over the map, icons take the soft glass halo, and readout icons take the crisp outline too.
- The crosshair is never an icon. Use CrosshairGlyph.
- Never use emoji as icons.
