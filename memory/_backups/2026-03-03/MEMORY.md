# MEMORY.md — Curated Long-Term Memory (v3)

_Small, stable, high-signal memory surface._
_Daily logs → `memory/YYYY-MM-DD.md` | Project state → `PROJECTS.md` | Fact format → `SCHEMA.md`_

## Promotion Rules

Promote here **only** if the item is:
- A durable preference (stable for months+)
- An environment invariant (paths, conventions, infrastructure)
- A reusable operating pattern or decision

**Do NOT store here:**
- Volatile project status → `PROJECTS.md`
- Reminders or schedules → automations / cron / heartbeat
- Secrets (keys, tokens, passwords) → never in any memory file

---

## Preferences

```yaml
id: "pref-001"
what: "Direct, concise communication. No filler, no preambles, no 'Great question!' — just solutions."
category: Preferences
source: chat
source_ref: "established across multiple sessions"
date: "2026-02-23"
updated: "2026-02-28"
confidence: high
status: active
tags: ["communication", "tone"]
related: []
```

```yaml
id: "pref-002"
what: "Default output format: Plan → Execute → Results → Next."
category: Preferences
source: chat
date: "2026-02-23"
updated: "2026-02-23"
confidence: high
status: active
tags: ["formatting", "workflow"]
related: []
```

```yaml
id: "pref-003"
what: "Autonomy default is act-first. Hard stops only for: destructive actions, secrets, ad-hoc external messaging (established pipelines like video→X are allowed), spending money."
category: Preferences
source: chat
date: "2026-02-23"
updated: "2026-02-28"
confidence: high
status: active
tags: ["autonomy", "safety"]
related: ["dec-001"]
```

```yaml
id: "pref-004"
what: "Verification discipline: backups/snapshots → dry-run/diff → tests → health checks → logging → rollback plan."
category: Preferences
source: chat
date: "2026-02-23"
updated: "2026-02-23"
confidence: high
status: active
tags: ["verification", "safety"]
related: []
```

```yaml
id: "pref-005"
what: "Progress reporting: report when done. For work >1h, send hourly heartbeat updates to Telegram."
category: Preferences
source: chat
date: "2026-02-23"
updated: "2026-02-23"
confidence: high
status: active
tags: ["heartbeat", "telegram", "reporting"]
related: []
```

```yaml
id: "pref-006"
what: "Model routing: Grok orchestrates/plans; Sonnet codes and writes high-quality output. No reviewer model."
category: Preferences
source: chat
date: "2026-02-23"
updated: "2026-02-28"
confidence: high
status: active
tags: ["models", "routing"]
related: []
```

```yaml
id: "pref-007"
what: "Marketing/campaign outputs route to Telegram topic https://t.me/c/3546116013/75 (target: -1003546116013-75). Applies to outreach drafts, leads, video pipelines."
category: Preferences
source: chat
date: "2026-02-25"
updated: "2026-02-25"
confidence: high
status: active
tags: ["telegram", "marketing", "routing"]
related: ["pref-005"]
```

```yaml
id: "pref-008"
what: "Video pipeline runs 3x daily (8 AM, 1 PM, 6 PM ET) via run_pipeline.sh. Fully autonomous: script → HeyGen → download → X post → archive."
category: Preferences
source: pipeline
date: "2026-02-27"
updated: "2026-02-28"
confidence: high
status: active
tags: ["video", "pipeline", "automation", "heygen", "x"]
related: ["env-007"]
```

## Environment / Resources

```yaml
id: "env-001"
what: "OpenClaw runs in Docker container on Mac (host: RTX 5070, 128GB RAM, user: openclaw)."
category: Resources
source: chat
source_ref: "2026-02-28 Mac migration"
date: "2026-02-25"
updated: "2026-02-28"
confidence: high
status: active
tags: ["environment", "docker", "mac"]
related: ["env-002"]
```

```yaml
id: "env-002"
what: "Docker management via OpenClaw CLI commands: openclaw gateway status/restart, openclaw cron list/run."
category: Resources
source: setup
source_ref: "2026-02-28 Mac migration"
date: "2026-02-25"
updated: "2026-02-28"
confidence: high
status: active
tags: ["docker", "openclaw", "cli"]
related: ["env-001"]
```

```yaml
id: "env-003"
what: "Workspace path: /home/node/.openclaw/workspace. Config: /home/node/.openclaw/openclaw.json."
category: Resources
source: config
date: "2026-02-25"
updated: "2026-02-25"
confidence: high
status: active
tags: ["paths", "workspace"]
related: ["env-001"]
```

```yaml
id: "env-004"
what: "Gateway port: 18789, Bridge port: 18790, bind: loopback."
category: Resources
source: config
date: "2026-02-25"
updated: "2026-02-25"
confidence: high
status: active
tags: ["networking", "gateway"]
related: ["env-001"]
```

```yaml
id: "env-005"
what: "Canonical shared output root is /shared/ (fallback to ./out/ if unavailable)."
category: Resources
source: tools
date: "2026-02-23"
updated: "2026-02-23"
confidence: medium
status: active
tags: ["paths", "output"]
related: []
```

```yaml
id: "env-006"
what: "Host config paths: /Users/openclaw/.openclaw/ (openclaw.json, agents/, workspace/)."
category: Resources
source: setup
source_ref: "2026-02-28 Mac migration"
date: "2026-02-25"
updated: "2026-02-28"
confidence: high
status: active
tags: ["paths", "mac", "host"]
related: ["env-001"]
```

```yaml
id: "env-007"
what: "Video pipeline scripts at /Users/openclaw/.openclaw/workspace/skills/heygen-video/scripts/. Main entry: run_pipeline.sh v1.5."
category: Resources
source: pipeline
date: "2026-02-27"
updated: "2026-02-28"
confidence: high
status: active
tags: ["paths", "pipeline", "scripts"]
related: ["pref-008"]
```

## Decisions / Patterns

```yaml
id: "dec-001"
what: "Ad-hoc outbound messaging requires approval. Established automated pipelines (video→X) are allowed."
category: Decisions
source: rules
date: "2026-02-23"
updated: "2026-02-28"
confidence: high
status: active
tags: ["outbound", "safety", "automation"]
related: ["pref-003"]
```

```yaml
id: "dec-002"
what: "Hospice work is HIPAA-regulated. Keep content general. No PHI/PII unless explicitly provided and explicitly requested by Carlos."
category: Decisions
source: rules
date: "2026-02-23"
updated: "2026-02-23"
confidence: high
status: active
tags: ["hipaa", "hospice", "compliance"]
related: []
```

```yaml
id: "dec-003"
what: "Nightly memory consolidation runs at 2 AM ET via cron. Snapshots → parse daily logs → dedupe/merge → lifecycle maintenance → rebuild index → generate report."
category: Decisions
source: maintenance
date: "2026-02-28"
updated: "2026-02-28"
confidence: high
status: active
tags: ["memory", "consolidation", "cron", "automation"]
related: []
```

## People

_(Add contacts, collaborators, key relationships as discovered)_

## Open Loops (Long-Standing)

_(Only for open loops that persist across projects — project-specific loops belong in PROJECTS.md)_

---

_Next ID counters: pref-009 | env-008 | dec-004 | ppl-001 | loop-001 | proj-001_

_Last review: 2026-02-28_
