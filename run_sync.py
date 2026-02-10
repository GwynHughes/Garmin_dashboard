"""Run sync from env. Usage: set .env or env vars, then python run_sync.py"""
from __future__ import annotations

import logging

from config import load_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main() -> None:
    cfg = load_config()
    try:
        from api.sync import run_sync

        run_sync(
            intervals_athlete_id=cfg.get("INTERVALS_ICU_ATHLETE_ID"),
            intervals_api_key=cfg.get("INTERVALS_ICU_API_KEY"),
            garmin_email=cfg.get("GARMIN_EMAIL"),
            garmin_password=cfg.get("GARMIN_PASSWORD"),
            mfp_access_token=cfg.get("MFP_ACCESS_TOKEN"),
            mfp_user_id=cfg.get("MFP_USER_ID"),
        )
        logger.info("Sync finished.")
    except ValueError as e:
        logger.error("Config: %s", e)
        raise
    except Exception as e:
        logger.exception("Sync failed: %s", e)
        raise


if __name__ == "__main__":
    main()
