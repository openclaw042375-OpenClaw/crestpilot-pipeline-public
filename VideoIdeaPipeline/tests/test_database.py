"""Tests for the pitch database."""

import tempfile
from pathlib import Path

import numpy as np
import pytest

from video_idea_pipeline.database import PitchDatabase
from video_idea_pipeline.models import PitchRecord


@pytest.fixture
def db(tmp_path):
    """Create a temporary database for testing."""
    db_path = tmp_path / "test_pitches.db"
    database = PitchDatabase(db_path=db_path)
    yield database
    database.close()


class TestPitchDatabase:
    def test_create_tables(self, db):
        """Tables should be created on init."""
        tables = db.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        table_names = {t["name"] for t in tables}
        assert "pitches" in table_names
        assert "pitch_embeddings" in table_names
        assert "feedback_log" in table_names

    def test_insert_and_get_pitch(self, db):
        record = PitchRecord(
            title="Test Video Idea",
            description="A test video about testing",
            original_idea="Let's make a video about tests",
            status="pitched",
        )
        pitch_id = db.insert_pitch(record)
        assert pitch_id

        fetched = db.get_pitch(pitch_id)
        assert fetched is not None
        assert fetched.title == "Test Video Idea"
        assert fetched.status == "pitched"

    def test_insert_with_embedding(self, db):
        record = PitchRecord(
            title="Embedded Idea",
            description="An idea with an embedding",
        )
        embedding = np.random.randn(384).astype(np.float32)
        pitch_id = db.insert_pitch(record, embedding=embedding)

        embeddings = db.get_all_embeddings()
        assert len(embeddings) == 1
        assert embeddings[0][0] == pitch_id
        assert embeddings[0][1] == "Embedded Idea"
        assert embeddings[0][2].shape == (384,)

    def test_update_status(self, db):
        record = PitchRecord(title="Status Test", status="pitched")
        pitch_id = db.insert_pitch(record)

        db.update_status(pitch_id, "accepted", feedback="Great idea!")

        fetched = db.get_pitch(pitch_id)
        assert fetched.status == "accepted"
        assert fetched.feedback == "Great idea!"

    def test_list_pitches(self, db):
        for i in range(5):
            db.insert_pitch(PitchRecord(
                title=f"Idea {i}",
                status="pitched" if i < 3 else "accepted",
            ))

        all_pitches = db.list_pitches()
        assert len(all_pitches) == 5

        pitched = db.list_pitches(status="pitched")
        assert len(pitched) == 3

        accepted = db.list_pitches(status="accepted")
        assert len(accepted) == 2

    def test_list_pitches_limit(self, db):
        for i in range(10):
            db.insert_pitch(PitchRecord(title=f"Idea {i}"))

        limited = db.list_pitches(limit=3)
        assert len(limited) == 3

    def test_get_stats(self, db):
        db.insert_pitch(PitchRecord(title="A", status="pitched"))
        db.insert_pitch(PitchRecord(title="B", status="pitched"))
        db.insert_pitch(PitchRecord(title="C", status="accepted"))
        db.insert_pitch(PitchRecord(title="D", status="duplicate"))

        stats = db.get_stats()
        assert stats["pitched"] == 2
        assert stats["accepted"] == 1
        assert stats["duplicate"] == 1
        assert stats["total"] == 4

    def test_get_all_embeddings_excludes_duplicates(self, db):
        emb1 = np.random.randn(384).astype(np.float32)
        emb2 = np.random.randn(384).astype(np.float32)

        db.insert_pitch(PitchRecord(title="Good Idea", status="pitched"), embedding=emb1)
        db.insert_pitch(PitchRecord(title="Dupe Idea", status="duplicate"), embedding=emb2)

        embeddings = db.get_all_embeddings()
        assert len(embeddings) == 1
        assert embeddings[0][1] == "Good Idea"

    def test_feedback_history(self, db):
        pitch_id = db.insert_pitch(PitchRecord(title="Feedback Test"))
        db.update_status(pitch_id, "accepted", "love it")
        db.update_status(pitch_id, "produced")

        history = db.get_feedback_history()
        assert len(history) == 2
        assert history[0]["action"] == "produced"
        assert history[1]["action"] == "accepted"

    def test_export(self, db):
        db.insert_pitch(PitchRecord(title="Export A"))
        db.insert_pitch(PitchRecord(title="Export B"))

        data = db.export_all()
        assert len(data) == 2

    def test_get_pitch_not_found(self, db):
        assert db.get_pitch("nonexistent") is None
