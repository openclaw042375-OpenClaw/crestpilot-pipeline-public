#!/usr/bin/env python3
"""
run_script_writer.py — Zero Signal / OpenClaw
Version: 1.1
Updated: 2026-02-27
Changelog:
  1.0 — Initial build
  1.1 — Fixed Python 3.9 compatibility (removed Path | None type hint)
===============================================
Standalone script-writer that calls Claude Sonnet 4.5 via OpenRouter
to generate UGC video scripts, then saves them for the HeyGen pipeline.

Replaces the OpenClaw script-writer agent with a direct API call.
Designed to be called by cron or run_pipeline.sh.

Location: /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/run_script_writer.py

Usage:
  python3 run_script_writer.py                          # default: OpenClaw promo
  python3 run_script_writer.py --product openclaw-guide  # specific product
  python3 run_script_writer.py --topic "custom topic"   # fully custom topic
  python3 run_script_writer.py --brief brief.txt        # load brief from file
  python3 run_script_writer.py --list-products          # show configured products

Environment Variables (required):
  OPENROUTER_API_KEY   — your OpenRouter API key (sk-or-v1-...)

Environment Variables (optional):
  SCRIPT_OUTPUT_DIR    — override script output dir
  SCRIPT_MODEL         — model to use (default: anthropic/claude-sonnet-4.5)
  SCRIPT_TEMPERATURE   — creativity level 0.0-1.0 (default: 0.85)
"""

import os
import sys
import json
import argparse
import requests
from datetime import datetime
from pathlib import Path


# ─────────────────────────────────────────────
# PATHS — macOS OpenClaw setup
# ─────────────────────────────────────────────

OPENCLAW_ROOT = Path("/Users/openclaw/.openclaw")
WORKSPACE = OPENCLAW_ROOT / "workspace"
DEFAULT_SCRIPT_DIR = WORKSPACE / "scripts"
LOG_DIR = WORKSPACE / "logs"

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = os.environ.get("SCRIPT_MODEL", "anthropic/claude-sonnet-4.5")
TEMPERATURE = float(os.environ.get("SCRIPT_TEMPERATURE", "1.0"))
OUTPUT_DIR = Path(os.environ.get("SCRIPT_OUTPUT_DIR", str(DEFAULT_SCRIPT_DIR)))

# ─────────────────────────────────────────────
# PRODUCT DATABASE
# ─────────────────────────────────────────────

PRODUCTS = {
    "openclaw-guide": {
        "name": "OpenClaw Deployment Guide v2.0",
        "url": "https://myclipverse.com",
        "price": "$19",
        "description": "Step-by-step guide to deploying OpenClaw for autonomous AI operations",
        "audience": "People struggling with OpenClaw installation, AI enthusiasts, solopreneurs, content creators who want AI employees",
        "pain_points": [
            "spending hours on repetitive tasks",
            "can't afford to hire a team",
            "tried AI tools but nothing is truly autonomous",
            "overwhelmed by the complexity of AI setup",
            "wasted days trying to install OpenClaw with no clear guide",
            "watched YouTube tutorials that skip critical steps",
        ],
        "hooks": [
            "Stop doing everything yourself",
            "What if you had 10 employees that never sleep",
            "I automated my entire business with one tool",
            "Nobody is talking about this AI framework",
            "This replaced my entire team",
            "I wasted 3 days installing this until I found this guide",
            "Stop watching YouTube tutorials that skip the hard parts",
            "You're still doing this manually?",
        ],
    },
    "ugc-services": {
        "name": "Zero Signal UGC Services",
        "url": "https://zerosignal.ai",
        "description": "AI-powered UGC content creation for brands",
        "audience": "brand owners, marketing managers, DTC companies",
        "pain_points": [
            "UGC creators are expensive and unreliable",
            "content production is too slow",
            "can't scale video content fast enough",
        ],
        "hooks": [
            "Your brand needs this",
            "Stop paying $500 per UGC video",
            "I create content that converts, powered by AI",
        ],
    },
}

DEFAULT_PRODUCT = "openclaw-guide"


# ─────────────────────────────────────────────
# SYSTEM PROMPT
# ─────────────────────────────────────────────

SYSTEM_PROMPT_PROMO = """\
You are an elite UGC (User Generated Content) scriptwriter for TikTok, Instagram Reels, and Facebook Reels. You write scripts that STOP the scroll, create urgency, and drive conversions.

RULES — follow these exactly:
1. Script length: 30-45 seconds when spoken aloud (~75-115 words)
2. OPENING (first 3 seconds): Must be a pattern interrupt.
3. BODY: Deliver the value prop fast. Use short punchy sentences. No fluff.
4. CTA #1 (middle): Soft CTA.
5. CTA #2 (end): Hard CTA with urgency/FOMO.
6. TONE: Confident, direct, authentic.
7. FORMAT: Return ONLY script text (single spoken monologue).
8. Be specific; no vague filler.
9. Vary hooks/angles each run.
10. Teleprompter-friendly spoken language.

Return ONLY the script."""

