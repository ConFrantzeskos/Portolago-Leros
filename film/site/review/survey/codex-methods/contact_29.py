"""Compare the actual planes of ground and coping where they overlap.
Run on the output of copings_29.py, with NumPy and Shapely 2, no Blender.
    contact_29.py folder [--check]
The minimum difference between two planes on a convex polygon is at a
vertex. Clip whole triangles so even small crossings leave a witness.
"""
import csv
from pathlib import Path
import sys

import numpy as np
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "pipeline/vision"))
import canon


def at(t, xy):
    normal = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    return t[:, 0, 2] - np.sum(normal[:, :2] * (xy - t[:, 0, :2]), axis=1) / normal[:, 2]


def contacts(top, earth):
    lo, hi = top.min((0, 1))[:2], top.max((0, 1))[:2]
    earth = earth[((earth.max(1)[:, :2] >= lo) & (earth.min(1)[:, :2] <= hi)).all(1)]
    upper, lower = [shapely.polygons(t[:, :, :2]) for t in (top, earth)]
    i, j = shapely.STRtree(lower).query(upper)
    overlap = shapely.intersection(upper[i], lower[j])
    keep = shapely.area(overlap) > 1e-10
    points, idx = shapely.get_coordinates(overlap[keep], return_index=True)
    cap, dirt = at(top[i[keep][idx]], points), at(earth[j[keep][idx]], points)
    delta = cap - dirt
    k = delta.argmin()
    return len(np.unique(i[keep])), len(delta), len(np.unique(i[keep][idx][delta <= 0])), *points[k], cap[k], dirt[k], delta[k]


def trial():
    # The high tip of the soil is outside the cap but its slope cuts the
    # very edge. Checking just the centre or just the soil vertices fails.
    a = np.array([[[0., 0, 1], [1., 0, 1], [0., 1, 1]]])
    b = np.array([[[0., 0, 0], [2., 0, 2.02], [0., 2, 0]]])
    bad = contacts(a, b)
    assert bad[2] == 1 and abs(bad[-1] + .01) < 1e-7
    b[:, :, 2] -= .015
    good = contacts(a, b)
    assert good[2] == 0 and abs(good[-1] - .005) < 1e-7


