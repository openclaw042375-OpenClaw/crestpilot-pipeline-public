#!/usr/bin/env python3
import datetime as dt
import os
import textwrap
import requests

YOUTUBE_API = "https://www.googleapis.com/youtube/v3"
NICHES = [
    "AI news",
    "LLMs",
    "OpenClaw",
    "OpenAI",
]


def get_api_key() -> str | None:
    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if key:
        return key
    key_path = os.path.expanduser("~/.openclaw/creds/youtube/api_key.txt")
    if os.path.exists(key_path):
        with open(key_path, "r", encoding="utf-8") as f:
            key = f.read().strip()
            if key:
                return key
    return None


def api_get(path: str, params: dict) -> dict:
    r = requests.get(f"{YOUTUBE_API}/{path}", params=params, timeout=25)
    r.raise_for_status()
    return r.json()


def top_trending(api_key: str, region: str = "US", max_results: int = 10):
    data = api_get(
        "videos",
        {
            "part": "snippet,statistics",
            "chart": "mostPopular",
            "regionCode": region,
            "maxResults": max_results,
            "key": api_key,
        },
    )
    return data.get("items", [])


def search_topic(api_key: str, q: str, region: str = "US", max_results: int = 5):
    data = api_get(
        "search",
        {
            "part": "snippet",
            "q": q,
            "type": "video",
            "order": "viewCount",
            "regionCode": region,
            "maxResults": max_results,
            "publishedAfter": (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)).isoformat(),
            "key": api_key,
        },
    )
    return data.get("items", [])


def video_line(idx: int, title: str, channel: str, url: str) -> str:
    title = " ".join(title.split())[:110]
    return f"{idx}. {title} — {channel}\n   {url}"


def build_report() -> str:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M %Z")
    api_key = get_api_key()
    if not api_key:
        return textwrap.dedent(
            f"""
            Daily YouTube Ideas Report ({now})

            Setup needed: YOUTUBE_API_KEY missing.
            Add key to ~/.openclaw/creds/youtube/api_key.txt
            Then this report will auto-populate daily trends and niche ideas.
            """
        ).strip()

    sections = [f"Daily YouTube Ideas Report ({now})"]

    try:
        trending = top_trending(api_key, region="US", max_results=10)
    except Exception as e:
        return f"Daily YouTube Ideas Report ({now})\n\nYouTube API error: {e}"

    sections.append("\nTop US Trending (general):")
    for i, item in enumerate(trending[:10], 1):
        vid = item.get("id", "")
        sn = item.get("snippet", {})
        sections.append(video_line(i, sn.get("title", ""), sn.get("channelTitle", ""), f"https://www.youtube.com/watch?v={vid}"))

    for niche in NICHES:
        try:
            rows = search_topic(api_key, niche, region="US", max_results=5)
        except Exception:
            rows = []

        sections.append(f"\nNiche: {niche}")
        if not rows:
            sections.append("No results returned.")
            continue

        for i, item in enumerate(rows, 1):
            vid = (item.get("id") or {}).get("videoId", "")
            sn = item.get("snippet", {})
            sections.append(video_line(i, sn.get("title", ""), sn.get("channelTitle", ""), f"https://www.youtube.com/watch?v={vid}"))

    sections.append(
        "\nQuick content angles for today:\n"
        "- Explain one breaking AI news item in 45-60s\n"
        "- Compare 2 LLM updates and who should care\n"
        "- OpenClaw workflow demo: one real automation use-case\n"
        "- OpenAI release summary + practical creator takeaway"
    )

    return "\n".join(sections)


if __name__ == "__main__":
    print(build_report())
