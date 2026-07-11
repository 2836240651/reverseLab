from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts" / "ctf-website"
sys.path.insert(0, str(SCRIPT_DIR))

from temu_competitor_analysis import analyze_products


class TemuCompetitorAnalysisTests(unittest.TestCase):
    def test_analyzes_latest_candidates_and_sales_outliers_from_page_cards(self) -> None:
        products = [
            {
                "goods_id": "1005",
                "title": "Newest Synthetic Product",
                "price_yen": 900,
                "sold_num": 120,
                "href": "https://example.com/g-1005.html",
            },
            {
                "goods_id": "1002",
                "title": "Synthetic Stable Product",
                "price_yen": 500,
                "sold_num": 100,
                "href": "https://example.com/g-1002.html",
            },
            {
                "goods_id": "1001",
                "title": "Synthetic Outlier Product",
                "price_yen": 700,
                "sold_num": 10000,
                "href": "https://example.com/g-1001.html",
            },
            {
                "goods_id": "1004",
                "title": "Synthetic Recent Product",
                "price_yen": 650,
                "sold_num": 130,
                "href": "https://example.com/g-1004.html",
            },
            {
                "goods_id": "1003",
                "title": "Synthetic Normal Product",
                "price_yen": 600,
                "sold_num": 110,
                "href": "https://example.com/g-1003.html",
            },
            {
                "goods_id": "1000",
                "title": "Synthetic Baseline Product A",
                "price_yen": 610,
                "sold_num": 105,
                "href": "https://example.com/g-1000.html",
            },
            {
                "goods_id": "999",
                "title": "Synthetic Baseline Product B",
                "price_yen": 620,
                "sold_num": 115,
                "href": "https://example.com/g-999.html",
            },
            {
                "goods_id": "998",
                "title": "Synthetic Baseline Product C",
                "price_yen": 630,
                "sold_num": 125,
                "href": "https://example.com/g-998.html",
            },
        ]

        result = analyze_products(products, store_id="synthetic-store", latest_limit=3)

        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["analysis_status"], "OK")
        self.assertEqual(result["snapshot_summary"]["raw_count"], 8)
        self.assertEqual(result["snapshot_summary"]["analyzable_count"], 8)
        self.assertEqual([item["product_id"] for item in result["latest_listings"]], ["1005", "1004", "1003"])
        self.assertEqual([item["product_id"] for item in result["abnormal_sales"]], ["1001"])
        self.assertEqual(result["abnormal_sales"][0]["reason"], "SALES_ABOVE_IQR_UPPER_FENCE")

    def test_recovers_product_name_from_url_when_exported_title_is_garbled(self) -> None:
        products = [
            {
                "goods_id": "2000",
                "title": "��ѡ����",
                "price_yen": 321,
                "sold_num": 12,
                "href": "https://example.com/jp-zh-Hans/%E6%B8%94%E5%85%B7%E8%B7%AF%E4%BA%9A-g-2000.html",
            }
        ]

        result = analyze_products(products, store_id="synthetic-store", latest_limit=1)

        self.assertEqual(result["latest_listings"][0]["product_name"], "\u6e14\u5177\u8def\u4e9a")


if __name__ == "__main__":
    unittest.main()
