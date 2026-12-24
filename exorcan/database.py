from __future__ import annotations
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS matches (id INTEGER PRIMARY KEY, sport TEXT NOT NULL DEFAULT 'football', home_name TEXT NOT NULL, away_name TEXT NOT NULL, competition_name TEXT, scheduled_at_utc TEXT, status TEXT NOT NULL DEFAULT 'unknown', created_at_utc TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS provider_events (id INTEGER PRIMARY KEY, match_id INTEGER NOT NULL REFERENCES matches(id), provider TEXT NOT NULL, provider_event_id TEXT NOT NULL, UNIQUE(provider, provider_event_id));
CREATE TABLE IF NOT EXISTS raw_payloads (id INTEGER PRIMARY KEY, provider TEXT NOT NULL, endpoint TEXT NOT NULL, captured_at_utc TEXT NOT NULL, http_status INTEGER, content_type TEXT, payload_sha256 TEXT NOT NULL, body BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS odds_observations (id INTEGER PRIMARY KEY, match_id INTEGER NOT NULL REFERENCES matches(id), provider TEXT NOT NULL, market_key TEXT NOT NULL, outcome_key TEXT NOT NULL, line_value TEXT, odds_decimal TEXT NOT NULL, captured_at_utc TEXT NOT NULL, raw_payload_id INTEGER REFERENCES raw_payloads(id), odds_wodd_decimal TEXT);
CREATE INDEX IF NOT EXISTS idx_odds_match_time ON odds_observations(match_id, captured_at_utc);
CREATE INDEX IF NOT EXISTS idx_raw_provider_time ON raw_payloads(provider, captured_at_utc);
CREATE TABLE IF NOT EXISTS collection_errors (id INTEGER PRIMARY KEY, provider TEXT NOT NULL, endpoint TEXT NOT NULL, occurred_at_utc TEXT NOT NULL, http_status INTEGER, response_body TEXT, error_message TEXT NOT NULL);
"""
@contextmanager
def get_connection(path: Path) -> Iterator[sqlite3.Connection]:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn=sqlite3.connect(path,timeout=15); conn.row_factory=sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON"); conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn; conn.commit()
    except Exception:
        conn.rollback(); raise
    finally: conn.close()
def initialize_database(path: Path) -> None:
    with get_connection(path) as conn:
        conn.executescript(SCHEMA)
        columns={row[1] for row in conn.execute("PRAGMA table_info(odds_observations)")}
        if "odds_wodd_decimal" not in columns:
            conn.execute("ALTER TABLE odds_observations ADD COLUMN odds_wodd_decimal TEXT")
