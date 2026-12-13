#!/usr/bin/env python3
"""Fail when an HTML file is not reachable from the public site.

Roots are sitemap.xml URLs plus the app endpoints under share/ and strava/
(deep links that are intentionally omitted from the sitemap). Every other
HTML file must be reached by following internal links from those roots.
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://syntax.fitness"
URL_ATTRS = {
    "href",
    "src",
    "poster",
    "data-light",
    "data-dark",
    "data-poster-light",
    "data-poster-dark",
    "data-shot",
}


class Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.refs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._take(attrs)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._take(attrs)

    def _take(self, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if not value:
                continue
            if key in URL_ATTRS or (key == "content" and value.startswith(("http://", "https://", "/"))):
                self.refs.append(value)


def to_html_rel(source: Path, raw: str) -> str | None:
    value = raw.strip()
    if not value or value.startswith(("#", "mailto:", "javascript:", "data:", "tel:", "//")):
        return None
    if value.startswith(("http://", "https://")) and not value.startswith(SITE):
        return None
    path = value.split("#", 1)[0].split("?", 1)[0]
    if path.startswith(SITE):
        path = path[len(SITE) :] or "/"
    if path.startswith(("http://", "https://")):
        return None
    if path.startswith("/") or path == "":
        if path in ("", "/"):
            target = ROOT / "index.html"
        else:
            relative = path.lstrip("/")
            if relative.endswith("/"):
                relative += "index.html"
            target = ROOT / relative
    else:
        target = source.parent / path
    try:
        target = target.resolve()
        target.relative_to(ROOT)
    except ValueError:
        return None
    if target.is_dir():
        target = target / "index.html"
    if not target.is_file() or target.suffix.lower() != ".html":
        return None
    return target.relative_to(ROOT).as_posix()


def outgoing(path: Path) -> set[str]:
    page = Collector()
    page.feed(path.read_text(encoding="utf-8"))
    found = set()
    for raw in page.refs:
        rel = to_html_rel(path, raw)
        if rel:
            found.add(rel)
    return found


def roots() -> tuple[set[str], list[str]]:
    errors: list[str] = []
    found: set[str] = set()
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for loc in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", sitemap):
        rel = to_html_rel(ROOT / "sitemap.xml", loc.strip())
        if rel is None:
            errors.append(f"sitemap loc is not an HTML file: {loc.strip()}")
        else:
            found.add(rel)
    for prefix in ("share", "strava"):
        for path in (ROOT / prefix).rglob("*.html"):
            found.add(path.relative_to(ROOT).as_posix())
    return found, errors


def main() -> int:
    start, errors = roots()
    seen: set[str] = set()
    queue = list(start)
    while queue:
        rel = queue.pop()
        if rel in seen:
            continue
        seen.add(rel)
        path = ROOT / rel
        if not path.is_file():
            errors.append(f"missing HTML root: {rel}")
            continue
        for nxt in outgoing(path):
            if nxt not in seen:
                queue.append(nxt)

    pages = {
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*.html")
        if ".git" not in path.parts
    }
    orphans = sorted(pages - seen)
    if orphans:
        errors.append("HTML files not reachable from the sitemap or app endpoints:")
        errors.extend(f"  {rel}" for rel in orphans)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"reachable html ok: {len(seen)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
