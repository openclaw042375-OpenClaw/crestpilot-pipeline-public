# Learnings Log

---

## [LRN-20260306-001] correction

**Logged**: 2026-03-06T12:08:00-05:00
**Priority**: high
**Status**: pending
**Area**: integration

### Summary
When stage-to-stage handoff tooling fails (e.g., sessions_send label mismatch), automatically re-route with direct agent trigger and continue pipeline without waiting for user intervention.

### Details
User explicitly corrected behavior expectation: agent should self-repair workflow breaks and continue execution rather than stopping and asking for resubmission. Existing handoff from Elizabeth to Lay failed on session label lookup, causing partial completion and forcing manual follow-up.

### Suggested Action
Implement resilient handoff wrapper: try sessions_send → fallback openclaw agent by agentId → verify artifact state → auto-resume from next stage. Add failure notifications + automatic re-initiation path.

### Metadata
- Source: user_feedback
- Related Files: /Users/openclaw/.openclaw/workspace/zero-signal-news/workflow-orchestrator.sh
- Tags: workflow, self-healing, handoff, zero-signal
- Persist: true

---
