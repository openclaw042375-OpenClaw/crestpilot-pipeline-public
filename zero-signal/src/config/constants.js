export const COLORS = {
  bg: '#0a0b0f',
  sidebar: '#0d0f14',
  card: '#111318',
  border: '#1e2130',
  cyan: '#00d4ff',
  green: '#22c55e',
  amber: '#f59e0b',
  red: '#ef4444',
  gray: '#4b5563',
  text: '#e2e8f0',
  textMuted: '#94a3b8',
};

export const DEMO_MODELS = [
  'openrouter/x-ai/grok-4.1-fast',
  'openrouter/anthropic/claude-sonnet-4.5',
  'openrouter/moonshotai/kimi-k2.5',
  'ollama/llama3.2:3b'
];

export const STATUS_CLASSES = {
  idle: 'bg-zs-gray text-zs-textMuted',
  active: 'bg-zs-cyan text-black pulse-active',
  error: 'bg-zs-red text-white',
  complete: 'bg-zs-green text-black pulse-live'
};

export const REFRESH_INTERVALS = [5000, 15000, 30000, 'manual'];

export const MOCK_SESSIONS = [
  { id: 'main', label: 'Primary Orchestrator', model: DEMO_MODELS[0], status: 'active', task: 'Coordinating Phase 1 build', tokens: 12500 },
  { id: 'sub1', label: 'Phase 1 Builder', model: DEMO_MODELS[1], status: 'active', task: 'Scaffolding dashboard', tokens: 8500 },
  { id: 'sub2', label: 'Review Agent', model: DEMO_MODELS[2], status: 'idle', task: 'Awaiting code', tokens: 3200 },
  { id: 'chat1', label: 'Telegram Session', model: DEMO_MODELS[3], status: 'complete', task: 'User query handled', tokens: 450 },
];