---
name: uxr
description: "This skill should be used when the user wants page by page UX and UI recommendations for a frontend project, existing or not yet built, grounded in current usability research. It discovers the project's pages, audits each one against a cited evidence base plus a live research top-up, and writes a report ranking what to change, why the research says so, and how, in the project's own stack. Triggers on \"uxr\", \"ux review\", \"audit the ux\", \"page by page recommendations\", \"how should this page feel\", \"ux research for this app\"."
version: 1.0.0
author: Xavier Collantes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [UX, UI, Design, Accessibility, Frontend, Review, Research]
    related_skills: [web-design, plan]
prerequisites:
  commands: [python3]
---

# UXR

Audit a frontend page by page and write a report saying what to change,
what research says so, and how to do it in the stack the project
already uses.

## Overview

This skill changes no project code. It reads the project, reads the
research, and writes one Markdown report.

Two rules carry the whole skill:

- **Cite or cut.** Every finding carries `[Rn]`, a bundled reference,
  or `[Sn]`, a live source. A recommendation with no research behind
  it is an opinion, and opinions do not go in the report.
- **Concrete in the project's stack.** "Improve hierarchy" is not a
  recommendation. "Raise the h1 to `text-4xl`, drop the subtitle to
  `text-lg text-muted-foreground`, so the CTA is the third thing seen"
  is one.

Arguments are read out of the invocation text:

| Argument | Effect |
| --- | --- |
| none | Existing project, code-only audit, every page |
| a URL (`http...`) | Existing project plus the visual pass |
| `new` | New-project mode, discovery skipped |
| routes (`/login /signup`) | Audit only those routes |
| a path ending `.md` | Write the report there instead |

## When to Use

Use when the user wants to know how their pages should look and feel,
what is wrong with the ones they have, or what to build before they
build it.

| The user wants | Use instead |
| --- | --- |
| A page built, or restyled to match a brand | web-design |
| The recommendations applied to the code | plan, then implement |
| Formal design tokens as a file | web-design, design-md reference |

## Step 1: Discover the pages

```bash
python3 <skill-dir>/scripts/discover_pages.py --repo .
```

Exit 2, nothing found, or the argument `new` switches to new-project
mode at Step 2b.

Read the route list back in one line and confirm the scope before
reading anything else. More than 15 pages: ask which to prioritize
first. Auditing 40 routes nobody asked about wastes the whole run.

## Step 2a: Existing project, read the global layer first

Read, in this order: the root layout, the group layouts, the style
files the script listed (`globals.css`, the Tailwind or theme config,
`DESIGN.md`), then the shared shell components, nav, sidebar, button,
input, card.

Note the token names actually in use. Every later recommendation names
those tokens, not invented ones. Do not read individual pages yet.

## Step 2b: New project, interview

One AskUserQuestion call:

| Header | Question | Options |
| --- | --- | --- |
| Product | What is it? | Marketing site; SaaS app; E-commerce; Content or docs; Internal tool |
| Device | Primary device? | Desktop first; Phone first; Both equally |
| Audience | Who uses it? | Consumers; Business users; Developers; Internal staff |
| Brand | Constraints? | None; Have tokens or DESIGN.md; Have a reference site |

Then in chat: the page list. If they do not have one, propose the
default page set for that product type from `page-playbooks.md` and
read it back for confirmation.

## Step 3: Load the research

Read `references/research.md` and `references/page-playbooks.md`.

Then top up live. Budget 3 to 6 web searches and up to 2 fetches, with
the current year in every query:

- Always: "WCAG latest version \<year\>" and "Core Web Vitals
  thresholds \<year\>". These catch a move past 2.2 and any change to
  the INP threshold.
- One per page type present: "sign up form UX research \<year\>",
  "SaaS dashboard UX research \<year\>", "landing page conversion
  research \<year\>", "data table UX \<year\>".
- Prefer nngroup.com, baymard.com, w3.org, web.dev, lawsofux.com,
  smashingmagazine.com, growth.design, material.io, and
  developer.apple.com/design.

Capture publisher, year, URL, and access date at the moment of the
search, not afterwards from memory.

A live source that contradicts the bundled reference wins for this
report. Note it under "Reference drift" at the end so `research.md`
gets corrected later. If nothing credible surfaces, rely on the
bundled references and say so in the Scope line.

## Step 4: Visual pass, only when a URL was given

Load the Chrome tools in one ToolSearch call, get tab context, open a
new tab. Per route: navigate, screenshot at the default width, resize
to 390 wide, screenshot again.

Two screenshots per page, hard cap. More than 10 pages: screenshot the
top-level pages plus one representative of each page type.

Look for what the code cannot show: horizontal overflow, tap targets
under 24px, truncated text, sticky elements covering content, real
rendered contrast, visible layout shift.

A route that redirects to login is recorded as "not rendered, needs a
session" and audited from code instead. Never call it audited from the
login screenshot. If the browser tools are unavailable, skip the pass
and say so in Scope.

## Step 5: Audit page by page

For each route, read the page file and the components it renders.
Follow imports one level, and further only into the main content
component.

Pick the page type from `page-playbooks.md` and run its checks. Rank
every finding:

- **Blocker.** Prevents or excludes. The task cannot be completed, a
  WCAG AA criterion fails, or the page is broken at phone width.
- **Major.** Measurable friction with research behind it: extra steps,
  misread hierarchy, a missing loading, empty, or error state.
- **Minor.** Polish and consistency. Five per page is the cap; the
  rest are cut.

