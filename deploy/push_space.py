#!/usr/bin/env python3
"""
Deploy the dashboard to a Hugging Face Space.

Usage:
    HF_TOKEN=hf_xxx python deploy/push_space.py

The token needs **Write** access to Spaces:
https://huggingface.co/settings/tokens/new  →  Fine-grained  →  Write  →  Spaces
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPACE_DIR = ROOT / "deploy" / "hf_space"
OWNER = "skm-edu"                                   # Hugging Face username
NAME = "apl-logistics-delivery-performance"
REPO_ID = f"{OWNER}/{NAME}"
REPO_URL = f"https://huggingface.co/spaces/{REPO_ID}"
LIVE_URL = f"https://{OWNER}-{NAME}.hf.space"


def sh(*args: str) -> None:
    subprocess.run(args, check=True, cwd=ROOT)


def http_status(url: str, timeout: int = 15) -> str:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return str(r.status)
    except urllib.error.HTTPError as e:
        return str(e.code)
    except Exception:
        return "000"


def space_stage(repo_id: str, token: str) -> str:
    req = urllib.request.Request(
        f"https://huggingface.co/api/spaces/{repo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        import json

        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode())
        return str(((data.get("runtime") or {}).get("stage")) or "?")
    except Exception:
        return "?"


def main() -> int:
    token = os.environ.get("HF_TOKEN") or (sys.argv[1] if len(sys.argv) > 1 else "")
    if not token.startswith("hf_"):
        print("ERROR: set HF_TOKEN (must start with hf_)", file=sys.stderr)
        return 1

    # ---------------------------------------------------------- 1. payload
    print("==> [1/4] assembling Space payload")
    sh(str(ROOT / "deploy" / "build_space.sh"))

    from huggingface_hub import HfApi

    api = HfApi(token=token)

    who = api.whoami()
    print(f"      authenticated as: {who.get('name')} ({who.get('fullname')})")

    # ---------------------------------------------------------- 2. create
    print(f"==> [2/4] creating Space {REPO_ID}")
    api.create_repo(
        repo_id=REPO_ID,
        repo_type="space",
        space_sdk="streamlit",
        space_hardware="cpu-basic",
        exist_ok=True,
    )
    print(f"      {REPO_URL}")

    # ---------------------------------------------------------- 3. upload
    print("==> [3/4] uploading files")
    api.upload_folder(
        folder_path=str(SPACE_DIR),
        repo_id=REPO_ID,
        repo_type="space",
        commit_message="APL Logistics — Delivery Performance & Delay Risk dashboard",
    )
    for f in sorted(SPACE_DIR.rglob("*")):
        if f.is_file() and ".git" not in f.parts:
            print(f"      {f.relative_to(SPACE_DIR)}")

    # ---------------------------------------------------------- 4. wait
    print("==> [4/4] waiting for the Space to build")
    for attempt in range(1, 81):
        health = http_status(f"{LIVE_URL}/_stcore/health")
        stage = space_stage(REPO_ID, token)
        print(f"      attempt {attempt:02d}  health={health}  stage={stage}")
        if health == "200":
            print("\n✅  DEPLOYED SUCCESSFULLY")
            print(f"      Space : {REPO_URL}")
            print(f"      Live  : {LIVE_URL}")
            return 0
        if stage in {"BUILD_ERROR", "APP_CRASHED", "PAUSED", "STOPPED"}:
            print(f"\n❌  Space failed: stage={stage}", file=sys.stderr)
            print(f"      Check runtime logs: {REPO_URL} → Logs tab", file=sys.stderr)
            return 1
        time.sleep(15)

    print(f"\n⚠️  Timed out — check {REPO_URL}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
