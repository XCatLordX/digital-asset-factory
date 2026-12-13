# {{PROJECT_NAME}} — Claude Code Project Rules

Client: **{{CLIENT_NAME}}** · Stack: **Shopify app (Remix template) + Polaris + Prisma + Shopify CLI**

These rules apply to every Claude Code session in this repository. When a rule conflicts with an explicit request in the current conversation, follow the request and point out the conflict.

## 1. How to Work in This Repo

- **Read before you write.** Before changing a route, read its `loader`/`action`, the related Prisma models and any extension that depends on it. Match existing patterns.
- **Smallest correct change.** Do not refactor, rename, or reformat code outside the task. Mention unrelated problems at the end of your reply instead of fixing them.
- **Verify every change** before saying the task is done:
  1. `npm run lint`
  2. `npx tsc --noEmit`
  3. `npm test`
  4. `npm run build`
- Run the app locally with `shopify app dev` against a development store. Never test against the client's live store.
- **Report honestly.** If a check fails and you cannot fix it, say so with the output.

## 2. Project Layout

```
app/
  shopify.server.ts       shopifyApp() configuration: scopes, session storage, webhooks.
  routes/app.*.tsx        Embedded admin pages (Polaris). Authenticated with authenticate.admin.
  routes/webhooks.*.tsx   Webhook handlers. Authenticated with authenticate.webhook.
  models/                 Server-side data access and Admin API calls.
  graphql/                Admin API queries and mutations as .graphql or tagged strings.
extensions/               Theme app extensions, checkout UI extensions, functions.
prisma/schema.prisma      Session table and app data.
shopify.app.toml          App config: scopes, webhooks subscriptions, URLs.
```

If the repository differs from this layout, follow the repository and update this section.

## 3. Shopify-Specific Rules

- **Admin GraphQL API only** for new code; the REST Admin API is legacy. Pin the API version in `shopify.server.ts` and upgrade it deliberately in its own PR.
- **Request the minimum scopes.** Adding a scope forces every merchant to re-approve the app. Call it out in the PR description.
- **Respect rate limits.** Use the cost data in GraphQL responses; use bulk operations for anything over a few hundred records. Never loop single mutations over a full catalog.
- **Webhooks:** subscribe in `shopify.app.toml`. Handlers must verify HMAC via `authenticate.webhook`, respond within 5 seconds and hand heavy work to a background job. Handlers must be idempotent: Shopify retries.
- **Mandatory GDPR webhooks** (`customers/data_request`, `customers/redact`, `shop/redact`) must stay implemented and tested.
- **Polaris for admin UI.** Use Polaris components and App Bridge for navigation, toasts and modals. No custom CSS frameworks inside the embedded admin.
- **Extensions are sandboxed.** Theme and checkout extensions cannot import app server code. Share types through a small `shared/` package only.
- **Billing** goes through the Billing API (`billing.require` / `billing.request`). Never gate features on client-side flags alone.

## 4. Coding Standards

- TypeScript strict. No `any`; type Admin API responses with generated types or explicit interfaces.
- Data loading in `loader`, mutations in `action`. Return `json()` with typed payloads; validate form input with Zod.
- Every Prisma query that touches app data filters by `shop` from the authenticated session, never from request parameters.

## 5. Security Non-Negotiables

- Never commit `SHOPIFY_API_SECRET` or access tokens. New settings go in `.env.example` with a comment.
- Store offline access tokens only in the session storage table. Never log tokens or full webhook payloads containing customer data.
- Treat all storefront input from extensions as untrusted; validate server-side.

## 6. Testing Rules

- Unit-test models and webhook handlers with mocked Admin API responses (recorded fixtures). No real store calls in CI.
- Each webhook handler has a test for a valid payload, an invalid HMAC and a duplicate delivery.
- Bug fix workflow: write a failing test that reproduces the bug, then fix it.

## 7. Database and Migrations

- Prisma migrations only: `npx prisma migrate dev --name <change>`. Never edit an applied migration.
- Never drop or rename columns on the `Session` table; the Shopify library depends on them. Use `/db-migrate` to plan other schema changes.

## 8. Git, Pull Requests and Client Communication

- Branch names: `feat/<short-topic>`, `fix/<short-topic>`. Conventional Commits.
- Do not commit, push or run `shopify app deploy` unless asked. Deploys change the live app configuration for every installed store.
- {{CLIENT_NAME}} reviews on a development store. Include test steps for the store in each PR via `/generate-pr`.
- Use `/client-report` for weekly status updates.

## 9. Available Slash Commands

| Command | Use it to |
|---|---|
| `/audit-security` | Review the app or a diff for security issues, including Shopify-specific risks |
| `/generate-pr` | Write a PR title and description with store test steps |
| `/client-report` | Draft a client-friendly progress report for a date range |
| `/db-migrate` | Plan, write and verify a safe Prisma migration |
| `/write-tests` | Add meaningful tests for a route, model or webhook handler |
