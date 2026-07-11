"""Convert browser CDP export to raw_products.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from temu_page_card_lib import build_snapshot, canonical_mall_url, load_raw_products_input, write_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert browser CDP export to raw_products.json")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--store-url", required=True)
    args = parser.parse_args()

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    snapshot = build_snapshot(
        load_raw_products_input(payload),
        canonical_mall_url(args.store_url),
        source="cursor-browser-cdp",
        extra_collection={"imported_from": args.input},
    )
    write_json(Path(args.output), snapshot)
    print(
        json.dumps(
            {
                "status": snapshot["status"],
                "product_count": snapshot["collection"]["product_count"],
                "output": args.output,
            },
            ensure_ascii=False,
        )
    )
    return 0 if snapshot["status"] == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
