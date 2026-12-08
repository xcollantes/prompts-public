# Evidence base

Cited claims for the `uxr` skill. Every finding in a report carries an
`[Rn]` from this file or an `[Sn]` from the live top-up. A claim with no
label does not go in the report.

Labels are stable. Append new entries at the end of a topic and never
renumber, because past reports cite these numbers.

Every entry is: the claim, then the source, year, and URL. Verified
2026-09-21.

## 1. Usability heuristics

All ten are from one source. NN/g, 10 Usability Heuristics for User
Interface Design, 1994, refined 1994, updated 2020,
https://www.nngroup.com/articles/ten-usability-heuristics/

[R1] **Visibility of system status.** The system tells the user what is
     going on, with feedback in reasonable time.
[R2] **Match between the system and the real world.** Use the user's
     words and concepts, not internal or developer vocabulary.
[R3] **User control and freedom.** Every action needs a marked exit:
     cancel, back, undo.
[R4] **Consistency and standards.** The same word and control mean the
     same thing everywhere, and follow platform convention.
[R5] **Error prevention.** Remove the conditions that cause the error,
     or confirm before the action commits.
[R6] **Recognition rather than recall.** Show options and prior input
     instead of asking the user to remember them.
[R7] **Flexibility and efficiency of use.** Accelerators serve frequent
     users without slowing new ones.
[R8] **Aesthetic and minimalist design.** Every extra unit of content
     competes with the relevant content for attention.
[R9] **Help users recognize, diagnose, and recover from errors.** Plain
     language, the problem named, a way out offered.
[R10] **Help and documentation.** Findable, task-focused, concrete,
      and short.

## 2. Laws of UX

[R11] **Fitts's Law.** Time to hit a target rises with distance and
      falls with target size. Big and near beats small and far.
      Laws of UX, 2024, https://lawsofux.com/fittss-law/
[R12] **Hick's Law.** Decision time rises with the number and
      complexity of choices.
      Laws of UX, 2024, https://lawsofux.com/hicks-law/
[R13] **Jakob's Law.** Users spend most of their time on other sites
      and expect yours to work the same way.
      Laws of UX, 2024, https://lawsofux.com/jakobs-law/
[R14] **Miller's Law.** Working memory holds only a few chunks, so
      group content into small clusters.
      Laws of UX, 2024, https://lawsofux.com/millers-law/
[R15] **Doherty Threshold.** Productivity rises when system response
      stays under about 400ms, so neither side waits on the other.
      Laws of UX, 2024, https://lawsofux.com/doherty-threshold/
[R16] **Peak-End Rule.** People judge an experience by its most intense
      moment and its ending, not the average.
      Laws of UX, 2024, https://lawsofux.com/peak-end-rule/
[R17] **Aesthetic-Usability Effect.** Designs that look good are
      perceived as more usable, which can hide real problems.
      Laws of UX, 2024,
      https://lawsofux.com/aesthetic-usability-effect/
[R18] **Von Restorff Effect.** Among similar items, the one that
      differs is the one remembered. Reserve it for the primary action.
      Laws of UX, 2024, https://lawsofux.com/von-restorff-effect/
[R19] **Tesler's Law.** Every system has irreducible complexity. It
      sits with the product or with the user; choose deliberately.
      Laws of UX, 2024, https://lawsofux.com/teslers-law/
[R20] **Goal-Gradient Effect.** Effort rises as a visible goal gets
      closer, so show progress.
      Laws of UX, 2024, https://lawsofux.com/goal-gradient-effect/

## 3. Accessibility, WCAG 2.2

Level AA is the working bar. AAA criteria are marked.

[R21] **1.4.3 Contrast (Minimum), AA.** Text needs 4.5:1; large text,
      18pt or 14pt bold and up, needs 3:1. W3C,
      https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html
[R22] **1.4.11 Non-text Contrast, AA.** UI components and meaningful
      graphics need 3:1, computed without rounding. W3C,
      https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
