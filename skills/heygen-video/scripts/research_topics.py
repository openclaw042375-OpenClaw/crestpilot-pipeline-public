#!/usr/bin/python3
"""
research_topics.py — Zero Signal / OpenClaw
Version: 1.0
Created: 2026-03-01

Research trending topics from Reddit, X, and YouTube, then generate
UGC video scripts for each topic via run_script_writer.py.

Called by run_script_pipeline.sh (automated mode) or directly.

Location: /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/research_topics.py

Usage:
  python3 research_topics.py                         # Reddit + X (default)
  python3 research_topics.py --sources reddit        # Reddit only
  python3 research_topics.py --sources reddit,x,youtube
  python3 research_topics.py --dry-run               # log topics, no script generation
  python3 research_topics.py --limit 5               # max topics per source

Environment Variables:
  OPENROUTER_API_KEY     — required for script generation
  TAVILY_API_KEY         — recommended (primary research source)
  YOUTUBE_API_KEY        — optional (falls back to skip YouTube source)
  TWITTER_BEARER_TOKEN   — optional (falls back to skip X source)
  (Or configure in pipeline-config.json script_pipeline section)

Exit codes:
  0  Success (at least 1 script generated, or dry-run completed)
  1  All sources failed or 0 scripts generated
  2  Config/environment error
"""

import os
import sys
import json
import time
import argparse
import subprocess
from datetime import datetime, date
from pathlib import Path

try:
    import requests
except ImportError:
    print("[research_topics] ERROR: requests library not available. Run: pip3 install requests", file=sys.stderr)
    sys.exit(2)


# ─────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────

OPENCLAW_ROOT = Path("/Users/openclaw/.openclaw")
WORKSPACE = OPENCLAW_ROOT / "workspace"
SCRIPTS_DIR = WORKSPACE / "scripts"
LOGS_DIR = WORKSPACE / "logs"
CONFIG_FILE = WORKSPACE / "pipeline-config.json"
STATE_FILE = WORKSPACE / "pipeline-state.json"
SCRIPT_WRITER = Path(__file__).parent / "run_script_writer.py"


# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────

_LOG_FILE = None


def _log(level, msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] [{level}] {msg}"
    print(line, file=sys.stderr, flush=True)
    if _LOG_FILE:
        try:
            with open(_LOG_FILE, "a") as f:
                f.write(line + "\n")
        except Exception:
            pass


def log(msg):
    _log("INFO", msg)


def log_warn(msg):
    _log("WARN", msg)


def log_error(msg):
    _log("ERROR", msg)


# ─────────────────────────────────────────────
# CONFIG & STATE
# ─────────────────────────────────────────────

def load_config():
    """Load and merge pipeline-config.json settings."""
    if not CONFIG_FILE.exists():
        log_error(f"pipeline-config.json not found: {CONFIG_FILE}")
        sys.exit(2)

    with open(CONFIG_FILE) as f:
        cfg = json.load(f)

    sp = cfg.get("script_pipeline", {})
    return {
        "niche": sp.get("niche", "AI tools for solopreneurs"),
        "default_product": sp.get("default_product", "openclaw-guide"),
        "reddit_subreddits": sp.get("reddit_subreddits", ["artificial", "ChatGPT", "entrepreneur"]),
        "x_search_query": sp.get("x_search_query", "AI tools solopreneur -is:retweet lang:en"),
        "tavily_api_key": sp.get("tavily_api_key") or os.environ.get("TAVILY_API_KEY", ""),
        "youtube_api_key": sp.get("youtube_api_key") or os.environ.get("YOUTUBE_API_KEY", ""),
        "twitter_bearer_token": sp.get("twitter_bearer_token") or os.environ.get("TWITTER_BEARER_TOKEN", ""),
        "topics_per_run": sp.get("topics_per_run", 3),
        "scripts_dir": Path(cfg.get("pipeline", {}).get("scripts_dir", str(SCRIPTS_DIR))),
        "log_file": sp.get("log_file", str(LOGS_DIR / "script-pipeline.log")),
        "research_log_dir": Path(sp.get("research_log_dir", str(LOGS_DIR / "research"))),
    }


