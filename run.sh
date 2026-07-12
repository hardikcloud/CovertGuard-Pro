#!/usr/bin/env bash
# =============================================================
#  CovertGuard Pro - One-Click Launcher
#  Usage: ./run.sh
# =============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"

# --- Colors ---
RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
NC='\033[0m' # No Color

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║         ${BOLD}CovertGuard Pro v1.0.0${NC}${CYAN}                      ║${NC}"
echo -e "${CYAN}║    Encrypted Steganography Forensics Suite         ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════╝${NC}"
echo ""

# --- Check Python ---
PYTHON=""
for cmd in python3.13 python3.12 python3.11 python3.10 python3.9 python3.8 python3 python; do
    if command -v "$cmd" &>/dev/null; then
        PYTHON="$cmd"
        break
    fi
done

if [ -z "$PYTHON" ]; then
    echo -e "${RED}[ERROR] Python 3.8+ not found. Please install Python first.${NC}"
    exit 1
fi

echo -e "${CYAN}[*] Using Python: $PYTHON ($($PYTHON --version 2>&1))${NC}"

# --- Create venv if missing ---
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}[*] Creating virtual environment...${NC}"
    $PYTHON -m venv "$VENV_DIR"
    echo -e "${GREEN}[+] Virtual environment created.${NC}"
fi

# --- Activate venv ---
source "$VENV_DIR/bin/activate"

# --- Install dependencies ---
if ! python -c "import PIL, click, numpy" 2>/dev/null; then
    echo -e "${YELLOW}[*] Installing dependencies...${NC}"
    pip install -q -r "$SCRIPT_DIR/requirements.txt"
    pip install -q -e "$SCRIPT_DIR" 2>/dev/null || true
    echo -e "${GREEN}[+] Dependencies installed.${NC}"
fi

# --- Launch ---
echo -e "${GREEN}[*] Starting CovertGuard Pro...${NC}"
echo ""
python -m src.gui
