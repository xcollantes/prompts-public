#!/usr/bin/env python3
"""
Render a deck-content JSON file into a 16:9 PowerPoint presentation.

Validation lives in deck_schema.py and is pure stdlib, so
--validate-only runs on any python3 with no dependencies. Rendering
needs python-pptx, imported lazily only after validation passes.

Usage:
    python3 generate_pptx.py DECK_JSON [--out PATH] [--validate-only]
    python3 generate_pptx.py deck-content.json --out pitch-deck.pptx
    cat deck-content.json | python3 generate_pptx.py -

Options:
    DECK_JSON        Path to deck-content.json, or - for stdin.
    --out PATH       Output .pptx path. Default: pitch-deck.pptx next
                     to DECK_JSON (current directory for stdin).
    --validate-only  Check the JSON against the schema, print one line
                     per slide, and exit. Never imports python-pptx.

Output:
    A .pptx with one slide per JSON slide, built on blank layouts with
    absolute-positioned shapes only, so no template can interfere.

Exit codes:
    0  Success, or validation passed.
    1  Invalid input: JSON syntax error, schema violation, or an
       unwritable output path. All schema errors print at once.
    2  python-pptx is not importable. Bootstrap the venv and retry.
       --validate-only never returns 2.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from deck_schema import (
    DEFAULT_ACCENT,
    MAX_BULLETS,
    MAX_METRICS,
    MAX_TABLE_COLS,
    MAX_TABLE_ROWS,
    MAX_TEAM,
    validate,
)

EXIT_OK = 0
EXIT_INVALID = 1
EXIT_NO_PPTX = 2

SLIDE_W = 13.333
SLIDE_H = 7.5
MARGIN = 0.9
CONTENT_W = SLIDE_W - 2 * MARGIN
CONTENT_TOP = 2.15
CONTENT_BOTTOM = 6.85

DARK = (26, 26, 26)
GRAY = (107, 107, 107)
TILE_BG = (244, 244, 244)
WHITE = (255, 255, 255)


def load_pptx() -> bool:
    """
    Import python-pptx into module globals, lazily.

    Reason: --validate-only must run on a bare system python3, so the
    dependency is only touched on the render path.

    Returns:
        True when python-pptx is importable.
    """
    global Presentation, Inches, Pt, RGBColor, PP_ALIGN, MSO_ANCHOR
    global MSO_SHAPE
    try:
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
        from pptx.util import Inches, Pt
    except ImportError:
        return False
    return True


def hex_rgb(value: str) -> tuple[int, int, int]:
    """Turn "#RRGGBB" into an (r, g, b) tuple."""
    return tuple(int(value[k:k + 2], 16) for k in (1, 3, 5))


def tint(rgb: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    """Blend a color toward white; factor 0.85 is a light wash."""
    return tuple(round(c + (255 - c) * factor) for c in rgb)


def fit_pt(text: str, base: int, floor: int, comfortable: int) -> int:
    """
    Pick a font size for a line, stepping down as it grows.

    Heuristic: python-pptx cannot measure rendered text, so drop 2pt
    for every 12 characters past the comfortable length, to a floor.
    """
    over = max(0, len(text) - comfortable)
    return max(floor, base - 2 * ((over + 11) // 12))


def add_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    lines: list[tuple[str, int, bool, tuple[int, int, int]]],
    align=None,
    anchor=None,
    space_after: int = 6,
):
    """
    Add a textbox of styled paragraphs.

    Args:
        lines: One tuple per paragraph: (text, points, bold, rgb).

    Returns:
        The created textbox shape.
    """
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    frame = box.text_frame
    frame.word_wrap = True
    if anchor is not None:
        frame.vertical_anchor = anchor
    for k, (text, points, bold, rgb) in enumerate(lines):
        para = frame.paragraphs[0] if k == 0 else frame.add_paragraph()
        para.space_after = Pt(space_after)
        if align is not None:
            para.alignment = align
        run = para.add_run()
        run.text = text
        run.font.size = Pt(points)
        run.font.bold = bold
        run.font.color.rgb = RGBColor(*rgb)
    return box


def add_rect(slide, left, top, width, height, rgb):
    """Add a borderless filled rectangle and return it."""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(*rgb)
    shape.line.fill.background()
    return shape


def add_bullet_list(slide, left, top, width, height, bullets, size=20):
    """Render bullets as paragraphs with an optional bold lead run."""
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    frame = box.text_frame
    frame.word_wrap = True
    for k, bullet in enumerate(bullets[:MAX_BULLETS]):
        para = frame.paragraphs[0] if k == 0 else frame.add_paragraph()
        para.space_after = Pt(14)
        lead = bullet.get("lead", "")
        for text, bold in ((f"•  {lead} " if lead else "•  ", bool(lead)),
                           (bullet["text"], False)):
            if not text:
                continue
            run = para.add_run()
            run.text = text
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = RGBColor(*DARK)


def add_header(slide, data: dict, ctx: dict, default_headline: str = "") -> None:
    """Draw the kicker and headline shared by most content slides."""
    kicker = data.get("kicker")
    if kicker:
        add_text(slide, MARGIN, 0.5, CONTENT_W, 0.4,
                 [(kicker.upper(), 14, True, ctx["accent"])])
    headline = data.get("headline", default_headline)
    if headline:
        size = fit_pt(headline, 34, 24, 48)
        add_text(slide, MARGIN, 0.95, CONTENT_W, 1.1,
                 [(headline, size, True, DARK)])


def add_footer(slide, ctx: dict, number: int) -> None:
    """Draw the footer text and the slide number."""
    if ctx["footer"]:
        add_text(slide, MARGIN, 7.02, CONTENT_W - 1.2, 0.35,
                 [(ctx["footer"], 10, False, GRAY)])
    add_text(slide, SLIDE_W - MARGIN - 1.0, 7.02, 1.0, 0.35,
             [(f"{number} / {ctx['total']}", 10, False, GRAY)],
             align=PP_ALIGN.RIGHT)


def add_visual_panel(slide, left, top, width, height, caption, ctx) -> None:
    """Draw the gray placeholder panel where a real visual will go."""
    add_rect(slide, left, top, width, height, TILE_BG)
    add_text(slide, left + 0.3, top, width - 0.6, height,
             [(caption, 14, False, GRAY)],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def render_title(slide, data: dict, ctx: dict) -> None:
    """Cover slide: accent bar, company, tagline, presenter line."""
    add_rect(slide, 0, 0, 0.25, SLIDE_H, ctx["accent"])
    meta = ctx["meta"]
    add_text(slide, MARGIN, 2.5, CONTENT_W, 2.2,
             [(meta["company"], 54, True, DARK),
              (meta["tagline"], 24, False, GRAY)],
             space_after=10)
    presenter = data.get("presenter") or meta.get("author", "")
    line = "  ·  ".join(
        part for part in (presenter, meta.get("contact", ""),
                          meta.get("date", "")) if part
    )
    if line:
        add_text(slide, MARGIN, 6.4, CONTENT_W, 0.5,
                 [(line, 14, False, GRAY)])


def render_statement(slide, data: dict, ctx: dict) -> None:
    """One big centered line, with optional subtext and attribution."""
    kicker = data.get("kicker")
    if kicker:
        add_text(slide, MARGIN, 1.4, CONTENT_W, 0.4,
                 [(kicker.upper(), 14, True, ctx["accent"])],
                 align=PP_ALIGN.CENTER)
    lines = [(data["headline"], fit_pt(data["headline"], 40, 28, 42),
              True, DARK)]
    if data.get("subtext"):
        lines.append((data["subtext"], 20, False, GRAY))
    if data.get("attribution"):
        lines.append((data["attribution"], 15, False, GRAY))
    add_text(slide, MARGIN + 0.6, 2.3, CONTENT_W - 1.2, 3.0, lines,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
             space_after=14)


def render_bullets(slide, data: dict, ctx: dict) -> None:
    """Headline plus bullets; splits the zone when a visual exists."""
    add_header(slide, data, ctx)
    width = CONTENT_W
    if data.get("visual"):
        width = CONTENT_W * 0.52
        panel_left = MARGIN + width + 0.4
        add_visual_panel(slide, panel_left, CONTENT_TOP,
                         SLIDE_W - MARGIN - panel_left,
                         CONTENT_BOTTOM - CONTENT_TOP,
                         data["visual"], ctx)
    add_bullet_list(slide, MARGIN, CONTENT_TOP, width,
                    CONTENT_BOTTOM - CONTENT_TOP, data["bullets"])


def render_metrics(slide, data: dict, ctx: dict) -> None:
    """A row of stat tiles: value, label, optional source sublabel."""
    add_header(slide, data, ctx)
    metrics = data["metrics"][:MAX_METRICS]
    gap = 0.35
    tile_w = (CONTENT_W - gap * (len(metrics) - 1)) / len(metrics)
    tile_h = 2.9
    top = 2.5
    for k, metric in enumerate(metrics):
        left = MARGIN + k * (tile_w + gap)
        add_rect(slide, left, top, tile_w, tile_h, TILE_BG)
        lines = [
            (metric["value"], fit_pt(metric["value"], 40, 28, 8), True,
             ctx["accent"]),
            (metric["label"], 15, False, DARK),
        ]
        if metric.get("sublabel"):
            lines.append((metric["sublabel"], 11, False, GRAY))
        add_text(slide, left + 0.25, top + 0.35, tile_w - 0.5,
                 tile_h - 0.7, lines, align=PP_ALIGN.CENTER,
                 space_after=8)


def set_cell(cell, text: str, size: int, bold: bool, rgb) -> None:
    """Set a table cell's text and style its (possibly empty) run."""
    cell.text = text
    paragraph = cell.text_frame.paragraphs[0]
    # Reason: an empty cell gets a paragraph with no runs, so indexing
    # runs[0] blindly raises IndexError on blank header corners.
    run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*rgb)


