"""Recheck the long quay from local source images. Run with Python 3.12, NumPy and OpenCV.

Supply the unchanged GE01 export described in codex-methods/water.md and three
Wayback 12457 tiles from codex-2021.md. No images are fetched, saved or published.
The output compares a visible light-to-dark margin. It cannot identify the coping,
face, waterline or 1938 alignment. Station labels are approximate. Positive is
seaward, in the direction of the right normal of the 2024 W2 endpoint chord.
"""

import argparse
import csv
from hashlib import sha256
from math import atan, degrees, pi, sinh
from pathlib import Path
import sys

import cv2
import numpy as np

ROOT = next(
    p
    for p in Path(__file__).resolve().parents
    if (p / "pipeline/atlas/grid.py").is_file()
)
sys.path.insert(0, str(ROOT / "pipeline/atlas"))
from grid import utm  # noqa: E402

SHIFT = np.array([0.36, 1.84])  # add to WV03 easting and northing, no local fit
W21 = {
    "18-101915-150622.jpg": "61bf800c3dbdf1facc0af8883fcc4d1e1ca7710b4a57c13818521ebdd3b56ca7",
    "18-101915-150623.jpg": "1eef2ff77ab5a772c2db0cd6d53c62bed4c53a6f2b758a8c95390b35ff4d7312",
    "18-101915-150624.jpg": "1b59b75844b5248e838957f7ab47a97e58ae2c4ff6eeec424da15cba2c63f418",
}
A24 = "4b930c4d6b0783b9d7709a4bd41bf60810c8fc3c13eaff58a6fd93710fa9923c"


def source(path, digest, mode, shape):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(
            f"Source changed at {path}. Check capture, export and pixel grid."
        )
    im = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), mode)
    if im is None or im.shape[:2] != shape:
        raise ValueError(f"Unexpected dimensions at {path}")
    return im


def lonlat(x, y):
    # Pixel edges from the NW corner of tile x150621 y101914 at z18.
    lon = 360 * (150621 + x / 256) / 2**18 - 180
    lat = degrees(atan(sinh(pi * (1 - 2 * (101914 + y / 256) / 2**18))))
    return lon, lat


def wv(x, y):
    return np.array(utm(*lonlat(x, y)))


def ge(x, y):
    # Geographic export in measure.py, of size 1920 by 640. Pixels are not square.
    return np.array(utm(26.8472 + x * 5e-6, 37.1326 - y * 5e-6))


def corresponding(x, y):
    lon, lat = lonlat(x, y)
    a, b = (lon - 26.8472) * 2e5, (37.1326 - lat) * 2e5
    o = ge(a, b)
    jacobian = np.column_stack([ge(a + 1, b) - o, ge(a, b + 1) - o])
    uv = np.array([a, b]) + np.linalg.solve(jacobian, SHIFT)
    assert np.linalg.norm(ge(*uv) - wv(x, y) - SHIFT) < 0.0001
    return uv


def candidate(im, x, seed):
    """First sharp light-to-dark transition in a narrow search band."""
    y = round(seed)
    v = im[y - 3 : y + 5, x - 1 : x + 2].mean(axis=1)
    drops = np.flatnonzero((v[:-1] - v[1:] >= 27) & (v[:-1] >= 90) & (v[1:] < 115))
    return y - 2 + int(drops[0]) if len(drops) else None


def clear(im, x, y):
    # A deliberately strict dark-water screen, not a classifier of objects.
    return y is not None and im[y + 3 : y + 16, x - 2 : x + 3].max() < 80


def profile(im, x, y):
    """Return the 70%, 50%, 30% crossings and peak gradient on a 3-column mean."""
    v = im[y - 8 : y + 8, x - 1 : x + 2].mean(axis=1)
    land, water = np.median(v[3:6]), np.median(v[10:13])
    if land - water < 80 or water > 88:
        return None
    z = (v - water) / (land - water)
    drops = v[:-1] - v[1:]
    i = np.argmax(drops[5:10]) + 5
    if drops[i] < 25:
        return None
    a, b, c = drops[i - 1 : i + 2]
    offset = 0.5 * (c - a) / (2 * b - a - c + 1e-9)
    peak = y - 7 + i + np.clip(offset, -0.5, 0.5)
    levels = []
    for f in (0.7, 0.5, 0.3):
        hits = np.flatnonzero((z[1:] <= f) & (z[:-1] >= f))
        if not len(hits):
            return None
        j = hits[np.argmin(abs(hits - 7))]
        levels.append(y - 8 + j + 0.5 + (z[j] - f) / (z[j] - z[j + 1]))
    return np.array([*levels, peak])


