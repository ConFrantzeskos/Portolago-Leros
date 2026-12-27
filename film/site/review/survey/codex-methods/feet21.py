"""Recheck feet21.md from the frozen marks, without loading any building.
Optional --sources checks cached originals and prints the sampled pixels.
"""

from hashlib import sha256
from itertools import product
from math import cos, dist, radians, sin
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve()
ground = runpy.run_path(str(HERE.with_name("roof-wings.py")))["ground"]
SHIFT = np.array([0.36, 1.84])
# z18 tile origin in the roof-wings grid, then x right, y down in that tile.
# The marks are breaks in tone. Their identities are tested separately.
OBS = {
    "store": (
        (256, 256),
        [(147.5, 77), (151.5, 76.5), (153.5, 76), (134.5, 77), (168.5, 73)],
    ),
    "workers": ((512, 0), [(278.5, 60.5), (285.5, 58), (238.5, 70)]),
    "flat": ((1536, -512), [(114.5, 28), (117.5, 27), (115.5, 34), (94.5, 20.5)]),
}
# a80d737, canon/places.toml. Compare only after reading. Store wall y=0.
FRAME = {
    "store": ((2306.86, -4036.34), 11.06, (0.0, 0.0)),
    "workers": ((2478.23, -3902.39), -160.42, (9.75, 5.6)),
    "flat": ((2891.45, -3647.36), 116.38, (8.5, 4.9)),
}
# Gazette D 433 p.4648, 1,2,3,4 in EPSG:2100. Local 4 and 3 via
# pipeline/atlas/warehouse.py (PROJ, GGRS87 to WGS 84 (1), UTM 35N).
GREEK = np.array(
    [
        (752886.9202, 4112924.6757),
        (752903.2291, 4112927.9556),
        (752917.6748, 4112854.2320),
        (752902.0835, 4112851.0965),
    ]
)
SW, SE = np.array([(2301.45690, -4037.89470), (2317.12714, -4035.25577)])
AXIS = (SE - SW) / dist(SE, SW)
NORMAL = np.array([-AXIS[1], AXIS[0]])
MID = (SE + SW) / 2
# p.4647 embedded JPEG. Zero-based column, first and last row of ink.
INK = [
    [(1190, 716, 719), (1230, 708, 711), (1290, 696, 699), (1330, 689, 691)],
    [(1290, 1128, 1141), (1330, 1119, 1133), (1360, 1113, 1127), (1400, 1105, 1119)],
    [(1340, 1394, 1409), (1360, 1391, 1405), (1400, 1383, 1397), (1440, 1374, 1389)],
]


def sheet(k, en):
    grid, angle, xy = FRAME[k]
    c, s = cos(radians(angle)), sin(radians(angle))
    return (en - grid) @ np.array([[c, -s], [s, c]]) + xy


def tests():
    # Equator on the UTM central meridian has E=500000, N=0.
    uv = [((207 / 360) * 2**18 - 150621) * 256, (2**17 - 101914) * 256]
    assert dist(ground(uv), (15751.049897, -4113389.371344)) < 1e-5
    grid, angle, _ = FRAME["store"]
    n = np.array([-sin(radians(angle)), cos(radians(angle))])
    assert abs(sheet("store", np.array(grid))[1]) < 1e-8
    assert abs(sheet("store", grid + 0.9 * n)[1] - 0.9) < 1e-8
    assert abs((SW - MID) @ NORMAL) < 1e-8
    assert abs((SW + 0.9 * NORMAL - MID) @ NORMAL - 0.9) < 1e-8
    assert abs(dist(SW, SE) - dist(GREEK[3], GREEK[2])) < 0.03
    # Misapplying the shift must fail a 0.9 m normal check at the gable.
    assert abs(SHIFT @ NORMAL) > 0.9


def survey():
    a, b, c, d = GREEK
    length = (dist(a, d) + dist(b, c)) / 2
    slope = (c[1] - d[1]) / (c[0] - d[0])
    rows = []
    for strip in INK:
        x, lo, hi = np.array(strip).T
        strips = np.array([lo, (lo + hi) / 2, hi])
        rows.append(np.median(strips + slope * (x - 1330), axis=1))

    def covered(back, split, front):
        return length * (front - split) / (front - back)

    trial = [covered(*q) for q in product(*rows)]
    print(
        "GNSS length, back width, front width",
        np.round([length, dist(a, b), dist(c, d)], 3),
    )
    print("Rows at x=1330, then covered m at centre and extreme choices")
    print(
        np.round(rows, 2),
        np.round([covered(*np.array(rows)[:, 1]), min(trial), max(trial)], 2),
    )


