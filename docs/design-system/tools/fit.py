"""Measures each card's content in headless Chrome at its width and sets its @dsCard height to fit (ds/ previews)."""
import json, os, re, subprocess, sys, shutil
S = sys.argv[1]; R = f'{S}/render'
CH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
probe = "<script>addEventListener('load',()=>setTimeout(()=>{const d=document.documentElement;document.body.setAttribute('data-fit',Math.ceil(d.scrollHeight)+'x'+Math.ceil(d.scrollWidth))},300))</script>"
out = {}
for c, w, h in json.load(open(f'{R}/cards.json')):
    p = f'{R}/components/{c}/preview.html'
    m = p.replace('preview.html', '_measure.html')
    open(m, 'w').write(open(p).read().replace('</body>', probe + '</body>'))
    r = subprocess.run([CH, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=5000', f'--user-data-dir={S}/chrome-prof',
                        f'--window-size={w},100', '--dump-dom', f'file://{m}'], capture_output=True, text=True, timeout=60)
    os.remove(m)
    f = re.search(r'data-fit="(\d+)x(\d+)"', r.stdout)
    if not f:
        print('no measure', c); continue
    fh, fw = int(f.group(1)), int(f.group(2))
    out[c] = (w, h, fw, fh)
    flag = ' WIDER THAN CARD' if fw > w + 1 else ''
    if abs(fh - h) > 2 or flag:
        print(f'{c}: {w}x{h} -> content {fw}x{fh}{flag}')
    d = f'{S}/ds/project/components/{c}/preview.html'
    s = open(d).read()
    s = re.sub(r'^(<!-- @dsCard [^\n]*?)height=\d+', lambda mm: f'{mm.group(1)}height={fh}', s, count=1)
    open(d, 'w').write(s)
json.dump(out, open(f'{S}/fit.json', 'w'))
