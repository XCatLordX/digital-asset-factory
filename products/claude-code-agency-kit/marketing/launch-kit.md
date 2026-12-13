# Launch Kit — Claude Code Agency Kit

**Price:** $49 · **Format:** ZIP download · **Requires:** Python 3.11+, Bash, Claude Code

---

## 1. Product Title and Tagline

**Title:** Claude Code Agency Kit

**Tagline:** Quote faster, ship safer, hand off cleaner: the client-work operating system for developers who build with Claude Code.

**Alternative taglines (A/B test):**
- From client brief to signed SOW in 60 seconds, then to production with Claude Code rules that actually hold.
- Stop re-prompting Claude for every client. Install your agency's standards in one command.
- The missing playbook for freelancers and small agencies using Claude Code.

**Short description (160 characters):**
3 stack-specific CLAUDE.md templates, 5 agency slash commands, a zero-dependency quote and SOW generator, and a 42-point handoff checklist.

---

## 2. Sales Page Copy (LemonSqueezy / Gumroad)

### Hook

**You're billing like it's 2022 and prompting like it's day one.**

Claude Code made you 2x faster at writing code. But every new client still starts the same way: a blank `CLAUDE.md`, the same security prompt typed from memory, a quote built in a spreadsheet at 11 pm, and a handoff that's three Slack messages and a prayer.

The Claude Code Agency Kit turns the repeatable parts of client work into files you install in seconds.

### The Problem

If you take on client projects, you know these moments:

- **The quote spiral.** A prospect sends a brief. You spend 3 hours listing features, guessing hours, adding "a bit for PM", and still aren't sure whether $18k is too low.
- **The "Claude forgot the rules" loop.** Claude skips tenant scoping in one query, ignores your test command, reformats files you didn't ask it to touch. You fix it, and next week, in the next repo, it happens again.
- **The improvised review.** Before launch you type "check this for security issues" and get a vague list with no file names, no severity and no fix.
- **The messy goodbye.** At handoff, the client's hosting is still on your card, nobody tested a backup restore, and the final invoice is waiting on a checklist that doesn't exist.

Each of these costs hours, and some cost the client relationship.

### The Solution

One ZIP. Five minutes to set up. Works on every project after that.

**🧠 3 production-grade CLAUDE.md templates: Next.js, FastAPI, Shopify**
→ Claude follows your stack's architecture, security non-negotiables and verify-before-done gates from the first prompt. Fewer corrections, fewer regressions, less babysitting.

**⚡ 5 agency slash commands**
- `/audit-security` → a ship/no-ship verdict and a severity-ranked findings table with file:line and fixes. Run it before every launch.
- `/generate-pr` → reviewer-ready PR descriptions with test steps and risk notes. Your client's tech lead will notice.
- `/client-report` → turns git history into a plain-English weekly update. 2 minutes, not 45.
- `/db-migrate` → classifies schema risk and writes expand → migrate → contract migrations with rollback notes. No more Friday-night outages.
- `/write-tests` → behaviour-focused tests in your project's existing style, and an honest report when it finds a real bug.

**💰 Project Estimator CLI: brief in, signed-ready SOW out**
→ Describe the project as a short JSON brief, run one command, and get line-item hours, QA/PM/contingency, an AI-efficiency adjustment, a 90–125% confidence range, timeline, payment milestones and a complete **Statement of Work** in Markdown. 42 pre-priced features across auth, payments, AI, Shopify and DevOps, all editable to your own track record.
→ Pure Python standard library. No `pip install`, no API keys, no subscription.

**📋 Sample SOW and 42-point technical handoff checklist**
→ Protect your scope with clear assumptions and change-request terms. Close projects with every account, credential and runbook handed over, and get paid on time.

**🛠 One-command installer**
→ `bash src/install.sh --stack nextjs --target ~/clients/acme --client "Acme"`. Fills in client and project names and never overwrites files without `--force`.

### Who This Is For

- ✅ Freelance developers using Claude Code on client projects
- ✅ 2–15 person dev agencies standardising how their team works with AI
- ✅ Developers who quote fixed-fee projects and want defensible numbers
- ✅ Teams building on Next.js, Python FastAPI or Shopify apps (the commands work on any stack)

### Who This Is Not For

- ❌ You don't use Claude Code (the templates and commands are written for it)
- ❌ You want a hosted SaaS dashboard: this is files you own, run locally
- ❌ You only bill hourly with no estimates and never hand off code

### What's in the ZIP

```
claude-code-agency-kit/
├── README.md                 5-minute quickstart and full reference
├── .env.example              Your rates, overheads and payment terms
├── demo-data/                42-feature catalog + 5 realistic client briefs
└── src/
    ├── claude-md/            nextjs · fastapi · shopify
    ├── commands/             5 slash commands
    ├── estimate.py           Quote and SOW generator
    ├── install.sh            Installer
    └── docs/                 Sample SOW · handoff checklist
```

### FAQ

**Do I need to install anything?**
Python 3.11+ and Bash, which most developer machines already have. The estimator uses only the Python standard library.

