import express from 'express';
import path from 'node:path';
import fs from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { buildMissionControlResponse } from './core/mission-control.js';

const app = express();
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const BRIEFS_DIR = path.join(__dirname, 'data', 'daily-briefs');
const LAB_DIR = path.join(__dirname, 'data', 'lab');
const LAB_PROTOTYPES_DIR = path.join(LAB_DIR, 'prototypes');
const LAB_IDEAS_DIR = path.join(LAB_DIR, 'ideas');
const LAB_OVERNIGHT_DIR = path.join(LAB_DIR, 'overnight-builds');

app.use(express.static(path.join(__dirname, 'public')));

async function listBriefs() {
  await fs.mkdir(BRIEFS_DIR, { recursive: true });
  const entries = await fs.readdir(BRIEFS_DIR);
  const mdFiles = entries.filter((f) => f.toLowerCase().endsWith('.md'));
  const items = await Promise.all(mdFiles.map(async (name) => {
    const full = path.join(BRIEFS_DIR, name);
    const st = await fs.stat(full);
    return { name, mtimeMs: st.mtimeMs, size: st.size };
  }));
  items.sort((a, b) => b.mtimeMs - a.mtimeMs);
  return items;
}

app.get('/api/mission-control', async (_req, res) => {
  const payload = await buildMissionControlResponse();
  res.json(payload);
});

app.get('/api/daily-briefs', async (_req, res) => {
  const items = await listBriefs();
  res.json({ items, latest: items[0]?.name || null, count: items.length });
});

app.get('/api/daily-briefs/:name', async (req, res) => {
  const rawName = req.params.name || '';
  const safeName = path.basename(rawName);
  if (!safeName.endsWith('.md')) return res.status(400).json({ error: 'invalid_brief_name' });

  const full = path.join(BRIEFS_DIR, safeName);
  try {
    const markdown = await fs.readFile(full, 'utf8');
    res.json({ name: safeName, markdown });
  } catch {
    res.status(404).json({ error: 'brief_not_found' });
  }
});

app.get('/api/agents/:id/activity', async (req, res) => {
  const agentId = (req.params.id || '').trim();
  if (!agentId) return res.status(400).json({ error: 'invalid_agent_id' });

  const { run } = await import('./core/commands.js');
  const sessionsRaw = await run(`openclaw sessions --agent ${agentId} --json`);
  let sessionsJson = null;
  try { sessionsJson = JSON.parse(sessionsRaw.stdout || '{}'); } catch {}

  const sessions = sessionsJson?.sessions || [];

  function textFromContent(c) {
    if (!c) return '';
    if (typeof c === 'string') return c;
    if (Array.isArray(c)) {
      return c.map(x => {
        if (typeof x === 'string') return x;
        if (!x || typeof x !== 'object') return '';
        if (typeof x.text === 'string') return x.text;
        if (typeof x.content === 'string') return x.content;
        return '';
      }).join(' ').trim();
    }
    if (typeof c === 'object') {
      if (typeof c.text === 'string') return c.text;
      if (typeof c.content === 'string') return c.content;
      if (Array.isArray(c.content)) return textFromContent(c.content);
    }
    return '';
  }

  async function enrichSession(s) {
    const sid = s.sessionId;
    if (!sid) return { ...s, task: '', latestOutput: '' };
    const jsonlPath = path.join('/Users/openclaw/.openclaw/agents', agentId, 'sessions', `${sid}.jsonl`);

    try {
      const raw = await fs.readFile(jsonlPath, 'utf8');
      const lines = raw.split('\n').filter(Boolean).slice(-180);
      const events = lines.map(l => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);

      const msgs = events.filter(e => e.type === 'message' && e.message);
      const userMsgs = msgs.filter(e => e.message?.role === 'user');
      const assistantMsgs = msgs.filter(e => e.message?.role === 'assistant');
      const toolMsgs = msgs.filter(e => e.message?.role === 'toolResult');

      const task = textFromContent(userMsgs[userMsgs.length - 1]?.message?.content || '').slice(0, 320);
      const latestOutput = textFromContent(assistantMsgs[assistantMsgs.length - 1]?.message?.content || '').slice(0, 420);
      const lastToolMsg = toolMsgs[toolMsgs.length - 1]?.message;
      const lastTool = lastToolMsg?.toolName || null;

      return {
        ...s,
        task,
        latestOutput,
        lastTool,
        toolEvents: toolMsgs.length,
        messageEvents: msgs.length
      };
    } catch {
      return { ...s, task: '', latestOutput: '', lastTool: null, toolEvents: 0, messageEvents: 0 };
    }
  }

  const detailed = await Promise.all(sessions.slice(0, 12).map(enrichSession));

  res.json({
    agentId,
    sessionsRaw,
    sessions: detailed,
    count: sessionsJson?.count ?? 0,
    updatedAt: new Date().toISOString()
  });
});

app.get('/api/team-room/members', async (_req, res) => {
  const { run } = await import('./core/commands.js');
  const agentsRaw = await run('openclaw agents list --json');
  let agents = [];
  try { agents = JSON.parse(agentsRaw.stdout || '[]'); } catch {}

  const zeroSignalIds = new Set(['wendy','elizabeth','lay','tj','jarvis','lead-scout','video-marketer','sales-tracker']);
  const members = agents.filter(a => zeroSignalIds.has(a.id) || /zero ?signal/i.test(a.name || '')).map(a => ({
    id: a.id,
    name: a.name,
    model: a.model
  }));

  res.json({ members, count: members.length, updatedAt: new Date().toISOString() });
});

