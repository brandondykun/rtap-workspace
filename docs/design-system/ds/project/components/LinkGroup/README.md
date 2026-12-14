# LinkGroup

Rows of links in one bordered group, split by hairlines: an icon in a tile, a title over a muted line, and a chevron.

- The group: `surface-sunken` with a `border` edge and 16 pt corners.
- Rows have 16 pt padding and a 16 pt gap. The tile is 48 pt, `surface-raised` with a `border` edge and 12 pt corners, holding a 22 pt `accent` icon.
- The title is `title-lg`, the subtitle one line of `caption` in `text-muted`, and the chevron `text-muted`.
- `tone: danger` (Delete, Leave): the icon and title in `danger`.
- `compact`: 44 pt tiles, a 20 pt icon, a `body`-size bold title and 14 pt vertical padding, for a sheet with more under the rows.
- `count`: an amber number just before the chevron (24 pt circle, `accent` with `on-accent` bold 14), read after the title. Manage team uses it for join requests waiting ("Manage team, 2 requests waiting").

Source: `map/src/components/menu/LinkGroup.tsx`.
