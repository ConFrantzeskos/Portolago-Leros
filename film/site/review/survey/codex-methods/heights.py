"""Trial only. Measure surface samples near both I.N.C.I.S. housing groups.
Run python3.12 heights.py [path/to/data/island] [path/to/pipeline/atlas/grid.py].
Read the source identifications and limits in heights.md. No source pictures generated.
"""

import io
import json
import math
from pathlib import Path
import runpy
import sys
import numpy as np
from PIL import Image, TiffImagePlugin
from shapely.geometry import Polygon


def data_at(name):
    return json.loads((root / name).read_text())["features"]


def surface(fp):
    with Image.open(fp) as raster:
        tags = raster.tag_v2
        keys = tags[34735]
        keymap = {keys[i]: keys[i + 3] for i in range(4, len(keys), 4)}
        if keymap.get(1025) != 2 or keymap.get(2048) != 4326:
            raise ValueError("Expected WGS84 RasterPixelIsPoint")
        dx, dy, _ = tags[33550]
        c0, r0, _, lon0, lat0, _ = tags[33922]
        heights = np.array(raster, dtype=float)

        def position(r, c):
            return lon0 + (c - c0) * dx, lat0 - (r - r0) * dy

        return heights, position


def tests():
    # Central meridian at equator has an analytic value. At 37 degrees compare
    # independent quadrature of the WGS84 meridional radius of curvature.
    orig = np.array([484248.950103, 4113389.371344])

    def check_grid(lon, lat, pair):
        error = np.linalg.norm(np.array(utm(lon, lat)) + orig - pair)
        if error >= 0.001:
            raise ValueError(f"Projection control failed by {error:.6g} m")

    check_grid(27, 0, [500000, 0])
    steps = 100000
    arc = math.radians(37)
    phi = (np.arange(steps) + 0.5) * arc / steps
    e2 = 1 - (6356752.314245 / 6378137) ** 2
    dist = (
        0.9996 * arc * np.mean(6378137 * (1 - e2) / (1 - e2 * np.sin(phi) ** 2) ** 1.5)
    )
    check_grid(27, 37, [500000, dist])
    # A known 2 x 3 Float32 GeoTIFF checks point registration, including signs,
    # x/y order, row/column and absence of a half-cell offset.
    t = TiffImagePlugin.ImageFileDirectory_v2()
    t[317] = 3  # floating point prediction, as in leros-dsm.tif
    t[34735] = (1, 1, 0, 2, 1025, 0, 1, 2, 2048, 0, 1, 4326)
    t[33550] = (0.1, 0.2, 0.0)
    t[33922] = (0.0, 0.0, 0.0, 26.0, 38.0, 0.0)
    f = io.BytesIO()
    Image.fromarray(np.array([[0.5, 1.5, 2.5], [3.5, 4.5, 5.5]], np.float32)).save(
        f, format="TIFF", tiffinfo=t, compression="tiff_adobe_deflate"
    )
    f.seek(0)
    with Image.open(f) as test_image:
        if test_image.tag_v2.get(317) != 3:
            raise ValueError("GeoTIFF test fixture lacks predictor 3")
    f.seek(0)
    arr, geo = surface(f)
    if geo(1, 2) != (26.2, 37.8) or arr[1, 2] != 5.5 or geo(0, 0) != (26.0, 38.0):
        raise ValueError("Point GeoTIFF control failed")
    p = np.array([0, 2, 2 - 1j, -1j], complex)
    g = np.array([10 + 1j, 10 + 5j, 12 + 5j, 12 + 1j])
    pair = fit(p, g)
    if abs(apply_fit(pair, 1, 0.5) - (11 + 3j)) > 1e-10:
        raise ValueError("Image-to-map control failed")
    grid = np.array([[10 + 20j, 12 + 20j, 14 + 20j], [10 + 17j, 12 + 17j, 14 + 17j]])
    if pick(14.25 + 17j, grid, arr) != (1, 2, 5.5, 0.25):
        raise ValueError("Nearest-node control failed")
    print(
        "Controls passed: equator, meridian, point GeoTIFF, similarity and nearest node"
    )


def buildings():
    for f in data_at("microsoft/footprints.geojson"):
        points = f["geometry"]["coordinates"][0]
        yield f["properties"]["source_line"], Polygon([utm(*p) for p in points])


