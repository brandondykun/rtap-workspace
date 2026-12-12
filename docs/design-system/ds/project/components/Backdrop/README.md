# Backdrop

The topographic backdrop behind every full screen that is not the map: the account screens, Missions, Team, Settings and About (through PageChrome), and the welcome screen.

It is a square grid in `text` with amber (`accent`) contour lines on `surface`. Gently rolling lines run across the screen and bend round a hill of three rings toward the lower left. Like real contours they never cross. The art is generated from the screen size, with no randomness, so it is the same on every launch.

- **Page strength** (PageChrome): grid at 5%, contours at 8%. It sits faintly behind a form.
- **Welcome strength** (the first-launch screen): grid at 8%, contours at 14%.
- Grid squares are 44% of the screen's short side, and the first line sits 65% of a square in. Contour rows are 40 pt apart and swell 14 pt. All lines are 1 pt.
- In a design, place the matching file full-bleed behind the content as an `<img>`:
  - 390 × 844 portrait: `assets/Backdrop/topo-page-portrait.svg`, `topo-welcome-portrait.svg`
  - 844 × 390 landscape: `topo-page-landscape.svg`, `topo-welcome-landscape.svg`

  Don't redraw it or scale it unevenly. For another screen size, ask for the art to be exported at that size.
- Never put it behind the map, a map panel or a form sheet. Those stay plain `surface`.
- The welcome screen draws more on top of it (grid numbers, map symbols and a ping), which is not part of the backdrop.

Source: `map/src/features/landing/landing-art.ts` (contourPaths, gridLines), `map/src/components/ui/PageChrome.tsx` (Backdrop), `map/src/features/landing/LandingScreen.tsx`. The SVGs are exported from that code at these sizes.
