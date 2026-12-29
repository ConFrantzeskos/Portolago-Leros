"""Does the line start inside a solid? Run from root with the project Blender Python.
    wall_29.py town.blend report.csv
Cast a horizontal ray from both sides of the wall and vertical ones at three bay centres.
"""
import csv
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import section_29 as s
import canon


def check(blend, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wall, border = "Walls.001", "Frames, strings and copings"
    s.read(blend, [wall, border, s.walk, s.soil])
    ob = s.surfaces[wall]
    inv = ob.matrix_world.inverted()
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("x front_y back_y crossing E N inset edge walk threshold rise".split())
        for x in [20.6, 21, 21.85, 22, 22.15, 24.96, 29.7, 34.495]:
            a, b = [inv @ Vector((*q, 1.95)) for q in canon.on_grid("townhall", [(x, 19.0), (x, 21)])]
            faces = []
            for p, q in [(a, b), (b, a)]:
                hit, point, _, _ = ob.ray_cast(p, (q-p).normalized(), distance=(q-p).length)
                if hit:
                    xy, = canon.on_sheet("townhall", [(ob.matrix_world @ point)[:2]])
                    faces.append(round(xy[1], 5))
                else:
                    faces.append(None)
            if x < 23.24:
                assert all(y and abs(y-t) < .003 for y, t in zip(faces, [19.68, 20.28]))
                p, = canon.on_grid("townhall", [(x, 19.96)])
                w.writerow([x, *faces, "wall", *(round(t, 5) for t in p), "", "", "", "", ""])
                continue
            assert faces == [None, None]
            rows = []
            for i in range(19300, 19701, 5):
                p, = canon.on_grid("townhall", [(x, i/1000)])
                rows.append([i/1000, *p, s.top(border, p, 1.95), s.top(s.walk, p)])
            k = next(i for i, r in enumerate(rows) if r[3] is not None)
            assert k and rows[k-1][4] is not None
            v, u = rows[k-1], rows[k]
            w.writerow([x, *faces, "bay", *(round(t, 5) for t in u[1:3]), u[0], v[0], v[4], u[3], round(u[3]-v[4], 5)])


if __name__ == "__main__":
    check(*sys.argv[1:])
    os._exit(0)
