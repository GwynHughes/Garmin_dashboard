# Fitness Dashboard

Holistic fitness snapshot combining **Intervals.icu** (running, load), **Garmin** (sleep, HR, HRV, strength), and **MyFitnessPal** (nutrition) with up to 2 years of history, predictions, and AI-style recommendations.

## Setup

1. **Python 3.10+.** Create a venv and install:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   pip install -e ".[dev]"
   ```
2. **Env:** Copy `.env.example` to `.env` and set credentials (Intervals.icu, Garmin, optional MFP). See [.cursor/skills/api-expert/reference.md](.cursor/skills/api-expert/reference.md).

## Run

- **Sync data:** `python run_sync.py` (reads .env; skips sources without credentials).
- **Local dashboard (no server):** `python build_dashboard.py` then open `web/static/dashboard.html` in your browser. Re-run both after syncing to refresh.
- **Optional server:** `python -m web.server` then open http://localhost:8080 if you prefer a live API.

## Project layout

- **Plan / agents:** [.cursor/PLAN.md](.cursor/PLAN.md), [AGENTS.md](AGENTS.md)
- **api/** – Intervals.icu, Garmin, MyFitnessPal clients; `sync.py` orchestrates sync and cursors.
- **storage/** – SQLite schema and queries (leading-commas SQL).
- **core/** – Predictions (1RM Epley, race Riegel), recommendations (sleep + load + nutrition).
- **web/** – Minimal server and `static/` (HTML, CSS, JS).

## Garmin

Uses [python-garminconnect](https://github.com/cyberjunky/python-garminconnect). Auth via Garth; tokens in `~/.garminconnect`.

## Key metrics

- Predicted Bench Press 1RM, Pull-up 1RM (from Garmin strength)
- 5 km / 10 km PB and predicted best effort (from Intervals.icu runs)
- Sleep, HR, HRV (Garmin); nutrition (MFP); load and acute:chronic (Intervals.icu)
