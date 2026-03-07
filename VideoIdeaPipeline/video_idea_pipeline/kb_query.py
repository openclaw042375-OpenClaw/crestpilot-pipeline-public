"""Knowledge Base query module – searches the MissionControl KB for related content.

Delegates vector search to openclaw's own Database / query_engine so we never
duplicate connection logic or embedding infra.  LLM synthesis goes through the
centralised OpenRouter helper in ``llm.py``.
"""

from __future__ import annotations

import logging
from typing import Any

from video_idea_pipeline.llm import chat_completion
from video_idea_pipeline.models import KBResult

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _search_kb(idea: str, top_k: int = 8) -> list[dict[str, Any]]:
    """Run a vector search against the MissionControl knowledge base.

    Tries openclaw.query_engine.search first (full RAG helper).
    Falls back to openclaw.database.Database.vector_search if available.
    Returns a list of dicts with keys: text, title, url, source_type, author,
    summary, similarity.
    """
    results: list[dict[str, Any]] = []

    # ---- Approach 1: openclaw query engine (preferred) --------------------
    try:
        from openclaw.query_engine import search  # type: ignore[import-untyped]

        hits = search(idea, top_k=top_k)
        for h in hits:
            item = h if isinstance(h, dict) else vars(h)
            results.append({
                "text": item.get("text", item.get("chunk", "")),
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "source_type": item.get("source_type", ""),
                "author": item.get("author", "Unknown"),
                "summary": item.get("summary", ""),
                "similarity": item.get("score", item.get("similarity", 0.0)),
            })
        if results:
            return results
    except Exception as exc:
        logger.debug("openclaw.query_engine unavailable: %s", exc)

    # ---- Approach 2: openclaw Database.vector_search ----------------------
    try:
        from openclaw.database import Database  # type: ignore[import-untyped]
        from openclaw.embeddings import embed_query  # type: ignore[import-untyped]

        db = Database()
        embedding = embed_query(idea)
        rows = db.vector_search(embedding, top_k=top_k)
        for row in rows:
            r = row if isinstance(row, dict) else vars(row)
            results.append({
                "text": r.get("text", r.get("chunk", "")),
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "source_type": r.get("source_type", ""),
                "author": r.get("author", "Unknown"),
                "summary": r.get("summary", ""),
                "similarity": r.get("score", r.get("distance", 0.0)),
            })
    except Exception as exc:
        logger.warning("openclaw KB search failed: %s", exc)

    return results


def _synthesize_kb_findings(idea: str, matches: list[dict]) -> dict[str, Any]:
    """Use LLM to synthesise KB results into useful context for the video idea."""
    sources_text = "\n\n".join(
        f"[{m.get('source_type', '').upper()}] {m.get('title', '')}\n"
        f"Author: {m.get('author', 'Unknown')} | URL: {m.get('url', '')}\n"
        f"Content: {m.get('text', '')[:400]}"
        for m in matches[:8]
    )

    try:
        summary = chat_completion(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a research assistant. Summarize how the user's saved knowledge base "
                        "content relates to their proposed video idea. Highlight relevant angles, data "
                        "points, and sources they could reference in the video."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"VIDEO IDEA: {idea}\n\n"
                        f"RELATED CONTENT FROM KNOWLEDGE BASE:\n{sources_text}\n\n"
                        "Provide:\n"
                        "1. A 2-3 sentence summary of how this KB content relates to the idea\n"
                        "2. Key data points or quotes they could use\n"
                        "3. Which saved sources are most relevant and why"
                    ),
                },
            ],
            temperature=0.3,
            max_tokens=1000,
        )
        return {"summary": summary}
    except Exception as e:
        logger.error("KB synthesis LLM call failed: %s", e)
        return {"summary": ""}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def query_knowledge_base(idea: str, top_k: int = 8) -> KBResult:
    """Query the MissionControl KB for content related to the video idea.

    1. Vector search the KB via openclaw
    2. Synthesize findings with LLM (OpenRouter)
    """
    result = KBResult(query=idea)

    try:
        matches = _search_kb(idea, top_k=top_k)
        result.matches = matches

        result.source_urls = list({m["url"] for m in matches if m.get("url")})
        result.related_content = [
            f"[{m.get('source_type', '')}] {m.get('title', '')}: {m.get('text', '')[:200]}"
            for m in matches
        ]

        if matches:
            synthesis = _synthesize_kb_findings(idea, matches)
            result.summary = synthesis.get("summary", "")
        else:
            result.summary = "No related content found in the knowledge base."

        logger.info("KB query returned %d matches for: %s", len(matches), idea[:60])
    except Exception as e:
        logger.error("KB query failed: %s", e)
        result.summary = f"KB query error: {e}"

    return result
