"""spec / samples 单元测试。"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa import spec, samples  # noqa: E402
from fafa.spec import check, classify, graphemes  # noqa: E402


def test_operator_table_unique_and_complete():
    symbols = [op.symbol for op in spec.OPERATORS]
    assert len(symbols) == len(set(symbols)) == 26
    assert set(symbols) == set(spec.OPERATOR_SYMBOLS)
    for op in spec.OPERATORS:
        assert op.name and op.meaning and op.example
        assert check(op.example).ok, f"算符示例不合法: {op.symbol} → {op.example}"


def test_check_valid_fafa():
    r = check("🐱@垫")
    assert r.ok and r.symbols == 3
    assert r.counts == {"emoji": 1, "op": 1, "han": 1}


def test_check_sigil_ignored():
    assert check("𝕱 吾→爱→汝").ok
    assert check("𝕱 吾→爱→汝").symbols == 5


def test_check_empty_and_plain_text_rejected():
    assert not check("").ok
    assert not check("   ").ok
    assert not check("hello world").ok
    assert not check("今天天气很好").ok  # 纯自然语言不算 FaFa


def test_check_brackets():
    assert check("«OpenAI»→发新模型").ok
    assert not check("«OpenAI→发新模型").ok
    assert not check("{吾→购书").ok
    assert not check("吾→购书)").ok
    assert check("{吾→购}书").ok
    assert check("AI(能→算)").ok


def test_check_warns_unknown_chars():
    r = check("吾→ok→こんにちは")
    assert r.ok  # 警告不是错误
    assert any("未识别" in w for w in r.warnings)


def test_graphemes_and_classify():
    assert graphemes("🐱@垫") == ["🐱", "@", "垫"]
    assert len(graphemes("👨‍👩‍👧‍👦")) == 1
    assert len(graphemes("🇨🇳")) == 1
    assert classify("→") == "op"
    assert classify("🐱") == "emoji"
    assert classify("垫") == "han"
    assert classify("5") == "digit"
    assert classify("A") == "latin"
    assert classify("¥") == "extra"


def test_language_resolution():
    assert spec.language_name("zh") == "简体中文"
    assert spec.language_name("EN") == "English"
    assert spec.language_name("ja") == "日本語"
    assert spec.language_name("klingon") == "klingon"  # 未知输入原样透传
    assert spec.language_name("") == "简体中文"


def test_cheatsheet_contains_all_operators():
    sheet = spec.cheatsheet()
    for op in spec.OPERATORS:
        assert op.symbol in sheet


def test_official_samples_are_valid():
    ids = set()
    for s in samples.SAMPLES:
        assert s["id"] not in ids
        ids.add(s["id"])
        assert s["zh"] and s["en"]
        r = check(s["fafa"])
        assert r.ok, f"样例 {s['id']} 校验失败: {r.errors}"
        limit = 24 if "«" in s["fafa"] else 20  # 专名按字符计会略多
        assert r.symbols <= limit, f"样例 {s['id']} 不够简短: {r.symbols}"


def test_examples_json_in_sync():
    path = ROOT / "examples" / "samples.json"
    if not path.exists():
        return  # 导出脚本尚未运行
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["count"] == len(samples.SAMPLES)
    # 导出时每条会附带 v2 玄书表层；与 samples.py 的原始字段对齐
    stripped = [{k: v for k, v in s.items() if k != "v2"} for s in payload["samples"]]
    assert stripped == samples.SAMPLES
    # v2 字段与 seal(fafa) 一致
    from fafa.xuan import seal
    assert all(s["v2"] == seal(s["fafa"]) for s in payload["samples"])