"""提示词构造测试：保证算符表、示例与规范一致。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa import prompts  # noqa: E402
from fafa.spec import OPERATORS, check  # noqa: E402


def test_encode_prompt_lists_every_operator():
    for op in OPERATORS:
        assert op.symbol in prompts.ENCODE_SYSTEM


def test_decode_prompt_target_language_and_operators():
    p = prompts.decode_system("en")
    assert "English" in p and "只输出English译文" in p
    for op in OPERATORS:
        assert op.symbol in p
    assert "简体中文" in prompts.decode_system("zh")


def test_fewshot_examples_are_valid_fafa():
    for src, fafa in prompts.ENCODE_EXAMPLES:
        assert check(fafa).ok, f"few-shot 输出不合法: {fafa}"
        assert src
    for fafa, zh, en in prompts.DECODE_EXAMPLES:
        assert check(fafa).ok
        assert zh and en


def test_probe_message_is_bare():
    msg = prompts.probe_message("🐱@垫")
    assert "🐱@垫" in msg
    assert "算符" not in msg and "三书" not in msg  # 不带任何语法表
    assert "简体中文" in msg
    assert "English" in prompts.probe_message("🐱@垫", "en")