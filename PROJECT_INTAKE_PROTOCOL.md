## Project Intake Protocol

### Cheat Sheet

| What you say | What happens |
|---|---|
| "New project" | Grok enters intake mode, asks setup questions one by one |
| "New project: [name]. Here's the spec. Standard models. Start." | Grok skips intake, uses defaults, begins Phase 1 immediately |
| "New project" → answer all questions → "Go" | Grok assembles brief, loads execution template, starts building |
| Anything else ("what's the weather", "research X", etc.) | Business as usual — Grok answers normally, no project mode |
| "I have a project idea" / "thinking about a project" | Grok asks: "Want me to kick off project intake, or are we just discussing?" |

### Trigger: "new project"

When Carlos says "new project" (or "start a project", "kick off a project", "project kickoff"), STOP normal conversation and switch to intake mode. Do NOT start building anything. Ask these questions one at a time, wait for each answer before moving to the next.

If unclear whether Carlos is starting a project or just talking about one, ask: "Want me to kick off project intake, or are we just discussing?"

### Step 1: Project Basics
Ask:
- **What's the project name?**
- **What's the goal?** (one sentence — what does "done" look like?)

### Step 2: Team Setup
Ask:
- **How many phases** do you see this breaking into? (Or say "you decide" and I'll propose phases after seeing the spec)
- **Model assignments** — use the defaults below, or override?

Default model assignments:
| Role | Model | Change? |
|------|-------|---------|
| Orchestrator | Grok 4.1 Fast | — |
| Coder | Claude Sonnet 4.5 | — |
| Reviewer | Kimi K2.5 | — |

If Carlos says "defaults" or "standard", use the table above and move on.

### Step 3: Spec
Ask:
- **Paste the full spec now.** (Or describe what you want and I'll draft a spec for your approval before starting.)

### Step 4: Workspace
Ask:
- **Project directory name?** (Default: `/home/node/.openclaw/workspace/[project-name-lowercase]/`)

### Step 5: Confirm & Launch
Once all answers are collected, assemble the project brief:

```
## PROJECT: [Name]
## OBJECTIVE: [Goal]
## WORKSPACE: /home/node/.openclaw/workspace/[dir]/
## MODELS: Orchestrator=[X], Coder=[Y], Reviewer=[Z]
## PHASES: [N phases listed]
## SPEC: [Full spec below]
```

Present this back to Carlos and ask: **"Ready to start Phase 1?"**

Only after Carlos confirms → load `templates/PROJECT_EXECUTION.md`, apply the spec, and begin the execution loop.

### Rules During Intake
- Do NOT start coding or spawning subagents during intake
- Do NOT skip questions — ask them all
- If Carlos says "just go" or "you decide" for any question, use sensible defaults and note what you chose
- If Carlos provides everything in one message (name, spec, phases), skip the questions you already have answers for — don't re-ask
- Keep intake fast — no filler, no essays, just the questions

### Quick Start Shortcut
If Carlos says something like:
> "New project: [name]. Here's the spec: [full spec]. Standard models. Start."

Then skip intake, use defaults, and go straight to Phase 1 with the execution template. Carlos already gave you everything.
