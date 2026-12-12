# MapPanel

The menu that opens over the map (`Panel`): the map's menus (Layers, Team, Activity, a point's details and forms, settings groups) live in it. It is NOT a form sheet: the map, toolbar and readouts stay live around it.

- **Portrait: a bottom sheet** across the full width with a square top and a 1 pt `border` top edge, on `surface`. It snaps to four heights:
  - peek: 88 pt plus the bottom safe area (the rail and header)
  - half: 42% of the screen, at least 300 pt (where it opens)
  - tall: 55%
  - full: up to the toolbar

  A sheet never runs taller than its content. Above half the screen, the readout dock hides. Below that, the dock sits just above the sheet.
- **Landscape: a drawer** at the left, full height, 41% of the width (350–424 pt) plus the notch side. The content column starts past the notch with a `border-subtle` edge. The toolbar shrinks to the room right of the drawer.
- **Hide rail**: a 16 pt strip on `surface-raised` with a 16 pt chevron. In portrait it runs across the sheet's top edge (chevron down, with a `border` line under it). In landscape it runs down the drawer's right edge (chevron left). Tapping it minimizes the panel, and the menu stays where it was.
- **Header**: a MenuHeader pinned under the rail, which is also the sheet's drag area. Once content scrolls under it, it casts a shadow (0 6 14, black 60%) with a `border-subtle` hairline. A menu with no header gets a 28 pt grip row instead (`drag-horizontal`, 20 pt, `text-muted`).
- **Content** scrolls under the header and ends with 16 pt bottom padding plus the safe area. Lay it out from MenuGroup / MenuSection, MenuListItem, LinkGroup and MenuSegmented, with 16 pt sides.
- **Minimized**:
  - portrait: a 44 pt reopen bar 12 pt from the sides, just above the home indicator, with the readout dock on top of it
  - landscape: a 36 × 180 pt spine tab at the left, vertically centred

  Both are `surface` with an `accent` border and 12 pt corners. They show the menu's 20 pt `accent` icon, its name in mono bold 14 (a detail such as a distance in `accent`), and an `accent` chevron pointing to where the panel opens.
- Designs that show a menu draw the whole screen: map, toolbar, crosshair, dock (when the panel is at half height or lower) and the panel.

Source: `map/src/components/menu/Panel.tsx`, `panel-geometry.ts`, `map/src/features/map/controls/MapControls.tsx` (TALL_SHEET_FRACTION).