def load_state():
    """Load pipeline-state.json, create if missing."""
    if not STATE_FILE.exists():
        return {
            "version": 1,
            "avatar_look_index": 0,
            "last_updated": None,
            "last_script_pipeline_run": None,
            "last_research_date": None,
            "topics_researched_today": [],
            "total_videos_generated": 0,
        }
    with open(STATE_FILE) as f:
        return json.load(f)


def save_state(state):
    """Persist pipeline-state.json atomically."""
    state["last_updated"] = datetime.now().isoformat()
    tmp = str(STATE_FILE) + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, str(STATE_FILE))


def get_todays_topics(state):
    """Return today's already-researched topics, reset if stale."""
    today = date.today().isoformat()
    if state.get("last_research_date") != today:
        return []
    return list(state.get("topics_researched_today", []))


def update_todays_topics(state, new_topics):
    """Add new topics to today's dedup list."""
    today = date.today().isoformat()
    if state.get("last_research_date") != today:
        state["topics_researched_today"] = []
        state["last_research_date"] = today
    existing = set(state["topics_researched_today"])
    for t in new_topics:
        existing.add(t.lower().strip())
    state["topics_researched_today"] = list(existing)


# ─────────────────────────────────────────────
# RESEARCH SOURCES
# ─────────────────────────────────────────────

def _normalize_title(title):
    """Return lowercase stripped title for dedup comparison."""
    return title.lower().strip()


def research_tavily(niche, limit, tavily_api_key, already_seen):
    """
    Primary research source via Tavily Search API.
    Returns list of topic dicts.
    """
    if not tavily_api_key:
        log_warn("Tavily source skipped: TAVILY_API_KEY not configured")
        return []

    results = []
    seen = set(already_seen)

    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            headers={"content-type": "application/json"},
            json={
                "api_key": tavily_api_key,
                "query": niche,
                "search_depth": "advanced",
                "max_results": max(3, min(limit * 3, 20)),
                "include_answer": True,
                "include_images": False,
                "include_raw_content": False,
                "topic": "general",
            },
            timeout=20,
        )

        if resp.status_code == 401:
            log_warn("Tavily source skipped: API key invalid")
            return []
        if resp.status_code == 429:
            log_warn("Tavily source skipped: rate limited")
            return []
        if resp.status_code != 200:
            log_warn(f"Tavily API returned {resp.status_code} — skipping source")
            return []

        data = resp.json()
        for r in data.get("results", []):
            if len(results) >= limit:
                break
            title = (r.get("title") or "").strip()
            url = (r.get("url") or "").strip()
            snippet = (r.get("content") or "").strip()
            if not title or not url:
                continue
            norm = _normalize_title(title)
            if norm in seen:
                continue
            seen.add(norm)
            results.append({
                "title": title,
                "url": url,
                "source": "tavily",
                "snippet": snippet,
                "score": r.get("score", 0),
            })
            log(f"Tavily topic: {title[:80]}")

    except requests.exceptions.Timeout:
        log_warn("Tavily API timed out — skipping source")
    except Exception as e:
        log_warn(f"Tavily API error: {e} — skipping source")

    log(f"Tavily: found {len(results)} topics")
    return results


