#!/usr/bin/env bash
# OpenClaw Video Idea Pipeline – setup script for macOS
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO_DIR"

echo "🎬 OpenClaw Video Idea Pipeline – Setup"
echo "========================================="
echo ""

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
MAJOR=$(echo "$PYTHON_VERSION" | cut -d. -f1)
MINOR=$(echo "$PYTHON_VERSION" | cut -d. -f2)

if [[ "$MAJOR" -lt 3 ]] || [[ "$MAJOR" -eq 3 && "$MINOR" -lt 11 ]]; then
    echo "❌ Python 3.11+ is required (found $PYTHON_VERSION)"
    exit 1
fi
echo "✅ Python $PYTHON_VERSION"

# Create virtual environment if it doesn't exist
if [[ ! -d ".venv" ]]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

echo "📦 Activating virtual environment..."
source .venv/bin/activate

echo "📦 Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -e ".[dev]"

# Create data directory
mkdir -p data

# Copy .env if it doesn't exist
if [[ ! -f ".env" ]]; then
    echo "📋 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env and fill in your API keys!"
else
    echo "✅ .env already exists"
fi

echo ""
echo "========================================="
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env with your API keys"
echo "  2. Run: source .venv/bin/activate"
echo "  3. Start: python -m video_idea_pipeline.main"
echo "  4. Or use CLI: openclaw-video --help"
echo ""
echo "Run tests: pytest tests/ -v"
