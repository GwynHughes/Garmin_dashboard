"""Unit tests for core.predictions. No I/O."""
import pytest

from core.predictions import (
    estimate_1rm_epley,
    predict_race_time_riegel,
    predict_bench_1rm_from_sets,
    predict_pullup_1rm_from_sets,
    get_pb_5k_sec,
    get_pb_10k_sec,
    predict_best_5k_sec,
    predict_best_10k_sec,
)


def test_estimate_1rm_epley_basic():
    assert estimate_1rm_epley(100, 5) == 100 * (1 + 5 / 30)
    assert estimate_1rm_epley(80, 1) == 80 * (1 + 1 / 30)


def test_estimate_1rm_epley_invalid():
    assert estimate_1rm_epley(0, 5) == 0.0
    assert estimate_1rm_epley(100, 0) == 0.0


def test_predict_race_time_riegel():
    # 5 km in 20 min -> 10 km prediction
    t_10 = predict_race_time_riegel(5.0, 20 * 60, 10.0)
    assert t_10 > 20 * 60
    assert 39 * 60 < t_10 < 45 * 60  # rough


def test_predict_race_time_riegel_invalid():
    assert predict_race_time_riegel(0, 100, 5) == 0.0
    assert predict_race_time_riegel(5, 0, 10) == 0.0


def test_predict_bench_1rm_from_sets():
    sets = [
        {"exercise_name": "Bench Press", "weight_kg": 80, "reps": 5},
        {"exercise_name": "Bench Press", "weight_kg": 70, "reps": 10},
    ]
    r = predict_bench_1rm_from_sets(sets)
    assert r is not None
    assert r == max(
        80 * (1 + 5 / 30),
        70 * (1 + 10 / 30),
    )


def test_predict_bench_1rm_no_match():
    sets = [{"exercise_name": "Squat", "weight_kg": 100, "reps": 3}]
    assert predict_bench_1rm_from_sets(sets) is None


def test_predict_pullup_1rm_from_sets():
    sets = [
        {"exercise_name": "Pull-up", "weight_kg": 70, "reps": 8},
    ]
    r = predict_pullup_1rm_from_sets(sets)
    assert r is not None
    assert r == 70 * (1 + 8 / 30)


def test_get_pb_5k_sec():
    activities = [
        {"activity_type": "run", "distance_km": 5.0, "duration_sec": 22 * 60},
        {"activity_type": "run", "distance_km": 5.2, "duration_sec": 21 * 60},
        {"activity_type": "ride", "distance_km": 20, "duration_sec": 3600},
    ]
    assert get_pb_5k_sec(activities) == 21 * 60
    assert get_pb_5k_sec([]) is None


def test_predict_best_5k_sec():
    activities = [
        {"activity_type": "run", "distance_km": 10.0, "duration_sec": 45 * 60},
    ]
    pred = predict_best_5k_sec(activities)
    assert pred is not None
    assert pred > 0
    assert pred < 45 * 60
