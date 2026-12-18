# FaFa（发发）· 给大语言模型的母语

[![CI](https://github.com/AI-ZH/fafa-language/actions/workflows/ci.yml/badge.svg)](https://github.com/AI-ZH/fafa-language/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Deps](https://img.shields.io/badge/core%20deps-stdlib%20only-lightgrey)
![Spec](https://img.shields.io/badge/FaFa%20spec-v2.0-ff69b4)
[![Web](https://img.shields.io/badge/Web-在线网页版-2f6b5e)](https://ai-zh.github.io/fafa-language/)

> English summary → [README_EN.md](README_EN.md)

**`🐱@垫` = The cat is on the mat. = 猫在垫子上。**

**FaFa（发发）是一种发明给 AI 大语言模型的极简语义语言：模型零样本一看就懂，人类一眼看不懂，极致简短。** 本仓库同时提供把全球主流语言 ⇄ FaFa 互转的命令行工具 `fafa`。

> **v2.0 已发布**：新增「玄书」表层（人类更难一眼看懂）+ 默认转换引擎改为**确定性离线词典引擎，不依赖任何 AI 模型**。见下方 [v2.0 新变化](#v20-新变化玄书表层--不依赖-ai-模型的翻译引擎)。
>
> **网页版**：不需要安装，浏览器打开即用 —— [https://ai-zh.github.io/fafa-language/](https://ai-zh.github.io/fafa-language/) （静态单页，纯本地 JS 引擎，同样不联网、不调用 AI 模型）。

---

## 网页版（同步提供）

**在线地址**：[https://ai-zh.github.io/fafa-language/](https://ai-zh.github.io/fafa-language/) · 源码单文件：[`docs/index.html`](docs/index.html)（自包含，无外部依赖，也可直接双击本地打开）

- 与命令行**同一套数据**：`docs/index.html` 由 `scripts/build_web.py` 从 `fafa/` 的 Python 源自动生成（样例短语表、149 概念词典、玄书表全部内嵌），测试逐条校验 JS 与 Python 输出一致（764 项对齐用例）。
- 功能：自动判断方向的双向翻译（人类语言 ⇄ FaFa）、语言选择（auto / 9 语种 / 样例语种）、**v1 标准 / v2 玄书输出切换**、玄书自动反封印译码、多行输入、复制结果、28 条样例对照表（点击可填入）、v1→v2 玄符对照。
- 隐私：全部换算在浏览器本地完成，页面不发起任何网络请求、不加载外部脚本或字体。
- 修改词典或玄书表后重新生成：`python scripts/build_web.py`（CI 会校验 `docs/index.html` 与源同步）。

```bash
# 本地预览网页版
python -m http.server -d docs 8000    # 然后打开 http://localhost:8000/
```

---

## v2.0 新变化：玄书表层 + 不依赖 AI 模型的翻译引擎

v2.0 回应两个新要求：**FaFa 对普通人还要更难「一眼看懂」**；**翻译器不要依赖 AI 模型**。

### 1）玄书（封书）：语义内核不变，表层换成冷僻字与冷僻符

| v1 标准形式 | v2 玄书表层 | 中文 |
|---|---|---|
| `🐱@垫` | `貓@氈` | 猫在垫子上。 |
| `吾→爱→汝` | `卬↦慕↦爾` | 我爱你。 |
| `吾¬知` | `卬¬悉` | 我不知道。 |
| `知=力` | `悉≡勁` | 知识就是力量。 |
| `若明雨∴吾¬往` | `若翌霪∴卬¬徂` | 如果明天下雨，我就不去了。 |
| `今15@会议室 吾等→议«新项目»:进度` | `兹15@議廳 卬輩↦磋⟪新企劃⟫∷步伐` | 今天下午三点，我们在会议室讨论新项目的进度。 |
| `离时→请→关💡` | `離辰↦懇↦閉燭` | 离开时请关灯。 |

- **玄字**：246 组机械替换（`我→朕`、`吾→卬`、`你/汝→爾`、`他/彼→渠`、`爱→慕`、`知/悉`、`思→惟`、`言→曰`、`去→徂`、`能→堪`、`不→毋`、`没有→冇`、`手机→掌匣`、`会议室→議廳`、`项目→企劃`、`报告→奏稟`、`猫→貓`、`鸟→禽`、`虫→蟲`…），并**彻底去掉 emoji**（emoji 换成玄字：`🐱→貓`、`💡→燭`、`🚇→隧`、`☕→啡`）。
- **玄符**：19 个算符换成冷僻形：`→↦ ←↤ :∷ ∧⊓ ∨⊔ ↔⇌ =≡ >≻ ~∼ «»⟪⟫ {}⟦⟧ |∣ ↑⇡ ↓⇣`（`¬ ∵ ∴ ∈ @ # ; … ( )` 保留）。
- **徽记**：v2 用 `⟁`（v1 是 `𝕱`）。
- **机械可逆**：`seal()` / `unseal()` 是确定性查表替换，同一输入永远同一输出；`unseal(seal(x))` 会把多对一别名（`你`/`汝` 都封成 `爾`）收敛到首个规范形（如 `汝`），再封一次结果完全一致。**不是加密，是「难读」不是「不可读」**。

```bash
fafa seal "吾→爱→汝"                # 卬↦慕↦爾
fafa seal "吾→爱→汝" --sigil        # ⟁卬↦慕↦爾
fafa unseal "卬↦慕↦爾"              # 吾→爱→汝
fafa encode "猫在垫子上。" --script v2   # 貓@氈
fafa decode "貓@氈" -l en            # The cat is on the mat.   ← 自动识别 v2 并反封印
fafa spec --v2                      # 玄书速查表
```

### 2）确定性离线翻译引擎（默认，不调用任何模型）

`fafa encode / decode / auto / repl` 的默认引擎改为 `--engine rule`：**纯本地查表 + 规则，无网络、无 API Key、无模型、结果可复现**。

| 层 | 内容 | 能力边界 |
|---|---|---|
| 短语表 | 官方样例 28 条 × 11 语种自动编成双向精确匹配 | 样例句式逐字还原（含 v2 输入） |
| 受控词典 | 149 个概念（136 词条 + 13 算符）× 9 语种（zh en ja ko fr de es ru ar）+ 算符/代词/时态/量词/等规则 | 覆盖日常基础句；词表外内容用 `«…»` **原样保留**，不臆造语义 |
| 模型通路 | `--engine llm`（原 v1 方式，任何 OpenAI 兼容端点） | 开放域任意翻译仍建议用它；`fafa probe` 始终走模型 |

```bash
# 零配置、零模型、零网络
fafa encode "请帮我买一杯咖啡。"          # 请 助 吾 购 1 ☕
fafa encode "I drink coffee" -l en      # 吾 饮 ☕
fafa decode "吾 饮 ☕" -l en             # I drink coffee.
fafa decode "貓@氈" -l zh               # 猫在垫子上。
fafa encode "猫在垫子上。" --engine llm   # 仍可显式交回大模型
```

诚实声明：规则引擎是**确定性词典级**翻译，不是大模型级开放域翻译；它的价值在于可复现、零成本、离线、可审计。词表之外拿不准的内容宁可原样保留也不乱翻。

---

## 30 秒认识 FaFa

FaFa 只有三类符号，合称**三书**：

> **文言的字 · emoji 的象 · 逻辑的符**

| FaFa | 中文 | English | 符号数 |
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
| `今15@会议室 吾等→议«新项目»:进度` | 今天下午三点，我们在会议室讨论新项目的进度。 | At 3 p.m. today, we'll discuss the new project's progress in the meeting room. | 19 |
| `彼→言:«吾将→回»` | 他说："我会回来的。" | He said, "I'll be back." | 10 |
| `会→延→下周1` | 会议推迟到下周一。 | The meeting has been postponed to next Monday. | 7 |
| `请#1☕` | 请给我一杯咖啡。 | One coffee, please. | 4 |
| `快棕🦊→跃→懒🐶` | 敏捷的棕色狐狸跳过了那只懒狗。 | The quick brown fox jumps over the lazy dog. | 8 |
| `己¬欲∴勿→施→人` | 己所不欲，勿施于人。 | Do not do to others what you would not want done to yourself. | 9 |
| `«OpenAI»→发新模型(能→解#100语)` | OpenAI 发布了一款能理解 100 种语言的新模型。 | OpenAI released a new model that understands 100 languages. | 23 |
| `离时→请→关💡` | 离开时请关灯。 | Please turn off the lights when you leave. | 7 |
| `今 股市↓3%` | 今天股市下跌了 3%。 | The stock market fell 3% today. | 6 |
| `久¬见!` | 好久不见！ | Long time no see! | 4 |
| `谢汝!` | 谢谢！ | Thank you! | 3 |

**怎么读？** 以 `今15@会议室 吾等→议«新项目»:进度` 为例：

- `今` 今天 · `15` 15 点 · `@` 在 · `会议室` 会议室
- `吾等` 我们 · `→` 对……做 · `议` 讨论 · `«新项目»` 专名原样保留 · `:` 的 · `进度` 进度
- 连起来：**今天 15 点，在会议室，我们讨论新项目的进度。**

完整的 **26 个算符** 见下方速查表，或运行 `fafa spec`。

<details>
<summary><b>点开：FaFa v1.0 算符表（26 个）</b></summary>

| 符 | 义 | 例 |
|---|---|---|
| `→` | 施向：左作用于 / 朝向 / 转为右；串联动作链 | `吾→爱→汝` |
| `←` | 受自：`→` 的反向（被动、来自） | `吾←责←彼` |
| `:` | 判断 / 所属 / 话题：是、的 | `天:蓝` · `吾:书` |
| `∧` `∨` | 与 / 或 | `🍎∧🍌` |
| `¬` | 不、没、非 | `吾¬知` |
| `?` `!` | 疑问 / 感叹、祈使 | `汝@何?` · `谢汝!` |
| `∵` `∴` | 因为 / 所以 | `吾思∴吾在` |
| `↔` | 互相、对照 | `吾↔彼→爱` |
| `=` `>` `<` | 等于 / 比……更 / 不如 | `知=力` · `吾:高>彼` |
| `∈` `@` | 在……里、属于 / 在某时某地 | `吾∈家` · `今15@会议室` |
| `#` `~` | 数量 / 大约、像 | `#3🍎` · `~3h` |
| `«»` | 专名、引语、原文原样保留 | `«OpenAI»` |
| `{}` `()` | 修饰块（紧贴中心词前）/ 补注 | `{吾→购}书` · `AI(能→算)` |
| `;` `\|` `…` | 并句 / 转折（但）/ 省略 | `言:易;行:难` · `虽雨\|吾→往` |
| `↑` `↓` | 增加、上升 / 减少、下降 | `股市↓3%` |
| `+ − × ÷ % ° ℃ ¥ $ € £ ≈ ±` | 按通用数学 / 货币 / 单位义 | `¥50` · `37℃` |

另有体貌字 `已 将 正 曾 未`、情态字 `能 可 必 该 须 愿 敢 别 请`、程度字 `最 更 甚 太 仅 皆 亦`、时间词 `今 明 昨 周5 下周1 12/25 3天前 2h后`，以及可选的句首徽记 `𝕱`。完整规则见 [SPEC.md](SPEC.md)。

</details>

---

## 为什么 LLM 一看就懂

1. **每个原子都在预训练分布里**：文言单字（`吾 汝 食 观 欲 勿`）、emoji（`🍎 🚇 💡`）、数学逻辑符号（`→ ← : ¬ ∵ ∴ ∈ @ #`）——模型本来就认识，**不需要任何约定、码表、提示词或示例**。
2. **算符是"图标性"的**：`→` 指过去就是施加，`∵ ∴` 就是因果，`@` 就是 at，`#` 就是计数。语法可以从形状"猜"出来。
3. **关系显式、语序自由**：语法关系全部由算符承担，不靠语序约定；`若A∴B` 与模型在数学证明里见过的写法同构。
4. **零冗余**：没有冠词、系词、复数、量词、时态屈折、敬语、句号——自然语言的纠错冗余对 LLM 是纯浪费。
5. **允许留白**：`离时→请→关💡` 不用说"你"，`请#1☕` 不用写"给我"——模型会补全。

> 对照：自定义密文、Base64、私有码表、"把字母换成奇怪符号"的方案，模型零样本理解率≈0——因为它们要求"先约定、后通信"，那是加密，不是语言。
> FaFa 的答案是：**不用发明任何新符号，只重新编排模型已经认识的东西。**

## 为什么人类一眼看不懂

- **字形混排**：文言单字 + emoji + 逻辑算符 + 拉丁缩写同屏，没有熟悉的句子外形；
- **文言单字**脱离现代双音词：`观` 不是"观看"，`往` 不是"去往"，每个字都认识，连起来却要转译；
- **极致压缩**：`言:易;行:难` 只有 7 个符号，没有任何虚词垫片；
- **没有标点习惯**：靠空格与换行断句。

但它**不是密码、完全可学**：26 个算符（一页纸）+ 约 100–200 个高频义符，半小时即可上手。`fafa spec` 打印一页纸速查表。

## 一键自证：零样本探针

> "不需要额外提示词"不是口号，可以当场验证。

**方法 1**：新开对话，只问一句 `下面这段文本是什么意思？`，然后贴：

```
今15@会议室 吾等→议«新项目»:进度
```

**方法 2**：`fafa probe` —— 发出的请求**没有 system 提示、没有算符表、没有任何示例**：

```bash
fafa probe "今15@会议室 吾等→议«新项目»:进度"
# ↑ probe / --bare 走大模型，需配置 API Key；普通 encode/decode 无需任何配置
fafa probe "🐱@垫" -l en
# 预期：The cat is on the mat.
```

完整测试协议与打分模板见 [docs/ZERO_SHOT.md](docs/ZERO_SHOT.md)。

---

## 安装

```bash
# 从 GitHub 直接安装（核心零依赖，仅 Python 标准库）
pip install git+https://github.com/AI-ZH/fafa-language.git

# 或克隆后开发安装
git clone https://github.com/AI-ZH/fafa-language.git && cd fafa-language
pip install -e ".[dev]"
```

要求：Python ≥ 3.9。

## 用法：全球主流语言 ⇄ FaFa

> 以下 `encode / decode / auto / repl` 默认走**规则引擎**（离线、不依赖模型）；要交回大模型只需加 `--engine llm`（并配置下方「配置模型」）。
>
> 不想装命令行？直接用网页版：[https://ai-zh.github.io/fafa-language/](https://ai-zh.github.io/fafa-language/) （功能与规则引擎一致）。

### 1）任意语言 → FaFa

```bash
fafa encode "今天下午三点，我们在会议室讨论新项目的进度。"
# 今15@会议室 吾等→议«新项目»:进度

fafa encode "At 3 p.m. today, we'll discuss the new project's progress in the meeting room."
# 今15@会议室 吾等→议«新项目»:进度     ← 同一句语义，同一句 FaFa

echo "明日は雨が降るでしょうか" | fafa encode -
# 明→雨?
```

### 2）FaFa → 任意语言

`-l` 指定目标语言，默认简体中文（`zh`）。

```bash
fafa decode "今15@会议室 吾等→议«新项目»:进度"          # 今天下午三点，我们在会议室讨论新项目的进度。
fafa decode "今15@会议室 吾等→议«新项目»:进度" -l en     # At 3 p.m. today, we'll discuss the new project's progress in the meeting room.
fafa decode "🐱@垫" -l ja      # 猫がマットの上にいる。
fafa decode "吾→爱→汝" -l fr   # Je t'aime.
fafa decode "知=力" -l de      # Wissen ist Macht.
fafa decode "谢汝!" -l ar      # شكرا!
fafa decode "吾¬知" -l ru      # Я не знаю.
```

支持的常用语言代码（也可直接写语言名称，如 `-l 粤语`、`-l "Brazilian Portuguese"`）：

`zh` `zh-TW` `yue` `en` `ja` `ko` `fr` `de` `es` `pt` `it` `ru` `uk` `ar` `fa` `he` `tr` `hi` `bn` `ur` `th` `vi` `id` `ms` `fil` `my` `km` `lo` `nl` `pl` `cs` `sk` `hu` `ro` `bg` `el` `sv` `da` `no` `fi` `sw` …

（模型能翻译的语言都不设限；内置代码表只是常用快捷方式。）

### 3）裸译码 / 探针

```bash
fafa decode "🐱@垫" -l en --bare   # 不给语法表，只靠模型零样本理解
fafa probe  "🐱@垫"                # 同上的独立命令
```

### 4）自动判断方向 & 交互模式

```bash
fafa auto "猫在垫子上。"     # → 编码：🐱@垫
fafa auto "🐱@垫"            # → 解码：猫在垫子上。
fafa repl                   # 交互循环；/lang en 切换译码目标语言，/quit 退出
```

### 5）离线功能（不联网、不需要任何模型）

```bash
fafa demo                     # 28 条官方样例（中文 + English）
fafa demo love -l ja          # 看某一条的日文版
fafa demo --all               # 全部 11 语种对照（zh en ja ko fr de es pt it ru ar）
fafa spec                     # 一页纸速查表
fafa check "今15@会议室 吾等→议«新项目»:进度"
# ✓ 合法 FaFa · 19 个符号（字(义符) 12，符(算符) 5，数字 2）
fafa check "«OpenAI" ; echo $?   # ✗ 不是合法 FaFa … 退出码 1（括号配平检查）
```

### 6）作为 Python 库

```python
from fafa import encode, decode, probe, resolve_config

cfg = resolve_config()                      # 读 FAFA_API_KEY / FAFA_BASE_URL / FAFA_MODEL
fa  = encode("猫在垫子上。", cfg)            # '🐱@垫'
zh  = decode("🐱@垫", cfg)                  # '猫在垫子上。'
en  = decode("🐱@垫", cfg, target="en")     # 'The cat is on the mat.'
raw = probe("🐱@垫", cfg)                   # 零样本探针：不带规范提示
```

---

## 配置模型（任何 OpenAI 兼容端点）

```bash
export FAFA_API_KEY=sk-...                          # 或 OPENAI_API_KEY
export FAFA_BASE_URL=https://api.openai.com/v1      # 或 OPENAI_BASE_URL
export FAFA_MODEL=gpt-4o-mini                       # 或 OPENAI_MODEL
```

也可以全部走命令行参数：`--api-key` `--base-url` `--model` `--temperature` `--timeout`。

| 提供方 | `--base-url` / `FAFA_BASE_URL` | 模型示例 |
|---|---|---|
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` |
| 通义千问 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` |
| Kimi / Moonshot | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` |
| 智谱 GLM | `https://open.bigmodel.cn/api/paas/v4` | `glm-4-flash` |
| 硅基流动 | `https://api.siliconflow.cn/v1` | `Qwen/Qwen2.5-7B-Instruct` |
| OpenRouter | `https://openrouter.ai/api/v1` | `openai/gpt-4o-mini` |
| **Ollama 本地** | `--provider ollama`（= `http://localhost:11434/v1`） | `qwen2.5:7b` |
| LM Studio / vLLM | `http://localhost:1234/v1` 等 | 任意本地模型 |

> 端点以各平台最新文档为准。本地 Ollama 示例：
> ```bash
> fafa encode "今天天气不错" --provider ollama --model qwen2.5:7b
> ```

## 信息密度

28 条官方样例统计（标点空白不计，`fafa check` 计数）：

| 度量 | 数值 |
|---|---|
| 英文原文总字符数 | 846 |
| 中文原文总字数（不含标点） | 222 |
| FaFa 总符号数 | 197 |
| **FaFa ÷ 英文原文字符** | **23%**（约 4.3× 压缩） |
| **FaFa ÷ 中文原文汉字** | **89%**（比已是高密度的中文再省约 11%） |

最典型的一条：`知=力`（3 个符号）≈ "Knowledge is power."（19 字符）≈ "知识就是力量。"（6 字）。
token 数随分词器不同，这里不作倍率承诺；字符级已显著更短。

---

## 项目结构

```
fafa-language/
├── README.md / README_EN.md   # 项目说明（中 / 英）
├── SPEC.md                    # FaFa 语言规范 v2.0（含 v2 玄书章节 · 权威）
├── docs/
│   ├── index.html             # 网页版单文件（GitHub Pages 入口，自动生成勿手改）
│   ├── DESIGN.md              # 设计哲学：为什么 LLM 一看就懂、人类一眼看不懂、方案取舍
│   └── ZERO_SHOT.md           # 零样本可读性自测协议与打分模板
├── web/
│   └── template.html          # 网页版模板（数据占位，由 scripts/build_web.py 注入）
├── fafa/                      # Python 包（核心零依赖）
│   ├── spec.py                # 26 个算符（v1 + v2 玄符）、语言表、离线校验器 check / cheatsheet
│   ├── xuan.py                # v2「玄书」表层：玄字表/玄符表/玄象表 + seal / unseal
│   ├── lexicon.py             # 确定性词典：149 个概念（136 词条 + 13 算符）× 9 语种
│   ├── rulemt.py              # 确定性离线引擎：短语表 + 词典逐词对译（不调用模型）
│   ├── prompts.py             # 编码 / 译码 / 探针提示词（由算符表自动生成，防漂移）
│   ├── llm.py                 # 极简 OpenAI 兼容客户端（urllib，自动重试一次）
│   ├── codec.py               # encode / decode / probe / auto（默认 rule 引擎，可选 llm）
│   ├── samples.py             # 28 条官方样例（11 语种）
│   └── cli.py                 # 命令行入口
├── examples/
│   ├── samples.json           # 28 条 × 11 语种完整对照
│   └── samples.md             # 可读版表格
├── scripts/
│   ├── export_examples.py     # 从 samples.py 导出 examples/
│   └── build_web.py           # 从 fafa/ 源构建网页版 docs/index.html
├── tests/                     # 126 项 pytest（离线为主；含 JS/Python 引擎一致性测试）
└── .github/workflows/ci.yml
```

## 文档

- [SPEC.md](SPEC.md) — **FaFa 语言规范 v2.0**：三书、26 算符、语法规则 R1–R10、词法、校验、v2 玄书、离线引擎
- [docs/DESIGN.md](docs/DESIGN.md) — 设计哲学与取舍：候选方案对比、信息效率、局限与诚实声明
- [docs/ZERO_SHOT.md](docs/ZERO_SHOT.md) — 零样本可读性自测协议
- [examples/samples.md](examples/samples.md) — 官方样例表

## 开发与测试

```bash
pip install -e ".[dev]"
pytest                      # 126 项测试，不联网（模型通路用本地 mock 端点）
python scripts/export_examples.py
python scripts/build_web.py # 重新生成网页版 docs/index.html
```

## 局限与诚实声明

- **不是加密**：规范完全公开。"人类一眼看不懂"是指未经学习一眼读不懂，不是不可破译；请勿用于安全目的。
- **零样本可读性依模型而异**：大模型强于小模型，强推理模型强于弱模型；冷门算符在个别分词器里可能被拆成多字节。请用 `fafa probe` 实测。
- **有损压缩的边界**：FaFa 追求语义等价，不保留诗歌的韵律、双关、方言语感；法律文本等精确情态建议在 `()` 里补充或保留 `«原文»`。
- **存在多解**：`:` 可为"是"或"的"，`→` 可为动词或动作链，靠上下文消歧。
- **没有读音设计**：FaFa 是写给模型「看」的书写系统，不面向口语。
- **玄书不是加密**：`unseal` 是公开的确定性查表；它只是把表层换成冷僻字与冷僻符，提高人类一眼阅读的成本。
- **规则引擎的可译范围是受控的**：词典 149 概念（136 词条 + 13 算符）/ 9 语种 + 28 条样例短语表；词表之外以 `«…»` 原样保留，不做猜译。要开放域任意翻译，请用 `--engine llm`。

## Roadmap

- **FaFa-Eval**：多模型零样本可读性排行榜（协议已定，见 ZERO_SHOT.md）
- ~~**离线确定性子集**~~ ✅ v2.0 已交付：`--engine rule` 短语表 + 受控词典，零模型零网络
- ~~**v2 玄书表层**~~ ✅ v2.0 已交付：冷僻玄字/玄符 + 去 emoji，机械可逆
- **扩大词典**：从 149 概念扩到数千概念，并加动词屈折 / 语序重排规则
- **v2 探索**：二维网格书写、确定性语气层、诗词扩展层
- **周边**：IDE 语法高亮、浏览器划词转 FaFa、聊天上下文压缩中间层

## License

[MIT](LICENSE) © 2026 AI-ZH