# {{PROJECT_NAME}} — Claude Code Project Rules

Client: **{{CLIENT_NAME}}** · Stack: **Next.js (App Router) + TypeScript**

These rules apply to every Claude Code session in this repository. When a rule conflicts with an explicit request in the current conversation, follow the request and point out the conflict.

## 1. How to Work in This Repo

- **Read before you write.** Before changing a file, read it and its nearest neighbours (the route's `layout.tsx`, the component's tests, the schema it touches). Match existing patterns instead of introducing new ones.
- **Smallest correct change.** Do not refactor, rename, or reformat code outside the task. If you spot an unrelated problem, mention it at the end of your reply instead of fixing it.
- **Verify every change.** After editing, run the narrowest relevant check, then the full gate before you say the task is done:
  1. `npm run lint`
  2. `npx tsc --noEmit`
  3. `npm test` (or the single test file you touched, then the full suite)
  4. `npm run build` for changes to routing, config, middleware or server components
- **Report honestly.** If a check fails and you cannot fix it, say so with the error output. Never claim a test passed if you did not run it.

## 2. Project Layout

```
app/                  App Router routes. Server Components by default.
  (marketing)/        Public pages, statically rendered where possible.
  (app)/              Authenticated product, protected by middleware.
  api/                Route handlers for webhooks and third-party callbacks only.
components/ui/        Design-system primitives. No data fetching here.
components/           Feature components composed from ui/.
lib/                  Server-side logic: db, auth, billing, email, validation.
lib/validations/      Zod schemas shared by forms, actions and route handlers.
tests/                Unit and integration tests. e2e/ for Playwright.
```

If the repository differs from this layout, follow the repository and update this section.

## 3. Coding Standards

- **TypeScript strict.** No `any`, no `@ts-ignore`, no non-null `!` assertions on external data. Narrow with Zod or type guards.
- **Server first.** Default to Server Components. Add `"use client"` only for state, effects, event handlers or browser APIs, and push it as far down the tree as possible.
- **Mutations through Server Actions** with Zod validation of `FormData` at the top of the action. Return typed `{ ok: true, data } | { ok: false, error }` results; do not throw to the client.
- **Data access lives in `lib/`.** Components never import the database client directly.
- **Every query is tenant-scoped.** Any read or write of tenant data must filter by the current user's organisation ID obtained from the session, never from client input.
- **Styling:** Tailwind utility classes; use `cn()` for conditional classes. No inline `style` except for dynamic values.
- **Naming:** components `PascalCase.tsx`, hooks `useThing.ts`, everything else `kebab-case.ts`.
- **Imports:** use the `@/` alias. No deep relative paths (`../../../`).

## 4. Security Non-Negotiables

- Never commit secrets. New configuration goes in `.env.example` with a comment, and is read through a typed `env` module that fails fast at boot.
- Only variables prefixed `NEXT_PUBLIC_` may reach the browser. Never prefix secrets.
- Authorise in every Server Action and route handler, even if the UI hides the button.
- Verify webhook signatures (Stripe, Shopify, GitHub) before parsing the body.
- Sanitise any HTML rendered with `dangerouslySetInnerHTML`; prefer not to use it.
- Rate-limit authentication, password reset and any endpoint that sends email or calls a paid API.

## 5. Testing Rules

- New logic in `lib/` gets unit tests. New user flows get at least one Playwright test on the happy path.
- Tests must be deterministic: mock time, network and randomness. No real third-party calls in CI.
- When fixing a bug, first write a test that fails because of the bug, then fix it.

## 6. Database and Migrations

- Schema changes go through the ORM's migration tool (`npx prisma migrate dev --name <change>` or `npx drizzle-kit generate`). Never edit an applied migration.
- Destructive changes (drop column, change type, add NOT NULL) need a two-step migration plan. Use `/db-migrate` to plan them.

## 7. Git and Pull Requests

- Branch names: `feat/<short-topic>`, `fix/<short-topic>`, `chore/<short-topic>`.
- Commits use Conventional Commits: `feat(billing): add annual plan toggle`.
- Do not commit or push unless asked. Use `/generate-pr` to prepare the PR description.

## 8. Client Communication

- {{CLIENT_NAME}} reviews work through preview deployments. Mention the preview URL in PR descriptions when it exists.
- Write user-facing copy in plain, friendly English. Flag any copy you invent so the client can approve it.
- Use `/client-report` to draft weekly status updates from the git history.

## 9. Available Slash Commands

| Command | Use it to |
|---|---|
| `/audit-security` | Review the codebase or a diff for security issues, ranked by severity |
| `/generate-pr` | Write a PR title and description from the current branch |
| `/client-report` | Draft a client-friendly progress report for a date range |
| `/db-migrate` | Plan, write and verify a safe database migration |
| `/write-tests` | Add meaningful tests for a file or feature |
