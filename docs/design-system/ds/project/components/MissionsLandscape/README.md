# MissionsLandscape

The Missions list in landscape. The account area becomes a column on the left that folds to a narrow rail. Nothing else in the app is laid out like this, so landscape Missions designs start from it.

- **Layout** (844 × 390 with the safe areas): the screen is `surface-sunken`. The **account column** takes 32% of the width (270 pt), with a `border-subtle` line on its right. The **missions part** fills the rest, with a `border-subtle` line on its right edge too, 20 pt padding on its left and 12 pt on its right.
- **Backdrop**: the topographic Backdrop (page strength) sits behind the account column only, from the screen's left edge, and narrows with it as it folds. The missions part stays plain. Exact art at these sizes: `topo-page-missions-column.svg` (329 × 390) and `topo-page-missions-rail.svg` (127 × 390). In portrait the backdrop covers the whole screen.
- **Column, open**: RTAP and a square ‹ button at the top (40 pt, 12 pt corners, `surface-raised` with a `border-subtle` edge) fold it.
  - Signed in: under them, a stacked profile (52 pt avatar, callsign in mono bold 20/26, email, ID and plan chips). An Account row sits at the bottom (44 pt, `border` outline, `account-outline`, bold "Account", muted chevron).
  - Signed out: the NOT SIGNED IN pill, "Sign in to join your team" (22/28), "Get a callsign your team can see and share missions." (15/22 muted). Sign in (amber) and Create account (outlined) are stacked at the bottom, 44 pt each.
  - What sits under the top row scrolls when it needs more room.
- **Rail, folded** (68 pt wide): › at the top (with the amber nudge dot when signed out), then:
  - Signed in: a 44 pt avatar and the callsign written bottom to top (mono bold 14, 3 pt tracking). A 44 pt Account button sits at the bottom.
  - Signed out: the NOT SIGNED IN pill, turned on its side. A 44 pt amber Sign in button sits at the bottom.
  - Tapping the identity also opens the column.
- **Fold**: 300 ms on the iOS sheet curve. The column narrows while its content fades and slides left, and the rail fades in. The missions widen into the room, and the backdrop narrows with them. The choice is shared with portrait's fold and remembered between launches.
- **Missions header**: sits 6 pt from the top (closer than portrait), and ☰ (the app menu) moves to the end of the MISSIONS row, the top right of the screen. Search and New are as in portrait.

Source: `map/src/features/missions/MissionsScreen.tsx`, `missions/list/MissionsAccountColumn.tsx`, `account-collapse.ts`, `account-parts.tsx`, `MissionsHeader.tsx`.
