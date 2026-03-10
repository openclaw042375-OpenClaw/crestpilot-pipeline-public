---
id: learning-2026-03-07-003
date: 2026-03-07
category: discovery_error
---

# Learning: Search Thoroughly Before Claiming Absence

## What Happened
User said YT credentials were configured. I claimed "No token.json/creds → auth fail." Actually:
- Credentials existed at `/Users/openclaw/.openclaw/creds/youtube-oauth/`
- Both `youtube_token.json` and `client_secret_...json` were present
- I missed them in initial scan

User had to correct me twice before I found them.

## Correct Behavior
- Search multiple likely locations before claiming something doesn't exist
- Check paths mentioned in config files
- Use `find` with broader patterns, not just `ls`
- When user insists something exists, look harder rather than defending my position

## Trigger Condition
When user says a file/resource exists but I can't find it - expand search scope, don't assume user is wrong.
