"""Blind sheet observations. Stdlib only. Writes the regenerated survey to stdout."""

import csv
import math
import sys


def read(x0, y0, x1, y1, pick):
    """Unoriented axis from page right, y up, and worst rotation of two endpoint discs."""
    dx, dy = x1 - x0, y0 - y1
    span = math.hypot(dx, dy)
    if not all(map(math.isfinite, (dx, dy, pick))) or pick <= 0 or span <= 2 * pick:
        raise ValueError("No defensible line")
    turn = math.degrees(math.atan2(dy, dx)) % 180
    return span, turn, math.degrees(math.asin(2 * pick / span))


def bearing(turn, north):
    return None if north is None else (north - turn) % 180


def distance(span, pick, rule):
    if rule is None:
        return None, None
    pixels, metres, err = rule
    if pixels <= err or err < 0 or metres <= 0:
        raise ValueError("Unusable ruler")
    value = span * metres / pixels
    high = (span + 2 * pick) * metres / (pixels - err)
    return value, high - value


def test():
    def require(valid):
        if not valid:
            raise RuntimeError("Planted check failed")

    d, t, u = read(0, 4, 3, 0, 1.25)
    require(d == 5 and abs(t - 53.130102354) < 1e-8 and abs(u - 30) < 1e-8)
    require(abs(read(3, 0, 0, 4, 1.25)[1] - t) < 1e-8)
    require(read(0, 0, 4, 4, 1)[1] == 135)
    require(read(0, 0, 0, 8, 1)[1] == 90)
    require(transfer(90, 15, 30) == 75 and transfer(10, 15, 30) == 175)
    require(bearing(135, 80) == 125 and bearing(90, 90) == 0)
    require(bearing(45, None) is None and distance(100, 1, None) == (None, None))
    require(distance(100, 1, (20, 5, 3)) == (25, 5))
    require(read(0, 0, 200, 0, 1)[2] > 0.5)
    for f, args in [
        (read, (0, 0, 0, 0, 1)),
        (read, (0, 0, 4, 0, 2)),
        (read, (0, 0, math.nan, 4, 1)),
        (distance, (10, 1, (3, 5, 3))),
    ]:
        try:
            f(*args)
        except ValueError:
            continue
        raise RuntimeError("Bad measurement admitted")


# Root families. Every row in an edition inherits its sheet, never a second vote.
# Key / family / bibliographic locator / raster width and height / ruler if available.
SHEETS = {
    "P": ("Rhodes PR", "MP p264 Jan 1934", 2052, 1532, None),
    "N": ("Rhodes naval base", "MP p231 after 1934", 990, 1268, None),
    "M": ("GAK market", "R 21 fig2", 1190, 781, (645, 36.90, 5)),
    "H": ("GAK municipal", "R 36 fig33", 1200, 780, None),
    "S": ("GAK school", "R 33 fig24", 1190, 778, (889, 62.75, 6)),
    "C": ("GAK church", "R 39 fig40", 1197, 779, None),
    "V": ("INCIS officers", "MP p234 sh28", 1762, 1068, None),
    "W": ("GAK workers", "R 42 fig46", 957, 636, None),
    "A": ("INCIS officers", "R 44 fig52", 1160, 837, (442, 26.40, 6)),
    "A1": ("INCIS officers", "R 44 fig53", 1112, 814, (359, 11.70, 6)),
    "B": ("INCIS officers", "R 45 fig55", 806, 578, (457, 34, 5)),
    "Y": ("GAK workers", "R 42 fig48", 1200, 960, (414, 19.50, 6)),
    "T2": ("GAK petty officers", "R 46 fig58", 1200, 875, (466, 17, 6)),
    "T3": ("GAK petty officers", "R 46 fig59", 1088, 794, (492, 17, 6)),
    "T4": ("GAK petty officers", "R 46 fig60", 1200, 862, (566, 20.80, 6)),
}

