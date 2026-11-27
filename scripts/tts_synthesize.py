#!/usr/bin/env python3
"""Unified multi-provider TTS synthesizer (paid + free auto-fallback).

Outputs normalized 48kHz stereo MP3 clips and `vo_meta.json` with pause timestamps.

Auto-selection order (`--provider auto`, default):
  1. doubao      (if DOUBAO_TTS_API_KEY is set)
  2. openai      (if OPENAI_API_KEY is set)
  3. elevenlabs  (if ELEVENLABS_API_KEY is set)
  4. minimax     (if MINIMAX_API_KEY and MINIMAX_GROUP_ID are set)
  5. edge        (free, zero-key Microsoft Edge TTS fallback)
"""
import argparse
import asyncio
import base64
import json
import os
import subprocess
import sys
import urllib.request
import uuid
from pathlib import Path

DOUBAO_URL = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"

DEFAULT_SPEAKERS = {
    "doubao": "zh_male_liufei_uranus_bigtts",
    "openai": "onyx",
    "elevenlabs": "pNInz6obpgDQGcFmaJgB",
    "minimax": "male-qn-qingse",
    "edge": "zh-CN-YunxiNeural",
    "macos": "Tingting",
}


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


def resolve_provider(requested: str) -> str:
    if requested != "auto":
        if requested == "doubao" and not os.environ.get("DOUBAO_TTS_API_KEY"):
            print("Warning: DOUBAO_TTS_API_KEY not set, falling back to free edge-tts.", file=sys.stderr)
            return "edge"
        if requested == "openai" and not os.environ.get("OPENAI_API_KEY"):
            print("Warning: OPENAI_API_KEY not set, falling back to free edge-tts.", file=sys.stderr)
            return "edge"
        if requested == "elevenlabs" and not os.environ.get("ELEVENLABS_API_KEY"):
            print("Warning: ELEVENLABS_API_KEY not set, falling back to free edge-tts.", file=sys.stderr)
            return "edge"
        if requested == "minimax" and not (os.environ.get("MINIMAX_API_KEY") and os.environ.get("MINIMAX_GROUP_ID")):
            print("Warning: MINIMAX_API_KEY / MINIMAX_GROUP_ID not set, falling back to free edge-tts.", file=sys.stderr)
            return "edge"
        return requested

    if os.environ.get("DOUBAO_TTS_API_KEY"):
        return "doubao"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    if os.environ.get("ELEVENLABS_API_KEY"):
        return "elevenlabs"
    if os.environ.get("MINIMAX_API_KEY") and os.environ.get("MINIMAX_GROUP_ID"):
        return "minimax"
    return "edge"


