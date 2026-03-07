#!/usr/bin/env python3
"""
Generate video from HeyGen template, or list/inspect templates.

Usage:
    # List all templates
    python template_video.py --list

    # Get template variables/info
    python template_video.py --template-id "abc123" --info

    # Generate video from template with variables
    python template_video.py --template-id "abc123" \
        --variables '{"first_name": {"name": "first_name", "type": "text", "properties": {"content": "John"}}}'

    # Generate with title and captions
    python template_video.py --template-id "abc123" \
        --variables '{"name": {"name": "name", "type": "text", "properties": {"content": "Carlos"}}}' \
        --title "Welcome Video" --caption
"""
import argparse
import json
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from heygen_utils import api_request, output_success, output_error


def list_templates():
    result = api_request("GET", "/v2/templates")
    templates = result.get("data", {}).get("templates", [])
    summary = []
    for t in templates:
        summary.append({
            "template_id": t.get("template_id"),
            "name": t.get("name"),
            "thumbnail": t.get("thumbnail_image_url"),
        })
    output_success({"count": len(summary), "templates": summary})


def get_template_info(template_id):
    # Try V3 first, fall back to V2
    try:
        result = api_request("GET", f"/v3/template/{template_id}")
    except SystemExit:
        result = api_request("GET", f"/v2/template/{template_id}")

    variables = result.get("data", {}).get("variables", {})
    output_success({
        "template_id": template_id,
        "variables": variables,
        "tip": "Pass these variable names in --variables JSON to customize the template"
    })


def generate_from_template(template_id, variables, title=None, caption=False):
    payload = {"variables": variables}
    if title:
        payload["title"] = title
    if caption:
        payload["caption"] = True

    result = api_request("POST", f"/v2/template/{template_id}/generate", json_body=payload)
    video_id = result.get("data", {}).get("video_id")

    output_success({
        "video_id": video_id,
        "message": "Template video generation initiated",
        "next_step": f"Run: python poll_video.py --video-id {video_id}"
    })


def main():
    parser = argparse.ArgumentParser(description="HeyGen template video generation")
    parser.add_argument("--list", action="store_true", help="List all templates")
    parser.add_argument("--template-id", help="Template ID")
    parser.add_argument("--info", action="store_true", help="Get template variable info")
    parser.add_argument("--variables", help="JSON string of template variables")
    parser.add_argument("--variables-file", help="Path to JSON file with template variables")
    parser.add_argument("--title", help="Video title")
    parser.add_argument("--caption", action="store_true", help="Enable captions")
    args = parser.parse_args()

    if args.list:
        list_templates()
        return

    if not args.template_id:
        output_error("--template-id is required (unless using --list)")
        sys.exit(1)

    if args.info:
        get_template_info(args.template_id)
        return

    # Parse variables
    variables = None
    if args.variables:
        try:
            variables = json.loads(args.variables)
        except json.JSONDecodeError as e:
            output_error(f"Invalid JSON in --variables: {e}")
            sys.exit(1)
    elif args.variables_file:
        try:
            with open(args.variables_file, 'r') as f:
                variables = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            output_error(f"Error reading variables file: {e}")
            sys.exit(1)
    else:
        output_error("Provide --variables or --variables-file for generation")
        sys.exit(1)

    generate_from_template(args.template_id, variables, args.title, args.caption)


if __name__ == "__main__":
    main()
