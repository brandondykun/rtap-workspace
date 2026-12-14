# SheetActions (the ⋯ sheet pattern)

A sheet of actions on one thing, as rows of a LinkGroup. A mission's ⋯ sheet (opened from its ⋯ or a long press) and the app's Menu use it.

- **Header** in place of the title: a 56 pt mission thumbnail (12 pt corners), the name in `sheet-title` on one line, and under it the run tag (LIVE, STOPPED…) with "You host · " or "Host {callsign} · " in `text-body` and the member count in mono bold ("4/9", `accent` when full). A personal mission says "Only on this device" or "Synced to the cloud" in `text-muted`. A ✕ sits beside it.
- **Mission code card** (shared missions): `surface-sunken` with a `border` edge, 16 pt corners and 16 pt padding. MISSION CODE in mono bold 11 with 3 pt tracking, `text-muted`, over the code in mono bold 24, then 44 pt Copy and Share buttons (Copy turns into a green check).
- **Rows** (compact LinkGroup), in order, as they apply: Sync to cloud ("Back it up and use it on other devices"), Keep on this device only ("Stop syncing it"), Manage team (`account-cog-outline`, "Members, invites and code", with the count of join requests waiting when there are any), Rename ("Give it a new name"), then Delete ("Delete this mission") or Leave ("Asks first; you can keep a copy") in `danger`.
- **Share button**: 56 pt with 12 pt corners. Start sharing is `accent` with a dark disc holding play; End sharing is `danger-strong` with stop. Under it, a centred `caption`: "Your team sees this map live once you start.", or while live a green dot and **Live** for 1 h 12 m · your team sees updates as they happen.
- If sharing has run out, a warning card (`surface` with a `border` edge, `cloud-alert-outline` in `accent`, "See plans" in bold `accent`) sits above the rows.
- **Steps stay in the sheet**: Rename swaps the rows for a name field and SheetButtons ("Save"); a confirm swaps them for SheetConfirm with a plain title, and the ✕ goes.
- **Landscape**: two columns, with the share button and code card on the left, and the warning and rows on the right.
- **App menu**: title "Menu", ✕, a full-size LinkGroup with Account ("Sign in or create an account", or the account's email), How RTAP works ("Host a mission, or join one"), and About ("Toolbar guide · version 1.0.0").

Source: `map/src/features/missions/MissionActionsSheet.tsx`, `missions/sheet/MissionSheetParts.tsx`, `sharing/ui/MissionCodeCard.tsx`, `sharing/ui/ShareButton.tsx`, `app-menu/AppMenuScreen.tsx`.
