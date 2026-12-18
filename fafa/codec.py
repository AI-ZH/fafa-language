"""FaFa 转换器核心：encode / decode / probe / auto。"""
from __future__ import annotations

import re
from typing import Optional, Tuple

from . import prompts
from .llm import Config, LLMError, chat
from .spec import OP_CHARS, check, language_name


def _clean_fafa(out: str) -> str:
    """清理模型偶尔加上的代码块 / 引号 / 前缀标签。"""
    s = (out or "").strip()
    # 去掉 ``` 围栏
    fence = re.match(r"^```[a-zA-Z0-9_-]*\s*\n?(.*?)\n?```$", s, flags=re.S)
    if fence:
        s = fence.group(1).strip()
    # 去掉「FaFa: / 输出：」之类前缀
    s = re.sub(r"^(?:FaFa|FAFA|fafa|输出|Output|答案)\s*[:：]\s*", "", s).strip()
    # 去掉整段包裹的引号
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("\"", "'", "“", "‘"):
        s = s[1:-1].strip()
    elif len(s) >= 2 and s[0] == "“" and s[-1] == "”":
        s = s[1:-1].strip()
    elif len(s) >= 2 and s[0] == "‘" and s[-1] == "’":
        s = s[1:-1].strip()
    # 去掉行尾句号（FaFa 不写句号）
    s = s.rstrip("。").strip()
    return s


def encode(text: str, cfg: Config, temperature: Optional[float] = None) -> str:
    """任意人类语言文本 → FaFa。"""
    src = (text or "").strip()
    if not src:
        raise ValueError("待转写文本为空")
    messages = [
        {"role": "system", "content": prompts.ENCODE_SYSTEM},
        {"role": "user", "content": src},
    ]
    return _clean_fafa(chat(messages, cfg, temperature=temperature))


def decode(fafa_text: str, cfg: Config, target: str = "zh", temperature: Optional[float] = None) -> str:
    """FaFa → 指定目标语言（默认简体中文）。带规范提示的稳健译码。"""
    src = (fafa_text or "").strip()
    if not src:
        raise ValueError("待译码的 FaFa 文本为空")
    messages = [
        {"role": "system", "content": prompts.decode_system(target)},
        {"role": "user", "content": src},
    ]
    return chat(messages, cfg, temperature=temperature).strip()


def probe(fafa_text: str, cfg: Config, target: str = "zh", temperature: Optional[float] = None) -> str:
    """零样本探针：不提供任何语法表 / 示例，只问「这段话什么意思」。

    用来验证 FaFa 的核心主张 —— 模型一看就懂，不需要额外提示词或材料支撑。
    """
    src = (fafa_text or "").strip()
    if not src:
        raise ValueError("待探测的 FaFa 文本为空")
    messages = [{"role": "user", "content": prompts.probe_message(src, target)}]
    return chat(messages, cfg, temperature=temperature).strip()


def looks_like_fafa(text: str) -> bool:
    """启发式判断一段文本是否更像 FaFa（用于 REPL / auto 选择方向）。

    规则：含有 FaFa 算符字符或 emoji 象符，且离线校验通过，视为 FaFa。
    """
    s = (text or "").strip()
    if not s:
        return False
    has_op = any(ch in OP_CHARS for ch in s)
    res = check(s)
    has_picto = res.counts.get("emoji", 0) > 0
    # 含算符基本可以判定；纯 emoji 也算；否则不是
    return res.ok and (has_op or has_picto)


def auto(text: str, cfg: Config, target: str = "zh", temperature: Optional[float] = None) -> Tuple[str, str]:
    """自动判断方向：像 FaFa → 译码；否则 → 转写为 FaFa。

    返回 (direction, output)，direction ∈ {"decode", "encode"}。
    """
    s = (text or "").strip()
    if not s:
        raise ValueError("文本为空")
    if looks_like_fafa(s):
        return "decode", decode(s, cfg, target=target, temperature=temperature)
    return "encode", encode(s, cfg, temperature=temperature)