import { NextRequest, NextResponse } from "next/server";
import { execFile } from "child_process";
import { promisify } from "util";

const execFileAsync = promisify(execFile);

export async function POST(req: NextRequest) {
  const { id } = await req.json();
  if (!id || typeof id !== "string") {
    return NextResponse.json({ ok: false, error: "id required" }, { status: 400 });
  }
  // Validate id is a UUID pattern to prevent injection
  if (!/^[a-f0-9-]{36}$/i.test(id)) {
    return NextResponse.json({ ok: false, error: "invalid job id format" }, { status: 400 });
  }
  try {
    const { stdout, stderr } = await execFileAsync(
      "openclaw",
      ["cron", "run", id, "--expect-final", "--timeout", "600000"],
      { timeout: 620000 }
    );
    return NextResponse.json({ ok: true, stdout, stderr });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json({ ok: false, error: message }, { status: 500 });
  }
}
