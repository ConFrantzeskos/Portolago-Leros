"""2021 quay measurements. Run from the survey's codex-methods folder with Python 3.12.
The manual trace is independent of the sections. No raw photographs are needed for replay.
"""

import csv
from math import atan, degrees, pi, sinh
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import CubicSpline

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "pipeline/atlas"))
from grid import utm  # noqa: E402

OUT = ROOT / "work/quay21"
SURVEY = ROOT / "film/site/review/survey"

# Pixel edge coordinates on WV03 at z18, from the NW boundary of tile 150621/101914.
# Break at sharp changes. Continue either end to avoid extending a fitted curve.
# Capitalised names in the file are local reach names, never fitted to the other date.
PICKS = {
    "West approach": [
        (277, 554.5),
        (275, 544.5),
        (273, 535),
    ],
    "West elbow": [
        (273, 535),
        (277.5, 525.5),
        (284, 512),
        (291, 502.5),
    ],
    "West quay": [
        (291, 502.5),
        (304, 494.5),
        (321.5, 482.5),
        (341, 469.5),
        (361, 456.5),
        (376, 446),
        (389, 438),
    ],
    "Long quay": [
        (389, 438),
        (408, 436),
        (431, 433),
        (454, 430),
        (482, 427),
        (508, 424),
        (539, 421),
        (558, 418.5),
        (580, 416.5),
        (603, 413.5),
        (628, 411),
        (651, 408),
        (671, 406),
        (697, 403),
        (720, 400),
        (743, 397),
        (768, 394),
        (786, 392),
    ],
    "Lookout": [
        (786, 392),
        (792, 396),
        (798, 398),
        (805.5, 398),
        (812.5, 394),
        (817.5, 388.5),
        (820, 381),
        (820, 375),
        (818, 369.5),
        (814, 366),
    ],
    "Main sweep": [
        (814, 366),
        (824, 351),
        (836, 335.5),
        (853, 314.5),
        (865.5, 300.5),
        (880, 290),
        (890.5, 280),
        (901.5, 266),
        (912.5, 250.5),
        (928.5, 238),
        (944.5, 226),
        (957, 217),
        (977, 205),
        (994, 195),
        (1015, 184.5),
        (1034.5, 176.5),
        (1055, 169),
        (1076, 161.5),
        (1095, 155),
        (1116.5, 149),
        (1137, 145.5),
        (1157.5, 141.5),
        (1176.5, 138),
        (1200, 134),
        (1217, 131),
        (1236, 131),
        (1255, 130),
        (1277, 129.5),
        (1297, 131.5),
        (1317, 132.5),
        (1338, 133),
        (1358, 137),
        (1377, 140),
        (1396, 143),
        (1416, 147.5),
        (1435.5, 153),
        (1457, 160),
        (1476.5, 165),
        (1495.5, 171),
        (1515, 176),
        (1532.5, 184),
        (1549.5, 192),
        (1567, 201.5),
        (1584, 211.5),
        (1601, 220.5),
        (1618, 230.5),
        (1632.5, 239.5),
        (1644.5, 248.5),
        (1655.5, 259.5),
        (1665.5, 271.5),
        (1674.5, 285.5),
        (1681.5, 298.5),
        (1686, 312.5),
        (1689, 325),
        (1691, 341),
        (1692, 354),
        (1690.5, 367),
        (1688.5, 380),
        (1685, 392),
        (1678.5, 406),
        (1672, 419),
    ],
    "Point west": [
        (1672, 419),
        (1659, 442),
        (1645, 468),
        (1632, 491),
        (1621, 511),
        (1620, 518),
    ],
    "Point end": [
        (1620, 518),
        (1631, 525),
        (1640, 530),
    ],
    "Rough edge": [
        (1640, 530),
        (1650, 527),
        (1660, 525),
        (1675, 525),
    ],
    "Point east": [
        (1675, 525),
        (1685, 509.5),
        (1696, 489.5),
        (1705, 472.5),
    ],
    "Shoulder": [
        (1705, 472.5),
        (1710, 464),
        (1714.5, 458.5),
        (1723, 455),
        (1733, 452),
        (1750, 450),
        (1770, 448),
    ],
}


def project(pixel):
    u, v = (np.array(pixel) / 256 + [150621, 101914]) / 2**18
    return np.array(utm(360 * u - 180, degrees(atan(sinh(pi * (1 - 2 * v))))))


def curve(vertices):
    p = np.asarray(vertices, float)
    d = np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()]
    return CubicSpline(d, p, axis=0, bc_type="natural")(
        np.linspace(0, d[-1], int(d[-1] * 20) + 2)
    )


def trace():
    pixels, labels = [], []
    for name, points in PICKS.items():
        q = curve(points)
        if pixels:
            assert np.allclose(pixels[-1][-1], q[0])
        pixels.append(q[1:] if pixels else q)
        labels.extend([name] * (len(q) - 1))
    px = np.vstack(pixels)
    return px, np.array([project(p) for p in px]), labels


def crossings(xy, origin, direction):
    """Sections are perpendicular to direction. Signed metres are positive to the right."""
    tangent = np.asarray(direction) / np.linalg.norm(direction)
    normal = np.array([tangent[1], -tangent[0]])
    along = np.sum((xy - origin) * tangent, axis=1)
    hits = []
    for i in np.flatnonzero((along[:-1] < 0) != (along[1:] < 0)):
        t = along[i] / (along[i] - along[i + 1])
        pos = (1 - t) * xy[i] + t * xy[i + 1]
        offset = (pos - origin) @ normal
        if abs(offset) <= 12:
            hits.append((i, t, pos, offset))
    return hits


def verdict(offset, uncertainty):
    if abs(offset) + uncertainty <= 0.5:
        return "yes"
    if abs(offset) - uncertainty > 0.5:
        return "no"
    return "can't tell"


