# Python Auditor – Reference

## Project layout (target)

```
project_root/
├── .env.example          # Required env var names, no real values
├── .gitignore            # .env, __pycache__, .venv, sync_state, tokens
├── README.md
├── pyproject.toml        # or requirements.txt; deps, scripts, tool config
├── api/                  # External API clients and sync
│   ├── __init__.py
│   ├── intervals_icu.py
│   ├── garmin.py
│   ├── myfitnesspal.py
│   └── sync.py           # Orchestrates sync, state
├── storage/              # DB access, schema, queries
│   ├── __init__.py
│   ├── schema.py         # or migrations
│   └── queries.py
├── core/                 # Business logic: predictions, recommendations
│   ├── __init__.py
│   ├── predictions.py   # 1RM, race times
│   └── recommendations.py
├── web/                  # Serve HTML app (or static + minimal server)
│   ├── __init__.py
│   ├── server.py         # Optional: simple HTTP server
│   └── static/           # HTML, CSS, JS
├── config.py             # Load and validate env; no secrets in logs
└── tests/
    ├── conftest.py       # Pytest fixtures, shared mocks
    ├── unit/
    │   ├── test_predictions.py
    │   └── test_recommendations.py
    └── integration/
        └── test_sync.py  # Mock API responses; no real credentials
```

Boundaries: **api/** talks to external services; **storage/** talks to DB; **core/** is pure logic where possible (no I/O in prediction functions); **web/** serves the app. Config and env live in **config.py** (or a single `settings` module).

---

## Type hints

- **Public functions and methods:** Use parameter and return types. Prefer `list[SomeType]`, `dict[str, float]` (Python 3.9+).
- **Optional:** Use `Optional[T]` or `T | None` for nullable returns/params.
- **Typed dicts or dataclasses:** For API response shapes and internal DTOs (e.g. `SyncResult`, `DailyNutrition`) to keep contracts clear.
- **No `Any`** unless necessary (e.g. third-party lib with no stubs); add a short comment when used.

Example:

```python
from datetime import date

def load_activities(source: str, start: date, end: date) -> list[dict[str, object]]:
    ...
```

---

## Tests

- **Framework:** pytest.
- **Unit tests:** For **core/** (predictions, recommendation logic). Fast; no network, no DB. Use fixtures for inputs; assert on outputs and edge cases.
- **Integration tests:** For sync or storage. Mock external APIs (responses from fixtures or VCR-style); use an in-memory SQLite or test DB so no real credentials. Mark with `@pytest.mark.integration` if you want to skip in quick runs.
- **Secrets:** Never put real credentials in tests or fixtures. Use env vars only in dev/local; CI gets vars from secrets.
- **Naming:** `test_<behavior>_<condition>` (e.g. `test_estimate_1rm_returns_none_when_no_activities`).

---

## Security checklist

- [ ] No passwords, API keys, or tokens in code or config committed to the repo.
- [ ] All secrets from env (or secret manager); documented in `.env.example` with placeholder names only.
- [ ] `.env` and any `sync_state` or token dirs in `.gitignore`.
- [ ] Config validation at startup: fail fast with a clear message if required env vars are missing.
- [ ] No secrets in log messages (log “missing GARMIN_EMAIL” not the value).
- [ ] If the app ever has user/session data: don’t log PII; use parameterized queries (no raw f-strings in SQL).

---

## Performance

- **Sync:** Batch inserts/upserts where possible; avoid one row per request. Use date-range chunks for 2-year backfill (see api-expert skill).
- **Queries:** Index by date and source; avoid full table scans for “last 2 years” dashboards. Use leading-commas SQL style per project rules.
- **Memory:** For large date ranges, stream or chunk; don’t load 2 years of raw JSON into memory in one go.
- **Web:** Keep responses small; aggregate in the backend when possible.

---

## Tooling (recommended)

| Tool    | Purpose                    | Config location      |
|---------|----------------------------|----------------------|
| ruff    | Lint + format              | `pyproject.toml` or `ruff.toml` |
| mypy    | Static type check          | `pyproject.toml` or `mypy.ini`  |
| pytest  | Tests                      | `pyproject.toml` or `pytest.ini`|

Suggested ruff rules: enable default + avoid long lines (e.g. 100). Mypy: strict or near-strict; exclude vendored/third-party code if needed.

**Pre-commit (optional):** ruff, mypy, pytest on staged `.py` files so broken code isn’t committed.

---

## Review checklist (use when auditing)

1. **Structure:** New code in the right layer (api / storage / core / web)? No circular imports?
2. **Types:** New public functions have type hints? No unnecessary `Any`?
3. **Secrets:** No new hardcoded credentials or tokens? New env vars documented in `.env.example`?
4. **Tests:** New logic in `core/` has unit tests? Sync/storage changes have integration tests with mocks?
5. **SQL:** Parameterized queries, leading commas; no string formatting of user input into SQL.
6. **Logging:** No secrets in log messages; useful context (e.g. date range, source) for failures.
7. **Performance:** No obvious N+1 or loading huge datasets into memory at once.
