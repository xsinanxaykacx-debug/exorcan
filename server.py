from __future__ import annotations

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from exorcan.database import initialize_database, get_connection

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
DB_PATH = ROOT / "data" / "exorcan.sqlite3"
HOST = "127.0.0.1"
PORT = 8766


class Handler(BaseHTTPRequestHandler):
    server_version = "EXORCAN/0.1"

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"[HTTP] {self.address_string()} - {fmt % args}")

    def send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/health":
            try:
                with get_connection(DB_PATH) as conn:
                    conn.execute("SELECT 1").fetchone()
                self.send_json({"status": "ok", "database": "connected",
                                "collector": "not_configured", "data_mode": "real_data_only"})
            except Exception as exc:
                self.send_json({"status": "error", "database": "unavailable",
                                "error": str(exc)}, 503)
            return

        if path == "/api/overview":
            with get_connection(DB_PATH) as conn:
                counts = {
                    "matches": conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0],
                    "odds_observations": conn.execute("SELECT COUNT(*) FROM odds_observations").fetchone()[0],
                    "collection_errors": conn.execute("SELECT COUNT(*) FROM collection_errors").fetchone()[0],
                }
            self.send_json(counts)
            return

        if path == "/api/matches":
            with get_connection(DB_PATH) as conn:
                rows = conn.execute(
                    """SELECT id, home_name, away_name, competition_name,
                              scheduled_at_utc, status
                       FROM matches ORDER BY scheduled_at_utc DESC, id DESC LIMIT 100"""
                ).fetchall()
            self.send_json({"items": [dict(row) for row in rows], "count": len(rows)})
            return

        if path == "/" or path == "/index.html":
            self.serve_file(STATIC / "index.html")
            return

        target = (STATIC / path.lstrip("/")).resolve()
        if STATIC.resolve() not in target.parents or not target.is_file():
            self.send_json({"error": "not_found"}, 404)
            return
        self.serve_file(target)

    def serve_file(self, target: Path) -> None:
        if not target.is_file():
            self.send_error(404)
            return
        content = target.read_bytes()
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if content_type.startswith("text/") or target.suffix in {".js", ".css"}:
            content_type += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def main() -> None:
    initialize_database(DB_PATH)
    print(f"EXORCAN API/UI: http://{HOST}:{PORT}")
    print(f"SQLite: {DB_PATH}")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
