import re, json, sys, os, datetime
S = sys.argv[1]; C = os.path.join(S, 'canvas'); P = os.path.join(C, 'project')
os.makedirs(P, exist_ok=True)
COMP = os.path.join(S, 'ds/project/components')
def src(name): return open(f'{COMP}/{name}/preview.html').read()

def element_at(s, i):
    """Return the balanced <div ...>...</div> starting at index i."""
    assert s.startswith('<div', i)
    depth = 0
    for m in re.finditer(r'<(/?)div\b[^>]*>', s[i:]):
        depth += -1 if m.group(1) else 1
        if depth == 0: return s[i:i + m.end()]
    raise ValueError('unbalanced')

def phone(name, cap):
    s = src(name)
    k = s.find(f'class="cap">{cap}</div>')
    assert k >= 0, (name, cap)
    j = s.find('<div', k + 5)
    return element_at(s, j)

def svg_after(s, marker):
    i = s.find(marker); j = s.find('<svg', i); return s[j:s.find('</svg>', j) + 6]

BLOB = dict(self='/_blob/10002944e568a59cb3c62e8e37cc9984', mate='/_blob/c63896c6438e6d005b481ce35c09e2be',
            inf='/_blob/41deb7a0606153d68c30a76b0b6f5683', armor='/_blob/0f3b62206168ce9c8a3a3f9c95bcb50c',
            rly='/_blob/db1f139864c1f3f5cc6e4b04c792f9f1', op='/_blob/20a2420480cff4e516f6177824fc79bb',
            art='/_blob/e11231d2543a50c435a4c65af1a41804')

DS_TO_CANVAS = {'728c646decb11556acf1337e7f102901': 'e11231d2543a50c435a4c65af1a41804',
                '25864ae190b98c2f9cb352a5958f0dce': '377cfdc65caf31de3e31d386195463ec',
                '2d2889df78e50a28eba26424b1faf6f9': '03a5dabb1425020c3ab647626c96ac70',
                'c3001f9b1908da96bd9b117f5c3abb6c': 'db1f139864c1f3f5cc6e4b04c792f9f1', '34b7ed9bf2c3a87975157a6ac66c12bb': 'c89d3726e30216513b4b86f220e10097'}
def page(title, w, h, body):
    for a, b in DS_TO_CANVAS.items(): body = body.replace(a, b)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
