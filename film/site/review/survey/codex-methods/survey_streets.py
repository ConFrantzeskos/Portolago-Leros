"""Blind survey. Run with python3.12 -B, numpy and scipy. World Imagery is not stored."""

import csv
import math
import sys
from pathlib import Path
import numpy as np
from scipy.integrate import quad

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
OUT = ROOT / "work/ground-test/observations"
OUT.mkdir(parents=True, exist_ok=True)
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "pipeline/atlas"))
from grid import utm  # noqa: E402


def llpx(lon, lat, z):
    a = 2**z * 256
    return np.array(
        [
            (lon + 180) / 360 * a,
            (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) * a / 2,
        ]
    )


def pxll(x, y, z):
    a = 2**z * 256
    return x * 360 / a - 180, math.degrees(
        math.atan(math.sinh(math.pi * (1 - y * 2 / a)))
    )


def project(H, xy):
    v = np.atleast_2d(xy)
    w = np.c_[v, np.ones(len(v))] @ H.T
    return (w[:, :2] / w[:, 2:]).reshape(np.shape(xy))


def fit(uv, xy):
    u, v = np.asarray(uv).T
    x, y = np.asarray(xy).T
    ones = np.ones(len(u))
    Z = np.zeros(len(u))
    A = np.r_[
        np.c_[u, v, ones, Z, Z, Z, -x * u, -x * v],
        np.c_[Z, Z, Z, u, v, ones, -y * u, -y * v],
    ]
    q, resid, rank, _ = np.linalg.lstsq(A, np.r_[x, y], rcond=None)
    assert rank == 8
    return np.r_[q, 1].reshape(3, 3)


def checks():
    np.testing.assert_allclose(llpx(90, 0, 0), [192, 128], atol=1e-8, rtol=0)
    np.testing.assert_allclose(
        pxll(128, 0, 0), [0, 85.0511287798066], atol=1e-9, rtol=0
    )
    np.testing.assert_allclose(
        pxll(*llpx(26.85, 37.13, 19), 19), [26.85, 37.13], atol=1e-9, rtol=0
    )
    f = 1 / 298.257223563
    e2 = f * (2 - f)
    m = quad(
        lambda a: 6378137 * (1 - e2) / (1 - e2 * math.sin(a) ** 2) ** 1.5,
        0,
        math.radians(37),
    )[0]
    np.testing.assert_allclose(
        utm(27, 37),
        [500000 - 484248.950103, 0.9996 * m - 4113389.371344],
        atol=0.001,
        rtol=0,
    )
    a = np.array([[0, 0], [2, 0], [0, 2], [2, 2], [1, 1]])
    b = np.array([[0, 0], [20, 0], [0, 10], [10, 10], [20 / 3, 20 / 3]])
    np.testing.assert_allclose(project(fit(a[:4], b[:4]), a), b, atol=1e-8, rtol=0)
    # Independent triangle of known length
    assert (
        abs(
            np.linalg.norm(project(fit(a[:4], b[:4]), [1, 1.5]))
            - math.hypot(10, 15) / 1.75
        )
        < 1e-8
    )


checks()


# Esri World Imagery z18, tile origin 150625 (x), 101913 (y),
# picked in a 3x inspection view. Not metric until transformed below.
def EN(x, y):
    return np.array(utm(*pxll(150625 * 256 + x / 3.0, 101913 * 256 + y / 3.0, 18)))


