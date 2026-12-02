#!/usr/bin/env python3
"""Check and optionally fix integrated loudness (LUFS) & true peak (dBTP) of final MP4.

Usage:
  python3 loudness.py final.mp4
  python3 loudness.py final.mp4 --fix [--target -9.5]
"""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import time

MIN_LUFS, TP_LIMIT = -10.5, -1.0


def measure(path: pathlib.Path) -> tuple[float | None, float | None]:
    err = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-i", str(path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    if not i or not tp:
        return None, None
    return float(i[-1]), float(tp[-1])


def check(path: pathlib.Path) -> tuple[float | None, float | None]:
    i, tp = measure(path)
    if i is None:
        print("  响度：测不出（静音或无音轨），跳过")
        return None, None
    print(f"  响度 {i:.1f} LUFS / 真峰值 {tp:.1f} dBTP")
    if i < MIN_LUFS:
        print(f"  ⚠ 低于 {MIN_LUFS} LUFS。如需补偿增益，可运行：python3 scripts/loudness.py \"{path}\" --fix")
    if tp > TP_LIMIT:
        print(f"  ⚠ 真峰值 {tp:.1f} dBTP 超过上限 {TP_LIMIT} dBTP，请检查混音限幅")
    return i, tp


def fix(path: pathlib.Path, target: float = -9.5) -> None:
    path = path.resolve()
    i, tp = measure(path)
    if i is None or tp is None:
        sys.exit("测不出响度，不处理")
    gain = round(min(target - i, (TP_LIMIT - 0.3) - tp), 1)
    if gain < 0.3:
        print(f"  响度 {i:.1f} / 真峰值 {tp:.1f}，可补空间不足 0.3 dB，不处理")
        return
    old_dir = path.parent / "old"
    old_dir.mkdir(parents=True, exist_ok=True)
    keep = old_dir / f"{path.stem}.pregain-{time.strftime('%m%d-%H%M%S')}{path.suffix}"
    tmp = path.with_name(f"{path.stem}.gain-tmp{path.suffix}")
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(path),
            "-map", "0:v", "-map", "0:a", "-c:v", "copy",
            "-af", f"volume={gain}dB", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(tmp),
        ],
        check=True,
    )
    i2, tp2 = measure(tmp)
    if tp2 is None or tp2 > TP_LIMIT:
        tmp.unlink(missing_ok=True)
        sys.exit(f"补增益后真峰值 {tp2} dBTP 超过 {TP_LIMIT}，已放弃，原片未改")
    shutil.copy2(path, keep)
    shutil.move(tmp, path)
    side = path.with_suffix(".bgm.json")
    if side.exists():
        rec = json.loads(side.read_text(encoding="utf-8"))
        rec.setdefault("postGain", []).append(
            {
                "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "gainDb": gain,
                "before": {"lufs": i, "tp": tp},
                "after": {"lufs": i2, "tp": tp2},
                "pregainCopy": str(keep),
                "outputSha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
        side.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  响度 {i:.1f} → {i2:.1f} LUFS（+{gain} dB），真峰值 {tp2:.1f} dBTP；原片备份至 {keep}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Check or normalize final video integrated loudness (LUFS)")
    ap.add_argument("video", type=pathlib.Path)
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--target", type=float, default=-9.5)
    args = ap.parse_args()
    if args.fix:
        fix(args.video, args.target)
    else:
        check(args.video)
