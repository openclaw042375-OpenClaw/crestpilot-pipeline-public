#!/usr/bin/env python3
"""
List all available HeyGen avatars.

Usage:
    python list_avatars.py
    python list_avatars.py --filter "Angela"
    python list_avatars.py --json-only
"""
import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from heygen_utils import api_request, output_success


def main():
    parser = argparse.ArgumentParser(description="List HeyGen avatars")
    parser.add_argument("--filter", help="Filter avatars by name (case-insensitive)")
    parser.add_argument("--json-only", action="store_true", help="Output raw JSON only")
    args = parser.parse_args()

    result = api_request("GET", "/v2/avatars")

    avatars = result.get("data", {}).get("avatars", [])

    if args.filter:
        filter_lower = args.filter.lower()
        avatars = [a for a in avatars if filter_lower in a.get("avatar_name", "").lower()
                   or filter_lower in a.get("avatar_id", "").lower()]

    if args.json_only:
        output_success(avatars)
        return

    summary = []
    for a in avatars:
        summary.append({
            "avatar_id": a.get("avatar_id"),
            "avatar_name": a.get("avatar_name"),
            "gender": a.get("gender"),
            "avatar_type": a.get("avatar_type"),
        })

    output_success({
        "count": len(summary),
        "avatars": summary,
        "tip": "Use an avatar_id with generate_video.py --avatar-id <id>"
    })


if __name__ == "__main__":
    main()
