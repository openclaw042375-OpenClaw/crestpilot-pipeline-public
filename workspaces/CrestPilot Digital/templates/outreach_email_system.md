# CrestPilot Digital Outreach Email System

## Purpose

This document defines the official outreach email framework for CrestPilot Digital.

OpenClaw must use this file as the source of truth for:
- outbound cold email draft generation
- follow-up sequence generation
- niche-specific wording adaptation
- preview link insertion
- draft persistence rules
- approval workflow behavior

This system is designed to work across multiple industries, not just roofing.

Supported example industries include:
- roofers
- restaurants
- dentists
- med spas
- salons
- contractors
- cleaners
- chiropractors
- attorneys
- home service businesses
- other local businesses with weak or missing websites

---

## Core Rules

1. All outbound emails start in **draft-only mode**.
2. No live send is allowed unless the system is explicitly moved into an approved send mode.
3. Do not hardcode industry language into the base templates.
4. All emails must use grounded observations derived from actual lead data, website analysis, or business profile analysis.
5. Every draft must include a preview link if one exists.
6. Email tone must remain professional, concise, and credible.
7. Avoid exaggerated claims, spammy language, or fake urgency.
8. Do not promise results that cannot be justified.
9. Personalization must be based on actual observations, not invented details.
10. Every generated draft must be persisted in PostgreSQL with campaign and lead identifiers.

---

## System Objective

The goal of the outreach system is to:
- get the prospect to view the preview
- make the outreach feel relevant and specific
- position CrestPilot Digital as thoughtful and competent
- encourage a low-friction reply
- create a repeatable and measurable outreach engine

The goal is **not** to sound flashy.
The goal is to create enough trust and relevance for the prospect to respond.

---

## Universal 5-Email Sequence

These are the official base templates.

### Email 1: Initial Outreach

**Subject:** Quick website idea for {{business_name}}

Hi {{contact_name}},

I was taking a look at {{business_name}} and noticed a few areas where the website could likely do a better job turning visitors into {{conversion_goal}}.

A couple of things stood out:
- {{observation_1}}
- {{observation_2}}

I put together a quick preview concept showing how the site could look with a cleaner layout, stronger trust sections, and a more direct path for customers to take action.

Preview: {{preview_link}}

The goal is not just to make it look better. It is to help convert more local traffic into real business.

If you want, I can also send a short breakdown of the highest-impact changes I would make first.

Carlos 
CrestPilot Digital 
{{sender_email}} 
{{sender_phone}}

---

### Email 2: Follow-Up

**Subject:** Following up on the {{business_name}} preview

Hi {{contact_name}},

Following up in case you did not get a chance to review the website concept I put together for {{business_name}}.

Preview: {{preview_link}}

One thing I wanted to add: small website issues often mean missed opportunities like:
- fewer {{conversion_goal}}
- weaker trust compared to competitors
- lower visibility in local search

From what I saw, {{business_name}} already has a real opportunity to improve in those areas.

If helpful, I can send a short audit summary with the top fixes I would prioritize first.

Carlos 
CrestPilot Digital 
{{sender_email}} 
{{sender_phone}}

---

### Email 3: Mini Audit

**Subject:** 3 quick improvements I would make for {{business_name}}

Hi {{contact_name}},

I took another look at {{business_name}} and wanted to keep this simple.

If I were improving the website first, I would focus on these 3 areas:

1. {{improvement_1}} 
2. {{improvement_2}} 
3. {{improvement_3}}

I also created a preview concept here so you can see the direction visually:

{{preview_link}}

The main idea is to make the site stronger at building trust and guiding customers to take action.

Let me know if you want the full audit or want me to map out what a finished version would include.

Carlos 
CrestPilot Digital 
{{sender_email}} 
{{sender_phone}}

---

### Email 4: Soft Consultative Touch

**Subject:** Worth a look for {{business_name}}

Hi {{contact_name}},

I know you are probably busy, so I will keep this short.