app.post('/api/team-room/send', express.json(), async (req, res) => {
  const text = (req.body?.text || '').trim();
  const targets = Array.isArray(req.body?.targets) ? req.body.targets : [];
  if (!text) return res.status(400).json({ error: 'missing_text' });
  if (!targets.length) return res.status(400).json({ error: 'missing_targets' });

  const { run } = await import('./core/commands.js');

  const results = await Promise.all(targets.map(async (agentId) => {
    const escaped = text.replace(/"/g, '\\"');
    const out = await run(`openclaw agent --agent ${agentId} --message "${escaped}" --timeout 120`);
    return { agentId, ok: out.ok, reply: out.stdout || out.stderr || '' };
  }));

  res.json({ text, results, updatedAt: new Date().toISOString() });
});

app.post('/api/team-room/meeting', express.json(), async (req, res) => {
  const facilitator = (req.body?.facilitator || 'Carlos').trim();
  const agenda = (req.body?.agenda || '').trim();
  const targets = Array.isArray(req.body?.targets) ? req.body.targets : [];
  const rounds = Math.max(1, Math.min(3, Number(req.body?.rounds || 1)));
  if (!agenda) return res.status(400).json({ error: 'missing_agenda' });
  if (!targets.length) return res.status(400).json({ error: 'missing_targets' });

  const { run } = await import('./core/commands.js');
  const turns = [];

  for (let round = 1; round <= rounds; round++) {
    for (let i = 0; i < targets.length; i++) {
      const agentId = targets[i];
      const prior = turns.slice(-4).map(t => `${t.agentId}: ${(t.reply || '').replace(/\s+/g, ' ').slice(0, 200)}`).join('\n');
      const prompt = `Team meeting (round ${round}/${rounds}). Facilitator: ${facilitator}. Agenda: ${agenda}.\nSpeak only for your turn in 3 concise bullets. Build on prior context when useful.\nRecent turns:\n${prior || '- none -'}`;
      const escaped = prompt.replace(/"/g, '\\"');
      const out = await run(`openclaw agent --agent ${agentId} --message "${escaped}" --timeout 180`);
      turns.push({ round, order: i + 1, agentId, ok: out.ok, reply: out.stdout || out.stderr || '' });
    }
  }

  const summaryPrompt = `Summarize this meeting in plain language with: (1) 5-line summary, (2) action items by owner, (3) risks/blockers.\n\n${turns.map(t => `${t.agentId}: ${(t.reply || '').replace(/\s+/g, ' ').slice(0, 450)}`).join('\n')}`;
  const summaryEscaped = summaryPrompt.replace(/"/g, '\\"');
  const summaryOut = await run(`openclaw agent --agent main --message "${summaryEscaped}" --timeout 180`);

  res.json({
    facilitator,
    agenda,
    rounds,
    turns,
    summary: summaryOut.stdout || summaryOut.stderr || '',
    updatedAt: new Date().toISOString()
  });
});

app.get('/api/lab/overview', async (_req, res) => {
  await Promise.all([
    fs.mkdir(LAB_PROTOTYPES_DIR, { recursive: true }),
    fs.mkdir(LAB_IDEAS_DIR, { recursive: true }),
    fs.mkdir(LAB_OVERNIGHT_DIR, { recursive: true })
  ]);

  const [prototypeEntries, ideaEntries, overnightEntries] = await Promise.all([
    fs.readdir(LAB_PROTOTYPES_DIR, { withFileTypes: true }),
    fs.readdir(LAB_IDEAS_DIR, { withFileTypes: true }),
    fs.readdir(LAB_OVERNIGHT_DIR, { withFileTypes: true })
  ]);

  const prototypes = await Promise.all(
    prototypeEntries.filter(d => d.isDirectory()).map(async (d) => {
      const manifestPath = path.join(LAB_PROTOTYPES_DIR, d.name, 'prototype.json');
      let manifest = {};
      try { manifest = JSON.parse(await fs.readFile(manifestPath, 'utf8')); } catch {}
      return {
        id: d.name,
        name: manifest.name || d.name,
        url: manifest.url || null,
        devCommand: manifest.devCommand || null,
        status: manifest.status || 'staged'
      };
    })
  );

  const ideas = ideaEntries.filter(f => f.isFile() && f.name.endsWith('.md')).map(f => f.name).sort().reverse();

  const overnightBuilds = await Promise.all(
    overnightEntries.filter(f => f.isFile() && /\.(log|md|txt)$/i.test(f.name)).map(async (f) => {
      const full = path.join(LAB_OVERNIGHT_DIR, f.name);
      const st = await fs.stat(full);
      let status = 'unknown';
      try {
        const head = (await fs.readFile(full, 'utf8')).slice(0, 300).toLowerCase();
        if (head.includes('success') || head.includes('complete')) status = 'success';
        if (head.includes('fail') || head.includes('error')) status = 'failed';
      } catch {}
      return { name: f.name, mtimeMs: st.mtimeMs, status };
    })
  );

  overnightBuilds.sort((a,b)=>b.mtimeMs-a.mtimeMs);

  res.json({
    prototypes,
    ideas,
    overnightBuilds,
    updatedAt: new Date().toISOString()
  });
});

app.get('*', (_req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

const port = process.env.PORT || 4180;
app.listen(port, () => console.log(`goat-os running on http://localhost:${port}`));
