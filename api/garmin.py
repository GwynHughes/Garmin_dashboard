"""Garmin Connect API client. Sleep, HR, HRV, strength activities."""
from __future__ import annotations

import logging
from datetime import date, timedelta
from typing import Any

logger = logging.getLogger(__name__)

SOURCE = "garmin"


class GarminClient:
    """Thin wrapper around garminconnect for sleep, HR, HRV, strength."""

    def __init__(self, email: str, password: str) -> None:
        from garminconnect import Garmin

        self._client = Garmin(email, password)
        self._client.login()

    def get_sleep_for_date(self, cdate: str) -> dict[str, Any] | None:
        """Sleep for one day. cdate YYYY-MM-DD. Returns normalized dict or None."""
        try:
            if hasattr(self._client, "get_sleep_data"):
                data = self._client.get_sleep_data(cdate)
            else:
                url = getattr(
                    self._client,
                    "garmin_connect_daily_sleep_url",
                    "/wellness-service/wellness/dailySleepData",
                )
                data = self._client.connectapi(url, params={"date": cdate})
            return _normalize_sleep(data, cdate)
        except Exception as e:
            logger.debug("No sleep data for %s: %s", cdate, e)
            return None

    def get_heart_rates_for_date(self, cdate: str) -> dict[str, Any] | None:
        """Heart rate for one day. Returns dict with restingHeartRate etc."""
        try:
            return self._client.get_heart_rates(cdate)
        except Exception as e:
            logger.debug("No HR data for %s: %s", cdate, e)
            return None

    def get_hrv_for_date(self, cdate: str) -> dict[str, Any] | None:
        """HRV for one day if available."""
        try:
            if hasattr(self._client, "get_hrv_data"):
                return self._client.get_hrv_data(cdate)
            url = getattr(self._client, "garmin_connect_hrv_url", "/hrv-service/hrv")
            return self._client.connectapi(url, params={"date": cdate})
        except Exception as e:
            logger.debug("No HRV data for %s: %s", cdate, e)
            return None

    def get_activities(self, start: str, end: str) -> list[dict[str, Any]]:
        """Strength activities in date range. Fetches exercise sets per activity for Bench/Pull-up."""
        try:
            activities = _fetch_activities_by_date(self._client, start, end)
            return _extract_strength_sets_with_exercise_sets(self._client, activities, start, end)
        except Exception as e:
            logger.warning("Activities fetch failed: %s", e)
            return []


def _to_int(val: Any) -> int | None:
    """Parse int from string or number; API often returns numbers as strings."""
    if val is None:
        return None
    if isinstance(val, int):
        return val
    if isinstance(val, float):
        return int(val)
    try:
        return int(val)
    except (TypeError, ValueError):
        return None


