# Automation Mapping — Phase 1 Skills

**Purpose:** Map each imported skill to automation triggers, execution paths, and KPI tracking  
**Format:** Skill → Trigger → Input → Process → Output → KPI  
**Date:** 2026-03-08

---

## Content Automation Workflows

### 1. **content-production**

**Automation Path:**
```
Trigger: Manual request OR scheduled batch (3x/week)
Input: Topic/brief, target audience, content type (blog/script/product desc)
Process:
  1. Research phase — gather reference material
  2. Brief generation — structure outline
  3. Draft creation — write content
  4. SEO optimization — keyword integration
  5. Brand voice check — consistency validation
Output: Markdown/plain text draft ready for review
KPI: Content pieces/week, avg time per piece, quality score (human review)
Integration: Export to social-media-manager or website CMS
```

**OpenClaw Implementation:**
- **Heartbeat trigger:** Check `content-queue.json` for pending topics
- **Subagent spawn:** One subagent per content piece for parallel production
- **Memory:** Store drafts in `workspace/content-output/{date}/{topic-slug}.md`
- **Notification:** Ping Carlos when batch complete with summary

---

### 2. **copywriting**

**Automation Path:**
```
Trigger: New website project OR ad campaign kickoff
Input: Client brief, product/service details, target audience, conversion goal
Process:
  1. Headline generation (5-10 variants)
  2. Body copy drafting (benefits-focused)
  3. CTA optimization
  4. A/B test variant creation
Output: Landing page copy (HTML-ready) or ad copy variants (JSON)
KPI: Conversion rate delta (before/after), client approval rate
Integration: Feed to website builder or ad-creative for asset generation
```

**OpenClaw Implementation:**
- **Trigger:** Monitor `projects/clients/{client-id}/brief.md` for new entries
- **Process:** Generate copy, store in `projects/clients/{client-id}/copy/`
- **Versioning:** Track variants for A/B testing
- **Delivery:** Auto-commit to client repo or send via email

---

### 3. **social-media-manager**

**Automation Path:**
```
Trigger: New video/image asset in ComfyUI output folder OR scheduled post time
Input: Media file (MP4/PNG/JPG), caption draft, platform targets, hashtags
Process:
  1. Platform optimization (aspect ratio, duration, file size)
  2. Caption + hashtag generation (if not provided)
  3. Thumbnail extraction (for video)
  4. Platform API posting (TikTok/Instagram/Facebook)
  5. Post performance tracking
Output: Posted content with engagement metrics
KPI: Posts per day, engagement rate, follower growth, reach
Integration: Pull from content-production or ComfyUI, push to social APIs
```

**OpenClaw Implementation:**
- **File watcher:** Monitor `~/comfyui-output/` for new video files
- **Auto-caption:** If no caption file present, generate via content-production
- **API posting:** Use platform APIs (TikTok, Instagram Graph API, Facebook)
- **Scheduler:** Cron job 3x/day to check posting queue
- **Analytics:** Store metrics in `memory/social-analytics.json` (daily update)

---

### 4. **ad-creative**

**Automation Path:**
```
Trigger: Paid campaign request OR A/B test cycle
Input: Campaign goal, target audience, budget, platform (Meta/TikTok/Google)
Process:
  1. Ad concept generation (5+ variants)
  2. Copy creation (headline, body, CTA)
  3. Creative brief for visual assets
  4. Asset generation coordination (ComfyUI integration)
  5. Campaign setup checklist
Output: Campaign assets (copy + visuals) + setup instructions
KPI: CTR, CPC, conversion rate, ROAS
Integration: Coordinate with ComfyUI for visual gen, feed to ad platform APIs
```

**OpenClaw Implementation:**
- **Input:** `campaigns/{campaign-id}/brief.md`
- **Output:** `campaigns/{campaign-id}/assets/` (copy variants, visual briefs)
- **ComfyUI trigger:** Auto-generate visuals via ComfyUI workflow
- **Analytics tracking:** Pull campaign metrics via Meta Ads API

