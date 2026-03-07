"""Main entrypoint – starts the Telegram bot listener."""

from __future__ import annotations

import logging
import sys

from video_idea_pipeline.config import config


def main() -> None:
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, config.pipeline.log_level.upper(), logging.INFO),
        format="%(asctime)s │ %(name)-30s │ %(levelname)-7s │ %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("video_idea_pipeline")

    logger.info("🎬 OpenClaw Video Idea Pipeline v0.1.0")
    logger.info("   Dedup threshold: %.0f%%", config.pipeline.dedup_threshold * 100)
    logger.info("   Pitch DB: %s", config.pipeline.pitch_db_path)

    # Validate required config
    missing: list[str] = []
    if not config.telegram.bot_token:
        missing.append("TELEGRAM_BOT_TOKEN")

    import os
    if not os.getenv("OPENROUTER_API_KEY"):
        missing.append("OPENROUTER_API_KEY (set in openclaw.json or .env)")

    if missing:
        logger.error("Missing required config: %s", ", ".join(missing))
        logger.error("Copy .env.example to .env and fill in the values.")
        sys.exit(1)

    # Ensure data directory exists
    config.ensure_data_dir()

    # Start the Telegram listener
    from video_idea_pipeline.pipeline import run_pipeline
    from video_idea_pipeline.telegram_handler import start_listener

    logger.info("Starting Telegram listener — waiting for 'potential video idea' triggers...")
    start_listener(run_pipeline)


if __name__ == "__main__":
    main()