def _normalize_sleep(data: Any, cdate: str) -> dict[str, Any] | None:
    if not data or not isinstance(data, dict):
        return None
    # Nested object: Garmin uses dailySleepDTO (not dailySleepData)
    daily = (
        data.get("dailySleepDTO")
        or data.get("dailySleepData")
        or data.get("daily_sleep_dto")
        or data.get("sleep")
        or data
    )
    if isinstance(daily, list):
        daily = daily[0] if daily else {}
    if not isinstance(daily, dict):
        return None
    # Total sleep: API returns sleepTimeSeconds (often as string)
    total_sec = (
        _to_int(daily.get("totalSleepTime"))
        or _to_int(daily.get("totalSleepSeconds"))
        or _to_int(daily.get("sleepTimeSeconds"))
        or _to_int(daily.get("sleep_time_seconds"))
        or _to_int(daily.get("sleepDuration"))
        or _to_int(daily.get("sleep_duration"))
    )
    total_min = (total_sec // 60) if total_sec and total_sec > 0 else None
    if total_min is None:
        start_ts = _to_int(daily.get("sleepStartTimestampGMT") or daily.get("sleep_start_timestamp_gmt"))
        end_ts = _to_int(daily.get("sleepEndTimestampGMT") or daily.get("sleep_end_timestamp_gmt"))
        if start_ts is not None and end_ts is not None:
            total_min = max(0, (end_ts - start_ts) // 60)
    return {
        "sleep_date": cdate,
        "total_minutes": total_min,
        "deep_minutes": _min_from_sec(
            _to_int(daily.get("deepSleepSeconds") or daily.get("deep_sleep_seconds"))
        ),
        "light_minutes": _min_from_sec(
            _to_int(daily.get("lightSleepSeconds") or daily.get("light_sleep_seconds"))
        ),
        "rem_minutes": _min_from_sec(
            _to_int(daily.get("remSleepSeconds") or daily.get("rem_sleep_seconds"))
        ),
        "awake_minutes": _min_from_sec(
            _to_int(daily.get("awakeSleepSeconds") or daily.get("awake_sleep_seconds"))
        ),
        "bedtime_utc": daily.get("sleepStartTimestampGMT") or daily.get("sleep_start_timestamp_gmt"),
        "waketime_utc": daily.get("sleepEndTimestampGMT") or daily.get("sleep_end_timestamp_gmt"),
        "score": _sleep_score_from_daily(daily),
    }


def _sleep_score_from_daily(daily: dict[str, Any]) -> Any:
    """Extract overall sleep score from daily sleep object."""
    s = daily.get("sleepScore") or daily.get("overallSleepScore")
    if s is not None:
        return s
    scores = daily.get("sleep_scores")
    if isinstance(scores, dict):
        overall = scores.get("overall")
        if isinstance(overall, dict) and "value" in overall:
            return overall["value"]
    return None


def _min_from_sec(v: Any) -> int | None:
    if v is None:
        return None
    try:
        s = int(v)
        return s // 60 if s > 0 else None
    except (TypeError, ValueError):
        return None


def _normalize_activity_list(raw: Any) -> list[dict[str, Any]]:
    """Ensure we have a list of activities; API may return dict with activityList."""
    if isinstance(raw, list):
        return [x for x in raw if isinstance(x, dict)]
    if isinstance(raw, dict):
        return raw.get("activityList") or raw.get("activities") or []
    return []


def _fetch_activities_by_date(client: Any, start: str, end: str) -> list[dict[str, Any]]:
    """Fetch all activities in date range; unwrap activityList (API returns dict, not list)."""
    url = getattr(
        client,
        "garmin_connect_activities",
        "/activitylist-service/activities/search/activities",
    )
    all_activities: list[dict[str, Any]] = []
    start_idx = 0
    limit = 100
    while True:
        params = {"startDate": start, "endDate": end, "start": str(start_idx), "limit": str(limit)}
        raw = client.connectapi(url, params=params)
        chunk = _normalize_activity_list(raw)
        if not chunk:
            break
        all_activities.extend(chunk)
        if len(chunk) < limit:
            break
        start_idx += limit
    return all_activities


def _is_strength_activity(act: dict[str, Any]) -> bool:
    """True if activity looks like strength/resistance training (or possibly other/fitness_equipment)."""
    atype = act.get("activityType") or act.get("activityTypeDTO") or {}
    if isinstance(atype, dict):
        type_key = (atype.get("typeKey") or atype.get("key") or "").lower()
    else:
        type_key = str(atype).lower()
    if not type_key:
        return False
    return (
        "strength" in type_key
        or "weight" in type_key
        or "resistance" in type_key
        or "training" in type_key
        or type_key in ("other", "fitness_equipment")
    )


def _extract_strength_sets_with_exercise_sets(
    client: Any,
    activities: list[dict[str, Any]],
    start: str,
    end: str,
) -> list[dict[str, Any]]:
    """Fetch exercise sets for each strength activity and return flat list of sets."""
    sets_list: list[dict[str, Any]] = []
    for act in activities:
        if not _is_strength_activity(act):
            continue
        act_id = act.get("activityId") or act.get("activityUUID")
        if act_id is None:
            continue
        start_time = act.get("startTimeGMT") or act.get("startTime") or ""
        act_date = start_time[:10] if len(str(start_time)) >= 10 else ""
        if not act_date or act_date < start or act_date > end:
            continue
        try:
            if hasattr(client, "get_activity_exercise_sets"):
                raw = client.get_activity_exercise_sets(act_id)
            else:
                url = f"/activity-service/activity/{act_id}/exerciseSets"
                raw = client.connectapi(url)
            sets_list.extend(
                _parse_exercise_sets_response(raw, str(act_id), act_date, act.get("activityName"))
            )
        except Exception as e:
            logger.debug("No exercise sets for activity %s: %s", act_id, e)
    return sets_list


# Garmin typeKeys (e.g. BARBELL_BENCH_PRESS) -> friendly display names for dashboard/list
GARMIN_EXERCISE_DISPLAY_NAMES: dict[str, str] = {
    "BARBELL_BENCH_PRESS": "Bench Press",
    "BENCH_PRESS": "Bench Press",
    "PULL_UP": "Pull-up",
    "PULLUP": "Pull-up",
    "CHIN_UP": "Chin-up",
    "WEIGHTED_PULL_UP": "Pull-up",
    "WEIGHTED_CHIN_UP": "Chin-up",
}


def _name_from_exercise_obj(obj: Any) -> str:
    """Get display name from an exercise object (dict with name/description/title)."""
    if not isinstance(obj, dict):
        return ""
    raw = (
        obj.get("name")
        or obj.get("exerciseName")
        or obj.get("description")
        or obj.get("title")
        or obj.get("typeKey")
        or obj.get("exerciseType")
        or ""
    ).strip()
    # Use friendly name if we have a mapping (e.g. BARBELL_BENCH_PRESS -> Bench Press)
    return GARMIN_EXERCISE_DISPLAY_NAMES.get(raw, raw) if raw else ""


def _exercise_name_from_set(
    item: dict[str, Any],
    activity_name: str,
    exercise_list: list[dict[str, Any]] | None = None,
) -> str:
    """Extract exercise name from set item; Garmin uses nested 'exercises' per set."""
    # Per-set 'exercises' (list or single object) - this is what Garmin exerciseSets use
    exercises = item.get("exercises")
    if exercises is not None:
        if isinstance(exercises, list) and exercises:
            n = _name_from_exercise_obj(exercises[0])
            if n:
                return n
        if isinstance(exercises, dict):
            n = _name_from_exercise_obj(exercises)
            if n:
                return n
    name = (
        item.get("exerciseName")
        or item.get("name")
        or item.get("exerciseType")
        or item.get("categoryName")
    )
    if name:
        return str(name).strip()
    for key in ("exerciseDTO", "exercise", "exerciseInfo"):
        nested = item.get(key)
        if isinstance(nested, dict):
            n = _name_from_exercise_obj(nested)
            if n:
                return n
    set_id = item.get("exerciseId") or item.get("exerciseNameId") or item.get("exerciseTypeId")
    if set_id is not None and exercise_list:
        for ex in exercise_list:
            if not isinstance(ex, dict):
                continue
            if ex.get("exerciseId") == set_id or ex.get("id") == set_id or ex.get("exerciseTypeId") == set_id:
                n = _name_from_exercise_obj(ex)
                if n:
                    return n
    return activity_name or ""


def _weight_kg_from_set(item: dict[str, Any]) -> float | None:
    """Extract weight in kg; Garmin often returns weight in grams."""
    w = item.get("weightKg")
    if w is not None and isinstance(w, (int, float)):
        return float(w)
    g = item.get("weightInGrams")
    if g is not None and isinstance(g, (int, float)):
        return float(g) / 1000.0
    w = item.get("weight")
    if w is not None and isinstance(w, (int, float)):
        # Values like 60000, 80000 are grams (60 kg, 80 kg); small values are kg
        if w >= 500:
            return float(w) / 1000.0
        return float(w)
    return None


def _parse_exercise_sets_response(
    raw: Any,
    act_id: str,
    act_date: str,
    activity_name: str,
) -> list[dict[str, Any]]:
    """Parse exerciseSets API response into list of {external_id, activity_date, exercise_name, weight_kg, reps}."""
    out: list[dict[str, Any]] = []
    if not raw or not isinstance(raw, dict):
        return out
    sets_raw = raw.get("exerciseSets") or raw.get("sets") or raw.get("activityExerciseSets")
    if isinstance(raw, list):
        sets_raw = raw
    if not sets_raw or not isinstance(sets_raw, list):
        return out
    exercise_list = raw.get("exercises") or raw.get("exerciseList") or raw.get("exerciseTypes")
    if not isinstance(exercise_list, list):
        exercise_list = None
    for i, item in enumerate(sets_raw):
        if not isinstance(item, dict):
            continue
        name = _exercise_name_from_set(item, activity_name, exercise_list)
        w = _weight_kg_from_set(item)
        r = item.get("reps") or item.get("repetitions") or item.get("repetitionCount")
        if w is None or r is None:
            continue
        try:
            out.append({
                "external_id": f"{act_id}_{i}",
                "activity_date": act_date,
                "exercise_name": name,
                "weight_kg": float(w),
                "reps": int(r),
            })
        except (TypeError, ValueError):
            continue
    return out
