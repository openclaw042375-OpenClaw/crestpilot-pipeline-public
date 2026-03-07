#!/usr/bin/env python3
"""
Zero Signal — Upload Video to YouTube Shorts
=============================================
Uploads a video file to YouTube as a Short with auto-generated metadata.

Usage:
    # Basic — auto-generates title and description from sidecar metadata
    python3 upload_to_youtube.py --video /path/to/video.mp4 --sidecar /path/to/video.json

    # With explicit metadata
    python3 upload_to_youtube.py --video /path/to/video.mp4 \
        --title "AI Just Changed Everything" \
        --description "Breaking news about AI regulation..." \
        --tags "AI,technology,news"

    # With custom credential paths
    python3 upload_to_youtube.py --video /path/to/video.mp4 --sidecar /path/to/video.json \
        --client-secrets /path/to/client_secret.json \
        --token /path/to/youtube_token.json

Environment:
    YOUTUBE_CLIENT_SECRETS — path to client_secret.json (fallback)
    YOUTUBE_TOKEN — path to youtube_token.json (fallback)

Output:
    JSON to stdout: {"success": true, "data": {"video_id": "...", "url": "..."}}
"""

import argparse
import json
import os
import sys
import time
import re

try:
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
except ImportError:
    print(json.dumps({
        "success": False,
        "error": "Required packages not installed. Run: pip3 install google-auth google-auth-oauthlib google-api-python-client --break-system-packages"
    }))
    sys.exit(1)

# ─────────────────────────────────────────────
# Default credential paths
# ─────────────────────────────────────────────
DEFAULT_TOKEN_PATH = os.path.expanduser("/Users/openclaw/.openclaw/creds/youtube-oauth/youtube_token.json")
DEFAULT_CLIENT_SECRETS_PATH = os.path.expanduser("/Users/openclaw/.openclaw/creds/youtube-oauth/client_secret.json")

# ─────────────────────────────────────────────
# Standard CTA and hashtags for Zero Signal
# ─────────────────────────────────────────────
STANDARD_CTA = (
    "\n\n🔔 Subscribe to Zero Signal News for daily AI & tech updates!"
    "\n👍 Like this video if you found it useful."
    "\n💬 Drop your thoughts in the comments!"
)

STANDARD_HASHTAGS = "#Shorts #AI #Technology #News #ZeroSignalNews #TechNews #AINews"

# YouTube category IDs
CATEGORY_SCIENCE_TECH = "28"
CATEGORY_NEWS_POLITICS = "25"
CATEGORY_EDUCATION = "27"


def load_credentials(token_path, client_secrets_path):
    """Load and refresh YouTube OAuth credentials."""
    if not os.path.exists(token_path):
        output_error(f"Token file not found: {token_path}")
        output_error("Run youtube_auth.py first to generate the token.")
        sys.exit(1)

    with open(token_path, "r") as f:
        token_data = json.load(f)

    credentials = Credentials(
        token=token_data.get("token"),
        refresh_token=token_data.get("refresh_token"),
        token_uri=token_data.get("token_uri", "https://oauth2.googleapis.com/token"),
        client_id=token_data.get("client_id"),
        client_secret=token_data.get("client_secret"),
        scopes=token_data.get("scopes", [
            "https://www.googleapis.com/auth/youtube.upload",
            "https://www.googleapis.com/auth/youtube",
        ]),
    )

    # Auto-refresh if expired
    if credentials.expired or not credentials.valid:
        try:
            credentials.refresh(Request())
            # Save refreshed token
            token_data["token"] = credentials.token
            with open(token_path, "w") as f:
                json.dump(token_data, f, indent=2)
        except Exception as e:
            output_error(f"Failed to refresh token: {e}")
            output_error("You may need to re-run youtube_auth.py")
            sys.exit(1)

    return credentials


