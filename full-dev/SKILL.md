---
name: full-dev
description: "Run the dev loop for a change up to a PR ready to merge: implement it in a new git worktree branched from main (using any relevant skills), split the work into logical commits, pull the latest target branch in and resolve merge conflicts (asking the user about ambiguous ones), push the feature branch, open a PR against the target branch (default main) and get its CI green. Never pushes to or merges into the target branch; a human merges. Other steps can be changed or skipped in the prompt (\"draft PR\", \"target staging\", \"no PR\"). Triggers on \"full-dev\", \"implement and ship\", \"implement and open a PR\", \"end to end\"."
version: 2.1.0
author: Xavier Collantes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [workflow, git, github, worktree, commits, pull-requests, implementation]
    related_skills: [commits, pr, implement, review]
---

# Full Dev

Take a change from request to an open PR with green CI, ready for a human
to merge.

Usage: `/full-dev <what to change> [overrides]`

## Never touch the target branch

This skill never writes to the target branch, whatever the prompt says:

- Never commit on it, push to it (`git push origin <target>`, or a bare
  `git push` while it's checked out), or merge into it locally.
- Never merge the PR: no `gh pr merge`, no auto-merge (`gh pr merge
  --auto`), no approving your own PR.
- Only the feature branch is ever pushed.

If the prompt asks you to merge, open the PR anyway and say that merging is
left to the user. If you find yourself on the target branch and can't
switch off it, stop and ask.

## 0. Defaults and overrides

| Step | Default | Example overrides |
|------|---------|-------------------|
| Target branch | `main` if it exists, else repo default branch | "target staging" |
| Worktree | new worktree, branched from `origin/<target>` | "work in place" |
| Implement | yes | "changes are already made" |
| Commit | logical split | "one commit" |
| PR | ready for review | "draft PR", "no PR" |
| Labels | `P1` + bug/enhancement/feature | "label P2" |
| CI | watch, fix failures | "skip CI" |

What the prompt says wins over these defaults, but never over the rule
above. If the prompt skips a step, leave out every step after it that
depends on it. With no push there is no PR, and with no PR there is no CI
to watch.

Resolve the target branch: `main` if
`git ls-remote --exit-code --heads origin main` finds it, else
`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`.

## 1. Worktree and branch

Do the work in a new git worktree, so the current checkout and anything
uncommitted in it stay untouched. From the repo root:

```bash
git fetch origin
git check-ignore -q .claude/worktrees/x \
  || echo .claude/worktrees/ >> "$(git rev-parse --git-common-dir)/info/exclude"
git worktree add -b <type>/<short-slug> .claude/worktrees/<short-slug> origin/<target>
```

- `<type>` is one of `feature`, `fix`, `docs`, `refactor`, `test`.
- The exclude line keeps the worktree out of the original checkout's
  `git status`, so a later `git add -A` there can't commit it.
- Move into the worktree: in Claude Code, call `EnterWorktree` with `path`
  set to it; elsewhere, `cd` into it. Run every later step there.
- A new worktree has none of the original's untracked files. Install the
  dependencies (`npm ci`, a fresh venv, ...) and copy over any gitignored env
  file the tests need (e.g. `.env.local`).

Work in place instead when the prompt says "work in place" or "changes are
already made" (the changes live in the current checkout):

- If the working tree has changes this request didn't make, ask whether they
  belong to this work before you go on. Never sweep someone else's work into
  your commits.
- If you're on the target or another long-lived branch (`main`, `staging`,
  `testing`, ...), run `git fetch origin` and then
  `git switch -c <type>/<short-slug> origin/<target>`.
- If you're already on a feature branch, stay on it.

## 2. Implement

- Make the requested change. Before you write code, load any skill that fits
  the task: project skills (e.g. `.claude/skills/*`) and user skills such as
  the coding-style skill named in CLAUDE.md.
- Follow the project's CLAUDE.md / AGENTS.md: update docs, add tests.
- Run the project's tests and linters. Don't commit while they fail. If you
  can't fix a failure, stop here and report it.

## 3. Commit

If the `commits` skill is available, invoke it. If not, follow
**Fallback: commits** below.

## 4. Merge in the target branch

Always run this after step 3, and again before every push in step 6, so the
branch carries the latest `<target>` and the PR opens without conflicts. It
merges the target into the feature branch, never the other way, and needs
the clean tree step 3 leaves.

```bash
git -c merge.conflictStyle=diff3 pull --no-rebase --no-edit origin <target>
```

`--no-rebase` merges even where `pull.rebase=true` is set, so the branch
never needs a force push. `diff3` adds the common ancestor to each conflict,
showing what each side changed.

If the pull stops on conflicts, list them with
`git diff --name-only --diff-filter=U`. Before you edit a file, read what the
target changed in it and why: `git log --oneline HEAD..MERGE_HEAD -- <file>`,
then `git show <sha>`, or `gh pr view <n>` when the subject ends in `(#n)`.

- Resolve a conflict yourself when the result keeps what both sides meant:
  both added different lines (imports, list entries, routes, docs), one side
  only moved or reformatted code the other changed, or both made the same
  change.
