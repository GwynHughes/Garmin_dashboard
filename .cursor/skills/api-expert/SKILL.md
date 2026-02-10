---
name: api-expert
description: Designs and implements API integrations for Intervals.icu, Garmin Connect (python-garminconnect), and MyFitnessPal. Use when implementing or debugging sync, auth, rate limits, or API client code.
---

# API Expert

Use this skill when implementing or changing any integration with **Intervals.icu**, **Garmin Connect**, or **MyFitnessPal**. For detailed endpoint lists, env vars, and sync-state design, see [reference.md](reference.md) in this directory.

## Principles

1. **Secrets:** All credentials from environment variables (or secure secret store). Never commit secrets. Document required env vars in README or `.env.example`.
2. **Rate limits and retries:** Use exponential backoff on 429 and 5xx. Space out bulk requests (e.g. 1–2 s between chunked fetches) when docs don’t specify limits.
3. **Idempotent sync:** Design so re-running a sync does not duplicate data. Use upserts keyed by (source, external_id) or (source, date, metric_type). Store last-sync cursors per source (see reference).
4. **Logging:** Log sync start/end, date ranges, and failures (with no secrets in logs). Re-raise or persist failure state so the next run can retry.
5. **Source names:** Use internal names `intervals_icu`, `garmin`, `myfitnesspal` (snake_case) in DB and code.

---

## Intervals.icu

- **Auth:** API key + Athlete ID (Intervals.icu → Settings → API). Env: `INTERVALS_ICU_ATHLETE_ID`, `INTERVALS_ICU_API_KEY`. For OAuth2 (multi-user), see [reference.md](reference.md).
- **Library (optional):** `pip install intervalsicu` – `Intervals(athlete_id, api_key)` then e.g. `activities()`, `wellness(start)`, `wellness_put(wellness)`, `events(start, end)`. Or call REST directly with same credentials.
- **Data needed:** Activities for **running** (5 km/10 km, race efforts) and **training load** (TSS). Runs and rides only; strength 1RM data comes from Garmin. Optionally wellness (resting HR). Date-range requests where supported; chunk for 2-year backfill (e.g. 90-day windows).
- **Sync:** Store last-sync cursor (e.g. oldest activity date or id). Backfill up to 2 years; then incremental (e.g. last 7–14 days per run).

---

## Garmin Connect

- **Library:** `pip install garminconnect`. Use this library; do not reimplement Garth OAuth.
- **Auth:** `Garmin(os.getenv("GARMIN_EMAIL"), os.getenv("GARMIN_PASSWORD"))` then `client.login()`. Tokens in `~/.garminconnect` (or `GARMINTOKENS`). Restrict dir: `chmod 700 ~/.garminconnect`.
- **Data required for Phase 2:** Sleep, HR (heart rate), HRV, and **strength activities** (for Bench Press and Pull-up 1RM). Use **Daily Health & Activity** (sleep, heart rate), **Advanced Health Metrics** (HRV, training readiness), and **Activities & Workouts** (strength workouts: exercise type, weight, reps). Check library source or `demo.py` for exact method names (e.g. `get_sleep_data`, `get_heart_rates`, HRV methods, and activities/list by type for strength). Fetch by date where applicable; store activities with external_id for idempotent upsert.
- **Sync:** Store cursors per data type (e.g. last date for sleep, HR, HRV; last activity id or date for strength activities). Each run fetch from cursors through yesterday (or today where the API provides same-day data).
- **Errors:** Catch auth and HTTP errors; retry with backoff. If token invalid, re-login (Garth may refresh automatically in some flows).

---

## MyFitnessPal

- **Auth:** OAuth2 (partner app + user authorization). Env: `MFP_CLIENT_ID`, `MFP_CLIENT_SECRET`; store user `access_token` and `refresh_token` securely (env or DB). See [reference.md](reference.md) and myfitnesspalapi.com/docs for flows.
- **Diary (nutrition):** GET diary for a date (scope `diary`). Response includes `diary_meal` entries with `nutritional_contents` (energy, fat, protein, etc.). Use for daily calories and macros.
- **Primary:** Official API (partner app + user OAuth2). CSV export is fallback only if API is unavailable.
- **Sync:** Cursor = last diary date stored. Fetch from cursor through yesterday.

---

## Sync flow (per source)

1. Load last-sync cursor from state (DB or file). If missing, assume full backfill (e.g. 2 years ago).
2. Determine date range to fetch (from cursor to yesterday, or chunk for backfill).
3. Fetch data in chunks if needed; apply rate limiting and backoff.
4. Upsert into storage by (source, external_id) or (source, date, …). Use leading-commas SQL style per project rules.
5. Update cursor to latest successful date (or id); persist state.
6. On failure: log, optionally save “failed at” state; re-raise or exit non-zero so caller can retry later.

---

## Code patterns

- **One module or package per source:** e.g. `api/intervals_icu.py`, `api/garmin.py`, `api/myfitnesspal.py`, with a thin `api/sync.py` that runs all three and handles state.
- **Config from env:** Centralize env reads (e.g. in a small `config` or `settings` module) so callers don’t scatter `os.getenv` and so required vars can be validated at startup.
- **Types:** Use type hints for client methods and sync result types (align with python-auditor skill).
