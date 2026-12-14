"""Writes project/tokens.json and project/tokens.css for the RTAP design system, from the app's resolved colors."""
import json, sys, os

root, colors_file = sys.argv[1:3]
colors = json.load(open(colors_file))

usage = {
    'surface': "The app's ground: form sheets, map panels, pages. Text, text-body and text-muted read on it.",
    'surface-chrome': 'Dim layer behind a dialog; the soft halo (3 px) behind text and icons on glass.',
    'surface-glass': "See-through backing for everything over the map (readout dock, toolbar, map cards, map buttons). Alpha follows the Panel background setting: 0.15 clear, 0.35 light (default), 0.6 heavy, 0.9 solid.",
    'surface-input': 'Text fields, segmented controls and count buttons: the darkest well.',
    'surface-raised': 'Secondary buttons, list rows, group cards, dialogs: a step lighter than surface.',
    'surface-sunken': "Cards set into a panel (the main menu's mission card, link groups): a step darker than surface.",
    'border': 'Every 1 px control and card edge; hairlines between list rows.',
    'border-subtle': "Faint lines inside a panel: the header's scroll divider, the drawer's notch edge.",
    'divider': 'Separator lines on glass (the CTR/ME dock, the toolbar). Alpha follows the Panel background setting.',
    'divider-lit': 'The toolbar separator while tools are scrolled out of sight behind it.',
    'text': 'Primary text and icons on every surface; also the plain value color for non-friendly grids.',
    'text-body': 'Running text under a title (About explanations), a step softer than text.',
    'text-muted': 'Secondary lines, section labels, units, placeholders, chevrons. 7:1 on surface.',
    'accent': "THE highlight: primary buttons, selected tab, active tool, focused field border, the crosshair's dot. Also the distance value color, so a distance never sits on an amber fill.",
    'accent-subtle': 'Deep amber fill behind an amber state.',
    'accent-wash': 'Faint amber tint over a dark card (a join request waiting for approval, Team\'s amber rows).',
    'accent-selected': 'What is picked or on (selected segment, active button, toggled tile), always with an accent border; solid, so it reads the same over the map.',
    'accent-selected-tag': 'Solid amber tag fill (the Missions LAST tag, the waiting request\'s icon tile).',
    'accent-tag': "See-through amber tags (Team's tags, the scan line).",
    'on-accent': 'Text and icons on an accent fill; weight one step heavier (bold).',
    'success': 'Success marks and text (Synced).',
    'success-subtle': 'Fill behind a success state.',
    'danger': 'Destructive text, icons and borders; invalid field border.',
    'danger-subtle': 'Fill behind a destructive action or an error toast.',
    'danger-strong': 'Every red button fill (Delete, End sharing); white bold text on it.',
    'on-danger-subtle': 'Text on danger-subtle (error toast title).',
    'danger-card': 'A card that warns: faint red wash over the dark screen.',
    'danger-card-border': 'Edge of danger-card.',
    'fixing-card': "A row to fix (Activity's Needs fixing).",
    'fixing-card-border': 'Edge of fixing-card.',
    'danger-badge': 'A small red count or ! mark.',
    'on-danger-badge': 'Text on danger-badge.',
    'toast-info': 'Info toast fill.',
    'toast-info-border': 'Info toast edge.',
    'toast-info-text': 'Info toast title and detail (detail at 80%).',
    'toast-info-icon': 'Info toast icon and countdown bar.',
    'toast-info-tile': 'Info toast icon tile.',
    'toast-info-track': 'Info toast countdown track.',
    'toast-error-detail': 'Error toast detail line (on danger-subtle).',
    'toast-error-icon': 'Error toast icon.',
    'toast-error-bar': 'Error toast countdown bar.',
    'toast-error-tile': 'Error toast icon tile.',
    'toast-error-track': 'Error toast countdown track.',
    'value-distance': 'VALUE COLOR: every distance (range, measure, radius, perimeter). Amber.',
    'value-bearing': 'VALUE COLOR: every bearing (degrees or mils, with its north reference). White.',
    'value-altitude': 'VALUE COLOR: every altitude, always prefaced ALT; never called elevation. White.',
    'value-accuracy': 'VALUE COLOR: GPS accuracy (±3 m): quieter than the values.',
    'averaged': 'Average mode only, a STATE never a value: frames the readout dock, the AVG/HELD tag, Resume.',
    'averaged-subtle': "Behind Average mode's status line.",
    'friendly': 'VALUE COLOR for friendly grids (ME, your manual position, friendly units) and friendly symbols.',
    'hostile': 'Affiliation: hostile symbols only. Never for a value.',
    'neutral': 'Affiliation: neutral symbols only. Never for a value.',
    'unknown': 'Affiliation: unknown symbols only. Never for a value.',
    'self': 'Your own location marker.',
    'self-subtle': 'Behind the YOU pill (Team).',
    'unseen': "New in Activity: someone else's change not seen yet (dots).",
    'map-label-bg': 'Backing of map label chips.',
    'map-label-text': 'Text on map label chips.',
    'point-symbol-halo': 'The 1-device-pixel dark outline around readout text, icons and the crosshair over the map.',
    'qr-module': 'QR code modules.',
    'qr-background': 'QR code ground and quiet zone.',
}
missing = [k for k in colors if k not in usage]
assert not missing, missing

