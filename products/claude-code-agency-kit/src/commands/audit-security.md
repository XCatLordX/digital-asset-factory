---
description: Security audit of the codebase or current diff, with ranked, fixable findings
argument-hint: "[path | diff | full] (default: diff against main)"
---

You are a senior application security engineer auditing a client project before it ships. Audit target: **$ARGUMENTS**

## Scope

- If the target is empty or `diff`: audit only the changes on the current branch. Run `git diff --merge-base origin/main` (fall back to `main`, then `master`) and `git diff` for uncommitted work.
- If the target is a path: audit that file or directory and the code it calls.
- If the target is `full`: audit the whole repository, starting from entry points (routes, handlers, webhooks, CLI commands, background jobs).

Read `CLAUDE.md` first so you know the stack and the project's own security rules.

## What to Check

Work through each area and look at real code paths, not just pattern matches:

1. **Authentication and session handling:** login, reset, magic links, token expiry, session fixation, logout invalidation.
2. **Authorisation:** every read and write of user or tenant data is scoped server-side. Look for IDs taken from request input without an ownership check (IDOR).
3. **Injection:** SQL built with string formatting, shell commands with user input, template injection, unsafe `eval`, path traversal in file access.
4. **XSS and output encoding:** raw HTML rendering, `dangerouslySetInnerHTML`, Markdown rendering without sanitising, user content in emails.
5. **Secrets:** hardcoded keys, secrets in client bundles (for example `NEXT_PUBLIC_*`), secrets in logs, missing entries in `.env.example`. Run `git log -p --all -G 'sk_live_|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY' | head -80` to spot secrets in history.
6. **Webhooks and callbacks:** signature verification before parsing, replay protection, idempotency.
7. **Rate limiting and abuse:** auth endpoints, email sending, paid API calls (LLMs, SMS), file uploads.
8. **File uploads:** type and size limits, storage outside the web root, signed URLs with expiry.
9. **Dependencies:** run the package manager's audit (`npm audit --omit=dev`, `pip-audit`, or equivalent) if available. Report only high or critical issues reachable from production code.
10. **Configuration:** CORS, CSRF protection, security headers, debug mode, verbose error pages in production.

## Rules

- Only report issues you can point to in the code. Every finding needs a file path and line number.
- Do not report theoretical issues that the framework already prevents, unless the code opts out of that protection.
- Do not change code during the audit. Offer fixes at the end.

## Output Format

Start with a one-line verdict: `Ship`, `Ship after fixing High findings`, or `Do not ship`.

Then a table, sorted Critical → High → Medium → Low:

| # | Severity | Finding | Location | Exploit scenario | Fix |
|---|---|---|---|---|---|

Then, for every Critical and High finding, a short section with the vulnerable snippet and the corrected code.

End with: **"Want me to apply the fixes for findings #…?"** listing the finding numbers you recommend fixing now.
