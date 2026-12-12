import re, json, sys
src, names_file, out = sys.argv[1:4]
text = open(src, encoding='utf-8').read()
paths = dict(re.findall(r'(mdi[A-Za-z0-9]+)\s*=\s*"([^"]+)"', text))
names = open(names_file).read().split()
key = lambda n: 'mdi' + ''.join(s[:1].upper() + s[1:] for s in n.split('-'))
found = {n: paths[key(n)] for n in names if key(n) in paths and re.fullmatch(r'[MmLlHhVvCcSsQqTtAaZz0-9 .,\-e]+', paths[key(n)])}
json.dump(found, open(out, 'w'), indent=0)
print(len(found), 'found; missing:', ' '.join(n for n in names if n not in found))
