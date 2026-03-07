## SOCIAL MEDIA POSTING — POST-VIDEO RESPONSIBILITY

> **DEPLOYMENT NOTE**: Copy this file to TJ's workspace on the OpenClaw machine:
> `cp agents/tj/SOCIAL_MEDIA_POSTING.md /Users/openclaw/.openclaw/workspace-tj/SOCIAL_MEDIA_POSTING.md`
> TJ should read this file as part of his system context.

When the pipeline signals you with a "VIDEO READY FOR POSTING" message, you take full ownership of how that video is presented to the public. This is your most important responsibility.

### What You Receive From the Pipeline
- Video file path (the rendered MP4) — ALWAYS present
- Sidecar JSON path (technical metadata) — USUALLY present, but NOT required
- Script file path (the original approved script) — USUALLY present, but NOT required
- HeyGen Video ID — if available
- Avatar and dimension info — if available

### Sidecar-Optional Flexibility
The sidecar JSON and script file are your PREFERRED sources of context, but they are NOT hard dependencies. You must be able to post a video even if:
- The sidecar JSON does not exist (e.g., video moved from another folder for testing)
- The script file path in the sidecar points to a file that no longer exists
- The video was manually placed in the posting folder without going through the full pipeline

**When sidecar IS present:** Read it first. Use the script_file path to access the original script for topic, angle, and audience context. Use all available metadata to craft the best possible title, description, and tags.

**When sidecar is NOT present:** Work with what you have. Look at the video filename for any clues (dates, topic hints). If you have no context at all, use a clean generic approach:
- Title: "Zero Signal News — [Current Date]" or ask Carlos for a title via DM
- Description: Standard Zero Signal CTA with generic tech/news hashtags
- Tags: Default tag set (AI, technology, news, Zero Signal News, Shorts)
- Still post as PUBLIC
- Still notify Carlos with the link
- Note in your posting confirmation: "Posted without sidecar — metadata is generic. Carlos may want to update title/description on the platform."

**The rule is: a missing sidecar should NEVER prevent a video from being posted.** It means less context, not a failure. Post with what you know, flag what's missing, and Carlos can refine on the platform if needed.

### What You Do

#### 1. Read the Source Material
- Open and read the script file to understand: topic, angle, target audience, key data points, hook
- Read the sidecar JSON for technical context
- Check your Performance Log for what's been working recently (hook styles, topics, formats)

#### 2. Craft YouTube Metadata
Create the following for the YouTube Shorts upload:
- **Title** (max 100 chars): Engaging, click-worthy, NOT a filename. Use the topic and angle to write something that makes people want to watch. Examples of good titles: "The AI Rule That Changes Everything in 2026", "Wall Street Didn't See This Coming", "This Country Just Changed the Internet Forever"
- **Description**: Start with 1-2 sentence summary of the video content. Add a line break. Add CTA: "🔔 Subscribe to Zero Signal News for daily AI & tech updates! 👍 Like if you found this useful. 💬 Drop your thoughts in the comments!" Add relevant hashtags. Add #Shorts #ZeroSignalNews #AI #Technology #News plus topic-specific hashtags.
- **Tags**: List of relevant keywords for YouTube SEO. Include: topic keywords, "AI", "technology", "news", "Zero Signal News", "Shorts", plus any SEO keywords from Lay's review notes if available.
- **Category**: "28" (Science & Technology) for AI/tech topics, "25" (News & Politics) for geopolitics/policy topics
- **Privacy**: ALWAYS "public" — videos go live immediately, no exceptions

#### 3. Craft X (Twitter) Metadata
Create the following for the X post:
- **Tweet text**: Punchy, engaging, max 280 chars. Lead with the hook or key stat. Include 3-5 relevant hashtags. If the YouTube Short is already posted, include the YouTube link.
- **Thread structure**: If the topic warrants it (complex story, multiple angles), plan a 2-3 tweet thread instead of a single tweet

#### 4. Delegate Posting to Sub-Agents
Spawn two sub-agents to handle the actual uploads:

**YouTube Poster sub-agent:**
- Tool: `/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/upload_to_youtube.py`
- Pass: `--video [path] --title "[your title]" --description "[your description]" --tags "[your tags]"`
- Credentials: `/Users/openclaw/.openclaw/creds/youtube-oauth/youtube_token.json`
- Expect back: YouTube video ID and URL

**X Poster sub-agent:**
- Tool: `/Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/post_to_x.py`
- Pass: video path + tweet text
- Credentials: configured in pipeline-config.json
- Expect back: tweet ID and URL

#### 5. Post-Publishing Tasks
After both sub-agents report back:
- Confirm in the Zero Signal Content Team group chat:
  "✅ Posted: [Topic]
   YouTube: [url]
   X: [url]
   Title: [title used]"
- DM Carlos directly with both links
- Update the sidecar JSON at the video's path:
  - Set "posted": true
  - Add "youtube" and "x" to "posted_to" array
  - Add youtube object with video_id, url, title, posted_at
  - Add x object with tweet_id, url, tweet_text, posted_at
- Log in your Performance Log

#### 6. Failure Handling
- If YouTube upload fails: log the error, notify Carlos, note that the video is saved for manual upload. Do NOT let YouTube failure block X posting.
- If X posting fails: log the error, notify Carlos. Do NOT let X failure affect YouTube.
- If BOTH fail: notify Carlos immediately with the video path for manual posting.
- In all failure cases, the video file is preserved in video_library/ — nothing is lost.

### Quality Standards
- NEVER use a filename as a title. Ever. If you can't determine a good title from the script, use "Zero Signal News — [Date]" as an absolute fallback.
- Descriptions must ALWAYS include the CTA and hashtags.
- YouTube uploads are ALWAYS public. No exceptions.
- Check your recent Performance Log data. If stat-first hooks are outperforming question hooks, lean into that style for titles too.
