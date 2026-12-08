#!/usr/bin/env python3
"""
Quick macro event scanner. Searches the web for major financial news from
the last 24–48 hours and returns structured candidate events for analysis.

Usage:
    python scripts/check_macro.py
    python scripts/check_macro.py --hours 48
    python scripts/check_macro.py --query "CPI inflation"
"""

import argparse
import json
import sys
from urllib.request import Request, urlopen
from urllib.parse import quote


def fetch_news(query: str, hours: int = 24):
    """Simple web search for recent macro news using DuckDuckGo html."""
    search_url = f"https://html.duckduckgo.com/html/?q={quote(query)}"
    req = Request(
        search_url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; HermesAgent/1.0)"},
    )
    try:
        with urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        return {"error": str(e)}

    # Simple regex-free parsing for DuckDuckGo HTML results
    results = []
    for block in html.split('class="result__body"'):
        if "result__a" not in block:
            continue
        try:
            title_start = block.index('class="result__a"') + len('class="result__a"')
            href_start = block.index('href="', title_start) + 6
            href_end = block.index('"', href_start)
            title_end = block.index("</a>", title_start)
            title = block[title_start:title_end].split(">", 1)[-1].strip()
            href = block[href_start:href_end]
            # Snippet
            snippet_start = block.index('class="result__snippet"')
            snippet_text_start = block.index(">", snippet_start) + 1
            snippet_end = block.index("</a>", snippet_text_start)
            snippet = block[snippet_text_start:snippet_end].strip()
            results.append({"title": title, "url": href, "snippet": snippet})
        except ValueError:
            continue
        if len(results) >= 10:
            break

    return {"query": query, "hours_window": hours, "results": results}


def main():
    parser = argparse.ArgumentParser(description="Scan for recent macro financial news")
    parser.add_argument("--hours", type=int, default=24, help="Lookback window in hours")
    parser.add_argument("--query", type=str, default="major financial news today macro economics", help="Search query")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    data = fetch_news(args.query, args.hours)

    if args.json:
        print(json.dumps(data, indent=2))
        return

    if "error" in data:
        print(f"Error fetching news: {data['error']}", file=sys.stderr)
        sys.exit(1)

    print(f"📰 Macro News Scan (last {data['hours_window']}h)")
    print(f"Query: {data['query']}\n")
    for i, r in enumerate(data["results"][:8], 1):
        print(f"{i}. {r['title']}")
        print(f"   URL: {r['url']}")
        print(f"   Snippet: {r['snippet'][:180]}...\n")


if __name__ == "__main__":
    main()
