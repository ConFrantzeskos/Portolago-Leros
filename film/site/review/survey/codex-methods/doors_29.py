"""Paired floor and walk probes on the assembled model. From the repository root:
    ../bl/bin/python -B .../doors_29.py town.blend pairs.csv
Always retain missing hits. The two rays deliberately straddle a boundary.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import canon
import querini


def samples():
    # The six 299 points, the paved belt at the Municipio and the customs loggia.
    for u, v in ((10, -3.92), (32, -3.88), (40, -2.45)):
        yield "hotel", "Arcade floor", (u, v - 1.0), (u, v)
    for v in (-1, 10, 21):
        yield "cinema", "Lost • Side portico floor", (2.5, v), (4.12, v)
    for x in (22, 28, 34):
        yield "townhall", "Floors and roofs", (x, 21.5), (x, 18)
    for u, v in (((3, 3), (1.2, 1.2)), ((4, 2), (6, -1.4)), ((2, 4), (-1.4, 6))):
        yield "customs", "Customs floors and roofs", u, v
    # Six shops and a front door along Querini's seafront. Use the same stations as seafront().
    h = querini.House.__new__(querini.House)
    h.path = querini.Path.poly(querini.g(*querini.OUTLINE["sea"]), closed=True)
    end = h.s(2848.22, -3918.31)
    for u in (30.825, 26.20, 21.125, 17.13, 13.05, 7.925, 2.825):
        q = lambda out: tuple(h.path.map(end - u, 0, out))[:2]
        yield "querini", "S • sea", q(.1 if u == 17.13 else -.04), q(.6)


def main(blend, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    points = list(samples())
    with bpy.data.libraries.load(str(Path(blend).resolve())) as (avail, _):
        keys = [key for key in avail.objects if any(key.split(".")[0] == k for _, k, *_ in points)]
    s.read(blend, [s.walk, s.road, s.kerb, s.soil] + keys)
    with open(output, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("site", "mesh", "floor_E", "floor_N", "walk_E", "walk_N", "floor", "walk", "road", "kerb", "soil", "rise"))
        for site, key, a, b in points:
            p, q = canon.on_grid(site, (a, b))
            hits = [(s.top(k, p, 1.95), k) for k in keys if k.split(".")[0] == key]
            hit = [(z, k) for z, k in hits if z is not None]
            floor, label = max(hit, default=(None, key))
            heights = [s.top(k, q) for k in (s.walk, s.road, s.kerb, s.soil)]
            rise = round(floor - heights[0], 5) if floor is not None and heights[0] is not None else None
            w.writerow([site, label, *np.round(p, 5), *np.round(q, 5), floor, *heights, rise])


if __name__ == "__main__":
    main(*sys.argv[1:])
    os._exit(0)
