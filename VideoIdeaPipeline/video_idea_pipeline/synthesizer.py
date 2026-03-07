"""Idea synthesiser – generates a structured video idea from research.

Takes the raw idea, Twitter research, and KB findings and produces:
- A polished title
- A structured description
- Suggested video angles
- Relevant sources list

All LLM calls route through OpenRouter via ``llm.py``.
"""

from __future__ import annotations

import logging
import re

from video_idea_pipeline.llm import chat_completion
from video_idea_pipeline.models import KBResult, TelegramContext, TwitterResearch

logger = logging.getLogger(__name__)


def synthesize_idea(
    tg_context: TelegramContext,
    twitter_research: TwitterResearch,
    kb_results: KBResult,
) -> dict:
    """Synthesise a structured video idea from all research inputs.

    Returns dict with: title, description, suggested_angles, relevant_sources
    """
    # Build the research context
    twitter_section = ""
    if twitter_research.trending_angles:
        angles = "\n".join(f"- {a}" for a in twitter_research.trending_angles)
        twitter_section = (
            f"\nX/TWITTER RESEARCH:\n"
            f"Sentiment: {twitter_research.sentiment_summary}\n"
            f"Trending Angles:\n{angles}\n"
            f"Key Voices: {', '.join(twitter_research.key_voices[:3])}\n"
        )

    kb_section = ""
    if kb_results.summary:
        sources = "\n".join(f"- {u}" for u in kb_results.source_urls[:5])
        kb_section = (
            f"\nKNOWLEDGE BASE FINDINGS:\n"
            f"{kb_results.summary}\n"
            f"Relevant Sources:\n{sources}\n"
        )

    prompt = f"""You are a video content strategist. Based on the following research, create a structured video idea.

ORIGINAL IDEA FROM TELEGRAM:
{tg_context.idea_text}

FULL TELEGRAM THREAD CONTEXT:
{tg_context.full_context[:800]}
{twitter_section}
{kb_section}

Create a structured video pitch with:

1. TITLE: A compelling, specific video title (not clickbait, but attention-grabbing). Max 80 chars.

2. DESCRIPTION: A 3-5 sentence description of what the video should cover, who it's for, and what the viewer will learn/feel.

3. SUGGESTED ANGLES (3-5): Specific approaches for making this video, each with a brief rationale. Consider what's trending, what gaps exist, and what the creator's KB already covers.

4. RELEVANT SOURCES: List the most useful sources from the KB and Twitter research to reference in the video.

Format your response exactly as:
TITLE: [title]
DESCRIPTION: [description]
ANGLES:
- [angle 1]
- [angle 2]
- [angle 3]
SOURCES:
- [source 1]
- [source 2]"""

    try:
        text = chat_completion(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a video content strategist who creates compelling, "
                        "well-researched video pitches. Be specific and actionable."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            max_tokens=1500,
        )
        return _parse_synthesis(text, kb_results)
    except Exception as e:
        logger.error("Idea synthesis failed: %s", e)
        # Fallback: use the raw idea
        return {
            "title": tg_context.idea_text[:80],
            "description": tg_context.idea_text,
            "suggested_angles": twitter_research.trending_angles[:3],
            "relevant_sources": kb_results.source_urls[:5],
        }


def _parse_synthesis(text: str, kb_results: KBResult) -> dict:
    """Parse the structured LLM response into a dict."""
    result: dict = {
        "title": "",
        "description": "",
        "suggested_angles": [],
        "relevant_sources": [],
    }

    title_match = re.search(r"TITLE:\s*(.+?)(?:\n|$)", text)
    if title_match:
        result["title"] = title_match.group(1).strip()

    desc_match = re.search(r"DESCRIPTION:\s*(.+?)(?=\nANGLES:|\Z)", text, re.DOTALL)
    if desc_match:
        result["description"] = desc_match.group(1).strip()

    angles_match = re.search(r"ANGLES:\s*(.+?)(?=\nSOURCES:|\Z)", text, re.DOTALL)
    if angles_match:
        for line in angles_match.group(1).split("\n"):
            cleaned = re.sub(r"^[\-•*\d.)\s]+", "", line).strip()
            if cleaned:
                result["suggested_angles"].append(cleaned)

    sources_match = re.search(r"SOURCES:\s*(.+)", text, re.DOTALL)
    if sources_match:
        for line in sources_match.group(1).split("\n"):
            cleaned = re.sub(r"^[\-•*\d.)\s]+", "", line).strip()
            if cleaned:
                result["relevant_sources"].append(cleaned)

    if not result["relevant_sources"] and kb_results.source_urls:
        result["relevant_sources"] = kb_results.source_urls[:5]

    return result
