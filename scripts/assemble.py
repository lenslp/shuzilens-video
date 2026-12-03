#!/usr/bin/env python3
"""Assemble a multi-scene HyperFrames episode project from a storyboard JSON & SL-* components."""
import argparse
import json
import os
import re
import shutil
from pathlib import Path
from catalog import load_merged_items

ROOT_DIR = Path(__file__).resolve().parent.parent


def _load_env_file(env_path: Path) -> dict[str, str]:
    vals: dict[str, str] = {}
    if not env_path.is_file():
        return vals
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a HyperFrames episode from storyboard JSON")
    parser.add_argument("--storyboard", required=True, help="Path to storyboard JSON")
    parser.add_argument("--out-dir", required=True, help="Target HyperFrames episode directory")
    args = parser.parse_args()

    sb = json.loads(Path(args.storyboard).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir).resolve()
    (out_dir / "compositions").mkdir(parents=True, exist_ok=True)
    (out_dir / "assets" / "kit").mkdir(parents=True, exist_ok=True)
    (out_dir / "renders").mkdir(parents=True, exist_ok=True)

    # Copy shared kit & built-in SFX into episode so it is self-contained & editable
    for name in ("tokens.css", "props.js", "gsap.min.js"):
        shutil.copy2(ROOT_DIR / "library" / "kit" / name, out_dir / "assets" / "kit" / name)
    sfx_src = ROOT_DIR / "assets" / "sfx"
    if sfx_src.is_dir():
        shutil.copytree(sfx_src, out_dir / "assets" / "sfx", dirs_exist_ok=True)

    catalog = {i["id"]: i for i in load_merged_items()}

    env_cfg = {**_load_env_file(ROOT_DIR / ".env"), **_load_env_file(Path.cwd() / ".env")}
    theme = sb.get("theme", "studio-violet")
    title = sb.get("title", "ShuziLens Episode")
    brand = sb.get("brand") or os.environ.get("BRAND_NAME") or env_cfg.get("BRAND_NAME") or "YourChannel"
    badge = sb.get("badge") or os.environ.get("BRAND_BADGE") or env_cfg.get("BRAND_BADGE") or ""

    scenes = sb.get("scenes", [])
    cursor = 0.0
    scene_divs = []
    audio_tags = []
    caption_divs = []
    caption_cues = []

    for idx, sc in enumerate(scenes, 1):
        sid = sc.get("id", f"scene-{idx:02d}")
        comp_id = sc["component"]
        if comp_id not in catalog:
            raise SystemExit(f"Unknown component id: {comp_id}")
        comp_meta = catalog[comp_id]
        dur = float(sc.get("duration", comp_meta.get("duration", 5.0)))
        props = dict(sc.get("props", {}))
        props["theme"] = theme

        # Read source component HTML and convert to HyperFrames <template> sub-composition
        raw_html = (ROOT_DIR / comp_meta["file"]).read_text(encoding="utf-8")
        style_blocks = re.findall(r"<style[^>]*>.*?</style>", raw_html, flags=re.S | re.I)
        body_m = re.search(r"<body[^>]*>(.*?)</body>", raw_html, flags=re.S | re.I)
        body_inner = body_m.group(1) if body_m else raw_html
        body_inner = body_inner.replace(
            'class="sl-stage"',
            'style="position:relative;width:1920px;height:1080px;overflow:hidden;background:var(--sl-bg);color:var(--sl-ink);"',
        )
        # Ensure sub-composition id & duration match index.html and window.__timelines[sid]
        body_inner = re.sub(r'data-composition-id="[^"]+"', f'data-composition-id="{sid}"', body_inner, count=1)
        body_inner = re.sub(r'data-duration="[^"]+"', f'data-duration="{dur:.2f}"', body_inner, count=1)
        body_inner = re.sub(
            r'SLKit\.ensureTimeline\(\s*["\'][^"\']+["\']',
            f'SLKit.ensureTimeline("{sid}"',
            body_inner,
            count=1,
        )
        # Scope script inside IIFE and inject props before SLKit.readProps
        props_stmt = f"window.__SL_PROPS__ = {json.dumps(props, ensure_ascii=False)};"
        body_inner = re.sub(
            r"<script>\s*(.*?)\s*</script>",
            lambda m: f"<script>\n(() => {{\n  {props_stmt}\n  {m.group(1)}\n}})();\n</script>",
            body_inner,
            count=1,
            flags=re.S | re.I,
        )
        raw_html = "<template>\n" + "\n".join(style_blocks) + "\n" + body_inner.strip() + "\n</template>\n"

        comp_file = out_dir / "compositions" / f"{sid}.html"
        comp_file.write_text(raw_html, encoding="utf-8")

        scene_divs.append(
            f'      <div id="{sid}" class="clip" data-composition-id="{sid}" '
            f'data-composition-src="compositions/{sid}.html" data-start="{cursor:.2f}" '
            f'data-duration="{dur:.2f}" data-track-index="0" data-track-kind="graphics" '
            f'data-width="1920" data-height="1080"></div>'
        )
        if sc.get("vo"):
            audio_tags.append(
                f'      <audio id="vo-{idx:02d}" class="clip" src="{sc["vo"]}" '
                f'data-start="{cursor + 0.2:.2f}" data-duration="{max(0.5, dur - 0.3):.2f}" '
                f'data-track-index="2" data-volume="1.08"></audio>'
            )
        if sc.get("caption"):
            cid = f"cap-{idx:02d}"
            caption_divs.append(f'      <div class="cap-line" id="{cid}">{sc["caption"]}</div>')
            caption_cues.append([f"#{cid}", round(cursor + 0.2, 2), round(cursor + dur - 0.15, 2)])
        for s_idx, sfx in enumerate(sc.get("sfx", [])):
            sfx_file = sfx.get("file", "")
            if not sfx_file:
                continue
            sfx_start = round(cursor + float(sfx.get("offset", 0.0)), 2)
            sfx_vol = float(sfx.get("volume", 0.48))
            sfx_track = 4 + (s_idx % 2)
            audio_tags.append(
                f'      <audio id="sfx-{idx:02d}-{s_idx+1}" class="clip" src="{sfx_file}" '
                f'data-start="{sfx_start:.2f}" data-duration="{float(sfx.get("duration", 0.8)):.2f}" '
                f'data-track-index="{sfx_track}" data-volume="{sfx_vol:.2f}"></audio>'
            )

        cursor += dur

    total_dur = round(cursor, 2)

    captions_html = f"""<template>
  <style>
    #captions {{ position: absolute; inset: 0; background: transparent !important; pointer-events: none; font-family: "Inter", sans-serif; }}
    #cap-bar {{ position: absolute; left: 50%; bottom: 40px; transform: translateX(-50%); width: 1620px; display: flex; justify-content: center; }}
    .cap-line {{ position: absolute; bottom: 0; white-space: nowrap; padding: 12px 32px; border-radius: 12px; background: #0d0d10; color: #ffffff; font-size: 36px; font-weight: 800; font-style: italic; box-shadow: 0 12px 28px rgba(0,0,0,0.32); opacity: 0; }}
    .wm {{ position: absolute; right: 48px; top: 40px; font-size: 26px; font-weight: 900; font-style: italic; border-bottom: 3px solid #f59e0b; padding-bottom: 4px; display: inline-flex; gap: 10px; align-items: center; }}
    .wm span {{ padding: 2px 9px; border-radius: 6px; background: #4338ca; color: #fff; font-size: 16px; font-style: normal; }}
  </style>
  <div id="captions" data-composition-id="captions" data-width="1920" data-height="1080" data-duration="{total_dur}">
    <div class="wm">{brand} <span>{badge}</span></div>
    <div id="cap-bar">
{chr(10).join(caption_divs)}
    </div>
  </div>
  <script>
    (() => {{
      const cues = {json.dumps(caption_cues)};
      const tl = gsap.timeline({{ paused: true }});
      cues.forEach(([sel, s, e]) => {{ tl.set(sel, {{ opacity: 1 }}, s); tl.set(sel, {{ opacity: 0 }}, e); }});
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""
    (out_dir / "compositions" / "captions.html").write_text(captions_html, encoding="utf-8")

    index_html = f"""<!doctype html>
