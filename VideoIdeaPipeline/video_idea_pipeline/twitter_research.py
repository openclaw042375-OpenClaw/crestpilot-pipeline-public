"""X/Twitter research module – searches for conversations and angles around a topic.

Uses the Twitter v2 API (via Tweepy) to find relevant tweets, discussions,
and trending angles.  Falls back to LLM-synthesised research if the API is
unavailable.  All LLM calls route through OpenRouter via ``llm.py``.
Twitter bearer token is read from openclaw config (oc_config).
"""

from __future__ import annotations

import logging
from typing import Any

from video_idea_pipeline.config import oc_config
from video_idea_pipeline.llm import chat_completion
from video_idea_pipeline.models import TwitterResearch

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Twitter API search
# ---------------------------------------------------------------------------


def _search_twitter(query: str, max_results: int = 30) -> list[dict[str, Any]]:
    """Search recent tweets using Twitter v2 API."""
    import tweepy

    bearer_token = (
        getattr(getattr(oc_config, "twitter", None), "bearer_token", "")
        or __import__("os").getenv("TWITTER_BEARER_TOKEN", "")
        or ""
    )
    if not bearer_token:
        logger.warning("No Twitter bearer token in openclaw config – skipping Twitter search")
        return []

    client = tweepy.Client(bearer_token=bearer_token)

    tweets: list[dict[str, Any]] = []
    try:
        response = client.search_recent_tweets(
            query=f"{query} -is:retweet lang:en",
            max_results=min(max_results, 100),
            tweet_fields=["author_id", "created_at", "public_metrics", "context_annotations"],
            user_fields=["name", "username", "verified"],
            expansions=["author_id"],
        )

        users_map: dict[int, dict[str, str]] = {}
        if response.includes and "users" in response.includes:
            for u in response.includes["users"]:
                users_map[u.id] = {"name": u.name, "username": u.username}

        if response.data:
            for tweet in response.data:
                metrics = tweet.public_metrics or {}
                user_info = users_map.get(tweet.author_id, {})
                tweets.append({
                    "id": str(tweet.id),
                    "text": tweet.text,
                    "author": user_info.get("username", "unknown"),
                    "author_name": user_info.get("name", ""),
                    "created_at": str(tweet.created_at) if tweet.created_at else "",
                    "likes": metrics.get("like_count", 0),
                    "retweets": metrics.get("retweet_count", 0),
                    "replies": metrics.get("reply_count", 0),
                    "impressions": metrics.get("impression_count", 0),
                })

        logger.info("Found %d tweets for query: %s", len(tweets), query[:60])
    except Exception as e:
        logger.error("Twitter search failed: %s", e)

    return tweets


# ---------------------------------------------------------------------------
# LLM analysis of research
# ---------------------------------------------------------------------------


