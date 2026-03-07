// Demo data generators for Phase 1
export const generateMockSessions = () => [
  { id: 'main', label: 'Primary Orchestrator', model: 'openrouter/x-ai/grok-4.1-fast', status: 'active', task: 'Coordinating dashboard build', tokens: Math.floor(Math.random() * 20000) + 10000 },
  // ... more
];

export const generateMockProcesses = () => [
  { id: `proc-${Math.random().toString(36).slice(2)}`, session: 'main', task: 'Building Phase 1', elapsed: `${Math.floor(Math.random()*120)}s`, status: 'running', progress: Math.floor(Math.random()*100) },
];

export const generateMockErrors = () => ({
  time: new Date().toLocaleTimeString(),
  session: 'demo',
  type: ['warn', 'error', 'info'][Math.floor(Math.random()*3)],
  msg: 'Generated demo error',
  severity: 'low'
});