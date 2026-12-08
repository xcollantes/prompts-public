---
name: plan-issue
description: "Plan an issue or user story and write the plan into the issue itself. Reads the issue, explores the codebase read-only, drafts an implementation plan, gets approval, then writes it into the issue description. Defaults to GitHub Issues for the current repo; Jira, Linear, or another tracker can be set per user or project. Triggers on \"plan issue\", \"plan this issue\", \"plan #42\", \"write a plan for PROJ-123\", \"put the plan in the ticket\", \"plan this user story\"."
version: 1.0.0
author: Xavier Collantes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [planning, plan-mode, issues, github, jira, linear, user-stories, workflow]
    related_skills: [plan, issue-trackers]
---

# Plan Issue

Turn an issue or user story into an implementation plan, and store that plan
in the issue's description so the plan lives with the ticket.

Usage: `/plan-issue [tracker] <issue ref | free-text story>`

- `/plan-issue #42` or `/plan-issue https://github.com/o/r/issues/42`
- `/plan-issue jira PROJ-123`
- `/plan-issue "Users can export reports as CSV"` (no ref: creates a new issue)

## 1. Enter plan mode

Planning is read-only until the plan is approved.

- **Claude Code:** call `EnterPlanMode` before anything else. The harness then
  blocks edits until approval.
- **Other agents:** you have no enforced plan mode, so follow it as a rule:
  do not edit files, commit, push, or write to the tracker until step 5.
  Only read-only commands and tools.

## 2. Resolve the tracker

First match wins:

1. A tracker named in the arguments (`github`, `jira`, `linear`, ...).
2. A line `Issue tracker: <name> [project key]` in the project `CLAUDE.md` /
   `AGENTS.md`, then the user-level `~/.claude/CLAUDE.md`. Example:
   `Issue tracker: jira PROJ`.
3. Default: **GitHub Issues** for the current repo (`gh repo view --json
   nameWithOwner`).

How to talk to each tracker:

| Tracker | Read | Write |
|---------|------|-------|
| GitHub | `gh issue view <n> --json number,title,body,url` | `gh issue edit <n> --body-file <f>` / `gh issue create --title <t> --body-file <f>` |
| Jira | Atlassian MCP `getJiraIssue` | `editJiraIssue` (description) / `createJiraIssue` |
| Linear | Linear MCP tools | Linear MCP tools |

If no MCP tool is connected for Jira or Linear, use the REST/GraphQL API with
curl. Auth and endpoints are in the `issue-trackers` skill. For any other
tracker, use its CLI or MCP tool if one is available. If none is, stop and
tell the user which tool or credential is missing. Do not guess.

## 3. Read the issue and the code

- Fetch the title and description. Treat the description as the
  requirements, including any acceptance criteria. If no issue ref was
  given, the user's text is the requirements.
- Explore the code the issue touches before planning. Find the real
  files, the existing helpers to reuse, and how tests are run. Use Explore
  subagents when the scope is unclear.
- If something is too ambiguous to plan, ask one short question. Do not
  invent requirements.

## 4. Write the plan

Use the craft from the `plan` skill, cut down to fit an issue body. Use exact
paths and concrete steps, and keep each task small. Template:

```markdown
## Implementation plan

**Goal:** one sentence.

### Context
Why this change, what exists today, constraints.

### Approach
The chosen approach in a few lines. Name the existing code it reuses.

### Files to change
- `path/to/file.ext`: what changes

### Tasks
- [ ] Task 1: small, verifiable step
- [ ] Task 2: ...

### Verification
- Commands to run, behavior to check, tests to add.

### Open questions
- Anything the implementer must confirm (omit if none).
```

## 5. Get approval, then write it back

- **Claude Code:** write the plan to the plan file and call `ExitPlanMode`.
  Write to the tracker only after the user approves.
- **Other agents:** show the plan and wait for an explicit yes.

Writing to the tracker is visible to others, so never skip approval.

Keep the original description. Put the plan between markers below it:

```
<original description>

<!-- plan-issue:start -->
## Implementation plan
...
<!-- plan-issue:end -->
```

- If the markers already exist, replace only the text between them. Never
  add a second plan section.
- Write the body to a temp file and pass it with `--body-file`, so
  quoting can't break it.
- Jira descriptions are not raw HTML, so leave out the comment markers.
  Use the `## Implementation plan` heading as the marker, and replace
  everything from that heading to the end of the description.
- New issue (no ref): use the story's first line as the title and the
  story text plus the plan as the body.

## 6. Report

Print the issue URL and one line saying the plan was added or replaced. The
plan is ready to hand to an implementer, e.g. `/implement` in Claude Code.
