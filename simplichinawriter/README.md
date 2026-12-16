# Simplified Chinese Character Writer

Static one-page site for practising Simplified Chinese handwriting with stroke-order animation and a writing quiz ([Hanzi Writer](https://hanziwriter.org)).

## Content

- **Vocabulary:** the complete word list of the new HSK 3.0 exam syllabus (《HSK 考试大纲》, November 2025, used for HSK 1–6 exams from 13 December 2026): 11,000 entries in HSK 1, 2, 3, 4, 5, 6 and the shared HSK 7–9 band. Each entry shows pinyin as printed in the syllabus, part of speech, English senses, measure words and the Traditional form when it differs.
- **Sets:** single levels, cumulative exam scopes (HSK 1–2 … HSK 1–6) and the official handwriting list (手写汉字, 1,200 characters; the HSK 1–2 list is shared).
- **Categories:** HSK 1–3 (初等, 1,000 entries) is grouped into 42 categories: themes first (family, food, transport, directions, time…), then grammar groups (measure words, modal verbs, question words, particles, prepositions, conjunctions, adverbs). HSK 4 and above can be filtered by part of speech; four-character idioms have their own group.
- **State in the URL:** `#set=upto3&cat=theme:5&i=4` reopens the same set, category and position.
- **Pronunciation:** a 🔊 button appears when the browser has a Mandarin voice (Web Speech API).

Keyboard: ← / → previous / next, R random, Q quiz, S speak.

## Static pages (for search engines)

Alongside the app, `tools/build_pages.py` writes plain HTML pages that link into it:

- `/hsk1/` … `/hsk6/`, `/hsk7-9/`: the word list of each level with pinyin, part of speech, meaning and Traditional form.
- `/hsk1-3/` and `/hsk1-3/<topic>/`: the 42 topic groups of the elementary band.
- `/characters/` and `/char/<character>/`: one page per character (3,088): stroke-order animation, writing quiz, pinyin, meaning, Traditional forms, stroke count, radical, components, origin and the HSK words that use it.
- `/handwriting/` and `/handwriting/<level>/`: the official handwriting lists.
- `sitemap.xml`, `robots.txt`, `404.html`, `.nojekyll` (GitHub Pages serves the files as they are).

The app accepts `#w=<word>` to open a given word, which the character pages use.

## Rebuilding the data

`index.html` embeds all data, so the site has no build step at runtime. To regenerate it:

```bash
bash tools/fetch_sources.sh                                   # creates ./data
python3 tools/build_data.py data merged.json                  # merge syllabus + dictionaries
python3 tools/check_categories.py merged.json cats.json       # must report 1000 of 1000
python3 tools/build_site.py merged.json cats.json data/hwd/package . hskwriter   # last arg: GoatCounter site code
python3 tools/build_pages.py merged.json cats.json data . https://hskwriter.com hskwriter
```

- `tools/categories.py`: category lists for HSK 1–3. Homographs use the syllabus index (`站1`, `站2`) or `word:pinyin` (`得:děi`).
- `tools/overrides.py`: hand-checked Traditional forms where one reading maps to several characters, and clearer glosses for core HSK 1–3 senses.

## Sources and licences

- Word list, levels, pinyin, parts of speech and handwriting characters: 《HSK 考试大纲》, Center for Language Education and Cooperation (2025), via the [ofou/hsk](https://github.com/ofou/hsk) mirror of the official query system (chinesetest.cn).
- English definitions and Traditional forms: [CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cedict) (CC BY-SA 4.0), via [HSKStory hsk-3-vocabulary](https://github.com/bezlant/hsk-3-vocabulary) (CC BY-SA 4.0) and [complete-hsk-vocabulary](https://github.com/drkameleon/complete-hsk-vocabulary) (MIT). The embedded definitions therefore stay under CC BY-SA 4.0.
- Single-character fallback glosses: [Make Me a Hanzi](https://github.com/skishore/makemeahanzi).
- Character components, radicals and origins on the character pages: [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) dictionary data (LGPL).
- Stroke data and the favicon glyph: [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data) (Arphic Public License).
