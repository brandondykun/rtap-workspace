"""Writes the RTAP design system's component previews, READMEs and icon set under <root>/project."""
import json, os, sys

root, icon_file = sys.argv[1:3]
P = f'{root}/project'
ICONS = json.load(open(icon_file))


def ic(name, size=20, cls=''):
    return f'<svg class="rt-icon {cls}" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def xh(size=38, outline=False):
    # CrosshairGlyph: at 38 the arms are 1.5 thick and 14 long from each edge with a 4 dot; at smaller sizes they
    # scale, but the arms are never thinner than 1 pt and the dot never smaller than 2 pt (CrosshairGlyph.tsx).
    o = ' rt-crosshair--outline' if outline else ''
    k = size / 38
    line, arm, dot = max(1, 1.5 * k), 14 * k, max(2, 4 * k)
    mid = (size - line) // 2  # on whole pixels, as the app lays it out (a line on a half pixel blurs)
    f = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
    return (f'<svg class="rt-crosshair{o}" width="{size}" height="{size}" viewBox="0 0 {size} {size}" aria-hidden="true">'
            f'<rect class="arm" x="{f(mid)}" y="0" width="{f(line)}" height="{f(arm)}"/><rect class="arm" x="{f(mid)}" y="{f(size - arm)}" width="{f(line)}" height="{f(arm)}"/>'
            f'<rect class="arm" x="0" y="{f(mid)}" width="{f(arm)}" height="{f(line)}"/><rect class="arm" x="{f(size - arm)}" y="{f(mid)}" width="{f(arm)}" height="{f(line)}"/>'
            f'<circle class="dot" cx="{f(mid + line / 2)}" cy="{f(mid + line / 2)}" r="{f(dot / 2)}"/></svg>')


HEAD = '''<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700;800&amp;display=swap">
<link rel="stylesheet" href="../../tokens.css">
<link rel="stylesheet" href="../bundle.css">
<style>
html, body { margin: 0; background: var(--surface); }
.stage { padding: 16px; display: flex; flex-direction: column; gap: 16px; }
.cap { font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--text-muted); margin-bottom: 6px; }
.rowx { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
</style>
</head>
<body>
'''
TAIL = '\n<script>/* static rendition: no behaviour */</script>\n</body>\n</html>\n'


def comp(name, group, height, body, readme, subtitle=''):
    d = f'{P}/components/{name}'
    os.makedirs(d, exist_ok=True)
    sub = f' subtitle="{subtitle}"' if subtitle else ''
    open(f'{d}/preview.html', 'w').write(f'<!-- @dsCard group="{group}" height={height}{sub} -->\n' + HEAD + body + TAIL)
    open(f'{d}/README.md', 'w').write(readme.strip() + '\n')


def cap(t):
    return f'<div class="cap">{t}</div>'


# ---------------------------------------------------------------- Brand
comp('CrosshairGlyph', 'Brand', 150, f'''<div class="rt stage">
<div class="rowx" style="gap:28px">
<div>{cap('38 · map')}{xh(38)}</div>
<div>{cap('38 · outline')}<div class="rt-map" style="padding:10px;border-radius:8px;background:#d9d6cf">{xh(38, True)}</div></div>
<div>{cap('18 · button')}{xh(18)}</div>
<div>{cap('14 · compact')}{xh(14)}</div>
</div>
</div>''', '''
# CrosshairGlyph

THE crosshair: white arms (`text`) with an amber centre dot (`accent`), used everywhere the app draws or refers to the crosshair: the map centre, CTR buttons, CTR readouts and guides.

- Geometry at its full 38 pt size: four arms 1.5 pt thick and 14 pt long, starting at the edges, and a 4 pt dot in the middle. Everything scales with `size`, but the arms are never thinner than 1 pt and the dot never smaller than 2 pt.
- `size`: 38 on the map, 18 in a CenterButton, 14 in a compact one or a CTR lead.
- `outline`: a dark 1-device-pixel edge (`point-symbol-halo`) so it reads over snow. Use it over the map.
- Override the colors only where amber would vanish, such as on an amber fill.
- Never draw a crosshair any other way: no `crosshairs` icon, no plus sign.

Source: `map/src/components/ui/CrosshairGlyph.tsx`. Static rendition: an SVG on a 38 × 38 viewBox.
''')

# ---------------------------------------------------------------- Actions
comp('MenuButton', 'Actions', 200, f'''<div class="rt stage">
<div>{cap('standard · active · disabled')}<div class="rowx">
<button class="rt-btn">{ic('map-outline',18)}Map</button>
<button class="rt-btn rt-btn--active">{ic('ruler',18)}Measure</button>
<button class="rt-btn" disabled>{ic('share-variant-outline',18)}Share</button>
</div></div>
<div>{cap('compact · icon only · glass over the map')}<div class="rowx rt-map" style="padding:10px;border-radius:12px">
<button class="rt-btn rt-btn--compact">{ic('pencil-outline',16)}Edit</button>
<button class="rt-btn rt-btn--compact rt-btn--active">{ic('eye-outline',16)}Shown</button>
<button class="rt-btn rt-btn--compact" aria-label="Layers">{ic('layers-outline',16)}</button>
<button class="rt-btn rt-btn--compact rt-btn--glass">{ic('my-location' if 'my-location' in ICONS else 'crosshairs-gps',16)}Me</button>
</div></div>
</div>''', '''
# MenuButton

The secondary button: an icon (or a custom glyph) and a label on `surface-raised`, with a 1 pt `border` edge, 12 pt corners and 12 × 16 pt padding. The label is semibold at 14 pt (`button-sm`): the app sets no size, so it takes React Native's 14 pt default.

- `active`: a mode that is on. `accent` border, `accent-selected` fill, and the icon and label in `accent`.
- `compact`: for bars over the map and map cards. At least 40 pt (`control-height`), 8 pt corners, a 16 pt icon and `button-sm` type.
- `iconOnly`: hides the visible text. The label stays as the screen-reader name.
- `glass`: floats alone over the map. `surface-glass`, no border, with a soft halo on the text.
- Disabled is 40% opacity. Pressed is 60% opacity, the app's only press feedback.
- The amber primary action is not a MenuButton. It goes in the MenuHeader's trailing place, a SheetButtons pair or a map card's filled button.

Source: `map/src/components/menu/MenuButton.tsx`.
''')

comp('CenterButton', 'Actions', 110, f'''<div class="rt stage"><div class="rowx">
<button class="rt-btn">{xh(18)}CTR</button>
<button class="rt-btn rt-btn--compact">{xh(14)}CTR</button>
</div></div>''', '''
# CenterButton

The standard button for acting at the crosshair: a CrosshairGlyph and the text CTR, built on a MenuButton.

- Use it for every action that places or reads something at the crosshair (Add at center, Plot at center).
- `label` is what a screen reader hears ("Add at center"). The visible text is always CTR.
- `compact`: a 14 pt glyph, for bars and cards. Otherwise the glyph is 18 pt.

Source: `map/src/components/menu/CenterButton.tsx`.
''')

comp('SheetButtons', 'Actions', 150, f'''<div class="rt stage">
<div>{cap('cancel + amber action')}<div class="rt-actions"><button class="rt-btn">Cancel</button><button class="rt-btn rt-btn--primary">Create</button></div></div>
<div>{cap('destructive · one button: before, then after the first tap')}<div class="rt-actions rt-actions--stack"><button class="rt-btn rt-btn--danger-outline">{ic('trash-can-outline',18)}Delete mission</button><button class="rt-btn rt-btn--armed">{ic('trash-can-outline',18)}Tap again to delete</button></div></div>
</div>''', '''
# SheetButtons

A form sheet's Cancel and its amber action, side by side at equal width, with a 12 pt gap (New mission's Cancel / Create).

- Cancel: `surface-raised` with a `border` edge, label semibold at 14 pt (`button-sm`).
- Action: an `accent` fill with `on-accent` text, bold at 14 pt, one weight heavier. While busy, a spinner sits before the label.
- Destructive actions inside a panel use MenuActions: a `danger` outline, then a second tap that fills it `danger` with the confirm label. There are no system dialogs.

Source: `map/src/components/ui/SheetButtons.tsx`, `map/src/components/menu/MenuActions.tsx`.
''')

comp('MenuTileButton', 'Actions', 130, f'''<div class="rt stage">
<div class="rt-tiles">
<button class="rt-tile">{ic('pencil-outline',22)}Edit</button>
<button class="rt-tile rt-tile--active">{ic('eye-outline',22)}Shown</button>
<button class="rt-tile">{ic('content-copy',22)}Copy</button>
<button class="rt-tile rt-tile--danger">{ic('trash-can-outline',22)}Delete</button>
</div>
<div class="rt-tiles"><button class="rt-tile rt-tile--danger-armed">{ic('trash-can-outline',22)}Confirm</button><button class="rt-tile" disabled>{ic('share-variant-outline',22)}Share</button></div>
</div>''', '''
# MenuTileButton

A square-ish action tile: a 22 pt icon above a one-line `button-sm` label. Tiles share a row at equal width.

- Default: `surface-raised` with a `border` edge.
- `active`: an on state. `accent` border, `accent-selected` fill, `accent` icon and label.
- `tone="danger"`: `danger` border on `danger-subtle`, with a `danger` icon and label. Once armed for the second tap, it fills `danger` with `on-accent` text.

Source: `map/src/components/menu/MenuTileButton.tsx`.
''')

comp('MapCard', 'Map', 330, f'''<div class="rt stage rt-map" style="padding:16px">
{cap('quick plot · temp point')}
<div class="rt-mapcard" style="max-width:520px">
<div class="rt-mapcard__head">{ic('target',16)}<span class="rt-mapcard__title">TEMP POINT</span><span class="rt-mapcard__note">not saved</span></div>
<div class="rt-mapcard__body">
<div class="rt-mapcard__gridrow"><span class="rt-mapcard__grid rt-halo">18S UJ 24000 06250</span><span class="rt-mapcard__alt rt-halo">ALT <b class="rt-v-altitude">104 m</b></span></div>
<div class="rt-mapcard__buttons">
<button class="rt-card-btn">{ic('trash-can-outline',16)}Clear</button>
<button class="rt-card-btn rt-card-btn--filled">{ic('check',16)}Save</button>
</div></div></div>
{cap('saving · save temp point as')}
<div class="rt-mapcard" style="max-width:520px">
<div class="rt-mapcard__head">{ic('content-save-outline',16)}<span class="rt-mapcard__title">SAVE TEMP POINT AS</span><button aria-label="Cancel" style="margin-left:auto;width:36px;height:36px;display:flex;align-items:center;justify-content:center;color:var(--text-muted)">{ic('close',18)}</button></div>
<div class="rt-mapcard__body">
<div class="rt-mapcard__gridrow"><span class="rt-mapcard__grid rt-halo">18S UJ 24000 06250</span><span class="rt-mapcard__alt rt-halo">ALT <b class="rt-v-altitude">104 m</b></span></div>
<div class="rt-mapcard__buttons">
<button class="rt-card-btn rt-card-btn--outline">{ic('rhombus-outline',16)}Unit</button>
<button class="rt-card-btn rt-card-btn--outline">{ic('map-marker-outline',16)}Point</button>
</div></div></div></div>''', '''
# MapCard

The card that floats over the map with a header, shown here as Quick plot. Every card over the map follows its rules (16 pt corners, an 8 pt inset, 40 pt compact buttons). The place, draw and measure bars are not map cards: they are MapHintBar, one row with no header.

- The card: `surface-glass` with a 1 pt `border` edge and 16 pt corners (`radius-2xl`). Content is inset 8 pt (`space-2`).
- The header: at least 36 pt tall on `accent-selected`, with an `accent` line under it. A 16 pt `accent` icon leads, then the title, UPPERCASE in `tag` type with 1 pt tracking in `accent`. At the right sits a muted mono note ("not saved") or a muted 18 pt ✕.
- Quick plot has two states: TEMP POINT (`target`) with Clear and Save, and SAVE TEMP POINT AS (`content-save-outline`) with ✕ and Unit / Point. Button icons are 16 pt.
- The grid line: `card-grid` type in the grid's value color, with ALT in the muted `caption` mono and its number in `value-altitude`.
- Buttons: 40 pt tall (`control-height`) with 8 pt corners (`radius-lg`), sharing the row evenly with an 8 pt gap. Three looks: filled (`accent` with `on-accent`, bold) for the main action, outline (`accent` border on `accent-selected`) for a mode, and plain (`surface-raised`).
- In portrait the card spans the width, up to 520 pt. In landscape it sits clear of the readout dock.

Source: `map/src/features/quick-plot/QuickPlotCard.tsx`.
''')

comp('ReadoutDock', 'Map', 330, f'''<div class="rt stage rt-map" style="padding:16px 8px">
{cap('portrait')}
<div class="rt-dock">
<div class="rt-dock__row"><div class="rt-lead">{xh(14, True)}<span class="rt-tag rt-outline rt-v-grid">CTR</span></div><div class="rt-dock__grid rt-outline rt-v-grid">18S UJ 24000 06250</div>
<div class="rt-dock__details rt-outline"><div><span class="rt-v-distance">653 m</span></div><div><span class="rt-v-bearing">298° MN</span></div></div></div>
<div class="rt-dock__divider"></div>
<div class="rt-dock__row"><div class="rt-lead">{ic('navigation' if 'navigation' in ICONS else 'crosshairs-gps',14,'rt-outline rt-v-friendly')}<span class="rt-tag rt-outline rt-v-friendly">ME</span></div><div class="rt-dock__grid rt-outline rt-v-friendly">18S UJ 23812 05625</div>
<div class="rt-dock__details rt-outline"><div><span class="rt-v-altitude">ALT 104 m</span></div><div><span class="rt-v-accuracy">±3 m</span></div></div></div>
</div>
{cap('average mode')}
<div class="rt-dock rt-dock--average">
<div class="rt-avg-status"><span style="width:8px;height:8px;border-radius:999px;background:var(--averaged);flex:none"></span><span style="font-size:14px;line-height:20px;color:var(--text);white-space:nowrap"><span style="font-family:var(--font-mono);font-weight:700;font-size:12px;letter-spacing:0.25px;color:var(--averaged)">AVERAGE MODE</span> · hold still</span><span style="margin-left:auto;display:inline-flex;align-items:center;gap:6px;color:var(--text-muted)">{ic("eye-off-outline",12)}<span style="font-family:var(--font-mono);font-size:12px">0:42 · 42 fixes</span></span></div>
<div class="rt-dock__row"><div class="rt-lead">{ic('crosshairs-gps',14,'rt-outline rt-v-averaged')}<span class="rt-tag rt-outline rt-v-averaged">AVG</span></div><div class="rt-dock__grid rt-outline rt-v-friendly">18S UJ 23812 05625</div>
<div class="rt-dock__details rt-outline"><div><span class="rt-v-altitude">ALT 104 m</span></div><div><span class="rt-v-accuracy">±1 m</span></div></div></div>
</div>
{cap('landscape (inline)')}
<div class="rt-dock rt-dock--inline"><div class="rt-dock__row"><div class="rt-lead">{xh(14, True)}<span class="rt-tag rt-outline rt-v-grid">CTR</span></div><div class="rt-dock__grid rt-outline">18S UJ 24000 06250</div><div class="rt-dock__details rt-outline"><span class="rt-v-distance">653 m</span><span class="rt-v-bearing">298° MN</span></div></div></div>
</div>''', '''
# ReadoutDock

The CTR / ME readout at the bottom of the map. CTR (the crosshair's grid, with distance and bearing from you) sits over ME (your grid, ALT and GPS ±). In OP mode, the ME row shows the OP instead.

- A `surface-glass` backing with 16 pt corners and 12 pt side padding, 8 pt in from the screen edges, and a `divider` hairline between the rows.
- Each row is at least 48 pt (`readout-row`): a 48 pt lead (glyph and `tag`), then the grid in `readout-grid`, then the details stacked at the right in `detail` type.
- Readout text and icons get the crisp 1-device-pixel dark outline (`point-symbol-halo`) plus the soft glass halo, with no dark backing behind them. That is what keeps them readable over snow.
- Value colors: a CTR grid is `text`, a ME grid `friendly`, distance `value-distance`, bearing `value-bearing`, ALT `value-altitude`, ± `value-accuracy`. In the dock the whole value is colored, unit and ALT included.
- Average mode: a 2 pt `averaged` border, a status line on `averaged-subtle`, an AVG tag (HELD while paused), and, while paused, Resume / Stop below. The status line reads AVERAGE MODE · hold still with a blinking `averaged` dot (PAUSED with a pause icon while paused), and the elapsed time and fix count at the right, with an eye that shows or hides the fixes on the map. The averaged grid itself stays `friendly`.
- Landscape (`inline`): bottom right, only as wide as its content, with each row's details on one line after the grid in `readout-grid-inline`.

Source: `map/src/features/map/controls/ReadoutDock.tsx`, `CardLead.tsx`, `map/src/components/ui/OutlinedText.tsx`.
''')

def _bar(icons_only):
    def tool(icon, label, active=False):
        a = ' rt-tool--active' if active else ''
        h = '' if active else 'rt-halo'
        lab = '' if icons_only else f'<span class="rt-tool__label {h}">{label}</span>'
        return f'<button class="rt-tool{a}" aria-label="{label}">{ic(icon, 22 if icons_only else 18, h)}{lab}</button>'
    mod = ' rt-toolbar--icons' if icons_only else ''
    return (f'<div class="rt-toolbar{mod}">'
            f'<button class="rt-baricon" aria-label="Menu, new"><span class="rt-baricon__glyph">{ic("menu",22,"rt-halo")}<span class="rt-tool__dot"></span></span></button>'
            f'<button class="rt-baricon" aria-label="Activity"><span class="rt-baricon__glyph">{ic("history",22,"rt-halo")}</span></button>'
            '<span class="rt-toolbar__divider"></span><div class="rt-toolbar__tools">'
            + tool('layers-outline', 'LAYERS') + tool('rhombus-outline', 'UNIT') + tool('map-marker-outline', 'POINT')
            + tool('vector-polyline', 'LINE') + tool('pentagon-outline', 'POLYGON') + tool('ruler', 'MEASURE', True) + tool('target', 'PLOT')
            + '</div></div>')


def _cc(n):
    """CountCircle: join requests waiting (Manage team button, Requests heading)."""
    return f'<span class="rt-countc">{n}</span>'

comp('Toolbar', 'Map', 260, f'''<div class="rt stage rt-map" style="padding:16px">
{cap('with text (default)')}{_bar(False)}
{cap('icons only (Show toolbar text off)')}{_bar(True)}
{cap('TEAM on a shared mission, join requests waiting')}<div class="rowx"><div class="rt-toolbar" style="padding:4px"><div class="rt-toolbar__tools" style="margin:0"><button class="rt-tool" aria-label="TEAM, requests waiting"><span class="rt-baricon__glyph">{ic('account-group-outline',18,'rt-halo')}<span class="rt-tool__dot"></span></span><span class="rt-tool__label rt-halo">TEAM</span></button></div></div></div>
{cap('map buttons')}<div class="rowx"><button class="rt-mapbtn" aria-label="Compass">{ic('compass-outline',20,'rt-halo')}</button><button class="rt-mapbtn rt-mapbtn--active" aria-label="Follow me">{ic('crosshairs-gps',20)}</button></div>
</div>''', '''
# Toolbar and map buttons

The bar of tools at the top of the map, and the single map buttons (compass, follow).

- The bar: `surface-glass` with 16 pt corners and no border. It is 46 pt tall with toolbar text on (the default) and 42 pt with icons only.
- Every tool sits 4 pt in from the bar's top and bottom (and its left end), so a highlight's 12 pt corners are concentric with the bar's 16 pt ones. A tool never runs flush to the bar's edge.
- Fixed icons come first: Menu and Activity, each 22 pt in a square tool. A `divider` line follows (28 pt tall, 6 pt from the icons), brightening to `divider-lit` while tools are scrolled out of sight. Then the scrolling tools, 6 pt from the line with 4 pt between them.
- A tool: at least 48 pt wide with 8 pt sides and 12 pt corners. An 18 pt icon sits over an UPPERCASE 9 pt semibold label (LAYERS, POINT, MEASURE), or a 22 pt icon alone when toolbar text is off. Both are `text` with the soft glass halo.
- Active tool: `accent` icon and label on an `accent-selected` fill.
- A dot at a fixed icon's top right flags news: `accent` for waiting, `danger` for needs fixing, `unseen` for new changes. Each dot is 10 pt with a `surface` edge.
- TEAM (shared missions only, after LAYERS) gets the same `accent` dot on its icon while join requests wait for this user to answer; it's read as "TEAM, requests waiting". The Team menu's Manage team button shows how many.
- Map button: 40 × 40 pt (`control-height`), `surface-glass`, 16 pt corners.

Source: `map/src/features/toolbar/Toolbar.tsx`, `ToolButton.tsx` (`dot`), `map/src/features/map/layout.ts` (TOOL_INSET, TOOLBAR_HEIGHT), `map/src/features/map/controls/MapButton.tsx`.
''')

# ---------------------------------------------------------------- Menus
comp('MenuHeader', 'Menus', 190, f'''<div class="rt stage" style="padding:0">
<div class="rt-panel"><button class="rt-panel__rail" aria-label="Hide menu">{ic('chevron-down',16)}</button>
<div class="rt-header"><div class="rt-header__side"><button class="rt-hbtn">Cancel</button></div><div class="rt-header__title">New point</div><div class="rt-header__side rt-header__side--end"><button class="rt-hbtn rt-hbtn--primary">{ic('check',18)}Save</button></div></div>
<div style="height:1px;background:var(--border-subtle)"></div>
<div class="rt-header"><div class="rt-header__side"><button class="rt-hbtn" style="padding:0 16px 0 8px;gap:0">{ic('chevron-left',18)}Back</button></div><div class="rt-header__title">Team</div><div class="rt-header__side rt-header__side--end"><button class="rt-hbtn rt-hbtn--icon rt-hbtn--active" aria-label="Search">{ic('magnify',20)}</button><button class="rt-hbtn rt-hbtn--icon" style="position:relative" aria-label="Manage team, 2 requests waiting">{ic('account-cog-outline',20)}<span class="rt-hbtn__count">{_cc(2)}</span></button></div></div>
<div style="height:1px;background:var(--border-subtle)"></div>
<div class="rt-header"><div class="rt-header__side"><button class="rt-hbtn">Close</button></div><div class="rt-header__title">Menu</div><div class="rt-header__side rt-header__side--end"><span class="rt-header__badge">RTAP</span></div></div>
</div></div>''', '''
# MenuHeader

The header of every map menu (the Panel): an outlined leading action (Cancel, Close or Back), a centred UPPERCASE title, and a trailing amber primary button. Inside a Panel it stays pinned above the scrolling content.

- Row padding is 8 × 16 pt. Each side is at least 80 pt, so the title stays centred.
- Every header button is 32 pt tall (`header-button-height`) with 12 pt corners. Leading: `surface-raised` with a `border` edge, `button` type. Trailing primary: an `accent` fill with `on-accent` bold text.
- Title: `header-title` type (16 bold, UPPERCASE, 1 pt tracking), alone (Team has no member count).
- Instead of a primary: an outlined icon button for a tool (on: `accent` icon on `accent-selected`), a status box, or an amber badge (RTAP on the main menu).
- An icon button can carry a CountCircle at its top right, 8 pt out past the corner: Team's Manage team shows how many join requests wait ("Manage team, 2 requests waiting").
- A hairline (`border-subtle`) shows under it once the content scrolls.

Source: `map/src/components/menu/MenuHeader.tsx`, `map/src/components/menu/Panel.tsx`, `map/src/components/ui/CountCircle.tsx`.
''')

