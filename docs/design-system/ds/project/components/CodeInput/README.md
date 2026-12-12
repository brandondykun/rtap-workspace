# CodeInput

Boxes for a short code, one character each: the 6-digit email code, or the 8-letter mission code shown as "K7MQ – 4XRT".

- Boxes share the width equally, 12 pt apart (6 pt apart for more than 6). Each box is `surface-input` with a `border` edge and 12 pt corners, at least 56 pt tall (48 for more than 6).
- A typed character is JetBrains Mono bold, 30/36 (24/32 for more than 6), in `text`.
- The next empty box, while focused, has an `accent` border and a static 2 × 28 pt `accent` caret.
- `group`: a 10 × 2 pt `text-muted` dash between groups.
- Error: every box gets a `danger` border, with the reason 8 pt under them in mono 14 `danger`: "Invalid code. Double check the code and try again."
- A label above it is mono bold 12 with 2 px tracking, `text-muted` (CODE). The mission-code sheet adds a `caption` hint under it: "Ask the host for it: it's under the QR on their Mission code screen."

Source: `map/src/components/ui/CodeInput.tsx`, `map/src/features/sharing/JoinCodeSheet.tsx`, `map/src/features/account/ConfirmEmailScreen.tsx`.
