# ItemView

What the map panel shows when you tap a unit or point: the item's menu, read-only, under a header with the item kind (POINT, UNIT), Close and an amber Edit. It opens at the panel's half height and the map eases the item under the crosshair above it.

- Layout: 16 pt sides and bottom, 12 pt between blocks.
- **Identity**: the 40 pt symbol, then the name in mono bold 20/28 over the kind in 16 `text-muted`. A unit's kind leads with its affiliation, coloured ("Friendly · Mortar · Section"). A hidden item gets a HIDDEN tag (4 pt corners, `border` edge, 12 semibold UPPERCASE, muted).
- **Sync line** (shared missions only): 18 pt icon and 16 semibold text: Synced (`cloud-check-outline`, muted), Waiting to upload (`cloud-upload-outline`, amber, pulsing), Needs fixing (`alert-circle-outline`, red).
- **Location card**: `surface-input` with a `border` edge and 12 pt corners. The grid row (10 × 12 pt) has a mono 12 UPPERCASE label (MGRS) and the grid in mono bold 20, in its value colour (`friendly` for a friendly unit). Under it, three equal data cells split by `border` lines: DIST, DIR (with its north reference) and ALT, each a mono 12 label over a mono bold 18 number in its value colour and a muted mono 12 unit. A missing value is a muted —. Units with a range add a RANGE RING row.
- **Action tiles** (MenuTileButton), 12 pt apart: Center, Hide (Show when hidden, amber), Ring for units with a range, and Delete (`danger`; "Tap again" fills red).
- Notes follow under the tiles (a dashed "No notes — tap to add" box when empty), then overlays.

Source: `map/src/features/map-items/menus/EditItemPanel.tsx`, `menus/view/ItemView.tsx`, `IdentityBlock.tsx`, `LocationCard.tsx`, `DataCell.tsx`, `ItemActions.tsx`, `map/src/features/sync/ui/SyncMarkLabel.tsx`.
