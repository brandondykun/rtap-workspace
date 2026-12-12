# SheetButtons

A form sheet's Cancel and its amber action, side by side at equal width, with a 12 pt gap (New mission's Cancel / Create).

- Cancel: `surface-raised` with a `border` edge, label semibold at 14 pt (`button-sm`).
- Action: an `accent` fill with `on-accent` text, bold at 14 pt, one weight heavier. While busy, a spinner sits before the label.
- Destructive actions inside a panel use MenuActions: a `danger` outline, then a second tap that fills it `danger` with the confirm label. There are no system dialogs.

Source: `map/src/components/ui/SheetButtons.tsx`, `map/src/components/menu/MenuActions.tsx`.
