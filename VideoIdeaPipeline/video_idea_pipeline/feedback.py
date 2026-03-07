"""Feedback learning module – learns from accept/reject decisions to improve future pitches.

Analyses patterns in accepted vs rejected pitches to provide scoring
adjustments and preference insights.  All LLM calls route through OpenRouter
via ``llm.py``.
"""

from __future__ import annotations

import logging
import re
from typing import Any

from video_idea_pipeline.database import PitchDatabase
from video_idea_pipeline.llm import chat_completion

logger = logging.getLogger(__name__)


def get_preference_profile(db: PitchDatabase) -> dict[str, Any]:
    """Analyse accepted and rejected pitches to build a preference profile.

    Returns a dict with patterns in accepted vs rejected ideas.
    """
    accepted = db.list_pitches(status="accepted", limit=100)
    rejected = db.list_pitches(status="rejected", limit=100)

    if len(accepted) + len(rejected) < 3:
        return {
            "has_enough_data": False,
            "message": "Need at least 3 feedback decisions to build a preference profile.",
            "accepted_count": len(accepted),
            "rejected_count": len(rejected),
        }

    accepted_text = "\n".join(f"- {p.title}: {p.description[:150]}" for p in accepted[:20])
    rejected_text = "\n".join(f"- {p.title}: {p.description[:150]}" for p in rejected[:20])

    try:
        analysis = chat_completion(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are analyzing a content creator's video idea preferences "
                        "based on which pitches they accepted and rejected."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Analyze these accepted and rejected video pitches:\n\n"
                        f"ACCEPTED:\n{accepted_text}\n\n"
                        f"REJECTED:\n{rejected_text}\n\n"
                        "Provide:\n"
                        "1. PATTERNS: What patterns do you see in accepted vs rejected ideas?\n"
                        "2. TOPICS: What topics/themes are preferred?\n"
                        "3. STYLE: What style/format preferences are apparent?\n"
                        "4. AVOID: What should be avoided in future pitches?\n"
                        "5. SCORING HINTS: Brief rules for scoring future pitches higher/lower."
                    ),
                },
            ],
            temperature=0.3,
            max_tokens=1000,
        )
    except Exception as e:
        logger.error("Preference analysis failed: %s", e)
        analysis = "Unable to generate preference analysis."

    return {
        "has_enough_data": True,
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "analysis": analysis,
    }


def score_idea_against_preferences(
    idea: str,
    db: PitchDatabase,
) -> dict[str, Any]:
    """Score a new idea against learned preferences.

    Returns a preference-based score and reasoning.
    """
    profile = get_preference_profile(db)

    if not profile.get("has_enough_data"):
        return {"score": 0.5, "reasoning": "Not enough feedback data yet.", "confident": False}

    try:
        text = chat_completion(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are scoring a video idea based on the creator's known preferences. "
                        "Return a score from 0.0 to 1.0 and brief reasoning."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"PREFERENCE PROFILE:\n{profile.get('analysis', '')}\n\n"
                        f"NEW IDEA:\n{idea}\n\n"
                        "Score this idea from 0.0 (definitely reject) to 1.0 (definitely accept).\n"
                        "Format: SCORE: [number]\nREASONING: [brief explanation]"
                    ),
                },
            ],
            temperature=0.2,
            max_tokens=300,
        )

        score_match = re.search(r"SCORE:\s*([\d.]+)", text)
        score = float(score_match.group(1)) if score_match else 0.5

        reasoning_match = re.search(r"REASONING:\s*(.+)", text, re.DOTALL)
        reasoning = reasoning_match.group(1).strip() if reasoning_match else ""

        return {"score": min(max(score, 0.0), 1.0), "reasoning": reasoning, "confident": True}
    except Exception as e:
        logger.error("Preference scoring failed: %s", e)
        return {"score": 0.5, "reasoning": f"Scoring error: {e}", "confident": False}
