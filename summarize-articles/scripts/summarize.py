#!/usr/bin/env python3
"""Build a summarization prompt for an article, ready to feed to an LLM.

This script is **prompt-only**: it does the fetching, extraction, chunking, and
template-filling, then prints a complete prompt to stdout. The calling agent
(Claude, Hermes, etc.) executes the prompt with whatever model it has.

That separation keeps the skill model-agnostic and free of API keys.

Usage:
    python summarize.py https://example.com/post
    python summarize.py article.pdf --style executive
    python summarize.py - --style bullets < article.txt
    python summarize.py https://x.com/post --style detailed --max-words 500
    python summarize.py article.html --style key-insights --output prompt.md

Styles:
    tldr          (default) 2-3 sentence summary
    executive     bottom-line + key points for decision-makers
    detailed      structured, preserves argument
    bullets       flat bullet list
    eli5          plain-language explanation
    key-insights  transferable claims worth remembering
    study-notes   notes for active recall, with self-quiz
    critical      summary + assessment of strengths/weaknesses
    quotes        verbatim quotable passages

When the article is longer than ~12K characters, the script automatically
emits a **map-reduce** prompt: chunk-level partial summaries followed by a
final stitching pass. Use --no-chunk to force a single-pass prompt.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Local import (script lives next to fetch_article.py)
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import fetch_article  # type: ignore  # noqa: E402

TEMPLATES_DIR = SCRIPT_DIR.parent / "templates"
STYLES = [
    "tldr", "executive", "detailed", "bullets", "eli5",
    "key-insights", "study-notes", "critical", "quotes",
]
# Characters per chunk for map-reduce. ~12K chars ≈ 3K tokens of source,
# leaving headroom for the prompt itself.
CHUNK_SIZE = 12_000
CHUNK_OVERLAP = 400


def load_template(style: str) -> str:
    path = TEMPLATES_DIR / f"{style}.md"
    if not path.exists():
        raise SystemExit(f"unknown style: {style} (no template at {path})")
    return path.read_text(encoding="utf-8")


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    if len(text) <= size:
        return [text]
    chunks = []
    i = 0
    n = len(text)
    while i < n:
        end = min(i + size, n)
        # Prefer to break on paragraph or sentence boundary near `end`.
        if end < n:
            cut = text.rfind("\n\n", i, end)
            if cut == -1 or cut < i + size // 2:
                cut = text.rfind(". ", i, end)
            if cut == -1 or cut < i + size // 2:
                cut = end
            else:
                cut += 1  # include the punctuation
        else:
            cut = end
        chunks.append(text[i:cut])
        if cut >= n:
            break
        i = max(cut - overlap, i + 1)
    return chunks


def fill(template: str, **fields) -> str:
    out = template
    for k, v in fields.items():
        out = out.replace("{{" + k + "}}", v or "")
    return out


def header_lines(meta: dict) -> dict:
    return {
        "title_line": f"Title: {meta['title']}" if meta.get("title") else "",
        "author_line": f"Author: {meta['author']}" if meta.get("author") else "",
        "published_line": f"Published: {meta['published']}" if meta.get("published") else "",
        "title_or_topic": meta.get("title") or "Article",
    }


def single_pass_prompt(style: str, meta: dict, text: str) -> str:
    template = load_template(style)
    return fill(template, text=text, **header_lines(meta))


MAP_PROMPT = """You are summarizing one chunk of a longer article. Other chunks
will be summarized separately and stitched together in a final pass.

For THIS chunk, extract:
1. The 3–8 most important claims, facts, or developments. One per line. Be concrete.
2. Any names, numbers, dates, or technical terms that the final summary must preserve.
3. A 1-sentence note on what this chunk is *about* (so the stitching pass knows where it fits).

Be terse. Do not write prose. This is a working note, not a final product.

---
CHUNK {chunk_index} OF {chunk_total}
{title_line}

{chunk_text}
---

Output format:
About: <one sentence>
Claims:
- <claim>
- <claim>
Preserve:
- <name/number/term>
- <name/number/term>
"""

REDUCE_PROMPT_HEAD = """You are stitching chunk-level notes from a long article
into a single final summary. The notes below were produced by summarizing each
chunk in isolation; they may overlap or contradict.

