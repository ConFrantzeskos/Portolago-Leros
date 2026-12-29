"""Resolve misses on the customs approach, then cross the foot of the stair.
    landing_29.py work/run
Run after overlap_29.py (over.csv) and drape_29.py read (footpath.npy).
Writes the input for first_hit_29.py. In metres. Includes the threshold
and each joint where a ray misses all three public street meshes.
"""
import csv
from pathlib import Path
import sys

import numpy as np
import shapely

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import canon


def run(home):
    with (home / "over.csv").open() as f:
        q = [(r["site"], float(r["x"]), float(r["y"]), (float(r["E"]), float(r["N"])))
             for r in csv.DictReader(f) if r["site"] in ("sea", "cut")
             and not any(r[k] for k in ("walk", "kerb", "road"))]
    xy = [(x/100, y/40) for x in range(1400, 1481) for y in range(-47, 0)]
    q.extend(("steps", x, y, p) for (x, y), p in zip(xy, canon.on_grid("customs", xy)))
    # Distance to the nearest actual footpath triangle. The cut joints
    # are 0.0004 m wide in plan. Record the raw value even if tiny.
    points = np.array([p for _, _, _, p in q])
    a = np.load(home / "footpath.npy", mmap_mode="r")
    use = ((a.max(axis=1) > points.min(axis=0)-6) & (a.min(axis=1) < points.max(axis=0)+6)).all(axis=1)
    tree = shapely.STRtree(shapely.polygons(a[use]))
    indices, ds = tree.query_nearest(shapely.points(points), return_distance=True, all_matches=False)
    dist = dict(zip(indices[0], ds))
    with (home / "landing.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("zone x y E N distance".split())
        for j, (zone, x, y, p) in enumerate(q):
            w.writerow([zone, x, y, *(round(v, 6) for v in p), round(dist[j], 6)])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
