"""Writes the second set of RTAP App canvas artboards (from the specs read out of map/ code) under <root>/canvas/project."""
import json, os, re, sys

S = sys.argv[1]
P = os.path.join(S, 'canvas/project')
ICONS = json.load(open(os.path.join(S, 'data/icon-paths.json')))
COMP = os.path.join(S, 'ds/project/components')
QR = json.load(open(os.path.join(S, 'data/qr-mission.json')))

# canvas copies of the images (see the asset copies / uploads)
B = dict(
    art='/_blob/e11231d2543a50c435a4c65af1a41804', welcome='/_blob/e9a07475a5ece28b061cbad9f4811c58',
    logo='/_blob/6669285dc704b51cd9d3222c44f6a270', cp='/_blob/c89d3726e30216513b4b86f220e10097',
    ring='/_blob/4aa23034c3c26fb80ce093b51bd3e17b', self='/_blob/10002944e568a59cb3c62e8e37cc9984',
    mate='/_blob/c63896c6438e6d005b481ce35c09e2be', armor='/_blob/0f3b62206168ce9c8a3a3f9c95bcb50c',
    rly='/_blob/db1f139864c1f3f5cc6e4b04c792f9f1', alpha='/_blob/9d26331023f21dc5a7581a01e9c6524d',
    bravo='/_blob/869cc76626c9d40eaaa3c3796de21e26', hos='/_blob/d4ec3f025e94324927027cc5d6d3b0b4')


def ic(name, size=20, color=None, style=''):
    c = f' style="color:{color};{style}"' if color else (f' style="{style}"' if style else '')
    return f'<svg class="rt-icon" width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true"{c}><path d="{ICONS[name]}"/></svg>'


DS_TO_CANVAS = {'728c646decb11556acf1337e7f102901': 'e11231d2543a50c435a4c65af1a41804', '34b7ed9bf2c3a87975157a6ac66c12bb': 'c89d3726e30216513b4b86f220e10097'}


def page(title, w, h, body):
    for a, b in DS_TO_CANVAS.items():
        body = body.replace(a, b)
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
.mono{{font-family:var(--font-mono)}}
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


