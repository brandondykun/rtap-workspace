# Backdrop

The topographic backdrop (a grid in `text`, contour lines in `accent`, on `surface`), exported from the app's own generator (`map/src/features/landing/landing-art.ts`) at phone size. Each file is the full screen, transparent, to place full-bleed over `surface`.

- `topo-page-portrait.svg` (390 × 844) and `topo-page-landscape.svg` (844 × 390): page strength, grid 5% and contours 8%, behind PageChrome screens.
- `topo-page-missions-column.svg` (329 × 390) and `topo-page-missions-rail.svg` (127 × 390): page strength, generated at the size of the landscape Missions account column (open, and folded to the rail, each with the 59 pt left safe area). In portrait, Missions uses `topo-page-portrait.svg`.
- `topo-welcome-portrait.svg` and `topo-welcome-landscape.svg`: welcome strength, grid 8% and contours 14%, for the first-launch screen.

Their inks are fixed (`#fafaf9` grid, `#f59e0b` contours), matching `text` and `accent`.
