"""A deliberately small mock OpenAI-style service for local Docker demos."""

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def make_handler(kind: str):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/health":
                self._send(200, {"status": "ok", "service": kind, "mode": "mock"})
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self) -> None:  # noqa: N802
            if self.path == "/v1/chat/completions":
                self._send(200, {"id": "mock-response", "service": kind, "json_valid": True})
            else:
                self._send(404, {"error": "not found"})

        def log_message(self, _format: str, *_args: object) -> None:
            return

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kind", choices=("stt", "llm"), required=True)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    HTTPServer(("0.0.0.0", args.port), make_handler(args.kind)).serve_forever()


if __name__ == "__main__":
    main()