Your job:
1. Merge duplicates.
2. Resolve contradictions in favor of the later chunk (it usually has more context).
3. Restore the article's argument order where possible.
4. Then produce the FINAL SUMMARY using the style guide that follows the notes.

---
CHUNK NOTES
"""

REDUCE_PROMPT_TAIL = """
---

NOW produce the final summary using this style guide:

"""


def map_reduce_prompt(style: str, meta: dict, text: str) -> str:
    chunks = chunk_text(text)
    style_template = load_template(style)
    style_block = fill(
        style_template,
        text="<see merged notes above>",
        **header_lines(meta),
    )

    parts = []
    parts.append("=" * 72)
    parts.append(f"LONG-ARTICLE SUMMARIZATION ({len(chunks)} chunks, map-reduce)")
    parts.append("=" * 72)
    parts.append("")
    parts.append("This article is too long for a single pass. Execute the prompts")
    parts.append("below IN ORDER. Treat each MAP prompt as an independent turn —")
    parts.append("the model should produce chunk notes, not a final summary, until")
    parts.append("it reaches the REDUCE prompt.")
    parts.append("")

    for i, chunk in enumerate(chunks, 1):
        parts.append("-" * 72)
        parts.append(f"MAP PROMPT {i}/{len(chunks)}")
        parts.append("-" * 72)
        parts.append(MAP_PROMPT.format(
            chunk_index=i,
            chunk_total=len(chunks),
            title_line=header_lines(meta)["title_line"],
            chunk_text=chunk,
        ))
        parts.append("")

    parts.append("-" * 72)
    parts.append("REDUCE PROMPT (final pass)")
    parts.append("-" * 72)
    parts.append(REDUCE_PROMPT_HEAD)
    parts.append("<paste the outputs of every MAP prompt above, in order>")
    parts.append(REDUCE_PROMPT_TAIL)
    parts.append(style_block)
    return "\n".join(parts)


def build_prompt(args) -> str:
    data, hint = fetch_article.load_source(args.source)
    meta = fetch_article.detect_and_extract(data, hint)
    text = meta.get("text", "").strip()

    if not text:
        raise SystemExit("no extractable text from source")

    if args.max_input_chars and len(text) > args.max_input_chars:
        text = text[: args.max_input_chars] + "\n…[truncated]"

    needs_chunking = (not args.no_chunk) and len(text) > CHUNK_SIZE
    if needs_chunking:
        prompt = map_reduce_prompt(args.style, meta, text)
    else:
        prompt = single_pass_prompt(args.style, meta, text)

    # Optional length nudge appended to the prompt.
    if args.max_words:
        prompt += f"\n\n[Length target: keep the final summary under {args.max_words} words.]\n"
    if args.audience:
        prompt += f"\n[Audience: {args.audience}.]\n"
    if args.focus:
        prompt += f"\n[Focus the summary on: {args.focus}.]\n"

    return prompt


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Build an LLM-ready summarization prompt for an article.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Styles: " + ", ".join(STYLES),
    )
    ap.add_argument("source", help="URL, file path, or '-' for stdin")
    ap.add_argument("--style", choices=STYLES, default="tldr")
    ap.add_argument("--max-words", type=int, default=0,
                    help="Soft length target appended to the prompt")
    ap.add_argument("--audience", default="",
                    help="Audience hint (e.g. 'engineering manager', 'first-year student')")
    ap.add_argument("--focus", default="",
                    help="Optional angle to emphasize (e.g. 'security implications')")
    ap.add_argument("--max-input-chars", type=int, default=0,
                    help="Truncate the source text before prompt-building (0 = no limit)")
    ap.add_argument("--no-chunk", action="store_true",
                    help="Disable map-reduce; always emit a single-pass prompt")
    ap.add_argument("--output", "-o", default="",
                    help="Write the prompt to this file instead of stdout")
    args = ap.parse_args(argv)

    prompt = build_prompt(args)

    if args.output:
        Path(args.output).write_text(prompt, encoding="utf-8")
        print(f"wrote prompt to {args.output} ({len(prompt)} chars)", file=sys.stderr)
    else:
        sys.stdout.write(prompt)
        if not prompt.endswith("\n"):
            sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
