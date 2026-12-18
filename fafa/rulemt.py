"""FaFa 确定性离线转换引擎（不依赖任何 AI 模型 / 网络 / API Key）。

两条通路：

* **精确短语表**：官方样例集（28 条 × 11 语种）在导入时自动编成双向短语表，
  样例句式走「原文 ⇄ FaFa」逐字精确匹配。
* **词典逐词对译（gloss）**：短语表未命中时，用内置受控核心词表（9 语种）
  做最长匹配逐词映射；词表外内容编码时原样放进 «…» 保留，译码时原样输出，
  绝不臆造语义。

译码时目标语言可为 zh/en/ja/ko/fr/de/es/ru/ar（样例短语另支持 pt/it）。
"""
from __future__ import annotations

import re
import unicodedata
from typing import Dict, List, Optional, Tuple

from . import lexicon as LX
from .samples import SAMPLES
from .xuan import V2_OP_CHARS, looks_like_v2, seal, unseal

# ---------------------------------------------------------------------------
# 短语表（自动编自官方样例）
# ---------------------------------------------------------------------------
PHRASE_TO_FAFA: Dict[str, Dict[str, str]] = {}
FAFA_TO_PHRASE: Dict[str, Dict[str, str]] = {}


_OP_KEEP = frozenset("→←:∧∨¬?!∵∴↔=><∈@#~«»{}()|…↑↓;")


def _hkey(s: str) -> str:
    """人类语言侧归一化键：NFKC + 小写 + 去掉空白和全部标点。"""
    s = unicodedata.normalize("NFKC", s or "").lower()
    out = []
    for ch in s:
        if ch.isspace():
            continue
        if unicodedata.category(ch).startswith("P"):
            continue
        out.append(ch)
    return "".join(out)


def _fkey(s: str) -> str:
    """FaFa 侧归一化键：去空白，保留算符（含 ? !），其余标点去掉。"""
    s = unicodedata.normalize("NFKC", s or "").lower()
    out = []
    for ch in s:
        if ch.isspace():
            continue
        if unicodedata.category(ch).startswith("P") and ch not in _OP_KEEP:
            continue
        out.append(ch)
    return "".join(out)


_key = _fkey  # 兼容旧引用

for _s in SAMPLES:
    _fa = _s["fafa"]
    _fk = _fkey(_fa)
    for _l, _t in _s.items():
        if _l in ("id", "fafa"):
            continue
        PHRASE_TO_FAFA.setdefault(_l, {})[_hkey(_t)] = _fa
        FAFA_TO_PHRASE.setdefault(_fk, {}).setdefault(_l, _t)
        # v2「玄书」表层也登记，直接命中
        FAFA_TO_PHRASE.setdefault(_fkey(seal(_fa)), {}).setdefault(_l, _t)


# ---------------------------------------------------------------------------
# 语言检测
# ---------------------------------------------------------------------------
_MARK = {
    "ja": lambda ch: 0x3040 <= ord(ch) <= 0x30FF,
    "ko": lambda ch: 0xAC00 <= ord(ch) <= 0xD7A3 or 0x1100 <= ord(ch) <= 0x11FF,
    "ru": lambda ch: 0x0400 <= ord(ch) <= 0x04FF,
    "ar": lambda ch: 0x0600 <= ord(ch) <= 0x06FF,
    "zh": lambda ch: 0x4E00 <= ord(ch) <= 0x9FFF,
}

_LATIN_LANGS = ("en", "fr", "de", "es")
_HINTS = {
    "en": {"the", "a", "an", "is", "are", "am", "was", "were", "you", "and", "of", "to", "i", "my", "it", "this", "that", "what", "where", "how", "not", "will", "please", "with"},
    "fr": {"le", "la", "les", "un", "une", "des", "est", "et", "je", "tu", "il", "elle", "nous", "vous", "pas", "dans", "sur", "avec", "ce", "qui", "que", "pour"},
    "de": {"der", "die", "das", "ein", "eine", "ist", "sind", "und", "ich", "du", "er", "sie", "nicht", "mit", "auf", "zu", "im", "am", "wer", "wie", "wo", "bitte"},
    "es": {"el", "la", "los", "las", "un", "una", "es", "son", "y", "yo", "tú", "él", "ella", "que", "en", "por", "para", "con", "sobre", "no", "cómo", "dónde", "qué"},
}
_WORD_SETS = {
    l: {k for k in LX.SURFACE[l] if len(k) > 1 and " " not in k} | _HINTS[l]
    for l in _LATIN_LANGS
}


