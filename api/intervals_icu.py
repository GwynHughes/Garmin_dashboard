"""Intervals.icu API client via REST. Running and training load only (strength from Garmin)."""
from __future__ import annotations

import logging
from datetime import date
from typing import Any

import requests

logger = logging.getLogger(__name__)

SOURCE = "intervals_icu"
BASE_URL = "https://intervals.icu"


def fetch_activities(
    athlete_id: str,
    api_key: str,
    start_date: date,
    end_date: date,
) -> list[dict[str, Any]]:
    """Fetch activities (run/ride) for date range. Returns list of dicts with normalized keys."""
    activities: list[dict[str, Any]] = []
    # Intervals.icu: Basic auth username is literal "API_KEY", password is your API key
    auth = ("API_KEY", api_key)
    url = f"{BASE_URL}/api/v1/athlete/{athlete_id}/activities"
    params = {
        "oldest": start_date.isoformat(),
        "newest": end_date.isoformat(),
    }
    try:
        resp = requests.get(url, auth=auth, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        logger.exception("Intervals.icu fetch failed: %s", e)
        raise

    if not isinstance(data, list):
        data = data.get("activities", data.get("data", [])) if isinstance(data, dict) else []

    for act in data:
        if not isinstance(act, dict):
            continue
        adate_str = act.get("startDate") or act.get("date") or act.get("start_date") or ""
        if not adate_str:
            continue
        try:
            d = date.fromisoformat(str(adate_str)[:10])
        except (ValueError, TypeError):
            continue
        if start_date <= d <= end_date:
            act_type = (act.get("type") or act.get("activityType") or "").strip().lower()
            if act_type not in ("run", "ride", "cycling", "running"):
                continue
            name = act.get("name") or act.get("title") or ""
            raw_dist = _float(act.get("distance") or act.get("distance_km") or act.get("length"))
            # API may return distance in meters (e.g. 5000 for 5k); convert to km if > 100
            dist = (raw_dist / 1000.0) if raw_dist is not None and raw_dist > 100 else raw_dist
            duration = _int(
                act.get("duration")
                or act.get("duration_sec")
                or act.get("moving_time")
                or act.get("moving_duration_sec")
                or act.get("time")
            )
            load_val = _float(
                act.get("tss")
                or act.get("load")
                or act.get("TSS")
                or act.get("icu_training_load")
                or act.get("training_load")
            )
            external_id = str(act.get("id") or act.get("activityId") or f"{adate_str}_{name}")
            activities.append({
                "external_id": external_id,
                "activity_date": d.isoformat(),
                "activity_type": "run" if "run" in act_type else "ride",
                "name": name,
                "distance_km": dist,
                "duration_sec": duration,
                "load": load_val,
            })
    return activities


def _float(v: Any) -> float | None:
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _int(v: Any) -> int | None:
    if v is None:
        return None
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None
