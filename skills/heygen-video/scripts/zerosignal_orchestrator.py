#!/usr/bin/env python3
"""
ZeroSignal Full Pipeline Orchestrator
Executes: Wendy (research) → Elizabeth (scripts) → Lay (marketing) → TJ (X packaging) → HeyGen → X Post
"""

import os
import sys
import json
import time
import subprocess
from datetime import datetime
from pathlib import Path
import requests

# ═════════════════════════════════════════════════════════════
# CONFIGURATION
# ═════════════════════════════════════════════════════════════

OPENCLAW_ROOT = Path.home() / ".openclaw"
WORKSPACE = OPENCLAW_ROOT / "workspace"
SCRIPTS_DIR = WORKSPACE / "skills" / "heygen-video" / "scripts"
OUTPUT_BASE = WORKSPACE / "pipeline-outputs"

# OpenRouter config
OPENROUTER_KEY_FILE = OPENCLAW_ROOT / "creds" / "openrouter.json"
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openai/gpt-5.3-codex"

# HeyGen config (using valid avatar from current HeyGen account)
AVATAR_ID = "Abigail_expressive_2024112501"  # Abigail (Upper Body) - female
VOICE_ID = "0f9d28d96367499192de60df46eec019"
WIDTH = 720
HEIGHT = 1280

# ═════════════════════════════════════════════════════════════
# UTILITIES
# ═════════════════════════════════════════════════════════════

def log(msg):
    """Timestamped logging"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}", flush=True)

def load_openrouter_key():
    """Load OpenRouter API key"""
    if not OPENROUTER_KEY_FILE.exists():
        raise FileNotFoundError(f"OpenRouter key not found: {OPENROUTER_KEY_FILE}")
    creds = json.loads(OPENROUTER_KEY_FILE.read_text())
    return creds["apiKey"]

def call_llm(system_prompt, user_prompt, response_format="json"):
    """Call OpenRouter API"""
    api_key = load_openrouter_key()
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://openclaw.ai",
        "X-Title": "ZeroSignal Pipeline"
    }
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
    }
    
    if response_format == "json":
        payload["response_format"] = {"type": "json_object"}
    
    log(f"Calling {MODEL}...")
    response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=180)
    response.raise_for_status()
    
    result = response.json()
    content = result["choices"][0]["message"]["content"]
    
    if response_format == "json":
        return json.loads(content)
    return content

def save_json(data, filepath):
    """Save JSON to file"""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)
    log(f"Saved: {filepath}")

# ═════════════════════════════════════════════════════════════
# AGENT PIPELINE
# ═════════════════════════════════════════════════════════════

def wendy_research():
    """Wendy: Research 3 trending AI topics"""
    log("━━━ STAGE 1: WENDY (Research) ━━━")
    
    system = """You are Wendy, a trend researcher for ZeroSignal content.
Your job: Find 3 trending AI/tech topics that would make great short-form videos (TikTok/Reels).

Focus on:
- Practical AI tools for solopreneurs/creators
- Recent AI news that's shareable
- "Did you know?" AI facts that surprise people
- AI productivity hacks

Return JSON:
{
  "topics": [
    {
      "topic": "Brief topic title",
      "angle": "The hook/angle for the video",
      "why_trending": "Why this matters now",
      "sources": ["source1", "source2"]
    }
  ]
}
"""
    
    user = f"""Research 3 trending AI topics for short-form video content.
Current date: {datetime.now().strftime('%Y-%m-%d')}