---

### 5. **email-sequence**

**Automation Path:**
```
Trigger: New lead captured OR client lifecycle stage change
Input: Lead info (name, company, source), sequence type (nurture/onboard/reactivate)
Process:
  1. Select sequence template based on lead stage
  2. Personalize emails (name, company, pain points)
  3. Schedule drip cadence (Day 0, 3, 7, 14, 30)
  4. Track open/click/reply events
  5. Auto-escalate replies to Carlos
Output: Scheduled email sequence with engagement tracking
KPI: Open rate, reply rate, conversion to consultation booking
Integration: CRM sync (track lead stage), email API (SendGrid/Mailgun)
```

**OpenClaw Implementation:**
- **Trigger:** Webhook from lead capture form → writes to `leads/new/{lead-id}.json`
- **Heartbeat check:** Every 6 hours, scan `leads/` for new entries
- **Sequence execution:** Use `email-sequence` skill to draft emails, schedule via email API
- **Reply monitoring:** Check inbox via `himalaya` skill, flag replies for Carlos
- **Memory:** Store sequence state in `leads/{lead-id}/sequence-state.json`

---

## Lead Generation Workflows

### 6. **cold-email**

**Automation Path:**
```
Trigger: Weekly outreach batch (Monday 9am) OR manual campaign launch
Input: Target company list (CSV), value proposition, personalization data
Process:
  1. Scrape company info (if missing): tech stack, recent news, pain points
  2. Personalize email template per prospect
  3. Validate email addresses
  4. Send batch (rate-limited: 50/day to avoid spam flags)
  5. Track opens, clicks, replies
  6. Auto-follow-up (Day 4, 8 if no reply)
Output: Sent emails + reply tracking + meetings booked
KPI: Response rate, meeting booking rate, deals closed
Integration: CRM for lead tracking, email API for sending, calendar API for booking
```

**OpenClaw Implementation:**
- **Cron:** Every Monday 9am → trigger cold-email workflow
- **Lead list:** Read from `outreach/target-lists/{list-name}.csv`
- **Research:** Use `web_search` + `web_fetch` to gather company intel
- **Personalization:** Feed scraped data to cold-email skill
- **Sending:** Rate-limited via email API (50/day max)
- **Reply tracking:** Inbox monitoring via `himalaya`, auto-tag replies
- **Follow-up:** If no reply after 4 days → send follow-up variant

---

### 7. **revenue-operations**

**Automation Path:**
```
Trigger: Weekly Monday morning (pipeline review) OR monthly close (forecast accuracy)
Input: CRM data (deals, stages, close dates, values), historical forecast data
Process:
  1. Pull pipeline data from CRM API
  2. Calculate coverage ratio (pipeline value / quota)
  3. Identify stalled deals (no activity >14 days)
  4. Calculate forecast accuracy (MAPE — Mean Absolute Percentage Error)
  5. Generate GTM efficiency metrics (CAC, LTV, payback period)
  6. Build dashboard snapshot
Output: Pipeline health report + action items (e.g., "follow up on stalled Deal X")
KPI: Pipeline coverage (>3x quota), forecast accuracy (<15% MAPE), CAC payback (<12mo)
Integration: CRM API (HubSpot/Salesforce), dashboard tool (Notion/Airtable)
```

**OpenClaw Implementation:**
- **Cron:** Every Monday 8am → run pipeline analysis
- **CRM sync:** Fetch deals via API, cache in `revenue/pipeline-{date}.json`
- **Analysis:** Use `revenue-operations` skill to calculate metrics
- **Report:** Generate markdown report in `revenue/reports/weekly-{date}.md`
- **Alerting:** If coverage drops below 2x, notify Carlos immediately
- **Dashboard:** Auto-update Notion database with latest metrics

---

### 8. **customer-success-manager**

