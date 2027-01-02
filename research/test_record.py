"""The record refuses what it must refuse. Run: python3 research/test_record.py"""
import unittest

import objects
import record


class Planted(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.whole = record.gather()

    def fresh(self):
        r = record.Record()
        r.sources = {"X0001": {}, "X0183": {}}
        r.thing("market", "Mercato", "building", 4)
        return r

    def test_the_record_as_it_stands_has_no_fault(self):
        self.assertEqual(record.faults(self.whole), [])

    def test_a_chain_of_written_figures_comes_to_its_total(self):
        sums = {}
        for c in self.whole.claims:
            if c["chain"]:
                sums.setdefault((c["about"], c["words"][0], c["chain"]), {"total": [], "part": []})[c["in_chain"]].append(float(c["says"]))
        off = {k[0]: round(s["total"][0] - sum(s["part"]), 2) for k, s in sums.items() if s["total"] and abs(s["total"][0] - sum(s["part"])) > 0.004}
        self.assertEqual(off, {"school": 0.05})                              # the sheet's own slip, November 1934
        self.assertGreater(len(sums), 30)

    def test_surviving_roof_does_not_prove_a_building_in_1938(self):
        for key in ("plot-118", "plot-145", "plot-40a", "plot-north", "plot-west", "regina-low", "regina-long"):
            claims = [c for c in self.whole.claims if c["about"] == key]
            self.assertTrue(any(c["period"] == "2024" and c["asks"] == "where" for c in claims))
            self.assertTrue(any(c["period"] == "2015" and c["unit"] == "storeys" for c in claims))
            early = [c for c in claims if c["period"] == "1938"]
            self.assertEqual([(c["asks"], c["basis"]) for c in early], [("was it there", "inferred")])

    def test_a_claim_without_a_source_is_refused(self):
        r = self.fresh()
        r.claim("market", "where", [0, 0])
        self.assertIn("no source", record.faults(r)[0])

    def test_the_same_claim_passes_once_it_says_that_it_is_inferred(self):
        r = self.fresh()
        r.claim("market", "where", [0, 0], basis="inferred")
        self.assertEqual(record.faults(r), [])

    def test_a_source_that_the_library_lacks_is_refused(self):
        r = self.fresh()
        r.claim("market", "where", [0, 0], ["X9999, p. 3"])
        self.assertIn("the library has no X9999", record.faults(r)[0])

    def test_a_claim_about_nothing_is_refused(self):
        r = self.fresh()
        r.claim("lighthouse", "where", [0, 0], ["X0001"])
        self.assertIn("nothing is called lighthouse", record.faults(r)[0])

    def test_one_name_is_used_once(self):
        r = self.fresh()
        for _ in range(2):
            r.claim("market", "where", [0, 0], ["X0001"])
        self.assertIn("taken", record.faults(r)[0])

    def test_one_reader_who_holds_it_back_is_enough(self):
        c = dict(basis="source", words=["a print"], sources=["X0002"], roots=["a", "b"], part="", judged=["codex hold", "antigravity passes"])
        self.assertEqual(record.standing(c), 2)
        self.assertEqual(record.standing(c | {"judged": ["antigravity passes"]}), 3)

    def test_half_a_number_is_still_words_only(self):
        c = dict(basis="source", words=["seven photographs"], sources=["X0002"], roots=[], part="yes", judged=[])
        self.assertEqual(record.standing(c), 1)

    def test_a_level_has_the_date_of_its_own_sheet(self):
        marks = [c for c in self.whole.claims if c["about"].startswith("land.") and "O0696" in c["words"]]
        self.assertEqual({c["period"] for c in marks}, {"26 February 1935"})

    def test_two_readings_of_one_picture_are_one_root(self):
        here = {c["about"]: c for c in self.whole.claims if c["id"].endswith(":where")}
        self.assertEqual(here["barracks"]["roots"], ["esri-2024", "microsoft"])            # fit and c_fit both read the picture of 2024

    def test_a_page_that_many_records_share_names_none_of_them(self):
        r = self.fresh()
        same = {"same_as": "", "kind": "photograph", "page": "https://example.org/album"}
        r.sources |= {"O0001": same, "O0002": same}
        r.by_address["example.org/album"] = ["O0001", "O0002"]
        self.assertEqual(r.at("https://example.org/album"), [])

    def test_every_piece_of_a_tied_model_has_its_claim_or_says_that_it_has_none(self):
        for building in objects.buildings():
            self.assertEqual(objects.faults(building), [])

    def test_the_first_line_that_fits_counts_and_numbers_stand_for_any(self):
        self.assertTrue(objects.pattern("market_column_#").fullmatch(objects.plain("16 • market_column_4.001")))
        self.assertFalse(objects.pattern("market_column_#").fullmatch(objects.plain("16 • market_column_4_capital.001")))
        self.assertEqual(objects.plain("16 • Line • Terracotta • drip bead"), "Terracotta • drip bead")


if __name__ == "__main__":
    unittest.main()