def render_table(slide, data: dict, ctx: dict) -> None:
    """Styled table with accent header and optional highlights."""
    add_header(slide, data, ctx)
    columns = data["columns"][:MAX_TABLE_COLS]
    rows = [row[:MAX_TABLE_COLS] for row in data["rows"][:MAX_TABLE_ROWS]]
    height = min(0.5 * (len(rows) + 1), 4.3)
    shape = slide.shapes.add_table(
        len(rows) + 1, len(columns),
        Inches(MARGIN), Inches(CONTENT_TOP),
        Inches(CONTENT_W), Inches(height),
    )
    table = shape.table
    wash = tint(ctx["accent"], 0.85)
    for c, name in enumerate(columns):
        cell = table.cell(0, c)
        set_cell(cell, name, 14, True, WHITE)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(*ctx["accent"])
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            cell = table.cell(r, c)
            set_cell(cell, text, 13, False, DARK)
            if c == data.get("highlight_col") or (
                r - 1 == data.get("highlight_row")
            ):
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(*wash)
    if data.get("caption"):
        add_text(slide, MARGIN, CONTENT_TOP + height + 0.15, CONTENT_W,
                 0.4, [(data["caption"], 11, False, GRAY)])


def render_team(slide, data: dict, ctx: dict) -> None:
    """People grid, two or three columns, advisors line below."""
    add_header(slide, data, ctx)
    members = data["members"][:MAX_TEAM]
    cols = min(3, max(2, len(members))) if len(members) > 1 else 1
    gap = 0.4
    cell_w = (CONTENT_W - gap * (cols - 1)) / cols
    for k, member in enumerate(members):
        left = MARGIN + (k % cols) * (cell_w + gap)
        top = 2.4 + (k // cols) * 2.0
        add_text(slide, left, top, cell_w, 1.9,
                 [(member["name"], 20, True, DARK),
                  (member["role"], 14, True, ctx["accent"]),
                  (member["credential"], 13, False, GRAY)],
                 space_after=4)
    advisors = data.get("advisors")
    if advisors:
        text = "Advisors: " + "; ".join(
            f"{a['name']} ({a['note']})" for a in advisors
        )
        add_text(slide, MARGIN, 6.35, CONTENT_W, 0.5,
                 [(text, 13, False, GRAY)])


def render_ask(slide, data: dict, ctx: dict) -> None:
    """The closing slide: oversized amount, terms, use of funds."""
    add_header(slide, data, ctx, default_headline="The ask")
    lines = [(data["amount"], 64, True, ctx["accent"])]
    if data.get("instrument"):
        lines.append((data["instrument"], 18, False, GRAY))
    add_text(slide, MARGIN, 2.3, CONTENT_W, 1.8, lines,
             align=PP_ALIGN.CENTER, space_after=8)
    add_bullet_list(slide, MARGIN + 1.2, 4.3, CONTENT_W - 2.4, 2.2,
                    data["bullets"], size=18)
    contact = data.get("contact") or ctx["meta"].get("contact", "")
    if contact:
        add_text(slide, MARGIN, 6.6, CONTENT_W, 0.4,
                 [(contact, 14, True, DARK)], align=PP_ALIGN.CENTER)


RENDERERS = {
    "title": render_title,
    "statement": render_statement,
    "bullets": render_bullets,
    "metrics": render_metrics,
    "table": render_table,
    "team": render_team,
    "ask": render_ask,
}


def build(deck: dict, out_path: Path) -> int:
    """Render every slide and save the presentation."""
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]
    meta = deck["meta"]
    ctx = {
        "meta": meta,
        "accent": hex_rgb(meta.get("accent_color", DEFAULT_ACCENT)),
        "footer": meta.get("footer", ""),
        "total": len(deck["slides"]),
    }
    for number, data in enumerate(deck["slides"], start=1):
        slide = prs.slides.add_slide(blank)
        RENDERERS[data["type"]](slide, data, ctx)
        if data["type"] != "title":
            add_footer(slide, ctx, number)
        if data.get("notes"):
            slide.notes_slide.notes_text_frame.text = data["notes"]
    prs.save(str(out_path))
    return len(deck["slides"])


