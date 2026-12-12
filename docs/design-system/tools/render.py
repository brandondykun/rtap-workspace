"""Copies the design system to render/, points /_blob/ urls at local files, and lists each card's size."""
import json, os, re, shutil, sys
S = sys.argv[1]; R = f'{S}/render'
shutil.rmtree(R, ignore_errors=True); shutil.copytree(f'{S}/ds/project', R)
os.makedirs(f'{R}/blobs', exist_ok=True)
idx = json.load(open(f'{S}/ds/project/design-system.json'))
MAP = os.path.normpath(f'{S}/../../map')  # the app repo, beside docs/
src = {'Logos': f'{MAP}/assets/images', 'MapSymbols': f'{S}/symbols', 'MapMarkers': f'{MAP}/assets/map'}
ids = {}
for g, grp in idx['assetGroups'].items():
    for n, f in grp['files'].items():
        d = src.get(g) or (f'{S}/backdrop2' if 'missions' in n else f'{S}/backdrop')
        p = f'{d}/{n}'
        if os.path.exists(p):
            ext = os.path.splitext(n)[1]; shutil.copy(p, f'{R}/blobs/{f["blob"]}{ext}'); ids[f['blob']] = f['blob'] + ext
        else:
            print('missing', g, n)
# uploads the asset groups don't list
for b, f in {'b9161bdb414435d07ff65c367c9e3324': f'{S}/symbols2/unit-friendly-mortar.svg'}.items():
    shutil.copy(f, f'{R}/blobs/{b}.svg'); ids[b] = b + '.svg'
cards = []
for c in sorted(os.listdir(f'{R}/components')):
    p = f'{R}/components/{c}/preview.html'
    if not os.path.exists(p): continue
    s = open(p).read()
    s = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: f'../../blobs/{ids.get(m.group(1), m.group(1))}', s)
    open(p, 'w').write(s)
    head = s.split('\n', 1)[0]
    w = re.search(r'width=(\d+)', head); h = re.search(r'height=(\d+)', head)
    cards.append((c, int(w.group(1)) if w else 760, int(h.group(1)) if h else 600))
json.dump(cards, open(f'{R}/cards.json', 'w'))
print(len(cards), 'cards')
