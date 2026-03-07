import { NextResponse } from "next/server";
import { execFile } from "child_process";
import { promisify } from "util";

const execFileAsync = promisify(execFile);

export async function POST() {
  try {
    const { stdout, stderr } = await execFileAsync("pkill", [
      "-f",
      "run_pipeline.sh|run_script_pipeline.sh",
    ]).catch(() => ({ stdout: "", stderr: "" }));
    return NextResponse.json({ ok: true, stdout, stderr });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json({ ok: false, error: message }, { status: 500 });
  }
}
