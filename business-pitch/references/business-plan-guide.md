# Business Plan Guide: Skeleton, Sizing Method, and Citation Rules

Detail behind SKILL.md. Read this before Step 3, because the research
targets fall out of the skeleton, and again at Step 5 when writing
`business-plan.md`.

The plan is the reference document behind the deck. The deck makes the
claim; the plan holds the receipts. Anything asserted on a slide must
be traceable to a section here, with the same numbers.

## The skeleton

Write `business-plan.md` with exactly these sections, in this order.
Replace every `{{PLACEHOLDER}}`. Delete a section only when SKILL.md
says it is optional for the stage; never add sections.

```markdown
# {{COMPANY}}: Business Plan

Prepared {{DATE}}. Raising {{AMOUNT}} on {{INSTRUMENT_SUMMARY}}.

## Executive Summary

{{ONE_PARAGRAPH_THESIS}}

- Problem: {{ONE_LINE}}
- Solution: {{ONE_LINE}}
- Market: {{SOM_LINE_WITH_TAG}}
- Traction: {{ONE_LINE_OR_STAGE}}
- Team: {{ONE_LINE}}
- The ask: {{AMOUNT_AND_TOP_USE}}

## Problem

{{WHO_HURTS_AND_HOW_THEY_COPE_TODAY}}

## Solution and Product

{{WHAT_IT_IS_AND_WHY_IT_KILLS_THE_PAIN}}

{{PRODUCT_STATE_TODAY_AND_NEXT_TWO_QUARTERS}}

## Why Now

{{THE_SHIFT_THAT_MAKES_THIS_POSSIBLE_WITH_EVIDENCE}}

## Market

Top-down:

| Layer | Definition | Value | Basis |
| ----- | ---------- | ----- | ----- |
| TAM   | {{DEF}}    | {{V}} | {{SOURCE_TAG}} |
| SAM   | {{DEF}}    | {{V}} | TAM x {{FILTERS_WITH_PCTS}} |
| SOM   | {{DEF}}    | {{V}} | SAM x {{CAPTURE_RATE_JUSTIFICATION}} |

Bottom-up: {{REACHABLE_CUSTOMERS}} x {{ANNUAL_SPEND}} =
{{BOTTOM_UP_SOM}}. {{RECONCILIATION_SENTENCE}}

## Ideal Customer Profile

{{FIRMOGRAPHICS_OR_DEMOGRAPHICS}}

{{JOBS_TO_BE_DONE_AND_BUYING_TRIGGER}}

Persona: {{NAMED_PERSONA_VIGNETTE}}

## Competition

| Competitor | Positioning | Price | {{DIFFERENTIATOR_1}} | {{DIFFERENTIATOR_2}} |
| ---------- | ----------- | ----- | -------------------- | -------------------- |
{{ROWS_INCLUDING_STATUS_QUO_ROW}}

Moat: {{WHY_THE_ADVANTAGE_COMPOUNDS}}

## Go-to-Market

Path to the first 100 customers: {{CONCRETE_PATH}}

| Channel | Motion | CAC hypothesis | Basis |
| ------- | ------ | -------------- | ----- |
{{CHANNEL_ROWS_RANKED}}

## Business Model and Unit Economics

{{WHO_PAYS_WHAT_AND_HOW_PRICED}}

| Metric | Value | Basis |
| ------ | ----- | ----- |
| ACV or ARPU        | {{V}} | {{TAG}} |
| Gross margin       | {{V}} | {{TAG}} |
| CAC (blended)      | {{V}} | {{TAG}} |
| LTV                | {{V}} | derived, formula shown below |
| LTV:CAC            | {{V}} | derived |
| CAC payback months | {{V}} | derived |

LTV = {{ACV}} x {{GROSS_MARGIN}} x {{EXPECTED_LIFETIME_YEARS}} =
{{LTV}}.

## Traction

{{METRICS_TO_DATE_OR_HONEST_PRE_LAUNCH_EVIDENCE}}

## Team

{{FOUNDER_BULLETS_WITH_SPECIFIC_CREDENTIALS}}

{{UNFAIR_ADVANTAGE_PARAGRAPH}}

## Financial Projections

| Year | Customers | Revenue | Gross profit | Opex | EBITDA | Headcount |
| ---- | --------- | ------- | ------------ | ---- | ------ | --------- |
{{THREE_ROWS}}

First 12 months burn: {{MONTHLY_BURN}} average, {{TOTAL_YEAR_ONE}}.
This raise funds {{RUNWAY_MONTHS}} months of runway.

{{KEY_DRIVER_SENTENCES}}

## The Ask and Use of Funds

Raising {{AMOUNT}} as {{INSTRUMENT_DETAIL}}.

| Use | Share | What it buys by month {{M}} |
| --- | ----- | --------------------------- |
{{USE_ROWS}}

Milestones this round reaches: {{MILESTONES}}

## Equity and Cap Table

{{TABLES_AND_MATH_PER_CAP_TABLE_REFERENCE}}

## Assumptions

| # | Assumption | Value | Sensitivity |
| - | ---------- | ----- | ----------- |
{{ASSUMPTION_ROWS}}

## Sources

| ID | Publisher | Title | Year | URL | Accessed |
| -- | --------- | ----- | ---- | --- | -------- |
{{SOURCE_ROWS}}
```