def research_reddit(niche, subreddits, limit, already_seen):
    """
    Fetch trending posts from Reddit public JSON API.
    No API key required. Uses .json endpoint.
    Returns list of topic dicts.
    """
    results = []
    seen = set(already_seen)
    headers = {"User-Agent": "ZeroSignal/1.0 (openclaw research bot; contact: carlos@zerosignal.ai)"}

    for subreddit in subreddits:
        if len(results) >= limit:
            break
        url = f"https://www.reddit.com/r/{subreddit}/top.json?limit=10&t=day"
        try:
            resp = requests.get(url, headers=headers, timeout=15)
            if resp.status_code == 429:
                log_warn(f"Reddit rate limited on r/{subreddit} — skipping")
                time.sleep(2)
                continue
            if resp.status_code != 200:
                log_warn(f"Reddit r/{subreddit} returned {resp.status_code} — skipping")
                continue

            data = resp.json()
            posts = data.get("data", {}).get("children", [])

            for post in posts:
                if len(results) >= limit:
                    break
                post_data = post.get("data", {})
                title = post_data.get("title", "").strip()
                score = post_data.get("score", 0)
                permalink = post_data.get("permalink", "")

                if not title or score < 10:
                    continue

                norm = _normalize_title(title)
                if norm in seen:
                    continue

                seen.add(norm)
                results.append({
                    "title": title,
                    "url": f"https://reddit.com{permalink}",
                    "score": score,
                    "source": "reddit",
                    "subreddit": subreddit,
                })
                log(f"Reddit topic: {title[:80]} (score: {score})")

            time.sleep(1)  # be polite to Reddit

        except requests.exceptions.Timeout:
            log_warn(f"Reddit r/{subreddit} timed out — skipping")
        except Exception as e:
            log_warn(f"Reddit r/{subreddit} error: {e} — skipping")

    log(f"Reddit: found {len(results)} topics")
    return results


def research_x(search_query, limit, bearer_token, already_seen):
    """
    Search recent tweets via X API v2.
    Requires bearer token. Gracefully skips if token is missing.
    Returns list of topic dicts.
    """
    if not bearer_token:
        log_warn("X source skipped: TWITTER_BEARER_TOKEN not configured")
        return []

    results = []
    seen = set(already_seen)
    url = "https://api.twitter.com/2/tweets/search/recent"
    headers = {"Authorization": f"Bearer {bearer_token}"}
    params = {
        "query": search_query,
        "max_results": max(10, min(limit * 3, 100)),
        "tweet.fields": "public_metrics,created_at",
    }

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=15)
        if resp.status_code == 401:
            log_warn("X source skipped: bearer token is invalid or expired")
            return []
        if resp.status_code == 429:
            log_warn("X source skipped: rate limited")
            return []
        if resp.status_code != 200:
            log_warn(f"X API returned {resp.status_code} — skipping source")
            return []

        data = resp.json()
        tweets = data.get("data", [])

        for tweet in tweets:
            if len(results) >= limit:
                break
            text = tweet.get("text", "").strip()
            tweet_id = tweet.get("id", "")

            # Skip very short tweets or ones with URLs only
            if len(text) < 20:
                continue

            # Clean up for use as a topic (remove URLs, truncate)
            import re
            clean = re.sub(r"https?://\S+", "", text).strip()
            clean = clean[:120].strip()

            if not clean:
                continue

            norm = _normalize_title(clean)
            if norm in seen:
                continue

            seen.add(norm)
            results.append({
                "title": clean,
                "url": f"https://twitter.com/i/web/status/{tweet_id}",
                "source": "x",
                "tweet_id": tweet_id,
            })
            log(f"X topic: {clean[:80]}")

    except requests.exceptions.Timeout:
        log_warn("X API timed out — skipping source")
    except Exception as e:
        log_warn(f"X API error: {e} — skipping source")

    log(f"X: found {len(results)} topics")
    return results


