# Statement of Work — Client Feedback Portal MVP

| | |
|---|---|
| **Prepared by** | Acme Dev Studio (hello@acmedev.example) |
| **Prepared for** | Lumen & Pike Studio |
| **Reference** | EST-20261214-LUMEN-PIKE-STUDIO |
| **Date issued** | 2026-12-14 |
| **Quote valid until** | 2027-01-13 |

## 1. Project Overview

A multi-tenant SaaS where design studios collect client feedback on deliverables, with subscription billing and an AI summary of each feedback round.

**Technology stack:** Next.js (TypeScript, React)

## 2. Scope of Work

The following deliverables are included in this engagement. Each line is estimated in hours of senior engineering time.

| # | Deliverable | Complexity | Qty | Hours |
|---|---|---|---|---|
| 1 | **Repository, tooling and CI bootstrap** — Repo, linting, formatting, type checking, CI pipeline and preview deploys. | medium | 1 | 6 |
| 2 | **Environment and secrets configuration** — Typed config loading, .env.example, per-environment secrets in the hosting provider. | medium | 1 | 3 |
| 3 | **Design system and component library** — Use shadcn/ui with the studio's brand colours. | low | 1 | 12 |
| 4 | **Marketing landing page** — Hero, features, pricing and FAQ sections with SEO metadata. | medium | 1 | 12 |
| 5 | **Email and password authentication** — Sign up, log in, email verification and password reset. | medium | 1 | 10 |
| 6 | **OAuth social login (per provider)** — Google and Microsoft. | medium | 2 | 8 |
| 7 | **Multi-tenant workspaces** — Organisations, invitations, tenant isolation in every query. | medium | 1 | 20 |
| 8 | **Authenticated dashboard shell** — Navigation, layout, breadcrumbs, empty states and responsive behaviour. | medium | 1 | 10 |
| 9 | **CRUD screen (list, detail, create, edit)** — Projects, deliverables and feedback rounds. | medium | 3 | 24 |
| 10 | **File uploads to object storage** — PDF and image proofs up to 200 MB with annotation thumbnails. | high | 1 | 12 |
| 11 | **Stripe subscription billing** — Plans, checkout, customer portal and webhook-driven entitlements. | medium | 1 | 16 |
| 12 | **Transactional email templates** — Provider setup, 5 branded templates and delivery tracking. | medium | 1 | 6 |
| 13 | **LLM-powered feature** — Summarise each feedback round into action items. | medium | 1 | 14 |
| 14 | **Logging, metrics and error tracking** — Structured logs, error tracking, uptime checks and alerting. | low | 1 | 4.5 |
| 15 | **End-to-end test suite** — Critical-path browser or API tests running in CI. | medium | 1 | 12 |
| 16 | **Technical handoff documentation** — Architecture notes, runbooks and recorded walkthrough for the client team. | medium | 1 | 5 |
| 17 | **Figma comments importer** — One-way import of Figma file comments into a feedback round. | custom | 1 | 10 |

Engineering is supported by AI-assisted development (Claude Code), which is already reflected in the estimate as a 20% efficiency saving on build hours.

| Effort summary | Hours |
|---|---|
| Build (before AI efficiency) | 184.5 |
| AI-assisted efficiency saving | −36.9 |
| Quality assurance and testing | 29.5 |
| Project management and communication | 21.3 |
| Contingency reserve | 29.8 |
| **Total estimated effort** | **229** |

## 3. Assumptions

- Client supplies final brand guidelines and marketing copy before week 2.
- Hosting on Vercel and a managed Postgres provider; the client owns both accounts.
- One round of design revisions per milestone.

## 4. Out of Scope

The following are explicitly excluded. They can be quoted separately through a change request.

- Native mobile apps.
- Ongoing hosting, email and LLM API usage costs.
- Content writing and SEO campaigns.

## 5. Timeline

- **Estimated duration:** 8 week(s)
- **Target start:** 2027-01-11
- **Target completion:** 2027-03-08

Timeline assumes timely client feedback (within 2 business days) at each milestone. Delays in feedback move the completion date by the same amount.

## 6. Investment

| | |
|---|---|
| Hourly rate | $120.00 |
| **Fixed project fee** | **$27,480.00** |
| Expected range if scope is unchanged | $24,840.00 – $34,440.00 |

The fixed fee covers the scope in Section 2. The contingency reserve is included in the fee and is not invoiced separately.

### Payment Schedule

| Milestone | Share | Amount |
|---|---|---|
| Deposit on signature | 30% | $8,244.00 |
| Milestone 1 acceptance | 40% | $10,992.00 |
| Final delivery and handoff | 30% | $8,244.00 |

Invoices are payable within 14 days. Work on the next milestone begins once the previous milestone invoice is paid.

## 7. Change Requests

Any work outside Section 2 requires a written change request. Each request is estimated with the same method as this document and approved in writing before work begins.

## 8. Acceptance

Each milestone is considered accepted when the client confirms in writing, or 5 business days after delivery if no blocking issues are reported.

## 9. Ownership and Handoff

On final payment the client receives full ownership of all project source code, documentation and credentials, delivered with the technical handoff checklist included in this engagement.

---

| Acme Dev Studio | Lumen & Pike Studio |
|---|---|
| Signature: ______________________ | Signature: ______________________ |
| Name: ______________________ | Name: ______________________ |
| Date: ______________________ | Date: ______________________ |
