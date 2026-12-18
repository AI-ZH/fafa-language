"""FaFa（发发）— 写给大语言模型的极简语义语言，以及它的双向转换器。

>>> from fafa import encode, decode          # 默认规则引擎：离线、确定性、不依赖 AI 模型
>>> fa = encode("猫在垫子上。")               # '🐱@垫'
>>> decode("🐱@垫", target="en")              # 'The cat is on the mat.'
>>> from fafa import seal, unseal             # v2「玄书」表层：一封印，人类更难一眼看懂
>>> seal("吾→爱→汝")                          # '卬↦慕↦爾'
"""
from __future__ import annotations

__version__ = "2.0.0"
__all__ = [
    "__version__", "SPEC_VERSION", "SIGIL", "SIGIL_V2",
    "Config", "LLMError", "resolve_config", "chat",
    "encode", "decode", "probe", "auto", "looks_like_fafa",
    "seal", "unseal", "looks_like_v2",
    "check", "CheckResult", "cheatsheet", "language_name", "LANGUAGES",
    "OPERATORS", "SAMPLES",
]

from .spec import (
    SPEC_VERSION, SIGIL, SIGIL_V2, CheckResult, LANGUAGES, OPERATORS,
    check, cheatsheet, language_name,
)
from .llm import Config, LLMError, chat, resolve_config
from .codec import auto, decode, encode, looks_like_fafa, probe
from .xuan import looks_like_v2, seal, unseal
from .samples import SAMPLES