import tempfile, unittest
from pathlib import Path
from exorcan.database import get_connection, initialize_database
from exorcan.ingest import IngestError, ingest_snapshot, record_collection_error

class IngestTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.db=Path(self.tmp.name)/"test.sqlite3"; initialize_database(self.db)
    def tearDown(self): self.tmp.cleanup()
    def snapshot(self,price="1.90",captured="2026-12-24T12:00:00Z"):
        return {"provider":"iddaa","endpoint":"/sportsbook/event/123","provider_event_id":"123",
          "home_name":"Home FC","away_name":"Away FC","competition_name":"Test League","status":"live",
          "captured_at_utc":captured,"raw_payload":{"i":123,"opaque":True},
          "odds":[{"market_key":"1x2","outcome_key":"home","odds_decimal":price}]}
    def test_repeated_snapshot_reuses_match_and_appends_every_observation(self):
        a=ingest_snapshot(self.db,self.snapshot()); b=ingest_snapshot(self.db,self.snapshot("1.85","2026-12-24T12:00:02Z"))
        self.assertEqual(a["match_id"],b["match_id"])
        with get_connection(self.db) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM matches").fetchone()[0],1)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM odds_observations").fetchone()[0],2)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM raw_payloads").fetchone()[0],2)
    def test_provider_ids_are_namespaced(self):
        ingest_snapshot(self.db,self.snapshot()); d=self.snapshot(); d["provider"]="sportradar"; ingest_snapshot(self.db,d)
        with get_connection(self.db) as c: self.assertEqual(c.execute("SELECT COUNT(*) FROM matches").fetchone()[0],2)
    def test_invalid_odds_writes_nothing(self):
        with self.assertRaises(IngestError): ingest_snapshot(self.db,self.snapshot("1.0"))
        with get_connection(self.db) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM matches").fetchone()[0],0)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM raw_payloads").fetchone()[0],0)
    def test_timezone_is_required(self):
        with self.assertRaises(IngestError): ingest_snapshot(self.db,self.snapshot(captured="2026-12-24T12:00:00"))
    def test_collection_errors_keep_http_evidence(self):
        record_collection_error(self.db,"iddaa","/event","HTTP 503",503,"maintenance")
        with get_connection(self.db) as c:
            row=c.execute("SELECT http_status,response_body FROM collection_errors").fetchone()
            self.assertEqual((row[0],row[1]),(503,"maintenance"))
if __name__=="__main__": unittest.main()
