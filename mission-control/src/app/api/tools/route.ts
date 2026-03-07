import { NextRequest, NextResponse } from "next/server";
import fs from "fs/promises";
const PATH = "/Users/openclaw/.openclaw/workspace/mission-control/data/tools.json";

async function readTools() {
  try { return JSON.parse(await fs.readFile(PATH, "utf8")); } catch { return []; }
}

export async function GET() {
  return NextResponse.json({ ok: true, tools: await readTools() });
}

export async function POST(req: NextRequest) {
  const body = await req.json();
  const tools = await readTools();
  const entry = { id: crypto.randomUUID(), createdAt: new Date().toISOString(), ...body };
  tools.push(entry);
  await fs.mkdir("/Users/openclaw/.openclaw/workspace/mission-control/data", { recursive: true });
  await fs.writeFile(PATH, JSON.stringify(tools, null, 2));
  return NextResponse.json({ ok: true, tool: entry });
}
