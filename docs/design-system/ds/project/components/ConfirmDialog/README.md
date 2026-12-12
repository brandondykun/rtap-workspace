# ConfirmDialog

A centred confirmation over a `surface-chrome` dim. Tapping outside cancels.

- The card: `surface-raised` with a `border` edge, 16 pt corners and 20 pt padding, at most 384 pt wide and 24 pt from the screen sides.
- A `title-lg` question, then a `body` message in `text-muted` saying what will happen.
- Buttons: an outlined Cancel on `surface`, and a confirm that is `danger-strong` with `text` bold (destructive, the default) or `accent` with `on-accent` (`tone="accent"`, a choice that is not destructive).
- With a second way to go ahead, the buttons stack in the order confirm, second action (red), Cancel.
- If the action fails, the error shows under the message in `caption` `danger`, and the dialog stays open to retry.
- Use it sparingly. The app uses it for Reset code ("Reset the code? The old code stops working." / Reset), Cancel request and Delete overlay?, and with `tone="accent"` for Open view-only and combining accounts. `cancelLabel` renames Cancel. Confirming a mission action (End sharing, Leave, Delete) is a SheetConfirm in a sheet instead.

Source: `map/src/components/ui/ConfirmDialog.tsx`.
