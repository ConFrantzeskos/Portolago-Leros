"""Offline fault tests. Run with python3 -B research/test_review.py."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.db = review.tables()

    def test_live_export(self):
        review.validate(self.db)
        stored = review.catalogue.csl(list(self.db["catalogue"].values()))
        self.assertEqual({x["id"] for x in stored},
                         {k for k, v in self.db["catalogue"].items() if not v["same_as"]})
        self.assertTrue(all(r["copy"] == "held" for r in review.copies(self.db).values()))
        self.assertNotIn("X0030", review.copies(self.db))
        self.assertEqual(len(set(x["id"] for x in stored)), len(stored))

    def test_accent_and_case(self):
        self.assertEqual(review.fold("ΛΑΚΚΊ"), review.fold("Λακκί"))
        self.assertEqual(review.fold("Porto-Lago"), "porto lago")
        with patch.object(review, "public_files", return_value=[("x", "Mercato\nmarket\nΑγορά\nsupermarket")]):
            self.assertEqual(len(list(review.find(self.db, "αγορα"))), 3)

    def test_blind(self):
        self.assertEqual(set(review.packet(self.db, "Q02")), {"id","question","record"})

    def test_orphan_and_wrong_question(self):
        for v in ("MISSING","OBS03"):
            self.db["assessments"]["REV05"]["support"] = v
            with self.assertRaises(ValueError):
                review.validate(self.db)

    def test_independence(self):
        row = self.db["assessments"]["REV05"]
        row["state"] = "verified"
        other = self.db["readings"]["OBS08"]
        with self.assertRaises(ValueError):
            review.validate(self.db)
        other.update(reader="Second",blind="yes")
        review.validate(self.db)
        for change in ({"family":"market-ne"},{"family":"unknown"},{"blind":"no"},
                       {"reader":"Codex"},{"item":"X0017"},{"medium":"catalogue"}):
            bad = copy.deepcopy(self.db)
            bad["readings"]["OBS08"].update(change)
            with self.assertRaises(ValueError):
                review.validate(bad)
        self.db["catalogue"]["X0017"]["same_as"] = "G0100"
        with self.assertRaises(ValueError):
            review.validate(self.db)
        self.db["catalogue"]["X0017"]["same_as"] = ""
        row["state"] = "locked"
        with self.assertRaises(ValueError):
            review.validate(self.db)

    def test_conflict(self):
        self.db["assessments"]["REV05"]["challenge"] = "OBS08"
        with self.assertRaises(ValueError):
            review.validate(self.db)

    def test_blind_repeat(self):
        obs = self.db["readings"]
        self.db["assessments"]["REV05"]["state"] = "read alike"
        obs["OBS08"].update(reader="Second",blind="yes")
        with self.assertRaises(ValueError):
            review.validate(self.db)
        obs["OBS08"] = dict(obs["OBS07"],id="OBS08",reader="Second",blind="yes")
        review.validate(self.db)

    def test_reject_paths_and_nonpublic_scheme(self):
        for field, value in (("file","https://example.org/a%2Fb"),("file","ftp://example.org/book.pdf")):
            bad = copy.deepcopy(self.db)
            bad["catalogue"]["X0001"][field] = value
            with self.assertRaises(ValueError):
                review.validate(bad)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path = folder/"X0001"/"aslanidid_purgospita.pdf"
            path.parent.mkdir()
            path.write_bytes(b"sample")
            row = dict(review.copies(self.db)["X0001"],bytes="6",sha256=review.digest(path))
            self.assertFalse(review.audit([row],folder))
            path.write_bytes(b"damage")
            self.assertTrue(review.audit([row],folder))
            with self.assertRaises(ValueError):
                review.restore(row,folder)
            self.assertEqual(path.read_bytes(),b"damage")

    def test_changed_at_source(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            row = review.copies(self.db)["X0001"]
            self.assertTrue(review.audit([row],folder))
            with patch.object(review.subprocess,"run"):
                with self.assertRaises(ValueError):
                    review.restore(row,folder)
            self.assertEqual(list((folder / "X0001").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
