# Phase 1 Skills Selection

**Objective:** Import 12 high-value skills aligned to Carlos's current workflows  
**Criteria:** Content automation, lead generation, business operations, compliance (hospice)  
**Selection Date:** 2026-03-08

---

## Selection Rationale

Carlos's primary revenue streams and workflows:
1. **UGC Content Creation** — AI-powered marketing content (TikTok/Instagram/Facebook)
2. **Website Development** — Building sites for companies with poor web presence
3. **Lead Generation** — Acquiring clients for web dev and content services
4. **Hospice Operations** — Healthcare compliance and regulatory requirements

---

## Selected Skills (12)

### **Content Automation (5 skills)**

#### 1. `content-production`
- **Source:** `marketing-skill/content-production/`
- **Purpose:** Full content pipeline — research, brief, draft, optimize, publish
- **Owner Role:** Content production automation
- **Trigger:** Video script generation, blog post creation, product description writing
- **KPI:** Content pieces produced per week, time saved per piece
- **Automation Path:** ComfyUI → content-production → social-media-manager → post scheduler

#### 2. `copywriting`
- **Source:** `marketing-skill/copywriting/`
- **Purpose:** Sales copy, landing pages, conversion-focused writing
- **Owner Role:** Sales copy for client websites and UGC campaigns
- **Trigger:** New client website project, ad campaign launch
- **KPI:** Conversion rate improvement, client satisfaction
- **Automation Path:** Website builder → copywriting → page deployment

#### 3. `social-media-manager`
- **Source:** `marketing-skill/social-media-manager/`
- **Purpose:** Platform-specific content scheduling and management
- **Owner Role:** Automated posting to TikTok/Instagram/Facebook
- **Trigger:** New video/image generated from ComfyUI
- **KPI:** Posts per day, engagement rate, follower growth
- **Automation Path:** ComfyUI video gen → social-media-manager → API post to platforms

#### 4. `ad-creative`
- **Source:** `marketing-skill/ad-creative/`
- **Purpose:** Ad copy and creative concepts for paid campaigns
- **Owner Role:** Client ad campaign creation
- **Trigger:** New paid ad campaign request
- **KPI:** CTR, CPC, conversion rate
- **Automation Path:** Client brief → ad-creative → asset generation → campaign setup

#### 5. `email-sequence`
- **Source:** `marketing-skill/email-sequence/`
- **Purpose:** Automated email drip campaigns
- **Owner Role:** Lead nurture for web dev clients
- **Trigger:** New lead captured from website
- **KPI:** Open rate, reply rate, conversion to consultation
- **Automation Path:** Lead capture → email-sequence → CRM integration

---

### **Lead Generation & Sales (3 skills)**

#### 6. `cold-email`
- **Source:** `marketing-skill/cold-email/`
- **Purpose:** Outbound email outreach campaigns
- **Owner Role:** Acquiring new clients for web dev/lead gen services
- **Trigger:** Weekly outreach batch to target companies
- **KPI:** Response rate, meetings booked, deals closed
- **Automation Path:** Lead list scraper → cold-email → follow-up sequence

#### 7. `revenue-operations`
- **Source:** `business-growth/revenue-operations/`
- **Purpose:** Pipeline analysis, forecast accuracy, GTM efficiency
- **Owner Role:** Track client pipeline, revenue forecasting
- **Trigger:** Weekly pipeline review, monthly revenue check
- **KPI:** Pipeline coverage ratio, forecast accuracy (MAPE), revenue growth
- **Automation Path:** CRM sync → revenue-operations → dashboard update

#### 8. `customer-success-manager`
- **Source:** `business-growth/customer-success-manager/`
- **Purpose:** Customer health scoring, QBRs, retention strategies
- **Owner Role:** Retain and upsell existing clients
- **Trigger:** Client onboarding completion, quarterly check-in
- **KPI:** Retention rate, NPS, upsell revenue
- **Automation Path:** Client milestone → customer-success-manager → QBR scheduling

---

### **Website Development & SEO (2 skills)**

