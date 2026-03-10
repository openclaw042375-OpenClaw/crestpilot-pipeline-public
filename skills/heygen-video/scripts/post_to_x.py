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
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from requests_oauthlib import OAuth1

CONFIG_PATH = "/Users/openclaw/.openclaw/workspace/pipeline-config.json"
LOG_LABEL = "POST_TO_X"

# Retry settings for resilient uploads
MAX_RETRIES = 3
RETRY_BACKOFF = 2  # seconds
CHUNK_DELAY = 0.3  # delay between chunks to avoid connection state issues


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


def create_resilient_session(auth):
    """Create requests session with retry strategy and connection pooling."""
    session = requests.Session()
    session.auth = auth
    
    # Retry strategy: retry on connection errors and 5xx server errors
    retry_strategy = Retry(
        total=5,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["HEAD", "GET", "POST"],
        raise_on_status=False
    )
    
    adapter = HTTPAdapter(
        max_retries=retry_strategy,
        pool_connections=10,
        pool_maxsize=10
    )
    
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    
    return session


def find_unposted_video(video_library_dir, target_video_id=None):
    """Find oldest unposted video.

    Sidecar is optional:
    - Prefer valid sidecars when present
    - Skip malformed sidecars (never crash)
    - If no valid sidecar candidate exists, fall back to oldest MP4
    """
    if not os.path.exists(video_library_dir):
        return None, None

    # 1) Prefer sidecar-driven selection
    sidecars = sorted([
        f for f in os.listdir(video_library_dir)
        if f.endswith(".json")
    ])

    for sidecar_file in sidecars:
        sidecar_path = os.path.join(video_library_dir, sidecar_file)
        try:
            with open(sidecar_path) as f:
                data = json.load(f)
        except Exception:
            # Malformed JSON sidecar — skip
            continue

        if target_video_id and data.get("video_id") != target_video_id:
            continue

        if data.get("posted", False):
            continue

        file_value = data.get("file") or data.get("video_file")
        if not file_value:
            # Sidecar without file pointer — skip (do not crash)
            continue

        mp4_path = file_value if os.path.isabs(file_value) else os.path.join(video_library_dir, file_value)
        if os.path.exists(mp4_path):
            # Normalize to basename for downstream joins/logging
            data["file"] = os.path.basename(mp4_path)
            data.setdefault("video_id", os.path.splitext(data["file"])[0])
            return sidecar_path, data

    # 2) Sidecar-optional fallback: oldest MP4 in folder
    mp4s = sorted([
        f for f in os.listdir(video_library_dir)
        if f.lower().endswith(".mp4")
    ])

    if target_video_id:
        for mp4 in mp4s:
            stem = os.path.splitext(mp4)[0]
            if stem == target_video_id or target_video_id in stem:
                return None, {"video_id": stem, "file": mp4, "posted": False}
        return None, None

    if mp4s:
        mp4 = mp4s[0]
        return None, {"video_id": os.path.splitext(mp4)[0], "file": mp4, "posted": False}

    return None, None


