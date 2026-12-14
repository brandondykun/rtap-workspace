# RequestCard

The user's own request to join a mission, at the end of JOINED on Missions (where the mission lands once approved): a mission card still to come.

- **Shape**: the mission card's 16 pt corners, 16 × 14 pt padding and a 16 pt gap. The edge is a 2 pt dashed line with short dashes (4 on, 2 off), the same thickness on every side.
- **Waiting**: an `accent` dashed edge on `accent-wash`. A 52 pt tile (14 pt corners) on `accent-selected-tag` holds a 28 pt `accent` `clock-outline`. The mission's name in `title-lg` on one line, then "Waiting for approval" in 14 semibold `accent`. Cancel asks first (a sheet), then withdraws the request.
- **Declined**: the same shape, plain: a `border` dashed edge on 60% `surface`, a `surface-raised` tile with a `danger` `close-circle-outline`, "Declined" in `text-muted`, and Dismiss (no question) to clear it.
- **Button**: 44 pt tall, 8 pt corners, `surface-raised` with a `border` edge, 16 pt sides, 14 semibold `text`.
- Cards in the list are 10 pt apart.

Source: `map/src/features/sharing/MyRequests.tsx`, `map/src/components/ui/DashedOutline.tsx`.
