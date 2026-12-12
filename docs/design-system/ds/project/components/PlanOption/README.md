# PlanOption

One plan on Plans: a radio, the tier and its size, and the store's price.

- At least 80 pt, 16 pt corners, 12 × 16 pt padding, 16 pt gaps; `surface` with a `border` edge. Picked: `accent` border on `accent-selected`, and the 24 pt radio fills `accent` with a 10 pt `on-accent` dot (empty: a 2 pt `text-muted` ring).
- Text: the tier in mono bold 14 with 3 pt tracking (SQUAD, PLATOON, COMPANY, BATTALION), with a green CURRENT tag on the plan in use; under it `account-multiple-outline` and "Up to **9** members" in mono 14 `text-muted` (the number `text`). Seats: 9, 30, 120, 300.
- Price in mono bold 20, with " /mo" or " /yr" in muted mono 12. Prices come from the App Store / Google Play at runtime; designs use example prices. A tier the store doesn't offer reads "Not on offer" at 40% and can't be picked.
- The Op Pass tab uses the same rows with no period suffix.

Source: `map/src/features/purchases/PlansScreen.tsx`, `catalog.ts`.
