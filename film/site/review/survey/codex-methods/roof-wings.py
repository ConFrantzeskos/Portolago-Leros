"""Recompute the roof trials. Python 3.12 and NumPy, no photo or town files."""

import csv
import sys
from math import atan, degrees, pi, sinh, asin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "pipeline/atlas"))
from grid import utm  # noqa: E402

# Individual image marks. Root, roof/run, two endpoints, radial pick in pixels.
MARKS = """\
W Hospital/NW-road 140 -359 239 -423 2
W Hospital/NE-east 241 -421 311 -318 2
W Hospital/SE-garden 214 -252 296 -305 3
W Hospital/SW-west 142 -355 206 -260 2
W Hospital/annex-east 302 -418 352 -450 3
W North/barrack-by-court 940 -648 974 -513 2
W North/barrack-on-road 808 -404 928 -445 2
W North/short-road-return 951 -477 997 -492 3
W North/row-west 610 -450 654 -479 3
W North/row-next 657 -351 717 -389 3
W North/row-south 653 -288 688 -300 3
W Church/nave 920 -171 979 -184 2
W Church/south-aisle 922 -137 973 -146 3
W Inland/west-01 799 -149 829 -155 2
W Inland/west-02 824 -67 860 -82 3
W Inland/west-03 858 -12 875 35 2
W Inland/west-04 847 -234 883 -241 2
W Inland/west-05 919 -209 949 -215 2
W Inland/west-06 930 -286 959 -310 3
W Inland/middle-01 963 -113 968 -72 2
W Inland/middle-02 994 -184 1001 -149 2
W Inland/middle-03 1056 -199 1064 -159 2
W Inland/middle-04 1020 -217 1057 -223 2
W Inland/middle-05 1084 -301 1101 -247 3
W Inland/middle-06 1070 -269 1076 -232 2
W Inland/east-01 1197 -210 1209 -146 2
W Inland/east-02 1233 -237 1244 -197 2
W Inland/east-03 1276 -141 1316 -148 2
W Inland/east-04 1163 -334 1173 -297 2
W Inland/east-05 1235 -311 1241 -266 2
W Inland/east-06 1273 -314 1278 -278 2
W Inland/east-07 1331 -309 1337 -281 2
W Inland/east-08 1390 -292 1412 -311 3
W Inland/east-09 1255 -400 1237 -352 2
W Inland/east-10 1285 -392 1267 -352 2
W Inland/east-11 1317 -378 1299 -338 2
W Inland/east-12 1344 -367 1323 -331 2
W Inland/east-13 1371 -339 1356 -317 2
W Inland/east-14 1265 -435 1286 -439 2
W West/shore-white 190 455 215 436 2
W West/shore-white-adjacent 201 485 242 451 2
W West/red-end 181 618 232 634 2
W West/slope 214 -5 222 43 2
W West/yard-northwest 189 161 302 142 3
W West/yard-north-middle 359 127 434 119 2
W West/yard-northeast 459 141 540 130 2
W West/yard-upright 367 185 382 264 2
W West/yard-south 459 346 588 333 2
W West/yard-south-return 456 318 451 351 3
W West/yard-white 597 129 606 195 2
W West/point 674 294 772 263 3
W West/corner 681 175 714 230 2
W West/shore-long 1006 39 1032 132 2
W West/shore-next 1113 9 1146 100 2
W West/shore-return 1150 99 1174 93 2
W West/shore-next-north 1147 -27 1195 -36 2
W West/shore-next-east 1181 -96 1196 -35 2
W West/shore-next-west 1106 -81 1117 -24 2
W Hall/inland 1235 -17 1288 -28 3
W Hotel/long 1261 40 1323 27 2
W Hotel/inward 1270 5 1321 -5 3
W Hotel/cross 1262 -13 1268 21 3
W Hall/west 1235 -14 1245 30 2
W Cinema/hall-west 1323 -4 1347 71 2
W Cinema/hall-east 1354 -13 1379 61 2
W Cinema/end 1322 -7 1354 -17 2
W Market/north 1246 -107 1331 -123 2
W Market/east 1338 -112 1349 -57 3
W Market/south 1260 -44 1341 -49 3
W Market/west-short 1245 -107 1252 -80 2
W Qcentre/west 1367 -28 1387 31 2
W Qcentre/long-north 1380 -37 1534 -47 2
W Qcentre/east 1565 -18 1556 21 2
W Qsea/west 1394 47 1402 84 2
W Qsea/east 1547 50 1538 86 3
W Qsea/east-short 1528 41 1548 46 2
W Qnorth/west 1343 -120 1350 -92 2
W Qnorth/west-north 1344 -120 1409 -135 2
W Qnorth/middle-south 1368 -52 1439 -55 2
W Qnorth/east-south 1460 -56 1535 -60 3
W Qnorth/east-bevel 1535 -103 1550 -82 2
W Qnorth/east-return 1485 -100 1487 -67 2
W East/road-west 1594 10 1576 80 2
W East/road-south 1578 82 1608 89 2
W East/road-north 1594 -17 1616 -96 2
W East/road-north-return 1619 -114 1658 -103 2
W East/shore 1576 93 1568 126 3
W School/west 1719 92 1697 174 2
W School/east 1771 146 1757 211 2
W School/south 1696 174 1756 189 2
W School/north-link 1747 80 1772 86 2
W School/north 1770 38 1764 62 2
A Hall/sea 285 41 302 72 3
A Hall/west 285 41 424 26 3
A Hall/east 305 72 449 54 2
A Hall/north 567 84 654 72 2
A Hall/north-return 618 27 653 69 2
A Hotel/cross 488 129 670 108 2
A Hotel/long 519 158 576 229 2
A Hotel/east 624 152 674 217 3
A Hotel/short-return 680 124 705 120 2
A Cinema/hall-west 388 264 649 219 2
A Cinema/hall-east 399 313 684 261 2
A Cinema/end 649 219 684 261 2
A Market/north 982 99 1019 125 2
A Market/west-short 906 111 982 99 2
A Market/east 892 274 1094 234 2
A Market/tower 815 58 874 48 2
A Qcentre/west 578 338 805 295 2
A Qcentre/west-return 613 367 839 322 2
A Qcentre/long-north 840 323 1001 576 3
A Qcentre/east 679 690 931 697 2
A Qcentre/east-return 679 690 695 635 2
A Qsea/west 357 422 509 392 3
A Qsea/west-return 487 365 510 391 2
A Qsea/east 407 685 557 687 2
A Qsea/east-short 557 687 581 615 2
A Qsea/sea-straight 219 592 249 454 3
A Qnorth/west 956 320 1069 292 2
A Qnorth/west-return 1069 292 1100 328 2
A Qnorth/middle-south 965 386 1053 475 3
A Qnorth/middle-east 1055 475 1165 459 2
A Qnorth/middle-north 1131 391 1181 437 2
A Qnorth/east-south 1095 546 1138 600 2
A Qnorth/east-bevel 1239 619 1330 574 2
A Qnorth/east-return 1138 600 1238 619 2
A East/shore 29 965 250 968 2
A East/shore-return 250 968 315 807 2
A East/road-west 458 799 657 802 2
A East/road-centre 440 859 647 862 2
A East/road-east 576 945 708 949 2
A East/road-south 438 927 570 931 2
A Inland/far-row 1098 101 1269 76 3
A Inland/isolated 1472 159 1542 156 3
"""