def bank(earth, folder):
    """B has no wall at sheet x = -4.75. Its terrace cut is 70 mm inside.
    Check both copies of every edge, including intermediate cell boundaries.
    The sheet coordinates below locate the test independently of town.py.
    """
    a, b = np.array(canon.on_grid("villa-02", [(-4.68, -4.83), (-4.68, 26.43)]))
    lo, hi = np.minimum(a, b) - .01, np.maximum(a, b) + .01
    near = earth[((earth.max(1)[:, :2] >= lo) & (earth.min(1)[:, :2] <= hi)).all(1)]
    along = (b-a) / np.linalg.norm(b-a)
    offset = near[:, :, :2] - a
    dist = offset @ along
    edge = (np.abs(offset @ [-along[1], along[0]]) < .0005) & (dist > -.001) & (dist < np.linalg.norm(b-a)+.001)
    spans = {}
    for t, on in zip(near, edge):
        if on.sum() == 2:
            p, q = sorted(map(tuple, t[on]))
            spans.setdefault((p[:2], q[:2]), []).append((p[2], q[2]))
    # Enumerate the intersections independently. The last 0.336 m
    # turns within a single grid cell without a corner inside the plot.
    # Require both copies of that last segment too.
    grid = 1.25
    expect = [a]
    for axis in (0, 1):
        for v in np.arange(np.ceil(a[axis]/grid), np.ceil(b[axis]/grid))*grid:
            expect.append(a + (b-a)*(v-a[axis])/(b[axis]-a[axis]))
    expect = sorted(expect, key=lambda p: p[0])
    pairs = list(sorted(spans))
    expect.append(b)
    complete = len(pairs) == len(expect)-1 and np.allclose(
        pairs, list(zip(expect, expect[1:])), atol=.001, rtol=0)
    covered, gap = 0., 0.
    for point in set(p for pq in pairs for p in pq):
        z = [r[i] for pq, zz in spans.items() for i in range(2) if pq[i] == point for r in zz]
        gap = max(gap, np.ptp(z))
    with (folder / "bank.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("e0 n0 e1 n1 faces low0 high0 low1 high1".split())
        for (p, q), zz in sorted(spans.items()):
            a0, b0 = np.min(zz, 0), np.max(zz, 0)
            covered += np.linalg.norm(np.subtract(q, p))
            gap = max(gap, *(b0-a0))
            writer.writerow([*np.round([*p, *q], 5), len(zz), *np.round([a0[0], b0[0], a0[1], b0[1]], 5)])
    print("Open bank segments, total length and largest split", len(spans), round(covered, 5), round(gap, 5))
    print("All grid crossings accounted for", complete, "length residual", round(np.linalg.norm(b-a)-covered, 5))
    return complete and all(len(v) == 2 for v in spans.values()) and gap < .001


def camera_holes(earth, folder, reverse=False):
    """Two bench.clay views along the open bank, one at each end.
    Test earth alone, then identify sightlines taken by the garden walls.
    No image is drawn here. Coordinates use the 1400 x 840 camera gate.
    """
    if reverse:
        eye = np.array([2689.8678, -3718.0677, 4.25])
        look = np.array([2691.1881, -3715.0214, 2.82])
        lens, prefix, label = 34, "end", "B"
        x, y = np.meshgrid(np.arange(680, 1350), np.arange(275, 545))
    else:
        eye = np.array([2680.8891, -3720.7905, 5.25])
        look = np.array([2675.5036, -3717.6702, 3.60])
        lens, prefix, label = 32, "", "A1"
        x, y = np.meshgrid(np.arange(100, 1201), np.arange(390, 821))
    f = look - eye
    f /= np.linalg.norm(f)
    right = np.cross(f, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, f)
    def projected(t):
        near = t[(np.abs(t[:, 0, :2]-eye[:2]) < 22).all(axis=1)] - eye
        depth = near @ f
        keep = (depth > .01).all(axis=1)
        xy = np.stack([near[keep] @ right, -near[keep] @ up], axis=2)
        uv = [700, 420] + 1400*lens/36 * xy / depth[keep, :, None]
        return shapely.STRtree(shapely.polygons(uv))

    tree = projected(earth)
    pts = np.stack([x.ravel(), y.ravel()], axis=1)
    found = tree.query(shapely.points(pts), predicate="intersects")[0]
    misses = np.delete(pts, np.unique(found), axis=0)
    print(label, "earth rays missing / total", len(misses), len(pts))
    np.savetxt(folder / (prefix+"holes.csv"), misses, fmt="%d", delimiter=",", header="x,y", comments="")
    if not len(misses):
        return True
    if not (folder / (prefix+"yard.npy")).exists():
        print("Missing", label, "geometry. Re-run copings_29.py before judging these rays.")
        return False
    yard = np.load(folder / (prefix+"yard.npy"))
    hit, _ = projected(yard).query(shapely.points(misses), predicate="intersects")
    hidden = np.unique(hit)
    print("Of those, on the", label, "enclosure", len(hidden), "unexplained", len(misses)-len(hidden))
    return len(hidden) == len(misses)



def run(folder, check):
    trial()
    earth = np.load(folder / "earth.npy", mmap_mode="r")
    with (folder / "sides.csv").open() as f:
        sides = list(csv.DictReader(f))
    with (folder / "cheeks.csv").open() as f:
        feet = list(csv.DictReader(f))
    with (folder / "contact.csv").open("w", newline="") as f, np.load(folder / "tops.npz") as tops:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("site faces tested vertices crossed e n cap earth clearance sections no_cap edges_at_or_over".split())
        assert len(tops.files) == 16
        failures = []
        for k in sorted(tops.files):
            t = tops[k]
            tested, n, bad, *d = contacts(t, earth)
            line = [r for r in sides if r["site"] == k]
            no_cap = sum(not r["clear"] for r in line)
            high = sum(float(r["clear"]) <= 0 for r in line if r["clear"])
            w.writerow([k, len(t), tested, n, bad, *np.round(d, 5), len(line), no_cap, high])
            if bad or high or no_cap or not line or len(t) != tested:
                failures.append((k, bad, high, no_cap, len(line), len(t)-tested))
    print("Sites with crossings, high sides or untested faces", failures)
    closed = bank(earth, folder)
    in_view = camera_holes(earth, folder)
    reverse = camera_holes(earth, folder, reverse=True)
    if check:
        assert closed and in_view and reverse and not failures
        assert len(feet) == 6 and all(float(r["embedment"]) > 0 for r in feet)


if __name__ == "__main__":
    run(Path(sys.argv[1]), "--check" in sys.argv)
