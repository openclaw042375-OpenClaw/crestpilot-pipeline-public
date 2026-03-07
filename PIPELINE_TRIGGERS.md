# Pipeline Trigger Commands

**Cascade Pipeline**: Each step auto-triggers the next. Start at any entry point.

---

## **🎯 Trigger Commands**

### **1️⃣ Start at RESEARCH** (full cascade)
```bash
cd /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts
./pipeline_master.sh --start-at research
```

**Trigger phrases for Carlos**:
- "research and generate a video"
- "find trending topics and make videos"
- "run the full research pipeline"

**Flow**: Research (Reddit/X) → Script Gen → Video Gen → Post to X

**Options**:
```bash
./pipeline_master.sh --start-at research --topic "custom topic here"
./pipeline_master.sh --start-at research --skip-post  # Skip X posting
```

---

### **2️⃣ Start at SCRIPT GENERATION**
```bash
./pipeline_master.sh --start-at script
./pipeline_master.sh --start-at script --product openclaw-guide
./pipeline_master.sh --start-at script --script-file /path/to/existing/script.txt
```

**Trigger phrases**:
- "generate video from this script: [paste script text]"
- "make a video promoting openclaw-guide"
- "write a script and make the video"

**Flow**: Script Gen → Video Gen → Post to X

**Options**:
```bash
# Use existing script file
./pipeline_master.sh --start-at script --script-file /Users/openclaw/.openclaw/workspace/scripts/script_xyz.txt

# Generate new script for product
./pipeline_master.sh --start-at script --product openclaw-guide

# Custom topic script
./pipeline_master.sh --start-at script --topic "AI automation for solopreneurs"
```

---

### **3️⃣ Start at VIDEO GENERATION**
```bash
./pipeline_master.sh --start-at video --script-file /path/to/script.txt
```

**Trigger phrases**:
- "make a video from this script"
- "generate video from script_xyz.txt"
- "create video with this text: [paste]"

**Flow**: Video Gen → Post to X

**Options**:
```bash
# From existing script file
./pipeline_master.sh --start-at video --script-file /Users/openclaw/.openclaw/workspace/scripts/script_openclaw-guide_20260302_161644.txt

# Skip posting
./pipeline_master.sh --start-at video --script-file script.txt --skip-post
```

---

### **4️⃣ Start at POST TO X**
```bash
./pipeline_master.sh --start-at post --video-id <heygen_video_id>
./pipeline_master.sh --start-at post  # Auto-finds oldest unposted
```

**Trigger phrases**:
- "post this video to X"
- "post video_id abc123 to twitter"
- "tweet the latest video"

**Flow**: Post to X (finish)

**Options**:
```bash
# Specific video
./pipeline_master.sh --start-at post --video-id 86c3a6dc69714585adcd9a7ec784cbf0

# Auto-find oldest unposted
./pipeline_master.sh --start-at post
```

---

## **🤖 Natural Language Triggers**

When Carlos says these phrases, map to entry points:

| Phrase | Command |
|---|---|
| "research and make a video" | `--start-at research` |
| "find trending topics" | `--start-at research` |
| "generate video from this script: [text]" | Save text → `--start-at script --script-file` |
| "make a video promoting openclaw-guide" | `--start-at script --product openclaw-guide` |
| "create video from script_xyz.txt" | `--start-at video --script-file script_xyz.txt` |
| "post video abc123 to X" | `--start-at post --video-id abc123` |
| "post the latest video" | `--start-at post` |

---

## **⏰ Cron Jobs** (auto-cascade enabled)

### **Research Pipeline** (3x daily)
```bash
# 8:15 AM, 1:15 PM, 6:15 PM ET
15 8,13,18 * * * cd /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts && ./pipeline_master.sh --start-at research
```

**Does**: Research Reddit/X → Generate scripts → Make videos → Post to X

### **Product Pipeline** (3x daily)
```bash
# 8:00 AM, 1:00 PM, 6:00 PM ET
0 8,13,18 * * * cd /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts && ./pipeline_master.sh --start-at script --product openclaw-guide
```

**Does**: Generate product promo script → Make video → Post to X

---

## **🔧 Script-Only Triggers** (standalone, no cascade)

If you want to STOP at a specific stage (no auto-continue):

```bash
# Research only (no video)
python3 research_topics.py --sources reddit,x --limit 3

# Script only (no video)
python3 run_script_writer.py --product openclaw-guide

# Video only (no post)
python3 generate_video.py --avatar-id <id> --voice-id <id> --script "..."
# Then: python3 poll_video.py --video-id <id>
# Then: python3 download_video.py --video-id <id> --url <url>

# Post only
python3 post_to_x.py --video-id <id>
```

---

## **📝 Examples**

### Full cascade from research:
```bash
./pipeline_master.sh --start-at research
```

### Product promo (skip research):
```bash
./pipeline_master.sh --start-at script --product openclaw-guide
```

### Video from existing script:
```bash
./pipeline_master.sh --start-at video --script-file /Users/openclaw/.openclaw/workspace/scripts/script_openclaw-guide_20260302_161644.txt
```

### Post existing video:
```bash
./pipeline_master.sh --start-at post --video-id 86c3a6dc69714585adcd9a7ec784cbf0
```

---

**Location**: `/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/pipeline_master.sh`
