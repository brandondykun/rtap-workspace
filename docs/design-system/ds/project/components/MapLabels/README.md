# MapLabels

The text on the map: Mapbox labels on small dark chips, set in DIN Pro Medium (the previews use Arial in its place).

- **Chip** (`label-chip`): `map-label-bg` (near-black at 85%) with 3 pt corners, stretched to the text, about 1.5 pt above and below it and 3.5 pt at the sides. Range, measure, draft and line-end chips are roomier: about 3 pt above and below and 5 pt at the sides. Text in `map-label-text`, 12 pt by default (the Label size setting: 10 / 12 / 15).
- **Name labels**: points, units and polygon names (polygon names centred in the shape, such as "OBJ IRON").
- **Draft label**: on the item being added or edited, a solid `accent` chip with `on-accent` text: "{name} · NEW", "{name} · EDIT", or the bare name when it is view-only. It sits 39.6 pt below the item.
- **Range chip**: at the middle of the dashed line from you to the draft, the whole text amber (`value-distance`): "1.15 km · 103°". Segment lengths on a draft line or shape use the same amber chip ("850 m").
- **Measure chip**: 13 pt, with the distance in `value-distance`, " · " in `map-label-text`, then the bearing and its reference in `value-bearing`: "1.29 km · 039° GRID".
- **Line end labels**: a square-cornered chip 10.8 pt past each end of a line, rotated with the end segment and never upside down: "PL RED" ({prefix} {name}); a boundary shows the name alone.
- **Teammate names**: no chip, just `map-label-text` with a thin dark halo, 13 pt under the marker, at 60% when the location is stale.
- **Formats**: "850 m" under 1 km, "1.15 km" under 10 km, "12.3 km" under 100 km, then "123 km". Angles have three digits ("039°") or four in mils ("0693 mils"). References are TRUE, GRID or MAG. A missing value is "—".

Source: `map/src/features/map/layers/styles.ts`, `map/src/features/map/images/map-image-specs.ts`, `map/src/lib/geo/format/measure.ts`, `DraftLayer.tsx`.
