#!/usr/bin/env python3
"""
Generate a video using HeyGen Video Agent (prompt → video), with domain-specific,
scene-by-scene B-roll instructions derived from script.

Usage:
  python video_agent.py --script "..." --avatar-id "..." --orientation portrait --duration-sec 45
  python video_agent.py --script-file ./script.txt --avatar-id "..."
  python video_agent.py --prompt "custom already-built prompt"   # legacy/manual mode
"""

import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from heygen_utils import api_request, output_success, output_error

SYSTEM_RULES = """You are a video production director generating prompts for the HeyGen Video Agent API. Your job is to take a script and produce a scene-by-scene prompt that results in highly relevant, topic-specific B-roll, appropriate music, and proper audio balance.

RULES FOR B-ROLL DIRECTION:

1. DESCRIBE WHAT THE VIEWER SHOULD SEE, NOT THE CATEGORY.
 BAD: \"B-roll: tech visuals\"
 BAD: \"B-roll: business/workflow footage\"
 GOOD: \"B-roll: close-up of a nurse reviewing patient charts on a tablet, hospital corridor in soft focus behind\"
 GOOD: \"B-roll: screen recording of an automated email sequence firing in a marketing dashboard\"

2. EVERY B-ROLL SCENE MUST DIRECTLY ILLUSTRATE ITS VOICEOVER LINE.
 Read the VO line. Ask: \"If I muted the audio and only saw the visuals, would I understand what this section is about?\" If no, the B-roll description is too vague.

3. USE CONCRETE NOUNS AND ACTIONS, NOT ABSTRACT CONCEPTS.
 Instead of \"innovation\" → show a specific innovative thing relevant to the topic.
 Instead of \"efficiency\" → show a before/after or a timelapse of a specific process completing fast.
 Instead of \"growth\" → show the specific metric, chart, or outcome relevant to the script's subject.

4. INCLUDE NEGATIVE DIRECTION.
 Always end the style direction with one line specifying what to AVOID. Default: \"Avoid generic corporate stock footage (handshakes, people pointing at whiteboards, abstract globe graphics) unless the script is literally about those things.\"

5. MATCH THE VISUAL WORLD OF THE TOPIC.
 - If the script is about healthcare → B-roll should contain medical environments, patient care, health tech interfaces.
 - If the script is about marketing → B-roll should contain ad dashboards, content calendars, social media feeds, campaign metrics.
 - If the script is about AI/automation → B-roll should contain software UIs, automated pipelines, code executing, before/after workflows.
 - If the script is about personal finance → B-roll should contain banking apps, budget spreadsheets, investment charts.
 - Generalize this principle: identify the DOMAIN of the script and keep all B-roll visuals within that domain's real-world environment.

6. VARY B-ROLL TYPES ACROSS SCENES.
 Within a single video, use at least 2 different B-roll styles from: screen recording UI, real-world footage of people in the relevant environment, motion graphics with data/stats, product close-ups, timelapse/process footage. Never repeat the same B-roll style in consecutive scenes.

7. PACING AND STYLE DEFAULTS.
 - B-roll clips: 2-4 seconds max per cut.
 - Text overlays: minimal, only on CTA scene unless the script calls for a specific stat to be displayed.
 - Mood should match the script tone (urgent = fast cuts, educational = slightly longer holds, inspirational = cinematic movement).

8. MATCH MUSIC TO THE EMOTIONAL TONE AND DOMAIN OF THE SCRIPT.
 Read the script and identify the dominant mood. Then describe the music undertone in the style direction.

 - Compassionate/emotional topics (hospice, caregiving, loss, charity) → soft piano, gentle ambient pads, warm acoustic
 - Breaking news/urgency (alerts, market moves, time-sensitive announcements) → tense percussive undertone, driving pulse, news-desk energy
 - Hype/sales/product launch → upbeat electronic, lo-fi hip hop, confident driving beat
 - Educational/explainer → clean minimal lo-fi, light background rhythm, nothing distracting
 - Motivational/inspirational → building cinematic score, rising energy, orchestral undertones
 - Tech/AI/automation → modern electronic, synthetic ambient, clean digital textures

 Generalize this principle: the music should feel like the soundtrack to the world the script lives in. If you muted the voiceover and only heard the music, the listener should still be able to guess the general category of content.

9. MUSIC VOLUME MUST NEVER OVERPOWER THE VOICEOVER.
 The voiceover is always the primary audio. Music exists only to support the mood, never to compete with or distract from the spoken words.

 Volume guidance by content type:
 - Emotional/intimate topics → music very low, barely present, sitting far behind the voice
 - Breaking news/urgency → music slightly more present to create tension, but voiceover remains clearly dominant
 - Hype/sales/product launch → music can be more energetic but still mixed underneath the voice
 - Educational/explainer → music very low, almost subliminal, just filling silence between lines
 - CTA scenes → music should dip even further so the call to action lands with full clarity

 Default rule: music volume should always be described as \"low, underneath the voiceover\" unless there is a specific creative reason to push it slightly higher. Always include explicit volume direction in the style direction section. Never leave volume unspecified.

 Always include one music direction line and one volume direction line at the end of the style direction section. Never leave music or volume unspecified.

OUTPUT FORMAT:

Scene 1 (A-roll avatar, [describe energy/framing]):
\"[VO line]\"

Scene 2 (B-roll: [specific, vivid visual description tied to VO]):
\"[VO line]\"

[continue alternating...]

Final section - Style direction: [pacing, aesthetic, music mood, music volume, what to avoid]
"""


