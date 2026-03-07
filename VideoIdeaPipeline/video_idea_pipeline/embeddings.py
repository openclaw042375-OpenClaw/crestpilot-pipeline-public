"""Embedding service for the Video Idea Pipeline.

Uses OpenClaw embeddings when available. Falls back to deterministic local
hash-embeddings so the pipeline remains operational in standalone mode.
"""

from __future__ import annotations

import hashlib
import numpy as np

try:
    from openclaw.embeddings import embed_query as embed_text  # type: ignore
    from openclaw.embeddings import embed_texts as embed_batch  # type: ignore
except Exception:  # pragma: no cover
    def _hash_vec(text: str, dim: int = 256) -> np.ndarray:
        b = hashlib.sha256(text.encode("utf-8")).digest()
        arr = np.frombuffer((b * ((dim // len(b)) + 1))[:dim], dtype=np.uint8).astype(np.float32)
        norm = np.linalg.norm(arr)
        return arr / norm if norm else arr

    def embed_text(text: str):
        return _hash_vec(text)

    def embed_batch(texts: list[str]):
        return [embed_text(t) for t in texts]


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    dot = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot / (norm_a * norm_b))
