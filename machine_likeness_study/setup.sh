#!/bin/bash
# Machine-Likeness Study — One-click environment setup
# Run once: bash setup.sh

set -e  # stop immediately on any error

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"

echo ""
echo "=== Machine-Likeness Study: Environment Setup ==="
echo "Project directory: $PROJECT_DIR"
echo ""

# ── Step 1: create virtual environment ────────────────────────────────────────
if [ -d "$VENV_DIR" ]; then
  echo "[1/4] Virtual environment already exists — skipping creation."
else
  echo "[1/4] Creating virtual environment at .venv ..."
  python3 -m venv "$VENV_DIR"
  echo "      Done."
fi

# ── Step 2: activate ──────────────────────────────────────────────────────────
echo "[2/4] Activating virtual environment ..."
source "$VENV_DIR/bin/activate"
echo "      Python: $(which python3)"

# ── Step 3: install packages ──────────────────────────────────────────────────
echo "[3/4] Installing packages ..."
pip install --quiet --upgrade pip
pip install --quiet openai anthropic google-generativeai
echo "      Installed: openai  anthropic  google-generativeai"

# ── Step 4: sanity check ──────────────────────────────────────────────────────
echo "[4/4] Sanity check ..."
python3 -c "import openai, anthropic, google.generativeai; print('      All packages importable.')"

echo ""
echo "=== Setup complete ==="
echo ""
echo "Next steps:"
echo "  1. Activate the environment (each new terminal session):"
echo "     source .venv/bin/activate"
echo ""
echo "  2. Set your API keys (replace with real keys):"
echo "     export OPENAI_API_KEY='sk-...'"
echo "     export ANTHROPIC_API_KEY='sk-ant-...'"
echo "     export GOOGLE_API_KEY='AIza...'"
echo ""
echo "  3. Run the pilot:"
echo "     python scripts/run_elicitation.py --pilot --dry-run   # preview"
echo "     python scripts/run_elicitation.py --pilot             # execute"
echo ""
