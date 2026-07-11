"""Quick debug helper for Temu mall collection issues."""

from __future__ import annotations

import argparse
import json
from playwright.sync_api import sync_playwright

from temu_page_card_lib import canonical_mall_url, collect_with_playwright


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--store-url", required=True)
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args()

    url = canonical_mall_url(args.store_url)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=args.headless)
        page = browser.new_context(locale="ja-JP").new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(5000)
        info = page.evaluate(
            """() => ({
              title: document.title,
              url: location.href,
              anchors: document.querySelectorAll('a[href*="-g-"]').length,
              text: (document.body && document.body.innerText || '').slice(0, 1200)
            })"""
        )
        browser.close()

    print(json.dumps({"target": url, **info}, ensure_ascii=False, indent=2))
    snapshot = collect_with_playwright(url, headless=args.headless, scroll_rounds=3, wait_ms=1200)
    print(json.dumps({"collect_status": snapshot["status"], "count": snapshot["collection"]["product_count"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
