---
name: commits
description: Commit unstaged files, split into logical commits.
---

# commits

Commit the unstaged files. Break them into commits that makes sense. DO NOT ADD
NEW CHANGES TO CODEBASE. Only make NEW commits.

## Commit Messages

Add one-line commit messages for the commits that you make. The messages should
be short, to the point, and concise.

Prefixes:

Feat - feature Fix - bug fixes Docs - changes to the documentation like README
Perf - improves code performance Test - test a feature

Examples:

- feat: Add new button to components
- fix: Fixes typo on in-from-the-depths.md
- perf: Improve performance of the LLM provider
- test: Add tests for the LLM provider

## Break up

Practical rules:

- Fix a bug? One commit. Don't bundle it with a refactor.
- Refactor? One commit. Don't sneak in behavior changes.
- Add a feature? Break it into multiple commits. Each should pass on its own.

## Body

Use the body to explain what and why the changes were made.

## Content

DO NOT include the Co-authored-by: Cursor <cursoragent@cursor.com> line in the
commit message or any indication of AI involvement.
Or any other indication of AI involvement.

DO NOT use the word "enhance" or any derivative of it in the commit message.