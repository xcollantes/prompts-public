#!/usr/bin/env python3
"""Fetch and extract clean article text from a URL, file, or stdin.

Output formats: text (default), json, markdown.

Usage:
    python fetch_article.py https://example.com/post
    python fetch_article.py https://example.com/post --format json
    python fetch_article.py article.html --format markdown
    python fetch_article.py - < article.html
    python fetch_article.py article.pdf
    cat article.txt | python fetch_article.py -

Strategy:
    1. URL  -> urllib download, detect content-type, route to HTML/PDF parser
    2. File -> read bytes, detect via extension + magic, route
    3. HTML -> readability-style extraction with stdlib only (no deps)
    4. PDF  -> use `pdftotext` if available, else suggest install
    5. RSS  -> parse channel items, emit list

Exit codes:
    0 ok
    1 fetch error
    2 parse error
    3 unsupported content type
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Optional
from xml.etree import ElementTree as ET

USER_AGENT = "Mozilla/5.0 (compatible; HermesAgent/1.0; +summarize-articles)"
TIMEOUT = 30

# Tags whose content we always drop.
DROP_TAGS = {
    "script", "style", "noscript", "iframe", "svg", "canvas",
    "nav", "header", "footer", "aside", "form", "button", "select",
    "input", "textarea", "menu", "dialog",
}
# Tags we treat as block-level so we insert newlines around them.
BLOCK_TAGS = {
    "p", "div", "section", "article", "li", "ul", "ol", "blockquote",
    "pre", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "table", "br",
}
# Class/id substrings that strongly signal junk (lowercase compare).
JUNK_HINTS = (
    "comment", "sidebar", "related", "share", "social", "newsletter",
    "subscribe", "promo", "advert", "cookie", "banner", "popup",
    "breadcrumb", "footer", "header-", "nav-", "menu-", "modal",
)
# Class/id substrings that strongly signal main content.
CONTENT_HINTS = (
    "article", "content", "post-body", "entry-content", "story-body",
    "main-content", "post-content", "markdown-body", "prose",
)


def fetch_url(url: str) -> tuple[bytes, str]:
    """Return (body, content_type). Follows redirects."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        body = resp.read()
        ctype = resp.headers.get("Content-Type", "").lower()
        return body, ctype


def looks_like_pdf(data: bytes) -> bool:
    return data[:5] == b"%PDF-"


def looks_like_xml(data: bytes) -> bool:
    head = data.lstrip()[:200].lower()
    return head.startswith(b"<?xml") or head.startswith(b"<rss") or head.startswith(b"<feed") or head.startswith(b"<atom")