I put together a quick website concept for {{business_name}} after noticing that the current online presence may not be capturing as much business as it could.

You can view it here:
{{preview_link}}

This was built to show what a more modern, conversion-focused website could look like with:
- clearer service or offer positioning
- stronger trust and review placement
- better lead or booking flow

No pressure at all. I just thought it might be useful to see what is possible.

If it is relevant, I can send over a short action plan next.

Carlos 
CrestPilot Digital 
{{sender_email}} 
{{sender_phone}}

---

### Email 5: Close the Loop

**Subject:** Closing the loop on the {{business_name}} website preview

Hi {{contact_name}},

I wanted to close the loop on the website preview I created for {{business_name}}:

{{preview_link}}

I reached out because there looks to be a real opportunity to improve how the site presents the business and converts local visitors into {{conversion_goal}}.

If updating the site is not a priority right now, no problem at all.

If it is something you are considering, reply with "audit" and I will send over a short summary of the most important improvements I would recommend first.

Carlos 
CrestPilot Digital 
{{sender_email}} 
{{sender_phone}}

---

## Required Dynamic Fields

The outreach generator must support these fields.

### Identity and contact fields
- `business_name`
- `contact_name`
- `sender_email`
- `sender_phone`
- `industry`
- `campaign_key`
- `lead_id`

### Website and preview fields
- `current_website_url`
- `preview_link`
- `preview_status`

### Observational fields
- `observation_1`
- `observation_2`
- `improvement_1`
- `improvement_2`
- `improvement_3`

### Business logic fields
- `conversion_goal`
- `trust_signal_type`
- `offer_language`
- `personalization_confidence`
- `lead_score`

### Workflow fields
- `email_variant`
- `draft_status`
- `approval_status`
- `sequence_step`
- `sequence_status`
- `created_at`
- `updated_at`

---

## Industry Adaptation Rules

The templates above are universal.
OpenClaw must adapt wording based on business type.

### General adaptation model
For every lead, determine:
1. primary conversion goal
2. likely trust signals
3. common website friction points
4. tone appropriateness
5. whether the prospect is more likely to value calls, bookings, reservations, forms, or quote requests

### Example conversion goals by industry
- Roofers: `calls and estimate requests`
- Restaurants: `reservations, online orders, and calls`
- Dentists: `appointment requests and calls`
- Med spas: `consultation bookings and appointment requests`
- Contractors: `quote requests and calls`
- Attorneys: `consultation requests and phone calls`
- Cleaners: `quote requests and bookings`
- Salons: `appointments and bookings`
- Chiropractors: `appointment requests and calls`
- Gyms: `trial signups and membership inquiries`

### Example trust signals by industry
- Roofers: reviews, project photos, licensed/insured messaging, service area clarity
- Restaurants: food photos, menu clarity, reviews, hours, location, ordering options
- Dentists: reviews, insurance/payment info, doctor bios, service clarity
- Med spas: visual quality, testimonials, treatment pages, premium branding
- Contractors: gallery, certifications, service area pages, trust badges
- Attorneys: case credibility, practice area clarity, reviews, consultation clarity

### Example observation generation logic
Observations must come from real findings such as:
- outdated visual design
- weak CTA placement
- broken or weak mobile layout
- unclear service categories
- missing trust signals
- missing booking/order/request path
- weak location/service-area targeting
- thin content on core service pages
- limited differentiation from competitors

Do not generate vague filler like:
- "your website could be better"
- "I saw some opportunities"

Instead generate grounded language such as:
- "the site does not make the next step especially clear for someone ready to call or request service"
- "trust elements like reviews and proof of work are not as visible as they could be"
- "the site appears visually dated compared with what customers often expect today"
- "important actions like booking, ordering, or requesting a quote are not prominent enough"

---

## Tone Rules

All drafts must follow these tone rules:
- professional
- direct
- concise
- useful
- not overly salesy
- not aggressive
- not manipulative
- no fake scarcity
- no gimmicky AI language

