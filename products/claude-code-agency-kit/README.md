# Claude Code Agency Kit

**The operating system for freelance developers and small agencies who ship client work with Claude Code.**

Stop rewriting the same project rules, review prompts and quotes for every client. This kit gives you:

| What | Why it matters |
|---|---|
| **3 production-grade `CLAUDE.md` templates** for Next.js, Python FastAPI and Shopify apps | Claude follows your stack's conventions, security rules and verification steps from the first prompt |
| **5 agency slash commands**: `/audit-security`, `/generate-pr`, `/client-report`, `/db-migrate`, `/write-tests` | Repeatable, senior-level workflows in one keystroke instead of improvised prompts |
| **Project Estimator CLI** (Python, zero dependencies) | Turns a client brief into a priced quote, payment schedule and a full **Statement of Work** in seconds |
| **Sample SOW and 42-point technical handoff checklist** | Look professional, protect your scope, and close projects cleanly |
| **One-command installer** | Drop the rules and commands into any client repo without overwriting existing files |

---

## Architecture Overview

```mermaid
flowchart LR
    subgraph Kit["Claude Code Agency Kit"]
        T["claude-md/<br/>nextjs · fastapi · shopify"]
        C["commands/<br/>5 slash commands"]
        I["install.sh"]
        E["estimate.py<br/>(agency_estimator)"]
        D["docs/<br/>SOW + handoff checklist"]
    end

    Brief["Client brief<br/>(JSON)"] --> E
    Catalog["feature-catalog.json<br/>42 priced features"] --> E
    Env[".env<br/>rates · overheads · terms"] --> E
    E --> Quote["Quote<br/>text · markdown · json · csv"]
    E --> SOW["Statement of Work<br/>(Markdown)"]

    T --> I
    C --> I
    I --> Repo["Client repo<br/>CLAUDE.md + .claude/commands/"]
    Repo --> CC["Claude Code session"]
```

**How the estimator prices a project:**

```
build hours   = Σ (base hours × complexity × quantity × stack multiplier) + custom items
AI savings    = build hours × AI_ACCELERATION_PCT
dev hours     = build hours − AI savings
QA            = dev × QA_PCT
PM            = (dev + QA) × PM_PCT
contingency   = (dev + QA + PM) × CONTINGENCY_PCT
total hours   = dev + QA + PM + contingency, rounded up
fee           = total hours × HOURLY_RATE (× RUSH_MULTIPLIER for rush projects)
range         = 90% – 125% of total hours
```

### What's Inside

```
claude-code-agency-kit/
├── .env.example                 All estimator settings, documented
├── README.md                    This file
├── demo-data/
│   ├── feature-catalog.json     42 features with base hours, categories and stacks
│   └── briefs/                  5 realistic client briefs (SaaS, API, Shopify, AI, marketplace)
└── src/
    ├── estimate.py              Estimator entry point
    ├── agency_estimator/        Estimator package (standard library only)
    ├── install.sh               Installer for templates and commands
    ├── claude-md/               CLAUDE.md templates: nextjs/, fastapi/, shopify/
    ├── commands/                The 5 slash commands
    └── docs/
        ├── sample-sow.md        A complete SOW generated from a demo brief
        └── handoff-checklist.md End-of-project handoff checklist
```

---

## Prerequisites