def element_at(s, i):
    depth = 0
    for m in re.finditer(r'<(/?)div\b[^>]*>', s[i:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return s[i:i + m.end()]
    raise ValueError('unbalanced')


# ---- pieces of the map, from the MapPanel portrait preview
mp = open(f'{COMP}/MapPanel/preview.html').read()
k = mp.find('portrait · half ·')
phone = element_at(mp, mp.find('<div', k + 5))
TOOLBAR = re.search(r'<div class="rt-toolbar".*?</div></div>', phone, re.S).group(0)
TOOLBAR = TOOLBAR.replace('rt-tool rt-tool--active', 'rt-tool').replace('<span class="rt-tool__label ">LAYERS', '<span class="rt-tool__label rt-halo">LAYERS')
DOCK = element_at(phone, phone.find('<div class="rt-dock"')).replace('bottom:362px', 'bottom:358px')
CROSS = re.search(r'<span style="position:absolute;left:176px;top:303px">(<svg.*?</svg>)</span>', phone, re.S).group(1)


def at(x, y, inner, gap=2):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:{gap}px">{inner}</div>'


def img(b, w, h, style=''):
    return f'<img src="{B[b]}" alt="" width="{w}" height="{h}" style="display:block;{style}">'


def map_with_panel(title_html, panel_body, extra=''):
    """The portrait map with a menu open at its half height (354 pt): toolbar, dock riding above the sheet, crosshair
    in the middle of the map left above it."""
    return f'''<div class="phone rt-map" style="width:390px;height:844px">
<div style="position:absolute;inset:0">
{at(64, 170, img('mate', 52, 52) + '<span class="rt-maplabel">BANDIT 2</span>')}
{at(318, 168, img('armor', 37.4, 50.6) + '<span class="rt-chip">T-72</span>')}
{at(322, 330, img('rly', 41.0, 79.8) + '<span class="rt-chip">RLY ALPHA</span>')}
{extra}
</div>
{TOOLBAR}
<span style="position:absolute;left:176px;top:226px">{CROSS}</span>
{DOCK}
<div class="rt-panel" style="position:absolute;left:0;right:0;bottom:0;height:354px">
<button class="rt-panel__rail" aria-label="Hide menu">{ic('chevron-down', 16)}</button>
<div class="rt-panel__head"><div class="rt-header">{title_html}</div><div class="rt-panel__hairline"></div></div>
<div class="rt-panel__body">{panel_body}</div>
</div>
</div>'''


def hbtn_icon(name, label, cls=''):
    return f'<button class="rt-hbtn rt-hbtn--icon{cls}" aria-label="{label}">{ic(name, 20)}</button>'


def card(name):
    return open(f'{COMP}/{name}/preview.html').read()


def first(src, marker, nth=0):
    i = -1
    for _ in range(nth + 1):
        i = src.index(marker, i + 1)
    return element_at(src, i)


# ---- 1. Map with a point selected: its menu, read-only, in the panel
SEL = '''<svg width="390" height="844" style="position:absolute;left:0;top:0" aria-hidden="true"><line x1="96" y1="330" x2="195" y2="245" stroke="#f59e0b" stroke-width="2" stroke-dasharray="2 2"/></svg>'''
SEL += at(96, 330, img('self', 64, 64))
SEL += f'<div style="position:absolute;left:159px;top:209px">{img("ring", 72, 72)}</div>'
SEL += f'<div style="position:absolute;left:174.5px;top:205.1px">{img("cp", 41.0, 79.8)}</div>'
SEL += '<div style="position:absolute;left:0;right:0;top:277px;display:flex;justify-content:center"><span class="rt-chip rt-chip--accent">CP-3</span></div>'

lab = 'font-family:var(--font-mono);font-size:12px;line-height:16px;letter-spacing:1px;text-transform:uppercase;color:var(--text-muted)'
unit = 'font-family:var(--font-mono);font-size:12px;color:var(--text-muted);margin-left:2px'


def cell(label, value, color, u='', last=False):
    br = '' if last else 'border-right:1px solid var(--border);'
    uu = f'<span style="{unit}">{u}</span>' if u else ''
    return (f'<div style="flex:1;padding:8px 12px;display:flex;flex-direction:column;gap:2px;{br}"><span style="{lab}">{label}</span>'
            f'<span style="font-family:var(--font-mono);font-weight:700;font-size:18px;line-height:28px;color:{color}">{value}{uu}</span></div>')


ITEM = f'''<div style="padding:0 16px 16px;display:flex;flex-direction:column;gap:12px">
<div style="display:flex;align-items:center;gap:12px">{img('cp', 40, 40, 'object-fit:contain')}<div style="display:flex;flex-direction:column;gap:2px"><span style="font-family:var(--font-mono);font-weight:700;font-size:20px;line-height:28px">CP-3</span><span style="font-size:16px;line-height:24px;color:var(--text-muted)">Checkpoint</span></div></div>
<div style="display:flex;align-items:center;gap:4px;color:var(--text-muted)">{ic('cloud-check-outline', 18)}<span style="font-size:16px;line-height:24px;font-weight:600">Synced</span></div>
<div style="border-radius:12px;border:1px solid var(--border);background:var(--surface-input);overflow:hidden">
<div style="display:flex;align-items:center;gap:12px;padding:10px 12px;border-bottom:1px solid var(--border)"><span style="{lab}">MGRS</span><span style="font-family:var(--font-mono);font-weight:700;font-size:20px;line-height:28px;color:var(--text)">18S UJ 24000 06250</span></div>
<div style="display:flex">{cell('DIST', '1.46', 'var(--value-distance)', 'km')}{cell('DIR (GRID)', '298°', 'var(--value-bearing)')}{cell('ALT', '104', 'var(--value-altitude)', 'm', True)}</div>
</div>
<div style="display:flex;gap:12px"><button class="rt-tile">{ic('crosshairs-gps', 22)}Center</button><button class="rt-tile">{ic('eye-off-outline', 22)}Hide</button><button class="rt-tile rt-tile--danger">{ic('trash-can-outline', 22)}Delete</button></div>
</div>'''
ITEM_HEAD = (f'<div class="rt-header__side">{hbtn_icon("close", "Close")}</div><div class="rt-header__title">Point</div>'
             f'<div class="rt-header__side rt-header__side--end"><button class="rt-hbtn rt-hbtn--primary">{ic("pencil", 18)}Edit</button></div>')

# ---- 2. Team menu
def marker(kind):
    if kind == 'self':
        return ('<svg width="19" height="19" viewBox="0 0 19 19" aria-hidden="true"><circle cx="9.5" cy="9.5" r="8.5" fill="#38bdf8" stroke="#fafaf9" stroke-width="2"/>'
                '<path d="M9.5 4.2 L13.4 13.6 L9.5 11.4 L5.6 13.6 Z" fill="#0a0a0a"/></svg>')
    if kind == 'none':
        return '<svg width="19" height="19" viewBox="0 0 19 19" aria-hidden="true"><circle cx="9.5" cy="9.5" r="8.5" fill="none" stroke="#a8a29e" stroke-width="2"/></svg>'
    dot = '<circle cx="9.5" cy="9.5" r="4" fill="#0a0a0a"/>' if kind == 'bg' else ''
    op = ' opacity="0.5"' if kind == 'stale' else ''
    return f'<svg width="19" height="19" viewBox="0 0 19 19" aria-hidden="true"{op}><circle cx="9.5" cy="9.5" r="8.5" fill="#38bdf8" stroke="#fafaf9" stroke-width="2"/>{dot}</svg>'


def member(name, kind, status, first=False, you=False):
    top = '' if first else 'border-top:1px solid var(--border);'
    pill = ('<span style="border-radius:6px;background:var(--self-subtle);padding:2px 6px;font-family:var(--font-mono);font-weight:700;font-size:12px;line-height:16px;'
            'letter-spacing:1px;color:var(--self)">YOU</span>') if you else ''
    return (f'<div style="display:flex;align-items:center;gap:12px;padding:12px 0;{top}"><span style="flex:none;display:flex">{marker(kind)}</span>'
            f'<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px"><div style="display:flex;align-items:center;gap:8px">'
            f'<span style="font-family:var(--font-mono);font-weight:700;font-size:16px;line-height:24px">{name}</span>{pill}</div>'
            f'<div style="font-size:14px;line-height:20px;color:var(--text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{status}</div></div></div>')


ACTIVE = '<b style="color:var(--success)">Active</b>'
TEAM = f'''<div style="padding:12px 16px 16px;display:flex;flex-direction:column;gap:8px">
<div style="border-radius:12px;border:1px solid var(--border);background:var(--surface-sunken);padding:0 12px">{member('VIPER 2', 'self', ACTIVE + ' · sharing your location', True, True)}</div>
<div>{member('BANDIT 2', 'live', ACTIVE + ' · map open', True)}{member('HAWK 3', 'bg', ACTIVE + ' · in the background')}{member('RAVEN 1', 'stale', 'Last seen 12 min ago · had the map open')}{member('SABER 4', 'none', 'Not sharing their location')}</div>
</div>'''
TEAM_HEAD = (f'<div class="rt-header__side">{hbtn_icon("close", "Close")}</div><div class="rt-header__title">Team<span class="rt-header__count"> 5</span></div>'
             f'<div class="rt-header__side rt-header__side--end">{hbtn_icon("magnify", "Open search")}{hbtn_icon("account-cog-outline", "Manage team")}</div>')

# ---- 3. Account, signed in (full scroll height)
def avatar_l(ring='var(--surface)'):
    return (f'<span class="rt-avatar rt-avatar--landscape" aria-label="Squad subscription">V2<span class="rt-avatar__badge" style="border-color:{ring}">{ic("star", 12)}</span></span>')


ROW = 'min-height:52px;display:flex;align-items:center;gap:16px;padding:10px 16px'
RLAB = 'font-family:var(--font-mono);font-weight:700;font-size:12px;line-height:16px;letter-spacing:2px;text-transform:uppercase;color:var(--text-muted)'
SQ = 'flex:none;width:40px;height:40px;display:flex;align-items:center;justify-content:center;border-radius:12px;border:1px solid var(--border);background:var(--surface-sunken);color:var(--text)'
SECT = 'font-family:var(--font-mono);font-weight:700;font-size:14px;line-height:20px;letter-spacing:4px;text-transform:uppercase;color:var(--text-muted)'
CARD = 'border-radius:16px;border:1px solid var(--border-subtle);background:var(--surface);overflow:hidden'
LINE = '<div style="height:1px;background:var(--border-subtle)"></div>'


def arow(lead, label, value, action):
    lab_html = f'<span style="{RLAB}">{label}</span>' if label else ''
    return (f'<div style="{ROW}">{lead}<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:2px">{lab_html}{value}</div>{action}</div>')


def sq(name, label):
    return f'<button style="{SQ}" aria-label="{label}">{ic(name, 20)}</button>'


V18 = 'font-size:18px;line-height:28px;font-weight:600;color:var(--text);overflow-wrap:anywhere'
ACCOUNT_H = 1120
ACCOUNT = f'''<div class="rt rt-page" style="width:390px;height:{ACCOUNT_H}px;background:var(--surface-sunken);display:flex;flex-direction:column">
<img class="rt-page__art" src="{B['art']}" alt="" width="390" height="844">
<div style="position:relative;padding:71px 16px 0"><div class="rt-page__top"><button class="rt-page__back" aria-label="Back">{ic('chevron-left', 32)}</button><span class="rt-page__brand">ACCOUNT</span><button class="rt-page__action" aria-label="Show my code">{ic('qrcode', 28)}</button></div></div>
<div style="position:relative;flex:1;display:flex;flex-direction:column;padding:17px 16px 58px">
<div style="display:flex;flex-direction:column;gap:32px">
<div style="display:flex;flex-direction:column;gap:12px"><span style="{SECT}">Profile</span><div style="{CARD}">
{arow(avatar_l(), 'Callsign', '<span style="font-family:var(--font-mono);font-weight:700;font-size:24px;line-height:30px;letter-spacing:1.5px;text-transform:uppercase">VIPER 2</span>', sq('pencil-outline', 'Edit callsign'))}{LINE}
{arow('', 'Name and rank', f'<span style="{V18}">SGT John Smith</span>', sq('pencil-outline', 'Edit name and rank'))}{LINE}
{arow('', 'Public ID', '<span style="font-family:var(--font-mono);font-weight:700;font-size:20px;line-height:28px;letter-spacing:2px">K7RM-4QX2</span>', sq('content-copy', 'Copy public ID'))}{LINE}
<div style="display:flex;gap:12px;padding:12px 16px;background:rgba(12,10,9,0.5);color:var(--text-muted)">{ic('information-outline', 20, style='flex:none;margin-top:2px')}<span style="font-size:16px;line-height:24px">Your default callsign and rank. Each mission can have its own, set on its Team screen. Teammates add you with your public ID or QR code.</span></div>
</div></div>
<div style="display:flex;flex-direction:column;gap:12px"><span style="{SECT}">Sign-in &amp; plan</span><div style="{CARD}">
{arow(ic('email-outline', 24, 'var(--text-muted)', 'flex:none'), 'Email', f'<span style="{V18}">viper2@example.com</span>', '<span style="flex:none;display:inline-flex;align-items:center;gap:6px;border-radius:8px;border:1px solid var(--success);background:var(--success-subtle);padding:4px 10px;color:var(--success);font-family:var(--font-mono);font-weight:700;font-size:12px;letter-spacing:2px">' + ic('check', 14) + 'CONFIRMED</span>')}{LINE}
{arow(ic('star', 24, 'var(--accent)', 'flex:none'), 'Plan', f'<span style="{V18}">Squad Monthly · 9 members</span><span style="font-size:14px;line-height:20px;color:var(--text-muted)">Active until 7 Jan 2027, 14:05</span>', '<span style="flex:none;display:inline-flex;align-items:center;gap:4px;color:var(--accent);font-size:18px;font-weight:700">See plans' + ic('chevron-right', 22) + '</span>')}{LINE}
{arow(ic('lock-outline', 24, 'var(--text-muted)', 'flex:none'), '', '<span style="font-size:18px;line-height:28px;font-weight:700">Change password</span>', ic('chevron-right', 22, 'var(--text-muted)', 'flex:none'))}
</div></div>
</div>
<div style="flex:1;min-height:40px"></div>
<div style="display:flex;flex-direction:column;align-items:center;gap:16px">
<button style="width:100%;min-height:56px;display:flex;align-items:center;justify-content:center;gap:12px;border-radius:16px;border:1px solid var(--border);background:var(--surface);padding:0 16px;font-size:18px;font-weight:700;color:var(--text)">{ic('logout', 22)}Sign out</button>
<span style="font-size:16px;line-height:24px;color:var(--text-muted);text-align:center">Your maps stay on this device when you sign out.</span>
<button style="min-height:48px;display:flex;align-items:center;justify-content:center;gap:8px;padding:0 16px;font-size:18px;font-weight:700;color:var(--danger)">{ic('trash-can-outline', 20)}Delete account</button>
</div></div></div>'''

# ---- 4. Plans, free account (full scroll height)
def tier(name, seats, price, picked=False):
    cls = ' rt-plan--picked' if picked else ''
    return (f'<button class="rt-plan{cls}"><span class="rt-plan__radio"></span><span class="rt-plan__text"><span class="rt-plan__name">{name}</span>'
            f'<span class="rt-plan__seats">{ic("account-multiple-outline", 16)}<span>Up to <b>{seats}</b> members</span></span></span>'
            f'<span class="rt-plan__price">{price}<span class="rt-plan__per"> /mo</span></span></button>')

PLANS_H = 1150
PLANS = f'''<div class="rt rt-page" style="width:390px;height:{PLANS_H}px;background:var(--surface-sunken);display:flex;flex-direction:column">
<img class="rt-page__art" src="{B['art']}" alt="" width="390" height="844">
<div style="position:relative;padding:71px 16px 0"><div class="rt-page__top"><button class="rt-page__back" aria-label="Close">{ic('close', 28)}</button><span class="rt-page__brand">PLANS</span>
<span style="position:absolute;right:0;min-height:36px;box-sizing:border-box;display:inline-flex;align-items:center;gap:8px;border-radius:999px;border:1px solid var(--border);padding:0 14px"><span style="width:8px;height:8px;box-sizing:border-box;border-radius:999px;border:1px solid var(--text-muted)"></span><span style="font-family:var(--font-mono);font-weight:700;font-size:12px;letter-spacing:2px;color:var(--text-muted)">FREE PLAN</span></span></div></div>
<div style="position:relative;flex:1;display:flex;flex-direction:column;padding:1px 16px 58px">
<div class="rt-eyebrow" style="margin-top:16px">◆ PLANS</div>
<h1 style="margin:8px 0 0;font-family:var(--font-mono);font-weight:700;font-size:28px;line-height:34px">Share your map with your team</h1>
<p style="margin:12px 0 0;font-family:var(--font-mono);font-size:16px;line-height:24px;color:var(--text-muted)">Only the host pays. Teammates join free. Pick a size that fits your team.</p>
<div style="margin-top:36px;display:flex;flex-direction:column;gap:20px">
<div class="rt-seg"><button class="rt-seg__opt rt-seg__opt--selected">{ic('star-outline', 18)}Subscription</button><button class="rt-seg__opt">{ic('ticket-outline', 18)}Op Pass</button></div>
<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px"><span style="font-family:var(--font-mono);font-weight:700;font-size:12px;letter-spacing:2px;color:var(--text-muted)">EVERY MISSION, ALL MONTH</span>
<div class="rt-seg" style="width:192px;box-sizing:border-box"><button class="rt-seg__opt rt-seg__opt--selected">Monthly</button><button class="rt-seg__opt">Annual</button></div></div>
<div style="display:flex;flex-direction:column;gap:12px">{tier('SQUAD', 9, '$4.99', True)}{tier('PLATOON', 30, '$9.99')}{tier('COMPANY', 120, '[PRICE]')}{tier('BATTALION', 300, '$49.99')}</div>
</div>
<div style="flex:1;min-height:32px"></div>
<div style="display:flex;flex-direction:column;gap:16px">
<button class="rt-authbtn">Subscribe{ic('star-outline', 24)}</button>
<div style="display:flex;flex-direction:column;gap:6px;align-items:center;text-align:center;font-family:var(--font-mono);font-size:12px;line-height:20px;color:var(--text-muted)">
<span>Renews monthly until you cancel. Cancel at least 24 hours before renewal in your Apple Account settings.</span>
<span><b style="color:var(--accent)">Restore purchases</b> · <b style="color:var(--accent)">Terms</b> · <b style="color:var(--accent)">Privacy</b></span></div>
</div></div></div>'''

# ---- 5–7. Sheets
def sheet_screen(inner, bottom=0, keyboard=0):
    kb = ''
    if keyboard:
        kb = (f'<div style="position:absolute;left:0;right:0;bottom:0;height:{keyboard}px;background:#1f1f1f;display:flex;align-items:center;justify-content:center;'
              f'font-family:var(--font-mono);font-size:12px;letter-spacing:2px;color:var(--text-muted)">DEVICE KEYBOARD</div>')
    return f'<div style="position:absolute;left:0;right:0;bottom:{bottom}px">{inner}</div>{kb}'


SBTN = 'display:inline-flex;align-items:center;gap:8px;border-radius:12px;border:1px solid var(--border);background:var(--surface-raised);padding:12px 16px;font-size:14px;line-height:20px;font-weight:600;color:var(--text)'
q = QR['n']
qr_svg = (f'<svg width="248" height="248" viewBox="-0.68 -0.68 {q + 1.36} {q + 1.36}" shape-rendering="crispEdges" role="img" aria-label="Mission code QR">'
          f'<rect x="-0.68" y="-0.68" width="{q + 1.36}" height="{q + 1.36}" fill="#fafaf9"/><path d="{QR["path"]}" fill="#0a0a0a"/></svg>')
CODE_SHEET = f'''<div class="rt-sheet"><span class="rt-sheet__grabber"></span>
<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">Mission code</h2><button class="rt-close" aria-label="Close">{ic('close', 22)}</button></div>
<div style="display:flex;justify-content:center"><div style="width:264px;height:264px;box-sizing:border-box;border-radius:8px;background:var(--qr-background);padding:8px">{qr_svg}</div></div>
<div style="display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center">
<span style="font-family:var(--font-mono);font-weight:700;font-size:24px;line-height:32px;letter-spacing:4px;padding-bottom:4px">K7MQ-4XRT</span>
<span style="font-family:var(--font-mono);font-size:14px;line-height:20px;color:var(--text-muted)">Op Northwind</span>
<span style="font-size:16px;line-height:24px;font-weight:600">Scan it or type it in RTAP to request to join</span>
<span style="font-size:14px;line-height:20px;color:var(--text-muted)">Turn your screen brightness up if it won't scan.</span></div>
<div style="border-top:1px solid var(--border-subtle);padding-top:16px;display:flex;flex-direction:column;gap:16px">
<div style="display:flex;gap:12px"><button style="{SBTN}">{ic('content-copy', 18)}Copy</button><button style="{SBTN}">{ic('share-variant-outline', 18)}Share</button></div>
<div style="display:flex;align-items:center;gap:12px"><span style="flex:1;font-size:14px;line-height:20px;color:var(--text-muted)">Code shared with the wrong people? Reset it — the old one stops working.</span><button style="{SBTN};flex:none">{ic('refresh', 18)}Reset code</button></div>
</div></div>'''


def choice(icon, title, desc):
    return (f'<button class="rt-choice"><span class="rt-choice__tile">{ic(icon, 22)}</span><span style="flex:1;display:flex;flex-direction:column;gap:2px">'
            f'<div class="rt-choice__title">{title}</div><div class="rt-choice__text">{desc}</div></span>{ic("chevron-right", 20)}</button>')


JOIN_SHEET = f'''<div class="rt-sheet"><span class="rt-sheet__grabber"></span>
<div class="rt-sheet__title-row"><h2 class="rt-sheet__title">Join a mission</h2><button class="rt-close" aria-label="Close">{ic('close', 22)}</button></div>
<div style="display:flex;flex-direction:column;gap:12px;padding-bottom:8px">
<p style="margin:0;font-size:16px;line-height:24px;color:var(--text-muted)">Your host's mission code asks to join; they approve it. Joining is free.</p>
<div style="margin-top:4px;display:flex;flex-direction:column;gap:12px">{choice('qrcode-scan', 'Scan QR code', "Point your camera at the code on your host's device.")}{choice('keyboard-outline', 'Enter code', 'Type the 8-character code your host sent you.')}</div>
</div></div>'''

boxes = ''.join(f'<div class="rt-code__box">{c}</div>' for c in 'K7M') + '<div class="rt-code__box rt-code__box--active"><span class="rt-code__caret"></span></div>'
boxes += '<span class="rt-code__dash"></span>' + '<div class="rt-code__box"></div>' * 4
ENTER_SHEET = f'''<div class="rt-sheet"><span class="rt-sheet__grabber"></span>
<div class="rt-sheet__title-row" style="min-height:28px"><h2 class="rt-sheet__title">Enter mission code</h2></div>
<div class="rt-code rt-code--many"><div class="rt-code__row">{boxes}</div></div>
<span style="font-size:14px;line-height:20px;color:var(--text-muted)">Ask the host for it: it's under the QR on their Mission code screen.</span>
<div class="rt-actions"><button class="rt-btn" style="font-size:14px">Cancel</button><button class="rt-btn rt-btn--primary" style="font-size:14px">Request to join</button></div>
</div>'''

# ---- 8. Welcome
sx, sy = 28, 287  # the scene's top-left on screen
AT = dict(alpha=(60.12, 84.9), bravo=(133.6, 232.06), hos=(267.2, 155.65))
L1, L2 = (163.66, 120.28), (180.36, 205.32)


def sym(key, color, name, beside=False):
    x, y = AT[key]
    w, h = 49, 38
    lbl = (f'left:{w - 4}px;top:{h - 2}px' if beside else f'left:{(w - 80) / 2}px;top:{h + 2}px;text-align:center')
    return (f'<div style="position:absolute;left:{x - w / 2:.1f}px;top:{y - h / 2:.1f}px;width:{w}px;height:{h}px">'
            f'<img src="{B[key]}" alt="" width="{w}" height="{h}" style="display:block;object-fit:contain">'
            f'<span style="position:absolute;{lbl};width:80px;font-family:var(--font-mono);font-weight:700;font-size:12px;line-height:16px;letter-spacing:0.5px;color:{color}">{name}</span></div>')


def mlabel(p, dist, mils):
    return (f'<div style="position:absolute;left:{p[0]:.1f}px;top:{p[1]:.1f}px;transform:translate(-50%,-50%);white-space:nowrap;border-radius:8px;border:1px solid var(--border);'
            f'background:var(--surface-sunken);padding:6px 12px;font-family:var(--font-mono);font-size:14px;line-height:20px">'
            f'<b style="color:var(--value-distance)">{dist}</b><span style="color:var(--text-muted)"> · </span>{mils}</div>')


ax, ay = AT['alpha']; bx, by = AT['bravo']; hx, hy = AT['hos']
SCENE_SVG = f'''<svg width="334" height="283" style="position:absolute;left:0;top:0;overflow:visible" aria-hidden="true">
<circle cx="{hx}" cy="{hy}" r="51" fill="#f87171" fill-opacity="0.1"/><circle cx="{hx}" cy="{hy}" r="51" fill="none" stroke="#f59e0b" stroke-width="1.5" stroke-dasharray="6 5"/>
<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="#7dd3fc" stroke-width="2" stroke-dasharray="4 6"/>
<line x1="{ax}" y1="{ay}" x2="{hx}" y2="{hy}" stroke="#f59e0b" stroke-width="3" stroke-dasharray="8 6"/>
<line x1="{bx}" y1="{by}" x2="{hx}" y2="{hy}" stroke="#f59e0b" stroke-width="3" stroke-dasharray="8 6"/></svg>'''
GN = 'position:absolute;font-family:var(--font-mono);font-size:11px;line-height:16px;color:var(--text-muted)'


def feature(icon, text):
    return (f'<div style="display:flex;align-items:center;gap:14px"><span style="flex:none;width:32px;height:32px;box-sizing:border-box;border-radius:8px;border:1px solid var(--border);'
            f'display:flex;align-items:center;justify-content:center;color:var(--accent)">{ic(icon, 16)}</span><span style="font-family:var(--font-mono);font-size:16px;line-height:24px">{text}</span></div>')


WELCOME = f'''<div class="rt rt-page" style="width:390px;height:844px;background:var(--surface-sunken)">
<img class="rt-page__art" src="{B['welcome']}" alt="" width="390" height="844">
<span style="{GN};left:116px;top:438px">70</span><span style="{GN};left:288px;top:438px">71</span><span style="{GN};left:4px;top:440px">62</span>
<div style="position:absolute;left:28px;right:28px;top:91px;bottom:50px;display:flex;flex-direction:column;gap:24px">
<div>
<div class="rt-eyebrow">◆ TACTICAL MAPPING</div>
<div style="margin-top:8px;display:flex;align-items:center;gap:12px"><img src="{B['logo']}" alt="" width="43" height="48" style="display:block;object-fit:contain;transform:translateY(-4px)"><span style="font-family:var(--font-mono);font-weight:700;font-size:72px;line-height:84px;letter-spacing:6px">RTAP</span></div>
<div style="font-family:var(--font-mono);font-size:12px;line-height:16px;letter-spacing:1px;color:var(--text-muted)">Realtime Team Awareness Platform</div>
<div style="margin-top:16px;font-family:var(--font-mono);font-weight:700;font-size:20px;line-height:28px">Locate. Communicate. <span style="color:var(--accent)">Dominate.</span></div>
</div>
<div style="position:relative;flex:1;min-height:200px">{SCENE_SVG}{sym('alpha', '#7dd3fc', 'ALPHA-1')}{sym('bravo', '#7dd3fc', 'BRAVO-2')}{sym('hos', '#f87171', 'HOS-1', True)}{mlabel(L1, '1.24 km', '1935 mils')}{mlabel(L2, '872 m', '1071 mils')}</div>
<div style="display:flex;flex-direction:column;gap:12px">{feature('target', 'MGRS grids to the meter')}{feature('rhombus-outline', 'Units, points, lines and areas')}{feature('ruler', 'Range and azimuth at a glance')}</div>
<button style="flex:none;height:56px;display:flex;align-items:center;justify-content:space-between;border-radius:16px;background:var(--accent);padding:0 24px;color:var(--on-accent)"><span style="font-family:var(--font-mono);font-weight:700;font-size:18px;line-height:28px;letter-spacing:4px">GET STARTED</span>{ic('arrow-right', 24)}</button>
</div></div>'''

ITEM = first(card('ItemView'), '<div class="rt-item">')
TEAM = '<div style="padding:12px 16px 16px">' + first(card('MemberRow'), '<div style="display:flex;flex-direction:column;gap:8px">') + '</div>'
_cr = card('CardRows')
_sections = first(_cr, '<div class="rt-cardsection">', 0) + first(_cr, '<div class="rt-cardsection">', 1)
_a = '<div style="display:flex;flex-direction:column;gap:32px">'
_i = ACCOUNT.index(_a) + len(_a); _j = ACCOUNT.index('\n</div>\n<div style="flex:1;min-height:40px"></div>')
ACCOUNT = ACCOUNT[:_i] + _sections + ACCOUNT[_j:]
CODE_SHEET = first(card('SheetQr'), '<div class="rt-sheet">')

BOARDS = [
    ('Map-selected.dc.html', 'Map · point selected', 390, 844, map_with_panel(ITEM_HEAD, ITEM, SEL)),
    ('Map-team.dc.html', 'Map · Team menu', 390, 844, map_with_panel(TEAM_HEAD, TEAM)),
    ('Account.dc.html', 'Account · signed in (full scroll)', 390, ACCOUNT_H, ACCOUNT),
    ('Plans.dc.html', 'Plans · free account (full scroll)', 390, PLANS_H, PLANS),
    ('Sheet-mission-code.dc.html', 'Mission code sheet', 390, 844, sheet_screen(CODE_SHEET)),
    ('Sheet-join.dc.html', 'Join a mission sheet', 390, 844, sheet_screen(JOIN_SHEET)),
    ('Sheet-enter-code.dc.html', 'Enter mission code sheet', 390, 844, sheet_screen(ENTER_SHEET, 336, 336)),
    ('Welcome.dc.html', 'Welcome', 390, 844, WELCOME),
]
for f, t, w, h, body in BOARDS:
    open(f'{P}/{f}', 'w').write(page(t, w, h, body))
json.dump([[f, t, w, h] for f, t, w, h, _ in BOARDS], open(f'{S}/screens2.json', 'w'))
print('ok', len(BOARDS))
