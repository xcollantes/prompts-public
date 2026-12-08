# HTML Deck Design: The Recipe for the Browser Deck

Detail behind SKILL.md. Read this at Step 7, immediately before
authoring `pitch-deck.html`.

This is a recipe, not a template. **Author the deck bespoke for each
business; never paste a canned deck and swap the words.** The JSON
decides the content, this file decides the mechanics and the floors,
and the design details in between (type scale nuances, spacing, how a
particular table breathes) are judgment applied per deck.

## Required behaviors

- **One self-contained file, zero network requests.** No CDN scripts,
  no webfonts, no external images. System font stack:
  `-apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`.
- **Keyboard navigation**: ArrowRight and Space advance, ArrowLeft
  goes back, Home and End jump to the first and last slide.
- **URL hash sync**: slide 7 is `#7`, so a specific slide can be
  deep-linked, and reload stays in place.
- **Slide counter**: "7 / 12" fixed in a corner.
- **Print is the PDF exporter.** With the print CSS below, Cmd+P
  produces one clean 16:9 page per slide. Say so in the handoff.

## The load-bearing skeleton

Keep these mechanics; restyle everything else per deck. One
`<section class="slide">` per JSON slide, in JSON order.

```html
<style>
  :root { --accent: #0F62FE; --ink: #1a1a1a; --muted: #6b6b6b; }
  * { margin: 0; box-sizing: border-box; }
  body { font-family: -apple-system, "Segoe UI", Roboto, Helvetica,
         Arial, sans-serif; color: var(--ink); background: #fff; }
  .slide { display: none; width: 100vw; height: 100vh;
           padding: 6vh 7vw; flex-direction: column; }
  .slide.active { display: flex; }
  @media print {
    @page { size: 11in 6.19in; margin: 0; }
    .slide { display: flex; width: 11in; height: 6.19in;
             page-break-after: always; }
    #counter { display: none; }
  }
</style>
<script>
  const slides = [...document.querySelectorAll(".slide")];
  let at = Math.min(slides.length,
                    Math.max(1, parseInt(location.hash.slice(1)) || 1));
  function show(n) {
    at = Math.min(slides.length, Math.max(1, n));
    slides.forEach((s, k) => s.classList.toggle("active", k === at - 1));
    location.hash = at;
    document.getElementById("counter").textContent =
      at + " / " + slides.length;
  }
  addEventListener("keydown", (e) => {
    if (["ArrowRight", " ", "PageDown"].includes(e.key)) show(at + 1);
    if (["ArrowLeft", "PageUp"].includes(e.key)) show(at - 1);
    if (e.key === "Home") show(1);
    if (e.key === "End") show(slides.length);
  });
  addEventListener("hashchange", () =>
    show(parseInt(location.hash.slice(1)) || 1));
  show(at);
</script>
```

Set `--accent` from `meta.accent_color`. Speaker notes go on the
section as `data-notes="..."`; they render nowhere, and that is fine,
the pptx carries them visibly. `meta.footer` appears as a small muted
line on every slide except the title, matching the pptx; injecting it
with a few lines of JS at load keeps the markup lean and prints
correctly, since the injected divs live inside each section.

## Per-type layout recipes

Mirror the pptx renderer's semantics so the two decks read as
siblings:

- **title**: accent bar down the left edge, company name at about
  9vh font size, tagline in muted gray beneath, presenter, contact,
  and date in a small line near the bottom.
- **statement**: kicker centered if present, headline centered
  vertically and horizontally at 6 to 7vh, subtext in muted gray,
  attribution smaller still.
- **bullets**: kicker as an accent-colored uppercase eyebrow, then
  the headline, then bullets with the `lead` in bold followed by the
  text. When `visual` exists, bullets take the left half and the
  right half is the placeholder panel.
- **metrics**: a flex row of tiles, light gray background, `value`
  huge in the accent color, `label` in ink, `sublabel` small in
  muted gray. The sublabel is the citation; never drop it.
- **table**: header row with accent background and white bold text;
  `highlight_col` or `highlight_row` washed with a light accent tint;
  `caption` in small muted text under the table.
- **team**: two or three column grid; name bold, role in accent,
  credential in muted gray. Advisors as one small line at the bottom.
- **ask**: `amount` is the biggest text in the whole deck, accent
  colored and centered; `instrument` under it in muted gray; bullets
  below; contact bold at the bottom.
- **visual placeholder**: a panel with a 2px dashed muted border,
  light gray background, and the caption centered, so the founder
  knows exactly what screenshot to drop in later.

## Design floors

These are floors, not targets. Break none of them.

- Body text at least 24px at 1280px viewport width. Headlines 40px
  or larger. If content does not fit, the slide has too much content;
  cut words, never font size.
- Headline 12 words or fewer, 5 bullets or fewer, one idea per slide.
- Generous whitespace. A slide that looks empty at first glance is
  usually right.
- Contrast at WCAG AA: ink on white everywhere; the accent color on
  white only at large sizes; never muted gray for load-bearing
  numbers.
- No animations, no transitions, no slide builds. A pitch deck that
  moves is a pitch deck that stalls on someone else's laptop.

## Parity checklist, before calling Step 7 done

- Slide count equals the JSON slide count, in the same order.
- Every JSON field on every slide appears in the HTML: kickers,
  sublabels, captions, attributions, advisors, contact. No content
  the JSON does not have.
- `#7` deep-links, arrows navigate, counter updates.
- Print preview shows exactly one page per slide, none blank.
