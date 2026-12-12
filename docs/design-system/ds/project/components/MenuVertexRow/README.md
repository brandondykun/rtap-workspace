# MenuVertexRow

The numbered points (vertices) of a line or shape, in its form or its details.

- Each row has a `border` line above it and 12 pt padding: a 24 pt number disc (`text` fill, `accent` when selected, with a bold 14 number in near-black `surface-input`), the grid in `list-title` mono, a detail pushed right in mono 14, and a 20 pt `text-muted` ✕ to remove it (gone in the read-only details).
- The detail is "start" for point 1 (muted), then each leg's length in `value-distance` ("+653 m"). The space between number and unit is tightened to about half.
- Selected row: an `accent-selected` fill and an amber number disc. A second line 8 pt down offers "Insert after" (16 pt plus icon, semibold 14 `accent`). While inserting, it reads "Inserting points" with "Done" (check, `text`) at the right.
- The list sits under a section label "POINTS · 3" with the total at the right ("1.2 km total", the distance in amber).

Source: `map/src/components/menu/MenuVertexRow.tsx`, `map/src/features/map-items/menus/LineForm.tsx`.