def upload_video_to_x(mp4_path, auth, log_file):
    """Upload video using X chunked media upload with retry and session reuse."""
    file_size = os.path.getsize(mp4_path)
    session = create_resilient_session(auth)
    
    attempt = 0
    last_error = None
    
    while attempt < MAX_RETRIES:
        try:
            attempt += 1
            log(f"{LOG_LABEL}_UPLOAD_INIT | attempt={attempt} | file_size={file_size}", log_file)
            
            # Step 1 — INIT
            init_resp = session.post(
                "https://upload.twitter.com/1.1/media/upload.json",
                data={
                    "command": "INIT",
                    "media_type": "video/mp4",
                    "media_category": "tweet_video",
                    "total_bytes": file_size
                },
                timeout=30
            )
            init_resp.raise_for_status()
            media_id = init_resp.json()["media_id_string"]
            log(f"{LOG_LABEL}_UPLOAD_INIT_OK | media_id={media_id}", log_file)

            # Step 2 — APPEND in 2MB chunks (smaller = more resilient)
            chunk_size = 2 * 1024 * 1024
            segment = 0
            with open(mp4_path, "rb") as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    
                    log(f"{LOG_LABEL}_UPLOAD_CHUNK | segment={segment} | size={len(chunk)}", log_file)
                    append_resp = session.post(
                        "https://upload.twitter.com/1.1/media/upload.json",
                        data={"command": "APPEND", "media_id": media_id, "segment_index": segment},
                        files={"media": chunk},
                        timeout=60
                    )
                    append_resp.raise_for_status()
                    segment += 1
                    time.sleep(CHUNK_DELAY)  # Prevent connection state issues

            log(f"{LOG_LABEL}_UPLOAD_APPEND_OK | segments={segment}", log_file)

            # Step 3 — FINALIZE
            log(f"{LOG_LABEL}_UPLOAD_FINALIZE", log_file)
            fin_resp = session.post(
                "https://upload.twitter.com/1.1/media/upload.json",
                data={"command": "FINALIZE", "media_id": media_id},
                timeout=30
            )
            fin_resp.raise_for_status()

            # Step 4 — Poll processing status
            processing_info = fin_resp.json().get("processing_info")
            while processing_info and processing_info.get("state") in ("pending", "in_progress"):
                wait = processing_info.get("check_after_secs", 5)
                log(f"{LOG_LABEL}_UPLOAD_PROCESSING | state={processing_info.get('state')} | wait={wait}s", log_file)
                time.sleep(wait)
                status_resp = session.get(
                    "https://upload.twitter.com/1.1/media/upload.json",
                    params={"command": "STATUS", "media_id": media_id},
                    timeout=30
                )
                status_resp.raise_for_status()
                processing_info = status_resp.json().get("processing_info")

            if processing_info and processing_info.get("state") == "failed":
                raise Exception(f"Video processing failed: {processing_info}")

            log(f"{LOG_LABEL}_UPLOAD_COMPLETE | media_id={media_id}", log_file)
            session.close()
            return media_id
        
        except (requests.exceptions.SSLError, requests.exceptions.ConnectionError) as e:
            last_error = e
            log(f"{LOG_LABEL}_UPLOAD_ERROR | attempt={attempt} | type={type(e).__name__} | error={str(e)}", log_file)
            
            if attempt < MAX_RETRIES:
                backoff = RETRY_BACKOFF * attempt
                log(f"{LOG_LABEL}_UPLOAD_RETRY | wait={backoff}s", log_file)
                time.sleep(backoff)
                session.close()
                session = create_resilient_session(auth)  # Fresh session
            else:
                session.close()
                raise Exception(f"Upload failed after {MAX_RETRIES} attempts: {str(last_error)}")
        
        except Exception as e:
            session.close()
            log(f"{LOG_LABEL}_UPLOAD_FATAL | attempt={attempt} | error={str(e)}", log_file)
            raise
    
    session.close()
    raise Exception(f"Upload failed after {MAX_RETRIES} attempts: {str(last_error)}")


def post_tweet(text, media_id, auth, log_file):
    """Post tweet with video."""
    session = create_resilient_session(auth)
    try:
        log(f"{LOG_LABEL}_TWEET_POST | media_id={media_id}", log_file)
        resp = session.post(
            "https://api.twitter.com/2/tweets",
            json={
                "text": text,
                "media": {"media_ids": [media_id]}
            },
            timeout=30
        )
        resp.raise_for_status()
        result = resp.json()
        log(f"{LOG_LABEL}_TWEET_POST_OK | tweet_id={result.get('data', {}).get('id')}", log_file)
        return result
    finally:
        session.close()


def mark_posted(sidecar_path, sidecar_data, tweet_id, platform="x"):
    """Update sidecar JSON to mark as posted.

    If sidecar is missing (sidecar-optional mode), skip write gracefully.
    """
    if not sidecar_path:
        return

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
        media_id = upload_video_to_x(mp4_path, auth, log_file)

        # Post tweet
        log(f"{LOG_LABEL}_POSTING | video_id={video_id} | media_id={media_id}", log_file)
        tweet_result = post_tweet(caption, media_id, auth, log_file)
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
