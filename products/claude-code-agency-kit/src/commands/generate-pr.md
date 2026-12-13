---
description: Write a reviewer-ready pull request title and description from the current branch
argument-hint: "[base branch] [--create] (default base: main)"
---

Prepare a pull request for the current branch. Arguments: **$ARGUMENTS**

## Gather Context

1. Base branch: the first argument if given, otherwise `main` (fall back to `master` if `main` does not exist).
2. Run:
   - `git branch --show-current`
   - `git log --oneline <base>..HEAD`
   - `git diff --stat <base>...HEAD`
   - `git diff <base>...HEAD`
3. If there are uncommitted changes (`git status --short`), warn the user and list them. They will not be in the PR.
4. Look for a PR template at `.github/pull_request_template.md` or `.github/PULL_REQUEST_TEMPLATE/`. If one exists, use its headings instead of the default structure below.
5. Read `CLAUDE.md` for project conventions (commit style, preview URLs, store test steps).

## Write the PR

**Title:** Conventional Commit style, under 72 characters, describing the outcome, e.g. `feat(billing): add annual plan with 2 months free`.

**Description** (default structure):

```markdown
## Summary
2-3 sentences: what changed and why, in terms a client stakeholder could follow.

## Changes
- Bullet per logical change, grouped by area. Mention files only when it helps the reviewer.

## How to Test
1. Exact, numbered steps a reviewer can follow, including setup commands, test accounts or store steps.
2. Expected result for each step.

## Risk and Rollout
- Database migrations, new environment variables, new permissions or scopes, breaking API changes.
- Rollback plan if this is risky. Write "Low risk: <reason>" if not.

## Screenshots
Only if the diff touches UI: list the screens that need a screenshot.
```

## Rules

- Describe what the diff actually does. Do not invent tests, screenshots or ticket numbers.
- Call out new environment variables and confirm they are in `.env.example`.
- Flag anything that looks unfinished (debug logs, commented-out code, skipped tests) in a **Before Merging** note at the top.

## Create It (only with `--create`)

If the arguments include `--create` and the `gh` CLI is available and authenticated, push the branch with `git push -u origin HEAD` and run `gh pr create --title "<title>" --body-file <temp file>`. Show the PR URL. Without `--create`, print the title and description only and do not push.
