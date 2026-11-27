#!/usr/bin/env python3
"""Import a local shuzilens-video-pro ZIP archive or directory into pro/."""
import argparse
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PRO_DIR = ROOT_DIR / "pro"


def import_from_dir(src: Path) -> int:
    catalog_file = src / "catalog.json"
    if not catalog_file.exists():
        # Handle single nested top-level folder inside ZIP
        subdirs = [d for d in src.iterdir() if d.is_dir() and (d / "catalog.json").exists()]
        if len(subdirs) == 1:
            src = subdirs[0]
            catalog_file = src / "catalog.json"
        else:
            raise SystemExit(f"Invalid Pro pack: catalog.json not found in {src}")

    data = json.loads(catalog_file.read_text(encoding="utf-8"))
    items = data.get("items", [])
    if not items:
        raise SystemExit("Invalid Pro pack: catalog.json has no items")

    if PRO_DIR.exists():
        shutil.rmtree(PRO_DIR)
    PRO_DIR.mkdir(parents=True, exist_ok=True)

    shutil.copy2(catalog_file, PRO_DIR / "catalog.json")
    comp_src = src / "components"
    if comp_src.is_dir():
        shutil.copytree(comp_src, PRO_DIR / "components")

    kit_link = PRO_DIR / "kit"
    kit_target = ROOT_DIR / "library" / "kit"
    if kit_target.is_dir() and not kit_link.exists():
        kit_link.symlink_to("../library/kit")

    print(f"[OK] Imported {len(items)} Pro components into {PRO_DIR}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Import shuzilens-video-pro expansion pack")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--zip", help="Path to shuzilens-video-pro.zip")
    group.add_argument("--dir", help="Path to extracted shuzilens-video-pro directory")
    args = parser.parse_args()

    if args.dir:
        return import_from_dir(Path(args.dir).expanduser().resolve())

    zip_path = Path(args.zip).expanduser().resolve()
    if not zip_path.exists():
        raise SystemExit(f"ZIP file not found: {zip_path}")

    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(tmp)
        return import_from_dir(Path(tmp))


if __name__ == "__main__":
    raise SystemExit(main())
