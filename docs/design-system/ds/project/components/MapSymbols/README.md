# MapSymbols

The units and points on the map: real MIL-STD-2525 symbols drawn by the milsymbol library (3.0.4), exported here with the app's exact options.

- **Units** (`new ms.Symbol(sidc, {size: 30, fillColor, strokeWidth: 6})`): the frame is filled in the affiliation color, `friendly` (rectangle), `hostile` (diamond), `neutral` (square) or `unknown` (quatrefoil), with milsymbol's black outline and icon. The echelon mark sits above. Drawn at 0.8 of the image size, times the Symbol size setting (small 0.75, medium 1, large 1.25).
- **Points and control measures**: one color, `friendly`, with a dark `point-symbol-halo` outline and lines 1.8 × as thick as milsymbol's, so they read on imagery. The anchor is the point's tip. Drawn at 0.76. Key terrain keeps milsymbol's own purple. The landing zone (LZ) is drawn by the app: a ring with LZ in bold.
- The files in `assets/MapSymbols/` are the app's images at @1x: `unit-<affiliation>-<infantry|armor|recon|unspecified>.svg` and `point-<cp|op|lz|sp|rp|rly|lu|trp|crd|dp|wp|ccp|cop|fo>.svg`. Each is padded so its anchor is the image centre: place the centre on the spot. The unit examples carry a squad echelon mark.
- Symbols always show; they never hide each other.
- **Name labels** sit under the symbol on a dark chip (see MapLabels), 15.6 pt below the anchor for most items (5 pt for pin points such as CP, RLY and SP, 9.6 pt for OP and FO, 18.6 pt for hostile units). Point labels hide below zoom 13.
- Lines and polygons are drawn in `friendly` too, whatever their type (see MapLines). Affiliation colors are only for unit frames and range rings.

Source: `map/src/features/symbology/render/symbol-svg.ts`, `presets.ts`, `point-types.ts`, `map/src/features/map/layers/styles.ts`.
