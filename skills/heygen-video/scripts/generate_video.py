#!/usr/bin/env python3
"""
Generate an avatar video using HeyGen V2 API.

Usage:
    # Basic usage
    python generate_video.py --avatar-id "Angela-inTshirt-20220820" --voice-id "1bd001e7e50f421d891986aad5158bc8" --script "Hello, welcome to our product demo."

    # With customization
    python generate_video.py \
        --avatar-id "Angela-inTshirt-20220820" \
        --voice-id "1bd001e7e50f421d891986aad5158bc8" \
        --script "Hello, welcome to our product demo." \
        --width 1920 --height 1080 \
        --speed 1.1 \
        --bg-color "#87CEEB" \
        --title "Product Demo Video"

    # With background image
    python generate_video.py \
        --avatar-id "Angela-inTshirt-20220820" \
        --voice-id "1bd001e7e50f421d891986aad5158bc8" \
        --script "Hello world" \
        --bg-image-url "https://example.com/bg.jpg"

    # With audio file instead of text
    python generate_video.py \
        --avatar-id "Angela-inTshirt-20220820" \
        --voice-id "1bd001e7e50f421d891986aad5158bc8" \
        --audio-url "https://example.com/audio.mp3"

    # Using Avatar IV with talking photo
    python generate_video.py \
        --avatar-id "Angela-inTshirt-20220820" \
        --voice-id "1bd001e7e50f421d891986aad5158bc8" \
        --script "Hello world" \
        --avatar-iv
"""
import argparse
import sys
import os
import json
sys.path.insert(0, os.path.dirname(__file__))
from heygen_utils import api_request, output_success, output_error


def main():
    parser = argparse.ArgumentParser(description="Generate HeyGen avatar video (V2)")

    # Required
    parser.add_argument("--avatar-id", required=True, help="Avatar ID from list_avatars.py")
    parser.add_argument("--voice-id", required=True, help="Voice ID from list_voices.py")

    # Content (one of these required)
    content = parser.add_mutually_exclusive_group(required=True)
    content.add_argument("--script", help="Text script for the avatar to speak (max 5000 chars)")
    content.add_argument("--audio-url", help="URL to audio file to use instead of text-to-speech")
    content.add_argument("--script-file", help="Path to a text file containing the script")

    # Avatar options
    parser.add_argument("--avatar-style", default="normal", choices=["normal", "circle", "closeUp"],
                        help="Avatar display style (default: normal)")
    parser.add_argument("--avatar-iv", action="store_true",
                        help="Use Avatar IV model for enhanced motion")

    # Voice options
    parser.add_argument("--speed", type=float, default=1.0, help="Speech speed (default: 1.0)")
    parser.add_argument("--pitch", type=float, help="Voice pitch adjustment")

    # Video options
    parser.add_argument("--width", type=int, default=1280, help="Video width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Video height (default: 720)")
    parser.add_argument("--title", help="Video title")

    # Background
    bg_group = parser.add_mutually_exclusive_group()
    bg_group.add_argument("--bg-color", help="Background color hex (e.g., #FFFFFF)")
    bg_group.add_argument("--bg-image-url", help="Background image URL")
    bg_group.add_argument("--bg-video-url", help="Background video URL")
    bg_group.add_argument("--transparent", action="store_true", help="Transparent background (WebM)")

    # Subtitles
    parser.add_argument("--subtitles", action="store_true", help="Enable subtitles")

    args = parser.parse_args()

    # Get the script text
    script_text = None
    if args.script:
        script_text = args.script
    elif args.script_file:
        try:
            with open(args.script_file, 'r') as f:
                script_text = f.read()
        except FileNotFoundError:
            output_error(f"Script file not found: {args.script_file}")
            sys.exit(1)

    # Validate script length
    if script_text and len(script_text) > 5000:
        output_error(f"Script too long ({len(script_text)} chars). Maximum is 5000 characters.")
        sys.exit(1)

    # Build voice object
    voice = {"voice_id": args.voice_id, "speed": args.speed}
    if args.pitch is not None:
        voice["pitch"] = args.pitch

    if script_text:
        voice["type"] = "text"
        voice["input_text"] = script_text
    elif args.audio_url:
        voice["type"] = "audio"
        voice["audio_url"] = args.audio_url

    # Build character object
    character = {
        "type": "avatar",
        "avatar_id": args.avatar_id,
        "avatar_style": args.avatar_style,
    }

    # Build video input
    video_input = {"character": character, "voice": voice}

    # Background
    if args.bg_color:
        video_input["background"] = {"type": "color", "value": args.bg_color}
    elif args.bg_image_url:
        video_input["background"] = {"type": "image", "url": args.bg_image_url}
    elif args.bg_video_url:
        video_input["background"] = {"type": "video", "url": args.bg_video_url}
    elif args.transparent:
        video_input["background"] = {"type": "color", "value": "transparent"}

    # Build payload
    payload = {
        "video_inputs": [video_input],
        "dimension": {"width": args.width, "height": args.height},
    }

    if args.title:
        payload["title"] = args.title

    if args.subtitles:
        payload["caption"] = True

    # Choose endpoint
    if args.avatar_iv:
        endpoint = "/v2/video/av4/generate"
    else:
        endpoint = "/v2/video/generate"

    result = api_request("POST", endpoint, json_body=payload)

    video_id = result.get("data", {}).get("video_id")

    output_success({
        "video_id": video_id,
        "message": "Video generation initiated",
        "payload_sent": payload,
        "next_step": f"Run: python poll_video.py --video-id {video_id}"
    })


if __name__ == "__main__":
    main()
