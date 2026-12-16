"""Merge the official HSK 3.0 (2025 syllabus) vocabulary with CC-CEDICT data.

Usage: python3 -I build_data.py <data_dir> <out.json>

Sources inside <data_dir>:
  hsk/词汇.csv, hsk/手写汉字.csv               official syllabus (ofou/hsk mirror)
  hsk-3-vocabulary/hsk-3.0-vocabulary.json     curated CC-CEDICT senses (bezlant)
  complete-hsk-vocabulary/complete.json        full CC-CEDICT forms (drkameleon)
  makemeahanzi_dictionary.txt                  single-character fallback
  hwd/package/                                 hanzi-writer stroke data (coverage check)
"""
import csv, json, os, re, sys, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from overrides import TRAD, TRAD_RAW, DEFS, HW_DEFS

data_dir, out_path = sys.argv[1], sys.argv[2]
P = lambda *a: os.path.join(data_dir, *a)

LEVELS = {'一级': '1', '二级': '2', '三级': '3', '四级': '4', '五级': '5', '六级': '6', '七-九级': '7-9'}

POS_EN = {
    '名': 'n.', '动': 'v.', '形': 'adj.', '副': 'adv.', '量': 'mw', '代': 'pron.', '数': 'num.',
    '介': 'prep.', '连': 'conj.', '助': 'part.', '叹': 'interj.', '拟声': 'onom.', '前缀': 'prefix',
    '后缀': 'suffix', '数量': 'num.+mw',
}


def strip_tones(p):
    p = unicodedata.normalize('NFD', p)
    p = ''.join(c for c in p if unicodedata.category(c) != 'Mn')
    return re.sub(r"[\s'’·\-/]", '', p.lower()).replace('v', 'u')


def norm(p):
    return re.sub(r"[\s'’·\-]", '', unicodedata.normalize('NFC', p.lower()))


def is_junk(meanings):
    """Forms that are only surnames / variant pointers are useless for learners."""
    return all(re.match(r'^(surname|(old |unofficial |archaic )?variant of|used in|see )', m) for m in meanings)


# ---------- load sources ----------
rows = list(csv.DictReader(open(P('hsk', '词汇.csv'), encoding='utf-8-sig')))
hand = list(csv.DictReader(open(P('hsk', '手写汉字.csv'), encoding='utf-8-sig')))
drk = json.load(open(P('complete-hsk-vocabulary', 'complete.json'), encoding='utf-8'))
bez = json.load(open(P('hsk-3-vocabulary', 'hsk-3.0-vocabulary.json'), encoding='utf-8'))
mmah = {}
for line in open(P('makemeahanzi_dictionary.txt'), encoding='utf-8'):
    d = json.loads(line)
    mmah[d['character']] = d
stroke_chars = {f[:-5] for f in os.listdir(P('hwd', 'package')) if f.endswith('.json') and len(f) == 6}

drk_forms = collections.defaultdict(list)          # simplified -> [(entry, form)]
for e in drk:
    for f in e['forms']:
        drk_forms[e['simplified']].append((e, f))
bez_by = collections.defaultdict(list)
for e in bez:
    bez_by[e['simplified']].append(e)

try:
    import opencc
    s2t = opencc.OpenCC('s2t')
    s2tw = opencc.OpenCC('s2tw')
except Exception:  # pragma: no cover
    s2t = s2tw = None


def pick_drk(word, pinyin):
    cands = [(e, f) for e, f in drk_forms.get(word, []) if not is_junk(f['meanings'])]
    if not cands:
        return None, 'none'
    readings = [p.strip() for p in pinyin.split('/')]
    # among same-reading forms prefer the one OpenCC agrees with, and avoid rare variants
    oc = {s2t.convert(word), s2tw.convert(word)} if s2t else set()
    rank = lambda f: (f['traditional'] not in oc, any('variant' in m for m in f['meanings']))
    for r in readings:                                 # exact reading
        hits = [f for e, f in cands if norm(f['transcriptions']['pinyin']) == norm(r)]
        if hits:
            return sorted(hits, key=rank)[0], 'exact'
    for r in readings:                                 # toneless (yī/yí sandhi, neutral tones)
        hits = [f for e, f in cands if strip_tones(f['transcriptions']['pinyin']) == strip_tones(r)]
        if hits:
            return sorted(hits, key=rank)[0], 'toneless'
    return cands[0][1], 'word-only'