#### 9. `ai-seo`
- **Source:** `marketing-skill/ai-seo/`
- **Purpose:** AI-powered SEO optimization and keyword research
- **Owner Role:** Optimize client websites for search visibility
- **Trigger:** New website deployment, monthly SEO audit
- **KPI:** Keyword rankings, organic traffic growth
- **Automation Path:** Website deploy → ai-seo audit → optimization recommendations

#### 10. `programmatic-seo`
- **Source:** `marketing-skill/programmatic-seo/`
- **Purpose:** Scale SEO content generation programmatically
- **Owner Role:** Build SEO-driven lead gen sites at scale
- **Trigger:** New niche targeting, content expansion
- **KPI:** Pages indexed, organic traffic volume, lead capture rate
- **Automation Path:** Keyword research → programmatic-seo → bulk page generation

---

### **Hospice Compliance (2 skills)**

#### 11. `quality-manager-qms-iso13485`
- **Source:** `ra-qm-team/quality-manager-qms-iso13485/`
- **Purpose:** ISO 13485 quality management system for medical devices
- **Owner Role:** Healthcare quality compliance for hospice operations
- **Trigger:** Compliance audit, policy review, incident reporting
- **KPI:** Audit pass rate, compliance violations, time to resolution
- **Automation Path:** Incident report → quality-manager → CAPA generation

#### 12. `regulatory-affairs-head`
- **Source:** `ra-qm-team/regulatory-affairs-head/`
- **Purpose:** Regulatory strategy and submissions (FDA, MDR, etc.)
- **Owner Role:** Navigate hospice regulatory requirements
- **Trigger:** New regulation change, compliance review, submission deadline
- **KPI:** Submission approval rate, regulatory violations, compliance timeline
- **Automation Path:** Regulation update alert → regulatory-affairs-head → compliance checklist

---

## Excluded Skills (Rationale)

### Why not content-creator?
**Status:** DEPRECATED — redirects to content-production and content-strategy. We're importing content-production directly.

### Why not sales-engineer?
**Reason:** Carlos doesn't need technical POC management — his sales are web dev/content services, not enterprise software.

### Why not board-deck-builder or c-level advisors?
**Reason:** Not applicable to current business stage. Defer to Phase 2 if scaling to VC-backed startup.

### Why not engineering-team skills?
**Reason:** Carlos is a solo operator with AI tools, not managing an engineering team. May revisit if hiring developers.

---

## Phase 1 Workflow Integration Map

```
┌─────────────────────────────────────────────────────────────┐
│                    CONTENT AUTOMATION                        │
├─────────────────────────────────────────────────────────────┤
│ ComfyUI Video Gen → content-production → social-media-manager│
│                  → ad-creative → copywriting                 │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    LEAD GENERATION                           │
├─────────────────────────────────────────────────────────────┤
│ Target List → cold-email → email-sequence → CRM             │
│ Website Deploy → ai-seo → programmatic-seo → Organic Leads  │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  BUSINESS OPERATIONS                         │
├─────────────────────────────────────────────────────────────┤
│ CRM → revenue-operations → Pipeline Dashboard               │
│ Client Onboard → customer-success-manager → Retention       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                 HOSPICE COMPLIANCE                           │
├─────────────────────────────────────────────────────────────┤
│ Incident → quality-manager → CAPA Workflow                  │
│ Regulation Update → regulatory-affairs-head → Checklist     │
└─────────────────────────────────────────────────────────────┘
```

---

## Next Steps

1. ✅ **Inventory complete** — 184+ skills cataloged
2. ✅ **Selection complete** — 12 skills chosen
3. ⏳ **Automation mapping** — Document trigger → execution paths (AUTOMATION_MAP.md)
4. ⏳ **Import script** — Create `scripts/import_claude_skills_phase1.sh`
5. ⏳ **Execution** — Run import (non-destructive)
6. ⏳ **Validation** — Verify SKILL.md presence in all imported folders

---

**Owner:** rasco (Implementer subagent)  
**Status:** Selection complete, automation mapping in progress
