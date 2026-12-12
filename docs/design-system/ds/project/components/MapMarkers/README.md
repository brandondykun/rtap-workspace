# MapMarkers

The app's own marker images, drawn at their natural (@1x) size. The files in `assets/MapMarkers/` are the app's @3x PNGs: show them at a third of their pixel size.

- **Your location** (`self`, 64 pt): a `self` disc with a white ring and a dark arrow, with a see-through view cone (±25°) turned to your heading. With no heading (`self-no-heading`) there is no cone, and a dark dot sits in the middle. Set by hand (`self-manual`): a dashed `self` ring with a centre dot, and no heading. In Average mode the arrow turns orange (`averaged`); with no heading, an orange dot.
- **Teammates** (52 pt): the same disc at 0.8, with a heading cone when known (`teammate-heading`), and with a dark centre dot (`teammate-hollow`) when its last position came from the background. A stale marker shows at 50%. The Team list uses `self-arrow` (disc and arrow, no cone).
- **Draft ring** (72 pt): a dashed `accent` ring on a 15% amber fill, with four ticks, around a point being placed. It also marks the selected vertex of a draft line.
- **Quick plot point** (`temp-reticle`, 56 pt): an amber reticle with a white centre dot.
- **Vertex** (22 pt): a white disc with a dark ring and its number in 11 pt. Used for draft line and shape points and the measure tool's two dots.
- **Line end arrow** (24 pt, `friendly`, turned to the last segment) for routes and axes; **FLOT arc** (14 pt), repeated every 18 pt along a FLOT.

Source: `map/scripts/build-map-images.ts`, `map/assets/map/`, `map/src/features/map/layers/self-feature.ts`, `styles.ts`.