<link rel="stylesheet" href="ds/rtap/tokens.css">
<link rel="stylesheet" href="ds/rtap/components/bundle.css">
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700;800&amp;display=swap">
<style>
body{{margin:0;background:#0c0a09}}
a{{color:#f59e0b}}a:hover{{color:#fbbf24}}
.phone{{position:relative;overflow:hidden;flex:none}}
.rowx{{display:flex;flex-wrap:wrap;gap:12px;align-items:center}}
</style>
</helmet>
<div class="rt" style="width: {w}px; height: {h}px; position: relative; overflow: hidden; background: #0c0a09">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''

def unround(el, w, h):
    # the canvas frame is the device: drop the preview's rounded phone corners, keep its size
    el = re.sub(r'border-radius:(24|28)px;?', '', el, count=1)
    return el

# ---- map pieces, from the MapPanel portrait phone ----
panel_phone = phone('MapPanel', 'portrait · half · scrolled under header')
toolbar = re.search(r'<div class="rt-toolbar".*?</div></div>', panel_phone, re.S).group(0)
dock = element_at(panel_phone, panel_phone.find('<div class="rt-dock"'))
cross_svg = re.search(r'<span style="position:absolute;left:176px;top:303px">(<svg.*?</svg>)</span>', panel_phone, re.S).group(1)

def tools(active):
    t = toolbar.replace('rt-tool rt-tool--active', 'rt-tool')
    t = t.replace('<span class="rt-tool__label ">LAYERS', '<span class="rt-tool__label rt-halo">LAYERS')
    if active:
        t = t.replace(f'<button class="rt-tool" aria-label="{active}">', f'<button class="rt-tool rt-tool--active" aria-label="{active}">')
        t = t.replace(f'<span class="rt-tool__label rt-halo">{active}', f'<span class="rt-tool__label ">{active}')
    return t

def at(x, y, inner, center=True):
    tr = 'transform: translate(-50%, -50%); ' if center else ''
    return f'<div style="position: absolute; left: {x}px; top: {y}px; {tr}display: flex; flex-direction: column; align-items: center; gap: 2px">{inner}</div>'

def img(b, w, h): return f'<img src="{BLOB[b]}" alt="" width="{w}" height="{h}" style="display: block">'

content = '\n'.join([
    at(150, 520, img('self', 64, 64)),
    at(262, 300, img('mate', 52, 52) + '<span class="rt-maplabel">VIPER 6</span>'),
    at(98, 250, img('inf', 38.9, 40.1) + '<span class="rt-chip">1 PLT</span>'),
    at(300, 186, img('armor', 37.4, 50.6) + '<span class="rt-chip">T-72</span>'),
    at(286, 560, img('rly', 41.0, 79.8) + '<span class="rt-chip">RLY ALPHA</span>'),
    at(84, 392, img('op', 41.0, 34.2) + '<span class="rt-chip">OP</span>'),
])

def cross(top): return f'<span style="position: absolute; left: 176px; top: {top}px">{cross_svg}</span>'
DOCK = dock.replace('bottom:358px', 'bottom:38px')

def mapscreen(active, extra='', with_dock=True):
    return (f'<div class="phone rt-map" style="width: 390px; height: 844px">\n'
            f'<div style="position: absolute; inset: 0">{content}</div>\n'
            f'{tools(active).replace("top:63px", "top:63px")}\n{cross(403)}\n'
            + (DOCK + '\n' if with_dock else '') + extra + '\n</div>')

hb = src('MapHintBar')
hint_place = re.search(r'<div style="position:absolute;left:4px;right:4px;bottom:147px;display:flex;justify-content:center">.*?</div></div></div>', hb, re.S).group(0)
hint_draw = re.search(r'<div style="position:absolute;left:4px;right:4px;bottom:38px;display:flex;justify-content:center">.*?</div></div></div>', hb, re.S).group(0)

boards = []  # (file, title, w, h, x, y, body)
row1 = 260
boards += [
    ('Main.dc.html', 'Map', 390, 844, mapscreen(None)),
    ('Map-placing.dc.html', 'Map · placing a unit', 390, 844, mapscreen('UNIT', hint_place)),
    ('Map-drawing.dc.html', 'Map · drawing a line', 390, 844, mapscreen('LINE', hint_draw, with_dock=False)),
    ('Map-menu.dc.html', 'Map · Layers menu', 390, 844, unround(panel_phone, 390, 844)),
    ('Map-landscape.dc.html', 'Map · landscape drawer', 844, 390, unround(phone('MapPanel', 'landscape · drawer'), 844, 390)),
]

def sheet_screen(el):
    el = unround(el, 390, 0).replace('padding-top:16px;', '')
    return f'<div style="position: absolute; left: 0; right: 0; bottom: 0">{el}</div>'

fs = src('FormSheet')
new_mission = element_at(fs, fs.find('<div class="rt-sheet">'))
pc = src('PageChrome')
acct = unround(phone('PageChrome', 'sign in · portrait'), 390, 844)
ms = src('MissionsAccount')
def _acct(cap):
    f = phone('MissionsAccount', cap)
    return f[f.find('>') + 1:-len('</div>')]
_folded = unround(phone('MissionsScreen', 'missions list'), 390, 844).replace(_acct('signed in · details open'), _acct('signed in · folded: the callsign chip'))
assert 'rt-callchip' in _folded
boards += [
    ('Missions.dc.html', 'Missions · signed in', 390, 844, unround(phone('MissionsScreen', 'missions list'), 390, 844)),
    ('Missions-folded.dc.html', 'Missions · account folded', 390, 844, _folded),
    ('Missions-empty.dc.html', 'Missions · signed out, none yet', 390, 844, unround(phone('MissionsScreen', 'no missions yet'), 390, 844)),
    ('Sheet-new-mission.dc.html', 'New mission sheet', 390, 844, f'<div style="position: absolute; left: 0; right: 0; bottom: 0; padding-bottom: 34px; background: var(--surface)">{new_mission}</div>'),
    ('Sheet-mission-actions.dc.html', 'Mission ⋯ sheet', 390, 844, sheet_screen(phone('SheetActions', "a mission's ⋯ sheet (shared, you host, live)"))),
    ('Sheet-app-menu.dc.html', 'App menu sheet', 390, 844, sheet_screen(phone('SheetActions', 'the app menu'))),
    ('Account-sign-in.dc.html', 'Account · sign in', 390, 844, acct),
]

LAND = [
    ('Missions-landscape.dc.html', 'Missions · landscape, signed in', 'signed in · column open'),
    ('Missions-landscape-rail.dc.html', 'Missions · landscape, folded to the rail', 'signed in · folded to the rail'),
    ('Missions-landscape-signed-out.dc.html', 'Missions · landscape, signed out', 'signed out · column open'),
    ('Missions-landscape-signed-out-rail.dc.html', 'Missions · landscape, signed out, rail', 'signed out · rail, with the amber nudge'),
]
layout, notes, x = {}, {}, 0
row2 = row1 + 844 + 120 + 260
for i, (f, t, w, h, body) in enumerate(boards):
    y = row1 if i < 5 else row2
    if i == 5: x = 0
    layout[f] = dict(x=x, y=y, w=w, h=h, title=t)
    x += w + 80
    open(f'{P}/{f}', 'w').write(page(t, w, h, body))
row3 = row2 + 844 + 120 + 260
for i, (f, t, cap) in enumerate(LAND):
    lx, ly = (i % 2) * (844 + 80), row3 + (i // 2) * (390 + 120)
    layout[f] = dict(x=lx, y=ly, w=844, h=390, title=t)
    open(f'{P}/{f}', 'w').write(page(t, 844, 390, unround(phone('MissionsLandscape', cap), 844, 390)))
# the second set of screens (tools/screens.py) keeps its row
if os.path.exists(f'{S}/screens2.json'):
    row4, sx2 = row3 + 390 + 120 + 390 + 120 + 260, 0
    for f, t, w, h in json.load(open(f'{S}/screens2.json')):
        layout[f] = dict(x=sx2, y=row4, w=w, h=h, title=t); sx2 += w + 80
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
notes = {
  'map': dict(x=0, y=0, text='Map', kind='title1', maxW=2830),
  'missions': dict(x=0, y=row2 - 260, text='Missions, sheets and pages', kind='title1', maxW=3210),
  'landscape': dict(x=0, y=row3 - 260, text='Missions in landscape', kind='title1', maxW=1768),
  'about': dict(x=3010, y=row1, w=360, text='Recreated from map/ code (map@7ca7676) with the RTAP design system. The map background is a stand-in for satellite imagery; mission names and map content are examples.'),
}
idx = {'v': 3, 'createdOnFiles': json.load(open(f'{P}/canvas.json'))['createdOnFiles'] if os.path.exists(f'{P}/canvas.json') else {'v': 1, 'at': now}, 'title': 'RTAP App', 'launch': {'view': 'canvas'}, 'pages': [],
       'boards': layout, 'order': [b[0] for b in boards] + [l[0] for l in LAND] + ([f for f, *_ in json.load(open(f'{S}/screens2.json'))] if os.path.exists(f'{S}/screens2.json') else []), 'notes': notes,
       'designSystems': [{'title': 'RTAP', 'namespace': 'rtap', 'artifact': 'https://claude.ai/artifact/DSqTkqxkuLobyUeVibRqm7', 'version': None, 'copiedAt': now}]}
json.dump(idx, open(f'{P}/canvas.json', 'w'), indent=1, ensure_ascii=False)
for f in sorted(os.listdir(P)): print(f, os.path.getsize(f'{P}/{f}'))
