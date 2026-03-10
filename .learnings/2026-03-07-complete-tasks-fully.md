---
id: learning-2026-03-07-002
date: 2026-03-07
category: execution_error
---

# Learning: Complete Multi-Step Tasks Fully

## What Happened
User asked: "do a git push". I:
1. Ran `git status` (check only)
2. Reported status
3. Did NOT actually push

User had to ask again: "Did you do it?" - then I apologized and completed it.

## Correct Behavior
- "Push" means execute the full command, not just check status
- Confirm completion explicitly: "Done. Pushed [commit] to [branch]"
- Don't stop at checking/reporting - complete the action

## Trigger Condition
When user asks for an action verb (push, commit, run, execute, post, upload), complete it fully and confirm.
