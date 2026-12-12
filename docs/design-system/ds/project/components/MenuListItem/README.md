# MenuListItem and MenuCountButton

A list row with a hairline (`border`) above it: a leading visual (the item's 28 × 20 symbol, or a line or shape sample), a `list-title` (mono) over a `detail` subtitle in `text-muted`, then up to two icon columns at the right. The example is the Layers menu's Units tab.

- The row and each column are separate tap targets. Rows have 10 pt vertical padding and a 12 pt gap.
- Columns are 52 pt wide (`list-column`), each holding a 44 pt button with 8 pt corners and a 22 pt icon. The eye (hide / show) is always the last column. On Units the column before it is the range ring (`record-circle-outline`), only for units that have one (mortar, artillery, air defense); on Overlays it is delete. On: an `accent` icon on `accent-selected`. Off: `text-muted`. A column with no on/off state, like the eye, is `text`. An empty column keeps its width, so the columns line up down the list.
- Subtitles: a point or unit shows its grid only (`friendly` for a friendly unit); a line shows its type and length, a shape its type and area or radius, with distances in `value-distance`. A hidden item keeps its subtitle.
- `dimmed`: the row's main part at 50%.
- The header row: the count and noun ("4 UNITS") as a `section-label` at the left, then the column headers 4 pt apart, the ring count first.
- MenuCountButton: a column's header over the list. An icon and a short count ("3/4") in `mono-sm` semibold, at least 52 pt wide and 44 pt tall, `surface-input` with a `border` edge and 12 pt corners. `accent` makes it amber (the ring count).

Source: `map/src/components/menu/MenuListItem.tsx`, `MenuCountButton.tsx`.
