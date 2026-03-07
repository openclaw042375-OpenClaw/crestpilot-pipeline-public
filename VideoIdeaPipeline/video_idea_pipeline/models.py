"""Data models for the Video Idea Pipeline."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class PitchStatus(str, Enum):
    PITCHED = "pitched"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    PRODUCED = "produced"
    DUPLICATE = "duplicate"


@dataclass
class TelegramContext:
    """Context extracted from a Telegram thread."""

    chat_id: str = ""
    message_id: str = ""
    user_id: str = ""
    idea_text: str = ""
    thread_messages: list[str] = field(default_factory=list)
    full_context: str = ""


# Backward-compat alias used in a few places
SlackContext = TelegramContext


@dataclass
class TwitterResearch:
    """Research findings from X/Twitter."""

    query: str = ""
    tweets: list[dict[str, Any]] = field(default_factory=list)
    trending_angles: list[str] = field(default_factory=list)
    sentiment_summary: str = ""
    key_voices: list[str] = field(default_factory=list)
    raw_text: str = ""


@dataclass
class KBResult:
    """Knowledge base query results."""

    query: str = ""
    matches: list[dict[str, Any]] = field(default_factory=list)
    related_content: list[str] = field(default_factory=list)
    source_urls: list[str] = field(default_factory=list)
    summary: str = ""


@dataclass
class DedupResult:
    """Deduplication check result."""

    is_duplicate: bool = False
    max_similarity: float = 0.0
    similar_pitches: list[dict[str, Any]] = field(default_factory=list)
    threshold: float = 0.40


@dataclass
class VideoIdea:
    """A fully researched video idea ready for Asana."""

    id: str = ""
    title: str = ""
    description: str = ""
    original_idea: str = ""
    telegram_context: TelegramContext = field(default_factory=TelegramContext)
    twitter_research: TwitterResearch = field(default_factory=TwitterResearch)
    kb_results: KBResult = field(default_factory=KBResult)
    dedup_result: DedupResult = field(default_factory=DedupResult)
    suggested_angles: list[str] = field(default_factory=list)
    relevant_sources: list[str] = field(default_factory=list)
    status: PitchStatus = PitchStatus.PITCHED
    asana_task_gid: str = ""
    asana_url: str = ""
    created_at: float = field(default_factory=time.time)
    feedback: str = ""
    embedding: list[float] = field(default_factory=list)


@dataclass
class PitchRecord:
    """Lightweight record for database storage."""

    id: str = ""
    title: str = ""
    description: str = ""
    original_idea: str = ""
    status: str = "pitched"
    asana_task_gid: str = ""
    asana_url: str = ""
    chat_id: str = ""
    message_id: str = ""
    user_id: str = ""
    twitter_summary: str = ""
    kb_summary: str = ""
    suggested_angles: str = ""  # JSON list
    relevant_sources: str = ""  # JSON list
    max_similarity: float = 0.0
    feedback: str = ""
    created_at: float = 0.0
    updated_at: float = 0.0
