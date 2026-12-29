"""Casa del Balilla, a two-print trial. From the root, with scipy, numpy and Pillow:
    python3.12 -B .../crowns_29.py [directory-for-private-proposals]
If the folder is given, set PORTOLAGO_PRINTS for bench.draw. Never commit the photographs.
"""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import bench
import canon


views = ["street-looking-east", "balilla-side"]
cameras = [bench.camera(n) for n in views]
observed = np.array([[(200, 188), (270, 183), (340, 179)],
                     [(887, 1137), (936, 1152), (976, 1165)]])
# x of middle arch, y of porch face, inner crown above town zero, pitch
old = np.array([3.8, -3.5, 1.50+6.15+1.05, 8.6/3])
origin, end = np.array(canon.on_grid("balilla", [(0, 0), (1, 0)]))
axis = end - origin
cross = np.array([-axis[1], axis[0]])


def arches(t, radius, steps=80):
    x, y, z, pitch = t
    a = np.linspace(0, np.pi, steps+1)
    mid = x + pitch * np.arange(-1, 2)[:, None]
    xy = origin + axis*(mid + radius*np.cos(a))[:, :, None] + y*cross
    return np.dstack([xy, np.broadcast_to(z + radius*(np.sin(a)-1), xy.shape[:2])])


def peaks(c, curves):
    # A projected crown can be offset from the centre of the semicircle.
    p = bench.seen(c, curves.reshape(-1, 3)).reshape(curves.shape[:2]+(2,))
    i = np.arange(len(p))
    j = np.argmin(p[:, :, 1], axis=1)
    assert (j > 0).all() and (j < p.shape[1]-1).all()
    a, b, d = p[i, j-1], p[i, j], p[i, j+1]
    u = 0.5 * (a[:, 1]-d[:, 1]) / (a[:, 1]-2*b[:, 1]+d[:, 1])
    return b + 0.5*u[:, None]*((d-a) + u[:, None]*(a-2*b+d))


def errors(t, radius):
    curves = arches(t, radius)
    return np.array([peaks(c, curves) for c in cameras]) - observed


def solve(held=(), omit=None, radius=1.05, one=None):
    free = np.delete(np.arange(len(old)), list(held))
    def place(params):
        t = old.copy()
        t[free] = params
        return t
    def loss(params):
        xy = errors(place(params), radius)
        if one is not None:
            return xy[one].ravel()
        return (xy if omit is None else np.delete(xy, omit, axis=1)).ravel()
    fit = least_squares(loss, old[free], diff_step=1.e-5)
    assert fit.success
    return place(fit.x)


def report(label, t, radius=1.05):
    xy = errors(t, radius)
    print(label, t.round(3), "RMS per coordinate", round(np.sqrt(np.mean(xy*xy)), 2),
          "model minus print", xy.round(2).tolist())


if __name__ == "__main__":
    report("original", old)
    report("translate", solve((3,)))
    test = solve()
    report("variable pitch", test)
    for i in range(3):
        trial = solve(omit=i)
        print("omit", i+1, trial.round(3), errors(trial, 1.05)[:, i, :].round(2).tolist())
    for i, name in enumerate(views):
        # Keep front depth fixed. One row on a single photograph does not give scale.
        report(name+" only", solve(held=(1,), one=i))
    for r in (.90, 1.20):
        report("radius "+str(r), solve(radius=r), r)
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1])
        file = folder/"crown-test.json"
        file.write_text(json.dumps({str(i+1): line.tolist() for i, line in enumerate(arches(test, 1.05))}))
        for n, crop in zip(views, [(155, 128, 420, 270), (820, 1080, 1050, 1220)]):
            bench.draw(file, n, folder/(n+"-crowns.jpg"), times=4, crop=crop)
