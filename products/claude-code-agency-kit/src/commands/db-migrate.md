---
description: Plan, write and verify a safe database migration with a rollback path
argument-hint: "<describe the schema change>, e.g. add a required timezone column to users"
---

Plan and implement this database change safely: **$ARGUMENTS**

If no change is described, ask the user what schema change they need and stop.

## 1. Detect the Migration Tool

Inspect the repository and identify the tool in use:

| Signal | Tool | Generate | Apply locally |
|---|---|---|---|
| `prisma/schema.prisma` | Prisma | `npx prisma migrate dev --name <name> --create-only` | `npx prisma migrate dev` |
| `drizzle.config.*` | Drizzle | `npx drizzle-kit generate` | `npx drizzle-kit migrate` |
| `alembic.ini` | Alembic | `alembic revision --autogenerate -m "<name>"` | `alembic upgrade head` |
| `manage.py` + `migrations/` | Django | `python manage.py makemigrations` | `python manage.py migrate` |
| `knexfile.*` | Knex | `npx knex migrate:make <name>` | `npx knex migrate:latest` |

Read `CLAUDE.md` for project-specific migration rules. If no tool is found, stop and ask.

## 2. Classify the Risk

Read the current schema and the code that uses the affected tables, then classify the change:

- **Safe:** add a nullable column, add a table, add an index concurrently, add a column with a constant default (on databases that do this without rewriting the table).
- **Needs a multi-step plan:** add NOT NULL to an existing column, rename a column or table, change a column type, drop a column the running code still reads, add a unique constraint to existing data.
- **Dangerous:** drop a table or column with data, any change to auth or session tables, long-running backfills on large tables inside the migration.

For anything that is not Safe, use **expand → migrate → contract**:
1. **Expand:** add the new structure alongside the old. Deploy code that writes to both.
2. **Migrate:** backfill in batches (a separate script or job, not inside the schema migration).
3. **Contract:** after the code reads only the new structure, remove the old one in a later migration.

## 3. Present the Plan First

Before writing files, show:
- The risk level and why.
- The migration steps (one or several migrations) and the code changes each step needs.
- Locking and downtime impact on a large table.
- The rollback for each step.

Then proceed with the first step unless the change is Dangerous, in which case wait for the user to confirm.

## 4. Implement and Verify

1. Generate the migration with the tool, then **read the generated file and fix it**. Autogenerate misses renames (it emits drop + add), server defaults and data backfills.
2. Update the ORM models, types and every query that touches the changed columns.
3. Apply the migration to the local development database, never to staging or production.
4. If the tool supports it, test the rollback: apply, roll back, apply again.
5. Run the test suite and the type checker.

## 5. Report

Finish with:
- Files created and changed.
- Commands run and their results.
- **Deploy notes:** the order to deploy code and migrations, any backfill to run, and the follow-up contract migration if one is needed.
