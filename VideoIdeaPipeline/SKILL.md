---
name: Video Idea Pipeline
description: >
  Automated video idea pipeline triggered by Telegram mentions. Researches topics
  via X/Twitter, queries the knowledge base, deduplicates against previous pitches,
  and creates structured Asana cards with research findings and suggested angles.
homepage: https://github.com/openclaw/video-idea-pipeline
metadata:
  emoji: 🎬
  requires:
    - python-telegram-bot
    - openai
    - asana
    - tweepy
    - numpy
  env:
    - TELEGRAM_BOT_TOKEN
    - OPENROUTER_API_KEY
    - ASANA_ACCESS_TOKEN
    - ASANA_PROJECT_GID
    - ASANA_WORKSPACE_GID
---

# 🎬 Video Idea Pipeline

An OpenClaw skill that turns Telegram conversations into researched, deduplicated
video pitch cards in Asana.

## Trigger

Send `potential video idea` in a Telegram chat where the **videomarketer** bot
is active, followed by your concept description.

## Pipeline Flow

```
Telegram Mention → X/Twitter Research → KB Query → Dedup Check → Asana Card
```

1. **Telegram Trigger** – Listens for the keyword phrase via the videomarketer bot.
2. **Thread Reading** – Reads the Telegram reply chain for context.
3. **X/Twitter Research** – Searches X for relevant conversations, trending angles, and sentiment.
4. **Knowledge Base Query** – Queries OpenClaw's knowledge base for related content you've already saved.
5. **Deduplication** – Runs semantic similarity against all previous pitches. If any score > 40%, it's flagged as a duplicate and skipped.
6. **Asana Card** – Creates a structured card in the Video Pipeline project with the idea, research, sources, and angles.
7. **Telegram Response** – Posts a completion message with the Asana link back in the thread.

## Pitch Tracking

All pitches are tracked with statuses:
- `pitched` – Idea submitted and card created
- `accepted` – You approved the idea
- `rejected` – You passed on the idea
- `produced` – Video was produced
- `duplicate` – Flagged as too similar to an existing pitch

The system learns from your accept/reject feedback to improve future suggestions.

## Setup

```bash
cp .env.example .env
# Fill in your Telegram bot token and Asana keys
# OpenRouter auth is provided by openclaw
pip install -e ".[dev]"
python -m video_idea_pipeline.main
```

## Commands

| Command | Description |
|---------|-------------|
| `python -m video_idea_pipeline.main` | Start the Telegram listener |
| `openclaw-video status` | Show pitch statistics |
| `openclaw-video list` | List all tracked pitches |
| `openclaw-video feedback <id> <accept\|reject>` | Give feedback on a pitch |
| `openclaw-video export` | Export pitches to JSON |
