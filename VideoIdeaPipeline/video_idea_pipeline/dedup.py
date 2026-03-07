"""Semantic deduplication – prevents recycled video ideas.

Embeds each new pitch and compares it against all previous pitches using
cosine similarity. If any existing pitch exceeds the configured threshold
(default 40%), the new idea is flagged as a duplicate and skipped.
"""

from __future__ import annotations

import logging

import numpy as np

from video_idea_pipeline.config import config
from video_idea_pipeline.database import PitchDatabase
from video_idea_pipeline.embeddings import cosine_similarity, embed_text
from video_idea_pipeline.models import DedupResult

logger = logging.getLogger(__name__)


def check_duplicate(
    idea_text: str,
    db: PitchDatabase,
    threshold: float | None = None,
) -> DedupResult:
    """Check if a video idea is too similar to any existing pitch.

    Args:
        idea_text: The new video idea description.
        db: The pitch database to check against.
        threshold: Similarity threshold (0.0-1.0). Defaults to config value.

    Returns:
        DedupResult with similarity scores and duplicate flag.
    """
    threshold = threshold or config.pipeline.dedup_threshold
    result = DedupResult(threshold=threshold)

    # Embed the new idea
    new_embedding = embed_text(idea_text)

    # Get all existing pitch embeddings
    existing = db.get_all_embeddings()

    if not existing:
        logger.info("No existing pitches to compare against — first pitch!")
        return result

    # Compare against every existing pitch
    similarities: list[tuple[str, str, float]] = []

    for pitch_id, title, emb in existing:
        sim = cosine_similarity(new_embedding, emb)
        similarities.append((pitch_id, title, sim))

    # Sort by similarity (highest first)
    similarities.sort(key=lambda x: x[2], reverse=True)

    # Populate result
    result.max_similarity = similarities[0][2] if similarities else 0.0
    result.similar_pitches = [
        {"id": pid, "title": title, "similarity": sim}
        for pid, title, sim in similarities[:5]  # Top 5 most similar
    ]

    # Flag as duplicate if above threshold
    if result.max_similarity > threshold:
        result.is_duplicate = True
        logger.warning(
            "⚠️ Duplicate detected! Max similarity %.1f%% > %.1f%% threshold. "
            "Most similar: '%s'",
            result.max_similarity * 100,
            threshold * 100,
            similarities[0][1][:60],
        )
    else:
        logger.info(
            "✅ Idea is novel. Max similarity %.1f%% (threshold %.1f%%)",
            result.max_similarity * 100,
            threshold * 100,
        )

    return result