**Does the estimator call an AI API?**
No. It's deterministic and offline: the same brief and settings always give the same quote, and your client data never leaves your machine.

**My stack isn't Next.js, FastAPI or Shopify.**
The 5 slash commands are stack-agnostic and detect your tools (Prisma, Drizzle, Alembic, Django, Knex, Jest, Vitest, pytest, Playwright). Pick the closest CLAUDE.md template and adapt it; they're plain Markdown.

**Can I change the hours and prices?**
Yes. Rates, currency, overhead percentages, team size and payment schedule are in `.env`. Every feature's base hours are in an editable JSON catalog.

**Can I use it for client work?**
Yes, for unlimited personal and client projects. Generated SOWs and installed CLAUDE.md files belong to you and your clients. Reselling the kit itself is not allowed.

**Refunds?**
If the kit doesn't save you time on your next project, email within 14 days for a full refund.

### Call to Action

**Get the Claude Code Agency Kit: $49**
One-time payment. Instant download. Your next quote pays for it.

---

## 3. X (Twitter) Launch Thread

**Tweet 1/5**
I've been shipping client projects with Claude Code, and the biggest time sink wasn't the code.

It was everything around it: quoting, re-explaining project rules, security reviews, client updates, handoffs.

So I packaged all of it into a kit. Here's how it works 🧵

**Tweet 2/5**
1/ Project rules that Claude actually follows

3 CLAUDE.md templates (Next.js, FastAPI, Shopify) with:
• a "verify before done" gate (lint → types → tests → build)
• tenant-scoping rules for every query
• "smallest correct change": no surprise refactors

Install into any repo with one command.

**Tweet 3/5**
2/ 5 slash commands for agency work

/audit-security → severity-ranked findings with file:line
/generate-pr → PR body with test steps and risks
/client-report → git log → plain-English update
/db-migrate → expand/migrate/contract plans
/write-tests → tests in your repo's style

**Tweet 4/5**
3/ A quote engine with zero dependencies

Brief (JSON) → line items × complexity × stack multiplier
→ minus AI-assisted savings
→ plus QA, PM and contingency
→ a 90–125% range, timeline, milestones and a full SOW

A 17-item SaaS MVP brief → 229 h, $27,480, 8 weeks. One command.

**Tweet 5/5**
4/ Plus a 42-point handoff checklist so projects end with the client owning every account, a tested backup restore, and a paid invoice.

It's $49 and works in 5 minutes.

👉 [LINK]

What's the most painful non-coding part of client work for you?

---

## 4. Reddit Value Post

**Subreddit:** r/SideProject (also fits r/IndieHackers or r/freelance; adjust the title)

**Title:** What I learned turning my freelance quoting process into a zero-dependency Python CLI

**Body:**

For the past year most of my client work has been built with Claude Code. Coding got faster, but quoting didn't. I was still pricing projects in a spreadsheet, and the numbers drifted depending on how tired I was. So I wrote a small estimator and learned a few things that might help anyone pricing fixed-fee work.

**1. Separate "what" from "how much"**

The biggest win was splitting the brief (what the client wants) from the catalog (what each feature costs me). A brief is just a list of feature ids with complexity and quantity:

```json
{"id": "crud-screen", "complexity": "high", "quantity": 2}
```

The catalog holds base hours per feature. When a project runs over, I update the catalog, not my gut feeling, and every future quote improves.

**2. Make overheads explicit and compounding**

My old quotes undercounted PM and QA because I added them as one flat number. Now each overhead is a percentage of what came before it:

- QA = 20% of dev hours
- PM = 12% of (dev + QA)
- Contingency = 15% of (dev + QA + PM)

Clients rarely push back when the SOW shows the breakdown. It reads as a process, not a guess.

**3. Price in the AI speed-up, but be explicit about it**

AI-assisted development does cut build time for me, but not uniformly. I made it one visible setting (default 20% of build hours) that's deducted *before* overheads, because review, QA and communication don't shrink as much. Clients see the line in the SOW, which builds trust instead of looking like padding.

**4. Give a range, and skew it**

Projects overrun more often than they underrun, so the range is 90%–125% of the estimate, not ±10%. Showing it up front has made scope conversations much easier.

**5. Use Decimal for money, always**

Small thing, but `float` rounding put a cent of drift into milestone payments. Using `Decimal` and letting the last milestone absorb the rounding means the payment schedule always adds up exactly to the fee.

**6. Report every validation error at once**

A brief with five mistakes should produce one error message listing all five, not five runs in a row. Collecting problems into a list before raising made the tool feel far friendlier.

**7. Zero dependencies was worth it**

Standard library only (argparse, json, decimal, string.Template, csv) means anyone with Python 3.11 can run it with nothing to install. The test suite is plain `unittest` too, including a test that simulates a fresh unzip and runs the quickstart.

I ended up bundling the estimator with my Claude Code project templates and slash commands as a small kit. Happy to share the link if anyone wants it, but the ideas above are the useful part. How do you price fixed-fee projects? I'm curious whether anyone uses an explicit contingency line in their quotes.
