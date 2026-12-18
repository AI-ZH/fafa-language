"""网页版测试：构建同步、自包含、与 Python 规则引擎逐条一致（需要 node，缺失则跳过）。"""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa import codec, rulemt, xuan  # noqa: E402
from fafa.samples import SAMPLES  # noqa: E402

HTML_PATH = ROOT / "docs" / "index.html"


def _load_builder():
    spec = importlib.util.spec_from_file_location("build_web", ROOT / "scripts" / "build_web.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_web_build_in_sync():
    assert HTML_PATH.exists(), "docs/index.html 缺失，请先运行 python scripts/build_web.py"
    assert _load_builder().render() == HTML_PATH.read_text(encoding="utf-8")


def test_web_is_self_contained():
    html = HTML_PATH.read_text(encoding="utf-8")
    assert html.count("<script") == 1
    assert "<script src" not in html
    assert "<link" not in html
    assert "fetch(" not in html and "XMLHttpRequest" not in html
    assert "FAFA_DATA" not in html or "/*__FAFA_DATA__*/null" not in html
    assert "FaFa 翻译器" in html and "v2 玄书" in html
    # 数据已注入：词条、玄字、样例
    assert '"entries":[' in html and '"charPairs":[' in html and '"samples":[' in html


def _fixture():
    fx = {"encode": [], "decode": [], "seal": [], "unseal": [], "looks": []}
    for s in SAMPLES:
        for lang, text in s.items():
            if lang in ("id", "fafa"):
                continue
            fx["encode"].append([text, lang, rulemt.encode(text, lang)])
            fx["decode"].append([s["fafa"], lang, rulemt.decode(s["fafa"], lang)])
        sealed = xuan.seal(s["fafa"])
        fx["seal"].append([s["fafa"], sealed])
        fx["unseal"].append([sealed, xuan.unseal(sealed)])
        for lang in ("zh", "en"):
            fx["decode"].append([sealed, lang, rulemt.decode(sealed, lang)])

    corpus = [
        ("我明天去北京开会。", "zh"),
        ("请帮我买一杯咖啡。", "zh"),
        ("明天会下雨，所以我不去了。", "zh"),
        ("今天的会议推迟到下周一。", "zh"),
        ("这家餐厅的菜很好吃，但是有点贵。", "zh"),
        ("她非常喜欢喝咖啡。", "zh"),
        ("我们开了一个会。", "zh"),
        ("I drink coffee", "en"),
        ("My phone battery is almost dead.", "en"),
        ("We will discuss the new project tomorrow.", "en"),
        ("She loves coffee very much.", "en"),
        ("The cats are sleeping.", "en"),
        ("Le chat est sur le tapis.", "fr"),
        ("Je ne sais pas.", "fr"),
        ("Ich liebe dich.", "de"),
        ("Die Katze sitzt auf der Matte.", "de"),
        ("El gato está sobre la alfombra.", "es"),
        ("Кот лежит на коврике.", "ru"),
        ("القطة على البساط.", "ar"),
        ("今日15時に会議室で新プロジェクトの進捗を話し合う。", "ja"),
        ("猫がマットの上にいる。", "ja"),
        ("고양이가 매트 위에 있다.", "ko"),
        ("사랑해.", "ko"),
        ("猫在垫子上", "zh"),
        ("Please send me the report before Friday.", "en"),
    ]
    for text, lang in corpus:
        fa = rulemt.encode(text, lang)
        fx["encode"].append([text, lang, fa])
        for tl in ("zh", "en", "ja", "fr"):
            fx["decode"].append([fa, tl, rulemt.decode(fa, tl)])
        sealed = xuan.seal(fa)
        fx["decode"].append([sealed, "zh", rulemt.decode(sealed, "zh")])
        fx["decode"].append([sealed, "en", rulemt.decode(sealed, "en")])
    for text in [
        "猫在垫子上。", "I love you.", "🐱@垫", "貓@氈", "卬↦慕↦爾", "ずず",
        "hello world", "我很熟悉这个地方", "吾→爱→汝", "", "⟁卬↦慕↦爾",
        "«OpenAI»→发新模型(能→解#100语)", "«OpenAI",
    ]:
        fx["looks"].append([text, codec.looks_like_fafa(text)])
    return fx


def test_web_js_parity_with_python(tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("node 不可用，跳过网页 JS 引擎一致性测试")
    fx_path = tmp_path / "fixture.json"
    fx_path.write_text(json.dumps(_fixture(), ensure_ascii=False), encoding="utf-8")
    r = subprocess.run(
        [node, str(ROOT / "tests" / "web_parity.mjs"), str(HTML_PATH), str(fx_path)],
        capture_output=True, text=True, timeout=120,
    )
    assert r.returncode == 0, f"JS 引擎与 Python 不一致：\n{r.stdout}\n{r.stderr}"
    assert "parity:" in r.stdout and " ok" in r.stdout