# x,y are observations in the source images (top left, x right,
# y down). Approximate bounding centre of each ground-plan polygon. Microsoft
# source_line values identify the corresponding candidate roof detections.
# B spans two detections. No levels enter these fits.
OFF = [
    (129, 301, (23755,)),
    (379, 338, (38569, 41793)),
    (732, 342, (31730,)),
    (396, 582, (31265,)),
]
PET = [
    (202, 254, (14498,)),
    (332, 250, (16678,)),
    (460, 246, (4933,)),
    (662, 208, (28176,)),
    (175, 460, (28174,)),
    (531, 413, (14974,)),
]

# Spot centres. "edge" = marked street margin, "lot" = exterior to a house.
# No end-point or floor numbers already present in land.md were used.
# Sheet 29 allows whole-metre brackets only in this copy. No inferred decimals.
SPOTS_OFF = [
    ("edge", 246, 412, 4.10),
    ("edge", 231, 480, 4.14),
    ("edge", 528, 211, 3.29),
    ("edge", 582, 209, 3.30),
    ("edge", 732, 413, 2.69),
    ("edge", 908, 214, 2.48),
    ("lot", 246, 215, 3.39),
    ("lot", 326, 278, 2.64),
    ("lot", 442, 278, 2.37),
    ("lot", 507, 221, 2.57),
    ("lot", 268, 364, 2.76),
    ("lot", 321, 389, 4.00),
    ("lot", 435, 390, 3.60),
    ("lot", 481, 373, 2.60),
    ("lot", 601, 221, 2.27),
    ("lot", 669, 297, 1.96),
    ("lot", 806, 306, 1.47),
    ("lot", 608, 364, 2.69),
    ("lot", 300, 505, 3.70),
    ("lot", 479, 516, 3.30),
    ("lot", 373, 615, 2.47),
    ("lot", 242, 699, 2.94),
    ("lot", 483, 713, 2.27),
]
SPOTS_PET = [
    ("edge", 139, 305, 5),
    ("edge", 264, 306, 4),
    ("edge", 403, 304, 4),
    ("edge", 558, 298, 4),
    ("lot", 110, 119, 4),
    ("lot", 254, 127, 3),
    ("lot", 393, 138, 3),
    ("lot", 441, 375, 4),
    ("lot", 495, 498, 4),
    ("lot", 579, 374, 3),
    ("lot", 607, 446, 3),
]
# Centreline intersections as an external horizontal test. Each target is
# identified by OSM way ID and zero-based vertex in roads.geojson.
OSM_OFF = [(541, 448, 569134401, 2), (927, 449, 569134401, 3)]
OSM_PET = [(594, 328, 569134451, 9)]


def fit(p, g):
    # Geographic E+iN = a*(x-iy) + b, a planar similarity.
    a, b = np.linalg.lstsq(np.c_[p, np.ones_like(p)], g, rcond=None)[0]
    return a, b


def apply_fit(pair, x, y):
    a, b = pair
    return a * complex(x, -y) + b


def pick(z, grid, h):
    distance = np.abs(grid - z)
    i, j = np.unravel_index(distance.argmin(), distance.shape)
    return i, j, h[i, j], distance[i, j]


def registered(ctrl, checks, footprints, roads):
    from shapely.ops import unary_union

    p = np.array([complex(x, -y) for x, y, _ in ctrl])
    g = np.array(
        [
            complex(*unary_union([footprints[k] for k in ids]).centroid.coords[0])
            for _, _, ids in ctrl
        ]
    )
    a, b = fit(p, g)
    loo = []
    for i in range(len(g)):
        aa, bb = fit(np.delete(p, i), np.delete(g, i))
        loo.append(abs(aa * p[i] + bb - g[i]))
    errors = []
    for x, y, way, idx in checks:
        lon, lat = roads[way][idx]
        errors.append(abs(apply_fit((a, b), x, y) - complex(*utm(lon, lat))))
    print(
        f"scale {abs(a):.4f} m/px, fit rms {np.mean(abs(a * p + b - g) ** 2) ** 0.5:.2f} m, "
        f"omission errors {np.round(loo, 2)} m, road differences {np.round(errors, 2)} m"
    )
    if max(loo + errors) > 12:
        raise ValueError("Registration error exceeds about half the finer DSM spacing")
    return (a, b), math.ceil(max(loo + errors))


