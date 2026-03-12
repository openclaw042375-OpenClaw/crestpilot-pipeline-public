#!/usr/bin/env python3
"""
antigravity_build.py — CrestPilot Digital v2
Triggers Anti-Gravity to build a premium website mockup for a lead.
Uses Chrome DevTools Protocol to inject the trigger prompt automatically.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

ANTIGRAVITY_APP = "/Applications/Antigravity.app/Contents/MacOS/Electron"
WORKSPACES_ROOT = "/Users/openclaw/Documents/crestpilot-workspaces"
CHROME_DEBUG_PORT = 9222
POLL_INTERVAL = 5
MAX_WAIT = 420          # 7 minutes — image generation takes time
MIN_HTML_SIZE = 15000


def load_brief(brief_path: str) -> dict:
    with open(brief_path, "r") as f:
        return json.load(f)


def build_task_md(brief: dict) -> str:
    b = brief.get("brief", {})
    lead = brief.get("lead", {})

    business_name = lead.get("business_name", "Local Business")
    industry = lead.get("industry", "home services")
    location = lead.get("location", "Atlanta, GA")
    phone = lead.get("phone", "")

    hero_headline = b.get("hero_headline", f"Atlanta's Premier {industry.title()} Team")
    hero_sub = b.get("hero_subheadline", "")
    nav_badge = b.get("nav_badge", "Atlanta's Top Rated")
    services = b.get("services", [])
    about_headline = b.get("about_headline", "")
    about_paragraph = b.get("about_paragraph", "")
    about_features = b.get("about_features", [])
    stat_number = b.get("stat_number", "500+")
    stat_label = b.get("stat_label", "Happy Customers")
    testimonials = b.get("testimonials", [])
    cta_headline = b.get("cta_headline", "Ready to Get Started?")
    cta_subtext = b.get("cta_subtext", "Free estimates, no obligation.")
    cta_button = b.get("cta_button_text", "Get My Free Estimate")
    colors = b.get("colors", {})
    font_display = b.get("font_display", "Outfit")
    font_body = b.get("font_body", "Inter")

    primary = colors.get("primary", "#0f172a")
    secondary = colors.get("secondary", "#0052cc")
    accent = colors.get("accent", "#2563eb")
    light_bg = colors.get("light_bg", "#f8fafc")

    services_lines = ""
    service_image_prompts = ""
    for i, svc in enumerate(services[:3], 1):
        services_lines += f"- {svc.get('name','Service')}: {svc.get('description','')}\n"
        service_image_prompts += f"- Service {i}: Professional {industry} {svc.get('name','service').lower()}, photorealistic, bright, {location}\n"

    features_lines = ""
    for feat in about_features[:3]:
        features_lines += f"  - {feat.get('title','')}: {feat.get('description','')}\n"

    testimonials_lines = ""
    for t in testimonials[:2]:
        testimonials_lines += f"  - \"{t.get('quote','')}\" — {t.get('name','')}, {t.get('neighborhood','Atlanta')}\n"

    task = f"""# {business_name} - {location} Website Mockup
- [ ] Generate high-quality images for hero, services, and about sections
- [ ] Build premium single-file HTML website
- [ ] Verify layout, responsiveness, and image quality

## Goal Description
Build a premium, high-quality, responsive website mock-up for "{business_name}" — a {industry} business in {location}.
The goal is to provide a stunning preview to win them as a client for CrestPilot Digital.
This must look like a $3,000 professionally designed website — not an AI template.
Model the design quality and architecture exactly on the Bill Ragan Roofing site previously built in this workspace.

CRITICAL: Output must be a SINGLE self-contained index.html file with ALL CSS and JavaScript embedded inline.
Do NOT create separate style.css or script.js files. Everything goes inside index.html.
This is required for deployment to HereNow static hosting.

CRITICAL: The phone number {phone} must appear visibly in the hero section AND the contact/CTA section.
Use <a href="tel:{phone}">{phone}</a> for all phone references.

## Business Details
- Business Name: {business_name}
- Industry: {industry}
- Location: {location}
- Phone: {phone}
- Hero Headline: {hero_headline}
- Hero Subheadline: {hero_sub}
- Nav Badge: {nav_badge}
- CTA Button: {cta_button}

