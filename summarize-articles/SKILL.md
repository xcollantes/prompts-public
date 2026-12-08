---
name: summarize-articles
description: "Fetch articles (web, PDF, RSS, local files) and produce LLM-ready summarization prompts in 9 styles, with auto map-reduce for long content."
version: 1.0.0
author: Xavier Collantes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Summarization, Articles, Reading, Digest, Research, NLP]
    related_skills: [blogwatcher, arxiv, ocr-and-documents, content-creation]
prerequisites:
  commands: [python3]
  optional_commands: [pdftotext]
---

# Summarize Articles

Turn any article — URL, local HTML, PDF, RSS feed, or stdin — into a clean LLM-ready summarization prompt. Pick from nine styles, target a length, name an audience, focus on an angle. Long articles automatically fan out into a map-reduce prompt.

## What this skill does (and doesn't)

This skill is **prompt-only**. The scripts handle the messy parts — fetching, HTML cleaning, PDF text extraction, RSS parsing, chunking, template-filling — and emit a complete prompt to stdout. The calling agent (you) executes that prompt with whatever model is available.

That separation means:
- No API keys, no SDK dependencies.
- The same skill works against any model: Claude, local llama, anything.
- You can pipe the prompt into a model, save it, paste it elsewhere, or hand it to another tool.

When the article text is **already in the conversation** (pasted by the user), skip the fetch
scripts — apply the style template from `templates/<style>.md` to the text directly. The
scripts earn their keep on fetching and cleaning, not on text you already have.

## Quick start

```bash
# Default TL;DR of one URL
python scripts/summarize.py https://example.com/post

# Executive summary for a manager, under 150 words
python scripts/summarize.py https://example.com/post --style executive --max-words 150 --audience "engineering manager"

# Detailed structured summary of a local PDF
python scripts/summarize.py paper.pdf --style detailed

# Critical reading with a security angle
python scripts/summarize.py https://example.com/post --style critical --focus "security implications"

# Pipe HTML in from stdin
curl -sL https://example.com/post | python scripts/summarize.py -

# Save the prompt to a file
python scripts/summarize.py https://example.com/post --style study-notes -o prompt.md
```

Once the prompt is built, hand it to a model. Inside Claude/Hermes you can simply read the file back and answer; from a shell you'd pipe it into your model of choice.

## Styles

| Style | What you get | When to use |
|---|---|---|
| `tldr` (default) | 2–3 sentences, ≤ 60 words | Inbox / chat-message brevity |
| `executive` | Bottom line + key points + caveats | Decision-makers, briefings |
| `detailed` | Structured summary preserving argument | Reading deep work without re-reading |
| `bullets` | Flat bullet list, most → least important | Notes, slide prep |
| `eli5` | Plain-language explanation, no jargon | Onboarding, cross-discipline reading |
| `key-insights` | 3–7 transferable claims worth remembering | Long-term retention |
| `study-notes` | Notes + key terms + self-quiz | Active recall, learning |
| `critical` | Summary + strengths/weaknesses + verdict | Vetting opinion pieces and claims |
| `quotes` | Verbatim quotable passages with context | Citing, sharing pull quotes |

Templates live in `templates/<style>.md`. Edit them in place to tune the output for your taste — the scripts re-read templates each run.

## Scripts

### `fetch_article.py` — extraction only

Pull clean text and metadata from any source. No summarization, just the article.

```bash
python scripts/fetch_article.py https://example.com/post                      # plain text
python scripts/fetch_article.py https://example.com/post --format markdown    # with metadata
python scripts/fetch_article.py https://example.com/post --format json        # structured
python scripts/fetch_article.py paper.pdf                                     # PDF via pdftotext
python scripts/fetch_article.py feed.xml                                      # RSS / Atom
python scripts/fetch_article.py - < article.html                              # stdin
```

JSON shape:

```json
{
  "title": "...",
  "author": "...",
  "published": "...",
  "site": "...",
  "description": "...",
  "text": "..."
}
```

### `summarize.py` — single-article prompt builder

```bash
python scripts/summarize.py SOURCE [--style STYLE] [--max-words N]
                                   [--audience HINT] [--focus ANGLE]
                                   [--max-input-chars N] [--no-chunk]
                                   [-o FILE]
```

Auto map-reduce triggers when extracted text exceeds ~12K chars. Use `--no-chunk` to force a single-pass prompt regardless.

### `batch_summarize.py` — many articles, one digest

```bash
# Daily reading digest
python scripts/batch_summarize.py urls.txt --mode digest --date 2026-05-11

# Per-article summaries (one prompt per source)
python scripts/batch_summarize.py urls.txt --mode each --style bullets

# Just the extracted JSON, no prompt
python scripts/batch_summarize.py urls.txt --format json > batch.json
```

