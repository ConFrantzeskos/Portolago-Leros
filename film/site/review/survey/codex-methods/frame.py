"""Blind layer 0 cross-check. Run with python3.12, NumPy and the original grid.py.
Input observations are pixel-edge coordinates measured on two separate z18 views.
No model numbers, imagery files, external services or map registrations required.
"""

import csv
import json
import sys
from math import atan, degrees, pi, sinh
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
HERE = ROOT / "work/ground-test/observations"
HERE.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "pipeline/atlas"))
from grid import utm  # noqa: E402

# z18 slippy tiles. Columns run east, rows south. Coordinates are from the outer
# upper-left corner of the stated tile. Every additional tile adds 256 pixels.
TILES = {
    "W": (150621, 101915),
    "C": (150623, 101913),
    "L": (150627, 101915),
    "E": (150627, 101916),
}
NAMES = ("OSM", "GE01", "WV03")
CAPTURES = (
    "OSM contributors (ODbL) leros.geojson ring 0",
    "Esri World Imagery z18 GE01 Vantor 2024-08-10",
    "Esri Wayback 12457 z18 WV03 Maxar 2021-07-02",
)
HEADER = ("layer", "object", "point", "east", "north", "up", "source", "may be out by")
EXCLUDED = {
    784: "changing cover",
    791: "rounded bend",
    793: "rounded bend",
    819: "hull occlusion",
    910: "lifting gear",
    924: "gear and vessels",
}
# OSM ring 0 vertex (zero based), descriptor | panel, GE01 x y, WV03 x y,
# approximate hand-pick uncertainty per image in pixels.
PICKS = """\
779 West quay SW corner|W 496 779 495 780 2
780 West quay SE corner|W 512 788 512 790 2
782 West quay NE corner|W 600 646 599 652 2
784 West quay inner notch N|W 532 629 525 632 3
791 West basin inner knuckle|W 274 272 273 278 4
793 West basin east knuckle|W 389 179 387 182 4
807 Town pier W root|C 729 383 729 385 2
808 Town pier SW tip|C 731 450 731 453 2
809 Town pier SE tip|C 740 450 739 453 2
810 Town pier E root|C 738 383 737 385 2
819 East landing W end|L 83 262 83 262 3
820 East landing E end|L 139 270 139 269 3
904 Lift recess outer corner|E 670 97 669 97 2
905 Lift recess east shoulder|E 677 144 677 143 2
906 Lift recess inner shoulder|E 672 144 672 144 2
910 Lift recess west shoulder|E 661 147 660 147 3
912 Lift bay NE corner|E 617 109 617 107 2
913 Lift bay NW corner|E 609 111 607 109 3
922 Yard main elbow|E 427 563 427 561 2
923 Yard west elbow|E 371 548 371 547 3
924 Yard spur west tip|E 363 579 363 577 3
962 Outer quay south elbow|E 434 716 434 716 2
"""


def ground(panel, x, y):
    col, row = TILES[panel]
    lon = (col + x / 256) * 360 / 2**18 - 180
    lat = degrees(atan(sinh(pi * (1 - 2 * (row + y / 256) / 2**18))))
    return utm(lon, lat)


def fit(a, b, kind):
    """Return the local origin, translation there, and EN column-vector matrix."""
    origin = a.mean(0)
    shift = (b - a).mean(0)
    x, y = a - origin, b - origin - shift
    if kind == "shift":
        matrix = np.eye(2)
    elif kind == "similarity":
        u = (x * y).sum() / (x * x).sum()
        v = (x[:, 0] @ y[:, 1] - x[:, 1] @ y[:, 0]) / (x * x).sum()
        matrix = np.array([[u, -v], [v, u]])
    elif kind == "affine":
        matrix, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
        assert rank == 2
        matrix = matrix.T
    else:
        raise ValueError(kind)
    return origin, shift, matrix


def residual(a, b, solution):
    origin, shift, matrix = solution
    return b - ((a - origin) @ matrix.T + origin + shift)


def rms(deltas):
    return np.sqrt(np.square(deltas).sum(1).mean())


def check(a, b, sectors, kind):
    origin, shift, matrix = solution = fit(a, b, kind)
    held = np.empty_like(a)
    for sector in sorted(set(sectors)):
        v = sectors == sector
        held[v] = residual(a[v], b[v], fit(a[~v], b[~v], kind))
    # Polar decomposition. Positive angles turn east towards north.
    theta = degrees(
        np.arctan2(matrix[1, 0] - matrix[0, 1], matrix[0, 0] + matrix[1, 1])
    )
    stretch = (np.linalg.svd(matrix, compute_uv=False) - 1) * 100
    print(
        f"  {kind:10} turn {theta:+.4f} deg, stretch {stretch[0]:+.3f}% / "
        f"{stretch[1]:+.3f}%, RMS {rms(residual(a, b, solution)):.3f} m, "
        f"sector held out {rms(held):.3f} m"
    )


def compare(points, sectors):
    for i, j in ((0, 1), (0, 2), (1, 2)):
        a, b = points[:, i], points[:, j]
        delta = b - a
        print(f"{NAMES[j]} minus {NAMES[i]} ({len(a)} pairs), centre {a.mean(0)}")
        print(
            f"  shift EN {delta.mean(0)} m, raw RMS {rms(delta):.3f} m, "
            f"max {np.linalg.norm(delta, axis=1).max():.3f} m"
        )
        for kind in ("shift", "similarity", "affine"):
            check(a, b, sectors, kind)


def main():
    path = ROOT / "data/island/osm/leros.geojson"
    coast = json.loads(path.read_text())["features"][0]["geometry"]["coordinates"][0]
    rows, sectors, points = [], [], []
    for line in PICKS.splitlines():
        name, values = line.split("|")
        idx, title = name.split(" ", 1)
        idx = int(idx)
        panel, *q = values.split()
        x, y, a, b, err = map(int, q)
        xyz = np.array([utm(*coast[idx]), ground(panel, x, y), ground(panel, a, b)])
        assert np.linalg.norm(xyz - xyz[0], axis=1).max() < 12, (idx, xyz)
        if idx in EXCLUDED:
            continue
        points.append(xyz)
        sectors.append(panel)
        for source, pos, xy in zip(CAPTURES, xyz, [None, (x, y), (a, b)]):
            if xy is None:
                description = f"{source} vertex {idx}"
                error = "absolute unknown (OSM shoreline)"
            else:
                col, row = TILES[panel]
                description = f"{source} tile origin {col}/{row} pixel {xy[0]}/{xy[1]}"
                error = f"5 m source accuracy, ~{err * 0.476:.1f} m pick"
            rows.append(
                (
                    0,
                    "modern frame / " + title,
                    "F" + str(idx),
                    f"{pos[0]:.2f}",
                    f"{pos[1]:.2f}",
                    "",
                    description,
                    error,
                )
            )
    assert len(set(r[2] for r in rows)) == len(points)
    with (HERE / "frame.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(rows)
    np.set_printoptions(precision=3)
    compare(np.array(points), np.array(sectors))


if __name__ == "__main__":
    main()
