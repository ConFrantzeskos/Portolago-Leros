"""Check all the concrete between A1's gates and the kerb, including
the pieces between the two straight approaches. From the repository root,
pass the folder written by drape_29.py build and read. No Blender import.
"""
from pathlib import Path
import sys

import numpy as np
import shapely as geom

sys.path.insert(0, str(Path("pipeline/vision").resolve()))
import canon


def check(home):
    # Nominal 0.4 mm pour joints. Close up to 6 mm to count only real
    # holes. Coordinates are those of the built triangles, in metres.
    xy = np.load(home / "footpath.npy", mmap_mode="r")
    local = [(-8, -7), (0, -7), (0, 0), (-8, 0)]
    window = geom.Polygon(canon.on_grid("villa-01", local))
    x, y, X, Y = window.bounds
    use = ((xy.max(axis=1) >= (x, y)) & (xy.min(axis=1) <= (X, Y))).all(axis=1)
    surface = geom.union_all(geom.polygons(xy[use]), grid_size=0.0001)
    covered = surface.buffer(0.003).buffer(-0.003)
    gaps = []
    for part in geom.get_parts(covered.intersection(window)):
        if part.geom_type == "Polygon":
            for hole in part.interiors:
                p = geom.Polygon(hole)
                if p.area > 0.001:
                    gaps.append(p)
    for gap in gaps:
        print("pocket", round(gap.area, 3), "m2, near", *np.round(gap.centroid.coords[0], 3))
    print("pockets", len(gaps), "area", round(sum(g.area for g in gaps), 4))
    # Check the interior as well. A hole connected to the edge of the
    # window is no longer a ring. These bands are inside the kerb and fence.
    test = geom.Polygon(canon.on_grid("villa-01", [
        (-7.45, -5.9), (-1.0, -5.9), (-1.0, -3.5), (-1.55, -2.8),
        (-2.80, -1.5), (-3.4, -1), (-7.45, -1)]))
    missing = test.difference(covered).area
    print("inside", round(test.area, 4), "m2, uncovered", round(missing, 5))
    assert surface.area and not gaps and missing <= 0.001


if __name__ == "__main__":
    check(Path(sys.argv[1]))
