# PageForm (AuthField and AuthButton)

The fields and buttons of full pages: Sign in, Create account, Account's edits, Delete account, Plans.

- Field: an UPPERCASE mono bold 12 label with 2 pt tracking in `text-muted`, an optional amber mono 14 action at its right ("Forgot?"), 8 pt above a large mono TextField (52 pt, 16 pt text). An error or hint sits under it in mono 14, `danger` or `text-muted`. Fields are 20 pt apart.
- Primary button: at least 56 pt, `accent`, 16 pt corners, 24 pt sides. Its label is UPPERCASE mono bold 16 with 3 pt tracking at the left, with a 24 pt icon at the right (`arrow-right` unless the action has its own: `star-outline` to subscribe, `ticket-outline` to buy).
- Secondary: an outline (`border`), at least 48 pt, with a centred mono bold 14 label (2 pt tracking) and an optional 20 pt `accent` icon.
- Danger: `danger-strong` fill, centred label and icon, for Delete account.
- An OR rule (mono 12, 2 pt tracking, `border` lines) can separate two ways to go on.
- Error messages say what happened and what to do next.

Source: `map/src/features/account/ui/AuthField.tsx`, `AuthButton.tsx`, `AuthScreen.tsx`.