def research_youtube(niche, limit, api_key, already_seen):
    """
    Search YouTube via Data API v3.
    Requires API key. Gracefully skips if key is missing.
    Returns list of topic dicts.
    """
    if not api_key:
        log_warn("YouTube source skipped: youtube_api_key not configured in pipeline-config.json")
        return []

    results = []
    seen = set(already_seen)

    # Published in last 48 hours
    from datetime import timezone, timedelta
    published_after = (datetime.now(timezone.utc) - timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")

    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": niche,
        "type": "video",
        "order": "viewCount",
        "publishedAfter": published_after,
        "maxResults": min(limit * 2, 50),
        "key": api_key,
        "relevanceLanguage": "en",
        "regionCode": "US",
    }

    try:
        resp = requests.get(url, params=params, timeout=15)
        if resp.status_code == 403:
            log_warn("YouTube source skipped: API key invalid or quota exceeded")
            return []
        if resp.status_code != 200:
            log_warn(f"YouTube API returned {resp.status_code} — skipping source")
            return []

        data = resp.json()
        items = data.get("items", [])

        for item in items:
            if len(results) >= limit:
                break
            snippet = item.get("snippet", {})
            title = snippet.get("title", "").strip()
            video_id = item.get("id", {}).get("videoId", "")
            channel = snippet.get("channelTitle", "")

            if not title or not video_id:
                continue

            norm = _normalize_title(title)
            if norm in seen:
                continue

            seen.add(norm)
            results.append({
                "title": title,
                "url": f"https://youtube.com/watch?v={video_id}",
                "source": "youtube",
                "channel": channel,
                "video_id": video_id,
            })
            log(f"YouTube topic: {title[:80]} (by {channel})")

    except requests.exceptions.Timeout:
        log_warn("YouTube API timed out — skipping source")
    except Exception as e:
        log_warn(f"YouTube API error: {e} — skipping source")

    log(f"YouTube: found {len(results)} topics")
    return results


# ─────────────────────────────────────────────
# DEDUPLICATION
# ─────────────────────────────────────────────

def deduplicate_topics(topics, already_seen):
    """
    Remove duplicates within the batch and against already_seen set.
    Uses word overlap for near-duplicate detection.
    """
    seen_norms = set(s.lower().strip() for s in already_seen)
    unique = []

    for topic in topics:
        title = topic["title"]
        norm = _normalize_title(title)

        # Exact match check
        if norm in seen_norms:
            log(f"Skipping duplicate: {title[:60]}")
            continue

        # Near-duplicate check: if 70%+ of words overlap with any seen topic
        words = set(norm.split())
        is_near_dup = False
        for seen_norm in seen_norms:
            seen_words = set(seen_norm.split())
            if not seen_words:
                continue
            overlap = len(words & seen_words) / len(words | seen_words)
            if overlap > 0.7:
                log(f"Skipping near-duplicate ({overlap:.0%} overlap): {title[:60]}")
                is_near_dup = True
                break

        if not is_near_dup:
            seen_norms.add(norm)
            unique.append(topic)

    return unique


# ─────────────────────────────────────────────
# TRANSCRIPT SPLITTING
# ─────────────────────────────────────────────

def split_long_text(text, max_words=120):
    """
    Split a long script/transcript into segments of ~max_words words each.
    Returns list of text chunks suitable for UGC shorts (30-45 seconds).
    Tries to split on sentence boundaries.
    """
    import re
    # Split on sentence-ending punctuation followed by space
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    chunks = []
    current = []
    current_count = 0

    for sentence in sentences:
        word_count = len(sentence.split())
        if current_count + word_count > max_words and current:
            chunks.append(" ".join(current))
            current = [sentence]
            current_count = word_count
        else:
            current.append(sentence)
            current_count += word_count

    if current:
        chunks.append(" ".join(current))

    # Filter out chunks that are too short (less than 30 words) — merge with next
    filtered = []
    buffer = ""
    for chunk in chunks:
        combined = (buffer + " " + chunk).strip()
        if len(combined.split()) >= 30:
            filtered.append(combined)
            buffer = ""
        else:
            buffer = combined

    if buffer:
        if filtered:
            filtered[-1] = filtered[-1] + " " + buffer
        else:
            filtered.append(buffer)

    return filtered


# ─────────────────────────────────────────────
# SCRIPT GENERATION
# ─────────────────────────────────────────────

