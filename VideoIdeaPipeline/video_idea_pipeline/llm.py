"""LLM helper – routes all chat completions through OpenRouter.

Uses the OPENROUTER_API_KEY from openclaw.json / env and the OpenAI-compatible
API at https://openrouter.ai/api/v1.  Every module that needs LLM calls should
import `chat_completion` from here instead of creating its own OpenAI client.
"""

from __future__ import annotations

import logging
import os
from functools import lru_cache
from typing import Any

logger = logging.getLogger(__name__)

# Default model matches the "codex" alias in openclaw.json
DEFAULT_MODEL = os.getenv(
    "OPENCLAW_LLM_MODEL", "openai/gpt-5.3-codex"
)


@lru_cache(maxsize=1)
def _get_client():
    """Return a singleton OpenAI client pointed at OpenRouter."""
    from openai import OpenAI

    api_key = os.getenv("OPENROUTER_API_KEY", "")
    if not api_key:
        raise RuntimeError(
            "OPENROUTER_API_KEY not set – check your openclaw.json or .env"
        )

    client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
    )
    logger.info("LLM client ready (OpenRouter, model=%s)", DEFAULT_MODEL)
    return client


def chat_completion(
    messages: list[dict[str, str]],
    *,
    model: str | None = None,
    temperature: float = 0.4,
    max_tokens: int = 1500,
    **kwargs: Any,
) -> str:
    """Send a chat completion through OpenRouter and return the text.

    Args:
        messages: Standard OpenAI-format messages list.
        model: Override model ID (default: openai/gpt-5.3-codex).
        temperature: Sampling temperature.
        max_tokens: Max response tokens.

    Returns:
        The assistant's response text.
    """
    client = _get_client()
    model = model or DEFAULT_MODEL

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )
        return response.choices[0].message.content or ""
    except Exception as e:
        logger.error("LLM call failed (model=%s): %s", model, e)
        raise