comp('MenuGroup', 'Menus', 380, f'''<div class="rt stage" style="padding:16px 0">
<div class="rt-group">
<div class="rt-group__title">{ic('grid',20)}MGRS grid</div>
<div class="rt-group__card">
<div class="rt-section"><div class="rt-section__label-row"><span class="rt-section__label">Grid lines</span></div><div class="rt-toggle">Show MGRS grid<span class="rt-switch rt-switch--on"></span></div><div class="rt-toggle">Show grid labels<span class="rt-switch rt-switch--on"></span></div><div class="rt-toggle">Show 100 m grid lines<span class="rt-switch"></span></div></div>
<div class="rt-section"><div class="rt-section__label-row"><span class="rt-section__label">Grid color</span></div>
<div class="rt-seg"><button class="rt-seg__opt rt-seg__opt--selected" aria-label="White"><span style="width:20px;height:20px;border-radius:999px;border:1px solid var(--border);background:#fafaf9"></span></button><button class="rt-seg__opt" aria-label="Light gray"><span style="width:20px;height:20px;border-radius:999px;border:1px solid var(--border);background:#d6d3d1"></span></button><button class="rt-seg__opt" aria-label="Gray"><span style="width:20px;height:20px;border-radius:999px;border:1px solid var(--border);background:#78716c"></span></button><button class="rt-seg__opt" aria-label="Dark gray"><span style="width:20px;height:20px;border-radius:999px;border:1px solid var(--border);background:#44403c"></span></button><button class="rt-seg__opt" aria-label="Black"><span style="width:20px;height:20px;border-radius:999px;border:1px solid var(--border);background:#0a0a0a"></span></button><button class="rt-seg__opt" aria-label="Yellow"><span style="width:20px;height:20px;border-radius:999px;border:1px solid var(--border);background:#facc15"></span></button><button class="rt-seg__opt" aria-label="Magenta"><span style="width:20px;height:20px;border-radius:999px;border:1px solid var(--border);background:#d946ef"></span></button></div></div>
<div class="rt-section"><div class="rt-section__label-row"><span class="rt-section__label">Line strength</span></div>
<div class="rt-seg"><button class="rt-seg__opt">Light</button><button class="rt-seg__opt rt-seg__opt--selected">Medium</button><button class="rt-seg__opt">Strong</button></div><span class="rt-caption" style="text-align:left;font-size:12px;line-height:16px">Bolder lines show up better over busy or light ground.</span></div>
</div></div>
<div style="padding:0 16px;display:flex;flex-direction:column;gap:8px">
<button class="rt-row">{ic('cog-outline',20)}<span class="rt-row__label">Settings</span>{ic('chevron-right',20)}</button>
<button class="rt-row">{ic('information-outline',20)}<span class="rt-row__label">About</span><span class="rt-row__detail">1.0.0</span>{ic('chevron-right',20)}</button>
</div></div>''', '''
# MenuGroup, MenuSection, MenuRow, MenuToggle

How a long menu is organized.

- MenuGroup: a titled card. The title row has a 20 pt `accent` icon and `title-lg` text. The card is `surface-raised` with a `border` edge, 12 pt corners and 16 pt top padding. Groups sit 16 pt from the panel sides with 24 pt after each.
- MenuSection: a `section-label` (UPPERCASE, `text-muted`) over its content, with 16 pt side and bottom padding and an 8 pt gap. A short mono note can sit at the right of the label row. A hint under a control is 12 pt `text-muted`.
- The example is Settings' real MGRS grid group: the toggles (labels and 100 m lines show only while the grid is on), then Grid color as seven swatches and Line strength.
- MenuRow: a tappable row with a 20 pt icon, a `body` label, an optional muted detail and a muted chevron. It is `surface-raised` with a `border` edge, 12 pt corners and 12 × 16 pt padding.
- MenuToggle: a `body` label and the native switch. The track is `border` when off and `accent` when on, and the thumb is `text`.

Source: `map/src/components/menu/MenuGroup.tsx`, `MenuSection.tsx`, `MenuRow.tsx`, `MenuToggle.tsx`.
''')

comp('MenuSegmented', 'Menus', 150, f'''<div class="rt stage">
<div class="rt-seg"><button class="rt-seg__opt rt-seg__opt--selected">Degrees</button><button class="rt-seg__opt">Mils</button></div>
<div class="rt-seg"><button class="rt-seg__opt rt-seg__opt--selected">{ic('star-outline',18)}Subscription</button><button class="rt-seg__opt">{ic('ticket-outline',18)}Op Pass</button></div>
{cap('a disabled option (40%)')}<div class="rt-seg"><button class="rt-seg__opt rt-seg__opt--selected">Monthly</button><button class="rt-seg__opt" disabled>Annual</button></div>
</div>''', '''
# MenuSegmented

A one-of-N control. A single highlight slides under the selected option on a spring that settles without overshoot (350 ms). With Reduce Motion on, it jumps.

- The well: `surface-input` with a `border` edge, 12 pt corners, 4 pt padding and a 4 pt gap.
- Options share the width. Each has 8 pt vertical padding and 8 pt corners, with `button-sm` labels in `text`.
- Selected: the highlight has an `accent` border on `accent-selected`, and its label (and leading icon) turns `accent`.
- An option can be icon-only (its label becomes the accessible name) or have a leading icon. A disabled option is at 40%.

Source: `map/src/components/menu/MenuSegmented.tsx`.
''')

comp('MenuListItem', 'Menus', 290, f'''<div class="rt stage" style="padding:16px">
<div class="rt-section__label-row" style="padding-bottom:8px;align-items:center"><span class="rt-section__label" style="margin-right:auto">4 units</span><span style="display:flex;gap:4px"><button class="rt-count rt-count--accent" aria-label="Hide all rings">{ic('record-circle-outline',16)}1/1</button><button class="rt-count" aria-label="Show all">{ic('eye-outline',16)}3/4</button></span></div>
<div class="rt-list"><div class="rt-li"><div class="rt-li__main"><img src="/_blob/9b7d982fe4a822b1fa54521d5dbcf75b" alt="" width="28" height="20" style="display:block;object-fit:contain;flex:none"><div class="rt-li__text"><div class="rt-li__title">2 PLT</div><div class="rt-li__subtitle"><span class="rt-v-friendly">18S UJ 23950 06120</span></div></div></div><span class="rt-li__col"></span><span class="rt-li__col"><button class="rt-li__colbtn" aria-label="Hide 2 PLT">{ic('eye-outline',22)}</button></span></div><div class="rt-li"><div class="rt-li__main"><img src="/_blob/b9161bdb414435d07ff65c367c9e3324" alt="" width="28" height="20" style="display:block;object-fit:contain;flex:none"><div class="rt-li__text"><div class="rt-li__title">MTR SEC</div><div class="rt-li__subtitle"><span class="rt-v-friendly">18S UJ 23400 05800</span></div></div></div><span class="rt-li__col"><button class="rt-li__colbtn rt-li__colbtn--active" aria-label="Hide ring for MTR SEC">{ic('record-circle-outline',22)}</button></span><span class="rt-li__col"><button class="rt-li__colbtn" aria-label="Hide MTR SEC">{ic('eye-outline',22)}</button></span></div><div class="rt-li"><div class="rt-li__main"><img src="/_blob/6fd960c2d5f4e686c4e990c38b6f647c" alt="" width="28" height="20" style="display:block;object-fit:contain;flex:none"><div class="rt-li__text"><div class="rt-li__title">T-72</div><div class="rt-li__subtitle">18S UJ 24410 06870</div></div></div><span class="rt-li__col"></span><span class="rt-li__col"><button class="rt-li__colbtn" aria-label="Hide T-72">{ic('eye-outline',22)}</button></span></div><div class="rt-li rt-li--dimmed"><div class="rt-li__main"><img src="/_blob/39aad40cd9bd9304db9f8f51b21c2ded" alt="" width="28" height="20" style="display:block;object-fit:contain;flex:none"><div class="rt-li__text"><div class="rt-li__title">SCOUT 1</div><div class="rt-li__subtitle"><span class="rt-v-friendly">18S UJ 22980 06410</span></div></div></div><span class="rt-li__col"></span><span class="rt-li__col"><button class="rt-li__colbtn" aria-label="Show SCOUT 1">{ic('eye-off-outline',22)}</button></span></div></div></div>''', '''
# MenuListItem and MenuCountButton

A list row with a hairline (`border`) above it: a leading visual (the item's 28 × 20 symbol, or a line or shape sample), a `list-title` (mono) over a `detail` subtitle in `text-muted`, then up to two icon columns at the right. The example is the Layers menu's Units tab.

- The row and each column are separate tap targets. Rows have 10 pt vertical padding and a 12 pt gap.
- Columns are 52 pt wide (`list-column`), each holding a 44 pt button with 8 pt corners and a 22 pt icon. The eye (hide / show) is always the last column. On Units the column before it is the range ring (`record-circle-outline`), only for units that have one (mortar, artillery, air defense); on Overlays it is delete. On: an `accent` icon on `accent-selected`. Off: `text-muted`. A column with no on/off state, like the eye, is `text`. An empty column keeps its width, so the columns line up down the list.
- Subtitles: a point or unit shows its grid only (`friendly` for a friendly unit); a line shows its type and length, a shape its type and area or radius, with distances in `value-distance`. A hidden item keeps its subtitle.
- `dimmed`: the row's main part at 50%.
- The header row: the count and noun ("4 UNITS") as a `section-label` at the left, then the column headers 4 pt apart, the ring count first.
- MenuCountButton: a column's header over the list. An icon and a short count ("3/4") in `mono-sm` semibold, at least 52 pt wide and 44 pt tall, `surface-input` with a `border` edge and 12 pt corners. `accent` makes it amber (the ring count).

Source: `map/src/components/menu/MenuListItem.tsx`, `MenuCountButton.tsx`.
''')

comp('LinkGroup', 'Menus', 270, f'''<div class="rt stage">
<div class="rt-links">
<button class="rt-link" aria-label="Manage team, 2 requests waiting"><span class="rt-link__tile">{ic('account-cog-outline',22)}</span><span class="rt-link__text"><div class="rt-link__title">Manage team</div><div class="rt-link__subtitle">Members, invites and code</div></span><span class="rt-link__count">2</span>{ic('chevron-right',20)}</button>
<button class="rt-link"><span class="rt-link__tile">{ic('pencil-outline',22)}</span><span class="rt-link__text"><div class="rt-link__title">Rename</div><div class="rt-link__subtitle">Give it a new name</div></span>{ic('chevron-right',20)}</button>
<button class="rt-link rt-link--danger"><span class="rt-link__tile">{ic('logout',22)}</span><span class="rt-link__text"><div class="rt-link__title">Leave</div><div class="rt-link__subtitle">Asks first; you can keep a copy</div></span>{ic('chevron-right',20)}</button>
</div></div>''', '''
# LinkGroup

Rows of links in one bordered group, split by hairlines: an icon in a tile, a title over a muted line, and a chevron.

- The group: `surface-sunken` with a `border` edge and 16 pt corners.
- Rows have 16 pt padding and a 16 pt gap. The tile is 48 pt, `surface-raised` with a `border` edge and 12 pt corners, holding a 22 pt `accent` icon.
- The title is `title-lg`, the subtitle one line of `caption` in `text-muted`, and the chevron `text-muted`.
- `tone: danger` (Delete, Leave): the icon and title in `danger`.
- `compact`: 44 pt tiles, a 20 pt icon, a `body`-size bold title and 14 pt vertical padding, for a sheet with more under the rows.
- `count`: an amber number just before the chevron (24 pt circle, `accent` with `on-accent` bold 14), read after the title. Manage team uses it for join requests waiting ("Manage team, 2 requests waiting").

Source: `map/src/components/menu/LinkGroup.tsx`.
''')

# ---------------------------------------------------------------- Forms
comp('TextField', 'Forms', 400, f'''<div class="rt stage">
<div class="rt-field"><span class="rt-field__label">Name</span><div class="rt-input"><input placeholder="Mission name" value=""></div></div>
<div class="rt-field"><span class="rt-field__label">Focused</span><div class="rt-input rt-input--focus"><input value="OBJ HAMMER"></div></div>
<div class="rt-field"><span class="rt-field__label">Grid (mono, invalid)</span><div class="rt-input rt-input--mono rt-input--invalid"><input value="18S UJ 2381"></div><span class="rt-field__error">Enter 10 digits: 5 easting, 5 northing.</span></div>
<div class="rt-field"><span class="rt-field__label">Search (icon, clearable)</span><div class="rt-input"><span class="rt-input__lead">{ic('magnify',22)}</span><input value="viper"><span class="rt-input__trail">{ic('close-circle',20)}</span></div></div>
<div class="rt-field"><span class="rt-field__label">Account (large, trailing)</span><div class="rt-input rt-input--large"><input value="••••••••••"><span class="rt-input__trail">{ic('eye-outline',22)}</span></div></div>
</div>''', '''
# TextField

The app's one text input, used in menus, forms and screens.

- A 48 pt tall dark well (`surface-input`) with a 1 pt `border` edge and 12 pt corners, 12 pt side padding and 18 pt `text`. Single-line text is vertically centred, and the placeholder is `text-muted`.
- Focused: an `accent` border. Invalid: a `danger` border, with the reason under the field in `caption` `danger` saying what to do.
- `mono`: JetBrains Mono, for grids and codes.
- `dense`: 8 pt sides, for short fixed-width parts (the MGRS fields).
- `nested`: 8 pt corners, to sit concentrically inside a card with 8 pt padding.
- `icon`: a muted 22 pt icon at the left (search).
- `clearable`: a muted ✕ circle at the right while the field has text.
- `trailing`: a control at the right, such as an eye or a match tick.
- `large`: the account screens' field, 52 pt tall with 16 pt text and sides.
- A label above a field is a `section-label`.

Source: `map/src/components/ui/TextField.tsx`.
''')

comp('FormSheet', 'Sheets', 470, f'''<div class="rt" style="background:#0c0a09;padding-top:24px">
<div class="rt-sheet"><span class="rt-sheet__grabber"></span>
<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">New mission</h2></div>
<div class="rt-input rt-input--focus"><input value="Mission 12 Dec" placeholder="Mission name"><span class="rt-input__trail">{ic('close-circle',20)}</span></div>
<div class="rt-actions"><button class="rt-btn">Cancel</button><button class="rt-btn rt-btn--primary">Create</button></div>
</div>
<div class="rt-sheet" style="margin-top:24px"><span class="rt-sheet__grabber"></span>
<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">Invite by ID</h2></div>
<div class="rt-code rt-code--many"><div class="rt-code__row"><div class="rt-code__box">R</div><div class="rt-code__box">4</div><div class="rt-code__box">T</div><div class="rt-code__box">K</div><span class="rt-code__dash"></span><div class="rt-code__box rt-code__box--active"><span class="rt-code__caret"></span></div><div class="rt-code__box"></div><div class="rt-code__box"></div><div class="rt-code__box"></div></div></div>
<div class="rt-caption" style="text-align:left">Ask them for it — it's on their Account screen, under Public ID.</div>
<div class="rt-actions"><button class="rt-btn">Cancel</button><button class="rt-btn rt-btn--primary">Send invite</button></div>
</div></div>''', '''
# FormSheet

The inside of the app's form sheet: a route shown with `presentation: 'formSheet'` and sized to its contents, like New mission. Every sheet in the app is one of these, never a hand-built modal.

- `surface` with 16 pt sides, 40 pt top padding (room for the grabber) and 32 pt bottom padding, with a 16 pt gap between the parts.
- Title: `sheet-title` (20 bold), sentence case.
- `closeButton`: a ✕ beside the title, only for a sheet with no Cancel of its own. It is 44 pt, `surface-raised` with a `border` edge and 12 pt corners.
- A form ends with SheetButtons (Cancel and the amber action).
- iOS draws the sheet, its grabber and its corners. Android gets a 32 × 4 pt grabber (`text-muted` at 40%) and 28 pt top corners.
- `scroll`: rows that can run taller than the screen scroll under a fixed title.
- Sheets open sized to their content. Portrait shows the dimmed screen above; iPhone landscape shows them full screen.

**The app's sheets, by pattern.** A new sheet should follow one of these.
- **Form with SheetButtons** (this card): New mission (a clearable name field, then Cancel / Create; errors "Enter a mission name." or "Could not create the mission. Try again."), Rename mission ("Save"), Enter mission code ("Request to join") and Invite by ID ("Send invite"), both with a CodeInput and a `caption` hint, Callsign and rank and Name and rank (several fields, with a ✕ because the keyboard can cover Cancel), and Start with / Use an Op Pass (radio cards; see SheetChoices).
- **Actions list** (SheetActions): a mission's ⋯ sheet and the app Menu.
- **Code display** (SheetQr): Mission code and My code.
- **Picker** (SheetChoices): Join a mission (choice rows) and Start with (radio cards).
- **Confirm** (SheetPoints / SheetConfirm): End sharing?, Leave {mission}? (stacked: Keep a copy, Leave without a copy, Cancel), Delete {mission}?, Force remove?, Stop everyone's location sharing?, Keep on this device only?, Sharing needs a plan or pass ("Not now" / "See plans →"), Share in the background ("Not now" / "Continue"), and Join a mission when signed out ("Sign in →" over "How RTAP works"). These have no ✕.

Source: `map/src/components/ui/FormSheet.tsx`, `map/src/app/_layout.tsx` (the sheet routes), `map/src/features/missions/MissionNameForm.tsx`, `map/src/features/sharing/InviteByIdScreen.tsx`.
''')

# ---------------------------------------------------------------- Feedback
comp('ConfirmDialog', 'Feedback', 300, f'''<div class="rt rt-scrim rt-map" style="height:300px;position:relative">
<div style="position:absolute;inset:0;background:var(--surface-chrome)"></div>
<div class="rt-dialog" role="dialog" style="position:relative">
<h2 class="rt-dialog__title">Reset code</h2>
<p class="rt-dialog__message">Reset the code? The old code stops working.</p>
<div class="rt-actions"><button class="rt-btn rt-btn--plain-surface">Cancel</button><button class="rt-btn rt-btn--danger">Reset</button></div>
</div></div>''', '''
# ConfirmDialog

A centred confirmation over a `surface-chrome` dim. Tapping outside cancels.

- The card: `surface-raised` with a `border` edge, 16 pt corners and 20 pt padding, at most 384 pt wide and 24 pt from the screen sides.
- A `title-lg` question, then a `body` message in `text-muted` saying what will happen.
- Buttons: an outlined Cancel on `surface`, and a confirm that is `danger-strong` with `text` bold (destructive, the default) or `accent` with `on-accent` (`tone="accent"`, a choice that is not destructive).
- With a second way to go ahead, the buttons stack in the order confirm, second action (red), Cancel.
- If the action fails, the error shows under the message in `caption` `danger`, and the dialog stays open to retry.
- Use it sparingly. The app uses it for Reset code ("Reset the code? The old code stops working." / Reset), Cancel request and Delete overlay?, and with `tone="accent"` for Open view-only and combining accounts. `cancelLabel` renames Cancel. Confirming a mission action (End sharing, Leave, Delete) is a SheetConfirm in a sheet instead.

Source: `map/src/components/ui/ConfirmDialog.tsx`.
''')

comp('Toast', 'Feedback', 200, f'''<div class="rt stage">
<div class="rt-toast"><span class="rt-toast__tile">{ic('information-outline',20)}</span><div class="rt-toast__text"><div class="rt-toast__msg">Mission shared</div><div class="rt-toast__detail">Others can join with the code.</div></div><div class="rt-toast__track"><div class="rt-toast__bar" style="width:62%"></div></div></div>
<div class="rt-toast rt-toast--error"><span class="rt-toast__tile">{ic('alert-circle-outline',20)}</span><div class="rt-toast__text"><div class="rt-toast__msg">Couldn't sync</div><div class="rt-toast__detail">No connection. Changes are kept and send when you're back online.</div></div><button aria-label="Dismiss" style="flex:none;color:var(--toast-error-icon);display:flex">{ic('close',18)}</button></div>
</div>''', '''
# Toast

A short message at the top of the screen, at most 444 pt wide. Most leave on their own, with a 2 pt countdown along the bottom edge showing how long they stay. A sticky toast (one that needs reading) stays until dismissed: it has an 18 pt ✕ in its icon colour and no countdown.

- Info: `toast-info` with a `toast-info-border` edge, 14 pt corners and 10 × 11 pt padding. A 34 pt `toast-info-tile` (8 pt corners) holds a `toast-info-icon` icon. The message is `toast` type in `toast-info-text`, the detail `toast-detail` at 80%.
- Error: `danger-subtle` with a `danger` edge, the title bold in `on-danger-subtle`, the detail in `toast-error-detail`, and the toast-error tile, icon, bar and track.
- One part of the message can be set in mono bold (a callsign, a code).
- Every message says what happened and what to do next.

Source: `map/src/components/ui/Toast.tsx`.
''')

