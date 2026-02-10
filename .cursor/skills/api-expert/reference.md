# API Expert – Reference

## Environment variables (required per source)

| Variable | Source | Purpose |
|----------|--------|---------|
| `INTERVALS_ICU_ATHLETE_ID` | Intervals.icu | Athlete ID (from Intervals.icu settings) |
| `INTERVALS_ICU_API_KEY` | Intervals.icu | API key (from Intervals.icu settings) |
| `GARMIN_EMAIL` | Garmin | Garmin Connect login email |
| `GARMIN_PASSWORD` | Garmin | Garmin Connect login password |
| `MFP_CLIENT_ID` | MyFitnessPal | OAuth2 client ID (partner app) |
| `MFP_CLIENT_SECRET` | MyFitnessPal | OAuth2 client secret |
| `MFP_ACCESS_TOKEN` / `MFP_REFRESH_TOKEN` | MyFitnessPal | User tokens (or obtain via OAuth flow and store in app) |

Optional: `GARMINTOKENS` – override token directory (default `~/.garminconnect`).

---

## Intervals.icu

- **Docs:** https://intervals.icu/api-docs.html (overview); forum: [API access](https://forum.intervals.icu/t/api-access-to-intervals-icu/609), [OAuth](https://forum.intervals.icu/t/intervals-icu-oauth-support/2759).
- **Auth (locked for Phase 2):** API key + Athlete ID. In Intervals.icu: Settings → API. Use env vars above. OAuth2 is optional for multi-user later (email david@intervals.icu to register app).
- **Base / paths:** API uses versioned paths; common pattern `https://intervals.icu/api/v1/athlete/{id}/...`. Python library: `intervalsicu` (`pip install intervalsicu`) – `Intervals(athlete_id, api_key)`.
- **Key endpoints for this project:**
  - **Activities:** List activities (with date range where supported) – for **running** (5 km/10 km efforts) and **training load** (TSS). Use run/ride activities only; strength 1RM data comes from Garmin Connect. Format JSON or CSV via library.
  - **Wellness:** Daily wellness (e.g. resting HR) – optional for readiness.
  - **Events:** Calendar events – optional.
- **Rate limits:** Not clearly documented. Use conservative backoff (e.g. 1–2 s between bulk requests) and exponential backoff on 429/5xx.
- **2-year backfill:** Fetch activities in date-range chunks (e.g. 90 days per request); persist last-sync cursor (e.g. oldest date synced) to allow incremental runs.

---

## Garmin Connect (python-garminconnect)

- **Library:** `garminconnect` – https://github.com/cyberjunky/python-garminconnect. Install: `pip install garminconnect`.
- **Auth:** Garth OAuth. `from garminconnect import Garmin`; `client = Garmin(email, password)` from env; `client.login()`. Tokens stored in `~/.garminconnect` (valid ~1 year). Secure: `chmod 700 ~/.garminconnect`, `chmod 600 ~/.garminconnect/*`.
- **Required for Phase 2:** Sleep, HR (heart rate), HRV, and **strength activities** (Bench Press, Pull-up for 1RM). Use **Daily Health & Activity** (e.g. `get_heart_rates`, sleep), **Advanced Health Metrics** (e.g. HRV, training readiness), and **Activities & Workouts** (list/fetch strength activities with exercise type, weight, reps). Check library source or `demo.py` for exact method names.
- **Optional (later):** Body composition; other activity types – same library, other categories.
- **Error handling:** Library may raise on auth failure or HTTP errors. Catch, log, and retry with backoff; if token expired, re-login (library may refresh via Garth).
- **Rate limits:** Be conservative; avoid blasting many date-range requests in a tight loop.

---

## MyFitnessPal

- **Official API:** https://myfitnesspalapi.com/docs. OAuth2 (authorization code grant). Partner app required for client_id/secret; then user authorizes and you get access/refresh tokens.
- **Diary (nutrition):** `GET /diary/` with date and user id (and scope `diary`). Returns diary entries: `diary_meal` (meals with `nutritional_contents`: energy, fat, protein, sugar, etc.), `exercise`, `water`. Use for daily calories and macros.
- **Measurements:** `GET /measurements/` for weight/body – optional.
- **Exercises:** `GET /exercises/` for exercise diary – optional (we use Intervals.icu for training).
- **Rate limits:** Follow API docs; use exponential backoff on 429/5xx.
- **Primary (locked for Phase 2):** Official API. CSV export (Premium “Data Export”) is fallback only if API is unavailable.

---

## Sync state (last-sync cursors)

Store per source so syncs are incremental and idempotent:

- **Intervals.icu:** e.g. `last_activities_sync_before` (oldest activity date fetched) or `last_activity_id`; for 2-year backfill, run until you have 2 years of data, then switch to incremental (e.g. last 7–14 days each run).
- **Garmin:** Store cursors per data type: e.g. `last_sleep_date`, `last_hr_date`, `last_hrv_date`, `last_strength_activity_id` or `last_strength_activity_date`; each run fetch from cursors through yesterday/today.
- **MyFitnessPal:** e.g. `last_diary_date`; each run fetch diary for dates after that until yesterday.

Store in DB or a small state file (e.g. `sync_state.json` in a secure location). Do not commit state that contains secrets.

---

## Idempotency and storage

- **Upsert by natural key:** e.g. `(source, external_id)` or `(source, date, metric_type)`. Same run can be re-executed without creating duplicates.
- **Sources:** Use consistent internal names: `intervals_icu`, `garmin`, `myfitnesspal` (project rule: snake_case).
- **Failures:** Log failed ranges or last failed run; optional: store “sync_failed_since” and alert or retry next run.
