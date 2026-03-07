import { NextResponse } from "next/server";
import {
  loadAgents,
  loadCronJobs,
  loadCronRunHistory,
  loadPipelineState,
  loadLogs,
  loadProcesses,
  checkGateway,
  buildTeams,
  aggregateTokenUsage,
} from "@/lib/openclaw";
import type { DashboardData, DashboardStats } from "@/lib/types";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    // Load all data in parallel
    const [jobs, logs, processes, gateway, pipeline, runs] = await Promise.all([
      loadCronJobs(),
      loadLogs(),
      loadProcesses(),
      checkGateway(),
      loadPipelineState(),
      loadCronRunHistory(undefined, 200),
    ]);

    // Load agents with cron context for status detection
    const agents = await loadAgents(jobs);
    const teams = buildTeams(agents);
    const tokenUsage = aggregateTokenUsage(runs);

    const stats: DashboardStats = {
      totalAgents: agents.length,
      activeAgents: agents.filter((a) => a.status === "active").length,
      onlineAgents: agents.filter(
        (a) => a.status === "active" || a.status === "online"
      ).length,
      cronJobs: jobs.length,
      runningJobs: jobs.filter(
        (j) => j.state?.lastRunStatus === "running"
      ).length,
      failedJobs: jobs.filter(
        (j) => j.state?.lastStatus === "error" || j.state?.consecutiveErrors
      ).length,
      totalTokensToday: tokenUsage.total,
      pipelineRuns: runs.filter((r) => r.action === "finished").length,
    };

    const data: DashboardData = {
      ok: true,
      time: new Date().toISOString(),
      agents,
      teams,
      jobs,
      processes,
      logs,
      gateway,
      pipeline,
      stats,
    };

    return NextResponse.json(data);
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : "Unknown error";
    return NextResponse.json(
      { ok: false, error: message } as Partial<DashboardData>,
      { status: 500 }
    );
  }
}