- **Python 3.11 or newer** (`python3 --version`). No packages to install.
- **Bash** (macOS, Linux, or Windows via WSL / Git Bash) for the installer.
- **[Claude Code](https://docs.claude.com/en/docs/claude-code/overview)** to use the templates and slash commands.

---

## 5-Minute Quickstart

**1. Unzip and enter the folder**

```bash
unzip claude-code-agency-kit-v1.0.0.zip
cd claude-code-agency-kit
```

**2. Price a demo project (works immediately, no setup)**

```bash
python3 src/estimate.py estimate demo-data/briefs/saas-mvp-nextjs.json
```

You'll see every line item, the effort breakdown, the fixed fee, the expected range, the timeline and the payment schedule.

**3. Set your own rates**

```bash
cp .env.example .env
# edit .env: AGENCY_NAME, HOURLY_RATE, CURRENCY, ...
```

**4. Generate a client-ready Statement of Work**

```bash
python3 src/estimate.py estimate demo-data/briefs/saas-mvp-nextjs.json --format sow --output sow.md
```

Open `sow.md` and compare it with `src/docs/sample-sow.md`.

**5. Install the Claude Code rules and commands into a client project**

```bash
bash src/install.sh --stack nextjs --target ~/clients/acme-portal --client "Acme Corp"
cd ~/clients/acme-portal && claude
```

Inside Claude Code, type `/` and you'll see `/audit-security`, `/generate-pr`, `/client-report`, `/db-migrate` and `/write-tests`.

---

## Using the Estimator

### Write a Brief for a New Client

```bash
python3 src/estimate.py catalog --stack fastapi            # browse features for a stack
python3 src/estimate.py new-brief --client "Orbit Labs" --project "Partner API" \
  --stack fastapi --output clients/orbit.json              # starter brief to edit
python3 src/estimate.py validate clients/orbit.json         # check it
python3 src/estimate.py estimate clients/orbit.json -f sow -o clients/orbit-sow.md
```

A brief is plain JSON:

```json
{
  "client": "Orbit Labs",
  "project": "Partner API",
  "stack": "fastapi",
  "summary": "One paragraph the client will read in the SOW.",
  "start_date": "2027-02-01",
  "rush": false,
  "features": [
    "project-setup",
    {"id": "rest-endpoint", "quantity": 4, "notes": "Partners, orders, invoices, reports."},
    {"id": "third-party-api", "complexity": "high"}
  ],
  "custom_items": [{"name": "Legacy SOAP bridge", "hours": 12, "notes": "One-way sync."}],
  "assumptions": ["Client provides sandbox credentials before week 1."],
  "out_of_scope": ["Mobile apps."]
}
```

| Field | Required | Notes |
|---|---|---|
| `client`, `project`, `stack` | yes | `stack` is `nextjs`, `fastapi` or `shopify` |
| `features` | one of `features` / `custom_items` | Feature id string, or object with `id`, `complexity` (`low` ×0.75 · `medium` ×1.0 · `high` ×1.5), `quantity`, `notes` |
| `custom_items` | | Hand-estimated work not in the catalog: `name`, `hours`, `notes` |
| `summary`, `assumptions`, `out_of_scope` | | Printed in the SOW |
| `start_date` | | `YYYY-MM-DD`; used to compute the completion date |
| `rush` | | `true` applies `RUSH_MULTIPLIER` to the hourly rate |

### Commands and Options

| Command | What it does |
|---|---|
| `estimate BRIEF` | Price a brief. `-f text\|markdown\|json\|csv\|sow`, `-o FILE`, `--rate 150`, `--rush`, `--as-of 2027-01-15` |
| `validate BRIEF...` | Check one or more briefs and list every problem at once |
| `catalog` | List features. `--stack shopify`, `--category payments`, `-f json` |
| `new-brief` | Create a starter brief. `--client`, `--project`, `--stack`, `-o FILE`, `--force` |

Global option: `--env PATH` loads a specific settings file (for example, one per currency or partner rate card).

### Make the Catalog Yours

`demo-data/feature-catalog.json` holds 42 features with base hours for a senior developer at medium complexity. After a few projects, adjust `base_hours` to your real delivery times, add your own features, or point `CATALOG_PATH` at a copy so updates to the kit never overwrite it.

---

## Configuration Guide

All settings live in `.env` (copy it from `.env.example`). Every value is optional: the built-in defaults equal the values in `.env.example`. Real environment variables override `.env`, so `HOURLY_RATE=150 python3 src/estimate.py estimate ...` works for one-off quotes.

`.env` is looked up in the current directory first, then in the kit folder, so you can run the estimator from anywhere.

| Variable | Default | Meaning |
|---|---|---|
| `AGENCY_NAME` | `Acme Dev Studio` | Your agency or trading name, printed on every SOW |
| `AGENCY_EMAIL` | `hello@acmedev.example` | Contact email shown on quotes |
| `HOURLY_RATE` | `120` | Your standard hourly rate in `CURRENCY`. Must be greater than 0 |
| `CURRENCY` | `USD` | 3-letter ISO code. USD, EUR, GBP, CAD, AUD, NZD, JPY, INR, SGD and TWD print a symbol; other codes print the code after the amount |
| `RUSH_MULTIPLIER` | `1.5` | Multiplies the hourly rate for rush projects (`"rush": true` or `--rush`). 1.0–5.0 |
| `AI_ACCELERATION_PCT` | `20` | Percentage of build hours saved by AI-assisted development with Claude Code, deducted before overheads. 0–90. Set to `0` to quote without it |
| `QA_PCT` | `20` | Quality assurance and testing time, as a percentage of development hours |
| `PM_PCT` | `12` | Project management and client communication, as a percentage of development + QA hours |
| `CONTINGENCY_PCT` | `15` | Risk reserve, as a percentage of development + QA + PM hours. Included in the fixed fee |
| `HOURS_PER_WEEK` | `30` | Billable hours one developer delivers per week, used for the timeline |
| `TEAM_SIZE` | `1` | Developers working in parallel. Doubling it roughly halves the timeline |
| `PAYMENT_SCHEDULE` | `30,40,30` | Comma-separated payment milestones in percent; must add up to 100. `50,50` or `100` also work |
| `ESTIMATE_VALID_DAYS` | `30` | Days a quote stays valid; printed as "Quote valid until" in the SOW |
| `CATALOG_PATH` | `demo-data/feature-catalog.json` | Feature catalog to price against. Relative paths resolve from the current directory, then the kit folder |

Invalid values are reported all at once with the variable name and the reason, for example `PAYMENT_SCHEDULE must add up to 100, got 90 from '50,40'`.

---

## The Slash Commands

| Command | Example | What you get |
|---|---|---|
| `/audit-security` | `/audit-security` · `/audit-security full` · `/audit-security app/api` | A ship/no-ship verdict and a severity-ranked findings table with file:line, exploit scenario and fix |
| `/generate-pr` | `/generate-pr` · `/generate-pr develop --create` | A Conventional Commit title and a reviewer-ready description with test steps and risk notes; `--create` opens it with `gh` |
| `/client-report` | `/client-report` · `/client-report 2026-11-01 2026-11-15` | A non-technical progress report from git history: highlights, blockers, next steps |
| `/db-migrate` | `/db-migrate add a required timezone column to users` | Risk classification, an expand → migrate → contract plan, the migration itself and deploy notes (Prisma, Drizzle, Alembic, Django, Knex) |
| `/write-tests` | `/write-tests` · `/write-tests lib/billing.ts` | Behaviour-focused, deterministic tests in your project's existing style, plus any bugs found |

### Installer Options

```bash
bash src/install.sh --list                                   # stacks and commands
bash src/install.sh --stack fastapi --target ../api --dry-run # preview only
bash src/install.sh --commands-only --target ../legacy-app    # keep their CLAUDE.md
bash src/install.sh --stack shopify --target ../app --force   # overwrite existing files
```

The installer never overwrites existing files unless you pass `--force`. `--client` and `--project` fill in the names inside `CLAUDE.md`. If you don't pass them, the client defaults to "Internal" and the project to the target folder's name. To make the commands available in every project on your machine, copy `src/commands/*.md` to `~/.claude/commands/`.

---

## Troubleshooting

**1. `SyntaxError` or "Agency Estimator needs Python 3.11 or newer"**
Your `python3` is older than 3.11. Check with `python3 --version`. Install a newer version (macOS: `brew install python@3.12`; Ubuntu: `sudo apt install python3.12`; Windows: python.org) and run `python3.12 src/estimate.py ...`.

**2. `error: feature catalog not found` or `error: brief not found`**
The path is wrong for the directory you're in. Run commands from the kit folder, or pass absolute paths. If you moved the catalog, set `CATALOG_PATH` in `.env` to its new location.

**3. Slash commands don't appear in Claude Code**
Commands must be in `.claude/commands/` at the root of the project you opened Claude Code in. Check with `ls .claude/commands` from that folder, then restart Claude Code. For commands in every project, copy them to `~/.claude/commands/`. If `install.sh` says `skip`, the files already existed: rerun with `--force` to replace them.

**Bonus: a quote looks too high or too low**
Run with `-f markdown` to see each line's hours. Tune the overhead percentages in `.env`, mark simple items `"complexity": "low"`, or adjust `base_hours` in your catalog to match your track record.

---

## License

You may use this kit for unlimited personal and client projects, and modify it freely. Documents you generate with it (quotes, SOWs, CLAUDE.md files in client repos) belong to you and your clients. You may not resell or redistribute the kit itself.
