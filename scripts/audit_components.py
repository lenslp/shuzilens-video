#!/usr/bin/env python3
"""Batch-audit all ShuziLens components by capturing real mid-animation frames via Headless Chrome."""
import argparse
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
from catalog import load_merged_items

ROOT_DIR = Path(__file__).resolve().parent.parent
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture mid-animation frames for all catalog components")
    parser.add_argument("--theme", default="fredtalk-clean", help="Theme id to audit")
    parser.add_argument("--out-dir", default=str(ROOT_DIR / ".snapshots" / "component-audit"), help="Output directory")
    parser.add_argument("--thumbs-dir", default="", help="Optional directory to write 640x360 JPG thumbnails")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    thumbs_dir = Path(args.thumbs_dir) if args.thumbs_dir else None
    if thumbs_dir:
        thumbs_dir.mkdir(parents=True, exist_ok=True)

    items = load_merged_items()

    captured = []
    for item in items:
        cid = item["id"]
        fp = ROOT_DIR / item["file"]
        t_mid = round(float(item.get("duration", 4.0)) * 0.58, 2)
        png_path = out_dir / f"{cid}.png"
        url = f"file://{fp}?theme={args.theme}&t={t_mid}"
        cmd = [
            CHROME_BIN,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1920,1080",
            f"--screenshot={png_path}",
            url,
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        if thumbs_dir:
            im = Image.open(png_path).convert("RGB")
            im.thumbnail((640, 360), Image.Resampling.LANCZOS)
            im.save(thumbs_dir / f"{cid}.jpg", quality=88)
        captured.append((cid, png_path))
        print(f"[OK] {cid} @ t={t_mid}s")

    # Build 5-column contact sheet
    cols = 5
    rows = (len(captured) + cols - 1) // cols
    tw, th = 384, 216
    sheet = Image.new("RGB", (cols * tw, rows * th), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    for idx, (cid, p) in enumerate(captured):
        r, c = divmod(idx, cols)
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, (c * tw, r * th))
        draw.rectangle((c * tw + 6, r * th + 6, c * tw + 86, r * th + 28), fill=(20, 20, 22))
        draw.text((c * tw + 12, r * th + 10), cid, fill=(255, 255, 255))

    sheet_path = out_dir / "contact-sheet.jpg"
    sheet.save(sheet_path, quality=90)
    print(f"Saved contact sheet ({len(captured)} components): {sheet_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
