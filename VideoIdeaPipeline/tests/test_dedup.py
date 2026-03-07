"""Tests for the deduplication module."""

import numpy as np
import pytest

from video_idea_pipeline.database import PitchDatabase
from video_idea_pipeline.models import PitchRecord


@pytest.fixture
def db(tmp_path):
    db_path = tmp_path / "test_dedup.db"
    database = PitchDatabase(db_path=db_path)
    yield database
    database.close()


class TestDedup:
    def test_no_existing_pitches(self, db, monkeypatch):
        """First pitch should never be flagged as duplicate."""
        from video_idea_pipeline import dedup

        fake_emb = np.random.randn(384).astype(np.float32)
        monkeypatch.setattr(dedup, "embed_text", lambda _: fake_emb)

        result = dedup.check_duplicate("Brand new idea", db)
        assert result.is_duplicate is False
        assert result.max_similarity == 0.0

    def test_identical_pitch_is_duplicate(self, db, monkeypatch):
        """An identical embedding should score 1.0 and be flagged."""
        from video_idea_pipeline import dedup

        fixed_emb = np.ones(384, dtype=np.float32)
        fixed_emb /= np.linalg.norm(fixed_emb)

        # Store a pitch with this embedding
        db.insert_pitch(
            PitchRecord(title="Existing Idea", status="pitched"),
            embedding=fixed_emb,
        )

        monkeypatch.setattr(dedup, "embed_text", lambda _: fixed_emb)

        result = dedup.check_duplicate("Same thing", db, threshold=0.40)
        assert result.is_duplicate is True
        assert result.max_similarity > 0.99

    def test_different_pitch_passes(self, db, monkeypatch):
        """An orthogonal embedding should score ~0 and pass."""
        from video_idea_pipeline import dedup

        emb_a = np.zeros(384, dtype=np.float32)
        emb_a[0] = 1.0
        emb_b = np.zeros(384, dtype=np.float32)
        emb_b[1] = 1.0

        db.insert_pitch(
            PitchRecord(title="Existing", status="pitched"),
            embedding=emb_a,
        )

        monkeypatch.setattr(dedup, "embed_text", lambda _: emb_b)

        result = dedup.check_duplicate("Totally different", db, threshold=0.40)
        assert result.is_duplicate is False
        assert result.max_similarity < 0.01

    def test_threshold_boundary(self, db, monkeypatch):
        """Test pitch right at the threshold boundary."""
        from video_idea_pipeline import dedup

        # Create two embeddings with known similarity
        rng = np.random.RandomState(42)
        base = rng.randn(384).astype(np.float32)
        base /= np.linalg.norm(base)

        # Add noise to get ~0.5 similarity
        noise = rng.randn(384).astype(np.float32)
        noise /= np.linalg.norm(noise)
        mixed = 0.5 * base + 0.5 * noise
        mixed /= np.linalg.norm(mixed)

        db.insert_pitch(
            PitchRecord(title="Base Idea", status="pitched"),
            embedding=base,
        )

        monkeypatch.setattr(dedup, "embed_text", lambda _: mixed)

        # Should be duplicate with low threshold
        result_low = dedup.check_duplicate("Mixed idea", db, threshold=0.10)
        assert result_low.is_duplicate is True

        # Should pass with high threshold
        result_high = dedup.check_duplicate("Mixed idea", db, threshold=0.99)
        assert result_high.is_duplicate is False
