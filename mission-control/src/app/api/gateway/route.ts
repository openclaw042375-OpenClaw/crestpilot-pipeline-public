import { NextResponse } from "next/server";
import { checkGateway } from "@/lib/openclaw";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const status = await checkGateway();
    return NextResponse.json({ ok: true, gateway: status });
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json({ ok: false, error: message }, { status: 500 });
  }
}