# Proposed ground correspondences, expressly not guaranteed unchanged
anchors = [
    ("hall return", 295, 148, 555, 1060),
    ("market SE", 866, 304, 949, 632),
    ("market NE", 1115, 250, 894, 406),
    ("hotel SW", 465, 160, 639, 911),
    ("Querini S return", 585, 780, 1584, 907),
    ("Querini N return", 661, 787, 1601, 872),
    ("NE block SW", 890, 338, 985, 626),
]
# Additional point-to-line constraints. No sea wall or jetty in the fit.
runs = [
    ("market E", [(900, 304), (1069, 267)], [(955, 634), (889, 391)]),
    ("market S", [(844, 278), (779, 188)], [(569, 682), (951, 634)]),
    (
        "north block S",
        [(920, 385), (1010, 532), (1118, 686)],
        [(981, 625), (1536, 604)],
    ),
    ("north block W", [(899, 337), (1109, 289)], [(986, 627), (928, 394)]),
    (
        "Querini S east end",
        [(319, 772), (428, 784), (562, 785)],
        [(1546, 1066), (1588, 907)],
    ),
    (
        "Querini N east end",
        [(684, 790), (808, 794), (942, 793)],
        [(1594, 875), (1631, 703)],
    ),
    (
        "Querini N south arc",
        [
            (560, 411),
            (607, 449),
            (640, 489),
            (660, 536),
            (676, 595),
            (673, 701),
            (657, 770),
        ],
        [(1052, 882), (1189, 851), (1314, 836), (1431, 842), (1593, 882)],
    ),
]


# Closest point on finite segments. Applied to line constraints and to test widths.
def closest(q, ref):
    ref = np.array(ref)
    B = ref[1:] - ref[:-1]
    D = np.atleast_2d(q)[:, None, :] - ref[None, :-1, :]
    coeff = np.clip(np.sum(B * D, 2) / np.sum(B**2, 1), 0, 1)
    cand = ref[:-1] + coeff[:, :, None] * B
    idx = np.argmin(np.linalg.norm(np.atleast_2d(q)[:, None, :] - cand, axis=2), axis=1)
    return cand[np.arange(len(idx)), idx].reshape(np.shape(q))


np.testing.assert_allclose(
    closest([[3, 4], [12, 2]], [[0, 0], [10, 0]]), [[3, 0], [10, 0]], atol=1e-8
)


def register(ps, ls):
    from scipy.optimize import least_squares

    H0 = fit([a[1:3] for a in ps], [a[3:] for a in ps])

    def residuals(h):
        H = np.r_[h, 1].reshape((3, 3))
        out = []
        for label, u, v, x, y in ps:
            out.extend(project(H, [u, v]) - [x, y])
        for label, pts, ref in ls:
            q = project(H, pts)
            out.extend((q - closest(q, ref)).ravel())
        return np.array(out)

    result = least_squares(
        residuals, H0.ravel()[:8], loss="soft_l1", f_scale=10, x_scale="jac"
    )
    assert result.success
    return np.r_[result.x, 1].reshape(3, 3)


def ground(H, uv):
    return EN(*project(H, uv))


def testfit():
    a = np.array([[0, 0], [2, 0], [0, 2], [2, 2], [1, 1]])
    b = np.array([[0, 0], [20, 0], [0, 10], [10, 10], [20 / 3, 20 / 3]])
    H = register(
        [("test", *x, *y) for x, y in zip(a[:4], b[:4])],
        [("line", [(1, 0)], [(0, 0), (20, 0)])],
    )
    np.testing.assert_allclose(project(H, a), b, atol=1e-8, rtol=0)


testfit()

