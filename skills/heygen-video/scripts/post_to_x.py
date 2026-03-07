#!/usr/bin/env python3
"""
Post a video to X (Twitter) from the video_library.

Reads credentials and paths from pipeline-config.json.
Finds the oldest unposted video, uploads it to X, posts the tweet,
then marks the sidecar JSON as posted.

Usage:
    python post_to_x.py
    python post_to_x.py --caption "Custom tweet text here"
    python post_to_x.py --video-id abc123  (target specific video)
"""
import argparse
import sys
import os
import json
import time
import requests
from requests_oauthlib import OAuth1

CONFIG_PATH = "/Users/openclaw/.openclaw/workspace/pipeline-config.json"
LOG_LABEL = "POST_TO_X"


def load_config():
    if not os.path.exists(CONFIG_PATH):
        print(json.dumps({"success": False, "error": f"Config not found: {CONFIG_PATH}"}))
        sys.exit(1)
    with open(CONFIG_PATH) as f:
        return json.load(f)


def log(msg, log_file):
    from datetime import datetime
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    try:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        with open(log_file, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass


def get_auth(config):
    t = config["twitter"]
    return OAuth1(
        t["consumer_key"],
        t["consumer_secret"],
        t["access_token"],
        t["access_token_secret"]
    )


def find_unposted_video(video_library_dir, target_video_id=None):
    """Find oldest unposted video sidecar JSON."""
    if not os.path.exists(video_library_dir):
        return None, None

    sidecars = sorted([
        f for f in os.listdir(video_library_dir)
        if f.endswith(".json")
    ])

    for sidecar_file in sidecars:
        sidecar_path = os.path.join(video_library_dir, sidecar_file)
        with open(sidecar_path) as f:
            data = json.load(f)

        if target_video_id and data.get("video_id") != target_video_id:
            continue

        if not data.get("posted", False):
            mp4_path = os.path.join(video_library_dir, data["file"])
            if os.path.exists(mp4_path):
                return sidecar_path, data

    return None, None


def upload_video_to_x(mp4_path, auth):
    """Upload video using X chunked media upload."""
    file_size = os.path.getsize(mp4_path)

    # Step 1 — INIT
    init_resp = requests.post(
        "https://upload.twitter.com/1.1/media/upload.json",
        data={
            "command": "INIT",
            "media_type": "video/mp4",
            "media_category": "tweet_video",
            "total_bytes": file_size
        },
        auth=auth
    )
    init_resp.raise_for_status()
    media_id = init_resp.json()["media_id_string"]

    # Step 2 — APPEND in 5MB chunks
    chunk_size = 5 * 1024 * 1024
    segment = 0
    with open(mp4_path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            requests.post(
                "https://upload.twitter.com/1.1/media/upload.json",
                data={"command": "APPEND", "media_id": media_id, "segment_index": segment},
                files={"media": chunk},
                auth=auth
            ).raise_for_status()
            segment += 1

    # Step 3 — FINALIZE
    fin_resp = requests.post(
        "https://upload.twitter.com/1.1/media/upload.json",
        data={"command": "FINALIZE", "media_id": media_id},
        auth=auth
    )
    fin_resp.raise_for_status()

    # Step 4 — Poll processing status
    processing_info = fin_resp.json().get("processing_info")
    while processing_info and processing_info.get("state") in ("pending", "in_progress"):
        wait = processing_info.get("check_after_secs", 5)
        time.sleep(wait)
        status_resp = requests.get(
            "https://upload.twitter.com/1.1/media/upload.json",
            params={"command": "STATUS", "media_id": media_id},
            auth=auth
        )
        status_resp.raise_for_status()
        processing_info = status_resp.json().get("processing_info")

    if processing_info and processing_info.get("state") == "failed":
        raise Exception(f"Video processing failed: {processing_info}")

    return media_id


def post_tweet(text, media_id, auth):
    """Post tweet with video."""
    resp = requests.post(
        "https://api.twitter.com/2/tweets",
        json={
            "text": text,
            "media": {"media_ids": [media_id]}
        },
        auth=auth
    )
    resp.raise_for_status()
    return resp.json()


def mark_posted(sidecar_path, sidecar_data, tweet_id, platform="x"):
    """Update sidecar JSON to mark as posted."""
    from datetime import datetime
    sidecar_data["posted"] = True
    sidecar_data["platforms"] = sidecar_data.get("platforms", []) + [platform]
    sidecar_data["posted_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sidecar_data["tweet_id"] = tweet_id
    with open(sidecar_path, "w") as f:
        json.dump(sidecar_data, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Post video to X from video_library")
    parser.add_argument("--caption", help="Tweet text (default: auto-generated)")
    parser.add_argument("--video-id", help="Target specific video ID")
    args = parser.parse_args()

    config = load_config()
    log_file = config["pipeline"]["log_file"]
    video_library_dir = config["pipeline"]["video_library_dir"]
    auth = get_auth(config)

    # Find unposted video
    sidecar_path, sidecar_data = find_unposted_video(video_library_dir, args.video_id)
    if not sidecar_data:
        log(f"{LOG_LABEL}_SKIP | reason=no_unposted_videos", log_file)
        print(json.dumps({"success": True, "message": "No unposted videos found"}))
        return

    mp4_path = os.path.join(video_library_dir, sidecar_data["file"])
    video_id = sidecar_data["video_id"]

    log(f"{LOG_LABEL}_START | video_id={video_id} | file={sidecar_data['file']}", log_file)

    # Caption
    caption = args.caption or "New video generated by Zero Signal AI pipeline. #AI #OpenClaw #ZeroSignal"

    try:
        # Upload video
        log(f"{LOG_LABEL}_UPLOADING | video_id={video_id}", log_file)
        media_id = upload_video_to_x(mp4_path, auth)

        # Post tweet
        log(f"{LOG_LABEL}_POSTING | video_id={video_id} | media_id={media_id}", log_file)
        tweet_result = post_tweet(caption, media_id, auth)
        tweet_id = tweet_result.get("data", {}).get("id", "unknown")

        # Mark posted
        mark_posted(sidecar_path, sidecar_data, tweet_id)

        log(f"{LOG_LABEL}_COMPLETE | video_id={video_id} | tweet_id={tweet_id}", log_file)
        print(json.dumps({
            "success": True,
            "video_id": video_id,
            "tweet_id": tweet_id,
            "message": "Video posted to X successfully"
        }, indent=2))

    except Exception as e:
        log(f"{LOG_LABEL}_FAILED | video_id={video_id} | error={str(e)}", log_file)
        print(json.dumps({"success": False, "error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
