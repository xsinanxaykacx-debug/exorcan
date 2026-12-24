from __future__ import annotations
import json, mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from exorcan.database import initialize_database, get_connection
from exorcan.ingest import IngestError, ingest_snapshot, record_collection_error

ROOT=Path(__file__).resolve().parent
STATIC=ROOT/"static"
DB_PATH=ROOT/"data"/"exorcan.sqlite3"
HOST="127.0.0.1"
PORT=8766

class Handler(BaseHTTPRequestHandler):
    server_version="EXORCAN/0.2"
    def log_message(self, fmt, *args): print(f"[HTTP] {self.address_string()} - {fmt % args}")
    def send_json(self,payload,status=200):
        body=json.dumps(payload,ensure_ascii=False).encode("utf-8")
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body))); self.send_header("Cache-Control","no-store")
        self.end_headers(); self.wfile.write(body)
    def read_json(self):
        try: length=int(self.headers.get("Content-Length","0"))
        except ValueError as exc: raise IngestError("Content-Length geçersiz") from exc
        if length<=0 or length>5_000_000: raise IngestError("İstek gövdesi 1 byte ile 5 MB arasında olmalı")
        try: value=json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError,json.JSONDecodeError) as exc: raise IngestError("Geçerli UTF-8 JSON gerekli") from exc
        if not isinstance(value,dict): raise IngestError("JSON kökü nesne olmalı")
        return value
    def do_POST(self):
        path=urlparse(self.path).path
        if path=="/api/ingest":
            try: self.send_json({"status":"stored",**ingest_snapshot(DB_PATH,self.read_json())},201)
            except IngestError as exc: self.send_json({"error":"invalid_snapshot","message":str(exc)},400)
            except Exception as exc: self.send_json({"error":"ingest_failed","message":str(exc)},500)
            return
        if path=="/api/collection-errors":
            try:
                item=self.read_json(); status=item.get("http_status")
                if status is not None and (not isinstance(status,int) or not 100<=status<=599):
                    raise IngestError("http_status 100-599 aralığında tam sayı olmalı")
                record_collection_error(DB_PATH,item.get("provider","unknown"),item.get("endpoint","unknown"),
                  item.get("error_message","unspecified error"),status,item.get("response_body",""))
                self.send_json({"status":"recorded"},201)
            except IngestError as exc: self.send_json({"error":"invalid_error_record","message":str(exc)},400)
            return
        self.send_json({"error":"not_found"},404)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/api/health":
            try:
                with get_connection(DB_PATH) as conn: conn.execute("SELECT 1").fetchone()
                self.send_json({"status":"ok","database":"connected","collector":"ingest_api_ready","data_mode":"real_data_only"})
            except Exception as exc: self.send_json({"status":"error","database":"unavailable","error":str(exc)},503)
            return
        if path=="/api/overview":
            with get_connection(DB_PATH) as conn:
                result={key:conn.execute(sql).fetchone()[0] for key,sql in {
                  "matches":"SELECT COUNT(*) FROM matches","odds_observations":"SELECT COUNT(*) FROM odds_observations",
                  "collection_errors":"SELECT COUNT(*) FROM collection_errors","raw_payloads":"SELECT COUNT(*) FROM raw_payloads"}.items()}
            self.send_json(result); return
        if path=="/api/matches":
            with get_connection(DB_PATH) as conn:
                rows=conn.execute("""SELECT m.id,m.home_name,m.away_name,m.competition_name,m.status,
                  MAX(o.captured_at_utc) AS last_seen,COUNT(o.id) AS observation_count
                  FROM matches m LEFT JOIN odds_observations o ON o.match_id=m.id
                  GROUP BY m.id ORDER BY last_seen DESC,m.id DESC LIMIT 200""").fetchall()
            self.send_json({"items":[dict(r) for r in rows],"count":len(rows)}); return
        if path.startswith("/api/matches/") and path.endswith("/odds"):
            try:
                match_id=int(path.split("/")[3])
                if match_id<=0: raise ValueError
            except (ValueError,IndexError): self.send_json({"error":"invalid_match_id"},400); return
            with get_connection(DB_PATH) as conn:
                rows=conn.execute("""SELECT provider,market_key,outcome_key,line_value,odds_decimal,odds_wodd_decimal,captured_at_utc,raw_payload_id
                  FROM odds_observations WHERE match_id=? ORDER BY captured_at_utc DESC,id DESC LIMIT 5000""",(match_id,)).fetchall()
            self.send_json({"items":[dict(r) for r in rows],"count":len(rows)}); return
        if path=="/api/analysis/movements":
            with get_connection(DB_PATH) as conn:
                rows=conn.execute("""WITH ranked AS (SELECT o.*,LAG(odds_decimal) OVER
                  (PARTITION BY match_id,provider,market_key,outcome_key,line_value ORDER BY captured_at_utc,id) previous_odds
                  FROM odds_observations o)
                  SELECT r.match_id,m.home_name,m.away_name,r.provider,r.market_key,r.outcome_key,r.line_value,
                  r.previous_odds,r.odds_decimal,r.captured_at_utc FROM ranked r JOIN matches m ON m.id=r.match_id
                  WHERE r.previous_odds IS NOT NULL AND r.previous_odds<>r.odds_decimal
                  ORDER BY r.captured_at_utc DESC LIMIT 1000""").fetchall()
            self.send_json({"items":[dict(r) for r in rows],"count":len(rows)}); return
        if path=="/" or path=="/index.html": self.serve_file(STATIC/"index.html"); return
        target=(STATIC/path.lstrip("/")).resolve()
        if STATIC.resolve() not in target.parents or not target.is_file(): self.send_json({"error":"not_found"},404); return
        self.serve_file(target)
    def serve_file(self,target):
        if not target.is_file(): self.send_error(404); return
        body=target.read_bytes(); kind=mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if kind.startswith("text/") or target.suffix in {".js",".css"}: kind+="; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type",kind); self.send_header("Content-Length",str(len(body)))
        self.end_headers(); self.wfile.write(body)

def main():
    initialize_database(DB_PATH)
    print(f"EXORCAN API/UI: http://{HOST}:{PORT}")
    print(f"SQLite: {DB_PATH}")
    ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
if __name__=="__main__": main()
