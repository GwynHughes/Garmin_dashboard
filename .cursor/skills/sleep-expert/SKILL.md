---
name: sleep-expert
description: Interprets Garmin sleep data (stages, duration, consistency) and links sleep to recovery and AI recommendations. Use when designing or implementing sleep features or readiness/recommendations.
---

# Sleep Expert

Use this skill when implementing **sleep metrics**, **consistency**, **recovery/readiness**, or **AI recommendations** that use Garmin sleep. Data comes from Garmin Connect via the api-expert sync (sleep by date). For field mapping, consistency formulas, and recommendation templates see [reference.md](reference.md) in this directory.

## Principles

1. **Single source:** Sleep data from Garmin only, as provided by the api-expert integration. Do not assume fields or endpoints not in the api-expert skill; check the library for exact method and response shape.
2. **Missing ≠ zero:** Nights with no data are "not logged"; do not treat as zero sleep. In trends and recommendations, use only nights with data; distinguish "no data" from "short/poor sleep."
3. **One record per night:** Store by the date the sleep is attributed to (typically wake date). Use one convention project-wide.
4. **Combine with load:** Sleep recommendations and readiness use training load from fitness-expert (e.g. "short sleep + high load → suggest recovery").

---

## Data meaning

- **Per-night fields:** Total sleep duration (minutes or hours), sleep stages (deep, light, REM, awake) if the API returns them, sleep score or quality if available, bedtime and waketime for consistency. Map Garmin’s field names to internal names (e.g. `total_minutes`, `deep_minutes`, `bedtime_utc`, `waketime_utc`). See [reference.md](reference.md).
- **Night definition:** One record per calendar night; use wake date (or start date) consistently. Store so the app can show "last night" and historical nights.
- **Missing/invalid:** No data for a night → store nothing or `logged: false`. Zero-duration or invalid records → treat as missing unless clearly valid. Do not infer sleep from other sources.

---

## Consistency

- **Bedtime consistency:** Standard deviation of bedtime (or sleep start) over the last 7 or 14 days (nights with data only). Lower = more consistent. Expose as "bedtime consistency" or std dev in minutes.
- **Optional:** Wake time variance, or duration variance. Total sleep trend (rolling average) is a minimum for Phase 2.
- **Storage:** Persist per-night values; optionally persist rolling consistency (e.g. weekly) for the app. Use leading-commas SQL; source `garmin`.

See [reference.md](reference.md) for formulas and storage notes.

---

## Recovery / readiness

- **Sleep as input:** "Adequate" sleep: e.g. total ≥ 7 h (configurable). "Poor": e.g. total &lt; 6 h, or high bedtime variance (e.g. std dev &gt; 60 min), or low sleep score if available.
- **Readiness:** Sleep is one input to the combined readiness score (with load and nutrition). Good sleep + acceptable load + adequate nutrition → green; short/inconsistent sleep + high load → amber or "prioritise recovery." Thresholds in config or reference; single place for combined logic (e.g. core/recommendations.py).

---

## Metrics to expose in the app

- **Last night:** Total sleep (h/min), stages if available, sleep score if available, bedtime/waketime.
- **Trends:** 7-night average total sleep (nights with data only); bedtime consistency (e.g. 7d std dev); chart of total sleep over time.
- **Drill-down:** By date (single night), by week (averages and consistency). Show "No data" for missing nights.

See [reference.md](reference.md) for the full metrics table.

---

## AI recommendations (sleep)

- **Inputs:** Per-night sleep (total, stages, times), consistency metrics, training load from fitness-expert.
- **Patterns:**  
  - Short sleep + high load → suggest easier day or prioritise sleep.  
  - High bedtime variance → suggest more consistent bedtimes.  
  - Good sleep and consistency → positive reinforcement.  
  - Do not recommend on missing data; use only logged nights.
- **Output:** Short, actionable text. Combine with fitness and nutrition in the app’s recommendation layer.

See [reference.md](reference.md) for exact wording templates and readiness integration.

---

## Implementation notes

- **Storage:** One row per night (date = wake date or agreed convention). Fields: total_minutes, deep_minutes (optional), awake_minutes (optional), bedtime_utc, waketime_utc (optional), score (optional). Source `garmin`. Use leading-commas SQL.
- **core/recommendations.py (or equivalent):** Sleep recommendation logic and sleep’s contribution to combined readiness. Consumes (per-night sleep, consistency, load); coordinates with fitness-expert and nutrition-expert for final readiness.
- **Config:** Default thresholds (e.g. 7 h adequate, 6 h poor, 60 min bedtime std) in config or reference; project owner can tune.
