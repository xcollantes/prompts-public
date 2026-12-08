---
name: competitor-swot
description: "This skill should be used when the user wants competitive recon on one company or the top competitors in any category: who runs them, when they started, funding, features, pricing, gaps, and a SWOT, compared against the user's own product. It picks competitors by traffic evidence, researches each in parallel with cited sources, and produces one HTML report with a company table, a colored feature matrix, a price chart, a SWOT grid per competitor, and a SWOT for the user's product. Triggers on \"recon this site\", \"competitor analysis\", \"SWOT for the top competitors\", \"compare us to X\", \"who are our competitors\", \"competitive landscape\"."
version: 1.0.0
author: Xavier Collantes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Competitive-Analysis, SWOT, Market-Research, Recon, Strategy]
    related_skills: [business-pitch, pricing-analysis, finance-research]
prerequisites:
  commands: [curl, whois, dig, python3]
---

# Competitor SWOT

Research one company or the top N competitors in a category, compare
each against the user's product, and publish one report: company
development, a feature matrix, a price chart, a SWOT per competitor,
and a SWOT for the user's product against the whole field.

## Overview

The pipeline, in order:

```
inputs -> read our product -> pick competitors by traffic rank
       -> parallel research (one worker per competitor)
       -> reconcile and label every claim
       -> report.html -> one screenshot check -> publish -> handoff
```

Two rules carry the whole skill:

- **Every fact is sourced, and every weak fact is labeled.** A figure
  from the company's own site is "claimed". A figure from one search
  snippet or an unreachable page is "unverified". A bare number with
  no source is a bug.
- **"Not found" is not "does not have".** The feature matrix legend
  says so, and a missing feature is only called missing when a
  public page says it is missing.

## When to Use

Use for competitive recon on a single site, a head-to-head against
one rival, or a landscape of the top N products in a category.

| The user wants                          | Use instead        |
| --------------------------------------- | ------------------ |
| A pitch deck or investor business plan  | business-pitch     |
| Price tracking for a product over time  | pricing-analysis   |
| Stock or public-company financials      | finance-research   |

Do not use for anything that needs logging in, signing up, or
probing non-public endpoints. Public pages, public registries, and
public DNS only.

## Step 1: Collect the inputs

Pull these from the user's message before asking anything:

- **Category**, for example "project management tools".
- **Target customer**, for example "companies of any size, from solo operators to
  large enterprises".
- **Core job to be done**, the task customers buy the product for.
- **N**, the number of competitors. Default 5. A single URL means N=1.
- **Our product**: a repo path, a URL, or a short description.
- **Known candidates**, if any.

Ask only for what is missing and cannot be defaulted. If there is no
"our product", run in market-only mode: skip every "vs us" part.

## Step 2: Read our product as it really is

If a repo is given, read its README and docs first. Describe what
the code does today, not what the landing page claims. Note:

- the core differentiator and whether competitors already sell it
- real data versus sample or placeholder data
- missing basics (collaboration, review, integrations, pricing)
- the product name, then check whether a live competitor already
  uses it (`whois <name>.com`, a quick search)

## Step 3: Pick competitors by evidence

Build a candidate list from search, review sites, and listicles.
Rank the candidates with the Tranco top 1M list, a research ranking
that averages several traffic sources:

```bash
curl -sL https://tranco-list.eu/top-1m.csv.zip -o tranco.zip
unzip -o -q tranco.zip
for d in example.com rival.ai other.co; do
  r=$(grep -m1 ",$d\$" top-1m.csv | cut -d, -f1)
  echo "$d ${r:-not-in-top-1M}"
done | sort -k2 -n
```

Keep only products that serve the target customer for the core job.
Drop the other side of the market, listing-only sites, and a
different buyer, and name each exclusion with its reason. Flag ranks
inflated by a parent company's other product.

## Step 4: Research each competitor in parallel

Run one worker per competitor at the same time. Give each worker
the same brief and a short description of our product. Each returns
a compact report with these headings:

1. **Company development**: founding year, founders and CEO, HQ,
   legal entity, funding rounds and investors (or revenue from a
   990 or filing), headcount, acquisitions, claimed customers,
   milestones over the last 3 years.
2. **Product**: core features for the job, data sources and scale,
   AI features and model if disclosed, collaboration, integrations
   and API, onboarding, human services, recent launches.
3. **Pricing**: public tiers, free plan or trial, demo-only gating.
4. **Target market**.
5. **User sentiment**: review ratings with counts, top three praises
   and complaints.
6. **SWOT**: 3 to 5 evidence-based bullets per quadrant.
7. **Versus our product**: 3 things they have that we lack, 1 to 3
   openings where we could win.
8. **Sources**: every URL actually used.

Recon commands for the site itself:

