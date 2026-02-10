"""Pure prediction logic: 1RM (Epley), race time (Riegel), run PBs. No I/O."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any


def estimate_1rm_epley(weight_kg: float, reps: int) -> float:
    """Epley: 1RM = weight * (1 + reps/30). Use for reps 1-10."""
    if reps < 1 or weight_kg <= 0:
        return 0.0
    return weight_kg * (1.0 + reps / 30.0)


def predict_race_time_riegel(
    distance_km_known: float,
    time_seconds_known: float,
    distance_km_target: float,
) -> float:
    """Riegel: t2 = t1 * (d2/d1)^1.06. Returns predicted time in seconds."""
    if distance_km_known <= 0 or time_seconds_known <= 0 or distance_km_target <= 0:
        return 0.0
    return time_seconds_known * ((distance_km_target / distance_km_known) ** 1.06)


def predict_bench_1rm_from_sets(sets: list[dict]) -> float | None:
    """From list of {weight_kg, reps, exercise_name}, return max Epley 1RM for Bench."""
    return _max_1rm_from_sets(sets, _is_bench)


def predict_pullup_1rm_from_sets(sets: list[dict]) -> float | None:
    """From list of {weight_kg, reps, exercise_name}, return max Epley 1RM for Pull-up."""
    return _max_1rm_from_sets(sets, _is_pullup)


def _is_bench(name: str | None) -> bool:
    if not name:
        return False
    n = name.lower()
    return (
        ("bench" in n and "press" in n)
        or n.strip() == "bench"
        or n in ("barbell_bench_press", "bench_press")
    )


def _is_pullup(name: str | None) -> bool:
    if not name:
        return False
    n = name.lower()
    return (
        ("pull" in n and "up" in n)
        or "pullup" in n
        or "pull-up" in n
        or ("chin" in n and "up" in n)
        or "chin-up" in n
        or "chinup" in n
    )


def _is_run(act: dict[str, Any]) -> bool:
    atype = (act.get("activity_type") or act.get("type") or "").lower()
    return "run" in atype


def get_pb_5k_sec(activities: list[dict[str, Any]]) -> int | None:
    """Best 5k time (seconds) from runs in 4–6 km range."""
    best: int | None = None
    for a in activities:
        if not _is_run(a):
            continue
        dist = _float(a.get("distance_km"))
        dur = _int(a.get("duration_sec"))
        if dist is None or dur is None or not (4.0 <= dist <= 6.0):
            continue
        if best is None or dur < best:
            best = dur
    return best


def get_pb_10k_sec(activities: list[dict[str, Any]]) -> int | None:
    """Best 10k time (seconds) from runs in 8–12 km range."""
    best: int | None = None
    for a in activities:
        if not _is_run(a):
            continue
        dist = _float(a.get("distance_km"))
        dur = _int(a.get("duration_sec"))
        if dist is None or dur is None or not (8.0 <= dist <= 12.0):
            continue
        if best is None or dur < best:
            best = dur
    return best


def predict_best_5k_sec(activities: list[dict[str, Any]]) -> float | None:
    """Riegel-predicted 5k time (seconds) from best equivalent performance in activities."""
    best: float | None = None
    for a in activities:
        if not _is_run(a):
            continue
        dist = _float(a.get("distance_km"))
        dur = _int(a.get("duration_sec"))
        if dist is None or dur is None or dist <= 0 or dur <= 0:
            continue
        pred = predict_race_time_riegel(dist, float(dur), 5.0)
        if pred > 0 and (best is None or pred < best):
            best = pred
    return best


def predict_best_10k_sec(activities: list[dict[str, Any]]) -> float | None:
    """Riegel-predicted 10k time (seconds) from best equivalent performance."""
    best: float | None = None
    for a in activities:
        if not _is_run(a):
            continue
        dist = _float(a.get("distance_km"))
        dur = _int(a.get("duration_sec"))
        if dist is None or dur is None or dist <= 0 or dur <= 0:
            continue
        pred = predict_race_time_riegel(dist, float(dur), 10.0)
        if pred > 0 and (best is None or pred < best):
            best = pred
    return best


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


def _max_1rm_from_sets(
    sets: list[dict],
    name_filter: Callable[[str | None], bool],
) -> float | None:
    best: float | None = None
    for s in sets:
        name = s.get("exercise_name") or s.get("exerciseName")
        if not name_filter(name):
            continue
        w = s.get("weight_kg")
        r = s.get("reps")
        if w is None or r is None:
            continue
        try:
            est = estimate_1rm_epley(float(w), int(r))
            if best is None or est > best:
                best = est
        except (TypeError, ValueError):
            continue
    return best
