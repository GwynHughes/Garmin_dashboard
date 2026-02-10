"""MyFitnessPal API client. Diary (nutrition) by date. OAuth2 tokens from env."""
from __future__ import annotations

import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)

SOURCE = "myfitnesspal"

# MFP API base (v2); adjust if docs specify different domain
MFP_DIARY_URL = "https://api.myfitnesspal.com/v2/diary"


def fetch_diary(
    access_token: str,
    user_id: str,
    diary_date: str,
) -> dict[str, Any] | None:
    """GET diary for one date. Returns aggregated calories, protein, carbs, fat or None."""
    headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}
    params = {"date": diary_date}
    try:
        resp = requests.get(
            f"{MFP_DIARY_URL}/{user_id}",
            headers=headers,
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        logger.warning("MFP diary fetch failed for %s: %s", diary_date, e)
        return None

    return _aggregate_diary(data, diary_date)


def _aggregate_diary(data: Any, diary_date: str) -> dict[str, Any] | None:
    """Sum diary_meal entries to daily totals."""
    if not data or not isinstance(data, dict):
        return None
    items = data.get("items") or data.get("diary_meals") or []
    if not items:
        return {"diary_date": diary_date, "calories_kcal": None, "protein_g": None, "carbs_g": None, "fat_g": None}

    total_cal = 0.0
    total_protein = 0.0
    total_carbs = 0.0
    total_fat = 0.0
    for item in items:
        if item.get("type") != "diary_meal":
            continue
        nc = item.get("nutritional_contents") or item.get("nutritionalContents") or {}
        total_cal += _num(nc.get("energy", {}).get("value") or nc.get("calories"))
        total_protein += _num(nc.get("protein"))
        total_carbs += _num(nc.get("carbohydrates"))
        total_fat += _num(nc.get("fat"))
    return {
        "diary_date": diary_date,
        "calories_kcal": total_cal if total_cal else None,
        "protein_g": total_protein if total_protein else None,
        "carbs_g": total_carbs if total_carbs else None,
        "fat_g": total_fat if total_fat else None,
    }


def _num(v: Any) -> float:
    if v is None:
        return 0.0
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0
