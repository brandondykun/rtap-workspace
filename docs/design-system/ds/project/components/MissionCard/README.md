# MissionCard

One mission in the Missions list. Tap opens it; ⋯ or a long press opens its ⋯ sheet.

- **Card**: 16 pt corners, 12 pt padding and a 16 pt gap, `surface` with a `border-subtle` edge. The last-opened mission looks the same except for a LAST tag after its name (`accent` dot and text on `accent-selected-tag`).
- **Requests waiting** (missions you can approve requests for: you host, or members can add people): an `accent` pill on the thumbnail's top right corner, 9 pt out past it. 30 pt tall, fully round, a 3 pt `surface-sunken` ring so it reads cut out of the card, 7 pt sides: a 14 pt `account-clock` and the count in mono bold 13, both `on-accent`. Read as "2 requests waiting"; tapping it opens Team (the rest of the card still opens the map).
- **Thumbnail**: a 62 pt snapshot of the mission's map (12 pt corners). With no snapshot yet: a dashed `border` on `surface-input` with a muted `map-outline`. (Previews use a stand-in map.)
- **Text**, 4 pt apart:
  - name in `title-lg` on one line
  - shared missions only: the role (16 pt muted icon, then "You host" or "Host {callsign}" in `text-body`), then " · " and the member count in mono bold ("6/9", `accent` when full), then " members"
  - a run or place tag, then when it was last active (live: "7 h ago"; stopped: "By itself · 2 d ago" or "Op Pass ran out · …"; ended: "By you · 7 h ago" or "By its host · 2 d ago"; personal: "Opened 3 d ago", "Never opened") in `caption` `text-muted`
  - counts: units (`rhombus-outline` in `friendly`), points (`map-marker-outline` in `accent`), lines (`vector-polyline`, muted), shapes (`pentagon-outline` in `hostile`), each a 16 pt icon and a semibold number; or "Empty — nothing plotted yet". A sync mark follows when not synced: "Waiting to upload" (`cloud-upload-outline`, amber) or "Needs fixing" (`alert-circle-outline`, red).
- **Tags**: mono bold 11, UPPERCASE with 1.5 pt tracking, 6 pt corners, 2 × 8 pt padding. LIVE is green with a dot, STOPPED red with a pause, ENDED muted with a square, NOT STARTED muted with a hollow dot. Personal missions get ON DEVICE (cellphone) or SYNCED (cloud check). LAST is amber on `accent-selected-tag`.
- A card that didn't sync is dimmed to 50%, says "Didn't sync. It's saved on this device.", and offers "Try again".

Source: `map/src/features/missions/list/MissionCard.tsx`, `MissionThumb.tsx`, `RunTag.tsx`, `CategoryCounts.tsx`, `map/src/features/sync/ui/SyncMarkLabel.tsx`.
