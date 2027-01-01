"""Reproduce the Portolago record cases with canon-sources.csv present."""
import unittest

import record


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = record.gather()
        cls.by_id = {c["id"]: c for c in cls.r.claims}

    def test_cinema_hold(self):
        c = self.by_id["cinema:what-shape"]
        self.assertIn("codex hold", c["judged"])
        self.assertLess(record.standing(c), 3)

    def test_hold_with_two_roots(self):
        c = {**self.by_id["cinema:what-shape"], "roots": ["one", "two"]}
        self.assertLess(record.standing(c), 3)

    def test_two_names_for_one_reading(self):
        c = {**self.by_id["cinema:what-shape"], "roots": ["photo", " photo "], "judged": []}
        self.assertLess(record.standing(c), 3)

    def test_the_whole_market_vote_is_no_dial_verdict(self):
        c = self.by_id["market.tower.dial.west:what-shape:built"]
        self.assertLess(record.standing(c), 3)

    def test_no_location_is_no_source(self):
        r = record.Record()
        r.thing("airmen", "Airmen", "building", 4)
        r.claim("airmen", "was it there", "never built", ["None for the place"])
        self.assertTrue(any("no source" in e for e in record.faults(r)))

    def test_preserve_dossier_evidence_separately(self):
        for k in ("airmen", "ginnasio"):
            self.assertTrue(any(c["about"] == k and c["asks"] == "where" and c["basis"] == "not known"
                                for c in self.r.claims))
            self.assertTrue(self.by_id[k + ":was-it-there:dossier-02"]["sources"])

    def test_unmeasured_yards(self):
        for k in ("barracks", "warehouse-25", "casarossa-27", "gonia-26"):
            self.assertEqual(self.by_id[k + ":how-high"]["basis"], "inferred")

    def test_survey_is_a_road_grade_plus_a_kerb(self):
        for n in range(27, 32):
            c = self.by_id[f"land.streets.{n}:how-high"]
            self.assertEqual(c["period"], "26 February 1935")
            self.assertEqual(c["basis"], "inferred")
            self.assertIn("kerb", c["limits"])
            self.assertEqual(c["sources"], ["O0696"])

    def test_quay_is_an_estimate(self):
        for n in (25, 26):
            c = self.by_id[f"land.streets.{n}:how-high"]
            self.assertNotEqual(c["period"], "1934")
            self.assertEqual(c["basis"], "inferred")

    def test_frames_behind_a_web_page(self):
        phrase = next(w for w in self.r.named if w.startswith("three views over the centre"))
        self.assertEqual(self.r.numbers([phrase]), ["O0619", "O0626", "O0638"])

    def test_both_sources_for_the_tower(self):
        self.assertEqual(self.by_id["market.tower:where:1"]["sources"], ["X0017", "X0183"])

    def test_sheet_and_picture(self):
        self.assertEqual(self.by_id["market.shops.bay.width:where:1"]["sources"], ["X0017", "O0709"])

    def test_positive_control(self):
        self.assertEqual(record.standing(self.by_id["market:what-shape"]), 3)
        self.assertEqual(record.faults(self.r), [])


if __name__ == "__main__":
    unittest.main()
