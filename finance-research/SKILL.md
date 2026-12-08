---
name: finance-research
description: "Financial research and analysis toolkit: build DCF valuation models, diagnose real-time stock movers, and forecast sector-level directional moves from macro news."
version: 1.0.0
author: Xavier Collantes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [finance, valuation, DCF, stocks, equities, macro, news, market-analysis, trading]
---

# Financial Research & Analysis

Umbrella skill for equity and macro research covering three workflows: **intrinsic valuation** (DCF), **real-time stock diagnostics** (why is it moving?), and **macro/news directional forecasting** (who benefits / gets hurt?).

## When to Use

| Question type                                                        | Use section                    |
|----------------------------------------------------------------------|--------------------------------|
| "What's AAPL worth?" / "Build a DCF for MSFT"                        | **Valuation (DCF Model)**      |
| "Why is NVDA down 5%?" / "What's moving TSLA?"                       | **Stock Movement Diagnostics** |
| "Fed just cut rates — who wins?" / "Inflation shock — implications?" | **Macro News Forecasting**     |

---

## Valuation — DCF Model Builder

Build a full unlevered free cash flow (uFCF) Discounted Cash Flow model for any publicly traded U.S. company using SEC EDGAR 10-K XBRL filings. Output goes to Google Sheets via `gog`.

### Quick Start

```bash
export SEC_EDGAR_CONTACT=your-email@example.com  # required by SEC
python3 scripts/dcf-model/build_dcf.py AAPL --spreadsheet-id 1aBcD...
```

Override assumptions with flags: `--beta`, `--rf`, `--erp`, `--terminal-growth`, `--rev-growth`, `--ebitda-margin`, `--tax-rate`.

### Model Architecture
1. Fetch 5 years of 10-K data from SEC EDGAR XBRL `companyfacts`
2. Map XBRL tags → standard metrics (Revenue, EBITDA, EBIT, D&A, CapEx, NWC)
3. Calculate WACC from book capital structure + estimated beta + ERP
4. Project 5-year uFCF (historical CAGR or your override)
5. PV of explicit FCFs + terminal value (Gordon growth)
6. Write to Google Sheet with formatting-ready formulas

See `references/edgar-api.md` for the SEC API details.

---

## Stock Movement Diagnostics

Analyze *why* a ticker is moving **right now**. Prioritizes recency: data from the last minutes to hours, with explicit timestamp verification on every source. No API key required.

### Quick Start

1. Pull real-time quote from Yahoo Finance or MarketWatch
2. Search for breaking news (`web_search`, `browser_navigate`)
3. Verify recency — "As of HH:MM, ticker is at $X (+/-Y%)"
4. Cross-check earnings, analyst actions, sector flows, options activity
5. Synthesize drivers ranked by likelihood and impact

### Source Priority (Real-Time)
1. **Company investor relations** — press releases, 8-K filings
2. **News aggregators** — Bloomberg, Reuters, CNBC, WSJ
3. **Earnings & guidance** — recent EPS beats/misses, guidance changes
4. **Analyst actions** — upgrades, downgrades, PT changes
5. **Sector/peer context** — is the whole industry moving?
6. **Options flow** — unusual volume, large block trades
7. **Social/investor sentiment** — meme-stock dynamics, retail positioning

See `references/stock-drivers-guide.md` for the full recency-first workflow and scorecard template.

---

## Macro News Forecasting

When a major macro event drops (inflation reports, Fed decisions, jobs data, geopolitical shocks), identify affected stocks/sectors and predict directional moves using **surprise vs. consensus** and historical precedent.

### Core Principle
News drives expectations. Expectations drive flows. Flows move prices. A "good" number is only good if it beats what was priced in.

### Workflow
1. **What just happened?** — identify the macro event and headline number
2. **Surprise vs. consensus** — compare actual to economist estimates / futures pricing
3. **Historical precedent** — how did the same event type affect sectors last time?
4. **Sector map** — rate each sector +1 (benefits), 0 (neutral), -1 (hurt)
5. **Stock-level translation** — specific tickers most exposed to the move
6. **Confidence & caveats** — magnitude estimate, time horizon, what would invalidate the call

### Typical Macro Drivers
- **Fed rate decisions** → rate-sensitive sectors (banks, REITs, growth/tech, utilities)
- **Inflation prints (CPI / PCE)** → real yields, gold, TIPS, consumer staples
- **Jobs reports (NFP)** → labor-intensive sectors, wage-sensitive retailers
- **Trade / tariff shocks** → exporters, semiconductors, logistics, retailers
- **Oil price spikes** → airlines, transport, chemicals vs. energy producers

See `references/historical-precedents.md` for historical event templates.

---

## Scripts

| Script                           | Purpose                                  |
|----------------------------------|------------------------------------------|
| `scripts/dcf-model/build_dcf.py` | Build DCF from SEC EDGAR → Google Sheets |
| `scripts/macro/check_macro.py`   | Quick macro data fetch and scoring       |

## References

- `references/edgar-api.md` — SEC EDGAR XBRL API guide
- `references/historical-precedents.md` — Historical precedent library for macro events
- `references/stock-drivers-guide.md` — Recency-first diagnostic workflow