def pick_bez(word, pinyin):
    cands = bez_by.get(word, [])
    readings = [p.strip() for p in pinyin.split('/')]
    for r in readings:
        for e in cands:
            if norm(e['pinyin']) == norm(r):
                return e, 'exact'
    for r in readings:
        for e in cands:
            if strip_tones(e['pinyin']) == strip_tones(r):
                return e, 'toneless'
    return None, 'none'


stats = collections.Counter()
entries = []
for r in rows:
    raw = r['词语'].strip()
    word = re.sub(r'\d+$', '', raw)
    lv_raw = r['级别'].strip()
    lv_all = [LEVELS[x] for x in re.findall(r'[一二三四五六]级|七-九级', lv_raw)]
    level = lv_all[0]
    pinyin = r['拼音'].strip()
    pos_raw = r['词性'].strip()

    df, how_d = pick_drk(word, pinyin)
    be, how_b = pick_bez(word, pinyin)
    stats['drk_' + how_d] += 1
    stats['bez_' + how_b] += 1

    exact_d = df is not None and how_d == 'exact'
    exact_b = be is not None and how_b == 'exact'
    # bez stores one reading per word: a toneless hit is only trusted when drk has no
    # exact form with a different tone (得 dé vs de, 干 gān vs gàn)
    if be is not None and how_b == 'toneless' and exact_d and norm(df['transcriptions']['pinyin']) != norm(be['pinyin']):
        be, how_b = None, 'rejected'
        stats['bez_rejected'] += 1

    # a hand-checked traditional form also decides which CC-CEDICT form supplies meanings
    want = TRAD_RAW.get(raw) or TRAD.get((word, pinyin))
    if want:
        tset = set(want.split(' / '))
        alt = [f for e, f in drk_forms.get(word, []) if f['traditional'] in tset and not is_junk(f['meanings'])
               and strip_tones(f['transcriptions']['pinyin']) in {strip_tones(p) for p in pinyin.split('/')}]
        if alt:
            alt.sort(key=lambda f: (norm(f['transcriptions']['pinyin']) != norm(pinyin), f['traditional'] != want.split(' / ')[0]))
            df, how_d = alt[0], 'exact'
            exact_d = True
            if be is not None and be['traditional'] not in tset:
                be, how_b, exact_b = None, 'rejected', False

    # traditional form
    if raw in TRAD_RAW:
        trad = TRAD_RAW[raw]
    elif (word, pinyin) in TRAD:
        trad = TRAD[(word, pinyin)]
    elif exact_d or (df is not None and how_d == 'toneless' and not exact_b):
        trad = df['traditional']
    elif be is not None:
        trad = be['traditional']
    elif df is not None:
        trad = df['traditional']
    else:
        trad = s2t.convert(word) if s2t else word
        stats['trad_opencc'] += 1
    if trad and len(trad.split(' / ')[0]) != len(word):
        trad = s2t.convert(word) if s2t else word

    # definitions
    if raw in DEFS:
        defs = DEFS[raw]; src = 'manual'
    elif (word, pinyin) in DEFS:
        defs = DEFS[(word, pinyin)]; src = 'manual'
    elif exact_b:
        defs = be['definitions']; src = 'bez'
    elif exact_d:
        defs = df['meanings']; src = 'drk'
    elif be is not None:
        defs = be['definitions']; src = 'bez~'
    elif df is not None:
        defs = df['meanings']; src = 'drk~'
    else:
        defs = []; src = 'none'
    stats['defs_' + src] += 1
    defs = [re.sub(r'\s*\(?\b(Taiwan pr\.|also pr\.)\s*\[[^\]]*\]\)?', '', d).strip(' ,;') for d in defs]
    defs = [d for d in defs if d]
    cls = df['classifiers'] if (df is not None and how_d in ('exact', 'toneless')) else []
    spaced = be['pinyin'] if be is not None else (df['transcriptions']['pinyin'] if df is not None and how_d != 'word-only' else '')

    entries.append({
        'no': int(r['No.']), 'raw': raw, 'word': word, 'level': level, 'levels': lv_all,
        'pinyin': pinyin, 'pos': pos_raw, 'trad': trad or word, 'defs': defs, 'cls': cls, 'spaced': spaced,
    })

