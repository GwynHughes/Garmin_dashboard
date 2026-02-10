---
name: nutrition-expert
description: Interprets MyFitnessPal and nutrition data for the fitness dashboard: macros, calories, periodization, and feeding into AI recommendations. Use when designing or implementing nutrition features or recommendations.
---

# Nutrition Expert

Use this skill when implementing **nutrition logic**, **metrics**, or **AI recommendations** that use MyFitnessPal (or other nutrition) data. Data comes from the MFP API via the api-expert sync (diary by date). For daily aggregation, targets, and recommendation templates see [reference.md](reference.md) in this directory.

## Principles

1. **Data only:** Interpret and display MFP data; do not prescribe specific diets or calorie numbers unless the project owner has defined a rule. Scope is data interpretation and app/recommendation logic, not medical or dietary advice.
2. **Missing ≠ zero:** Days with no diary data are "not logged"; do not treat as zero intake. In trends and recommendations, distinguish "not logged" from "logged, low intake."
3. **Single source:** Nutrition data from MyFitnessPal (synced storage). Use only fields and endpoints defined in the api-expert skill.
4. **Combine with load:** When giving recommendations, use training load from fitness-expert (e.g. acute load) so "adequacy" is relative to how much the user is training.

---

## Data meaning

- **Daily totals:** Sum all diary_meal entries for a date to get **calories** (kcal), **protein** (g), **carbs** (g), **fat** (g). Store per date; use consistent units.
- **Missing/incomplete:** If the API returns no diary for a date, do not store zeros. Store "no data" or omit; in the app show "Not logged" or leave blank. For rolling averages, use only days that have data (or label "e.g. 5 of 7 days logged").
- **Meal timing:** If the API provides meal labels or timestamps, they can be stored for optional "timing around key sessions" later. Phase 2 can ship with daily totals only.

See [reference.md](reference.md) for MFP response shape and aggregation details.

---

## Targets

- **Protein:** Default **1.6 g per kg bodyweight** per day. **Default bodyweight 79 kg** when not from MFP or user input (default target = 126 g/day). Override via MFP measurements or app setting. When using default, show e.g. "target assumes 79 kg."
- **Calories:** Prefer the user’s MFP goal if the API exposes it; otherwise allow a user-configured target or show only actual intake and trend (no target). Do not infer a calorie target from TDEE unless the project owner adds that rule.
- **Carbs/fat:** Optional. Show daily totals; compare to user goals only if the API or user provides goals.

---

## Periodization

- **Concept:** Vary calorie or macro targets by day type (e.g. higher calories on high-load days). Requires training load from fitness-expert.
- **Phase 2:** Can ship with **fixed daily targets** (no periodization). Add periodization in Phase 3 or when the project owner defines the rule (e.g. "base + load_factor × daily_load"). See [reference.md](reference.md).

---

## Metrics to expose in the app

- **Daily:** Calories (kcal), protein (g), optionally carbs and fat. Per-date drill-down.
- **Vs target:** Calories vs goal, protein vs goal (when target exists). Show shortfall or surplus; no judgmental wording.
- **Trends:** Rolling 7-day average (calories, protein); only days with data. Weekly view (totals or averages).
- **Adequacy vs load:** Narrative or simple indicator (e.g. "intake in line with recent load" / "intake low vs high load") using fitness-expert load. Contributes to combined readiness when used with sleep and fitness.

See [reference.md](reference.md) for the full metrics table and drill-down behaviour.

---

## AI recommendations (nutrition)

- **Inputs:** Daily and rolling nutrition (calories, protein), targets (if any), training load from fitness-expert.
- **Patterns:**  
  - Protein below target on recent days → suggest prioritising protein for recovery (short, actionable line).  
  - High load + low calorie average → suggest eating enough to support recovery (no specific number unless defined).  
  - Logging consistency → "Logged X of last 7 days" (encouragement or gentle nudge; no shaming).
- **Output:** Short, actionable text. No medical or strict dietary advice. Combine with fitness and sleep in the app’s recommendation layer.

See [reference.md](reference.md) for exact wording templates and readiness integration.

---

## Implementation notes

- **Storage:** One row per date (or per date + metric) for daily totals. Use source `myfitnesspal`; same leading-commas SQL style as rest of project. Store "logged" flag or null for missing days.
- **core/recommendations.py (or equivalent):** Nutrition recommendation logic takes (daily/rolling nutrition, targets, load); returns text or structured suggestion. Readiness logic can combine nutrition adequacy with sleep and load (coordinate with sleep-expert and fitness-expert).
- **Config:** User-editable or config-file targets (protein g or g/kg, calorie goal) if not taken from MFP. Document in reference or README.
