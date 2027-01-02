"""Blind water survey. Run python3.12 measure.py here. Source key and limitations in water.md.
No imagery is read, written, or redistributed. ArcGIS view uses geographic display pixels.
"""

import csv
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import make_lsq_spline
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "pipeline" / "atlas"))
from grid import utm  # noqa: E402

HERE = HERE.parents[4] / "work/ground-test/observations"
HERE.mkdir(parents=True, exist_ok=True)


def grid(p):
    u, v = p
    return np.array(utm(26.8472 + u * 5e-6, 37.1326 - v * 5e-6))


def dist(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]


# West to east, measured in display A, image boundary origin (0,0).
# 5-pixel cross sections. Last light pixels, mean red>114 and green>110, checked at 10 px
# intervals, sampled away from small boats & piers. Coarse rock excluded.
topY = [
    430,
    422,
    412,
    402,
    395,
    392,
    383,
    373,
    362,
    355,
    349,
    342,
    336,
    329,
    325,
    319,
    315,
    310,
    306,
    302,
    299,
    296,
    293,
    290,
    288,
    285,
    282,
    278,
    277,
    274,
    272,
    271,
    270,
    269,
    267,
    265,
    264,
    261,
    262,
    260,
    258,
    257,
    256,
    257,
    None,
    None,
    255,
    256,
    256,
    259,
    260,
    258,
    261,
    259,
    260,
    263,
    263,
    264,
    265,
    266,
    268,
    269,
    271,
    273,
    276,
    277,
    280,
    284,
    285,
    286,
    290,
    292,
    293,
    296,
    300,
    302,
    306,
    310,
    315,
    320,
    325,
    329,
    333,
    338,
    342,
    347,
    352,
    357,
]
picks = (
    [(727, 457), (732, 449), (740, 441)]
    + [(750.5 + i * 10, y + 1) for i, y in enumerate(topY) if y]
    + [
        (1625, 360),
        (1630, 365),
        (1635, 370),
        (1640, 375),
        (1644, 380),
        (1648, 385),
        (1651, 390),
        (1656, 395),
        (1659, 400),
        (1661, 405),
        (1663, 410),
        (1665, 415),
        (1667, 420),
        (1668, 425),
        (1668, 430),
        (1669, 435),
        (1669, 440),
        (1669, 445),
        (1669, 450),
        (1668, 455),
        (1667, 460),
        (1666, 465),
        (1665, 470),
        (1664, 475),
        (1662, 480),
        (1659, 485),
        (1657, 490),
        (1654, 495),
        (1651, 500),
        (1648, 505),
        (1644, 510),
    ]
)
obs = np.array([grid(p) for p in picks])
d = dist(obs)
# Smooth open clamped cubic. Interior knots are chord-distance parameters.
knots = np.r_[[0] * 4, [55, 115, 192, 266, 344, 404, 443, 476], [d[-1]] * 4]
print("chord parameter span", d[-1])
assert d[-1] > knots[-5]
weights = np.ones(len(d))
weights[[0, -1]] = 100.0
arc = make_lsq_spline(d, obs, knots, w=weights)
res = np.linalg.norm(arc(d) - obs, axis=1)
print("cubic fit residuals m, RMS/max", np.mean(res**2) ** 0.5, res.max())
dense = arc(np.linspace(0, d[-1], 30001))
print("arc length m", dist(dense)[-1])
print("control net", arc.c.round(2))
center = least_squares(
    lambda a: np.linalg.norm(obs - a[:2], axis=1) - a[2], [2700, -4200, 250]
)
print(
    "one circle center radius, RMS/max",
    center.x,
    np.mean(center.fun**2) ** 0.5,
    max(abs(center.fun)),
)
# Distinct structure at the western tangent changes. Isolate the modern
# semicircular lookout. East end is partially hidden by moored vessels.
parts = []


def add(tag, px, err=6, source="A24"):
    p = np.array([grid(cl) for cl in px])
    if parts:
        assert np.linalg.norm(p[0] - parts[-1][1][-1]) < 0.05
        p[0] = parts[-1][1][-1]
    parts.append((tag, p, err, source))