# Sheet, object, endpoint pair x y x y, per-end radial allowance (px), edge.
# Left, right, top and bottom always describe the reproduced page.
PICKS = """
P hotel 1229 1092 1240 1153 2.5 left end block outer
P hotel 1240 1153 1318 1139 2.5 cross range square side
P hotel 1275 1109 1350 1100 2.5 cross range court side
P cinema 1318 1139 1331 1194 2.5 hall square side before drum
P cinema 1346 1068 1377 1185 2.5 hall street side before drum
P municipal 1102 1112 1183 1096 2.5 rear range street side
P municipal 1108 1134 1173 1122 2.5 rear range court side
P municipal 1196 1105 1206 1150 2.5 square return before bend
P municipal 1164 1165 1198 1158 2.5 short return to square
P municipal 1114 1151 1131 1216 2.5 lower stem left
P municipal 1164 1165 1170 1200 2.5 lower stem right
P municipal 1132 1215 1168 1209 2.5 seaward end
P market 1242 997 1321 981 2 upper edge
P market 1321 981 1337 1046 2 right edge
P market 1280 1055 1337 1046 2 lower edge
P market 1242 997 1253 1039 2 left upper
P Querini_inland 1373 1072 1389 1136 2 left return
P Querini_inland 1373 1072 1570 1054 2 upper range before corner
P Querini_inland 1553 1132 1560 1090 2 right return inner
P Querini_inland 1580 1138 1592 1091 2 right return outer
P Querini_inland 1417 1130 1451 1125 2 arc chord left
P Querini_inland 1451 1125 1486 1124 2 arc chord middle left
P Querini_inland 1486 1124 1521 1126 2 arc chord middle right
P Querini_inland 1521 1126 1553 1132 2 arc chord right
P Querini_seaward 1395 1160 1439 1150 2 arc chord left
P Querini_seaward 1439 1150 1486 1148 2 arc chord middle left
P Querini_seaward 1486 1148 1535 1152 2 arc chord middle right
P Querini_seaward 1535 1152 1574 1163 2 arc chord right
P Querini_seaward 1395 1160 1403 1197 2 left return
P Querini_seaward 1574 1163 1561 1215 2 right return
P Querini_seaward 1433 1218 1518 1237 2 long seaward run
P school 1728 1298 1748 1218 2.5 long classroom wing
P school 1748 1305 1760 1250 2.5 classroom wing inner
P school 1708 1298 1789 1310 3 cross range to round end
P church 1527 825 1548 857 3 nave candidate
P church 1548 797 1576 791 3 annex candidate
P Regina_group 675 472 812 414 2 upper range
P Regina_group 750 653 886 600 2 lower range
P Regina_group 631 534 687 671 2 left range
P Regina_group 930 414 972 554 2 right range
P Regina_group 550 618 566 670 2 left outbuilding
P Regina_group 559 522 601 504 2 upper left outbuilding
P Regina_group 636 712 679 696 2 lower left outbuilding
P Regina_group 922 599 980 578 2 lower right outbuilding
P eastern_housing 1740 557 1734 595 2.5 outside row first
P eastern_housing 1733 615 1723 659 2.5 outside row second
P eastern_housing 1717 681 1709 716 2.5 outside row third
P eastern_housing 1701 782 1713 816 2.5 outside row fourth
P eastern_housing 1641 549 1662 585 2.5 inside row first
P eastern_housing 1655 696 1649 727 2.5 inside row second
P western_housing 706 1156 748 1139 2 upper left
P western_housing 777 1128 820 1110 2 upper right
P western_housing 685 1217 707 1254 2 left
P western_housing 736 1282 767 1317 2 lower left
P western_housing 827 1323 871 1311 2 lower right
N hospital 398 196 478 151 3 top court range
N hospital 398 196 452 288 3 left court range
N hospital 479 151 533 238 3 right court range
N hospital 451 289 534 239 3 lower court range
N base 575 608 588 736 3 left long block
N base 646 727 744 716 3 seafront block
N base 547 547 617 534 3 upper block left
N base 645 563 717 551 3 upper block right
N base 809 648 845 704 3 right oblique block
N base 469 494 498 542 3 oblique block by bend
N base 513 118 547 96 3 hospital outbuilding
N base 435 395 500 356 3 below hospital
N base 759 580 767 630 3 right short block
"""
PICKS += """
S school 164 536 679 539 3 long classroom outer
S school 251 421 637 426 3 classroom corridor
S school 664 112 664 354 3 transverse range left
S school 749 114 749 350 3 transverse range right
S school 754 114 905 116 3 curved wing upper tangent run
S school 754 350 905 349 3 curved wing lower tangent run
S school 880 391 878 562 3 stair face
C church 203 338 215 642 4 nave left
C church 504 335 512 637 4 nave right
C church 234 307 472 305 4 nave head
C church 477 253 644 251 4 link top
C church 701 94 1045 235 4 canonica main
C church 816 429 905 196 5 canonica round return side
C church 1045 235 961 439 4 canonica outside return
M market 158 135 527 135 3 upper left
M market 599 134 760 134 3 upper right
M market 799 171 817 364 3 right upper
M market 822 425 839 633 3 right lower
M market 599 657 798 672 3 lower right
M market 159 654 328 665 3 lower left
M market 139 474 159 654 3 projecting return
M market 159 136 180 365 3 left upper
H municipal 287 281 662 282 5 upper outer trace
H municipal 669 282 666 430 5 upper right trace
H municipal 296 515 300 704 5 lower left trace
H municipal 706 560 707 740 5 lower right trace
H municipal 331 744 711 740 5 lower outer trace
V villa_A1 217 312 217 422 3 upright
V villa_A1 217 422 322 422 3 cross arm
V villa_B 512 522 666 522 3 central run
V villa_B 435 418 512 418 3 left pavilion
V villa_B 665 417 743 417 3 right pavilion
V villa_B1 1038 427 1202 427 3 upper run
V villa_B1 987 501 1034 501 3 left shoulder
V villa_B1 1208 501 1253 501 3 right shoulder
V villa_A 633 843 633 947 3 upright
V villa_A 515 844 633 843 3 cross arm
W worker_A 396 318 456 299 2 upper left
W worker_1 490 288 549 269 2 upper right
W worker_2 386 350 421 414 2 left
W worker_2 438 451 499 499 2 lower left
W worker_A 532 514 601 504 2 lower right
A villa_A 269 227 269 413 4 upright
A villa_A 269 325 476 325 4 cross arm
A1 villa_A1 540 111 543 468 4 upright
A1 villa_A1 544 468 899 465 4 cross arm outline
B villa_B 41 275 171 274 3 left pavilion
Y worker_A 190 896 598 897 4 long front
T2 petty_1.2 396 476 849 479 5 long front
T3 petty_1.3 429 705 789 709 5 central run
T4 petty_3 191 139 749 140 4 rear
"""