`urls.txt` is one URL or file path per line; blank lines and `#` comments are skipped. Failures are reported to stderr without halting the batch.

## Inputs supported

| Source | How it's handled |
|---|---|
| `https://…` URL | `urllib` GET → content-type detection → HTML / PDF / RSS extractor |
| Local `.html` / `.htm` | Read → HTML extractor |
| Local `.pdf` | `pdftotext -layout` (poppler-utils) |
| Local `.xml` / `.rss` / `.atom` | RSS/Atom parser → items list |
| `-` (stdin) | Detect via magic bytes, then route as above |

The HTML extractor is a stdlib-only readability-style implementation: scores every block on text length, link density, and class/id hints, picks the best, drops nav/aside/footer/script/style. No third-party packages required.

## Auto map-reduce for long articles

When a source is longer than ~12K characters, `summarize.py` emits a multi-prompt plan instead of a single prompt:

1. **Map prompts** — one per chunk (~12K chars each, with overlap). Each asks for chunk notes: top claims, names/numbers to preserve, a one-sentence "about" line. The model is explicitly told *not* to produce a final summary at this stage.
2. **Reduce prompt** — merges all the chunk notes and produces the final summary in the requested style.

The reduce step instructs the model to favor later chunks when chunks conflict, on the theory that later chunks tend to have more context (conclusions, caveats).

## Composition with other skills

- **`blogwatcher`** — pipe unread article URLs into `batch_summarize.py` for a daily digest:
  ```bash
  blogwatcher-cli articles | awk '/URL:/ {print $2}' > urls.txt
  python scripts/batch_summarize.py urls.txt --mode digest --date "$(date +%F)"
  ```
- **`arxiv`** — `summarize.py https://arxiv.org/pdf/2402.03300 --style key-insights` works directly on arXiv PDFs.
- **`ocr-and-documents`** — use it first for image-only PDFs or scans, then feed the OCR'd text into `summarize.py -`.
- **`content-creation`** — summaries produced as content-pipeline deliverables must be published and tracked via its Publish & Track step (Google Doc + Jira CONTENT card), keyed on the original source URL.

## Tuning the output

Three knobs beyond `--style`:

- `--max-words N` — soft length target appended to the prompt.
- `--audience "<who is reading>"` — e.g. `"engineering manager"`, `"first-year med student"`. The model adjusts vocabulary and what it elides.
- `--focus "<angle>"` — e.g. `"security implications"`, `"the cost argument only"`. The model emphasizes the named angle.

These compose: `--style detailed --max-words 400 --audience "PM" --focus "user impact"`.

## Editing templates

Each style is a markdown file in `templates/`. The `{{text}}`, `{{title_line}}`, `{{author_line}}`, `{{published_line}}`, and `{{title_or_topic}}` placeholders get filled at run time. If a style isn't quite right for your taste — for instance, you want bullets to allow up to 15 items — edit the template; the change takes effect immediately. To add a new style, drop a `<name>.md` into `templates/` and add its name to the `STYLES` list at the top of `scripts/summarize.py`.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | Fetch failure (network, file not found) |
| 2 | Parse failure (unreadable HTML/PDF/XML) |
| 3 | Unsupported content type |

## Limitations and gotchas

- **JavaScript-rendered pages** (single-page apps, paywalls, infinite-scroll feeds) will not extract well — the HTML reaches the parser without the rendered content. Use a headless browser upstream and pipe its output via stdin.
- **Paywalls** — fetched HTML may be a stub. The extractor will return whatever the server sent, which may be just a teaser.
- **PDF tables and figures** are stripped to text by `pdftotext`. Tables come out as space-aligned columns; figures are dropped entirely. For high-fidelity layout, route through the `ocr-and-documents` skill first.
- **The extractor is heuristic.** It picks the highest-scoring block; on unusual layouts it may pick a sidebar. Inspect with `fetch_article.py --format markdown` first if a summary looks wrong.
- **RSS extraction returns the feed's own item summaries**, not the full article bodies — feeds rarely include full text. To summarize full bodies, expand each item URL with `batch_summarize.py`.

## Verification

```bash
python scripts/summarize.py https://example.com --style tldr
# Should print a complete prompt containing the tldr template's instructions
# with the page's extracted text filled in — no {{...}} placeholders left.

python scripts/fetch_article.py https://example.com --format json
# Should print JSON with title/text fields populated and exit 0.
```

If a summary looks wrong, inspect what the extractor actually captured before blaming the
model: `fetch_article.py <source> --format markdown`.
