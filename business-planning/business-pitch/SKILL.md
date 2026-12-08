---
name: business-pitch
description: "This skill should be used when the user wants to pitch a business to investors: a pitch deck, an investor or seed deck, a business plan for investors, or fundraising materials. It interviews the founder in stages, researches the market live with cited sources, then produces a business plan, a keyboard-navigable HTML deck that prints to PDF, and a real PowerPoint file, all driven by one shared content file. Triggers on \"pitch deck\", \"help me pitch my startup\", \"business plan for investors\", \"investor deck\", \"seed deck\", \"prepare my raise\"."
version: 1.0.0
author: Xavier Collantes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Startup, Fundraising, Pitch, VC, Business-Plan, Market-Research, Pptx]
    related_skills: [content-creation, stock-driver-analysis]
prerequisites:
  commands: [python3]
---

# Business Pitch

Interview the founder, research their market with real sources, then
produce three artifacts in `pitch/<slug>/`: a VC-grade business plan,
a browser slide deck, and a PowerPoint file. The deck structure comes
from decks that actually closed: Sequoia's framework, YC's seed
guidance, and the Airbnb, Uber, and Buffer pitches.

## Overview

The pipeline, in order:

```
interview -> research -> numbers -> business-plan.md
         -> deck-content.json -> pitch-deck.html + pitch-deck.pptx
         -> handoff with a VC critique
```

Two rules carry the whole skill:

- **Every market number is cited `[Sn]` or tagged `(founder
  estimate)` or `(assumption)`. A bare number is a bug.** Investors
  diligence the numbers first; one invented figure poisons the rest.
- **Content lives in `deck-content.json` only. Both decks are
  regenerated from it, never edited directly.** One source of truth
  is the only way two formats stay in sync.

## When to Use

Use when the user wants to pitch investors: a pitch deck, a business
plan for a raise, fundraising materials, or help preparing a round.

| The user wants                       | Use instead        |
| ------------------------------------ | ------------------ |
| A blog post or article about the     | content-creation   |
| business                             |                    |
| A landing page or marketing site     | web-design skill   |
| Release notes or a changelog         | release-log        |

Do not use for legal, tax, or investment advice. The cap table here
is illustrative math for a pitch, and the plan says so.

## Step 1: Read what the founder already told you

Build a known-facts list from the user's message before asking
anything. Every interview question already answered gets skipped.

Then recap the prefills in one short paragraph, "Here is what I have
so far: ...", so a wrong guess dies before it shapes the deck.

Get the company name here if it is missing; the slug and the title
slide need it. The slug is the kebab-case company name, "Perchpoint"
becomes `perchpoint`.

## Step 2: Interview in stages

Four stages, at most one AskUserQuestion call each, open questions in
plain chat. Categorical facts go through options; exact numbers and
free text never do, because option ranges destroy the precision the
plan needs.

**Never ask for:** TAM, SAM, SOM, competitor lists, market growth
rates, or financial projections. Those are researched in Step 3 or
derived in Step 4. Asking the founder for TAM produces the inflated
slide every investor has already seen.

### Stage 1, shape of the business (one AskUserQuestion call)

| Header       | Question              | Options                        |
| ------------ | --------------------- | ------------------------------ |
| Model        | How does it make      | Subscription SaaS; Marketplace |
|              | money?                | or transaction fee; Usage      |
|              |                       | based; One-time or hardware;   |
|              |                       | Services                       |
| Customer     | Who pays?             | Consumers; SMBs; Mid-market or |
|              | (multiSelect)         | enterprise; Developers; Public |
|              |                       | sector                         |
| Stage        | Where is it today?    | Idea; Prototype or MVP;        |
|              |                       | Launched pre-revenue; Under    |
|              |                       | $10K MRR; $10K+ MRR            |
| First market | Where do you win      | US nationwide; One city or     |
|              | first?                | region; Europe; Global day one |

### Stage 2, numbers you know (plain chat)

Tailor the list to Stage 1: price point or intended pricing; if
launched, customers, MRR or GMV, month-over-month growth; if not,
waitlist, LOIs, or pilots; gross margin driver; CAC if measured;
current monthly burn. Tell them: "reply skip for anything unknown; it
will be estimated and tagged (founder estimate)".

### Stage 3, team and edge

In chat: founder names with one-line credentials, and the unfair
advantage. Then one AskUserQuestion, the **lead card**: "What is the
single strongest thing this pitch has?" Options: Team pedigree;
Traction numbers; Product or demo; Market timing insight; Not sure,
you pick. The answer drives slide order in Step 6.

