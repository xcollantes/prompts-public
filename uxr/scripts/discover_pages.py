#!/usr/bin/env python3
"""Discover the routable pages of a frontend project.

Prints one JSON object to stdout: the frameworks detected, every page
with its route and layout chain, the global style files, and the
components directory.

Usage:
    python3 discover_pages.py --repo .
    python3 discover_pages.py --self-test

Exit codes: 0 pages found, 1 bad path, 2 nothing found.
"""

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

IGNORE = {"node_modules", ".next", "dist", "build", "out", "coverage",
          ".git", ".svelte-kit", ".nuxt", ".vercel"}
PAGE_EXT = (".tsx", ".jsx", ".ts", ".js", ".mdx")
LAYOUTS = tuple("layout" + e for e in PAGE_EXT)
STYLE_NAMES = ("globals.css", "global.css", "app.css", "index.css")
ROOT_STYLES = ("tailwind.config.", "postcss.config.", "theme.")


def walk(root: Path) -> list[str]:
    """Return every file under root as a relative posix path."""
    out = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs
                   if d not in IGNORE and not d.startswith(".")]
        for n in names:
            out.append(Path(base, n).relative_to(root).as_posix())
    return sorted(out)


def segment(s: str) -> str:
    """Convert one dynamic path segment to its route form."""
    for pattern, shape in ((r"\[\[\.\.\.(.+)\]\]", "*{}?"),
                           (r"\[\.\.\.(.+)\]", "*{}"),
                           (r"\[(.+)\]", ":{}")):
        m = re.fullmatch(pattern, s)
        if m:
            return shape.format(m.group(1))
    return s


def route(parts: list[str]) -> str | None:
    """Build a route from directory segments, or None if not routable."""
    out = []
    for p in parts:
        if p.startswith("@") or p.startswith("(."):
            return None  # parallel slot or intercepting route
        if re.fullmatch(r"\(.+\)", p):
            continue  # route group
        out.append(segment(p))
    return "/" + "/".join(out) if out else "/"


def layout_chain(files: set[str], prefix: str, parts: list[str],
                 names: tuple[str, ...]) -> list[str]:
    """Layout files from the routing root down to the page's directory."""
    found = []
    for i in range(len(parts) + 1):
        base = "/".join([prefix] + parts[:i]).strip("/")
        for n in names:
            candidate = f"{base}/{n}" if base else n
            if candidate in files:
                found.append(candidate)
    return found


def flat_route(rel: str) -> str:
    """Route for a file-per-page router, extension already stripped."""
    parts = rel.split("/")
    if parts[-1] == "index":
        parts.pop()
    return route(parts) or "/"


def next_app(files: list[str], known: set[str]) -> list[dict]:
    """Next.js app router pages, from app/ or src/app/."""
    for prefix in ("app", "src/app"):
        hits = [f for f in files if f.startswith(prefix + "/")
                and f.endswith(PAGE_EXT) and Path(f).stem == "page"]
        if not hits:
            continue
        pages = []
        for f in hits:
            parts = f[len(prefix) + 1:].split("/")[:-1]
            r = route(parts)
            if r is not None:
                pages.append({"route": r, "file": f, "layouts":
                              layout_chain(known, prefix, parts, LAYOUTS)})
        return pages
    return []


def flat_pages(files: list[str]) -> tuple[str, list[dict]]:
    """Pages router, Nuxt, or Astro pages, with the framework name."""
    if any(f.startswith("astro.config.") for f in files):
        kind, dirs, exts = "astro", ("src/pages",), (".astro", ".md", ".mdx")
    elif any(f.startswith("nuxt.config.") for f in files):
        kind, dirs, exts = "nuxt", ("pages", "src/pages"), (".vue",)
    else:
        kind, dirs, exts = "next-pages", ("pages", "src/pages"), PAGE_EXT
    for prefix in dirs:
        hits = [f for f in files if f.startswith(prefix + "/")
                and f.endswith(exts)
                and not f.startswith(prefix + "/api/")
                and Path(f).stem not in ("_app", "_document", "_error")]
        if hits:
            return kind, [
                {"route": flat_route(f[len(prefix) + 1:].rsplit(".", 1)[0]),
                 "file": f, "layouts": []} for f in hits]
    return kind, []


