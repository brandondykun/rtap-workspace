# CrosshairGlyph

THE crosshair: white arms (`text`) with an amber centre dot (`accent`), used everywhere the app draws or refers to the crosshair: the map centre, CTR buttons, CTR readouts and guides.

- Geometry at its full 38 pt size: four arms 1.5 pt thick and 14 pt long, starting at the edges, and a 4 pt dot in the middle. Everything scales with `size`, but the arms are never thinner than 1 pt and the dot never smaller than 2 pt.
- `size`: 38 on the map, 18 in a CenterButton, 14 in a compact one or a CTR lead.
- `outline`: a dark 1-device-pixel edge (`point-symbol-halo`) so it reads over snow. Use it over the map.
- Override the colors only where amber would vanish, such as on an amber fill.
- Never draw a crosshair any other way: no `crosshairs` icon, no plus sign.

Source: `map/src/components/ui/CrosshairGlyph.tsx`. Static rendition: an SVG on a 38 × 38 viewBox.