def tests():
    # Independent PROJ conversion from EPSG:3857 to EPSG:32635, less survey origin.
    for pixel, expected in [
        ((0, 0), (2113.824719, -3878.627336)),
        ((1728, 512), (2936.812617, -4122.839531)),
        ((1056, 96), (2616.916451, -3924.973309)),
    ]:
        assert np.linalg.norm(project(pixel) - expected) < 0.001
    for d in (-0.9, 0.9, 0):
        path = curve([(-2, -d), (1, -d), (3, -d)])
        (hit,) = crossings(path, [0, 0], [1, 0])
        assert abs(hit[3] - d) < 1e-8
    (hit,) = crossings(np.array([[-2, 0], [1, 3]]), [0, 0], [1, 1])
    assert np.allclose(hit[2], [-1, 1])
    assert abs(hit[3] + np.sqrt(2)) < 1e-8
    assert (
        len(crossings(np.array([[-2, 1], [2, 1], [2, 4], [-2, 4]]), [0, 0], [1, 0]))
        == 2
    )
    assert not crossings(np.array([[-2, 20], [2, 20]]), [0, 0], [1, 0])
    assert verdict(0.4, 0.1) == "yes" and verdict(-0.9, 0.1) == "no"
    assert verdict(0.9, 0.4) == "can't tell" and verdict(0, 5) == "can't tell"


def quality(name, u, v):
    if name == "Rough edge":
        return "rough tip proxy", 3, "weak"
    if (
        name == "Main sweep" and (950 <= u <= 967 or 1236 <= u <= 1254)
    ) or 286 <= u <= 303:
        return "pier gap", 3, "weak"
    if any(
        a <= u <= b
        for a, b in [
            (304, 323),
            (346, 383),
            (401, 428),
            (433, 478),
            (486, 505),
            (560, 642),
            (651, 695),
        ]
    ):
        return "moorings", 2, "weak"
    if name == "Main sweep" and (
        850 <= u <= 920 or 1030 <= u <= 1210 or 1350 <= u <= 1684 or 305 <= v <= 352
    ):
        return "rock or face unresolved", 2, "weak"
    if name in ("Lookout", "West elbow", "Point end", "Shoulder"):
        return "bend or corner", 2, "fair"
    return "visible paving margin", 1, "fair"


def omission_check():
    """Nearest distance to each reach after withholding one inner point at a time."""
    residuals = []
    for points in PICKS.values():
        for i in range(1, len(points) - 1):
            other = curve(points[:i] + points[i + 1 :])
            sample = np.argmin(np.linalg.norm(other - points[i], axis=1))
            residuals.append(
                np.linalg.norm(project(other[sample]) - project(points[i]))
            )
    print(
        "Omitted controls, median, worst (m)",
        len(residuals),
        round(float(np.median(residuals)), 3),
        round(float(max(residuals)), 3),
    )


def main():
    tests()
    omission_check()
    pixels, xy, labels = trace()
    with (SURVEY / "codex.csv").open() as f:
        stations = [
            r
            for r in csv.DictReader(f)
            if r["layer"] == "2"
            and r["source"] == "A24"
            and r["point"].startswith("s")
            and "junction" not in r["point"]
        ]
    assert [float(r["point"].split()[0][1:]) for r in stations] == list(
        range(0, 956, 5)
    )
    section = np.array([(float(r["east"]), float(r["north"])) for r in stations])
    rows = []
    indices = []
    for station, base, tangent in zip(stations, section, np.gradient(section, axis=0)):
        hits = crossings(xy, base, tangent)
        if len(hits) != 1:
            print(station["point"], "ambiguous", hits)
            continue
        ((i, t, pos, d),) = hits
        indices.append(i)
        u, v = (1 - t) * pixels[i] + t * pixels[i + 1]
        assert np.linalg.norm(project((u, v)) - pos) < 0.001
        label = labels[i]
        reason, extra, confidence = quality(label, u, v)
        prior = float(station["may be out by"].split()[0])
        rows.append(
            [
                2,
                label,
                station["point"],
                *(f"{p:.2f}" for p in pos),
                "",
                "B",
                "checked",
                "WV03 Maxar 2021-07-02 Wayback 12457 z18",
                f"{5 + extra} m",
                confidence,
                reason,
                f"{u:.2f}",
                f"{v:.2f}",
                f"{d:.3f}",
                verdict(d, prior + 5 + extra),
            ]
        )
    assert len(rows) == 192 and np.all(np.diff(indices) > 0)
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "codex-2021.csv"
    with target.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "layer",
                "object",
                "point",
                "east",
                "north",
                "up",
                "grade",
                "state",
                "source",
                "may be out by",
                "confidence",
                "margin",
                "pixel u",
                "pixel v",
                "right of A24 m",
                "within 0.5 m",
            ]
        )
        writer.writerows(rows)
    delta = np.array([float(row[-2]) for row in rows])
    print(
        len(rows),
        "sections,",
        sum(len(p) - 1 for p in PICKS.values()) + 1,
        "unique controls",
    )
    print(
        "Median signed, median abs, RMS, peak abs",
        np.median(delta),
        np.median(abs(delta)),
        np.sqrt(np.mean(delta**2)),
        max(abs(delta)),
    )
    print("Within raw 0.5 m", sum(abs(delta) <= 0.5))
    print("Above raw 1.5 m", sum(abs(delta) > 1.5), "Seaward", sum(delta > 0))
    print("Largest absolute difference", rows[np.argmax(abs(delta))][2])
    published = SURVEY / target.name
    if published.exists():
        assert target.read_bytes() == published.read_bytes(), (
            "Table differs from the published survey"
        )
        print("Replay matches")


if __name__ == "__main__":
    main()