def detect_lang(text: str) -> str:
    s = text or ""
    for l in ("ja", "ko", "ru", "ar"):
        if any(_MARK[l](ch) for ch in s):
            return l
    if any(_MARK["zh"](ch) for ch in s):
        return "zh"
    words = re.findall(r"[a-zA-ZÀ-ÿ']+", s.lower())
    if not words:
        return "en"
    scores = {l: sum(1 for w in words if w in _WORD_SETS[l]) for l in _LATIN_LANGS}
    best = max(_LATIN_LANGS, key=lambda l: (scores[l], -_LATIN_LANGS.index(l)))
    return best if scores[best] > 0 else "en"


# ---------------------------------------------------------------------------
# 编码：人类语言 → FaFa
# ---------------------------------------------------------------------------
_DIGITS = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4,
           "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def _cn_int(s: str) -> Optional[int]:
    if not s:
        return None
    if all(c in _DIGITS for c in s):
        try:
            return int("".join(str(_DIGITS[c]) for c in s))
        except ValueError:
            return None
    if "十" in s and s.count("十") == 1:
        a, b = s.split("十")
        tens = (_DIGITS.get(a, 1) if a else 1)
        if a and a not in _DIGITS:
            return None
        ones = _DIGITS.get(b, 0) if b else 0
        if b and b not in _DIGITS:
            return None
        return tens * 10 + ones
    return None


_ZH_TIME = re.compile(
    r"(上午|早上|早晨|凌晨|中午|下午|傍晚|晚上|今晚|明晚|昨晚)?\s*"
    r"(\d{1,2}|[零〇一二两三四五六七八九十]{1,3})\s*[点點时時](半|[零〇一二三四五六七八九十\d]{1,3}分?)?"
)
_EN_TIME = re.compile(r"\b(\d{1,2})\s*(?::\s*(\d{2}))?\s*(a\.?m\.?|p\.?m\.?)\b")


def _zh_time_sub(m: re.Match) -> str:
    mod, hh, mm = m.group(1) or "", m.group(2), m.group(3) or ""
    h = int(hh) if hh.isdigit() else _cn_int(hh)
    if h is None:
        return m.group(0)
    if mod in ("下午", "傍晚", "晚上", "今晚", "明晚", "昨晚") and h < 12:
        h += 12
    if mm == "半":
        mi = 30
    elif mm:
        mm2 = mm.rstrip("分")
        mi = int(mm2) if mm2.isdigit() else (_cn_int(mm2) or 0)
    else:
        mi = 0
    return f"{h}h{mi:02d}" if mi else str(h)


def _en_time_sub(m: re.Match) -> str:
    h = int(m.group(1))
    mi = int(m.group(2) or 0)
    tag = m.group(3).replace(".", "").lower()
    if tag == "pm" and h < 12:
        h += 12
    if tag == "am" and h == 12:
        h = 0
    return f"{h}h{mi:02d}" if mi else str(h)


def _zh_prepare(text: str) -> str:
    s = _ZH_TIME.sub(_zh_time_sub, text)
    # 中文数词（≤99）→ 阿拉伯数字
    def num_sub(mm: re.Match) -> str:
        v = _cn_int(mm.group(0))
        return str(v) if v is not None else mm.group(0)

    s = re.sub(r"[零〇一二两三四五六七八九十]{1,3}", num_sub, s)
    return s


_EN_CONTRACTIONS = [
    (r"\bcan'?t\b|\bcannot\b", " can not "),
    (r"\bwon'?t\b", " will not "),
    (r"\b(?:don'?t|doesn'?t|didn'?t|isn'?t|aren'?t|wasn'?t|weren'?t|haven'?t|hasn'?t|hadn'?t|mustn'?t|needn'?t|shan'?t|wouldn'?t|shouldn'?t|couldn'?t)\b", " not "),
    (r"n'?t\b", " not"),
    (r"'ll\b", " will"),
    (r"'re\b", " are"),
    (r"'ve\b", " have"),
    (r"'m\b", " am"),
    (r"'s\b", " : "),
    (r"'d\b", " would"),
]

_EN_IS = frozenset({"is", "am", "are", "was", "were", "be", "been", "being"})
_EN_PREPS = frozenset({"on", "in", "at", "to", "of", "under", "near", "with", "for"})

