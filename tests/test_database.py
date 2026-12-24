import tempfile
import unittest
from pathlib import Path

from exorcan.database import get_connection, initialize_database


class DatabaseTests(unittest.TestCase):
    def test_initializes_empty_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.sqlite3"
            initialize_database(path)
            with get_connection(path) as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0], 0)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM odds_observations").fetchone()[0], 0)
                self.assertIn("odds_wodd_decimal", {row[1] for row in conn.execute("PRAGMA table_info(odds_observations)")})

    def test_existing_database_is_migrated(self):
        import sqlite3
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "old.sqlite3"
            conn = sqlite3.connect(path)
            conn.executescript("""CREATE TABLE matches(id INTEGER PRIMARY KEY, home_name TEXT NOT NULL, away_name TEXT NOT NULL, created_at_utc TEXT NOT NULL); CREATE TABLE odds_observations(id INTEGER PRIMARY KEY, match_id INTEGER NOT NULL, provider TEXT NOT NULL, market_key TEXT NOT NULL, outcome_key TEXT NOT NULL, line_value TEXT, odds_decimal TEXT NOT NULL, captured_at_utc TEXT NOT NULL, raw_payload_id INTEGER);""")
            conn.close()
            initialize_database(path)
            with get_connection(path) as conn:
                self.assertIn("odds_wodd_decimal", {row[1] for row in conn.execute("PRAGMA table_info(odds_observations)")})

    def test_odds_observations_are_appendable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.sqlite3"
            initialize_database(path)
            with get_connection(path) as conn:
                conn.execute(
                    "INSERT INTO matches(home_name, away_name, created_at_utc) VALUES(?,?,?)",
                    ("Home", "Away", "2026-12-24T00:00:00Z"),
                )
                conn.executemany(
                    """INSERT INTO odds_observations
                    (match_id, provider, market_key, outcome_key, odds_decimal, captured_at_utc)
                    VALUES(1, 'test', '1x2', 'home', ?, ?)""",
                    [("1.90", "2026-12-24T00:00:01Z"), ("1.85", "2026-12-24T00:00:02Z")],
                )
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM odds_observations").fetchone()[0], 2)


if __name__ == "__main__":
    unittest.main()
