# Fitness Dashboard – Agent Instructions

This project uses a **plan-first, skill-second** workflow. Follow these instructions in every conversation.

## 1. Read the plan

- Open **`.cursor/PLAN.md`** for vision, data sources (Intervals.icu, Garmin, MyFitnessPal), key metrics, and **phases**.
- **Phase 1:** Develop the five project skills with the project owner. **Phase 2:** Build only after Phase 1 is complete.

## 2. Respect phases

- **Do not start implementation** (API clients, database, app, predictions, AI recommendations) until the project owner has **developed and agreed** all five skills in `.cursor/skills/`:
  - **api-expert** – Intervals.icu, Garmin (python-garminconnect), MyFitnessPal
  - **python-auditor** – Code structure, tests, security
  - **nutrition-expert** – MFP interpretation, macros, recommendations
  - **sleep-expert** – Garmin sleep, recovery, recommendations
  - **fitness-expert** – 1RM/race predictions, load, training recommendations
- If the user asks to “start building” or “implement” and any of these skills are still stubs, **redirect to developing those skills first**.

## 3. Use the right agent and skill

- **Planning, next steps, or “what should we do?”** → Use the **fitness-dashboard-lead** agent (`.cursor/agents/fitness-dashboard-lead.md`). It orchestrates and delegates.
- **API/sync/auth work** → **api-expert** agent + **api-expert** skill.
- **Code review or Python standards** → **python-auditor** agent + **python-auditor** skill.
- **Nutrition logic or UI** → **nutrition-expert** agent + **nutrition-expert** skill.
- **Sleep logic or UI** → **sleep-expert** agent + **sleep-expert** skill.
- **Metrics, predictions, training recommendations** → **fitness-expert** agent + **fitness-expert** skill.

When a skill is still a stub, the corresponding agent should **develop the skill with the user** (propose scope, definitions, examples) and **not** implement production code that depends on it.

## 4. Apply project rules

- **Always:** `.cursor/rules/project-overview.mdc` (context and phase discipline).
- **When editing Python or APIs:** `.cursor/rules/python-and-apis.mdc` (secrets, Garmin, SQL style).
- **When writing SQL or data logic:** `.cursor/rules/data-and-sql.mdc` (leading commas to the left, 2 years history).

## 5. Garmin reference

- Use the [python-garminconnect](https://github.com/cyberjunky/python-garminconnect) library; auth via Garth, tokens in `~/.garminconnect`. See PLAN.md for link and categories.

## Summary

- **Plan:** `.cursor/PLAN.md`
- **Phase 1 before Phase 2.** Develop all five skills with the project owner, then build.
- **Agents:** lead + api, python-auditor, nutrition, sleep, fitness experts in `.cursor/agents/`.
- **Skills:** `.cursor/skills/<name>/SKILL.md` – use them once developed; if stub, develop with user first.
