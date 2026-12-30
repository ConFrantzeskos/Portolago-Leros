"""Measure the back of the walk on a saved bare town. From the repository root:
    ../bl/bin/python -B film/site/review/survey/codex-methods/edges_29.py run/new.blend run/edges.csv
Metres. No substitution for a missed ray. Buildings and fences stay off the
rays to expose intrusions of one surface into another under the wall.
"""
import csv
from math import hypot
import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np
from shapely.geometry import LineString, Point

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import canon
import villas


def height(which, p):
    return s.top(which, p, 10)


def slope(point):
    ok, _, normal, _ = s.surfaces[s.soil].ray_cast(Vector((*point, 10)), Vector((0, 0, -1)), distance=13)
    return hypot(normal.x, normal.y) / max(abs(normal.z), 0.00001) if ok else None


def cuts():
    # Claude's original west bank and two other unbuilt areas. The final
    # metre of each cut starts on the walking surface. Search both ways.
    for n in range(-3798, -3785):
        yield "west", (2664.4 - 0.242 * (n + 3798), n), (-1, 0)
    for n in range(-3685, -3676):
        yield "flats", (2899 + 0.20 * (n + 3685), n), (-1, 0)
    # The triangle between the church and the shops. Test all three edges.
    for name, a, b in (("triangle-E", (2867.5, -3831.4), (2876.1, -3789.8)),
                       ("triangle-N", (2873.6, -3789.1), (2849.3, -3804.4)),
                       ("triangle-W", (2849.3, -3804.4), (2862.8, -3830.5)),
                       ("east", (2896.6, -3763.8), (2878.3, -3850.0))):
        v = np.subtract(b, a)
        n = np.array([-v[1], v[0]]) / np.linalg.norm(v)
        for frac in np.arange(1, 10) / 10:
            yield name, np.array(a) + frac * v, n


def bank(w):
    for n, (key, anchor, inward) in enumerate(cuts(), 1):
        def at(d):
            return np.array(anchor) + d * np.array(inward)

        # A cut joint is 0.4 mm wide. Require paving at 3 samples followed
        # by a break of 3 samples. Narrow down that edge to the nearest mm.
        ds = np.arange(-140, 141) / 100
        present = [height(s.walk, at(d)) is not None for d in ds]
        ends = [i for i in range(3, len(ds)-2) if all(present[i-3:i]) and not any(present[i:i+3])]
        if not ends:
            w.writerow([key, n, *np.round(anchor, 4), "no crossing"] + [""] * 5)
            continue
        i = min(ends, key=lambda k: abs(ds[k]))
        lo, hi = ds[i-1], ds[i]
        for _ in range(5):
            mid = (lo + hi)/2
            if height(s.walk, at(mid)) is None:
                hi = mid
            else:
                lo = mid
        edge = (lo + hi)/2
        outer = height(s.walk, at(lo))
        here = height(s.soil, at(edge + 0.01))
        points = [at(edge + d/100) for d in range(1, 401)]
        slopes = [slope(p) for p in points]
        if here is None or any(z is None for z in slopes):
            raise ValueError((key, n, "missing soil"))
        w.writerow([key, n, *np.round(at(edge), 5), "cut", outer, here, round(outer - here, 5),
                    round(max(slopes), 5), height(s.soil, points[-1])])


def walls(w):
    for key in villas.SITES:
        g = villas.LAND[key]
        fence = LineString(g["fence"])
        gates = [(fence.project(Point(x, y)), width) for x, y, width in g["gates"]]
        for d in np.arange(0.25, fence.length - 0.249, 0.25):
            def pos(u):
                return np.array(fence.interpolate(d + u).coords[0])
            t = pos(0.01) - pos(-0.01)
            outward = np.array([t[1], -t[0]]) / np.linalg.norm(t)

            def at(step):
                return canon.on_grid(key, [pos(0) + step * outward])[0]

            gate = any(abs(d - c) < width/2 + 0.20 for c, width in gates)
            outside, inside = height(s.walk, at(0.16)), height(s.walk, at(-0.16))
            # Keep the 0.32 m nominal kerb in the total. Its dressed edge
            # can be oblique to the wall. The result is a normal section.
            reach = next((x for x in np.arange(0.2, 5.01, 0.05) if height(s.road, at(x)) is not None), None)
            dirt = height(s.soil, at(0.16))
            w.writerow([key, d, *np.round(at(0), 5), "gate" if gate else "fence", outside, inside,
                        dirt, round(outside - dirt, 5) if outside is not None and dirt is not None else None,
                        round(reach - 0.09, 3) if reach is not None else None])


def run(blend, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s.read(blend, [s.soil, s.walk, s.road])
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("where number e n hit last_paving soil_10mm drop steepest_to_4m soil_4m".split())
        bank(w)
    with open(Path(out).with_name("walls.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("site along e n kind walk_16cm_out walk_16cm_in earth_16cm_out clearance width_to_road".split())
        walls(w)


if __name__ == "__main__":
    run(*sys.argv[1:])
    os._exit(0)
