# Deck Content Schema: The Contract Both Decks Are Built From

Detail behind SKILL.md. Read this at Step 6, before writing
`deck-content.json`, and again when a `--validate-only` error message
is unclear.

`deck-content.json` is the single source of truth. The HTML deck is
authored from it one to one, and `scripts/generate_pptx.py` renders it
mechanically. Content changes happen in this file only, and both decks
are regenerated. The script's validator is the enforcer for both
formats: run it before either deck exists.

```bash
python3 <skill-dir>/scripts/generate_pptx.py deck-content.json --validate-only
```

Validation is strict on structure: missing required fields, wrong
types, unknown slide types, and unknown field names are errors that
name the slide index, type, and field. Length overruns are not errors;
the renderer clamps them with a stderr warning, per the limits below.

## Top level

```json
{ "meta": { ... }, "slides": [ ... ] }
```

## meta

| Field        | Required | Notes                                        |
| ------------ | -------- | -------------------------------------------- |
| company      | yes      | Company name, used on the title slide.       |
| tagline      | yes      | The one-liner. 12 words or fewer.            |
| author       | no       | Presenter name.                              |
| contact      | no       | Email shown on title and ask slides.         |
| date         | no       | Freeform, "2026-07" style.                   |
| accent_color | no       | Hex "#RRGGBB". Default "#0F62FE".            |
| footer       | no       | Short line for slide footers.                |

## Fields allowed on every slide

| Field  | Notes                                                        |
| ------ | ------------------------------------------------------------ |
| type   | Required. One of the seven types below.                      |
| kicker | Eyebrow label naming the section: "PROBLEM", "MARKET".       |
| notes  | Speaker notes. PPTX notes pane; HTML data attribute.         |

## The seven slide types

Any other field on a slide is an error. Strictness is the point: a
typo like "bullet" for "bullets" must fail loudly, not vanish.

### `title`

Cover slide, rendered from `meta`. Optional field: `presenter`
(overrides `meta.author`).

### `statement`

One big centered line. For company purpose, why now, and closers.

| Field       | Required | Limit                 |
| ----------- | -------- | --------------------- |
| headline    | yes      | 12 words or fewer.    |
| subtext     | no       | One sentence.         |
| attribution | no       | For quoted statements. |

### `bullets`

Headline plus a short list. For problem, solution, GTM, product.

| Field    | Required | Limit                                        |
| -------- | -------- | -------------------------------------------- |
| headline | yes      | States the takeaway, not a label.            |
| bullets  | yes      | 1 to 5 objects: {text, lead?}. `lead` is a   |
|          |          | short bold opener for the bullet.            |
| visual   | no       | Caption for a placeholder panel where a real |
|          |          | screenshot or chart goes later.              |

### `metrics`

A row of big-number stat tiles. For market size, traction, unit
economics.

| Field    | Required | Limit                                        |
| -------- | -------- | -------------------------------------------- |
| headline | yes      |                                              |
| metrics  | yes      | 2 to 4 objects: {value, label, sublabel?}.   |
|          |          | `sublabel` carries the compressed source,    |
|          |          | "Statista 2026", or "(founder estimate)".    |

### `table`

A styled table. One type covers the competition matrix, a financial
snapshot, and use of funds.

| Field         | Required | Limit                                  |
| ------------- | -------- | -------------------------------------- |
| headline      | yes      |                                        |
| columns       | yes      | 1 to 6 strings.                        |
| rows          | yes      | 1 to 8 rows; every row exactly as long |
|               |          | as `columns`.                          |
| highlight_col | no       | 0-based index of the column to tint,   |
|               |          | usually the company's own column.      |
| highlight_row | no       | 0-based row index to tint.             |
| caption       | no       | Source line under the table.           |

### `team`

| Field    | Required | Limit                                        |
| -------- | -------- | -------------------------------------------- |
| headline | yes      |                                              |
| members  | yes      | 1 to 6 objects: {name, role, credential}.    |
|          |          | Credentials are specific: "built pricing at  |
|          |          | Instacart", never "experienced operator".    |
| advisors | no       | Objects: {name, note}.                       |

### `ask`

Always the last slide.

| Field      | Required | Limit                                      |
| ---------- | -------- | ------------------------------------------ |
| amount     | yes      | "$1.5M" style, rendered oversized.         |
| bullets    | yes      | 1 to 5 objects: {text, lead?}. Use of      |
|            |          | funds or milestones.                       |
| headline   | no       | Default "The ask".                         |
| instrument | no       | "Post-money SAFE, $10M cap".               |
| contact    | no       | Overrides `meta.contact`.                  |

## Ordering

Slide order comes from the sequencing table in
`references/winning-decks.md`, keyed to the interview's lead card
answer. The ask is always last. 13 slides is the cap; the validator
warns past it.

## Sample deck: Perchpoint (fictional)

A complete, valid deck for a made-up company, using every slide type.
Use it as the shape reference and as the test fixture. Every number in
it is invented; in a real deck each figure carries a real compressed
source in `sublabel` or `caption`, and the full citation lives in the
business plan's Sources table.

