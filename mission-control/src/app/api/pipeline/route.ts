import { NextResponse } from "next/server";
import { loadPipelineState, loadPipelineOutputs } from "@/lib/openclaw";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const [state, outputs] = await Promise.all([
      loadPipelineState(),
      loadPipelineOutputs(10),
    ]);
    return NextResponse.json({ ok: true, state, outputs });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json({ ok: false, error: message }, { status: 500 });
  }
}
