"""Pipeline orchestrator – coordinates the full video idea pipeline.

Flow:
1. Read Telegram thread context
2. Run X/Twitter research
3. Query the knowledge base
4. Run semantic dedup check
5. If novel → synthesise idea → create Asana card → post completion
6. If duplicate → post duplicate notice → skip
"""

from __future__ import annotations

import json
import logging
import time

from video_idea_pipeline.asana_client import create_video_idea_card
from video_idea_pipeline.config import config
from video_idea_pipeline.database import PitchDatabase
from video_idea_pipeline.dedup import check_duplicate
from video_idea_pipeline.embeddings import embed_text
from video_idea_pipeline.feedback import score_idea_against_preferences
from video_idea_pipeline.kb_query import query_knowledge_base
from video_idea_pipeline.models import PitchRecord, PitchStatus, VideoIdea
from video_idea_pipeline.synthesizer import synthesize_idea
from video_idea_pipeline.telegram_handler import (
    extract_idea_from_thread,
    post_completion_message,
    post_duplicate_message,
    post_error_message,
    post_processing_message,
    read_thread,
)
from video_idea_pipeline.twitter_research import research_topic
from video_idea_pipeline.slack_notifier import notify_slack

logger = logging.getLogger(__name__)


async def run_pipeline(update, context, chat_id: str, trigger_ts: str) -> None:
    """Execute the full video idea pipeline.

    This is the async callback invoked by the Telegram listener.

    Args:
        update: telegram.Update with the trigger message.
        context: telegram.ext.CallbackContext.
        chat_id: Telegram chat ID where the trigger appeared.
        trigger_ts: message_id of the trigger message.
    """
    start = time.time()
    db = PitchDatabase()

    try:
        # Step 0: Acknowledge
        logger.info("🎬 Pipeline started for chat %s msg %s", chat_id, trigger_ts)
        await post_processing_message(update)

        # Step 1: Read Telegram thread
        logger.info("Step 1/6: Reading Telegram thread...")
        messages = await read_thread(update, context)
        tg_context = extract_idea_from_thread(messages, trigger_ts)
        tg_context.chat_id = chat_id
        tg_context.message_id = trigger_ts

        if not tg_context.idea_text:
            logger.warning("No idea text found in trigger message — aborting")
            return

        logger.info("Idea extracted: %s", tg_context.idea_text[:100])

        # Step 2: Run X/Twitter research
        logger.info("Step 2/6: Running X/Twitter research...")
        twitter_results = research_topic(tg_context.idea_text)

        # Step 3: Query knowledge base
        logger.info("Step 3/6: Querying knowledge base...")
        kb_results = query_knowledge_base(tg_context.idea_text)

        # Step 4: Semantic deduplication
        logger.info("Step 4/6: Running dedup check...")
        dedup_result = check_duplicate(tg_context.idea_text, db)

        if dedup_result.is_duplicate:
            _store_duplicate(db, tg_context, dedup_result)
            await post_duplicate_message(
                update,
                title=tg_context.idea_text[:80],
                similarity=dedup_result.max_similarity,
                similar_titles=[p["title"] for p in dedup_result.similar_pitches[:3]],
            )
            elapsed = time.time() - start
            logger.info("⚠️ Pipeline completed (duplicate) in %.1fs", elapsed)
            return

        # Step 5: Synthesise the idea
        logger.info("Step 5/6: Synthesising video idea...")
        synthesis = synthesize_idea(tg_context, twitter_results, kb_results)

        idea = VideoIdea(
            title=synthesis["title"],
            description=synthesis["description"],
            original_idea=tg_context.idea_text,
            telegram_context=tg_context,
            twitter_research=twitter_results,
            kb_results=kb_results,
            dedup_result=dedup_result,
            suggested_angles=synthesis["suggested_angles"],
            relevant_sources=synthesis["relevant_sources"],
        )

        # Score against learned preferences (non-blocking)
        try:
            pref_score = score_idea_against_preferences(tg_context.idea_text, db)
            logger.info(
                "Preference score: %.2f (%s)",
                pref_score["score"],
                pref_score["reasoning"][:80],
            )
        except Exception as e:
            logger.debug("Preference scoring skipped: %s", e)

        # Step 6: Create Asana card
        logger.info("Step 6/6: Creating Asana card...")
        asana_result = create_video_idea_card(idea)
        idea.asana_task_gid = asana_result.get("gid", "")
        idea.asana_url = asana_result.get("url", "")

        # Store the pitch
        embedding = embed_text(tg_context.idea_text)
        record = PitchRecord(
            title=idea.title,
            description=idea.description,
            original_idea=idea.original_idea,
            status=PitchStatus.PITCHED.value,
            asana_task_gid=idea.asana_task_gid,
            asana_url=idea.asana_url,
            chat_id=chat_id,
            message_id=trigger_ts,
            user_id=tg_context.user_id,
            twitter_summary=twitter_results.sentiment_summary,
            kb_summary=kb_results.summary,
            suggested_angles=json.dumps(idea.suggested_angles),
            relevant_sources=json.dumps(idea.relevant_sources),
            max_similarity=dedup_result.max_similarity,
        )
        pitch_id = db.insert_pitch(record, embedding)

        # Post completion to Telegram
        await post_completion_message(
            update,
            title=idea.title,
            asana_url=idea.asana_url,
            angles=idea.suggested_angles,
            dedup_score=dedup_result.max_similarity,
        )
        notify_slack(f"🎬 Video Idea Pipeline complete\n{idea.title}\nAsana: {idea.asana_url}")

        elapsed = time.time() - start
        logger.info(
            "✅ Pipeline completed in %.1fs — pitch %s: %s",
            elapsed,
            pitch_id,
            idea.title[:60],
        )

    except Exception as e:
        logger.exception("Pipeline failed: %s", e)
        try:
            await post_error_message(update, str(e))
        except Exception:
            pass
    finally:
        db.close()


def _store_duplicate(db, tg_context, dedup_result) -> None:
    """Store a duplicate pitch in the database for tracking."""
    embedding = embed_text(tg_context.idea_text)
    record = PitchRecord(
        title=tg_context.idea_text[:80],
        description=tg_context.idea_text,
        original_idea=tg_context.idea_text,
        status=PitchStatus.DUPLICATE.value,
        chat_id=tg_context.chat_id,
        message_id=tg_context.message_id,
        user_id=tg_context.user_id,
        max_similarity=dedup_result.max_similarity,
    )
    db.insert_pitch(record, embedding)
