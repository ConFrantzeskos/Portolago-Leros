"""Local planar diagnostic, not a solved camera. Read 1940 points separately."""

import numpy as np
from measure import parts, grid, dense, dist, rows, record, save
from scipy.spatial import cKDTree
import cv2

# Original 1940 image, then A24 [1000..1650,0..300] at three times size
C = [
    ("Q middle SW", 607, 434, 1015, 531),
    ("Q middle SE", 682, 762, 1565, 532),
    ("Q middle arc S", 930, 772, 1600, 409),
    ("Q middle arc N", 1047, 674, 1546, 340),
    ("Q north SW", 951, 406, 927, 316),
    ("Q north E1", 1129, 665, 1514, 293),
    ("Q north E2", 1240, 690, 1555, 235),
    ("Q north E3", 1320, 655, 1488, 159),
    ("Q south NE", 559, 768, 1548, 558),
    ("Mkt SE", 873, 293, 857, 321),
    ("Mkt NE", 1100, 257, 808, 140),
    ("Mkt SW", 804, 220, 600, 350),
    ("hotel SW", 495, 217, 555, 562),
    ("W", 306, 133, 188, 612),
    ("Cinema S", 352, 379, 943, 681),
    ("Q east south", 439, 990, 1815, 660),
    ("Q east north", 703, 989, 1855, 513),
]
xx = np.array([q[1:3] for q in C], float)
yy = np.array([grid([1000 + q[3] / 3, q[4] / 3]) for q in C])


def project(src, dst):
    H = cv2.findHomography(src, dst, method=0)[0]
    return lambda z: cv2.perspectiveTransform(np.array([z], float), H)[0]


f = project(xx, yy)
for i, (name, *_) in enumerate(C):
    print(name, (f(xx)[i] - yy[i]).round(2))
test = [
    [135, 40],
    [163, 75],
    [177, 100],
    [194, 150],
    [210, 200],
    [216, 240],
    [211, 275],
    [207, 300],
    [199, 325],
    [181, 365],
    [175, 390],
    [155, 425],
    [130, 478],
    [110, 505],
    [93, 530],
    [60, 570],
    [25, 601],
    [8, 620],
]
tree = cKDTree(dense)
start = sum(dist(seg)[-1] for _, seg, _, _ in parts[:4])
rows.clear()
for old, g in zip(test, f(test)):
    d, j = tree.query(g)
    station = dist(dense)[j] + start
    label = {365: "long root", 478: "short root"}.get(old[1], "shore proxy")
    record(
        "M40 " + label,
        f"uv {old[0]}/{old[1]} nearest A24 s{station:.1f}",
        g,
        "M40",
        50 if old[1] < 200 else 35,
    )
    print(old, g.round(1), round(d, 1), round(station, 1))
save("oblique-checks.csv")
p = np.array(
    [
        project(np.delete(xx, i, axis=0), np.delete(yy, i, axis=0))(test)
        for i in range(len(xx))
    ]
)
r = np.array(
    [
        project(np.delete(xx, i, axis=0), np.delete(yy, i, axis=0))([xx[i]])[0] - yy[i]
        for i in range(len(xx))
    ]
)
print(
    "LOO rms, worst",
    np.mean((r**2).sum(axis=1)) ** 0.5,
    np.linalg.norm(r, axis=1).max(),
)
print("LOO spread", np.linalg.norm(p - f(test), axis=2).max(axis=0).round(1))
# Sensitivity to removing entire groups, in order: secondary controls,
# Q east pair and cinema, market. Retain the full set for the diagnostic.
for ix in [list(range(12)), list(range(14)), list(range(9)) + [12, 13, 14, 15, 16]]:
    print("fit", ix, project(xx[ix], yy[ix])(np.array(test)[[0, 9, 12, -1]]).round(1))