_EN_STOP = frozenset({
    "a", "an", "the", "to", "do", "does", "did", "there", "here",
})

_FR_ELIDE = [
    ("j'", "je "), ("n'", "ne "), ("l'", "le "), ("d'", "de "),
    ("qu'", "que "), ("t'", ""), ("m'", ""), ("s'", ""), ("c'", "ce "),
]
_FR_STOP = frozenset({
    "je", "tu", "il", "elle", "nous", "vous", "ils", "elles", "le", "la",
    "les", "un", "une", "des", "ne", "se", "ce", "que", "qui", "on",
})
_DE_STOP = frozenset({
    "der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem",
    "einer", "es", "man", "zu", "im", "am", "zum", "zur",
})
_ES_STOP = frozenset({
    "el", "la", "los", "las", "un", "una", "unos", "unas", "lo", "de",
    "que", "se", "le", "les", "y", "e",
})
_PT_STOP = frozenset({"o", "a", "os", "as", "um", "uma", "de", "do", "da", "que", "e"})
_IT_STOP = frozenset({"il", "lo", "la", "i", "gli", "le", "un", "una", "di", "che", "e"})
_JA_SKIP = frozenset("がをはへねよさ")

_STOP = {"zh": frozenset(), "en": _EN_STOP, "fr": _FR_STOP, "de": _DE_STOP,
         "es": _ES_STOP, "pt": _PT_STOP, "it": _IT_STOP, "ja": _JA_SKIP}

_KO_JOSA = ["에서", "에게", "까지", "부터", "으로", "한테", "보다", "처럼",
            "이", "가", "은", "는", "을", "를", "에", "의", "도", "와", "과",
            "로", "만", "요", "다", "고", "며", "서", "나", "지만", "게"]


def _surface(lang: str) -> Dict[str, str]:
    return LX.SURFACE.get(lang, {})


def _maxlen(d: Dict[str, str]) -> int:
    return max((len(k) for k in d), default=1)


def _lookup_longest(s: str, i: int, d: Dict[str, str], maxlen: int) -> Optional[Tuple[str, int]]:
    """在位置 i 做最长匹配，返回 (fa, 长度)。"""
    for L in range(min(maxlen, len(s) - i), 0, -1):
        piece = s[i:i + L]
        if not piece.strip():
            continue
        if piece in d:
            return d[piece], L
    return None


def _encode_cjk_like(text: str, lang: str) -> List[str]:
    d = _surface(lang)
    maxlen = _maxlen(d)
    out: List[str] = []
    unk: List[str] = []

    def flush_unk():
        if unk:
            piece = "".join(unk).strip()
            if piece:
                out.append("«" + piece + "»")
            unk.clear()

    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            flush_unk()
            i += 1
            continue
        if ch.isdigit():
            flush_unk()
            j = i
            while j < n and (text[j].isdigit() or (text[j] in ":：" and j + 1 < n and text[j + 1].isdigit())):
                j += 1
            out.append(text[i:j].replace("：", ":"))
            i = j
            continue
        if ch in "«»":
            flush_unk()
            out.append(ch)
            i += 1
            continue
        if ch in "?？":
            flush_unk()
            out.append("?")
            i += 1
            continue
        if ch in "!！":
            flush_unk()
            out.append("!")
            i += 1
            continue
        if ch in "。，、；：,.;:()（）“”\"‘’…—-":
            flush_unk()
            i += 1
            continue
        # 中文虚词 / 日文助词（先于词典判定）
        if lang == "zh" and ch in "个位次件张只条本杯些":
            i += 1
            continue
        if lang == "zh" and ch in "着了吗呢吧啊呀嘛哦哈得":
            if ch == "吗":
                flush_unk()
                out.append("?")
            i += 1
            continue
        if lang == "zh" and ch == "的":
            flush_unk()
            out.append(":")
            i += 1
            continue
        if lang == "zh" and ch in "上里中下" and out and out[-1] == "@":
            i += 1
            continue
        if lang == "ja" and ch in _JA_SKIP:
            i += 1
            continue
        hit = _lookup_longest(text, i, d, maxlen)
        if hit:
            fa, L = hit
            # 会 + 动词 → 助动词「将」
            if lang == "zh" and text[i:i + L] == "会":
                prev = out[-1] if out else ""
                if prev not in ("开", "闭") and not prev.isdigit():
                    fa = "将"
            flush_unk()
            out.append(fa)
            i += L
            continue
        unk.append(ch)
        i += 1
    flush_unk()
    return out


