#!/usr/bin/env bash
# Installs and configures the project on Linux or macOS. It is safe to run it again.
#
#   ./install.sh          the page and the search
#   ./install.sh --ai     also downloads the model for Ollama
#   ./install.sh --dev    also the tools to test and to build the documentation
#
# Optional: VENV=../my-venv ./install.sh     PEV_MODEL=llama3.2:3b ./install.sh --ai
set -euo pipefail
cd "$(dirname "$0")"

VENV="${VENV:-.venv}"
MODEL="${PEV_MODEL:-qwen3.5:4b}"
ai=false dev=false
for option in "$@"; do
  case "$option" in
    --ai) ai=true ;;
    --dev) dev=true ;;
    -h|--help) sed -n '2,8s/^# \{0,1\}//p' "$0"; exit 0 ;;
    *) echo "Unknown option: $option. See ./install.sh --help" >&2; exit 2 ;;
  esac
done
step() { printf '\n==> %s\n' "$*"; }
stop() { printf '\nError: %s\n' "$*" >&2; exit 1; }

step "Checking Python"
PYTHON="${PYTHON:-python3}"
command -v "$PYTHON" >/dev/null || stop "Python was not found. Install version 3.11 or newer."
"$PYTHON" -c 'import sys; sys.exit(sys.version_info < (3, 11))' \
  || stop "Python 3.11 or newer is needed. Found: $("$PYTHON" --version)"
"$PYTHON" --version

step "Creating the virtual environment in $VENV"
[ -x "$VENV/bin/python" ] || "$PYTHON" -m venv "$VENV" \
  || stop "Could not create it. On Ubuntu, Debian or Mint: sudo apt install python3-venv"

step "Installing the packages"
"$VENV/bin/python" -m pip install --quiet --upgrade pip
"$VENV/bin/python" -m pip install --quiet -r requirements.txt
if $dev; then
  "$VENV/bin/python" -m pip install --quiet -e ".[dev,docs]"
else
  "$VENV/bin/python" -m pip install --quiet -e .
fi

step "Checking the catalog"
"$VENV/bin/pev" show
if [ ! -f excerpts.json ]; then
  "$VENV/bin/pev" excerpts || echo "No excerpts for now. The page works without them."
fi
if $dev; then "$VENV/bin/python" -m pytest -q; fi

if $ai; then
  step "Downloading the model $MODEL"
  command -v ollama >/dev/null \
    || stop "Ollama was not found. Install it from https://ollama.com/download and run again."
  ollama list >/dev/null 2>&1 || stop "Ollama is not running. Open it, or run: ollama serve"
  ollama pull "$MODEL"
fi

command="$VENV/bin/pev serve"
if [ "$MODEL" != "qwen3.5:4b" ]; then command="PEV_MODEL=$MODEL $command"; fi
step "Ready. To open the page, run:"
echo "  $command"
echo "  and open http://localhost:8020"
