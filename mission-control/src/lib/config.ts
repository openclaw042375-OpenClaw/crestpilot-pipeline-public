// ── Configuration ──
// All paths and settings centralized here

export const OPENCLAW_ROOT = process.env.OPENCLAW_ROOT || "/Users/openclaw/.openclaw";
export const WORKSPACE_ROOT = process.env.OPENCLAW_WORKSPACE || `${OPENCLAW_ROOT}/workspace`;
export const AGENTS_DIR = `${OPENCLAW_ROOT}/agents`;
export const CRON_DIR = `${WORKSPACE_ROOT}/cron`;
export const CRON_RUNS_DIR = `${CRON_DIR}/runs`;
export const PIPELINE_OUTPUTS_DIR = `${WORKSPACE_ROOT}/pipeline-outputs`;
export const OPENCLAW_CONFIG = `${WORKSPACE_ROOT}/openclaw.json`;
export const PIPELINE_STATE_FILE = `${WORKSPACE_ROOT}/pipeline-state.json`;
export const PIPELINE_CONFIG_FILE = `${WORKSPACE_ROOT}/pipeline-config.json`;

export const GATEWAY_PORT = 18789;
export const GATEWAY_HOST = "127.0.0.1";
export const GATEWAY_URL = `http://${GATEWAY_HOST}:${GATEWAY_PORT}`;

export const POLL_INTERVAL_MS = 5000;

// Team definitions derived from the Zero Signal team structure
// Agent names in openclaw.json encode team membership
export const TEAMS = [
  {
    id: "content-team",
    name: "Zero Signal Content Team",
    description: "Daily content pipeline — research, scripting, marketing review, posting",
    members: ["wendy", "elizabeth", "lay", "tj"],
    oncall: ["jarvis"],
    flow: [
      { from: "wendy", to: "elizabeth", label: "Research briefing" },
      { from: "elizabeth", to: "lay", label: "Draft scripts" },
      { from: "lay", to: "elizabeth", label: "Revision requests" },
      { from: "lay", to: "tj", label: "Approved scripts" },
      { from: "tj", to: "jarvis", label: "Technical escalation" },
    ],
  },
  {
    id: "pipeline-team",
    name: "Video Pipeline",
    description: "Automated video generation and publishing",
    members: ["default", "lead-scout", "video-marketer"],
    oncall: [],
    flow: [
      { from: "lead-scout", to: "default", label: "Topic research" },
      { from: "default", to: "video-marketer", label: "Video assets" },
    ],
  },
  {
    id: "operations",
    name: "Operations",
    description: "Main assistant and auxiliary agents",
    members: ["main", "sales-tracker", "hospice-marketer"],
    oncall: [],
    flow: [],
  },
];

// Map agent IDs to their roles (from ZERO_SIGNAL_TEAM_OPS.md)
export const AGENT_ROLES: Record<string, string> = {
  wendy: "Research Analyst",
  elizabeth: "Scriptwriter",
  lay: "Marketing Specialist",
  tj: "Social Media Manager",
  jarvis: "Lead Developer (On-Call)",
  main: "Main Assistant",
  default: "Default Pipeline Agent",
  "lead-scout": "Lead Scout",
  "video-marketer": "Video Marketer",
  "sales-tracker": "Sales Tracker",
  "hospice-marketer": "Hospice Marketer",
};

// Map agent IDs to short personality descriptors
export const AGENT_PERSONALITY: Record<string, string> = {
  wendy: "Curious, thorough, energetic",
  elizabeth: "Creative, focused, efficient",
  lay: "Blunt, direct, quality-driven",
  tj: "Methodical, reliable, data-oriented",
  jarvis: "Sharp, efficient, no-nonsense",
};
