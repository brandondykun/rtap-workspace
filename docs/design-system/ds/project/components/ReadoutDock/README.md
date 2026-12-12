# ReadoutDock

The CTR / ME readout at the bottom of the map. CTR (the crosshair's grid, with distance and bearing from you) sits over ME (your grid, ALT and GPS ±). In OP mode, the ME row shows the OP instead.

- A `surface-glass` backing with 16 pt corners and 12 pt side padding, 8 pt in from the screen edges, and a `divider` hairline between the rows.
- Each row is at least 48 pt (`readout-row`): a 48 pt lead (glyph and `tag`), then the grid in `readout-grid`, then the details stacked at the right in `detail` type.
- Readout text and icons get the crisp 1-device-pixel dark outline (`point-symbol-halo`) plus the soft glass halo, with no dark backing behind them. That is what keeps them readable over snow.
- Value colors: a CTR grid is `text`, a ME grid `friendly`, distance `value-distance`, bearing `value-bearing`, ALT `value-altitude`, ± `value-accuracy`. In the dock the whole value is colored, unit and ALT included.
- Average mode: a 2 pt `averaged` border, a status line on `averaged-subtle`, an AVG tag (HELD while paused), and, while paused, Resume / Stop below. The status line reads AVERAGE MODE · hold still with a blinking `averaged` dot (PAUSED with a pause icon while paused), and the elapsed time and fix count at the right, with an eye that shows or hides the fixes on the map. The averaged grid itself stays `friendly`.
- Landscape (`inline`): bottom right, only as wide as its content, with each row's details on one line after the grid in `readout-grid-inline`.

Source: `map/src/features/map/controls/ReadoutDock.tsx`, `CardLead.tsx`, `map/src/components/ui/OutlinedText.tsx`.
