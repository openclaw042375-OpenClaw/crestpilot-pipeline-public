#!/bin/bash
# Phase 1 Claude Skills Import Script
# Purpose: Copy selected skills from Claude-skills repo to OpenClaw workspace
# Author: rasco (Implementer subagent)
# Date: 2026-03-08

set -e  # Exit on error

# Configuration
SOURCE_ROOT="/Users/openclaw/Documents/Claude-skills/Claude-skills"
DEST_ROOT="/Users/openclaw/.openclaw/workspace/skills/imported-claude-skills"
FORCE_OVERWRITE=false

# Parse arguments
while [[ $# -gt 0 ]]; do
  case $1 in
    --force)
      FORCE_OVERWRITE=true
      shift
      ;;
    *)
      echo "Unknown option: $1"
      echo "Usage: $0 [--force]"
      exit 1
      ;;
  esac
done

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  Phase 1 Claude Skills Import${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo "Source: $SOURCE_ROOT"
echo "Destination: $DEST_ROOT"
echo "Force overwrite: $FORCE_OVERWRITE"
echo ""

# Verify source exists
if [ ! -d "$SOURCE_ROOT" ]; then
  echo -e "${RED}ERROR: Source directory not found: $SOURCE_ROOT${NC}"
  exit 1
fi

# Create destination directory
mkdir -p "$DEST_ROOT"

# Define skill mappings (source_path:destination_name)
declare -a SKILLS=(
  "marketing-skill/content-production:content-production"
  "marketing-skill/copywriting:copywriting"
  "marketing-skill/social-media-manager:social-media-manager"
  "marketing-skill/ad-creative:ad-creative"
  "marketing-skill/email-sequence:email-sequence"
  "marketing-skill/cold-email:cold-email"
  "marketing-skill/ai-seo:ai-seo"
  "marketing-skill/programmatic-seo:programmatic-seo"
  "business-growth/revenue-operations:revenue-operations"
  "business-growth/customer-success-manager:customer-success-manager"
  "ra-qm-team/quality-manager-qms-iso13485:quality-manager-qms-iso13485"
  "ra-qm-team/regulatory-affairs-head:regulatory-affairs-head"
)

# Track results
TOTAL=${#SKILLS[@]}
SUCCESS=0
SKIPPED=0
FAILED=0

echo -e "${BLUE}Importing $TOTAL skills...${NC}"
echo ""

# Import each skill
for skill_mapping in "${SKILLS[@]}"; do
  IFS=':' read -r source_path dest_name <<< "$skill_mapping"
  
  SOURCE_DIR="$SOURCE_ROOT/$source_path"
  DEST_DIR="$DEST_ROOT/$dest_name"
  
  echo -n "→ $dest_name ... "
  
  # Check if source exists
  if [ ! -d "$SOURCE_DIR" ]; then
    echo -e "${RED}FAILED (source not found)${NC}"
    ((FAILED++))
    continue
  fi
  
  # Check if destination exists
  if [ -d "$DEST_DIR" ]; then
    if [ "$FORCE_OVERWRITE" = true ]; then
      echo -e "${YELLOW}overwriting${NC}"
      rm -rf "$DEST_DIR"
    else
      echo -e "${YELLOW}SKIPPED (already exists, use --force to overwrite)${NC}"
      ((SKIPPED++))
      continue
    fi
  fi
  
  # Copy the skill
  if cp -r "$SOURCE_DIR" "$DEST_DIR"; then
    echo -e "${GREEN}✓ imported${NC}"
    ((SUCCESS++))
  else
    echo -e "${RED}FAILED (copy error)${NC}"
    ((FAILED++))
  fi
done

echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  Import Summary${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo "Total skills:    $TOTAL"
echo -e "${GREEN}Imported:        $SUCCESS${NC}"
echo -e "${YELLOW}Skipped:         $SKIPPED${NC}"
echo -e "${RED}Failed:          $FAILED${NC}"
echo ""

# List imported skills
if [ $SUCCESS -gt 0 ]; then
  echo "Imported skills location:"
  echo "  $DEST_ROOT"
  echo ""
  echo "Imported skill directories:"
  ls -1 "$DEST_ROOT" 2>/dev/null | sed 's/^/  - /'
  echo ""
fi

# Exit code
if [ $FAILED -gt 0 ]; then
  echo -e "${RED}Import completed with errors.${NC}"
  exit 1
elif [ $SKIPPED -eq $TOTAL ]; then
  echo -e "${YELLOW}All skills already exist. Use --force to overwrite.${NC}"
  exit 0
else
  echo -e "${GREEN}Import completed successfully!${NC}"
  exit 0
fi
