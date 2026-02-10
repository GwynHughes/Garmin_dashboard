# Fitness Dashboard – Project Plan

## Vision

Build a **holistic fitness snapshot** that combines training (Intervals.icu), sleep (Garmin), and nutrition (MyFitnessPal) into one HTML web app. Use up to **2 years of historical data** for trends, predictions, and **AI-driven recommendations** to improve performance and habits.

---

## Data Sources

| Source | Purpose | Notes |
|--------|---------|--------|
| **Intervals.icu** | Running, training load | Run activities (5 km/10 km), TSS/load for acute:chronic and trends |
| **Garmin Connect** | Sleep, HR, HRV, strength | Sleep, heart rate, HRV; **strength activities** (Bench Press, Pull-up) for 1RM. Use [python-garminconnect](https://github.com/cyberjunky/python-garminconnect) (Garth OAuth). Daily Health, Advanced Health, Activities & Workouts |
| **MyFitnessPal** | Food & nutrition | Logs, macros, calories; API/export TBD |

**Garmin head start:** `pip install garminconnect`; auth via Garth (tokens in `~/.garminconnect`). See repo README for categories (Daily Health, Advanced Health Metrics, Historical Data, etc.).

---

## Key Metrics (Required)

- **Predicted Bench Press 1RM** – from strength activities in Garmin Connect (or manual input)
- **Predicted Pull-up 1RM** – same (Garmin Connect strength)
- **5 km personal best** – actual PB + predicted best effort
- **10 km personal best** – actual PB + predicted best effort

---

## Suggested Additional Metrics

- **Running:** predicted half/full marathon time, weekly volume trend, acute:chronic load
- **Cycling (if applicable):** FTP trend, TSS/CTL/ATL, form
- **Strength:** squat/deadlift 1RM estimates, volume per muscle group
- **Recovery:** sleep consistency vs. performance, HRV trend, readiness score
- **Nutrition:** protein and calorie adequacy vs. training load, timing around key sessions
- **Overall:** single “readiness” or “green light” score combining load, sleep, nutrition

---

## Deliverables

1. **Data pipeline:** Sync from Intervals.icu, Garmin (sleep), MyFitnessPal; store historically (e.g. SQLite/Postgres) with up to 2 years backfill where APIs allow.
2. **HTML web app:** Drill-down by date, metric, and source; charts and tables; clear narrative for “today” vs “this week” vs “trends.”
3. **Predictions:** Models or heuristics for 1RMs, 5 km/10 km best effort, and any other agreed metrics.
4. **AI recommendations:** Context-aware suggestions (e.g. “sleep down + high load → reduce intensity”) and “what you’re doing wrong / how to improve” based on combined data.

---

## Phases

### Phase 0: Cursor setup (current)

- [x] `.cursor` plan (this file)
- [x] Rules, skill stubs, and agents
- **Do not start build until Phase 1 is complete.**

### Phase 1: Develop skills with project owner (before build)

Develop and lock content for these **project skills** (in `.cursor/skills/`) with the project owner:

| Skill | Purpose |
|-------|--------|
| **api-expert** | Design and implement integrations for Intervals.icu, Garmin (python-garminconnect), MyFitnessPal; auth, rate limits, error handling, idempotent sync |
| **python-auditor** | Code review and standards for this repo: structure, tests, type hints, security (secrets, env), performance |
| **nutrition-expert** | Interpret MFP data, macro targets, calorie periodization, and how to feed recommendations into the app and AI |
| **sleep-expert** | Interpret Garmin sleep (stages, duration, consistency), link to recovery/readiness and recommendations |
| **fitness-expert** | Training load, 1RM and race-time estimation, periodization basics, and which metrics to expose in the app and to the AI |

Outcome: each skill’s `SKILL.md` (and any reference docs) is agreed and committed before implementation.

### Phase 2: Build

- API clients and sync jobs (respecting api-expert skill)
- Storage schema and backfill (2 years where possible)
- Prediction logic for 1RMs and 5 km/10 km (fitness-expert)
- HTML app: dashboards, filters, drill-through, historical views
- AI recommendation layer using combined fitness, sleep, and nutrition (all three expert skills)
- Python code audited per python-auditor skill

### Phase 3: Iterate

- Refine metrics and recommendations based on use
- Add or adjust suggested metrics from the list above

---

## Tech Assumptions (to confirm in Phase 1)

- **Backend:** Python 3.x (Garmin library is Python).
- **Storage:** Local or cloud DB (e.g. SQLite for MVP, Postgres if needed); SQL style: **leading commas to the left** (Snowflake-style).
- **Frontend:** HTML/CSS/JS (static or simple server); no framework required initially.
- **Secrets:** Env vars or secret manager; never commit credentials.

---

## References

- Garmin Connect Python: https://github.com/cyberjunky/python-garminconnect
- Intervals.icu: https://intervals.icu/api-docs.html ; forum [API access](https://forum.intervals.icu/t/api-access-to-intervals-icu/609), [OAuth](https://forum.intervals.icu/t/intervals-icu-oauth-support/2759) ; Python lib: https://py-intervalsicu.readthedocs.io/
- MyFitnessPal: Official API https://myfitnesspalapi.com/docs (OAuth2, diary GET); Premium CSV export as fallback (see api-expert skill)
