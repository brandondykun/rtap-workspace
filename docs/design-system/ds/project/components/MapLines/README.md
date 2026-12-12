# MapLines

Lines, shapes and the measure tool on the map.

- **Every line and shape is `friendly`**, whatever its type (Impact area is the one `hostile` shape). Each has a dark `point-symbol-halo` casing 2 pt wider than the line, with round caps and joins.
- **Widths**: normal 3 pt (PL, LD, LOA, FSCL, route), heavy 5 pt (boundary), wide 7 pt (axis of advance).
- **Ends and patterns**: routes and axes end in the arrow (`line-arrow`, turned to the last segment). A FLOT repeats the arc every 18 pt. RFL and CFL (and FFA, NFA, RFA and ACA outlines) are dashed 2 : 1.5 times the line width, with butt caps.
- **Labels**: a square chip past each end of a line ("PL RED"), and a shape's name centred inside it.
- **Shape fill** in the same color, set per shape: none, light 15% (the default), medium 30%, heavy 50% or solid 75%.
- **Range rings** (a unit's range): the unit's affiliation color, a 2 pt line over a 4 pt dark halo, filled at 12%.
- **Measure**: a 3 pt `accent` line over a 5 pt halo, numbered vertex dots (1, 2) at the ends, and the measure chip at its middle. The picked dot gets a 2.5 pt amber ring.
- **Drafting**: the line from you to the draft is 2 pt `accent`, dashed 2 : 2, with the range chip at its middle. Average-mode fixes are small `averaged` dots inside a dashed `value-accuracy` ring.
- Saved lines show no vertex dots; only drafts and the measure tool do.

Source: `map/src/features/map/layers/styles.ts`, `map/src/features/symbology/line-types.ts`, `polygon-types.ts`.