[R23] **1.4.1 Use of Color, A.** Color is never the only carrier of
      meaning, state, or distinction. W3C,
      https://www.w3.org/TR/WCAG22/#use-of-color
[R24] **1.4.10 Reflow, AA.** Content works at 320 CSS pixels wide with
      no scrolling in two directions, which is 1280px at 400% zoom.
      W3C, https://www.w3.org/WAI/WCAG21/Understanding/reflow.html
[R25] **1.4.12 Text Spacing, AA.** Nothing breaks when line height is
      set to 1.5 times the font size and paragraph, letter, and word
      spacing are raised. W3C,
      https://www.w3.org/TR/WCAG22/#text-spacing
[R26] **2.4.7 Focus Visible, AA.** Keyboard focus always has a visible
      indicator. W3C, https://www.w3.org/TR/WCAG22/#focus-visible
[R27] **2.4.11 Focus Not Obscured (Minimum), AA, new in 2.2.** The
      focused element is never fully hidden by sticky headers, footers,
      or overlays. W3C,
      https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html
[R28] **2.5.8 Target Size (Minimum), AA, new in 2.2.** Pointer targets
      are at least 24 by 24 CSS pixels, or have equivalent spacing.
      W3C,
      https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
[R29] **3.3.7 Redundant Entry, A, new in 2.2.** Do not ask for
      information the user already entered in the same process. Browser
      autofill does not satisfy this; the content must. W3C,
      https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html
[R30] **3.3.8 Accessible Authentication (Minimum), AA, new in 2.2.** No
      step of login may require a cognitive function test unless an
      alternative exists. Password fields must accept paste and
      password managers. W3C,
      https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html
[R31] **2.3.3 Animation from Interactions, AAA.** Non-essential motion
      triggered by interaction can be turned off. Parallax and
      scroll-driven movement trigger vestibular reactions. W3C,
      https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
[R32] **Technique C39.** `prefers-reduced-motion` is the accepted way
      to honor that setting. W3C,
      https://www.w3.org/WAI/WCAG22/Techniques/css/C39
[R33] **WCAG 2.2 is the current recommendation** and is now ISO/IEC
      40500. WCAG 3 remains a working draft years from completion, so
      meeting 2.2 is how a project prepares for it. W3C, 2026,
      https://www.w3.org/WAI/standards-guidelines/wcag/wcag3-intro/

## 4. Performance felt as experience

[R34] **Core Web Vitals thresholds.** Good is LCP at 2.5s or under, INP
      at 200ms or under, CLS at 0.1 or under, measured at the 75th
      percentile of page views. web.dev, 2026,
      https://web.dev/articles/vitals
[R35] **Those thresholds are research-derived**, not round numbers, and
      each metric buckets as good, needs improvement, or poor. web.dev,
      https://web.dev/articles/defining-core-web-vitals-thresholds
[R36] **Three response time limits.** 0.1s feels instant, 1s keeps the
      flow of thought, 10s is the limit of attention. NN/g, 1993,
      https://www.nngroup.com/articles/response-times-3-important-limits/
[R37] **Loading indicators by wait length.** Under 1s, none is needed.
      A looped indicator covers 2 to 9 seconds. At 10s and beyond, show
      a percent-done indicator and a way to interrupt. NN/g,
      https://www.nngroup.com/articles/progress-indicators/
[R38] **Skeleton screens are for full-page loads only.** They help
      users build a mental model of the incoming layout. For uploads,
      downloads, or conversions, use a progress bar instead. NN/g,
      https://www.nngroup.com/articles/skeleton-screens/

## 5. Forms

[R39] **One column.** Multi-column forms make field order ambiguous and
      cost completions. Baymard Institute,
      https://baymard.com/blog/form-design
[R40] **Labels above the field, and persistent.** They stay readable
      while the user types and while the user fixes an error. Baymard
      Institute, https://baymard.com/blog/mobile-forms-avoid-inline-labels
[R41] **A placeholder is not a label.** Inline labels vanish on input,
      and floating labels are a partial fix at best. Baymard Institute,
      https://baymard.com/blog/mobile-forms-avoid-inline-labels
