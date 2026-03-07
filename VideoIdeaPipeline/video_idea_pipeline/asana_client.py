"""Asana integration – creates structured video idea cards in the Video Pipeline project.

Creates tasks with rich descriptions containing research findings, suggested angles,
relevant sources, and metadata.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from video_idea_pipeline.config import config
from video_idea_pipeline.models import VideoIdea

logger = logging.getLogger(__name__)


def _get_client():
    """Get an Asana API client."""
    import asana

    client = asana.Client.access_token(config.asana.access_token)
    client.headers = {"asana-enable": "new_memberships"}  # Opt in to new API
    return client


def _build_task_notes(idea: VideoIdea) -> str:
    """Build rich HTML notes for the Asana task."""
    sections = []

    # Original Idea
    sections.append(
        f"<strong>💡 Original Idea</strong>\n"
        f"{idea.original_idea}\n"
    )

    # Full thread context
    if idea.telegram_context.full_context:
        context_preview = idea.telegram_context.full_context[:500]
        sections.append(
            f"<strong>💬 Telegram Thread Context</strong>\n"
            f"{context_preview}\n"
        )

    # Twitter Research
    if idea.twitter_research.sentiment_summary:
        sections.append(
            f"<strong>🐦 X/Twitter Research</strong>\n"
            f"{idea.twitter_research.sentiment_summary}\n"
        )

    if idea.twitter_research.trending_angles:
        angles = "\n".join(f"• {a}" for a in idea.twitter_research.trending_angles)
        sections.append(
            f"<strong>📐 Trending Angles from X</strong>\n"
            f"{angles}\n"
        )

    if idea.twitter_research.key_voices:
        voices = "\n".join(f"• {v}" for v in idea.twitter_research.key_voices)
        sections.append(
            f"<strong>🗣️ Key Voices</strong>\n"
            f"{voices}\n"
        )

    # Knowledge Base
    if idea.kb_results.summary:
        sections.append(
            f"<strong>📚 Knowledge Base Findings</strong>\n"
            f"{idea.kb_results.summary}\n"
        )

    if idea.kb_results.source_urls:
        urls = "\n".join(f"• {u}" for u in idea.kb_results.source_urls[:10])
        sections.append(
            f"<strong>🔗 Relevant Saved Sources</strong>\n"
            f"{urls}\n"
        )

    # Suggested Angles
    if idea.suggested_angles:
        angles = "\n".join(f"• {a}" for a in idea.suggested_angles)
        sections.append(
            f"<strong>🎯 Suggested Video Angles</strong>\n"
            f"{angles}\n"
        )

    # Dedup info
    sections.append(
        f"<strong>📊 Novelty Score</strong>\n"
        f"Similarity to closest existing pitch: {idea.dedup_result.max_similarity * 100:.1f}%\n"
        f"Threshold: {idea.dedup_result.threshold * 100:.0f}%\n"
    )

    if idea.dedup_result.similar_pitches:
        similar = "\n".join(
            f"• {p['title']} ({p['similarity'] * 100:.0f}%)"
            for p in idea.dedup_result.similar_pitches[:3]
        )
        sections.append(
            f"<strong>🔄 Most Similar Existing Pitches</strong>\n"
            f"{similar}\n"
        )

    return "\n\n---\n\n".join(sections)


def create_video_idea_card(idea: VideoIdea) -> dict[str, str]:
    """Create an Asana task for the video idea.

    Returns dict with 'gid' and 'url' of the created task.
    """
    if not config.asana.access_token:
        logger.warning("No Asana access token configured – skipping card creation")
        return {"gid": "", "url": ""}

    client = _get_client()
    notes = _build_task_notes(idea)

    # Build custom field values if the project has them
    task_data: dict[str, Any] = {
        "name": idea.title,
        "html_notes": f"<body>{notes}</body>",
        "projects": [config.asana.project_gid],
        "workspace": config.asana.workspace_gid,
    }

    try:
        result = client.tasks.create_task(task_data)
        gid = result.get("gid", "")
        url = f"https://app.asana.com/0/{config.asana.project_gid}/{gid}"

        logger.info("✅ Created Asana card: %s → %s", idea.title[:60], url)
        return {"gid": gid, "url": url}
    except Exception as e:
        logger.error("Failed to create Asana task: %s", e)
        return {"gid": "", "url": ""}


def update_task_status(task_gid: str, status: str) -> None:
    """Update a task's status (via custom field or section move)."""
    if not task_gid or not config.asana.access_token:
        return

    client = _get_client()

    try:
        # Add a comment with the status update
        client.tasks.add_comment(task_gid, {
            "text": f"Status updated to: {status}",
        })
        logger.info("Updated Asana task %s status to: %s", task_gid, status)
    except Exception as e:
        logger.error("Failed to update Asana task status: %s", e)
