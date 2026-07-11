from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from competitor_snapshot.core import fetch_snapshot, get_capabilities, get_health
from competitor_snapshot.models import SnapshotStatus, error_response


class SnapshotRequestHandler(BaseHTTPRequestHandler):
    server_version = "CompetitorSnapshot/0.1.0"

    def do_GET(self) -> None:
        if self.path == "/health":
            self._write_json(200, get_health())
            return
        if self.path == "/capabilities":
            self._write_json(200, get_capabilities())
            return
        self._write_json(404, {"status": "NOT_FOUND", "error": {"message": "Unknown endpoint."}})

    def do_POST(self) -> None:
        if self.path != "/snapshot/fetch":
            self._write_json(404, {"status": "NOT_FOUND", "error": {"message": "Unknown endpoint."}})
            return
        try:
            content_length = int(self.headers.get("Content-Length") or "0")
            raw_body = self.rfile.read(content_length).decode("utf-8")
            request = json.loads(raw_body) if raw_body else {}
        except json.JSONDecodeError as exc:
            payload = error_response(SnapshotStatus.INVALID_URL, {}, "Request body must be valid JSON.", str(exc))
            self._write_json(400, payload)
            return
        self._write_json(200, fetch_snapshot(request))

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _write_json(self, status_code: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def make_server(host: str = "127.0.0.1", port: int = 8088) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), SnapshotRequestHandler)


def main() -> None:
    server = make_server()
    print(f"competitor-snapshot listening on http://{server.server_address[0]}:{server.server_address[1]}")
    server.serve_forever()


if __name__ == "__main__":
    main()

