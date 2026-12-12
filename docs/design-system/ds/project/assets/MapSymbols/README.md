# MapSymbols

The app's map symbols at @1x, exported with milsymbol 3.0.4 and the app's options (`map/src/features/symbology/render/symbol-svg.ts`). Each image is padded so its anchor is the centre: place the centre on the spot.

- `unit-<friendly|hostile|neutral|unknown>-<infantry|armor|recon|unspecified>.svg`: unit frames filled in the affiliation color, with a squad echelon mark. Draw at 0.8 of the file's size.
- `point-<cp|op|lz|sp|rp|rly|lu|trp|crd|dp|wp|ccp|cop|fo>.svg`: points and control measures in `friendly` with a dark outline, anchored at the tip. Draw at 0.76 of the file's size.

Their inks are fixed: `friendly` #7dd3fc, `hostile` #f87171, `neutral` #86efac, `unknown` #fde047, outline #0a0a0a.