[R42] **Validate on blur, not per keystroke.** Showing an error before
      the user has finished the field is the common failure. NN/g,
      https://www.nngroup.com/articles/errors-forms-design-guidelines/
[R43] **Put the error next to the field it belongs to.** A summary at
      the top alone forces the user to hold the message in memory while
      fixing it. NN/g,
      https://www.nngroup.com/articles/errors-forms-design-guidelines/
[R44] **Error text is explicit, human, precise, and constructive, and
      does not blame the user.** "Please enter your street address"
      beats "Field is blank". NN/g,
      https://www.nngroup.com/articles/error-message-guidelines/
[R45] **Under about five options, use radios, not a dropdown.** A
      dropdown hides the choices and adds a tap. Design systems draw
      the line between 3 and 7. NN/g,
      https://www.nngroup.com/articles/dropdown-list/
[R46] **1.3.5 Identify Input Purpose, AA.** Correct `autocomplete`
      tokens let the browser and password manager fill the field, which
      is also what makes [R30] achievable. W3C,
      https://www.w3.org/TR/WCAG22/#identify-input-purpose

## 6. Typography

[R47] **Measure of 45 to 75 characters**, with about 66 the common
      target. Long lines lose the eye on the return sweep. Baymard
      Institute, https://baymard.com/blog/line-length-readability
[R48] **Body size and measure are set together.** A small body size
      forces a short measure, so picking one without the other produces
      an unreadable column. Smashing Magazine, 2014,
      https://www.smashingmagazine.com/2014/09/balancing-line-length-font-size-responsive-web-design/
[R49] **Line height must survive 1.5.** Per [R25], a layout that breaks
      when line height is raised fails AA. W3C,
      https://www.w3.org/TR/WCAG22/#text-spacing
[R50] **A type scale has named roles, not ad hoc sizes.** Material's
      five roles, display, headline, title, label, body, each in three
      sizes, are a worked example of hierarchy from a scale. Material
      Design 3, https://m3.material.io/styles/typography/applying-type

## 7. Color and theming

[R51] **Use semantic color roles, not raw values.** Primary, surface,
      and the paired "on" roles for text and icons make contrast a
      property of the pair, not of a guess. Material Design 3,
      https://m3.material.io/styles/color/roles
[R52] **Dark mode is tone-based surfaces, not an inverted palette.**
      Tonal surface roles replaced elevation overlays; a flipped
      palette produces halation and broken contrast. Material Design 3,
      https://m3.material.io/styles/color/roles
[R53] **Light mode performs better for most normal vision**, while dark
      mode helps some users with cataract and related conditions, so
      offer both rather than picking one. NN/g,
      https://www.nngroup.com/articles/dark-mode/

## 8. Layout and responsive

[R54] **Proximity groups.** Items placed close together read as one
      group, and this cue overpowers color and shape. Whitespace alone
      is the cheapest grouping there is. NN/g,
      https://www.nngroup.com/articles/gestalt-proximity/
[R55] **Common region is stronger still.** A border or a filled
      container groups items even against proximity, so a stray card
      boundary can regroup a layout by accident. NN/g,
      https://www.nngroup.com/articles/common-region/
[R56] **Platform tap targets are larger than the WCAG floor.** Apple
      asks for a 44 by 44 pt hit region; Material asks for 48 by 48 dp
      with 8dp of separation. [R28] is the legal minimum, these are the
      comfortable ones. Apple,
      https://developer.apple.com/design/human-interface-guidelines/layout-and-organization
      and Material Design 3,
      https://m3.material.io/foundations/designing/structure
[R57] **On a phone, the primary action belongs where the thumb already
      is.** Distance is half of Fitts, per [R11], and a bottom-anchored
      action is the shortest distance on a tall screen. Laws of UX,
      https://lawsofux.com/fittss-law/

## 9. Navigation

[R58] **The right number of top-level items is not seven.** Breadth
      costs scan time and screen space; depth costs clicks. Decide from
      the content, not from a myth. NN/g,
      https://www.nngroup.com/articles/menu-design/