## Services
{services_lines}
## About Section
- Headline: {about_headline}
- Paragraph: {about_paragraph}
- Stat: {stat_number} — {stat_label}
- Features:
{features_lines}
## Testimonials
{testimonials_lines}
## CTA Section
- Headline: {cta_headline}
- Subtext: {cta_subtext}
- Button: {cta_button}
- Phone: {phone}

## Design System
- Primary color (navbar/footer background): {primary}
- Secondary color (buttons, links, accents): {secondary}
- Accent color (gradients, highlights): {accent}
- Light background (alternating sections): {light_bg}
- Display font (all headings): {font_display} from Google Fonts
- Body font (all body text): {font_body} from Google Fonts

## Proposed Changes

### Assets
Generate the following images using the UI image generation tool — NO placeholder images:
- Hero image: Professional {industry} team working in a beautiful {location} home, wide cinematic shot, photorealistic
{service_image_prompts}- About/team image: Friendly professional {industry} team portrait, smiling, {location}, photorealistic

### Web App
Create ONE file only in the workspace:
- `index.html`: Single self-contained file. All CSS inside one <style> tag. All JS inside one <script> tag.

Required sections in this exact order:
1. NAVBAR — Fixed, transparent on load. On scroll: frosted glass (backdrop-filter blur 20px). Logo left, nav links + CTA button right. Mobile hamburger toggle.
2. HERO — Full viewport height. Generated hero image as full-cover background with parallax scroll. Dark gradient overlay. Trust badge pill. H1 headline. Subheadline. Two CTA buttons. Three trust indicator icons. Phone number visible.
3. SERVICES — 3 cards. Each: generated service photo top (260px), floating circular icon badge, title, description, Learn More link. Cards lift on hover.
4. ABOUT — Two column. Left: badge, h2, paragraph, 3 feature list items. Right: team portrait with stat card overlay.
5. TESTIMONIALS — 2 cards. 5 gold stars, italic quote, initials avatar, name, neighborhood.
6. CTA/CONTACT — Dark background. Two columns: left has headline + subtext + phone (clickable tel: link). Right has glass morphism form.
7. FOOTER — Copyright left, links right.

Icons: Lucide via CDN https://unpkg.com/lucide@latest
Fonts: {font_display} and {font_body} from Google Fonts CDN

## Verification Plan
- Load index.html in browser — verify premium layout
- Verify phone {phone} appears in hero and contact sections
- Verify ONLY index.html was created
- Verify all 7 sections present
- Verify no placeholder text or lorem ipsum
"""
    return task


def create_workspace(slug: str) -> Path:
    workspace = Path(WORKSPACES_ROOT) / slug
    workspace.mkdir(parents=True, exist_ok=True)
    return workspace


def write_task(workspace: Path, task_content: str):
    task_file = workspace / "task.md"
    task_file.write_text(task_content)
    print(f"[antigravity_build] task.md written → {task_file}", flush=True)


def get_chrome_debug_targets():
    """Get list of Chrome DevTools targets from Anti-Gravity's debug port."""
    try:
        url = f"http://localhost:{CHROME_DEBUG_PORT}/json"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read())
    except Exception as e:
        print(f"[antigravity_build] Chrome debug port not available: {e}", flush=True)
        return []


def wait_for_chrome_ready(max_attempts: int = 15, interval: int = 3) -> bool:
    """
    Wait for Anti-Gravity's Chrome debug port to become available.
    Anti-Gravity requires a sign-in sequence on workspace launch (3-6s).
    Retries up to max_attempts times before giving up.
    """
    print(f"[antigravity_build] Waiting for Anti-Gravity to be ready...", flush=True)
    for attempt in range(1, max_attempts + 1):
        targets = get_chrome_debug_targets()
        if targets:
            print(f"[antigravity_build] Anti-Gravity ready (attempt {attempt}/{max_attempts})", flush=True)
            return True
        print(f"[antigravity_build] Not ready yet, attempt {attempt}/{max_attempts} — retrying in {interval}s...", flush=True)
        time.sleep(interval)
    print(f"[antigravity_build] Anti-Gravity did not become ready after {max_attempts} attempts", flush=True)
    return False


