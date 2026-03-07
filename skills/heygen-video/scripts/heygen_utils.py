"""
Shared utilities for HeyGen API scripts.
"""
import os
import sys
import json
import time
import requests

BASE_URL = "https://api.heygen.com"


def get_api_key():
    """Get HeyGen API key from environment or fail."""
    key = os.environ.get("HEYGEN_API_KEY")
    if not key:
        output_error("HEYGEN_API_KEY environment variable not set. Get your key from HeyGen → Settings → API token.")
        sys.exit(1)
    return key


def headers():
    """Standard headers for HeyGen API requests."""
    return {
        "X-API-KEY": get_api_key(),
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def api_request(method, endpoint, json_body=None, params=None, max_retries=3):
    """Make an API request with retry logic for rate limiting."""
    url = f"{BASE_URL}{endpoint}"
    for attempt in range(max_retries):
        try:
            resp = requests.request(
                method, url, headers=headers(), json=json_body, params=params, timeout=60
            )
            if resp.status_code == 429:
                wait = 2 ** (attempt + 1)
                print(json.dumps({"warning": f"Rate limited, retrying in {wait}s..."}), file=sys.stderr)
                time.sleep(wait)
                continue
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.HTTPError as e:
            if attempt < max_retries - 1 and resp.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            try:
                error_data = resp.json()
            except Exception:
                error_data = resp.text
            output_error(f"HTTP {resp.status_code}: {error_data}")
            sys.exit(1)
        except requests.exceptions.RequestException as e:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            output_error(f"Request failed: {str(e)}")
            sys.exit(1)
    output_error("Max retries exceeded")
    sys.exit(1)


def output_success(data):
    """Print success JSON to stdout."""
    print(json.dumps({"success": True, "data": data}, indent=2))


def output_error(message):
    """Print error JSON to stdout."""
    print(json.dumps({"success": False, "error": message}, indent=2))
