from __future__ import annotations

from typing import Any

from competitor_snapshot.models import SnapshotStatus, error_response
from competitor_snapshot.providers.example import ExampleProvider
from competitor_snapshot.providers.temu import TemuProvider

MODULE_VERSION = "0.1.0"


def build_registry() -> dict[str, Any]:
    providers = [ExampleProvider(), TemuProvider()]
    return {provider.platform: provider for provider in providers}


REGISTRY = build_registry()


def fetch_snapshot(request: dict[str, Any]) -> dict[str, Any]:
    platform = str(request.get("platform") or "").strip()
    if not platform:
        return error_response(SnapshotStatus.UNSUPPORTED_PLATFORM, request, "Missing platform.")
    provider = REGISTRY.get(platform)
    if not provider:
        return error_response(SnapshotStatus.UNSUPPORTED_PLATFORM, request, f"Unsupported platform: {platform}.")
    if not request.get("store_id") and not request.get("store_url"):
        return error_response(SnapshotStatus.INVALID_URL, request, "Either store_id or store_url is required.", source=provider.capabilities())
    try:
        return provider.fetch_snapshot(request)
    except Exception as exc:
        return error_response(SnapshotStatus.INTERNAL_ERROR, request, "Unexpected provider error.", str(exc), provider.capabilities())


def get_capabilities() -> dict[str, Any]:
    return {
        "module": "competitor-snapshot",
        "version": MODULE_VERSION,
        "providers": [provider.capabilities() for provider in REGISTRY.values()],
    }


def get_health() -> dict[str, Any]:
    return {
        "status": "OK",
        "module": "competitor-snapshot",
        "version": MODULE_VERSION,
        "provider_count": len(REGISTRY),
    }

