"""Telegram integration – trigger detection, thread reading, and response posting.

Listens for '@assistant potential video idea' (or just 'potential video idea')
mentions in the videomarketer Telegram bot.  Reads the full reply-thread for
context and posts results back in the same thread.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Callable

from video_idea_pipeline.config import config
from video_idea_pipeline.models import TelegramContext

logger = logging.getLogger(__name__)

# Trigger: '@video-marketer potential video idea' (mention optional), plus description
TRIGGER_PATTERN = re.compile(r"(?:@video[-_ ]?marketer\s+)?potential\s+video\s+idea", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Thread reading helpers
# ---------------------------------------------------------------------------


async def read_thread(update, context) -> list[dict[str, Any]]:
    """Read reply-chain context from the Telegram thread.

    Collects the original message, the trigger message, and any replied-to
    messages to build the full conversation context.
    """
    messages: list[dict[str, Any]] = []
    message = update.effective_message

    # The trigger message itself
    if message and message.text:
        messages.append({
            "ts": str(message.message_id),
            "user": str(message.from_user.id) if message.from_user else "",
            "text": message.text,
        })

    # Walk up the reply chain
    reply = message.reply_to_message if message else None
    while reply:
        if reply.text:
            messages.append({
                "ts": str(reply.message_id),
                "user": str(reply.from_user.id) if reply.from_user else "",
                "text": reply.text,
            })
        reply = reply.reply_to_message  # may be None → stops

    messages.reverse()  # chronological order
    return messages


def extract_idea_from_thread(
    messages: list[dict], trigger_ts: str
) -> TelegramContext:
    """Parse messages to extract the video idea and full context."""
    ctx = TelegramContext()

    for msg in messages:
        text = msg.get("text", "")
        ctx.thread_messages.append(text)

        if msg.get("ts") == trigger_ts:
            # Strip trigger phrase and bot mentions
            idea = TRIGGER_PATTERN.sub("", text).strip()
            idea = re.sub(r"@\w+", "", idea).strip()
            idea = re.sub(r"^[\s:,\-–—]+", "", idea).strip()
            ctx.idea_text = idea
            ctx.user_id = msg.get("user", "")

    ctx.full_context = "\n---\n".join(ctx.thread_messages)
    return ctx


# ---------------------------------------------------------------------------
# Response posting
# ---------------------------------------------------------------------------


async def post_processing_message(update) -> None:
    """Acknowledge that the pipeline is running."""
    try:
        await update.effective_message.reply_text(
            "🎬 *Video Idea Pipeline activated!*\n"
            "Researching this idea now — checking X/Twitter, "
            "querying the knowledge base, and running dedup checks. "
            "I'll post the Asana card link here when done.",
            parse_mode="Markdown",
        )
    except Exception as e:
        logger.error("Failed to post processing ack: %s", e)


async def post_completion_message(
    update,
    *,
    title: str,
    asana_url: str,
    angles: list[str],
    dedup_score: float,
) -> None:
    """Post the pipeline result back in the Telegram thread."""
    angles_text = "\n".join(f"  • {a}" for a in angles[:5]) if angles else "  _(none generated)_"
    novelty = (1 - dedup_score) * 100

    text = (
        f"🎬 *Video Idea Card Created*\n\n"
        f"*{title}*\n\n"
        f"📋 [Open in Asana]({asana_url})\n"
        f"✨ Novelty Score: {novelty:.0f}%\n\n"
        f"*Suggested Angles:*\n{angles_text}"
    )

    try:
        await update.effective_message.reply_text(
            text, parse_mode="Markdown", disable_web_page_preview=True,
        )
        logger.info("📨 Posted completion to Telegram")
    except Exception as e:
        logger.error("Failed to post completion: %s", e)


async def post_duplicate_message(
    update,
    *,
    title: str,
    similarity: float,
    similar_titles: list[str],
) -> None:
    """Post a duplicate-detection notice."""
    similar_list = "\n".join(f"  • {t}" for t in similar_titles[:3])
    threshold = config.pipeline.dedup_threshold * 100

    text = (
        f"⚠️ *Duplicate Idea Detected*\n\n"
        f'"{title}" is {similarity * 100:.0f}% similar to existing pitches:\n'
        f"{similar_list}\n\n"
        f"Skipping to prevent recycled ideas (threshold: {threshold:.0f}%)."
    )

    try:
        await update.effective_message.reply_text(text, parse_mode="Markdown")
        logger.info("⚠️ Posted duplicate notice for: %s", title[:60])
    except Exception as e:
        logger.error("Failed to post duplicate message: %s", e)


async def post_error_message(update, error: str) -> None:
    """Post an error notice."""
    try:
        await update.effective_message.reply_text(
            f"❌ Video Idea Pipeline error: {error[:500]}"
        )
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Bot listener
# ---------------------------------------------------------------------------


def start_listener(pipeline_callback: Callable) -> None:
    """Start a Telegram bot that triggers the pipeline on matching messages.

    pipeline_callback is an async function:
        async def callback(update, context, chat_id, trigger_ts) -> None
    """
    from telegram.ext import Application, MessageHandler, filters

    bot_token = config.telegram.bot_token
    if not bot_token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN not set – check .env or openclaw.json"
        )

    app = Application.builder().token(bot_token).build()

    async def _handle(update, context) -> None:
        message = update.effective_message
        if not message or not message.text:
            return

        # Check allowed chats
        chat_id = str(update.effective_chat.id)
        if (
            config.telegram.allowed_chat_ids
            and chat_id not in config.telegram.allowed_chat_ids
        ):
            return

        if not TRIGGER_PATTERN.search(message.text):
            return

        trigger_ts = str(message.message_id)
        logger.info(
            "🎬 Video idea trigger in chat %s msg %s", chat_id, trigger_ts
        )
        await pipeline_callback(update, context, chat_id, trigger_ts)

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, _handle))

    logger.info("✅ Telegram listener running – waiting for 'potential video idea' triggers...")
    app.run_polling(drop_pending_updates=True)
