# CrestPilot Digital Deployment Runbook

## Purpose
This runbook explains how to deploy CrestPilot Digital inside an existing OpenClaw environment without mixing it into another company workspace.

This document assumes:
- CrestPilot Digital is a separate business unit
- OpenClaw is already installed and working
- the CrestPilot artifacts have already been downloaded
- PostgreSQL is the system of record
- email remains in draft-only mode until explicitly approved

---

## Deployment Goal
At the end of this process, you should have:
- a dedicated CrestPilot Digital workspace inside OpenClaw
- the company root markdown files in the correct workspace root
- the implementation/code files extracted into the correct subfolders
- PostgreSQL created and reachable
- environment variables configured
- migrations run successfully
- the backend service running
- OpenClaw pointed at the CrestPilot workspace
- one end-to-end test completed from lead discovery to draft creation

---

## Required Artifacts
Use these files:
- `crestpilot_workspace_filled.zip`
- `crestpilot_implementation_starter.zip`
- `crestpilot_code_scaffold.zip`
- `crestpilot_phase1_buildout.zip`
- `crestpilot_phase2_production_wiring.zip`
- `crestpilot_outreach_email_system.md`
- planning/reference docs as needed

If you have the combined bundle, use:
- `crestpilot_all_artifacts_bundle.zip`

---

## Recommended Folder Layout

```text
workspaces/
 CrestPilot Digital/
 README.md
 IDENTITY.md
 SOUL.md
 RULES.md
 TOOLS.md
 AGENTS.md
 WORKFLOWS.md
 agents/
 templates/
 outreach_email_system.md
 implementation/
 phase0/
 scaffold/
 phase1/
 phase2/
 _imports/
```

---

## Deployment Rules
1. Do not mix CrestPilot files into another company root.
2. Do not unzip every archive into the same directory.
3. Keep original zip files preserved in `_imports/`.
4. Back up any file before replacing it.
5. Keep outbound email in draft-only mode during deployment and testing.

---

## Step 1: Create the Workspace
Create the workspace folder if it does not already exist:

```bash
mkdir -p "workspaces/CrestPilot Digital"
```

Then create the supporting folders:

```bash
mkdir -p "workspaces/CrestPilot Digital/_imports"
mkdir -p "workspaces/CrestPilot Digital/templates"
mkdir -p "workspaces/CrestPilot Digital/implementation/phase0"
mkdir -p "workspaces/CrestPilot Digital/implementation/scaffold"
mkdir -p "workspaces/CrestPilot Digital/implementation/phase1"
mkdir -p "workspaces/CrestPilot Digital/implementation/phase2"
```

---

## Step 2: Place the Artifacts
Put the downloaded artifacts into:

```text
workspaces/CrestPilot Digital/_imports/
```

If you downloaded the single combined bundle, unzip it into `_imports/` first.

Example:

```bash
unzip crestpilot_all_artifacts_bundle.zip -d "workspaces/CrestPilot Digital/_imports"
```

---

## Step 3: Extract the Workspace Files Into Root
Extract only the workspace zip into the workspace root:

```bash
unzip "workspaces/CrestPilot Digital/_imports/crestpilot_workspace_filled.zip" -d "workspaces/CrestPilot Digital"
```

Expected result in the root:
- `README.md`
- `IDENTITY.md`
- `SOUL.md`
- `RULES.md`
- `TOOLS.md`
- `AGENTS.md`
- `WORKFLOWS.md`
- `agents/`

If any of those files already exist, back them up before replacing.

Example backup:

```bash
cp "workspaces/CrestPilot Digital/IDENTITY.md" "workspaces/CrestPilot Digital/IDENTITY.backup-before-replace.md"
```

---

## Step 4: Extract the Implementation Layers
Extract each zip into its correct subfolder.

### Phase 0 implementation starter
```bash
unzip "workspaces/CrestPilot Digital/_imports/crestpilot_implementation_starter.zip" -d "workspaces/CrestPilot Digital/implementation/phase0"
```

### Code scaffold
```bash
unzip "workspaces/CrestPilot Digital/_imports/crestpilot_code_scaffold.zip" -d "workspaces/CrestPilot Digital/implementation/scaffold"
```

### Phase 1 buildout
```bash
unzip "workspaces/CrestPilot Digital/_imports/crestpilot_phase1_buildout.zip" -d "workspaces/CrestPilot Digital/implementation/phase1"
```

### Phase 2 production wiring
```bash
unzip "workspaces/CrestPilot Digital/_imports/crestpilot_phase2_production_wiring.zip" -d "workspaces/CrestPilot Digital/implementation/phase2"
```

Do not extract all four into the same folder.

---

## Step 5: Place the Outreach System File
Put the outreach template spec here:

```text
workspaces/CrestPilot Digital/templates/outreach_email_system.md
```

If needed:

```bash
cp crestpilot_outreach_email_system.md "workspaces/CrestPilot Digital/templates/outreach_email_system.md"
```

---

## Step 6: Choose the Runtime Folder
The recommended runtime folder for the backend is:

```text
workspaces/CrestPilot Digital/implementation/phase2/
```

Reason:
- it contains the latest wiring layer
- it includes the most advanced routes/integration structure
- it is the best starting point for real execution

If the extracted package contains nested folders, identify the actual app root by checking for:
- `package.json`
- `src/`
- `.env.example`
- `migrations/` or `sql/`

---

## Step 7: Create the Environment File
From the app root, copy `.env.example` to `.env`.

Example:

```bash
cp .env.example .env
```

