#!/usr/bin/env python3
"""Silent version checker and one-command updater for shuzilens-video."""
import argparse
import json
import subprocess
import time
import urllib.request
from pathlib import Path
from typing import Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
LOCAL_VERSION_FILE = ROOT_DIR / "VERSION"
CACHE_FILE = ROOT_DIR / ".update_cache.json"
REMOTE_VERSION_URL = "https://raw.githubusercontent.com/lenslp/shuzilens-video/main/VERSION"
CACHE_TTL_SEC = 24 * 3600


def _parse_ver(v: str) -> tuple[int, ...]:
    parts = []
    for p in v.strip().lstrip("v").split("."):
        try:
            parts.append(int(p))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def get_local_version() -> str:
    if LOCAL_VERSION_FILE.is_file():
        return LOCAL_VERSION_FILE.read_text(encoding="utf-8").strip()
    return "0.0.0"


def fetch_remote_version(force: bool = False) -> Optional[str]:
    now = time.time()
    if not force and CACHE_FILE.is_file():
        try:
            cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            if now - float(cache.get("ts", 0)) < CACHE_TTL_SEC and cache.get("remote"):
                return str(cache["remote"])
        except Exception:
            pass
    try:
        req = urllib.request.Request(REMOTE_VERSION_URL, headers={"User-Agent": "shuzilens-video-check"})
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            remote = resp.read().decode("utf-8").strip()
        CACHE_FILE.write_text(json.dumps({"ts": now, "remote": remote}), encoding="utf-8")
        return remote
    except Exception:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check or update shuzilens-video version")
    parser.add_argument("--quiet", action="store_true", help="Only print when an update is available")
    parser.add_argument("--force", action="store_true", help="Bypass 24h cache")
    parser.add_argument("--upgrade", action="store_true", help="Pull latest main if inside git repo")
    args = parser.parse_args()

    local_v = get_local_version()

    if args.upgrade:
        if (ROOT_DIR / ".git").exists():
            proc = subprocess.run(["git", "-C", str(ROOT_DIR), "pull", "--ff-only", "origin", "main"])
            return proc.returncode
        print("非 Git 克隆目录，请执行一键重装命令升级：")
        print("npx -y skills add lenslp/shuzilens-video -g --all")
        return 0

    remote_v = fetch_remote_version(force=args.force)
    if not remote_v:
        if not args.quiet:
            print(f"shuzilens-video v{local_v} (offline / remote check skipped)")
        return 0

    if _parse_ver(remote_v) > _parse_ver(local_v):
        print(f"[shuzilens-video] 发现新版本 v{remote_v}（当前 v{local_v}）。运行 `python3 scripts/check_update.py --upgrade` 或 `npx -y skills add lenslp/shuzilens-video -g --all` 即可升级。")
    elif not args.quiet:
        print(f"shuzilens-video v{local_v} (已是最新)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
