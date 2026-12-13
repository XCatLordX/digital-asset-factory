---
description: Draft a client-friendly progress report from git history for a date range
argument-hint: "[since] [until] (default: last 7 days), e.g. 2026-11-01 2026-11-15"
---

Write a progress report for the client from the work done in this repository. Arguments: **$ARGUMENTS**

## Gather Context

1. Date range: the first argument is the start date and the optional second is the end date. With no arguments, use the last 7 days. Accept `YYYY-MM-DD` or phrases git understands such as `"2 weeks ago"`.
2. Read `CLAUDE.md` for the client name and project name.
3. Run:
   - `git log --since="<since>" --until="<until>" --no-merges --pretty=format:"%h %ad %s" --date=short`
   - `git log --since="<since>" --until="<until>" --merges --pretty=format:"%h %s"` for merged PRs
   - `git diff --shortstat $(git rev-list -1 --before="<since>" HEAD) HEAD` for overall size
4. If the `gh` CLI is available, also run `gh pr list --state merged --search "merged:>=<since>" --json number,title,url` and `gh pr list --state open --json number,title,url`.
5. If a roadmap, `TODO.md`, `ROADMAP.md` or milestone file exists, read it to report progress against the plan.

## Write the Report

Translate engineering work into outcomes the client cares about. The reader is a non-technical stakeholder.

```markdown
# <Project> — Progress Report
**Period:** <since> to <until>   **Prepared for:** <client>

## Highlights
3-5 bullets of user-visible outcomes, e.g. "Customers can now pay annually and save 2 months."

## Completed This Period
Grouped by feature area. One line each, in plain language, no commit hashes.

## In Progress
What is underway, with an honest expected completion date if one can be inferred.

## Needs Your Input
Decisions, content, credentials or approvals blocking progress. Write "Nothing blocking right now." if none.

## Next Period
The 3-5 most important planned items.

## Quality and Risk
Tests added, bugs fixed, security or performance work, and any risks to timeline or budget.
```

## Rules

- Base every statement on the git history and PRs you read. Do not invent progress, dates or percentages.
- Group many small commits into one outcome. Skip pure chores (formatting, dependency bumps) unless they matter to the client, e.g. security patches.
- No jargon: write "faster page loads" rather than "added ISR caching".
- Keep it under 400 words. Save it to `reports/<until>-client-report.md` only if the user asks; otherwise print it.
