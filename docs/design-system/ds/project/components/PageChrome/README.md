# PageChrome

The standard chrome for every full screen that is not the map (account screens, Team, About).

- Backdrop: `surface-sunken` with the topographic Backdrop at page strength (grid 5% `text`, contours 8% `accent`), full-bleed behind everything.
- Pinned top bar, at least 44 pt, 12 pt below the safe area: RTAP centred in `page-top` (UPPERCASE, 6 px tracking, `text-muted`), or the page's name on screens reached from inside the app (ACCOUNT, PLANS). A back chevron (32 pt) at the left, and an optional 28 pt action at the right (Account's My code, Team's mission code). On a page shown as a modal, the chevron becomes a 28 pt ✕ labelled Close.
- Over the title, an eyebrow in `eyebrow` type: `accent` ◆ plus UPPERCASE text, or `danger` for a warning.
- The eyebrow sits 48 pt under the top bar, the title 8 pt under it in `mono-display` (36/44; `mono-display-compact` in landscape or on Plans), and the subtitle 12 pt under that in mono 16/24 `text-muted`.
- The form starts 36 pt below, with 20 pt between fields. Each field has an UPPERCASE mono label above it (12 bold, 2 pt tracking, `text-muted`), with an optional amber mono action at the right ("Forgot?"), over a large mono TextField.
- Page buttons (AuthButton): primary is at least 56 pt, `accent` with 16 pt corners and 24 pt sides, its UPPERCASE mono bold label (3 pt tracking) at the left and a 24 pt icon at the right (`arrow-right` by default). Secondary is an outline, at least 48 pt, with a centred mono bold 14 label (2 pt tracking). Danger fills `danger-strong`. An OR rule can sit between them.
- A footer can sit pinned low and centred ("New to RTAP? Create account").
- A `border-subtle` line shows under the top bar once content scrolls under it.
- Sides are 16 pt in portrait. Landscape puts the title in a left column (49% of the width).

Source: `map/src/components/ui/PageChrome.tsx`, `map/src/features/account/ui/AuthScreen.tsx`, `AuthField.tsx`, `AuthButton.tsx`, `map/src/features/account/SignInScreen.tsx`.