def generate_script_for_topic(topic_dict, product, scripts_dir, openrouter_key):
    """
    Call run_script_writer.py --topic "{title}" --product {product}.
    Returns (success, script_path_or_none).
    """
    title = topic_dict["title"]
    env = os.environ.copy()
    env["OPENROUTER_API_KEY"] = openrouter_key
    env["SCRIPT_OUTPUT_DIR"] = str(scripts_dir)

    cmd = [
        "/usr/bin/python3",
        str(SCRIPT_WRITER),
        "--mode", "research",
        "--topic", title,
    ]

    log(f"Generating script for: {title[:80]}")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=90,
            env=env,
        )

        if result.returncode != 0:
            log_error(f"Script writer failed (exit {result.returncode}): {result.stderr.strip()[:200]}")
            return False, None

        # Find the most recently written .txt file
        txt_files = sorted(
            scripts_dir.glob("script_*.txt"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if not txt_files:
            log_error("Script writer succeeded but no .txt file found in queue")
            return False, None

        latest = txt_files[0]
        log(f"Script saved: {latest.name}")
        return True, str(latest)

    except subprocess.TimeoutExpired:
        log_error(f"Script writer timed out for topic: {title[:60]}")
        return False, None
    except Exception as e:
        log_error(f"Script writer error: {e}")
        return False, None


def generate_script_from_brief(brief_text, brief_label, product, scripts_dir, openrouter_key):
    """
    Write brief_text to a temp file and call run_script_writer.py --brief <file>.
    Returns (success, script_path_or_none).
    """
    import tempfile

    env = os.environ.copy()
    env["OPENROUTER_API_KEY"] = openrouter_key
    env["SCRIPT_OUTPUT_DIR"] = str(scripts_dir)

    # Write brief to temp file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        tf.write(brief_text)
        brief_path = tf.name

    try:
        cmd = [
            "/usr/bin/python3",
            str(SCRIPT_WRITER),
            "--mode", "research",
            "--brief", brief_path,
        ]

        log(f"Generating script from brief: {brief_label[:60]}")

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=90,
            env=env,
        )

        if result.returncode != 0:
            log_error(f"Script writer failed (exit {result.returncode}): {result.stderr.strip()[:200]}")
            return False, None

        txt_files = sorted(
            scripts_dir.glob("script_*.txt"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if not txt_files:
            log_error("Script writer succeeded but no .txt file found in queue")
            return False, None

        latest = txt_files[0]
        log(f"Brief script saved: {latest.name}")
        return True, str(latest)

    except subprocess.TimeoutExpired:
        log_error(f"Script writer timed out for brief: {brief_label[:60]}")
        return False, None
    except Exception as e:
        log_error(f"Script writer error: {e}")
        return False, None
    finally:
        try:
            os.unlink(brief_path)
        except Exception:
            pass


# ─────────────────────────────────────────────
# RESEARCH LOG
# ─────────────────────────────────────────────

def write_research_log(topics_found, scripts_generated, sources_used, sources_failed, log_dir):
    """Write a JSON research log for this run."""
    log_dir.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()
    log_path = log_dir / f"research_log_{today}.json"

    # Append to existing daily log if present
    existing = []
    if log_path.exists():
        try:
            with open(log_path) as f:
                existing = json.load(f)
            if not isinstance(existing, list):
                existing = [existing]
        except Exception:
            existing = []

    entry = {
        "run_at": datetime.now().isoformat(),
        "topics_found": topics_found,
        "scripts_generated": scripts_generated,
        "sources_used": sources_used,
        "sources_failed": sources_failed,
        "topics_count": len(topics_found),
        "scripts_count": len(scripts_generated),
    }
    existing.append(entry)

    with open(log_path, "w") as f:
        json.dump(existing, f, indent=2)

    log(f"Research log written: {log_path}")
    return str(log_path)


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Research trending topics and generate UGC scripts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 research_topics.py                           # Reddit + X (default)
  python3 research_topics.py --sources reddit          # Reddit only
  python3 research_topics.py --sources reddit,youtube  # Reddit + YouTube
  python3 research_topics.py --dry-run                 # find topics, skip script gen
  python3 research_topics.py --limit 5                 # 5 topics per source
  python3 research_topics.py --niche "AI productivity" # override niche
  python3 research_topics.py --split-transcript brief.txt  # split long text into shorts
        """,
    )

    parser.add_argument("--sources", type=str, default="tavily",
                        help="Comma-separated sources: tavily,reddit,x,youtube (default: tavily)")
    parser.add_argument("--niche", type=str, default=None,
                        help="Topic niche override (default: from config)")
    parser.add_argument("--limit", type=int, default=None,
                        help="Max topics per source (default: from config topics_per_run)")
    parser.add_argument("--product", type=str, default=None,
                        help="Product key for script writer (default: from config)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Log topics found but do not generate scripts")
    parser.add_argument("--log-only", action="store_true",
                        help="Same as --dry-run")
    parser.add_argument("--output-dir", type=str, default=None,
                        help="Override scripts output directory")
    parser.add_argument("--split-transcript", type=str, default=None,
                        metavar="FILE",
                        help="Split a long transcript/script file into multiple 30-45 sec shorts")

    args = parser.parse_args()
    dry_run = args.dry_run or args.log_only

    # Load config
    cfg = load_config()

    # Setup log file
    global _LOG_FILE
    _LOG_FILE = cfg["log_file"]
    Path(_LOG_FILE).parent.mkdir(parents=True, exist_ok=True)

    # Apply overrides
    niche = args.niche or cfg["niche"]
    limit = args.limit or cfg["topics_per_run"]
    product = args.product or cfg["default_product"]
    scripts_dir = Path(args.output_dir) if args.output_dir else cfg["scripts_dir"]
    scripts_dir.mkdir(parents=True, exist_ok=True)

    # Get OpenRouter key
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not openrouter_key and not dry_run:
        log_error("OPENROUTER_API_KEY not set — cannot generate scripts")
        sys.exit(2)

    log(f"Starting research: niche='{niche}' | sources={args.sources} | limit={limit} | dry_run={dry_run}")

    # ── TRANSCRIPT SPLIT MODE ──
    if args.split_transcript:
        transcript_path = Path(args.split_transcript)
        if not transcript_path.exists():
            log_error(f"Transcript file not found: {transcript_path}")
            sys.exit(2)

        full_text = transcript_path.read_text(encoding="utf-8").strip()
        word_count = len(full_text.split())
        log(f"Transcript loaded: {word_count} words from {transcript_path.name}")

        if word_count <= 150:
            # Short enough to rewrite as a single script
            segments = [full_text]
            log("Short transcript — treating as single brief")
        else:
            # 30-60s spoken shorts target (~75-150 words)
            segments = split_long_text(full_text, max_words=150)
            log(f"Split into {len(segments)} raw segments")

        # Cost + quality control: cap manual transcript generation to 2 scripts
        if len(segments) > 2:
            segments = segments[:2]
            log("Capped to 2 segments (manual pipeline default)")

        # Force distinct angles so outputs are not near-duplicates
        perspective_prompts = [
            "Perspective angle: break down this story from the average user's trust/safety point of view.",
            "Perspective angle: break down this story from a business/industry impact point of view.",
        ]

        scripts_generated = []
        for i, segment in enumerate(segments):
            perspective = perspective_prompts[i % len(perspective_prompts)]
            segment_with_angle = (
                f"{perspective} "
                "Do NOT reuse phrasing from other versions. Use a distinct hook and distinct takeaway.\n\n"
                f"{segment}"
            )
            if dry_run:
                log(f"[DRY RUN] Would generate script for segment {i+1}/{len(segments)} ({len(segment.split())} words) with perspective #{i+1}")
                continue
            label = f"segment-{i+1}-of-{len(segments)}"
            ok, path = generate_script_from_brief(segment_with_angle, label, product, scripts_dir, openrouter_key)
            if ok and path:
                scripts_generated.append(path)
            time.sleep(2)  # avoid rate limiting

        if dry_run:
            log(f"[DRY RUN] Would have generated {len(segments)} scripts from transcript")
            sys.exit(0)

        log(f"Transcript processing complete: {len(scripts_generated)}/{len(segments)} scripts generated")
        write_research_log(
            topics_found=[{"title": f"segment-{i+1}", "source": "transcript"} for i in range(len(segments))],
            scripts_generated=scripts_generated,
            sources_used=["transcript"],
            sources_failed=[],
            log_dir=cfg["research_log_dir"],
        )
        sys.exit(0 if scripts_generated else 1)

    # ── RESEARCH MODE ──
    state = load_state()
    already_seen = get_todays_topics(state)
    log(f"Already researched today: {len(already_seen)} topics")

    sources = [s.strip().lower() for s in args.sources.split(",") if s.strip()]
    all_topics = []
    sources_used = []
    sources_failed = []

    for source in sources:
        if source == "tavily":
            topics = research_tavily(
                niche=niche,
                limit=limit,
                tavily_api_key=cfg["tavily_api_key"],
                already_seen=already_seen,
            )
            if topics is not None:
                all_topics.extend(topics)
                if topics or cfg["tavily_api_key"]:
                    sources_used.append("tavily")

        elif source == "reddit":
            topics = research_reddit(
                niche=niche,
                subreddits=cfg["reddit_subreddits"],
                limit=limit,
                already_seen=already_seen,
            )
            if topics is not None:
                all_topics.extend(topics)
                sources_used.append("reddit")
            else:
                sources_failed.append("reddit")

        elif source == "x":
            topics = research_x(
                search_query=cfg["x_search_query"],
                limit=limit,
                bearer_token=cfg["twitter_bearer_token"],
                already_seen=already_seen,
            )
            if topics is not None:
                all_topics.extend(topics)
                if topics or cfg["twitter_bearer_token"]:
                    sources_used.append("x")
            # If no bearer token, it's already warned - don't count as failed

        elif source == "youtube":
            topics = research_youtube(
                niche=niche,
                limit=limit,
                api_key=cfg["youtube_api_key"],
                already_seen=already_seen,
            )
            if topics is not None:
                all_topics.extend(topics)
                if topics or cfg["youtube_api_key"]:
                    sources_used.append("youtube")

        else:
            log_warn(f"Unknown source: {source} — skipping")

    # Deduplicate across sources
    unique_topics = deduplicate_topics(all_topics, already_seen)
    log(f"Total unique topics after dedup: {len(unique_topics)} (from {len(all_topics)} raw)")

    if not unique_topics:
        log_warn("No new topics found — nothing to generate")
        write_research_log([], [], sources_used, sources_failed, cfg["research_log_dir"])
        sys.exit(0)

    # Cap at topics_per_run
    topics_to_process = unique_topics[:limit]
    log(f"Processing {len(topics_to_process)} topics")

    if dry_run:
        log(f"[DRY RUN] Would generate {len(topics_to_process)} scripts:")
        for t in topics_to_process:
            log(f"  [{t['source']}] {t['title'][:80]}")
        write_research_log(topics_to_process, [], sources_used, sources_failed, cfg["research_log_dir"])
        sys.exit(0)

    # Generate scripts
    scripts_generated = []
    for topic in topics_to_process:
        ok, path = generate_script_for_topic(topic, product, scripts_dir, openrouter_key)
        if ok and path:
            scripts_generated.append(path)
        time.sleep(2)  # small delay between API calls

    # Update state
    state = load_state()
    update_todays_topics(state, [t["title"] for t in topics_to_process])
    state["last_script_pipeline_run"] = datetime.now().isoformat()
    save_state(state)

    # Write research log
    write_research_log(
        topics_found=topics_to_process,
        scripts_generated=scripts_generated,
        sources_used=sources_used,
        sources_failed=sources_failed,
        log_dir=cfg["research_log_dir"],
    )

    log(f"Research complete: {len(scripts_generated)}/{len(topics_to_process)} scripts generated")

    # Print summary to stdout for shell orchestrator
    print(json.dumps({
        "status": "ok" if scripts_generated else "no_scripts",
        "topics_found": len(unique_topics),
        "scripts_generated": len(scripts_generated),
        "script_files": scripts_generated,
    }))

    sys.exit(0 if scripts_generated else 1)


if __name__ == "__main__":
    main()
