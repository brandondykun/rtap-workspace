# MenuSegmented

A one-of-N control. A single highlight slides under the selected option on a spring that settles without overshoot (350 ms). With Reduce Motion on, it jumps.

- The well: `surface-input` with a `border` edge, 12 pt corners, 4 pt padding and a 4 pt gap.
- Options share the width. Each has 8 pt vertical padding and 8 pt corners, with `button-sm` labels in `text`.
- Selected: the highlight has an `accent` border on `accent-selected`, and its label (and leading icon) turns `accent`.
- An option can be icon-only (its label becomes the accessible name) or have a leading icon. A disabled option is at 40%.

Source: `map/src/components/menu/MenuSegmented.tsx`.
