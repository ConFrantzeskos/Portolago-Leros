"""Measure alternatives for the pale bands through Via Querini.
From the root, ordinary Python with NumPy, Pillow and SciPy. The optional
third argument calls bench.draw on a private copy of the archive print.
    court_29.py readings.csv [test.jpg]
Pixels are in bench.picture, the camera's own crop. Column centres at integers.
"""
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.optimize import root, brentq

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon


# Select unobstructed stretches in x on the plain print. Sample on both
# sides of them too. Seeds lie in the light band and locate no edge.
sections = [
    ("west", 760, 797, 456, 451, 761, 777),
    ("middle", 782, 817, 500, 496, 784, 801),
    ("east", 812, 852, 564, 557, 817, 842),
]
camera = bench.camera("air-1940")


def edges(col, seed, threshold):
    i = j = seed
    while i > seed-22 and col[i] >= threshold:
        i -= 1
    while j < seed+22 and col[j] >= threshold:
        j += 1
    if i == seed or i <= seed-22 or j >= seed+22:
        return None
    return (i + (threshold-col[i])/(col[i+1]-col[i]),
            j - (threshold-col[j])/(col[j-1]-col[j]))


def measure(x, upper, lower):
    # The lower boundary is provisionally ground. Intersect it with
    # pavement at the court. Then find the height above that position.
    # The same column at the top will differ a little under perspective.
    def err(p):
        return bench.seen(camera, [[*p, canon.pavement(*p)]])[0] - (x, lower)
    fit = root(err, [2805, -3875])
    assert fit.success and np.linalg.norm(err(fit.x)) < .0001
    e, n = fit.x
    z = canon.pavement(e, n)
    def at(h):
        return bench.seen(camera, [[e, n, z+h]])[0]
    h = brentq(lambda h: at(h)[1]-upper, 0, 8)
    return e, n, z, h, at(h)[0]-x


def run(out, proposal=None):
    grey = np.array(bench.picture(camera).convert("L"), float)
    lines = {}
    with open(out, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("strip x core threshold upper lower e n ground height dx".split())
        for tag, left, right, a, b, lo, hi in sections:
            for threshold in (130, 150, 170):
                pts = []
                for x in range(left, right+1):
                    seed = round(a + (b-a)*(x-left)/(right-left))
                    interval = edges(grey[:, x-1:x+2].mean(1), seed, threshold)
                    inside = lo <= x <= hi
                    if interval:
                        e, n, z, h, dx = measure(x, *interval)
                        data = np.round([*interval, e, n, z, h, dx], 4)
                        if inside:
                            pts.append([e, n, h])
                    else:
                        data = [""]*7
                    writer.writerow([tag, x, int(inside), threshold, *data])
                if not pts:
                    print(tag, threshold, "no paired reading")
                    continue
                p = np.array(pts)
                e, n, h = np.median(p, axis=0)
                print(tag, threshold, len(pts), "median", np.round([e, n, h], 2),
                      "height 10-90%", np.round(np.percentile(p[:, 2], (10, 90)), 2))
                if threshold == 150:
                    # Flat vertical faces through each core to test the
                    # outlying ends of the band without extrapolating a door.
                    ns = np.linspace(p[:, 1].min()-.75, p[:, 1].max()+.75, 11)
                    base = [[e, y, canon.pavement(e, y)] for y in ns]
                    top = [[a, b, z+h] for a, b, z in base]
                    lines[tag] = base + top[::-1] + base[:1]
    if proposal:
        with TemporaryDirectory() as d:
            path = Path(d)/"lines.json"
            path.write_text(json.dumps(lines))
            bench.draw(path, "air-1940", proposal, times=6, crop=(726, 404, 905, 594))


if __name__ == "__main__":
    run(*sys.argv[1:])
