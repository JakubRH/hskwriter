"""Generate static, indexable subpages next to the main app.

Usage: python3 -I build_pages.py <merged.json> <cats.json> <data_dir> <out_dir> [site_url] [goatcounter_code]

Writes:
  hsk1/ ... hsk6/, hsk7-9/           word list per level
  hsk1-3/ and hsk1-3/<category>/     thematic categories of the elementary band
  characters/ and char/<c>/          one page per character (3,088)
  handwriting/ and handwriting/<lv>/ official handwriting character lists
  assets/pages.css, sitemap.xml, robots.txt, 404.html, .nojekyll
"""
import csv, html, json, os, re, sys, collections, urllib.parse, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from categories import CATEGORIES

merged_path, cats_path, data_dir, out = sys.argv[1:5]
SITE = (sys.argv[5] if len(sys.argv) > 5 else 'https://hskwriter.com').rstrip('/')
GC_CODE = sys.argv[6] if len(sys.argv) > 6 else 'hskwriter'
TODAY = datetime.date.today().isoformat()

merged = json.load(open(merged_path, encoding='utf-8'))
cats = json.load(open(cats_path, encoding='utf-8'))
E = merged['entries']
HW = merged['handwriting']
CAT_NAMES = list(CATEGORIES)

LV_ORDER = ['1', '2', '3', '4', '5', '6', '7-9']
LV_LABEL = {l: ('HSK 7–9' if l == '7-9' else f'HSK {l}') for l in LV_ORDER}
LV_SLUG = {l: ('hsk7-9' if l == '7-9' else f'hsk{l}') for l in LV_ORDER}
APP_SET = {l: ('hsk7' if l == '7-9' else f'hsk{l}') for l in LV_ORDER}
HW_SLUG = {'2': 'hsk1-2', '3': 'hsk3', '4': 'hsk4', '5': 'hsk5', '6': 'hsk6', '7-9': 'hsk7-9'}
HW_LABEL = {'2': 'HSK 1–2', '3': 'HSK 3', '4': 'HSK 4', '5': 'HSK 5', '6': 'HSK 6', '7-9': 'HSK 7–9'}
HW_APP = {'2': 'hw2', '3': 'hw3', '4': 'hw4', '5': 'hw5', '6': 'hw6', '7-9': 'hw7'}
CUMULATIVE = {'1': 300, '2': 500, '3': 1000, '4': 2000, '5': 3600, '6': 5400, '7-9': 11000}

POS_EN = {'名': 'n.', '动': 'v.', '形': 'adj.', '副': 'adv.', '量': 'mw', '代': 'pron.', '数': 'num.', '介': 'prep.',
          '连': 'conj.', '助': 'part.', '叹': 'interj.', '拟声': 'onom.', '前缀': 'prefix', '后缀': 'suffix', '数量': 'num.+mw'}

esc = html.escape


def slug(cat):
    return re.sub(r'[^a-z0-9]+', '-', cat.split(' (')[0].lower()).strip('-')


def url(path):
    return SITE + urllib.parse.quote(path)


def pos_short(pos):
    main = re.sub(r'（[^）]*）|\([^)]*\)', '', pos)
    parts = [p.strip() for p in main.split('、') if p.strip()]
    return ', '.join(POS_EN.get(p, p) for p in parts) if parts else ('idiom' if pos == '' else '')


def first_sense(defs, n=70):
    if not defs:
        return ''
    s = defs[0]
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'


def gloss_short(defs, n=30):
    if not defs:
        return ''
    g = re.sub(r'\([^)]*\)', '', defs[0])
    g = re.split(r'[;,]', g)[0].strip(' .')
    if not g:
        return ''
    if len(g) > n:
        g = g[:n].rsplit(' ', 1)[0]
        while g.split()[-1] in ('and', 'or', 'of', 'for', 'the', 'a', 'an', 'to', 'in', 'with', 'etc') and len(g.split()) > 1:
            g = g.rsplit(' ', 1)[0]
    return g


def char_links(word):
    return ''.join(f'<a href="/char/{c}/">{esc(c)}</a>' for c in word)


