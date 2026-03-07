#!/usr/bin/env python3
"""Download a HeyGen video with validation and retry."""
import argparse
import requests
import sys
import os
from pathlib import Path

def download_video(url, output_path, max_retries=5):
    """Download video with retry logic and MP4 validation."""
    for attempt in range(1, max_retries + 1):
        try:
            print(f"Downloading (attempt {attempt}/{max_retries})...")
            # Increased timeout for large files and slow CDN
            response = requests.get(url, stream=True, timeout=300)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Validate MP4
            file_size = os.path.getsize(output_path)
            if file_size < 1000:
                raise ValueError(f"File too small ({file_size} bytes)")
            
            with open(output_path, 'rb') as f:
                header = f.read(12)
                if not (b'ftyp' in header or b'moov' in header):
                    raise ValueError("Invalid MP4 header")
            
            print(f"✓ Downloaded: {output_path} ({file_size:,} bytes)")
            return True
            
        except Exception as e:
            print(f"✗ Attempt {attempt} failed: {e}")
            if attempt == max_retries:
                # Last resort: try wget/curl as fallback
                print("Attempting fallback download with curl...")
                import subprocess
                try:
                    result = subprocess.run(
                        ['curl', '-L', '-o', str(output_path), '--max-time', '600', url],
                        capture_output=True, text=True, timeout=610
                    )
                    if result.returncode == 0 and os.path.getsize(output_path) > 1000:
                        print(f"✓ Fallback download successful: {output_path}")
                        return True
                except Exception as curl_err:
                    print(f"Fallback also failed: {curl_err}")
                raise
    
    return False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--video-id', required=True)
    parser.add_argument('--output-dir', default='.')
    parser.add_argument('--filename', required=True)
    parser.add_argument('--url', help='Direct video URL (optional, fetches from API if omitted)')
    parser.add_argument('--max-retries', type=int, default=5, help='Max retry attempts (default: 5)')
    args = parser.parse_args()
    
    output_path = Path(args.output_dir) / args.filename
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # If URL not provided, fetch from API
    if not args.url:
        from heygen_utils import api_request
        result = api_request('GET', f'/v1/video_status.get?video_id={args.video_id}')
        if not result['success']:
            print(f"Error fetching video status: {result['error']}")
            sys.exit(1)
        video_url = result['data']['video_url']
    else:
        video_url = args.url
    
    download_video(video_url, str(output_path))
    print(f"Success: {output_path}")

if __name__ == '__main__':
    main()
