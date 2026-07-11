from __future__ import annotations

from typing import Any

from competitor_snapshot.models import SnapshotStatus, success_response


class ExampleProvider:
    platform = "example-platform"

    def capabilities(self) -> dict[str, Any]:
        return {
            "platform": self.platform,
            "source_type": "MANUAL_IMPORT",
            "requires_auth": False,
            "uses_browser": False,
            "risk_block_possible": False,
            "production_scheduling": "SUPPORTED_FOR_TESTS",
            "supported_fields": [
                "product_id",
                "product_name",
                "price",
                "sales",
                "listed_at",
                "product_url",
                "category",
                "image_url",
                "stock_status",
            ],
        }

    def fetch_snapshot(self, request: dict[str, Any]) -> dict[str, Any]:
        products = [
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
            {
                "product_id": "product-demo-2",
                "product_name": "Synthetic Demo Product 2",
                "price": {"amount": 24.5, "currency": "USD"},
                "sales": {"value": 120, "strength": "MEDIUM", "raw_text": "120 sold"},
                "listed_at": "2026-06-30T00:00:00+08:00",
                "listed_at_confidence": "INFERRED",
                "product_url": "https://example.com/product/product-demo-2",
                "category": "synthetic-category",
                "image_url": "https://example.com/image/product-demo-2.jpg",
                "stock_status": "IN_STOCK",
            },
        ]
        limit = int(request.get("limit") or len(products))
        selected = products[: max(limit, 0)]
        completeness = "FULL" if len(selected) >= len(products) else "PARTIAL"
        snapshot = {
            "captured_at": request.get("captured_at") or "2026-07-07T13:30:00+08:00",
            "store_id": request.get("store_id") or "store-demo",
            "store_url": request.get("store_url") or "https://example.com/store/demo",
            "total_products": len(products),
            "fetched_count": len(selected),
            "completeness": completeness,
            "products": selected,
        }
        status = SnapshotStatus.OK if completeness == "FULL" else SnapshotStatus.OK
        return success_response(request, self.capabilities(), snapshot, status)

