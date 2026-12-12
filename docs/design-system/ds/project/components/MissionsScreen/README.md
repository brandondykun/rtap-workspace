# MissionsScreen

The Missions list, the app's home before a mission opens, and its empty state. The account area at the top is MissionsAccount.

- **Ground**: `surface-sunken` with the topographic Backdrop (page strength) behind the whole screen in portrait, placed full-bleed from the top-left corner. Content has 16 pt sides.
- **Top**: MissionsAccount: RTAP or the callsign chip / NOT SIGNED IN pill, and ☰, with the account details or sign-in prompt folding under them.
- **Header**: MISSIONS in mono bold 28/34 with 1 pt tracking, then a 44 pt search button (`surface-raised` with a `border` edge) and the amber New button (44 pt, `plus` 22 and a bold "New"). Search and New show only once there are missions. Search opens a field ("Search by name") with Cancel below the header.
- **Filters**: 36 pt pills, All / Hosting / Joined / Personal, each with a mono count. The picked one has an `accent` border on `accent-selected`. A sort button (swap-vertical) toggles Recent and Oldest.
- **Sections**, in order Hosting, Joined, Personal: a 16 pt muted icon, the heading in mono bold 11 with 3 pt tracking ("HOSTING  ·  2"), and a `caption` hint: "You own these and share them with your team." / "Hosted by someone else. You see what they share." / "Just for you, not shared yet. Start one to bring your team in." Joined has a small "+ Join" button. Cards are 10 pt apart.
- **Empty group card** (under All, for Hosting or Joined with none): a dashed `border` card on 60% `surface` with a 44 pt `accent` icon tile, a bold title, a `caption` line and an amber action with an arrow. Examples: "Host a mission" / "Create a mission, then share it with your team." / Create; "Join a mission" / "Scan or type your host's mission code. It's free." / Join. An empty Personal section says "None yet. Tap New to make a mission: it stays on this device unless you sync it or start sharing it."
- **Notices** above the list use the info toast's colors as a card, with a dismiss ✕.
- **No missions yet**: centred a little above the middle, at most 440 pt wide. A 56 pt dashed tile with `map-outline`, "No missions yet" in `title-2xl`, the body "A mission is a map for one operation or training day. Keep it on this device, or share it with your team.", then "Create mission" (amber, 48 pt) and "Join a mission" (outlined, 48 pt), and the link "How RTAP works".
- **Landscape**: see MissionsLandscape. The account area becomes a column on the left that folds to a rail.

Source: `map/src/features/missions/MissionsScreen.tsx`, `missions/list/MissionsHeader.tsx`, `EmptyGroupCard.tsx`, `NoticeCard.tsx`, `map/src/features/onboarding/EmptyMissions.tsx`.
