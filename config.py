"""Load and validate env; no secrets in logs."""
from __future__ import annotations

import os
from pathlib import Path

# Load .env from project root so GARMIN_EMAIL, GARMIN_PASSWORD, etc. are available
_env_path = Path(__file__).resolve().parent / ".env"

def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv(_env_path)
        return
    except ImportError:
        pass
    # Fallback when python-dotenv not installed: parse .env and set os.environ
    if not _env_path.is_file():
        return
    try:
        with open(_env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, _, value = line.partition("=")
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    if key and key not in os.environ:
                        os.environ[key] = value
    except OSError:
        pass

_load_dotenv()


def get_env(key: str, default: str | None = None) -> str | None:
    return os.environ.get(key, default)


def get_required(key: str) -> str:
    val = os.environ.get(key)
    if not val or not val.strip():
        raise ValueError(f"Missing required env var: {key}")
    return val.strip()


def get_database_path() -> Path:
    raw = get_env("DATABASE_PATH", "./data/fitness.db")
    if raw == ":memory:":
        return Path(":memory:")
    return Path(raw).resolve()


def load_config() -> dict[str, str | None]:
    """Load config from env. Validates required vars for sync; optional for app-only run."""
    cfg: dict[str, str | None] = {}
    optional = [
        "INTERVALS_ICU_ATHLETE_ID",
        "INTERVALS_ICU_API_KEY",
        "GARMIN_EMAIL",
        "GARMIN_PASSWORD",
        "MFP_CLIENT_ID",
        "MFP_CLIENT_SECRET",
        "MFP_ACCESS_TOKEN",
        "MFP_REFRESH_TOKEN",
        "MFP_USER_ID",
    ]
    for key in optional:
        cfg[key] = get_env(key)
    cfg["DATABASE_PATH"] = str(get_database_path())
    return cfg


def require_intervals_icu() -> tuple[str, str]:
    return get_required("INTERVALS_ICU_ATHLETE_ID"), get_required("INTERVALS_ICU_API_KEY")


def require_garmin() -> tuple[str, str]:
    return get_required("GARMIN_EMAIL"), get_required("GARMIN_PASSWORD")


def require_mfp() -> tuple[str, str, str, str]:
    return (
        get_required("MFP_CLIENT_ID"),
        get_required("MFP_CLIENT_SECRET"),
        get_required("MFP_ACCESS_TOKEN"),
        get_required("MFP_REFRESH_TOKEN"),
    )
