#!/usr/bin/env python3
"""Generate normalized 48kHz stereo Doubao TTS 2.0 clips from a JSON script manifest.

Usage:
  DOUBAO_TTS_API_KEY=... python3 tts_doubao.py --manifest script.json --out-dir assets/audio

Manifest JSON format:
  [
    {"id": "vo-01", "text": "..."},
    {"id": "vo-02", "text": "..."}
  ]
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.request
import uuid
from pathlib import Path

API_URL = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"


def detect_pauses(mp3_path: Path, noise_db: str = "-28dB", min_dur: float = 0.10) -> list[dict]:
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(mp3_path),
            "-af", f"silencedetect=noise={noise_db}:d={min_dur}",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    pauses = []
    cur_start = None
    for line in proc.stderr.splitlines():
        if "silence_start:" in line:
            try:
                cur_start = float(line.split("silence_start:")[1].strip().split()[0])
            except ValueError:
                cur_start = None
        elif "silence_end:" in line and cur_start is not None:
            try:
                part = line.split("silence_end:")[1].strip().split("|")[0].strip()
                end = float(part)
                pauses.append({"start": round(cur_start, 3), "end": round(end, 3), "mid": round((cur_start + end) / 2, 3)})
            except ValueError:
                pass
            cur_start = None
    return pauses


def main() -> int:
    parser = argparse.ArgumentParser(description="Synthesize Doubao TTS 2.0 clips.")
    parser.add_argument("--manifest", required=True, help="JSON list of {id, text} objects")
    parser.add_argument("--out-dir", required=True, help="Output directory for vo-*.mp3 and vo_meta.json")
    parser.add_argument("--speaker", default="zh_male_liufei_uranus_bigtts")
    parser.add_argument("--speech-rate", type=int, default=6)
    parser.add_argument("--uid", default="shuzilens_video")
    parser.add_argument("--api-key", default=os.environ.get("DOUBAO_TTS_API_KEY", ""))
    args = parser.parse_args()

    if not args.api_key:
        print("Error: set DOUBAO_TTS_API_KEY or pass --api-key", file=sys.stderr)
        return 1

    items = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {}

    for item in items:
        clip_id = item["id"]
        text = item["text"]
        payload = {
            "user": {"uid": args.uid},
            "req_params": {
                "text": text,
                "speaker": args.speaker,
                "audio_params": {
                    "format": "mp3",
                    "sample_rate": 24000,
                    "speech_rate": args.speech_rate,
                    "enable_timestamp": True,
                },
            },
        }
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "X-Api-Key": args.api_key,
                "X-Api-Resource-Id": "seed-tts-2.0",
                "X-Api-Request-Id": str(uuid.uuid4()),
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")

        chunks = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if obj.get("code", 0) not in (0, 20000000):
                raise RuntimeError(f"TTS error for {clip_id}: {obj}")
            if obj.get("data"):
                chunks.append(base64.b64decode(obj["data"]))

        raw_mp3 = out_dir / f"{clip_id}.raw.mp3"
        mp3 = out_dir / f"{clip_id}.mp3"
        raw_mp3.write_bytes(b"".join(chunks))

        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_mp3),
                "-af", "volume=8dB,alimiter=limit=0.92:attack=5:release=50",
                "-ar", "48000", "-ac", "2", "-b:a", "192k", str(mp3),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        raw_mp3.unlink(missing_ok=True)

        dur = float(
            subprocess.check_output(
                [
                    "ffprobe", "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(mp3),
                ],
                text=True,
            ).strip()
        )
        pauses = detect_pauses(mp3)
        meta[clip_id] = {"text": text, "duration": dur, "pauses": pauses}
        print(f"{clip_id}: {dur:.3f}s | pauses={[p['mid'] for p in pauses]}")

    (out_dir / "vo_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
