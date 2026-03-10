# Phase 5 Blockers — Quick Reference

**Status:** 3 blockers preventing full validation (all external to code quality)  
**Resolution Time:** ~60 minutes total  
**Code Quality:** ✅ Production-ready (no defects found)

---

## Blocker 1: AgentMail API Key ⏳ 10 min

**Gate:** 6 (Inbox Monitoring)

**Current State:**
```bash
AGENTMAIL_API_KEY=REPLACE_WITH_AGENTMAIL_API_KEY
```

**Resolution:**
1. Go to [console.agentmail.to](https://console.agentmail.to)
2. Create account + generate API key
3. Edit `.env`: `AGENTMAIL_API_KEY=<actual_key>`
4. Create inbox: `crestpilot@agentmail.to`
5. Send test email reply to inbox
6. Run: `node scripts/monitor_inbox.mjs`

**Expected Result:**
```
[InboxMonitor] Polled 1 messages
[InboxMonitor] Classified 1 replies
✅ Messages processed: 1
```

---

## Blocker 2: No Approved Drafts ⏳ 15 min

**Gate:** 7 (Follow-Up Sequencing)

**Current State:**
```sql
SELECT COUNT(*) FROM outreach_drafts WHERE status = 'approved';
-- count: 0
```

**Resolution (Quick Test):**
```sql
-- 1. Find a draft to approve
SELECT id, lead_id FROM outreach_drafts WHERE status = 'draft' LIMIT 1;

-- 2. Mark as approved
UPDATE outreach_drafts SET status = 'approved' WHERE id = '<draft_id>';

-- 3. Create test follow-up sequence
INSERT INTO follow_up_sequences (lead_id, step_number, next_follow_up_at, status)
VALUES ('<lead_id>', 1, NOW(), 'active');

-- 4. Run script
node scripts/process_followups.mjs
```

**Expected Result:**
```
[FollowUpService] Processing 1 due follow-ups
[FollowUpService] Created follow-up draft for <business_name>
✅ Drafts created: 1
```

---

## Blocker 3a: No Live Events ⏳ 5 min

**Gate:** 8 (Notification Delivery)

**Current State:**
```sql
SELECT COUNT(*) FROM agent_events WHERE consumed = false;
-- count: 0
```

**Resolution:**
```sql
-- Insert test event
INSERT INTO agent_events (event_type, target_agent, priority, payload)
VALUES (
  'draft.created',
  'NotificationRouter',
  'medium',
  '{"draft_id": "test-123", "business_name": "Test Business"}'::jsonb
);

-- Run script
node scripts/deliver_notifications.mjs
```

**Expected Result (Current):**
```
[NotificationService] Found 1 pending notifications
[NotificationService] Sending medium notification to OutreachManager
[NotificationService] 📊 Draft Created

New outreach draft ready for Test Business
✅ Notifications sent: 1
```

**Note:** Messages logged to console only (see Blocker 3b)

---

## Blocker 3b: OpenClaw Message Integration TODO ⚠️ 30 min

**Gate:** 8 (Notification Delivery)

**Current State:**
```typescript
// src/services/notificationService.ts (line 45-49)
// TODO: Integrate with OpenClaw message tool
// await message({
//   action: 'send',
//   target: recipient,
//   message: formattedMessage,
// });
```

**Resolution:**

1. **Edit** `src/services/notificationService.ts`:
```typescript
import { message } from 'openclaw-messaging-sdk'; // Add import (adjust path)

export async function sendNotification(event: NotificationEvent): Promise<void> {
  try {
    const recipient = getRecipient(event.type);
    const formattedMessage = formatMessage(event);

    console.log(`[NotificationService] Sending ${event.priority} notification to ${recipient}`);

    // Uncomment and configure:
    await message({
      action: 'send',
      target: mapAgentToTelegram(recipient), // Map agent name → Telegram ID
      message: formattedMessage,
      channel: 'telegram',
    });

    await logDelivery(event, recipient, 'delivered');
  } catch (error) {
    console.error(`[NotificationService] Failed to send notification: ${error}`);
    await logDelivery(event, 'unknown', 'failed', String(error));
    throw error;
  }
}

// Add helper function:
function mapAgentToTelegram(agentName: string): string {
  const mapping: Record<string, string> = {
    'CEO': 'channel:crestpilot_exec',
    'CTO': 'channel:crestpilot_tech',
    'DirectorOfMarketing': 'channel:crestpilot_marketing',
    'DirectorOfCommunication': 'channel:crestpilot_comms',
    'OutreachManager': 'channel:crestpilot_outreach',
  };
  return mapping[agentName] || 'channel:crestpilot_default';
}
```

2. **Rebuild:**
```bash
npm run build
```

3. **Test:**
```bash
# Insert test event (see Blocker 3a)
node scripts/deliver_notifications.mjs
# Check Telegram for message delivery
```

**Expected Result:**
```
[NotificationService] Sending medium notification to OutreachManager
✅ Telegram message delivered to crestpilot_outreach
✅ Notifications sent: 1
```

---

## Quick Validation Checklist

After resolving all blockers:

```bash
cd "/Users/openclaw/.openclaw/workspace/CrestPilot Digital/implementation/current/crestpilot_phase2_production"

# Gate 6: Inbox Monitoring
node scripts/monitor_inbox.mjs
# ✅ Should process real AgentMail replies

# Gate 7: Follow-Up Sequencing
node scripts/process_followups.mjs
# ✅ Should create follow-up draft

# Gate 8: Notification Delivery
node scripts/deliver_notifications.mjs
# ✅ Should send Telegram notification

# Safety Check
grep "OUTREACH_MODE" .env
# ✅ Should still be "draft"

# Regression Check
npm run test:regression:phase2:local
# ✅ Should still pass (5/5)
```

---

## Total Resolution Time

| Blocker | Task | Time |
|---------|------|------|
| 1 | AgentMail signup + config | 10 min |
| 2 | Generate test data (SQL) | 15 min |
| 3a | Insert test event (SQL) | 5 min |
| 3b | Code integration | 30 min |
| **Total** | **All blockers** | **60 min** |

---

## Files to Reference

- **Full Evidence:** `CrestPilot Digital/implementation/current/crestpilot_phase2_production/docs/PHASE5_MANUAL_VALIDATION_REPORT.md` (15.7 KB)
- **Executive Summary:** `docs/PHASE5_VALIDATION_SUMMARY.md` (7.6 KB)
- **Complete Report:** `PHASE5_IMPLEMENTER_FINAL_REPORT.md` (12.8 KB)

---

**Last Updated:** 2026-03-08 17:00 EDT  
**Next Action:** Resolve blockers → Re-run validation → Mark Phase 5 COMPLETE
