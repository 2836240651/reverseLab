"""Collect visible Temu mall page-card evidence for competitor analysis."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from temu_page_card_lib import canonical_mall_url, collect_with_playwright, write_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect Temu mall page-card evidence.")
    parser.add_argument("--store-url", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--scroll-rounds", type=int, default=10)
    parser.add_argument("--wait-ms", type=int, default=1500)
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args()

    snapshot = collect_with_playwright(
        canonical_mall_url(args.store_url),
        headless=args.headless,
        scroll_rounds=args.scroll_rounds,
        wait_ms=args.wait_ms,
    )
    write_json(Path(args.output), snapshot)
    print(
        json.dumps(
            {
                "status": snapshot["status"],
                "product_count": snapshot["collection"]["product_count"],
                "output": args.output,
                "api_hit_count": snapshot["collection"].get("api_hit_count", 0),
            },
            ensure_ascii=False,
        )
    )
    return 0 if snapshot["status"] == "OK" and snapshot["collection"]["product_count"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