# Each sub-run is separate. No hidden kerb has been continued through a building.
# Ordered source pixels in 1610x1064 aerial.jpg, x right and y down.
kerbs = {
    "hall.front": [
        (264, 83),
        (272, 98),
        (280, 116),
        (286, 131),
        (292, 143),
        (296, 148),
        (303, 150),
        (316, 150),
        (329, 148),
        (358, 143),
        (390, 136),
        (430, 127),
    ],
    "hotel.piazza": [(476, 196), (483, 206), (493, 221), (504, 237)],
    "cinema.east.partial": [(514, 388), (522, 386), (535, 384), (547, 381), (554, 379)],
    "market.south": [
        (779, 149),
        (766, 153),
        (758, 156),
        (753, 162),
        (758, 170),
        (768, 185),
        (779, 199),
        (791, 214),
    ],
    "market.southeast": [
        (832, 258),
        (846, 280),
        (857, 295),
        (865, 302),
        (876, 305),
        (890, 306),
        (905, 303),
        (933, 297),
    ],
    "market.east": [
        (999, 284),
        (1034, 276),
        (1073, 267),
        (1100, 260),
        (1111, 255),
        (1116, 250),
        (1114, 242),
    ],
    "Querini.north.inner.W": [
        (559, 413),
        (580, 432),
        (606, 452),
        (624, 471),
        (642, 495),
        (655, 519),
        (666, 545),
        (676, 582),
        (681, 615),
    ],
    "Querini.north.inner.E": [
        (681, 640),
        (675, 672),
        (668, 709),
        (660, 748),
        (657, 768),
        (658, 778),
        (662, 785),
        (669, 788),
        (688, 790),
        (744, 792),
        (807, 794),
        (884, 795),
        (940, 794),
        (969, 790),
        (994, 784),
        (1014, 777),
        (1034, 765),
        (1051, 752),
        (1062, 739),
        (1067, 726),
        (1067, 716),
        (1061, 702),
    ],
    "Querini.south.east": [
        (203, 665),
        (199, 680),
        (200, 695),
        (207, 708),
        (220, 723),
        (240, 738),
        (269, 752),
        (296, 763),
        (325, 772),
        (363, 779),
        (405, 783),
        (457, 786),
        (512, 787),
        (554, 785),
        (573, 783),
        (586, 778),
        (592, 769),
        (598, 746),
        (606, 713),
        (614, 678),
        (620, 645),
    ],
    "north.block.south": [
        (951, 320),
        (920, 326),
        (899, 332),
        (891, 337),
        (891, 344),
        (905, 366),
        (927, 405),
        (961, 456),
        (992, 503),
        (1029, 559),
        (1063, 610),
        (1100, 666),
        (1132, 712),
        (1141, 725),
        (1151, 730),
        (1166, 733),
        (1183, 734),
        (1204, 730),
        (1225, 723),
        (1262, 710),
        (1300, 694),
        (1329, 678),
        (1357, 659),
        (1378, 639),
        (1397, 614),
        (1410, 589),
        (1419, 562),
        (1422, 540),
        (1420, 516),
        (1414, 496),
        (1405, 479),
        (1389, 461),
        (1366, 441),
        (1339, 421),
        (1307, 401),
        (1264, 369),
        (1225, 340),
        (1194, 318),
        (1162, 296),
        (1143, 285),
        (1130, 284),
        (1111, 286),
        (1085, 292),
    ],
}
# The built road around the hotel and cinema today, used only where visible.
modernEdges = {
    "hotel.modern.west": [
        (595, 694),
        (608, 750),
        (618, 811),
        (625, 868),
        (641, 903),
        (666, 938),
    ],
    "hotel.modern.north": [(598, 691), (613, 685), (667, 677), (722, 669), (779, 662)],
    "cinema.modern.east": [
        (995, 775),
        (1014, 834),
        (1034, 894),
        (1051, 949),
        (1063, 996),
    ],
    "cinema.modern.round": [
        (1063, 1004),
        (1061, 1015),
        (1054, 1028),
        (1043, 1041),
        (1028, 1050),
        (1008, 1056),
        (989, 1057),
        (970, 1054),
        (954, 1046),
        (940, 1036),
        (928, 1022),
    ],
    "Querini.modern.south": [
        (1221, 1108),
        (1266, 1117),
        (1327, 1124),
        (1395, 1132),
        (1432, 1135),
        (1464, 1131),
        (1494, 1117),
        (1520, 1099),
        (1545, 1071),
    ],
}
# Pale band on the land side of the wall. Its edge is a proxy, not a positive kerb identification.
band = [
    (162, 65),
    (178, 82),
    (192, 100),
    (203, 118),
    (213, 141),
    (221, 161),
    (227, 182),
    (230, 206),
    (231, 231),
    (228, 258),
    (222, 286),
    (215, 310),
    (207, 333),
    (196, 359),
    (183, 386),
    (170, 412),
    (157, 437),
    (140, 465),
    (122, 496),
    (101, 527),
    (80, 557),
    (54, 593),
    (29, 627),
]
wall = [
    (126, 39),
    (159, 82),
    (187, 123),
    (204, 166),
    (211, 201),
    (213, 239),
    (209, 276),
    (199, 314),
    (180, 366),
    (152, 427),
    (124, 482),
    (80, 547),
    (38, 601),
]
modernWall = [
    (240, 1190),
    (451, 1139),
    (587, 1124),
    (710, 1121),
    (864, 1126),
    (1044, 1147),
    (1200, 1177),
    (1353, 1216),
    (1505, 1267),
]
# Five modern pavement widths sampled along the whole visible frontage, not historical values.
modernFront = [
    ((425, 1101), (438, 1141)),
    ((703, 1047), (701, 1122)),
    ((977, 1059), (972, 1137)),
    ((1221, 1108), (1203, 1180)),
    ((1432, 1135), (1404, 1234)),
]


