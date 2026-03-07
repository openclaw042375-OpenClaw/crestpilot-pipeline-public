from __future__ import annotations

import logging
import httpx

from video_idea_pipeline.config import config

logger = logging.getLogger(__name__)


def notify_slack(text: str) -> None:
    url = config.slack.webhook_url
    if not url:
        return
    try:
        r = httpx.post(url, json={"text": text}, timeout=10)
        if r.status_code >= 300:
            logger.warning("Slack webhook failed: %s %s", r.status_code, r.text[:200])
    except Exception as e:
        logger.warning("Slack webhook error: %s", e)