# ---------------------------------------------------------------- Screens
comp('PageChrome', 'Screens', 860, f'''<div class="rt stage" style="flex-direction:row;align-items:flex-start;gap:24px">
<div>{cap('sign in · portrait')}<div class="rt rt-page" style="width:390px;height:844px;border-radius:28px;flex:none;display:flex;flex-direction:column;padding:71px 16px 58px;box-sizing:border-box">
<img class="rt-page__art" src="/_blob/728c646decb11556acf1337e7f102901" alt="" width="390" height="844">
<div class="rt-page__top"><button class="rt-page__back" aria-label="Back">{ic('chevron-left',32)}</button><span class="rt-page__brand">RTAP</span></div>
<div style="position:relative;flex:1;display:flex;flex-direction:column">
<div class="rt-eyebrow" style="margin-top:48px">◆ WELCOME BACK</div>
<h1 class="rt-page__title">Sign in</h1>
<p style="margin:12px 0 0;font-family:var(--font-mono);color:var(--text-muted);font-size:16px;line-height:24px">Pick up where your team left off.</p>
<div style="margin-top:36px;display:flex;flex-direction:column;gap:20px">
<div class="rt-authfield"><div class="rt-authfield__labels"><span class="rt-authfield__label">Email</span></div><div class="rt-input rt-input--large rt-input--mono"><input aria-label="Email" value="viper2@example.com"></div></div>
<div class="rt-authfield"><div class="rt-authfield__labels"><span class="rt-authfield__label">Password</span><span class="rt-authfield__action">Forgot?</span></div><div class="rt-input rt-input--large rt-input--mono"><input aria-label="Password" type="password" value="password1"><span class="rt-input__trail" style="color:var(--text-muted)">{ic('eye-outline',22)}</span></div></div>
<button class="rt-authbtn">Sign in{ic('arrow-right',24)}</button>
<div class="rt-or">OR</div>
<button class="rt-authbtn rt-authbtn--secondary">Continue without an account</button>
</div>
<div style="flex:1;min-height:32px"></div>
<div style="text-align:center;font-family:var(--font-mono);font-size:16px;line-height:24px;color:var(--text-muted)">New to RTAP? <b style="color:var(--accent)">Create account</b></div>
</div></div></div>
<div style="display:flex;flex-direction:column;gap:16px;width:390px">
<div>{cap('top bar · a page reached from inside the app, with an action')}<div class="rt rt-page" style="padding:12px 16px;border-radius:16px"><div class="rt-page__top"><button class="rt-page__back" aria-label="Back">{ic('chevron-left',32)}</button><span class="rt-page__brand">ACCOUNT</span><button class="rt-page__action" aria-label="Show my code">{ic('qrcode',28)}</button></div></div></div>
<div>{cap('top bar · a page shown as a modal (Plans)')}<div class="rt rt-page" style="padding:12px 16px;border-radius:16px"><div class="rt-page__top"><button class="rt-page__back" aria-label="Close">{ic('close',28)}</button><span class="rt-page__brand">PLANS</span></div></div></div>
<div>{cap('page buttons')}<div style="display:flex;flex-direction:column;gap:12px"><button class="rt-authbtn">Get started{ic('arrow-right',24)}</button><button class="rt-authbtn rt-authbtn--secondary">Continue without an account</button></div></div>
<div>{cap('eyebrow · warning')}<div class="rt-eyebrow rt-eyebrow--warning">◆ DELETE ACCOUNT</div></div>
</div></div>''', '''
# PageChrome

The standard chrome for every full screen that is not the map (account screens, Team, About).

- Backdrop: `surface-sunken` with the topographic Backdrop at page strength (grid 5% `text`, contours 8% `accent`), full-bleed behind everything.
- Pinned top bar, at least 44 pt, 12 pt below the safe area: RTAP centred in `page-top` (UPPERCASE, 6 px tracking, `text-muted`), or the page's name on screens reached from inside the app (ACCOUNT, PLANS). A back chevron (32 pt) at the left, and an optional 28 pt action at the right (Account's My code, Team's mission code). On a page shown as a modal, the chevron becomes a 28 pt ✕ labelled Close.
- Over the title, an eyebrow in `eyebrow` type: `accent` ◆ plus UPPERCASE text, or `danger` for a warning.
- The eyebrow sits 48 pt under the top bar, the title 8 pt under it in `mono-display` (36/44; `mono-display-compact` in landscape or on Plans), and the subtitle 12 pt under that in mono 16/24 `text-muted`.
- The form starts 36 pt below, with 20 pt between fields. Each field has an UPPERCASE mono label above it (12 bold, 2 pt tracking, `text-muted`), with an optional amber mono action at the right ("Forgot?"), over a large mono TextField.
- Page buttons (AuthButton): primary is at least 56 pt, `accent` with 16 pt corners and 24 pt sides, its UPPERCASE mono bold label (3 pt tracking) at the left and a 24 pt icon at the right (`arrow-right` by default). Secondary is an outline, at least 48 pt, with a centred mono bold 14 label (2 pt tracking). Danger fills `danger-strong`. An OR rule can sit between them.
- A footer can sit pinned low and centred ("New to RTAP? Create account").
- A `border-subtle` line shows under the top bar once content scrolls under it.
- Sides are 16 pt in portrait. Landscape puts the title in a left column (49% of the width).

Source: `map/src/components/ui/PageChrome.tsx`, `map/src/features/account/ui/AuthScreen.tsx`, `AuthField.tsx`, `AuthButton.tsx`, `map/src/features/account/SignInScreen.tsx`.
''')

# ---------------------------------------------------------------- Map panel
def _toolbar_full(style):
    def t(icon, label, active=False):
        a = ' rt-tool--active' if active else ''
        h = '' if active else 'rt-halo'
        return f'<button class="rt-tool{a}" aria-label="{label}">{ic(icon,18,h)}<span class="rt-tool__label {h}">{label}</span></button>'
    return (f'<div class="rt-toolbar" style="position:absolute;{style}">'
            f'<button class="rt-baricon" aria-label="Menu"><span class="rt-baricon__glyph">{ic("menu",22,"rt-halo")}</span></button>'
            f'<button class="rt-baricon" aria-label="Activity"><span class="rt-baricon__glyph">{ic("history",22,"rt-halo")}</span></button>'
            '<span class="rt-toolbar__divider"></span><div class="rt-toolbar__tools">'
            + t('layers-outline','LAYERS',True) + t('rhombus-outline','UNIT') + t('map-marker-outline','POINT') + t('vector-polyline','LINE') + t('pentagon-outline','POLYGON') + t('ruler','MEASURE') + t('target','PLOT')
            + '</div></div>')

def _dock(style):
    return (f'<div class="rt-dock" style="position:absolute;{style}">'
            f'<div class="rt-dock__row"><div class="rt-lead">{xh(14, True)}<span class="rt-tag rt-outline rt-v-grid">CTR</span></div><div class="rt-dock__grid rt-outline rt-v-grid">18S UJ 24000 06250</div>'
            f'<div class="rt-dock__details rt-outline"><div><span class="rt-v-distance">653 m</span></div><div><span class="rt-v-bearing">298° MN</span></div></div></div>'
            f'<div class="rt-dock__divider"></div>'
            f'<div class="rt-dock__row"><div class="rt-lead">{ic("navigation",14,"rt-outline rt-v-friendly")}<span class="rt-tag rt-outline rt-v-friendly">ME</span></div><div class="rt-dock__grid rt-outline rt-v-friendly">18S UJ 23812 05625</div>'
            f'<div class="rt-dock__details rt-outline"><div><span class="rt-v-altitude">ALT 104 m</span></div><div><span class="rt-v-accuracy">±3 m</span></div></div></div></div>')

_layers_body = f'''<div class="rt-section" style="padding-top:12px"><div class="rt-section__label-row"><span class="rt-section__label">Map style</span></div>
<div class="rt-seg"><button class="rt-seg__opt rt-seg__opt--selected">Topo</button><button class="rt-seg__opt">Satellite</button><button class="rt-seg__opt">Hybrid</button></div></div>
<div class="rt-section"><div class="rt-section__label-row" style="align-items:center"><span class="rt-section__label" style="margin-right:auto">9 points</span><span style="display:flex;gap:4px"><button class="rt-count">{ic('eye-outline',16)}8/9</button></span></div>
<div class="rt-list">
<div class="rt-li"><div class="rt-li__main"><img src="/_blob/c3001f9b1908da96bd9b117f5c3abb6c" alt="" width="28" height="20" style="display:block;object-fit:contain;flex:none"><div class="rt-li__text"><div class="rt-li__title">RLY BRAVO</div><div class="rt-li__subtitle">18S UJ 24000 06250</div></div></div><span class="rt-li__col"><button class="rt-li__colbtn" aria-label="Hide">{ic('eye-outline',22)}</button></span></div>
<div class="rt-li"><div class="rt-li__main"><img src="/_blob/34b7ed9bf2c3a87975157a6ac66c12bb" alt="" width="28" height="20" style="display:block;object-fit:contain;flex:none"><div class="rt-li__text"><div class="rt-li__title">CP 2</div><div class="rt-li__subtitle">18S UJ 22110 04980</div></div></div><span class="rt-li__col"><button class="rt-li__colbtn" aria-label="Hide">{ic('eye-outline',22)}</button></span></div>
</div></div>'''

_layers_header = f'''<div class="rt-header"><div class="rt-header__side"><button class="rt-hbtn">Close</button></div><div class="rt-header__title">Layers</div><div class="rt-header__side rt-header__side--end"><button class="rt-hbtn rt-hbtn--icon" aria-label="Search">{ic('magnify',18)}</button></div></div>'''

_menu_body = f'''<div style="padding:12px 16px 0"><div class="rt-links">
<button class="rt-link"><span class="rt-link__tile">{ic('map-outline',22)}</span><span class="rt-link__text"><div class="rt-link__title">Missions</div><div class="rt-link__subtitle">Op Northwind · shared</div></span>{ic('chevron-right',20)}</button>
<button class="rt-link" aria-label="Manage team, 2 requests waiting"><span class="rt-link__tile">{ic('account-cog-outline',22)}</span><span class="rt-link__text"><div class="rt-link__title">Manage team</div><div class="rt-link__subtitle">4 members</div></span><span class="rt-link__count">2</span>{ic('chevron-right',20)}</button>
<button class="rt-link"><span class="rt-link__tile">{ic('cog-outline',22)}</span><span class="rt-link__text"><div class="rt-link__title">Settings</div><div class="rt-link__subtitle">Grid format, units, display</div></span>{ic('chevron-right',20)}</button>
</div></div>'''

_portrait = f'''<div class="phone rt-map" style="width:390px;height:844px">
{_toolbar_full('top:63px;left:4px;right:4px')}
<span style="position:absolute;left:176px;top:303px">{xh(38, True)}</span>
{_dock('left:4px;right:4px;bottom:358px')}
<div class="rt-panel" style="position:absolute;left:0;right:0;bottom:0;height:354px">
<button class="rt-panel__rail" aria-label="Hide menu">{ic('chevron-down',16)}</button>
<div class="rt-panel__head rt-panel__head--scrolled">{_layers_header}<div class="rt-panel__hairline"></div></div>
<div class="rt-panel__body">{_layers_body}</div>
</div></div>'''

_landscape = f'''<div class="phone rt-map" style="width:844px;height:390px">
<span style="position:absolute;left:607px;top:176px">{xh(38, True)}</span>
{_toolbar_full('top:4px;left:413px;right:63px')}
<div class="rt-panel rt-panel--drawer" style="position:absolute;left:0;top:0;bottom:0;width:409px">
<div class="rt-panel__column" style="margin-left:59px;border-left:1px solid var(--border-subtle)">
<div class="rt-panel__head">{_layers_header}<div class="rt-panel__hairline"></div></div>
<div class="rt-panel__body">{_layers_body}</div></div>
<button class="rt-panel__rail" aria-label="Hide menu">{ic('chevron-left',16)}</button>
</div>
<div class="rt-dock rt-dock--inline" style="position:absolute;right:63px;bottom:25px"><div class="rt-dock__row"><div class="rt-lead">{xh(12, True)}<span class="rt-tag rt-outline rt-v-grid">CTR</span></div><div class="rt-dock__grid rt-outline rt-v-grid">18S UJ 24000 06250</div><div class="rt-dock__details rt-outline"><span class="rt-v-distance">653 m</span><span class="rt-v-bearing">298° MN</span></div></div>
<div class="rt-dock__divider"></div><div class="rt-dock__row"><div class="rt-lead">{ic('navigation',12,'rt-outline rt-v-friendly')}<span class="rt-tag rt-outline rt-v-friendly">ME</span></div><div class="rt-dock__grid rt-outline rt-v-friendly">18S UJ 23812 05625</div><div class="rt-dock__details rt-outline"><span class="rt-v-altitude">ALT 104 m</span><span class="rt-v-accuracy">±3 m</span></div></div></div>
</div>'''

_minimized = f'''<div style="display:flex;gap:24px;align-items:flex-end">
<div class="phone rt-map" style="width:390px;height:230px">
{_dock('left:4px;right:4px;bottom:86px')}
<button class="rt-panel-tab" style="position:absolute;left:12px;right:12px;bottom:34px;width:auto">{ic('ruler',20)}<span class="rt-panel-tab__label">MEASURE<span class="rt-panel-tab__detail">  1.2 km</span></span>{ic('chevron-up',22)}</button>
</div>
<div class="phone rt-map" style="width:120px;height:230px"><button class="rt-panel-tab rt-panel-tab--spine" style="position:absolute;left:12px;top:25px">{ic('layers-outline',20)}<span class="rt-panel-tab__label">LAYERS</span>{ic('chevron-right',22)}</button></div>
</div>'''

_style = '<style>.phone { position: relative; overflow: hidden; border-radius: 28px; flex: none; } .lbl { margin-top: 10px; }</style>'
comp('MapPanel', 'Map', 960, f'''{_style}<div class="rt stage" style="flex-direction:row;align-items:flex-start;gap:32px;padding:24px">
<div>{cap('portrait · half · scrolled under header')}{_portrait}</div>
<div style="display:flex;flex-direction:column;gap:32px">
<div>{cap('landscape · drawer')}{_landscape}</div>
<div>{cap('minimized · portrait reopen bar · landscape spine tab')}{_minimized}</div>
</div></div>''', '''
# MapPanel

The menu that opens over the map (`Panel`): the map's menus (Layers, Team, Activity, a point's details and forms, settings groups) live in it. It is NOT a form sheet: the map, toolbar and readouts stay live around it.

- **Portrait: a bottom sheet** across the full width with a square top and a 1 pt `border` top edge, on `surface`. It snaps to four heights:
  - peek: 88 pt plus the bottom safe area (the rail and header)
  - half: 42% of the screen, at least 300 pt (where it opens)
  - tall: 55%
  - full: up to the toolbar

  A sheet never runs taller than its content. Above half the screen, the readout dock hides. Below that, the dock sits just above the sheet.
- **Landscape: a drawer** at the left, full height, 41% of the width (350–424 pt) plus the notch side. The content column starts past the notch with a `border-subtle` edge. The toolbar shrinks to the room right of the drawer.
- **Hide rail**: a 16 pt strip on `surface-raised` with a 16 pt chevron. In portrait it runs across the sheet's top edge (chevron down, with a `border` line under it). In landscape it runs down the drawer's right edge (chevron left). Tapping it minimizes the panel, and the menu stays where it was.
- **Header**: a MenuHeader pinned under the rail, which is also the sheet's drag area. Once content scrolls under it, it casts a shadow (0 6 14, black 60%) with a `border-subtle` hairline. A menu with no header gets a 28 pt grip row instead (`drag-horizontal`, 20 pt, `text-muted`).
- **Content** scrolls under the header and ends with 16 pt bottom padding plus the safe area. Lay it out from MenuGroup / MenuSection, MenuListItem, LinkGroup and MenuSegmented, with 16 pt sides.
- **Minimized**:
  - portrait: a 44 pt reopen bar 12 pt from the sides, just above the home indicator, with the readout dock on top of it
  - landscape: a 36 × 180 pt spine tab at the left, vertically centred

  Both are `surface` with an `accent` border and 12 pt corners. They show the menu's 20 pt `accent` icon, its name in mono bold 14 (a detail such as a distance in `accent`), and an `accent` chevron pointing to where the panel opens.
- Designs that show a menu draw the whole screen: map, toolbar, crosshair, dock (when the panel is at half height or lower) and the panel.

Source: `map/src/components/menu/Panel.tsx`, `panel-geometry.ts`, `map/src/features/map/controls/MapControls.tsx` (TALL_SHEET_FRACTION).
''', subtitle='Portrait sheet, landscape drawer, minimized')

# ---------------------------------------------------------------- Backdrop
TOPO = {
    'page-portrait': '/_blob/728c646decb11556acf1337e7f102901',
    'page-landscape': '/_blob/7ea2de9dbd62ce08772a4213f7f531f3',
    'welcome-portrait': '/_blob/3680da3c45a4180884ec581faad61355',
    'welcome-landscape': '/_blob/33a6386755a13b81f0c18bfc4c575b90',
}
def _topo(key, w, h, extra=''):
    return f'<div class="rt-page" style="width:{w}px;height:{h}px;border-radius:28px;flex:none"><img class="rt-page__art" src="{TOPO[key]}" alt="" width="{w}" height="{h}">{extra}</div>'

comp('Backdrop', 'Screens', 920, f'''<div class="rt stage" style="flex-direction:row;flex-wrap:wrap;gap:24px;padding:24px;align-items:flex-start">
<div>{cap('page · grid 5% · contours 8%')}{_topo('page-portrait', 390, 844)}</div>
<div>{cap('welcome · grid 8% · contours 14%')}{_topo('welcome-portrait', 390, 844)}</div>
<div style="display:flex;flex-direction:column;gap:24px">
<div>{cap('page · landscape')}{_topo('page-landscape', 844, 390)}</div>
<div>{cap('welcome · landscape')}{_topo('welcome-landscape', 844, 390)}</div>
</div></div>''', '''
# Backdrop

The topographic backdrop behind every full screen that is not the map: the account screens, Missions, Team, Settings and About (through PageChrome), and the welcome screen.

It is a square grid in `text` with amber (`accent`) contour lines on `surface`. Gently rolling lines run across the screen and bend round a hill of three rings toward the lower left. Like real contours they never cross. The art is generated from the screen size, with no randomness, so it is the same on every launch.

- **Page strength** (PageChrome): grid at 5%, contours at 8%. It sits faintly behind a form.
- **Welcome strength** (the first-launch screen): grid at 8%, contours at 14%.
- Grid squares are 44% of the screen's short side, and the first line sits 65% of a square in. Contour rows are 40 pt apart and swell 14 pt. All lines are 1 pt.
- In a design, place the matching file full-bleed behind the content as an `<img>`:
  - 390 × 844 portrait: `assets/Backdrop/topo-page-portrait.svg`, `topo-welcome-portrait.svg`
  - 844 × 390 landscape: `topo-page-landscape.svg`, `topo-welcome-landscape.svg`

  Don't redraw it or scale it unevenly. For another screen size, ask for the art to be exported at that size.
- Never put it behind the map, a map panel or a form sheet. Those stay plain `surface`.
- The welcome screen draws more on top of it (grid numbers, map symbols and a ping), which is not part of the backdrop.

Source: `map/src/features/landing/landing-art.ts` (contourPaths, gridLines), `map/src/components/ui/PageChrome.tsx` (Backdrop), `map/src/features/landing/LandingScreen.tsx`. The SVGs are exported from that code at these sizes.
''', subtitle='Grid and contour lines behind pages and the welcome screen')

# ---------------------------------------------------------------- Inputs (from MgrsInput.tsx, CodeInput.tsx, MenuSelect.tsx, MenuVertexRow.tsx, KeyboardBar.tsx, SheetPoints.tsx, LoadingSpinner.tsx)
def _mgrs(z, s, e, n, cls='', focus=None, fit=False):
    def f(c, v, ph, k):
        st = ' rt-input--focus' if focus == k else ''
        st = ' rt-input--invalid' if cls == 'invalid' else st
        return f'<div class="rt-input rt-input--dense {c}{st}"><input value="{v}" placeholder="{ph}"></div>'
    return (f'<div class="rt-mgrs__row">' + f('rt-mgrs__zone', z, '18S', 'z') + f('rt-mgrs__square', s, 'UJ', 's')
            + f('rt-mgrs__digits', e, '00000', 'e') + f('rt-mgrs__digits', n, '00000', 'n') + '</div>')

comp('MgrsInput', 'Forms', 330, f'''<div class="rt stage">
<div>{cap('entering')}<div class="rt-mgrs">{_mgrs('18S','UJ','238','','',focus='e')}</div></div>
<div>{cap('valid, with distance and bearing from you')}<div class="rt-mgrs">{_mgrs('18S','UJ','23812','05625')}<div class="rt-status rt-status--valid">{ic('check',16)}Valid<span class="rt-status__detail"> · <span class="rt-v-distance">1.15 km</span> @ <span class="rt-v-bearing">103° GRID</span> from you</span></div></div></div>
<div>{cap('invalid')}<div class="rt-mgrs">{_mgrs('18S','UJ','2381','056','invalid')}<div class="rt-status rt-status--invalid">{ic('alert-circle-outline',16)}Easting and northing need the same number of digits</div></div></div>
</div>''', '''
# MgrsInput

The split MGRS grid entry: four mono TextFields in a row (zone and band, 100 km square, easting, northing), 8 pt apart with no separator characters. Placeholders `18S`, `UJ`, `00000`, `00000`.

- Fields are `mono` and `dense` (8 pt sides), 48 pt tall, 18 pt JetBrains Mono. The zone is 56 pt wide, the square 46 pt, and easting and northing share the rest. With `fitDigits`, they are 76 pt each, so the row is at least 278 pt.
- There are no visible labels; each field has an accessible name only ("MGRS zone", "100 km square", "Easting", "Northing"). In a form it sits under a section label (such as NEW POINT).
- Focused field: `accent` border. Invalid: all four fields get a `danger` border.
- The status line sits 8 pt under the row, in 14/20 type with a 16 pt icon. It is hidden while the grid is empty or incomplete.
  - Valid: a `success` check and "Valid", then a detail in `text`. Quick plot shows the distance in `value-distance` and the bearing in `value-bearing`: "Valid · 1.15 km @ 103° GRID from you".
  - Invalid: a `danger` alert icon and the reason. The app's reasons: "Easting and northing are digits only", "Easting and northing need the same number of digits", "Not an MGRS reference", "Grid zone does not match the square and digits".
- `nested`: 8 pt corners, inside a map card.

Source: `map/src/components/menu/MgrsInput.tsx`, `mgrs-fields.ts`, `map/src/features/quick-plot/QuickPlotEntry.tsx`.
''')

def _code(chars, length, group=None, active=None, error=False):
    boxes = []
    for i in range(length):
        if group and i == group:
            boxes.append('<span class="rt-code__dash"></span>')
        c = chars[i] if i < len(chars) else ''
        a = ' rt-code__box--active' if i == active else ''
        inner = c if c else ('<span class="rt-code__caret"></span>' if i == active else '')
        boxes.append(f'<div class="rt-code__box{a}">{inner}</div>')
    cls = ' rt-code--many' if length > 6 else ''
    cls += ' rt-code--error' if error else ''
    return f'<div class="rt-code{cls}"><div class="rt-code__row">{"".join(boxes)}</div>' + ('<div class="rt-code__error">Invalid code. Double check the code and try again.</div>' if error else '') + '</div>'

