"""Pytest fixtures. No real credentials."""
import os

import pytest


@pytest.fixture(autouse=True)
def no_env_creds(monkeypatch):
    """Ensure tests don't use real env credentials."""
    for key in (
        "INTERVALS_ICU_ATHLETE_ID",
        "INTERVALS_ICU_API_KEY",
        "GARMIN_EMAIL",
        "GARMIN_PASSWORD",
        "MFP_ACCESS_TOKEN",
        "MFP_REFRESH_TOKEN",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("DATABASE_PATH", ":memory:")
