#!/usr/bin/env python3
"""
Poll HeyGen video status until completion (or failure/timeout).

Usage:
    python poll_video.py --video-id "abc123"
    python poll_video.py --video-id "abc123" --interval 15 --timeout 600
    python poll_video.py --video-id "abc123" --download --output video.mp4
"""
import argparse
import sys
import os
import time
import requests
sys.path.insert(0, os.path.dirname(__file__))
from heygen_utils import api_request, output_success, output_error


def main():
    parser = argparse.ArgumentParser(description="Poll HeyGen video until done")
    parser.add_argument("--video-id", required=True, help="Video ID to poll")
    parser.add_argument("--interval", type=int, default=10, help="Seconds between checks (default: 10)")
    parser.add_argument("--timeout", type=int, default=900, help="Max seconds to wait (default: 900 / 15min)")
    parser.add_argument("--download", action="store_true", help="Download video when complete")
    parser.add_argument("--output", default="output.mp4", help="Output filename for download (default: output.mp4)")
    args = parser.parse_args()

    terminal_statuses = {"completed", "failed"}
    start = time.time()

    print(f"Polling video {args.video_id} every {args.interval}s (timeout: {args.timeout}s)...", file=sys.stderr)

    while True:
        elapsed = time.time() - start
        if elapsed > args.timeout:
            output_error(f"Timeout after {args.timeout}s. Video may still be processing.")
            sys.exit(1)

        result = api_request("GET", "/v1/video_status.get", params={"video_id": args.video_id})
        data = result.get("data", {})
        status = data.get("status", "unknown")

        print(f"  [{int(elapsed)}s] Status: {status}", file=sys.stderr)

        if status in terminal_statuses:
            if status == "completed":
                video_url = data.get("video_url")
                response_data = {
                    "video_id": args.video_id,
                    "status": "completed",
                    "video_url": video_url,
                    "thumbnail_url": data.get("thumbnail_url"),
                    "duration": data.get("duration"),
                    "gif_url": data.get("gif_url"),
                    "elapsed_seconds": int(elapsed),
                }

                if args.download and video_url:
                    print(f"  Downloading to {args.output}...", file=sys.stderr)
                    try:
                        dl = requests.get(video_url, stream=True, timeout=120)
                        dl.raise_for_status()
                        with open(args.output, 'wb') as f:
                            for chunk in dl.iter_content(chunk_size=8192):
                                f.write(chunk)
                        response_data["downloaded_to"] = os.path.abspath(args.output)
                    except Exception as e:
                        response_data["download_error"] = str(e)

                output_success(response_data)
                return
            else:
                output_error({
                    "video_id": args.video_id,
                    "status": "failed",
                    "error": data.get("error", "Unknown error"),
                    "elapsed_seconds": int(elapsed),
                })
                sys.exit(1)

        time.sleep(args.interval)


if __name__ == "__main__":
    main()
