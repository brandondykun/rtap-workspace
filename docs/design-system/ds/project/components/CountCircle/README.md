# CountCircle

How many join requests wait for this user to answer, as an amber circle. The same circle sits on the Team menu's Manage team button and beside the Requests heading on Manage team, so the eye follows it from one to the other.

- 20 pt tall and at least 20 pt wide, fully round, 4 pt sides: `accent` with a 1 pt `surface` edge, the number in 12 bold `on-accent`.
- It never speaks alone: its holder is read with it ("Manage team, 2 requests waiting"; "Requests, 2 requests waiting").
- On a header icon button it sits 8 pt out past the top right corner. On the Requests heading (mono bold 11, 3 pt tracking, `text-muted`) it follows 8 pt after the word, in place of the " · 2" other headings use.
- Elsewhere the same news shows as: a 10 pt `accent` dot on the toolbar's TEAM (Toolbar), a 24 pt count before the chevron on Manage team rows (LinkGroup), and a pill on a mission card's thumbnail (MissionCard).

Source: `map/src/components/ui/CountCircle.tsx`, `map/src/features/sharing/ui/team-parts.tsx` (`TeamSection`), `map/src/components/menu/MenuHeader.tsx`.
