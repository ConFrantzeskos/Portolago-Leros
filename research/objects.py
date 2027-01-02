"""Which claims speak for a piece of a model, and which pieces nobody speaks for.

    python3 objects.py market                       the count, the pieces without a claim, the parts of the record without a piece
    python3 objects.py market "market_column_4"     what the record says about one piece

record/objects/<building>-model.csv lists the objects of the building in the town, with their boxes (pipeline/vision/inventory.py writes it). record/objects/<building>.csv ties them to the parts in
record/<building>.csv by name: * stands for anything, # for a number, and the first line that fits counts. A line without a part is a piece of the model that
no source speaks for, and says so. Nothing here changes the model or the record.
"""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "record"


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pattern(words):
    return re.compile("".join(".*" if c == "*" else r"\d+" if c == "#" else re.escape(c) for c in words))


def plain(name):
    """Blender numbers a second object of one name, and the town puts the building's own number in front: neither is part of the name."""
    return re.sub(r"^\d+ • (Line • )?|\.\d{3}$", "", name)


def tie(building):
    """(object, the line that ties it or None) for every object of the model."""
    lines = [(pattern(r["objects"]), r) for r in rows(HERE / "objects" / f"{building}.csv")]
    return [(o, next((r for p, r in lines if p.fullmatch(plain(o["object"]))), None))
            for o in rows(HERE / "objects" / f"{building}-model.csv")]


def parts(row):
    return [p.strip() for p in row["parts"].split(";") if p.strip()]


def faults(building):
    """What is wrong with the ties themselves."""
    known, tied = {r["part"] for r in rows(HERE / f"{building}.csv")}, tie(building)
    out = [f"{building}: no line ties the object {o['object']}" for o, r in tied if r is None]
    out += [f"{building}: {r['objects']} is tied to {p}, which the record doesn't have" for r in rows(HERE / "objects" / f"{building}.csv") for p in parts(r) if p not in known]
    out += [f"{building}: {r['objects']} has neither a part nor a reason" for r in rows(HERE / "objects" / f"{building}.csv") if not parts(r) and not r["note"]]
    fits = {r["objects"] for _, r in tied if r}
    out += [f"{building}: no object fits {r['objects']}" for r in rows(HERE / "objects" / f"{building}.csv") if r["objects"] not in fits]
    return out


def buildings():
    return sorted(p.stem for p in (HERE / "objects").glob("*.csv") if not p.stem.endswith("-model"))


def main(building, name=None):
    tied, claims = tie(building), rows(HERE / f"{building}.csv")
    if name:
        for o, r in tied:
            if name in (o["object"], plain(o["object"])):
                print(name, "|", r["note"] if r else "tied to nothing")
                for c in claims:
                    if r and c["part"] in parts(r):
                        print(f"  {c['name']}: {c['asks']}? {c['says']} {c['unit']} ({c['period']}, {c['grade']}, {c['basis']}) {c['words']}")
                return
        sys.exit(f"no object called {name}")
    for f in faults(building):
        print("WRONG", f)
    spoken = {p for _, r in tied if r for p in parts(r)}
    bare = [(o, r) for o, r in tied if r and not parts(r)]
    print(f"{building}: {len(tied)} objects, {len(tied) - len(bare)} with claims, {len(bare)} that no source speaks for")
    for note in dict.fromkeys(r["note"] for _, r in bare):
        print(f"  {sum(r['note'] == note for _, r in bare)}: {note}")
    names = {c["part"]: c["name"] for c in claims}
    print(f"in the record and not in the model, or in it without an object of its own ({sum(p not in spoken for p in names)}):")
    for p in names:
        if p not in spoken:
            print(f"  {p}: {names[p]}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
