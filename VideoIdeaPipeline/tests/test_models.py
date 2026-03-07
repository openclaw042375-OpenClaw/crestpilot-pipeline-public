"""Tests for the models module."""

import time

from video_idea_pipeline.models import (
    DedupResult,
    KBResult,
    PitchRecord,
    PitchStatus,
    TelegramContext,
    TwitterResearch,
    VideoIdea,
)


class TestPitchStatus:
    def test_enum_values(self):
        assert PitchStatus.PITCHED.value == "pitched"
        assert PitchStatus.ACCEPTED.value == "accepted"
        assert PitchStatus.REJECTED.value == "rejected"
        assert PitchStatus.PRODUCED.value == "produced"
        assert PitchStatus.DUPLICATE.value == "duplicate"

    def test_string_comparison(self):
        assert PitchStatus.PITCHED == "pitched"


class TestTelegramContext:
    def test_defaults(self):
        ctx = TelegramContext()
        assert ctx.chat_id == ""
        assert ctx.thread_messages == []

    def test_with_data(self):
        ctx = TelegramContext(
            chat_id="123456",
            message_id="789",
            idea_text="Cool video idea",
        )
        assert ctx.chat_id == "123456"
        assert ctx.idea_text == "Cool video idea"


class TestDedupResult:
    def test_not_duplicate_by_default(self):
        r = DedupResult()
        assert r.is_duplicate is False
        assert r.max_similarity == 0.0

    def test_duplicate(self):
        r = DedupResult(is_duplicate=True, max_similarity=0.85)
        assert r.is_duplicate is True


class TestVideoIdea:
    def test_defaults(self):
        idea = VideoIdea()
        assert idea.status == PitchStatus.PITCHED
        assert idea.suggested_angles == []
        assert idea.created_at > 0


class TestPitchRecord:
    def test_defaults(self):
        r = PitchRecord()
        assert r.status == "pitched"
        assert r.max_similarity == 0.0