# ---------- character data ----------
official_level = {r['汉字'].strip(): r['级别'].strip().replace('级', '').replace('一', '1').replace('二', '2')
                  .replace('三', '3').replace('四', '4').replace('五', '5').replace('六', '6').replace('七-九', '7-9')
                  for r in csv.DictReader(open(os.path.join(data_dir, 'hsk', '汉字.csv'), encoding='utf-8-sig'))}
official_order = [r['汉字'].strip() for r in csv.DictReader(open(os.path.join(data_dir, 'hsk', '汉字.csv'), encoding='utf-8-sig'))]
hw_level = {h['char']: h['level'] for h in HW}
mmah = {}
for line in open(os.path.join(data_dir, 'makemeahanzi_dictionary.txt'), encoding='utf-8'):
    d = json.loads(line)
    mmah[d['character']] = d


def stroke_count(c):
    f = os.path.join(data_dir, 'hwd', 'package', c + '.json')
    return len(json.load(open(f, encoding='utf-8'))['strokes']) if os.path.exists(f) else None


words_by_char = collections.defaultdict(list)
readings = collections.defaultdict(collections.Counter)
trad_forms = collections.defaultdict(collections.Counter)
for e in E:
    for c in dict.fromkeys(e['word']):
        words_by_char[c].append(e)
    w = 8 - min(7, int(e['level'].split('-')[0]))
    syl = e['spaced'].split()
    if len(syl) == len(e['word']):
        for c, s in zip(e['word'], syl):
            if re.search(r'[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]', s):
                readings[c][s.lower()] += w
    for t in e['trad'].split(' / '):
        if len(t) == len(e['word']):
            for c, tc in zip(e['word'], t):
                trad_forms[c][tc] += w

char_info = {}
for c in official_order:
    own = sorted([e for e in E if e['word'] == c], key=lambda e: e['no'])
    m = mmah.get(c, {})
    if own:
        pinyin = ' / '.join(dict.fromkeys(e['pinyin'] for e in own))
        meaning = list(dict.fromkeys(d for e in own for d in e['defs'][:2]))[:4]
    else:
        rs = [r for r, _ in readings[c].most_common(2)]
        pinyin = ' / '.join(rs or m.get('pinyin', [])[:2])
        meaning = [m['definition']] if m.get('definition') else []
    hwd = next((h for h in HW if h['char'] == c), None)
    if hwd and not own and hwd['defs']:
        meaning = hwd['defs'][:3]
    trads = [t for t, _ in trad_forms[c].most_common() if t != c] if trad_forms[c] else []
    # keep the simplified form itself when it is also used in traditional writing
    if trad_forms[c] and c in trad_forms[c] and trads:
        trads = [c] + trads if trad_forms[c][c] >= max(trad_forms[c].values()) else trads + [c]
    words = sorted(words_by_char[c], key=lambda e: (LV_ORDER.index(e['level']), e['no']))
    char_info[c] = {
        'level': official_level[c], 'hw': hw_level.get(c), 'pinyin': pinyin, 'meaning': meaning,
        'trad': [t for t in trads][:3], 'strokes': stroke_count(c), 'radical': m.get('radical'),
        'decomp': m.get('decomposition'), 'etym': m.get('etymology'), 'words': words,
    }

# ---------- page template ----------
GC = f'<script data-goatcounter="https://{GC_CODE}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
NAV = ('<nav class="top"><a class="brand" href="/">HSK Writer</a>'
       '<a href="/">Practice</a><a href="/hsk1/">Word lists</a><a href="/hsk1-3/">Topics</a>'
       '<a href="/characters/">Characters</a><a href="/handwriting/">Handwriting</a></nav>')
FOOT = ('<footer><p><a href="/">Practice writing</a> · <a href="/hsk1/">HSK word lists</a> · <a href="/hsk1-3/">HSK 1–3 topics</a> · '
        '<a href="/characters/">All characters</a> · <a href="/handwriting/">Handwriting lists</a></p>'
        '<p>Learning Traditional characters? Try <a href="https://tradichinawriter.com">tradichinawriter.com</a></p>'
        '<p class="src">Word list and character levels: HSK 考试大纲 (Center for Language Education and Cooperation, 2025). '
        'Definitions: CC-CEDICT (CC BY-SA 4.0). Character components and etymology: Make Me a Hanzi (LGPL). '
        'Stroke data: Hanzi Writer.</p></footer>')


