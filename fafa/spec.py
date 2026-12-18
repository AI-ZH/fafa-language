"""FaFa 语言核心定义：算符表、语言表、离线校验器（v1.0 标准形式 + v2.0 玄书表层）。

仅使用 Python 标准库。规范全文见仓库根目录 SPEC.md。
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

SPEC_VERSION = "2.0"
SIGIL = "𝕱"  # v1 徽记，可置于全文开头，无语义
SIGIL_V2 = "⟁"  # v2「玄书」徽记

from .xuan import SIGIL_V2 as _SIGIL_V2, V2_OP_CHARS, XUAN_OP_MAP  # noqa: E402

SIGIL_V2 = _SIGIL_V2


@dataclass(frozen=True)
class Operator:
    symbol: str
    name: str
    meaning: str
    example: str


#: FaFa v1.0 全部 26 个算符（唯一权威定义，提示词与速查表均由此生成）
OPERATORS: Tuple[Operator, ...] = (
    Operator("→", "施向", "左方作用于 / 朝向 / 转为右方；串联连续动作", "吾→爱→汝"),
    Operator("←", "受自", "→ 的反向：右方施于左方（被动）；来自右方", "吾←责←彼"),
    Operator(":", "判断", "A 是 B；A 的 B（属性 / 所属 / 话题）", "天:蓝"),
    Operator("∧", "合取", "与；和（并列）", "🍎∧🍌"),
    Operator("∨", "析取", "或", "茶∨☕"),
    Operator("¬", "否定", "不；没；非（否定紧随其后的成分）", "吾¬知"),
    Operator("?", "疑问", "问（置于所问分句或疑问点之后）", "汝@何?"),
    Operator("!", "感叹", "感叹；祈使；强调", "诺!"),
    Operator("∵", "原因", "因为", "∵雨∴地湿"),
    Operator("∴", "结果", "所以；于是", "吾思∴吾在"),
    Operator("↔", "相互", "互相；彼此；互换；对照", "吾↔彼→爱"),
    Operator("=", "等同", "是；等于；就是", "知=力"),
    Operator(">", "胜过", "比……更……", "吾:高>彼"),
    Operator("<", "不及", "比……更不……；少于", "此:价<彼"),
    Operator("∈", "所在", "在……里；属于；参与", "吾∈家"),
    Operator("@", "时地", "在（某时刻 / 某地点 / 某方位点）", "今15@会议室"),
    Operator("#", "数量", "数量（置于数词或量词前）", "#3🍎"),
    Operator("~", "大约", "大约；大概；像；将近", "~3h"),
    Operator("«»", "专名", "原样保留：专名、书名、引语、外来语", "«OpenAI»"),
    Operator("{}", "修饰", "修饰块：定语 / 状语分句，紧贴中心词之前", "{吾→购}书"),
    Operator("()", "补注", "插入语；补充说明", "AI(能→算)"),
    Operator(";", "并句", "分句并列", "言:易;行:难"),
    Operator("|", "转折", "但；然而", "虽雨|吾→往"),
    Operator("…", "省略", "等等；省略；话未说完", "🍎🍌…"),
    Operator("↑", "上升", "增加；上升；向上", "价↑5%"),
    Operator("↓", "下降", "减少；下降；向下", "股市↓3%"),
)

OPERATOR_SYMBOLS = frozenset(op.symbol for op in OPERATORS)

#: v1 算符用到的单个字符（用于字符级分类与校验）
OP_CHARS = frozenset("→←:∧∨¬?!∵∴↔=><∈@#~«»{}()|…↑↓;")

#: v1 + v2 全部算符字符
ALL_OP_CHARS = OP_CHARS | V2_OP_CHARS

#: 按通用数学 / 货币 / 单位含义直接使用的附加符号
EXTRA_SYMBOLS = frozenset("+−-×÷%°℃¥$€£≈±")

#: 成对符号（v1 与 v2）
PAIRS = {"«": "»", "{": "}", "(": ")", "⟪": "⟫", "⟦": "⟧"}
_CLOSERS = {v: k for k, v in PAIRS.items()}

#: 允许的普通标点（无语义，等价于空格或停顿）
PUNCT = frozenset("。，、；：！？.,:!?…—–·\"'“”‘’()[]【】《》¿¡")


# ---------------------------------------------------------------------------
# 常用语言代码表（"全球主流语言"）
# ---------------------------------------------------------------------------
LANGUAGES: Dict[str, str] = {
    "zh": "简体中文", "zh-cn": "简体中文", "zh-tw": "繁體中文", "zh-hant": "繁體中文",
    "yue": "粵語", "en": "English", "ja": "日本語", "ko": "한국어",
    "fr": "Français", "de": "Deutsch", "es": "Español", "pt": "Português",
    "it": "Italiano", "ru": "Русский", "uk": "Українська", "ar": "العربية",
    "fa": "فارسی", "he": "עברית", "tr": "Türkçe", "hi": "हिन्दी",
    "bn": "বাংলা", "ur": "اردو", "th": "ไทย", "vi": "Tiếng Việt",
    "id": "Bahasa Indonesia", "ms": "Bahasa Melayu", "fil": "Filipino",
    "my": "မြန်မာဘာသာ", "km": "ភាសាខ្មែរ", "lo": "ພາສາລາວ", "nl": "Nederlands",
    "pl": "Polski", "cs": "Čeština", "sk": "Slovenčina", "hu": "Magyar",
    "ro": "Română", "bg": "Български", "el": "Ελληνικά", "sv": "Svenska",
    "da": "Dansk", "no": "Norsk", "fi": "Suomi", "et": "Eesti",
    "lv": "Latviešu", "lt": "Lietuvių", "sl": "Slovenščina", "hr": "Hrvatski",
    "sr": "Српски", "sw": "Kiswahili", "af": "Afrikaans", "nl-be": "Nederlands",
}

#: 解码时的默认目标语言
DEFAULT_DECODE_LANG = "zh"


def language_name(code_or_name: str) -> str:
    """把语言代码解析为写给模型看的语言名称；未知输入原样返回（允许自然语言）。"""
    key = (code_or_name or "").strip()
    return LANGUAGES.get(key.lower(), key or LANGUAGES[DEFAULT_DECODE_LANG])


# ---------------------------------------------------------------------------
# 字形 / 字符分类
# ---------------------------------------------------------------------------
def _is_han(ch: str) -> bool:
    o = ord(ch)
    return 0x3400 <= o <= 0x4DBF or 0x4E00 <= o <= 0x9FFF or o == 0x3007  # 含「〇」


def graphemes(text: str) -> List[str]:
    """近似按字素簇切分（正确处理 emoji ZWJ 序列、肤色、变体选择符、国旗）。"""
    out: List[str] = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        i += 1
        if 0x1F1E6 <= ord(ch) <= 0x1F1FF and i < n and 0x1F1E6 <= ord(text[i]) <= 0x1F1FF:
            out.append(ch + text[i])
            i += 1
            continue
        cluster = ch
        while i < n:
            nxt = text[i]
            o = ord(nxt)
            if nxt == "\u200d":  # ZWJ：把下一个字符粘进来
                cluster += nxt
                i += 1
                if i < n:
                    cluster += text[i]
                    i += 1
                continue
            if nxt == "\ufe0f" or 0x1F3FB <= o <= 0x1F3FF or unicodedata.combining(nxt):
                cluster += nxt
                i += 1
                continue
            break
        out.append(cluster)
    return out


def classify(cluster: str) -> str:
    """把一个字素簇归入 FaFa 的字符类别。"""
    ch = cluster[0]
    if cluster.isspace():
        return "space"
    if ch == SIGIL or ch == SIGIL_V2:
        return "sigil"
    if ch in ALL_OP_CHARS:
        return "op"
    if ch in EXTRA_SYMBOLS:
        return "extra"
    if ch.isdigit():
        return "digit"
    if _is_han(ch):
        return "han"  # 字（义符）
    if ch in PUNCT:
        return "punct"
    if ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
        return "latin"  # 仅限通用缩写 / 单位 / 专名
    o = ord(ch)
    if o >= 0x1F000 or unicodedata.category(ch) == "So":
        return "emoji"  # 象（象符）
    return "other"


# ---------------------------------------------------------------------------
# 校验器
# ---------------------------------------------------------------------------
@dataclass
class CheckResult:
    ok: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    symbols: int = 0  # 不计空白与标点的符号数
    counts: Dict[str, int] = field(default_factory=dict)
    is_v2: bool = False


_CATEGORY_NAMES = {
    "han": "字(义符)", "emoji": "象(象符)", "op": "符(算符)", "extra": "数理符号",
    "digit": "数字", "latin": "拉丁字母", "other": "未知字符",
}


def check(text: str) -> CheckResult:
    """离线校验一段文本是否像合法的 FaFa，并给出符号统计。

    不连通任何模型，纯规则检查：括号配对、未知字符、符号计数。
    """
    res = CheckResult(ok=True)
    s = (text or "").strip()
    for sig in (SIGIL, SIGIL_V2):
        if s.startswith(sig):
            s = s[len(sig):].lstrip()
            break
    if not s:
        res.ok = False
        res.errors.append("文本为空")
        return res

    # 1) 成对符号配平
    stack: List[Tuple[str, int]] = []
    for idx, ch in enumerate(s):
        if ch in PAIRS:
            stack.append((ch, idx))
        elif ch in _CLOSERS:
            want = _CLOSERS[ch]
            if not stack or stack[-1][0] != want:
                res.errors.append(f"第 {idx + 1} 个字符 '{ch}' 没有匹配的 '{want}'")
            else:
                stack.pop()
    for opener, idx in stack:
        res.errors.append(f"第 {idx + 1} 个字符 '{opener}' 缺少配对的 '{PAIRS[opener]}'")

    # 2) 字符分类与计数
    clusters = graphemes(s)
    unknown: List[str] = []
    symbols = 0
    counts: Dict[str, int] = {}
    for c in clusters:
        kind = classify(c)
        if kind in ("space", "punct", "sigil"):
            continue
        symbols += 1
        counts[kind] = counts.get(kind, 0) + 1
        if kind == "other":
            unknown.append(c)
    res.symbols = symbols
    res.counts = counts

    if symbols == 0:
        res.errors.append("没有任何语义符号")
    if not (counts.get("op") or counts.get("emoji")):
        res.errors.append("缺少算符或象符：这段文本更像普通自然语言，不是 FaFa")
    res.is_v2 = bool(any(ch in V2_OP_CHARS for ch in s))
    if unknown:
        uniq = "".join(dict.fromkeys(unknown))
        res.warnings.append(f"出现未识别的字符（可能不在 FaFa 字符集内）: {uniq}")
    res.ok = len(res.errors) == 0
    return res


def describe_counts(counts: Dict[str, int]) -> str:
    parts = [f"{_CATEGORY_NAMES.get(k, k)} {v}" for k, v in counts.items()]
    return "，".join(parts) if parts else "无"


def _to_v2_symbol(sym: str) -> str:
    if sym in XUAN_OP_MAP:
        return XUAN_OP_MAP[sym]
    return "".join(XUAN_OP_MAP.get(c, c) for c in sym)


def cheatsheet(script: str = "v1") -> str:
    """生成一页纸速查表（fafa spec 的输出）。script="v2" 输出玄书表层符号。"""
    v2 = script == "v2"
    sigil = SIGIL_V2 if v2 else SIGIL
    lines: List[str] = []
    if v2:
        lines.append(f"FaFa v{SPEC_VERSION}「玄书」速查表 — 同 v1 语义内核，换成冷僻表层")
    else:
        lines.append(f"FaFa v{SPEC_VERSION} 速查表 —「文言的字 · emoji 的象 · 逻辑的符」")
    lines.append("=" * 56)
    lines.append("徽记: " + sigil + "（可置于全文开头，无语义）")
    lines.append("骨架: [时地背景] 主体→动作→客体 [补足]   空格只作分隔，换行分句，句号可省")
    lines.append("")
    lines.append("【算符】")
    lines.append(f"{'符':<3}{'名':<5}义")
    for op in OPERATORS:
        sym = _to_v2_symbol(op.symbol) if v2 else op.symbol
        ex = _whole_seal(op.example) if v2 else op.example
        lines.append(f"{sym:<3}{op.name:<5}{op.meaning}  例: {ex}")
    lines.append("")
    lines.append("【数理 / 单位】 " + " ".join(sorted(EXTRA_SYMBOLS)))
    if v2:
        lines.append("【玄书】 字=冷僻玄字（朕/卬/爾/渠/悉/惟/曰/徂/堪/毋/冇…） 符=上表玄符；已去 emoji")
        lines.append("【可逆】 unseal(seal(x)) ≡ x；多对一别名（如 你/汝→爾）回退到首个规范写法")
        lines.append("【用法】 fafa seal / fafa unseal；encode/decode 自动识别两种表层")
    else:
        lines.append("【三书】 字=文言单字义符（一字一义） 象=emoji 象符 符=上表算符；数字用 0-9")
        lines.append("【零冗余】 无冠词、无系词、无复数、无量词、无时态屈折、无敬语")
        lines.append("【体貌】 已 将 正 曾 未    【情态】 能 可 必 该 须 愿 敢 别    【程度】 最 更 甚 太 仅 皆 亦")
        lines.append("【时间】 今 明 昨 / 周5 / 下周1 / 12/25 / 3天前 / 2h后")
        lines.append("【专名】 «OpenAI» «三体»；通用缩写 AI OK WiFi 可直接用")
        lines.append("【玄书】 v2 表层：fafa spec --v2 / fafa seal / fafa unseal")
    return "\n".join(lines)


def _whole_seal(text: str) -> str:
    from .xuan import seal
    return seal(text)
