from __future__ import annotations

import argparse
import json
from typing import Any

from competitor_snapshot.core import fetch_snapshot, get_capabilities, get_health


def main() -> int:
    parser = argparse.ArgumentParser(description="Competitor store snapshot module")
    subparsers = parser.add_subparsers(dest="command", required=True)

    fetch_parser = subparsers.add_parser("fetch", help="fetch a store snapshot")
    fetch_parser.add_argument("--platform", required=True)
    fetch_parser.add_argument("--store-url", default="")
    fetch_parser.add_argument("--store-id", default="")
    fetch_parser.add_argument("--captured-at", default="")
    fetch_parser.add_argument("--limit", type=int, default=200)
    fetch_parser.add_argument("--trace-id", default="")
    fetch_parser.add_argument("--timeout-seconds", type=float, default=20)
    fetch_parser.add_argument("--ctf-page-card-file", default="", help="boards/ctf-website raw_products.json page-card evidence")

    subparsers.add_parser("health", help="print health")
    subparsers.add_parser("capabilities", help="print capabilities")

    args = parser.parse_args()
    if args.command == "health":
        payload: dict[str, Any] = get_health()
    elif args.command == "capabilities":
        payload = get_capabilities()
    else:
        payload = fetch_snapshot(
            {
                "platform": args.platform,
                "store_url": args.store_url,
                "store_id": args.store_id,
                "captured_at": args.captured_at,
                "limit": args.limit,
                "trace_id": args.trace_id,
                "options": {"timeout_seconds": args.timeout_seconds, "ctf_page_card_file": args.ctf_page_card_file},
            }
        )
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