def check_samples(name, ctrl, checks, spots, footprints, roads, h, grid, r0, c0):
    print(name)
    pair, d = registered(ctrl, checks, footprints, roads)
    records = []
    print(
        f"kind pixel gridEN row,col distance DSM paper DSM-paper x/y test (+/-{d}m) DSM-paper"
    )
    check_pair = []
    for kind, x, y, z in spots:
        pt = apply_fit(pair, x, y)
        r, c, v, dist = pick(pt, grid, h)
        vals = [
            pick(pt + complex(i * d, j * d), grid, h)[2]
            for i in (-1, 0, 1)
            for j in (-1, 0, 1)
        ]
        if min(r, c, grid.shape[0] - 1 - r, grid.shape[1] - 1 - c) < 2:
            raise ValueError("Sample too close to search boundary")
        width = 1 if type(z) is int else 0
        label = f"+{z}.xx" if width else f"+{z:.2f}"
        delta = f"[{v - z - width:.2f},{v - z:.2f}]" if width else f"{v - z:.2f}"
        print(
            f"{kind:4} {x},{y} {pt.real:.0f},{pt.imag:.0f} "
            f"{r + r0},{c + c0} {dist:4.1f} {v:.2f} {label} {delta} "
            f"[{min(vals) - z - width:.2f},{max(vals) - z:.2f}]"
        )
        if name == "Officers" and (x, y) in ((435, 390), (481, 373)):
            check_pair.append((z, pt, vals))
        records.append(
            (
                kind,
                (r, c),
                v - z - width,
                v - z,
                min(vals) - z - width,
                max(vals) - z,
                dist,
            )
        )
    if check_pair:
        (z1, p1, vals1), (z2, p2, vals2) = check_pair
        print(
            f"Two B exterior marks {abs(p1 - p2):.1f} m apart, paper difference {z1 - z2:.2f} m, "
            f"paired DSM differences {np.round(np.subtract(vals1, vals2), 2)} m"
        )
    for key in ("edge", "lot", "all"):
        group = [a for a in records if key in (a[0], "all")]
        print(
            f"{key}: {len(group)} marks, {len(set(a[1] for a in group))} distinct nodes, "
            f"raw range {min(a[2] for a in group):.2f} to {max(a[3] for a in group):.2f} m, "
            f"perturbed {min(a[4] for a in group):.2f} to {max(a[5] for a in group):.2f} m, "
            f"max node distance {max(a[6] for a in group):.1f} m"
        )


def main():
    tests()
    h, geo = surface(root / "copernicus/leros-dsm.tif")
    if (
        h.shape != (540, 540)
        or geo(0, 0) != (26.75, 37.22)
        or not np.allclose(
            geo(539, 539), (26.75 + 539 / 3600, 37.22 - 539 / 3600), atol=1e-9, rtol=0
        )
    ):
        raise ValueError("Unexpected island crop")
    r0, c0 = 260, 320
    grid = np.array(
        [[complex(*utm(*geo(r, c))) for c in range(c0, 421)] for r in range(r0, 361)]
    )
    h = h[r0:361, c0:421]
    print(
        f"DSM nominal steps {abs(grid[50, 51] - grid[50, 50]):.2f} and {abs(grid[51, 50] - grid[50, 50]):.2f} m"
    )
    footprints = dict(buildings())
    roads = {
        f["properties"]["osm_way"]: f["geometry"]["coordinates"]
        for f in data_at("osm/roads.geojson")
    }
    for case in [
        ("Officers", OFF, OSM_OFF, SPOTS_OFF),
        ("Petty officers", PET, OSM_PET, SPOTS_PET),
    ]:
        check_samples(*case, footprints, roads, h, grid, r0, c0)


if __name__ == "__main__":
    # Locate this checkout whether this file is run from work/ or a delivery folder.
    top = next(
        (p for p in Path(__file__).resolve().parents if (p / "data/island").is_dir()),
        Path.cwd(),
    )
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else top / "data/island"
    grid_module = (
        Path(sys.argv[2]) if len(sys.argv) > 2 else top / "pipeline/atlas/grid.py"
    )
    utm = runpy.run_path(str(grid_module))["utm"]
    main()
