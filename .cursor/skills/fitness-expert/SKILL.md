---
name: fitness-expert
description: Interprets training data, 1RM and race-time estimation, load metrics, and periodization for the fitness dashboard. Use when implementing predictions, metrics, or AI training recommendations.
---

# Fitness Expert

Use this skill when implementing **predictions** (1RM, race times), **training load and trends**, or **training-related AI recommendations**. **Running** data and **training load** come from Intervals.icu; **strength** data (Bench Press, Pull-up) come from Garmin Connect. For formulas, data mapping, and recommendation templates see [reference.md](reference.md) in this directory.

## Principles

1. **Single source of truth:** Running and load from Intervals.icu; strength (Bench, Pull-up) from Garmin Connect. Do not assume fields or endpoints not in the api-expert skill.
2. **Conservative predictions:** Require enough data before showing a prediction (e.g. at least one valid strength set for 1RM; recent runs for race prediction). Show "Insufficient data" or hide the metric when not applicable.
3. **Transparency:** Store and display both **actual PB** and **predicted** values where relevant (e.g. 5 km actual PB vs predicted best effort). Indicate data window (e.g. "Last 90 days").
4. **Recommendations:** Training recommendations use load, trend, and (when combined) sleep and HRV. Keep messages short and actionable; no medical or prescriptive advice.

---

## Required metrics (Phase 2)

### Strength: Predicted 1RM

- **Bench Press 1RM** and **Pull-up 1RM.**  
  **Source:** Strength activities/workouts from **Garmin Connect** (python-garminconnect). Identify exercise by activity type or name (e.g. "Bench Press", "Pull-up"). Extract weight and reps per set from the Garmin activity payload.  
  **Formula:** Epley `1RM = weight × (1 + reps/30)` (or Brzycki; see reference). Use highest estimated 1RM from recent sessions (e.g. last 90 days). For Pull-up, weight = bodyweight + added load if logged.  
  **Output:** One number per exercise (kg or lb from source); "Insufficient data" if no valid sets.

### Running: 5 km and 10 km

- **Actual PB:** Best time from activities in the correct distance band (e.g. 4.8–5.2 km for 5 km). Use **run** activities, distance and duration from **Intervals.icu**.
- **Predicted best effort:** From recent run performances. Use Riegel-style extrapolation `t2 = t1 × (d2/d1)^1.06` from a recent best effort in a similar range, or threshold/VDOT if available (see reference).  
  **Output:** PB (date + time), predicted time, and data window. "Insufficient data" if no suitable runs.

---

## Load and trends

- **Daily/weekly load:** Sum of activity load (TSS or equivalent) per day and per week. **Source:** Intervals.icu activities (running/riding load only; strength load from Garmin is optional for load if available).
- **Acute load:** Rolling 7-day sum. **Chronic load:** Rolling 42-day average of daily load.
- **Acute:chronic ratio:** Acute / chronic. Use for recommendations (e.g. ratio > 1.4–1.5 → volume spike; 0.8–1.2 + good recovery → good week for a test).
- **Trend:** Expose weekly total or 7-day rolling average over time for the app charts.

---

## Suggested metrics (optional in Phase 2)

- **Half/full marathon:** Same pattern as 5 km/10 km (actual PB from distance band + predicted from recent efforts or VDOT).
- **Cycling (if user has ride data):** FTP trend, TSS/CTL/ATL from Intervals.icu where available.
- **Squat/Deadlift 1RM:** Same as Bench/Pull-up (from Garmin strength activities) once exercise mapping is added.
- **Readiness:** Combined score using load + sleep (+ optional HRV); coordinate with sleep-expert for sleep part.

See [reference.md](reference.md) for the full table and notes.

---

## AI recommendations (training)

- **Inputs:** Acute load, chronic load, acute:chronic ratio, load trend; and from other skills: sleep quality/consistency, HRV (optional).
- **Patterns:**  
  - Volume spike (ratio high) → suggest easier days or rest.  
  - Balanced ratio + good recovery → suggest "good week for a test" (e.g. 5k/10k).  
  - High load + poor sleep/HRV → suggest prioritise recovery and easy days.  
  - Steady build → positive reinforcement ("building sensibly").  
- **Output:** Short, actionable text. No medical advice. Combine with nutrition and sleep recommendations in the app’s recommendation layer.

See [reference.md](reference.md) for exact rule templates and wording.

---

## Data mapping

- **Intervals.icu (running and load):** Filter activities by type (run, ride). Use **run** activities for 5 km/10 km: distance and duration (and pace if available) to find race-like efforts and to feed Riegel/VDOT prediction. Use the **load** value provided per activity for acute/chronic and trends; do not recompute TSS unless the API does not provide it.
- **Garmin Connect (strength):** Use strength activities/workouts from the library’s Activities & Workouts category. Map activity type or name to canonical exercise (Bench Press, Pull-up). Extract weight and reps per set from the Garmin payload; store per set for 1RM. See api-expert for which methods to call.

---

## Implementation notes

- **core/predictions.py** (or equivalent): Pure functions for 1RM from (weight, reps), race prediction from (distance, time) or (threshold_pace). Inputs from storage layer; no direct API calls.
- **core/recommendations.py** (or equivalent): Training recommendation logic taking load metrics + optional sleep/HRV; returns text or structured suggestion.
- **Storage:** Persist PBs, predicted values, and load aggregates by date so the app can show history and drill-down. Use leading-commas SQL per project rules.