SYSTEM_PROMPT_RESEARCH = """\
You are an expert short-form news explainer for TikTok/IG Reels with a conversational, camera-facing style.

RULES — follow these exactly:
1. Script length: 30-60 seconds when spoken aloud (~75-150 words)
2. OPENING: conversational hook like you're talking to a friend on camera (e.g., "Did you guys see this?").
3. BODY: explain what happened, why it matters, and one practical takeaway.
4. Tone must feel like a real person talking, not reading an article.
5. Include at least one direct audience question ("What do you think?", "Would you trust this?").
6. End with engagement CTA: ask for comment/follow/opinion relevant to the story.
7. NO product sales, NO paid offer, NO mention of deployment guides unless explicitly present in the brief.
8. If a brief is provided, use ONLY that brief as source context.
9. Keep claims concrete and avoid invented facts.
10. FORMAT: Return ONLY script text (single spoken monologue).

Return ONLY the script."""


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}", file=sys.stderr, flush=True)


def fatal(msg: str):
    log(f"FATAL: {msg}")
    sys.exit(1)


import random

def build_user_prompt(product_key: str = None, topic: str = None, brief_text: str = None, mode: str = "promo") -> str:
    # Research mode is STRICTLY isolated from product promotion.
    if mode == "research":
        if brief_text:
            return (
                "Write a 30-45 second short-form explainer script using ONLY this brief. "
                "Do not mention any product, deployment guide, or paid offer unless the brief explicitly contains it.\n\n"
                f"{brief_text}"
            )
        if topic:
            return (
                f"Write a 30-45 second short-form explainer script about: {topic}. "
                "Focus on what happened, why it matters, and one practical takeaway. "
                "No product promotion."
            )

    if brief_text:
        return f"Write a 30-45 second UGC video script based on this brief:\n\n{brief_text}"

    if topic:
        return f"Write a 30-45 second UGC video script about: {topic}"

    product = PRODUCTS.get(product_key or DEFAULT_PRODUCT)
    if not product:
        fatal(f"Unknown product: {product_key}. Use --list-products to see options.")

    # VARIETY: Random selection
    pains = product.get("pain_points", [])
    hooks = product.get("hooks", [])
    angles = product.get("angles", [])

    selected_pains = random.sample(pains, min(2, len(pains)))
    selected_hooks = random.sample(hooks, min(1, len(hooks)))
    selected_angle = random.choice(angles) if angles else ""

    pains_list = "\n".join(f"  - {p}" for p in selected_pains)
    hooks_list = "\n".join(f"  - {h}" for h in selected_hooks)
    angle_str = f"\n\nANGLE: {selected_angle}" if selected_angle else ""

    seed_phrase = random.choice([
        "Make this wildly different from typical sales pitches.",
        "Channel frustration from failed AI setups.",
        "Sound like a dev who just cracked the code.",
        "Hit emotional pain hard, then quick relief.",
        "Aggressive FOMO – they're missing out NOW.",
        "Casual confession style, like spilling a secret.",
    ])

    return f"""Write a 30-45 second UGC video script promoting this product:

Product: {product['name']}
Price: {product.get('price', 'see website')}
Website: {product.get('url', 'link in bio')}
What it does: {product['description']}
Target audience: {product.get('audience', 'general')}

Pain points to hit (these 2 only):
{pains_list}

Hook inspiration (use this one or similar):
{hooks_list}

{angle_str}

Make this script feel raw and authentic — like someone recording from their desk, not a polished ad. The viewer should feel like they just discovered a secret.

{seed_phrase}"""


def call_openrouter(system: str, user: str) -> str:
    if not OPENROUTER_API_KEY:
        fatal("OPENROUTER_API_KEY not set in environment")

    payload = {
        "model": MODEL,
        "temperature": TEMPERATURE,
        "max_tokens": 500,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://myclipverse.com",
        "X-Title": "Zero Signal Script Writer",
    }

    log(f"Calling {MODEL} via OpenRouter...")

    try:
        resp = requests.post(OPENROUTER_BASE_URL, headers=headers, json=payload, timeout=60)
    except requests.exceptions.Timeout:
        fatal("API call timed out after 60s")
    except requests.exceptions.ConnectionError as e:
        fatal(f"Connection failed: {e}")

    if resp.status_code != 200:
        error_text = resp.text
        if OPENROUTER_API_KEY:
            error_text = error_text.replace(OPENROUTER_API_KEY, "***REDACTED***")
        fatal(f"API returned {resp.status_code}: {error_text}")

    data = resp.json()

    try:
        script = data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError) as e:
        fatal(f"Unexpected API response structure: {e}\n{json.dumps(data, indent=2)}")

    usage = data.get("usage", {})
    log(f"Generated: {len(script)} chars, {len(script.split())} words | Tokens: {usage.get('prompt_tokens', '?')}+{usage.get('completion_tokens', '?')}")

    return script