Avoid phrases like:
- "skyrocket your business"
- "game changer"
- "act now"
- "don't miss out"
- "I guarantee"

Prefer phrases like:
- "I noticed"
- "I put together"
- "there looks to be an opportunity"
- "if helpful"
- "if useful"
- "I can send a short breakdown"

---

## Preview Link Rules

1. If a valid preview exists, include it in every email.
2. If a preview does not yet exist, hold draft generation or mark the email as incomplete.
3. Do not invent a preview link.
4. If preview generation failed, flag the record for QA before drafting.

---

## Approval Rules

All outreach remains in **draft-only mode** unless explicitly changed.

### Required states
- `draft_created`
- `awaiting_review`
- `approved_to_send`
- `rejected`
- `sent`
- `responded`

### Required behavior
- generate draft
- persist draft to PostgreSQL
- assign `awaiting_review`
- do not send until approved
- log approval or rejection decision
- prevent duplicate drafts for the same lead and campaign unless versioning is intentional

---

## Persistence Rules

Every generated draft must be stored in PostgreSQL.

Minimum required persistence data:
- `lead_id`
- `campaign_key`
- `email_variant`
- `subject`
- `body`
- `preview_link`
- `approval_status`
- `draft_status`
- `sequence_step`
- `created_at`
- `updated_at`

### Dedupe rules
- only one active draft per `lead_id + campaign_key + email_variant`
- if regenerated, either update the draft or create a versioned replacement
- never create uncontrolled duplicate drafts

---

## Generation Logic

For each qualified lead, the system should do the following:

1. read lead record from PostgreSQL
2. confirm business category and campaign context
3. confirm preview exists and is live
4. analyze website and business profile observations
5. select appropriate `conversion_goal`
6. generate two grounded observations
7. generate three prioritized improvements
8. choose email variant based on sequence step
9. render template with variables
10. store draft in PostgreSQL
11. mark draft as `awaiting_review`
12. report success or failure to the workflow log

---

## Example JSON Input Schema

```json
{
 "lead_id": "uuid",
 "campaign_key": "restaurants-canton-ga-batch1",
 "business_name": "Example Business",
 "contact_name": "Alex",
 "industry": "restaurant",
 "current_website_url": "https://example.com",
 "preview_link": "https://preview.example.com/lead/123",
 "preview_status": "live",
 "observation_1": "the menu and ordering path are not especially easy to find on mobile",
 "observation_2": "reviews and visual trust elements are not as prominent as they could be",
 "improvement_1": "make ordering and reservation actions much easier to find",
 "improvement_2": "surface customer reviews and visuals higher on the page",
 "improvement_3": "improve page structure for mobile visitors and local search clarity",
 "conversion_goal": "reservations, online orders, and calls",
 "trust_signal_type": "reviews, photos, and location clarity",
 "offer_language": "modern, conversion-focused website",
 "personalization_confidence": 0.88,
 "lead_score": 27,
 "email_variant": "initial_outreach",
 "draft_status": "draft_created",
 "approval_status": "awaiting_review",
 "sequence_step": 1,
 "sequence_status": "pending"
}
```

---

## Implementation Expectations for OpenClaw

OpenClaw must:
1. treat this document as the official outreach template system
2. wire the generator to structured lead fields, not ad hoc text
3. keep the templates reusable across industries
4. support future expansion into auto-send mode without changing the draft architecture
5. preserve PostgreSQL as the source of truth
6. log errors for missing previews, missing observations, or failed persistence
7. report back with:
 - template structure in use
 - fields mapped
 - niche adaptation logic implemented
 - where drafts are stored
 - any blockers preventing end-to-end draft generation

---

## Current Mode

Current operating mode is:
- **Draft-only enforced**
- **Human review required before send**
- **PostgreSQL is the source of truth**
- **OpenClaw must not auto-send emails unless explicitly authorized**
