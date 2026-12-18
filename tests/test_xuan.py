"""FaFa v2「玄书」表层测试：机械可逆、确定性、无 emoji、与 v1 语义等价。"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa import xuan  # noqa: E402
from fafa.samples import SAMPLES  # noqa: E402
from fafa.spec import check  # noqa: E402


def test_seal_basic_samples():
    assert xuan.seal("🐱@垫") == "貓@氈"
    assert xuan.seal("吾→爱→汝") == "卬↦慕↦爾"
    assert xuan.seal("吾¬知") == "卬¬悉"
    assert xuan.seal("知=力") == "悉≡勁"
    assert xuan.seal("若明雨∴吾¬往") == "若翌霪∴卬¬徂"


def test_seal_ops_and_brackets():
    sealed = xuan.seal("«新项目»:进度")
    assert "⟪" in sealed and "⟫" in sealed and "∷" in sealed
    assert "→" not in sealed and ":" not in sealed


def test_unseal_is_inverse_on_samples():
    for s in SAMPLES:
        v1 = s["fafa"]
        v2 = xuan.seal(v1)
        # 无 emoji：玄书表层全部是汉字 / 玄符 / 数字 / 拉丁
        assert not any(ord(ch) >= 0x1F000 for ch in v2), (s["id"], v2)
        # 幂等：再封一次不变
        assert xuan.seal(xuan.unseal(v2)) == v2
        # 合法 FaFa
        assert check(v2).ok, (s["id"], check(v2).errors)


def test_unseal_then_seal_stable():
    for s in SAMPLES:
        v1 = s["fafa"]
        v2 = xuan.seal(v1)
        back = xuan.unseal(v2)
        assert xuan.seal(back) == v2  # 多对一别名收敛后稳定
        assert len(back) >= 1


def test_unseal_aliases_canonical():
    # 你/汝 同封为 爾；反封印取规范形 汝
    assert xuan.unseal("爾") == "汝"
    assert xuan.unseal("卬") == "吾"
    assert xuan.unseal("渠") == "彼"
    assert xuan.unseal("↦") == "→"
    assert xuan.unseal("⟪甲⟫") == "«甲»"


def test_looks_like_v2():
    assert xuan.looks_like_v2("⟁...")
    assert xuan.looks_like_v2("卬↦慕↦爾")
    assert xuan.looks_like_v2("貓@氈")
    assert not xuan.looks_like_v2("🐱@垫")
    assert not xuan.looks_like_v2("吾→爱→汝")


def test_idempotent_seal():
    for s in SAMPLES:
        v2 = xuan.seal(s["fafa"])
        assert xuan.seal(v2) == v2


def test_seal_is_deterministic():
    x = "今15@会议室 吾等→议«新项目»:进度"
    assert xuan.seal(x) == xuan.seal(x)
    assert xuan.seal("") == ""


def test_table_markdown():
    md = xuan.seal_table_markdown()
    assert "v1 义符" in md and "吾" in md and "卬" in md