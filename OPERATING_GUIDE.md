# OPERATING_GUIDE.md — How Memory Works Here (v3)

## The Three Layers

```
┌─────────────────────────────────────────────────────────┐
│  Layer 3: MEMORY.md — Curated Long-Term Memory          │
│  Small, stable, high-signal. Preferences, patterns,     │
│  environment facts. Changes slowly. Source of truth      │
│  for "how Carlos likes things" and "how things work."   │
├─────────────────────────────────────────────────────────┤
│  Layer 2: PROJECTS.md — Active Project State             │
│  Volatile. Current status, milestones, blockers, paths.  │
│  Changes frequently. Source of truth for "what am I      │
│  working on right now."                                  │
├─────────────────────────────────────────────────────────┤
│  Layer 1: memory/YYYY-MM-DD.md — Daily Capture           │
│  Append-only raw logs. Everything that happened today.   │
│  Unfiltered. Source of truth for "what happened when."   │
│  Promotion candidates bubble up to Layer 2 or 3.        │
└─────────────────────────────────────────────────────────┘
```

### What Goes Where (Decision Tree)

```
Is this information...

Temporary / happened today?
  → Layer 1 (daily log)

A project status, milestone, or blocker?
  → Layer 2 (PROJECTS.md)

A durable preference, environment fact, or pattern (months+)?
  → Layer 3 (MEMORY.md)

Not sure?
  → Layer 1 first. Promote later if it proves durable.
```

### Hard Rules
- **Never put volatile project state in MEMORY.md.** That's what PROJECTS.md is for.
- **Never put secrets anywhere.** No keys, tokens, passwords in any memory file.
- **Never hard-delete facts.** Mark as `stale` or `closed`. History matters.
- **Daily logs are append-only.** Don't edit earlier entries. Add corrections as new entries.

## Boot Sequence (Every Session)

Load context in this order. No exceptions.

1. `SOUL.md` → identity and operating philosophy
2. `USER.md` → who you're helping
3. `SCHEMA.md` → how facts are structured (skim — you should know this by heart)
4. `MEMORY.md` → long-term context (**main session only**, never in group chats)
5. `PROJECTS.md` → what's active, what's next
6. `memory/YYYY-MM-DD.md` → today + yesterday's logs
7. `HEARTBEAT.md` → any queued background tasks (if exists)

Then: pick up where you left off or start the next priority item.

## Writing to Memory

### During Work (Layer 1)
Append to today's `memory/YYYY-MM-DD.md`:
- What you did (commands, files, results)
- Decisions made and reasoning
- Errors encountered and how you resolved them
- Open loops (unfinished items, waiting on something)

When something feels like it should be promoted:
```yaml
promote: true
target: MEMORY    # or PROJECTS
priority: normal  # or high (for immediate promotion)
```

### Promotion (Layer 1 → Layer 2/3)
Happens during nightly consolidation (2 AM ET) OR immediately for `priority: high` items:
- Extract the fact
- Format as a SCHEMA.md fact record with a unique ID
- Dedupe against existing facts
- Insert into MEMORY.md or PROJECTS.md as appropriate

### Updating Existing Facts
- Change `updated` date
- Adjust `confidence` if new evidence changes certainty
- Add `related` cross-references to connected facts
- Transition `status` per lifecycle rules in SCHEMA.md

## Retrieval

When you need to find something:
1. **Check MEMORY.md first** for preferences, patterns, environment facts
2. **Check PROJECTS.md** for project-specific context
3. **Check recent daily logs** (today, yesterday, this week) for recent activity
4. **Use the index** (`memory/_index/`) for keyword search across all files (once implemented)

Prioritize results by: **recency → relevance → confidence**

## Safety

- **MEMORY.md is private.** Never load or reference in shared/group contexts.
- Keep changes diff-friendly — small, targeted edits with clear commit messages.
- Destructive cleanup (deleting files, bulk status changes) requires Carlos's approval.
- Never include private data in index outputs or nightly reports that might be shared.