# North on the street-width sketch (R PDF 15 fig 4) is a separate datum.
# One long baseline fixes rotation. Other landmarks only challenge that transfer.
ORIGIN = ((1007, 326), (422, 78))
CHECKS = [
    ((1727, 1177), (804, 376)),
    ((1280, 1021), (602, 369)),
    ((1602, 941), (733, 317)),
    ((790, 1353), (438, 544)),
]


def transfer(north, target, source):
    return (north + target - source) % 180


def norths():
    _, n, err = read(898, 253, 902, 27, 3)
    transfers = []
    for p, r in CHECKS:
        _, a, da = read(*ORIGIN[0], *p, 12)
        _, b, db = read(*ORIGIN[1], *r, 7)
        transfers.append((transfer(n, a, b), err + da + db))
    main = transfers[0][0]
    dev = max(abs(t - main) + e for t, e in transfers)
    _, nb, eb = read(655, 1056, 656, 930, 3)
    return {"P": (main, dev, "street sketch transfer"), "N": (nb, eb, "base symbol")}


def fmt(value):
    return "" if value is None else f"{value:.2f}"


def main():
    test()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        "sheet root source object edge x0 y0 x1 y1 pick_px span_px span_m span_doubt_m turn_ccw_deg turn_doubt_deg north_basis north_turn_deg north_doubt_deg provisional_axis_cw_deg provisional_doubt_deg grid_bearing_deg grade state confidence blind".split()
    )
    refs = norths()
    seen = set()
    for line in PICKS.strip().splitlines():
        if not line:
            continue
        key, name, *rest = line.split()
        root, source, width, height, rule = SHEETS[key]
        x, y, X, Y, r = map(float, rest[:5])
        edge = " ".join(rest[5:])
        if not (
            0 <= min(x, X) <= max(x, X) < width and 0 <= min(y, Y) <= max(y, Y) < height
        ):
            raise ValueError(line)
        if (key, name, edge) in seen:
            raise ValueError("Duplicate observation")
        seen.add((key, name, edge))
        span, turn, du = read(x, y, X, Y, r)
        length, dl = distance(span, r, rule)
        north, dn, basis = refs.get(key, (None, None, "unknown"))
        writer.writerow(
            [
                key,
                root,
                source,
                name,
                edge,
                *rest[:5],
                fmt(span),
                fmt(length),
                fmt(dl),
                fmt(turn),
                fmt(du),
                basis,
                fmt(north),
                fmt(dn),
                fmt(bearing(turn, north)),
                fmt(du + dn if dn else None),
                "",
                "C",
                "found",
                "weak",
                "no" if name == "market" else "yes",
            ]
        )


if __name__ == "__main__":
    main()
