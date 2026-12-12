# MapGrid

The MGRS grid overlay. It is off by default (Settings turns it on) and draws under shapes.

- **Color** (the Grid color setting): white by default, or light gray, gray, dark gray, black, yellow or magenta. Each line and label has a halo: dark under the light shades, light under dark gray and black.
- **Strength** (medium by default): zone edges 1.8 pt at full strength, 100 km lines 1.4 pt at 90%, finer lines 1 pt at 75%. Light and strong step these down and up. Each line has a halo casing 1.2 pt wider at 80% of its strength.
- **Finest lines**: every 100 m when "Show 100 m lines" is on (the default), otherwise every 1 km.
- **Labels**: grid numbers along the lines in 11 pt with a 1.2 pt halo, no chip; zone and square names ("18S", "UJ") in the middle of their areas, 9 to 13 pt by zoom.
- **Base map** (Map style): satellite by default, or hybrid (satellite with streets), topo (Mapbox Outdoors) or dark. In designs, use real imagery or a muted stand-in; never draw fake roads or terrain detail.

Source: `map/src/features/map/layers/GridLayer.tsx`, `styles.ts`, `map/src/theme/tokens.ts` (gridShades), `map/src/features/map/canvas/mapbox.ts`.
