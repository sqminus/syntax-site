#!/usr/bin/env python3
"""Build gate for the static syntax.fitness site.

There is no compiler. This command is the build: site.js must parse, the
GitHub Pages root must be present, HTML must be well-formed, text files must
use the repo's format, and every internal link must resolve.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://syntax.fitness"
TEXT_SUFFIXES = {".html", ".css", ".js", ".md", ".xml", ".svg", ".json", ".txt", ".yml", ".yaml"}
URL_ATTRS = {
    "href",
    "src",
    "poster",
    "action",
    "data-light",
    "data-dark",
    "data-poster-light",
    "data-poster-dark",
    "data-shot",
}
VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}
REQUIRED = (
    "CNAME",
    ".nojekyll",
    "index.html",
    "zh/index.html",
    "style.css",
    "site.js",
    "sitemap.xml",
    "robots.txt",
)
ABS_URL = re.compile(
    r"https://syntax\.fitness(?:/[A-Za-z0-9_./~%-]*)?(?:\?[A-Za-z0-9_.=&%-]*)?"
)
CSS_URL = re.compile(r"""url\(\s*['"]?([^'")]+)['"]?\s*\)""")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, tuple[int, int]]] = []
        self.ids: list[tuple[str, tuple[int, int]]] = []
        self.refs: list[tuple[str, tuple[int, int]]] = []
        self.json_ld: list[tuple[str, tuple[int, int]]] = []
        self.errors: list[str] = []
        self._json_ld_at: tuple[int, int] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._collect(tag, attrs)
        if tag not in VOID_TAGS:
            self.stack.append((tag, self.getpos()))
        if tag == "script" and dict(attrs).get("type") == "application/ld+json":
            self._json_ld_at = self.getpos()

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._json_ld_at is not None:
            self._json_ld_at = None
        if tag in VOID_TAGS:
            return
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                if index != len(self.stack) - 1:
                    skipped = ", ".join(f"<{name}> at {pos}" for name, pos in self.stack[index + 1 :])
                    self.errors.append(f"line {self.getpos()[0]}: </{tag}> closed while {skipped} still open")
                del self.stack[index:]
                return
        self.errors.append(f"line {self.getpos()[0]}: stray </{tag}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._collect(tag, attrs)

    def handle_data(self, data: str) -> None:
        if self._json_ld_at is not None:
            self.json_ld.append((data, self._json_ld_at))

    def _collect(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        found = dict(attrs)
        if "id" in found and found["id"]:
            self.ids.append((found["id"], self.getpos()))
        if tag == "img" and "alt" not in found:
            self.errors.append(f"line {self.getpos()[0]}: <img> missing alt")
        for key, value in attrs:
            if not value:
                continue
            if key in URL_ATTRS or (key == "content" and value.startswith(("http://", "https://", "/"))):
                self.refs.append((value, self.getpos()))


def iter_text_files() -> list[Path]:
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        files.append(path)
    return files


def fail(errors: list[str]) -> int:
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{len(errors)} error(s)", file=sys.stderr)
    return 1


def check_node(errors: list[str]) -> None:
    result = subprocess.run(
        ["node", "--check", "site.js"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        errors.append(f"node --check site.js failed: {detail}")


def check_required(errors: list[str]) -> None:
    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            errors.append(f"missing publish file: {rel}")


def check_format(errors: list[str]) -> None:
    for path in iter_text_files():
        rel = path.relative_to(ROOT).as_posix()
        data = path.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{rel}: not utf-8 ({exc})")
            continue
        if "\r" in text:
            errors.append(f"{rel}: CRLF or bare CR")
        if data and not data.endswith(b"\n"):
            errors.append(f"{rel}: missing final newline")
        for number, line in enumerate(text.splitlines(), 1):
            if line.endswith(" ") or line.endswith("\t"):
                errors.append(f"{rel}:{number}: trailing whitespace")
            if "\t" in line:
                errors.append(f"{rel}:{number}: tab indent")


def resolve_repo_path(url_path: str) -> Path:
    cleaned = url_path.split("#", 1)[0].split("?", 1)[0]
    if cleaned in ("", "/"):
        return ROOT / "index.html"
    relative = cleaned.lstrip("/")
    if relative.endswith("/"):
        relative += "index.html"
    return ROOT / relative


def check_target(source: str, raw: str, line: int, errors: list[str]) -> None:
    value = raw.strip()
    if not value or value.startswith(("mailto:", "javascript:", "data:", "tel:", "//")):
        return
    if value.startswith(("http://", "https://")) and not value.startswith(SITE):
        return

    fragment = ""
    path_part = value
    if value.startswith("#"):
        fragment = value[1:]
        target = ROOT / source
    else:
        if "#" in value:
            path_part, fragment = value.split("#", 1)
        path_part = path_part.split("?", 1)[0]
        if path_part.startswith(SITE):
            path_part = path_part[len(SITE) :] or "/"
        if path_part.startswith(("http://", "https://")):
            return
        if path_part.startswith("/"):
            target = resolve_repo_path(path_part)
        elif path_part == "":
            target = ROOT / source
        else:
            target = (ROOT / source).parent / path_part
        try:
            target = target.resolve()
            target.relative_to(ROOT)
        except ValueError:
            errors.append(f"{source}:{line}: link escapes repo: {raw}")
            return
        if not target.is_file():
            errors.append(f"{source}:{line}: missing {raw}")
            return

    if fragment:
        if target.suffix.lower() != ".html":
            errors.append(f"{source}:{line}: fragment on non-html target: {raw}")
            return
        ids = set(page_ids(target))
        if fragment not in ids:
            errors.append(f"{source}:{line}: missing fragment #{fragment} in {target.relative_to(ROOT).as_posix()}")


_ID_CACHE: dict[Path, list[str]] = {}


def page_ids(path: Path) -> list[str]:
    cached = _ID_CACHE.get(path)
    if cached is not None:
        return cached
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    ids = [item for item, _ in page.ids]
    _ID_CACHE[path] = ids
    return ids


def check_html_and_links(errors: list[str]) -> None:
    pages: dict[Path, Page] = {}
    for path in sorted(ROOT.rglob("*.html")):
        if ".git" in path.parts:
            continue
        page = Page()
        try:
            page.feed(path.read_text(encoding="utf-8"))
            page.close()
        except Exception as exc:  # html.parser raises Error or AssertionError
            errors.append(f"{path.relative_to(ROOT).as_posix()}: html parse error: {exc}")
            continue
        pages[path] = page
        rel = path.relative_to(ROOT).as_posix()
        if page.stack:
            still = ", ".join(f"<{name}> at line {pos[0]}" for name, pos in page.stack)
            errors.append(f"{rel}: unclosed {still}")
        errors.extend(f"{rel}: {item}" for item in page.errors)
        seen: dict[str, tuple[int, int]] = {}
        for element_id, pos in page.ids:
            if element_id in seen:
                errors.append(f"{rel}:{pos[0]}: duplicate id {element_id!r} (first at line {seen[element_id][0]})")
            else:
                seen[element_id] = pos
        for block, pos in page.json_ld:
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}:{pos[0]}: JSON-LD is not valid JSON ({exc.msg})")
        for raw, pos in page.refs:
            check_target(rel, raw, pos[0], errors)

    for path in iter_text_files():
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        for match in ABS_URL.finditer(text):
            line = text[: match.start()].count("\n") + 1
            check_target(rel, match.group(0), line, errors)
        if path.suffix.lower() == ".css":
            for match in CSS_URL.finditer(text):
                line = text[: match.start()].count("\n") + 1
                check_target(rel, match.group(1), line, errors)
        if path.suffix.lower() == ".md":
            for match in MD_LINK.finditer(text):
                line = text[: match.start()].count("\n") + 1
                check_target(rel, match.group(1), line, errors)

    sitemap = ROOT / "sitemap.xml"
    if sitemap.is_file():
        for loc in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", sitemap.read_text(encoding="utf-8")):
            check_target("sitemap.xml", loc.strip(), 1, errors)


def main() -> int:
    errors: list[str] = []
    check_node(errors)
    check_required(errors)
    check_format(errors)
    check_html_and_links(errors)
    if errors:
        return fail(errors)
    print("build ok: site.js parses, HTML/format lint clean, internal links resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
