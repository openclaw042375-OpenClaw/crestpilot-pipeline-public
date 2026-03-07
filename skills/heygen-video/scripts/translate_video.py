#!/usr/bin/env python3
"""
Translate a video using HeyGen Video Translate API.

Usage:
    python translate_video.py --video-url "https://example.com/video.mp4" --target-lang "es"
    python translate_video.py --video-url "https://example.com/video.mp4" --target-lang "fr" --mode quality
"""
import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from heygen_utils import api_request, output_success, output_error


SUPPORTED_LANGUAGES = [
    "en", "es", "fr", "de", "it", "pt", "pl", "zh", "ja", "ko",
    "ar", "hi", "id", "nl", "sv", "tr", "vi", "ru", "th", "fil",
    "ms", "ro", "uk", "el", "cs", "da", "fi", "bg", "hr", "sk", "ta"
]


def main():
    parser = argparse.ArgumentParser(description="HeyGen video translation")
    parser.add_argument("--video-url", required=True, help="URL of the source video")
    parser.add_argument("--target-lang", required=True,
                        help=f"Target language code (e.g., es, fr, de, ja, ko, zh)")
    parser.add_argument("--mode", default="fast", choices=["fast", "quality"],
                        help="Translation mode: fast (default) or quality (better lip-sync)")
    parser.add_argument("--title", help="Title for the translated video")
    args = parser.parse_args()

    if args.target_lang not in SUPPORTED_LANGUAGES:
        output_error(
            f"Unsupported language '{args.target_lang}'. "
            f"Supported: {', '.join(SUPPORTED_LANGUAGES)}. "
            f"Check HeyGen docs for full list."
        )
        sys.exit(1)

    payload = {
        "video_url": args.video_url,
        "output_language": args.target_lang,
        "mode": args.mode,
    }
    if args.title:
        payload["title"] = args.title

    result = api_request("POST", "/v2/video_translate", json_body=payload)

    video_id = result.get("data", {}).get("video_translate_id") or result.get("data", {}).get("video_id")

    output_success({
        "video_translate_id": video_id,
        "message": "Video translation initiated",
        "mode": args.mode,
        "target_language": args.target_lang,
        "response": result,
        "next_step": f"Use check_status.py or poll_video.py to monitor progress"
    })


if __name__ == "__main__":
    main()
