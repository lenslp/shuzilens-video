#!/usr/bin/env python3
"""Search ShuziLens Video parameterized motion component catalog."""
import argparse
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT_DIR / "library" / "catalog.json"
PRO_CATALOG_PATH = ROOT_DIR / "pro" / "catalog.json"


def load_merged_items() -> list[dict]:
    """Load starter catalog items and merge pro/catalog.json if installed."""
    items = json.loads(CATALOG_PATH.read_text(encoding="utf-8")).get("items", [])
    if PRO_CATALOG_PATH.exists():
        pro_items = json.loads(PRO_CATALOG_PATH.read_text(encoding="utf-8")).get("items", [])
        by_id = {i["id"]: i for i in items}
        for p in pro_items:
            by_id[p["id"]] = p
        items = list(by_id.values())
    return items


def main() -> int:
    parser = argparse.ArgumentParser(description="Query ShuziLens Video component catalog")
    parser.add_argument("--use", help="Filter by use case id (hook, compare, ui-demo, gallery, terminal, motion-fx)")
    parser.add_argument("--query", help="Keyword search across title, tags, description")
    parser.add_argument("--id", help="Exact component ID lookup (e.g. SL-M02)")
    parser.add_argument("--full", action="store_true", help="Include full component HTML source path and content")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    items = load_merged_items()

    if args.id:
        items = [i for i in items if i["id"].lower() == args.id.lower()]
    if args.use:
        items = [i for i in items if i.get("use") == args.use]
    if args.query:
        q = args.query.lower()
        scored = []
        for i in items:
            hay = " ".join([i.get("title", ""), i.get("description", ""), " ".join(i.get("tags", []))]).lower()
            score = sum(1 for tok in q.split() if tok in hay)
            if score > 0:
                scored.append((score, i))
        scored.sort(key=lambda x: x[0], reverse=True)
        items = [x[1] for x in scored]

    selected = items[: args.limit]
    if args.full:
        for i in selected:
            fp = ROOT_DIR / i["file"]
            i["exists"] = fp.exists()
            if fp.exists():
                i["sourceLength"] = len(fp.read_text(encoding="utf-8"))

    print(json.dumps({"count": len(items), "items": selected}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