def checks():
    trial = np.full((48, 9), 15.0)
    trial[:16] = 185
    for y in (16, 18):
        trial[:y] = 185
        assert candidate(trial, 4, 16) == y and clear(trial, 4, y)
        assert np.allclose(profile(trial, 4, y), [y - 0.2, y, y + 0.2, y])
    trial[26, 6] = 220
    assert not clear(trial, 4, 18)
    trial[18:] = 240
    assert candidate(trial, 4, 18) is None and profile(trial, 4, 18) is None
    assert 0.474 < np.linalg.norm(wv(391, 450) - wv(390, 450)) < 0.478
    assert 0.553 < np.linalg.norm(ge(390, 451) - ge(390, 450)) < 0.557


def rows(w, g):
    p, q = ge(269, 521), ge(698, 479)  # W2, measure.py
    along = (q - p) / np.linalg.norm(q - p)
    normal = along[[1, 0]] * [1, -1]
    assert (ge(269, 522) - p) @ normal > 0.5
    # Broad hand-picked search strip. Select on brightness before comparing positions.
    for x in range(395, 784):
        y = 438 - 0.118 * (x - 390)
        u, v = corresponding(x + 0.5, y)
        k = int(u)
        # The local WV03 three-tile strip begins at (256, 256) in the 2021 mosaic.
        j = x - 256
        y1, y2 = candidate(w, j, y - 256), candidate(g, k, v)
        if not (clear(w, j, y1) and clear(g, k, y2)):
            continue
        a, b = profile(w, j, y1), profile(g, k, y2)
        if a is None or b is None:
            continue
        a += 256
        x1, x2 = x + 0.5, k + 0.5
        d1 = np.array([(wv(x1, r) + SHIFT - p) @ normal for r in a])
        d2 = np.array([(ge(x2, r) - p) @ normal for r in b])
        station = 70.81 + (ge(x2, b[1]) - p) @ along
        yield [
            x1,
            a[1],
            x2,
            b[1],
            station,
            d1[1],
            d2[1],
            *(d1 - d2),
            d1[2] - d1[0],
            d2[2] - d2[0],
        ]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tiles", type=Path, default=ROOT / "work/quay21")
    ap.add_argument("--a24", type=Path, default=ROOT / "work/margins-only/A24.jpg")
    ap.add_argument("--csv", action="store_true", help="print individual measurements")
    args = ap.parse_args()
    cv2.ocl.setUseOpenCL(False)
    checks()
    tiles = [
        source(args.tiles / n, d, cv2.IMREAD_COLOR, (256, 256)) for n, d in W21.items()
    ]
    w = cv2.cvtColor(np.hstack(tiles), cv2.COLOR_BGR2GRAY)
    g = source(args.a24, A24, cv2.IMREAD_GRAYSCALE, (640, 1920))
    data = np.array(list(rows(w, g)))
    if not len(data):
        raise ValueError("No common clear margin")
    names = "x21 y21 x24 y24 station_m W21_W2 A24_W2 diff70 diff50 diff30 diffPeak width21 width24"
    if args.csv:
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(names.split())
        out.writerows([f"{v:.4f}" for v in row] for row in data)
        return
    print(
        "All distances in metres, positive seaward. Differences are shifted 2021 minus 2024."
    )
    print("W2 = 2024 endpoint chord. Width = projected 70% to 30% transition.")
    print(
        "Overlapping strips are correlated. Counts are columns, not independent observations."
    )
    print("WV03 columns   stations     n   means", " ".join(names.split()[5:]))
    for run in np.split(data, 1 + np.flatnonzero(np.diff(data[:, 0]) > 1)):
        lo, hi = run[0], run[-1]
        print(
            f"{int(lo[0])}-{int(hi[0])}      {lo[4]:5.1f}-{hi[4]:5.1f}  {len(run):2d}     ",
            " ".join(f"{v:+.3f}" for v in run[:, 5:].mean(axis=0)),
        )


if __name__ == "__main__":
    main()
