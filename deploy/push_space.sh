#!/usr/bin/env bash
# Deploy the dashboard to a Hugging Face Space.
#
# Usage:
#   HF_TOKEN=hf_xxxxxxxx ./deploy/push_space.sh
#
# The token needs "Write" scope: https://huggingface.co/settings/tokens/new
# (type: Fine-grained or Classic → Write). Never commit the token.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OWNER="skm-edu4"
NAME="apl-logistics-delivery-performance"
REPO_ID="$OWNER/$NAME"
SPACE_URL="https://huggingface.co/spaces/$REPO_ID"
LIVE_URL="https://${OWNER}-${NAME}.hf.space"

TOKEN="${HF_TOKEN:-${1:-}}"
if [[ -z "$TOKEN" ]]; then
  echo "ERROR: set HF_TOKEN (Write scope) first:" >&2
  echo "  HF_TOKEN=hf_xxx ./deploy/push_space.sh" >&2
  exit 1
fi

echo "==> 1/4 assembling Space payload"
"$ROOT/deploy/build_space.sh"

echo "==> 2/4 creating Space $REPO_ID (idempotent)"
HTTP_CODE=$(curl -sS -o /tmp/hf_space_resp.json -w "%{http_code}" \
  -X POST "https://huggingface.co/api/spaces/$REPO_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"sdk":"streamlit","visibility":"public","license":"mit"}' || true)
echo "    HTTP $HTTP_CODE"
if [[ "$HTTP_CODE" != "200" && "$HTTP_CODE" != "201" ]]; then
  echo "    $(head -c 300 /tmp/hf_space_resp.json)"
fi

echo "==> 3/4 pushing files"
cd "$ROOT/deploy/hf_space"
if [[ ! -d .git ]]; then
  git init -q -b main
fi
git config user.name "Sandeep Kumar Mahto"
git config user.email "skm.edu4@gmail.com"
git add -A
git -c user.name="Sandeep Kumar Mahto" -c user.email="skm.edu4@gmail.com" \
    commit -q -m "APL Logistics — Delivery Performance & Delay Risk dashboard" || true
# Auth via header so the token never appears in the remote URL or shell history.
git -c "http.extraHeader=Authorization: Bearer $TOKEN" \
    push -f "https://huggingface.co/spaces/$REPO_ID" main

echo "==> 4/4 waiting for the Space to build"
for i in $(seq 1 60); do
  HEALTH=$(curl -sS -o /dev/null -w "%{http_code}" --max-time 10 \
    "$LIVE_URL/_stcore/health" 2>/dev/null || echo "000")
  STAGE=$(curl -sS --max-time 10 \
    "https://huggingface.co/api/spaces/$REPO_ID" 2>/dev/null \
    | python3 -c "import sys,json;d=json.load(sys.stdin);print((d.get('runtime') or {}).get('stage','?'))" 2>/dev/null || echo "?")
  printf "    attempt %02d  health=%s  stage=%s\n" "$i" "$HEALTH" "$STAGE"
  if [[ "$HEALTH" == "200" ]]; then
    echo
    echo "✅  DEPLOYED"
    echo "    Space : $SPACE_URL"
    echo "    Live  : $LIVE_URL"
    exit 0
  fi
  if [[ "$STAGE" == "BUILD_ERROR" || "$STAGE" == "APP_CRASHED" || "$STAGE" == "PAUSED" ]]; then
    echo "❌  Space failed with stage=$STAGE"
    exit 1
  fi
  sleep 15
done

echo "⚠️  Timed out after 15 minutes — check $SPACE_URL"
exit 1
