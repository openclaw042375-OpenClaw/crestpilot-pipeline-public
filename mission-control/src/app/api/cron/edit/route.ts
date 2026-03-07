import { NextRequest, NextResponse } from "next/server";
import { execFile } from "child_process";
import { promisify } from "util";

const execFileAsync = promisify(execFile);

export async function POST(req: NextRequest) {
  const { id, cron, tz, enabled } = await req.json();
  if (!id || typeof id !== "string") {
    return NextResponse.json({ ok: false, error: "id required" }, { status: 400 });
  }
  if (!/^[a-f0-9-]{36}$/i.test(id)) {
    return NextResponse.json({ ok: false, error: "invalid job id format" }, { status: 400 });
  }

  const args: string[] = ["cron", "edit", id];
  if (cron && typeof cron === "string") {
    // Validate cron expression (basic check: only safe chars)
    if (!/^[0-9*/, -]+$/.test(cron)) {
      return NextResponse.json({ ok: false, error: "invalid cron expression" }, { status: 400 });
    }
    args.push("--cron", cron);
  }
  if (tz && typeof tz === "string") {
    if (!/^[A-Za-z_/]+$/.test(tz)) {
      return NextResponse.json({ ok: false, error: "invalid timezone" }, { status: 400 });
    }
    args.push("--tz", tz);
  }
  if (enabled === true) args.push("--enable");
  if (enabled === false) args.push("--disable");
  args.push("--expect-final");

  try {
    const { stdout, stderr } = await execFileAsync("openclaw", args, {
      timeout: 15000,
    });
    return NextResponse.json({ ok: true, stdout, stderr });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json({ ok: false, error: message }, { status: 500 });
  }
}
