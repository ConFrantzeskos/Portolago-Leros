"""Read the stored hotel kerb, including its rounded section.
Run at the root with the project Blender Python.
    hotel_stones_29.py town.blend stones.csv
"""
import csv
import os
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path("film/site/review/survey").resolve()))
import section_29 as s


def read(blend, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s.read(blend, [s.kerb])
    o = s.surfaces[s.kerb]
    mesh = o.data
    v = np.empty(3*len(mesh.vertices), np.float32)
    mesh.vertices.foreach_get("co", v)
    m = np.array(o.matrix_world)
    p = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    rise = np.empty(len(p), np.float32)
    mesh.attributes["rise"].data.foreach_get("value", rise)
    # Ring in streets.Network.kerbs. The second vertex is on the grade
    # after the 100 mm buried face. Seven vertices later the round ends.
    e, n = p[:, 0], p[:, 1]
    i, = np.where((2705.8 < e) & (e < 2733.2) & (-3906 < n) & (n < -3898) &
                  (rise == 1.) & (np.roll(rise, 1) == 1.) &
                  (np.abs(np.roll(rise, -1) - 1.052) < 1.e-5))
    assert np.allclose(p[i-1, :2], p[i, :2], rtol=0, atol=.001)
    assert np.allclose(p[i+7, 2] - p[i, 2], .13, rtol=0, atol=.001)
    assert np.allclose(p[i, 2]-p[i-1, 2], .1, rtol=0, atol=.001)
    rows = np.unique(np.column_stack((p[i], p[i+7])), axis=0)
    assert len(rows) > 50 and np.max(np.linalg.norm(np.diff(rows[:, :2], axis=0), axis=1)) < .55
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("e n foot top_e top_n top".split())
        w.writerows(np.round(rows, 6))
    print("Sections", len(rows))


if __name__ == "__main__":
    read(*sys.argv[1:])
    sys.stdout.flush()
    os._exit(0)
