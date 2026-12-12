# CardRows

Account's grouped rows: a mono section title over a card of rows split by hairlines. Use them for settings-like facts about the user, each with one action.

- Section: the title in mono bold 14, UPPERCASE with 4 pt tracking, `text-muted`, 12 pt above its card. Sections sit 32 pt apart.
- Card: `surface` with a `border-subtle` edge and 16 pt corners; rows split by `border-subtle` hairlines.
- Row: at least 52 pt, 10 × 16 pt padding, 16 pt gaps. An optional lead (a 24 pt `text-muted` icon, `accent` for the plan, or the 52 pt Avatar), then a label over a value, then one action.
  - Label: mono bold 12, UPPERCASE with 2 pt tracking, `text-muted`. Value: 18 semibold `text` (mono bold 20 with 2 pt tracking for an ID; the callsign in mono bold 24). A detail line under it in 14 `text-muted`. A row that is itself the action (Change password) has a bold value, no label, and a muted chevron.
  - Actions: a 40 pt square button (`surface-sunken`, `border` edge, 12 pt corners, 20 pt icon) to edit or copy; an amber bold link with a chevron ("See plans"); or a status badge (CONFIRMED).
- A note row: an `information-outline` icon and 16 / 24 `text-muted` text over a half-transparent `surface-sunken` wash.
- Editing a value replaces its row with a field and Cancel / Save buttons in place.

Source: `map/src/features/account/AccountScreen.tsx`, `map/src/features/account/ui/AccountParts.tsx`.