def _encode_zh(text: str) -> List[str]:
    return _encode_cjk_like(_zh_prepare(text), "zh")


def _stem_en(w: str, d: Dict[str, str]) -> Optional[str]:
    cands = []
    if w.endswith("ies") and len(w) > 3:
        cands.append(w[:-3] + "y")
    if w.endswith("es") and len(w) > 2:
        cands += [w[:-2], w[:-1]]
    if w.endswith("s") and len(w) > 1:
        cands.append(w[:-1])
    if w.endswith("ing") and len(w) > 3:
        base = w[:-3]
        cands += [base, base + "e"]
        if len(base) > 2 and base[-1] == base[-2]:
            cands.append(base[:-1])
    if w.endswith("ed") and len(w) > 2:
        base = w[:-2]
        cands += [base, base + "e", w[:-1]]
    for c in cands:
        if c in d:
            return d[c]
    return None


def _encode_spaced(text: str, lang: str) -> List[str]:
    d = _surface(lang)
    s = text.lower()
    if lang == "en":
        s = s.replace("’", "'")
        for pat, rep in _EN_CONTRACTIONS:
            s = re.sub(pat, rep, s)
    if lang == "fr":
        s = s.replace("’", "'")
        for a, b in _FR_ELIDE:
            s = s.replace(a, b)
    if lang == "ar":
        s = re.sub(r"[\u064B-\u0652]", "", s)  # 去音符
    s = re.sub(r"[«»\"“”‘’()（）\[\]]", " ", s)

    raw_tokens = re.findall(r"[^\s,.;:!?¿¡،؛。？！]+|[?؟!！]", s)
    stop = _STOP.get(lang, frozenset())

    # 先做短语级（如 "meeting room" / "parce que" / "por favor"）最长匹配
    multi: Dict[str, str] = {k: v for k, v in d.items() if " " in k}
    max_words = max((k.count(" ") + 1 for k in multi), default=1)

    out: List[str] = []
    i, n = 0, len(raw_tokens)
    while i < n:
        tok = raw_tokens[i]
        if tok in ("?", "؟"):
            out.append("?")
            i += 1
            continue
        if tok in ("!", "！"):
            out.append("!")
            i += 1
            continue
        # 多词短语
        matched = False
        if multi:
            for wcnt in range(min(max_words, n - i), 1, -1):
                phrase = " ".join(raw_tokens[i:i + wcnt])
                if phrase in multi:
                    out.append(multi[phrase])
                    i += wcnt
                    matched = True
                    break
        if matched:
            continue
        if lang == "en":
            if tok in _EN_IS:
                # 系词：后接介词 / -ing / 形容词以外 => 省略或 "=" / ":"
                nxt = raw_tokens[i + 1] if i + 1 < n else ""
                if not nxt or nxt in _EN_PREPS or nxt.endswith("ing") or nxt in stop:
                    i += 1
                    continue
                out.append("\x00IS")
                i += 1
                continue
        if tok in stop:
            i += 1
            continue
        if tok == "of":
            out.append(":")
            i += 1
            continue
        if tok in d:
            out.append(d[tok])
            i += 1
            continue
        if lang == "en":
            st = _stem_en(tok, d)
            if st:
                out.append(st)
                i += 1
                continue
        if lang == "ko":
            for j in _KO_JOSA:
                if tok.endswith(j) and len(tok) > len(j):
                    base = tok[:-len(j)]
                    if base in d:
                        out.append(d[base])
                        tok = None
                        break
                    if lang == "ko" and base + "다" in d:
                        out.append(d[base + "다"])
                        tok = None
                        break
            if tok is None:
                i += 1
                continue
        if lang == "ar":
            t2 = tok
            if t2.startswith("ال") and t2[2:] in d:
                out.append(d[t2[2:]])
                i += 1
                continue
            if t2.startswith("و") and len(t2) > 2 and t2[1:] in d:
                out.append("∧")
                out.append(d[t2[1:]])
                i += 1
                continue
            if t2.startswith("و") and len(t2) > 2 and t2[1:].startswith("ال") and t2[3:] in d:
                out.append("∧")
                out.append(d[t2[3:]])
                i += 1
                continue
        out.append("«" + raw_tokens[i] + "»")
        i += 1

    # 收尾：处理系词占位
    res: List[str] = []
    for k, t in enumerate(out):
        if t == "\x00IS":
            nxt = next((x for x in out[k + 1:] if x not in ("»", "«")), None)
            if nxt is None or nxt in ("?", "!", "¬"):
                continue
            if LX.POS_OF.get(nxt) == "adj":
                res.append("=")
            else:
                res.append(":")
        else:
            res.append(t)
    return res


