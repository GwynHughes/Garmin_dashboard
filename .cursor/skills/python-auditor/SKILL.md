---
name: python-auditor
description: Audits Python code for structure, tests, type hints, security, and performance in the fitness dashboard project. Use when reviewing code, refactoring, or when the user asks for a code audit.
---

# Python / Code Auditor

Use this skill when writing, reviewing, or refactoring Python in the fitness dashboard project. For the full layout, checklists, and examples see [reference.md](reference.md) in this directory.

## Principles

1. **Layers:** Keep API clients, storage, business logic, and web serving separate. No business logic inside API client modules; no raw HTTP in prediction code.
2. **Types:** Public functions and methods have parameter and return type hints. Prefer `list[T]`, `dict[K, V]`, `T | None`. Avoid `Any` unless required and documented.
3. **Secrets:** Never commit credentials. All secrets from env; validate in one place (e.g. `config.py`). Document vars in `.env.example`; add `.env` to `.gitignore`.
4. **Tests:** Unit tests for `core/` (predictions, recommendations); integration tests for sync/storage with **mocked** APIs. No real credentials in tests.
5. **SQL:** Parameterized queries only; leading commas to the left (project rule). No f-strings or concatenation for user input in SQL.
6. **Logging:** No secrets in log messages. Log useful context (e.g. source, date range) on errors.

---

## Structure

- **api/** – Intervals.icu, Garmin, MyFitnessPal clients and sync orchestration. One module per source; thin `sync.py` that uses them and manages state (see api-expert skill).
- **storage/** – DB schema and queries. No API or HTTP here.
- **core/** – Predictions (1RM, race times) and recommendation logic. Prefer pure functions where possible (no I/O in prediction functions).
- **web/** – HTML app and optional minimal server. Static assets in `web/static/`.
- **config.py** – Load and validate env; expose settings. Fail fast if required vars missing.

See [reference.md](reference.md) for the full target layout and file list.

---

## Type hints and style

- Add type hints to all public functions and methods. Use typed dicts or dataclasses for DTOs (e.g. sync results, daily nutrition).
- Naming: snake_case for functions and variables; PascalCase for classes and typed dicts/dataclasses.
- Docstrings: at least for public modules and non-obvious functions (one line or short summary).
- Line length: 100 characters (enforce via ruff).

---

## Tests

- **pytest** for all tests. Put unit tests in `tests/unit/`, integration in `tests/integration/`.
- **Unit:** Cover prediction and recommendation logic with explicit inputs; no network or DB. Use fixtures for shared data.
- **Integration:** Test sync and storage with mocked API responses (e.g. fixture JSON). Use in-memory SQLite or a test DB; never real credentials. Optionally mark with `@pytest.mark.integration` to skip in quick runs.
- **Naming:** `test_<behavior>_<condition>`.

---

## Security

- No hardcoded API keys, passwords, or tokens. No `.env` or token directories committed.
- Config: validate required env at startup; log “missing VAR” not the value.
- SQL: always parameterized; no user input concatenated into SQL.
- If the app later handles user/session data: no PII in logs; same parameterized-query rule.

Use the security checklist in [reference.md](reference.md) when auditing.

---

## Performance

- Sync: batch upserts; chunk date ranges for backfill (see api-expert skill). Don’t do one request per row.
- Queries: index by date and source; avoid full scans for “last 2 years.”
- Memory: stream or chunk large date ranges; don’t load 2 years of raw JSON in one go.

---

## Tooling

- **ruff:** Lint and format. Config in `pyproject.toml` or `ruff.toml`. Run before commit.
- **mypy:** Static type checking. Config in `pyproject.toml` or `mypy.ini`. Fix or explicitly ignore with comment.
- **pytest:** Run tests before committing. Optionally use pre-commit hooks for ruff + pytest (and mypy) on staged `.py` files.

See [reference.md](reference.md) for suggested config and pre-commit.

---

## Audit workflow

When reviewing or refactoring Python in this project:

1. Open the changed files and [reference.md](reference.md).
2. Check **structure:** code in the right layer; no circular imports.
3. Check **types:** new public functions typed; no unnecessary `Any`.
4. Check **secrets:** no new credentials in code; new env vars in `.env.example`.
5. Check **tests:** new logic in `core/` has unit tests; sync/storage changes have integration tests with mocks.
6. Check **SQL:** parameterized, leading commas; no string formatting of input.
7. Check **logging:** no secrets; useful context on errors.
8. Run **ruff** and **mypy** (and **pytest**). Fix or document any intentional exceptions.

Report findings as: **Must fix** (security, correctness), **Should fix** (types, tests, structure), **Consider** (style, performance).
