"""Run from the repository root with Blender Python. Give a folder with the
outputs full.csv, sections.csv and wall.csv. Write results to standard output.
Check read-only section CSVs. All heights in metres except *_mm. Bay x is on the hall sheet.
The last column tests dependence on each house's street controls, following levels_28.py.
It is a change in the smooth input surface, independent of any saved mesh differences.
"""
import csv
from decimal import Decimal as D
from itertools import groupby
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import canon


def rows(f):
    with Path(f).open(newline="") as stream:
        return list(csv.DictReader(stream))


def mm(hi, lo):
    return ((D(hi) - D(lo)) * 1000).quantize(D("0.01"))


def edge(g, material):
    k = next(j for j, r in enumerate(g) if r["top"] == "Street • footpath")
    a, b = g[k-1], g[k]
    if not material:
        return None, a, b
    assert k >= 4 and len(g) >= k+4
    changes = []
    for j in range(4):
        l, r = g[k-1-j], g[k+j]
        assert l["material"] == material and r["material"] == "Footpath cement"
        assert l["floor"] and r["walk"]
        assert abs(D(l["z"]) - D(l["floor"])) < D(".001")
        assert abs(D(r["z"]) - D(r["walk"])) < D(".001")
        changes.append(mm(l["z"], r["z"]))
    return changes, a, b


def trial():
    assert mm("1.048", "1.0") == mm("1.948", "1.90") == 48
    assert mm("1.948", "1.0") == 948
    a = {"material":"Stone", "top":"A", "floor":"1.048", "z":"1.048"}
    b = {"material":"Footpath cement", "top":"Street • footpath", "walk":"1", "z":"1"}
    g = [a]*4 + [b]*4
    assert edge(g, "Stone")[0] == [48]*4
    g[3] = {**a, "material":"Post"}
    try:
        edge(g, "Stone")
    except AssertionError:
        return
    raise AssertionError("Accepted a post as the lip")


def read():
    f = rows(Path(sys.argv[1]) / "full.csv")
    s = rows(Path(sys.argv[1]) / "sections.csv")
    assert len(f) == len(s) == 2412
    assert all(set(x.items()) <= set(y.items()) for x, y in zip(s, f))
    materials = {"hotel":"Threshold stone", "cinema":"Step marble",
                 "customs":"Customs dressed stone", "querini":"Shops steps"}
    groups = {}
    for key, group in groupby(f, lambda r: int(r["pair"])):
        g = list(group)
        site = g[0]["site"]
        assert all(mm(y["d"], x["d"]) == 25 for x, y in zip(g, g[1:]))
        label = materials[site] if key not in (6,7,8,9) else None
        changes, a, b = edge(g, label)
        assert a["material"] == (label or {6:"Pale travertine", 7:"Town ground", 8:"Plinth stone", 9:"Kerb stone"}[key])
        point = float(b["E"]), float(b["N"])
        record = (key, point, a["material"], a["z"], b["z"], mm(a["z"], b["z"]),
                  (changes[0] if changes else ""), (changes[-1] if changes else ""))
        groups.setdefault(site, []).append(record)
    hall = rows(Path(sys.argv[1]) / "wall.csv")
    assert len(hall) == 8
    for r in hall:
        if r["crossing"] == "wall":
            assert D(r["front_y"]) < D("19.96") < D(r["back_y"])
            continue
        assert not r["front_y"] and not r["back_y"] and mm(r["inset"], r["edge"]) == 5
        p = canon.on_grid("townhall", [(float(r["x"]), float(r["edge"]))])[0]
        lip = mm(r["threshold"], r["walk"])
        assert lip == mm(r["rise"], 0)
        groups["townhall"].append(("x"+r["x"], p, "Bay bevel", r["threshold"], r["walk"], lip, lip, ""))
    assert sum(len(g) for g in groups.values()) == 22
    return groups


def run():
    trial()
    assert not canon.test_land()
    shapes = canon.outlines()
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("site line walk_E walk_N inner_surface inner_z walk_z inner_minus_walk_mm accepted_lip_mm wider_175mm_lip_mm smooth_walk smooth_without_house change_mm".split())
    for site, g in read().items():
        en = np.asarray([row[1] for row in g]).T
        z = canon.pavement(*en)
        saved = canon._read["pavement"]
        others = {k: v for k, v in shapes.items() if k != site}
        with patch.object(canon, "outlines", return_value=others), patch.dict(canon._read):
            del canon._read["pavement"]
            apart = canon.pavement(*en)
        assert canon._read["pavement"] is saved and np.isfinite(apart).all()
        for (line, p, *data), full, own in zip(g, z, apart):
            w.writerow([site, line, *np.round(p, 5), *data, round(full, 5), round(own, 5), round(1000*(own-full), 2)])


if __name__ == "__main__":
    run()
