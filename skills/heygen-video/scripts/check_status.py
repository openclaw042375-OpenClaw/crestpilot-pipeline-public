#!/usr/bin/env python3
"""
Check HeyGen video generation status.

Usage:
    python check_status.py --video-id "abc123"
"""
import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from heygen_utils import api_request, output_success


def check_video_status(video_id):
    """Check status and return parsed result."""
    result = api_request("GET", "/v1/video_status.get", params={"video_id": video_id})
    data = result.get("data", {})
    return {
        "video_id": video_id,
        "status": data.get("status"),
        "video_url": data.get("video_url"),
        "thumbnail_url": data.get("thumbnail_url"),
        "duration": data.get("duration"),
        "gif_url": data.get("gif_url"),
        "error": data.get("error"),
    }


def main():
    parser = argparse.ArgumentParser(description="Check HeyGen video status")
    parser.add_argument("--video-id", required=True, help="Video ID to check")
    args = parser.parse_args()

    status_info = check_video_status(args.video_id)
    output_success(status_info)


if __name__ == "__main__":
    main()