def inject_prompt_via_cdp(workspace_slug: str, prompt_text: str) -> bool:
    """
    Inject a prompt into the Anti-Gravity agent chat via Chrome DevTools Protocol.
    Finds the tab matching the workspace and executes JavaScript to fill and submit.
    """
    targets = get_chrome_debug_targets()
    if not targets:
        print(f"[antigravity_build] No Chrome debug targets found", flush=True)
        return False

    print(f"[antigravity_build] Found {len(targets)} Chrome targets", flush=True)

    # Find the target matching our workspace
    target = None
    for t in targets:
        title = t.get("title", "")
        url = t.get("url", "")
        if workspace_slug in title or workspace_slug in url:
            target = t
            break

    # If no exact match, use first available page target
    if not target:
        for t in targets:
            if t.get("type") == "page":
                target = t
                break

    if not target:
        print(f"[antigravity_build] No suitable Chrome target found", flush=True)
        return False

    ws_url = target.get("webSocketDebuggerUrl")
    if not ws_url:
        print(f"[antigravity_build] No WebSocket debugger URL", flush=True)
        return False

    print(f"[antigravity_build] Injecting prompt via CDP into: {target.get('title','')}", flush=True)

    # Use Python websocket to send CDP command
    try:
        import websocket

        js_code = f"""
        (function() {{
            // Find the chat textarea
            var inputs = document.querySelectorAll('textarea, [contenteditable="true"], input[type="text"]');
            var chatInput = null;
            for (var i = 0; i < inputs.length; i++) {{
                var el = inputs[i];
                if (el.offsetParent !== null) {{  // visible element
                    chatInput = el;
                    break;
                }}
            }}
            if (!chatInput) {{
                return 'ERROR: No input found';
            }}
            // Set value
            chatInput.focus();
            var nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value') ||
                                          Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value');
            if (nativeInputValueSetter) {{
                nativeInputValueSetter.set.call(chatInput, {json.dumps(prompt_text)});
            }} else {{
                chatInput.value = {json.dumps(prompt_text)};
            }}
            chatInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
            chatInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
            // Find and click submit button
            setTimeout(function() {{
                var buttons = document.querySelectorAll('button');
                for (var i = 0; i < buttons.length; i++) {{
                    var btn = buttons[i];
                    if (btn.type === 'submit' || btn.getAttribute('aria-label') === 'Send' ||
                        btn.textContent.trim() === '' && btn.querySelector('svg')) {{
                        btn.click();
                        return 'SENT';
                    }}
                }}
                // Try pressing Enter on the input
                chatInput.dispatchEvent(new KeyboardEvent('keydown', {{key: 'Enter', keyCode: 13, bubbles: true}}));
                return 'ENTER_PRESSED';
            }}, 500);
            return 'INPUT_SET';
        }})()
        """

        ws = websocket.create_connection(ws_url, timeout=10)
        msg = json.dumps({
            "id": 1,
            "method": "Runtime.evaluate",
            "params": {"expression": js_code, "returnByValue": True}
        })
        ws.send(msg)
        result = json.loads(ws.recv())
        ws.close()

        print(f"[antigravity_build] CDP inject result: {result}", flush=True)
        return True

    except ImportError:
        print(f"[antigravity_build] websocket-client not installed, trying alternative", flush=True)
        return inject_prompt_applescript(prompt_text)
    except Exception as e:
        print(f"[antigravity_build] CDP inject failed: {e}", flush=True)
        return inject_prompt_applescript(prompt_text)


def inject_prompt_applescript(prompt_text: str) -> bool:
    """
    Fallback: Use AppleScript to type the prompt into Anti-Gravity.
    """
    print(f"[antigravity_build] Using AppleScript fallback", flush=True)

    escaped = prompt_text.replace('"', '\\"').replace("'", "\\'")

    script = f'''
    tell application "Antigravity"
        activate
    end tell
    delay 2
    tell application "System Events"
        tell process "Antigravity"
            set frontmost to true
            delay 1
            -- Click on the chat input area
            key code 48 -- Tab to focus
            delay 0.5
            keystroke "{escaped}"
            delay 0.5
            key code 36 -- Return/Enter
        end tell
    end tell
    '''

    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            print(f"[antigravity_build] AppleScript prompt injected", flush=True)
            return True
        else:
            print(f"[antigravity_build] AppleScript failed: {result.stderr}", flush=True)
            return False
    except Exception as e:
        print(f"[antigravity_build] AppleScript error: {e}", flush=True)
        return False


