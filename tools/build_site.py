"""Generate the Simplified Chinese writer site.

Usage: python3 -I build_site.py <merged.json> <cats.json> <hanzi-writer-data dir> <out_dir> [goatcounter_code]
"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from categories import CATEGORIES

merged_path, cats_path, hwd_dir, out_dir = sys.argv[1:5]
SITE = 'https://hskwriter.com'
GC_CODE = sys.argv[5] if len(sys.argv) > 5 else 'hskwriter'   # GoatCounter site code
os.makedirs(out_dir, exist_ok=True)
merged = json.load(open(merged_path, encoding='utf-8'))
cats = json.load(open(cats_path, encoding='utf-8'))
CAT_NAMES = list(CATEGORIES)
LV = {'1': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7-9': 7}

vocab = []
for e in merged['entries']:
    trad = e['trad'] if e['trad'] != e['word'] else ''
    cat = cats.get(str(e['no']))
    vocab.append([
        e['word'], LV[e['level']], ''.join(str(LV[x]) for x in e['levels'][1:]), e['pinyin'], trad,
        e['pos'], '|'.join(e['defs']), ' '.join(e['cls']), CAT_NAMES.index(cat) if cat else -1,
    ])

hw = []
for h in merged['handwriting']:
    trad = h['trad'] if h['trad'] != h['char'] else ''
    hw.append([h['char'], LV[h['level']], h['pinyin'], trad, '|'.join(h['defs']), ' '.join(h['examples'])])

js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>HSK Writer – Chinese stroke order practice for all 11,000 HSK 3.0 words | 简体字练习</title>
  <meta name="description" content="Free online tool to practice writing Simplified Chinese characters with stroke order animations, pinyin and English definitions. 简体字笔顺练习。Covers the full new HSK 3.0 vocabulary (2025 syllabus, levels 1–9, 11,000 words), the official handwriting character list and thematic word groups for HSK 1–3.">
  <link rel="canonical" href="__SITE__/">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="HSK Writer">
  <meta property="og:title" content="HSK Writer – practise writing every HSK 3.0 word">
  <meta property="og:description" content="Free stroke order animations and writing quiz for all 11,000 words of the new HSK 3.0 syllabus (2025), the official handwriting list and HSK 1–3 vocabulary by topic.">
  <meta property="og:url" content="__SITE__/">
  <link rel="icon" type="image/x-icon" href="favicon.ico">
  <link rel="icon" type="image/svg+xml" href="favicon.svg">
  <link rel="apple-touch-icon" href="apple-touch-icon.png">
  <script data-goatcounter="https://__GC_CODE__.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/hanzi-writer@latest/dist/hanzi-writer.min.js"></script>
  <style>
    * { box-sizing: border-box; }
    body { font-family: system-ui; background: #111; color: #ddd; text-align: center; padding: 20px; margin: 0; }
    h1 { color: #ffd700; margin-bottom: 4px; }
    .subtitle { color: #888; font-size: 15px; margin-bottom: 20px; }
    .subtitle a { color: #aaa; }
    nav.top { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: center; justify-content: center; padding: 0 0 10px; margin: -6px 0 12px; border-bottom: 1px solid #333; font-size: 15px; }
    nav.top a { color: #bbb; text-decoration: none; }
    nav.top a:hover { color: #ffd700; }
    nav.top a.brand { color: #ffd700; font-weight: 700; font-size: 18px; }
    #browse { max-width: 760px; margin: 30px auto 0; font-size: 16px; line-height: 2; color: #888; }
    #browse a { color: #ffd700; text-decoration: none; margin: 0 4px; }
    #browse a:hover { text-decoration: underline; }

    #writers-container {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 16px;
      margin: 20px auto;
      max-width: 960px;
    }
    .writer-wrap { display: flex; flex-direction: column; align-items: center; }
    .writer-box {
      border: 3px solid #444; background: #222;
      border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }
    .writer-box.nodata { display: flex; align-items: center; justify-content: center; color: #777; font-size: 15px; }
    .writer-char-label { font-size: 22px; color: #888; margin-top: 6px; }

    button { padding: 14px 24px; margin: 6px; font-size: 18px; background: #222; color: #ffd700; border: 2px solid #ffd700; border-radius: 8px; cursor: pointer; transition: background .15s, color .15s; }
    button:hover { background: #ffd700; color: #111; }
    select { padding: 12px 20px; font-size: 18px; background: #222; color: #ffd700; border: 2px solid #ffd700; border-radius: 8px; margin: 10px; max-width: calc(100vw - 60px); }
    optgroup { color: #888; font-style: normal; }
    optgroup option { color: #ffd700; }

    #info { font-size: 22px; margin: 16px auto; line-height: 1.4; max-width: 700px; }
    .char-display { font-size: 80px; color: #ffd700; margin: 6px 0; }
    .trad    { font-size: 20px; color: #ff8800; margin-bottom: 4px; }
    .trad span { font-size: 15px; color: #a65a00; margin-right: 6px; }
    .pinyin  { font-size: 28px; color: #00ffcc; }
    .pos     { font-size: 16px; color: #66ccff; margin-top: 4px; }
    .level   { font-size: 16px; color: #ffaa00; }
    #speak { padding: 4px 12px; font-size: 18px; margin: 0 0 0 10px; vertical-align: middle; border-width: 1px; }

    #quiz-controls { margin: 10px 0; display: none; }
    #quiz-controls button { background: #440044; border-color: #cc44cc; color: #ff88ff; }
    #quiz-controls button:hover { background: #cc44cc; color: #111; }

    #meaning-box { font-size: 19px; color: #ccc; text-align: left; max-width: 650px; margin: 18px auto; line-height: 1.6; }
    #meaning-box ol { margin: 0; padding-left: 1.4em; }
    #meaning-box .extra { color: #999; font-size: 17px; margin-top: 8px; }
    #meaning-box .extra b { color: #ffd700; font-weight: normal; }
  </style>
</head>
<body>
  <nav class="top"><a class="brand" href="/">HSK Writer</a><a href="/hsk1/">Word lists</a><a href="/hsk1-3/">Topics</a><a href="/characters/">Characters</a><a href="/radicals/">Radicals</a><a href="/handwriting/">Handwriting</a><a href="/worksheets/">Worksheets</a><a href="/myths/">Myths</a></nav>
  <h1>Simplified Chinese Character Writer</h1>
  <p class="subtitle">Practice stroke order for __NWORDS__ HSK 3.0 words &amp; __NHW__ handwriting characters &nbsp;|&nbsp; 简体字笔顺练习<br>
  Learning Traditional characters? Try <a href="https://tradichinawriter.com">tradichinawriter.com</a></p>

  <div style="margin:15px 0;">
    <label for="setFilter">Set: </label>
    <select id="setFilter" onchange="applyFilter(true)"></select>
    <span id="categoryFilterWrap" style="display:none;">
      <label for="categoryFilter" id="categoryLabel">Category: </label>
      <select id="categoryFilter" onchange="applyFilter(false)"></select>
    </span>
  </div>

  <div id="info"></div>

  <div class="buttons">
    <button onclick="previous()">← Prev</button>
    <button onclick="next()">Next →</button>
    <button onclick="randomEntry()">🎲 Random</button>
    <button onclick="startQuiz()">✏️ Quiz</button>
  </div>

  <div id="quiz-controls">
    <button onclick="stopQuiz()">⏹ Stop quiz</button>
  </div>

  <div id="writers-container"></div>
  <div id="meaning-box"></div>

  <div id="browse">
    Word lists: <a href="/hsk1/">HSK 1</a><a href="/hsk2/">HSK 2</a><a href="/hsk3/">HSK 3</a><a href="/hsk4/">HSK 4</a><a href="/hsk5/">HSK 5</a><a href="/hsk6/">HSK 6</a><a href="/hsk7-9/">HSK 7–9</a><br>
    <a href="/hsk1-3/">HSK 1–3 by topic</a> · <a href="/characters/">All 3,088 characters</a> · <a href="/handwriting/">Handwriting lists (手写汉字)</a><br>
    <a href="/radicals/">Radicals (部首)</a> · <a href="/worksheets/">Printable worksheets</a> · <a href="/myths/">Chinese myths in easy Chinese 🐉</a>
  </div>

  <script>
  // VOCAB: [word, level(1-6, 7 = HSK 7-9), also listed at, pinyin, traditional (if different), part of speech, senses "|"-separated, measure words, category index]
  const VOCAB = __VOCAB__;
  // HANDWRITING: [char, level, pinyin, traditional (if different), meanings "|"-separated, example words]
  const HANDWRITING = __HW__;
  const CATEGORIES = __CATS__;

  const LEVEL_NAME = l => l === 7 ? "HSK 7–9" : "HSK " + l;
  const POS_EN = { "名": "n.", "动": "v.", "形": "adj.", "副": "adv.", "量": "measure word", "代": "pron.", "数": "num.",
    "介": "prep.", "连": "conj.", "助": "particle", "叹": "interj.", "拟声": "onomatopoeia", "前缀": "prefix", "后缀": "suffix", "数量": "num. + measure word" };
  const POS_GROUPS = [
    ["Nouns (名词)", ["名"]], ["Verbs (动词)", ["动"]], ["Adjectives (形容词)", ["形"]], ["Adverbs (副词)", ["副"]],
    ["Measure words (量词)", ["量", "数量"]], ["Numbers (数词)", ["数"]], ["Pronouns (代词)", ["代"]],
    ["Prepositions & conjunctions (介词 · 连词)", ["介", "连"]], ["Particles & interjections (助词 · 叹词)", ["助", "叹", "拟声"]],
    ["Prefixes & suffixes (词缀)", ["前缀", "后缀"]], ["Idioms & set phrases (成语 · 固定短语)", [""]],
  ];
  function posGroup(pos) {
    const first = pos.split(/[、（）()]/).map(s => s.trim()).filter(Boolean)[0] || "";
    const i = POS_GROUPS.findIndex(g => g[1].includes(first));
    return i < 0 ? POS_GROUPS.length - 1 : i;
  }

  const SETS = [
    { id: "all", label: "All HSK words (1–9)", kind: "vocab", levels: [1, 2, 3, 4, 5, 6, 7] },
    { group: "HSK 3.0 vocabulary · 2025 syllabus" },
    ...[1, 2, 3, 4, 5, 6, 7].map(l => ({ id: "hsk" + l, label: LEVEL_NAME(l) + (l === 7 ? " (高等)" : ""), kind: "vocab", levels: [l] })),
    { group: "Cumulative · everything up to the exam level" },
    { id: "upto2", label: "HSK 1–2", kind: "vocab", levels: [1, 2] },
    { id: "upto3", label: "HSK 1–3 (初等, elementary)", kind: "vocab", levels: [1, 2, 3] },
    { id: "upto4", label: "HSK 1–4", kind: "vocab", levels: [1, 2, 3, 4] },
    { id: "upto5", label: "HSK 1–5", kind: "vocab", levels: [1, 2, 3, 4, 5] },
    { id: "upto6", label: "HSK 1–6 (初等 + 中等)", kind: "vocab", levels: [1, 2, 3, 4, 5, 6] },
    { group: "✍️ Handwriting characters · 手写汉字 (official list)" },
    { id: "hw2", label: "Handwriting HSK 1–2", kind: "hw", levels: [2] },
    ...[3, 4, 5, 6, 7].map(l => ({ id: "hw" + l, label: "Handwriting " + LEVEL_NAME(l), kind: "hw", levels: [l] })),
    { id: "hwall", label: "Handwriting · all levels", kind: "hw", levels: [2, 3, 4, 5, 6, 7] },
  ];

  function isCJK(ch) {
    const cp = ch.codePointAt(0);
    return (cp >= 0x4E00 && cp <= 0x9FFF) || (cp >= 0x3400 && cp <= 0x4DBF) || (cp >= 0x20000 && cp <= 0x2A6DF)
        || (cp >= 0xF900 && cp <= 0xFAFF) || (cp >= 0x2F800 && cp <= 0x2FA1F);
  }

  const vocabEntries = VOCAB.map(r => ({
    kind: "vocab", word: r[0], level: r[1], also: [...r[2]].map(Number), pinyin: r[3], trad: r[4], pos: r[5],
    defs: r[6] ? r[6].split("|") : [], cls: r[7], cat: r[8], posGroup: posGroup(r[5]), chars: [...r[0]].filter(isCJK),
  }));
  const hwEntries = HANDWRITING.map(r => ({
    kind: "hw", word: r[0], level: r[1], pinyin: r[2], trad: r[3], defs: r[4] ? r[4].split("|") : [],
    examples: r[5] ? r[5].split(" ") : [], chars: [r[0]],
  }));

  let writers = [];
  let filteredEntries = [];
  let currentIndex = 0;
  let quizActive = false;
  let quizCharIndex = 0;
  let catMode = null;   // "theme" | "pos" | null

  function setById(id) { return SETS.find(s => s.id === id) || SETS[0]; }
  function entriesOf(set) {
    const pool = set.kind === "hw" ? hwEntries : vocabEntries;
    return pool.filter(e => set.levels.includes(e.level));
  }

  // Populate the set selector with counts
  (function buildSetSelect() {
    const sel = document.getElementById("setFilter");
    let parent = sel;
    SETS.forEach(s => {
      if (s.group) { parent = document.createElement("optgroup"); parent.label = s.group; sel.appendChild(parent); return; }
      const opt = document.createElement("option");
      opt.value = s.id;
      opt.textContent = `${s.label} (${entriesOf(s).length})`;
      parent.appendChild(opt);
    });
  })();

  function populateCategoryFilter(set, keep) {
    const wrap = document.getElementById("categoryFilterWrap");
    const sel = document.getElementById("categoryFilter");
    const base = entriesOf(set);
    if (set.kind !== "vocab") { wrap.style.display = "none"; catMode = null; return base; }
    catMode = set.levels.every(l => l <= 3) ? "theme" : "pos";
    document.getElementById("categoryLabel").textContent = catMode === "theme" ? "Category: " : "Part of speech: ";
    const names = catMode === "theme" ? CATEGORIES : POS_GROUPS.map(g => g[0]);
    const counts = new Array(names.length).fill(0);
    base.forEach(e => { const k = catMode === "theme" ? e.cat : e.posGroup; if (k >= 0) counts[k]++; });
    const prev = keep ? sel.value : "All";
    sel.innerHTML = `<option value="All">${catMode === "theme" ? "All categories" : "All parts of speech"} (${base.length})</option>`;
    names.forEach((n, i) => {
      if (!counts[i]) return;
      const opt = document.createElement("option");
      opt.value = catMode + ":" + i;
      opt.textContent = `${n} (${counts[i]})`;
      sel.appendChild(opt);
    });
    sel.value = [...sel.options].some(o => o.value === prev) ? prev : "All";
    wrap.style.display = "inline";
    return base;
  }

  function applyFilter(setChanged, startIndex) {
    const set = setById(document.getElementById("setFilter").value);
    let entries = populateCategoryFilter(set, !setChanged);
    const cv = document.getElementById("categoryFilter").value;
    if (catMode && cv && cv !== "All") {
      const [mode, idx] = cv.split(":");
      entries = entries.filter(e => (mode === "theme" ? e.cat : e.posGroup) === Number(idx));
    }
    filteredEntries = entries;
    currentIndex = Math.min(startIndex || 0, Math.max(0, entries.length - 1));
    if (filteredEntries.length) showCurrent();
  }

  function saveState() {
    const p = new URLSearchParams();
    p.set("set", document.getElementById("setFilter").value);
    const cv = document.getElementById("categoryFilter").value;
    if (catMode && cv && cv !== "All") p.set("cat", cv);
    p.set("i", currentIndex + 1);
    history.replaceState(null, "", "#" + p.toString());
  }

  function destroyWriters() {
    writers.forEach(w => { try { w.cancelQuiz(); } catch (e) {} });
    writers = [];
    document.getElementById("writers-container").innerHTML = "";
    quizActive = false;
  }

  function boxSize() {
    const avail = Math.min(window.innerWidth, 960) - 40;
    return Math.max(200, Math.min(300, avail));
  }

  function createWriters(chars) {
    destroyWriters();
    const container = document.getElementById("writers-container");
    const size = boxSize();
    chars.forEach((ch, idx) => {
      const wrap = document.createElement("div");
      wrap.className = "writer-wrap";
      const box = document.createElement("div");
      box.className = "writer-box";
      box.id = "writer-" + idx;
      box.style.width = box.style.height = size + "px";
      const label = document.createElement("div");
      label.className = "writer-char-label";
      label.textContent = ch;
      wrap.appendChild(box);
      wrap.appendChild(label);
      container.appendChild(wrap);
      const w = HanziWriter.create("writer-" + idx, ch, {
        width: size, height: size, padding: 15,
        showOutline: true,
        strokeColor: "#ffd700",
        radicalColor: "#ff6666",
        outlineColor: "#555",
        drawingColor: "#00ffcc",
        showHintAfterMisses: 2,
        highlightOnComplete: true,
        leniency: 0.9,
        onLoadCharDataError: () => { box.classList.add("nodata"); box.textContent = "no stroke data for " + ch; }
      });
      writers.push(w);
    });
  }

  function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }

  function posLabel(pos) {
    if (!pos) return "";
    const extra = [];
    const main = pos.replace(/[（(]([^）)]*)[）)]/g, (_, g) => { extra.push(...g.split("、").filter(Boolean)); return ""; })
      .split("、").map(s => s.trim()).filter(Boolean);
    const en = a => a.map(p => POS_EN[p] || p).join(", ");
    const zh = a => a.join("、");
    let s = `${en(main)} · ${zh(main)}`;
    if (extra.length) s += ` &nbsp;<span style="color:#4a90b0">(later also ${en(extra)} · ${zh(extra)})</span>`;
    return s;
  }

  function showCurrent() {
    stopQuiz();
    const e = filteredEntries[currentIndex];
    let tag;
    if (e.kind === "hw") {
      tag = `✍️ ${e.level === 2 ? "HSK 1–2" : LEVEL_NAME(e.level)} handwriting`;
    } else {
      tag = LEVEL_NAME(e.level) + (e.also.length ? " · also " + e.also.map(LEVEL_NAME).join(", ") : "");
      if (catMode === "theme" && e.cat >= 0) tag += " · " + CATEGORIES[e.cat];
    }
    document.getElementById("info").innerHTML = `
      Position <strong>${currentIndex + 1}/${filteredEntries.length}</strong>
      <span class="level">(${esc(tag)})</span><br><br>
      <div class="char-display">${esc(e.word)}</div>
      ${e.trad ? `<div class="trad"><span>繁体</span>${esc(e.trad)}</div>` : ""}
      <div class="pinyin">${esc(e.pinyin)}${ttsVoice ? `<button id="speak" onclick="speak()" title="Listen (S)">🔊</button>` : ""}</div>
      ${e.kind === "vocab" && e.pos ? `<div class="pos">${posLabel(e.pos)}</div>` : ""}
      ${e.kind === "vocab" && !e.pos && e.chars.length === 4 ? `<div class="pos">idiom / set phrase · 成语</div>` : ""}
    `;
    let html = e.defs.length > 1 ? "<ol>" + e.defs.map(d => `<li>${esc(d)}</li>`).join("") + "</ol>" : esc(e.defs[0] || "");
    if (e.kind === "vocab" && e.cls) html += `<div class="extra">Measure word: <b>${esc(e.cls.split(" ").join(" · "))}</b></div>`;
    if (e.kind === "hw" && e.examples.length) html += `<div class="extra">In HSK words: <b>${esc(e.examples.join(" · "))}</b></div>`;
    document.getElementById("meaning-box").innerHTML = html;
    createWriters(e.chars);
    saveState();
  }

  function next()        { if (filteredEntries.length) { currentIndex = (currentIndex + 1) % filteredEntries.length; showCurrent(); } }
  function previous()    { if (filteredEntries.length) { currentIndex = (currentIndex - 1 + filteredEntries.length) % filteredEntries.length; showCurrent(); } }
  function randomEntry() { if (filteredEntries.length) { currentIndex = Math.floor(Math.random() * filteredEntries.length); showCurrent(); } }

  function startQuiz() {
    if (!writers.length) return;
    stopQuiz();
    quizActive = true;
    quizCharIndex = 0;
    document.getElementById("quiz-controls").style.display = "block";
    quizNextChar();
  }

  function quizNextChar() {
    if (!quizActive || quizCharIndex >= writers.length) {
      if (quizActive) setTimeout(() => { if (quizActive) stopQuiz(); }, 1000);
      return;
    }
    writers[quizCharIndex].quiz({
      onComplete: function() { quizCharIndex++; quizNextChar(); }
    });
  }

  function stopQuiz() {
    quizActive = false;
    writers.forEach(w => { try { w.cancelQuiz(); } catch (e) {} });
    document.getElementById("quiz-controls").style.display = "none";
  }

  // Pronunciation via the browser's own Mandarin voice (button only appears if one exists)
  let ttsVoice = null;
  function pickVoice() {
    if (!("speechSynthesis" in window)) return;
    const vs = speechSynthesis.getVoices();
    const v = vs.find(v => /^zh[-_]CN/i.test(v.lang)) || vs.find(v => /^(zh|cmn)/i.test(v.lang) && !/HK|yue/i.test(v.lang));
    const had = !!ttsVoice;
    ttsVoice = v || null;
    if (!had && ttsVoice && filteredEntries.length) showCurrent();
  }
  function speak() {
    if (!ttsVoice || !filteredEntries.length) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(filteredEntries[currentIndex].word);
    u.voice = ttsVoice; u.lang = ttsVoice.lang; u.rate = 0.8;
    speechSynthesis.speak(u);
  }
  if ("speechSynthesis" in window) { speechSynthesis.onvoiceschanged = pickVoice; }

  document.addEventListener("keydown", e => {
    if (e.target.tagName === "SELECT") return;
    if (e.key === "ArrowRight") next();
    if (e.key === "ArrowLeft")  previous();
    if (e.key === "r" || e.key === "R") randomEntry();
    if (e.key === "q" || e.key === "Q") startQuiz();
    if (e.key === "s" || e.key === "S") speak();
  });

  // Restore set / category / position from the URL (#set=hsk1&cat=theme:5&i=12)
  (function init() {
    const p = new URLSearchParams(location.hash.slice(1));
    const setSel = document.getElementById("setFilter");
    // #w=爱好 opens a given word (from the character pages); without a set it opens the word's own level
    const w = p.get("w");
    let setId = p.get("set");
    if (w && !setId) {
      const v = vocabEntries.find(e => e.word === w);
      const h = hwEntries.find(e => e.word === w);
      setId = v ? "hsk" + v.level : (h ? "hw" + h.level : null);
    }
    if (setId && SETS.some(s => s.id === setId)) setSel.value = setId;
    else setSel.value = "hsk1";
    populateCategoryFilter(setById(setSel.value), false);
    const catSel = document.getElementById("categoryFilter");
    if (p.get("cat") && [...catSel.options].some(o => o.value === p.get("cat"))) catSel.value = p.get("cat");
    applyFilter(false, Math.max(0, (parseInt(p.get("i"), 10) || 1) - 1));
    if (w) {
      const k = filteredEntries.findIndex(e => e.word === w);
      if (k >= 0 && k !== currentIndex) { currentIndex = k; showCurrent(); }
    }
    pickVoice();
  })();
  </script>

  <!-- SEO text block -->
  <div style="max-width:700px; margin:40px auto 20px; color:#555; font-size:14px; line-height:1.7; text-align:left;">
    <h2 style="color:#666; font-size:16px;">Simplified Chinese Character Writing Practice for the new HSK</h2>
    <p>
      This free tool helps you practice writing Simplified Chinese characters (简体字) used in mainland China and Singapore and required for the HSK exam.
      Each word is presented with animated stroke order, pinyin, part of speech, English definitions and its Traditional form (繁體字) for comparison.
    </p>
    <p>
      The vocabulary covers the complete word list of the new HSK 3.0 syllabus published in November 2025 (新版HSK考试大纲), used for HSK exams from December 2026:
      HSK 1 to HSK 6 and the advanced HSK 7–9 band, __NWORDS__ words in total. The elementary band (HSK 1–3, 初等) is grouped into thematic categories such as food, family,
      transport, directions and time, plus grammar groups such as measure words, particles and question words. Higher levels can be filtered by part of speech.
    </p>
    <p>
      The handwriting sets follow the official HSK list of characters you must be able to write by hand (手写汉字, __NHW__ characters from HSK 1–2 up to HSK 7–9).
      Use the interactive quiz mode to write each character in your browser and get instant stroke-by-stroke feedback.
    </p>
    <p style="color:#444;">
      Sources: HSK 考试大纲 vocabulary and handwriting lists (Center for Language Education and Cooperation, 2025); definitions from CC-CEDICT (CC BY-SA 4.0) via HSKStory and complete-hsk-vocabulary;
      stroke data from Hanzi Writer / Make Me a Hanzi.
    </p>
    <p style="color:#444;">
      Keywords: simplified Chinese writing practice, stroke order, pinyin, HSK 3.0 vocabulary, new HSK 2026, HSK handwriting characters, 简体字, 笔顺, learn to write Chinese characters, Chinese handwriting online
    </p>
  </div>
</body>
</html>
'''

html = (HTML.replace('__VOCAB__', js(vocab)).replace('__HW__', js(hw)).replace('__CATS__', js(CAT_NAMES))
        .replace('__GC_CODE__', GC_CODE).replace('__SITE__', SITE).replace('__NWORDS__', f"{len(vocab):,}").replace('__NHW__', f"{len(hw):,}"))
open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(html)

# ---------- icons: 写 drawn from the Hanzi Writer stroke outlines ----------
strokes = json.load(open(os.path.join(hwd_dir, '写.json'), encoding='utf-8'))['strokes']
paths = ''.join(f'<path d="{d}"/>' for d in strokes)
glyph = lambda off, scale: f'<g fill="#ffd700" transform="translate({off},{off}) scale({scale}) translate(0,900) scale(1,-1)">{paths}</g>'
svg32 = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#111111"/>{glyph(3, 26/1024)}</svg>'
open(os.path.join(out_dir, 'favicon.svg'), 'w', encoding='utf-8').write(svg32 + '\n')

import cairosvg
from PIL import Image
svg180 = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180"><rect width="180" height="180" fill="#111111"/>{glyph(22, 136/1024)}</svg>'
cairosvg.svg2png(bytestring=svg180.encode(), write_to=os.path.join(out_dir, 'apple-touch-icon.png'), output_width=180, output_height=180)
png = cairosvg.svg2png(bytestring=svg32.encode(), output_width=256, output_height=256)
Image.open(io.BytesIO(png)).save(os.path.join(out_dir, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])

print('index.html', os.path.getsize(os.path.join(out_dir, 'index.html')), 'bytes;', len(vocab), 'words;', len(hw), 'handwriting chars')
