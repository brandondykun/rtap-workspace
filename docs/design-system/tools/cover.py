import sys
out = sys.argv[1]
blocks = [  # (class, x, y, w, h)
    ('b-accent', 600, -16, 160, 184),
    ('b-friendly', 776, 104, 120, 120),
    ('b-border', 520, 184, 216, 120),
    ('b-body', 912, 24, 64, 64),
]
def inside(x, y):
    return any(bx - 8 <= x <= bx + w + 8 and by - 8 <= y <= by + h + 8 for _, bx, by, w, h in blocks)
plus = []
for i in range(12):
    for j in range(7):
        x, y = 500 + i * 40, 24 + j * 40
        if x < 960 and not inside(x, y):
            plus.append(f'<path class="p" d="M{x-5} {y}h10M{x} {y-5}v10"/>')
rects = ''.join(f'<rect class="{c} r" x="{x}" y="{y}" width="{w}" height="{h}"/>' for c, x, y, w, h in blocks)
dot = '<circle class="b-accent" cx="680" cy="84" r="4" style="fill:var(--on-accent)"/>'
html = f'''<!-- @dsCard height=288 -->
<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700&amp;display=swap">
<link rel="stylesheet" href="../../tokens.css">
<style>
html, body {{ margin: 0; background: var(--surface); }}
.cover {{ position: relative; width: 960px; height: 288px; overflow: hidden; background: var(--surface); }}
svg {{ position: absolute; inset: 0; }}
.b-accent {{ fill: var(--accent); }} .b-friendly {{ fill: var(--friendly); }} .b-border {{ fill: var(--border); }} .b-body {{ fill: var(--text-body); }}
.r {{ rx: var(--radius-2xl); ry: var(--radius-2xl); }}
.p {{ stroke: var(--text-muted); stroke-width: 1.5; fill: none; }}
.name {{ position: absolute; left: 40px; bottom: 64px; margin: 0; font-family: var(--font-mono); font-weight: 700; font-size: 120px; line-height: 0.92; letter-spacing: 0.02em; color: var(--text); }}
.tag {{ position: absolute; left: 44px; bottom: 32px; max-width: 420px; font-family: var(--font-sans); font-size: 14px; line-height: 20px; color: var(--text-muted); }}
</style>
</head>
<body>
<div class="cover">
<svg width="960" height="288" viewBox="0 0 960 288" aria-hidden="true">
<!-- blocks: accent 160x184, friendly 120x120, border 216x120, text-body 64x64 (sides from space-8/space-10 multiples), corners radius-2xl
     arrangement: amber slab bleeding off the top, sky and stone satellites, a tint bleeding off the right
     pattern: plus grid (the crosshair's arms) at space-10 pitch: precise, technical, mono, MGRS grid
     steps: space-10 pitch, 10 px pluses at 1.5 stroke (the crosshair arm weight); radius-2xl -->
{rects}{dot}{''.join(plus)}
</svg>
<h1 class="name">RTAP</h1>
<div class="tag">Grids, the crosshair and shared missions, built for the field.</div>
</div>
<script>/* static */</script>
</body>
</html>
'''
open(out, 'w').write(html)
print(len(plus), 'pluses')
