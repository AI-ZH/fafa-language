"""确定性离线规则引擎测试：不联网、不调用任何 AI 模型。"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa import lexicon as LX  # noqa: E402
from fafa import rulemt  # noqa: E402
from fafa.samples import SAMPLES  # noqa: E402
from fafa.xuan import seal  # noqa: E402


# ---------------- 短语表：28 条样例 × 11 语种逐字精确往返 ----------------
@pytest.mark.parametrize("sample", SAMPLES, ids=[s["id"] for s in SAMPLES])
def test_phrasebook_roundtrip_all_langs(sample):
    for lang, text in sample.items():
        if lang in ("id", "fafa"):
            continue
        assert rulemt.encode(text, lang) == sample["fafa"], (sample["id"], lang)
        assert rulemt.decode(sample["fafa"], lang) == text, (sample["id"], lang)


@pytest.mark.parametrize("sample", SAMPLES, ids=[s["id"] for s in SAMPLES])
def test_v2_decode_back_to_human(sample):
    v2 = seal(sample["fafa"])
    assert rulemt.decode(v2, "zh") == sample["zh"]
    assert rulemt.decode(v2, "en") == sample["en"]


def test_phrasebook_cross_language():
    # 同一条 FaFa 可译回任意已收录语种
    fa = "🐱@垫"
    for lang in LX.LANGS:
        out = rulemt.decode(fa, lang)
        assert out and out != fa


# ---------------- 词典通路（非样例句） ----------------
def test_zh_gloss_roundtrip():
    fa = rulemt.encode("我明天去北京开会。", "zh")
    assert "«北京»" in fa  # 词表外内容原样保留
    assert "吾" in fa and "明" in fa and "往" in fa and "开" in fa
    zh = rulemt.decode(fa, "zh")
    assert "北京" in zh and "明天" in zh


def test_zh_gloss_negation_and_connectives():
    fa = rulemt.encode("明天会下雨，所以我不去了。", "zh")
    assert "将" in fa and "雨" in fa and "∴" in fa and "¬" in fa


def test_zh_gloss_time_and_numbers():
    fa = rulemt.encode("今天下午三点在会议室开会", "zh")
    assert "今" in fa and "15" in fa and "@" in fa and "会议室" in fa


def test_en_gloss_basic():
    fa = rulemt.encode("The cat is on the mat.", "en")
    assert fa == "🐱@垫"
    # 词典通路：非样例生句
    fa2 = rulemt.encode("I drink coffee", "en")
    assert "吾" in fa2 and "饮" in fa2 and "☕" in fa2


def test_en_gloss_contraction_and_possessive():
    fa = rulemt.encode("I don't know", "en")
    assert "¬" in fa and "知" in fa
    fa2 = rulemt.encode("my phone", "en")
    assert "📱" in fa2
    en = rulemt.decode(fa2, "en")
    assert "phone" in en.lower()


def test_decode_unknown_shown_as_is():
    out = rulemt.decode("吾→«xyzzy»→汝", "zh")
    assert "xyzzy" in out


def test_decode_is_v1_v2_agnostic():
    v1 = "周5前 请→发«报告»→吾"
    v2 = seal(v1)
    assert rulemt.decode(v1, "zh") == rulemt.decode(v2, "zh")

    fa_en = rulemt.encode("Please send me the report before Friday.", "en")
    assert rulemt.decode(fa_en, "en") == "Please send me the report before Friday."
    assert rulemt.decode(seal(fa_en), "en") == "Please send me the report before Friday."


def test_detect_lang():
    assert rulemt.detect_lang("猫在垫子上。") == "zh"
    assert rulemt.detect_lang("The cat is on the mat.") == "en"
    assert rulemt.detect_lang("Je t'aime.") == "fr"
    assert rulemt.detect_lang("Ich liebe dich.") == "de"
    assert rulemt.detect_lang("Te amo.") == "es"
    assert rulemt.detect_lang("Я тебя люблю.") == "ru"
    assert rulemt.detect_lang("أحبك.") == "ar"
    assert rulemt.detect_lang("こんにちは") == "ja"
    assert rulemt.detect_lang("안녕하세요") == "ko"


def test_encode_auto_lang_and_exclamation():
    assert rulemt.encode("I love you!") == "吾→爱→汝!"
    assert rulemt.encode("谢谢！") == "谢汝!"
    assert rulemt.encode("你在哪儿？") == "汝@何?"


def test_rule_engine_never_touches_llm(monkeypatch):
    """确保规则通路全程不调用 llm.chat。"""
    from fafa import codec, llm

    def boom(*a, **k):
        raise AssertionError("rule engine must not call LLM")

    monkeypatch.setattr(llm, "chat", boom)
    monkeypatch.setattr(codec, "chat", boom)
    fa = codec.encode("猫在垫子上。")
    assert fa == "🐱@垫"
    assert codec.decode(fa, target="en") == "The cat is on the mat."


def test_coverage():
    assert rulemt.coverage("我爱你。") == 1.0
    c = rulemt.coverage("量子纠缠与超导体的关系")
    assert 0.0 <= c < 1.0


def test_lexicon_integrity():
    # 每个词条至少覆盖 6 种语言、必然含 zh 与 en
    for fa, pos, forms in LX.ENTRIES:
        assert pos in ("op", "pron", "n", "v", "adj", "adv", "aux", "prep"), (fa, pos)
        assert "zh" in forms and "en" in forms, fa
        assert len(forms) >= 6, fa