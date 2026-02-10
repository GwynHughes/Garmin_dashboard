"""Debug: list Garmin activities in a date range and show why strength might be missing.
Usage: set GARMIN_EMAIL and GARMIN_PASSWORD in .env (or env), then:
  python debug_garmin_strength.py [start_date] [end_date]
Default: 2026-02-01 to 2026-02-10 (covers Feb 6).
"""
from __future__ import annotations

import sys

from config import load_config


def main() -> None:
    start = "2026-02-01"
    end = "2026-02-10"
    if len(sys.argv) >= 2:
        start = sys.argv[1]
    if len(sys.argv) >= 3:
        end = sys.argv[2]

    cfg = load_config()
    email = cfg.get("GARMIN_EMAIL")
    password = cfg.get("GARMIN_PASSWORD")
    if not email or not password:
        print("Set GARMIN_EMAIL and GARMIN_PASSWORD in .env (in the project root)")
        sys.exit(1)

    from api.garmin import (
        GarminClient,
        _fetch_activities_by_date,
        _is_strength_activity,
        _parse_exercise_sets_response,
    )

    print(f"Connecting to Garmin and fetching activities {start} to {end} ...")
    client = GarminClient(email, password)
    activities = _fetch_activities_by_date(client._client, start, end)
    print(f"Activities count: {len(activities)}\n")

    if not activities:
        print("No activities returned. API may use a different response shape.")
        return

    for i, act in enumerate(activities):
        atype = act.get("activityType") or act.get("activityTypeDTO") or {}
        type_key = (atype.get("typeKey") or atype.get("key") or "") if isinstance(atype, dict) else str(atype)
        start_time = act.get("startTimeGMT") or act.get("startTime") or ""
        act_date = start_time[:10] if len(str(start_time)) >= 10 else ""
        name = act.get("activityName") or ""
        act_id = act.get("activityId") or act.get("activityUUID")
        is_strength = _is_strength_activity(act)
        print(f"  {i+1}. {act_date}  typeKey={type_key!r}  id={act_id}  is_strength={is_strength}")
        print(f"      name={name!r}")

        if is_strength and act_id is not None:
            try:
                sets_raw = client._client.get_activity_exercise_sets(act_id)
                parsed = _parse_exercise_sets_response(
                    sets_raw, str(act_id), act_date, name
                )
                # Show raw structure to inspect API (exercise name, weight unit)
                if isinstance(sets_raw, dict):
                    print(f"      [raw response keys]: {list(sets_raw.keys())}")
                    raw_list = sets_raw.get("exerciseSets") or sets_raw.get("sets") or sets_raw.get("activityExerciseSets")
                    if isinstance(raw_list, list) and raw_list and isinstance(raw_list[0], dict):
                        print(f"      [raw first set keys]: {list(raw_list[0].keys())}")
                        first = raw_list[0]
                        for k in ("exerciseName", "name", "exerciseId", "exerciseNameId", "weight", "weightKg", "weightInGrams", "exercises"):
                            if k in first:
                                v = first[k]
                                if k == "exercises" and isinstance(v, list) and v and isinstance(v[0], dict):
                                    print(f"        exercises[0] keys: {list(v[0].keys())}")
                                    print(f"        exercises[0] name/description: {v[0].get('name')!r}, {v[0].get('description')!r}")
                                else:
                                    print(f"        {k}={v!r}")
                print(f"      exercise sets: {len(parsed)} parsed")
                if parsed:
                    for s in parsed[:5]:
                        print(f"        - {s.get('exercise_name')}: {s.get('weight_kg')} kg x {s.get('reps')}")
                if not parsed and sets_raw:
                    print(f"      raw exerciseSets keys: {list(sets_raw.keys()) if isinstance(sets_raw, dict) else 'not a dict'}")
            except Exception as e:
                print(f"      get_activity_exercise_sets error: {e}")
        print()

    print("Done.")


if __name__ == "__main__":
    main()
