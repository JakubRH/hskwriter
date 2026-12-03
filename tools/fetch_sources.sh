#!/usr/bin/env bash
# Download every data source used by build_data.py into ./data (verbose on purpose).
set -euo pipefail
mkdir -p data && cd data

echo "== Official HSK 3.0 syllabus (Nov 2025): vocabulary + handwriting characters"
[ -d hsk ] || git clone --depth 1 --progress https://github.com/ofou/hsk.git

echo "== Curated CC-CEDICT senses for the 2025 list"
[ -d hsk-3-vocabulary ] || git clone --depth 1 --progress https://github.com/bezlant/hsk-3-vocabulary.git

echo "== Full CC-CEDICT forms (traditional, classifiers)"
[ -d complete-hsk-vocabulary ] || git clone --depth 1 --progress https://github.com/drkameleon/complete-hsk-vocabulary.git

echo "== Make Me a Hanzi dictionary (fallback for single characters)"
curl -L --progress-bar -o makemeahanzi_dictionary.txt https://raw.githubusercontent.com/skishore/makemeahanzi/master/dictionary.txt

echo "== Hanzi Writer stroke data (coverage check + icon glyph)"
mkdir -p hwd && (cd hwd && npm pack hanzi-writer-data@2.0 && tar xzvf hanzi-writer-data-*.tgz | tail -3)

echo "== Python packages"
pip install opencc-python-reimplemented cairosvg pillow

ls -la
