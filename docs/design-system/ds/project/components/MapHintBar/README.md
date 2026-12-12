# MapHintBar

The bar that appears over the map while you place something by tapping: what to tap, then compact buttons to act at the crosshair or stop. Placing a unit or point, picking the OP, choosing your position by hand, drawing a line or shape, and measuring all use it. A new tap mode must use it too, with the same parts in the same order.

- **The bar**: `surface-glass` with a 1 pt `accent` border and 16 pt corners, 7 pt padding (12 pt on the left). The buttons' 8 pt corners are concentric with it.
- **Hint**: an 18 pt `gesture-tap` icon in `accent`, then the hint in 14/20 `text` (up to two lines), both with the soft glass halo. Short and imperative: "Tap map", "Tap your position", "Set start", "Set end", "Tap point to edit". `mono` sets it in mono semibold.
- **Buttons**: compact MenuButtons (40 pt, 8 pt corners, `surface-raised` with a `border` edge), 6 pt apart, 4 pt past the hint. In order:
  1. The crosshair action, always a CenterButton: the 14 pt CrosshairGlyph and CTR. Where CTR alone would be unclear, the text says more: "Move to CTR", "Set center at CTR", "Set edge at CTR". Its screen-reader label spells it out ("Add at center", "Set at CTR").
  2. The way out or back, icon only (its label is read aloud): ✕ Cancel / Stop measuring, or ↶ Undo while drawing (disabled at 40% with nothing to undo), or "✓ Done" while moving a point.
- **Variants**:
  - PlaceBar (unit, point, OP, your position): hint, CTR, ✕.
  - LineDrawBar: hint, CTR, Undo; while a point is selected, Move to CTR and Done; for a circle, "Set center at CTR", then "Set edge at CTR", with no second button.
  - MeasureBar: "Set start" / "Set end" with CTR (read aloud as "Set at CTR") and ✕; once both ends are set, "Tap point to edit" with only ✕.
- **Placement**, portrait: centred over the readout dock while placing, picking or measuring, so both grids stay in view; in the dock's place while drawing a line or shape. Landscape: over the inline dock at the bottom right, left of the zoom buttons. It is how the user finishes the mode, so it always shows.

Source: `map/src/features/map/controls/MapHintBar.tsx`, `PlaceBar.tsx`, `LineDrawBar.tsx`, `map/src/features/measure/MeasureBar.tsx`, `map/src/features/map/controls/MapControls.tsx`, `map/src/features/map/MissionMap.tsx`.