def extract_metadata_from_sidecar(sidecar_path):
    """Extract video metadata from the pipeline's sidecar JSON."""
    if not os.path.exists(sidecar_path):
        return {}

    with open(sidecar_path, "r") as f:
        sidecar = json.load(f)

    # Try to read the actual script file for a proper topic
    script_file = sidecar.get("script_file", "")
    topic = ""

    # First, try to read the script file content for Topic/Title metadata
    if script_file:
        # The script file might have .processing appended — try both
        paths_to_try = [
            script_file,
            script_file.replace(".processing", ""),
            script_file + ".processing",
        ]
        for path in paths_to_try:
            if os.path.exists(path):
                try:
                    with open(path, "r") as f:
                        content = f.read(2000)  # Read first 2000 chars for metadata
                    # Look for Topic: or Title: lines
                    topic_match = re.search(
                        r'(?:Topic|Title|📌\s*Topic|Subject)\s*:\s*(.+)',
                        content, re.IGNORECASE
                    )
                    if topic_match:
                        topic = topic_match.group(1).strip().strip('"\'').strip('*')
                        break
                    # Look for markdown H1
                    h1_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
                    if h1_match:
                        topic = h1_match.group(1).strip().strip('"\'').strip('*')
                        break
                except Exception:
                    pass

    # Fallback: clean up the filename (but make it presentable)
    if not topic and script_file:
        basename = os.path.basename(script_file).replace(".md", "").replace(".processing", "").replace(".txt", "")
        # Remove common prefixes like "script_1_" or "script_"
        basename = re.sub(r'^script[_\s]*\d*[_\s]*', '', basename, flags=re.IGNORECASE)
        # Remove timestamps like "20260306_1302"
        basename = re.sub(r'_?\d{8}[_\s]?\d{4,6}', '', basename)
        # Clean up
        topic = basename.replace("-", " ").replace("_", " ").strip()
        topic = " ".join(topic.split())  # normalize whitespace
        if topic:
            topic = topic.title()

    return {
        "topic": topic,
        "script_file": script_file,
        "video_id_heygen": sidecar.get("video_id", ""),
        "avatar_id": sidecar.get("avatar_id", ""),
        "generated_at": sidecar.get("generated_at", ""),
    }


def extract_metadata_from_script(script_path):
    """Try to extract title/topic from the actual script markdown file."""
    if not script_path or not os.path.exists(script_path):
        return {}

    try:
        with open(script_path, "r") as f:
            content = f.read()

        metadata = {}

        # Look for Topic: line
        topic_match = re.search(r'(?:Topic|Title|📌\s*Topic)\s*:\s*(.+)', content, re.IGNORECASE)
        if topic_match:
            metadata["topic"] = topic_match.group(1).strip().strip('"\'')

        # Look for Angle: line
        angle_match = re.search(r'(?:Angle|🎯\s*Angle)\s*:\s*(.+)', content, re.IGNORECASE)
        if angle_match:
            metadata["angle"] = angle_match.group(1).strip().strip('"\'')

        # Look for SEO Keywords
        kw_match = re.search(r'(?:SEO Keywords|Keywords|🔑)\s*:\s*(.+)', content, re.IGNORECASE)
        if kw_match:
            metadata["keywords"] = kw_match.group(1).strip()

        # Look for Hashtags
        ht_match = re.search(r'(?:Hashtags|#️⃣)\s*:\s*(.+)', content, re.IGNORECASE)
        if ht_match:
            metadata["hashtags"] = ht_match.group(1).strip()

        return metadata

    except Exception:
        return {}


def build_title(topic, metadata):
    """Build a YouTube-friendly title (max 100 chars)."""
    if topic:
        title = topic
    elif metadata.get("topic"):
        title = metadata["topic"]
    else:
        title = f"Zero Signal News — {time.strftime('%B %d, %Y')}"

    # Ensure it's YouTube Short friendly
    if len(title) > 95:
        title = title[:92] + "..."

    return title


def build_description(topic, metadata):
    """Build a YouTube description with CTA and hashtags."""
    parts = []

    # Opening line
    if topic:
        parts.append(f"📰 {topic}")
    elif metadata.get("topic"):
        parts.append(f"📰 {metadata['topic']}")

    if metadata.get("angle"):
        parts.append(f"\n{metadata['angle']}")

    # Standard CTA
    parts.append(STANDARD_CTA)

    # Hashtags — custom from script metadata + standard
    custom_hashtags = metadata.get("hashtags", "")
    if custom_hashtags:
        parts.append(f"\n{custom_hashtags}")
    parts.append(f"\n{STANDARD_HASHTAGS}")

    return "\n".join(parts)


def build_tags(metadata):
    """Build tag list for YouTube."""
    base_tags = [
        "AI", "artificial intelligence", "technology", "tech news",
        "AI news", "Zero Signal News", "Shorts",
    ]

    # Add keywords from script metadata
    if metadata.get("keywords"):
        extra = [k.strip() for k in metadata["keywords"].split(",")]
        base_tags.extend(extra)

    # Deduplicate while preserving order
    seen = set()
    unique_tags = []
    for tag in base_tags:
        tag_lower = tag.lower()
        if tag_lower not in seen:
            seen.add(tag_lower)
            unique_tags.append(tag)

    return unique_tags[:30]  # YouTube max is 500 chars total, ~30 tags is safe


