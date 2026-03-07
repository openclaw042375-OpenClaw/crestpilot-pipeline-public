import { run, safeJson } from './commands.js';

export function pickCurrentModel(sessionsJson) {
  const sessions = sessionsJson?.sessions || [];
  const main = sessions.find(s => s.key === 'agent:main:main') || sessions[0];
  if (!main) return 'unknown';
  return `${main.modelProvider || 'model'}/${main.model || 'unknown'}`;
}

export function summarizeSessions(sessionsJson) {
  const sessions = sessionsJson?.sessions || [];
  return sessions.slice(0, 12).map(s => {
    const ageMin = Math.round((s.ageMs || 0) / 60000);
    return `${s.key} | ${s.modelProvider || '-'}:${s.model || '-'} | ${ageMin}m ago`;
  }).join('\n');
}

export function summarizeCrons(cronsJson) {
  const jobs = cronsJson?.jobs || [];
  return jobs.map(j => {
    const st = j?.state?.lastStatus || j?.state?.lastRunStatus || 'idle';
    return `${j.name} | ${j.schedule?.expr || '-'} | ${st}`;
  }).join('\n');
}

export async function buildMissionControlResponse() {
  const [status, sessionsRaw, cronsRaw, agentsRaw] = await Promise.all([
    run('openclaw status'),
    run('openclaw sessions --all-agents --json'),
    run('openclaw cron list --json'),
    run('openclaw agents list --json')
  ]);

  const sessionsJson = safeJson(sessionsRaw.stdout);
  const cronsJson = safeJson(cronsRaw.stdout);
  const agentsJson = safeJson(agentsRaw.stdout) || [];

  const activeSessions = sessionsJson?.count ?? 0;
  const cronTotal = cronsJson?.total ?? 0;
  const cronFailures = (cronsJson?.jobs || []).filter(j => {
    const st = j?.state?.lastStatus || j?.state?.lastRunStatus;
    return st === 'failed' || (j?.state?.consecutiveErrors || 0) > 0;
  }).length;

  const now = Date.now();
  const sessions = sessionsJson?.sessions || [];
  const agents = agentsJson.map((a) => {
    const s = sessions.find(x => x.agentId === a.id);
    const ageMs = s?.ageMs ?? null;
    const state = ageMs == null ? 'offline' : ageMs < 10 * 60 * 1000 ? 'active' : ageMs < 60 * 60 * 1000 ? 'online' : 'idle';
    return {
      id: a.id,
      name: a.name,
      model: a.model,
      state,
      lastSeenMinutes: ageMs == null ? null : Math.round(ageMs / 60000),
      isDefault: !!a.isDefault
    };
  });

  return {
    model: pickCurrentModel(sessionsJson),
    activeSessions,
    cronTotal,
    cronFailures,
    agents,
    status,
    sessions: { ...sessionsRaw, stdout: summarizeSessions(sessionsJson) || sessionsRaw.stdout },
    crons: { ...cronsRaw, stdout: summarizeCrons(cronsJson) || cronsRaw.stdout },
    updatedAt: new Date(now).toISOString()
  };
}
