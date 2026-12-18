#!/usr/bin/env python3
"""从 fafa/ 的 Python 源构建单文件网页版 docs/index.html（保证与 CLI 同源同步）。

用法:  python scripts/build_web.py
输出:  docs/index.html（自包含单页，无外部依赖，可直接双击打开，也供 GitHub Pages 托管）
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa import __version__  # noqa: E402
from fafa import lexicon as LX  # noqa: E402
from fafa.samples import SAMPLES  # noqa: E402
from fafa.spec import OP_CHARS, SIGIL, SIGIL_V2, SPEC_VERSION  # noqa: E402
from fafa.xuan import XUAN_CHAR_PAIRS, XUAN_EMOJI_MAP, XUAN_OP_MAP, V2_OP_CHARS  # noqa: E402

TEMPLATE = ROOT / "web" / "template.html"
OUTPUT = ROOT / "docs" / "index.html"
PLACEHOLDER = "/*__FAFA_DATA__*/null"


def build_data() -> dict:
    return {
        "pkgVersion": __version__,
        "spec": SPEC_VERSION,
        "langs": list(LX.LANGS),
        "entries": [[fa, pos, forms] for fa, pos, forms in LX.ENTRIES],
        "opDisplay": LX.OP_DISPLAY,
        "enPossessive": LX.EN_POSSESSIVE,
        "finalPunct": LX.FINAL_PUNCT,
        "samples": SAMPLES,
        "xuan": {
            "charPairs": [list(p) for p in XUAN_CHAR_PAIRS],
            "opMap": dict(XUAN_OP_MAP),
            "emojiMap": dict(XUAN_EMOJI_MAP),
            "sigilV1": SIGIL,
            "sigilV2": SIGIL_V2,
        },
        "opCharsV1": "".join(sorted(OP_CHARS)),
        "opCharsV2": "".join(sorted(V2_OP_CHARS)),
    }


def render() -> str:
    tpl = TEMPLATE.read_text(encoding="utf-8")
    data = json.dumps(build_data(), ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/")
    html = tpl.replace(PLACEHOLDER, data)
    html = html.replace("__PKG_VERSION__", __version__).replace("__SPEC_VERSION__", SPEC_VERSION)
    return html


def main() -> None:
    html = render()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html, encoding="utf-8")
    kb = len(html.encode("utf-8")) / 1024
    print(f"built {OUTPUT.relative_to(ROOT)}  ({kb:.1f} KiB)")


if __name__ == "__main__":
    main()
