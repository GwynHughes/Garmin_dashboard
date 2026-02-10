"""Build summary payload from storage (used by server and static build)."""
from __future__ import annotations

from datetime import date, timedelta


def get_summary_data() -> dict:
    """Load from DB and return summary + recommendations. No server required."""
    from storage.queries import (
        get_activities,
        get_sleep,
        get_strength_sets,
        get_nutrition_daily,
    )
    from core.predictions import (
        predict_bench_1rm_from_sets,
        predict_pullup_1rm_from_sets,
        get_pb_5k_sec,
        get_pb_10k_sec,
        predict_best_5k_sec,
        predict_best_10k_sec,
    )
    from core.recommendations import get_recommendations

    end = date.today()
    start = end - timedelta(days=30)
    start_s = start.isoformat()
    end_s = end.isoformat()

    activities = get_activities("intervals_icu", start_s, end_s)
    sleep = get_sleep("garmin", start_s, end_s)
    strength = get_strength_sets("garmin", start_s, end_s)
    nutrition = get_nutrition_daily("myfitnesspal", start_s, end_s)

    bench_1rm = predict_bench_1rm_from_sets(strength)
    pullup_1rm = predict_pullup_1rm_from_sets(strength)

    pb_5k_sec = get_pb_5k_sec(activities)
    pb_10k_sec = get_pb_10k_sec(activities)
    predicted_5k_sec = predict_best_5k_sec(activities)
    predicted_10k_sec = predict_best_10k_sec(activities)

    load_by_date: dict[str, float] = {}
    for a in activities:
        adate = a.get("activity_date")
        load_val = a.get("load")
        if adate and load_val is not None:
            load_by_date[adate] = load_by_date.get(adate, 0) + float(load_val)
    acute_load = sum(
        load_by_date.get((end - timedelta(days=i)).isoformat(), 0)
        for i in range(7)
    )
    chronic_load = (
        sum(
            load_by_date.get((end - timedelta(days=i)).isoformat(), 0)
            for i in range(42)
        )
        / 42.0
    )
    total_load_14 = sum(
        load_by_date.get((end - timedelta(days=i)).isoformat(), 0)
        for i in range(14)
    )
    ac_ratio = (acute_load / chronic_load) if chronic_load and chronic_load > 0 else None

    sleep_avg_min = None
    if sleep:
        mins = [s.get("total_minutes") for s in sleep if s.get("total_minutes")]
        sleep_avg_min = sum(mins) / len(mins) if mins else None
    sleep_last_night_min = sleep[0].get("total_minutes") if sleep else None
    sleep_7d_hours = (sleep_avg_min / 60.0) if sleep_avg_min else None
    sleep_last_night_hours = (sleep_last_night_min / 60.0) if sleep_last_night_min else None

    protein_avg = None
    calories_avg = None
    if nutrition:
        p = [n.get("protein_g") for n in nutrition if n.get("protein_g")]
        protein_avg = sum(p) / len(p) if p else None
        c = [n.get("calories_kcal") for n in nutrition if n.get("calories_kcal")]
        calories_avg = sum(c) / len(c) if c else None
    protein_target_g = 79 * 1.6

    recs = get_recommendations(
        acute_load=acute_load,
        chronic_load=chronic_load,
        sleep_total_last_night=sleep_last_night_hours,
        sleep_7d_avg=sleep_7d_hours,
        protein_7d_avg=protein_avg,
        protein_target_g=protein_target_g,
        calories_7d_avg=calories_avg,
    )

    return {
        "bench_1rm_kg": round(bench_1rm, 1) if bench_1rm else None,
        "pullup_1rm_kg": round(pullup_1rm, 1) if pullup_1rm else None,
        "activities_count_30d": len(activities),
        "sleep_last_night_min": round(sleep_last_night_min, 0) if sleep_last_night_min else None,
        "sleep_7d_avg_min": round(sleep_avg_min, 0) if sleep_avg_min else None,
        "protein_7d_avg_g": round(protein_avg, 0) if protein_avg else None,
        "load_14d": round(total_load_14, 1),
        "acute_load": round(acute_load, 1),
        "chronic_load": round(chronic_load, 1) if chronic_load is not None else 0.0,
        "ac_ratio": round(ac_ratio, 2) if ac_ratio is not None else None,
        "pb_5k_sec": pb_5k_sec,
        "pb_10k_sec": pb_10k_sec,
        "predicted_5k_sec": round(predicted_5k_sec, 0) if predicted_5k_sec else None,
        "predicted_10k_sec": round(predicted_10k_sec, 0) if predicted_10k_sec else None,
        "recommendations": recs,
    }
