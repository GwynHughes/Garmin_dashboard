"""Print the last N strength activities from the database (default 5)."""
from __future__ import annotations

import sys

from storage.queries import get_last_strength_activities

GARMIN_SOURCE = "garmin"


def main() -> None:
    n = 5
    if len(sys.argv) > 1:
        try:
            n = max(1, int(sys.argv[1]))
        except ValueError:
            pass
    activities = get_last_strength_activities(GARMIN_SOURCE, limit=n)
    if not activities:
        print("No strength activities found in the database.")
        print("Run: python run_sync.py")
        return
    print(f"Last {len(activities)} strength activities:\n")
    for i, act in enumerate(activities, 1):
        print(f"  {i}. {act['activity_date']}  (id: {act['activity_id']})")
        for s in act["sets"]:
            name = (s.get("exercise_name") or "").strip() or "—"
            w = s.get("weight_kg")
            r = s.get("reps")
            print(f"      {name}: {w} kg × {r} reps")
        print()


if __name__ == "__main__":
    main()