Make them timely, shareable, and educational. Each should work as a 30-60 second video.
Return ONLY valid JSON."""
    
    result = call_llm(system, user, response_format="json")
    
    if "topics" not in result or len(result["topics"]) < 3:
        raise ValueError("Wendy didn't return 3 topics")
    
    log(f"Wendy found {len(result['topics'])} topics:")
    for i, topic in enumerate(result["topics"], 1):
        log(f"  {i}. {topic['topic']}")
    
    return result

def elizabeth_scripts(wendy_output):
    """Elizabeth: Write 3 video scripts from Wendy's research"""
    log("━━━ STAGE 2: ELIZABETH (Scriptwriting) ━━━")
    
    system = """You are Elizabeth, a short-form video scriptwriter for ZeroSignal.
Your job: Write engaging 30-60 second video scripts for TikTok/Instagram Reels.

Guidelines:
- Hook in first 3 seconds (question, bold statement, or surprising fact)
- Clear, conversational language (like you're talking to a friend)
- 3-5 key points maximum
- Strong CTA at the end
- 150-200 words per script
- No hashtags (that's TJ's job)

Return JSON:
{
  "scripts": [
    {
      "topic": "Topic from Wendy",
      "script": "Full video script text",
      "hook": "First 3 seconds",
      "duration_estimate": "45s"
    }
  ]
}
"""
    
    topics_summary = "\n".join([
        f"{i+1}. {t['topic']}\n   Angle: {t['angle']}\n   Why: {t['why_trending']}"
        for i, t in enumerate(wendy_output["topics"])
    ])
    
    user = f"""Write 3 short-form video scripts based on these research topics:

{topics_summary}

Make each script 30-60 seconds, engaging, and educational.
Return ONLY valid JSON."""
    
    result = call_llm(system, user, response_format="json")
    
    if "scripts" not in result or len(result["scripts"]) < 3:
        raise ValueError("Elizabeth didn't return 3 scripts")
    
    log(f"Elizabeth wrote {len(result['scripts'])} scripts:")
    for i, script in enumerate(result["scripts"], 1):
        log(f"  {i}. {script['topic']} ({script.get('duration_estimate', 'unknown')})")
    
    return result

def lay_marketing(elizabeth_output):
    """Lay: Improve hooks, CTAs, and marketing copy"""
    log("━━━ STAGE 3: LAY (Marketing Optimization) ━━━")
    
    system = """You are Lay, a marketing specialist for ZeroSignal.
Your job: Improve hooks, CTAs, and overall marketing effectiveness of video scripts.

Focus on:
- Stronger, more curiosity-driven hooks
- Better CTAs (engagement-focused)
- Emotional resonance
- Shareable moments
- Retention optimization

Return JSON with improved scripts in same format as input, plus:
{
  "scripts": [
    {
      "topic": "...",
      "script": "IMPROVED script",
      "hook": "IMPROVED hook",
      "duration_estimate": "...",
      "improvements": "What you changed and why"
    }
  ]
}
"""
    
    scripts_text = json.dumps(elizabeth_output["scripts"], indent=2)
    
    user = f"""Improve these video scripts for maximum engagement and shareability:

{scripts_text}

Make hooks more compelling, CTAs more actionable, and overall flow more engaging.
Return ONLY valid JSON."""
    
    result = call_llm(system, user, response_format="json")
    
    if "scripts" not in result or len(result["scripts"]) < 3:
        raise ValueError("Lay didn't return 3 scripts")
    
    log(f"Lay optimized {len(result['scripts'])} scripts:")
    for i, script in enumerate(result["scripts"], 1):
        log(f"  {i}. {script['topic']}")
        if "improvements" in script:
            log(f"     → {script['improvements'][:80]}...")
    
    return result

