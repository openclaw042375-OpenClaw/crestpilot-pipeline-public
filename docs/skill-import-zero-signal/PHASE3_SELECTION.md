# Phase 3 Selection - Zero Signal News Skills

**Date:** 2026-03-08  
**Selection Criteria:** Research, editorial, publishing, distribution for tech news pipeline  
**Target:** 10-12 skills, minimal overlap, maximum workflow coverage

## Final Selected Skills (12 total)

### Tier 1: Core Editorial (4 skills)
Essential for Zero Signal content creation and research.

1. **content-strategy** (`marketing-skill/content-strategy`)
   - **Purpose:** Topic planning, editorial calendar, content clustering
   - **Zero Signal Use:** Plan weekly/monthly tech news coverage, identify trending topics
   - **Key Features:** Topic research, content pillars, searchable/shareable balance

2. **content-production** (`marketing-skill/content-production`)
   - **Purpose:** Content creation workflow, brand voice, SEO integration
   - **Zero Signal Use:** Write articles, manage editorial pipeline, maintain consistency
   - **Key Features:** Full production pipeline, voice analyzer, SEO optimizer scripts

3. **copywriting** (`marketing-skill/copywriting`)
   - **Purpose:** High-quality writing, headlines, CTAs, persuasive content
   - **Zero Signal Use:** Craft compelling headlines, newsletter intro copy, article hooks
   - **Key Features:** Platform-specific formatting, conversion optimization

4. **seo-audit** (`marketing-skill/seo-audit`)
   - **Purpose:** SEO diagnostics, on-page optimization, technical SEO
   - **Zero Signal Use:** Ensure articles rank for target keywords, optimize existing content
   - **Key Features:** Technical audit, content optimization, actionable recommendations

### Tier 2: Distribution & Reach (3 skills)
Publishing and amplifying Zero Signal content.

5. **social-content** (`marketing-skill/social-content`)
   - **Purpose:** Social media posts, threads, platform-specific content
   - **Zero Signal Use:** Distribute articles via X/Twitter, LinkedIn, build audience
   - **Key Features:** Multi-platform support, engagement strategies, content calendar

6. **ai-seo** (`marketing-skill/ai-seo`)
   - **Purpose:** AI-powered SEO optimization, keyword research
   - **Zero Signal Use:** Identify emerging tech keywords, optimize for AI-driven search
   - **Key Features:** Advanced SEO automation, content gap analysis

7. **social-media-manager** (`marketing-skill/social-media-manager`)
   - **Purpose:** Schedule, analyze, manage social accounts
   - **Zero Signal Use:** Automate posting schedule, track engagement metrics
   - **Key Features:** Multi-account management, analytics integration

### Tier 3: Workflow & Automation (3 skills)
Process efficiency and documentation.

8. **changelog-generator** (`engineering/changelog-generator`)
   - **Purpose:** Generate structured release notes from commits
   - **Zero Signal Use:** Create "What's New in Tech" digest, summarize updates
   - **Key Features:** Conventional commits parser, semantic versioning support

9. **runbook-generator** (`engineering/runbook-generator`)
   - **Purpose:** Create process documentation and operational runbooks
   - **Zero Signal Use:** Document editorial workflow, publishing checklists
   - **Key Features:** Step-by-step procedures, troubleshooting guides

10. **competitive-teardown** (`product-team/competitive-teardown`)
    - **Purpose:** Analyze competitor strategies and positioning
    - **Zero Signal Use:** Research other tech news sources, identify content gaps
    - **Key Features:** Systematic competitive analysis, market positioning

### Tier 4: Business Intelligence (2 skills)
Growth and customer insights.

11. **customer-success-manager** (`business-growth/customer-success-manager`)
    - **Purpose:** Reader/subscriber engagement and retention strategies
    - **Zero Signal Use:** Build reader relationships, improve newsletter retention
    - **Key Features:** Engagement playbooks, churn prevention

12. **revenue-operations** (`business-growth/revenue-operations`)
    - **Purpose:** Revenue tracking, funnel optimization, growth metrics
    - **Zero Signal Use:** Monitor subscriber growth, optimize conversion funnels
    - **Key Features:** Pipeline management, growth analytics

## Skills Explicitly Excluded

| Skill | Reason |
|-------|--------|
| content-creator | DEPRECATED - redirects to content-production |
| analytics-tracking | Defer to later phase (metrics infrastructure not ready) |
| codebase-onboarding | Not relevant to editorial workflow |
| product-strategist | Product-focused, not news/content focused |
| landing-page-generator | Not needed for newsletter/blog format |

## Selection Validation

- ✅ Research coverage: competitive-teardown, seo-audit, ai-seo
- ✅ Editorial workflow: content-strategy, content-production, copywriting
- ✅ Distribution: social-content, social-media-manager
- ✅ Optimization: seo-audit, ai-seo
- ✅ Process documentation: runbook-generator, changelog-generator
- ✅ Business intelligence: customer-success-manager, revenue-operations
- ✅ Total: 12 skills (within 10-12 target)
- ✅ Zero overlap detected

## Next Steps
1. Generate AUTOMATION_MAP.md mapping skills to Zero Signal workflow
2. Create import script with these 12 paths
3. Validate SKILL.md exists in each selected path
