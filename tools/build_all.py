import json, re, html, unicodedata, os, sys
from pykakasi import kakasi
kk = kakasi()
_h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'), encoding='utf-8').read()
YOMI = json.loads(re.search(r'const YOMI = (\{.*?\});', _h).group(1))
YOMI.update({'酸塩': 'サンエン', '高田': 'タカタ', '湯': 'トウ', '加': 'カ'})
YK = sorted(YOMI, key=len, reverse=True)
def pre_yomi(s):
    out, i = '', 0
    while i < len(s):
        k = next((w for w in YK if s.startswith(w, i)), None) if re.match(r'[\u4e00-\u9fff]', s[i]) else None
        if k: out += YOMI[k]; i += len(k)
        else: out += s[i]; i += 1
    return out
def norm(s): return re.sub(r'[\s　]', '', re.sub(r'[‐‑–—−]', '-', unicodedata.normalize('NFKC', s or ''))).upper()
def parse(code):
    p = f'gl/{code}.html'
    if not os.path.exists(p): return None
    s = open(p, encoding='utf-8', errors='replace').read()
    body = s[s.find('<body'):]
    body = re.sub(r'<script.*?</script>', '', body, flags=re.S)
    docs = []
    for r in re.findall(r"<tr class='table\w+'>(.*?)</tr>", body, re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
        if len(tds) < 3: continue
        m = re.search(r'popUp\("([^"]+)"\)', tds[0])
        names = html.unescape(m.group(1) if m else re.sub('<[^>]+>', '', tds[0])).strip()
        pm = re.search(r"ResultDataSetPDF/([\w-]+)'>PDF\((\d{4})年(\d{2})月(\d{2})日\)", r)
        ifs = list(dict.fromkeys(re.findall(r"href='(https://www\.info\.pmda\.go\.jp/go/interview/[^']+\.pdf)'", r)))
        comp = html.unescape(re.sub('<[^>]+>', ' ', tds[1])).strip()
        raw = [x.strip() for x in names.split('／') if x.strip() and len(norm(x)) >= 4 and not re.fullmatch(r'[\d.]+(ML|G|MG|%|L|単位)?', norm(x)) and not re.match(r'^[\d.]+\s', unicodedata.normalize('NFKC', x.strip()))]
        alln = [norm(x) for x in names.split('／')]
        docs.append(dict(raw=raw, names=alln + [re.sub(r'\(.*?\)$', '', x) for x in alln], pid=pm.group(1) if pm else '', date=f'{pm.group(2)}/{pm.group(3)}/{pm.group(4)}' if pm else '', ifs=ifs, comp=comp))
    return docs
FORMS = ['口腔内崩壊錠', 'OD錠', '腸溶錠', '錠', 'カプセル', '細粒', '顆粒', '散', 'シロップ', 'ドライシロップ', '坐剤', '注', '軟膏', 'クリーム', 'ローション', 'テープ', 'パップ', '点眼', '液', '原末']
def nums(s): return set(re.findall(r'\d+(?:\.\d+)?(?:mg|g|%|mL|μg)?', unicodedata.normalize('NFKC', s).replace(',', '')))
def pick_unified(name, unified):
    if not unified: return []
    n = unicodedata.normalize('NFKC', name)
    form = next((f for f in FORMS if f in n), None)
    if form == 'OD錠' or form == '口腔内崩壊錠': form = '口腔内崩壊錠'
    c = [u for u in unified if form and form in unicodedata.normalize('NFKC', u[0]) and (form != '錠' or not re.search('口腔内崩壊|OD|腸溶', unicodedata.normalize('NFKC', u[0])))] or unified
    nn = {x for x in nums(n) if not x.isdigit() or len(x) > 1}
    c2 = [u for u in c if nn and nn <= nums(u[0] + ' ' + u[12])]
    return c2 or c
def kana_if_kanji(s):
    if not s or not re.search(r'[一-鿿々]', s): return ''
    return ''.join(x['kana'] for x in kk.convert(pre_yomi(s)))
if __name__ == '__main__':
    items = json.load(open('mhlw.json'))
    cache, out, hit = {}, [], 0
    for it in items:
        code = it['yj'][:7]
        if code not in cache: cache[code] = parse(code) or []
        nn = norm(it['name']); d = next((d for d in cache[code] if nn in d['names']), None)
        if not d and it['maker']:
            base = re.sub(r'\(.*?\)$', '', nn); mk = norm(it['maker'])[:2]
            cands = [d for d in cache[code] if base in d['names']]
            d = next((d for d in cands if mk in norm(d['comp'])), cands[0] if len(cands) == 1 else None)
        if d and d['pid']: hit += 1
        name = unicodedata.normalize('NFKC', it['name']).replace('　', ' ')
        gen = unicodedata.normalize('NFKC', it['gen'] or '')
        maker = unicodedata.normalize('NFKC', it['maker'] or '')
        kind = 1 if it['sen'] else 2 if it['ge'] else 0
        keika = str(it['keika'])[:10] if it['keika'] else ''
        yomi = '|'.join(x for x in (kana_if_kanji(name), kana_if_kanji(maker), kana_if_kanji(gen)) if x)
        out.append([name, gen, maker, d['pid'] if d else '', d['date'] if d else '', d['ifs'] if d else [], code, yomi, kind, it['price'], keika, '', unicodedata.normalize('NFKC', it['spec'] or '')])
    # PMDA にあるが厚労省リストに個別名がない製品（統一名収載など）を追加
    seen = {(norm(x[0])) for x in out}
    extra = 0
    for code, docs in cache.items():
        unified = [x for x in out if x[6] == code and not x[2]]
        for d in docs:
            parts = [x.strip() for x in re.split(r'(?:製造販売元|製造販売|販売元|発売元|提携|販売|製造元)[／/]', d['comp']) if x.strip()]
            comp = re.sub(r'株式会社|\s', '', parts[0]) if parts else ''
            for raw in d['raw']:
                if norm(raw) in seen: continue
                seen.add(norm(raw)); extra += 1
                name = unicodedata.normalize('NFKC', raw)
                gen = unified[0][1] if unified else next((x[1] for x in out if x[6] == code), '')
                best = pick_unified(name, unified)
                price = best[0][9] if len(best) == 1 else None
                note = ('統一名「' + '」「'.join(sorted({u[0] + ('（' + u[12] + '）' if len(best) == 1 and u[12] else '') for u in best})[:3]) + '」で薬価収載') if best else '厚労省リストに個別の品名なし'
                yomi = '|'.join(x for x in (kana_if_kanji(name), kana_if_kanji(comp)) if x)
                out.append([name, gen, comp, d['pid'], d['date'], d['ifs'], code, yomi, 0, price, '', note, ''])
    print('extra from PMDA', extra)
    out = [x[:12] for x in out]
    out.sort(key=lambda x: x[0])
    json.dump({'date': sys.argv[1], 'items': out}, open('pmda_all.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'items, direct pdf', hit, 'codes parsed', sum(1 for v in cache.values() if v))
