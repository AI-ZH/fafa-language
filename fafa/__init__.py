"""FaFa（发发）— 写给大语言模型的极简语义语言，以及它的双向转换器。

>>> from fafa import encode, decode, Config, resolve_config
>>> cfg = resolve_config()            # 读 FAFA_API_KEY / FAFA_BASE_URL / FAFA_MODEL
>>> fa = encode("猫在垫子上。", cfg)   # '🐱@垫'
>>> decode("🐱@垫", cfg, target="en")  # 'The cat is on the mat.'
"""
from __future__ import annotations

__version__ = "1.0.0"
__all__ = [
    "__version__", "SPEC_VERSION", "SIGIL",
    "Config", "LLMError", "resolve_config", "chat",
    "encode", "decode", "probe", "auto", "looks_like_fafa",
    "check", "CheckResult", "cheatsheet", "language_name", "LANGUAGES",
    "OPERATORS", "SAMPLES",
]

from .spec import (
    SPEC_VERSION, SIGIL, CheckResult, LANGUAGES, OPERATORS,
    check, cheatsheet, language_name,
)
from .llm import Config, LLMError, chat, resolve_config
from .codec import auto, decode, encode, looks_like_fafa, probe
from .samples import SAMPLES