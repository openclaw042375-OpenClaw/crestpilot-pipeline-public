import { NextRequest, NextResponse } from "next/server";
import { loadCronRunHistory } from "@/lib/openclaw";

export const dynamic = "force-dynamic";

export async function GET(req: NextRequest) {
  const { searchParams } = new URL(req.url);
  const jobId = searchParams.get("jobId") || undefined;
  const limit = parseInt(searchParams.get("limit") || "50", 10);

  try {
    const runs = await loadCronRunHistory(jobId, Math.min(limit, 200));
    return NextResponse.json({ ok: true, runs });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json({ ok: false, error: message }, { status: 500 });
  }
}