## Market sizing method

**Show top-down and bottom-up, always both.** Top-down proves the
ceiling exists. Bottom-up proves the founder knows how to count. VCs
trust the second more, and the pair keeps each other honest.

Top-down:

1. TAM is a cited figure from research, never computed by you. It
   carries an `[Sn]` tag or it does not appear.
2. SAM = TAM x named filters. Every filter is a percentage with a
   stated reason: geography, segment, price tier. "US only (about 30%
   of global spend [S2])" is a filter; "roughly half" is not.
3. SOM = SAM x a capture rate the go-to-market can defend. Tie it to
   GTM capacity: sales hires, channel throughput, a realistic share of
   the niche within 3 to 5 years.

Bottom-up:

1. Count reachable customers: businesses or people matching the ICP
   that the planned channels can actually reach.
2. Multiply by realistic annual spend, from the pricing answer.
3. Bottom-up SOM = customers the GTM can win x ACV.

**If top-down SOM and bottom-up SOM diverge by more than about 5x, say
so in the plan and state which one to believe and why.** Silent
divergence is the thing diligence catches first.

## Unit economics formulas

Show the arithmetic in the plan, not just results. Numbers without
visible math read as decoration.

- LTV = ACV x gross margin x expected customer lifetime in years.
  Equivalent form when churn is known: (ACV x gross margin) / annual
  churn rate.
- LTV:CAC of 3 or better is the benchmark investors quote. Below 3,
  address it head-on in the plan; do not hide it.
- CAC payback months = CAC / (monthly gross profit per customer).
  Under 12 months is strong for SMB, under 18 acceptable for
  mid-market.

Every input is tagged: measured numbers cite traction, guesses carry
`(founder estimate)` or `(assumption)`.

## Financial projection method

Three annual rows, driven from the bottom:

1. Customers(t): start from current customers, grow by GTM capacity
   and the growth assumption. New customers cannot exceed what the
   channel plan and headcount can deliver.
2. Revenue = customers x ACV. COGS from the margin driver answer,
   giving gross profit.
3. Opex = headcount plan (salaries dominate at seed) plus marketing
   spend (CAC x new customers) plus about 15% overhead
   `(assumption)`.
4. EBITDA = gross profit minus opex. Negative is normal at seed; the
   line to defend is the burn trajectory, not profitability.
5. Headcount row, so the opex line is checkable.

Also state the first 12 months of burn and the runway this raise buys
at that burn.

**Sanity checks before the table ships:** year 3 revenue must sit
inside SOM, or one of the two is wrong. Marketing spend implied by new
customers x CAC must fit inside opex. Revenue per employee in year 3
should not exceed roughly $400K at seed stage without a stated reason.

## Citation rules

Exactly three tags exist. Every number in the plan and every number on
a slide carries one:

| Tag                  | Meaning                                        |
| -------------------- | ---------------------------------------------- |
| `[Sn]`               | Cited: resolved in the Sources table.          |
| `(founder estimate)` | Supplied by the founder, unverified.           |
| `(assumption)`       | A modeling input chosen here, listed in the    |
|                      | Assumptions table with its sensitivity.        |

**A bare number is a bug.** If a figure has no tag, it does not ship.

Sources table columns: ID, Publisher, Title, Year, URL, Accessed
(today's date). Capture publisher, year, and URL at the moment of
research, not retroactively. Paywalled reports are cited from their
free abstract or press release as `Publisher, Year (press summary)`.

On slides, compress the citation into the `sublabel` or `caption`
field: "Grand View 2025", "Statista 2026". The full reference lives in
the plan's Sources table.
