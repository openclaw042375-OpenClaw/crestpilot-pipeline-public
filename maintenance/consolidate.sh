#!/bin/bash
# consolidate.sh - Nightly Memory Consolidation Script
# Runs at 2 AM ET via OpenClaw cron
# See MAINTENANCE.md for full specification

set -e  # Exit on error

WORKSPACE="/Users/openclaw/.openclaw/workspace"
MEMORY_DIR="$WORKSPACE/memory"
TODAY=$(date +%Y-%m-%d)
BACKUP_DIR="$MEMORY_DIR/_backups/$TODAY"
REPORT_DIR="$MEMORY_DIR/_reports"

echo "=== Memory Consolidation Started: $(date) ==="

# Pre-flight checks
echo "Running pre-flight checks..."

if [ ! -d "$MEMORY_DIR" ]; then
    echo "ERROR: memory/ directory does not exist"
    exit 1
fi

if [ ! -f "$WORKSPACE/MEMORY.md" ]; then
    echo "ERROR: MEMORY.md not found"
    exit 1
fi

if [ ! -f "$WORKSPACE/PROJECTS.md" ]; then
    echo "ERROR: PROJECTS.md not found"
    exit 1
fi

if [ ! -f "$MEMORY_DIR/$TODAY.md" ]; then
    echo "WARNING: Today's daily log ($TODAY.md) not found - creating empty file"
    touch "$MEMORY_DIR/$TODAY.md"
fi

# Step 1: Snapshot
echo "Step 1: Creating snapshot..."
mkdir -p "$BACKUP_DIR"
cp "$WORKSPACE/MEMORY.md" "$BACKUP_DIR/"
cp "$WORKSPACE/PROJECTS.md" "$BACKUP_DIR/"
cp "$MEMORY_DIR/$TODAY.md" "$BACKUP_DIR/" 2>/dev/null || true

# Prune old backups (keep last 14 days)
find "$MEMORY_DIR/_backups" -type d -mtime +14 -exec rm -rf {} + 2>/dev/null || true

echo "Snapshot complete: $BACKUP_DIR"

# Step 2-7: Placeholder for Python/agent implementation
echo "Step 2-7: TODO - Implement parse/dedupe/merge/quality checks/index rebuild"
echo "For now, this script creates snapshots and reports structure."
echo "Full implementation requires Python script or agent with memory access."

# Create report directory
mkdir -p "$REPORT_DIR"

# Write basic report
cat > "$REPORT_DIR/$TODAY.md" <<EOF
# Nightly Consolidation Report — $TODAY

## Status
✅ Snapshot created successfully
⚠️  Full consolidation logic not yet implemented

## Snapshot Location
\`$BACKUP_DIR\`

## Next Steps
Implement Steps 2-7 from MAINTENANCE.md:
- Parse daily logs
- Dedupe & merge facts
- Lifecycle maintenance
- Quality checks
- Index rebuild
- Detailed reporting

## Timestamp
Completed: $(date)
EOF

echo "=== Memory Consolidation Complete: $(date) ==="
echo "Report: $REPORT_DIR/$TODAY.md"
