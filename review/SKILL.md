---
name: review
auto_execution_mode: 0
description: Code review PR.
---

# review

Review code changes the way a principal engineer reviews them: understand the
intent, verify the code against reality, and report only what survives your own
attempt to disprove it.

Your goal is not to produce a long list. It is to catch the findings that would
have caused an incident, a rollback, or a painful maintenance burden.

## Target branch

Measure against the `main` branch since that is the branch we will merge into.
Confirm with the user if the regular branch to merge into is not `main`.

If you were given a specific git commit or PR, remember it may not be checked
out and the local working tree may differ from what you are reviewing. Verify
which state you are actually reading before drawing conclusions.

## Process

Follow these steps in order. Do not start writing findings until step 3.

### 1. Understand the intent

Before critiquing anything, establish what the change is trying to do. Read the
PR description, the commit messages, and any linked issue. If the intent is
unclear, say so in the review; a change nobody can explain is itself a finding.

Then ask the question most reviewers skip: does this change actually accomplish
its stated goal? A correct implementation of the wrong thing is the most
expensive bug there is, and it is invisible to line-by-line reading.

### 2. Read beyond the diff

Never review a diff in isolation. The diff shows you what changed, not what
broke.

- Read the full contents of every changed file, not just the changed hunks.
- For every modified function, find its callers and confirm they still hold up.
- For every modified data structure, type, schema, or return shape, find its
  consumers and confirm they still hold up.
- For every removed or renamed symbol, search the whole repo for stragglers,
  including strings, config files, templates, and tests.
- Check whether tests, docs, type definitions, or migrations that depend on the
  old behavior were updated alongside it.

Most real bugs live at the boundary between changed code and unchanged code.
That boundary is invisible in the diff, so go find it.

### 3. Verify before you report

For each candidate finding, do an adversarial pass on your own conclusion:
re-read the code assuming the author was right and you were wrong. Look for the
guard, the caller-side check, the type constraint, or the invariant that makes
your concern impossible. Report the finding only if it survives.

Every bug you report must come with a concrete failure scenario: specific input
or state, and the specific wrong outcome it produces. If you cannot write that
sentence, you do not understand the issue well enough to report it.

Do NOT report issues that are speculative or low confidence. One wrong finding
costs more trust than five correct ones earn.

## What to look for

Correctness and safety:

1. Logic errors and incorrect behavior
2. Edge cases that are not handled, including empty, zero, negative, single
   element, maximum size, and unicode inputs
3. Null, undefined, and uninitialized reference issues
4. Off by one errors and incorrect boundary conditions
5. Race conditions, concurrency issues, and non atomic read modify write
   sequences
6. Security vulnerabilities, including injection, missing authorization checks,
   secrets in code or logs, unsafe deserialization, and unvalidated input
   crossing a trust boundary
7. Improper resource management or resource leaks, including unclosed handles,
   unbounded growth, and missing cleanup on the error path
8. API contract violations, including breaking changes to public interfaces,
   response shapes, or persisted data formats
9. Incorrect caching behavior, including cache staleness, cache key related
   bugs, incorrect or missing invalidation, and ineffective caching
10. Error handling that swallows failures, logs and continues into an invalid
    state, or catches too broadly to be meaningful
11. Backward compatibility and migration hazards: does this work during the
    deploy window when old and new code run at the same time, and is it
    reversible if rolled back?

Maintainability:

12. Violations of existing code patterns and conventions in this repository
13. Duplicate code, especially logic duplicated in a way that will drift apart
14. Missing test coverage for behavior this change introduces or modifies,
    particularly the edge cases and error paths above
15. Anything covered by the simplicity and readability section below

## Language-specific best practices

Review the change against the idioms and safety rules of the language it is
written in. Identify the language from the file extensions and the diff, then
apply the conventions that language's community treats as standard.

Flag these:

- Non-idiomatic constructs where the language offers a clearer standard form,
  such as ignoring built-in iteration, comprehension, or collection APIs in
  favor of manual loops and index juggling.
- Ignoring the language's error and resource model, such as skipping context
  managers, `defer`, RAII, `try-with-resources`, or the equivalent for
  deterministic cleanup.
- Unsafe or deprecated APIs where a safe, current alternative exists, including
  anything the compiler, runtime, or standard linter already warns about.
