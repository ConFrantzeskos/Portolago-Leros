"""The library's own tests, each with a planted fault. Run: python3 -B research/test_library.py"""
import csv
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import library as lib


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    disk, lib.DB, lib.SHELF = tmp / "disk", tmp / "library.db", tmp / "shelf"
    put(disk / "deck/p1.png", "one")
    put(disk / "deck/p2.png", "two")
    put(disk / "again/p1.png", "one")                                      # the same page, kept twice
    put(disk / "deck/p1.txt", "Nel 1936 il κουρεῖον di Portolago apriva presso la dogana di qwertz.")
    put(disk / "web/a.html", "<script>Portolago zxcvb</script><p>L&#39;arrivo a Lero, uiopas</p>")
    put(disk / "private/me.png", "secret")
    put(disk / "not-sources.txt", "^private/\n")
    lib.scan(disk, "test")
    shelf = {r["work"]: r for r in lib.shelf()}
    assert set(shelf) == {"deck", "web/*.html"}, shelf.keys()              # the copy is one work, the private one is nowhere
    assert shelf["deck"]["read"] == "no" and not lib.done(shelf["deck"]) and not lib.check()

    # A page is found in any language, without its accents; what a script says isn't a page
    assert lib.ask("customs qwertz")[0]["page"][0][0] == "deck/p1.txt"
    assert lib.ask("κουρειον")[0]["page"] and lib.ask("uiopas")[0]["page"] and not lib.ask("zxcvb")[0]["page"]
    two = [dict(id=i, sha256="a", file=f, page="", same_as=s) for i, f, s in (("A1", "x", ""), ("A2", "y", ""), ("A3", "x", ""), ("A4", "z", "A1"))]
    assert lib.same_print(two) == ["A1 and A2 have one fingerprint and two addresses"]
    wrong = ("Το Λακκί της Λέρου " * 30).encode("cp1253").decode("latin-1")
    assert "Λακκί" in lib.greek(wrong) and lib.greek("perché città è così " * 40).startswith("perché")
    # Our own words: an apostrophe, a slash, a hyphen, a number, a question with nothing in it
    for q in ("dell'albergo", "O0616/X0016", "sea-wall", "town OR hall", 'a "quote', "the", "X0183"):
        lib.ask(q)
    assert lib.ask("X0183")[0]["source"][0][0] == "X0183" and lib.ask("hotel arches")[0]["claim"]
    assert "plan" in lib.ask("plans")[1] and "plan" not in lib.ask("planted")[1]

    def write(**change):
        r = dict(shelf["deck"]); r.pop("desk"); r.update(change)
        with open(lib.SHELF / "test.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, lib.COLUMNS); w.writeheader(); w.writerow(r)
        return lib.check(), lib.done(lib.shelf()[0])

    whole = dict(read="all", by="A reader", on="2027-01-02", bears="yes")
    assert write(**whole | {"read": "part"}) == ([], False)
    assert write(**whole) == ([], True)
    assert write(**whole, id="X0183") == ([], True)
    assert write(**whole | {"bears": "no"}) == ([], True)
    for fault in ({"by": ""}, {"on": "yesterday"}, {"bears": "perhaps"}, {"read": "nearly"}, {"id": "X9999"}, {"kind": "thing"}):
        assert write(**whole | fault)[0], f"not caught: {fault}"

    # A page that comes in later opens the work again
    write(**whole, id="X0183")
    put(disk / "deck/p3.png", "three")
    lib.scan(disk, "test")
    assert {r["work"]: r for r in lib.shelf()}["deck"]["read"] == "part"
print("library tests OK")
