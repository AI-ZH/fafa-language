"""fafa 命令行工具。

  fafa encode  <文本>        任意语言 → FaFa（默认规则引擎，不依赖 AI 模型）
  fafa decode  <FaFa>        FaFa → 任意主流语言（-l en / ja / fr …）
  fafa auto    <文本>        自动判断方向（FaFa ⇄ 人类语言）
  fafa seal    <FaFa>        v1 标准形式 → v2「玄书」表层
  fafa unseal  <FaFa>        v2「玄书」表层 → v1 标准形式
  fafa probe   <FaFa>        零样本探针（不给语法表，只问「什么意思」；需模型）
  fafa check   <FaFa>        离线校验 + 符号统计（同时接受 v1 / v2）
  fafa demo                  离线查看官方样例
  fafa spec                  离线查看一页纸速查表（--v2 看玄书符号）
  fafa repl                  交互模式（默认规则引擎）
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from . import codec, rulemt, xuan
from .llm import Config, LLMError, resolve_config
from .samples import EXTRA_LANGS, SAMPLES
from .spec import SPEC_VERSION, check, cheatsheet, describe_counts

_ORDER = ("han", "emoji", "op", "extra", "digit", "latin", "other")


def _read_text(parts: List[str]) -> str:
    if len(parts) == 1 and parts[0] == "-":
        return sys.stdin.read()
    return " ".join(parts)


def _add_engine_arg(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--engine", choices=["rule", "llm"], default="rule",
        help="转换引擎：rule = 确定性离线词典引擎（默认，不依赖任何 AI 模型）；llm = 调用大模型",
    )


def _add_llm_args(p: argparse.ArgumentParser) -> None:
    g = p.add_argument_group("模型配置（任何 OpenAI 兼容端点）")
    g.add_argument("--provider", choices=["openai", "ollama"], help="快捷提供方：ollama = 本地 Ollama")
    g.add_argument("--base-url", help="API 端点，默认读 FAFA_BASE_URL / OPENAI_BASE_URL")
    g.add_argument("--api-key", help="API Key，默认读 FAFA_API_KEY / OPENAI_API_KEY")
    g.add_argument("--model", help="模型名，默认读 FAFA_MODEL / OPENAI_MODEL")
    g.add_argument("--temperature", type=float, help="采样温度（默认 0.2）")
    g.add_argument("--timeout", type=float, help="请求超时秒数（默认 120）")


def _cfg_from_args(args: argparse.Namespace) -> Config:
    return resolve_config(
        api_key=getattr(args, "api_key", None),
        base_url=getattr(args, "base_url", None),
        model=getattr(args, "model", None),
        temperature=getattr(args, "temperature", None),
        timeout=getattr(args, "timeout", None),
        provider=getattr(args, "provider", None),
    )


# ---------------------------------------------------------------------------
# 子命令实现
# ---------------------------------------------------------------------------
def cmd_encode(args: argparse.Namespace) -> int:
    text = _read_text(args.text)
    engine = getattr(args, "engine", "rule")
    cfg = _cfg_from_args(args) if engine == "llm" else None
    out = codec.encode(text, cfg, engine=engine, lang=args.lang)
    if getattr(args, "script", "v1") == "v2":
        out = xuan.seal(out)
    print(out)
    return 0


def cmd_decode(args: argparse.Namespace) -> int:
    text = _read_text(args.text)
    engine = getattr(args, "engine", "rule")
    if args.bare:
        if engine != "llm":
            print("fafa: --bare 是零样本探针，需要模型：请加 --engine llm 并配置 API Key", file=sys.stderr)
            return 2
        out = codec.probe(text, _cfg_from_args(args), target=args.lang)
    else:
        cfg = _cfg_from_args(args) if engine == "llm" else None
        out = codec.decode(text, cfg, target=args.lang, engine=engine)
    print(out)
    return 0


def cmd_seal(args: argparse.Namespace) -> int:
    text = _read_text(args.text)
    out = xuan.seal(text)
    if args.sigil:
        out = xuan.SIGIL_V2 + out
    print(out)
    return 0


def cmd_unseal(args: argparse.Namespace) -> int:
    text = _read_text(args.text)
    print(xuan.unseal(text))
    return 0


def cmd_probe(args: argparse.Namespace) -> int:
    text = _read_text(args.text)
    out = codec.probe(text, _cfg_from_args(args), target=args.lang)
    print(out)
    return 0


def cmd_auto(args: argparse.Namespace) -> int:
    text = _read_text(args.text)
    engine = getattr(args, "engine", "rule")
    cfg = _cfg_from_args(args) if engine == "llm" else None
    direction, out = codec.auto(text, cfg, target=args.lang, engine=engine)
    print(out)
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    text = _read_text(args.text)
    res = check(text)
    if args.json:
        print(json.dumps({
            "ok": res.ok, "errors": res.errors, "warnings": res.warnings,
            "symbols": res.symbols, "counts": res.counts,
        }, ensure_ascii=False, indent=2))
    else:
        ordered = {k: res.counts[k] for k in _ORDER if k in res.counts}
        mark = "✓ 合法 FaFa" if res.ok else "✗ 不是合法 FaFa"
        print(f"{mark} · {res.symbols} 个符号（{describe_counts(ordered)}）")
        for e in res.errors:
            print(f"  错误: {e}")
        for w in res.warnings:
            print(f"  提示: {w}")
    return 0 if res.ok else 1


def cmd_demo(args: argparse.Namespace) -> int:
    samples = SAMPLES
    if args.id:
        samples = [s for s in SAMPLES if s["id"] == args.id]
        if not samples:
            print(f"未找到样例: {args.id}", file=sys.stderr)
            return 1
    if args.json:
        print(json.dumps(samples, ensure_ascii=False, indent=2))
        return 0
    print(f"FaFa 官方样例 · 共 {len(samples)} 条 · 规范 v{SPEC_VERSION}")
    print("─" * 60)
    for i, s in enumerate(samples, 1):
        print(f"{i:>2}. {s['fafa']}")
        print(f"    中文  {s['zh']}")
        print(f"    EN    {s['en']}")
        extras = [k for k in EXTRA_LANGS if k in s] if args.all else []
        if not args.all and args.lang and args.lang not in ("zh", "en"):
            extras = [args.lang] if args.lang in s else []
        for k in extras:
            print(f"    {k:<5} {s[k]}")
        print()
    print("以上为 LLM 直接读写的语义对照，不是逐词直译；同一句 FaFa 可还原为任意语言。")
    return 0


def cmd_spec(args: argparse.Namespace) -> int:
    print(cheatsheet("v2" if args.v2 else "v1"))
    return 0


def cmd_repl(args: argparse.Namespace) -> int:
    engine = getattr(args, "engine", "rule")
    cfg = _cfg_from_args(args) if engine == "llm" else None
    target = args.lang or "zh"
    print("FaFa REPL — 输入普通文本 → FaFa；输入 FaFa → 目标语言。")
    print(f"引擎: {engine}   当前译码目标语言: {target}   （/lang en 切换 · /quit 退出）")
    print("─" * 60)
    while True:
        try:
            line = input("fafa› ")
        except EOFError:
            print()
            break
        except KeyboardInterrupt:
            print()
            break
        s = line.strip()
        if not s:
            continue
        if s in ("/quit", "/exit", "/q"):
            break
        if s.startswith("/lang"):
            target = s[5:].strip() or target
            print(f"译码目标语言 → {target}")
            continue
        try:
            if codec.looks_like_fafa(s):
                print("  " + codec.decode(s, cfg, target=target, engine=engine))
            else:
                print("  " + codec.encode(s, cfg, engine=engine))
        except (LLMError, ValueError) as e:
            print(f"  错误: {e}", file=sys.stderr)
    return 0


# ---------------------------------------------------------------------------
# 解析器
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fafa",
        description="FaFa（发发）— 写给大语言模型的极简语义语言 · 双向转换器（默认离线规则引擎，不依赖 AI 模型）",
        epilog="示例:  fafa encode \"猫在垫子上。\"   |   fafa encode \"猫在垫子上。\" --script v2   |   fafa decode \"🐱@垫\" -l en   |   fafa decode \"貓@氈\" -l en   |   fafa demo",
    )
    p.add_argument("--version", action="version", version=f"fafa {__version__} (FaFa spec {SPEC_VERSION})")
    sub = p.add_subparsers(dest="cmd", metavar="<command>")

    # encode
    e = sub.add_parser("encode", help="任意语言 → FaFa")
    e.add_argument("text", nargs="+", help="原文；写 - 从标准输入读取")
    e.add_argument("-l", "--lang", default="auto", help="源语言提示（可省，自动识别：zh en ja ko fr de es ru ar …）")
    e.add_argument("--script", choices=["v1", "v2"], default="v1", help="输出表层：v1 标准形式（默认）/ v2 玄书")
    _add_engine_arg(e)
    _add_llm_args(e)
    e.set_defaults(func=cmd_encode)

    # decode
    d = sub.add_parser("decode", help="FaFa → 指定语言（默认简体中文）")
    d.add_argument("text", nargs="+", help="FaFa 文本；写 - 从标准输入读取")
    d.add_argument("-l", "--lang", default="zh", help="目标语言代码或名称：zh en ja ko fr de es ru ar …（默认 zh）")
    d.add_argument("--bare", action="store_true", help="裸译码：不带语法表，只靠模型零样本理解（需 --engine llm）")
    _add_engine_arg(d)
    _add_llm_args(d)
    d.set_defaults(func=cmd_decode)

    # auto
    a = sub.add_parser("auto", help="自动判断方向并转换")
    a.add_argument("text", nargs="+", help="任意文本或 FaFa；写 - 从标准输入读取")
    a.add_argument("-l", "--lang", default="zh", help="译码时的目标语言（默认 zh）")
    _add_engine_arg(a)
    _add_llm_args(a)
    a.set_defaults(func=cmd_auto)

    # seal / unseal
    sl = sub.add_parser("seal", help="把 v1 标准 FaFa 转成 v2「玄书」表层（确定性、可逆）")
    sl.add_argument("text", nargs="+", help="FaFa 文本；写 - 从标准输入读取")
    sl.add_argument("--sigil", action="store_true", help="在开头加上 v2 徽记 ⟁")
    sl.set_defaults(func=cmd_seal)

    us = sub.add_parser("unseal", help="把 v2「玄书」表层还原为 v1 标准 FaFa（确定性、可逆）")
    us.add_argument("text", nargs="+", help="玄书文本；写 - 从标准输入读取")
    us.set_defaults(func=cmd_unseal)

    # probe
    pr = sub.add_parser("probe", help="零样本探针：不给语法表，只问「什么意思」")
    pr.add_argument("text", nargs="+", help="FaFa 文本；写 - 从标准输入读取")
    pr.add_argument("-l", "--lang", default="zh", help="希望模型回答的语言（默认 zh）")
    _add_llm_args(pr)
    pr.set_defaults(func=cmd_probe)

    # check
    c = sub.add_parser("check", help="离线校验一段 FaFa 并统计符号（不需要联网）")
    c.add_argument("text", nargs="+", help="FaFa 文本；写 - 从标准输入读取")
    c.add_argument("--json", action="store_true", help="输出 JSON")
    c.set_defaults(func=cmd_check)

    # demo
    dm = sub.add_parser("demo", help="离线查看官方样例（不需要联网）")
    dm.add_argument("id", nargs="?", help="只看某一条，如 love / meeting / quick-fox")
    dm.add_argument("-l", "--lang", help="额外显示某种语言的译文：en ja ko fr de es pt it ru ar")
    dm.add_argument("--all", action="store_true", help="显示全部可用语言")
    dm.add_argument("--json", action="store_true", help="输出 JSON")
    dm.set_defaults(func=cmd_demo)

    # spec
    sp = sub.add_parser("spec", help="离线查看一页纸速查表（不需要联网）")
    sp.add_argument("--v2", action="store_true", help="显示 v2「玄书」表层符号")
    sp.set_defaults(func=cmd_spec)

    # repl
    rp = sub.add_parser("repl", help="交互模式：输入即转换")
    rp.add_argument("-l", "--lang", default="zh", help="译码时的目标语言（默认 zh）")
    _add_engine_arg(rp)
    _add_llm_args(rp)
    rp.set_defaults(func=cmd_repl)

    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "cmd", None):
        parser.print_help()
        return 0
    try:
        return int(args.func(args) or 0)
    except LLMError as e:
        print(f"fafa: 错误：{e}", file=sys.stderr)
        return 2
    except ValueError as e:
        print(f"fafa: 错误：{e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print(file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())