def _analyze_research(idea: str, tweets: list[dict]) -> dict[str, Any]:
    """Use LLM to analyse tweets and extract angles, sentiment, and key voices."""
    tweet_text = "\n\n".join(
        f"@{t['author']} ({t['likes']}❤️ {t['retweets']}🔄): {t['text']}"
        for t in sorted(tweets, key=lambda x: x.get("likes", 0), reverse=True)[:20]
    )

    prompt = f"""Analyze these tweets about the following video idea and provide research insights.

VIDEO IDEA: {idea}

TWEETS:
{tweet_text}

Provide your analysis as a structured response with these sections:

1. TRENDING ANGLES: List 3-5 specific angles or takes people are discussing. Be specific about what makes each angle interesting for a video.

2. SENTIMENT SUMMARY: 2-3 sentences on the overall sentiment, controversies, and emotional hooks.

3. KEY VOICES: List 2-3 notable accounts or perspectives worth paying attention to (with their take).

4. CONTENT GAPS: What are people asking about or confused by that a video could address?

5. HOOK IDEAS: 2-3 potential video hooks or opening lines based on what's resonating.

Be concise and actionable. This is for a content creator deciding whether and how to make a video."""

    try:
        analysis = chat_completion(
            messages=[
                {
                    "role": "system",
                    "content": "You are a social media research analyst helping a content creator find trending video angles.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
            max_tokens=1500,
        )
    except Exception as e:
        logger.error("Twitter analysis LLM call failed: %s", e)
        analysis = ""

    angles = _extract_angles(analysis)
    sentiment = _extract_section(analysis, "SENTIMENT SUMMARY")
    key_voices = _extract_list(analysis, "KEY VOICES")

    return {
        "analysis": analysis,
        "angles": angles,
        "sentiment": sentiment,
        "key_voices": key_voices,
    }


def _extract_angles(text: str) -> list[str]:
    """Extract angle bullet points from analysis text."""
    import re

    angles: list[str] = []
    in_section = False
    for line in text.split("\n"):
        if "TRENDING ANGLES" in line.upper():
            in_section = True
            continue
        if in_section:
            if line.strip().startswith(("1.", "2.", "3.", "4.", "5.", "-", "•", "*")):
                cleaned = re.sub(r"^[\d.\-•*\s]+", "", line).strip()
                if cleaned:
                    angles.append(cleaned)
            elif any(
                header in line.upper()
                for header in ["SENTIMENT", "KEY VOICES", "CONTENT GAPS", "HOOK"]
            ):
                break
    return angles


def _extract_section(text: str, header: str) -> str:
    """Extract a named section from the analysis."""
    lines = text.split("\n")
    capture = False
    section_lines: list[str] = []
    for line in lines:
        if header.upper() in line.upper():
            capture = True
            continue
        if capture:
            if any(
                h in line.upper()
                for h in ["TRENDING", "SENTIMENT", "KEY VOICES", "CONTENT GAPS", "HOOK"]
                if h != header.upper()
            ):
                break
            if line.strip():
                section_lines.append(line.strip())
    return " ".join(section_lines)


def _extract_list(text: str, header: str) -> list[str]:
    """Extract a bullet list from a named section."""
    import re

    items: list[str] = []
    in_section = False
    for line in text.split("\n"):
        if header.upper() in line.upper():
            in_section = True
            continue
        if in_section:
            if line.strip().startswith(("1.", "2.", "3.", "-", "•", "*")):
                cleaned = re.sub(r"^[\d.\-•*\s]+", "", line).strip()
                if cleaned:
                    items.append(cleaned)
            elif any(
                h in line.upper()
                for h in ["TRENDING", "SENTIMENT", "KEY VOICES", "CONTENT GAPS", "HOOK"]
                if h != header.upper()
            ):
                break
    return items


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def research_topic(idea: str) -> TwitterResearch:
    """Run full Twitter research for a video idea.

    1. Search Twitter for relevant tweets
    2. Analyse with LLM for angles, sentiment, key voices
    3. Return structured research findings
    """
    result = TwitterResearch(query=idea)

    tweets = _search_twitter(idea, max_results=30)
    result.tweets = tweets

    result.raw_text = "\n\n".join(f"@{t['author']}: {t['text']}" for t in tweets)

    if not tweets:
        logger.info("No tweets found – generating synthetic research with LLM")
        result = _synthetic_research(idea, result)
        return result

    analysis = _analyze_research(idea, tweets)
    result.trending_angles = analysis.get("angles", [])
    result.sentiment_summary = analysis.get("sentiment", "")
    result.key_voices = analysis.get("key_voices", [])

    return result


def _synthetic_research(idea: str, result: TwitterResearch) -> TwitterResearch:
    """Generate synthetic research when no tweets are available."""
    try:
        text = chat_completion(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a social media research analyst. The Twitter API returned no results. "
                        "Based on your training data, provide hypothetical but realistic research insights "
                        "about what the conversation around this topic likely looks like on X/Twitter."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Generate research insights for this video idea: {idea}\n\n"
                        "Provide:\n"
                        "1. TRENDING ANGLES: 3-5 angles people would discuss\n"
                        "2. SENTIMENT SUMMARY: Likely sentiment and emotional hooks\n"
                        "3. KEY VOICES: Types of accounts that would weigh in\n"
                        "4. CONTENT GAPS: What a video could uniquely address\n\n"
                        "Label this clearly as SYNTHETIC research (no live Twitter data available)."
                    ),
                },
            ],
            temperature=0.5,
            max_tokens=1200,
        )
        result.trending_angles = _extract_angles(text)
        result.sentiment_summary = _extract_section(text, "SENTIMENT SUMMARY")
        result.key_voices = _extract_list(text, "KEY VOICES")
        result.raw_text = f"[SYNTHETIC RESEARCH]\n{text}"
    except Exception as e:
        logger.error("Synthetic research generation failed: %s", e)

    return result