def launch_antigravity(workspace: Path) -> subprocess.Popen:
    workspace_id = "file_" + str(workspace).replace("/", "_").lstrip("_")
    cmd = [ANTIGRAVITY_APP, f"--workspace_id={workspace_id}", str(workspace)]
    print(f"[antigravity_build] Launching Anti-Gravity: {workspace.name}", flush=True)
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return proc


def wait_for_output(workspace: Path) -> Path | None:
    index_html = workspace / "index.html"
    start = time.time()
    last_size = 0
    stable_count = 0
    prompt_injected = False

    print(f"[antigravity_build] Polling for index.html (max {MAX_WAIT}s)...", flush=True)

    while time.time() - start < MAX_WAIT:
        elapsed = time.time() - start

        # After 8 seconds, inject the trigger prompt (port confirmed ready, just need workspace to load)
        if not prompt_injected and elapsed > 8:
            print(f"[antigravity_build] Injecting trigger prompt...", flush=True)
            inject_prompt_via_cdp(workspace.name, "Execute the task defined in task.md")
            prompt_injected = True

        if index_html.exists():
            size = index_html.stat().st_size
            if size >= MIN_HTML_SIZE:
                if size == last_size:
                    stable_count += 1
                    if stable_count >= 2:
                        print(f"[antigravity_build] index.html stable at {size} bytes", flush=True)
                        return index_html
                else:
                    stable_count = 0
                last_size = size
                print(f"[antigravity_build] index.html: {size} bytes (waiting for stable)", flush=True)
            elif size > 0:
                print(f"[antigravity_build] index.html exists but too small ({size}b)", flush=True)

        time.sleep(POLL_INTERVAL)

    print(f"[antigravity_build] TIMEOUT after {MAX_WAIT}s", flush=True)
    return None


def install_websocket_client():
    """Install websocket-client if not present."""
    try:
        import websocket
        return True
    except ImportError:
        print(f"[antigravity_build] Installing websocket-client...", flush=True)
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "websocket-client", "--quiet"],
            capture_output=True
        )
        return result.returncode == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--brief", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--slug", required=False)
    args = parser.parse_args()

    install_websocket_client()

    brief = load_brief(args.brief)
    slug = args.slug or brief.get("lead", {}).get("slug", f"lead-{int(time.time())}")
    business_name = brief.get("lead", {}).get("business_name", slug)

    print(f"[antigravity_build] Starting build for: {business_name}", flush=True)

    task_content = build_task_md(brief)
    workspace = create_workspace(slug)
    write_task(workspace, task_content)

    proc = launch_antigravity(workspace)

    # Wait for Anti-Gravity sign-in + Chrome debug port to be ready
    # Anti-Gravity shows "Signing in..." for 3-6s after each workspace launch
    # We retry every 3s for up to 45s (15 attempts) before giving up
    if not wait_for_chrome_ready(max_attempts=15, interval=3):
        proc.terminate()
        result = {
            "status": "failed",
            "reason": "Anti-Gravity Chrome debug port never became available — is Anti-Gravity running?",
            "slug": slug,
            "business_name": business_name,
            "workspace": str(workspace)
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)

    result_html = wait_for_output(workspace)

    if result_html is None:
        proc.terminate()
        result = {
            "status": "failed",
            "reason": "timeout — index.html not produced within allowed time",
            "slug": slug,
            "business_name": business_name,
            "workspace": str(workspace)
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_html = output_dir / "index.html"
    shutil.copy2(result_html, output_html)

    for ext in ["*.png", "*.jpg", "*.jpeg", "*.webp"]:
        for img in workspace.glob(ext):
            shutil.copy2(img, output_dir / img.name)

    file_size = output_html.stat().st_size

    result = {
        "status": "success",
        "slug": slug,
        "business_name": business_name,
        "output_html": str(output_html),
        "workspace": str(workspace),
        "file_size_bytes": file_size,
        "file_size_kb": round(file_size / 1024, 1),
        "built_at": datetime.now().isoformat()
    }

    print(json.dumps(result, indent=2))
    proc.terminate()
    sys.exit(0)


if __name__ == "__main__":
    main()