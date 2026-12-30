"""Check three partitions in the SAVED bare town. From the repository root
with Blender Python, give the .blend, an output CSV and optionally --check.
No import of the module being checked. The three eastern face positions are
from the centre readings of 350. Endpoints are the proposed junctions.
"""
import csv
import os
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import canon

yard = "S • yards"
spans = [
    ("west", 2793.66, -3877.14, -3880.927, -3873.513, -.05, 2),
    ("middle", 2805.92, -3876.54, -3879.158, -3872.720, -.13, 2),
    ("east", 2820.38, -3875.09, -3878.414, -3870.918, 0., 4),
]


def hit(key, p, direction, length):
    o = s.surfaces[key]
    inv = o.matrix_world.inverted()
    yes, q, _, i = o.ray_cast(inv @ Vector(p), inv.to_3x3() @ Vector(direction), distance=length)
    if not yes:
        return None, ""
    return np.array(o.matrix_world @ q), o.data.materials[o.data.polygons[i].material_index].name


def sample(tag, e, n, south, north, slope, house):
    z = canon.pavement(e, n)
    shape = np.hypot(1, slope)
    along, across = np.array([slope, 1.])/shape, np.array([1., -slope])/shape
    def at(y):
        return np.array([e + slope*(y-n), y])
    # The two horizontal probes start inside the wall footprint at a
    # clear station. See the two built abutments before measuring the join.
    high = z+2.
    terrace = "S • terrace-" + str(house)
    stop, mat = hit(terrace, [*at(north-.5), high-.20], [*along, 0], .9)
    assert stop is not None and "Shops" in mat, (tag, mat)
    wall, mat = hit(yard, [*at(south+.5), high-.2], [*(-along), 0], .9)
    assert wall is not None, tag
    assert abs(stop[1]-north) < .005 and abs(wall[1]-south) < .005
    # Check across the full clear span, away from each joint. A hole the
    # width of a door fails the two-sided test at many consecutive stations.
    points = np.sort(np.r_[np.arange(south+.14, north-.14, .05), n, north-.14])
    rows = []
    for y in points:
        p = at(y)
        grade = s.top(s.walk, p, 5)
        centre = p-.11*across
        cap = s.top(yard, centre, 5)
        under, _ = hit(yard, [*centre, .5], [0, 0, 1], 2.0)
        errors = []
        for h in (.10, .85, 1.75):
            for sign in (1, -1):
                face, _ = hit(yard, [*(centre+.18*sign*across), z+h], [*(-sign*across), 0], .15)
                if face is not None:
                    errors.append(abs((face[:2]-centre) @ across - .11*sign))
        rows.append((len(errors), max(errors, default=99.), cap, grade, under[2] if under is not None else None))
    # At each junction the cap must reach solid masonry. Shoot from below
    # the coping but above every opening a viewer might walk through.
    distances = {-1: [], 1: []}
    for side, y in ((-1, south), (1, north)):
        for d in (.02, .11, .20):
            base = at(y)-d*across
            # Within each embedded run, the end face is inside masonry.
            start = base + .16*side*along
            q, _ = hit(yard, [*start, high-.1], [*(-side*along), 0], .32)
            if q is not None:
                distances[side].append((q[:2]-base) @ along * side)
    hits, err, cap, grade, base = np.asarray(rows, float).T
    at_n = np.argmin(abs(points-n))
    ok = (np.isfinite([cap, grade, base]).all() and min(hits) == 6 and
          max(err) < .001 and max(abs(cap-high)) < .001 and min(grade-base) > .1 and
          all(len(lap) == 3 and min(lap) > .04 for lap in distances.values()))
    print(tag, len(rows), "sections", int(sum(hits)), "hits", "bond", distances, "pass", ok)
    return [tag, len(rows), int(sum(hits)), *np.round([e, n, z, *wall[:2], *stop[:2], high,
            cap[at_n]-grade[at_n], min(cap-grade), max(cap-grade), min(grade-base),
            max(err), min(distances[-1], default=-1), min(distances[1], default=-1)], 5), int(ok)]


def run(blend, out, check=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s.read(blend, [yard, "S • terrace-2", "S • terrace-4", s.walk])
    rows = [sample(*args) for args in spans]
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("wall sections side_hits east north surface south_e south_n north_e north_n "
                    "coping at_mark min_h max_h min_buried worst_face_m south_lap north_lap pass").split())
        w.writerows(rows)
    if check:
        assert all(r[-1] for r in rows)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], "--check" in sys.argv)
    sys.stdout.flush()
    os._exit(0)