comp('CodeInput', 'Forms', 360, f'''<div class="rt stage">
<div>{cap('email code · 6 digits')}<div class="rt-field__label" style="font-family:var(--font-mono);font-weight:700;letter-spacing:2px;margin-bottom:8px">CODE</div>{_code('4821', 6, active=4)}</div>
<div>{cap('mission code · 8 letters in groups of 4')}{_code('K7MQ4XRT', 8, group=4)}</div>
<div>{cap('error')}{_code('K7MQ4XRB', 8, group=4, error=True)}</div>
</div>''', '''
# CodeInput

Boxes for a short code, one character each: the 6-digit email code, or the 8-letter mission code shown as "K7MQ – 4XRT".

- Boxes share the width equally, 12 pt apart (6 pt apart for more than 6). Each box is `surface-input` with a `border` edge and 12 pt corners, at least 56 pt tall (48 for more than 6).
- A typed character is JetBrains Mono bold, 30/36 (24/32 for more than 6), in `text`.
- The next empty box, while focused, has an `accent` border and a static 2 × 28 pt `accent` caret.
- `group`: a 10 × 2 pt `text-muted` dash between groups.
- Error: every box gets a `danger` border, with the reason 8 pt under them in mono 14 `danger`: "Invalid code. Double check the code and try again."
- A label above it is mono bold 12 with 2 px tracking, `text-muted` (CODE). The mission-code sheet adds a `caption` hint under it: "Ask the host for it: it's under the QR on their Mission code screen."

Source: `map/src/components/ui/CodeInput.tsx`, `map/src/features/sharing/JoinCodeSheet.tsx`, `map/src/features/account/ConfirmEmailScreen.tsx`.
''')

_PB = __import__('json').load(open(__import__('os').environ['RT_BLOBS']))['symbols']
def _psym(code):
    return f'<img src="/_blob/{_PB[f"point-{code}.svg"][0]}" alt="" width="32" height="26" style="display:block;object-fit:contain;flex:none">'
_pt = [('ccp', 'Casualty collection point'), ('cp', 'Checkpoint'), ('cop', 'Combat outpost'), ('crd', 'Coordination point'), ('dp', 'Decision point'), ('fo', 'Forward observer position')]
_opts = ''.join(f'<button class="rt-select__opt{" rt-select__opt--selected" if o == "Checkpoint" else ""}"><span>{_psym(c)}{o}</span>{ic("check",18) if o == "Checkpoint" else ""}</button>' for c, o in _pt)
comp('MenuSelect', 'Forms', 640, f'''<div class="rt stage">
<div>{cap('closed')}<button class="rt-select"><span class="rt-select__value">{_psym('cp')}Checkpoint</span>{ic('chevron-down',20)}</button></div>
<div>{cap('open · 8+ options get a search box · the first 6 of 16, A–Z')}<button class="rt-select rt-select--open"><span class="rt-select__value">{_psym('cp')}Checkpoint</span>{ic('chevron-up',20)}</button>
<div class="rt-select__list"><div class="rt-select__search"><div class="rt-input rt-input--nested"><span class="rt-input__lead">{ic('magnify',22)}</span><input placeholder="Search"></div></div>{_opts}</div></div>
</div>''', '''
# MenuSelect

The dropdown: a field showing the current choice that opens its list inline, right below it. The list pushes the content under it down; it is not an overlay.

- Closed: 48 pt, `surface-input` with a `border` edge, 12 pt corners and 12 pt sides. It shows the option's icon and its label in 18/28 `text` (one line), with a 20 pt `text-muted` chevron at the right (up while open).
- Open: the field's edge turns `accent`.
- List: 4 pt below the field, `surface-raised` with a `border` edge and 12 pt corners. Rows have 12 pt padding with no dividers: an icon and a `body` label in `text`.
- The chosen row: an `accent-selected` fill, its label semibold in `accent`, and an 18 pt `accent` check at the right. The same in every dropdown (unit type, echelon, point type, role), inline or as a panel page.
- With 8 or more options, a search box tops the list: a `nested` TextField with a magnifier, clearable, placeholder "Search". With no match, a muted "No matches" row shows.
- Point types show their real 32 × 26 symbol as the icon. The real list is sorted A–Z: Casualty collection point, Checkpoint, Combat outpost, Coordination point, Decision point, Forward observer position, Key terrain, Landing zone, Linkup point, Observation post, Rally point, Release point, Start point, Target, Target reference point, Waypoint.

Source: `map/src/components/menu/MenuSelect.tsx`, `map/src/features/map-items/menus/PointForm.tsx`, `map/src/features/sharing/MissionIdentityScreen.tsx`.
''')

def _vx(n, grid, detail, kind=None, sel=False, actions=''):
    s = ' rt-vertex--selected' if sel else ''
    k = f' rt-v-{kind}' if kind else ''
    return (f'<div class="rt-vertex{s}"><div class="rt-vertex__main"><span class="rt-vertex__num">{n}</span><span class="rt-vertex__title">{grid}</span>'
            f'<span class="rt-vertex__detail{k}">{detail}</span><span class="rt-vertex__remove">{ic("close",20)}</span></div>{actions}</div>')
comp('MenuVertexRow', 'Menus', 330, f'''<div class="rt stage">
<div class="rt-section rt-section--flush"><div class="rt-section__label-row"><span class="rt-section__label">Points · 3</span><span class="rt-section__trailing"><span class="rt-v-distance">1.2 km</span> total</span></div>
<div class="rt-list">
{_vx(1, '18S UJ 23812 05625', 'start')}
{_vx(2, '18S UJ 24000 06250', '+653 m', 'distance', True, f'<div class="rt-vertex__actions" style="color:var(--accent)"><span>{ic("plus",16)}Insert after</span></div>')}
{_vx(3, '18S UJ 24410 06790', '+547 m', 'distance')}
</div></div></div>''', '''
# MenuVertexRow

The numbered points (vertices) of a line or shape, in its form or its details.

- Each row has a `border` line above it and 12 pt padding: a 24 pt number disc (`text` fill, `accent` when selected, with a bold 14 number in near-black `surface-input`), the grid in `list-title` mono, a detail pushed right in mono 14, and a 20 pt `text-muted` ✕ to remove it (gone in the read-only details).
- The detail is "start" for point 1 (muted), then each leg's length in `value-distance` ("+653 m"). The space between number and unit is tightened to about half.
- Selected row: an `accent-selected` fill and an amber number disc. A second line 8 pt down offers "Insert after" (16 pt plus icon, semibold 14 `accent`). While inserting, it reads "Inserting points" with "Done" (check, `text`) at the right.
- The list sits under a section label "POINTS · 3" with the total at the right ("1.2 km total", the distance in amber).

Source: `map/src/components/menu/MenuVertexRow.tsx`, `map/src/features/map-items/menus/LineForm.tsx`.
''')

comp('KeyboardBar', 'Forms', 120, f'''<div class="rt stage" style="align-items:flex-end">
<div class="rt-kbar"><button class="rt-kbar__arrow rt-kbar__arrow--end" aria-label="Previous field">{ic('chevron-up',24)}</button><span class="rt-kbar__sep"></span><button class="rt-kbar__arrow" aria-label="Next field">{ic('chevron-down',24)}</button><button class="rt-kbar__done">Done</button></div>
</div>''', '''
# KeyboardBar

A small floating pill above the keyboard, at the right edge, only as wide as its contents. It moves between a menu's fields and closes the keyboard.

- 42 pt tall, a full pill, `surface-raised` with a `border` edge and 4 pt padding.
- Previous (chevron up) and next (chevron down), 24 pt `text` icons with 12 pt sides, split by a 1 × 20 pt `border` line. At the first or last field, that arrow drops to 30%.
- Done: a full-height `accent` pill, 8 pt from the arrows, with 16 pt sides and "Done" in bold 16 `on-accent`.
- Placement: 8 pt above the keyboard and 12 pt from the right in portrait, 4 and 4 in landscape.

Source: `map/src/components/menu/KeyboardBar.tsx`.
''')

comp('SheetPoints', 'Sheets', 330, f'''<div class="rt stage">
<h2 class="rt-sheet__title" style="flex:none">End sharing?</h2>
<div class="rt-points">
<div class="rt-point"><span class="rt-point__tile">{ic('eye-outline',18)}</span><span class="rt-point__text">Your team can <b>look but not change</b> anything.</span></div>
<div class="rt-point"><span class="rt-point__tile">{ic('map-marker-off-outline',18)}</span><span class="rt-point__text"><b>Live locations turn off</b> for everyone.</span></div>
<div class="rt-point rt-point--good"><span class="rt-point__tile">{ic('check',18)}</span><span class="rt-point__text"><b>Everything is kept.</b> Start sharing again to pick up where you left off.</span></div>
</div>
<div class="rt-confirm" style="margin-top:4px"><button class="rt-btn rt-btn--plain-surface" style="font-weight:700">Cancel</button><button class="rt-btn rt-btn--danger">End sharing</button></div>
</div>''', '''
# SheetPoints and SheetConfirm

How a confirm sheet explains a choice: a few short points with icons instead of a paragraph, then Cancel and the choice.

- Points are 12 pt apart. Each has a 32 pt tile with 8 pt corners and an 18 pt icon, then the text in `body` `text`, 4 pt down to line up with the tile. Key words are bold.
- Tones: plain (a `surface-raised` tile, `text-muted` icon), good (a `success-subtle` tile, `success` icon), danger (a `danger-subtle` tile, `danger` icon, and the whole line semibold `danger`).
- SheetConfirm: the points, then the buttons 20 pt below (a 12 pt gap plus 8), Cancel first and the choice 1.6 times as wide. Buttons have 12 pt corners and bold labels, with an optional 18 pt icon before the label or an arrow after it. The choice is `accent` (`on-accent` label) or `danger-strong` (`text` label). Cancel is `surface` with a `border` edge. With a second option they stack: choice, second, Cancel.
- Example, End sharing: "Your team can **look but not change** anything." / "**Live locations turn off** for everyone." / good: "**Everything is kept.** Start sharing again to pick up where you left off." Confirm: "End sharing", red.

Source: `map/src/components/ui/SheetPoints.tsx`, `map/src/features/sharing/messages.ts`.
''')

comp('LoadingSpinner', 'Feedback', 130, f'''<div class="rt stage" style="align-items:center;padding:40px 16px"><svg class="rt-spinner" viewBox="0 0 20 20" role="img" aria-label="Loading missions"><rect x="9" y="1.5" width="2" height="5" rx="1" fill="currentColor" opacity="0.25" transform="rotate(0 10 10)"/><rect x="9" y="1.5" width="2" height="5" rx="1" fill="currentColor" opacity="0.36" transform="rotate(45 10 10)"/><rect x="9" y="1.5" width="2" height="5" rx="1" fill="currentColor" opacity="0.46" transform="rotate(90 10 10)"/><rect x="9" y="1.5" width="2" height="5" rx="1" fill="currentColor" opacity="0.57" transform="rotate(135 10 10)"/><rect x="9" y="1.5" width="2" height="5" rx="1" fill="currentColor" opacity="0.68" transform="rotate(180 10 10)"/><rect x="9" y="1.5" width="2" height="5" rx="1" fill="currentColor" opacity="0.79" transform="rotate(225 10 10)"/><rect x="9" y="1.5" width="2" height="5" rx="1" fill="currentColor" opacity="0.89" transform="rotate(270 10 10)"/><rect x="9" y="1.5" width="2" height="5" rx="1" fill="currentColor" opacity="1.00" transform="rotate(315 10 10)"/></svg></div>''', '''
# LoadingSpinner and Reveal

- LoadingSpinner: the platform's small native spinner in `text-muted`, centred in a block with 40 pt above and below, or filling its parent. It stays hidden for the first 200 ms, so a fast load never flashes it. It has no text; its label is for screen readers ("Loading missions", "Opening the mission"). In a design, draw the platform spinner, not a custom one.
- Reveal: how a section opens and closes in place (a search row, account details). Opening waits 150 ms, then grows the height over 300 ms (cubic-bezier 0.32, 0.72, 0, 1); the content fades in over 150 ms from 180 ms into the growth, as it settles. Closing fades out first, then collapses. With Reduce Motion, both are instant.

Source: `map/src/components/ui/LoadingSpinner.tsx`, `map/src/components/ui/Reveal.tsx`.
''')

# ---------------------------------------------------------------- Map content (symbols, labels, markers, lines, grid)
import json as _json
_B = _json.load(open(__import__('os').environ['RT_BLOBS']))
def sym(name, scale):
    bid, _, w, h = _B['symbols'][name + '.svg']
    return f'<img src="/_blob/{bid}" alt="" width="{round(w*scale,1)}" height="{round(h*scale,1)}" style="display:block">'
def mk(name, scale=1.0):
    bid, _, w = _B['markers'][name + '@3x.png']
    return f'<img src="/_blob/{bid}" alt="" width="{round(w*scale,1)}" height="{round(w*scale,1)}" style="display:block">'
def _tile(inner, label):
    return f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px;width:120px">{inner}<span style="font-family:var(--font-mono);font-size:10px;color:var(--text);text-align:center;white-space:nowrap">{label}</span></div>'

_units = ''.join(
    f'<div style="display:flex;flex-direction:column;gap:8px"><div class="cap">{aff}</div><div class="rowx" style="gap:14px">' +
    ''.join(_tile(sym(f'unit-{aff}-{k}', 0.8), k) for k in ['infantry', 'armor', 'recon', 'unspecified']) + '</div></div>'
    for aff in ['friendly', 'hostile', 'neutral', 'unknown'])
_pts = ['cp', 'op', 'lz', 'sp', 'rp', 'rly', 'lu', 'trp', 'crd', 'dp', 'wp', 'ccp', 'cop', 'fo']
_points = '<div class="rowx" style="gap:10px;align-items:flex-end">' + ''.join(_tile(sym(f'point-{p}', 0.76), p.upper()) for p in _pts) + '</div>'
_labelled = (f'<div class="rowx" style="gap:40px;align-items:flex-start">'
    f'<div class="rt-mapitem">{sym("unit-friendly-infantry",0.8)}<span class="rt-chip" style="margin-top:-4px">2 PLT</span></div>'
    f'<div class="rt-mapitem">{sym("unit-hostile-armor",0.8)}<span class="rt-chip" style="margin-top:3px">T-72 x3</span></div>'
    f'<div class="rt-mapitem" style="position:relative">{sym("point-rly",0.76)}<span class="rt-chip" style="position:absolute;top:50%;margin-top:5px">RLY BRAVO</span></div>'
    f'</div>')

comp('MapSymbols', 'Map', 620, f'''<div class="rt stage rt-map" style="padding:20px;gap:20px">
{cap('units · filled frame in the affiliation color · echelon mark above')}
<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px 32px">{_units}</div>
{cap('points and control measures · friendly blue with a dark outline · anchored at the tip')}{_points}
{cap('with their name labels')}{_labelled}
</div>''', '''
# MapSymbols

The units and points on the map: real MIL-STD-2525 symbols drawn by the milsymbol library (3.0.4), exported here with the app's exact options.

- **Units** (`new ms.Symbol(sidc, {size: 30, fillColor, strokeWidth: 6})`): the frame is filled in the affiliation color, `friendly` (rectangle), `hostile` (diamond), `neutral` (square) or `unknown` (quatrefoil), with milsymbol's black outline and icon. The echelon mark sits above. Drawn at 0.8 of the image size, times the Symbol size setting (small 0.75, medium 1, large 1.25).
- **Points and control measures**: one color, `friendly`, with a dark `point-symbol-halo` outline and lines 1.8 × as thick as milsymbol's, so they read on imagery. The anchor is the point's tip. Drawn at 0.76. Key terrain keeps milsymbol's own purple. The landing zone (LZ) is drawn by the app: a ring with LZ in bold.
- The files in `assets/MapSymbols/` are the app's images at @1x: `unit-<affiliation>-<infantry|armor|recon|unspecified>.svg` and `point-<cp|op|lz|sp|rp|rly|lu|trp|crd|dp|wp|ccp|cop|fo>.svg`. Each is padded so its anchor is the image centre: place the centre on the spot. The unit examples carry a squad echelon mark.
- Symbols always show; they never hide each other.
- **Name labels** sit under the symbol on a dark chip (see MapLabels), 15.6 pt below the anchor for most items (5 pt for pin points such as CP, RLY and SP, 9.6 pt for OP and FO, 18.6 pt for hostile units). Point labels hide below zoom 13.
- Lines and polygons are drawn in `friendly` too, whatever their type (see MapLines). Affiliation colors are only for unit frames and range rings.

Source: `map/src/features/symbology/render/symbol-svg.ts`, `presets.ts`, `point-types.ts`, `map/src/features/map/layers/styles.ts`.
''', subtitle='Units by affiliation, points and control measures')

comp('MapLabels', 'Map', 300, f'''<div class="rt stage rt-map" style="padding:20px;gap:18px">
<div class="rowx" style="gap:28px">
<div>{cap('name (points, units, polygons)')}<span class="rt-chip">OBJ HAMMER</span></div>
<div>{cap('draft · adding / editing')}<span class="rt-chip rt-chip--accent rt-chip--wide">RLY BRAVO · NEW</span></div>
<div>{cap('line end · square, rotates')}<span class="rt-chip rt-chip--square rt-chip--wide" style="display:inline-block;transform:rotate(-12deg)">PL RED</span></div>
</div>
<div class="rowx" style="gap:28px">
<div>{cap('range to the draft · all amber')}<span class="rt-chip rt-chip--wide rt-v-distance">1.15 km · 103°</span></div>
<div>{cap('segment length')}<span class="rt-chip rt-chip--wide rt-v-distance">850 m</span></div>
<div>{cap('measure · 13 pt, split colors')}<span class="rt-chip rt-chip--wide rt-chip--measure"><span class="rt-v-distance">1.29 km</span> · <span class="rt-v-bearing">039° GRID</span></span></div>
</div>
<div>{cap('teammate · no chip, halo only')}<span class="rt-maplabel">VIPER 6</span></div>
</div>''', '''
# MapLabels

The text on the map: Mapbox labels on small dark chips, set in DIN Pro Medium (the previews use Arial in its place).

- **Chip** (`label-chip`): `map-label-bg` (near-black at 85%) with 3 pt corners, stretched to the text, about 1.5 pt above and below it and 3.5 pt at the sides. Range, measure, draft and line-end chips are roomier: about 3 pt above and below and 5 pt at the sides. Text in `map-label-text`, 12 pt by default (the Label size setting: 10 / 12 / 15).
- **Name labels**: points, units and polygon names (polygon names centred in the shape, such as "OBJ IRON").
- **Draft label**: on the item being added or edited, a solid `accent` chip with `on-accent` text: "{name} · NEW", "{name} · EDIT", or the bare name when it is view-only. It sits 39.6 pt below the item.
- **Range chip**: at the middle of the dashed line from you to the draft, the whole text amber (`value-distance`): "1.15 km · 103°". Segment lengths on a draft line or shape use the same amber chip ("850 m").
- **Measure chip**: 13 pt, with the distance in `value-distance`, " · " in `map-label-text`, then the bearing and its reference in `value-bearing`: "1.29 km · 039° GRID".
- **Line end labels**: a square-cornered chip 10.8 pt past each end of a line, rotated with the end segment and never upside down: "PL RED" ({prefix} {name}); a boundary shows the name alone.
- **Teammate names**: no chip, just `map-label-text` with a thin dark halo, 13 pt under the marker, at 60% when the location is stale.
- **Formats**: "850 m" under 1 km, "1.15 km" under 10 km, "12.3 km" under 100 km, then "123 km". Angles have three digits ("039°") or four in mils ("0693 mils"). References are TRUE, GRID or MAG. A missing value is "—".

Source: `map/src/features/map/layers/styles.ts`, `map/src/features/map/images/map-image-specs.ts`, `map/src/lib/geo/format/measure.ts`, `DraftLayer.tsx`.
''', subtitle='Chips for names, drafts, ranges, measures and line ends')

comp('MapMarkers', 'Map', 470, f'''<div class="rt stage rt-map" style="padding:20px;gap:18px">
{cap('your location')}
<div class="rowx" style="gap:14px;align-items:flex-end">
{_tile(mk('self'), 'heading')}{_tile(mk('self-no-heading'), 'no heading')}{_tile(mk('self-manual'), 'set by hand')}{_tile(mk('self-averaged'), 'average mode')}{_tile(mk('self-averaged-no-heading'), 'average, no heading')}
</div>
{cap('teammates (50% when stale)')}
<div class="rowx" style="gap:14px;align-items:flex-end">
{_tile(mk('teammate-heading') + '', 'heading cone')}{_tile(mk('teammate'), 'live')}{_tile(mk('teammate-hollow'), 'background')}{_tile('<div style="opacity:.5">' + mk('teammate') + '</div>', 'stale')}
</div>
{cap('drafting and plotting')}
<div class="rowx" style="gap:14px;align-items:flex-end">
{_tile(mk('draft-ring'), 'draft ring')}{_tile(mk('temp-reticle'), 'quick plot point')}{_tile(mk('line-vertex'), 'vertex / measure dot')}{_tile(mk('line-arrow'), 'line end arrow')}{_tile(mk('line-flot-arc'), 'FLOT arc')}
</div>
</div>''', '''
# MapMarkers

The app's own marker images, drawn at their natural (@1x) size. The files in `assets/MapMarkers/` are the app's @3x PNGs: show them at a third of their pixel size.

- **Your location** (`self`, 64 pt): a `self` disc with a white ring and a dark arrow, with a see-through view cone (±25°) turned to your heading. With no heading (`self-no-heading`) there is no cone, and a dark dot sits in the middle. Set by hand (`self-manual`): a dashed `self` ring with a centre dot, and no heading. In Average mode the arrow turns orange (`averaged`); with no heading, an orange dot.
- **Teammates** (52 pt): the same disc at 0.8, with a heading cone when known (`teammate-heading`), and with a dark centre dot (`teammate-hollow`) when its last position came from the background. A stale marker shows at 50%. The Team list uses `self-arrow` (disc and arrow, no cone).
- **Draft ring** (72 pt): a dashed `accent` ring on a 15% amber fill, with four ticks, around a point being placed. It also marks the selected vertex of a draft line.
- **Quick plot point** (`temp-reticle`, 56 pt): an amber reticle with a white centre dot.
- **Vertex** (22 pt): a white disc with a dark ring and its number in 11 pt. Used for draft line and shape points and the measure tool's two dots.
- **Line end arrow** (24 pt, `friendly`, turned to the last segment) for routes and axes; **FLOT arc** (14 pt), repeated every 18 pt along a FLOT.

Source: `map/scripts/build-map-images.ts`, `map/assets/map/`, `map/src/features/map/layers/self-feature.ts`, `styles.ts`.
''', subtitle='Your location, teammates, draft ring, reticle, vertices')

# Lines and shapes drawn as SVG with the app's widths: halo = width + 2 in point-symbol-halo, lines in friendly.
def _ln(d, w=3, dash=None, cap='round'):
    da = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<path d="{d}" fill="none" stroke="#0a0a0a" stroke-width="{w+2}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="var(--friendly)" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"{da}/>')