def detect_domain(script: str) -> str:
    s = script.lower()

    def has_any(words):
        return any(re.search(rf"\\b{re.escape(w)}\\b", s) for w in words)

    if has_any(["patient", "nurse", "hospital", "clinical", "healthcare", "medical", "palliative", "hospice"]):
        return "healthcare"
    if has_any(["campaign", "ads", "marketing", "social", "content", "lead", "funnel"]):
        return "marketing"
    if has_any(["finance", "budget", "bank", "investment", "portfolio", "credit"]):
        return "personal finance"
    if has_any(["ai", "automation", "workflow", "pipeline", "agent", "openclaw", "code", "software"]):
        return "ai/automation"
    if has_any(["war", "conflict", "strike", "missile", "submarine", "lawmakers", "regional", "iran", "israeli", "u.s."]):
        return "breaking news/geopolitics"
    return "general"


def split_lines(script: str):
    # sentence-level split for scene directives, protecting common abbreviations
    text = script.strip()
    text = text.replace("U.S.", "US").replace("U.K.", "UK").replace("A.P.", "AP")
    lines = [x.strip() for x in re.split(r'(?<=[.!?])\s+', text) if x.strip()]
    if not lines:
        lines = [text]
    return lines


def build_video_agent_prompt(script: str, avatar_id: str, orientation: str, duration_sec: int):
    domain = detect_domain(script)
    vo_lines = split_lines(script)

    def clip(text: str, n: int = 220) -> str:
        text = " ".join(text.split())
        return text if len(text) <= n else (text[: n - 1].rstrip() + "…")

    def make_scene_lines(lines, line_char_limit=220):
        out = []
        for i, line in enumerate(lines, start=1):
            line = clip(line, line_char_limit)
            if i % 2 == 1:
                out.append(
                    f"Scene {i} (A-roll avatar, confident direct-to-camera, medium close-up, no unrelated cutaways): \"{line}\""
                )
            else:
                out.append(
                    f"Scene {i} (B-roll: SPECIFIC {domain} visual that literally illustrates this VO using concrete nouns/actions/environment; if uncertain, use A-roll instead of unrelated B-roll): \"{line}\""
                )
        return out

    style = (
        "Style direction: strict A-roll/B-roll alternation, fast vertical social pacing, 2-4s B-roll cuts, "
        "minimal text overlays (CTA/stat only), preserve semantic relevance over visual variety.\n"
        "Music direction: match soundtrack to the script domain and emotional tone; for breaking news use tense percussive undertone/news-desk pulse, for healthcare use gentle supportive ambient.\n"
        "Volume direction: keep music low, underneath the voiceover at all times; dip even lower under CTA or critical lines so speech is always clearly dominant.\n"
        "Avoid generic corporate stock footage (handshakes, people pointing at whiteboards, abstract globe graphics) unless explicitly required by VO."
    )

    def build_prompt(system_rules: str, scene_lines, include_script_block=True):
        script_block = f"SCRIPT TO ADAPT:\n{script.strip()}\n\n" if include_script_block else ""
        return (
            f"{system_rules}\n\n"
            f"Now produce a {duration_sec}-second {orientation} video. Use avatar {avatar_id}. Domain: {domain}.\n"
            f"MANDATORY: Alternate scenes strictly as A-roll then B-roll repeatedly (Scene 1 A-roll, Scene 2 B-roll, Scene 3 A-roll...). "
            f"Do not place two consecutive B-roll scenes unless the input script has fewer than 3 lines.\n\n"
            f"AUDIO REQUIREMENTS (MANDATORY):\n"
            f"- Include background music throughout the video (no silent bed).\n"
            f"- Music must match domain/tone and remain low underneath voiceover.\n"
            f"- Duck music lower during key facts and CTA lines.\n"
            f"- Never allow music to compete with narration intelligibility.\n\n"
            + script_block
            + f"OUTPUT FORMAT:\n"
            + "\n".join(scene_lines)
            + "\n\n"
            + style
        )

    scene_lines = make_scene_lines(vo_lines, line_char_limit=220)
    prompt = build_prompt(SYSTEM_RULES, scene_lines, include_script_block=True)

    MAX_PROMPT_CHARS = 9800
    if len(prompt) > MAX_PROMPT_CHARS:
        compact_rules = (
            "You are a video director for HeyGen. Produce scene-by-scene output with strict alternation: "
            "Scene 1 A-roll, Scene 2 B-roll, and so on. B-roll must literally match each VO line with concrete, domain-specific visuals. "
            "Keep 2-4s B-roll cuts, minimal overlays, include background music, and keep music low under VO (duck lower on CTA/key lines). "
            "Avoid generic corporate stock footage unless explicitly required."
        )

        # Keep prompt under HeyGen limit by progressively reducing scene verbosity/count.
        trimmed_lines = scene_lines[:14]
        prompt = build_prompt(compact_rules, trimmed_lines, include_script_block=False)

        if len(prompt) > MAX_PROMPT_CHARS:
            trimmed_lines = make_scene_lines(vo_lines[:10], line_char_limit=140)
            prompt = build_prompt(compact_rules, trimmed_lines, include_script_block=False)

        if len(prompt) > MAX_PROMPT_CHARS:
            trimmed_lines = make_scene_lines(vo_lines[:8], line_char_limit=110)
            prompt = build_prompt(compact_rules, trimmed_lines, include_script_block=False)

        # Last-resort hard cap to avoid API rejection.
        if len(prompt) > MAX_PROMPT_CHARS:
            prompt = prompt[: MAX_PROMPT_CHARS - 1].rstrip() + "…"

        scene_count = len(trimmed_lines)
    else:
        scene_count = len(scene_lines)

    return prompt, domain, scene_count

