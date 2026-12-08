#!/usr/bin/env python3
"""Build a digest-style summarization prompt covering multiple articles.

Read a list of sources (URLs or file paths, one per line), fetch and extract
each, then emit a single prompt that produces a unified digest.

Usage:
    python batch_summarize.py urls.txt
    python batch_summarize.py urls.txt --style executive
    python batch_summarize.py urls.txt --format json > batch.json
    echo "https://a.com/post\\nhttps://b.com/post" | python batch_summarize.py -

Two modes:
    --mode digest   (default) emit one prompt that summarizes the whole batch
                    as a thematic digest, grouped by topic
    --mode each     emit one prompt per article (separated by clear markers)

The digest mode is useful for daily/weekly catch-ups: feed the prompt to a
model and it returns one overview document. The 'each' mode is useful when
you want individual summaries you can store or post separately.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import fetch_article  # type: ignore  # noqa: E402
import summarize as summarize_mod  # type: ignore  # noqa: E402


DIGEST_PROMPT = """You are producing a **digest** that covers {n} articles.

Goal: a reader who reads only the digest should understand the landscape
across all sources, not just the contents of each one.

Structure (markdown):

```
# Digest — {date_or_topic}

## Themes
<2–4 short paragraphs grouping the articles by theme. Name each theme
explicitly. Where two articles disagree, surface the disagreement.>

## Per-source highlights
For each article, ONE bullet of 1–2 sentences. Cite the source title.

## What to read next
1–3 specific articles a reader should open in full, with one-line reasons.
```

Rules:
- Group by idea, not by source.
- If two sources cover the same event, merge them and note both.
- Surface contradictions explicitly; do not paper over them.
- Names, numbers, dates: verbatim from the sources.
- Total length ≤ 500 words.

ARTICLES
{articles_block}

Output ONLY the digest.
"""

EACH_HEADER = "=" * 72 + "\nINDIVIDUAL SUMMARIES — {n} prompts follow\n" + "=" * 72


def read_sources(path: str) -> list[str]:
    if path == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(path).read_text(encoding="utf-8")
    sources = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        sources.append(line)
    return sources


def fetch_one(src: str) -> dict:
    try:
        data, hint = fetch_article.load_source(src)
        meta = fetch_article.detect_and_extract(data, hint)
        meta["source"] = src
        meta["ok"] = True
        return meta
    except Exception as e:
        return {"source": src, "ok": False, "error": f"{e.__class__.__name__}: {e}"}


def trim(text: str, max_chars: int) -> str:
    if not text:
        return ""
    if max_chars and len(text) > max_chars:
        return text[:max_chars] + "\n…[truncated]"
    return text


def build_digest(articles: list[dict], date_or_topic: str, per_article_chars: int) -> str:
    blocks = []
    for i, art in enumerate(articles, 1):
        if not art.get("ok"):
            blocks.append(f"### [{i}] FAILED: {art['source']}\n{art.get('error', '')}\n")
            continue
        blocks.append(
            f"### [{i}] {art.get('title') or art['source']}\n"
            f"Source: {art['source']}\n"
            f"{('Author: ' + art['author']) if art.get('author') else ''}"
            f"{(' · Published: ' + art['published']) if art.get('published') else ''}\n"
            f"\n{trim(art.get('text', ''), per_article_chars)}\n"
        )
    return DIGEST_PROMPT.format(
        n=len(articles),
        date_or_topic=date_or_topic,
        articles_block="\n---\n".join(blocks),
    )


def build_each(articles: list[dict], style: str, per_article_chars: int) -> str:
    parts = [EACH_HEADER.format(n=len(articles)), ""]
    template = summarize_mod.load_template(style)
    for i, art in enumerate(articles, 1):
        parts.append("-" * 72)
        parts.append(f"PROMPT {i}/{len(articles)} — {art['source']}")
        parts.append("-" * 72)
        if not art.get("ok"):
            parts.append(f"[SKIPPED — fetch failed: {art.get('error')}]")
            parts.append("")
            continue
        fields = summarize_mod.header_lines(art)
        text = trim(art.get("text", ""), per_article_chars)
        parts.append(summarize_mod.fill(template, text=text, **fields))
        parts.append("")
    return "\n".join(parts)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Batch-summarize a list of articles.")
    ap.add_argument("sources_file", help="File with one URL/path per line, or '-' for stdin")
    ap.add_argument("--mode", choices=("digest", "each"), default="digest")
    ap.add_argument("--style", choices=summarize_mod.STYLES, default="tldr",
                    help="Per-article summary style (only used with --mode each)")
    ap.add_argument("--per-article-chars", type=int, default=8_000,
                    help="Truncate each article body to N chars before prompting (default: 8000)")
    ap.add_argument("--date", default="",
                    help="Label for the digest header (e.g. '2026-05-11' or 'AI safety')")
    ap.add_argument("--format", choices=("prompt", "json"), default="prompt",
                    help="Emit the LLM prompt (default) or raw extracted JSON")
    ap.add_argument("--output", "-o", default="")
    args = ap.parse_args(argv)

    sources = read_sources(args.sources_file)
    if not sources:
        print("no sources in input", file=sys.stderr)
        return 1

    articles = [fetch_one(s) for s in sources]

    if args.format == "json":
        out = json.dumps(articles, ensure_ascii=False, indent=2)
    elif args.mode == "digest":
        out = build_digest(articles, args.date or "today", args.per_article_chars)
    else:
        out = build_each(articles, args.style, args.per_article_chars)

    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"wrote {len(out)} chars to {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(out)
        if not out.endswith("\n"):
            sys.stdout.write("\n")

    failed = [a for a in articles if not a.get("ok")]
    if failed:
        print(f"\n[warning] {len(failed)} source(s) failed to fetch:", file=sys.stderr)
        for a in failed:
            print(f"  - {a['source']}: {a.get('error')}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
