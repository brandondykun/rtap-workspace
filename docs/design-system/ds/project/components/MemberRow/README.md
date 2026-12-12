# MemberRow

A teammate in the Team menu: their map marker, callsign and what their location is doing.

- Row: 12 pt vertical padding, 12 pt gap; rows after the first have a `border` hairline above.
- Marker (19 pt), matching the map: your own is the `self` disc with a white ring and a dark arrow; a teammate's is the disc, with a dark centre dot when their last position came from the background, at 50% when stale, and an empty muted ring when they aren't sharing.
- Callsign in mono bold 16/24. Your own row sits first in its own card (`surface-sunken`, `border` edge, 12 pt corners, 12 pt sides) with a YOU pill (`self-subtle`, mono bold 12 `self`).
- Status, one line in 14 `text-muted`: "**Active** · map open" / "· in the background" / "· sharing your location" with Active bold in `success`; "Last seen 12 min ago · had the map open"; "Not sharing their location" (that row can't be tapped).
- Order: you, then active (by name), then last seen, then not sharing. While the mission isn't running, a muted line says "Locations show while the mission is running."

Source: `map/src/features/team/menus/TeamMenu.tsx`, `map/src/features/team/TeamStatus.tsx`, `TeamMarkerIcon.tsx`, `roster.ts`.
