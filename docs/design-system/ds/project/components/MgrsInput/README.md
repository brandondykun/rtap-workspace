# MgrsInput

The split MGRS grid entry: four mono TextFields in a row (zone and band, 100 km square, easting, northing), 8 pt apart with no separator characters. Placeholders `18S`, `UJ`, `00000`, `00000`.

- Fields are `mono` and `dense` (8 pt sides), 48 pt tall, 18 pt JetBrains Mono. The zone is 56 pt wide, the square 46 pt, and easting and northing share the rest. With `fitDigits`, they are 76 pt each, so the row is at least 278 pt.
- There are no visible labels; each field has an accessible name only ("MGRS zone", "100 km square", "Easting", "Northing"). In a form it sits under a section label (such as NEW POINT).
- Focused field: `accent` border. Invalid: all four fields get a `danger` border.
- The status line sits 8 pt under the row, in 14/20 type with a 16 pt icon. It is hidden while the grid is empty or incomplete.
  - Valid: a `success` check and "Valid", then a detail in `text`. Quick plot shows the distance in `value-distance` and the bearing in `value-bearing`: "Valid · 1.15 km @ 103° GRID from you".
  - Invalid: a `danger` alert icon and the reason. The app's reasons: "Easting and northing are digits only", "Easting and northing need the same number of digits", "Not an MGRS reference", "Grid zone does not match the square and digits".
- `nested`: 8 pt corners, inside a map card.

Source: `map/src/components/menu/MgrsInput.tsx`, `mgrs-fields.ts`, `map/src/features/quick-plot/QuickPlotEntry.tsx`.