def main():
    H = register(anchors, runs)
    omit = [
        register(
            [p for p in anchors if p[0] != name],
            [line for line in runs if line[0] != name],
        )
        for name, *_ in anchors + runs
    ]

    def err(uv):
        return max(np.linalg.norm(ground(h, uv) - ground(H, uv)) for h in omit)

    for (name, x, y, X, Y), h in zip(anchors, omit):
        print(
            name,
            "in fit/held out",
            *(round(np.linalg.norm(ground(q, (x, y)) - EN(X, Y)), 2) for q in [H, h]),
        )
    ww = np.array([EN(*v) for v in modernWall])
    w = np.array([ground(H, v) for v in wall])
    print("shore discrepancy", np.linalg.norm(w - closest(w, ww), axis=1).round(2))
    src = "1940 aerial.jpg"
    rows = []

    def emit(obj, label, xy, grade, source, unc):
        rows.append(
            [
                3,
                obj,
                label,
                *[f"{val:.2f}" for val in xy],
                "",
                grade,
                "found",
                source,
                f"{unc:.1f} m",
            ]
        )

    for label, pts in kerbs.items():
        for k, p in enumerate(pts, 1):
            unc = 5 + max(5, err(p) + 2)
            if label.startswith(("hotel", "hall", "cinema")):
                unc = max(unc, 13)
            emit(
                label,
                f"{k:02d}",
                ground(H, p),
                "A",
                f"{src} {p} kerb candidate / registration H",
                unc,
            )
    for label, pts in modernEdges.items():
        for k, q in enumerate(pts, 1):
            emit(
                label,
                f"{k:02d}",
                EN(*q),
                "B",
                f"Esri Vantor 2024-08-10 z18 {q} present paving edge candidate",
                7,
            )
    for k, p in enumerate(kerbs["hall.front"][:5], 1):

        def width(h):
            a = ground(h, p)
            b = closest(a, np.array([ground(h, t) for t in band]))
            return np.linalg.norm(a - b), a, b

        d, a, b = width(H)
        var = max(abs(width(h)[0] - d) for h in omit)
        assert (
            np.linalg.norm(b - ground(H, band[0])) > 0.01
            and np.linalg.norm(b - ground(H, band[-1])) > 0.01
        )
        print(
            "historical proxy",
            k,
            d.round(2),
            "variation",
            round(var, 2),
            a.round(2),
            b.round(2),
        )
        for name, q in [("land", a), ("band", b)]:
            emit(
                f"waterfront.1940.proxy.{k}",
                name,
                q,
                "D",
                f"{src} {p} to pale band {d:.1f} m +/- {max(2, 1 + var):.1f} m",
                5 + max(8, err(p) + 2),
            )
    for k, (a, b) in enumerate(modernFront, 1):
        d = np.linalg.norm(EN(*a) - EN(*b))
        print("modern proxy", k, round(d, 2))
        for name, q in [("land", a), ("seaward", b)]:
            emit(
                f"waterfront.modern.proxy.{k}",
                name,
                EN(*q),
                "B",
                f"Esri Vantor 2024-08-10 z18 {q} visible pavement {d:.1f} m +/- 3 m",
                7,
            )
    with (OUT / "streets.csv").open("w", newline="") as out:
        g = csv.writer(out)
        g.writerow(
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
            ]
        )
        g.writerows(rows)
    assert len({(r[1], r[2]) for r in rows}) == len(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
