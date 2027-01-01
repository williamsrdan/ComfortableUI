#!/bin/sh
# ComfortableUI Offline for macOS and Linux: opens ComfortableUI without Claude (no internet needed).
cd "$(dirname "$0")"
PY=""
PTR="$HOME/.comfortableui/config.json"
if [ -f "$PTR" ]; then PY=$(sed -n 's/.*"python": *"\([^"]*\)".*/\1/p' "$PTR" | head -1); fi
if [ -z "$PY" ] || [ ! -x "$PY" ]; then for c in "$HOME/Documents/ComfyUI/.venv/bin/python" "$HOME/ComfyUI/.venv/bin/python" "$HOME/ComfyUI/venv/bin/python"; do [ -x "$c" ] && PY="$c" && break; done; fi
[ -z "$PY" ] && PY=$(command -v python3 || command -v python)
if [ -z "$PY" ]; then echo "ComfortableUI Offline needs Python 3 — install it, or open ComfortableUI once in the Claude app."; exit 1; fi
nohup "$PY" cui_offline.py >/dev/null 2>&1 &
