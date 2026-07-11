from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory

MODULE_SRC = Path(__file__).resolve().parents[1] / "tools" / "competitor-snapshot" / "src"
sys.path.insert(0, str(MODULE_SRC))

from competitor_snapshot.core import fetch_snapshot, get_capabilities, get_health
from competitor_snapshot.models import SnapshotStatus
from competitor_snapshot.service import make_server


class CompetitorSnapshotTests(unittest.TestCase):
    def test_example_provider_accepts_store_url_and_returns_standard_snapshot(self) -> None:
        result = fetch_snapshot(
            {
                "platform": "example-platform",
                "store_url": "https://example.com/store/demo",
                "captured_at": "2026-07-07T13:30:00+08:00",
                "limit": 1,
                "trace_id": "trace-example-1",
            }
        )

        self.assertEqual(result["status"], SnapshotStatus.OK)
        self.assertEqual(result["trace_id"], "trace-example-1")
        self.assertEqual(result["source"]["platform"], "example-platform")
        self.assertEqual(result["snapshot"]["store_url"], "https://example.com/store/demo")
        self.assertEqual(result["snapshot"]["fetched_count"], 1)
        self.assertEqual(result["snapshot"]["completeness"], "PARTIAL")
        self.assertEqual(
            result["snapshot"]["products"][0],
            {
                "product_id": "product-demo-1",
                "product_name": "Synthetic Demo Product 1",
                "price": {"amount": 12.99, "currency": "USD"},
                "sales": {"value": 1200, "strength": "HIGH", "raw_text": "1.2K sold"},
                "listed_at": "2026-07-01T00:00:00+08:00",
                "listed_at_confidence": "INFERRED",
                "product_url": "https://example.com/product/product-demo-1",
                "category": "synthetic-category",
                "image_url": "https://example.com/image/product-demo-1.jpg",
                "stock_status": "IN_STOCK",
            },
        )

    def test_unknown_platform_returns_unsupported_platform(self) -> None:
        result = fetch_snapshot(
            {
                "platform": "unknown-platform",
                "store_url": "https://example.com/store/demo",
                "trace_id": "trace-unknown-1",
            }
        )

        self.assertEqual(result["status"], SnapshotStatus.UNSUPPORTED_PLATFORM)
        self.assertEqual(result["trace_id"], "trace-unknown-1")
        self.assertIsNone(result["snapshot"])
        self.assertEqual(result["error"]["code"], SnapshotStatus.UNSUPPORTED_PLATFORM)

    def test_missing_store_target_returns_invalid_url(self) -> None:
        result = fetch_snapshot({"platform": "example-platform", "trace_id": "trace-invalid-1"})

        self.assertEqual(result["status"], SnapshotStatus.INVALID_URL)
        self.assertEqual(result["trace_id"], "trace-invalid-1")
        self.assertIsNone(result["snapshot"])
        self.assertEqual(result["error"]["code"], SnapshotStatus.INVALID_URL)

    def test_temu_provider_uses_ctf_page_card_products_to_return_snapshot(self) -> None:
        from competitor_snapshot.providers.temu import TemuProvider

        result = TemuProvider().fetch_snapshot(
            {
                "platform": "temu",
                "store_url": "https://www.temu.com/mall.html?mall_id=1234567890123",
                "captured_at": "2026-07-07T13:30:00+08:00",
                "limit": 2,
                "trace_id": "trace-temu-ctf-1",
                "options": {
                    "ctf_page_card_products": [
                        {
                            "goods_id": "900000000000001",
                            "title": "Synthetic Temu Product",
                            "price_yen": 999,
                            "sold_num": 88,
                            "sold_text": "88",
                            "href": "https://www.temu.com/jp-zh-Hans/synthetic-product-g-900000000000001.html",
                        },
                        {
                            "goods_id": "900000000000002",
                            "title": "Synthetic Newer Temu Product",
                            "price_yen": 1200,
                            "sold_num": 10000,
                            "sold_text": "1\u4e07",
                            "href": "https://www.temu.com/jp-zh-Hans/synthetic-newer-product-g-900000000000002.html",
                        },
                    ]
                },
            }
        )

        self.assertEqual(result["status"], SnapshotStatus.OK)
        self.assertEqual(result["source"]["platform"], "temu")
        self.assertFalse(result["source"]["uses_browser"])
        self.assertEqual(result["source"]["analysis_route"], "boards/ctf-website")
        self.assertEqual(result["snapshot"]["store_id"], "1234567890123")
        self.assertEqual(result["snapshot"]["total_products"], 2)
        self.assertEqual(result["snapshot"]["fetched_count"], 2)
        self.assertEqual(result["snapshot"]["products"][0]["product_id"], "900000000000002")
        self.assertEqual(result["snapshot"]["products"][0]["product_name"], "Synthetic Newer Temu Product")
        self.assertEqual(result["snapshot"]["products"][0]["sales"]["value"], 10000)
        self.assertEqual(result["snapshot"]["analysis"]["method"], "TEMU_VISIBLE_PAGE_CARD_ANALYSIS")

    def test_temu_provider_accepts_ctf_page_card_file(self) -> None:
        from competitor_snapshot.providers.temu import TemuProvider

        with TemporaryDirectory() as tmpdir:
            evidence_path = Path(tmpdir) / "raw_products.json"
            evidence_path.write_text(
                json.dumps(
                    [
                        {
                            "goods_id": "900000000000003",
                            "title": "Synthetic File Product",
                            "price_yen": 456,
                            "sold_num": 12,
                            "href": "https://www.temu.com/jp-zh-Hans/synthetic-file-product-g-900000000000003.html",
                        }
                    ]
                ),
                encoding="utf-8",
            )

            result = TemuProvider().fetch_snapshot(
                {
                    "platform": "temu",
                    "store_url": "https://www.temu.com/mall.html?mall_id=1234567890123",
                    "trace_id": "trace-temu-ctf-file-1",
                    "options": {"ctf_page_card_file": str(evidence_path)},
                }
            )

        self.assertEqual(result["status"], SnapshotStatus.OK)
        self.assertEqual(result["snapshot"]["products"][0]["product_id"], "900000000000003")
        self.assertEqual(result["snapshot"]["products"][0]["price"], {"amount": 456.0, "currency": "JPY"})

    def test_temu_provider_requires_ctf_evidence_and_does_not_fallback_to_browser_or_network(self) -> None:
        from competitor_snapshot.providers.temu import TemuProvider

        result = TemuProvider().fetch_snapshot(
            {
                "platform": "temu",
                "store_url": "https://www.temu.com/mall.html?mall_id=1234567890123",
                "trace_id": "trace-temu-no-evidence-1",
                "options": {"timeout_seconds": 1},
            }
        )

        self.assertEqual(result["status"], SnapshotStatus.SOURCE_UNAVAILABLE)
        self.assertEqual(result["error"]["code"], SnapshotStatus.SOURCE_UNAVAILABLE)
        self.assertIn("ctf-website", result["error"]["message"])

    def test_temu_provider_returns_no_products_for_empty_ctf_evidence(self) -> None:
        from competitor_snapshot.providers.temu import TemuProvider

        result = TemuProvider().fetch_snapshot(
            {
                "platform": "temu",
                "store_url": "https://www.temu.com/mall.html?mall_id=1234567890123",
                "trace_id": "trace-temu-empty-evidence-1",
                "options": {"ctf_page_card_products": []},
            }
        )

        self.assertEqual(result["status"], SnapshotStatus.NO_PRODUCTS)
        self.assertEqual(result["error"]["code"], SnapshotStatus.NO_PRODUCTS)

    def test_capabilities_and_health_expose_operational_metadata(self) -> None:
        capabilities = get_capabilities()
        health = get_health()

        platforms = {provider["platform"] for provider in capabilities["providers"]}
        self.assertIn("example-platform", platforms)
        self.assertIn("temu", platforms)
        temu = next(provider for provider in capabilities["providers"] if provider["platform"] == "temu")
        self.assertFalse(temu["uses_browser"])
        self.assertFalse(temu["risk_block_possible"])
        self.assertEqual(temu["analysis_route"], "boards/ctf-website")
        self.assertEqual(health["status"], "OK")
        self.assertGreaterEqual(health["provider_count"], 2)

    def test_http_service_exposes_fetch_health_and_capabilities(self) -> None:
        server = make_server("127.0.0.1", 0)
        host, port = server.server_address
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        conn = HTTPConnection(host, port, timeout=5)
        try:
            conn.request("GET", "/health")
            health = json.loads(conn.getresponse().read().decode("utf-8"))
            self.assertEqual(health["status"], "OK")

            conn.request("GET", "/capabilities")
            capabilities = json.loads(conn.getresponse().read().decode("utf-8"))
            self.assertTrue(any(provider["platform"] == "example-platform" for provider in capabilities["providers"]))

            body = json.dumps(
                {
                    "platform": "example-platform",
                    "store_url": "https://example.com/store/demo",
                    "limit": 1,
                    "trace_id": "trace-http-1",
                }
            )
            conn.request("POST", "/snapshot/fetch", body=body, headers={"Content-Type": "application/json"})
            snapshot = json.loads(conn.getresponse().read().decode("utf-8"))
            self.assertEqual(snapshot["status"], SnapshotStatus.OK)
            self.assertEqual(snapshot["trace_id"], "trace-http-1")
        finally:
            conn.close()
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    def test_cli_fetch_accepts_ctf_page_card_file(self) -> None:
        with TemporaryDirectory() as tmpdir:
            evidence_path = Path(tmpdir) / "raw_products.json"
            evidence_path.write_text(
                json.dumps(
                    [
                        {
                            "goods_id": "900000000000004",
                            "title": "Synthetic CLI Product",
                            "price_yen": 789,
                            "sold_num": 34,
                            "href": "https://www.temu.com/jp-zh-Hans/synthetic-cli-product-g-900000000000004.html",
                        }
                    ]
                ),
                encoding="utf-8",
            )
            completed = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "competitor_snapshot.cli",
                    "fetch",
                    "--platform",
                    "temu",
                    "--store-url",
                    "https://www.temu.com/mall.html?mall_id=1234567890123",
                    "--ctf-page-card-file",
                    str(evidence_path),
                    "--trace-id",
                    "trace-cli-ctf-file-1",
                ],
                cwd=Path(__file__).resolve().parents[1],
                env={**os.environ, "PYTHONPATH": str(MODULE_SRC)},
                text=True,
                capture_output=True,
                check=True,
            )

        payload = json.loads(completed.stdout)
        self.assertEqual(payload["status"], SnapshotStatus.OK)
        self.assertEqual(payload["snapshot"]["products"][0]["product_id"], "900000000000004")


if __name__ == "__main__":
    unittest.main()