**Automation Path:**
```
Trigger: Client milestone (onboarding complete, 30/60/90 days, renewal -30 days)
Input: Client data (contract value, start date, usage metrics, support tickets)
Process:
  1. Calculate health score (usage, engagement, support sentiment)
  2. Identify churn risk factors (low usage, support escalation, payment issues)
  3. Generate retention actions (check-in call, upsell opportunity, renewal prep)
  4. Schedule QBR (Quarterly Business Review) if applicable
  5. Draft personalized outreach message
Output: Health score + recommended actions + scheduled touchpoint
KPI: Retention rate (>90%), NPS, upsell revenue, QBR completion rate
Integration: CRM for client data, calendar for QBR scheduling, email for outreach
```

**OpenClaw Implementation:**
- **Heartbeat:** Daily scan of `clients/{client-id}/contract.json` for milestones
- **Health scoring:** Pull usage data from product analytics, support tickets from CRM
- **Action generation:** Use `customer-success-manager` skill to recommend actions
- **Scheduling:** Auto-create calendar event for QBR, send invite via calendar API
- **Memory:** Track health scores over time in `clients/{client-id}/health-history.json`

---

## Website Development & SEO Workflows

### 9. **ai-seo**

**Automation Path:**
```
Trigger: New website deployed OR monthly SEO audit cycle
Input: Website URL, target keywords, competitor URLs
Process:
  1. Crawl website (sitemap, meta tags, content)
  2. Keyword gap analysis (target vs. current rankings)
  3. On-page optimization recommendations (title tags, headers, alt text)
  4. Content gap analysis (missing topics vs. competitors)
  5. Technical SEO checks (page speed, mobile-friendliness, schema)
Output: SEO audit report + prioritized action items
KPI: Keyword rankings (top 10 positions), organic traffic growth, page speed score
Integration: Google Search Console API, PageSpeed Insights API, content-production for gap fill
```

**OpenClaw Implementation:**
- **Trigger:** After website deploy → add to `seo-audit-queue.json`
- **Crawl:** Use `firecrawl` or browser tool to scrape site
- **Analysis:** Feed data to `ai-seo` skill for recommendations
- **Report:** Generate markdown in `projects/clients/{client-id}/seo-audit-{date}.md`
- **Monthly cycle:** Cron job first Monday of month → re-audit all active client sites
- **Tracking:** Store keyword rankings in `projects/clients/{client-id}/seo-metrics.json`

---

### 10. **programmatic-seo**

**Automation Path:**
```
Trigger: New niche targeting OR content expansion request
Input: Keyword list (CSV), template structure, data source (API/CSV)
Process:
  1. Validate keyword list (search volume, competition)
  2. Generate URL structure (/{category}/{keyword}/)
  3. Create page templates (title, meta, H1, body structure)
  4. Populate templates with data (programmatic content generation)
  5. Generate sitemap and internal linking structure
  6. Bulk page creation (100s-1000s of pages)
Output: Generated pages (HTML/Markdown), sitemap.xml, internal links
KPI: Pages indexed by Google, organic traffic volume, lead capture rate
Integration: Website CMS (WordPress API, static site generator), ai-seo for validation
```

**OpenClaw Implementation:**
- **Input:** `programmatic-seo/projects/{project-name}/keywords.csv`
- **Template:** Define in `programmatic-seo/projects/{project-name}/template.md`
- **Generation:** Use `programmatic-seo` skill to create bulk pages
- **Output:** `programmatic-seo/projects/{project-name}/output/` (HTML files)
- **Deployment:** Auto-commit to website repo, trigger build pipeline
- **Indexing:** Submit sitemap to Google Search Console API

---

## Hospice Compliance Workflows

### 11. **quality-manager-qms-iso13485**