def sveltekit(files: list[str], known: set[str]) -> list[dict]:
    """SvelteKit routes, one per +page.svelte."""
    pages = []
    for f in files:
        if not (f.startswith("src/routes/")
                and f.endswith("/+page.svelte")):
            continue
        parts = f[len("src/routes/"):].split("/")[:-1]
        r = route(parts)
        if r is not None:
            pages.append({"route": r, "file": f, "layouts":
                          layout_chain(known, "src/routes", parts,
                                       ("+layout.svelte",))})
    return pages


def collect(root: Path) -> dict:
    """Scan a project and return its routes, styles, and components."""
    files = walk(root)
    known = set(files)
    frameworks, pages = [], []

    for name, found in (("next-app", next_app(files, known)),
                        flat_pages(files),
                        ("sveltekit", sveltekit(files, known))):
        if found:
            frameworks.append(name)
            pages += found

    if not frameworks:
        html = [f for f in files if f.endswith(".html")]
        if html:
            frameworks.append("html")
            pages = [{"route": "/" + f, "file": f, "layouts": []}
                     for f in html]
        elif any(f.startswith("app/routes/") for f in files):
            print("app/routes/ found: Remix and React Router file routes "
                  "are not supported in v1. List the pages by hand.",
                  file=sys.stderr)

    styles = [f for f in files if Path(f).name in STYLE_NAMES][:3]
    styles += [f for f in files
               if "/" not in f and f.startswith(ROOT_STYLES)]
    styles += [f for f in files if Path(f).name == "DESIGN.md"]

    components = next((d for d in ("components", "src/components")
                       if any(f.startswith(d + "/") for f in files)), None)

    return {"root": str(root),
            "frameworks": frameworks,
            "pages": sorted(pages, key=lambda p: p["route"]),
            "styles": list(dict.fromkeys(styles)),
            "components_dir": components}


TREE = ["app/layout.tsx", "app/page.tsx", "app/globals.css",
        "app/(marketing)/layout.tsx", "app/(marketing)/about/page.tsx",
        "app/blog/[slug]/page.tsx", "app/docs/[...path]/page.tsx",
        "app/shop/[[...filter]]/page.tsx", "app/dash/layout.tsx",
        "app/dash/reports/page.tsx", "app/@modal/settings/page.tsx",
        "app/feed/(.)photo/page.tsx", "node_modules/pkg/app/page.tsx"]


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        for f in TREE:
            p = Path(tmp, f)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("")
        got = collect(Path(tmp))
    assert got["frameworks"] == ["next-app"], got["frameworks"]
    assert [p["route"] for p in got["pages"]] == [
        "/", "/about", "/blog/:slug", "/dash/reports", "/docs/*path",
        "/shop/*filter?"], got["pages"]
    by_route = {p["route"]: p["layouts"] for p in got["pages"]}
    assert by_route["/"] == ["app/layout.tsx"], by_route["/"]
    assert by_route["/about"] == ["app/layout.tsx",
                                  "app/(marketing)/layout.tsx"]
    assert by_route["/dash/reports"] == ["app/layout.tsx",
                                         "app/dash/layout.tsx"]
    assert got["styles"] == ["app/globals.css"], got["styles"]
    print("OK")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=".", help="project root to scan")
    ap.add_argument("--self-test", action="store_true",
                    help="run the built-in route conversion check")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    root = Path(args.repo)
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 1
    result = collect(root)
    print(json.dumps(result, indent=2))
    return 0 if result["pages"] else 2


if __name__ == "__main__":
    sys.exit(main())
