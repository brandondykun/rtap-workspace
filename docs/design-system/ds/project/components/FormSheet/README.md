# FormSheet

The inside of the app's form sheet: a route shown with `presentation: 'formSheet'` and sized to its contents, like New mission. Every sheet in the app is one of these, never a hand-built modal.

- `surface` with 16 pt sides, 40 pt top padding (room for the grabber) and 32 pt bottom padding, with a 16 pt gap between the parts.
- Title: `sheet-title` (20 bold), sentence case.
- `closeButton`: a ✕ beside the title, only for a sheet with no Cancel of its own. It is 44 pt, `surface-raised` with a `border` edge and 12 pt corners.
- A form ends with SheetButtons (Cancel and the amber action).
- iOS draws the sheet, its grabber and its corners. Android gets a 32 × 4 pt grabber (`text-muted` at 40%) and 28 pt top corners.
- `scroll`: rows that can run taller than the screen scroll under a fixed title.
- Sheets open sized to their content. Portrait shows the dimmed screen above; iPhone landscape shows them full screen.

**The app's sheets, by pattern.** A new sheet should follow one of these.
- **Form with SheetButtons** (this card): New mission (a clearable name field, then Cancel / Create; errors "Enter a mission name." or "Could not create the mission. Try again."), Rename mission ("Save"), Enter mission code ("Request to join") and Invite by ID ("Send invite"), both with a CodeInput and a `caption` hint, Callsign and rank and Name and rank (several fields, with a ✕ because the keyboard can cover Cancel), and Start with / Use an Op Pass (radio cards; see SheetChoices).
- **Actions list** (SheetActions): a mission's ⋯ sheet and the app Menu.
- **Code display** (SheetQr): Mission code and My code.
- **Picker** (SheetChoices): Join a mission (choice rows) and Start with (radio cards).
- **Confirm** (SheetPoints / SheetConfirm): End sharing?, Leave {mission}? (stacked: Keep a copy, Leave without a copy, Cancel), Delete {mission}?, Force remove?, Stop everyone's location sharing?, Keep on this device only?, Sharing needs a plan or pass ("Not now" / "See plans →"), Share in the background ("Not now" / "Continue"), and Join a mission when signed out ("Sign in →" over "How RTAP works"). These have no ✕.

Source: `map/src/components/ui/FormSheet.tsx`, `map/src/app/_layout.tsx` (the sheet routes), `map/src/features/missions/MissionNameForm.tsx`, `map/src/features/sharing/InviteByIdScreen.tsx`.
