#!/usr/bin/env python3
"""
Zero Signal — YouTube OAuth2 Authorization Script
===================================================
Run this ONCE to authorize your YouTube channel for video uploads.
After running, it creates a token.json file that your pipeline uses
to upload videos without requiring you to log in again.

Prerequisites:
  pip install google-auth-oauthlib google-api-python-client --break-system-packages

Usage:
  1. Download your OAuth client JSON from Google Cloud Console
  2. Run: python3 youtube_auth.py --client-secrets /path/to/client_secret.json
  3. A browser window will open — log in with your YouTube channel's Google account
  4. Grant permission when prompted
  5. The script saves token.json in the same directory
  6. Done — your pipeline can now upload videos using token.json
"""

import argparse
import json
import os
import sys

try:
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
except ImportError:
    print("ERROR: Required packages not installed.")
    print("Run: pip install google-auth-oauthlib google-api-python-client --break-system-packages")
    sys.exit(1)

# Scopes required for uploading videos and managing video metadata
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def authorize(client_secrets_file, token_output_path):
    """Run the OAuth2 flow and save the refresh token."""

    if not os.path.exists(client_secrets_file):
        print(f"ERROR: Client secrets file not found at: {client_secrets_file}")
        print("Download it from Google Cloud Console → APIs & Services → Credentials")
        print("Click on your OAuth 2.0 Client ID → Download JSON")
        sys.exit(1)

    print("=" * 60)
    print("Zero Signal — YouTube Authorization")
    print("=" * 60)
    print()
    print("A browser window will open. Log in with the Google account")
    print("that owns your YouTube channel and grant permission.")
    print()

    # Run the OAuth flow
    flow = InstalledAppFlow.from_client_secrets_file(
        client_secrets_file,
        scopes=SCOPES,
    )

    # This opens a browser for you to log in and authorize
    credentials = flow.run_local_server(
        port=8090,
        prompt="consent",
        access_type="offline",  # This ensures we get a refresh token
    )

    # Save the token
    token_data = {
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": list(credentials.scopes),
    }

    with open(token_output_path, "w") as f:
        json.dump(token_data, f, indent=2)

    print()
    print("=" * 60)
    print("SUCCESS — Authorization complete!")
    print("=" * 60)
    print()
    print(f"Token saved to: {token_output_path}")
    print()

    # Verify by fetching channel info
    print("Verifying access to your YouTube channel...")
    try:
        youtube = build("youtube", "v3", credentials=credentials)
        request = youtube.channels().list(part="snippet", mine=True)
        response = request.execute()

        if response.get("items"):
            channel = response["items"][0]
            print(f"  Channel name: {channel['snippet']['title']}")
            print(f"  Channel ID:   {channel['id']}")
            print()
            print("Your pipeline can now upload videos to this channel.")
        else:
            print("  WARNING: No YouTube channel found for this account.")
            print("  Make sure you're logged in with the right Google account.")
    except Exception as e:
        print(f"  WARNING: Could not verify channel access: {e}")
        print("  The token was saved — you can still try uploading.")

    print()
    print("NEXT STEPS:")
    print(f"  1. Keep {token_output_path} secure (it grants upload access)")
    print(f"  2. Keep {client_secrets_file} secure (it's your app identity)")
    print("  3. Configure your pipeline (TJ) to use these files for YouTube uploads")
    print("  4. The token auto-refreshes — you should not need to re-authorize")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Authorize Zero Signal to upload videos to YouTube"
    )
    parser.add_argument(
        "--client-secrets",
        required=True,
        help="Path to the client_secret.json file downloaded from Google Cloud Console",
    )
    parser.add_argument(
        "--token-output",
        default="youtube_token.json",
        help="Path to save the authorization token (default: youtube_token.json)",
    )

    args = parser.parse_args()
    authorize(args.client_secrets, args.token_output)


if __name__ == "__main__":
    main()