def tj_social_packaging(lay_output):
    """TJ: Create X post packaging (captions, hashtags)"""
    log("━━━ STAGE 4: TJ (Social Media Packaging) ━━━")
    
    system = """You are TJ, a social media manager for ZeroSignal.
Your job: Create compelling X (Twitter) posts to accompany each video.

Guidelines:
- Engaging caption (hook from video + CTA)
- 3-5 relevant hashtags
- Character count awareness (keep under 280 total if possible)
- Encourage engagement (replies, shares, saves)

Return JSON:
{
  "posts": [
    {
      "topic": "...",
      "caption": "Full X post text (no hashtags here)",
      "hashtags": ["hashtag1", "hashtag2", "hashtag3"],
      "full_post": "caption + hashtags combined"
    }
  ]
}
"""
    
    scripts_summary = "\n".join([
        f"{i+1}. {s['topic']}\n   Hook: {s['hook']}\n   Script: {s['script'][:100]}..."
        for i, s in enumerate(lay_output["scripts"])
    ])
    
    user = f"""Create X post packaging for these video scripts:

{scripts_summary}

Make each post compelling, on-brand, and optimized for X engagement.
Return ONLY valid JSON."""
    
    result = call_llm(system, user, response_format="json")
    
    if "posts" not in result or len(result["posts"]) < 3:
        raise ValueError("TJ didn't return 3 posts")
    
    log(f"TJ created {len(result['posts'])} X posts:")
    for i, post in enumerate(result["posts"], 1):
        log(f"  {i}. {post['topic']}")
        log(f"     Caption: {post['caption'][:60]}...")
    
    return result

# ═════════════════════════════════════════════════════════════
# VIDEO GENERATION
# ═════════════════════════════════════════════════════════════

def generate_heygen_videos(lay_output, tj_output):
    """Generate HeyGen videos for all 3 scripts"""
    log("━━━ STAGE 5: HEYGEN VIDEO GENERATION ━━━")
    
    videos = []
    
    for i, (script_data, social_data) in enumerate(zip(lay_output["scripts"], tj_output["posts"]), 1):
        log(f"\n--- Video {i}/3: {script_data['topic']} ---")
        
        # Create temp script file
        script_file = SCRIPTS_DIR / f"temp_script_{i}.txt"
        script_file.write_text(script_data["script"])
        log(f"Script saved: {script_file}")
        
        # Generate video via Video Agent (default strict A-roll/B-roll + music/volume prompt rules)
        generate_cmd = [
            "python3", str(SCRIPTS_DIR / "video_agent.py"),
            "--avatar-id", AVATAR_ID,
            "--script-file", str(script_file),
            "--orientation", "portrait",
            "--duration-sec", "45"
        ]

        log(f"Submitting to HeyGen (Video Agent)...")
        result = subprocess.run(generate_cmd, capture_output=True, text=True)

        if result.returncode != 0:
            log(f"ERROR: video_agent.py failed")
            log(f"stdout: {result.stdout}")
            log(f"stderr: {result.stderr}")
            raise ValueError(f"Video generation failed for script {i}")
        
        video_data = json.loads(result.stdout)
        video_id = video_data.get("data", {}).get("video_id") or video_data.get("video_id")
        
        if not video_id:
            log(f"ERROR: No video_id in response: {result.stdout}")
            raise ValueError(f"Video generation failed for script {i}")
        
        log(f"✓ Submitted! video_id: {video_id}")
        
        # Poll for completion
        log(f"Polling for completion (120s intervals, 35min timeout)...")
        poll_cmd = [
            "python3", str(SCRIPTS_DIR / "poll_video.py"),
            "--video-id", video_id,
            "--interval", "120",
            "--timeout", "2100"
        ]
        
        poll_result = subprocess.run(poll_cmd, capture_output=True, text=True, check=True)
        poll_data = json.loads(poll_result.stdout)
        video_url = poll_data.get("video_url")
        
        if not video_url:
            raise ValueError(f"Polling failed for video {video_id}")
        
        log(f"✓ Video ready! Downloading...")
        
        # Download video
        download_cmd = [
            "python3", str(SCRIPTS_DIR / "download_video.py"),
            "--video-id", video_id,
            "--url", video_url,
            "--output-dir", str(WORKSPACE / "video_library")
        ]
        
        download_result = subprocess.run(download_cmd, capture_output=True, text=True, check=True)
        download_data = json.loads(download_result.stdout)
        video_file = download_data.get("file_path")
        
        if not video_file or not Path(video_file).exists():
            raise ValueError(f"Download failed for video {video_id}")
        
        log(f"✓ Downloaded: {Path(video_file).name}")
        
        # Clean up temp script
        script_file.unlink()
        
        videos.append({
            "topic": script_data["topic"],
            "video_id": video_id,
            "video_file": video_file,
            "script": script_data["script"],
            "social": social_data
        })
        
        # Brief pause between videos to avoid rate limits
        if i < 3:
            log("Waiting 10s before next video...")
            time.sleep(10)
    
    log(f"\n✓ All {len(videos)} videos generated!")
    return videos

