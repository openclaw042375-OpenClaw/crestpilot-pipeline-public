"""Tests for the Telegram handler module."""

import re

from video_idea_pipeline.telegram_handler import (
    TRIGGER_PATTERN,
    extract_idea_from_thread,
)


class TestTriggerPattern:
    def test_matches_basic(self):
        assert TRIGGER_PATTERN.search("potential video idea about AI")

    def test_matches_case_insensitive(self):
        assert TRIGGER_PATTERN.search("Potential Video Idea for a new tutorial")

    def test_matches_extra_whitespace(self):
        assert TRIGGER_PATTERN.search("potential  video   idea")

    def test_no_match_partial(self):
        assert not TRIGGER_PATTERN.search("potential video")
        assert not TRIGGER_PATTERN.search("video idea")

    def test_no_match_unrelated(self):
        assert not TRIGGER_PATTERN.search("this is a great video")


class TestExtractIdeaFromThread:
    def test_extracts_idea(self):
        messages = [
            {"ts": "100", "user": "u1", "text": "Hey check this out"},
            {"ts": "101", "user": "u2", "text": "potential video idea about AI in healthcare"},
        ]
        ctx = extract_idea_from_thread(messages, "101")
        assert "AI in healthcare" in ctx.idea_text
        assert ctx.user_id == "u2"
        assert len(ctx.thread_messages) == 2

    def test_strips_trigger_phrase(self):
        messages = [
            {"ts": "200", "user": "u1", "text": "potential video idea: solar power myths"},
        ]
        ctx = extract_idea_from_thread(messages, "200")
        assert "potential video idea" not in ctx.idea_text.lower()
        assert "solar power myths" in ctx.idea_text

    def test_no_trigger_message(self):
        messages = [
            {"ts": "300", "user": "u1", "text": "random message"},
        ]
        ctx = extract_idea_from_thread(messages, "999")
        assert ctx.idea_text == ""

    def test_full_context_joined(self):
        messages = [
            {"ts": "1", "user": "u1", "text": "first"},
            {"ts": "2", "user": "u2", "text": "second"},
            {"ts": "3", "user": "u1", "text": "potential video idea: third"},
        ]
        ctx = extract_idea_from_thread(messages, "3")
        assert "first" in ctx.full_context
        assert "second" in ctx.full_context
