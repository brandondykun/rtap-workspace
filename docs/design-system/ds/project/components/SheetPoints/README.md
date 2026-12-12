# SheetPoints and SheetConfirm

How a confirm sheet explains a choice: a few short points with icons instead of a paragraph, then Cancel and the choice.

- Points are 12 pt apart. Each has a 32 pt tile with 8 pt corners and an 18 pt icon, then the text in `body` `text`, 4 pt down to line up with the tile. Key words are bold.
- Tones: plain (a `surface-raised` tile, `text-muted` icon), good (a `success-subtle` tile, `success` icon), danger (a `danger-subtle` tile, `danger` icon, and the whole line semibold `danger`).
- SheetConfirm: the points, then the buttons 20 pt below (a 12 pt gap plus 8), Cancel first and the choice 1.6 times as wide. Buttons have 12 pt corners and bold labels, with an optional 18 pt icon before the label or an arrow after it. The choice is `accent` (`on-accent` label) or `danger-strong` (`text` label). Cancel is `surface` with a `border` edge. With a second option they stack: choice, second, Cancel.
- Example, End sharing: "Your team can **look but not change** anything." / "**Live locations turn off** for everyone." / good: "**Everything is kept.** Start sharing again to pick up where you left off." Confirm: "End sharing", red.

Source: `map/src/components/ui/SheetPoints.tsx`, `map/src/features/sharing/messages.ts`.
