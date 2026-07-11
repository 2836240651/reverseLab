# Competitor Store Snapshot Module Interface Protocol

## 1. Goal

Provide an external data collection module that accepts a competitor store
target and returns a standardized store product snapshot with explicit status
codes.

In short:

```text
competitor store target -> standardized product snapshot + status code
```

## 2. Recommended Shape

Use two layers:

```text
competitor_snapshot_core
  - Python SDK
  - Provider interface
  - Standard request/response models
  - Status code definitions

competitor_snapshot_service
  - HTTP wrapper
  - POST /snapshot/fetch
  - GET /health
  - GET /capabilities
```

The Java backend should integrate with the HTTP protocol and avoid depending on
provider internals.

## 3. Required Input

`POST /snapshot/fetch` accepts:

```json
{
  "platform": "example-platform",
  "store_id": "optional-store-id",
  "store_url": "https://example.com/store/demo",
  "captured_at": "2026-07-07T13:30:00+08:00",
  "limit": 200,
  "trace_id": "java-task-uuid",
  "options": {
    "ctf_page_card_file": "exports/ctf-website/example-raw-products.json",
    "ctf_page_card_products": [],
    "require_full_snapshot": true,
    "locale": "en-US",
    "currency": "USD"
  }
}
```

## 4. Standard Snapshot Output

```json
{
  "status": "OK",
  "trace_id": "java-task-uuid",
  "source": {
    "platform": "example-platform",
    "source_type": "AUTHORIZED_INTERNAL_COLLECTOR",
    "requires_auth": false,
    "uses_browser": false,
    "risk_block_possible": false,
    "production_scheduling": "EVIDENCE_DRIVEN",
    "analysis_route": "boards/ctf-website"
  },
  "snapshot": {
    "captured_at": "2026-07-07T13:30:05+08:00",
    "store_id": "store-123",
    "store_url": "https://example.com/store/demo",
    "total_products": 386,
    "fetched_count": 200,
    "completeness": "PARTIAL",
    "products": []
  },
  "error": null
}
```

## 5. Product Model

Each product item should include at least:

```json
{
  "product_id": "platform-product-id",
  "product_name": "Product name",
  "price": {
    "amount": 12.99,
    "currency": "USD"
  },
  "sales": {
    "value": 1234,
    "strength": "HIGH",
    "raw_text": "1.2K sold"
  },
  "listed_at": "2026-07-01T00:00:00+08:00",
  "listed_at_confidence": "INFERRED",
  "product_url": "https://example.com/product/123",
  "category": "optional",
  "image_url": "https://example.com/image.jpg",
  "stock_status": "IN_STOCK"
}
```

## 6. Status Codes

The module must return a business-readable status code, not only success or
failure.

| Code | Meaning |
|---|---|
| `OK` | Snapshot fetched successfully. |
| `PARTIAL_OK` | Snapshot fetched but incomplete. |
| `AUTH_REQUIRED` | Login or authorization is required. |
| `RISK_BLOCKED` | Collection was blocked by risk control. |
| `STORE_UNAVAILABLE` | Store does not exist, is closed, or cannot be reached. |
| `NO_PRODUCTS` | Store is reachable but no products were found. |
| `INVALID_URL` | Store URL is malformed or not supported. |
| `PARSER_CHANGED` | Source structure changed and parser no longer matches. |
| `SOURCE_UNAVAILABLE` | Upstream API/source is unavailable. |
| `RATE_LIMITED` | Source rate limit was hit. |
| `TIMEOUT` | Collection exceeded the timeout. |
| `UNSUPPORTED_PLATFORM` | Platform is not supported by the module. |
| `INTERNAL_ERROR` | Unexpected module error. |

## 7. Capabilities Endpoint

`GET /capabilities` should return supported platforms, fields, and source
boundaries:

```json
{
  "module": "competitor-snapshot",
  "version": "0.1.0",
  "providers": [
    {
      "platform": "example-platform",
      "source_type": "AUTHORIZED_INTERNAL_COLLECTOR",
      "requires_auth": false,
      "uses_browser": false,
      "risk_block_possible": true,
      "supported_fields": [
        "product_id",
        "product_name",
        "price",
        "sales",
        "listed_at",
        "product_url",
        "category",
        "image_url",
        "stock_status"
      ]
    }
  ]
}
```

## 8. Compliance Boundary

Each provider must declare its source type:

- `OFFICIAL_AUTHORIZED_API`
- `COMPLIANT_THIRD_PARTY_SOURCE`
- `AUTHORIZED_INTERNAL_COLLECTOR`
- `MANUAL_IMPORT`

The business system must know whether a provider requires login, depends on a
browser, may trigger risk control, and is suitable for production scheduling.

For Temu in this repository, `POST /snapshot/fetch` does not launch a browser
or call Temu directly. It consumes page-card evidence produced by
`boards/ctf-website` through `options.ctf_page_card_products` or
`options.ctf_page_card_file`, then returns the standardized snapshot.