def synth_doubao(text: str, raw_out: Path, speaker: str, speech_rate: int, uid: str) -> None:
    payload = {
        "user": {"uid": uid},
        "req_params": {
            "text": text,
            "speaker": speaker,
            "audio_params": {
                "format": "mp3",
                "sample_rate": 24000,
                "speech_rate": speech_rate,
                "enable_timestamp": True,
            },
        },
    }
    req = urllib.request.Request(
        DOUBAO_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-Api-Key": os.environ["DOUBAO_TTS_API_KEY"],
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
            raise RuntimeError(f"Doubao TTS error: {obj}")
        if obj.get("data"):
            chunks.append(base64.b64decode(obj["data"]))
    raw_out.write_bytes(b"".join(chunks))


def synth_openai(text: str, raw_out: Path, speaker: str, speech_rate: int) -> None:
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    speed = max(0.75, min(1.5, 1.0 + speech_rate * 0.02))
    payload = {
        "model": os.environ.get("OPENAI_TTS_MODEL", "gpt-4o-mini-tts"),
        "input": text,
        "voice": speaker,
        "response_format": "mp3",
        "speed": round(speed, 2),
    }
    req = urllib.request.Request(
        f"{base_url}/audio/speech",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        raw_out.write_bytes(resp.read())


def synth_elevenlabs(text: str, raw_out: Path, speaker: str) -> None:
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{speaker}"
    payload = {
        "text": text,
        "model_id": os.environ.get("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2"),
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "xi-api-key": os.environ["ELEVENLABS_API_KEY"],
            "Accept": "audio/mpeg",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        raw_out.write_bytes(resp.read())


def synth_minimax(text: str, raw_out: Path, speaker: str, speech_rate: int) -> None:
    group_id = os.environ["MINIMAX_GROUP_ID"]
    url = f"https://api.minimax.chat/v1/t2a_v2?GroupId={group_id}"
    speed = max(0.75, min(1.5, 1.0 + speech_rate * 0.02))
    payload = {
        "model": os.environ.get("MINIMAX_TTS_MODEL", "speech-02-hd"),
        "text": text,
        "stream": False,
        "voice_setting": {"voice_id": speaker, "speed": round(speed, 2), "vol": 1.0, "pitch": 0},
        "audio_setting": {"sample_rate": 32000, "bitrate": 128000, "format": "mp3"},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ['MINIMAX_API_KEY']}",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        obj = json.loads(resp.read().decode("utf-8"))
    audio_hex = (obj.get("data") or {}).get("audio")
    if not audio_hex:
        raise RuntimeError(f"MiniMax TTS error: {obj}")
    raw_out.write_bytes(bytes.fromhex(audio_hex))


def synth_edge(text: str, raw_out: Path, speaker: str, speech_rate: int) -> None:
    import edge_tts

    pct = max(-30, min(50, speech_rate * 2))
    rate_str = f"+{pct}%" if pct >= 0 else f"{pct}%"

    async def _run() -> None:
        comm = edge_tts.Communicate(text=text, voice=speaker, rate=rate_str)
        await comm.save(str(raw_out))

    asyncio.run(_run())


def synth_macos_say(text: str, raw_out: Path, speaker: str, speech_rate: int) -> None:
    wpm = max(140, min(260, 195 + speech_rate * 4))
    aiff_path = raw_out.with_suffix(".aiff")
    voice = speaker if speaker and not speaker.startswith("zh-CN-") else "Tingting"
    subprocess.run(
        ["say", "-v", voice, "-r", str(wpm), "-o", str(aiff_path), text],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(aiff_path), "-ar", "48000", "-ac", "2", str(raw_out)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    aiff_path.unlink(missing_ok=True)


def normalize_and_probe(raw_audio: Path, mp3_out: Path) -> tuple[float, list[dict]]:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_audio),
            "-af", "volume=8dB,alimiter=limit=0.92:attack=5:release=50",
            "-ar", "48000", "-ac", "2", "-b:a", "192k", str(mp3_out),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    dur = float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(mp3_out),
            ],
            text=True,
        ).strip()
    )
    return dur, detect_pauses(mp3_out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified TTS synthesizer (paid + free fallback).")
    parser.add_argument("--manifest", required=True, help="JSON list of {id, text} objects")
    parser.add_argument("--out-dir", required=True, help="Output directory for vo-*.mp3 and vo_meta.json")
    parser.add_argument("--provider", default="auto", choices=["auto", "doubao", "openai", "elevenlabs", "minimax", "edge", "macos"])
    parser.add_argument("--speaker", default="", help="Optional voice/speaker override")
    parser.add_argument("--speech-rate", type=int, default=6)
    parser.add_argument("--uid", default="shuzilens_video")
    args = parser.parse_args()

    provider = resolve_provider(args.provider)
    speaker = args.speaker or DEFAULT_SPEAKERS[provider]
    print(f"Using TTS provider: {provider} (speaker={speaker})")

    items = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {}

    for item in items:
        clip_id = item["id"]
        text = item["text"]
        raw_mp3 = out_dir / f"{clip_id}.raw.mp3"
        mp3 = out_dir / f"{clip_id}.mp3"

        if provider == "doubao":
            synth_doubao(text, raw_mp3, speaker, args.speech_rate, args.uid)
        elif provider == "openai":
            synth_openai(text, raw_mp3, speaker, args.speech_rate)
        elif provider == "elevenlabs":
            synth_elevenlabs(text, raw_mp3, speaker)
        elif provider == "minimax":
            synth_minimax(text, raw_mp3, speaker, args.speech_rate)
        elif provider == "macos":
            synth_macos_say(text, raw_mp3, speaker, args.speech_rate)
        else:
            try:
                synth_edge(text, raw_mp3, speaker, args.speech_rate)
            except Exception as exc:
                print(f"Warning: edge-tts failed ({exc}); falling back to offline macOS say.", file=sys.stderr)
                provider = "macos"
                speaker = DEFAULT_SPEAKERS["macos"]
                synth_macos_say(text, raw_mp3, speaker, args.speech_rate)

        dur, pauses = normalize_and_probe(raw_mp3, mp3)
        raw_mp3.unlink(missing_ok=True)
        meta[clip_id] = {"text": text, "duration": dur, "pauses": pauses, "provider": provider, "speaker": speaker}
        print(f"{clip_id}: {dur:.3f}s | pauses={[p['mid'] for p in pauses]}")

    (out_dir / "vo_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
