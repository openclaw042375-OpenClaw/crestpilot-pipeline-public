import { NextRequest, NextResponse } from "next/server";
import { promisify } from "util";
import { exec as _exec } from "child_process";
const exec = promisify(_exec);

export async function POST(req: NextRequest) {
  const { id, cron, tz, enabled } = await req.json();
  if (!id) return NextResponse.json({ ok: false, error: "id required" }, { status: 400 });
  let cmd = `openclaw cron edit ${id}`;
  if (cron) cmd += ` --cron '${cron}'`;
  if (tz) cmd += ` --tz '${tz}'`;
  if (enabled === true) cmd += ` --enable`;
  if (enabled === false) cmd += ` --disable`;
  const { stdout, stderr } = await exec(`${cmd} --expect-final || true`);
  return NextResponse.json({ ok: true, stdout, stderr, cmd });
}
