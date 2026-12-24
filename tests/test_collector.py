import unittest
from exorcan.collector import live_events,event_detail,normalize_odds,betradar_id

class CollectorParserTests(unittest.TestCase):
    def test_live_event_filter(self):
        p={"isSuccess":True,"data":{"events":[{"i":1,"il":True},{"i":2,"il":False},{"il":True},None]}}
        self.assertEqual([x["i"] for x in live_events(p)],[1])
    def test_rejects_failed_list(self):
        with self.assertRaises(ValueError): live_events({"isSuccess":False,"data":{"events":[]}})
    def test_event_detail(self):
        self.assertEqual(event_detail({"isSuccess":True,"data":{"i":7}})["i"],7)
        with self.assertRaises(ValueError): event_detail({"isSuccess":False,"data":{}})
    def test_market_and_outcome_identity(self):
        markets=[{"i":11,"t":1,"st":2,"v":2.5,"o":[{"no":1,"n":"Over","odd":1.91,"wodd":1.90},{"no":2,"n":"Under","odd":1.89}]},
                 {"i":12,"t":1,"st":2,"v":3.5,"o":[{"no":1,"n":"Over","odd":2.1}]}]
        rows=normalize_odds(markets)
        self.assertEqual(len(rows),3); self.assertNotEqual(rows[0]["market_key"],rows[2]["market_key"])
        self.assertEqual(rows[0]["line_value"],"2.5"); self.assertEqual(rows[0]["odds_wodd_decimal"],"1.90")
        self.assertIsNone(rows[1]["odds_wodd_decimal"])
    def test_missing_price_is_skipped(self):
        self.assertEqual(len(normalize_odds([{"t":1,"st":1,"o":[{"no":1,"n":"Home"}]}])),0)
    def test_betradar_id_mapping(self):
        self.assertEqual(betradar_id({"data":{"provider":{"src":"BetRadar","sei":7749}}}),"7749")
        self.assertIsNone(betradar_id({"src":"other","sei":"1"}))
if __name__=="__main__": unittest.main()
