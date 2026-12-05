import json, re, sys, datetime
src = json.load(open(sys.argv[1], encoding='utf-8'))
seen, items, capped = set(), [], []
for term, v in src.items():
    rows = v.get('rows', [])
    if len(rows) >= 100: capped.append(term)
    for r in rows:
        if r['p'] in seen: continue
        seen.add(r['p'])
        parts = [x.strip() for x in re.split(r'(?:製造販売元|製造販売|販売元|発売元|提携|販売|製造元)[／/]', r['c'] or '') if x.strip()]
        comp = parts[0] if parts else ''
        d = r['d'].replace('年', '/').replace('月', '/').replace('日', '')
        ifs = [u for u in r['f'] if u.startswith('https://www.info.pmda.go.jp/')]
        items.append([r['n'], r['g'], comp, r['p'], d, ifs, r['gc']])
items.sort(key=lambda x: x[0])
out = {'date': datetime.date.today().isoformat(), 'items': items}
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(items), 'items; capped terms:', capped)
print('no rows:', [t for t, v in src.items() if not v.get('rows')])
