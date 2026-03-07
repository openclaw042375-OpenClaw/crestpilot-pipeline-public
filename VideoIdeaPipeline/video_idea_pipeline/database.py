"""Pitch database – SQLite storage for all video idea pitches and their embeddings.

Stores pitch records, embeddings for dedup, and feedback history.
"""

from __future__ import annotations

import json
import logging
import sqlite3
import time
import uuid
from pathlib import Path

import numpy as np

from video_idea_pipeline.config import config
from video_idea_pipeline.models import PitchRecord, PitchStatus

logger = logging.getLogger(__name__)


class PitchDatabase:
    """SQLite-backed pitch storage with embedding support."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or config.pipeline.pitch_db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self) -> None:
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS pitches (
                id              TEXT PRIMARY KEY,
                title           TEXT NOT NULL,
                description     TEXT NOT NULL DEFAULT '',
                original_idea   TEXT NOT NULL DEFAULT '',
                status          TEXT NOT NULL DEFAULT 'pitched',
                asana_task_gid  TEXT DEFAULT '',
                asana_url       TEXT DEFAULT '',
                chat_id         TEXT DEFAULT '',
                message_id      TEXT DEFAULT '',
                user_id         TEXT DEFAULT '',
                twitter_summary TEXT DEFAULT '',
                kb_summary      TEXT DEFAULT '',
                suggested_angles TEXT DEFAULT '[]',
                relevant_sources TEXT DEFAULT '[]',
                max_similarity  REAL DEFAULT 0.0,
                feedback        TEXT DEFAULT '',
                created_at      REAL NOT NULL,
                updated_at      REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS pitch_embeddings (
                pitch_id    TEXT PRIMARY KEY REFERENCES pitches(id),
                embedding   BLOB NOT NULL
            );

            CREATE TABLE IF NOT EXISTS feedback_log (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                pitch_id    TEXT REFERENCES pitches(id),
                action      TEXT NOT NULL,
                comment     TEXT DEFAULT '',
                created_at  REAL NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_pitches_status ON pitches(status);
            CREATE INDEX IF NOT EXISTS idx_pitches_created ON pitches(created_at);
        """)
        self.conn.commit()

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def insert_pitch(self, record: PitchRecord, embedding: np.ndarray | None = None) -> str:
        """Insert a new pitch record. Returns the pitch ID."""
        if not record.id:
            record.id = str(uuid.uuid4())[:8]
        now = time.time()
        record.created_at = now
        record.updated_at = now

        self.conn.execute(
            """INSERT INTO pitches
               (id, title, description, original_idea, status,
                asana_task_gid, asana_url, chat_id, message_id, user_id,
                twitter_summary, kb_summary, suggested_angles, relevant_sources,
                max_similarity, feedback, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                record.id, record.title, record.description, record.original_idea,
                record.status, record.asana_task_gid, record.asana_url,
                record.chat_id, record.message_id, record.user_id,
                record.twitter_summary, record.kb_summary,
                record.suggested_angles, record.relevant_sources,
                record.max_similarity, record.feedback,
                record.created_at, record.updated_at,
            ),
        )

        if embedding is not None:
            self.conn.execute(
                "INSERT INTO pitch_embeddings (pitch_id, embedding) VALUES (?, ?)",
                (record.id, embedding.tobytes()),
            )

        self.conn.commit()
        logger.info("Stored pitch %s: %s", record.id, record.title[:60])
        return record.id

    def update_status(self, pitch_id: str, status: str, feedback: str = "") -> None:
        """Update pitch status and optional feedback."""
        now = time.time()
        self.conn.execute(
            "UPDATE pitches SET status = ?, feedback = ?, updated_at = ? WHERE id = ?",
            (status, feedback, now, pitch_id),
        )
        self.conn.execute(
            "INSERT INTO feedback_log (pitch_id, action, comment, created_at) VALUES (?, ?, ?, ?)",
            (pitch_id, status, feedback, now),
        )
        self.conn.commit()
        logger.info("Updated pitch %s → %s", pitch_id, status)

    def get_pitch(self, pitch_id: str) -> PitchRecord | None:
        """Fetch a single pitch by ID."""
        row = self.conn.execute("SELECT * FROM pitches WHERE id = ?", (pitch_id,)).fetchone()
        if not row:
            return None
        return self._row_to_record(row)

    def list_pitches(
        self,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[PitchRecord]:
        """List pitches, optionally filtered by status."""
        if status:
            rows = self.conn.execute(
                "SELECT * FROM pitches WHERE status = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (status, limit, offset),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM pitches ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
        return [self._row_to_record(r) for r in rows]

    def get_all_embeddings(self) -> list[tuple[str, str, np.ndarray]]:
        """Return all (pitch_id, title, embedding) tuples for dedup.

        Only returns pitches that aren't already marked as duplicates.
        """
        rows = self.conn.execute(
            """SELECT p.id, p.title, pe.embedding
               FROM pitch_embeddings pe
               JOIN pitches p ON p.id = pe.pitch_id
               WHERE p.status != 'duplicate'""",
        ).fetchall()

        results = []
        for row in rows:
            emb = np.frombuffer(row["embedding"], dtype=np.float32)
            results.append((row["id"], row["title"], emb))
        return results

    def get_stats(self) -> dict[str, int]:
        """Return pitch counts by status."""
        rows = self.conn.execute(
            "SELECT status, COUNT(*) as cnt FROM pitches GROUP BY status"
        ).fetchall()
        stats = {row["status"]: row["cnt"] for row in rows}
        stats["total"] = sum(stats.values())
        return stats

    def get_feedback_history(self, limit: int = 20) -> list[dict]:
        """Return recent feedback events."""
        rows = self.conn.execute(
            """SELECT fl.*, p.title FROM feedback_log fl
               JOIN pitches p ON p.id = fl.pitch_id
               ORDER BY fl.created_at DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]

    def export_all(self) -> list[dict]:
        """Export all pitches as dicts."""
        rows = self.conn.execute("SELECT * FROM pitches ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> PitchRecord:
        return PitchRecord(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            original_idea=row["original_idea"],
            status=row["status"],
            asana_task_gid=row["asana_task_gid"],
            asana_url=row["asana_url"],
            chat_id=row["chat_id"],
            message_id=row["message_id"],
            user_id=row["user_id"],
            twitter_summary=row["twitter_summary"],
            kb_summary=row["kb_summary"],
            suggested_angles=row["suggested_angles"],
            relevant_sources=row["relevant_sources"],
            max_similarity=row["max_similarity"],
            feedback=row["feedback"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def close(self) -> None:
        self.conn.close()