```json
{
  "meta": {
    "company": "Perchpoint",
    "tagline": "Maintenance ops for small property managers",
    "author": "Maria Vega",
    "contact": "maria@perchpoint.example",
    "date": "2026-07",
    "accent_color": "#0F62FE",
    "footer": "Perchpoint. Confidential."
  },
  "slides": [
    { "type": "title" },
    {
      "type": "statement",
      "headline": "Every repair handled before the tenant calls twice.",
      "subtext": "Perchpoint runs maintenance for property managers with 10 to 500 units.",
      "notes": "One sentence, then pause. The room should get the company before slide 3."
    },
    {
      "type": "bullets",
      "kicker": "PROBLEM",
      "headline": "Small property managers drown in repair chaos",
      "bullets": [
        { "lead": "Three inboxes.", "text": "Requests arrive by phone, text, and email, and none of them talk." },
        { "lead": "No leverage.", "text": "A 90-unit manager fields the same vendor calls as a 9,000-unit firm, without the staff." },
        { "lead": "Churn follows.", "text": "Slow repairs are the top reason owners switch managers (founder estimate)." }
      ]
    },
    {
      "type": "bullets",
      "kicker": "SOLUTION",
      "headline": "One inbox that triages, dispatches, and follows up",
      "bullets": [
        { "lead": "Capture.", "text": "Every request lands in one queue, whatever channel it came from." },
        { "lead": "Dispatch.", "text": "Vendors matched and booked from the manager's own list in two taps." },
        { "lead": "Close the loop.", "text": "Tenants get status updates automatically; managers get a paper trail." }
      ]
    },
    {
      "type": "statement",
      "kicker": "WHY NOW",
      "headline": "The vendor side just went digital",
      "subtext": "Trade contractors adopted scheduling software in the last three years; their calendars are finally reachable by API."
    },
    {
      "type": "metrics",
      "kicker": "MARKET",
      "headline": "A $2.1B wedge in a $8.8B market",
      "metrics": [
        { "value": "$8.8B", "label": "US property management software (TAM)", "sublabel": "Example Research 2026 (sample figure)" },
        { "value": "$2.1B", "label": "Managers with 10 to 500 units (SAM)", "sublabel": "derived, filters in plan" },
        { "value": "$105M", "label": "Obtainable in 5 years (SOM)", "sublabel": "bottom-up, plan section 5" }
      ]
    },
    {
      "type": "bullets",
      "kicker": "PRODUCT",
      "headline": "Feels like magic on day one",
      "bullets": [
        { "lead": "15-minute setup.", "text": "Forward the maintenance inbox and go; no migration project." },
        { "lead": "Works with their vendors.", "text": "No marketplace to join; Perchpoint coordinates the people they already trust." }
      ],
      "visual": "Screenshot: the triage queue with three requests auto-classified",
      "notes": "Demo beat: open the queue live if wifi allows. This slide carries the read."
    },
    {
      "type": "table",
      "kicker": "COMPETITION",
      "headline": "Built for the segment the suites skip",
      "columns": ["", "Perchpoint", "Legacy suites", "Spreadsheets + email"],
      "rows": [
        ["Setup time", "15 minutes", "6-week onboarding", "none"],
        ["Price per month", "$200", "$1,200+", "$0"],
        ["Maintenance-first", "yes", "module bolted on", "no"],
        ["Vendor coordination", "automatic", "manual", "manual"]
      ],
      "highlight_col": 1,
      "caption": "Pricing from public rate cards, sample data"
    },
    {
      "type": "metrics",
      "kicker": "BUSINESS MODEL",
      "headline": "SMB SaaS with payback in under 6 months",
      "metrics": [
        { "value": "$2,400", "label": "ACV at $200/mo", "sublabel": "current pricing" },
        { "value": "82%", "label": "Gross margin", "sublabel": "(founder estimate)" },
        { "value": "6.6x", "label": "LTV to CAC", "sublabel": "derived, plan section 9" }
      ]
    },
    {
      "type": "metrics",
      "kicker": "TRACTION",
      "headline": "42 buildings in 4 months, all word of mouth",
      "metrics": [
        { "value": "42", "label": "Buildings live", "sublabel": "as of 2026-07" },
        { "value": "$8.4K", "label": "MRR", "sublabel": "as of 2026-07" },
        { "value": "22%", "label": "MoM growth, last 3 months", "sublabel": "internal dashboard" }
      ]
    },
    {
      "type": "team",
      "kicker": "TEAM",
      "headline": "A property manager and the engineer she hired",
      "members": [
        { "name": "Maria Vega", "role": "CEO", "credential": "Managed 900 units across 3 firms for 11 years" },
        { "name": "Sam Okafor", "role": "CTO", "credential": "Built dispatch systems at a last-mile logistics startup" }
      ],
      "advisors": [
        { "name": "R. Chen", "note": "Former COO, national property management franchise" }
      ]
    },
    {
      "type": "ask",
      "amount": "$1.5M",
      "instrument": "Post-money SAFE, $10M cap",
      "headline": "18 months to $50K MRR",
      "bullets": [
        { "lead": "60% product.", "text": "Two engineers and a designer to ship vendor scheduling." },
        { "lead": "30% go-to-market.", "text": "First two sales hires and channel tests." },
        { "lead": "10% buffer.", "text": "Keeps runway at 18 months at planned burn." }
      ],
      "contact": "maria@perchpoint.example"
    }
  ]
}
```

12 slides, classic order, ask last. When building a real deck, this
sample is the shape to match, never content to reuse.
