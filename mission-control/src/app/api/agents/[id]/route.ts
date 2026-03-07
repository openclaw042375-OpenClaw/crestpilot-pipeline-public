import { NextRequest, NextResponse } from "next/server";
import { loadAgentDetail, loadCronJobs } from "@/lib/openclaw";

export const dynamic = "force-dynamic";

export async function GET(
  _req: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params;
    const jobs = await loadCronJobs();
    const detail = await loadAgentDetail(id, jobs);
    if (!detail) {
      return NextResponse.json(
        { ok: false, error: `Agent "${id}" not found` },
        { status: 404 }
      );
    }
    return NextResponse.json({ ok: true, agent: detail });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json({ ok: false, error: message }, { status: 500 });
  }
}