_arrow = _B['markers']['line-arrow@3x.png'][0]
_flot = _B['markers']['line-flot-arc@3x.png'][0]
_vtx = _B['markers']['line-vertex@3x.png'][0]
_flots = ''.join(f'<image href="/_blob/{_flot}" x="{40+i*18}" y="228" width="14" height="14"/>' for i in range(8))
_lines_svg = f'''<svg width="560" height="330" viewBox="0 0 560 330" style="display:block">
{_ln('M30 40 C 120 30, 180 60, 250 46')}<foreignObject x="254" y="34" width="80" height="24"><span class="rt-chip rt-chip--square rt-chip--wide">PL RED</span></foreignObject>
{_ln('M30 100 L 250 90', 5)}
{_ln('M30 160 L 140 150 L 236 132')}<image href="/_blob/{_arrow}" x="228" y="122" width="24" height="24" transform="rotate(78 240 134)"/>
{_ln('M30 236 L 190 236')}{_flots}
{_ln('M30 296 L 250 290', 3, '6 4.5', 'butt')}
<path d="M320 60 L 440 40 L 520 110 L 470 170 L 340 150 Z" fill="var(--friendly)" fill-opacity="0.15"/>{_ln('M320 60 L 440 40 L 520 110 L 470 170 L 340 150 Z')}
<foreignObject x="385" y="92" width="90" height="24"><span class="rt-chip">OBJ IRON</span></foreignObject>
<circle cx="420" cy="250" r="56" fill="var(--hostile)" fill-opacity="0.12"/><circle cx="420" cy="250" r="56" fill="none" stroke="#0a0a0a" stroke-width="4"/><circle cx="420" cy="250" r="56" fill="none" stroke="var(--hostile)" stroke-width="2"/>
</svg>'''
_measure_svg = f'''<svg width="560" height="120" viewBox="0 0 560 120" style="display:block">
<path d="M60 90 L 470 30" stroke="#0a0a0a" stroke-width="5" stroke-linecap="round"/><path d="M60 90 L 470 30" stroke="var(--accent)" stroke-width="3" stroke-linecap="round"/>
<image href="/_blob/{_vtx}" x="49" y="79" width="22" height="22"/><text x="60" y="94" text-anchor="middle" font-size="11" font-weight="700" fill="#0a0a0a" font-family="Arial">1</text>
<image href="/_blob/{_vtx}" x="459" y="19" width="22" height="22"/><text x="470" y="34" text-anchor="middle" font-size="11" font-weight="700" fill="#0a0a0a" font-family="Arial">2</text>
<foreignObject x="206" y="49" width="200" height="26"><span class="rt-chip rt-chip--wide rt-chip--measure"><span class="rt-v-distance">1.29 km</span> · <span class="rt-v-bearing">039° GRID</span></span></foreignObject>
</svg>'''
comp('MapLines', 'Map', 560, f'''<div class="rt stage rt-map" style="padding:16px 20px">
{cap('phase line · boundary (heavy) · route (arrow) · FLOT (arcs) · RFL (dashed) — polygon (light fill) · range ring (hostile)')}{_lines_svg}
{cap('measure')}{_measure_svg}
</div>''', '''
# MapLines

Lines, shapes and the measure tool on the map.

- **Every line and shape is `friendly`**, whatever its type (Impact area is the one `hostile` shape). Each has a dark `point-symbol-halo` casing 2 pt wider than the line, with round caps and joins.
- **Widths**: normal 3 pt (PL, LD, LOA, FSCL, route), heavy 5 pt (boundary), wide 7 pt (axis of advance).
- **Ends and patterns**: routes and axes end in the arrow (`line-arrow`, turned to the last segment). A FLOT repeats the arc every 18 pt. RFL and CFL (and FFA, NFA, RFA and ACA outlines) are dashed 2 : 1.5 times the line width, with butt caps.
- **Labels**: a square chip past each end of a line ("PL RED"), and a shape's name centred inside it.
- **Shape fill** in the same color, set per shape: none, light 15% (the default), medium 30%, heavy 50% or solid 75%.
- **Range rings** (a unit's range): the unit's affiliation color, a 2 pt line over a 4 pt dark halo, filled at 12%.
- **Measure**: a 3 pt `accent` line over a 5 pt halo, numbered vertex dots (1, 2) at the ends, and the measure chip at its middle. The picked dot gets a 2.5 pt amber ring.
- **Drafting**: the line from you to the draft is 2 pt `accent`, dashed 2 : 2, with the range chip at its middle. Average-mode fixes are small `averaged` dots inside a dashed `value-accuracy` ring.
- Saved lines show no vertex dots; only drafts and the measure tool do.

Source: `map/src/features/map/layers/styles.ts`, `map/src/features/symbology/line-types.ts`, `polygon-types.ts`.
''', subtitle='Lines, shapes, range rings and measure')

def _grid_svg():
    out = []
    for i, x in enumerate([60, 190, 320, 450]):
        out.append(f'<path d="M{x} 0 V260" stroke="#0a0a0a" stroke-opacity="0.6" stroke-width="2.2"/><path d="M{x} 0 V260" stroke="#fafaf9" stroke-opacity="0.75" stroke-width="1"/>')
        out.append(f'<text x="{x+4}" y="128" font-size="11" fill="#fafaf9" stroke="#0a0a0a" stroke-width="2.4" paint-order="stroke" font-family="Arial">{23+i}</text>')
    for j, y in enumerate([40, 150, 255]):
        out.append(f'<path d="M0 {y} H520" stroke="#0a0a0a" stroke-opacity="0.6" stroke-width="2.2"/><path d="M0 {y} H520" stroke="#fafaf9" stroke-opacity="0.75" stroke-width="1"/>')
        out.append(f'<text x="250" y="{y-4}" font-size="11" fill="#fafaf9" stroke="#0a0a0a" stroke-width="2.4" paint-order="stroke" font-family="Arial">{6-j:02d}</text>')
    return f'<svg width="520" height="260" viewBox="0 0 520 260" style="display:block">{"".join(out)}</svg>'
_shades = [('white', '#fafaf9', '#0a0a0a'), ('light-gray', '#d6d3d1', '#0a0a0a'), ('gray', '#78716c', '#0a0a0a'), ('dark-gray', '#44403c', '#fafaf9'), ('black', '#0a0a0a', '#fafaf9'), ('yellow', '#facc15', '#0a0a0a'), ('magenta', '#d946ef', '#0a0a0a')]
_sw = ''.join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:4px"><svg width="56" height="20"><path d="M0 10 H56" stroke="{h}" stroke-width="2.2"/><path d="M0 10 H56" stroke="{c}" stroke-width="1"/></svg><span style="font-family:var(--font-mono);font-size:10px;color:var(--text)">{n}</span></div>' for n, c, h in _shades)
comp('MapGrid', 'Map', 400, f'''<div class="rt stage rt-map" style="padding:16px 20px">
{cap('MGRS grid · white · medium · 1 km lines with numbers')}{_grid_svg()}
{cap('grid color setting (line over its halo)')}<div class="rowx" style="gap:14px">{_sw}</div>
</div>''', '''
# MapGrid

The MGRS grid overlay. It is off by default (Settings turns it on) and draws under shapes.

- **Color** (the Grid color setting): white by default, or light gray, gray, dark gray, black, yellow or magenta. Each line and label has a halo: dark under the light shades, light under dark gray and black.
- **Strength** (medium by default): zone edges 1.8 pt at full strength, 100 km lines 1.4 pt at 90%, finer lines 1 pt at 75%. Light and strong step these down and up. Each line has a halo casing 1.2 pt wider at 80% of its strength.
- **Finest lines**: every 100 m when "Show 100 m lines" is on (the default), otherwise every 1 km.
- **Labels**: grid numbers along the lines in 11 pt with a 1.2 pt halo, no chip; zone and square names ("18S", "UJ") in the middle of their areas, 9 to 13 pt by zoom.
- **Base map** (Map style): satellite by default, or hybrid (satellite with streets), topo (Mapbox Outdoors) or dark. In designs, use real imagery or a muted stand-in; never draw fake roads or terrain detail.

Source: `map/src/features/map/layers/GridLayer.tsx`, `styles.ts`, `map/src/theme/tokens.ts` (gridShades), `map/src/features/map/canvas/mapbox.ts`.
''', subtitle='MGRS grid colors, strengths and labels; base maps')

# ---------------------------------------------------------------- Sheets (patterns) and Missions
def _sheetwrap(inner, w=390):
    return f'<div style="width:{w}px;background:#0c0a09;padding-top:16px;border-radius:24px;overflow:hidden;flex:none"><div class="rt-sheet"><span class="rt-sheet__grabber"></span>{inner}</div></div>'
def _thumb(cls=''):
    return f'<div class="rt-thumb rt-map {cls}"></div>'
def _qr(which='mission'):
    # A real QR of what the app encodes (rtap:j1:<code> for a mission, rtap:u1:<id> for a person), ECL M, with the
    # app's 8 pt quiet zone inside the 264 pt tile (QrCode.tsx): made by the qrcode package map/ uses.
    q = _json.load(open(f'{__import__("os").path.dirname(__import__("os").path.abspath(__import__("os").environ["RT_BLOBS"]))}/qr-{which}.json'))
    n, z = q['n'], 0.68
    return (f'<svg viewBox="{-z} {-z} {n + 2 * z} {n + 2 * z}" shape-rendering="crispEdges" role="img" aria-label="QR code">'
            f'<path d="{q["path"]}" fill="#0a0a0a"/></svg>')

_live = '<span class="rt-tagx rt-tagx--live"><span class="rt-tagx__dot"></span>LIVE</span>'
_actions = f'''<div class="rt-sheet__title-row"><div class="rt-msheet-head">{_thumb()}<div style="display:flex;flex-direction:column;gap:4px;min-width:0"><div class="rt-msheet-head__name">Op Northwind</div><div class="rt-msheet-head__meta">{_live}<span>You host · <b class="rt-mono" style="color:var(--text)">4/9</b></span></div></div></div><button class="rt-close" aria-label="Close">{ic('close',22)}</button></div>
<div class="rt-codecard"><div style="flex:1"><div class="rt-codecard__label">Mission code</div><div class="rt-codecard__code">K7MQ-4XRT</div></div><button class="rt-sqbtn" aria-label="Copy">{ic('content-copy',20)}</button><button class="rt-sqbtn" aria-label="Share">{ic('share-variant-outline',20)}</button></div>
<div class="rt-links rt-links--compact">
<button class="rt-link" aria-label="Manage team, 2 requests waiting"><span class="rt-link__tile">{ic('account-cog-outline',20)}</span><span class="rt-link__text"><div class="rt-link__title">Manage team</div><div class="rt-link__subtitle">Members, invites and code</div></span><span class="rt-link__count">2</span>{ic('chevron-right',20)}</button>
<button class="rt-link"><span class="rt-link__tile">{ic('pencil-outline',20)}</span><span class="rt-link__text"><div class="rt-link__title">Rename</div><div class="rt-link__subtitle">Give it a new name</div></span>{ic('chevron-right',20)}</button>
<button class="rt-link rt-link--danger"><span class="rt-link__tile">{ic('trash-can-outline',20)}</span><span class="rt-link__text"><div class="rt-link__title">Delete</div><div class="rt-link__subtitle">Delete this mission</div></span>{ic('chevron-right',20)}</button>
</div>
<div style="display:flex;flex-direction:column;gap:8px"><button class="rt-sharebtn rt-sharebtn--stop"><span class="rt-sharebtn__disc">{ic('stop',18)}</span>End sharing</button>
<div class="rt-caption" style="display:flex;justify-content:center;align-items:center;gap:6px"><span style="flex:none;width:6px;height:6px;border-radius:9999px;background:var(--success)"></span><span style="flex:0 1 auto"><b style="color:var(--success)">Live</b> for 1 h 12 m · your team sees updates as they happen</span></div></div>'''

_menu = f'''<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">Menu</h2><button class="rt-close" aria-label="Close">{ic('close',22)}</button></div>
<div class="rt-links">
<button class="rt-link"><span class="rt-link__tile">{ic('account-circle-outline',22)}</span><span class="rt-link__text"><div class="rt-link__title">Account</div><div class="rt-link__subtitle">Sign in or create an account</div></span>{ic('chevron-right',20)}</button>
<button class="rt-link"><span class="rt-link__tile">{ic('help-circle-outline',22)}</span><span class="rt-link__text"><div class="rt-link__title">How RTAP works</div><div class="rt-link__subtitle">Host a mission, or join one</div></span>{ic('chevron-right',20)}</button>
<button class="rt-link"><span class="rt-link__tile">{ic('information-outline',22)}</span><span class="rt-link__text"><div class="rt-link__title">About</div><div class="rt-link__subtitle">Toolbar guide · version 1.0.0</div></span>{ic('chevron-right',20)}</button>
</div>'''

comp('SheetActions', 'Sheets', 640, f'''<div class="rt stage" style="flex-direction:row;align-items:flex-start;gap:24px">
<div>{cap("a mission's ⋯ sheet (shared, you host, live)")}{_sheetwrap(_actions)}</div>
<div>{cap('the app menu')}{_sheetwrap(_menu)}</div>
</div>''', '''
# SheetActions (the ⋯ sheet pattern)

A sheet of actions on one thing, as rows of a LinkGroup. A mission's ⋯ sheet (opened from its ⋯ or a long press) and the app's Menu use it.

- **Header** in place of the title: a 56 pt mission thumbnail (12 pt corners), the name in `sheet-title` on one line, and under it the run tag (LIVE, STOPPED…) with "You host · " or "Host {callsign} · " in `text-body` and the member count in mono bold ("4/9", `accent` when full). A personal mission says "Only on this device" or "Synced to the cloud" in `text-muted`. A ✕ sits beside it.
- **Mission code card** (shared missions): `surface-sunken` with a `border` edge, 16 pt corners and 16 pt padding. MISSION CODE in mono bold 11 with 3 pt tracking, `text-muted`, over the code in mono bold 24, then 44 pt Copy and Share buttons (Copy turns into a green check).
- **Rows** (compact LinkGroup), in order, as they apply: Sync to cloud ("Back it up and use it on other devices"), Keep on this device only ("Stop syncing it"), Manage team (`account-cog-outline`, "Members, invites and code", with the count of join requests waiting when there are any), Rename ("Give it a new name"), then Delete ("Delete this mission") or Leave ("Asks first; you can keep a copy") in `danger`.
- **Share button**: 56 pt with 12 pt corners. Start sharing is `accent` with a dark disc holding play; End sharing is `danger-strong` with stop. Under it, a centred `caption`: "Your team sees this map live once you start.", or while live a green dot and **Live** for 1 h 12 m · your team sees updates as they happen.
- If sharing has run out, a warning card (`surface` with a `border` edge, `cloud-alert-outline` in `accent`, "See plans" in bold `accent`) sits above the rows.
- **Steps stay in the sheet**: Rename swaps the rows for a name field and SheetButtons ("Save"); a confirm swaps them for SheetConfirm with a plain title, and the ✕ goes.
- **Landscape**: two columns, with the share button and code card on the left, and the warning and rows on the right.
- **App menu**: title "Menu", ✕, a full-size LinkGroup with Account ("Sign in or create an account", or the account's email), How RTAP works ("Host a mission, or join one"), and About ("Toolbar guide · version 1.0.0").

Source: `map/src/features/missions/MissionActionsSheet.tsx`, `missions/sheet/MissionSheetParts.tsx`, `sharing/ui/MissionCodeCard.tsx`, `sharing/ui/ShareButton.tsx`, `app-menu/AppMenuScreen.tsx`.
''', subtitle="A mission's ⋯ sheet and the app menu")


_qbtn = lambda icon, t: f'<button style="display:inline-flex;align-items:center;gap:8px;border-radius:12px;border:1px solid var(--border);background:var(--surface-raised);padding:12px 16px;font-size:14px;line-height:20px;font-weight:600;color:var(--text)">{ic(icon,18)}{t}</button>'
_qrs = f'''<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">Mission code</h2><button class="rt-close" aria-label="Close">{ic('close',22)}</button></div>
<div style="display:flex;flex-direction:column;align-items:center;gap:16px"><div class="rt-qr" style="width:264px;padding:8px">{_qr('mission')}</div>
<div style="display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center"><div class="rt-qr__code">K7MQ-4XRT</div><div class="rt-mono" style="font-size:14px;color:var(--text-muted)">Op Northwind</div>
<div style="font-weight:600">Scan it or type it in RTAP to request to join</div><div class="rt-caption">Turn your screen brightness up if it won't scan.</div></div></div>
<div style="border-top:1px solid var(--border-subtle);padding-top:16px;display:flex;flex-direction:column;gap:16px"><div style="display:flex;gap:12px">{_qbtn('content-copy','Copy')}{_qbtn('share-variant-outline','Share')}</div>
<div style="display:flex;align-items:center;gap:12px"><span class="rt-caption" style="flex:1;text-align:left">Code shared with the wrong people? Reset it — the old one stops working.</span>{_qbtn('refresh','Reset code')}</div></div>'''
_qrme = f'''<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">My code</h2><button class="rt-close" aria-label="Close">{ic('close',22)}</button></div>
<div style="display:flex;flex-direction:column;align-items:center;gap:16px"><div class="rt-qr" style="width:264px;padding:8px">{_qr('me')}</div>
<div style="display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center"><div class="rt-qr__code">K7RM-4QX2</div>
<div style="font-weight:600">Your QR code</div><div class="rt-caption">A teammate scans it in RTAP to invite you to their mission, or types the ID above. Turn your screen brightness up if it won't scan.</div></div></div>'''
comp('SheetQr', 'Sheets', 720, f'''<div class="rt stage" style="flex-direction:row;align-items:flex-start;gap:24px"><div>{cap('mission code · host')}{_sheetwrap(_qrs)}</div><div>{cap('my code (account)')}{_sheetwrap(_qrme)}</div></div>''', '''
# SheetQr (code display pattern)

A sheet that shows a code to scan or type: Mission code, and My code (your public ID). Always with a ✕.

- **QR tile**: a light `qr-background` square with 8 pt corners and dark `qr-module` modules, up to 264 pt wide in portrait (220 in landscape). While loading or failed it is `surface-input` with a `border` edge; failed shows `qrcode-remove` at 48 pt, muted. (The previews' QR codes are real: they encode the app's own `rtap:j1:` and `rtap:u1:` values.)
- **Text**, centred under it in portrait: the code in mono bold 24 with 4 pt tracking ("K7MQ-4XRT"), the mission name in mono 14 `text-muted`, a semibold `body` heading, and a `caption` hint.
- **Footer** under a `border-subtle` line: buttons sized to their content, with an 18 pt icon and a 14 pt semibold label, `surface-raised` with a `border` edge (Copy, which becomes Copied, and Share). The host also gets a hint and "Reset code" (confirmed in a ConfirmDialog). A member sees who approves instead.
- **My code**: the public ID large, "Your QR code", then "A teammate scans it in RTAP to invite you to their mission, or types the ID above. Turn your screen brightness up if it won't scan."
- **Landscape**: the tile beside the text column.

Source: `map/src/features/sharing/ui/QrSheet.tsx`, `sharing/MissionCodeScreen.tsx`, `account/MyCodeScreen.tsx`.
''', subtitle='Mission code and My code')

_choices = f'''<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">Join a mission</h2><button class="rt-close" aria-label="Close">{ic('close',22)}</button></div>
<p style="margin:0;color:var(--text-muted);font-size:16px;line-height:24px">Your host's mission code asks to join; they approve it. Joining is free.</p>
<div style="display:flex;flex-direction:column;gap:12px">
<button class="rt-choice"><span class="rt-choice__tile">{ic('qrcode-scan',22)}</span><span style="flex:1;display:flex;flex-direction:column;gap:2px"><div class="rt-choice__title">Scan QR code</div><div class="rt-choice__text">Point your camera at the code on your host's device.</div></span>{ic('chevron-right',20)}</button>
<button class="rt-choice"><span class="rt-choice__tile">{ic('keyboard-outline',22)}</span><span style="flex:1;display:flex;flex-direction:column;gap:2px"><div class="rt-choice__title">Enter code</div><div class="rt-choice__text">Type the 8-character code your host sent you.</div></span>{ic('chevron-right',20)}</button>
</div>'''
_cover = f'''<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">Start with</h2></div>
<p style="margin:0" class="rt-caption" align="left"><span style="display:block;text-align:left">Pick what covers this mission. An Op Pass starts its 72 hours when you tap Start sharing, and stays with this mission.</span></p>
<div style="display:flex;flex-direction:column;gap:12px">
<button class="rt-radio-card rt-radio-card--selected"><span class="rt-radio"></span><span style="flex:1;display:flex;flex-direction:column;gap:4px"><div class="rt-radio-card__name">SQUAD MONTHLY</div><div class="rt-radio-card__detail">Up to 9 members · your subscription</div></span></button>
<button class="rt-radio-card"><span class="rt-radio"></span><span style="flex:1;display:flex;flex-direction:column;gap:4px"><div class="rt-radio-card__name">PLATOON OP PASS</div><div class="rt-radio-card__detail">Up to 30 members · 72 hours · 2 unused</div></span></button>
</div>
<div class="rt-actions"><button class="rt-btn">Cancel</button><button class="rt-btn rt-btn--primary">Start sharing</button></div>'''
comp('SheetChoices', 'Sheets', 560, f'''<div class="rt stage" style="flex-direction:row;align-items:flex-start;gap:24px">
<div>{cap('choice rows')}{_sheetwrap(_choices)}</div>
<div>{cap('radio cards')}{_sheetwrap(_cover)}</div>
</div>''', '''
# SheetChoices (picker pattern)

A sheet that asks the person to pick one way forward.

- **Choice rows** (Join a mission): separate cards, not one LinkGroup. Each is `surface-raised` with a `border` edge, 12 pt corners and 12 pt padding: a 44 pt `surface` tile (8 pt corners) with a 22 pt `accent` icon, a bold `body` title over a `caption` line in `text-muted`, and a muted chevron. A `body` message in `text-muted` sits above them. Example: "Scan QR code" / "Point your camera at the code on your host's device."; "Enter code" / "Type the 8-character code your host sent you."
- **Radio cards** (Start with, Use an Op Pass): at least 64 pt, 16 pt corners and 16 × 12 pt padding, `surface` with a `border` edge, or an `accent` border on `accent-selected` when picked. A 24 pt radio (2 pt `text-muted` ring, or filled `accent` with a dark dot) sits before the name in mono bold 14 UPPERCASE with 2 pt tracking, over a mono 14 detail in `text-muted`. They end with SheetButtons ("Start sharing" / "Use pass").
- The radio-card copy in the preview other than the hint is an example: the real details come from the account's plan and passes.

Source: `map/src/features/sharing/JoinChoiceSheet.tsx`, `sharing/CoverSheet.tsx`, `sharing/messages.ts`.
''', subtitle='Choice rows and radio cards')

