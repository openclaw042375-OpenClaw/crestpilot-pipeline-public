import 'dotenv/config';
import { App } from '@slack/bolt';
import { exec } from 'node:child_process';

const {
  SLACK_BOT_TOKEN,
  SLACK_SIGNING_SECRET,
  SLACK_APP_TOKEN,
  OPENCLAW_CLI = 'openclaw',
  DEFAULT_AGENT = 'main',
  AGENT_MAP = '{}'
} = process.env;

if (!SLACK_BOT_TOKEN || !SLACK_SIGNING_SECRET || !SLACK_APP_TOKEN) {
  console.error('Missing Slack env vars. See .env.example');
  process.exit(1);
}

let agentMap = {};
try { agentMap = JSON.parse(AGENT_MAP); } catch { agentMap = {}; }

const app = new App({
  token: SLACK_BOT_TOKEN,
  signingSecret: SLACK_SIGNING_SECRET,
  socketMode: true,
  appToken: SLACK_APP_TOKEN
});

function run(cmd) {
  return new Promise((resolve) => {
    exec(cmd, { maxBuffer: 4 * 1024 * 1024 }, (error, stdout, stderr) => {
      resolve({ ok: !error, stdout: stdout?.trim() || '', stderr: stderr?.trim() || '' });
    });
  });
}

function pickAgent(channelId) {
  return agentMap[channelId] || DEFAULT_AGENT;
}

async function invokeOpenClaw({ agent, text, threadTs, channel }) {
  const safe = text.replace(/"/g, '\\"');
  const cmd = `${OPENCLAW_CLI} agent --agent ${agent} --message "${safe}" --json`;
  const r = await run(cmd);
  if (!r.ok) return `Bridge error: ${r.stderr || 'openclaw agent failed'}`;

  // Extract best-effort reply from JSON output.
  try {
    const parsed = JSON.parse(r.stdout);
    return parsed?.result?.reply || parsed?.reply || parsed?.message || 'No response.';
  } catch {
    return r.stdout || 'No response.';
  }
}

app.event('app_mention', async ({ event, say }) => {
  const userText = (event.text || '').replace(/<@[^>]+>/g, '').trim();
  if (!userText) return;

  const agent = pickAgent(event.channel);
  const reply = await invokeOpenClaw({
    agent,
    text: userText,
    threadTs: event.thread_ts || event.ts,
    channel: event.channel
  });

  await say({ text: reply, thread_ts: event.thread_ts || event.ts });
});

app.message(async ({ message, say }) => {
  if (!message?.text || message.subtype || message.bot_id) return;
  if (!message.thread_ts) return; // only reply in threads for safety

  const agent = pickAgent(message.channel);
  const reply = await invokeOpenClaw({
    agent,
    text: message.text,
    threadTs: message.thread_ts,
    channel: message.channel
  });

  await say({ text: reply, thread_ts: message.thread_ts });
});

(async () => {
  await app.start();
  console.log('goat-os slack bridge running (socket mode)');
})();
