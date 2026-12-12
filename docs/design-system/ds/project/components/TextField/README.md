# TextField

The app's one text input, used in menus, forms and screens.

- A 48 pt tall dark well (`surface-input`) with a 1 pt `border` edge and 12 pt corners, 12 pt side padding and 18 pt `text`. Single-line text is vertically centred, and the placeholder is `text-muted`.
- Focused: an `accent` border. Invalid: a `danger` border, with the reason under the field in `caption` `danger` saying what to do.
- `mono`: JetBrains Mono, for grids and codes.
- `dense`: 8 pt sides, for short fixed-width parts (the MGRS fields).
- `nested`: 8 pt corners, to sit concentrically inside a card with 8 pt padding.
- `icon`: a muted 22 pt icon at the left (search).
- `clearable`: a muted ✕ circle at the right while the field has text.
- `trailing`: a control at the right, such as an eye or a match tick.
- `large`: the account screens' field, 52 pt tall with 16 pt text and sides.
- A label above a field is a `section-label`.

Source: `map/src/components/ui/TextField.tsx`.
