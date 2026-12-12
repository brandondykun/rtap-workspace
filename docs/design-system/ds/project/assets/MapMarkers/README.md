# MapMarkers

The app's own map marker images (`map/assets/map/`), as @3x PNGs: show each at a third of its pixel size (self 64 pt, teammates 52, draft ring 72, quick plot reticle 56, vertex 22, line arrow 24, FLOT arc 14).

- `self`, `self-no-heading`, `self-manual`, `self-averaged`, `self-averaged-no-heading`: your location (with and without heading, set by hand, Average mode).
- `teammate`, `teammate-hollow`, `teammate-heading`: teammates (live, no fix, heading cone); stale ones at 50%.
- `self-arrow`: the location icon in the Team list.
- `draft-ring`, `temp-reticle`, `line-vertex`, `line-arrow`, `line-flot-arc`: drafting, Quick plot, vertex and measure dots, line ends and FLOT arcs.