### Stage 4, the round

One AskUserQuestion call: Instrument (Post-money SAFE, the YC
standard; Priced equity round; Undecided, model as SAFE) and ESOP
(10% pool, the common default; 15%, hiring heavy; None yet; You
recommend). Then in chat: raise amount; valuation cap or post-money,
where "suggest one from comparables" is a legal answer resolved after
Step 3; existing SAFEs or angels as a list of amount and cap; founder
split.

### Close the interview

Read the whole thesis back in one paragraph: "I will pitch X as ...,
raising $Y on a $Z cap SAFE ...". Ask them to correct anything now.
Research is the expensive step; a wrong premise must die before it.

## Step 3: Research the market

Read `references/business-plan-guide.md` first so the research
targets match the plan skeleton. Budget: 8 to 12 web searches and up
to 3 page fetches. Use the current year in queries.

| Target       | Searches                                          |
| ------------ | ------------------------------------------------- |
| Market size  | "<industry> market size <year>", "<niche> market  |
|              | report". Prefer Grand View, Statista, IBISWorld,  |
|              | Gartner, McKinsey, government statistics. Capture |
|              | 2 to 3 independent figures.                       |
| Competitors  | "<niche> software companies", "<known competitor> |
|              | alternatives", plus one pricing search for the    |
|              | top two. Output 4 to 6 with one-line positioning. |
| Comparables  | "<niche> seed round <year>", site:techcrunch.com. |
|              | Output 2 to 4 comps: company, date, amount.       |
| Why now      | One search for the shift the founder named.       |

**Never invent a market figure.** Capture publisher, year, and URL at
the moment of research, not retroactively. When figures disagree,
present the range and use the conservative end for SOM math. When a
report is paywalled, cite the headline figure from its press summary
as "Publisher, Year (press summary)". When nothing credible surfaces,
build bottom-up only and write "no reliable public figure found";
that honest sentence outperforms a fabricated TAM in diligence.

## Step 4: Compute the numbers

Read `references/cap-table-math.md` before the equity work.

1. Unit economics: LTV, LTV:CAC, CAC payback, formulas shown in the
   plan per the business-plan guide.
2. Three-year projections, built bottom-up from GTM capacity, with
   the sanity checks the guide lists.
3. If the founder deferred the valuation, derive a suggested cap from
   the Step 3 comparables, present it with the comps as evidence, and
   get a yes before using it.
4. Cap table: current and pro-forma per the reference.

**Both cap table columns must sum to 100.0. If they do not, the
inputs are inconsistent; go back to the founder and fix the inputs.
Never fudge a row to force the total.**

## Step 5: Write the business plan

Write `pitch/<slug>/business-plan.md` following the skeleton in
`references/business-plan-guide.md` exactly: every section, every
number tagged, Sources and Assumptions tables filled.

If `pitch/<slug>/` already exists, ask: overwrite it or write to a
new folder. Never overwrite a previous pitch silently.

## Step 6: Build deck-content.json

Read `references/winning-decks.md`, then `references/deck-content-schema.md`.
Pick the slide order with the sequencing table, keyed to the Stage 3
lead card. Ten to twelve slides; thirteen is the cap; the ask is
always last. Slide numbers cite compressed sources in `sublabel` and
`caption` fields, matching the plan's Sources table.

Then validate before either deck exists:

```bash
python3 <skill-dir>/scripts/generate_pptx.py pitch/<slug>/deck-content.json --validate-only
```

This runs on the system python3 with no dependencies. Fix every
error; take every warning seriously.

## Step 7: Author the HTML deck

Read `references/html-deck-design.md` and write
`pitch/<slug>/pitch-deck.html` bespoke for this business.

**The HTML renders the JSON one to one. No extra slides, no dropped
fields, no content the JSON does not carry.** Finish with the parity
checklist at the end of that reference.

## Step 8: Generate the PPTX

```bash
# First run only, and again after exit code 2:
python3 -m venv <skill-dir>/env
<skill-dir>/env/bin/pip install -U pip
<skill-dir>/env/bin/pip install -r <skill-dir>/scripts/requirements.txt

# Every run:
<skill-dir>/env/bin/python <skill-dir>/scripts/generate_pptx.py \
  pitch/<slug>/deck-content.json --out pitch/<slug>/pitch-deck.pptx
```

