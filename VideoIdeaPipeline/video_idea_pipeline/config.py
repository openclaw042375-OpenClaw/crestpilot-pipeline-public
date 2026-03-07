"""Central configuration loaded from environment / .env file.

Auth, LLM, embeddings, and the knowledge base are all provided by openclaw
(MissionControl + OpenRouter).  This config only covers pipeline-specific
settings: Telegram trigger, Asana output, and dedup tuning.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Re-export MissionControl/OpenClaw config when available.
# Fallback to a tiny env-backed object so this pipeline can run standalone.
try:
    from openclaw.config import config as oc_config  # type: ignore # noqa: F401
except Exception:  # pragma: no cover
    class _TwitterCfg:
        bearer_token = os.getenv("TWITTER_BEARER_TOKEN", "")

    class _FallbackCfg:
        twitter = _TwitterCfg()

    oc_config = _FallbackCfg()  # noqa: F401


@dataclass(frozen=True)
class TelegramConfig:
    """Config for the Telegram trigger bot (videomarketer account in openclaw)."""

    bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    # Comma-separated chat IDs that are allowed to trigger the pipeline
    allowed_chat_ids: list[str] = field(
        default_factory=lambda: [
            c.strip()
            for c in os.getenv("TELEGRAM_ALLOWED_CHAT_IDS", "").split(",")
            if c.strip()
        ]
    )


@dataclass(frozen=True)
class AsanaConfig:
    access_token: str = os.getenv("ASANA_ACCESS_TOKEN", "")
    workspace_gid: str = os.getenv("ASANA_WORKSPACE_GID", "")
    project_gid: str = os.getenv("ASANA_PROJECT_GID", "")


@dataclass(frozen=True)
class SlackConfig:
    webhook_url: str = os.getenv("SLACK_WEBHOOK_URL", "")


@dataclass(frozen=True)
class PipelineConfig:
    dedup_threshold: float = float(os.getenv("DEDUP_THRESHOLD", "0.40"))
    pitch_db_path: Path = Path(os.getenv("PITCH_DB_PATH", "./data/pitches.db"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


@dataclass(frozen=True)
class Config:
    telegram: TelegramConfig = field(default_factory=TelegramConfig)
    asana: AsanaConfig = field(default_factory=AsanaConfig)
    slack: SlackConfig = field(default_factory=SlackConfig)
    pipeline: PipelineConfig = field(default_factory=PipelineConfig)

    def ensure_data_dir(self) -> None:
        self.pipeline.pitch_db_path.parent.mkdir(parents=True, exist_ok=True)


# Module-level singleton (pipeline-specific settings only)
config = Config()