def _split_sentences(text: str) -> List[Tuple[str, str]]:
    """按句末标点切分，返回 [(句体, 句末符号)]，符号为 '' / '?' / '!'。"""
    norm = text.strip()
    for abbr in ("p.m.", "a.m.", "P.M.", "A.M.", "e.g.", "i.e."):
        norm = norm.replace(abbr, abbr.replace(".", "\u2024"))
    parts = re.split(r"([。！？!?]+|\.(?=\s|$))", norm)
    out: List[Tuple[str, str]] = []
    i = 0
    while i < len(parts):
        body = parts[i].replace("\u2024", ".")
        punct = parts[i + 1] if i + 1 < len(parts) else ""
        i += 2
        if body.strip():
            p = ""
            if "?" in punct or "？" in punct or "¿" in punct:
                p = "?"
            elif "!" in punct or "！" in punct:
                p = "!"
            out.append((body.strip(), p))
    if not out:
        out = [(text.strip(), "")]
    return out


def encode(text: str, lang: str = "auto") -> str:
    """确定性离线编码：人类语言 → FaFa（v1 标准形式）。"""
    src = (text or "").strip()
    if not src:
        raise ValueError("待转写文本为空")
    if lang in (None, "", "auto"):
        lang = detect_lang(src)
    sentences: List[str] = []
    for body, punct in _split_sentences(src):
        hit = PHRASE_TO_FAFA.get(lang, {}).get(_hkey(body))
        if hit:
            if punct and hit[-1:] != punct:
                hit = hit + punct
            sentences.append(hit)
            continue
        # 词典通路：先把时间统一成 15 / 15h30 形式（避免 ':' 与算符冲突）
        if lang == "en":
            body = _EN_TIME.sub(_en_time_sub, body)

        def _clock(mm: re.Match) -> str:
            h, m = int(mm.group(1)), int(mm.group(2))
            return f"{h}h{m:02d}" if m else str(h)

        body = re.sub(r"(?<!\d)(\d{1,2})[:：](\d{2})(?!\d)", _clock, body)
        if lang == "zh":
            tokens = _encode_zh(body)
        elif lang == "ja":
            tokens = _encode_cjk_like(body, "ja")
        else:
            tokens = _encode_spaced(body, lang)
        if punct:
            tokens = tokens + [punct]
        sentences.append(" ".join(t for t in tokens if t))
    return " ".join(s for s in sentences if s)


# ---------------------------------------------------------------------------
# 译码：FaFa → 人类语言
# ---------------------------------------------------------------------------
_ALL_OPS = set("→←:∧∨¬?!=><∈@#~«»{}()|…↑↓∵∴↔若虽请亦") | set(V2_OP_CHARS)
_VOCAB = {e[0] for e in LX.ENTRIES if len(e[0]) <= 3}


