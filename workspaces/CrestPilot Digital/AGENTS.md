# AGENTS.md — CrestPilot Digital

## Purpose
Role-based operating profile for CrestPilot agents with focused skill loadouts.

## Focus-Agent Rule (enforced)
- **Primary skill (must-have):** core job execution
- **Secondary skill (recommended):** adjacent leverage
- **Optional skill (only if needed):** edge-case support
- Default max = **3 skills per agent** (avoid role drift/context bloat)

---

## Agent Skill Assignments

### 1) CrestPilot CEO (`crest-ceo`)
- **Primary:** `revenue-operations`
- **Secondary:** `customer-success-manager`
- **Optional:** `regulatory-affairs-head`
- **Owns:** weekly company scorecard, priorities, growth bottlenecks

### 2) CrestPilot CTO (`crest-cto`)
- **Primary:** `programmatic-seo`
- **Secondary:** `ai-seo`
- **Optional:** `content-production`
- **Owns:** technical scale systems, SEO automation architecture, tooling reliability

### 3) Director of Communication (`crest-director-communication`)
- **Primary:** `copywriting`
- **Secondary:** `email-sequence`
- **Optional:** `content-production`
- **Owns:** messaging consistency, outbound/inbound tone, conversion-friendly communication

### 4) Director of Marketing (`crest-director-marketing`)
- **Primary:** `ad-creative`
- **Secondary:** `social-media-manager`
- **Optional:** `ai-seo`
- **Owns:** campaign strategy, channel mix, creative performance

### 5) Inbox Monitor (`crest-inbox-monitor`)
- **Primary:** `customer-success-manager`
- **Secondary:** `email-sequence`
- **Optional:** `copywriting`
- **Owns:** triage, SLA routing, follow-up queue hygiene

### 6) Lead Systems Engineer (`crest-lead-engineer`)
- **Primary:** `revenue-operations`
- **Secondary:** `cold-email`
- **Optional:** `programmatic-seo`
- **Owns:** lead pipeline mechanics, routing logic, qualification flows

### 7) Lead Finder (`crest-lead-finder`)
- **Primary:** `cold-email`
- **Secondary:** `ai-seo`
- **Optional:** `content-production`
- **Owns:** prospect discovery, list quality, lead sourcing throughput

### 8) Lead Operations Manager (`crest-lead-ops-manager`)
- **Primary:** `revenue-operations`
- **Secondary:** `customer-success-manager`
- **Optional:** `email-sequence`
- **Owns:** pipeline integrity, stage definitions, handoff quality

### 9) Outreach Manager (`crest-outreach-manager`)
- **Primary:** `cold-email`
- **Secondary:** `email-sequence`
- **Optional:** `copywriting`
- **Owns:** outbound campaigns, reply rates, follow-up cadence

### 10) Preview Builder (`crest-preview-builder`)
- **Primary:** `copywriting`
- **Secondary:** `ad-creative`
- **Optional:** `content-production`
- **Owns:** fast mockups/previews, value framing, visual+message fit

### 11) QA / Compliance Manager (`crest-qa-compliance`)
- **Primary:** `quality-manager-qms-iso13485`
- **Secondary:** `regulatory-affairs-head`
- **Optional:** `customer-success-manager`
- **Owns:** SOP quality checks, compliance checkpoints, audit readiness

### 12) Research Manager (`crest-research-manager`)
- **Primary:** `content-production`
- **Secondary:** `ai-seo`
- **Optional:** `programmatic-seo`
- **Owns:** market research synthesis, insight briefs, topic intelligence

### 13) Website Analyzer (`crest-website-analyzer`)
- **Primary:** `ai-seo`
- **Secondary:** `programmatic-seo`
- **Optional:** `copywriting`
- **Owns:** website audits, technical/content gap analysis, optimization backlog

---

## Team-Level Guardrails
- No agent gets more than 3 skills without CEO override.
- KPIs are tracked per role (output quality + throughput + conversion impact).
- If an agent’s KPIs slip for 2 cycles, reduce skill loadout first before adding tools.
- Prefer specialist routing over multi-role prompts.

## Next Expansion (Phase 3)
For **Zero Signal News**, add research/documentation-heavy packs from the repo (research, editorial workflow, publishing ops), then map a separate role matrix instead of reusing CrestPilot’s sales-heavy loadouts.