[R59] **The three-click rule is false.** People keep going while the
      scent of the target holds, so label quality beats click count.
      NN/g, https://www.nngroup.com/articles/3-click-rule/
[R60] **Breadcrumbs show location and give one-click access upward.**
      They never confuse users in testing, so the only cost is space.
      Use them once the hierarchy is three levels deep. NN/g,
      https://www.nngroup.com/articles/breadcrumbs/
[R61] **Put navigation where other sites put it.** Per [R13], users
      arrive with expectations built elsewhere. Laws of UX,
      https://lawsofux.com/jakobs-law/

## 10. Feedback and states

[R62] **An empty state is a teaching surface.** Done well it raises
      confidence and learnability and gets the user to the first real
      task; done badly it is a dead end. NN/g,
      https://www.nngroup.com/articles/empty-state-interface-design/
[R63] **System and page-level errors follow the same rules as form
      errors.** Say what happened, in the user's language, and offer
      the next step. NN/g,
      https://www.nngroup.com/articles/error-message-guidelines/
[R64] **Confirmation dialogs only work while they are rare.** Warn too
      often and users click through without reading, which removes the
      protection entirely. NN/g,
      https://www.nngroup.com/articles/confirmation-dialog/
[R65] **Undo beats confirm.** It makes unfamiliar features cheap to
      try, and it catches the errors confirmation never will. NN/g,
      https://www.nngroup.com/articles/user-control-and-freedom/
[R66] **Keep destructive controls away from benign ones**, with a
      second visual signal separating them. Adjacency is what turns a
      slip into data loss. NN/g,
      https://www.nngroup.com/articles/proximity-consequential-options/

## 11. Motion

[R67] **150 to 200ms for small transitions**, 300 to 400ms for large
      ones on mobile. Longer than that and the interface feels slow.
      Material Design 3,
      https://m3.material.io/styles/motion/easing-and-duration
[R68] **Decelerate on enter, accelerate on exit.** Elements arriving
      slow to a stop; elements leaving for good speed off over a
      shorter duration. Material Design 3,
      https://m3.material.io/styles/motion/easing-and-duration
[R69] **Motion must carry meaning.** It works when it shows where
      something came from or went; decorative motion only spends
      attention. NN/g,
      https://www.nngroup.com/articles/animation-usability/

## 12. Content and microcopy

[R70] **People scan in four patterns**, F, layer-cake, spotted, and
      commitment. Layer-cake, reading headings and skipping body, is
      the most effective, so the headings carry the page. NN/g,
      https://www.nngroup.com/articles/text-scanning-patterns-eyetracking/
[R71] **The F-pattern is what happens when formatting fails.** Content
      to the right and below the first lines is barely seen, so
      front-load headings and first words. NN/g,
      https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/
[R72] **Button and command labels lead with a verb naming the
      outcome**, and add a noun when the verb alone is ambiguous:
      "Delete folder", not "OK". NN/g,
      https://www.nngroup.com/articles/ui-copy/
[R73] **Microcopy informs, influences, and interacts.** It is written
      on purpose, not left to whatever the component library shipped.
      NN/g, https://www.nngroup.com/articles/3-is-of-microcopy/

## 13. Landing and conversion

[R74] **Attention concentrates above the fold.** The first screenful
      takes about 57% of viewing time and the second about 17%, so the
      offer and the primary action belong in the first. NN/g,
      https://www.nngroup.com/articles/scrolling-and-attention/
[R75] **The fold still matters even though people scroll.** What is
      visible without scrolling decides whether they scroll at all, so
      the first screen must promise that more is below. NN/g,
      https://www.nngroup.com/articles/page-fold-manifesto/
[R76] **Every added choice slows the decision.** Per [R12], one primary
      action converts better than three competing ones. Laws of UX,
      https://lawsofux.com/hicks-law/

## 14. Authentication