**Automation Path:**
```
Trigger: Compliance audit scheduled OR incident reported OR policy review cycle
Input: Audit checklist, incident details, current QMS documentation
Process:
  1. Review QMS documentation against ISO 13485 requirements
  2. Identify gaps or non-conformances
  3. Generate CAPA (Corrective and Preventive Action) plan
  4. Schedule follow-up verification
  5. Update compliance tracking dashboard
Output: Audit report, CAPA plan, compliance status update
KPI: Audit pass rate, time to resolution, compliance violations (target: 0)
Integration: Document management system, compliance tracker (Airtable/Notion)
```

**OpenClaw Implementation:**
- **Trigger:** Cron monthly (audit schedule) OR incident webhook
- **Input:** Read from `hospice-compliance/qms/audit-schedule.json`
- **Process:** Use `quality-manager-qms-iso13485` skill to generate audit checklist
- **CAPA:** If gaps found → generate action plan, assign owner, set deadline
- **Tracking:** Store in `hospice-compliance/qms/capa/{capa-id}.json`
- **Reminder:** 7 days before CAPA deadline → notify responsible party

---

### 12. **regulatory-affairs-head**

**Automation Path:**
```
Trigger: Regulatory update alert OR submission deadline OR compliance review
Input: Regulation change notice, current compliance status, submission requirements
Process:
  1. Analyze regulation change impact (FDA, CMS, state hospice regs)
  2. Gap analysis (current practices vs. new requirements)
  3. Generate compliance checklist and timeline
  4. Draft submission documents (if applicable)
  5. Coordinate with quality-manager for QMS updates
Output: Compliance checklist, submission drafts, timeline, action plan
KPI: Submission approval rate, regulatory violations, compliance timeline adherence
Integration: Regulatory monitoring service (RSS/API), document management, quality-manager
```

**OpenClaw Implementation:**
- **Monitoring:** RSS feed or API for FDA/CMS updates → `hospice-compliance/reg-updates/`
- **Analysis:** When new update detected → use `regulatory-affairs-head` to assess impact
- **Checklist:** Generate in `hospice-compliance/checklists/{regulation-id}.md`
- **Collaboration:** Notify `quality-manager-qms-iso13485` if QMS update needed
- **Deadline tracking:** Store submission deadlines in calendar, alert 30/14/7 days before

---

## Cross-Skill Integration Patterns

### Pattern 1: Content → Distribution
```
content-production → social-media-manager → engagement tracking
                  ↘ email-sequence → lead nurture
                  ↘ programmatic-seo → organic traffic
```

### Pattern 2: Lead → Conversion
```
cold-email → email-sequence → revenue-operations (pipeline tracking)
          ↘ customer-success-manager (post-sale retention)
```

### Pattern 3: Website → Growth
```
copywriting → ai-seo → programmatic-seo → organic lead capture
           ↘ ad-creative → paid campaigns → landing page testing
```

### Pattern 4: Compliance Coordination
```
regulatory-affairs-head → quality-manager-qms-iso13485 → CAPA workflow
                       ↘ policy update → document revision
```

---

## Automation Stack Summary

| Workflow | Primary Skills | Trigger Type | Frequency | Output Destination |
|----------|---------------|--------------|-----------|-------------------|
| Content Production | content-production, social-media-manager | Cron + File watcher | 3x/week | `content-output/`, social APIs |
| Lead Nurture | email-sequence, customer-success-manager | Webhook + Heartbeat | Real-time + Daily | Email API, CRM |
| Outreach | cold-email | Cron | Weekly | Email API |
| Revenue Tracking | revenue-operations | Cron | Weekly/Monthly | `revenue/reports/`, Notion |
| SEO Optimization | ai-seo, programmatic-seo | Deploy trigger + Cron | Ad-hoc + Monthly | Client repos, Search Console |
| Compliance | quality-manager, regulatory-affairs-head | Cron + RSS | Monthly + Real-time | `hospice-compliance/` |

---

**Status:** Automation mapping complete  
**Next:** Implementation script generation
