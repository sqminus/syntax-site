#!/usr/bin/env python3
"""Static site PR gate. Scan working files, including new untracked pages."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMITS = {".html": 32_768, ".js": 16_384, ".css": 65_536}
COMMENTS = re.compile(r"<!--(.*?)-->|/\*(.*?)\*/|^\s*//([^\n]*)", re.S | re.M)
CODE = re.compile(
    r"^\s*</?[a-z][\w-]*(?:\s|/?>)|</[a-z]+>|(?:const|let|var|function)\s+\w+|"
    r"[\w.]+\([^\n]*\)\s*;|[.#\w-]+\s*\{[^}]*:|^[\w-]+:\s*[^;]+;",
    re.I | re.M,
)
MARKERS = re.compile(
    r"\b(?:TODO|FIXME)\b|as an AI language model|here(?:'s| is) the updated code|"
    r"lorem ipsum|delve into the world of|作为一个(?:AI|人工智能)语言模型", re.I,
)


def issues(source, suffix):
    if len(source.encode()) > LIMITS[suffix]:
        yield f"over {LIMITS[suffix]} bytes"
    for match in MARKERS.finditer(source):
        yield f"placeholder or boilerplate: {match.group()}"
    for comment in COMMENTS.finditer(source):
        body = next(group for group in comment.groups() if group is not None)
        if CODE.search(body.strip()):
            yield f"commented code: {body.strip()[:70]}"
    # The Build pages display an SDK console.log example inside <pre>.
    if suffix == ".html":
        source = re.sub(r"<pre\b[^>]*>.*?</pre>", "", source, flags=re.I | re.S)
    if re.search(r"\bconsole\s*\.\s*(log|debug)\s*\(", source):
        yield "debug logging"


def main():
    failed = False
    for path in sorted(ROOT.rglob("*")):
        if ".git" in path.parts or path.suffix not in LIMITS or not path.is_file():
            continue
        for issue in issues(path.read_text(encoding="utf-8"), path.suffix):
            print(f"{path.relative_to(ROOT)}: {issue}")
            failed = True
    for command in (["node", "--check", "site.js"], [sys.executable, "scripts/check_site.py"],
                    [sys.executable, "scripts/run_checks.py"]):
        print("+", *command, flush=True)
        if subprocess.run(command, cwd=ROOT).returncode:
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
