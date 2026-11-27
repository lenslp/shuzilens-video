#!/usr/bin/env python3
"""Trim, loudness-calibrate, and VO-duck any input BGM track to 48kHz stereo AAC (.m4a).

Usage:
  python3 duck_bgm.py --src ~/Desktop/bgm.mp3 --out assets/audio/bgm.m4a \\
    --duration 74.5 --vo-windows '[[0.25,8.65],[9.25,20.41]]'
"""
import argparse
import json
import re
import subprocess
import wave
from pathlib import Path
import numpy as np


def measure_mean_db(src: str, duration: float) -> float:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-t", str(duration), "-i", src, "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", proc.stderr)
    return float(m.group(1)) if m else -14.0


def main() -> int:
    parser = argparse.ArgumentParser(description="Loudness-calibrate and duck BGM for VO clarity.")
    parser.add_argument("--src", required=True, help="Source audio file (mp3/wav/m4a)")
    parser.add_argument("--out", required=True, help="Output .m4a path")
    parser.add_argument("--duration", type=float, required=True, help="Total film duration in seconds")
    parser.add_argument("--vo-windows", required=True, help="JSON list of [start, end] pairs in seconds")
    parser.add_argument("--target-unducked-db", type=float, default=-22.3, help="Target un-ducked mean dB before track volume")
    parser.add_argument("--duck-ratio", type=float, default=0.54, help="Amplitude multiplier during VO windows")
    args = parser.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_in = out.with_suffix(".in.wav")
    tmp_out = out.with_suffix(".out.wav")

    sr = 48000
    n_samples = int(sr * args.duration)
    mean_db = measure_mean_db(args.src, args.duration)
    gain_db = args.target_unducked_db - mean_db
    base_gain = 10 ** (gain_db / 20.0)

    # Decode source to 48kHz stereo PCM (looping seamlessly if source is shorter than target duration)
    subprocess.run(
        [
            "ffmpeg", "-y", "-stream_loop", "-1", "-t", str(args.duration),
            "-i", args.src, "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le", str(tmp_in),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    with wave.open(str(tmp_in), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).reshape(-1, 2).astype(np.float64) / 32768.0
    if len(arr) < n_samples:
        arr = np.vstack([arr, np.zeros((n_samples - len(arr), 2), dtype=np.float64)])
    else:
        arr = arr[:n_samples]

    duck = np.ones(n_samples, dtype=np.float64)
    vo_windows = json.loads(args.vo_windows)
    for s0, s1 in vo_windows:
        i0 = max(0, int((float(s0) - 0.12) * sr))
        i1 = min(n_samples, int((float(s1) + 0.14) * sr))
        fade = int(0.18 * sr)
        seg_len = i1 - i0
        if seg_len > 2 * fade:
            curve = np.ones(seg_len) * args.duck_ratio
            curve[:fade] = np.linspace(1.0, args.duck_ratio, fade)
            curve[-fade:] = np.linspace(args.duck_ratio, 1.0, fade)
            duck[i0:i1] = np.minimum(duck[i0:i1], curve)

    fi = min(n_samples, int(0.40 * sr))
    fo = min(n_samples, int(1.80 * sr))
    if fi > 0:
        duck[:fi] *= np.linspace(0.0, 1.0, fi)
    if fo > 0:
        duck[-fo:] *= np.linspace(1.0, 0.0, fo)

    arr *= (base_gain * duck)[:, None]
    pcm = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16)

    with wave.open(str(tmp_out), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp_out), "-c:a", "aac", "-b:a", "192k", str(out)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp_in.unlink(missing_ok=True)
    tmp_out.unlink(missing_ok=True)
    print(f"Source mean={mean_db:.1f} dB, applied {gain_db:+.1f} dB + ducking -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
