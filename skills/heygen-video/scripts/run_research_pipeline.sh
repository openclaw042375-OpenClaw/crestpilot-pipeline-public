#!/usr/bin/env python3
"""
run_research_pipeline.py — Research wrapper for ZeroSignal
Simplified version that calls research_topics.py or provides defaults

Usage:
  python3 run_research_pipeline.py --mode informational
  python3 run_research_pipeline.py --mode promotional --product openclaw-guide
"""
import sys
import argparse
from datetime import datetime
from pathlib import Path

# Parse args
parser = argparse.ArgumentParser()
parser.add_argument('--mode', choices=['informational', 'promotional'], default='informational')
parser.add_argument('--product', default='openclaw-guide')
parser.add_argument('--topic', default='')
args = parser.parse_args()

# Create brief directory
workspace = Path('/Users/openclaw/.openclaw/workspace')
briefs_dir = workspace / 'briefs'
briefs_dir.mkdir(exist_ok=True)

# Generate brief filename
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
brief_file = briefs_dir / f'brief_{args.mode}_{timestamp}.txt'

# Simple brief content (defaults to topic-based)
if args.topic:
    topic_text = args.topic
elif args.mode == 'promotional':
    topic_text = f"{args.product} features and benefits"
else:
    topic_text = "latest AI developments and technology news"

brief_content = f"""Research Brief
Mode: {args.mode}
Topic: {topic_text}
Generated: {datetime.now().isoformat()}

Key Points:
- Focus on AI trends, tools, and developments
- Target audience: AI builders, product teams, tech enthusiasts
- Content angle: Informative, practical, engaging
- Format: Short-form video (30-90 seconds)
"""

# Write brief
brief_file.write_text(brief_content)
print(f"Brief created: {brief_file}", file=sys.stderr)
sys.exit(0)