Each finding carries four parts: what was observed, naming the file and
component; the research, one line plus `[Rn]` or `[Sn]`; the change,
concrete and in the project's stack; the effort, S for classes or copy
under an hour, M for a component, L for a flow or a layout.

End every page with **Keep**, one or two lines on what already works,
so an implementer does not break it while fixing something else.

## Step 6: Write the site-wide section

Typography, scale, body size, measure. Color and contrast, the pairs
actually used, checked against 4.5:1. Spacing and layout. Navigation.
Responsive. Accessibility summary. Loading, empty, and error states.
Motion. Performance signals, but only what is visible in the code or
the screenshots: unsized images, layout shift, fonts without
`display: swap`.

Only what repeats across pages goes here. A problem on one page stays
on that page.

## Step 7: Write the report

Default path `docs/uxr/<YYYY-MM-DD>.md`; create the folder. If the file
already exists, ask before overwriting it.

```
# UX review: <project>, <date>

Scope: <N> pages, <framework>, <code only | code and rendered at <url>>.
Research: <n> bundled references, <m> live sources (<year>).

## Top 5
1. **<Finding>.** <route>. <Why it matters, one sentence> [R3]. Effort: S.

## Site-wide
### Typography
...

## Pages
### / (Landing)
Visitor goal: <one line>
Findings:
- **Blocker.** <what> (`app/(marketing)/page.tsx`, `Hero`). Research: <one line> [R7]. Change: <concrete>. Effort: S.
- **Major.** ...
Keep: <what already works>

### /login (Sign in)
...

## Sources
[R1] Nielsen Norman Group, 10 Usability Heuristics, 1994, updated 2024, <url>
[S1] <publisher>, <year>, <url>, accessed <date>

## Reference drift
<only when a live source contradicted research.md; otherwise omit>
```

New-project mode uses the same shape with "Findings" replaced by
"Recommended structure": the above-the-fold order, the primary action,
the secondary content, the states (empty, loading, error), the phone
layout, and the copy tone. Add a "Starting tokens" section with a type
scale, a spacing scale, and color roles with their contrast pairs, then
point at web-design for the building.

## Step 8: Hand off

Print the Top 5 in chat, one line each, then the report path. At most
two lines after that: how to apply it, which is plan then implement, or
naming the routes to start with.

Say again that this skill changed no project code.

## Rules

- **Cite or cut.** `[Rn]` or `[Sn]` on every finding, resolvable in
  Sources.
- **No invented outcomes.** A research result can be quoted with its
  citation. A prediction, "this will lift conversion 20%", cannot.
- **No brand restyling.** The fonts and the palette are the project's
  own unless they fail research on contrast, legibility, or body size.
- **Native or existing before new.** Prefer `<dialog>`,
  `<input type="date">`, and the project's own `components/ui/*` over a
  new dependency.
- **Blockers, then Majors, then Minors** on every page. The Top 5 is
  ranked by impact across the whole site, not by page order.
- **One-page problems stay on the page.** Only repeats go site-wide.
- No em dashes, no "enhanc-" words in any form, and no mention of AI
  involvement anywhere in the report.

## Scripts

### `scripts/discover_pages.py`, project to route list

```bash
python3 scripts/discover_pages.py --repo .
python3 scripts/discover_pages.py --self-test
```

Pure stdlib. Walks the repo, skipping `node_modules`, `.next`, `dist`,
`build`, `out`, `coverage`, and `.git`, and prints JSON: the frameworks
found, every page with its route and layout chain, the style files, and
the components directory.

Detects `next-app`, `next-pages`, `nuxt`, `sveltekit`, `astro`, and
plain `html` as a last resort. Route groups are dropped, parallel and
intercepting routes are skipped, `[id]` becomes `:id`, `[...slug]`
becomes `*slug`, and `[[...slug]]` becomes `*slug?`.

Remix and React Router file routes are not supported in v1. The script
says so on stderr when it sees `app/routes/` and nothing else matched;
list those pages by hand.

Exit codes: `0` pages found, `1` bad path, `2` nothing found.

## Common Pitfalls

- **An uncited finding.** The unforgivable one. Without `[Rn]` or
  `[Sn]` it is taste, and the report stops being worth reading.
- **A vague change.** "Improve the hierarchy" tells an implementer
  nothing. Name the class, the component, or the element.
- **Reading pages before the global layer.** Do Step 2a first, or every
  recommendation names token values the project does not have.
- **Auditing the brand instead of the experience.** The colors are
  theirs. Only raise them when they fail contrast or legibility.
- **Recommending a library for a native element.** A date picker
  dependency where `<input type="date">` works is a finding against the
  report, not in it.
- **Listing every nit.** Minors are capped at five per page. The rest
  are cut, not squeezed in.
- **Screenshotting a login redirect and calling the page audited.**
  Mark it "not rendered, needs a session" and read the code.
- **Overwriting yesterday's report silently.** If the file exists, ask.
- **A prediction dressed as research.** Percentages nobody measured on
  this project do not go in.

## Verification Checklist

- [ ] Every finding carries `[Rn]` or `[Sn]`, and every label resolves
      in the Sources section.
- [ ] Every finding names a file and a component, in existing mode.
- [ ] Every change names a class, a component, or an element.
- [ ] The Top 5 has five entries, ranked by impact across the site.
- [ ] Every page section ends with a Keep line.
- [ ] Findings on each page run Blockers, then Majors, then Minors,
      with five Minors at most.
- [ ] The Scope line states code only or rendered, and names the page
      count and the framework.
- [ ] The report path is printed in chat with the Top 5.
- [ ] No em dashes, no "enhanc-" words, and no mention of AI
      involvement anywhere in the report.
