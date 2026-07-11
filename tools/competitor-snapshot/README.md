# Competitor Snapshot Module

This directory stores the external competitor store snapshot module files.

## Purpose

The module accepts a competitor store target and returns a standardized store
product snapshot with explicit status codes. The recommended shape is:

- Python SDK core for provider implementations and shared models.
- HTTP wrapper for Java/backend integration.

## Directory Layout

```text
tools/competitor-snapshot/
  src/        Python SDK and HTTP service code
  config/     Example configuration only, no credentials
  tests/      Unit and contract tests
  fixtures/   Synthetic fixtures only
```

## Local Smoke Usage

Run a synthetic fetch without external network:

```powershell
$env:PYTHONPATH = "$PWD\tools\competitor-snapshot\src"
python -m competitor_snapshot.cli fetch --platform example-platform --store-url "https://example.com/store/demo" --limit 1 --trace-id local-smoke
```

Run the HTTP wrapper:

```powershell
$env:PYTHONPATH = "$PWD\tools\competitor-snapshot\src"
python -m competitor_snapshot.service
```

Then call:

```text
GET  http://127.0.0.1:8088/health
GET  http://127.0.0.1:8088/capabilities
POST http://127.0.0.1:8088/snapshot/fetch
```

For Temu, first produce page-card evidence through the `boards/ctf-website`
route, then pass that evidence into this module. The HTTP `POST
/snapshot/fetch` body can pass inline synthetic page-card products:

```json
{
  "platform": "temu",
  "store_url": "<runtime-store-url>",
  "limit": 20,
  "trace_id": "local-smoke",
  "options": {
    "ctf_page_card_products": [],
    "timeout_seconds": 25
  }
}
```

For real stores, pass the URL at runtime only. Do not commit real store URLs,
store IDs, request logs, response logs, cookies, or trace output.

The CLI accepts a local `boards/ctf-website` page-card export file:

```powershell
$env:PYTHONPATH = "$PWD\tools\competitor-snapshot\src"
python -m competitor_snapshot.cli fetch --platform temu --store-url "<runtime-store-url>" --ctf-page-card-file "exports/ctf-website/example-raw-products.json" --limit 20 --trace-id local-smoke
```

The Temu provider does not include a browser or Playwright fallback. If no
`ctf_page_card_products` or `ctf_page_card_file` evidence is supplied, it
returns `SOURCE_UNAVAILABLE`.

## Public Repository Boundary

Do not store real store targets, cookies, tokens, request/response logs,
production screenshots, or private collection outputs in this directory.
Use synthetic fixtures only.
