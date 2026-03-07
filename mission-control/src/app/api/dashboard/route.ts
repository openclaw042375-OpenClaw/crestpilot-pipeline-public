import { NextResponse } from "next/server";
import { promisify } from "util";
import { exec as _exec } from "child_process";
import fs from "fs/promises";

const exec = promisify(_exec);
const ROOT = "/Users/openclaw/.openclaw/workspace";

export async function GET() {
  try {
    const [cronRaw, ocfgRaw, psRaw, logRaw] = await Promise.all([
      exec("openclaw cron list --json"),
      fs.readFile(`${ROOT}/openclaw.json`, "utf8"),
      exec("ps aux | grep -E 'run_pipeline.sh|next dev' | grep -v grep || true"),
      exec(`tail -n 120 ${ROOT}/logs/pipeline.log || true`),
    ]);

    const cron = JSON.parse(cronRaw.stdout || "{}");
    const ocfg = JSON.parse(ocfgRaw);
    const agents = (ocfg.agents?.list || []).map((a: any) => ({
      id: a.id,
      name: a.name,
      workspace: a.workspace,
      model: a.model?.primary || a.model || "default",
    }));

    return NextResponse.json({
      ok: true,
      time: new Date().toISOString(),
      jobs: cron.jobs || [],
      agents,
      processes: (psRaw.stdout || "").trim().split("\n").filter(Boolean),
      logs: (logRaw.stdout || "").split("\n"),
    });
  } catch (e: any) {
    return NextResponse.json({ ok: false, error: e.message }, { status: 500 });
  }
}
