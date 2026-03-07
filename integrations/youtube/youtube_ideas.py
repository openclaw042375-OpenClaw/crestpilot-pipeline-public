#!/usr/bin/env python3
import argparse
import os
import requests
from urllib.parse import urlencode

YOUTUBE_API = "https://www.googleapis.com/youtube/v3"


def must_env(name: str) -> str:
    v = os.getenv(name, "").strip()
    if not v:
        raise SystemExit(f"Missing env var: {name}")
    return v


def top_trending(api_key: str, region: str, category: str | None, max_results: int):
    params = {
        "part": "snippet,statistics",
        "chart": "mostPopular",
        "regionCode": region,
        "maxResults": max_results,
        "key": api_key,
    }
    if category:
        params["videoCategoryId"] = category

    r = requests.get(f"{YOUTUBE_API}/videos", params=params, timeout=20)
    r.raise_for_status()
    return r.json().get("items", [])


def search_videos(api_key: str, query: str, region: str, max_results: int):
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "order": "viewCount",
        "regionCode": region,
        "maxResults": max_results,
        "key": api_key,
    }
    r = requests.get(f"{YOUTUBE_API}/search", params=params, timeout=20)
    r.raise_for_status()
    return r.json().get("items", [])


def print_trending(items):
    print("\n=== Trending Videos ===")
    for i, it in enumerate(items, 1):
        vid = it.get("id")
        sn = it.get("snippet", {})
        st = it.get("statistics", {})
        title = sn.get("title", "")
        channel = sn.get("channelTitle", "")
        views = st.get("viewCount", "?")
        url = f"https://www.youtube.com/watch?v={vid}" if vid else ""
        print(f"{i:02d}. {title}\n    Channel: {channel} | Views: {views}\n    {url}")


def print_search(items):
    print("\n=== Search (sorted by viewCount) ===")
    for i, it in enumerate(items, 1):
        vid = (it.get("id") or {}).get("videoId")
        sn = it.get("snippet", {})
        title = sn.get("title", "")
        channel = sn.get("channelTitle", "")
        published = sn.get("publishedAt", "")
        url = f"https://www.youtube.com/watch?v={vid}" if vid else ""
        print(f"{i:02d}. {title}\n    Channel: {channel} | Published: {published}\n    {url}")


def main():
    p = argparse.ArgumentParser(description="Fetch YouTube trending + search ideas")
    p.add_argument("--region", default="US", help="Region code, e.g., US")
    p.add_argument("--category", default=None, help="YouTube category ID (optional)")
    p.add_argument("--max", type=int, default=10, help="Max results")
    p.add_argument("--query", default=None, help="Optional search query")
    args = p.parse_args()

    api_key = must_env("YOUTUBE_API_KEY")

    trending = top_trending(api_key, args.region, args.category, args.max)
    print_trending(trending)

    if args.query:
        search = search_videos(api_key, args.query, args.region, args.max)
        print_search(search)


if __name__ == "__main__":
    main()
