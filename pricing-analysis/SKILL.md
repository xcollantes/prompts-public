---
name: pricing-analysis
description: Deep pricing research and comparison for a product category the user names, such as "vector stores", "NoSQL databases", "email APIs", "CDN providers", or any SaaS/infrastructure/tooling category. Identifies the top 4-6 options, interviews the user about their usage (volume, scale, traffic, seats), pulls current pricing from each vendor's official pricing page, estimates monthly cost for the user's situation, and recommends a pick. Use whenever the user asks "what are the top options for X and what do they cost", "compare pricing for X", "which X is cheapest for my use case", or names a category and asks about cost, pricing tiers, or free tiers, even if they only name one or two products.
---

# Pricing Analysis

Research current, real pricing for the top products in a category, model the user's expected monthly cost on each, and recommend one. The output lands in the chat conversation, not in a file, unless the user asks for a file.

## Why this skill exists

Pricing pages change constantly. Free tiers shrink, per-unit rates move, and billing models flip between per-seat, per-request, and per-GB. An answer from memory is stale by definition. Every number in the final comparison must come from a page fetched during this conversation. A wrong price in a cost comparison is worse than no price, because the user makes a vendor decision on it.

## Workflow

### Step 1: Identify the contenders

From the category the user names, list the top 4-6 products by adoption and mindshare. If the user names specific products, include all of them and fill the remaining slots with the market leaders they omitted. Run a quick web search ("best <category> 2026", "<category> comparison") to confirm the list is current; new entrants matter in fast-moving categories.

State the candidate list to the user in one line before the deep research begins, so a wrong list gets corrected early.

### Step 2: Interview the user about their situation

Ask before researching deeply, because the usage parameters determine which pricing dimensions matter. Use the AskUserQuestion tool when available; otherwise ask in plain text. Keep it to one round of 2-4 questions.

Derive the questions from the category's billing dimensions, not from a fixed script. Examples:

- Vector stores: number of vectors, dimensions, queries per month, managed vs self-hosted acceptable
- NoSQL databases: reads/writes per month, stored GB, regions, consistency needs
- Email APIs: emails per month, marketing vs transactional
- LLM APIs: tokens per month, latency sensitivity, model tier
- Generic SaaS: seats, plan features needed, annual vs monthly billing

Always also ask, or infer from context: rough stage (side project, startup, production at scale) and whether a free tier is a hard requirement. If the session is unattended or the user says "just pick reasonable defaults", state the assumed parameters explicitly at the top of the answer and proceed.

### Step 3: Research pricing, one product at a time

For each product, fetch the official pricing page (for example `vendor.com/pricing`) with WebFetch. Capture:

- Billing model (per-request, per-GB, per-seat, per-node, flat tiers, serverless vs dedicated)
- Free tier limits, exactly as stated
- The specific per-unit rates needed to price the user's parameters
- Minimums, overage rates, and required add-ons that change the real bill
- The URL fetched and the fact that the fetch happened today

Cloud providers (AWS, GCP, Azure) often bury rates in calculators or region tables; fetch the service's pricing documentation page and, if rates are region-dependent, price us-east-1 or equivalent and say so.

When products are independent, parallelize: spawn one research subagent per product via the Agent tool, each instructed to fetch the official pricing page and return the raw rates with URLs, and to report FETCH FAILED rather than substitute memory. Fall back to sequential WebFetch when subagents are unavailable.

### Step 4: The no-fabrication rule

This rule outranks completeness. If a pricing page cannot be fetched, or the fetch returns a page without the needed numbers:

1. Retry once, then try one alternate official source (docs pricing page, official calculator page).
2. If still unreachable, mark that product's row as **"pricing not verified"** in the comparison and say explicitly: "I could not reach <vendor>'s pricing page, so I am not quoting numbers for it."
3. Never fill the gap from training data, blog posts, or third-party comparison sites. Third-party sites may inform which products to include, never the numbers.
4. Do not silently drop the product; the user should see that it was attempted.

Partially verified data gets the same treatment at the line-item level: quote what the fetch showed, mark what it did not.

### Step 5: Model the cost and compare

Compute an estimated monthly cost for each product using the user's parameters. Do the arithmetic with the Bash tool (a short Python snippet) rather than in prose, because per-unit pricing math is easy to slip on. Round sensibly and show the formula inputs, so the user can rerun with different numbers.

Present in chat:

1. One comparison table: product, billing model, free tier, estimated monthly cost at the user's scale, standout limitation. Mark unverified rows.
2. Two or three sentences per product on what the price buys and where the pricing model bites (overage cliffs, minimums, egress).
3. A recommendation for the user's stated situation, with one primary pick and one alternate, and the condition under which the alternate wins (for example "below 1M vectors, X's free tier covers you; past that, Y is roughly half the cost").
4. A "Sources" list: each vendor's pricing URL with the fetch date.

If the user's parameters land inside a free tier for some products, say so plainly; "costs $0 until you hit N" is often the most useful finding.

### Step 6: Caveats to state every time

- Pricing verified on <today's date>; vendors change rates without notice.
- Enterprise and negotiated pricing is excluded unless the vendor publishes it.
- Estimates exclude taxes and assume the stated region/tier.

## Tone

Keep the answer dense and factual. No marketing language, no hedging beyond the verification caveats. The comparison table plus a short recommendation beats a long essay.
