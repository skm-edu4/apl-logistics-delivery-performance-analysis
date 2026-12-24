#!/usr/bin/env bash
# Assemble the Hugging Face Space payload from the project sources.
# Run before pushing to the Space repository:  ./deploy/build_space.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SPACE="$ROOT/deploy/hf_space"

mkdir -p "$SPACE/data" "$SPACE/outputs" "$SPACE/.streamlit"

cp "$ROOT/app/app.py"                     "$SPACE/app.py"
cp "$ROOT/requirements.txt"               "$SPACE/requirements.txt"
cp "$ROOT/outputs/kpis.json"              "$SPACE/outputs/kpis.json"

# remove the stale nested layout from earlier builds
rm -rf "$SPACE/app"

# .streamlit/config.toml already lives inside deploy/hf_space/ — nothing to copy.

# The app reads data/apl_logistics_clean.csv first and falls back to the .gz copy.
if [[ -f "$ROOT/data/apl_logistics_clean.csv.gz" ]]; then
  cp "$ROOT/data/apl_logistics_clean.csv.gz" "$SPACE/data/"
else
  echo "ERROR: data/apl_logistics_clean.csv.gz not found — run: python src/clean.py" >&2
  exit 1
fi

echo "Space payload assembled at $SPACE"
du -sh "$SPACE"
find "$SPACE" -type f -not -path "*/.git/*" | sed "s|$SPACE/|  |"
