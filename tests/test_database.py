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
