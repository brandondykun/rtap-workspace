# SheetQr (code display pattern)

A sheet that shows a code to scan or type: Mission code, and My code (your public ID). Always with a ✕.

- **QR tile**: a light `qr-background` square with 8 pt corners and dark `qr-module` modules, up to 264 pt wide in portrait (220 in landscape). While loading or failed it is `surface-input` with a `border` edge; failed shows `qrcode-remove` at 48 pt, muted. (The previews' QR codes are real: they encode the app's own `rtap:j1:` and `rtap:u1:` values.)
- **Text**, centred under it in portrait: the code in mono bold 24 with 4 pt tracking ("K7MQ-4XRT"), the mission name in mono 14 `text-muted`, a semibold `body` heading, and a `caption` hint.
- **Footer** under a `border-subtle` line: buttons sized to their content, with an 18 pt icon and a 14 pt semibold label, `surface-raised` with a `border` edge (Copy, which becomes Copied, and Share). The host also gets a hint and "Reset code" (confirmed in a ConfirmDialog). A member sees who approves instead.
- **My code**: the public ID large, "Your QR code", then "A teammate scans it in RTAP to invite you to their mission, or types the ID above. Turn your screen brightness up if it won't scan."
- **Landscape**: the tile beside the text column.

Source: `map/src/features/sharing/ui/QrSheet.tsx`, `sharing/MissionCodeScreen.tsx`, `account/MyCodeScreen.tsx`.
