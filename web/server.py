"""Minimal HTTP server: static files + optional JSON data endpoint."""
from __future__ import annotations

import json
import logging
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

logger = logging.getLogger(__name__)

# Serve from web/static; run from project root
STATIC_DIR = Path(__file__).resolve().parent / "static"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def do_GET(self):
        if self.path == "/api/summary" or self.path.startswith("/api/summary?"):
            self._serve_summary()
            return
        super().do_GET()

    def _serve_summary(self):
        """Return a minimal JSON summary for the dashboard (from storage)."""
        try:
            from web.data import get_summary_data

            payload = get_summary_data()
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", len(body))
            self.end_headers()
            self.wfile.write(body)
        except Exception as e:
            logger.exception("Summary failed: %s", e)
            self.send_response(500)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(f"Error: {e}".encode("utf-8"))

    def log_message(self, format, *args):
        logger.info("%s - %s", self.address_string(), format % args)


def run(port: int = 8080) -> None:
    server = HTTPServer(("", port), Handler)
    logger.info("Serving at http://localhost:%s (static + /api/summary)", port)
    server.serve_forever()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
