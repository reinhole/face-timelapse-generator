#!/usr/bin/env bash
# Activate the project venv and run the Face Timelapse Generator.
set -euo pipefail

cd "$(dirname "$0")"

# macOS scatters ._ AppleDouble metadata files on non-HFS drives (e.g. this exFAT SSD).
# They break matplotlib (via mediapipe) and would be mistaken for photos, so clean them first.
find . .. -name '._*' -delete 2>/dev/null || true

exec ./venv/bin/python main.py
