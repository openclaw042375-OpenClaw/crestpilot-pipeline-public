#!/usr/bin/env python3
"""
Generate OAuth refresh token for YouTube Data API.
Use only if you need user-authorized/private endpoints.
"""
import json
import os
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.readonly"]

client_id = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()

if not client_id or not client_secret:
    raise SystemExit("Set YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET first")

client_config = {
    "installed": {
        "client_id": client_id,
        "project_id": "local-youtube-setup",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "client_secret": client_secret,
        "redirect_uris": ["http://localhost"],
    }
}

flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")

print("\nRefresh token (store securely as YOUTUBE_REFRESH_TOKEN):")
print(creds.refresh_token)