def save_script(script: str, product_key: str, topic: str) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    label = product_key or "custom"
    filename = f"script_{label}_{timestamp}"

    script_path = OUTPUT_DIR / f"{filename}.txt"
    script_path.write_text(script, encoding="utf-8")
    log(f"Script saved: {script_path}")

    meta = {
        "generated_at": datetime.now().isoformat(),
        "model": MODEL,
        "temperature": TEMPERATURE,
        "product": product_key,
        "topic": topic,
        "word_count": len(script.split()),
        "char_count": len(script),
        "script_file": str(script_path),
    }
    meta_path = OUTPUT_DIR / f"{filename}.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    return script_path


def find_latest_script():
    if not OUTPUT_DIR.exists():
        return None
    scripts = sorted(OUTPUT_DIR.glob("script_*.txt"), reverse=True)
    return scripts[0] if scripts else None


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Generate UGC video scripts via Claude Sonnet 4.5 (OpenRouter)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 run_script_writer.py                              # default product
  python3 run_script_writer.py --product openclaw-guide     # specific product
  python3 run_script_writer.py --topic "AI for small biz"   # custom topic
  python3 run_script_writer.py --brief brief.txt            # from file
  python3 run_script_writer.py --count 3                    # generate 3 scripts
  python3 run_script_writer.py --latest                     # print latest script path
        """,
    )

    parser.add_argument("--mode", type=str, choices=["promo", "research"], default="promo",
                        help="Script mode: promo (default) or research")
    parser.add_argument("--product", type=str, default=DEFAULT_PRODUCT,
                        help=f"Product key to promote (default: {DEFAULT_PRODUCT})")
    parser.add_argument("--topic", type=str, default=None,
                        help="Custom topic (overrides --product)")
    parser.add_argument("--brief", type=str, default=None,
                        help="Path to a brief file (overrides --product and --topic)")
    parser.add_argument("--count", type=int, default=1,
                        help="Number of scripts to generate (default: 1)")
    parser.add_argument("--list-products", action="store_true",
                        help="List configured products and exit")
    parser.add_argument("--latest", action="store_true",
                        help="Print path to the most recent script and exit")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show the prompt that would be sent, don't call API")
    parser.add_argument("--stdout-only", action="store_true",
                        help="Print script to stdout only, don't save to file")

    args = parser.parse_args()

    if args.list_products:
        print("Configured products:")
        for key, prod in PRODUCTS.items():
            marker = " <- default" if key == DEFAULT_PRODUCT else ""
            print(f"  {key}: {prod['name']}{marker}")
        sys.exit(0)

    if args.latest:
        latest = find_latest_script()
        if latest:
            print(str(latest))
        else:
            log("No scripts found")
            sys.exit(1)
        sys.exit(0)

    brief_text = None
    if args.brief:
        brief_path = Path(args.brief)
        if not brief_path.exists():
            fatal(f"Brief file not found: {brief_path}")
        brief_text = brief_path.read_text(encoding="utf-8").strip()
        log(f"Loaded brief from {brief_path} ({len(brief_text)} chars)")

    user_prompt = build_user_prompt(
        product_key=args.product,
        topic=args.topic,
        brief_text=brief_text,
        mode=args.mode,
    )

    system_prompt = SYSTEM_PROMPT_RESEARCH if args.mode == "research" else SYSTEM_PROMPT_PROMO

    if args.dry_run:
        print("=" * 60)
        print("SYSTEM PROMPT:")
        print("=" * 60)
        print(system_prompt)
        print()
        print("=" * 60)
        print("USER PROMPT:")
        print("=" * 60)
        print(user_prompt)
        print()
        print(f"Model: {MODEL} | Temp: {TEMPERATURE} | Output: {OUTPUT_DIR}")
        sys.exit(0)

    for i in range(args.count):
        if args.count > 1:
            log(f"Generating script {i + 1}/{args.count}...")

        script = call_openrouter(system_prompt, user_prompt)
        print(script)

        if not args.stdout_only:
            script_path = save_script(script, args.product, args.topic)
            log(f"Saved: {script_path}")

        if args.count > 1 and i < args.count - 1:
            print("\n---\n")


if __name__ == "__main__":
    main()