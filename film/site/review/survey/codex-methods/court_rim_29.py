"""Try the short dark-to-light edge at the right on centre-before-the-raids.
Use both upper edges. Neither the lower edge nor a height sets the solution.
Ordinary Python at repository root, after court_29.py.
    court_rim_29.py readings.csv rim.csv
"""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import root

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon


def run(readings, out):
    with open(readings) as f:
        rows = [r for r in csv.DictReader(f) if r["strip"] == "middle" and r["threshold"] == "150" and r["upper"]]
    x = [int(r["x"]) for r in rows]
    y = [float(r["upper"]) for r in rows]
    a = bench.camera("air-1940")
    b = bench.camera("centre-before-the-raids")
    grey = np.asarray(bench.picture(b).convert("L"), float)
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("column rise row shift_pair shift_air shift_centre x_air y_air e n crown ground high".split())
        for u in range(488, 503):
            col = grey[:, u-1:u+2].mean(1)
            # Locate the maximum positive gradient, by the largest rise
            # across two rows, without forcing it to a predicted height.
            k = max(range(365, 380), key=lambda i: col[i+1] - col[i-1])
            rise = col[k+1]-col[k-1]
            for da, db in [(0, 0), (-2, 2), (2, -2), (-2, -2), (2, 2)]:
                def err(p):
                    i, j = bench.seen(a, [p])[0]
                    s, t = bench.seen(b, [p])[0]
                    return j-np.interp(i, x, y)-da, s-u, t-k-db
                fit = root(err, [2806., -3874., 4.])
                assert fit.success and np.linalg.norm(err(fit.x)) < .001
                i, j = bench.seen(a, [fit.x])[0]
                measured = any(m <= i <= n and n-m == 1 for m, n in zip(x, x[1:]))
                e, n, z = fit.x
                level = canon.pavement(e, n)
                data = [i, j, e, n, z, level, z-level]
                w.writerow([u, round(rise, 2), k, "central" if not da else "trial", da, db,
                            *(np.round(data, 4) if measured else [""]*len(data))])


if __name__ == "__main__":
    run(*sys.argv[1:])
