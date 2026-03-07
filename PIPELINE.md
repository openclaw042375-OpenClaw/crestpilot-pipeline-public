# ZeroSignal Content Pipeline v1 ⚡

**Sequence** (Wendy → Elizabeth → Tj → Lay):
1. **Wendy**: Research topic → structured findings + sources.
2. **Elizabeth**: Write SEO blog from Wendy's research.
3. **Tj**: Create social posts (IG/FB/LI/TikTok) from blog.
4. **Lay**: Build 30/60/90-day promo strategy from all above.

**Trigger Commands** (Router detects):
- `/pipeline [topic]` or `"Run full pipeline on [topic]"`
- Natural: `"Pipeline remote work tools"`, `"Full flow: AI productivity"`

**Flow Execution** (Main Supervisor):
- Spawn Wendy → Extract output.
- Pass to Elizabeth → Extract.
- Pass to Tj → Extract.
- Pass to Lay → Compile final report.
- Relay full pipeline output here.

**Manual Override**:
- `"Wendy → Elizabeth on [topic]"` → Partial chain.
- Single agents anytime.

**Outputs Stored**:
- Per-workspace: `pipeline/[topic-slug]/[agent]-output.md`

**Status**: Auto + manual ready.
