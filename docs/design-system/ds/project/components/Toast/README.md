# Toast

A short message at the top of the screen, at most 444 pt wide. Most leave on their own, with a 2 pt countdown along the bottom edge showing how long they stay. A sticky toast (one that needs reading) stays until dismissed: it has an 18 pt ✕ in its icon colour and no countdown.

- Info: `toast-info` with a `toast-info-border` edge, 14 pt corners and 10 × 11 pt padding. A 34 pt `toast-info-tile` (8 pt corners) holds a `toast-info-icon` icon. The message is `toast` type in `toast-info-text`, the detail `toast-detail` at 80%.
- Error: `danger-subtle` with a `danger` edge, the title bold in `on-danger-subtle`, the detail in `toast-error-detail`, and the toast-error tile, icon, bar and track.
- One part of the message can be set in mono bold (a callsign, a code).
- Every message says what happened and what to do next.

Source: `map/src/components/ui/Toast.tsx`.
