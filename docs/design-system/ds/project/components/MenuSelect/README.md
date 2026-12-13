# MenuSelect

The dropdown: a field showing the current choice that opens its list inline, right below it. The list pushes the content under it down; it is not an overlay.

- Closed: 48 pt, `surface-input` with a `border` edge, 12 pt corners and 12 pt sides. It shows the option's icon and its label in 18/28 `text` (one line), with a 20 pt `text-muted` chevron at the right (up while open).
- Open: the field's edge turns `accent`.
- List: 4 pt below the field, `surface-raised` with a `border` edge and 12 pt corners. Rows have 12 pt padding with no dividers: an icon and a `body` label in `text`.
- The chosen row: an `accent-selected` fill, its label semibold in `accent`, and an 18 pt `accent` check at the right. The same in every dropdown (unit type, echelon, point type, role), inline or as a panel page.
- With 8 or more options, a search box tops the list: a `nested` TextField with a magnifier, clearable, placeholder "Search". With no match, a muted "No matches" row shows.
- Point types show their real 32 × 26 symbol as the icon. The real list is sorted A–Z: Casualty collection point, Checkpoint, Combat outpost, Coordination point, Decision point, Forward observer position, Key terrain, Landing zone, Linkup point, Observation post, Rally point, Release point, Start point, Target, Target reference point, Waypoint.

Source: `map/src/components/menu/MenuSelect.tsx`, `map/src/features/map-items/menus/PointForm.tsx`, `map/src/features/sharing/MissionIdentityScreen.tsx`.
