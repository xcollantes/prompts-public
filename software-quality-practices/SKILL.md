---
name: software-quality-practices
description: |
  Software development quality practices: TDD (RED-GREEN-REFACTOR),
  pre-commit verification, parallel code review/cleanup, and throwaway
  feasibility spikes.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [tdd, testing, code-review, verification, spike, refactoring, quality]
    related_skills: [debugging, github-operations]
---

# Software Quality Practices

A consolidated skill covering test-driven development, pre-commit verification, parallel code review, and feasibility spikes.

## Test-Driven Development (TDD)

**Iron Law:** NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST.

### RED-GREEN-Refactor Cycle

1. **RED** — Write one minimal failing test showing the desired behavior
2. **GREEN** — Write the minimal code to make the test pass
3. **REFACTOR** — Clean up with tests still passing

### Test Requirements

- One behavior per test
- Clear descriptive name ("and" in the name? Split it)
- Real code, not mocks (unless truly unavoidable)
- Name describes behavior, not implementation
- **MANDATORY:** Watch the test fail before writing production code

### Good vs Bad Tests

**Good:**
```python
def test_retries_failed_operations_3_times():
    attempts = 0
    def operation():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise Exception('fail')
        return 'success'
    result = retry_operation(operation)
    assert result == 'success'
    assert attempts == 3
```

**Bad:**
```python
def test_retry_works():
    mock = MagicMock()
    mock.side_effect = [Exception(), Exception(), 'success']
    result = retry_operation(mock)
    assert result == 'success'  # What about retry count? Timing?
```

### When to Use TDD

**Always:** new features, bug fixes, refactoring, behavior changes.
**Exceptions (ask user first):** throwaway prototypes, generated code, config files.

### Running Tests

```bash
# Python (pytest)
pytest tests/test_module.py::test_name -v
pytest tests/test_module.py --pdb -p no:xdist

# Node (npm test)
npm test -- --passWithNoTests

# Rust
cargo test

# Go
go test ./...
```

See `references/test-driven-development.md` for the complete guide including edge cases, async testing, and refactoring patterns.

---

## Pre-Commit Verification

Automated pipeline before code lands: static scans, baseline-aware quality gates, independent reviewer subagent, and auto-fix loop.

**Core principle:** No agent should verify its own work.

### When to Use

- After implementing a feature or bug fix, before `git commit` or `git push`
- When user says "commit", "push", "ship", "done", "verify", or "review before merge"
- After completing a task with 2+ file edits in a git repo

### Step 1 — Get the Diff

```bash
git diff --cached
git diff HEAD -- specific_file.py
```

### Step 2 — Static Security Scan

Scan added lines only:
```bash
# Hardcoded secrets
git diff --cached | grep "^+" | grep -iE "(api_key|secret|password|token)\s*=\s*['\"][^'\"]{6,}['\"]"

# Shell injection
git diff --cached | grep "^+" | grep -E "os\.system\(|subprocess.*shell=True"

# Dangerous eval/exec
git diff --cached | grep "^+" | grep -E "\beval\(|\bexec\("

# Unsafe deserialization
git diff --cached | grep "^+" | grep -E "pickle\.loads?\("

# SQL injection
git diff --cached | grep "^+" | grep -E "execute\(f\"|\.format\(.*SELECT"
```

### Step 3 — Baseline Tests and Linting

Detect project language and run appropriate tools. Capture baseline failures BEFORE your changes (stash, run, pop). Only NEW failures block the commit.

```bash
# Python
python -m pytest --tb=no -q
ruff check .
mypy . --ignore-missing-imports

# Node
npm test
npx eslint .
npx tsc --noEmit

# Rust
cargo test

# Go
go test ./...
```

### Step 4 — Reviewer Subagent

Dispatch a fresh subagent with the diff to review:
- Verify requirements match implementation
- Check for logic errors and edge cases
- Verify error handling and input validation

### Step 5 — Auto-Fix Loop

For fixable issues (lint, type errors, simple bugs):
1. Fix the issue
2. Re-run the failing check
3. Verify it passes
4. Repeat until clean

