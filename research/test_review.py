"""Offline fault tests. Run with python3 -B research/test_review.py."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import review

sys.path.insert(0, str(Path(__file__).parent / "bibliography"))
import merge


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

    def test_held_copy_needs_receipt(self):
        self.db["receipts"].pop("X0001")
        with self.assertRaisesRegex(ValueError, "X0001"):
            review.validate(self.db)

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

    def test_historical_http_is_local_only(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            f = base/"X0001"/"historic.pdf"
            f.parent.mkdir()
            f.write_bytes(b"known")
            row = dict(review.copies(self.db)["X0001"], file="http://example.org/historic.pdf",
                       bytes="5", sha256=review.digest(f))
            self.assertFalse(review.audit([row], base))
            with patch.object(review.subprocess, "run") as fetch:
                with self.assertRaisesRegex(ValueError, "HTTPS"):
                    review.restore(row, base)
                fetch.assert_not_called()
            for url in ["http://user@example.org/a", "http://example.org/a%2Fb", "file:///a"]:
                with self.assertRaises(ValueError):
                    review.filename(url, local=True)

    def test_extensionless_pdf_and_false_suffix(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            files = {}
            for key, name, data in [("X0001", "content", b"%PDF-1.4"), ("X0002", "wrong.pdf", b"<html>")]:
                f = base/key/name
                f.parent.mkdir()
                f.write_bytes(data)
                files[key] = dict(id=key, file="https://example.org/"+name, kind="document", sha256=review.digest(f))
            with patch.object(review, "ARCHIVE", base), patch.object(review, "public_files", return_value=[]), \
                 patch.object(review, "copies", return_value=files), \
                 patch.object(review.subprocess, "check_output", return_value=b"Leros") as run:
                self.assertEqual([x["source"] for x in review.find(self.db, "Leros", True)], ["X0001"])
                run.assert_called_once()
                self.assertEqual(run.call_args[0][0][2], str(base/"X0001"/"content"))

    def test_decision_filename(self):
        from urllib.parse import quote
        code = "9Μ76Η-ΣΥΞ"
        url = "https://diavgeia.gov.gr/doc/" + quote(code)
        self.assertEqual(review.filename(url), code + ".pdf")
        self.assertEqual(review.filename(url, local=True), code + ".pdf")
        self.assertEqual(review.filename(url + ".pdf"), code + ".pdf")
        self.assertEqual(review.filename(url.replace("/doc/", "/decision/view/")), code)
        self.assertEqual(review.filename(url.replace(".gov.gr", ".invalid")), code)
        with self.assertRaises(ValueError):
            review.filename(url + "%2Fa")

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


class MergeTests(unittest.TestCase):
    def test_a_list_given_twice_counts_once(self):
        row = lambda **k: {c: k.get(c, "") for c in merge.COLUMNS} | {"state": "not said"}
        page = "https://example.org/a/long/address/of/a/list"
        works = [row(title="Lero", author="Rossi", year="1933"), row(title="Lero", author="Bianchi", year="1933"),
                 row(title="Il porto militare", author="Neri", where_to_read=page), row(title="Carta nautica", author="Verdi", where_to_read=page),
                 row(title="Porto militare di Lero", author="Neri", where_to_read=page),
                 row(title="Leros: Island of Exile", year="2018", published_in="Issue 19"), row(title="Leros: Island of Exile", year="2018", published_in="Movements 4.2")]
        self.assertEqual([len(merge.merge(map(dict, x))) for x in (works, works * 2)], [6, 6])

    def test_one_shelf_is_not_one_book(self):
        page = "https://example.org/reading-list/"
        def entry(title, date="", address=page, issue=""):
            return dict.fromkeys(merge.COLUMNS, "") | {
                "title": title, "year": date, "where_to_read": address,
                "published_in": issue, "state": "not said"}
        books = [entry("A Leros story of culture and education", "2019"),
                 entry("Leros, il mio viaggio", "2024"),
                 entry("Leros, il mio viaggio", "2024", issue="Issue 2")]
        self.assertEqual(len(merge.merge(books)), 2)
        different = [entry("Island of exile", "2018", issue=f"Issue {n}") for n in (2, 19)]
        self.assertEqual(len(merge.merge(different)), 2)
        variants = [entry("Lakki, a 1930's model town", "2023", page + "one"),
                    entry("Lakki, a 1930s model town"),
                    entry("Lakki, a 1930’s model town", "2023")]
        from itertools import permutations
        for order in permutations(variants):
            self.assertEqual(len(merge.merge(order)), 1)


if __name__ == "__main__":
    unittest.main()