def _lex_fafa(text: str) -> List[str]:
    """把 FaFa 文本切为 token 序列（算符 / 词 / 原文 / 数字）。"""
    s = text.strip()
    if s[:1] in ("𝕱", "⟁"):
        s = s[1:].strip()
    out: List[str] = []
    i, n = 0, len(s)
    while i < n:
        ch = s[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "«":
            j = s.find("»", i + 1)
            if j < 0:
                out.append(s[i + 1:])
                break
            out.append(s[i + 1:j])
            i = j + 1
            continue
        if ch.isdigit():
            j = i
            while j < n and (s[j].isdigit() or (s[j] == ":" and j + 1 < n and s[j + 1].isdigit())):
                j += 1
            out.append(s[i:j])
            i = j
            continue
        if ch.isascii() and ch.isalpha():
            j = i
            while j < n and s[j].isascii() and (s[j].isalnum() or s[j] in "-_."):
                j += 1
            out.append(s[i:j])
            i = j
            continue
        if ch in _ALL_OPS:
            out.append(ch)
            i += 1
            continue
        # emoji
        if ord(ch) >= 0x1F000:
            out.append(ch)
            i += 1
            continue
        # 汉字/假名/谚文：最长 3 字查词表
        hit = None
        for L in range(min(3, n - i), 0, -1):
            piece = s[i:i + L]
            if piece in _VOCAB:
                hit = piece
                break
        if hit:
            out.append(hit)
            i += len(hit)
        else:
            out.append(ch)
            i += 1
    return out


def _ph(tok: str, lang: str) -> str:
    if tok in LX.OP_DISPLAY:
        return LX.OP_DISPLAY[tok].get(lang, LX.OP_DISPLAY[tok].get("en", tok))
    w = LX.DISPLAY.get(lang, {}).get(tok)
    if w:
        return w
    return LX.DISPLAY.get("en", {}).get(tok, tok)


_EN_OBJ = {"i": "me", "he": "him", "she": "her", "we": "us", "they": "them"}


def _decode_gloss(tokens: List[str], lang: str) -> str:
    compact = lang == "zh"
    out: List[str] = []
    i, n = 0, len(tokens)
    while i < n:
        tok = tokens[i]
        nxt = tokens[i + 1] if i + 1 < n else ""
        nxt2 = tokens[i + 2] if i + 2 < n else ""

        # 英文所有格：pron + ":" + n  → my / your / ...
        if lang == "en" and tok in LX.EN_POSSESSIVE and nxt == ":" and LX.POS_OF.get(nxt2) == "n":
            out.append(LX.EN_POSSESSIVE[tok])
            i += 2
            continue

        if tok == "→":
            i += 1
            continue
        if tok == ":":
            if lang == "en":
                if LX.POS_OF.get(nxt) == "adj":
                    out.append("is")
                else:
                    out.append("of")
            elif lang == "zh":
                out.append("是" if LX.POS_OF.get(nxt) == "adj" else "的")
            else:
                out.append(_ph(tok, lang))
            i += 1
            continue
        if tok == "=":
            if lang == "zh":
                out.append("是")
            else:
                out.append(_ph(tok, lang))
            i += 1
            continue
        if tok in ("?", "!"):
            if compact:
                out.append(_ph(tok, lang))
            else:
                if out:
                    out[-1] = out[-1] + _ph(tok, lang)
                else:
                    out.append(_ph(tok, lang))
            i += 1
            continue

        w = _ph(tok, lang)
        if w:
            if lang == "en" and tok in LX.EN_POSSESSIVE and i > 0 and LX.POS_OF.get(tokens[i - 1]) == "v":
                w = _EN_OBJ.get(w.lower(), w)
            out.append(w)
        i += 1

    if compact:
        text = "".join(out)
    else:
        text = re.sub(r"\s+", " ", " ".join(out)).strip()
        text = re.sub(r"\bi\b", "I", text)
        if text:
            text = text[0].upper() + text[1:]
    # 句末标点
    if text and text[-1] not in ".!?。！？؟":
        text += LX.FINAL_PUNCT.get(lang, ".")
    return text


def decode(fafa_text: str, lang: str = "zh") -> str:
    """确定性离线译码：FaFa（v1 或 v2 玄书）→ 目标语言。"""
    raw = (fafa_text or "").strip()
    src = unseal(raw) if looks_like_v2(raw) else raw
    if not src:
        raise ValueError("待译码的 FaFa 文本为空")
    if lang not in LX.LANGS and lang not in ("pt", "it"):
        lang = "zh"
    # 1) 短语表精确还原（原文 / 反封印后两种键都试）
    table = FAFA_TO_PHRASE.get(_fkey(raw)) or FAFA_TO_PHRASE.get(_fkey(src))
    if table:
        if lang in table:
            return table[lang]
        if "zh" in table:
            return table["zh"]
        if "en" in table:
            return table["en"]
    # 2) 词典逐词渲染
    tokens = _lex_fafa(src)
    return _decode_gloss(tokens, lang)


# ---------------------------------------------------------------------------
# 混合入口：规则优先，规则表达不了的可交给 LLM（由调用方决定）
# ---------------------------------------------------------------------------
def coverage(text: str, lang: str = "auto") -> float:
    """规则引擎对这段文本的「词典覆盖率」：已识别 token 占比（0~1）。"""
    if lang in (None, "", "auto"):
        lang = detect_lang(text)
    if lang == "zh":
        toks = _encode_zh(text)
    elif lang == "ja":
        toks = _encode_cjk_like(text, "ja")
    else:
        toks = _encode_spaced(text, lang)
    if not toks:
        return 0.0
    known = sum(1 for t in toks if not (t.startswith("«") and t.endswith("»")))
    return known / len(toks)