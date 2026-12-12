# MissionsAccount

The top of the Missions list in portrait: who is signed in, or the prompt to sign in. It folds to one row and the app remembers that between launches. Every Missions design starts with one of these four states.

- **Top row** (44 pt): on the left, RTAP (`page-top`) while the details are open; folded, the **callsign chip** takes its place. Signed out, the **NOT SIGNED IN pill** is always there. The ☰ app menu button (26 pt icon) sits on the right.
- **Callsign chip** (signed in, folded): a 36 pt pill, `surface` with a `border` edge, round ends. It holds a 26 pt round avatar (4 pt inset, concentric with the end), the callsign in mono bold 14 UPPERCASE with 2 pt tracking, a 1 × 20 pt `border` rule and a muted 18 pt `chevron-down`. Tapping it opens the details.
- **NOT SIGNED IN pill** (signed out): a 36 pt round-ended outline pill (`border`, no fill). A hollow 8 pt muted dot, NOT SIGNED IN in mono bold 11 with 2 pt tracking, a 16 pt rule, then a chevron that points up while open and down while folded. Folded, an amber 12 pt nudge dot sits on its top-right corner (ringed in `surface-sunken`) so signing in isn't forgotten.
- **Details, signed in** (16 pt below the row): a 60 pt avatar (16 pt corners, `surface-raised`, initials in mono bold 24). Beside it, the callsign in mono bold 24/30 UPPERCASE, the email in 16 `text-body`, then two chips: **ID** (mono 13, muted ID, bold value, amber copy icon; tap copies, "Copied" for 2 s) and **plan** (amber star with SQUAD · 9, or a muted outline star with FREE, plus any unused Op Passes; tap opens Plans). A 40 pt round ⌃ button on the right folds it. The avatar and name open Account.
- **Details, signed out**: "Sign in to join your team" (20/26 bold), "Get a callsign and share missions with your team." (14/20 muted), then Sign in (amber, `login` icon) and Create account (outlined) side by side, 42 pt tall. With two or more accounts on the device, an account picker sits above the prompt.
- **Avatar badge**, in the bottom-right corner, ringed in `surface-sunken`: a red ! while the email isn't confirmed, else an amber star for a subscription or an amber ticket for an Op Pass. With none of these there's no badge. On the chip it's a plain 10 pt dot.
- A `border-subtle` divider runs edge to edge 24 pt under open details. Folded, there's no divider, and MISSIONS follows the row.
- While searching, the details fold away and the top row stays. A build with no account server shows only RTAP and ☰.
- **Landscape**: the same content becomes a left column (32% of the width) that folds to a rail.

Source: `map/src/features/missions/list/MissionsAccountPanel.tsx`, `account-parts.tsx`, `MissionsAccountColumn.tsx`, `PhoneAccountPicker.tsx`.
