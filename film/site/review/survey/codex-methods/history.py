"""Independent archival geometric checks only. No modern edge is used as control."""

import numpy as np
from measure import utm, parts, dist, interp, rows, record, save
from scipy.spatial import cKDTree


def town(u, v):
    return utm(26.8464 + u / 120000, 37.1353 - v / 120000)


# Gianò source crop [570:840,85:255] enlarged 6-fold. Values are
# centroids and approximate junctions, not certified ground controls.
G = [
    ("western court", 110, 208, 156, 236),
    ("central crossroads", 591, 135, 715, 182),
    ("barracks long wing", 467, 152, 557, 190),
    ("via market circle", 737, 351, 841, 373),
    ("school apse", 981, 528, 1121, 527),
    ("western quay store", 258, 605, 340, 582),
    ("customs elbow", 397, 561, 457, 548),
    ("cinema round end", 742, 445, 880, 454),
    ("walled triangular plot", 874, 366, 991, 387),
]
X = np.array([p[1:3] for p in G], float)
Y = np.array([town(*p[3:]) for p in G])


def fit(x, y):
    r = x - x.mean(0)
    a = np.linalg.lstsq(r, y - y.mean(0), rcond=None)[0]
    return lambda z: (np.array(z) - x.mean(0)) @ a + y.mean(0)


f = fit(X, Y)
for i, (name, *_) in enumerate(G):
    print(
        name,
        (f(X[i]) - Y[i]).round(2),
        (fit(np.delete(X, i, axis=0), np.delete(Y, i, axis=0))(X[i]) - Y[i]).round(2),
    )
print("metric px", 6 * np.linalg.norm(f([[1, 0], [0, 1]]) - f([0, 0]), axis=1))
g43 = np.array(
    [
        [121, 719],
        [182, 679],
        [235, 665],
        [315, 651],
        [391, 643],
        [442, 638],
        [455, 607],
        [486, 576],
        [540, 532],
        [580, 508],
        [622, 490],
        [665, 481],
        [707, 478],
        [750, 481],
        [800, 488],
        [850, 501],
        [899, 521],
        [935, 542],
        [951, 560],
        [960, 586],
        [960, 614],
        [955, 640],
        [920, 705],
        [960, 721],
    ]
)
p = np.vstack([a for _, a, _, _ in parts])
u = dist(p)
tree = cKDTree(np.array([interp(p, u, t) for t in np.arange(0, u[-1], 0.1)]))
for q, h in zip(g43, f(g43)):
    gap, k = tree.query(h)
    print(q, h.round(1), "gap", round(gap, 1), "s", k / 10)
errors = np.array(
    [
        np.linalg.norm(
            fit(np.delete(X, i, axis=0), np.delete(Y, i, axis=0))(X[i]) - Y[i]
        )
        for i in range(len(X))
    ]
)
print("leave one out RMS/max", np.mean(errors**2) ** 0.5, max(errors))
# Separate the coarse shoreline proxy from the wall measurement.
rows.clear()
for i, (q, h) in enumerate(zip(g43, f(g43))):
    gap, k = tree.query(h)
    record(
        "G43 land-water proxy", f"p{i + 1:02d} nearest A24 s{k / 10:.1f}", h, "G43", 40
    )
for key, root, tip in [
    ("west", (391, 643), (400, 702)),
    ("centre", (751, 481), (736, 576)),
]:
    for end, v in [("root", root), ("head", tip)]:
        print("G43 jetty", key, end, f(v).round(1))
        record("G43 jetty " + key, end, f(v), "G43", 40)
save("archive-checks.csv")
