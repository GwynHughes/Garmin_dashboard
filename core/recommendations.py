"""Combine fitness, sleep, nutrition for AI-style recommendations. No I/O in pure helpers."""
from __future__ import annotations


def get_recommendations(
    acute_load: float,
    chronic_load: float,
    sleep_total_last_night: float | None,
    sleep_7d_avg: float | None,
    protein_7d_avg: float | None,
    protein_target_g: float | None,
    calories_7d_avg: float | None,
) -> list[str]:
    """Return short actionable recommendation strings. Inputs from storage/aggregates."""
    out: list[str] = []
    if chronic_load and chronic_load > 0:
        ratio = acute_load / chronic_load
        if ratio > 1.45:
            out.append(
                "High recent load vs your usual. Consider easier days or a rest day."
            )
        elif 0.8 <= ratio <= 1.2 and (sleep_7d_avg or 0) >= 7:
            out.append(
                "Fitness and fatigue are balanced. Good time for a 5k/10k test if you feel fresh."
            )
    if (sleep_total_last_night or 0) < 6 and acute_load > 0:
        out.append(
            "You've had short sleep recently and training load is high. "
            "Consider prioritising sleep tonight or an easier day."
        )
    if protein_target_g and protein_7d_avg is not None and protein_7d_avg < protein_target_g * 0.9:
        out.append(
            "Protein has been below your target recently. Consider prioritising protein to support recovery."
        )
    if acute_load > 0 and calories_7d_avg is not None and calories_7d_avg < 1800:
        out.append(
            "Recent training load is high and calorie intake is on the lower side. Consider eating enough to support recovery."
        )
    if not out:
        out.append("Keep consistency. Things look in line with your targets.")
    return out