# ---------- handwriting characters ----------
words_by_char = collections.defaultdict(list)
char_readings = collections.defaultdict(collections.Counter)
for e in entries:
    for ch in e['word']:
        words_by_char[ch].append(e)
    syl = e['spaced'].split()
    if len(syl) == len(e['word']):
        w = 8 - min(7, int(e['level'].split('-')[0]))      # lower level = stronger vote
        for ch, sy in zip(e['word'], syl):
            char_readings[ch][sy.lower()] += w

hw = []
for r in hand:
    ch = r['汉字'].strip()
    lv = LEVELS[r['级别'].strip()]
    own = sorted([e for e in entries if e['word'] == ch], key=lambda e: e['no'])
    if own:
        pys = list(dict.fromkeys(e['pinyin'] for e in own))
        trad = ' / '.join(dict.fromkeys(e['trad'] for e in own))
        defs = list(dict.fromkeys(d for e in own for d in e['defs'][:3]))
        src = 'vocab'
    else:
        cands = [f for e, f in drk_forms.get(ch, []) if not is_junk(f['meanings'])]
        m = mmah.get(ch, {})
        if char_readings[ch]:
            ranked = [p for p, _ in char_readings[ch].most_common() if re.fullmatch(r"[a-zü]*[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ][a-zü]*", p)]
            pys = ranked[:2] or ([cands[0]['transcriptions']['pinyin']] if cands else m.get('pinyin', [])[:1]) or [p for p, _ in char_readings[ch].most_common(1)]
        elif cands:
            pys = [cands[0]['transcriptions']['pinyin']]
        else:
            pys = m.get('pinyin', [])[:2]
        if cands and not re.match(r'^(surname|abbr)', cands[0]['meanings'][0]):
            trad = cands[0]['traditional']; defs = cands[0]['meanings'][:4]; src = 'cedict'
        elif cands and m.get('definition'):
            trad = cands[0]['traditional']; defs = [m['definition']]; src = 'mmah'
        else:
            trad = s2t.convert(ch) if s2t else ch
            defs = [m['definition']] if m.get('definition') else []
            src = 'mmah'
    if ch in HW_DEFS:
        defs = HW_DEFS[ch]
    examples = []
    for e in sorted(words_by_char[ch], key=lambda e: e['no']):
        if e['word'] != ch and e['word'] not in examples:
            examples.append(e['word'])
        if len(examples) >= 6:
            break
    stats['hw_' + src] += 1
    hw.append({'char': ch, 'level': lv, 'pinyin': ' / '.join(pys), 'trad': trad, 'defs': defs, 'examples': examples})

all_chars = {ch for e in entries for ch in e['word']} | {h['char'] for h in hw}
missing_strokes = sorted(c for c in all_chars if c not in stroke_chars)

json.dump({'entries': entries, 'handwriting': hw, 'missing_strokes': missing_strokes},
          open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

print(dict(stats))
print('entries', len(entries), 'handwriting', len(hw))
print('levels', collections.Counter(e['level'] for e in entries))
print('hw levels', collections.Counter(h['level'] for h in hw))
print('chars without stroke data:', len(missing_strokes), ''.join(missing_strokes))
print('entries without defs:', [(e['word'], e['pinyin']) for e in entries if not e['defs']][:40])
print('pos values unknown:', sorted({p.strip() for e in entries for p in re.split(r'[、（）()]', e['pos']) if p.strip() and p.strip() not in POS_EN}))
