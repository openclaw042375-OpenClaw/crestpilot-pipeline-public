# 🎬 Video Idea Pipeline

An OpenClaw skill that turns Telegram conversations into researched, deduplicated video
pitch cards in Asana. Runs natively on macOS.

## Pipeline Flow

```
Telegram Mention ──→ X/Twitter Research ──→ KB Query ──→ Dedup > 40%? ──→ Skip
                                                             │ No
                                                             ▼
                                                       Asana Card Created
```

1. **Telegram Trigger** — Listens for `potential video idea` via the videomarketer bot
2. **Thread Reading** — Reads the Telegram reply chain for context
3. **X/Twitter Research** — Searches X for relevant conversations, trending angles, sentiment
4. **Knowledge Base Query** — Queries MissionControl's KB for related saved content
5. **Dedup Check** — Semantic similarity against all previous pitches (threshold: 40%)
6. **Synthesis** — LLM (via OpenRouter) generates a polished title, description, angles, and sources
7. **Asana Card** — Creates a structured card in the Video Pipeline project
8. **Telegram Response** — Posts the Asana link and angles back in the thread

## Quick Start

```bash
# Setup
chmod +x setup.sh && ./setup.sh

# Edit your Telegram and Asana keys (OpenRouter auth comes from openclaw)
vim .env

# Activate and run
source .venv/bin/activate
python -m video_idea_pipeline.main
```

## CLI Commands

```bash
openclaw-video status              # Pitch statistics
openclaw-video list                # All tracked pitches
openclaw-video list -s accepted    # Filter by status
openclaw-video show <id>           # Full pitch details
openclaw-video feedback <id> accept --comment "love the angle"
openclaw-video feedback <id> reject --comment "too similar to last month"
openclaw-video produced <id>       # Mark as produced
openclaw-video preferences         # View learned preferences
openclaw-video history             # Recent feedback log
openclaw-video export              # Export all pitches to JSON
openclaw-video run                 # Start the Telegram listener
```

## Pitch Statuses

| Status | Meaning |
|--------|---------|
| `pitched` | Idea submitted, Asana card created |
| `accepted` | You approved the idea |
| `rejected` | You passed on the idea |
| `produced` | Video was made |
| `duplicate` | Flagged as >40% similar to existing pitch |

## Feedback Learning

The system tracks your accept/reject decisions and builds a preference profile.
After 3+ feedback decisions, it starts scoring new ideas against your patterns.
Use `openclaw-video preferences` to see what it's learned.

## Architecture

```
video_idea_pipeline/
├── __init__.py            # Package init
├── config.py              # Pipeline-specific config (Telegram, Asana, dedup)
├── llm.py                 # Centralised OpenRouter LLM helper
├── models.py              # Data models (VideoIdea, PitchRecord, etc.)
├── database.py            # SQLite pitch storage + embeddings
├── embeddings.py          # Thin wrapper around openclaw embeddings
├── telegram_handler.py    # Telegram trigger detection, thread reading, responses
├── twitter_research.py    # X/Twitter search + LLM analysis
├── kb_query.py            # MissionControl knowledge base queries (via openclaw)
├── dedup.py               # Semantic similarity deduplication
├── synthesizer.py         # LLM idea synthesis (title, angles, sources)
├── asana_client.py        # Asana task creation
├── feedback.py            # Preference learning from accept/reject
├── pipeline.py            # Main orchestrator (async)
├── main.py                # Entrypoint (Telegram listener)
└── cli.py                 # Click CLI for management
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | ✅ | Videomarketer Telegram bot token |
| `OPENROUTER_API_KEY` | ✅ | Provided by openclaw (override in .env if standalone) |
| `ASANA_ACCESS_TOKEN` | ⬜ | Asana personal access token |
| `ASANA_WORKSPACE_GID` | ⬜ | Asana workspace GID |
| `ASANA_PROJECT_GID` | ⬜ | Video Pipeline project GID |
| `TELEGRAM_ALLOWED_CHAT_IDS` | ⬜ | Comma-separated chat IDs (blank = all) |
| `DEDUP_THRESHOLD` | ⬜ | Similarity threshold (default: 0.40) |
| `OPENCLAW_LLM_MODEL` | ⬜ | Override LLM model (default: openai/gpt-5.3-codex) |

## Testing

```bash
pytest tests/ -v
```
