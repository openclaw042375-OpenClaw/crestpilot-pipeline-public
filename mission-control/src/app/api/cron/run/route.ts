import { NextRequest, NextResponse } from "next/server";
import { promisify } from "util";
import { exec as _exec } from "child_process";
const exec = promisify(_exec);

export async function POST(req: NextRequest) {
  const { id } = await req.json();
  if (!id) return NextResponse.json({ ok: false, error: "id required" }, { status: 400 });
  const { stdout, stderr } = await exec(`openclaw cron run ${id} --expect-final --timeout 600000 || true`);
  return NextResponse.json({ ok: true, stdout, stderr });
}
