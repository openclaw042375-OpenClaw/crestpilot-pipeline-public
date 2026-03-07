import { NextResponse } from "next/server";
import { loadAgents, loadCronJobs } from "@/lib/openclaw";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const jobs = await loadCronJobs();
    const agents = await loadAgents(jobs);
    return NextResponse.json({ ok: true, agents });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json({ ok: false, error: message }, { status: 500 });
  }
}
