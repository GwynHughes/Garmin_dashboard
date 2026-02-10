# Sleep Expert – Reference

## Garmin sleep data (from api-expert sync)

- **Source:** Garmin Connect via python-garminconnect (Daily Health & Activity and/or Advanced Health Metrics). Check library source or `demo.py` for exact method (e.g. `get_sleep_data(date)`). Data is fetched and stored by api-expert; this skill defines how to **interpret** it.
- **Fields to use (when available):** Total sleep duration (minutes or hh:mm), sleep stages (deep, light, REM, awake if provided), sleep score or quality metric if the API returns one. Bedtime and waketime for consistency. Use whatever the Garmin library returns for the chosen method; map to internal names (e.g. `total_minutes`, `deep_minutes`, `awake_minutes`, `bedtime_utc`, `waketime_utc`).
- **Night definition:** One record per calendar night. Garmin typically attributes sleep to the date the sleep **ended** (wake date). Store by that date for consistency with "sleep last night." If the API uses start date, document and stick to one convention.
- **Missing or invalid:** If no data for a night, store nothing or `logged: false`. Do not treat as zero sleep. For trends and recommendations, distinguish "no data" from "short/poor sleep." Invalid or zero-duration records: treat as missing unless clearly a valid "very short nap" (project owner can refine).

---

## Consistency

- **Bedtime variance:** Standard deviation of bedtime (or sleep start) over the last 7 or 14 days (only nights with data). Lower = more consistent. Expose as "bedtime consistency" or "bedtime std dev (minutes)."
- **Wake variance:** Same for waketime (or sleep end). Optional if bedtime is the main lever.
- **Duration consistency:** Standard deviation of total sleep duration over 7/14 days. Optional; total sleep trend is often enough.
- **Store derived metrics:** Persist per-night values (total, stages, times) and optionally rolling consistency metrics (e.g. weekly std dev) so the app can show trends without recomputing.

---

## Recovery / readiness contribution

- **Sleep as input to readiness:** Combine with training load (fitness-expert) and nutrition (nutrition-expert). Sleep contribution examples:
  - **Good:** Total sleep ≥ 7 h (or user target), consistency acceptable (e.g. bedtime std dev &lt; 60 min), few awakenings.
  - **Poor:** Total &lt; 6 h, or high variance, or very low sleep score if available → downgrade readiness or flag "prioritise recovery."
- **Thresholds:** Use simple defaults (e.g. 7 h = adequate, &lt; 6 h = poor; 60 min bedtime std = "acceptable"). Make configurable or document in reference; project owner can tune.
- **Output:** Sleep does not define readiness alone; it is one input. The combined readiness logic (in core/recommendations or equivalent) uses sleep + load + nutrition per plan.

---

## Metrics to expose in the app

| Metric | Description | Source |
|--------|-------------|--------|
| Total sleep (last night) | Duration in h/min | Garmin sleep record for date |
| Sleep by stage (if available) | Deep, light, REM, awake | Garmin stages |
| Sleep score / quality | If API provides | Garmin |
| Bedtime / waketime | Last night | Garmin |
| 7-night average total sleep | Rolling average (nights with data only) | Derived |
| Bedtime consistency (e.g. 7d std dev) | Lower = more consistent | Derived |
| Trend | Total sleep over time (chart) | Per-night totals |

Drill-down: by date (single night), by week (averages and consistency). Show "No data" for missing nights.

---

## Recommendation rules (sleep)

- **Short sleep + high load:** "You've had short sleep recently and training load is high. Consider an easier day or prioritising sleep tonight."
- **Poor consistency:** "Bedtime has varied a lot this week. More consistent sleep times can help recovery."
- **Good sleep:** "Sleep looks good this week" (positive reinforcement when total and consistency are in range).
- **Missing data:** Do not recommend on nights with no data; use only logged nights for patterns.

**Inputs:** Per-night sleep (total, stages, times), consistency metrics, training load from fitness-expert. **Output:** Short, actionable text. Combine with fitness and nutrition in the app’s recommendation layer.

---

## Readiness (combined) coordination

The plan’s readiness score combines load (fitness-expert), sleep (sleep-expert), and nutrition (nutrition-expert). Sleep contributes: e.g. "sleep adequate and consistent" = green; "short or inconsistent sleep" = amber/red when load is high. Define in one place (e.g. core/recommendations.py) using thresholds above; coordinate with fitness-expert and nutrition-expert for the final readiness output.
