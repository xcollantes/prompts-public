# Page playbooks

One playbook per page type. Pick the type, run its checks, cite the
`[Rn]` the check comes from. Labels resolve in `research.md`.

Checks are the floor, not the ceiling. A page can fail something no
playbook lists; write that finding too, with its own citation.

## Landing or marketing

**Goal:** decide in one screen whether this product is for me.

- First screen names the outcome and carries one primary action [R74].
- The primary action is visually the loudest thing on the page [R18].
- Competing calls to action are removed or demoted to secondary [R76].
- The first screen promises that more is below, so people scroll [R75].
- Headings are front-loaded and the page survives heading-only
  reading [R70], [R71].
- Social proof sits near the action it supports, not in a footer.
- Hero images and fonts do not shift the layout as they load [R34].

**Most common failure:** three equally weighted buttons above the fold,
so nothing is primary.

## Pricing

**Goal:** find my plan and know what it costs.

- Plan count stays small; more tiers means slower choice [R12].
- One plan is marked as the default so the eye has a starting
  point [R18].
- Feature rows are grouped, not a flat list of thirty [R14].
- The comparison table freezes its header when it exceeds a
  screen [R84].
- Price, billing period, and what happens after a trial are all on the
  page, not in a tooltip [R6].
- At phone width the table reflows rather than scrolling
  sideways [R24].

**Most common failure:** a wide comparison table that scrolls in two
directions on a phone.

## Sign in

**Goal:** get in, fast, on the first try.

- Paste works and password managers can fill both fields [R77], [R46].
- Nothing in the path is a puzzle, a transcription, or a memorized
  code without an alternative [R30].
- A reveal toggle is available on the password field [R79].
- Errors land next to the field and say how to fix it [R43], [R44].
- The form does not clear itself on a failed attempt [R6].
- The link to sign up is present but clearly secondary [R18].
- Focus is visible on every field and button [R26].

**Most common failure:** a masked password field that blocks paste,
which fails AA on its own.

## Sign up

**Goal:** start using the thing with the least possible commitment.

- Field count is the minimum the first step actually needs [R76].
- Nothing already given earlier in the flow is asked again [R78].
- Password rules are stated before the user types [R79].
- Validation fires on blur, not per keystroke [R42].
- One column, labels above the fields [R39], [R40].
- Optional fields are marked optional when most are required [R6].
- The primary button names the outcome, not "Submit" [R72].

**Most common failure:** rules revealed only by the error message after
a rejected password.

## Reset password

**Goal:** get back in without a support ticket.

- The page states what happens next and where the mail will arrive [R1].
- The same message shows whether or not the address exists, and says
  so plainly, so it does not read as a silent failure [R1].
- The new-password screen states the rules and allows paste [R77].
- A way back to sign in is on the page [R3].

**Most common failure:** a submit that changes nothing on screen, so
the user submits again.

## Dashboard or home

**Goal:** see whether anything needs me right now.

- The most important number is in the first screen, top left [R71].
- Top-level metrics stay few, and are chunked into groups [R81].
- Every metric carries a comparison or a trend, so it answers "so
  what" [R80].
- Quantities use length or position, not donuts and gauges [R80].
- The first-run state teaches rather than showing zeros [R62], [R94].
- Loading uses a skeleton of the real layout, not a page spinner [R38].
- Density does not excuse missing status or recovery [R82].

**Most common failure:** five cards of raw counts with no baseline, so
none of them mean anything.

## List or index

**Goal:** find the one I want, or see what is there.

- The primary column comes first and is the widest [R83].
- The whole row is the click target [R87].
- Filter and sort state is visible without opening a menu [R1].
- Header row sticks once the list passes one screen [R84].
- Bulk actions appear on selection, not permanently [R8].
- Empty results explain why and offer a way back to all results [R62].
- Dense rows get light borders or striping, not a bare grid [R86].

**Most common failure:** filters applied silently, so an empty list
reads as missing data.

## Detail

**Goal:** understand this one object and act on it.

- The title and the primary action are both in the first screen [R74].
- Related fields are grouped by proximity or a container, not a flat
  stack [R54], [R55].