add("W0 west quay", [(147, 600), (162, 579)], 7)
add("W1 west quay", [(162, 579), (269, 521)])
add("W2 long quay", [(269, 521), (698, 479)])


# Three-point quadratic arcs used only for the present-day projection.
def quad(a, b, c):
    t = np.linspace(0, 1, 801)[:, None]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c


add(
    "L24 lookout modern only",
    np.vstack(
        [
            quad([698, 479], [712, 490], [725, 482]),
            quad([725, 482], [741, 472], [727, 457])[1:],
        ]
    ),
    7,
)
parts.append(("C24 coping candidate", dense, 7, "A24"))
add("T1 point west face", [(1644, 510), (1589, 591)], 7)
add("T2 point end", [(1589, 591), (1613, 601)], 7)
add("T3 rough tip proxy", [(1613, 601), (1651, 597)], 8)
add("T4 point east face", [(1651, 597), (1686, 545)], 7)
add("T5 east shoulder", quad([1686, 545], [1691, 536], [1710, 534]), 7)
# Preserve independent segment ends and exactly 5 m global arc-length stations.
rows = []


def record(obj, point, p, src, err):
    rows.append([2, obj, point, *[f"{v:.2f}" for v in p], "", src, err])


def interp(p, d, s):
    return np.array([np.interp(s, d, v) for v in p.T])


total = 0
for j, (tag, p, e, src) in enumerate(parts):
    u = dist(p)
    if j == 0:
        record(tag, "s0000.00 start", p[0], src, e)
    for s in np.arange((int(total // 5) + 1) * 5, total + u[-1] - 1e-6, 5):
        record(tag, f"s{s:07.2f}", interp(p, u, s - total), src, e)
    total += u[-1]
    record(tag, f"s{total:07.2f} junction", p[-1], src, e)
    print(tag, "s end", round(total, 2), p[-1].round(2))
# Neither jetty is followed by the coping chainage.
for name, base, tip in [
    ("J24a short pier", (881, 330), (890, 342)),
    ("J24b long pier", (1189, 257), (1192, 315)),
]:
    seed = grid(base)
    i = np.argmin(np.linalg.norm(dense - seed, axis=1))
    s = sum(dist(p)[-1] for _, p, _, _ in parts[:4]) + dist(dense)[i]
    print(name, "s", round(s, 2), dense[i].round(2), "tip", grid(tip).round(2))
    record(name, f"root s{s:07.2f}", dense[i], "A24", 7)
    record(name, "outer centre", grid(tip), "A24", 7)


def save(name):
    with open(HERE / name, "w") as stream:
        cw = csv.writer(stream, lineterminator="\n")
        cw.writerow(
            [
                "layer",
                "object",
                "point",
                "east",
                "north",
                "up",
                "source",
                "may be out by",
            ]
        )
        cw.writerows(rows)


if __name__ == "__main__":
    stations = [
        float(row[2].split()[0][1:])
        for row in rows
        if row[2].startswith("s") and "junction" not in row[2]
    ]
    assert stations == list(range(0, 956, 5))
    assert len(rows) == 206 and all(len(row) == 8 and not row[5] for row in rows)
    # Diagnostic circles on two subsets, fixed by pixel range, not design radii.
    for lo, hi, guess in [
        (890, 1620, [2700, -4200, 250]),
        (1610, 1700, [2870, -4050, 50]),
    ]:
        cloud = np.array([grid(p) for p in picks if lo <= p[0] <= hi])
        result = least_squares(
            lambda z: np.linalg.norm(cloud - z[:2], axis=1) - z[2], guess
        )
        print(
            "circle subset",
            lo,
            hi,
            "E N R",
            result.x.round(2),
            "RMS",
            np.mean(result.fun**2) ** 0.5,
        )
    save("water.csv")
    with open(HERE / "curve.csv", "w") as stream:
        cw = csv.writer(stream, lineterminator="\n")
        cw.writerow(["knot_index", "knot", "control_east", "control_north"])
        for i, k in enumerate(knots):
            cw.writerow([i, k, *arc.c[i]] if i < len(arc.c) else [i, k, "", ""])