Use the venv binaries by their full path. Each shell call starts
fresh, so `source activate` state does not survive; the binary path
always works. If `<skill-dir>/env/bin/python` exists, skip the
bootstrap.

**A pptx failure never blocks the handoff.** On exit code 2, run the
bootstrap once and retry. If it still fails (offline, pip broken),
hand off everything else, say exactly why the pptx is missing, and
print the two commands above so the founder can finish it later. The
HTML deck prints to PDF, so they are never without a sendable deck.

## Step 9: Hand off

Deliver the summary in the shape under Output. Always end with the
"Where a VC will push" critique, 3 to 5 items drawn from: the weakest
tagged number, the largest assumption, the strongest competitor row,
any top-down versus bottom-up divergence, the founder-ownership
warning if it fired, and the fact that business model slides get the
most investor scrutiny. When the Artifact tool is available, publish
`pitch-deck.html` as a private artifact and include the URL.

## Output

```
pitch/<slug>/
├── business-plan.md      The reference document with the receipts
├── deck-content.json     Single source of truth; edit here
├── pitch-deck.html       Open in a browser; arrows; Cmd+P for PDF
└── pitch-deck.pptx       PowerPoint, Google Slides, Keynote
```

Handoff shape:

```
Your pitch is ready in pitch/<slug>/.

- business-plan.md: the full plan with sources; send after a warm intro.
- pitch-deck.html: present from the browser; Cmd+P saves the PDF you email.
- pitch-deck.pptx: for edits in PowerPoint or Google Slides.
- deck-content.json: change content here, then regenerate both decks.

Where a VC will push:
1. <objection>. <how to prepare>
2. ...

<N> numbers are tagged (founder estimate); firming up <the top one>
before pitching would strengthen the deck most.
```

## Scripts

### `scripts/generate_pptx.py`, deck JSON to PowerPoint

```bash
python3 scripts/generate_pptx.py DECK_JSON [--out PATH] [--validate-only]
```

Validates against the schema (all errors at once, each naming the
slide, type, and field), then renders 16:9 slides with
absolute-positioned shapes on blank layouts. Length overruns clamp
with a stderr warning; structure problems are hard errors.

Exit codes: `0` success or validation passed, `1` invalid input,
`2` python-pptx missing (render only; `--validate-only` never needs
the venv). On 2, bootstrap per Step 8 and retry once.

### `scripts/deck_schema.py`, the schema module

Pure stdlib, imported by the generator, not a CLI. The schema
reference file documents the same contract in prose.

## Common Pitfalls

- **Inventing market numbers.** The unforgivable one. No source, no
  number; "no reliable public figure found" is an acceptable answer.
- **Asking the founder for TAM.** It is researched and derived, never
  collected. Founder-quoted TAMs are what investors mock.
- **Editing the decks instead of the JSON.** The two formats drift
  and the pitch contradicts itself. JSON first, regenerate both.
- **One slide order for every founder.** Buffer led with traction,
  Airbnb with the problem. The lead card decides; the template does
  not.
- **Bullet walls.** Five per slide is the cap, and the DocSend read
  budget is about 19 seconds a slide. Cut words, never font size.
- **Top-down market math only.** VCs trust bottom-up. Show both, and
  reconcile them when they diverge.
- **A cap table that does not sum to 100.0.** Fix inputs, never
  rows. Run the arithmetic with python3, not mentally.
- **Letting the venv kill the run.** Exit 2 means bootstrap and
  retry, then fall back to HTML only, with the recovery commands.
- **Overwriting a previous pitch silently.** If `pitch/<slug>/`
  exists, ask first.

## Verification Checklist

- [ ] Every number in the plan and on the slides carries `[Sn]`,
      `(founder estimate)`, or `(assumption)`.
- [ ] Every `[Sn]` resolves in the Sources table with publisher,
      year, URL, and access date.
- [ ] TAM, SAM, and SOM shown top-down and bottom-up, reconciled.
- [ ] Cap table pre and post columns each sum to 100.0.
- [ ] `--validate-only` exits 0 on the final deck-content.json.
- [ ] Slide count identical across JSON, HTML, and PPTX; a three
      slide spot check shows the same text in both decks.
- [ ] Thirteen slides or fewer, five bullets or fewer per slide,
      headlines twelve words or fewer.
- [ ] Slide order matches the lead card answer; the ask is last.
- [ ] The handoff ends with 3 to 5 VC pushback items.
- [ ] No em dashes, no "enhance", and no mention of AI involvement
      anywhere in the generated files.
