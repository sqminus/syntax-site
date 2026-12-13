#!/usr/bin/env python3
"""Fail when a file in images/ or videos/ is not named by the site source.

A filename counts only with a boundary before it, so active-light.png does
not match inside ipad-active-light.png. Mentions in HTML, CSS, JS, Markdown,
XML, SVG, and JSON count. The asset file itself does not.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSET_DIRS = ("images", "videos")
TEXT_SUFFIXES = {".html", ".css", ".js", ".md", ".xml", ".svg", ".json", ".txt", ".yml", ".yaml"}


def corpus() -> str:
    chunks: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        # An SVG mark must be named from a page or doc, not from itself.
        if path.parent.name in ASSET_DIRS:
            continue
        chunks.append(path.read_text(encoding="utf-8"))
    return "\n".join(chunks)


def main() -> int:
    text = corpus()
    missing: list[str] = []
    for dirname in ASSET_DIRS:
        directory = ROOT / dirname
        if not directory.is_dir():
            continue
        for path in sorted(directory.iterdir()):
            if not path.is_file():
                continue
            if re.search(r"(?<![A-Za-z0-9_-])" + re.escape(path.name), text):
                continue
            missing.append(path.relative_to(ROOT).as_posix())
    if missing:
        print("unreferenced assets:", file=sys.stderr)
        for rel in missing:
            print(f"  {rel}", file=sys.stderr)
        return 1
    print("referenced assets ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
