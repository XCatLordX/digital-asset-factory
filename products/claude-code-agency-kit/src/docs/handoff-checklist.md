# Technical Handoff Checklist

Use this at the end of every client engagement. Copy it into the client's repository as `HANDOFF.md`, tick each item, and send it to the client with the final invoice. Items marked **(blocking)** must be done before final payment is requested.

**Project:** ____________________ **Client:** ____________________ **Handoff date:** ____________

---

## 1. Source Code and Repository

- [ ] **(blocking)** Repository transferred to the client's GitHub/GitLab organisation, or the client is an owner.
- [ ] Default branch protected: required reviews and passing CI before merge.
- [ ] All work merged; no open branches with unmerged client work (or each one is listed below with its status).
- [ ] No secrets in the repository or its history (`/audit-security full` run and clean).
- [ ] `README.md` explains setup from a fresh clone in under 15 minutes, tested by someone who did not build it.
- [ ] `.env.example` lists every environment variable with a comment explaining it.
- [ ] Licence of every third-party dependency is compatible with commercial use.

## 2. Accounts, Access and Credentials

- [ ] **(blocking)** Every service account is owned by the client, not by the agency: hosting, database, DNS, email, payments, analytics, error tracking, LLM providers.
- [ ] **(blocking)** Agency personal access removed or downgraded to the level agreed in the support contract.
- [ ] Production secrets rotated after agency access is removed.
- [ ] Credentials delivered through a password manager share or the client's secret manager. Never by email or chat.
- [ ] Domain registrar and DNS records documented, with renewal dates.

| Service | Purpose | Owner account | Billing on client card? | Notes |
|---|---|---|---|---|
| | | | ☐ | |
| | | | ☐ | |
| | | | ☐ | |

## 3. Infrastructure and Deployment

- [ ] Architecture diagram included in `docs/` (Mermaid or image) showing services, data stores and third-party APIs.
- [ ] Deploy process documented: how to deploy, how to roll back, who can approve.
- [ ] CI pipeline runs lint, type check and tests on every pull request.
- [ ] Staging environment exists and matches production configuration.
- [ ] Database backups enabled, retention period documented, and **one restore tested**.
- [ ] Monthly running cost estimated per service and shared with the client.

## 4. Quality and Security

- [ ] **(blocking)** All acceptance criteria in the Statement of Work met and signed off.
- [ ] Test suite passes in CI; coverage of critical paths (auth, payments, data writes) confirmed.
- [ ] Final security audit completed; all Critical and High findings fixed or accepted in writing.
- [ ] Dependency audit run; no known critical vulnerabilities in production dependencies.
- [ ] Accessibility checked on key flows (keyboard navigation, contrast, form labels).
- [ ] Performance baseline recorded (page load or API latency for the top 3 flows).

## 5. Operations and Monitoring

- [ ] Error tracking configured and alerts routed to the client's team.
- [ ] Uptime monitoring on the main URL and critical API endpoints.
- [ ] Logs retained and searchable; no personal data or secrets written to logs.
- [ ] Runbook for the top 5 likely incidents: site down, payment webhook failures, email not sending, database full, third-party API outage.
- [ ] Scheduled jobs listed with their schedule and what happens if one fails.

## 6. Data and Compliance

- [ ] Personal data inventory: what is stored, where, and why.
- [ ] GDPR/CCPA requests (export, deletion) can be fulfilled, and the process is documented.
- [ ] Privacy policy and terms reflect the third-party processors actually in use.
- [ ] Test and seed data removed from production.

## 7. Knowledge Transfer

- [ ] Recorded walkthrough (30-60 min) of the codebase, deploy and admin tasks, shared with the client.
- [ ] Live handoff session held with the client's developer or new agency; questions logged and answered.
- [ ] `CLAUDE.md` updated so future AI-assisted work follows the project's conventions.
- [ ] Known issues and technical debt listed with suggested priority.
- [ ] Recommended next features or improvements listed (a natural start for a follow-up proposal).

## 8. Commercial Close-Out

- [ ] Final invoice sent with this checklist attached.
- [ ] Warranty period and what it covers confirmed in writing (for example, 30 days of bug fixes for in-scope features).
- [ ] Support or retainer options offered.
- [ ] Testimonial or case-study permission requested.

---

### Open Items at Handoff

| Item | Owner | Due | Status |
|---|---|---|---|
| | | | |

**Agency sign-off:** ____________________ **Client sign-off:** ____________________
