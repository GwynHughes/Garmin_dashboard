"""Debug: fetch raw Garmin sleep for a date and print structure so we can fix the parser.
Usage: .venv\\Scripts\\python debug_garmin_sleep.py [date]
Default: yesterday (YYYY-MM-DD).
"""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta

from config import load_config


def _dump(obj, indent=0, max_len=200):
    """Print structure of nested dict/list; truncate long values."""
    prefix = "  " * indent
    if isinstance(obj, dict):
        for k, v in list(obj.items())[:25]:
            if isinstance(v, (dict, list)):
                print(f"{prefix}{k}:")
                _dump(v, indent + 1, max_len)
            else:
                s = str(v)
                print(f"{prefix}{k}: {s[:max_len]!r}" + ("..." if len(s) > max_len else ""))
    elif isinstance(obj, list):
        print(f"{prefix}[list len={len(obj)}]")
        if obj:
            print(f"{prefix}  [0]:")
            _dump(obj[0], indent + 2, max_len)
    else:
        print(f"{prefix}{type(obj).__name__}: {str(obj)[:max_len]!r}")


def main() -> None:
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    cdate = yesterday
    if len(sys.argv) >= 2:
        cdate = sys.argv[1]

    cfg = load_config()
    email = cfg.get("GARMIN_EMAIL")
    password = cfg.get("GARMIN_PASSWORD")
    if not email or not password:
        print("Set GARMIN_EMAIL and GARMIN_PASSWORD in .env")
        sys.exit(1)

    from api.garmin import GarminClient, _normalize_sleep

    print(f"Connecting to Garmin and fetching raw sleep for {cdate} ...")
    client = GarminClient(email, password)
    raw = client._client.get_sleep_data(cdate)
    print("\n--- Raw response (top-level keys) ---")
    if not raw:
        print("(empty or None)")
    elif isinstance(raw, dict):
        print("Keys:", list(raw.keys()))
        for key in list(raw.keys())[:15]:
            val = raw[key]
            print(f"\n  {key}:")
            if isinstance(val, (dict, list)):
                _dump(val, indent=2)
            else:
                print(f"    {val!r}")
    else:
        print(f"Type: {type(raw).__name__}", raw)

    print("\n--- Normalized (our parser output) ---")
    norm = _normalize_sleep(raw, cdate)
    if norm:
        for k, v in norm.items():
            print(f"  {k}: {v}")
    else:
        print("  (None – parser returned nothing)")

    print("\nDone.")


if __name__ == "__main__":
    main()
