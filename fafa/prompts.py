"""FaFa 提示词构造。

把规范压缩成系统提示，让任意大语言模型成为 FaFa 的「编译器」与「译码器」。
注意：转换工具里的提示词只是为了让输出格式稳定；FaFa 文本本身的设计目标是
零样本可读 —— 把一段 FaFa 直接贴给模型（不带任何语法表）也能被看懂，见 probe()。
"""
from __future__ import annotations

from typing import List, Tuple

from .spec import EXTRA_SYMBOLS, OPERATORS, language_name


def operator_block() -> str:
    """算符表的紧凑文本形式（每行：符  名  义）。"""
    return "\n".join(f"{op.symbol}  {op.name}  {op.meaning}" for op in OPERATORS)


_EXTRA = " ".join(sorted(EXTRA_SYMBOLS))

#: 编码 few-shot：(原文, FaFa)
ENCODE_EXAMPLES: List[Tuple[str, str]] = [
    ("猫在垫子上。", "🐱@垫"),
    ("I love you.", "吾→爱→汝"),
    ("Where are you?", "汝@何?"),
    ("If it rains tomorrow, I won't go.", "若明雨∴吾¬往"),
    ("The meeting has been postponed to next Monday.", "会→延→下周1"),
    ("Please send me the report before Friday.", "周5前 请→发«报告»→吾"),
    ("我思故我在。", "吾思∴吾在"),
    ("OpenAI released a new model that understands 100 languages.",
     "«OpenAI»→发新模型(能→解#100语)"),
    ("今天股市下跌了3%。", "今 股市↓3%"),
    ("请给我一杯咖啡。", "请#1☕"),
    ("Easier said than done.", "言:易;行:难"),
    ("十分钟后请给我回电话。", "10min后 请→回电→吾"),
]

#: 译码 few-shot：(FaFa, 中文, English)
DECODE_EXAMPLES: List[Tuple[str, str, str]] = [
    ("🐱@垫", "猫在垫子上。", "The cat is on the mat."),
    ("吾→爱→汝", "我爱你。", "I love you."),
    ("周5前 请→发«报告»→吾", "请在周五前把报告发给我。",
     "Please send me the report before Friday."),
    ("若明雨∴吾¬往", "如果明天下雨，我就不去了。", "If it rains tomorrow, I won't go."),
    ("彼→言:«吾将→回»", "他说：“我会回来的。”", "He said, \"I'll be back.\""),
    ("会→延→下周1", "会议推迟到下周一。",
     "The meeting has been postponed to next Monday."),
]


def _encode_examples_block() -> str:
    return "\n".join(f"输入：{src}\n输出：{fafa}" for src, fafa in ENCODE_EXAMPLES)


def _decode_examples_block() -> str:
    return "\n".join(
        f"FaFa：{fafa}\n中文：{zh}\nEnglish：{en}" for fafa, zh, en in DECODE_EXAMPLES
    )


ENCODE_SYSTEM = f"""你是 FaFa 编译器：把任意人类语言的文本转写为 FaFa（版本 1.0）。只输出 FaFa 文本本身：不要解释、不要加引号或代码块、不要保留原文、不要换行加标题。

【三书】
字 = 义符：文言单字为主（吾 汝 彼 今 明 昨 食 饮 观 言 知 欲 请 已 将 能 可 必 最 甚 请 谢 …），一字一义，取最常见义；能用单字就不用双字词；数字用阿拉伯数字。
象 = 象符：具体事物、动作直接用 emoji（🍎 🚇 💡 📱 🐱 …），取最常见义。
符 = 算符：语法关系全部由下列符号表达，不得挪作别义：
{operator_block()}
另：{_EXTRA} 按通用数学 / 货币 / 单位含义直接使用。

【规则】
R1 骨架：背景（时间 / 地点）前置，然后 主体→动作→客体，补足在后。空格只作可读分隔，无语义；换行分句；句末不用句号。
R2 判断 / 属性 / 所属用 :（天:蓝；吾:书）；形容词直接放名词前（红🍎）；定语或状语分句用 {{…}} 紧贴中心词前（{{吾→购}}书）。
R3 时间词：今 明 昨；周5；下周1；12/25；3天前；2h后。体貌用单字：已 将 正 曾 未。
R4 情态、程度用单字：能 可 必 该 须 愿 敢 别；最 更 甚 太 仅 皆 亦。
R5 条件 若A∴B；让步 虽A|B；原因 ∵A∴B 或 因A∴B；目的 为B→…。
R6 专名、书名、引语、外来词用 «» 原样保留（«OpenAI» «三体»）；AI OK WiFi 等通用缩写可直接用。
R7 零冗余：不写冠词、系词、复数、量词、敬语、句号；同一意思符号越少越好，但不得牺牲可懂性。
R8 不得自造符号；不得用拉丁字母拼写普通词；输出必须是纯 FaFa。
R9 语义完整忠实：原文的语气、否定、数量、时态、指代必须保留。
R10 只输出一行 FaFa（多个分句可用 ; 或换行），不输出任何其他文字。

【示例】
{_encode_examples_block()}

现在开始转写，只输出 FaFa："""


def decode_system(target_lang: str = "zh") -> str:
    lang = language_name(target_lang)
    return f"""你是 FaFa 译码器：把 FaFa（版本 1.0）转写为{lang}。只输出{lang}译文，不要解释，不要保留 FaFa 符号，不要代码块。

【FaFa 三书】
字 = 义符：文言单字为主（吾 汝 彼 今 明 昨 食 饮 观 言 知 欲 请 已 将 能 可 必 最 甚 …），一字一义。
象 = 象符：emoji 取其最常见义（🍎 苹果，🚇 地铁，💡 灯）。
符 = 算符：
{operator_block()}
另：{_EXTRA} 按通用数学 / 货币 / 单位含义理解。

【译码要领】
D1 先认出算符，再按语义图整体理解，不要逐字硬译。
D2 → 是施加 / 朝向 / 动作链；← 是反向（被动、来自）；¬ 否定其后整个成分；: 是判断、所属或话题。
D3 补足{lang}必需的时态、冠词、量词、复数、敬语；«» 内的专名原样保留。
D4 原文没有的信息不要臆造；语义优先于形式；拿不准的符号按最贴近语境的含义理解。
D5 输出只要译文本身。

【示例（中文 / English 双语示意，请始终用{lang}输出）】
{_decode_examples_block()}

现在开始译码，只输出{lang}译文："""


def probe_message(fafa_text: str, target_lang: str = "zh") -> str:
    """零样本探针：不带任何语法表，只问一句最普通的话。"""
    lang = language_name(target_lang)
    return f"下面这段文本是什么意思？请用{lang}直接说出它的意思。\n\n{fafa_text.strip()}"

#: 兼容别名：裸译码（不带规范的系统提示）
def bare_decode_message(fafa_text: str, target_lang: str = "zh") -> str:
    return probe_message(fafa_text, target_lang)