# ═════════════════════════════════════════════════════════════
# X POSTING
# ═════════════════════════════════════════════════════════════

def post_to_x(videos):
    """Post all videos to X"""
    log("━━━ STAGE 6: POST TO X ━━━")
    
    posted = []
    
    for i, video in enumerate(videos, 1):
        log(f"\n--- Posting {i}/3: {video['topic']} ---")
        
        post_cmd = [
            "python3", str(SCRIPTS_DIR / "post_to_x.py"),
            "--video-id", video["video_id"]
        ]
        
        try:
            result = subprocess.run(post_cmd, capture_output=True, text=True, check=True)
            post_data = json.loads(result.stdout)
            
            log(f"✓ Posted! Tweet ID: {post_data.get('tweet_id', 'unknown')}")
            posted.append({
                **video,
                "tweet_id": post_data.get("tweet_id"),
                "tweet_url": post_data.get("tweet_url")
            })
        except subprocess.CalledProcessError as e:
            log(f"⚠ Posting failed: {e.stderr}")
            posted.append({**video, "post_error": e.stderr})
    
    return posted

# ═════════════════════════════════════════════════════════════
# MAIN ORCHESTRATOR
# ═════════════════════════════════════════════════════════════

def main():
    log("═══════════════════════════════════════════════════════")
    log("  ZEROSIGNAL FULL PIPELINE - Agent Orchestrator v1.0")
    log("═══════════════════════════════════════════════════════")
    
    # Create output directory
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    output_dir = OUTPUT_BASE / timestamp
    output_dir.mkdir(parents=True, exist_ok=True)
    log(f"Output directory: {output_dir}")
    
    try:
        # STAGE 1: Wendy (Research)
        wendy_output = wendy_research()
        save_json(wendy_output, output_dir / "wendy-research.json")
        
        # STAGE 2: Elizabeth (Scriptwriting)
        elizabeth_output = elizabeth_scripts(wendy_output)
        save_json(elizabeth_output, output_dir / "elizabeth-scripts.json")
        
        # STAGE 3: Lay (Marketing)
        lay_output = lay_marketing(elizabeth_output)
        save_json(lay_output, output_dir / "lay-marketing.json")
        
        # STAGE 4: TJ (Social Packaging)
        tj_output = tj_social_packaging(lay_output)
        save_json(tj_output, output_dir / "tj-social.json")
        
        # STAGE 5: HeyGen Video Generation
        videos = generate_heygen_videos(lay_output, tj_output)
        save_json({"videos": videos}, output_dir / "videos-generated.json")
        
        # STAGE 6: Post to X
        posted = post_to_x(videos)
        save_json({"posted": posted}, output_dir / "x-posts.json")
        
        # Final summary
        log("\n═══════════════════════════════════════════════════════")
        log("  PIPELINE COMPLETE!")
        log("═══════════════════════════════════════════════════════")
        log(f"\nTopics processed:")
        for i, video in enumerate(posted, 1):
            log(f"  {i}. {video['topic']}")
            log(f"     Video: {Path(video['video_file']).name}")
            if "tweet_url" in video:
                log(f"     Tweet: {video['tweet_url']}")
        
        log(f"\nAll outputs saved to: {output_dir}")
        
        # Return summary as JSON
        summary = {
            "status": "success",
            "timestamp": timestamp,
            "output_dir": str(output_dir),
            "videos_generated": len(videos),
            "videos_posted": len([v for v in posted if "tweet_url" in v]),
            "topics": [v["topic"] for v in videos]
        }
        
        print("\n" + json.dumps(summary, indent=2))
        
    except Exception as e:
        log(f"\n❌ PIPELINE FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
