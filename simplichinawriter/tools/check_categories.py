"""Resolve category tokens against HSK 1-3 entries; report unknown, duplicate and missing words."""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from categories import CATEGORIES

merged = json.load(open(sys.argv[1], encoding='utf-8'))
E = [e for e in merged['entries'] if e['level'] in ('1', '2', '3')]
by_raw = collections.defaultdict(list)
for e in E:
    by_raw[e['raw']].append(e)

assign, problems = {}, []
for cat, blob in CATEGORIES.items():
    for tok in blob.split():
        if ':' in tok:
            w, p = tok.split(':')
            hits = [e for e in by_raw.get(w, []) if e['pinyin'] == p]
        else:
            hits = by_raw.get(tok, [])
            if len(hits) > 1:
                problems.append(f'ambiguous {tok} in {cat}'); continue
        if not hits:
            problems.append(f'unknown {tok} in {cat}'); continue
        no = hits[0]['no']
        if no in assign:
            problems.append(f'duplicate {tok}: {assign[no]} / {cat}')
        assign[no] = cat

missing = [f"{e['raw']}:{e['pinyin']}" for e in E if e['no'] not in assign]
print('\n'.join(problems))
print('assigned', len(assign), 'of', len(E))
print('missing', len(missing), ' '.join(missing))
c = collections.Counter(assign.values())
for cat in CATEGORIES:
    print(f'{c[cat]:4d}  {cat}')
if len(sys.argv) > 2:
    json.dump({str(k): v for k, v in assign.items()}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