# ---- Missions
def _counts(u, p, l, g):
    return (f'<div class="rt-mcard__counts"><span>{ic("rhombus-outline",16,"rt-v-friendly")}{u}</span><span style="color:var(--text)"><span style="color:var(--accent);display:inline-flex">{ic("map-marker-outline",16)}</span>{p}</span>'
            f'<span><span style="color:var(--text-muted);display:inline-flex">{ic("vector-polyline",16)}</span>{l}</span><span><span style="color:var(--hostile);display:inline-flex">{ic("pentagon-outline",16)}</span>{g}</span></div>')
def _card(name, last=False, host=None, status='', counts='', thumb=True, tag='', waiting=0):
    th = _thumb('rt-thumb--card') if thumb else f'<div class="rt-thumb rt-thumb--card rt-thumb--empty">{ic("map-outline",24)}</div>'
    if waiting:
        word = 'request' if waiting == 1 else 'requests'
        th = f'<div class="rt-mcard__thumbwrap">{th}<button class="rt-reqpill" aria-label="{waiting} {word} waiting">{ic("account-clock",14)}{waiting}</button></div>'
    lt = '<span class="rt-tagx rt-tagx--last"><span class="rt-tagx__dot" style="background:var(--accent)"></span>LAST</span>' if last else ''
    if host:
        k = host.index('</svg>') + 6
        host = host[:k] + f'<span class="rt-mcard__hosttext">{host[k:]}</span>'
    hl = f'<div class="rt-mcard__line rt-mcard__host">{host}</div>' if host else ''
    dots = f'<span style="color:var(--text-muted);display:inline-flex">{ic("dots-horizontal",24)}</span>'
    return (f'<div class="rt-mcard">{th}<div class="rt-mcard__text"><div style="display:flex;align-items:center;gap:8px"><span class="rt-mcard__name">{name}</span>{lt}</div>{hl}'
            f'<div class="rt-mcard__line">{tag}<span>{status}</span></div>{counts}</div>{dots}</div>')
_ondev = f'<span class="rt-tagx">{ic("cellphone",12)}ON DEVICE</span>'
_synced = f'<span class="rt-tagx">{ic("cloud-check-outline",12)}SYNCED</span>'
_notstarted = '<span class="rt-tagx"><span class="rt-tagx__dot rt-tagx__dot--hollow"></span>NOT STARTED</span>'
_stopped = f'<span class="rt-tagx rt-tagx--stopped">{ic("pause",12)}STOPPED</span>'
_ended = '<span class="rt-tagx"><span class="rt-tagx__square"></span>ENDED</span>'

def _reqcard(name, declined=False):
    """RequestCard: the user's own request to join, under JOINED on Missions."""
    cls = ' rt-reqcard--declined' if declined else ''
    icon = ic('close-circle-outline', 28) if declined else ic('clock-outline', 28)
    line = 'Declined' if declined else 'Waiting for approval'
    act = 'Dismiss' if declined else 'Cancel'
    return (f'<div class="rt-reqcard{cls}"><svg class="rt-reqcard__edge" aria-hidden="true"><rect x="1" y="1" rx="15" ry="15" style="width:calc(100% - 2px);height:calc(100% - 2px)"/></svg>'
            f'<span class="rt-reqcard__tile">{icon}</span><div class="rt-reqcard__text"><div class="rt-reqcard__name">{name}</div><div class="rt-reqcard__line">{line}</div></div>'
            f'<button class="rt-reqcard__btn">{act}</button></div>')

_c1 = _card('Op Northwind', True, f'{ic("access-point",16)}You host · <b class="rt-mono" style="color:var(--text)">4/9</b> members', '7 h ago', _counts(6, 14, 3, 2), tag=_live, waiting=2)
_c2 = _card('Range day 3', False, f'{ic("account-multiple-outline",16)}Host <b class="rt-mono" style="color:var(--text)">VIPER 6</b> · <b class="rt-mono" style="color:var(--text)">6/9</b> members', 'By itself · 2 d ago', _counts(2, 5, 1, 0), tag=_stopped)
_c3 = _card('Land nav practice', False, None, 'Opened 3 d ago', _counts(0, 8, 2, 0), tag=_ondev)
_c4 = _card('Recon plan', False, None, 'Never opened', '<div class="rt-mcard__line">Empty — nothing plotted yet</div>', thumb=False, tag=_synced)
comp('MissionCard', 'Missions', 560, f'''<div class="rt stage" style="background:var(--surface-sunken);min-height:100vh;box-sizing:border-box">
{cap('last opened · hosting, live · 2 requests waiting')}{_c1}
{cap('joined · stopped')}{_c2}
{cap('personal · on device')}{_c3}
{cap('personal · synced · no snapshot yet')}{_c4}
<div>{cap('run and place tags')}<div class="rowx" style="gap:8px">{_live}{_stopped}{_ended}{_notstarted}{_ondev}{_synced}</div></div>
</div>''', '''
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
''', subtitle='Mission rows, run and place tags, counts')

# ---- MissionsAccount (MissionsAccountPanel.tsx, account-parts.tsx): the top of the Missions list, portrait
_menu = f'<button class="rt-menubtn" aria-label="Menu">{ic("menu",26)}</button>'
def _avatar(size, badge='star'):
    g = {'star': ic('star', 12), 'danger': ic('exclamation-thick', 12)}[badge] if size == 'portrait' else ''
    cls = ' rt-avatar__badge--danger' if badge == 'danger' else ''
    lab = 'Email not confirmed' if badge == 'danger' else 'Squad subscription'
    return f'<span class="rt-avatar rt-avatar--{size}" aria-label="{lab}">V2<span class="rt-avatar__badge{cls}">{g}</span></span>'
_callchip = (f'<button class="rt-callchip" aria-label="VIPER 2. Show account" aria-expanded="false">{_avatar("chip")}'
             f'<span class="rt-callchip__name">VIPER 2</span><span class="rt-vsep"></span>{ic("chevron-down",18)}</button>')
_nudge = '<span class="rt-nudge"></span>'
def _signpill(folded):
    return (f'<button class="rt-signpill" aria-label="Not signed in. {"Show" if folded else "Hide"} sign in" aria-expanded="{"false" if folded else "true"}">'
            f'<span class="rt-signpill__dot"></span><span class="rt-signpill__label">NOT SIGNED IN</span><span class="rt-vsep"></span>'
            f'{ic("chevron-down" if folded else "chevron-up",18)}' + (_nudge if folded else '') + '</button>')
_profile = (f'<div class="rt-profile">{_avatar("portrait")}<div class="rt-profile__text"><div class="rt-profile__callsign">VIPER 2</div>'
            f'<div class="rt-profile__email">viper2@example.com</div><div class="rt-profile__chips">'
            f'<span class="rt-acctchip"><span class="rt-acctchip__key">ID</span><span class="rt-acctchip__value">K7RM-4QX2</span>{ic("content-copy",14)}</span>'
            f'<span class="rt-acctchip">{ic("star",14)}<span class="rt-acctchip__plan">SQUAD · 9</span></span></div></div>'
            f'<button class="rt-foldbtn" aria-label="Hide account" aria-expanded="true">{ic("chevron-up",20)}</button></div>')
_signin = (f'<div class="rt-signin"><div><h2 class="rt-signin__title">Sign in to join your team</h2><p class="rt-signin__body">Get a callsign and share missions with your team.</p></div>'
           f'<div class="rt-signin__buttons"><button class="rt-btn rt-btn--primary">{ic("login",20)}Sign in</button><button class="rt-btn" style="background:transparent">Create account</button></div></div>')
_divider = '<div class="rt-acct-divider"></div>'
ACCT = {
    'in-open': f'<div class="rt-acct-row"><span class="rt-page__brand">RTAP</span>{_menu}</div>{_profile}{_divider}',
    'in-folded': f'<div class="rt-acct-row"><div style="flex:1;min-width:0">{_callchip}</div>{_menu}</div>',
    'out-open': f'<div class="rt-acct-row">{_signpill(False)}{_menu}</div>{_signin}{_divider}',
    'out-folded': f'<div class="rt-acct-row">{_signpill(True)}{_menu}</div>',
}
def _acct_frame(k):
    return f'<div class="rt rt-page" style="width:390px;background:var(--surface-sunken);border-radius:20px;padding:16px;box-sizing:border-box">{ACCT[k]}</div>'
comp('RequestCard', 'Missions', 300, f'''<div class="rt stage" style="background:var(--surface-sunken);min-height:100vh;box-sizing:border-box">
{cap('waiting for approval')}{_reqcard('Op Ridgeline')}
{cap('declined')}{_reqcard('Range day 4', True)}
</div>''', '''
# RequestCard

The user's own request to join a mission, at the end of JOINED on Missions (where the mission lands once approved): a mission card still to come.

- **Shape**: the mission card's 16 pt corners, 16 × 14 pt padding and a 16 pt gap. The edge is a 2 pt dashed line with short dashes (4 on, 2 off), the same thickness on every side.
- **Waiting**: an `accent` dashed edge on `accent-wash`. A 52 pt tile (14 pt corners) on `accent-selected-tag` holds a 28 pt `accent` `clock-outline`. The mission's name in `title-lg` on one line, then "Waiting for approval" in 14 semibold `accent`. Cancel asks first (a sheet), then withdraws the request.
- **Declined**: the same shape, plain: a `border` dashed edge on 60% `surface`, a `surface-raised` tile with a `danger` `close-circle-outline`, "Declined" in `text-muted`, and Dismiss (no question) to clear it.
- **Button**: 44 pt tall, 8 pt corners, `surface-raised` with a `border` edge, 16 pt sides, 14 semibold `text`.
- Cards in the list are 10 pt apart.

Source: `map/src/features/sharing/MyRequests.tsx`, `map/src/components/ui/DashedOutline.tsx`.
''')

comp('CountCircle', 'Feedback', 230, f'''<div class="rt stage" style="background:var(--surface-sunken)">
{cap('the circle')}<div class="rowx" style="gap:12px">{_cc(1)}{_cc(2)}{_cc(12)}</div>
{cap("Manage team · the Requests heading")}<div style="display:flex;align-items:center;gap:8px" aria-label="Requests, 2 requests waiting"><span class="rt-sechead__title" style="color:var(--text-muted)">REQUESTS</span>{_cc(2)}</div>
{cap("Team menu header · Manage team")}<div class="rowx"><button class="rt-hbtn rt-hbtn--icon" style="position:relative" aria-label="Manage team, 2 requests waiting">{ic('account-cog-outline',20)}<span class="rt-hbtn__count">{_cc(2)}</span></button></div>
</div>''', '''
# CountCircle

How many join requests wait for this user to answer, as an amber circle. The same circle sits on the Team menu's Manage team button and beside the Requests heading on Manage team, so the eye follows it from one to the other.

- 20 pt tall and at least 20 pt wide, fully round, 4 pt sides: `accent` with a 1 pt `surface` edge, the number in 12 bold `on-accent`.
- It never speaks alone: its holder is read with it ("Manage team, 2 requests waiting"; "Requests, 2 requests waiting").
- On a header icon button it sits 8 pt out past the top right corner. On the Requests heading (mono bold 11, 3 pt tracking, `text-muted`) it follows 8 pt after the word, in place of the " · 2" other headings use.
- Elsewhere the same news shows as: a 10 pt `accent` dot on the toolbar's TEAM (Toolbar), a 24 pt count before the chevron on Manage team rows (LinkGroup), and a pill on a mission card's thumbnail (MissionCard).

Source: `map/src/components/ui/CountCircle.tsx`, `map/src/features/sharing/ui/team-parts.tsx` (`TeamSection`), `map/src/components/menu/MenuHeader.tsx`.
''')

comp('MissionsAccount', 'Missions', 600, f'''<div class="rt stage" style="display:grid;grid-template-columns:repeat(2,390px);gap:24px">
<div>{cap('signed in · details open')}{_acct_frame('in-open')}</div>
<div>{cap('signed in · folded: the callsign chip')}{_acct_frame('in-folded')}</div>
<div>{cap('signed out · prompt open')}{_acct_frame('out-open')}</div>
<div>{cap('signed out · folded: amber nudge dot')}{_acct_frame('out-folded')}</div>
<div style="grid-column:span 2">{cap('avatar badges: subscription · email not confirmed')}<div class="rowx" style="gap:20px">{_avatar('portrait')}{_avatar('portrait','danger')}{_avatar('chip')}</div></div>
</div>''', '''
# MissionsAccount

The top of the Missions list in portrait: who is signed in, or the prompt to sign in. It folds to one row and the app remembers that between launches. Every Missions design starts with one of these four states.

- **Top row** (44 pt): on the left, RTAP (`page-top`) while the details are open; folded, the **callsign chip** takes its place. Signed out, the **NOT SIGNED IN pill** is always there. The ☰ app menu button (26 pt icon) sits on the right.
- **Callsign chip** (signed in, folded): a 36 pt pill, `surface` with a `border` edge, round ends. It holds a 26 pt round avatar (4 pt inset, concentric with the end), the callsign in mono bold 14 UPPERCASE with 2 pt tracking, a 1 × 20 pt `border` rule and a muted 18 pt `chevron-down`. Tapping it opens the details.
- **NOT SIGNED IN pill** (signed out): a 36 pt round-ended outline pill (`border`, no fill). A hollow 8 pt muted dot, NOT SIGNED IN in mono bold 11 with 2 pt tracking, a 16 pt rule, then a chevron that points up while open and down while folded. Folded, an amber 12 pt nudge dot sits on its top-right corner (ringed in `surface-sunken`) so signing in isn't forgotten.
- **Details, signed in** (16 pt below the row): a 60 pt avatar (16 pt corners, `surface-raised`, initials in mono bold 24). Beside it, the callsign in mono bold 24/30 UPPERCASE, the email in 16 `text-body`, then two chips: **ID** (mono 13, muted ID, bold value, amber copy icon; tap copies, "Copied" for 2 s) and **plan** (amber star with SQUAD · 9, or a muted outline star with FREE, plus any unused Op Passes; tap opens Plans). A 40 pt round ⌃ button on the right folds it. The avatar and name open Account.
- **Details, signed out**: "Sign in to join your team" (20/26 bold), "Get a callsign and share missions with your team." (14/20 muted), then Sign in (amber, `login` icon) and Create account (outlined) side by side, 42 pt tall. With two or more accounts on the device, an account picker sits above the prompt.
- **Avatar badge**, in the bottom-right corner, ringed in `surface-sunken`: a red ! while the email isn't confirmed, else an amber star for a subscription or an amber ticket for an Op Pass. With none of these there's no badge. On the chip it's a plain 10 pt dot.
- A `border-subtle` divider runs edge to edge 24 pt under open details. Folded, there's no divider, and MISSIONS follows the row.
- While searching, the details fold away and the top row stays. A build with no account server shows only RTAP and ☰.
- **Landscape**: the same content becomes a left column (32% of the width) that folds to a rail.

Source: `map/src/features/missions/list/MissionsAccountPanel.tsx`, `account-parts.tsx`, `MissionsAccountColumn.tsx`, `PhoneAccountPicker.tsx`.
''', subtitle='Account header: callsign chip, NOT SIGNED IN pill, details')

_screen = f'''<div class="rt rt-page" style="width:390px;height:844px;background:var(--surface-sunken);border-radius:28px;flex:none">
<img class="rt-page__art" src="/_blob/728c646decb11556acf1337e7f102901" alt="" width="390" height="844">
<div style="position:relative;padding:59px 16px 0">
{ACCT['in-open']}
<div style="display:flex;align-items:center;gap:12px;padding:16px 0 12px"><span class="rt-missions-title" style="flex:1">MISSIONS</span><button class="rt-sqbtn" aria-label="Search">{ic('magnify',24)}</button><button class="rt-newbtn">{ic('plus',22)}New</button></div>
<div style="display:flex;align-items:center;gap:6px"><div style="flex:1;min-width:0;overflow:hidden;display:flex;gap:6px"><button class="rt-pill rt-pill--selected">All <span class="rt-pill__count">4</span></button><button class="rt-pill">Hosting <span class="rt-pill__count">1</span></button><button class="rt-pill">Joined <span class="rt-pill__count">1</span></button><button class="rt-pill">Personal <span class="rt-pill__count">2</span></button></div><button aria-label="Sort: Recent" style="flex:none;width:44px;height:36px;display:flex;align-items:center;justify-content:center;border-radius:12px;border:1px solid var(--border);color:var(--text)">{ic('swap-vertical',20)}</button></div>
<div class="rt-sechead"><div class="rt-sechead__row">{ic('access-point',16)}<span class="rt-sechead__title">HOSTING  ·  1</span></div><div class="rt-caption" style="text-align:left">You own these and share them with your team.</div></div>
{_c1}
<div class="rt-sechead"><div class="rt-sechead__row">{ic('account-multiple-outline',16)}<span class="rt-sechead__title" style="flex:1">JOINED  ·  1</span><button class="rt-btn rt-btn--compact" style="min-height:32px;padding:0 10px;font-weight:700">{ic('plus',16)}Join</button></div><div class="rt-caption" style="text-align:left">Hosted by someone else. You see what they share.</div></div>
{_c2}
{_reqcard('Op Ridgeline')}
</div></div>'''
_empty = f'''<div class="rt rt-page" style="width:390px;height:844px;background:var(--surface-sunken);border-radius:28px;flex:none">
<img class="rt-page__art" src="/_blob/728c646decb11556acf1337e7f102901" alt="" width="390" height="844">
<div style="position:relative;padding:59px 16px 0;height:100%;display:flex;flex-direction:column">
{ACCT['out-open']}
<div style="padding:16px 0 12px"><span class="rt-missions-title">MISSIONS</span></div>
<div style="flex:1"></div>
<div style="display:flex;flex-direction:column;align-items:center;text-align:center;padding:24px 0">
<div style="width:56px;height:56px;border-radius:16px;border:1px dashed var(--border);background:var(--surface-raised);display:flex;align-items:center;justify-content:center;color:var(--text-muted);margin-bottom:8px">{ic('map-outline',26)}</div>
<div style="font-size:24px;line-height:32px;font-weight:700">No missions yet</div>
<p style="margin:8px 0 0;color:var(--text-muted);font-size:16px;line-height:24px">A mission is a map for one operation or training day. Keep it on this device, or share it with your team.</p>
<div style="display:flex;flex-direction:column;gap:12px;margin-top:32px;width:100%">
<button class="rt-btn rt-btn--primary" style="height:48px;font-size:18px">{ic('plus',22)}Create mission</button>
<button class="rt-btn" style="height:48px;font-size:18px;font-weight:700">{ic('account-multiple-outline',22)}Join a mission</button></div>
<div style="margin-top:24px;display:flex;align-items:center;gap:6px;color:var(--text-muted);font-weight:600">{ic('help-circle-outline',18)}How RTAP works</div>
</div><div style="flex:1.6"></div></div></div>'''
def _egcard(icon, title, text, action):
    return (f'<div class="rt-emptycard"><span class="rt-emptycard__tile">{ic(icon,22)}</span><div style="flex:1;display:flex;flex-direction:column;gap:2px"><div style="font-weight:700">{title}</div>'
            f'<div class="rt-caption" style="text-align:left">{text}</div></div><span class="rt-emptycard__action">{action}{ic("arrow-right",16)}</span></div>')
_egc = (_egcard('access-point', 'Host a mission', 'Create a mission, then share it with your team.', 'Create')
        + '<div style="height:10px"></div>' + _egcard('account-multiple-outline', 'Join a mission', "Scan or type your host's mission code. It's free.", 'Join'))
comp('MissionsScreen', 'Missions', 900, f'''<div class="rt stage" style="flex-direction:row;align-items:flex-start;gap:24px">
<div>{cap('missions list')}{_screen}</div>
<div>{cap('no missions yet')}{_empty}</div>
<div style="width:390px">{cap('empty group cards (under All)')}{_egc}</div>
</div>''', '''
# MissionsScreen

The Missions list, the app's home before a mission opens, and its empty state. The account area at the top is MissionsAccount.

- **Ground**: `surface-sunken` with the topographic Backdrop (page strength) behind the whole screen in portrait, placed full-bleed from the top-left corner. Content has 16 pt sides.
- **Top**: MissionsAccount: RTAP or the callsign chip / NOT SIGNED IN pill, and ☰, with the account details or sign-in prompt folding under them.
- **Header**: MISSIONS in mono bold 28/34 with 1 pt tracking, then a 44 pt search button (`surface-raised` with a `border` edge) and the amber New button (44 pt, `plus` 22 and a bold "New"). Search and New show only once there are missions. Search opens a field ("Search by name") with Cancel below the header.
- **Filters**: 36 pt pills, All / Hosting / Joined / Personal, each with a mono count. The picked one has an `accent` border on `accent-selected`. A sort button (swap-vertical) toggles Recent and Oldest.
- **Sections**, in order Hosting, Joined, Personal: a 16 pt muted icon, the heading in mono bold 11 with 3 pt tracking ("HOSTING  ·  2"), and a `caption` hint: "You own these and share them with your team." / "Hosted by someone else. You see what they share." / "Just for you, not shared yet. Start one to bring your team in." Joined has a small "+ Join" button. Cards are 10 pt apart.
- **Empty group card** (under All, for Hosting or Joined with none): a dashed `border` card on 60% `surface` with a 44 pt `accent` icon tile, a bold title, a `caption` line and an amber action with an arrow. Examples: "Host a mission" / "Create a mission, then share it with your team." / Create; "Join a mission" / "Scan or type your host's mission code. It's free." / Join. An empty Personal section says "None yet. Tap New to make a mission: it stays on this device unless you sync it or start sharing it."
- **Notices** above the list use the info toast's colors as a card, with a dismiss ✕.
- **No missions yet**: centred a little above the middle, at most 440 pt wide. A 56 pt dashed tile with `map-outline`, "No missions yet" in `title-2xl`, the body "A mission is a map for one operation or training day. Keep it on this device, or share it with your team.", then "Create mission" (amber, 48 pt) and "Join a mission" (outlined, 48 pt), and the link "How RTAP works".
- **Landscape**: see MissionsLandscape. The account area becomes a column on the left that folds to a rail.

Source: `map/src/features/missions/MissionsScreen.tsx`, `missions/list/MissionsHeader.tsx`, `EmptyGroupCard.tsx`, `NoticeCard.tsx`, `map/src/features/onboarding/EmptyMissions.tsx`.
''', subtitle='List with filters and sections; empty state')

# ---- Missions in landscape (MissionsScreen.tsx + MissionsAccountColumn.tsx): 844 x 390, insets 59 / 59 / 21
_BD_COL, _BD_RAIL = '25864ae190b98c2f9cb352a5958f0dce', '2d2889df78e50a28eba26424b1faf6f9'
def _bd(blob, w, h):
    return f'<img class="rt-page__art" src="/_blob/{blob}" alt="" width="{w}" height="{h}">'
