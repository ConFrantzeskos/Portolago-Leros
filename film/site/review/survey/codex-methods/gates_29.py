"""Read gates and a walking line from the town as saved. Run at the repository root.
    ../bl/bin/python -B .../gates_29.py town.blend gates.csv walk.csv
The villa probe runs from outside to inside. Positive metres are into the garden.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
import numpy as np
from shapely.geometry import LineString, Point

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import canon
import villas


def main(blend, gates, walk):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefixes = ("Garden walls, gates and paths", "Floors, steps and roofs", "Footings")
    with bpy.data.libraries.load(str(Path(blend).resolve())) as (available, _):
        targets = [[k for k in available.objects if k.startswith(p)] for p in prefixes]
    s.read(blend, [s.walk, s.kerb, s.road, s.gutter, s.soil, *(k for group in targets for k in group)])
    assert all(targets)
    with open(gates, "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(("site", "gate", "into", "east", "north", "walk", "kerb", "road", "soil", "yard", "step", "footing"))
        for site in villas.SITES:
            land = villas.LAND[site]
            fence = LineString(land["fence"])
            level = canon.place(site)["level"]
            for i, (x, y, width) in enumerate(land["gates"], 1):
                at = fence.project(Point(x, y))
                loc = lambda d: np.array(fence.interpolate(at + d).coords[0])
                t = loc(.01) - loc(-.01)
                inside = np.array([-t[1], t[0]]) / np.linalg.norm(t)
                for d in np.arange(-20, 91) / 10:
                    q = canon.on_grid(site, [loc(0) + d * inside])[0]
                    heights = [s.top(k, q, level + 2) for k in (s.walk, s.kerb, s.road, s.soil)]
                    near = [max((h for k in group if (h := s.top(k, q, level + .96)) is not None), default=None)
                            for group in targets]
                    w.writerow([site, i, d, *np.round(q, 5), *heights, *near])
    with open(walk, "w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(("east", "north", "walk", "kerb", "road", "gutter", "soil", "eye"))
        for i in range(133):
            east = 2674 + i / 4
            q = (east, -3764.085 + (east - 2676) * .1785)
            z = [s.top(k, q, 8) for k in (s.walk, s.kerb, s.road, s.gutter, s.soil)]
            eye = round(max(v for v in z if v is not None) + 1.60, 5)
            w.writerow([*np.round(q, 5), *z, eye])


if __name__ == "__main__":
    main(*sys.argv[1:])
    os._exit(0)