def page(path, title, desc, body, crumbs, extra=''):
    bc = [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': url(p)} for i, (n, p) in enumerate(crumbs)]
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': bc}, ensure_ascii=False)
    crumb_html = ' › '.join(f'<a href="{p}">{esc(n)}</a>' for n, p in crumbs[:-1]) + (f' › <span>{esc(crumbs[-1][0])}</span>' if crumbs else '')
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url(path)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="HSK Writer">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url(path)}">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/pages.css">
<script type="application/ld+json">{ld}</script>
{GC}
</head>
<body>
{NAV}
<main>
<p class="crumbs">{crumb_html}</p>
{body}
</main>
{FOOT}
{extra}
</body>
</html>
'''
    f = os.path.join(out, path.strip('/'), 'index.html') if path != '/404' else os.path.join(out, '404.html')
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(doc)
    if path != '/404':
        sitemap.append(path)


sitemap = []
HOME = ('Home', '/')


def word_table(entries, show_level=False, show_cat=False):
    head = '<tr><th>#</th><th>Word</th><th>Pinyin</th><th>Type</th><th>Meaning</th><th>Traditional</th>'
    head += ('<th>Level</th>' if show_level else '') + ('<th>Topic</th>' if show_cat else '') + '</tr>'
    rows = []
    for i, e in enumerate(entries, 1):
        trad = e['trad'] if e['trad'] != e['word'] else ''
        cell_lv = f'<td>{LV_LABEL[e["level"]]}</td>' if show_level else ''
        cat = cats.get(str(e['no']))
        cell_cat = (f'<td><a href="/hsk1-3/{slug(cat)}/">{esc(cat.split(" (")[0])}</a></td>' if cat else '<td></td>') if show_cat else ''
        rows.append(f'<tr><td class="n">{i}</td><td class="w">{char_links(e["word"])}</td><td class="py">{esc(e["pinyin"])}</td>'
                    f'<td class="pos">{esc(pos_short(e["pos"]))}</td><td>{esc(first_sense(e["defs"]))}</td>'
                    f'<td class="tr">{esc(trad)}</td>{cell_lv}{cell_cat}</tr>')
    return f'<div class="tbl"><table class="words">{head}{"".join(rows)}</table></div>'


def level_switch(current, prefix='', labels=LV_LABEL, slugs=LV_SLUG, order=LV_ORDER):
    return '<p class="switch">' + ' '.join(
        f'<span>{labels[l]}</span>' if l == current else f'<a href="{prefix}/{slugs[l]}/">{labels[l]}</a>' for l in order) + '</p>'


# ---------- level pages ----------
new_chars = collections.Counter(official_level.values())
hw_counts = collections.Counter(h['level'] for h in HW)
for l in LV_ORDER:
    ents = [e for e in E if e['level'] == l]
    lab = LV_LABEL[l]
    first = l == '1'
    intro = (f'<p>The new HSK 3.0 syllabus (November 2025) lists <b>{len(ents):,} words</b> for {lab}'
             + ('' if first else f', bringing the total up to <b>{CUMULATIVE[l]:,}</b> words from HSK 1 to {lab}')
             + f'. They introduce <b>{new_chars[l]:,} new characters</b>. Exams based on this syllabus run from December 2026.</p>'
             f'<p>Each word comes with pinyin as printed in the syllabus, part of speech, an English meaning and its Traditional form. '
             f'Click any character to see its stroke order animation and practise writing it, or practise the whole list in the writer.</p>')
    btn = f'<p><a class="btn" href="/#set={APP_SET[l]}">✏️ Practise all {lab} words</a>'
    if l != '1':
        cum = {'2': 'upto2', '3': 'upto3', '4': 'upto4', '5': 'upto5', '6': 'upto6'}.get(l)
        if cum:
            btn += f' <a class="btn alt" href="/#set={cum}">HSK 1–{l} together</a>'
    btn += '</p>'
    extra_links = ''
    if l in ('1', '2', '3'):
        extra_links = '<p>Learning by topic? See the <a href="/hsk1-3/">HSK 1–3 vocabulary grouped by topic</a> (food, family, transport, time…).</p>'
    if l in hw_counts:
        extra_links += f'<p>Handwriting: the official list for {HW_LABEL[l]} has {hw_counts[l]} characters, see <a href="/handwriting/{HW_SLUG[l]}/">{HW_LABEL[l]} handwriting characters</a>.</p>'
    body = (f'<h1>{lab} vocabulary list <small>HSK 3.0 · 2025 syllabus</small></h1>{level_switch(l)}{intro}{btn}{extra_links}'
            + word_table(ents, show_cat=l in ('1', '2', '3')))
    title = f'{lab} vocabulary list – {len(ents):,} words with pinyin & stroke order (HSK 3.0, 2025) | HSK Writer'
    desc = (f'Complete {lab} word list from the new HSK 3.0 syllabus (2025): {len(ents):,} words with pinyin, English meaning, '
            f'part of speech and Traditional forms. Practise stroke order for every character.')
    page(f'/{LV_SLUG[l]}/', title, desc, body, [HOME, (f'{lab} words', f'/{LV_SLUG[l]}/')])

# ---------- topic pages (HSK 1-3) ----------
by_cat = collections.defaultdict(list)
for e in E:
    c = cats.get(str(e['no']))
    if c:
        by_cat[c].append(e)
for c in by_cat:
    by_cat[c].sort(key=lambda e: (LV_ORDER.index(e['level']), e['no']))
cards = ''.join(f'<li><a href="/hsk1-3/{slug(c)}/">{esc(c)}</a> <span>{len(by_cat[c])}</span></li>' for c in CAT_NAMES)
body = ('<h1>HSK 1–3 vocabulary by topic <small>初等 · 1,000 words</small></h1>'
        '<p>All 1,000 words of the elementary band (HSK 1, 2 and 3) of the HSK 3.0 syllabus, grouped by topic: everyday themes first, '
        'then grammar groups such as measure words, particles and question words. Each topic page lists the words with pinyin and meaning, '
        'and you can practise every topic in the writer.</p>'
        f'<ul class="cats">{cards}</ul>')
page('/hsk1-3/', 'HSK 1–3 vocabulary by topic – 1,000 words in 42 groups (HSK 3.0) | HSK Writer',
     'HSK 1, 2 and 3 vocabulary (HSK 3.0, 2025 syllabus) grouped into 42 topics: food, family, transport, directions, time, measure words, particles and more.',
     body, [HOME, ('HSK 1–3 topics', '/hsk1-3/')])
for i, c in enumerate(CAT_NAMES):
    ents = by_cat[c]
    en, zh = c.split(' (')[0], c.split(' (')[1].rstrip(')')
    lv_counts = collections.Counter(e['level'] for e in ents)
    split = ', '.join(f'{lv_counts[l]} from {LV_LABEL[l]}' for l in ('1', '2', '3') if lv_counts[l])
    prev_c, next_c = CAT_NAMES[i - 1], CAT_NAMES[(i + 1) % len(CAT_NAMES)]
    body = (f'<h1>{esc(en)} <span class="zh">{esc(zh)}</span> <small>HSK 1–3 vocabulary</small></h1>'
            f'<p>{len(ents)} words on the topic “{esc(en.lower())}” from the HSK 3.0 elementary band ({split}). '
            f'Click a character to see how to write it, or practise the whole group with stroke-order animations and a writing quiz.</p>'
            f'<p><a class="btn" href="/#set=upto3&cat=theme:{i}">✏️ Practise these {len(ents)} words</a></p>'
            + word_table(ents, show_level=True)
            + f'<p class="pn"><a href="/hsk1-3/{slug(prev_c)}/">← {esc(prev_c.split(" (")[0])}</a>'
              f'<a href="/hsk1-3/">All topics</a><a href="/hsk1-3/{slug(next_c)}/">{esc(next_c.split(" (")[0])} →</a></p>')
    title = f'HSK {en} vocabulary ({zh}) – {len(ents)} HSK 1–3 words with pinyin | HSK Writer'
    desc = (f'{len(ents)} HSK 1–3 words about {en.lower()} ({zh}) from the new HSK 3.0 syllabus: '
            f'{"、".join(e["word"] for e in ents[:8])}… with pinyin, meaning and stroke order practice.')
    page(f'/hsk1-3/{slug(c)}/', title, desc, body, [HOME, ('HSK 1–3 topics', '/hsk1-3/'), (en, f'/hsk1-3/{slug(c)}/')])

# ---------- character pages ----------
order_by_level = collections.defaultdict(list)
for c in official_order:
    order_by_level[official_level[c]].append(c)

WRITER_JS = '''<script src="https://cdn.jsdelivr.net/npm/hanzi-writer@latest/dist/hanzi-writer.min.js"></script>
<script>
(function(){
  var box = document.getElementById('writer'), ch = box.dataset.char;
  var size = Math.min(280, window.innerWidth - 60);
  box.style.width = box.style.height = size + 'px';
  var w = HanziWriter.create('writer', ch, {width: size, height: size, padding: 12, showOutline: true,
    strokeColor: '#ffd700', radicalColor: '#ff6666', outlineColor: '#555', drawingColor: '#00ffcc',
    showHintAfterMisses: 2, highlightOnComplete: true, leniency: 0.9, delayBetweenStrokes: 250});
  document.getElementById('b-anim').onclick = function(){ w.cancelQuiz(); w.animateCharacter(); };
  document.getElementById('b-quiz').onclick = function(){ w.quiz(); };
  document.getElementById('b-reset').onclick = function(){ w.cancelQuiz(); w.showCharacter(); };
  setTimeout(function(){ w.animateCharacter(); }, 400);
})();
</script>'''

ETYM_TYPE = {'ideographic': 'Ideographic (meaning from its parts)', 'pictographic': 'Pictographic (a picture of the thing)',
             'pictophonetic': 'Pictophonetic (one part gives meaning, one gives sound)'}

for c in official_order:
    ci = char_info[c]
    lv = ci['level']
    seq = order_by_level[lv]
    k = seq.index(c)
    prev_c, next_c = seq[k - 1], seq[(k + 1) % len(seq)]
    meaning_txt = '; '.join(ci['meaning']) if ci['meaning'] else ''
    facts = [('Pinyin', esc(ci['pinyin'])), ('Meaning', esc(meaning_txt))]
    if ci['trad']:
        facts.append(('Traditional', ' / '.join(f'<span class="big">{esc(t)}</span>' for t in ci['trad'])))
    facts.append(('HSK level', f'<a href="/{LV_SLUG[lv]}/">{LV_LABEL[lv]}</a> (character list)'))
    if ci['hw']:
        facts.append(('Handwriting', f'required from <a href="/handwriting/{HW_SLUG[ci["hw"]]}/">{HW_LABEL[ci["hw"]]}</a>'))
    if ci['strokes']:
        facts.append(('Strokes', str(ci['strokes'])))
    if ci['radical']:
        facts.append(('Radical', f'<span class="big">{esc(ci["radical"])}</span>'))
    if ci['decomp'] and not re.fullmatch(r'[？?]', ci['decomp']):
        parts = [p for p in ci['decomp'] if not ('⿰' <= p <= '⿿') and p not in '？?']
        if parts:
            facts.append(('Components', ' '.join(f'<span class="big">{esc(p)}</span>' for p in parts)))
    et = ci['etym']
    if et:
        t = ETYM_TYPE.get(et.get('type'), et.get('type', '').capitalize())
        hint = et.get('hint') or ''
        if et.get('type') == 'pictophonetic' and et.get('semantic') and et.get('phonetic'):
            hint = f'{et["semantic"]} gives the meaning{(" (" + et["hint"] + ")") if et.get("hint") else ""}, {et["phonetic"]} gives the sound'
        facts.append(('Origin', esc(t) + (f'. {esc(hint)}' if hint else '')))
    fact_rows = ''.join(f'<tr><th>{k_}</th><td>{v}</td></tr>' for k_, v in facts)

    words = ci['words']
    shown = words[:40]
    wrows = ''.join(
        f'<tr><td class="w"><a href="/#w={urllib.parse.quote(e["word"])}" title="Practise {esc(e["word"])}">{esc(e["word"])}</a></td>'
        f'<td class="py">{esc(e["pinyin"])}</td><td>{esc(first_sense(e["defs"], 60))}</td><td>{LV_LABEL[e["level"]]}</td></tr>'
        for e in shown)
    more = f'<p class="note">Showing {len(shown)} of {len(words)} HSK words with {esc(c)}.</p>' if len(words) > len(shown) else ''
    words_html = (f'<h2>HSK words with {esc(c)}</h2><div class="tbl"><table class="words"><tr><th>Word</th><th>Pinyin</th><th>Meaning</th><th>Level</th></tr>'
                  f'{wrows}</table></div>{more}<p class="note">Click a word to practise writing it in the writer.</p>')

    py_first = ci['pinyin'].split(' / ')[0]
    lead = (f'<p class="lead"><b>{esc(c)}</b> ({esc(ci["pinyin"])}) is an {LV_LABEL[lv]} character'
            + (f' meaning “{esc(ci["meaning"][0])}”' if ci['meaning'] else '') + '.'
            + (f' It is written with <b>{ci["strokes"]} strokes</b>' if ci['strokes'] else '')
            + (f' and its radical is {esc(ci["radical"])}' if ci['radical'] and ci['strokes'] else '')
            + ('.' if ci['strokes'] else '')
            + ' Watch the stroke order animation, then press Quiz and write it yourself.</p>')
    body = (f'<h1>How to write {esc(c)} <small>stroke order · {esc(py_first)}</small></h1>{lead}'
            f'<div class="charwrap"><div><div id="writer" class="writer" data-char="{esc(c)}"></div>'
            f'<p class="wbtns"><button id="b-anim">▶ Animate</button><button id="b-quiz">✏️ Quiz</button><button id="b-reset">↺</button></p></div>'
            f'<table class="facts">{fact_rows}</table></div>'
            f'{words_html}'
            f'<p class="pn"><a href="/char/{prev_c}/">← {esc(prev_c)}</a><a href="/characters/#{LV_SLUG[lv]}">All {LV_LABEL[lv]} characters</a>'
            f'<a href="/char/{next_c}/">{esc(next_c)} →</a></p>')
    m_short = gloss_short(ci['meaning'])
    title = f'{c} stroke order – how to write {c} ({py_first}{", " + m_short if m_short else ""}) | {LV_LABEL[lv]} | HSK Writer'
    ex = '、'.join([e['word'] for e in words if e['word'] != c][:6])
    desc = (f'How to write {c} ({ci["pinyin"]}) stroke by stroke: animated stroke order, writing quiz'
            + (f', {ci["strokes"]} strokes' if ci['strokes'] else '')
            + (f', Traditional form {"/".join(ci["trad"])}' if ci['trad'] else '')
            + f'. {LV_LABEL[lv]} character' + (f' used in {ex}' if ex else '') + '.')
    page(f'/char/{c}/', title, desc, body,
         [HOME, ('Characters', '/characters/'), (LV_LABEL[lv], f'/characters/#{LV_SLUG[lv]}'), (c, f'/char/{c}/')], WRITER_JS)

# characters hub
sections = ''
for l in LV_ORDER:
    cs = order_by_level[l]
    grid = ''.join(f'<a href="/char/{c}/" title="{esc(char_info[c]["pinyin"])}">{esc(c)}</a>' for c in cs)
    sections += f'<h2 id="{LV_SLUG[l]}">{LV_LABEL[l]} <small>{len(cs)} new characters</small></h2><div class="grid">{grid}</div>'
body = ('<h1>HSK characters <small>3,088 characters · HSK 3.0</small></h1>'
        '<p>Every character used in the HSK 3.0 vocabulary, ordered by the level at which the official 2025 character list introduces it. '
        'Open a character to see its stroke order animation, pinyin, meaning, Traditional form, components and the HSK words that use it.</p>'
        + sections)
page('/characters/', 'HSK characters list – stroke order for all 3,088 HSK 3.0 characters | HSK Writer',
     'All 3,088 characters of the new HSK 3.0 syllabus by level (HSK 1 to HSK 7–9), each with stroke order animation, pinyin, meaning and HSK words.',
     body, [HOME, ('Characters', '/characters/')])

# ---------- handwriting pages ----------
hw_by = collections.defaultdict(list)
for h in HW:
    hw_by[h['level']].append(h)
cards = ''.join(f'<li><a href="/handwriting/{HW_SLUG[l]}/">{HW_LABEL[l]}</a> <span>{len(hw_by[l])}</span></li>' for l in HW_SLUG)
body = ('<h1>HSK handwriting characters <small>手写汉字 · 1,200 characters</small></h1>'
        '<p>The HSK 3.0 syllabus has a separate, shorter list of characters that learners should be able to write by hand: '
        '1,200 characters in total, starting with 100 characters shared by HSK 1 and HSK 2. Pick a level to see its characters, '
        'or practise them in the writer.</p>'
        f'<ul class="cats">{cards}</ul>')
page('/handwriting/', 'HSK handwriting characters – official 手写汉字 list (1,200 characters) | HSK Writer',
     'The official HSK 3.0 handwriting character list (手写汉字): 1,200 characters from HSK 1–2 to HSK 7–9, with stroke order practice for each.',
     body, [HOME, ('Handwriting', '/handwriting/')])
hw_order = list(HW_SLUG)
for l in hw_order:
    hs = hw_by[l]
    grid = ''.join(f'<a class="hw" href="/char/{h["char"]}/"><b>{esc(h["char"])}</b><span>{esc(h["pinyin"].split(" / ")[0])}</span></a>' for h in hs)
    body = (f'<h1>{HW_LABEL[l]} handwriting characters <small>{len(hs)} characters</small></h1>'
            + level_switch(l, '/handwriting', HW_LABEL, HW_SLUG, hw_order)
            + f'<p>These {len(hs)} characters are on the official HSK 3.0 handwriting list for {HW_LABEL[l]}: the characters you should be able to '
              f'write from memory. Open a character to watch its stroke order, or practise the whole list with the writing quiz.</p>'
            + f'<p><a class="btn" href="/#set={HW_APP[l]}">✏️ Practise all {len(hs)} characters</a></p>'
            + f'<div class="grid hwgrid">{grid}</div>')
    page(f'/handwriting/{HW_SLUG[l]}/', f'{HW_LABEL[l]} handwriting characters – {len(hs)} characters to write by hand (HSK 3.0) | HSK Writer',
         f'The {len(hs)} characters on the official HSK 3.0 handwriting list for {HW_LABEL[l]}: '
         f'{"、".join(h["char"] for h in hs[:12])}… with stroke order animation and writing quiz.',
         body, [HOME, ('Handwriting', '/handwriting/'), (HW_LABEL[l], f'/handwriting/{HW_SLUG[l]}/')])

# ---------- 404, css, sitemap, robots ----------
page('/404', 'Page not found | HSK Writer', 'Page not found.',
     '<h1>Page not found</h1><p>Try the <a href="/">writer</a>, the <a href="/hsk1/">HSK word lists</a> or the <a href="/characters/">character list</a>.</p>',
     [HOME, ('Not found', '/404')])

os.makedirs(os.path.join(out, 'assets'), exist_ok=True)
open(os.path.join(out, 'assets', 'pages.css'), 'w', encoding='utf-8').write('''* { box-sizing: border-box; }
body { font-family: system-ui, sans-serif; background: #111; color: #ddd; margin: 0; line-height: 1.55; }
a { color: #ffd700; text-decoration: none; }
a:hover { text-decoration: underline; }
nav.top { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: center; padding: 12px 20px; background: #1a1a1a; border-bottom: 1px solid #333; }
nav.top a { color: #bbb; font-size: 15px; }
nav.top a.brand { color: #ffd700; font-weight: 700; font-size: 18px; margin-right: 10px; }
main { max-width: 980px; margin: 0 auto; padding: 10px 20px 30px; }
.crumbs { font-size: 13px; color: #777; margin: 6px 0 0; }
.crumbs a { color: #999; }
h1 { color: #ffd700; font-size: 30px; margin: 10px 0 12px; line-height: 1.25; }
h1 small, h2 small { color: #888; font-size: 15px; font-weight: normal; margin-left: 8px; }
h1 .zh { color: #ff8800; }
h2 { color: #ffaa00; font-size: 21px; margin-top: 28px; }
.lead { font-size: 17px; }
.btn { display: inline-block; padding: 10px 18px; margin: 4px 8px 4px 0; border: 2px solid #ffd700; border-radius: 8px; color: #ffd700; }
.btn:hover { background: #ffd700; color: #111; text-decoration: none; }
.btn.alt { border-color: #666; color: #bbb; }
.switch span, .switch a { display: inline-block; padding: 3px 10px; margin: 2px; border-radius: 6px; border: 1px solid #444; font-size: 14px; }
.switch span { background: #ffd700; color: #111; border-color: #ffd700; }
.tbl { overflow-x: auto; }
table.words { border-collapse: collapse; width: 100%; font-size: 15px; }
table.words th { text-align: left; color: #999; font-weight: normal; border-bottom: 1px solid #444; padding: 6px 8px; position: sticky; top: 0; background: #111; }
table.words td { padding: 5px 8px; border-bottom: 1px solid #222; vertical-align: top; }
table.words tr:hover td { background: #1b1b1b; }
td.n { color: #666; width: 3em; }
td.w { font-size: 22px; white-space: nowrap; }
td.w a { color: #ffd700; }
td.py { color: #00ffcc; white-space: nowrap; }
td.pos { color: #66ccff; white-space: nowrap; font-size: 13px; }
td.tr { color: #ff8800; font-size: 18px; white-space: nowrap; }
ul.cats { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 8px; }
ul.cats li { background: #1a1a1a; border: 1px solid #333; border-radius: 8px; padding: 10px 14px; display: flex; justify-content: space-between; }
ul.cats li span { color: #777; }
.grid { display: flex; flex-wrap: wrap; gap: 4px; }
.grid a { display: inline-block; width: 44px; height: 44px; line-height: 44px; text-align: center; font-size: 24px; background: #1a1a1a; border: 1px solid #2c2c2c; border-radius: 6px; }
.grid a:hover { border-color: #ffd700; text-decoration: none; }
.hwgrid a.hw { width: 70px; height: 74px; line-height: 1.2; padding-top: 8px; }
.hwgrid a.hw b { display: block; font-size: 28px; font-weight: normal; }
.hwgrid a.hw span { display: block; font-size: 12px; color: #00ffcc; }
.charwrap { display: flex; flex-wrap: wrap; gap: 24px; align-items: flex-start; margin: 16px 0; }
.writer { border: 3px solid #444; background: #222; border-radius: 12px; }
.wbtns button { padding: 8px 14px; margin: 8px 6px 0 0; font-size: 16px; background: #222; color: #ffd700; border: 2px solid #ffd700; border-radius: 8px; cursor: pointer; }
.wbtns button:hover { background: #ffd700; color: #111; }
table.facts { border-collapse: collapse; flex: 1; min-width: 260px; font-size: 16px; }
table.facts th { text-align: left; color: #999; font-weight: normal; padding: 6px 14px 6px 0; vertical-align: top; white-space: nowrap; }
table.facts td { padding: 6px 0; border-bottom: 1px solid #222; }
.big { font-size: 22px; color: #ff8800; }
.note { color: #888; font-size: 14px; }
.pn { display: flex; justify-content: space-between; gap: 10px; margin-top: 26px; font-size: 18px; }
footer { border-top: 1px solid #333; color: #777; font-size: 13px; text-align: center; padding: 18px 20px 30px; }
footer a { color: #aaa; }
footer .src { color: #555; max-width: 760px; margin: 8px auto 0; }
@media (max-width: 600px) { h1 { font-size: 24px; } td.w { font-size: 19px; } .pn { font-size: 16px; } }
''')

all_paths = ['/'] + sitemap
xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
xml += [f'  <url><loc>{url(p)}</loc><lastmod>{TODAY}</lastmod></url>' for p in all_paths]
xml.append('</urlset>')
open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(xml) + '\n')
open(os.path.join(out, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
open(os.path.join(out, '.nojekyll'), 'w').write('')
open(os.path.join(out, 'CNAME'), 'w').write(urllib.parse.urlparse(SITE).netloc + '\n')

print(f'pages written: {len(sitemap)} (+ home) -> sitemap.xml with {len(all_paths)} URLs')
print('level pages', len(LV_ORDER), '| topic pages', len(CAT_NAMES) + 1, '| char pages', len(official_order) + 1, '| handwriting pages', len(HW_SLUG) + 1)
