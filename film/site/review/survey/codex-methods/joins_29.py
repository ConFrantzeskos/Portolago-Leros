"""Summarise the two overlap_29 runs. Check the repaired joins in the saved town.
    joins_29.py before/over.csv after > results.csv
The second folder should contain over.csv, landed.csv, full.csv and wall.csv.
"""
import csv
from pathlib import Path
import sys
from itertools import groupby


def rows(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f)


def inspect(before, folder):
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("state site samples paired missing_public min_clear_mm max_clear_mm crossed".split())
    for phase, file in [("before", before), ("after", folder / "over.csv")]:
        seen = set()
        for k, g in groupby(rows(file), key=lambda r: r["site"]):
            group = list(g)
            paired = [r for r in group if r["walk"]]
            tile = k in ("hotel", "cinema")
            def mm(r):
                upper, lower = ("floor", "walk") if tile else ("walk", "earth")
                return round(1000 * (float(r[upper]) - float(r[lower])), 2)
            values = list(map(mm, paired))
            count = sum(z < 0 for z in values)
            absent = "" if tile else sum(not any(r[s] for s in ("walk", "kerb", "road")) for r in group)
            w.writerow([phase, k, len(group), len(paired), absent, min(values), max(values), count])
            if phase == "after":
                assert min(values) > 0, k
                if not tile:
                    assert absent <= {"sea": 9, "cut": 2}[k], k
            seen.add(k)
        assert seen == {"hotel", "cinema", "sea", "cut"}
    landing = list(rows(folder / "landed.csv"))
    steps = [r for r in landing if r["zone"] == "steps"]
    assert len(steps) == len({(r["x"], r["y"]) for r in steps}) == 81 * 47
    for r in landing:
        if r["zone"] == "cut":
            assert float(r["distance"]) <= .0002, r
        if r["zone"] == "sea":
            assert r["material"] == "Customs dressed stone", r
        if r["zone"] == "steps":
            assert r["material"] in {"Footpath cement", "Customs dressed stone"}, r
            assert float(r["z"]) >= 1.34, r
    sections = list(rows(folder / "full.csv"))
    assert len(sections) == 2412
    for r in sections:
        i = int(r["pair"])
        if i <= 6 and r["walk"] and r["floor"]:
            assert float(r["walk"]) < float(r["floor"]), r
        if 10 <= i <= 12:
            assert r["top"] != "Town ground", r
    wall = list(rows(folder / "wall.csv"))
    assert len(wall) == 8
    assert sum(r["crossing"] == "bay" for r in wall) == 3
    for r in wall:
        if r["crossing"] == "bay":
            assert .14 < float(r["rise"]) < .17, r
        else:
            assert float(r["front_y"]) < 19.96 < float(r["back_y"]), r


if __name__ == "__main__":
    inspect(*map(Path, sys.argv[1:]))
