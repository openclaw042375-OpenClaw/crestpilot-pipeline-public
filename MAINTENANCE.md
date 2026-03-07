# MAINTENANCE.md — Nightly Consolidation + Index Refresh (v3)

## Schedule
- **Default:** 02:00 AM ET (America/New_York)
- Runs as a cron job via OpenClaw: `openclaw cron create --name "Memory Consolidation" --cron "0 2 * * *" --command "bash /home/node/.openclaw/workspace/maintenance/consolidate.sh"`
- Can also be triggered manually: "run consolidation"

## Pre-Flight
Before consolidation, verify:
- [ ] `memory/` directory exists
- [ ] Today's daily log exists (`memory/YYYY-MM-DD.md`)
- [ ] `MEMORY.md` and `PROJECTS.md` are readable
- [ ] Enough disk space for backups

If any check fails, log the failure and skip consolidation (don't half-run it).

## Steps (in order)

### 1. Snapshot
- Copy current memory files to `memory/_backups/YYYY-MM-DD/`
- Include: `MEMORY.md`, `PROJECTS.md`, today's daily log
- Retention: keep last 14 days of backups, auto-prune older ones

### 2. Parse Daily Log
- Read today's `memory/YYYY-MM-DD.md`
- Extract:
  - Items marked `promote: true` (check `target` field for destination)
  - Decisions (from `## Decisions` section)
  - Open loops (from `## Open Loops` section)
  - Any blockers or status changes relevant to PROJECTS.md

### 3. Dedupe & Merge
For each extracted item:
- Check if it already exists in the target file (by ID or semantic match per SCHEMA.md rules)
- If **new**: assign next available ID, insert as `active` fact
- If **update to existing**: update `updated` date, merge tags, adjust confidence if warranted
- If **contradicts existing**: mark old as `stale`, insert new as `active`, add `related` cross-reference, flag in report

Route to correct destination:
- Stable preferences, patterns, environment facts → `MEMORY.md`
- Project status, milestones, blockers → `PROJECTS.md`
- When in doubt → leave in daily log, flag for manual review

### 4. Lifecycle Maintenance
- Scan `MEMORY.md` for facts not referenced in 30+ days → flag as candidates for `stale`
- Scan `PROJECTS.md` for projects not touched in 14+ days → flag for review
- Scan open loops for missing: owner, next action, or due/review date → flag in report
- **Do NOT auto-transition to stale without flagging first** — let the nightly report surface these

### 5. Quality Checks
- **Contradictions:** Any two `active` facts with conflicting `what` statements
- **Orphaned references:** `related` IDs that point to non-existent facts
- **Missing fields:** Facts without required fields per SCHEMA.md
- **Low-confidence items:** Surface for confirmation (batch these — don't spam Carlos)
- **Stale open loops:** Due date passed with no update

### 6. Rebuild Index
- Scan: `MEMORY.md`, `PROJECTS.md`, `memory/*.md` (last 30 days), any `docs/` files
- Build/update index under `memory/_index/`
- Index should support: keyword search, recency sort, confidence/status filtering
- **Exclude secrets** from index outputs

### 7. Write Nightly Report
Output to `memory/_reports/YYYY-MM-DD.md`:

```markdown
# Nightly Consolidation Report — YYYY-MM-DD

## Changes
- **Added:** (list new facts with IDs)
- **Updated:** (list modified facts with IDs)
- **Merged:** (list deduplicated items)
- **Stale flagged:** (list items flagged for review)

## Quality Issues
- **Contradictions:** (if any)
- **Missing fields:** (if any)
- **Stale open loops:** (if any)

## Project Status Snapshot
- P1: (one-line status)
- P2: (one-line status)
- P3: (one-line status)
- P4: (one-line status)

## Next ID Counters
pref-XXX | env-XXX | dec-XXX | ppl-XXX | loop-XXX | proj-XXX
```

## Error Handling
- If consolidation fails mid-run: restore from snapshot, log the error, retry once
- If retry fails: leave everything as-is, write error to `memory/_reports/YYYY-MM-DD-ERROR.md`, flag for Carlos
- Never leave memory in a half-merged state

## Manual Triggers
- "Run consolidation" → execute full cycle now
- "Rebuild index" → step 6 only
- "Memory health check" → steps 4-5 only, output to report

## Cron Job Creation

To set up the 2 AM consolidation cron job:

```bash
# Create the consolidation script first (if it doesn't exist)
mkdir -p /home/node/.openclaw/workspace/maintenance/

# Then create the cron job
openclaw cron create \
  --name "Memory Consolidation" \
  --cron "0 2 * * *" \
  --timezone "America/New_York" \
  --command "bash /home/node/.openclaw/workspace/maintenance/consolidate.sh"
```

The cron expression `0 2 * * *` means:
- Minute: 0
- Hour: 2 (2 AM)
- Day of month: * (every day)
- Month: * (every month)
- Day of week: * (every day of week)

Timezone is set to America/New_York (Eastern) to match Carlos's location.
