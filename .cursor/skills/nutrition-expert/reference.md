# Nutrition Expert – Reference

## MyFitnessPal diary data (from API)

- **Endpoint:** GET diary for a date; scope `diary`. Returns items including `diary_meal` entries with `nutritional_contents`: energy (calories), fat, protein, carbohydrate, sugar, fiber, etc. (fields depend on API version and user settings.)
- **Aggregation:** Sum all diary_meal entries for the day to get **daily totals**: calories, protein (g), carbs (g), fat (g). Store per date; use same units consistently (e.g. kcal, grams).
- **Missing or incomplete days:** If no diary data for a date, store nothing or a sentinel (e.g. `logged: false`). Do not treat missing as zero calories. In the app and recommendations, distinguish "not logged" from "logged, low intake." For trend charts, show only days with data or clearly label gaps.
- **Meal timing (optional):** If the API provides meal labels (e.g. Breakfast, Lunch) and timestamps, store them for "timing around key sessions" metrics later. If not available, daily totals only are sufficient for Phase 2.

---

## Targets (interpretation only; not prescriptive)

- **Protein:** Default **1.6 g per kg bodyweight** per day. **Default bodyweight 79 kg** when not from MFP measurements or manual input (so default protein target = 79 × 1.6 = 126.4 g/day). User can override with MFP measurements or app setting. Note in UI when using default: e.g. "target assumes 79 kg."
- **Calories:** User’s MFP goal if exposed by API; otherwise user-configured target or show actual and rolling average only. For Phase 2, prefer **actual vs target** when target is available; otherwise show actual and rolling average.
- **Carbs/fat:** Optional. If MFP returns them, show daily totals and optionally compare to user goals if the API provides them. No internal recommendation to change ratio unless the project owner adds explicit rules.

---

## Periodization (optional for Phase 2)

- **Concept:** Calorie or macro targets can vary by day type (e.g. higher calories on high-load days, lower on rest days). Requires training load from fitness-expert (e.g. acute load or "today’s load").
- **Simple rule (if implemented):** e.g. "target calories = base + (load_factor × daily_load)" or "protein target constant; calorie target +X% on high-load days." Define base and factors in config or reference; do not hardcode medical advice.
- **Phase 2:** Can ship with **no periodization** (single daily targets). Add periodization in Phase 3 or when the project owner defines the rule.

---

## Metrics to expose in the app

| Metric | Description | Source |
|--------|-------------|--------|
| Daily calories | Total kcal logged | Sum of diary_meal energy for date |
| Daily protein (g) | Total protein logged | Sum of diary_meal protein for date |
| Daily carbs / fat (g) | Optional | Sum from diary_meal if available |
| Calories vs target | Actual vs goal (if target exists) | Actual from MFP; target from MFP goal or user setting |
| Protein vs target | Actual vs goal (g or g/kg) | Actual from MFP; target from reference rule or user setting |
| Rolling average (e.g. 7d) | Smooth trend | Average of daily totals over last 7 days (only days with data) |
| Adequacy vs load | Narrative or simple score | Compare recent intake to recent training load (see recommendations) |

Drill-down: by date (daily breakdown), by week (totals or averages). Show "Not logged" for days with no data.

---

## Recommendation rules (nutrition)

Use these as templates; combine with fitness and sleep in the full recommendation layer.

- **Protein below target (recent days):** e.g. "Protein has been below your target on X of the last 7 days. Consider prioritising protein on rest days to support recovery."
- **Calories vs load:** If training load is high and calorie average is low: "Recent training load is high and calorie intake is on the lower side. Consider eating enough to support recovery." Do not prescribe a number unless the project owner adds a formula.
- **Consistency:** "You’ve logged food on X of the last 7 days." Encouragement when X is high; gentle nudge when low (no shaming).
- **Timing (optional, later):** If meal timing is stored and we have session times: "Most days you’ve eaten within 2 hours of your main session." Only if the project owner defines "main session" and timing window.

**Inputs:** Daily and rolling nutrition (calories, protein), targets (if any), training load from fitness-expert (e.g. acute or daily). **Output:** Short, actionable text. No medical or strict dietary advice. Combine with fitness and sleep recommendations in the app.

---

## Readiness / combined score (coordination)

The plan’s "readiness" or "green light" score can combine load (fitness-expert), sleep (sleep-expert), and nutrition. Nutrition contribution: e.g. "protein and calories adequate vs recent load" = green; "low protein or low calories vs high load" = amber. Define thresholds in config or with the project owner; keep logic in one place (e.g. core/recommendations.py) that uses all three expert outputs.