Populate at minimum:
- `DATABASE_URL`
- `PORT`
- `NODE_ENV`
- `TAVILY_API_KEY`
- `FIRECRAWL_API_KEY`
- `AGENTMAIL_API_KEY`
- preview generator API variables
- Google Sheets integration values if used
- admin/auth secret values

Keep draft-only enabled.

Suggested flags:
- `EMAIL_SEND_MODE=draft_only`
- `AUTO_SEND_ENABLED=false`

---

## Step 8: Create PostgreSQL
Create a dedicated database for CrestPilot.

Example database name:
- `crestpilot`

Example SQL:

```sql
CREATE DATABASE crestpilot;
```

If you use a hosted or containerized Postgres instance, create a dedicated user and database and grant only needed permissions.

Recommended baseline:
- separate DB for CrestPilot
- separate credentials from other companies
- migration role or application role defined explicitly

---

## Step 9: Run Migrations
From the app root, run the included migration workflow.

This will vary based on the extracted code, but the expected sequence is:

```bash
npm install
npm run migrate
```

or

```bash
pnpm install
pnpm migrate
```

or a direct SQL runner if the project uses plain SQL scripts.

Verify that the key tables exist after migration.
Expected core areas:
- leads/businesses
- audits
- previews
- outreach drafts
- sends/logs
- replies
- campaign tracking
- approval decisions
- agent activity

---

## Step 10: Start the Backend Service
From the runtime app root:

```bash
npm run dev
```

or

```bash
npm run start
```

Confirm:
- server binds to the expected port
- database connection succeeds
- no fatal migration/config errors appear
- health endpoint returns success if available

---

## Step 11: Point OpenClaw at the Workspace
Use the CrestPilot root as its own business workspace.

The OpenClaw-visible root should be:

```text
workspaces/CrestPilot Digital/
```

Do not use the `implementation/` folder as the workspace root.

OpenClaw should read from:
- `IDENTITY.md`
- `SOUL.md`
- `RULES.md`
- `TOOLS.md`
- `AGENTS.md`
- `WORKFLOWS.md`
- `agents/`

---

## Step 12: Configure Tool Access
Confirm that the relevant agent files and tools config reference the actual available tools.

Expected tools:
- Tavily
- Firecrawl
- AgentMail
- PostgreSQL-backed backend service
- Google Sheets mirror if still used
- preview generation API/service

Verify:
- keys present
- endpoints correct
- ports correct
- tool permissions match the agent role

---

## Step 13: End-to-End Test Sequence
Run one controlled draft-only test.

Recommended test path:
1. discover one lead
2. store lead in DB
3. score lead
4. run analysis/audit
5. generate preview
6. create outreach draft
7. persist draft
8. verify no live send happened
9. inspect approval state
10. verify records appear in DB

Test success criteria:
- lead exists in DB
- preview link exists and loads
- draft contains grounded observations
- correct campaign key persisted
- no duplicate draft created
- approval state remains draft-only

---

## Step 14: QA Validation Checklist
Before expanding volume, verify:
- dedupe works
- campaign key persists
- preview links are real
- reply classification route is reachable
- draft templates are industry-agnostic with niche-aware inserts
- signatures contain real contact info only
- no placeholder values remain
- auto-send is disabled

---

## Recommended Operational Modes
### Mode 1: Deployment validation
- 1 lead at a time
- draft-only
- full manual review

### Mode 2: Controlled batch testing
- 3 to 5 leads per batch
- draft-only
- manual QA score on preview and email quality

### Mode 3: Managed approval workflow
- larger batches
- human approval gate before send
- performance logging

### Mode 4: Semi-automatic sending
- only after stable performance
- high-confidence only
- rejection logging enabled

### Mode 5: Auto-send
- only after repeated stable results
- stop conditions and QA sampling required

---

## Troubleshooting Guide
### Problem: Workspace root looks cluttered
Cause:
- all zip files extracted into root

Fix:
- move original zips into `_imports/`
- keep only workspace bootstrap files and agent folders in root
- move extracted code into `implementation/`

### Problem: OpenClaw reads the wrong company context
Cause:
- CrestPilot mixed with another business workspace

Fix:
- isolate CrestPilot in its own root

### Problem: Drafts generate but sending is unsafe
Cause:
- approval workflow missing or disabled

Fix:
- enforce `draft_only`
- require explicit approval transition

### Problem: Database writes fail
Cause:
- bad `DATABASE_URL`
- migrations not run
- wrong permissions

Fix:
- verify DB connectivity
- rerun migrations
- inspect credentials

### Problem: Previews fail or analyzer endpoints break
Cause:
- bad endpoint/port/path config

Fix:
- verify environment variables
- validate route targets manually
- inspect logs and update configs

---

## Backup Advice
Before major changes, back up:
- workspace root markdown files
- `.env`
- database snapshot if already populated
- previous implementation folder

Suggested backup structure:

```text
workspaces/CrestPilot Digital/backups/
 YYYY-MM-DD/
```

---

## Definition of Done
CrestPilot deployment is considered complete when:
- workspace files are in the correct root
- implementation files are in the correct subfolders
- DB is reachable
- migrations succeed
- backend starts cleanly
- one end-to-end batch completes in draft-only mode
- no duplicate drafts appear
- preview links work
- OpenClaw can operate from the CrestPilot root without cross-company contamination

---

## Final Recommendation
Keep deployment conservative:
- separate workspace
- database-first
- draft-only
- one controlled batch at a time
- expand only after QA confirms consistency
