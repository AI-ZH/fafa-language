#!/usr/bin/env python3
"""把 fafa/samples.py 中的官方样例导出为 examples/samples.json 与 examples/samples.md。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa.samples import EXTRA_LANGS, SAMPLES  # noqa: E402
from fafa.spec import SPEC_VERSION  # noqa: E402
from fafa.xuan import seal  # noqa: E402


def main() -> None:
    out = ROOT / "examples"
    out.mkdir(exist_ok=True)

    payload = {
        "name": "FaFa",
        "spec_version": SPEC_VERSION,
        "note": "同一句 FaFa 是语言无关的语义表示，可还原为任意语言；各语言译文为语义等价的自然表达。",
        "languages": ["zh", "en", *EXTRA_LANGS],
        "count": len(SAMPLES),
        "samples": [{**s, "v2": seal(s["fafa"])} for s in SAMPLES],
    }
    (out / "samples.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        f"# FaFa 官方样例（{len(SAMPLES)} 条，规范 v{SPEC_VERSION}）",
        "",
        "> 同一句 FaFa 是语言无关的语义表示，可还原为任意语言。完整 11 语种对照见 `samples.json`。",
        "",
        "| # | FaFa | FaFa·玄书 v2 | 中文 | English |",
        "|---|---|---|---|---|",
    ]
    for i, s in enumerate(SAMPLES, 1):
        cells = [f"{i}", f"`{s['fafa']}`", f"`{seal(s['fafa'])}`", s["zh"], s["en"].replace("|", "\\|")]
        lines.append("| " + " | ".join(cells) + " |")
    (out / "samples.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"exported {len(SAMPLES)} samples → {out}")


if __name__ == "__main__":
    main()