See `references/requesting-code-review.md` for the complete guide including detailed security patterns, reviewer prompts, and Hermes-specific integration.

---

## Parallel Code Review & Cleanup

Review recent changes with three focused reviewers running in parallel, then aggregate and apply fixes.

**Core principle:** Three narrow reviewers beat one broad reviewer.

### When to Use

- User says "simplify", "review my code", "clean up my changes", or "/simplify"
- Do NOT auto-run after every edit — invoke only when explicitly asked

### Phase 1 — Identify Changes

```bash
git diff                          # uncommitted changes
git diff HEAD                    # include staged
git diff HEAD~1                  # last commit
git diff main...HEAD             # branch / PR
git diff -- src/foo.py           # specific file
```

### Phase 2 — Launch Three Reviewers (Parallel)

Use `delegate_task` batch mode with all three in one `tasks` array.

**Reviewer 1 — Code Reuse:**
- Search utility modules and shared helpers for existing functions/constants
- Flag duplicated logic that could be extracted
- Report: `file:line → problem → suggested fix` with confidence ranking

**Reviewer 2 — Code Quality:**
- Check naming clarity, function length, comment usefulness
- Flag unclear variable names, over-long functions, stale comments
- Verify error handling completeness and edge cases
- Report: `file:line → problem → suggested fix` with confidence ranking

**Reviewer 3 — Efficiency:**
- Check unnecessary iterations, repeated work, suboptimal data structures
- Flag O(n²) inside loops, redundant API calls, memory leaks
- Report: `file:line → problem → suggested fix` with confidence ranking

### Phase 3 — Aggregate and Apply

1. Collect all findings into a single table: file, line, issue, suggested fix, confidence
2. Deduplicate (same file/line from multiple reviewers)
3. Sort by confidence (high first)
4. Present to user with a summary
5. Apply fixes worth applying (skip nits, skip style-only churn)

See `references/simplify-code.md` for the complete guide including full reviewer prompts and dry-run mode.

---

## Feasibility Spikes

Throwaway experiments to validate an idea before committing to a real build.

**Core principle:** Spikes are disposable by design. Throw them away once they've paid their debt.

### When to Use

- User says "let me try this", "I want to see if X works", "spike this out", "quick prototype", "is this even possible?", "compare A vs B"

### When NOT to Use

- Answer is knowable from docs or reading code — just do research
- Work is production path — use the `plan` skill
- Idea is already validated — jump straight to implementation

### The Spike Loop

```
decompose → research → build → verdict
   ↑_________________________________↓
            iterate on findings
```

### 1. Decompose

Break into 2-5 independent feasibility questions. Present as a table:

| # | Spike | Validates | Risk |
|---|-------|-----------|------|
| 001 | websocket-streaming | Given a WS connection, when LLM streams tokens, then client receives chunks < 100ms | High |
| 002a | pdf-parse-pdfjs | Given a PDF, when parsed with pdfjs, then text is extractable | Medium |
| 002b | pdf-parse-camelot | Given a PDF, when parsed with camelot, then text is extractable | Medium |

- **Standard spike:** one approach, one question
- **Comparison spike:** same question, different approaches (shared number, letter suffix)
- Order by risk — the spike most likely to kill the idea runs first

### 2. Research (per spike)

- Brief it: 2-3 sentences on what, why, and key risk
- Surface competing approaches with pros/cons/status table
- Pick one and state why
- Use `web_search`, `web_extract`, `terminal` to investigate

### 3. Build

One directory per spike:
```
spikes/
├── 001-websocket-streaming/
│   ├── README.md      # what was built and why
│   └── main.py        # minimal working code
```

Requirements:
- Standalone and runnable
- Minimal code (skip error handling, skip tests, skip docs)
- Hardcode constants if needed
- No production polish
- Use comments to note what would change in production

### 4. Verdict

After running the spike, answer:
- Did the core mechanism work?
- What was the actual performance/cost/quality?
- What's the gap between spike and production?
- Should we proceed, pivot, or kill the idea?

Present findings and recommendation. Then discard the spike directory.

See `references/spike.md` for the complete guide including multi-spike alignment, research patterns, and production gap analysis.
