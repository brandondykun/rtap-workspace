# Tags and badges (which one to use)

Small labels that state something, not actions. Pick by what they say:

| Says | Use |
| --- | --- |
| A mission's run or where it lives | run and place tags (LIVE, STOPPED, ENDED, NOT STARTED, ON DEVICE, SYNCED, LAST) |
| Something is in force | a green status badge: CURRENT (a plan), CONFIRMED (an email) |
| Which row is you / is hidden | YOU, HIDDEN |
| Account facts you can act on | the ID and plan chips |
| Who is signed in, folded | the callsign chip / NOT SIGNED IN pill |
| A readout's source | CTR, ME, OP, AVG, HELD |
| A name on the map | map chips |

- Tags are UPPERCASE; mono for codes, states and names.
- Colour follows meaning: green running / in force, red stopped or wrong, amber the current focus, `self` blue for you, muted otherwise.
- Don't make a new tag style. If none fits, say so in a note.

**Worth tidying in the app:** CURRENT and CONFIRMED say the same kind of thing in two different sizes (10 vs 12 pt text, 6 vs 8 pt corners, one filled); one style would do.

Source: `MissionCard.tsx` / `RunTag.tsx`, `PlansScreen.tsx`, `AccountScreen.tsx`, `TeamMenu.tsx`, `IdentityBlock.tsx`, `account-parts.tsx`, `ReadoutDock.tsx`, `map/src/features/map/layers/styles.ts`.
