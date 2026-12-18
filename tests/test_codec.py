"""codec 单元测试（用假 chat 函数，不联网）。"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa import codec  # noqa: E402
from fafa.llm import Config  # noqa: E402

CFG = Config(api_key="x", base_url="http://127.0.0.1:1/v1", model="m")


def test_clean_fafa():
    assert codec._clean_fafa("```\n🐱@垫。\n```") == "🐱@垫"
    assert codec._clean_fafa("```fafa\n吾→爱→汝\n```") == "吾→爱→汝"
    assert codec._clean_fafa("FaFa: 吾→爱→汝") == "吾→爱→汝"
    assert codec._clean_fafa("“吾→爱→汝”") == "吾→爱→汝"
    assert codec._clean_fafa("  🐱@垫  ") == "🐱@垫"


def test_encode_builds_messages(monkeypatch):
    seen = {}

    def fake_chat(messages, cfg, temperature=None):
        seen["messages"] = messages
        return "🐱@垫"

    monkeypatch.setattr(codec, "chat", fake_chat)
    out = codec.encode("猫在垫子上。", CFG, engine="llm")
    assert out == "🐱@垫"
    assert seen["messages"][0]["role"] == "system"
    assert "FaFa 编译器" in seen["messages"][0]["content"]
    assert seen["messages"][1] == {"role": "user", "content": "猫在垫子上。"}


def test_encode_rejects_empty():
    with pytest.raises(ValueError):
        codec.encode("   ", CFG)


def test_decode_respects_target(monkeypatch):
    seen = {}

    def fake_chat(messages, cfg, temperature=None):
        seen["messages"] = messages
        return "The cat is on the mat."

    monkeypatch.setattr(codec, "chat", fake_chat)
    out = codec.decode("🐱@垫", CFG, target="en", engine="llm")
    assert out == "The cat is on the mat."
    assert "English" in seen["messages"][0]["content"]
    assert seen["messages"][1]["content"] == "🐱@垫"


def test_probe_has_no_spec(monkeypatch):
    seen = {}

    def fake_chat(messages, cfg, temperature=None):
        seen["messages"] = messages
        return "猫在垫子上。"

    monkeypatch.setattr(codec, "chat", fake_chat)
    out = codec.probe("🐱@垫", CFG)
    assert out == "猫在垫子上。"
    assert len(seen["messages"]) == 1  # 只有一条用户消息，没有任何系统提示
    assert seen["messages"][0]["role"] == "user"
    assert "三书" not in seen["messages"][0]["content"]
    assert "算符" not in seen["messages"][0]["content"]


def test_looks_like_fafa():
    assert codec.looks_like_fafa("貓@氈")
    assert codec.looks_like_fafa("⟁卬↦慕↦爾")
    assert codec.looks_like_fafa("🐱@垫")
    assert codec.looks_like_fafa("吾→爱→汝")
    assert codec.looks_like_fafa("𝕱 会→延→下周1")
    assert not codec.looks_like_fafa("今天天气很好。")
    assert not codec.looks_like_fafa("Hello world")
    assert not codec.looks_like_fafa("")
    assert not codec.looks_like_fafa("こんにちは")
    assert not codec.looks_like_fafa("我很熟悉这个地方")  # 含玄字「悉」但仍是普通自然语言


def test_auto_direction_rule_offline():
    d1, o1 = codec.auto("🐱@垫")
    assert d1 == "decode" and "猫" in o1
    d2, o2 = codec.auto("猫在垫子上。")
    assert d2 == "encode" and o2 == "🐱@垫"
    d3, o3 = codec.auto("貓@氈")
    assert d3 == "decode" and "猫" in o3


def test_auto_direction(monkeypatch):
    calls = []

    def fake_chat(messages, cfg, temperature=None):
        calls.append(messages[-1]["content"])
        if messages[0]["role"] == "system" and "译码器" in messages[0]["content"]:
            return "猫在垫子上。"
        if messages[0]["role"] == "system":
            return "🐱@垫"
        return "probe"

    monkeypatch.setattr(codec, "chat", fake_chat)
    d1, o1 = codec.auto("🐱@垫", CFG, engine="llm")
    assert d1 == "decode" and o1 == "猫在垫子上。"
    d2, o2 = codec.auto("猫在垫子上。", CFG, engine="llm")
    assert d2 == "encode" and o2 == "🐱@垫"