# Tentative paired features for an approximate roof plane. Never fit on the
# block being tested. No direction constraints or external plan measurements.
# Oblique x y then slippy mosaic x y. Shared units with MARKS.
TIES = """\
Market court 945 184 1299 -84
Market back 982 99 1246 -107
Market front 1100 235 1338 -121
Cinema back 648 220 1322 -9
Cinema front 684 261 1355 -19
Cinema spring 380 267 1347 72
Qcentre west 579 338 1385 31
Qcentre elbow 838 322 1379 -38
Qcentre east 679 690 1559 23
Qsea end 559 684 1558 41
Qnorth tip 1239 619 1550 -111
Qnorth bevel 1331 573 1530 -140
"""


def ground(p):
    x, y = p
    lon = (150621 + x / 256) * 360 / 2**18 - 180
    lat = degrees(atan(sinh(pi * (1 - 2 * (101914 + y / 256) / 2**18))))
    return utm(lon, lat)


def fit(a, b):
    # Centred image and target coordinates keep the constant term local.
    c, d = a.mean(0), b.mean(0)
    rows = []
    for (u, v), (x, y) in zip(a - c, b - d):
        rows.extend(
            [[u, v, 1, 0, 0, 0, -u * x, -v * x], [0, 0, 0, u, v, 1, -u * y, -v * y]]
        )
    m, _, rank, _ = np.linalg.lstsq(rows, (b - d).ravel(), rcond=None)
    if rank < 8:
        raise ValueError("degenerate fit")
    return c, d, np.r_[m, 1].reshape(3, 3)


def apply(model, p):
    c, d, h = model
    q = np.c_[p - c, np.ones(len(p))] @ h.T
    if np.min(q[:, 2]) <= 0:
        raise ValueError("horizon crossed")
    return q[:, :2] / q[:, 2:] + d


def measure(p):
    x, y = p[1] - p[0]
    if not np.hypot(x, y):
        raise ValueError("zero run")
    return np.hypot(x, y), degrees(np.arctan2(y, x)) % 180