_toggle_open = f'<button class="rt-sqtoggle" aria-label="Hide account" aria-expanded="true">{ic("chevron-left",22)}</button>'
def _toggle_closed(nudge):
    return f'<button class="rt-sqtoggle" aria-label="{"Show sign in" if nudge else "Show account"}" aria-expanded="false">{ic("chevron-right",22)}{_nudge if nudge else ""}</button>'
_chips = (f'<div class="rt-profile__chips"><span class="rt-acctchip"><span class="rt-acctchip__key">ID</span><span class="rt-acctchip__value">K7RM-4QX2</span>{ic("content-copy",14)}</span>'
          f'<span class="rt-acctchip">{ic("star",14)}<span class="rt-acctchip__plan">SQUAD · 9</span></span></div>')
def _avatar_l(size):
    return f'<span class="rt-avatar rt-avatar--{size}" aria-label="Squad subscription">V2<span class="rt-avatar__badge">{ic("star",12 if size=="landscape" else 10)}</span></span>'
_col_in = (f'<div class="rt-profile rt-profile--stacked" style="margin-top:24px">{_avatar_l("landscape")}<div class="rt-profile__text">'
           f'<div class="rt-profile__callsign">VIPER 2</div><div class="rt-profile__email">viper2@example.com</div>{_chips}</div></div>'
           f'<div class="rt-mland__fill"></div><button class="rt-acctbtn">{ic("account-outline",22)}<span style="flex:1;text-align:left">Account</span><span style="color:var(--text-muted);display:inline-flex">{ic("chevron-right",20)}</span></button>')
_col_out = ('<div class="rt-outpill" style="margin-top:24px"><span style="display:flex;align-items:center;gap:8px"><span class="rt-signpill__dot"></span><span class="rt-signpill__label">NOT SIGNED IN</span></span></div>'
            '<div class="rt-signin rt-signin--large" style="padding-top:20px"><div><h2 class="rt-signin__title">Sign in to join your team</h2><p class="rt-signin__body">Get a callsign your team can see and share missions.</p></div></div>'
            f'<div class="rt-mland__fill"></div><div class="rt-signin__buttons rt-signin__buttons--stacked"><button class="rt-btn rt-btn--primary">{ic("login",20)}Sign in</button><button class="rt-btn" style="background:transparent">Create account</button></div>')
def _column(signed_in):
    return (f'<div class="rt-mland__col" style="width:270px"><div class="rt-mland__top"><div class="rt-acct-row"><span class="rt-page__brand">RTAP</span>{_toggle_open}</div></div>'
            f'<div class="rt-mland__body" style="padding-bottom:37px">{_col_in if signed_in else _col_out}</div></div>')
def _rail(signed_in):
    mid = (f'<div style="margin-top:20px">{_avatar_l("rail")}</div><div class="rt-rail__vertical"><span class="rt-rail__name">VIPER 2</span></div>'
           f'<button class="rt-railbtn" aria-label="Account">{ic("account-outline",22)}</button>') if signed_in else (
           '<div class="rt-rail__vertical" style="margin-top:20px"><span class="rt-outpill"><span style="display:flex;align-items:center;gap:8px"><span class="rt-signpill__dot"></span><span class="rt-signpill__label">NOT SIGNED IN</span></span></span></div>'
           f'<button class="rt-railbtn rt-railbtn--primary" aria-label="Sign in">{ic("login",22)}</button>')
    return (f'<div class="rt-mland__col" style="width:68px"><div class="rt-rail" style="padding-bottom:37px">'
            f'<div style="min-height:44px;display:flex;align-items:center">{_toggle_closed(not signed_in)}</div>{mid}</div></div>')
_lheader = (f'<div style="display:flex;align-items:center;gap:12px;padding:6px 12px 12px 20px;min-height:44px"><span class="rt-missions-title" style="flex:1">MISSIONS</span>'
            f'<button class="rt-sqbtn" aria-label="Search">{ic("magnify",24)}</button><button class="rt-newbtn">{ic("plus",22)}New</button>'
            f'<button class="rt-menubtn" aria-label="Menu">{ic("menu",26)}</button></div>')
_lpills = ('<div style="display:flex;align-items:center;gap:6px;padding:0 12px 0 20px"><div style="flex:1;min-width:0;overflow:hidden;display:flex;gap:6px">'
           '<button class="rt-pill rt-pill--selected">All <span class="rt-pill__count">4</span></button><button class="rt-pill">Hosting <span class="rt-pill__count">1</span></button><button class="rt-pill">Joined <span class="rt-pill__count">1</span></button><button class="rt-pill">Personal <span class="rt-pill__count">2</span></button></div>'
           f"""<button aria-label="Sort: Recent" style="flex:none;width:44px;height:36px;display:flex;align-items:center;justify-content:center;border-radius:12px;border:1px solid var(--border);color:var(--text)">{ic('swap-vertical',20)}</button>""" + '</div>')
_lhost = (f'<div style="padding:0 12px 0 20px"><div class="rt-sechead"><div class="rt-sechead__row">{ic("access-point",16)}<span class="rt-sechead__title">HOSTING  ·  1</span></div>'
          f'<div class="rt-caption" style="text-align:left">You own these and share them with your team.</div></div>{_c1}</div>')
def _land(signed_in, folded):
    bd = _bd(_BD_RAIL, 127, 390) if folded else _bd(_BD_COL, 329, 390)
    left = _rail(signed_in) if folded else _column(signed_in)
    return (f'<div class="rt rt-page rt-mland" style="width:844px;height:390px;padding:0 59px;border-radius:28px;flex:none">{bd}'
            f'{left}<div class="rt-mland__part">{_lheader}{_lpills}{_lhost}</div></div>')
comp('MissionsLandscape', 'Missions', 1760, f'''<div class="rt stage" style="display:grid;grid-template-columns:844px;gap:20px">
<div>{cap('signed in · column open')}{_land(True, False)}</div>
<div>{cap('signed in · folded to the rail')}{_land(True, True)}</div>
<div>{cap('signed out · column open')}{_land(False, False)}</div>
<div>{cap('signed out · rail, with the amber nudge')}{_land(False, True)}</div>
</div>''', '''
# MissionsLandscape

The Missions list in landscape. The account area becomes a column on the left that folds to a narrow rail. Nothing else in the app is laid out like this, so landscape Missions designs start from it.

- **Layout** (844 × 390 with the safe areas): the screen is `surface-sunken`. The **account column** takes 32% of the width (270 pt), with a `border-subtle` line on its right. The **missions part** fills the rest, with a `border-subtle` line on its right edge too, 20 pt padding on its left and 12 pt on its right.
- **Backdrop**: the topographic Backdrop (page strength) sits behind the account column only, from the screen's left edge, and narrows with it as it folds. The missions part stays plain. Exact art at these sizes: `topo-page-missions-column.svg` (329 × 390) and `topo-page-missions-rail.svg` (127 × 390). In portrait the backdrop covers the whole screen.
- **Column, open**: RTAP and a square ‹ button at the top (40 pt, 12 pt corners, `surface-raised` with a `border-subtle` edge) fold it.
  - Signed in: under them, a stacked profile (52 pt avatar, callsign in mono bold 20/26, email, ID and plan chips). An Account row sits at the bottom (44 pt, `border` outline, `account-outline`, bold "Account", muted chevron).
  - Signed out: the NOT SIGNED IN pill, "Sign in to join your team" (22/28), "Get a callsign your team can see and share missions." (15/22 muted). Sign in (amber) and Create account (outlined) are stacked at the bottom, 44 pt each.
  - What sits under the top row scrolls when it needs more room.
- **Rail, folded** (68 pt wide): › at the top (with the amber nudge dot when signed out), then:
  - Signed in: a 44 pt avatar and the callsign written bottom to top (mono bold 14, 3 pt tracking). A 44 pt Account button sits at the bottom.
  - Signed out: the NOT SIGNED IN pill, turned on its side. A 44 pt amber Sign in button sits at the bottom.
  - Tapping the identity also opens the column.
- **Fold**: 300 ms on the iOS sheet curve. The column narrows while its content fades and slides left, and the rail fades in. The missions widen into the room, and the backdrop narrows with them. The choice is shared with portrait's fold and remembered between launches.
- **Missions header**: sits 6 pt from the top (closer than portrait), and ☰ (the app menu) moves to the end of the MISSIONS row, the top right of the screen. Search and New are as in portrait.

Source: `map/src/features/missions/MissionsScreen.tsx`, `missions/list/MissionsAccountColumn.tsx`, `account-collapse.ts`, `account-parts.tsx`, `MissionsHeader.tsx`.
''', subtitle='Collapsible account column and rail')

# ---------------------------------------------------------------- MapHintBar (PlaceBar, LineDrawBar, MeasureBar)
def _hb(hint, buttons):
    return f'<div class="rt-hintbar"><span class="rt-hintbar__icon rt-halo">{ic("gesture-tap",18)}</span><span class="rt-hintbar__hint">{hint}</span><div class="rt-hintbar__buttons">{buttons}</div></div>'
_ctr = f'<button class="rt-btn rt-btn--compact">{xh(14)}CTR</button>'
def _ctrtext(t):
    return f'<button class="rt-btn rt-btn--compact">{xh(14)}{t}</button>'
_x = f'<button class="rt-btn rt-btn--compact" aria-label="Cancel">{ic("close",16)}</button>'
_undo = f'<button class="rt-btn rt-btn--compact" aria-label="Undo">{ic("undo",16)}</button>'
_undo_off = f'<button class="rt-btn rt-btn--compact" aria-label="Undo" disabled>{ic("undo",16)}</button>'
_done = f'<button class="rt-btn rt-btn--compact">{ic("check",16)}Done</button>'

def _row(label, bar):
    return f'<div>{cap(label)}{bar}</div>'

_variants = ''.join([
    _row('place a unit or point · pick the OP', _hb('Tap map', _ctr + _x)),
    _row('set your position by hand', _hb('Tap your position', _ctr + _x)),
    _row('draw a line or shape · nothing to undo yet', _hb('Tap map', _ctr + _undo_off)),
    _row('draw · a point added', _hb('Tap map', _ctr + _undo)),
    _row('draw · moving the selected point', _hb('Tap map', _ctrtext('Move to CTR') + _done)),
    _row('draw a circle', _hb('Tap map', _ctrtext('Set center at CTR'))),
    _row('measure', _hb('Set start', _ctr + _x)),
    _row('measure · both ends set', _hb('Tap point to edit', _x)),
])

_ctx_dock = (f'<div class="rt-dock" style="position:absolute;left:4px;right:4px;bottom:38px">'
    f'<div class="rt-dock__row"><div class="rt-lead">{xh(14, True)}<span class="rt-tag rt-outline rt-v-grid">CTR</span></div><div class="rt-dock__grid rt-outline rt-v-grid">18S UJ 24000 06250</div>'
    f'<div class="rt-dock__details rt-outline"><div><span class="rt-v-distance">653 m</span></div><div><span class="rt-v-bearing">298° MN</span></div></div></div>'
    f'<div class="rt-dock__divider"></div>'
    f'<div class="rt-dock__row"><div class="rt-lead">{ic("navigation",14,"rt-outline rt-v-friendly")}<span class="rt-tag rt-outline rt-v-friendly">ME</span></div><div class="rt-dock__grid rt-outline rt-v-friendly">18S UJ 23812 05625</div>'
    f'<div class="rt-dock__details rt-outline"><div><span class="rt-v-altitude">ALT 104 m</span></div><div><span class="rt-v-accuracy">±3 m</span></div></div></div></div>')
_ctx_place = (f'<div class="phone rt-map" style="width:390px;height:360px">'
    f'<span style="position:absolute;left:176px;top:90px">{xh(38, True)}</span>'
    f'<div style="position:absolute;left:4px;right:4px;bottom:147px;display:flex;justify-content:center">{_hb("Tap map", _ctr + _x)}</div>'
    f'{_ctx_dock}</div>')
_ctx_draw = (f'<div class="phone rt-map" style="width:390px;height:360px">'
    f'<span style="position:absolute;left:176px;top:120px">{xh(38, True)}</span>'
    f'<div style="position:absolute;left:4px;right:4px;bottom:38px;display:flex;justify-content:center">{_hb("Tap map", _ctr + _undo)}</div></div>')

comp('MapHintBar', 'Map', 760, f'''<style>.phone {{ position: relative; overflow: hidden; border-radius: 28px; flex: none; }}</style>
<div class="rt stage rt-map" style="flex-direction:row;align-items:flex-start;gap:32px;padding:24px">
<div style="display:flex;flex-direction:column;gap:14px">{_variants}</div>
<div style="display:flex;flex-direction:column;gap:24px">
<div>{cap('portrait · placing: centred over the dock')}{_ctx_place}</div>
<div>{cap("portrait · drawing: in the dock's place")}{_ctx_draw}</div>
</div></div>''', '''
# MapHintBar

The bar that appears over the map while you place something by tapping: what to tap, then compact buttons to act at the crosshair or stop. Placing a unit or point, picking the OP, choosing your position by hand, drawing a line or shape, and measuring all use it. A new tap mode must use it too, with the same parts in the same order.

- **The bar**: `surface-glass` with a 1 pt `accent` border and 16 pt corners, 7 pt padding (12 pt on the left). The buttons' 8 pt corners are concentric with it.
- **Hint**: an 18 pt `gesture-tap` icon in `accent`, then the hint in 14/20 `text` (up to two lines), both with the soft glass halo. Short and imperative: "Tap map", "Tap your position", "Set start", "Set end", "Tap point to edit". `mono` sets it in mono semibold.
- **Buttons**: compact MenuButtons (40 pt, 8 pt corners, `surface-raised` with a `border` edge), 6 pt apart, 4 pt past the hint. In order:
  1. The crosshair action, always a CenterButton: the 14 pt CrosshairGlyph and CTR. Where CTR alone would be unclear, the text says more: "Move to CTR", "Set center at CTR", "Set edge at CTR". Its screen-reader label spells it out ("Add at center", "Set at CTR").
  2. The way out or back, icon only (its label is read aloud): ✕ Cancel / Stop measuring, or ↶ Undo while drawing (disabled at 40% with nothing to undo), or "✓ Done" while moving a point.
- **Variants**:
  - PlaceBar (unit, point, OP, your position): hint, CTR, ✕.
  - LineDrawBar: hint, CTR, Undo; while a point is selected, Move to CTR and Done; for a circle, "Set center at CTR", then "Set edge at CTR", with no second button.
  - MeasureBar: "Set start" / "Set end" with CTR (read aloud as "Set at CTR") and ✕; once both ends are set, "Tap point to edit" with only ✕.
- **Placement**, portrait: centred over the readout dock while placing, picking or measuring, so both grids stay in view; in the dock's place while drawing a line or shape. Landscape: over the inline dock at the bottom right, left of the zoom buttons. It is how the user finishes the mode, so it always shows.

Source: `map/src/features/map/controls/MapHintBar.tsx`, `PlaceBar.tsx`, `LineDrawBar.tsx`, `map/src/features/measure/MeasureBar.tsx`, `map/src/features/map/controls/MapControls.tsx`, `map/src/features/map/MissionMap.tsx`.
''', subtitle='Tap-mode bar: hint, CTR and cancel / undo')

# ---------------------------------------------------------------- Shared parts (Avatar, card rows, item view, members, plans, page form) and overviews
def avatar(size, text='V2', badge='star', ground=''):
    glyph = {'star': 'star', 'ticket': 'ticket', 'danger': 'exclamation-thick'}.get(badge)
    gsize = {'portrait': 12, 'landscape': 12, 'rail': 10, 'chip': 0}[size]
    label = {'star': 'Squad subscription', 'ticket': 'Op Pass', 'danger': 'Email not confirmed', None: 'No plan'}[badge]
    cls = ' rt-avatar__badge--danger' if badge == 'danger' else ''
    inner = text if text else ic('account-outline', {'portrait': 28, 'landscape': 24, 'rail': 20, 'chip': 14}[size])
    b = f'<span class="rt-avatar__badge{cls}">{ic(glyph, gsize) if gsize else ""}</span>' if badge else ''
    g = f' rt-avatar--on-{ground}' if ground else ''
    return f'<span class="rt-avatar rt-avatar--{size}{g}" aria-label="{label}">{inner}{b}</span>'


def _labeled(label, inner):
    return f'<div style="display:flex;flex-direction:column;align-items:center;gap:10px">{inner}<span class="cap" style="margin:0">{label}</span></div>'


comp('Avatar', 'Missions', 300, f'''<div class="rt stage" style="background:var(--surface-sunken)">
{cap('sizes · portrait 60 · landscape 52 · rail 44 · chip 26')}
<div class="rowx" style="gap:28px;align-items:flex-end">{_labeled('portrait', avatar('portrait'))}{_labeled('landscape', avatar('landscape'))}{_labeled('rail', avatar('rail'))}{_labeled('chip', avatar('chip'))}</div>
{cap('badges · subscription · op pass · email not confirmed · none · no callsign')}
<div class="rowx" style="gap:28px;align-items:flex-end">{_labeled('star', avatar('portrait'))}{_labeled('ticket', avatar('portrait', badge='ticket'))}{_labeled('!', avatar('portrait', badge='danger'))}{_labeled('none', avatar('portrait', badge=None))}{_labeled('no callsign', avatar('portrait', text='', badge=None))}</div>
</div>''', '''
# Avatar

Who an account is, at a glance: initials in a rounded square, with a badge in the corner for the account's state. Used in the Missions account header and column, the landscape rail, the callsign chip and Account.

- Sizes: 60 pt (portrait account header) and 52 pt (landscape column, Account's callsign row) with 16 pt corners; 44 pt (rail) with 12 pt corners; 26 pt round (the callsign chip).
- `surface-raised`, with the callsign's initials in mono bold (24 / 20 / 16 / 10 pt): the first two letters of one word, or the first letter of each of two ("VIPER 2" → V2). With no callsign, an `account-outline` icon instead.
- Badge, bottom right, most pressing first: a red ! (`danger`, glyph `on-danger-subtle`) while the email isn't confirmed; else an amber star for a running subscription; else an amber ticket for an Op Pass not used yet or still running; else none. 22 pt with a 12 pt glyph on the large sizes, 18 / 10 on the rail, a plain 10 pt dot on the chip.
- The badge's 3 pt ring is the colour of the ground behind the avatar (`surface-sunken` on Missions, `surface` in Account's card), so it looks cut out of the corner.
- Its screen-reader label names the badge ("Squad subscription", "Email not confirmed", "No plan").

Source: `map/src/features/missions/list/account-parts.tsx` (Avatar, avatarBadge), `map/src/features/missions/format.ts` (initials).
''', subtitle='Initials with a plan or warning badge, four sizes')


def cardrow(lead, label, value, action='', value_cls=''):
    lab = f'<span class="rt-cardrow__label">{label}</span>' if label else ''
    vc = f' rt-cardrow__value--{value_cls}' if value_cls else ''
    return f'<div class="rt-cardrow">{lead}<div class="rt-cardrow__text">{lab}<span class="rt-cardrow__value{vc}">{value}</span></div>{action}</div>'


def lead(icon, accent=False):
    return f'<span class="rt-cardrow__lead{" rt-cardrow__lead--accent" if accent else ""}">{ic(icon, 24)}</span>'


def sqbtn(icon, label):
    return f'<button class="rt-squarebtn" aria-label="{label}">{ic(icon, 20)}</button>'


CONFIRMED = f'<span class="rt-badge rt-badge--success">{ic("check", 14)}Confirmed</span>'
PROFILE_CARD = f'''<div class="rt-cardsection"><span class="rt-cardsection__title">Profile</span><div class="rt-cardlist">
{cardrow(avatar('landscape', ground='surface'), 'Callsign', 'VIPER 2', sqbtn('pencil-outline', 'Edit callsign'), 'callsign')}
{cardrow('', 'Name and rank', 'SGT John Smith', sqbtn('pencil-outline', 'Edit name and rank'))}
{cardrow('', 'Public ID', 'K7RM-4QX2', sqbtn('content-copy', 'Copy public ID'), 'mono')}
<div class="rt-cardnote">{ic('information-outline', 20)}<span>Your default callsign and rank. Each mission can have its own, set on its Team screen. Teammates add you with your public ID or QR code.</span></div>
</div></div>'''
PLAN_ROW = (f'<div class="rt-cardrow">{lead("star", True)}<div class="rt-cardrow__text"><span class="rt-cardrow__label">Plan</span><span class="rt-cardrow__value">Squad Monthly · 9 members</span>'
            f'<span class="rt-cardrow__detail">Active until 7 Jan 2027, 14:05</span></div><span class="rt-cardrow__link">See plans{ic("chevron-right", 22)}</span></div>')
SIGNIN_CARD = f'''<div class="rt-cardsection"><span class="rt-cardsection__title">Sign-in &amp; plan</span><div class="rt-cardlist">
{cardrow(lead('email-outline'), 'Email', 'viper2@example.com', CONFIRMED)}
{PLAN_ROW}
{cardrow(lead('lock-outline'), '', 'Change password', f'<span class="rt-cardrow__chevron">{ic("chevron-right", 22)}</span>', 'action')}
</div></div>'''
comp('CardRows', 'Screens', 900, f'''<div class="rt stage" style="background:var(--surface-sunken);width:390px;gap:32px">{PROFILE_CARD}{SIGNIN_CARD}</div>''', '''
# CardRows

Account's grouped rows: a mono section title over a card of rows split by hairlines. Use them for settings-like facts about the user, each with one action.

- Section: the title in mono bold 14, UPPERCASE with 4 pt tracking, `text-muted`, 12 pt above its card. Sections sit 32 pt apart.
- Card: `surface` with a `border-subtle` edge and 16 pt corners; rows split by `border-subtle` hairlines.
- Row: at least 52 pt, 10 × 16 pt padding, 16 pt gaps. An optional lead (a 24 pt `text-muted` icon, `accent` for the plan, or the 52 pt Avatar), then a label over a value, then one action.
  - Label: mono bold 12, UPPERCASE with 2 pt tracking, `text-muted`. Value: 18 semibold `text` (mono bold 20 with 2 pt tracking for an ID; the callsign in mono bold 24). A detail line under it in 14 `text-muted`. A row that is itself the action (Change password) has a bold value, no label, and a muted chevron.
  - Actions: a 40 pt square button (`surface-sunken`, `border` edge, 12 pt corners, 20 pt icon) to edit or copy; an amber bold link with a chevron ("See plans"); or a status badge (CONFIRMED).
- A note row: an `information-outline` icon and 16 / 24 `text-muted` text over a half-transparent `surface-sunken` wash.
- Editing a value replaces its row with a field and Cancel / Save buttons in place.

Source: `map/src/features/account/AccountScreen.tsx`, `map/src/features/account/ui/AccountParts.tsx`.
''', subtitle="Account's labelled rows, notes and actions")