def main() -> int:
    """Parse arguments, validate the deck, then render it."""
    parser = argparse.ArgumentParser(
        description="Render deck-content.json into a .pptx.",
    )
    parser.add_argument("deck_json", help="Deck JSON path, or - for stdin")
    parser.add_argument("--out", default=None, help="Output .pptx path")
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate and summarize without rendering",
    )
    args = parser.parse_args()

    try:
        if args.deck_json == "-":
            raw = sys.stdin.read()
            source = Path("deck-content.json")
        else:
            source = Path(args.deck_json)
            raw = source.read_text(encoding="utf-8")
        deck = json.loads(raw)
    except OSError as exc:
        print(f"error: cannot read {args.deck_json}: {exc}", file=sys.stderr)
        return EXIT_INVALID
    except json.JSONDecodeError as exc:
        print(
            f"error: invalid JSON at line {exc.lineno}, column {exc.colno}: "
            f"{exc.msg}",
            file=sys.stderr,
        )
        return EXIT_INVALID

    errors, warnings = validate(deck)
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return EXIT_INVALID

    if args.validate_only:
        for i, slide in enumerate(deck["slides"], start=1):
            label = slide.get("headline") or slide.get("amount") or ""
            print(f"slide {i}: {slide['type']}  {label}".rstrip())
        print(f"OK: {len(deck['slides'])} slides validated")
        return EXIT_OK

    if not load_pptx():
        print(
            "error: python-pptx is not installed. Bootstrap the venv:\n"
            "  python3 -m venv <skill-dir>/env\n"
            "  <skill-dir>/env/bin/pip install -r "
            "<skill-dir>/scripts/requirements.txt",
            file=sys.stderr,
        )
        return EXIT_NO_PPTX

    out_path = Path(args.out) if args.out else source.with_name(
        "pitch-deck.pptx"
    )
    try:
        count = build(deck, out_path)
    except OSError as exc:
        print(f"error: cannot write {out_path}: {exc}", file=sys.stderr)
        return EXIT_INVALID
    print(f"Wrote {out_path} ({count} slides)")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
