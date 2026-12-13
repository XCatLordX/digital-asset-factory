---
description: Add meaningful, deterministic tests for a file, feature or the current diff
argument-hint: "[file | feature | diff] (default: files changed on this branch)"
---

Write tests that would catch real regressions in: **$ARGUMENTS**

## 1. Find the Target

- If the target is empty or `diff`: test the files changed on this branch (`git diff --name-only --merge-base origin/main`, falling back to `main`), skipping files that are only config or styles.
- If the target is a file: test that file's public behaviour.
- If the target is a feature description: find the code that implements it first and list the files before writing tests.

## 2. Learn the Project's Testing Style

- Read `CLAUDE.md` for testing rules.
- Detect the framework from config files (`vitest.config.*`, `jest.config.*`, `playwright.config.*`, `pytest.ini`, `pyproject.toml [tool.pytest]`, `conftest.py`).
- Read 2-3 existing test files near the target and copy their structure: file naming, fixtures, factories, mocking helpers and assertion style. Do not introduce a new testing library without asking.

## 3. Decide What to Test

List the behaviours before writing code, ranked by risk:
1. The main success path.
2. Validation and error handling: bad input, missing records, permission denied.
3. Edge cases: empty collections, boundaries (0, 1, max), time zones, duplicates, retries and idempotency.
4. Security-relevant behaviour: one user cannot read or change another user's data.

Skip trivial getters, framework behaviour and private helpers covered through the public interface.

## 4. Write the Tests

- One behaviour per test, named after the behaviour: `rejects expired magic links`, not `test_link_3`.
- Arrange, act, assert. Keep setup visible in the test or in a clearly named fixture.
- Deterministic only: freeze time, seed randomness, mock network and third-party APIs. No sleeps.
- Assert on outcomes the user or caller sees (return values, responses, database state), not on internal calls, unless the call is the behaviour (for example "sends exactly one email").
- Do not change production code to make tests pass. If you find a bug, write the failing test, stop, and report the bug with the failing output.

## 5. Run and Report

1. Run the new tests, then the full suite.
2. If a new test fails because the test is wrong, fix the test. If it fails because the code is wrong, leave it failing and report it.
3. Report:
   - Tests added (file and test names) and what each protects against.
   - Results of the full suite.
   - Bugs found, with the failing test as evidence.
   - Notable untested risk you did not cover and why.