def upload_video(youtube, video_path, title, description, tags, category_id, privacy="public"):
    """Upload video to YouTube."""
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": category_id,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            "shortsSamplingEnabled": True,
        },
    }

    media = MediaFileUpload(
        video_path,
        mimetype="video/mp4",
        resumable=True,
        chunksize=10 * 1024 * 1024,  # 10MB chunks
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    # Execute with resumable upload and progress tracking
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            progress = int(status.progress() * 100)
            print(f"Uploading... {progress}%", file=sys.stderr)

    return response


def update_sidecar(sidecar_path, youtube_video_id, youtube_url):
    """Update the pipeline's sidecar JSON with YouTube posting info."""
    if not os.path.exists(sidecar_path):
        return

    try:
        with open(sidecar_path, "r") as f:
            data = json.load(f)

        data["posted"] = True
        if "posted_to" not in data:
            data["posted_to"] = []
        data["posted_to"].append("youtube")
        data["youtube_video_id"] = youtube_video_id
        data["youtube_url"] = youtube_url

        with open(sidecar_path, "w") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Warning: Could not update sidecar: {e}", file=sys.stderr)


def output_success(data):
    print(json.dumps({"success": True, "data": data}, indent=2))


def output_error(message):
    print(json.dumps({"success": False, "error": message}, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Upload video to YouTube Shorts")
    parser.add_argument("--video", required=True, help="Path to the MP4 video file")
    parser.add_argument("--sidecar", help="Path to the sidecar .json metadata file")
    parser.add_argument("--script-file", help="Path to the original script .md file (for metadata extraction)")
    parser.add_argument("--title", help="Video title (auto-generated if omitted)")
    parser.add_argument("--description", help="Video description (auto-generated if omitted)")
    parser.add_argument("--tags", help="Comma-separated tags (auto-generated if omitted)")
    parser.add_argument("--category", default=CATEGORY_SCIENCE_TECH,
                        choices=[CATEGORY_SCIENCE_TECH, CATEGORY_NEWS_POLITICS, CATEGORY_EDUCATION],
                        help="YouTube category ID (default: 28 = Science & Technology)")
    parser.add_argument("--privacy", default="public",
                        choices=["public", "private", "unlisted"],
                        help="Privacy status (default: public)")
    parser.add_argument("--client-secrets",
                        default=os.environ.get("YOUTUBE_CLIENT_SECRETS", DEFAULT_CLIENT_SECRETS_PATH),
                        help="Path to client_secret.json")
    parser.add_argument("--token",
                        default=os.environ.get("YOUTUBE_TOKEN", DEFAULT_TOKEN_PATH),
                        help="Path to youtube_token.json")

    args = parser.parse_args()

    # Validate video file
    if not os.path.exists(args.video):
        output_error(f"Video file not found: {args.video}")
        sys.exit(1)

    file_size = os.path.getsize(args.video)
    if file_size < 1000:
        output_error(f"Video file too small ({file_size} bytes) — likely invalid")
        sys.exit(1)

    # Load credentials
    credentials = load_credentials(args.token, args.client_secrets)
    youtube = build("youtube", "v3", credentials=credentials)

    # Gather metadata
    sidecar_metadata = {}
    if args.sidecar:
        sidecar_metadata = extract_metadata_from_sidecar(args.sidecar)

    script_metadata = {}
    script_path = args.script_file or sidecar_metadata.get("script_file")
    if script_path:
        script_metadata = extract_metadata_from_script(script_path)

    # Merge metadata (explicit args > script > sidecar)
    merged = {**sidecar_metadata, **script_metadata}

    # Build final metadata
    title = args.title or build_title(None, merged)
    description = args.description or build_description(None, merged)
    tags = args.tags.split(",") if args.tags else build_tags(merged)

    print(f"Uploading to YouTube Shorts:", file=sys.stderr)
    print(f"  Title: {title}", file=sys.stderr)
    print(f"  Tags: {', '.join(tags[:5])}...", file=sys.stderr)
    print(f"  Category: {args.category}", file=sys.stderr)
    print(f"  Privacy: {args.privacy}", file=sys.stderr)
    print(f"  File: {args.video} ({file_size / (1024*1024):.1f}MB)", file=sys.stderr)

    # Upload
    try:
        response = upload_video(
            youtube=youtube,
            video_path=args.video,
            title=title,
            description=description,
            tags=tags,
            category_id=args.category,
            privacy=args.privacy,
        )

        video_id = response.get("id", "")
        youtube_url = f"https://youtube.com/shorts/{video_id}"

        # Update sidecar
        if args.sidecar:
            update_sidecar(args.sidecar, video_id, youtube_url)

        output_success({
            "video_id": video_id,
            "url": youtube_url,
            "title": title,
            "status": response.get("status", {}).get("privacyStatus", "unknown"),
        })

    except Exception as e:
        error_msg = str(e)
        # Check for common errors
        if "quotaExceeded" in error_msg:
            output_error("YouTube API quota exceeded (10,000 units/day, 1,600 per upload). Try again tomorrow.")
        elif "forbidden" in error_msg.lower():
            output_error(f"YouTube API forbidden — check OAuth scopes and channel ownership: {error_msg}")
        elif "notFound" in error_msg:
            output_error(f"YouTube channel not found — verify the authorized account owns a channel: {error_msg}")
        else:
            output_error(f"Upload failed: {error_msg}")
        sys.exit(1)


if __name__ == "__main__":
    main()