# SheetChoices (picker pattern)

A sheet that asks the person to pick one way forward.

- **Choice rows** (Join a mission): separate cards, not one LinkGroup. Each is `surface-raised` with a `border` edge, 12 pt corners and 12 pt padding: a 44 pt `surface` tile (8 pt corners) with a 22 pt `accent` icon, a bold `body` title over a `caption` line in `text-muted`, and a muted chevron. A `body` message in `text-muted` sits above them. Example: "Scan QR code" / "Point your camera at the code on your host's device."; "Enter code" / "Type the 8-character code your host sent you."
- **Radio cards** (Start with, Use an Op Pass): at least 64 pt, 16 pt corners and 16 × 12 pt padding, `surface` with a `border` edge, or an `accent` border on `accent-selected` when picked. A 24 pt radio (2 pt `text-muted` ring, or filled `accent` with a dark dot) sits before the name in mono bold 14 UPPERCASE with 2 pt tracking, over a mono 14 detail in `text-muted`. They end with SheetButtons ("Start sharing" / "Use pass").
- The radio-card copy in the preview other than the hint is an example: the real details come from the account's plan and passes.

Source: `map/src/features/sharing/JoinChoiceSheet.tsx`, `sharing/CoverSheet.tsx`, `sharing/messages.ts`.