- The destructive action is separated from the benign ones [R66].
- Destructive actions offer undo, or confirm when undo is impossible
  [R65], [R64].
- A way back up the hierarchy is present [R60], [R3].
- Long content keeps a 45 to 75 character measure [R47].

**Most common failure:** Delete sitting next to Save in the same
button row.

## Form or wizard

**Goal:** finish the task without losing work.

- One column, labels above, placeholders never used as labels [R39],
  [R40], [R41].
- Validation on blur, message beside the field, says how to fix
  [R42], [R43], [R44].
- Under five options uses radios, not a dropdown [R45].
- `autocomplete` and `inputmode` are correct on every field [R46].
- Nothing is asked twice across steps [R78].
- Progress is visible in a multi-step flow [R20], [R95].
- On a phone the primary action is reachable without a stretch [R57].
- Submission gives feedback inside 400ms, even if the work is not done
  [R15].

**Most common failure:** a failed submit that clears the form.

## Editor

**Goal:** write or build without fearing loss.

- Autosave is visible: a saved state, a timestamp, something [R88].
- Undo exists and covers the destructive operations [R89].
- Leaving with unsaved changes is guarded [R5].
- Shortcuts are printed next to the commands they run [R90].
- Generated or assisted output arrives as an editable draft, visually
  distinct, never applied on its own [R93].
- Long generations stream and can be interrupted [R91], [R92].
- Toolbars do not obscure the focused element [R27].

**Most common failure:** a silent autosave, so the user copies their
work out into another app.

## Settings or account

**Goal:** change one thing and know it took.

- Settings are grouped by subject, with headings [R14], [R54].
- Each change confirms visibly, whether saved on change or on
  submit [R1].
- The save model is consistent across the whole page; do not mix
  autosave and an explicit save button [R4].
- Destructive account actions are separated and gated [R66], [R64].
- Labels use the user's words, not the database column names [R2].

**Most common failure:** some fields save on change and some need a
button, with no way to tell which is which.

## Legal, privacy, terms

**Goal:** find one clause, or confirm the page exists.

- Measure stays in the 45 to 75 character band [R47].
- Body text survives line height 1.5 [R49], [R25].
- Headings are real headings, so the page can be scanned in
  layer-cake [R70].
- Last-updated date is at the top.
- The page keeps the site shell and a way back [R3].

**Most common failure:** full-width body text at 140 characters a line.

## Empty, error, and 404

**Goal:** find out what happened and get back to work.

- The page keeps the navigation shell and offers a way forward [R3].
- The message says what happened in plain language, without blame
  [R63], [R44].
- An empty state carries the action that fills it [R62].
- The first-run empty state teaches the feature [R94].
- Error text is not the only signal; do not rely on red alone [R23].

**Most common failure:** a bare "Something went wrong" with no next
step.

## Checkout

**Goal:** pay and leave, with no surprises.

- Total cost, including shipping and tax, appears before the last
  step [R5].
- One column, labels above, correct `autocomplete` on every address
  and card field [R39], [R40], [R46].
- Nothing entered earlier is asked again [R78].
- Errors keep the entered data and land beside the failing field
  [R43].
- Progress through the steps is visible [R20].
- The pay button names the amount, not "Continue" [R72].
- On a phone the pay action stays reachable [R57].

**Most common failure:** a shipping cost revealed on the final step.

## Default page sets for new-project mode

Propose the set for the product type, read it back, then adjust to
what the user actually wants.

**Marketing site:** Landing, Features or product, Pricing, About,
Contact, Legal (privacy and terms), 404.

**SaaS app:** Landing, Pricing, Sign up, Sign in, Reset password,
Dashboard, one primary list or index, one detail, Settings or account,
Billing, Empty and error states, Legal, 404.

**E-commerce:** Landing, Category or list, Product detail, Cart,
Checkout, Order confirmation, Account and orders, Search results,
Legal, 404.

**Content or docs:** Home, Section index, Article or doc page, Search
results, About, 404.

**Internal tool:** Sign in, Dashboard, one list or index, one detail,
one form or wizard, Settings, Empty and error states.
