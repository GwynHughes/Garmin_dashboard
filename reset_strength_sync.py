"""Reset the Garmin strength sync cursor so the next run_sync re-fetches strength activities.
Use this after parser changes (e.g. exercise names, weight units) so the DB gets updated.
"""
from __future__ import annotations

from storage.queries import delete_sync_cursor

GARMIN_SOURCE = "garmin"
STRENGTH_CURSOR = "last_strength_date"


def main() -> None:
    delete_sync_cursor(GARMIN_SOURCE, STRENGTH_CURSOR)
    print("Strength sync cursor cleared. Next run_sync.py will re-fetch the last 90 days of strength.")


if __name__ == "__main__":
    main()
