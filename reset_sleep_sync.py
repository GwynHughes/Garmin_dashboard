"""Reset the Garmin sleep sync cursor so the next run_sync re-fetches sleep.
Use this after parser changes so the DB gets updated with the new sleep format.
"""
from __future__ import annotations

from storage.queries import delete_sync_cursor

GARMIN_SOURCE = "garmin"
SLEEP_CURSOR = "last_sleep_date"


def main() -> None:
    delete_sync_cursor(GARMIN_SOURCE, SLEEP_CURSOR)
    print("Sleep sync cursor cleared. Next run_sync.py will re-fetch sleep (up to 2 years).")


if __name__ == "__main__":
    main()
