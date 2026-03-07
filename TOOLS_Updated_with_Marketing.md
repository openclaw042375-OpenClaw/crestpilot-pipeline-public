# TOOLS.md — Carlos Local Tooling & Environment Notes

_Skills define how tools work. This file defines **your** instances: hosts, paths, endpoints, aliases, and operational conventions._
_No secrets in this file._

## 1) Global Conventions
- **Primary OS:** macOS (native OpenClaw install)
- **Timezone:** America/New_York
- **Autonomy:** act-first; follow RULES.md for hard stops and outbound-draft-only policies.
- **Output roots:**
  - Shared outputs: `/shared/`
  - Fallback outputs (if /shared unavailable): `./out/`

## 2) Canonical Output Directories
### Leads / marketing artifacts (website + SEO business)
- Root: `/shared/leads/`
- Structure:
  - `/shared/leads/YYYY-MM-DD/`
    - `leads.csv` (or `leads.jsonl`)
    - `company_<slug>/`
      - `research.md`
      - `contacts.json` (public info only)
      - `website_audit.md`
      - `email_draft.md` (draft only; do not send)

### Video pipeline artifacts
- Root: `/shared/video_pipeline/`
- Structure:
  - `/shared/video_pipeline/YYYY-MM-DD/`
    - `scripts/`
    - `heygen/` (job ids, metadata; no secrets)
    - `renders/` (final video files)
    - `publish/` (post payloads + links)

### Hospice automation artifacts (HIPAA-safe)
- Root: `/shared/hospice/`
- Structure:
  - `/shared/hospice/YYYY-MM-DD/`
    - `outreach_drafts/` (draft only; do not send)
    - `facility_lists/`
    - `campaign_notes/`
- **Rule:** keep content general by default; do not store PHI/PII here.

## 3) Hosts & Services (Fill in as you go)
### OpenClaw
- Gateway: `http://127.0.0.1:<PORT>` (store actual port when confirmed)
- Workspace root: (add path when needed)
- Shared mount mapping (if Docker used anywhere): (add when needed)

### Messaging
- Telegram routing: configured in OpenClaw (no tokens/IDs here)
- Default: heartbeat updates every 60 minutes for >1h tasks

## 4) External APIs (No Secrets)
### HeyGen (video pipeline)
- Project/workspace name(s): (add)
- Avatar name(s): (add)
- Voice name(s): (add)
- Notes:
  - Store job IDs + render metadata in `/shared/video_pipeline/.../heygen/`
  - Never store API keys here

### X (Twitter) posting
- Posting method: (API / manual / automation)
- Notes:
  - Store post drafts and final URLs in `/shared/video_pipeline/.../publish/`
  - Draft-only unless explicitly authorized to send/post

## 5) Search/Research Sources (Lead Gen)
Use for discovery + verification:
- Google Maps / business websites / reputable directories
- LinkedIn (public profiles)
- Reddit/community sources: **discovery only** (verify elsewhere)
- Always record sources in `research.md` per lead folder

## 6) Operational Checklists (Quick)
### Before making changes
- Dry-run/diff if possible
- Backup/snapshot if feasible
- Apply smallest reversible change
- Verify (tests/health check)
- Record rollback steps if change is risky

### Before handing off deliverables
- Ensure artifacts are saved under `/shared/...`
- Provide exact paths + verification commands
- Summarize what changed + next steps

## 7) Installed Skill Tools (Operational Commands)

_This section records concrete commands for skill-provided scripts/CLIs installed into the workspace._
_Format: purpose → location → command → inputs → outputs → verification._
_No secrets in this file._

### marketing (clawhub oyi77) — scripts
- **Purpose:** Generate repeatable marketing artifacts (content calendar, analytics reports) saved under `/shared/...`
- **Expected install location:** `/Users/openclaw/.openclaw/workspace/skills/marketing/`  
  _(If your install path differs, update this line after installation.)_
- **Default output root:** `/shared/marketing/`

#### Content calendar
- **Command (example):**
  - `bash /Users/openclaw/.openclaw/workspace/skills/marketing/scripts/content-calendar.sh --out /shared/marketing/content_calendar/YYYY-MM-DD/`
- **Inputs:**
  - Optional config (non-secret): `/shared/marketing/config/marketing.json`
- **Outputs:**
  - `/shared/marketing/content_calendar/YYYY-MM-DD/`
- **Verify:**
  - `ls -la /shared/marketing/content_calendar/YYYY-MM-DD/`
  - `find /shared/marketing/content_calendar/YYYY-MM-DD/ -type f -maxdepth 2 -print`
  - `head -n 40 <calendar_file>`

#### Analytics report
- **Command (example):**
  - `bash /Users/openclaw/.openclaw/workspace/skills/marketing/scripts/analytics-report.sh --out /shared/marketing/analytics/YYYY-MM-DD/`
- **Inputs:**
  - Optional config (non-secret): `/shared/marketing/config/marketing.json`
- **Outputs:**
  - `/shared/marketing/analytics/YYYY-MM-DD/`
- **Verify:**
  - `ls -la /shared/marketing/analytics/YYYY-MM-DD/`
  - `find /shared/marketing/analytics/YYYY-MM-DD/ -type f -maxdepth 2 -print`
  - `head -n 60 <report_file>`

#### Post-install validation (recommended)
Run these once after installing the skill to confirm script names/paths:
- `ls -la /Users/openclaw/.openclaw/workspace/skills/marketing/`
- `ls -la /Users/openclaw/.openclaw/workspace/skills/marketing/scripts/`
- `find /Users/openclaw/.openclaw/workspace/skills/marketing -maxdepth 3 -type f -print`

#### Notes
- Keep outbound messaging **draft-only** unless explicitly authorized to send.
- If the skill requires API keys, store them in your secret store / environment variables (not here).


---
_Keep this file compact. Add concrete values as they become known._