- Ask the user when no resolution keeps both: the two sides changed the same
  value or logic differently (the target raised a timeout to 60, this branch
  lowered it to 10), or the target deleted or rewrote code this change edits
  or relies on. For each one, show both sides' code, what each was for (cite
  the target commit or PR) and the options, your recommendation first. In
  Claude Code, use `AskUserQuestion`, up to four conflicts per call. If you
  can't ask, stop and report the conflicts, leaving the merge in progress.
- Lockfiles and generated files: resolve their sources first (e.g.
  `package.json`), then take the target's copy
  (`git checkout --theirs -- <file>`) and regenerate it (e.g. `npm install`),
  which puts this branch's changes back in.
- Everywhere else, never make a conflict go away by taking a whole side
  (`git checkout --ours/--theirs`, `-X ours`, `-X theirs`) or by deleting
  either side's code.

Before you stage a resolved file, `git diff --check` must report no leftover
conflict marker in it; once the file is staged, that check no longer sees
them. Then `git add` the files and conclude with `git commit --no-edit`.

If the pull brought in any changes, reinstall dependencies when a lockfile
changed and rerun the tests and linters, since a merge can break the build
without a conflict. Fix failures in a new commit. If you can't fix them,
stop and report.

## 5. Push and open the PR

- Check that `git branch --show-current` is the feature branch and not
  `<target>`, then push only that branch: `git push -u origin <branch>`.
- If the `pr` skill is available, invoke it. If not, follow
  **Fallback: pr** below. Either way, pass `--base <target>`.
- The `pr` skill creates drafts unless the user says otherwise. `/full-dev`
  hands a finished, tested change to a human to merge, which counts as
  saying otherwise, so create the PR ready for review. Create a draft only
  when the prompt asks for one.

## 6. CI, then stop

- If the repo has CI, run `gh pr checks <n> --watch`. If a check fails, fix
  it, commit, run step 4, push the feature branch and watch again. If you
  can't fix it, stop and report.
- Before you stop, run
  `gh pr view <n> --json mergeStateStatus -q .mergeStateStatus`. If it
  prints `DIRTY` (the target moved and now conflicts) or `BEHIND` (the repo
  requires an up-to-date branch), run step 4, push and watch CI again.
- Then stop. The PR stays open for the user to review and merge. Don't
  merge it, enable auto-merge or approve it.
- Leave the worktree and the branch where they are, since the review may
  ask for changes. In Claude Code, `ExitWorktree` with `action: "keep"`
  returns the session to the original checkout; elsewhere, `cd` back.

## 7. Report

Report the PR URL, each commit's one-liner, every merge conflict and how it
was resolved, the CI result, that the PR is open and waiting for the user to
merge, the worktree path, and any step you skipped and why. End with the
cleanup to run once the PR is merged:

```bash
git worktree remove .claude/worktrees/<short-slug>   # worktree only
git switch <target> && git pull                      # in place only
git branch -D <branch>          # a squash merge needs -D
git push origin --delete <branch>   # unless GitHub already deleted it
```

---

## Fallback: commits

(Copy of the `commits` skill, for agents that don't have it installed.)

Commit the unstaged files. Break them into commits that make sense. DO NOT
ADD NEW CHANGES TO CODEBASE. Only make NEW commits.

### Commit messages

Add one-line commit messages for the commits that you make. The messages
should be short, to the point, and concise.

Prefixes:

feat - feature, fix - bug fixes, docs - changes to the documentation like
README, perf - improves code performance, test - test a feature

Examples:

- feat: Add new button to components
- fix: Fixes typo on in-from-the-depths.md
- perf: Improve performance of the LLM provider
- test: Add tests for the LLM provider

### Break up

- Fix a bug? One commit. Don't bundle it with a refactor.
- Refactor? One commit. Don't sneak in behavior changes.
- Add a feature? Break it into multiple commits. Each should pass on its own.

### Body

Use the body to explain what and why the changes were made.

### Content

DO NOT include a Co-authored-by line for any AI tool (Cursor, Claude, ...)
or any other indication of AI involvement.

DO NOT use the word "enhance" or any derivative of it in the commit message.

## Fallback: pr

(Copy of the `pr` skill, for agents that don't have it installed. Step 5's
draft rule takes precedence over this one.)

Create a pull request for this current branch. Make sure the current branch
is attached in the PR.

Always create the PR as a draft (`gh pr create --draft`). Only create it
ready for review, or mark an existing draft ready (`gh pr ready`), when the
user explicitly says so.

For the labels, if they are not specified, include `P1` by default. Decide
whether this is a bug, enhancement or feature request and label it as such.
If a label doesn't exist in the repo (`gh label list`), leave it off and
mention that in the report.

PR format:

- Title: short and concise, naming the main action (e.g. "Migrate API
  endpoints to v2").
- Description: the changes as bullets.
- `## Test plan`: a checklist of things to check.
- Never include "🤖 Generated with Claude Code" or any other AI attribution.