def doubt(length, radius_sum):
    return degrees(asin(min(1, radius_sum / length)))


def difference(a, b):
    return abs((a - b + 90) % 180 - 90)


def unresolved(pick_deg):
    # This survey has no independent target. Stop for a new check if even
    # one row becomes precise enough to support a meaningful comparison.
    if not 0.5 < pick_deg <= 90:
        raise ValueError("review angular allowance before classification")
    return "can't tell"


def test():
    for q, known, a in [((3, 4), 5, 53.13010235), ((0, -7), 7, 90), ((-4, 0), 4, 0)]:
        p = np.array([[0, 0], q])
        np.testing.assert_allclose(measure(p), (known, a))
        np.testing.assert_allclose(measure(p[::-1]), (known, a))
    np.testing.assert_allclose(
        [doubt(4, 2), doubt(4, 5), difference(179, 1)], [30, 90, 2]
    )
    p = np.array([[0, 0], [0, 1], [1, 1], [1, 0], [2, 0], [0, 2]], float)
    q = (2 * p + 3) / (1 + p[:, 1:] / 4)
    np.testing.assert_allclose(apply(fit(p[:4], q[:4]), p[4:]), q[4:])
    for fn in [lambda: fit(p * 0, q), lambda: measure(p * 0), lambda: unresolved(0.49)]:
        try:
            fn()
        except ValueError:
            continue
        raise RuntimeError("planted fault missed")
    o = np.array(ground((0, 0)))
    np.testing.assert_allclose(ground((1, 0)) - o, [0.476, 0], atol=0.003)
    np.testing.assert_allclose(ground((0, 1)) - o, [0, -0.475], atol=0.003)


def models():
    data = [line.split() for line in TIES.splitlines()]
    groups = np.array([r[0] for r in data])
    marks = np.array([r[2:] for r in data], float)
    a = marks[:, :2]
    b = np.array([ground(p) for p in marks[:, 2:]])
    results = {}
    for key in [*sorted(set(groups)), "other"]:
        use = groups != key
        m = fit(a[use], b[use])
        results[key] = m
        if key != "other":
            residual = np.linalg.norm(apply(m, a[~use]) - b[~use], axis=1)
            print(key, "omitted tie errors m", residual.round(2))
    return results


def main():
    test()
    fits = models()
    rows = []
    for line in MARKS.splitlines():
        source, label, *marks = line.split()
        if source not in {"A", "W"}:
            raise ValueError(source)
        roof, run = label.split("/")
        p = np.array(marks[:4], float).reshape(2, 2)
        radius = int(marks[4])
        pixels, image_turn = measure(p * [1, -1])
        if source == "W":
            q = np.array([ground(x) for x in p])
            delta = 2 * 0.48 * radius
            frame = "WV03 z18 150621/101914"
            omit = ""
            grade = "B"
            reason = "visible margin" if radius == 2 else "soft or interrupted edge"
        else:
            omit = roof if roof in fits else "other"
            model = fits[omit]
            q = apply(model, p)
            delta = 0
            for mark, target in zip(p, q):
                ring = mark + radius * np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]])
                delta += np.linalg.norm(apply(model, ring) - target, axis=1).max()
            frame = "1940 aerial.jpg via WV03"
            grade = "A"
            reason = "oblique and unlevelled roofs"
        length, turn = measure(q)
        swing = 0
        stretch = 0
        if source == "A":
            for model in fits.values():
                alt, angle = measure(apply(model, p))
                swing = max(swing, difference(turn, angle))
                stretch = max(stretch, abs(length - alt))
        rows.append(
            [
                source,
                roof,
                run,
                frame,
                *marks[:4],
                radius,
                pixels,
                image_turn,
                *q.flat,
                length,
                turn,
                (90 - turn) % 180,
                delta,
                doubt(length, delta),
                stretch,
                swing,
                omit,
                grade,
                "weak",
                reason,
                "checked",
                unresolved(doubt(length, delta)),
            ]
        )
    assert len({tuple(r[:3]) for r in rows}) == len(rows)
    with Path(__file__).with_suffix(".csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            "root roof segment reference x1 y1 x2 y2 pick_px span_px image_ccw_deg E1 N1 E2 N2 trial_m turn_ccw_E_deg axis_cw_N_deg pick_m pick_deg fit_change_m fit_change_deg excluded grade confidence reason state at_0.5_deg".split()
        )
        for r in rows:
            out.writerow([f"{v:.3f}" if isinstance(v, float) else v for v in r])
    for source in ["W", "A"]:
        subset = [r for r in rows if r[0] == source]
        print(
            source,
            len(subset),
            "min pick degrees",
            min(r[19] for r in subset),
            "max fit shift",
            max(r[21] for r in subset),
        )


if __name__ == "__main__":
    main()
