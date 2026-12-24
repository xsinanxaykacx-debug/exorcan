import json, tempfile, threading, unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import server

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old_db=server.DB_PATH; cls.tmp=tempfile.TemporaryDirectory()
        server.DB_PATH=Path(cls.tmp.name)/"api.sqlite3"; server.initialize_database(server.DB_PATH)
        cls.http=ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
        cls.thread=threading.Thread(target=cls.http.serve_forever,daemon=True); cls.thread.start()
        cls.base=f"http://127.0.0.1:{cls.http.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown(); cls.http.server_close(); cls.thread.join()
        server.DB_PATH=cls.old_db; cls.tmp.cleanup()
    def request(self,path,body=None):
        data=None if body is None else json.dumps(body).encode()
        req=Request(self.base+path,data=data,headers={"Content-Type":"application/json"})
        with urlopen(req) as r: return r.status,json.loads(r.read())
    def test_health_ingest_matches_and_movement_api(self):
        self.assertEqual(self.request("/api/health")[1]["collector"],"ingest_api_ready")
        base={"provider":"iddaa","endpoint":"/event/1","provider_event_id":"1","home_name":"Alpha","away_name":"Beta",
          "odds":[{"market_key":"1x2","outcome_key":"home","odds_decimal":"2.05"}]}
        self.assertEqual(self.request("/api/ingest",base)[0],201)
        base["captured_at_utc"]="2026-12-24T12:00:02Z"; base["odds"][0]["odds_decimal"]="1.95"
        self.assertEqual(self.request("/api/ingest",base)[0],201)
        self.assertEqual(self.request("/api/matches")[1]["items"][0]["home_name"],"Alpha")
        self.assertEqual(self.request("/api/analysis/movements")[1]["count"],1)
        self.assertEqual(self.request("/api/overview")[1]["raw_payloads"],2)
    def test_invalid_snapshot_returns_400(self):
        with self.assertRaises(HTTPError) as err: self.request("/api/ingest",{"provider":"fake"})
        self.assertEqual(err.exception.code,400)
if __name__=="__main__": unittest.main()