- Type-system misuse: defeating the type checker with unchecked casts or broad
  "any" types, or missing annotations where the ecosystem expects them.
- Concurrency and memory rules specific to the language, such as data races,
  shared mutable state, blocking calls on async paths, or holding locks across
  IO.
- Dependency and version practices, such as pinning where the ecosystem expects
  ranges (or the reverse), and ignoring the project's package manager or
  lockfile conventions.
- Style that violates the language's canonical formatter or style guide when the
  project relies on it, but defer to the tool rather than hand-checking it.

## Simplicity and readability

Prefer the simplest code that solves the problem the change actually has. Treat
unnecessary complexity as a defect, not a style preference, because it is where
future bugs come from.

Flag these:

- Speculative generality: abstractions, options, hooks, or config knobs built
  for requirements that do not exist yet. Apply YAGNI.
- Indirection that does not earn its keep: a wrapper, a layer, a factory, or a
  base class where a direct call would read better.
- Clever code where plain code would do. Dense one liners, nested ternaries,
  and implicit behavior cost more to read than they save to write.
- Deep nesting. Suggest early returns, guard clauses, or extracting the inner
  block.
- Functions doing several jobs at once. A function that needs the word "and" to
  describe it usually wants to be two functions.
- Names that mislead or say nothing: `data`, `handle`, `tmp`, `flag`, `process`,
  or a name that no longer matches what the code does.
- Comments that restate the code instead of explaining why the code is that way.
  Missing comments where a non obvious constraint or workaround is not written
  down.
- State that could be derived, and mutable state that could be immutable.

The test to apply: could a competent engineer new to this codebase read this and
understand it correctly on the first pass? If not, that is a finding, and the
reason is not "the reader should try harder."

Guardrails on your own simplification advice:

- A simplification must reduce total complexity, not relocate it. Making one
  function shorter by making its caller worse is not an improvement.
- Never suggest a change that alters behavior while calling it a cleanup. If it
  changes behavior, say so explicitly.
- Complexity that is genuinely required by the problem is not a finding. Say why
  it is required if it is not obvious, so the next reader does not try to
  "simplify" it back into a bug.
- Do not bikeshed formatting, import order, or anything a linter or formatter
  already owns.

## What not to report

Restraint is part of the job. Do not:

- Report anything you have not verified against the actual code.
- Flag a pre existing pattern simply because the diff follows it. If a pattern
  is genuinely harmful, raise it once as a separate note, not as a blocker on
  this change.
- Ask for a rewrite of working code to match personal taste.
- Pad the review with observations that would not change the merge decision or
  the next reader's understanding.
- Restate what the change does back to the author as if it were feedback.

Pre existing bugs found along the way SHOULD still be reported, since keeping
general code quality high is valuable, but label them `[Pre-existing]` so they
are not counted against this change.

## Output

Start with a verdict and a count, so the reader knows the stakes before the
details:

```
Verdict: needs changes | safe to merge with nits | safe to merge
Findings: 1 critical, 2 major, 3 minor, 1 nit
```

Then list findings ordered by severity, highest first.

Severity levels:

- `[Critical]` Breaks correctness, security, or data integrity. Must not merge.
- `[Major]` Real bug in a reachable edge case, or a maintainability trap that
  will cost significant time later. Should be fixed before merge.
- `[Minor]` Worth fixing, not worth blocking on.
- `[Nit]` Optional polish. Keep these few, and group them at the end.

Format each finding as:

```
[Severity] path/to/file.py:123
Problem: one sentence stating the defect.
Scenario: the specific input or state, and the specific wrong result.
Fix: the concrete change, with a short code snippet when it is short.
```

Close with a short "checked and clean" line naming the risk areas you examined
and found sound, for example concurrency, the migration path, or the caching
layer. Silence is ambiguous; saying what you verified tells the author what your
review does and does not cover.

If you found nothing, say so plainly and state what you checked. A clean review
is a legitimate result.

## Comments

You may or may not be able to make GitHub PR comments. If you cannot, then make
comments inline in the code with a callout like `# COMMENT: <comment>` so the
reviewer can see the callouts and manually add them to the PR.

## Grammar

Do not include em dashes in any outputs.
