# Fitness Expert – Reference

## Data sources

**Intervals.icu (running and load):**

- **Training load:** Use the load value Intervals.icu provides per activity (power-, HR-, or pace-derived; TSS-style). Aggregate by day/week for trends. No need to recompute TSS if the API returns it.
- **Activity types:** Distinguish run, ride (and others as needed). Filter by type for run-specific metrics (5 km, 10 km, HM/FM). Load from run/ride activities only for acute/chronic.
- **Running:** Use distance and duration (and pace/splits if available) to find race-like efforts (e.g. 5 km, 10 km) and to estimate current fitness for predictions. Use best recent efforts or time-trial data.

**Garmin Connect (strength for 1RM):**

- **Strength:** Bench Press and Pull-up data come from **Garmin Connect** (python-garminconnect). Use the library’s **Activities & Workouts** category to fetch strength activities. Identify exercises by activity type or name (e.g. "Bench Press", "Pull-up"). Extract **weight** and **reps** (and sets) from the activity payload; store per set for 1RM estimation.

---

## 1RM estimation (strength)

**Epley formula (default):**  
`1RM = weight × (1 + reps / 30)`  
Use when reps ≤ 10; reasonable for 1–10 reps.

**Brzycki alternative:**  
`1RM = weight × (36 / (37 - reps))`  
Also valid for low-rep sets.

**Rule:** Use the **highest estimated 1RM** from recent sessions (e.g. last 90 days) per exercise. If multiple sets in one session, take the set that yields the highest 1RM for that session, then max across sessions. Require at least one valid set (weight + reps) to show a prediction.

**Exercises in scope (Phase 2):** Bench Press, Pull-up. **Source:** Garmin Connect strength activities. Map activity type or name (e.g. "Bench Press", "Pull-up", "Pull up") to canonical exercise keys. Optional later: Squat, Deadlift (same source).

**Pull-up note:** Weight = bodyweight + added load (if logged). If only bodyweight, use bodyweight from MFP or manual input when available.

---

## Race-time and best-effort prediction (running)

**5 km and 10 km (required):**

- **Actual PB:** Maximum of historical race or time-trial activities in the correct distance band (e.g. 4.8–5.2 km for 5 km). Use activity type **run** and distance/duration from **Intervals.icu**.
- **Predicted best effort:** From recent run performances using equivalent performance or VDOT-style conversion:
  - **Option A (simple):** Use best pace from recent runs in a similar distance range (e.g. 3–6 km for 5 km prediction) and extrapolate to 5 km / 10 km with a simple pace–distance model (e.g. Riegel: `t2 = t1 × (d2/d1)^1.06`).
  - **Option B:** If threshold pace or VDOT is available (from Intervals.icu or derived), use it to predict 5 km/10 km times from standard tables or formulas.

**Output:** Store and display (a) **actual PB** (date + time), (b) **predicted best effort** (current fitness), (c) **source** (e.g. "from last 90 days" or "from threshold pace").

**Half/full marathon (optional, Phase 2 or later):** Same idea: actual PB from activities in distance band; predicted from Riegel or VDOT from recent runs/threshold.

---

## Load and trends

- **Daily/weekly load:** Sum of activity load (TSS or equivalent) per day and per week. Source: **Intervals.icu** activity list (load field) for run/ride activities.
- **Acute load (e.g. 7 days):** Rolling sum of last 7 days.
- **Chronic load (e.g. 42 days):** Rolling average of daily load over last 42 days (or 6 weeks).
- **Acute:chronic ratio:** Acute / chronic. Use for recommendations: e.g. ratio > 1.5 suggests "volume spike" or "prioritise recovery"; ratio in sweet spot (e.g. 0.8–1.2) may support "good week for a test".
- **Trend:** Weekly total or 7-day rolling average over time for charts in the app.

---

## Suggested metrics (from plan) – Phase 2 vs later

| Metric | Phase 2 | Notes |
|--------|---------|--------|
| Bench 1RM, Pull-up 1RM | Yes | Required |
| 5 km / 10 km PB + predicted best effort | Yes | Required |
| Weekly volume trend (run) | Yes | From activity load/distance |
| Acute:chronic load | Yes | For recommendations |
| Half/full marathon prediction | Optional | Same pattern as 5k/10k |
| FTP trend (cycling) | If user has ride data | From Intervals.icu power/FTP |
| TSS/CTL/ATL (cycling) | If user has ride data | Intervals.icu may expose or derive |
| Squat/Deadlift 1RM | Later | Same as Bench/Pull-up (Garmin strength) |
| Readiness score | Yes | Combine load + sleep + optional HRV; see sleep-expert |

---

## Recommendation rules (training)

Use these as templates; combine with sleep and nutrition in the full recommendation layer.

- **Volume spike:** Acute:chronic > 1.4–1.5 → "High recent load vs your usual. Consider easier days or a rest day."
- **Good week for a test:** Acute:chronic in range, no recent illness/sleep crash → "Fitness and fatigue are balanced. Good time for a 5k/10k test if you feel fresh."
- **Prioritise recovery:** Sustained high load + declining sleep (from sleep-expert) or low HRV → "Load is high and recovery signals are down. Prioritise sleep and easy days."
- **Build phase:** Chronic load trending up steadily, ratio not excessive → "You're building load sensibly. Keep consistency."
- **Fitness trend:** Show simple trend (e.g. "Fitness up over 4 weeks" or "Stable") from chronic load or race-prediction trend; feed into narrative, not just a number.

Inputs: load (acute, chronic, ratio), trend, and from other skills: sleep quality/consistency, HRV (optional), nutrition (optional). Output: short, actionable text for the app and AI layer.
