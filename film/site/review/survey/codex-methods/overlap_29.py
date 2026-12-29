"""Find crossings away from the nineteen sections. Blender Python, from the repo root.
    overlap_29.py town.blend results.csv
Spacing in plan 100 mm, half a cell in from the low limits on the sheet.
Values in metres above datum. Blank means no surface hit.
"""
import csv
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import canon


def field(x0, x1, y0, y1):
    return [(x, y) for x in np.arange(x0+.05, x1, .10)
            for y in np.arange(y0+.05, y1, .10)]


def run(blend, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    floors = {"hotel": "Arcade floor", "cinema": "Lost • Side portico floor"}
    s.read(blend, [s.walk, s.soil, s.road, s.kerb, *floors.values()])
    with open(output, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("site x y E N floor walk earth kerb road".split())
        for site, mesh in floors.items():
            m = s.surfaces[mesh]
            points = canon.on_sheet(site, [(m.matrix_world @ Vector(v))[:2] for v in m.bound_box])
            a, b = np.floor(np.min(points, axis=0))
            c, d = np.ceil(np.max(points, axis=0))
            xy = field(a, c, b, d)
            for (x, y), p in zip(xy, canon.on_grid(site, xy)):
                z = s.top(mesh, p, 1.95)
                if z is not None:
                    w.writerow([site, *np.round([x, y, *p], 5), z, s.top(s.walk, p), s.top(s.soil, p),
                                s.top(s.kerb, p), s.top(s.road, p)])
        # Test the approach from the front door to the quay and the cut corner.
        # The first rectangle ends before the loading bay. The second turns 45 degrees.
        for side, xy in [("sea", field(4.4, 14.1, -5.5, 0)),
                         ("cut", [((u-v)*2**-.5, 4.4-(u+v)*2**-.5) for u, v in field(0, 6.2, 0, 3)])]:
            for (x, y), p in zip(xy, canon.on_grid("customs", xy)):
                w.writerow([side, *np.round([x, y, *p], 5), "",
                            *[s.top(k, p) for k in (s.walk, s.soil, s.kerb, s.road)]])


if __name__ == "__main__":
    run(*sys.argv[1:])
    os._exit(0)
