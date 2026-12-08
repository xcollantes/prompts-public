"""
Schema and validation for deck-content.json. Pure stdlib.

This module is imported by generate_pptx.py and never imports
python-pptx, so validation runs on a bare system python3. It is not a
CLI; run generate_pptx.py --validate-only instead.
"""

from __future__ import annotations

import re

# Soft limits: past these the renderer clamps and warns on stderr.
MAX_SLIDES = 13
MAX_BULLETS = 5
MAX_METRICS = 4
MAX_TABLE_COLS = 6
MAX_TABLE_ROWS = 8
MAX_TEAM = 6

DEFAULT_ACCENT = "#0F62FE"

_HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")

META_REQUIRED = {"company", "tagline"}
META_OPTIONAL = {"author", "contact", "date", "accent_color", "footer"}
COMMON_FIELDS = {"type", "kicker", "notes"}

# Per slide type: required fields, optional fields, and for each list
# field the item shape as (required keys, optional keys).
TYPE_SPEC: dict[str, dict[str, object]] = {
    "title": {"required": set(), "optional": {"presenter"}},
    "statement": {
        "required": {"headline"},
        "optional": {"subtext", "attribution"},
    },
    "bullets": {
        "required": {"headline", "bullets"},
        "optional": {"visual"},
        "items": {"bullets": ({"text"}, {"lead"})},
    },
    "metrics": {
        "required": {"headline", "metrics"},
        "optional": set(),
        "items": {"metrics": ({"value", "label"}, {"sublabel"})},
    },
    "table": {
        "required": {"headline", "columns", "rows"},
        "optional": {"highlight_col", "highlight_row", "caption"},
    },
    "team": {
        "required": {"headline", "members"},
        "optional": {"advisors"},
        "items": {
            "members": ({"name", "role", "credential"}, set()),
            "advisors": ({"name", "note"}, set()),
        },
    },
    "ask": {
        "required": {"amount", "bullets"},
        "optional": {"headline", "instrument", "contact"},
        "items": {"bullets": ({"text"}, {"lead"})},
    },
}


def check_items(
    errors: list[str],
    where: str,
    items: object,
    required: set[str],
    optional: set[str],
) -> None:
    """Validate a list-of-objects field, appending errors in place."""
    if not isinstance(items, list) or not items:
        errors.append(f"{where}: must be a non-empty list")
        return
    for j, item in enumerate(items):
        spot = f"{where}[{j}]"
        if not isinstance(item, dict):
            errors.append(f"{spot}: must be an object")
            continue
        for key in required - set(item):
            errors.append(f"{spot}: missing '{key}'")
        for key in set(item) - required - optional:
            errors.append(f"{spot}: unknown field '{key}'")
        for key, value in item.items():
            if key in required | optional and not isinstance(value, str):
                errors.append(f"{spot}.{key}: must be a string")


def check_table(errors: list[str], where: str, data: dict) -> None:
    """Validate the columns/rows structure of a table slide."""
    columns = data.get("columns")
    rows = data.get("rows")
    if not isinstance(columns, list) or not columns or not all(
        isinstance(c, str) for c in columns
    ):
        errors.append(f"{where}: 'columns' must be a non-empty string list")
        return
    if not isinstance(rows, list) or not rows:
        errors.append(f"{where}: 'rows' must be a non-empty list")
        return
    for j, row in enumerate(rows):
        if not isinstance(row, list) or not all(
            isinstance(c, str) for c in row
        ):
            errors.append(f"{where}: rows[{j}] must be a string list")
        elif len(row) != len(columns):
            errors.append(
                f"{where}: rows[{j}] has {len(row)} cells, "
                f"columns has {len(columns)}"
            )
    for key in ("highlight_col", "highlight_row"):
        if key in data:
            limit = len(columns) if key == "highlight_col" else len(rows)
            value = data[key]
            if not isinstance(value, int) or not 0 <= value < limit:
                errors.append(
                    f"{where}: '{key}' must be an int in 0..{limit - 1}"
                )


def validate(deck: object) -> tuple[list[str], list[str]]:
    """
    Check a parsed deck against the schema.

    Args:
        deck: The parsed JSON value.

    Returns:
        (errors, warnings). Errors block rendering; warnings do not.
    """
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(deck, dict):
        return ["top level: must be an object"], warnings
    for key in set(deck) - {"meta", "slides"}:
        errors.append(f"top level: unknown field '{key}'")

    meta = deck.get("meta")
    if not isinstance(meta, dict):
        errors.append("meta: missing or not an object")
    else:
        for key in META_REQUIRED - set(meta):
            errors.append(f"meta: missing '{key}'")
        for key in set(meta) - META_REQUIRED - META_OPTIONAL:
            errors.append(f"meta: unknown field '{key}'")
        for key, value in meta.items():
            if key in META_REQUIRED | META_OPTIONAL and (
                not isinstance(value, str) or not value.strip()
            ):
                errors.append(f"meta.{key}: must be a non-empty string")
        accent = meta.get("accent_color")
        if isinstance(accent, str) and not _HEX.match(accent):
            errors.append('meta.accent_color: must look like "#0F62FE"')

    slides = deck.get("slides")
    if not isinstance(slides, list) or not slides:
        errors.append("slides: missing or empty")
        return errors, warnings

    for i, slide in enumerate(slides, start=1):
        if not isinstance(slide, dict):
            errors.append(f"slide {i}: must be an object")
            continue
        stype = slide.get("type")
        if stype not in TYPE_SPEC:
            known = ", ".join(sorted(TYPE_SPEC))
            errors.append(f"slide {i}: unknown type '{stype}' (use: {known})")
            continue
        spec = TYPE_SPEC[stype]
        required: set[str] = spec["required"]  # type: ignore[assignment]
        optional: set[str] = spec["optional"]  # type: ignore[assignment]
        where = f"slide {i} ({stype})"
        allowed = COMMON_FIELDS | required | optional
        for key in required - set(slide):
            errors.append(f"{where}: missing '{key}'")
        for key in set(slide) - allowed:
            errors.append(f"{where}: unknown field '{key}'")
        for key in ("kicker", "notes", "headline", "visual"):
            if key in slide and not isinstance(slide[key], str):
                errors.append(f"{where}: '{key}' must be a string")
        items_spec = spec.get("items", {})
        for field, (req, opt) in items_spec.items():  # type: ignore[union-attr]
            if field in slide:
                check_items(errors, f"{where}.{field}", slide[field], req, opt)
        if stype == "table" and {"columns", "rows"} <= set(slide):
            check_table(errors, where, slide)
        if stype == "metrics" and isinstance(slide.get("metrics"), list):
            if len(slide["metrics"]) < 2:
                errors.append(f"{where}: needs at least 2 metrics")

        headline = slide.get("headline")
        if isinstance(headline, str) and len(headline.split()) > 12:
            warnings.append(f"{where}: headline over 12 words")
        for field, cap in (
            ("bullets", MAX_BULLETS),
            ("metrics", MAX_METRICS),
            ("members", MAX_TEAM),
            ("rows", MAX_TABLE_ROWS),
            ("columns", MAX_TABLE_COLS),
        ):
            value = slide.get(field)
            if isinstance(value, list) and len(value) > cap:
                warnings.append(
                    f"{where}: {len(value)} {field}, clamping to {cap}"
                )

    if len(slides) > MAX_SLIDES:
        warnings.append(f"{len(slides)} slides; the cap is {MAX_SLIDES}")
    if isinstance(slides[-1], dict) and slides[-1].get("type") != "ask":
        warnings.append("last slide is not the ask; investors expect it last")
    return errors, warnings
