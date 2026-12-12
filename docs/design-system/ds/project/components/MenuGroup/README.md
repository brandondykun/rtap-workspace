# MenuGroup, MenuSection, MenuRow, MenuToggle

How a long menu is organized.

- MenuGroup: a titled card. The title row has a 20 pt `accent` icon and `title-lg` text. The card is `surface-raised` with a `border` edge, 12 pt corners and 16 pt top padding. Groups sit 16 pt from the panel sides with 24 pt after each.
- MenuSection: a `section-label` (UPPERCASE, `text-muted`) over its content, with 16 pt side and bottom padding and an 8 pt gap. A short mono note can sit at the right of the label row. A hint under a control is 12 pt `text-muted`.
- The example is Settings' real MGRS grid group: the toggles (labels and 100 m lines show only while the grid is on), then Grid color as seven swatches and Line strength.
- MenuRow: a tappable row with a 20 pt icon, a `body` label, an optional muted detail and a muted chevron. It is `surface-raised` with a `border` edge, 12 pt corners and 12 × 16 pt padding.
- MenuToggle: a `body` label and the native switch. The track is `border` when off and `accent` when on, and the thumb is `text`.

Source: `map/src/components/menu/MenuGroup.tsx`, `MenuSection.tsx`, `MenuRow.tsx`, `MenuToggle.tsx`.