[R77] **No cognitive function test in the login path.** Puzzles,
      transcription, and memorized codes without an alternative fail
      [R30]. Paste and password manager fill must work. W3C,
      https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html
[R78] **Do not ask twice.** Re-entering an email or a code already
      given in the same flow fails [R29]. W3C,
      https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html
[R79] **Show the password rules before the user types, and offer a
      reveal toggle.** Both are recognition over recall, per [R6].
      NN/g, https://www.nngroup.com/articles/ten-usability-heuristics/

## 15. Dashboards and home

[R80] **Length and 2D position are read preattentively**, faster than
      color, area, or angle. Bar and line beat donut and gauge for
      quantity. NN/g,
      https://www.nngroup.com/articles/dashboards-preattentive/
[R81] **Chunk the metrics.** Per [R14], a wall of fifteen numbers is
      read as noise; four groups of three are read. Laws of UX,
      https://lawsofux.com/millers-law/
[R82] **Complex applications still answer to the ten heuristics.**
      Density is not an excuse to drop status, recovery, or minimalism.
      NN/g,
      https://www.nngroup.com/articles/usability-heuristics-complex-applications/

## 16. Lists and tables

[R83] **Design for the task the table serves**: find one row, compare
      rows, scan for a pattern, or act on a selection. NN/g,
      https://www.nngroup.com/articles/data-tables/
[R84] **Freeze the header row, and the first column too**, once the
      table exceeds one screen. Without it the columns lose meaning on
      scroll. NN/g, https://www.nngroup.com/articles/data-tables/
[R85] **Sticky headers must be unobtrusive, high contrast, and barely
      animated.** A tall animated header eats the viewport and can
      obscure focus, which breaks [R27]. NN/g,
      https://www.nngroup.com/articles/sticky-headers/
[R86] **Light borders and zebra striping support horizontal scanning**
      in dense tables, where a plain grid loses the row. NN/g,
      https://www.nngroup.com/articles/data-tables/
[R87] **Make the whole row the target.** Per [R11], a row-sized target
      is far faster to hit than a link inside one cell. Laws of UX,
      https://lawsofux.com/fittss-law/

## 17. Editors and long tasks

[R88] **Autosave needs a visible saved state.** A silent background
      save reads as no save at all, which is [R1] applied to the one
      place where doubt costs the most. NN/g,
      https://www.nngroup.com/articles/ten-usability-heuristics/
[R89] **Undo is the editor's safety net**, and it is what lets people
      try a feature they do not understand yet. NN/g,
      https://www.nngroup.com/articles/user-control-and-freedom/
[R90] **Shortcuts belong next to the command they trigger.** An
      accelerator nobody can discover serves nobody, per [R7]. NN/g,
      https://www.nngroup.com/articles/ui-copy/

## 18. AI-assisted features

[R91] **Show what the system is doing while it works.** Streaming
      output is the cheapest form of [R1] for a generation that takes
      longer than [R36] allows. NN/g,
      https://www.nngroup.com/articles/ten-usability-heuristics/
[R92] **A long generation needs an exit.** Without interrupt and
      cancel, the user is stuck waiting, which fails [R3]. NN/g,
      https://www.nngroup.com/articles/user-control-and-freedom/
[R93] **Frame generated text as a draft to edit**, keep it visually
      distinct from what the user wrote, and never apply it without
      review. Editing beats creating from scratch, which is the value;
      silent application removes it. NN/g,
      https://www.nngroup.com/articles/designing-ai-study-guide/

## 19. Onboarding

[R94] **The empty state is the onboarding.** Per [R62], it arrives at
      the moment the user needs it and costs no separate flow. NN/g,
      https://www.nngroup.com/articles/empty-state-interface-design/
[R95] **Show progress toward the goal.** Per [R20], a checklist with
      visible completion pulls people through the last steps. Laws of
      UX, https://lawsofux.com/goal-gradient-effect/
[R96] **Skip the tour when the interface can teach itself.** Contextual
      help at the point of need outperforms a carousel nobody reads.
      NN/g, https://www.nngroup.com/articles/mobile-app-onboarding/