class _ArticleExtractor(HTMLParser):
    """Stdlib-only readability-style extractor.

    Builds a tree of block candidates, scores them by visible text length minus
    link density and junk hints, picks the best, and renders it as plain text.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = {"tag": "root", "attrs": {}, "children": [], "parent": None}
        self.cur = self.root
        self.drop_depth = 0
        self.title: Optional[str] = None
        self.meta_desc: Optional[str] = None
        self.meta_author: Optional[str] = None
        self.meta_published: Optional[str] = None
        self.site_name: Optional[str] = None
        self.in_title_tag = False
        self.in_head = False

    def handle_starttag(self, tag, attrs):
        attrs_d = {k.lower(): (v or "") for k, v in attrs}
        if tag == "head":
            self.in_head = True
        if tag == "title":
            self.in_title_tag = True
        if self.in_head and tag == "meta":
            name = (attrs_d.get("name") or attrs_d.get("property") or "").lower()
            content = attrs_d.get("content", "")
            if not content:
                return
            if name in ("description", "og:description", "twitter:description") and not self.meta_desc:
                self.meta_desc = content
            elif name in ("author", "article:author") and not self.meta_author:
                self.meta_author = content
            elif name in ("article:published_time", "datepublished", "date", "pubdate") and not self.meta_published:
                self.meta_published = content
            elif name == "og:site_name" and not self.site_name:
                self.site_name = content
            elif name == "og:title" and not self.title:
                self.title = content
            return
        if tag in DROP_TAGS:
            self.drop_depth += 1
            return
        if self.drop_depth:
            return
        node = {"tag": tag, "attrs": attrs_d, "children": [], "parent": self.cur}
        self.cur["children"].append(node)
        self.cur = node

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        if tag == "title":
            self.in_title_tag = False
        if tag in DROP_TAGS:
            if self.drop_depth:
                self.drop_depth -= 1
            return
        if self.drop_depth:
            return
        # Walk up until matching tag is found.
        node = self.cur
        while node is not self.root and node["tag"] != tag:
            node = node["parent"]
        if node is not self.root:
            self.cur = node["parent"]

    def handle_data(self, data):
        if self.in_title_tag and self.title is None:
            self.title = data.strip() or None
            return
        if self.drop_depth or not data.strip():
            if data and self.cur is not self.root:
                self.cur["children"].append({"text": data})
            return
        if self.cur is not self.root:
            self.cur["children"].append({"text": data})

    # --- scoring + render ---

    def _node_text(self, node) -> str:
        if "text" in node:
            return node["text"]
        return "".join(self._node_text(c) for c in node.get("children", []))

    def _link_text(self, node) -> str:
        if "text" in node:
            return ""
        if node.get("tag") == "a":
            return self._node_text(node)
        return "".join(self._link_text(c) for c in node.get("children", []))

    def _hint_signal(self, node) -> int:
        if "text" in node:
            return 0
        ident = (node["attrs"].get("class", "") + " " + node["attrs"].get("id", "")).lower()
        role = node["attrs"].get("role", "").lower()
        if role in ("navigation", "banner", "complementary", "contentinfo"):
            return -50
        s = 0
        for hint in JUNK_HINTS:
            if hint in ident:
                s -= 25
        for hint in CONTENT_HINTS:
            if hint in ident:
                s += 25
        return s

    def _score(self, node) -> float:
        text = self._node_text(node)
        text_len = len(text.strip())
        if text_len < 200:
            return -1
        link_len = len(self._link_text(node))
        link_density = link_len / max(text_len, 1)
        if link_density > 0.5:
            return -1
        tag_bonus = {"article": 30, "main": 30, "section": 10}.get(node["tag"], 0)
        return text_len * (1 - link_density) + self._hint_signal(node) + tag_bonus

    def _walk(self, node):
        yield node
        for c in node.get("children", []):
            if "tag" in c:
                yield from self._walk(c)

    def best(self) -> dict:
        candidates = []
        for n in self._walk(self.root):
            if n["tag"] in {"article", "main", "section", "div"}:
                s = self._score(n)
                if s > 0:
                    candidates.append((s, n))
        if not candidates:
            return self.root
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]

    def render(self, node) -> str:
        parts: list[str] = []
        self._render(node, parts)
        text = "".join(parts)
        # Collapse whitespace, keep paragraph breaks.
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n[ \t]+", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _render(self, node, parts):
        if "text" in node:
            parts.append(node["text"])
            return
        tag = node["tag"]
        if tag == "br":
            parts.append("\n")
            return
        if tag in BLOCK_TAGS:
            parts.append("\n\n")
        if tag.startswith("h") and len(tag) == 2 and tag[1].isdigit():
            level = int(tag[1])
            parts.append("#" * level + " ")
        if tag == "li":
            parts.append("- ")
        for c in node.get("children", []):
            self._render(c, parts)
        if tag in BLOCK_TAGS:
            parts.append("\n\n")


def extract_html(html: str) -> dict:
    p = _ArticleExtractor()
    try:
        p.feed(html)
    except Exception as exc:
        # Some pages have broken HTML — fall back to crude regex strip.
        text = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
        text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return {
            "title": None,
            "author": None,
            "published": None,
            "site": None,
            "description": None,
            "text": text,
            "warning": f"html_parse_fallback: {exc.__class__.__name__}",
        }
    best = p.best()
    text = p.render(best)
    return {
        "title": p.title,
        "author": p.meta_author,
        "published": p.meta_published,
        "site": p.site_name,
        "description": p.meta_desc,
        "text": text,
    }


def extract_pdf(path: str) -> dict:
    if not shutil.which("pdftotext"):
        raise RuntimeError(
            "PDF extraction requires `pdftotext` (poppler-utils). "
            "Install with: apt-get install poppler-utils  /  brew install poppler"
        )
    out = subprocess.run(
        ["pdftotext", "-layout", "-nopgbrk", path, "-"],
        check=True, capture_output=True, text=True,
    ).stdout
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    return {"title": None, "author": None, "published": None, "site": None,
            "description": None, "text": out}


def extract_pdf_bytes(data: bytes) -> dict:
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(data)
        tmp = f.name
    try:
        return extract_pdf(tmp)
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def extract_feed(data: bytes) -> dict:
    """Parse RSS/Atom and return an items list as text."""
    root = ET.fromstring(data)
    ns_atom = {"a": "http://www.w3.org/2005/Atom"}
    items = []
    # Atom
    for entry in root.findall("a:entry", ns_atom):
        items.append({
            "title": (entry.findtext("a:title", "", ns_atom) or "").strip(),
            "url": next((l.get("href") for l in entry.findall("a:link", ns_atom)
                         if l.get("rel") in (None, "alternate")), ""),
            "published": entry.findtext("a:published", "", ns_atom),
            "summary": (entry.findtext("a:summary", "", ns_atom) or "").strip(),
        })
    # RSS 2.0
    for item in root.iter("item"):
        items.append({
            "title": (item.findtext("title", "") or "").strip(),
            "url": item.findtext("link", "") or "",
            "published": item.findtext("pubDate", "") or "",
            "summary": (item.findtext("description", "") or "").strip(),
        })
    lines = []
    for it in items:
        lines.append(f"# {it['title']}\n{it['url']}\n{it['published']}\n\n{it['summary']}\n")
    return {
        "title": None, "author": None, "published": None, "site": None,
        "description": None, "text": "\n---\n".join(lines),
        "feed_items": items,
    }


def detect_and_extract(data: bytes, hint: str = "") -> dict:
    hint = hint.lower()
    if "pdf" in hint or looks_like_pdf(data):
        return extract_pdf_bytes(data)
    if "xml" in hint or "rss" in hint or "atom" in hint or looks_like_xml(data):
        try:
            return extract_feed(data)
        except ET.ParseError:
            pass  # fall through to HTML
    # default: HTML
    try:
        text = data.decode("utf-8", errors="replace")
    except Exception:
        text = data.decode("latin-1", errors="replace")
    return extract_html(text)


def load_source(source: str) -> tuple[bytes, str]:
    if source == "-":
        return sys.stdin.buffer.read(), ""
    parsed = urllib.parse.urlparse(source)
    if parsed.scheme in ("http", "https"):
        return fetch_url(source)
    # local file
    if not os.path.exists(source):
        raise FileNotFoundError(source)
    with open(source, "rb") as f:
        data = f.read()
    hint = ""
    ext = os.path.splitext(source)[1].lower()
    if ext == ".pdf":
        hint = "application/pdf"
    elif ext in (".xml", ".rss", ".atom"):
        hint = "application/xml"
    elif ext in (".html", ".htm"):
        hint = "text/html"
    return data, hint


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Fetch and extract clean article text.")
    ap.add_argument("source", help="URL, local file path, or '-' for stdin")
    ap.add_argument("--format", choices=("text", "json", "markdown"), default="text")
    ap.add_argument("--max-chars", type=int, default=0,
                    help="Truncate output to N characters (0 = no limit)")
    args = ap.parse_args(argv)

    try:
        data, hint = load_source(args.source)
    except urllib.error.URLError as e:
        print(f"fetch error: {e}", file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f"file not found: {e}", file=sys.stderr)
        return 1

    try:
        result = detect_and_extract(data, hint)
    except Exception as e:
        print(f"parse error: {e}", file=sys.stderr)
        return 2

    if args.max_chars and len(result.get("text", "")) > args.max_chars:
        result["text"] = result["text"][: args.max_chars] + "\n…[truncated]"
        result["truncated"] = True

    if args.format == "json":
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    elif args.format == "markdown":
        if result.get("title"):
            print(f"# {result['title']}\n")
        meta_bits = []
        if result.get("author"):
            meta_bits.append(f"**Author:** {result['author']}")
        if result.get("published"):
            meta_bits.append(f"**Published:** {result['published']}")
        if result.get("site"):
            meta_bits.append(f"**Site:** {result['site']}")
        if meta_bits:
            print(" · ".join(meta_bits))
            print()
        if result.get("description"):
            print(f"> {result['description']}\n")
        print(result.get("text", ""))
    else:
        if result.get("title"):
            print(result["title"])
            print("=" * min(len(result["title"]), 80))
            print()
        print(result.get("text", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