<html lang="zh-CN" data-theme="{theme}">
<head>
  <meta charset="utf-8" />
  <title>{title}</title>
  <link rel="stylesheet" href="assets/kit/tokens.css" />
  <style>#main{{position:relative;width:1920px;height:1080px;overflow:hidden;}} #main>.clip{{position:absolute;left:0;top:0;width:1920px;height:1080px;}} #captions-layer{{background:transparent !important;}}</style>
  <script src="assets/kit/gsap.min.js"></script>
  <script>window.__timelines = window.__timelines || {{}};</script>
  <script src="assets/kit/props.js"></script>
</head>
<body style="margin:0;width:1920px;height:1080px;overflow:hidden;">
  <div id="main" data-composition-id="main" data-start="0" data-duration="{total_dur}" data-width="1920" data-height="1080" data-fps="30">
{chr(10).join(scene_divs)}
      <div id="captions-layer" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{total_dur}" data-track-index="1" data-track-kind="captions" data-width="1920" data-height="1080"></div>
{chr(10).join(audio_tags)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = gsap.timeline({{ paused: true }});
  </script>
</body>
</html>
"""
    (out_dir / "index.html").write_text(index_html, encoding="utf-8")
    print(f"Assembled HyperFrames episode ({len(scenes)} scenes, {total_dur}s) -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