def report():
    for k, (origin, points) in OBS.items():
        print(k, "pixel | raw EN | aligned EN | sheet xy")
        raw = np.array([ground(np.add(origin, p)) for p in points])
        en = raw + SHIFT
        print(np.round(np.c_[points, raw, en, sheet(k, en)], 2))
        if k == "store":
            gate = en[:3].mean(axis=0)
            print(
                "Gate mean EN, inside sheet wall, inside Gazette line",
                np.round([*gate, sheet(k, gate)[1], (gate - MID) @ NORMAL], 2),
            )
    # Unchanged hypotheses from roofs21.csv and roofs21-check.md.
    split = np.array(ground([399, 265.5])) + SHIFT
    for x, y in [(150.5, 59.5), (151, 69.5)]:
        band = np.array(ground([256 + x, 256 + y])) + SHIFT
        toe = band - 7.86 * np.array([0.091, 0.506])
        print(
            "Prior band",
            y,
            "from split, to gate normal, old toe EN, distance to sheet zero,"
            " offset along and inside Gazette, distance to Gazette middle",
        )
        print(
            np.round(
                [
                    (split - band) @ NORMAL,
                    (band - gate) @ NORMAL,
                    *toe,
                    dist(toe, FRAME["store"][0]),
                    (toe - MID) @ AXIS,
                    (toe - MID) @ NORMAL,
                    dist(toe, MID),
                ],
                2,
            )
        )


def sources():
    from PIL import Image

    files = {
        "quay21/18-101915-150622.jpg": "61bf800c3dbdf1facc0af8883fcc4d1e1ca7710b4a57c13818521ebdd3b56ca7",
        "quay21/18-101914-150623.jpg": "505925b868190fb115a6f7e5b3fbf7ecdbd626c30f2c597e69bcb3518a3ca09b",
        "quay21/18-101914-150624.jpg": "e989411ef7f1aa47b17bf51a3db4fb03ba15e17a38a77e77c657fea25cc38a8f",
        "wings/18-101912-150627.jpg": "143b1745fbfb89b31c26dd4898a65c937bbb5997ac517e4b5e63f125b17f4722",
        "feet21/gaz.pdf": "e975c44e4cbe90253cadc8c881ef7a5e9a98df9c7d4311d3eb1627df290a9a70",
        "feet21/sheet-000.jpg": "32e6d1d5a570faf0dc4b626e3e6c3d369902d0802bcbb580a9ae7b33bad74b97",
        "feet21/sheet-001.jpg": "d92d01a3b99dfdad63597502c82dd3caedb87558131eb9ec1039c6217d69f08c",
    }
    paths = [HERE.parents[5] / "work" / f for f in files]
    for path, digest in zip(paths, files.values()):
        assert sha256(path.read_bytes()).hexdigest() == digest, path
    ink = np.asarray(Image.open(paths[5]), dtype=int)
    line = ink[:, :, 2] - ink[:, :, 0] > 95
    for strip in INK:
        for x, lo, hi in strip:
            assert line[lo : hi + 1, x].all() and not line[[lo - 1, hi + 1], x].any()
    tiles = [Image.open(p) for p in paths[:4]]
    for k, i in zip(OBS, [0, 1, 3]):
        for x, y in OBS[k][1]:
            j, u = divmod(int(x), 256)
            print(
                k,
                x,
                "RGB starting row",
                int(y) - 2,
                [tiles[i + j].getpixel((u, v)) for v in range(int(y) - 2, int(y) + 3)],
            )
    # Inspection after comparison only. Never input marks.
    for p in [(94, 46), (105, 41), (107, 36)]:
        print("Flat, southern strip after comparison", p, tiles[3].getpixel(p))


if __name__ == "__main__":
    np.set_printoptions(suppress=True, linewidth=120)
    tests()
    survey()
    report()
    if "--sources" in sys.argv:
        sources()
