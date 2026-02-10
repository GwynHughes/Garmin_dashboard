"""Reset the Intervals.icu sync cursor so the next run_sync re-fetches activities.
Use this after fixing API auth or parser so the DB gets a full re-fetch.
"""
from __future__ import annotations

from storage.queries import delete_sync_cursor

INTERVALS_SOURCE = "intervals_icu"
ACTIVITY_CURSOR = "last_activity_date"


def main() -> None:
    delete_sync_cursor(INTERVALS_SOURCE, ACTIVITY_CURSOR)
    print("Intervals.icu sync cursor cleared. Next run_sync.py will re-fetch activities.")


if __name__ == "__main__":
    main()