ITEM_POINT = f'''<div class="rt-item">
<div class="rt-item__ident"><span style="flex:none;width:41px;height:40px;overflow:hidden;display:block"><img src="/_blob/34b7ed9bf2c3a87975157a6ac66c12bb" alt="" width="41" height="80" style="display:block"></span><div style="display:flex;flex-direction:column;gap:2px"><span class="rt-item__name">CP-3</span><span class="rt-item__kind">Checkpoint</span></div></div>
<div class="rt-syncline">{ic('cloud-check-outline', 18)}Synced</div>
<div class="rt-loccard"><div class="rt-loccard__grid"><span class="rt-datalabel">MGRS</span><span class="rt-loccard__gridvalue">18S UJ 24000 06250</span></div>
<div class="rt-loccard__cells"><div class="rt-datacell"><span class="rt-datalabel">Dist</span><span class="rt-datacell__value rt-v-distance">1.46<span class="rt-datacell__unit">km</span></span></div><div class="rt-datacell"><span class="rt-datalabel">Dir (grid)</span><span class="rt-datacell__value rt-v-bearing">298°</span></div><div class="rt-datacell"><span class="rt-datalabel">Alt</span><span class="rt-datacell__value rt-v-altitude">104<span class="rt-datacell__unit">m</span></span></div></div></div>
<div class="rt-item__tiles"><button class="rt-tile">{ic('crosshairs-gps', 22)}Center</button><button class="rt-tile">{ic('eye-off-outline', 22)}Hide</button><button class="rt-tile rt-tile--danger">{ic('trash-can-outline', 22)}Delete</button></div>
</div>'''
ITEM_UNIT = f'''<div class="rt-item">
<div class="rt-item__ident"><img src="/_blob/b9161bdb414435d07ff65c367c9e3324" alt="" width="40" height="40" style="display:block;object-fit:contain;flex:none"><div style="display:flex;flex-direction:column;gap:2px"><span class="rt-item__name">MTR SEC</span><span class="rt-item__kind"><span><span class="rt-v-friendly">Friendly</span> · Mortar · Section</span><span class="rt-hiddentag">Hidden</span></span></div></div>
<div class="rt-syncline rt-syncline--waiting">{ic('cloud-upload-outline', 18)}Waiting to upload</div>
<div class="rt-loccard"><div class="rt-loccard__grid"><span class="rt-datalabel">MGRS</span><span class="rt-loccard__gridvalue rt-v-friendly">18S UJ 23400 05800</span></div>
<div class="rt-loccard__cells"><div class="rt-datacell"><span class="rt-datalabel">Dist</span><span class="rt-datacell__value rt-v-distance">620<span class="rt-datacell__unit">m</span></span></div><div class="rt-datacell"><span class="rt-datalabel">Dir (grid)</span><span class="rt-datacell__value rt-v-bearing">231°</span></div><div class="rt-datacell"><span class="rt-datalabel">Alt</span><span class="rt-datacell__value" style="color:var(--text-muted)">—</span></div></div>
<div class="rt-loccard__extra"><span class="rt-datalabel">Range ring</span><span class="rt-v-distance" style="font-weight:700">4500 m</span></div></div>
<div class="rt-item__tiles"><button class="rt-tile">{ic('crosshairs-gps', 22)}Center</button><button class="rt-tile rt-tile--active">{ic('eye-outline', 22)}Show</button><button class="rt-tile rt-tile--active">{ic('radar', 22)}Ring</button><button class="rt-tile rt-tile--danger">{ic('trash-can-outline', 22)}Delete</button></div>
</div>'''
comp('ItemView', 'Map', 700, f'''<div class="rt stage" style="flex-direction:row;align-items:flex-start;gap:24px;background:var(--surface)">
<div style="width:390px">{cap('a point · shared mission, synced')}<div class="rt-panel" style="border-top:0">{ITEM_POINT}</div></div>
<div style="width:390px">{cap('a unit with a range ring · hidden · waiting to upload')}<div class="rt-panel" style="border-top:0">{ITEM_UNIT}</div></div>
</div>''', '''
# ItemView

What the map panel shows when you tap a unit or point: the item's menu, read-only, under a header with the item kind (POINT, UNIT), Close and an amber Edit. It opens at the panel's half height and the map eases the item under the crosshair above it.

- Layout: 16 pt sides and bottom, 12 pt between blocks.
- **Identity**: the 40 pt symbol, then the name in mono bold 20/28 over the kind in 16 `text-muted`. A unit's kind leads with its affiliation, coloured ("Friendly · Mortar · Section"). A hidden item gets a HIDDEN tag (4 pt corners, `border` edge, 12 semibold UPPERCASE, muted).
- **Sync line** (shared missions only): 18 pt icon and 16 semibold text: Synced (`cloud-check-outline`, muted), Waiting to upload (`cloud-upload-outline`, amber, pulsing), Needs fixing (`alert-circle-outline`, red).
- **Location card**: `surface-input` with a `border` edge and 12 pt corners. The grid row (10 × 12 pt) has a mono 12 UPPERCASE label (MGRS) and the grid in mono bold 20, in its value colour (`friendly` for a friendly unit). Under it, three equal data cells split by `border` lines: DIST, DIR (with its north reference) and ALT, each a mono 12 label over a mono bold 18 number in its value colour and a muted mono 12 unit. A missing value is a muted —. Units with a range add a RANGE RING row.
- **Action tiles** (MenuTileButton), 12 pt apart: Center, Hide (Show when hidden, amber), Ring for units with a range, and Delete (`danger`; "Tap again" fills red).
- Notes follow under the tiles (a dashed "No notes — tap to add" box when empty), then overlays.

Source: `map/src/features/map-items/menus/EditItemPanel.tsx`, `menus/view/ItemView.tsx`, `IdentityBlock.tsx`, `LocationCard.tsx`, `DataCell.tsx`, `ItemActions.tsx`, `map/src/features/sync/ui/SyncMarkLabel.tsx`.
''', subtitle='A selected unit or point: identity, location card, actions')


def tmarker(kind):
    if kind == 'self':
        return ('<svg width="19" height="19" viewBox="0 0 19 19" aria-hidden="true"><circle cx="9.5" cy="9.5" r="8.5" fill="#38bdf8" stroke="#fafaf9" stroke-width="2"/>'
                '<path d="M9.5 4.2 L13.4 13.6 L9.5 11.4 L5.6 13.6 Z" fill="#0a0a0a"/></svg>')
    if kind == 'none':
        return '<svg width="19" height="19" viewBox="0 0 19 19" aria-hidden="true"><circle cx="9.5" cy="9.5" r="8.5" fill="none" stroke="#a8a29e" stroke-width="2"/></svg>'
    dot = '<circle cx="9.5" cy="9.5" r="4" fill="#0a0a0a"/>' if kind == 'bg' else ''
    op = ' opacity="0.5"' if kind == 'stale' else ''
    return f'<svg width="19" height="19" viewBox="0 0 19 19" aria-hidden="true"{op}><circle cx="9.5" cy="9.5" r="8.5" fill="#38bdf8" stroke="#fafaf9" stroke-width="2"/>{dot}</svg>'


def member(name, kind, status, you=False):
    pill = '<span class="rt-youpill">YOU</span>' if you else ''
    return (f'<div class="rt-member"><span class="rt-member__marker">{tmarker(kind)}</span><div class="rt-member__text">'
            f'<div class="rt-member__name">{name}{pill}</div><div class="rt-member__status">{status}</div></div></div>')


TEAM_LIST = f'''<div style="display:flex;flex-direction:column;gap:8px">
<div class="rt-youcard">{member('VIPER 2', 'self', '<b>Active</b> · sharing your location', True)}</div>
<div class="rt-members">{member('BANDIT 2', 'live', '<b>Active</b> · map open')}{member('HAWK 3', 'bg', '<b>Active</b> · in the background')}{member('RAVEN 1', 'stale', 'Last seen 12 min ago · had the map open')}{member('SABER 4', 'none', 'Not sharing their location')}</div>
</div>'''
comp('MemberRow', 'Menus', 420, f'''<div class="rt stage" style="background:var(--surface);width:390px">{cap('team menu · you, then active, last seen, not sharing')}{TEAM_LIST}</div>''', '''
# MemberRow

A teammate in the Team menu: their map marker, callsign and what their location is doing.

- Row: 12 pt vertical padding, 12 pt gap; rows after the first have a `border` hairline above.
- Marker (19 pt), matching the map: your own is the `self` disc with a white ring and a dark arrow; a teammate's is the disc, with a dark centre dot when their last position came from the background, at 50% when stale, and an empty muted ring when they aren't sharing.
- Callsign in mono bold 16/24. Your own row sits first in its own card (`surface-sunken`, `border` edge, 12 pt corners, 12 pt sides) with a YOU pill (`self-subtle`, mono bold 12 `self`).
- Status, one line in 14 `text-muted`: "**Active** · map open" / "· in the background" / "· sharing your location" with Active bold in `success`; "Last seen 12 min ago · had the map open"; "Not sharing their location" (that row can't be tapped).
- Order: you, then active (by name), then last seen, then not sharing. While the mission isn't running, a muted line says "Locations show while the mission is running."

Source: `map/src/features/team/menus/TeamMenu.tsx`, `map/src/features/team/TeamStatus.tsx`, `TeamMarkerIcon.tsx`, `roster.ts`.
''', subtitle='Team menu rows: marker, callsign, location status')


def plan(name, seats, price, picked=False, current=False, off=False):
    cls = ' rt-plan--picked' if picked else (' rt-plan--off' if off else '')
    cur = '<span class="rt-microtag">CURRENT</span>' if current else ''
    pr = '<span class="rt-plan__none">Not on offer</span>' if off else f'<span class="rt-plan__price">{price}<span class="rt-plan__per"> /mo</span></span>'
    return (f'<button class="rt-plan{cls}"><span class="rt-plan__radio"></span><span class="rt-plan__text"><span class="rt-plan__name">{name}{cur}</span>'
            f'<span class="rt-plan__seats">{ic("account-multiple-outline", 16)}<span>Up to <b>{seats}</b> members</span></span></span>{pr}</button>')


comp('PlanOption', 'Screens', 460, f'''<div class="rt stage" style="background:var(--surface-sunken);width:390px;gap:12px">
{cap('plans · picked · current plan · not on offer')}
{plan('SQUAD', 9, '$4.99', picked=True)}{plan('PLATOON', 30, '$9.99', current=True)}{plan('COMPANY', 120, '')}{plan('BATTALION', 300, '', off=True)}
</div>''', '''
# PlanOption

One plan on Plans: a radio, the tier and its size, and the store's price.

- At least 80 pt, 16 pt corners, 12 × 16 pt padding, 16 pt gaps; `surface` with a `border` edge. Picked: `accent` border on `accent-selected`, and the 24 pt radio fills `accent` with a 10 pt `on-accent` dot (empty: a 2 pt `text-muted` ring).
- Text: the tier in mono bold 14 with 3 pt tracking (SQUAD, PLATOON, COMPANY, BATTALION), with a green CURRENT tag on the plan in use; under it `account-multiple-outline` and "Up to **9** members" in mono 14 `text-muted` (the number `text`). Seats: 9, 30, 120, 300.
- Price in mono bold 20, with " /mo" or " /yr" in muted mono 12. Prices come from the App Store / Google Play at runtime; designs use example prices. A tier the store doesn't offer reads "Not on offer" at 40% and can't be picked.
- The Op Pass tab uses the same rows with no period suffix.

Source: `map/src/features/purchases/PlansScreen.tsx`, `catalog.ts`.
''', subtitle='A tier on Plans: radio, size, price')

comp('PageForm', 'Screens', 520, f'''<div class="rt stage" style="background:var(--surface-sunken);width:390px;gap:20px">
<div class="rt-authfield"><div class="rt-authfield__labels"><span class="rt-authfield__label">Email</span></div><div class="rt-input rt-input--large rt-input--mono"><input aria-label="Email" value="viper2@example.com"></div></div>
<div class="rt-authfield"><div class="rt-authfield__labels"><span class="rt-authfield__label">Password</span><span class="rt-authfield__action">Forgot?</span></div><div class="rt-input rt-input--large rt-input--mono rt-input--invalid"><input aria-label="Password" type="password" value="password"><span class="rt-input__trail">{ic('eye-outline', 22)}</span></div><span class="rt-code__error">Wrong email or password. Check them and try again.</span></div>
<button class="rt-authbtn">Sign in{ic('arrow-right', 24)}</button>
<div class="rt-or">OR</div>
<button class="rt-authbtn rt-authbtn--secondary">Continue without an account</button>
<button class="rt-authbtn rt-authbtn--danger">{ic('trash-can-outline', 22)}Delete account</button>
</div>''', '''
# PageForm (AuthField and AuthButton)

The fields and buttons of full pages: Sign in, Create account, Account's edits, Delete account, Plans.

- Field: an UPPERCASE mono bold 12 label with 2 pt tracking in `text-muted`, an optional amber mono 14 action at its right ("Forgot?"), 8 pt above a large mono TextField (52 pt, 16 pt text). An error or hint sits under it in mono 14, `danger` or `text-muted`. Fields are 20 pt apart.
- Primary button: at least 56 pt, `accent`, 16 pt corners, 24 pt sides. Its label is UPPERCASE mono bold 16 with 3 pt tracking at the left, with a 24 pt icon at the right (`arrow-right` unless the action has its own: `star-outline` to subscribe, `ticket-outline` to buy).
- Secondary: an outline (`border`), at least 48 pt, with a centred mono bold 14 label (2 pt tracking) and an optional 20 pt `accent` icon.
- Danger: `danger-strong` fill, centred label and icon, for Delete account.
- An OR rule (mono 12, 2 pt tracking, `border` lines) can separate two ways to go on.
- Error messages say what happened and what to do next.

Source: `map/src/features/account/ui/AuthField.tsx`, `AuthButton.tsx`, `AuthScreen.tsx`.
''', subtitle='Labelled page fields and the page buttons')

# ---- Overviews: which button, which tag
def _ov(title, demo, rule):
    return (f'<div style="display:grid;grid-template-columns:300px 1fr;gap:20px;align-items:center;padding:12px 0;border-top:1px solid var(--border-subtle)">'
            f'<div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">{demo}</div><div><div style="font-weight:700;font-size:14px">{title}</div><div class="rt-caption" style="text-align:left">{rule}</div></div></div>')


_BTN_ROWS = ''.join([
    _ov('Sheet buttons', '<button class="rt-btn">Cancel</button><button class="rt-btn rt-btn--primary">Create</button>', 'The end of a form sheet: Cancel and the amber action, side by side at equal width. (SheetButtons)'),
    _ov('Secondary button', f'<button class="rt-btn">{ic("map-outline", 18)}Map</button><button class="rt-btn rt-btn--active">{ic("ruler", 18)}Measure</button>', 'Any other action in a menu or sheet. Active shows a mode that is on. (MenuButton)'),
    _ov('Compact, on the map', f'<button class="rt-btn rt-btn--compact">{xh(14)}CTR</button><button class="rt-btn rt-btn--compact" aria-label="Cancel">{ic("close", 16)}</button>', 'Bars and cards over the map: 40 pt, 8 pt corners. Crosshair actions are always the glyph and CTR. (MenuButton compact, CenterButton)'),
    _ov('Map card button', f'<button class="rt-card-btn rt-card-btn--filled">{ic("check", 16)}Save</button><button class="rt-card-btn rt-card-btn--outline">{ic("map-marker-outline", 16)}Point</button>', 'The row of buttons inside a map card, sharing its width: filled for the main action, outline for a choice, plain otherwise.'),
    _ov('Panel header', f'<button class="rt-hbtn">Close</button><button class="rt-hbtn rt-hbtn--icon" aria-label="Search">{ic("magnify", 20)}</button><button class="rt-hbtn rt-hbtn--primary">{ic("check", 18)}Save</button>', 'Only in a MenuHeader: 32 pt. The leading Close / Cancel / Back, icon buttons, and one amber primary at the right.'),
    _ov('Tile', f'<button class="rt-tile" style="flex:none;width:80px">{ic("crosshairs-gps", 22)}Center</button><button class="rt-tile rt-tile--danger" style="flex:none;width:80px">{ic("trash-can-outline", 22)}Delete</button>', "A row of an item's actions, icon over label. Destructive tiles arm on the first tap. (MenuTileButton)"),
    _ov('Page buttons', f'<button class="rt-authbtn" style="width:auto">Sign in{ic("arrow-right", 24)}</button>', 'Full pages only (account screens, Plans): the 56 pt primary, a 48 pt outline secondary, a red danger. (AuthButton)'),
    _ov('Square icon buttons', f'<button class="rt-squarebtn" aria-label="Edit">{ic("pencil-outline", 20)}</button><button class="rt-close" aria-label="Close">{ic("close", 22)}</button><button class="rt-mapbtn" aria-label="Compass">{ic("compass-outline", 20)}</button>', "One icon, labelled for screen readers: a card row's edit / copy (40 pt), a sheet's ✕ (44 pt, only when it has no Cancel), a map button (40 pt glass)."),
    _ov('Filter pill and count', f'<button class="rt-pill rt-pill--selected">All <span class="rt-pill__count">4</span></button><button class="rt-count">{ic("eye-outline", 16)}3/4</button>', 'Pills pick one filter for a list (Missions). A count button heads a list column and acts on the whole list (Layers).'),
    _ov('Destructive', f'<button class="rt-btn rt-btn--danger-outline">{ic("trash-can-outline", 18)}Delete mission</button><button class="rt-btn rt-btn--danger">Reset</button>', 'In a panel, a red outline that arms on the first tap; in a dialog or confirm sheet, a red fill. Never a system alert.'),
    _ov('Text link', f'<span class="rt-cardrow__link" style="font-size:16px">See plans{ic("chevron-right", 20)}</span><span style="font-family:var(--font-mono);color:var(--accent);font-weight:700">Create account</span>', 'An amber bold label, with a chevron when it opens a page. For a secondary way on, not the main action.'),
])
comp('Buttons', 'Actions', 900, f'''<div class="rt stage" style="gap:0">{_BTN_ROWS}</div>''', '''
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
''', subtitle='Which button to use where')


def _tg(demo, title, rule):
    return _ov(title, demo, rule)


_TAG_ROWS = ''.join([
    _tg('<span class="rt-tagx rt-tagx--live"><span class="rt-tagx__dot"></span>LIVE</span><span class="rt-tagx rt-tagx--stopped">' + ic('pause', 12) + 'STOPPED</span><span class="rt-tagx"><span class="rt-tagx__square"></span>ENDED</span>', 'Run and place tags', "A mission's state on its card and sheet: mono bold 11, 6 pt corners. Also NOT STARTED, ON DEVICE, SYNCED, and the amber LAST."),
    _tg('<span class="rt-microtag">CURRENT</span><span class="rt-badge rt-badge--success">' + ic('check', 14) + 'Confirmed</span>', 'Status badges', 'Green outline: CURRENT on the plan in use (mono bold 10), CONFIRMED beside a confirmed email (mono bold 12, with a check).'),
    _tg('<span class="rt-youpill">YOU</span><span class="rt-hiddentag">Hidden</span>', 'Row markers', 'YOU marks your own row (self blue). HIDDEN marks a hidden item beside its kind.'),
    _tg('<span class="rt-acctchip"><span class="rt-acctchip__key">ID</span><span class="rt-acctchip__value">K7RM-4QX2</span>' + ic('content-copy', 14) + '</span><span class="rt-acctchip">' + ic('star', 14) + '<span class="rt-acctchip__plan">SQUAD · 9</span></span>', 'Account chips', 'Under the callsign: the public ID (tap copies) and the plan (tap opens Plans).'),
    _tg(_callchip + _signpill(True), 'Account pills', 'The folded Missions header: the callsign chip, or NOT SIGNED IN with its amber nudge.'),
    _tg('<span class="rt-tag rt-outline rt-v-grid">CTR</span><span class="rt-tag rt-outline rt-v-friendly">ME</span><span class="rt-tag rt-outline rt-v-averaged">AVG</span>', 'Readout tags', 'In the readout dock, coloured like their values, with the readout outline.'),
    _tg('<span class="rt-chip">OBJ HAMMER</span><span class="rt-chip rt-chip--accent">RLY BRAVO · NEW</span>', 'Map chips', 'Names on the map, dark; a draft is amber. Only on the map.'),
])
comp('TagsBadges', 'Brand', 700, f'''<div class="rt stage" style="gap:0">{_TAG_ROWS}</div>''', '''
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
''', subtitle='Which tag or badge to use')


# ---------------------------------------------------------------- Icons
names = sorted(ICONS)
cells = ''.join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px;width:96px">{ic(n,24)}<span style="font-family:var(--font-mono);font-size:9px;color:var(--text-muted);text-align:center;overflow-wrap:anywhere">{n}</span></div>' for n in names)
os.makedirs(f'{P}/components/Icons', exist_ok=True)
open(f'{P}/components/Icons/preview.html', 'w').write(
    f'<!-- @dsCard group="Brand" height=900 subtitle="{len(names)} Material Design Icons the app uses" -->\n' + HEAD +
    f'<div class="rt stage"><div style="display:flex;flex-wrap:wrap;gap:14px 8px">{cells}</div></div>' + TAIL)
open(f'{P}/components/Icons/README.md', 'w').write(f'''# Icons

The app's only icon set is Material Design Icons (`MaterialCommunityIcons` from `@expo/vector-icons`). These are the {len(names)} icons the app uses, by their MDI names.

- Draw an icon as inline SVG on a 24 × 24 viewBox, filled with `currentColor`, using the path for its name from `assets/Icons/icons.json`.
- Sizes: 16 (compact buttons, counts), 18 (buttons), 20 (rows, chevrons, toasts), 22 (tiles, list columns, toolbar, fields), 28 to 32 (page top bar).
- Color: `text` by default, `accent` when on or for a group or link icon, `text-muted` for chevrons and field icons, `danger` for destructive actions.
- Over the map, icons take the soft glass halo, and readout icons take the crisp outline too.
- The crosshair is never an icon. Use CrosshairGlyph.
- Never use emoji as icons.
''')
os.makedirs(f'{P}/assets/Icons', exist_ok=True)
json.dump(ICONS, open(f'{P}/assets/Icons/icons.json', 'w'), indent=0, sort_keys=True)
open(f'{P}/assets/Icons/README.md', 'w').write(f'''# Icons

`icons.json` maps each of the {len(names)} Material Design Icons the app uses (MDI 7.4.47 names, as in `@expo/vector-icons` MaterialCommunityIcons) to its SVG path on a 24 × 24 viewBox. Draw one as `<svg viewBox="0 0 24 24" width="20" height="20"><path fill="currentColor" d="…"/></svg>` so it takes the surrounding text color.
''')
print('components written')