def main():
    parser = argparse.ArgumentParser(description="HeyGen Video Agent: script/prompt to video")
    parser.add_argument("--prompt", help="Already-built prompt (legacy/manual mode)")
    parser.add_argument("--script", help="Raw script text")
    parser.add_argument("--script-file", help="Path to script file")
    parser.add_argument("--avatar-id", help="Avatar ID")
    parser.add_argument("--orientation", default="portrait", choices=["portrait", "landscape", "square"])
    parser.add_argument("--duration-sec", type=int, default=45)
    parser.add_argument("--print-prompt", action="store_true", help="Print final prompt sent to HeyGen")
    parser.add_argument("--dry-run", action="store_true", help="Build and print payload, do not call HeyGen")
    args = parser.parse_args()

    prompt = (args.prompt or "").strip()

    script_text = (args.script or "").strip()
    if args.script_file:
        p = Path(args.script_file)
        if not p.exists():
            output_error(f"Script file not found: {p}")
            sys.exit(1)
        script_text = p.read_text(encoding="utf-8").strip()

    if not prompt:
        if not script_text:
            output_error("Provide --prompt or --script/--script-file")
            sys.exit(1)
        if not args.avatar_id:
            output_error("--avatar-id is required when using --script/--script-file")
            sys.exit(1)
        prompt, domain, scene_count = build_video_agent_prompt(
            script_text, args.avatar_id, args.orientation, args.duration_sec
        )
    else:
        domain, scene_count = "custom", 0

    payload = {
        "prompt": prompt,
        "config": {
            "avatar_id": args.avatar_id,
            "duration_sec": args.duration_sec,
            "orientation": args.orientation,
        }
    }

    # Remove null avatar_id for raw prompt mode if omitted
    if not payload["config"]["avatar_id"]:
        payload["config"].pop("avatar_id", None)

    if args.print_prompt or args.dry_run:
        print("\n===== HEYGEN VIDEO AGENT PROMPT (FINAL) =====\n")
        print(prompt)
        print("\n===== END PROMPT =====\n")

    if args.dry_run:
        output_success({
            "message": "Dry run complete (no API call made)",
            "payload": payload,
            "meta": {
                "domain": domain,
                "scene_count": scene_count,
                "orientation": args.orientation,
                "duration_sec": args.duration_sec,
            }
        })
        return

    result = api_request("POST", "/v1/video_agent/generate", json_body=payload)

    output_success({
        "message": "Video Agent generation initiated",
        "response": result,
        "meta": {
            "domain": domain,
            "scene_count": scene_count,
            "orientation": args.orientation,
            "duration_sec": args.duration_sec,
            "strict_alternation": True,
        },
        "next_step": "Use check_status.py or poll_video.py with the video_id to monitor progress"
    })


if __name__ == "__main__":
    main()
