# 厚労省「薬価基準収載品目リスト」(内用・注射・外用・歯科の Excel) を mhlw.json / codes.txt に変換する
# 使い方: python3 mhlw_to_json.py tp*_01.xlsx tp*_02.xlsx tp*_03.xlsx tp*_04.xlsx
import openpyxl, json, sys
items = []
for f in sys.argv[1:]:
    ws = openpyxl.load_workbook(f, read_only=True).active
    for r in list(ws.iter_rows(values_only=True))[1:]:
        if not r[1]: continue
        items.append(dict(kb=r[0], yj=r[1], gen=r[2], spec=r[3], name=r[7], maker=r[8], ge=r[9], sen=r[10], price=r[12], keika=r[13]))
json.dump(items, open('mhlw.json', 'w'), ensure_ascii=False, default=str)
open('codes.txt', 'w').write('\n'.join(sorted({i['yj'][:7] for i in items})) + '\n')
print(len(items), 'items')
