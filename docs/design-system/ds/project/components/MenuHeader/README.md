# MenuHeader

The header of every map menu (the Panel): an outlined leading action (Cancel, Close or Back), a centred UPPERCASE title, and a trailing amber primary button. Inside a Panel it stays pinned above the scrolling content.

- Row padding is 8 × 16 pt. Each side is at least 80 pt, so the title stays centred.
- Every header button is 32 pt tall (`header-button-height`) with 12 pt corners. Leading: `surface-raised` with a `border` edge, `button` type. Trailing primary: an `accent` fill with `on-accent` bold text.
- Title: `header-title` type (16 bold, UPPERCASE, 1 pt tracking), alone (Team has no member count).
- Instead of a primary: an outlined icon button for a tool (on: `accent` icon on `accent-selected`), a status box, or an amber badge (RTAP on the main menu).
- An icon button can carry a CountCircle at its top right, 8 pt out past the corner: Team's Manage team shows how many join requests wait ("Manage team, 2 requests waiting").
- A hairline (`border-subtle`) shows under it once the content scrolls.

Source: `map/src/components/menu/MenuHeader.tsx`, `map/src/components/menu/Panel.tsx`, `map/src/components/ui/CountCircle.tsx`.
