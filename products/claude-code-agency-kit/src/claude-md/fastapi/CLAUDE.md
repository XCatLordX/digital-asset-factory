# {{PROJECT_NAME}} — Claude Code Project Rules

Client: **{{CLIENT_NAME}}** · Stack: **Python FastAPI + SQLAlchemy 2.0 + Alembic**

These rules apply to every Claude Code session in this repository. When a rule conflicts with an explicit request in the current conversation, follow the request and point out the conflict.

## 1. How to Work in This Repo

- **Read before you write.** Before changing a module, read it, its router, its schemas and its tests. Match existing patterns instead of introducing new ones.
- **Smallest correct change.** Do not refactor, rename, or reformat code outside the task. Mention unrelated problems at the end of your reply instead of fixing them.
- **Verify every change.** Run the narrowest relevant check first, then the full gate before saying the task is done:
  1. `ruff check . && ruff format --check .`
  2. `mypy app`
  3. `pytest -q` (or the single test module you touched, then the full suite)
- **Report honestly.** If a check fails and you cannot fix it, say so with the output. Never claim a test passed if you did not run it.

## 2. Project Layout

```
app/
  main.py             App factory, middleware, router registration.
  core/config.py      pydantic-settings Settings; the only place env vars are read.
  core/security.py    Password hashing, JWT/API-key verification, permissions.
  db/session.py       Async engine and session dependency.
  models/             SQLAlchemy ORM models.
  schemas/            Pydantic request/response models. Never return ORM objects directly.
  routers/            One router per resource. Thin: parse, authorise, call a service.
  services/           Business logic. No FastAPI imports here.
  workers/            Background jobs.
alembic/              Migrations.
tests/                pytest suite with factories and an isolated test database.
```

If the repository differs from this layout, follow the repository and update this section.

## 3. Coding Standards

- **Type everything.** Full type hints, `mypy --strict` clean. No bare `dict` or `Any` in public function signatures.
- **Async all the way.** Use async SQLAlchemy sessions and `httpx.AsyncClient`. Never call blocking I/O (`requests`, `time.sleep`, sync file reads of large files) inside a request handler.
- **Routers stay thin.** A route function validates input via Pydantic, resolves dependencies (`Depends(get_current_user)`), calls one service function and returns a response schema.
- **Explicit response models.** Every route declares `response_model` and status code. Errors raise `HTTPException` with a stable `detail` code such as `"shipment_not_found"`.
- **Pagination** uses `limit`/`cursor` parameters with a hard maximum `limit` of 100.
- **Time** is always timezone-aware UTC (`datetime.now(UTC)`). Store UTC, convert at the edge.
- **Naming:** modules `snake_case.py`, classes `PascalCase`, Pydantic schemas suffixed `Create`, `Update`, `Read`.

## 4. Security Non-Negotiables

- Never commit secrets. New settings go in `app/core/config.py` and `.env.example` with a comment.
- Every route that touches tenant data enforces ownership in the query (`where(Model.org_id == user.org_id)`), never by filtering after the fetch.
- Use parameterised queries only. No f-strings or `.format()` in SQL, including `text()` clauses.
- Hash passwords with Argon2 or bcrypt; compare secrets with `hmac.compare_digest`.
- Verify webhook signatures before parsing payloads. Rate-limit auth and any endpoint that costs money.
- Lock down CORS to known origins per environment. Never ship `allow_origins=["*"]` with credentials.

## 5. Testing Rules

- Tests use `pytest`, `pytest-asyncio` and `httpx.AsyncClient` against the app with dependency overrides.
- Each test runs in a transaction that rolls back. Never test against a shared or production database.
- Mock external HTTP with `respx` or recorded fixtures. No real third-party calls in CI.
- Bug fix workflow: write a failing test that reproduces the bug, then fix it.

## 6. Database and Migrations

- Generate migrations with `alembic revision --autogenerate -m "<change>"`, then read and correct the generated file. Autogenerate misses renames and server defaults.
- Never edit a migration that has run in staging or production. Add a new one.
- Destructive changes need an expand → migrate → contract plan. Use `/db-migrate` to plan them.

## 7. Git and Pull Requests

- Branch names: `feat/<short-topic>`, `fix/<short-topic>`, `chore/<short-topic>`.
- Conventional Commits: `fix(tracking): dedupe carrier events by external id`.
- Do not commit or push unless asked. Use `/generate-pr` to prepare the PR description.

## 8. Client Communication

- {{CLIENT_NAME}} reviews API changes through the generated OpenAPI docs at `/docs` on the staging deployment. Call out any breaking change to a response schema in the PR.
- Use `/client-report` to draft weekly status updates from the git history.

## 9. Available Slash Commands

| Command | Use it to |
|---|---|
| `/audit-security` | Review the codebase or a diff for security issues, ranked by severity |
| `/generate-pr` | Write a PR title and description from the current branch |
| `/client-report` | Draft a client-friendly progress report for a date range |
| `/db-migrate` | Plan, write and verify a safe Alembic migration |
| `/write-tests` | Add meaningful pytest tests for a module or feature |
