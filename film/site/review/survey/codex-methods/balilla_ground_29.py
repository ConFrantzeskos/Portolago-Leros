"""Balilla, before moving a wall. Run in the project Python from the root.
    balilla_ground_29.py > balilla-ground-29.csv
These are points on the earlier design. The site level is its zero.
The paved model is a prediction, including where the point is under a building.
"""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import canon


# Current model, wall faces in the local frame of unbuilt.balilla().
# The level at an upper opening is not a ground door.
stations = [
    ("round room north extreme", -5.15, -0.90, None),
    ("round room west tangent", -2.55, -3.50, None),
    ("round room east tangent", -2.55, 1.70, None),
    ("terrace opening above", -1.45, 1.70, 4.25),
    ("arcade north", -0.50, -3.50, None),
    ("first bay", -0.50 + 8.6/6, -3.50, 0.85),
    ("second bay", 3.80, -3.50, 0.85),
    ("third bay", -0.50 + 8.6*5/6, -3.50, 0.85),
    ("arcade south", 8.10, -3.50, None),
    ("side stair above", 8.10, -2.46, 0.85),
    ("side stair foot", 9.50, -2.46, 0.0),
    ("hall NW", 3.10, -1.40, None),
    ("hall behind bay 2", 4.15, -1.40, 0.85),
    ("hall behind bay 3", -0.50 + 8.6*5/6, -1.40, 0.85),
    ("hall SW", 20.35, -1.40, None),
    ("hall SE", 20.35, 7.55, None),
    ("hall rear opening above", 5.25, 7.55, 4.25),
    ("hall NE", 3.10, 7.55, None),
    ("wing SE", 20.35, 13.25, None),
    ("wing rear stair foot", 18.30, 13.775, 0.0),
    ("wing rear door", 15.05, 13.25, 1.50),
    ("wing NE", 9, 13.25, None),
    ("wing NW", 9, 7.55, None),
    ("canopy NE", -2.40, 13.25, None),
    ("canopy NW", -2.40, 1.70, None),
    ("door under canopy", 1.751, 7.55, 0.90),
    ("room to first bay", -0.50, -0.79, 0.85),
    ("first bay to portico", -0.50 + 8.6/3, -2.25, 0.85),
]


def main():
    site = "balilla"
    level = canon.place(site)["level"]
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("feature x y E N street site_zero zero_minus_street sill_or_floor floor_minus_street".split())
    for point, x, y, dz in stations:
        (e, n), = canon.on_grid(site, [(x, y)])
        (u, v), = canon.on_sheet(site, [(e, n)])
        assert max(abs(x-u), abs(y-v)) < 1e-8
        z = float(canon.pavement(e, n))
        assert 0 < z < 5
        row = [x, y, e, n, z, level, level-z]
        threshold = [None, None] if dz is None else [round(level+dz, 5), round(level+dz-z, 5)]
        w.writerow([point, *[round(v, 5) for v in row], *threshold])


if __name__ == "__main__":
    main()