```bash
whois example.com | grep -iE 'creat|registrar:|registrant (org|country)'
for t in A NS MX TXT; do echo "$t: $(dig +short example.com $t | tr '\n' ' ')"; done
curl -sIL https://example.com/ | grep -iE '^(HTTP|server|x-|via|content-security)'
curl -s "https://crt.sh/?q=example.com&output=json"      # first certificate dates
curl -s https://example.com/robots.txt; curl -s https://example.com/sitemap.xml | grep -c '<loc>'
```

Public registries for the legal entity: Brønnøysund (Norway),
Companies House (UK), SEC EDGAR (US public), ProPublica Nonprofit
Explorer (US nonprofits), OpenCorporates (everywhere else).

When a competitor brags about a big database, open 20 evenly spaced
entries from its sitemap and classify them. Count what is actually
relevant to the target customer.

## Step 5: Reconcile

Before writing, cross-check the workers:

- Verify acquisition and funding dates against two sources.
- Throw out figures that belong to a same-named company.
- Keep a list of corrections to anything said earlier in the
  conversation. They go in the handoff.

## Step 6: Build the report

One self-contained HTML file, `recon/<slug>/report.html`, with:

1. **Lede**: 3 to 4 key takeaways and a jump nav to each competitor.
2. **How they were picked**: traffic ranks, inclusion reasons,
   exclusions.
3. **Company development table**: founded, leadership, funding,
   team, customers, direction. Our product is a highlighted row.
4. **Feature matrix**: all competitors plus "Us". Badges:
   - green check = full
   - yellow tilde = partial or limited
   - red cross = not offered, or not found in public materials

   Each state has its own glyph so color is never the only signal,
   plus screen-reader text. A note under the matrix explains every
   partial mark.
5. **Price chart**: yearly cost of the cheapest plan that includes
   the key capability, bars drawn to one scale, "not public" shown
   as a hatched empty bar.
6. **Per competitor**: domain, one-line tagline, a key-facts strip
   (founded, money, team, data, entry price, reviews), a 2x2 SWOT
   color-coded by quadrant, and "They have, we don't" next to
   "Where we can win".
7. **Our SWOT against the field**, then a numbered "What to do first"
   list based on what every rival has and what none of them does
   well.
8. **Sources**, grouped by competitor.

Design: a polished, utilitarian report. Light and dark themes via
CSS tokens on `:root`, redefined under `prefers-color-scheme: dark`
and `[data-theme="dark"]`. Readable at 400px wide; wide tables scroll
inside their own container. Plain, specific copy: active voice, no
em dashes, no "enhance", no mention of how the report was produced.

## Step 7: Check once, publish, hand off

Take one screenshot of the rendered file, fix what it shows, and do
not screenshot again:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --hide-scrollbars --window-size=920,4200 --screenshot=shot.png "file://$PWD/report.html"
```

Publish it as an artifact when that tool is available. Otherwise
leave the file in place and give its path.

The handoff is short: the link, 3 to 5 biggest findings, and the
corrections list from Step 5.

## Output

```
recon/<slug>/
  report.html        the full report
  shot.png           the one layout check
```

For N=1 recon (a single site), the same file carries one competitor
section and a lighter layout: key facts, timeline, what it does,
what it cannot do (tagged "stated" or "observed"), and sources.

## Common Pitfalls

- **Picking competitors from listicles.** Most are written by one
  of the vendors. Rank by traffic, then filter by fit.
- **Name collisions.** Funding rounds of a same-named company,
  large or small, attach to the wrong one in search results. Confirm
  the domain on the source page.
- **Trusting the homepage count.** A database of "tens of thousands"
  can be mostly off-target entries. Sample it.
- **Placeholder numbers.** Stat counters in raw HTML are often
  filled in by JavaScript. Do not quote them.
- **Traffic ranks inflated by a parent product.** Say so in the
  picking table.
- **Calling "not found" a missing feature.** Use the legend wording,
  and only state absence when a page says it.
- **Describing our product from its marketing.** Read the code and
  docs; unbacked claims go in our weaknesses.
- **Color-only badges.** Every state needs a glyph and screen-reader
  text.
- **Probing admin or API routes seen in page source.** Report that
  they are exposed; never request them.
- **Screenshot loops.** One look, one fix pass, publish.

## Verification Checklist

- [ ] Every figure has a source; company claims say "claimed", weak
      sources say "unverified".
- [ ] Competitor picks show traffic ranks and named exclusions.
- [ ] Acquisition and funding dates confirmed against two sources.
- [ ] No figure belongs to a same-named company.
- [ ] Feature matrix covers every competitor plus "Us", with a
      legend and a note for each partial mark.
- [ ] Badges use distinct glyphs and screen-reader text.
- [ ] Price chart bars share one scale and match the stated prices.
- [ ] Each competitor has a key-facts strip, a 2x2 SWOT, and both
      "vs us" boxes.
- [ ] Our SWOT and a numbered "What to do first" list close the
      report.
- [ ] Page is readable at 400px and in both themes.
- [ ] No em dashes, no "enhance", and no mention of how the report
      was produced.
- [ ] Handoff includes the link, the top findings, and corrections.
