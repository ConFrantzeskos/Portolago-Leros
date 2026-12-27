"""Read Microsoft rings as given. Independent screening observations, never wall feet."""

import csv
import json
import math
from pathlib import Path
import sys
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
HERE = ROOT / "work/ground-test/observations"
HERE.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "pipeline" / "atlas"))
from grid import utm  # noqa: E402


def footprints():
    raw = ROOT / "data" / "island" / "microsoft" / "footprints.geojson"
    ms = {}
    for obj in json.loads(raw.read_text())["features"]:
        n = obj["properties"]["source_line"]
        ring = obj["geometry"]["coordinates"][0]
        assert ring[0] == ring[-1] and n not in ms
        ms[n] = np.array([utm(*v) for v in ring[:-1]])
    return ms


# Manual correspondences for checking scale and identification. Native image on
# Raspollini printed p.89, PDF page 45, xref 550, top-left origin, x right,
# y down, 890 x 506 pixels. Approximate roof centres. Only one row per building.
TIES = {
    1761: (173, 322),
    43265: (178, 458),
    12163: (100, 369),
    6332: (123, 425),
    32694: (119, 330),
    31730: (469, 237),
    23755: (467, 82),
    21383: (690, 157),
    3712: (707, 238),
    14974: (783, 159),
    14498: (867, 85),
    16678: (850, 123),
    41793: (466, 157),
    9958: (306, 395),
    37943: (570, 390),
    3222: (492, 318),
}


def centroid(poly):
    a = poly - poly[0]
    b = np.roll(a, -1, axis=0)
    k = a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]
    return poly[0] + k @ (a + b) / (3 * k.sum())


def fit(ms):
    uv = np.array([[u, v, 1.0] for u, v in TIES.values()])
    xy = np.array([centroid(ms[i]) for i in TIES])
    err = []
    for k, mid in enumerate(TIES):
        keep = np.arange(len(uv)) != k
        matrix = np.linalg.lstsq(uv[keep], xy[keep], rcond=None)[0]
        err.append(math.dist(uv[k] @ matrix, xy[k]))
        print(f"MS {mid} holdout {err[-1]:.2f} m")
    print(
        f"Leave one out median {median(err):.2f}, RMS {np.mean(np.square(err)) ** 0.5:.2f}, max {max(err):.2f} m"
    )
    for pin in [(26.851709, 37.134300), (26.854971, 37.131332)]:
        print(
            "Nearest two outline centroids to island pin",
            pin,
            sorted((math.dist(centroid(v), utm(*pin)), k) for k, v in ms.items())[:2],
        )
    m = np.linalg.lstsq(uv, xy, rcond=None)[0]
    print("All ties (u,v,1) @", m)
    return m


# Printed pages in Raspollini (R) or Martinoli and Perotti (MP) for identification.
# First two vertices define the reported direction. Not every part is orthogonal.
SELECTION = [
    ("hotel", 19266, (14, 15, 11, 8), "MP265 R33,58"),
    ("cinema", 19266, (19, 0, 1, 18), "MP265 R50"),
    ("market west", 3222, (1, 0, 7, 3, 4), "MP265 R37"),
    ("school", 42540, (4, 3, 2, 1, 0), "R33,59 MP264"),
    ("Via Querini inland west", 37943, (0, 3, 2, 1), "MP265 R79"),
    ("Via Querini inland main", 15697, (0, 17, 16, 13), "MP265 R79"),
    ("Via Querini seaward west", 10459, (0, 1, 2, 3), "MP265 R79"),
    ("Via Querini seaward centre", 41316, (0, 7, 3, 4), "MP265 R79"),
    ("Via Querini seaward east", 9712, (1, 2, 3, 0), "MP265 R79"),
    ("Via Querini seaward quay", 501, (0, 1, 2, 9), "MP265 R79"),
    ("town hall centre", 31266, (0, 1, 2, 7), "MP265 R68"),
    ("town hall north", 41315, (1, 2, 3, 0), "MP265 R68"),
    ("church", 3712, (5, 4, 0, 1), "R33,74,77"),
    ("customs house", 36514, (2, 3, 0, 1), "MP264 Island-D"),
    ("Caserma Regina", 47294, (1, 0, 3, 2), "Island-R"),
    ("hospital", 24493, (28, 27, 14, 7, 0), "MP231"),
    ("sailors barracks", 25003, (0, 1, 2, 3), "MP231"),
    ("villa A1", 23755, (5, 4, 1, 2, 6), "R85 MP234"),
    ("villa A", 31265, (2, 3, 4, 1), "R85 MP234"),
    ("villa B north part", 38569, (0, 9, 1, 2), "R85 MP234"),
    ("villa B south part", 41793, (1, 0, 2, 3), "R85 MP234"),
    ("villa B1", 31730, (0, 11, 4, 3), "R85 MP234"),
    ("workers north west", 32694, (0, 1, 4, 5), "R81 MP264"),
    ("workers north east", 1761, (0, 1, 2, 3), "R81 MP264"),
    ("workers west", 12163, (1, 0, 2, 3), "R81 MP264"),
    ("workers south west", 6332, (10, 9, 11, 4), "R81 MP264"),
    ("workers south east", 43265, (3, 0, 1, 2), "R81 MP264"),
    ("petty officers north west", 28174, (3, 2, 11, 10), "R89"),
    ("petty officers north east", 14498, (7, 6, 5, 0), "R89"),
    ("petty officers middle east", 16678, (1, 2, 3, 0), "R89"),
    ("petty officers south east", 4933, (0, 1, 2, 3), "R89"),
    ("petty officers middle west", 14974, (0, 1, 2, 3), "R89"),
    ("petty officers south", 28176, (5, 4, 3, 0), "R89"),
]


def angle(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def main():
    ms = footprints()
    matrix = fit(ms)
    header = [
        "layer",
        "object",
        "point",
        "east",
        "north",
        "up",
        "source",
        "may be out by",
    ]
    with (HERE / "places.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        for name, mid, ids, evidence in SELECTION:
            poly = ms[mid]
            a, b, *_ = ids
            assert (a - b) % len(poly) in (1, len(poly) - 1)
            assert len(set(ids)) >= 3
            theta = angle(poly[a], poly[b])
            print(f"{name:32s} {theta:+.2f}°  {math.dist(poly[a], poly[b]):.1f} m")
            for v in ids:
                x, y = poly[v]
                out.writerow(
                    [
                        4,
                        name,
                        f"outline v{v}",
                        f"{x:.2f}",
                        f"{y:.2f}",
                        "",
                        f"Microsoft {mid} ID {evidence}",
                        "wall error unknown; 2.24 m RMS roof-centre check only",
                    ]
                )
        for label, u, v in [
            ("market ring", 522, 321),
            ("cinema round front", 541, 451),
        ]:
            x, y = np.array([u, v, 1]) @ matrix
            print(label, x, y)


if __name__ == "__main__":
    main()