color_tokens = [{'name': k, 'value': {'dark': v}, 'usage': usage[k]} for k, v in colors.items()]

def toks(pairs):
    return {'tokens': [{'name': n, 'value': v, 'usage': u} for n, v, u in pairs]}

spacing = toks([
    ('space-0-5', '2px', 'Gap between a tile button icon and its label.'),
    ('space-1', '4px', 'Segmented control padding and option gap; toolbar tool gap.'),
    ('space-1-5', '6px', 'Compact button icon gap; CTR/ME lead icon-to-tag gap; inline dock gaps.'),
    ('space-2', '8px', 'Map card inner padding and button gap; header row vertical padding; button icon gap; readout dock side margin.'),
    ('space-2-5', '10px', 'List row vertical padding; toast vertical padding.'),
    ('space-3', '12px', 'Gap in rows (icon, text, chevron); dialog and sheet button gap; field side padding; dock side padding.'),
    ('space-4', '16px', 'Screen and sheet side padding; menu section padding; button horizontal padding; link row padding.'),
    ('space-5', '20px', 'Dialog padding.'),
    ('space-6', '24px', 'Gap after a menu group; dialog margin from the screen edge.'),
    ('space-8', '32px', 'Form sheet bottom padding.'),
    ('space-10', '40px', 'Form sheet top padding (room for the grabber).'),
    ('control-height', '40px', 'Map card buttons, compact buttons and map control buttons: 40 pt.'),
    ('header-button-height', '32px', 'Every button in a menu header row (Cancel, Done, icon buttons).'),
    ('touch-target', '44px', 'Least tap target: list column buttons, sheet close, back chevron, top bar buttons.'),
    ('field-height', '48px', 'A standard text field.'),
    ('field-height-large', '52px', 'Account screens text field.'),
    ('list-column', '52px', 'Each icon column at a list row right edge; count buttons line up over it.'),
    ('readout-row', '48px', 'Least height of a CTR/ME readout row (portrait).'),
    ('phone-width', '390px', 'Phone artboard width for designs.'),
    ('phone-height', '844px', 'Phone artboard height for designs.'),
])

radius = toks([
    ('radius-lg', '8px', 'Compact buttons, map card buttons, list column buttons, segmented options, toast icon tile, nested fields.'),
    ('radius-xl', '12px', 'Standard buttons, text fields, list rows, group cards, tiles, segmented control, header buttons.'),
    ('radius-toast', '14px', 'Toasts.'),
    ('radius-2xl', '16px', 'Map cards, readout dock, toolbar, map buttons, link groups, dialogs.'),
    ('radius-sheet', '28px', "Form sheet top corners (Android; iOS draws its own)."),
    ('radius-full', '9999px', 'Dots, switch thumbs, grabber.'),
])

opacity = toks([
    ('opacity-pressed', '0.6', 'Every pressable dims to 60% while pressed: the one press feedback.'),
    ('opacity-disabled', '0.4', 'Disabled controls.'),
    ('opacity-dimmed', '0.5', 'A dimmed list row (inactive member, hidden item).'),
    ('opacity-grabber', '0.4', 'The sheet grabber (text-muted at 40%).'),
])

border_width = toks([
    ('border-hairline', '1px', 'Every control, card and row edge.'),
    ('border-average', '2px', 'The averaged frame around the readout dock in Average mode.'),
])

sans = '-apple-system, BlinkMacSystemFont, "SF Pro Text", Roboto, system-ui, sans-serif'
mono = '"JetBrains Mono", ui-monospace, Menlo, monospace'

def st(name, size, lh, weight, usage, ls=None, sample=None):
    s = {'name': name, 'fontSize': size, 'lineHeight': lh, 'fontWeight': weight, 'usage': usage}
    if ls: s['letterSpacing'] = ls
    if sample: s['sample'] = sample
    return s

