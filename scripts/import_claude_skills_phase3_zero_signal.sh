#!/usr/bin/env bash
# import_claude_skills_phase3_zero_signal.sh
# Import 12 selected Claude skills for Zero Signal News automation
# Usage: ./scripts/import_claude_skills_phase3_zero_signal.sh [--force]

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Paths
SOURCE_REPO="/Users/openclaw/Documents/Claude-skills/Claude-skills"
TARGET_DIR="skills/imported-claude-skills-zero-signal"
WORKSPACE="/Users/openclaw/.openclaw/workspace"

# Change to workspace directory
cd "$WORKSPACE" || exit 1

# Parse arguments
FORCE=false
if [[ "${1:-}" == "--force" ]]; then
    FORCE=true
    echo -e "${YELLOW}⚠️  Force mode enabled - will overwrite existing skills${NC}"
fi

# Validate source repository exists
if [[ ! -d "$SOURCE_REPO" ]]; then
    echo -e "${RED}❌ Error: Source repository not found at $SOURCE_REPO${NC}"
    exit 1
fi

# Create target directory
mkdir -p "$TARGET_DIR"

# Skill definitions: source_path|target_name
SKILLS=(
    "marketing-skill/content-strategy|content-strategy"
    "marketing-skill/content-production|content-production"
    "marketing-skill/copy-editing|copy-editing"
    "marketing-skill/ai-seo|ai-seo"
    "marketing-skill/social-content|social-content"
    "marketing-skill/email-sequence|email-sequence"
    "marketing-skill/social-media-manager|social-media-manager"
    "marketing-skill/schema-markup|schema-markup"
    "marketing-skill/landing-page-generator|landing-page-generator"
    "product-team/competitive-teardown|competitive-teardown"
    "c-level-advisor/competitive-intel|competitive-intel"
    "business-growth/contract-and-proposal-writer|contract-and-proposal-writer"
)

# Import counters
SUCCESS=0
SKIPPED=0
FAILED=0

echo "======================================"
echo "Phase 3 Zero Signal News Skill Import"
echo "======================================"
echo "Source: $SOURCE_REPO"
echo "Target: $TARGET_DIR"
echo "Skills to import: ${#SKILLS[@]}"
echo ""

# Import each skill
for skill_def in "${SKILLS[@]}"; do
    IFS='|' read -r source_path target_name <<< "$skill_def"
    
    SOURCE_PATH="$SOURCE_REPO/$source_path"
    TARGET_PATH="$TARGET_DIR/$target_name"
    
    echo -n "Importing $target_name ... "
    
    # Check if source exists
    if [[ ! -d "$SOURCE_PATH" ]]; then
        echo -e "${RED}FAILED${NC} (source not found)"
        ((FAILED++))
        continue
    fi
    
    # Check if SKILL.md exists in source
    if [[ ! -f "$SOURCE_PATH/SKILL.md" ]]; then
        echo -e "${RED}FAILED${NC} (no SKILL.md in source)"
        ((FAILED++))
        continue
    fi
    
    # Check if target already exists
    if [[ -d "$TARGET_PATH" ]] && [[ "$FORCE" == false ]]; then
        echo -e "${YELLOW}SKIPPED${NC} (already exists, use --force to overwrite)"
        ((SKIPPED++))
        continue
    fi
    
    # Remove existing target if --force
    if [[ -d "$TARGET_PATH" ]] && [[ "$FORCE" == true ]]; then
        rm -rf "$TARGET_PATH"
    fi
    
    # Copy skill directory
    cp -r "$SOURCE_PATH" "$TARGET_PATH"
    
    # Validate copy
    if [[ -f "$TARGET_PATH/SKILL.md" ]]; then
        echo -e "${GREEN}SUCCESS${NC}"
        ((SUCCESS++))
    else
        echo -e "${RED}FAILED${NC} (copy validation failed)"
        ((FAILED++))
    fi
done

echo ""
echo "======================================"
echo "Import Summary"
echo "======================================"
echo -e "✅ Success: ${GREEN}$SUCCESS${NC}"
echo -e "⏭️  Skipped: ${YELLOW}$SKIPPED${NC}"
echo -e "❌ Failed:  ${RED}$FAILED${NC}"
echo ""

# Final validation
IMPORTED_COUNT=$(find "$TARGET_DIR" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')
SKILL_MD_COUNT=$(find "$TARGET_DIR" -name "SKILL.md" | wc -l | tr -d ' ')

echo "Validation:"
echo "  Total directories in target: $IMPORTED_COUNT"
echo "  Total SKILL.md files found: $SKILL_MD_COUNT"
echo ""

if [[ "$IMPORTED_COUNT" -eq 12 ]] && [[ "$SKILL_MD_COUNT" -eq 12 ]]; then
    echo -e "${GREEN}✅ Import validation PASSED${NC}"
    exit 0
elif [[ "$SUCCESS" -gt 0 ]] && [[ "$FAILED" -eq 0 ]]; then
    echo -e "${YELLOW}⚠️  Import completed with some skills skipped${NC}"
    exit 0
else
    echo -e "${RED}❌ Import validation FAILED${NC}"
    exit 1
fi
