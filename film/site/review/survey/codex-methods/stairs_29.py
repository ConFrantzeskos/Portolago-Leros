"""Read each garden stair in a saved bare town at three positions across it.
From repository root with Blender's Python, pass town.blend and stairs.csv.
All coordinates and readings in metres. N and S are the two ends of the house.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
from terrace_29 import garden_surfaces
import canon


# Station independently from the test table. Start at the top of the run.
# Include the old stair to the north of A as well as its new partner.
lines = [(1, "N", -0.90, 14.50, 0, 1, 7), (1, "S", 14.50, -0.90, 1, 0, 8),
         (2, "N", 4.20, -0.65, -1, 0, 8), (2, "S", 29.80, -0.65, 1, 0, 6),
         (3, "N", 27.27, 0.05, 0, 1, 8), (3, "S", -2.90, 17.10, 0, 1, 6),
         (4, "N", -2.90, 9.00, 0, 1, 4), (4, "S", 35.90, 9.00, 0, 1, 4)]


def run(blend, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = garden_surfaces(blend)
    s.read(blend, [s.soil, s.walk, s.road] + sum(groups, []))
    errors = []
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("site side across d e n earth walk road yard steps footings height drop".split())
        for k, side, x, y, u, v, expected in lines:
            site = f"villa-0{k}"
            ceiling = canon.place(site)["level"] + 0.84
            for across in (-0.34, 0, 0.34):
                prev, drops, changes = None, [], []
                # Sample at half stations to avoid the exact nose of a tread.
                for d in np.arange(-0.375, (expected - 1) * 0.30 + 0.55, 0.05):
                    q = canon.on_grid(site, [(x + u*d - v*across, y + v*d + u*across)])[0]
                    z = [s.top(name, q, ceiling) for name in (s.soil, s.walk, s.road)]
                    z.extend(max((a for name in g if (a := s.top(name, q, ceiling)) is not None),
                                 default=None) for g in groups)
                    top = max(a for a in z if a is not None)
                    diff = None if prev is None else round(prev - top, 5)
                    w.writerow([site, side, across, round(d, 3), *np.round(q, 5), *z, top, diff])
                    if diff is not None and abs(diff) > 0.025:
                        changes.append((round(d, 3), diff))
                        if diff > 0.10:
                            drops.append(diff)
                    if (z[3] is None and z[4] is None) or top != max(a for a in z[3:5] if a is not None):
                        errors.append((site, side, across, round(d, 3), "no hard surface"))
                    prev = top
                print(site, side, across, len(drops), min(drops or [0]), max(drops or [0]))
                if (len(drops) != expected or len(changes) != expected or
                        any(r < 0.13 or r > 0.171 for r in drops)):
                    errors.append((site, side, across, changes))
    if errors:
        raise AssertionError(errors[:20])


if __name__ == "__main__":
    run(*sys.argv[1:])
    os._exit(0)
