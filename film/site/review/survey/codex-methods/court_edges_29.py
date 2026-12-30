"""Compare measured court junctions with 350's readings. From root run with
Python, path to court_mesh_29.py output and output CSV. No prints required.
"""
import csv
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here.parents[3] / "pipeline/vision"))
import bench
import canon


def rows(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def intercept(c, xyz, x):
    uv = bench.seen(c, xyz)
    order = np.argsort(uv[:, 0])
    return np.interp(x, *uv[order].T, left=np.nan, right=np.nan)


def report(data):
    air = bench.camera("air-1940")
    centre = bench.camera("centre-before-the-raids")
    bands = rows(here / "querini-bands-29.csv")
    for r in data:
        tag = r["wall"]
        a, b = [np.array([float(r[k+"_e"]), float(r[k+"_n"])]) for k in ("south", "north")]
        xy = np.linspace(a, b, 101)
        normal = np.array([b[1]-a[1], a[0]-b[0]]) / np.linalg.norm(b-a)
        bottom = np.c_[xy, [canon.pavement(e, n) for e, n in xy]]
        # Compare both sides of the overhanging coping. No occlusion model.
        edges = [np.c_[xy+t*normal, np.full(len(xy), float(r["coping"]))] for t in (.03, -.25)]
        for row in bands:
            if row["strip"] == tag and row["core"] == "1" and row["threshold"] == "150":
                x = int(row["x"])
                cap = [intercept(air, edge, x) for edge in edges]
                yield [tag, "air-1940", x, float(row["lower"]), intercept(air, bottom, x), float(row["upper"]), *cap]
        if tag == "middle":
            for x in range(488, 509):
                yield [tag, "centre-before-the-raids", x, None, None, 372, *[intercept(centre, edge, x) for edge in edges]]


if __name__ == "__main__":
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("wall,camera,x,read_bottom,projected_bottom,read_top,projected_top_e,projected_top_w".split(","))
        for row in report(rows(sys.argv[1])):
            w.writerow(row[:3]+["" if v is None or not np.isfinite(v) else round(float(v), 3) for v in row[3:]])
