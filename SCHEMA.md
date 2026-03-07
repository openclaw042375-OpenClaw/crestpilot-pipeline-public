# SCHEMA.md — Workspace Memory Fact Model (v3)

This workspace uses markdown-first memory with a structured fact format for reliable promotion, dedupe, retrieval, and cross-referencing.

## Fact Record (YAML block)

Every promoted fact is a small, self-contained record:

```yaml
id: "pref-001"                    # unique stable ID (category prefix + incrementing number)
what: "Carlos prefers Plan → Execute → Results → Next."
category: Preferences
source: "chat"
source_ref: "2026-02-23 / main session"
date: "2026-02-23"
updated: "2026-02-23"            # last modified date
confidence: high                  # high | medium | low
status: active                    # active | stale | closed
tags: ["formatting", "workflow"]
related: []                       # list of related fact IDs for cross-reference
```

### ID Convention
Format: `{category_prefix}-{number}`
- `pref-` → Preferences
- `ppl-` → People
- `proj-` → Projects
- `dec-` → Decisions
- `env-` → Resources/Environment
- `loop-` → Open Loops

IDs are **permanent**. Never reuse an ID, even after closing a fact. This ensures daily logs, reports, and cross-references remain valid.

### Categories (canonical)
| Category    | What belongs here                                           |
|-------------|-------------------------------------------------------------|
| People      | Contacts, relationships, who does what                      |
| Projects    | Project-level facts that are stable (goals, compliance rules)|
| Decisions   | Architectural choices, policies, rules that govern behavior |
| Preferences | How Carlos likes things done — comms, format, workflow      |
| Open Loops  | Unresolved items needing follow-up                          |
| Resources   | Paths, environments, tools, infrastructure facts            |

### Status Lifecycle
```
active → stale → closed
```
- **active:** Currently true and acted upon
- **stale:** Likely outdated or superseded. Keep for audit. Don't act on without verification.
- **closed:** Completed or retired. Historical record only.

Transitions:
- `active → stale`: When contradicted by newer info or not referenced in 30+ days
- `stale → closed`: After manual review confirms it's no longer relevant
- `active → closed`: When explicitly completed (e.g., open loop resolved)
- `stale → active`: When re-confirmed after review

### Confidence Rules
- **high:** Explicitly confirmed by Carlos or observed 3+ times
- **medium:** Inferred from behavior or single observation. Verify when convenient.
- **low:** Uncertain or ambiguous. **Never act on low-confidence facts without confirmation.**

## Daily Log Promotion

In daily logs (`memory/YYYY-MM-DD.md`), mark candidates for promotion:

```yaml
promote: true
target: MEMORY    # MEMORY | PROJECTS — where should this go?
priority: normal  # high | normal — high = promote immediately, normal = nightly batch
```

## Dedupe Rules

A fact is "the same" when:
1. `id` matches (strongest signal), OR
2. `category` matches AND normalized `what` is semantically equivalent (case/whitespace-insensitive, synonym-tolerant)

When merging:
- Keep the **newer date** as `updated`
- Keep the **higher confidence** level
- Merge tags (union, no duplicates)
- Preserve the original `id` and `date`

## Contradiction Handling

When a new fact contradicts an existing active fact:
1. Flag both in the nightly report
2. Mark the older fact as `stale` (don't delete)
3. Add the new fact as `active` with a `related` reference to the stale one
4. If confidence levels differ, prefer the higher-confidence fact
5. If both are high-confidence, flag for Carlos's review