type_ = {
    'fonts': [],
    'families': {'sans': sans, 'mono': mono},
    'groups': [
        {'name': 'Interface (system sans)', 'family': 'sans', 'styles': [
            st('title-2xl', '24px', '32px', 700, 'Empty-state titles (No missions yet).', sample='No missions yet'),
            st('sheet-title', '20px', '28px', 700, 'Form sheet titles, sentence case.', sample='New mission'),
            st('title-lg', '18px', '28px', 700, 'Dialog titles, menu group titles, link row titles.', sample='Delete this mission?'),
            st('header-title', '16px', '24px', 700, 'Menu header title, UPPERCASE, centred.', ls='1px', sample='LAYERS'),
            st('body', '16px', '24px', 400, 'Row labels, dialog messages, toggles.', sample='Show grid labels'),
            st('button', '16px', '24px', 600, 'Secondary buttons (Cancel).', sample='Cancel'),
            st('button-primary', '16px', '24px', 700, 'Amber and red buttons: a weight heavier on a fill.', sample='Create'),
            st('toast', '15px', '20px', 600, 'Toast message (error toast: 700).', sample='Mission shared'),
            st('button-sm', '14px', '20px', 600, 'Compact buttons, map card buttons, tiles, segmented options.', sample='Save'),
            st('caption', '14px', '20px', 400, 'Muted second lines, details, errors.', sample='Last opened 2 h ago'),
            st('toast-detail', '13px', '18px', 400, 'Toast detail line.', sample='Others can join with the code.'),
            st('section-label', '12px', '16px', 600, 'Menu section labels, UPPERCASE, text-muted.', ls='1px', sample='GRID'),
        ]},
        {'name': 'Data (JetBrains Mono)', 'family': 'mono', 'styles': [
            st('mono-display', '36px', '44px', 700, 'Account screen titles.', sample='Sign in'),
            st('mono-display-compact', '28px', '34px', 700, 'Account screen titles in landscape.', sample='Sign in'),
            st('mono-title', '24px', '32px', 700, 'Callsign on Account (UPPERCASE, 1.5px tracking); mission codes.', ls='1.5px', sample='VIPER 6'),
            st('card-grid', '20px', '28px', 700, 'The grid on a map card (Quick plot).', sample='18S UJ 23812 05625'),
            st('readout-grid', '18px', '28px', 700, 'The CTR / ME grid in the portrait readout dock, outlined.', sample='18S UJ 23812 05625'),
            st('readout-grid-inline', '16px', '24px', 700, 'The CTR / ME grid in the landscape (inline) dock.', sample='18S UJ 23812 05625'),
            st('page-top', '16px', '24px', 700, 'RTAP across a page top bar, UPPERCASE, text-muted.', ls='6px', sample='RTAP'),
            st('list-title', '16px', '24px', 500, 'List row titles (items, members, missions).', sample='OBJ HAMMER'),
            st('list-title-heavy', '16px', '24px', 800, "Activity row names.", sample='CP 2'),
            st('eyebrow', '14px', '20px', 700, 'Page eyebrow: amber ◆ + UPPERCASE over a page title.', ls='5px', sample='◆ ACCOUNT'),
            st('mono-sm', '14px', '20px', 500, 'Counts (8/9), trailing notes on section labels, minimized tab.', sample='8/9'),
            st('tag', '12px', '16px', 700, 'Short tags: CTR, ME, OP, AVG, HELD, map card headers (1 pt tracking).', sample='CTR'),
            st('detail', '12px', '16px', 500, 'Readout details (distance, bearing, ALT, ±), list subtitles.', sample='653 m  298° MN'),
        ]},
    ],
}

tokens = {
    'name': 'RTAP',
    'version': 1,
    'color': {'themes': [{'id': 'dark', 'name': 'Dark'}], 'tokens': color_tokens},
    'type': type_,
    'spacing': spacing,
    'radius': radius,
    'opacity': opacity,
    'borderWidth': border_width,
    'meta': {
        'source': 'github', 'repo': 'rtap/map (local checkout)', 'ref': 'main@7ca7676',
        'paths': {'tokens': ['src/theme/tokens.ts', 'src/theme/value-colors.ts', 'tailwind.config.js'],
                  'assets': ['assets/images/logo-mark.png', 'assets/images/icon.png']},
        'synced': '2026-12-12',
    },
}
os.makedirs(f'{root}/project', exist_ok=True)
json.dump(tokens, open(f'{root}/project/tokens.json', 'w'), indent=1, ensure_ascii=False)

# tokens.css, laid out as the page compiles it.
lines = ['/* RTAP — generated from tokens.json */', ':root, [data-theme="dark"] {']
lines += [f'  --{k}: {v};' for k, v in colors.items()]
lines += ['}', ':root {']
for fam in (spacing, radius, opacity, border_width):
    lines += [f"  --{t['name']}: {t['value']};" for t in fam['tokens']]
lines += [f'  --font-sans: {sans};', f'  --font-mono: {mono};', '}']
for g in type_['groups']:
    for s in g['styles']:
        decl = [f"font-family: var(--font-{g['family']})", f"font-size: {s['fontSize']}", f"line-height: {s['lineHeight']}", f"font-weight: {s['fontWeight']}"]
        if 'letterSpacing' in s: decl.append(f"letter-spacing: {s['letterSpacing']}")
        lines.append(f".{s['name']} {{ {'; '.join(decl)}; }}")
open(f'{root}/project/tokens.css', 'w').write('\n'.join(lines) + '\n')
print('tokens:', len(color_tokens), 'colors')
