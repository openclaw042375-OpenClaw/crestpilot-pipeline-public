import { NextResponse } from "next/server";
import { promisify } from "util";
import { exec as _exec } from "child_process";
const exec = promisify(_exec);

export async function POST() {
  const { stdout, stderr } = await exec(`pkill -f 'run_pipeline.sh|run_script_pipeline.sh' || true`);
  return NextResponse.json({ ok: true, stdout, stderr });
}
