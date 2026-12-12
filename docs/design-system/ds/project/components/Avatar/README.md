# Avatar

Who an account is, at a glance: initials in a rounded square, with a badge in the corner for the account's state. Used in the Missions account header and column, the landscape rail, the callsign chip and Account.

- Sizes: 60 pt (portrait account header) and 52 pt (landscape column, Account's callsign row) with 16 pt corners; 44 pt (rail) with 12 pt corners; 26 pt round (the callsign chip).
- `surface-raised`, with the callsign's initials in mono bold (24 / 20 / 16 / 10 pt): the first two letters of one word, or the first letter of each of two ("VIPER 2" → V2). With no callsign, an `account-outline` icon instead.
- Badge, bottom right, most pressing first: a red ! (`danger`, glyph `on-danger-subtle`) while the email isn't confirmed; else an amber star for a running subscription; else an amber ticket for an Op Pass not used yet or still running; else none. 22 pt with a 12 pt glyph on the large sizes, 18 / 10 on the rail, a plain 10 pt dot on the chip.
- The badge's 3 pt ring is the colour of the ground behind the avatar (`surface-sunken` on Missions, `surface` in Account's card), so it looks cut out of the corner.
- Its screen-reader label names the badge ("Squad subscription", "Email not confirmed", "No plan").

Source: `map/src/features/missions/list/account-parts.tsx` (Avatar, avatarBadge), `map/src/features/missions/format.ts` (initials).
