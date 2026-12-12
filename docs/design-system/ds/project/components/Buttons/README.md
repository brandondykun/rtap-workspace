# Buttons (which one to use)

The app has several button styles, each for one place. Pick by where the button sits, not by how it looks:

| Where | Use |
| --- | --- |
| The end of a form sheet | SheetButtons: Cancel and the amber action |
| A menu, panel or sheet body | MenuButton (active for a mode that is on) |
| A bar or card over the map | MenuButton `compact` (40 pt, 8 pt corners); CenterButton for anything at the crosshair |
| Inside a map card's button row | the card buttons: filled main action, outline choice, plain |
| A MenuHeader | its 32 pt buttons: leading Close / Cancel / Back, icon buttons, one amber primary |
| An item's actions | MenuTileButton tiles |
| A full page (account screens, Plans) | AuthButton: 56 pt primary, 48 pt outline secondary, red danger |
| One icon, no label | the square buttons: 40 pt in a card row, the 44 pt sheet ✕ (only without Cancel), 40 pt map buttons |
| Filtering a list | pills; a count button over a list column |
| Destructive | a red outline that arms on the first tap (panels), a red fill (dialogs, confirm sheets) |

- Every button is at least 44 pt to touch (compact ones grow their touch area), has a screen-reader label, and dims to 60% while pressed and 40% when disabled.
- One amber (primary) button per view.
- If none of these fits, say so in a note rather than inventing a new style.

See each component's card for exact sizes.
