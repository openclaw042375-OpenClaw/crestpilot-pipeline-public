#!/usr/bin/env python3
"""
List all available HeyGen voices.

Usage:
    python list_voices.py
    python list_voices.py --language English
    python list_voices.py --filter "male"
"""
import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from heygen_utils import api_request, output_success


def main():
    parser = argparse.ArgumentParser(description="List HeyGen voices")
    parser.add_argument("--language", help="Filter by language (e.g., English, Spanish)")
    parser.add_argument("--filter", help="Filter voices by name (case-insensitive)")
    args = parser.parse_args()

    result = api_request("GET", "/v2/voices")

    voices = result.get("data", {}).get("voices", [])

    if args.language:
        lang_lower = args.language.lower()
        voices = [v for v in voices if lang_lower in v.get("language", "").lower()]

    if args.filter:
        filter_lower = args.filter.lower()
        voices = [v for v in voices if filter_lower in v.get("name", "").lower()
                  or filter_lower in v.get("voice_id", "").lower()]

    summary = []
    for v in voices:
        summary.append({
            "voice_id": v.get("voice_id"),
            "name": v.get("name"),
            "language": v.get("language"),
            "gender": v.get("gender"),
            "support_interactive_avatar": v.get("support_interactive_avatar", False),
        })

    output_success({
        "count": len(summary),
        "voices": summary,
        "tip": "Use a voice_id with generate_video.py --voice-id <id>"
    })


if __name__ == "__main__":
    main()
