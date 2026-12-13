#!/usr/bin/env python3
"""Fail when Syntax release links disagree about the version.

Every releases/download and releases/tag URL for sqminus/syntax-site must
name one version, and an APK filename must match its download tag. A partial
bump (one page left behind) fails.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT_SUFFIXES = {".html", ".css", ".js", ".md", ".xml", ".svg", ".json", ".txt", ".yml", ".yaml"}
RELEASE = re.compile(
    r"https://github\.com/sqminus/syntax-site/releases/"
    r"(?:download/(v\d+\.\d+\.\d+)/syntax-(\d+\.\d+\.\d+)\.apk|tag/(v\d+\.\d+\.\d+))"
)


def main() -> int:
    found: list[tuple[str, int, str, str]] = []
    errors: list[str] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        for match in RELEASE.finditer(text):
            line = text[: match.start()].count("\n") + 1
            if match.group(1):
                tag, filename = match.group(1), match.group(2)
                if tag[1:] != filename:
                    errors.append(f"{rel}:{line}: download tag {tag} does not match syntax-{filename}.apk")
                version = tag
            else:
                version = match.group(3)
            found.append((rel, line, version, match.group(0)))

    versions = sorted({item[2] for item in found})
    if not found:
        errors.append("no Syntax release links found")
    elif len(versions) > 1:
        errors.append("Syntax release links use more than one version: " + ", ".join(versions))
        for rel, line, version, url in found:
            errors.append(f"{rel}:{line}: {version} {url}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"apk versions ok: {versions[0]} ({len(found)} links)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
