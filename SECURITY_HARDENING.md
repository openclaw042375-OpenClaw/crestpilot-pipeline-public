# SECURITY HARDENING — Post Health Scan
**Date:** 2026-02-25
**Based on:** HEALTHSCAN_2026-02-25.md (Kimi K2.5)

---

## P0: Fix PAT Exposed in Git Remote URL

This is the highest risk item. Your GitHub Personal Access Token is sitting in plaintext in `.git/config`. Any agent that reads that file (or runs `git remote -v`) gets your PAT.

### On your Windows machine (Git Bash / MINGW64):

```bash
# Navigate to the workspace
cd /c/Users/crodr/.openclaw/workspace

# Check current remote (you'll see the PAT in the URL)
git remote -v

# Strip the PAT — set remote to plain HTTPS
git remote set-url origin https://github.com/openclaw042375-OpenClaw/OpenClaw_MissionController.git

# Verify it's gone
git remote -v
# Should show: https://github.com/openclaw042375-OpenClaw/... (no token)

# Configure git to use credential helper instead
git config --global credential.helper manager
# This stores credentials in Windows Credential Manager (encrypted)
# Next time you push, it'll prompt once then remember securely
```

### Rotate the PAT immediately
The old PAT should be considered compromised since it was in a file agents could read.

1. Go to https://github.com/settings/tokens
2. Delete/revoke the exposed PAT
3. Create a new one with minimal scopes (just `repo` if that's all you need)
4. Next `git push` will prompt — enter the new PAT
5. Windows Credential Manager stores it encrypted going forward

---

## P0: Tokens in openclaw.json

The health report suggests moving tokens to `.env` files and referencing them in the JSON config. **This won't work** — OpenClaw's config parser reads raw JSON, not environment variable interpolation. The `${process.env.TOKEN}` syntax is not supported.

### What actually works:

**Option A: Lock down file permissions (quickest fix)**

The tokens in `openclaw.json` (gateway token + Telegram bot token) are necessary for OpenClaw to function. You can't easily externalize them. But you can restrict who reads the file.

```bash
# Inside the container (via clawdock-exec or docker exec):
chmod 600 /home/node/.openclaw/openclaw.json
chown node:node /home/node/.openclaw/openclaw.json
```

On Windows host side:
- Right-click `C:\Users\crodr\.openclaw\openclaw.json`
- Properties → Security → Advanced
- Remove access for Everyone/Users groups
- Keep only your user account (crodr) with Full Control

**Option B: Regenerate the gateway token**

The gateway token is self-managed. You can rotate it:

```bash
# Generate a new random token
python3 -c "import secrets; print(secrets.token_hex(32))"

# Copy the output, paste it into openclaw.json replacing both:
# - gateway.auth.token
# - gateway.remote.token
# (they should match)

# Then restart
clawdock-restart
```

**Option C: Telegram bot token**

The Telegram bot token (`8428833365:AAF...`) can't be moved out of the config — OpenClaw needs it inline. Best protection:
1. Ensure `.openclaw/` directory is not in any git repo
2. Ensure agents can't read `openclaw.json` directly (it's in `/home/node/.openclaw/`, not in workspace)
3. The container already isolates this — agents work in `/home/node/.openclaw/workspace/`, the config is one level up

**Reality check:** The gateway and Telegram tokens in `openclaw.json` are a known OpenClaw design limitation. The config file IS the secret store for these. The best you can do is file permissions + ensuring it's not in any git repo + rotating tokens periodically.

---

## P1: OpenClaw CLI Permissions

The `openclaw` CLI throws "Permission denied" inside the container. This is a known Docker issue — the CLI binary isn't in the container's PATH or lacks execute permissions.

### Check what's happening:

```bash
# Inside the container
which openclaw
ls -la $(which openclaw) 2>/dev/null

# If not found, check common locations
ls -la /usr/local/bin/openclaw 2>/dev/null
ls -la /opt/openclaw/bin/openclaw 2>/dev/null
find / -name "openclaw" -type f 2>/dev/null
```

### If it exists but lacks permissions:
```bash
chmod +x /usr/local/bin/openclaw
```

### If it doesn't exist:
The CLI may not be installed in the Docker image. This is a known gap with clawdock deployments. The gateway runs as a Node.js service, but the standalone CLI isn't always bundled. You can work around this by using the gateway's WebSocket RPC for status checks instead of the CLI.

**For now:** Don't chase this. The gateway is working, agents are running, the web UI works. The CLI is a nice-to-have for audits but not critical. Flag it for the OpenClaw team.

---

## P1: Backup Verification

### Check on Windows:

1. **File History:** Settings → Update & Security → Backup
   - Is it enabled?
   - Does it include `C:\Users\crodr\.openclaw\`?

2. **OneDrive:** Is `.openclaw` folder syncing? (Probably not — it's a hidden dot-folder)

3. **Manual backup (recommended):**

```powershell
# PowerShell — create a timestamped backup of the workspace
$date = Get-Date -Format "yyyy-MM-dd"
Compress-Archive -Path "C:\Users\crodr\.openclaw\workspace" -DestinationPath "C:\Users\crodr\Backups\openclaw-workspace-$date.zip"
```

Consider adding this to Windows Task Scheduler to run nightly.

---

## P2: Audit Logging

OpenClaw doesn't have built-in audit logging yet. The gateway logs to `/tmp/openclaw/openclaw-YYYY-MM-DD.log` inside the container, but this resets on restart.

### Persist gateway logs to host:

Add a volume mount in your docker-compose override or clawdock config:

```yaml
volumes:
  - /c/Users/crodr/.openclaw/logs:/tmp/openclaw
```

This way gateway logs survive container restarts and you have a trail of all agent activity.

---

## P2: Workspace Gitignore Hardening

Make sure sensitive files never get committed:

```bash
# Add to C:\Users\crodr\.openclaw\workspace\.gitignore
.env
.env.*
*.key
*.pem
*.secret
openclaw.json
credentials/
```

---

## Summary: What to Do Right Now

| Step | Command/Action | Time |
|------|---------------|------|
| 1 | Strip PAT from git remote URL | 30 sec |
| 2 | Rotate the PAT on GitHub | 2 min |
| 3 | Set up git credential manager | 30 sec |
| 4 | chmod 600 on openclaw.json (container) | 30 sec |
| 5 | Verify .openclaw is not in any git repo | 30 sec |
| 6 | Update .gitignore in workspace | 1 min |
| 7 | Create a manual backup zip | 1 min |

Total: ~6 minutes for all P0 and P1 fixes.

---

## What to Tell Grok

Add this to TOOLS.md or AGENTS.md so agents know the boundaries:

```
## Security Boundaries
- NEVER read or reference /home/node/.openclaw/openclaw.json
- NEVER output tokens, API keys, or credentials in chat or files
- NEVER commit .env files, credentials/, or token files to git
- NEVER modify files outside /home/node/.openclaw/workspace/
- If you need a token value, ask Carlos — don't go looking for it
```
