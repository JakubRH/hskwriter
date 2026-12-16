"""Pinyin annotation and HSK word statistics for the myth stories."""
import re
from pypinyin import pinyin, Style
import jieba
from myths_data import NAMES

# context-specific readings that pypinyin gets wrong in these stories
OVR = {
    '不得了': 'bù dé liǎo', '舍不得': 'shě bu de', '忍不住': 'rěn bu zhù', '看不起': 'kàn bu qǐ', '打不过': 'dǎ bu guò',
    '记不清': 'jì bu qīng', '填不平': 'tián bu píng', '拔不动': 'bá bu dòng', '搬不走': 'bān bu zǒu', '说不出来': 'shuō bu chū lái',
    '找不到': 'zhǎo bu dào', '看不见': 'kàn bu jiàn', '落下': 'luò xià', '都会': 'dōu huì', '聪明了': 'cōng míng le',
    '又长': 'yòu cháng', '射中': 'shè zhòng', '就中了': 'jiù zhòng le', '点着': 'diǎn zhe', '干了': 'gān le', '喝干': 'hē gān',
    '安安静静地': 'ān ān jìng jìng de', '一点一点地': 'yì diǎn yì diǎn de', '慢慢地': 'màn màn de', '仔细地': 'zǐ xì de',
    '一个一个地': 'yí gè yí gè de', '多种': 'duō zhǒng', '还教': 'hái jiāo', '四只': 'sì zhī', '三只': 'sān zhī',
    '万只': 'wàn zhī', '背走': 'bēi zǒu', '腿当': 'tuǐ dàng', '结满': 'jiē mǎn', '一划': 'yí huà', '划出': 'huà chū',
    '挑着': 'tiāo zhe', '只有': 'zhǐ yǒu', '只好': 'zhǐ hǎo', '好好': 'hǎo hǎo',
}
GLOSS_PY = {'背': 'bēi', '划': 'huà', '挑': 'tiāo', '结满': 'jiē mǎn', '倒': 'dǎo', '中毒': 'zhòng dú', '射中': 'shè zhòng'}
FIXED = {**OVR, **NAMES}
T4, T123 = 'àèìòùǜ', 'āēīōūǖáéíóúǘǎěǐǒǔǚ'

jieba.setLogLevel(60)
for w in NAMES:
    jieba.add_word(w)

CJK = re.compile(r'[㐀-鿿]')
_names = sorted(FIXED, key=len, reverse=True)


def annotate(text):
    """Return [(char, pinyin_or_None)] for a paragraph; names use the fixed readings from NAMES."""
    out = []
    i = 0
    while i < len(text):
        hit = next((n for n in _names if text.startswith(n, i)), None)
        if hit:
            syl = FIXED[hit].split()
            if len(syl) == len(hit):
                out += list(zip(hit, syl))
                i += len(hit)
                continue
        j = i
        while j < len(text) and CJK.match(text[j]) and not any(text.startswith(n, j) for n in _names):
            j += 1
        if j > i:
            run = text[i:j]
            pys = pinyin(run, style=Style.TONE, errors='default')
            if len(pys) != len(run):  # fall back to per-character
                pys = [pinyin(ch, style=Style.TONE)[0] for ch in run]
            out += [(ch, p[0]) for ch, p in zip(run, pys)]
            i = j
        else:
            out.append((text[i], None))
            i += 1
    return _rules(out, text)


def _tone(p):
    if not p:
        return 0
    if any(c in p for c in T4):
        return 4
    return 1 if any(c in p for c in T123) else 5


def _rules(out, text):
    """Tone change of 一 and 不 (as printed in the HSK syllabus) and the structural particle 得."""
    fixed_pos = set()
    i = 0
    while i < len(text):  # positions covered by fixed readings keep them
        hit = next((n for n in _names if text.startswith(n, i)), None)
        if hit:
            fixed_pos.update(range(i, i + len(hit)))
            i += len(hit)
        else:
            i += 1
    res = list(out)
    for k, (ch, py) in enumerate(res):
        if k in fixed_pos or py is None:
            continue
        prev = res[k - 1][0] if k else ''
        nxt, npy = (res[k + 1] if k + 1 < len(res) else ('', None))
        if ch == '一':
            if (prev and prev in '第十') or npy is None or nxt == '一':
                res[k] = (ch, 'yī')
            else:
                res[k] = (ch, 'yí' if _tone(npy) in (4, 5) else 'yì')
        elif ch == '不':
            res[k] = (ch, 'bú' if npy and _tone(npy) == 4 else 'bù')
        elif ch == '得':
            res[k] = (ch, 'dé' if nxt == '到' else 'de')
    return res


def words(text):
    return [w for w in jieba.lcut(text) if CJK.search(w)]
