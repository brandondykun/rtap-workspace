# MenuButton

The secondary button: an icon (or a custom glyph) and a label on `surface-raised`, with a 1 pt `border` edge, 12 pt corners and 12 × 16 pt padding. The label is semibold at 14 pt (`button-sm`): the app sets no size, so it takes React Native's 14 pt default.

- `active`: a mode that is on. `accent` border, `accent-selected` fill, and the icon and label in `accent`.
- `compact`: for bars over the map and map cards. At least 40 pt (`control-height`), 8 pt corners, a 16 pt icon and `button-sm` type.
- `iconOnly`: hides the visible text. The label stays as the screen-reader name.
- `glass`: floats alone over the map. `surface-glass`, no border, with a soft halo on the text.
- Disabled is 40% opacity. Pressed is 60% opacity, the app's only press feedback.
- The amber primary action is not a MenuButton. It goes in the MenuHeader's trailing place, a SheetButtons pair or a map card's filled button.

Source: `map/src/components/menu/MenuButton.tsx`.
