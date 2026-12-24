#!/usr/bin/env bash
# Thin wrapper around deploy/push_space.py (the Python SDK handles auth cleanly).
#
# Usage:
#   HF_TOKEN=hf_xxxxxxxx ./deploy/push_space.sh
#
# Token with Write access to Spaces: https://huggingface.co/settings/tokens/new
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ -z "${HF_TOKEN:-}" && -z "${1:-}" ]]; then
  echo "ERROR: set HF_TOKEN (Write scope) first:" >&2
  echo "  HF_TOKEN=hf_xxx ./deploy/push_space.sh" >&2
  exit 1
fi

export HF_TOKEN="${HF_TOKEN:-$1}"
exec "$ROOT/venv/bin/python" "$ROOT/deploy/push_space.py"
