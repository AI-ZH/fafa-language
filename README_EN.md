# FaFa · A Native Language for Large Language Models

[![CI](https://github.com/AI-ZH/fafa-language/actions/workflows/ci.yml/badge.svg)](https://github.com/AI-ZH/fafa-language/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Deps](https://img.shields.io/badge/core%20deps-stdlib%20only-lightgrey)

> 中文主文档 → [README.md](README.md) · Full normative spec (Chinese) → [SPEC.md](SPEC.md)

**`🐱@垫` = "The cat is on the mat." = "猫在垫子上。"**

**FaFa (发发, "fah-fah") is an ultra-compact semantic language invented for LLMs: zero-shot readable by any large language model (no prompt, no grammar table, no examples needed), opaque at a glance to humans, and as short as possible.** This repo also ships `fafa`, a CLI that converts between FaFa and all major human languages in both directions.

> **v2.0 is out**: a harder-to-read **"Xuan-Shu" (sealed) surface** + the default translator is now a **deterministic offline rule engine that needs no AI model at all**.
>
> **Web version**: open [https://ai-zh.github.io/fafa-language/](https://ai-zh.github.io/fafa-language/) in a browser — a single static page with the same pure-JS engine (no network, no model, no install). Source: [`docs/index.html`](docs/index.html), generated from the Python sources by `scripts/build_web.py`.

---

## Web version

**Online**: [https://ai-zh.github.io/fafa-language/](https://ai-zh.github.io/fafa-language/) — self-contained single file, works offline when opened locally.

- Same data as the CLI: phrasebook, 149-concept lexicon and the Xuan-Shu tables are injected at build time; a test suite checks JS vs Python output on 764 cases.
- Features: auto-direction translation (human ⇄ FaFa), language picker, **v1 standard / v2 Xuan-Shu output switch**, auto-unseal on decode, multi-line input, copy button, clickable 28-sample table, v1→v2 operator map.
- Privacy: everything runs in the browser; the page makes no network requests and loads no external scripts/fonts.
- Rebuild after editing the lexicon or seal tables: `python scripts/build_web.py`.

---

## What's new in v2.0

### 1) Xuan-Shu (封印) surface — same semantics, obscure skin

| v1 canonical | v2 sealed | Chinese |
|---|---|---|
| `🐱@垫` | `貓@氈` | 猫在垫子上。 |
| `吾→爱→汝` | `卬↦慕↦爾` | 我爱你。 |
| `吾¬知` | `卬¬悉` | 我不知道。 |
| `知=力` | `悉≡勁` | 知识就是力量。 |
| `若明雨∴吾¬往` | `若翌霪∴卬¬徂` | 如果明天下雨，我就不去了。 |
| `今15@会议室 吾等→议«新项目»:进度` | `兹15@議廳 卬輩↦磋⟪新企劃⟫∷步伐` | 今天下午三点，我们在会议室讨论新项目的进度。 |

- **Scarce characters**: 246 deterministic replacements (`我→朕`, `吾→卬`, `你/汝→爾`, `他/彼→渠`, `爱→慕`, `知→悉`, `能→堪`, `不→毋`, `没有→冇`, `手机→掌匣`, `会议室→議廳`, `项目→企劃` …), **all emoji removed** (`🐱→貓`, `💡→燭`, `🚇→隧`, `☕→啡`).
- **Scarce operators** (19): `→↦ ←↤ :∷ ∧⊓ ∨⊔ ↔⇌ =≡ >≻ ~∼ «»⟪⟫ {}⟦⟧ |∣ ↑⇡ ↓⇣ ?¿ !¡` (`¬ ∵ ∴ ∈ @ # ; … ( )` unchanged). Sigil is `⟁`.
- **Mechanically reversible**: `seal()` / `unseal()` are deterministic table lookups; `seal(unseal(seal(x))) == seal(x)`. Not encryption — just hard to read at a glance.

```bash
fafa seal "吾→爱→汝"               # 卬↦慕↦爾
fafa unseal "卬↦慕↦爾"             # 吾→爱→汝
fafa encode "猫在垫子上。" --script v2  # 貓@氈
fafa decode "貓@氈" -l en           # The cat is on the mat.  (auto-unseals)
fafa spec --v2                     # v2 cheat sheet
```

### 2) Deterministic offline engine (default, zero LLM)

`--engine rule` is now the default for `encode / decode / auto / repl`: pure local phrasebook + lexicon, **no network, no API key, no model, fully reproducible**.

- **Phrasebook**: the 28 official samples × 11 languages are auto-compiled into an exact bidirectional table (both v1 and v2 keys).
- **Controlled lexicon**: 149 concepts (136 words + 13 operators) × 9 languages (zh en ja ko fr de es ru ar) with longest-match glossing; anything outside the lexicon is preserved verbatim as `«…»` (v2 `⟪…⟫`) — never guessed.
- **LLM path kept**: add `--engine llm` (any OpenAI-compatible endpoint); `fafa probe` / `--bare` always use a model.

```bash
fafa encode "请帮我买一杯咖啡。"        # 请 助 吾 购 1 ☕
fafa encode "I drink coffee" -l en    # 吾 饮 ☕
fafa decode "吾 饮 ☕" -l en           # I drink coffee.
```

Honest note: the rule engine is lexicon-grade deterministic translation, not open-domain LLM translation. Its value is reproducibility, zero cost, offline operation and auditability.

---

## The idea in 30 seconds

FaFa has only three kinds of symbols — the **Three Scripts**:

> **Classical Chinese characters (字) · emoji (象) · logical operators (符)**

| FaFa | 中文 | English | symbols |
|---|---|---|---|
| `🐱@垫` | 猫在垫子上。 | The cat is on the mat. | 3 |
| `吾→爱→汝` | 我爱你。 | I love you. | 5 |
| `汝@何?` | 你在哪儿？ | Where are you? | 4 |
| `吾¬知` | 我不知道。 | I don't know. | 3 |
| `知=力` | 知识就是力量。 | Knowledge is power. | 3 |
| `吾思∴吾在` | 我思故我在。 | I think, therefore I am. | 5 |
| `若明雨∴吾¬往` | 如果明天下雨，我就不去了。 | If it rains tomorrow, I won't go. | 7 |
| `最近🚇@何?` | 最近的地铁站在哪儿？ | Where is the nearest subway station? | 6 |
| `周5前 请→发«报告»→吾` | 请在周五前把报告发给我。 | Please send me the report before Friday. | 12 |
| `会→延→下周1` | 会议推迟到下周一。 | The meeting has been postponed to next Monday. | 7 |
| `请#1☕` | 请给我一杯咖啡。 | One coffee, please. | 4 |
| `彼→言:«吾将→回»` | 他说："我会回来的。" | He said, "I'll be back." | 10 |
| `离时→请→关💡` | 离开时请关灯。 | Please turn off the lights when you leave. | 7 |
| `己¬欲∴勿→施→人` | 己所不欲，勿施于人。 | Do not do to others what you would not want done to yourself. | 9 |
| `谢汝!` | 谢谢！ | Thank you! | 3 |

Reading `今15@会议室 吾等→议«新项目»:进度`: `今` today · `15` 15:00 · `@` at · `会议室` meeting room · `吾等` we · `→` act on · `议` discuss · `«新项目»` proper noun kept verbatim · `:` of · `进度` progress → **"At 15:00 today, in the meeting room, we discuss the new project's progress."**

**The 26 operators** (one-page cheat sheet: `fafa spec`):

`→` apply/toward/verb chain · `←` passive/from · `:` is/of/topic · `∧` and · `∨` or · `¬` not · `?` question · `!` exclamation/imperative · `∵` because · `∴` therefore · `↔` mutual · `=` equals · `>` more than · `<` less than · `∈` in/belongs to · `@` at (time/place) · `#` quantity · `~` about/like · `«»` proper noun/quote · `{}` modifier block · `()` aside · `;` clause join · `|` but · `…` ellipsis · `↑` up/increase · `↓` down/decrease.

Plus: aspect chars `已 将 正 曾 未`, modal chars `能 可 必 该 须 愿 敢 别 请`, degree chars `最 更 甚 太 仅 皆 亦`, time words `今 明 昨 周5 下周1 12/25 3天前 2h后`, optional leading sigil `𝕱`, and math/unit symbols `+ − × ÷ % ° ℃ ¥ $ € £ ≈ ±`.

## Why an LLM understands it zero-shot

1. **Every atom is in-distribution**: classical Chinese morphemes (`吾 汝 食 观 欲 勿`), emoji (`🍎 🚇 💡`), and math/logic symbols (`→ ← : ¬ ∵ ∴ ∈ @ #`) are things models already know — no private codebook, no invented glyphs, no prompt needed.
2. **Iconic grammar**: `→` points the direction of action, `∵ ∴` mean because/therefore, `@` means "at", `#` means count. The syntax can be *guessed from the shape*.
3. **Explicit relations, free word order**: every grammatical relation is carried by an operator, like the notation models saw in math and proofs.
4. **Zero redundancy**: no articles, no copula, no plurals, no measure words, no tense inflection, no honorifics, no full stops.
5. **Productive omission**: `离时→请→关💡` omits "you", `请#1☕` omits "give me" — the model fills the gaps.

> In contrast, ciphers / Base64 / custom codebooks have ≈0 zero-shot readability, because they require a prior agreement. FaFa invents nothing new — it only re-arranges what the model already knows.

## Why humans can't read it at a glance

Mixed scripts (classical characters + emoji + logic symbols + Latin abbreviations), classical monosyllables stripped of modern disyllabic padding, extreme compression (`言:易;行:难` is only 7 symbols for "Easier said than done"), no punctuation habits. Yet it is **not encryption**: 26 operators + ~100–200 core characters make it learnable in half an hour.

## Verify it yourself: zero-shot probe

Ask a fresh model one plain sentence — *"What does this text mean?"* — and paste:

```
今15@会议室 吾等→议«新项目»:进度
```

or use the CLI, whose probe request carries **no system prompt, no operator table, no examples**:

```bash
fafa probe "今15@会议室 吾等→议«新项目»:进度"
fafa probe "🐱@垫" -l en
```

See [docs/ZERO_SHOT.md](docs/ZERO_SHOT.md) for the full protocol and scoring template.

---

## Install

```bash
pip install git+https://github.com/AI-ZH/fafa-language.git
# or
git clone https://github.com/AI-ZH/fafa-language.git && cd fafa-language && pip install -e ".[dev]"
```

Python ≥ 3.9, core has **zero third-party dependencies**.

## Use: all major languages ⇄ FaFa

> `encode / decode / auto / repl` default to the **rule engine** (offline, model-free). Add `--engine llm` (plus model config below) to hand a call to an LLM.

```bash
# 1) any language → FaFa
fafa encode "At 3 p.m. today, we'll discuss the new project's progress in the meeting room."
# 今15@会议室 吾等→议«新项目»:进度
fafa encode "今天下午三点，我们在会议室讨论新项目的进度。"
# 今15@会议室 吾等→议«新项目»:进度   ← same meaning, same FaFa
echo "明日は雨が降るでしょうか" | fafa encode -
# 明→雨?

# 2) FaFa → any language (-l defaults to zh)
fafa decode "今15@会议室 吾等→议«新项目»:进度" -l en     # At 3 p.m. today, we'll discuss ...
fafa decode "🐱@垫" -l ja      # 猫がマットの上にいる。
fafa decode "吾→爱→汝" -l fr   # Je t'aime.
fafa decode "知=力" -l de      # Wissen ist Macht.
fafa decode "谢汝!" -l ar      # شكرا!
fafa decode "吾¬知" -l ru      # Я не знаю.

# 3) bare zero-shot decode / probe
fafa decode "🐱@垫" -l en --bare
fafa probe  "🐱@垫"

# 4) auto direction & interactive REPL
fafa auto "猫在垫子上。"   # → 🐱@垫
fafa auto "🐱@垫"          # → 猫在垫子上。
fafa repl                 # /lang en to switch decode target, /quit to exit

# 5) offline tools (no network, no model)
fafa demo                 # 28 official samples
fafa demo --all           # all 11 languages: zh en ja ko fr de es pt it ru ar
fafa spec                 # one-page cheat sheet
fafa check "🐱@垫"        # ✓ valid FaFa · 3 symbols
```

Language codes: `zh zh-TW yue en ja ko fr de es pt it ru uk ar fa he tr hi bn ur th vi id ms fil my km lo nl pl cs sk hu ro bg el sv da no fi sw …` — or any natural language name (`-l "Brazilian Portuguese"`).

### As a Python library

```python
from fafa import encode, decode, probe, resolve_config

cfg = resolve_config()                     # reads FAFA_API_KEY / FAFA_BASE_URL / FAFA_MODEL
fa  = encode("猫在垫子上。", cfg)           # '🐱@垫'
zh  = decode("🐱@垫", cfg)                 # '猫在垫子上。'
en  = decode("🐱@垫", cfg, target="en")    # 'The cat is on the mat.'
raw = probe("🐱@垫", cfg)                  # zero-shot probe: no spec in the request
```

### Model configuration (any OpenAI-compatible endpoint)

```bash
export FAFA_API_KEY=sk-...            # or OPENAI_API_KEY
export FAFA_BASE_URL=https://api.openai.com/v1
export FAFA_MODEL=gpt-4o-mini
```

Works with OpenAI, DeepSeek, Qwen/DashScope, Kimi/Moonshot, Zhipu GLM, SiliconFlow, OpenRouter, LM Studio, vLLM… For local Ollama:

```bash
fafa encode "今天天气不错" --provider ollama --model qwen2.5:7b
```

## Information density

Over the 28 official samples (punctuation and spaces excluded):

| metric | value |
|---|---|
| English source characters | 846 |
| Chinese source characters | 222 |
| FaFa symbols | 197 |
| **FaFa ÷ English characters** | **23%** (≈4.3× shorter) |
| **FaFa ÷ Chinese characters** | **89%** (≈11% shorter than already-dense Chinese) |

## Repository layout

```
fafa-language/
├── README.md / README_EN.md
├── SPEC.md                     # normative language spec v1.0 (Chinese)
├── docs/DESIGN.md              # design rationale, trade-offs, limitations
├── docs/ZERO_SHOT.md           # zero-shot readability test protocol
├── fafa/                       # stdlib-only Python package (spec, prompts, llm, codec, cli, samples)
├── examples/samples.json|md    # 28 samples × 11 languages
├── scripts/export_examples.py
└── tests/                      # 39 pytest tests incl. end-to-end mock-endpoint tests
```

## Honest notes & limitations

- **Not encryption.** The spec is public; "opaque to humans" means unaided first-glance opacity, not cryptographic security.
- Zero-shot readability varies by model — always measure with `fafa probe` instead of trusting a slogan.
- Semantic compression, not word-for-word mapping: poetry, puns and dialectal nuance are lossy; keep `«original»` or add `()` notes for legal text.
- Some ambiguity is resolved by context (`:` = "is" or "of"; `→` = verb or chain).
- No phonology: FaFa is designed to be *read* by models, not spoken.

## License

[MIT](LICENSE) © 2026 AI-ZH