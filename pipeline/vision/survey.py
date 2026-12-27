"""The ruler: today's air picture on the grid of the town, true to scale, and a proof that it is.

    python survey.py test                          prove the ruler. Do it first, on every machine
    python survey.py map EAST NORTH HALF out.png   a square of 2 x HALF metres round a point, north up, 1200 pixels, with a grid in metres
    python survey.py look in.jpg X0 Y0 X1 Y1 out.png [TIMES]    a piece of any picture enlarged, with its own pixels along the edges

A tool counts only once it has measured something that is already known. An earlier one drew the picture 4.2 % too small, which nobody saw because it was
right in the middle. So the test puts marks at known longitudes and latitudes into an empty sheet of the map, draws it by exactly the same road as the
real picture, and looks where the marks come out: in the middle, at the edges and in the corners.

The picture is Esri's World Imagery, read when it is needed and never stored in the repository. Needs numpy and Pillow.
"""

import io
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "atlas"))
from grid import utm

ZOOM, WIDE = 18, 1200
WORLD = 2 ** ZOOM * 256
TILE = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"


def degrees_of(e, n):
    """Longitude and latitude of a point of the grid: `utm` turned round by going nearer step by step, to a tenth of a millimetre."""
    lon, lat = 26.85, 37.13
    for _ in range(12):
        a = utm(lon, lat)
        de, dn = e - a[0], n - a[1]
        if abs(de) + abs(dn) < 1e-4:
            return lon, lat
        h = 1e-5
        b, c = utm(lon + h, lat), utm(lon, lat + h)
        J = [[(b[0] - a[0]) / h, (c[0] - a[0]) / h], [(b[1] - a[1]) / h, (c[1] - a[1]) / h]]
        d = J[0][0] * J[1][1] - J[0][1] * J[1][0]
        lon += (de * J[1][1] - dn * J[0][1]) / d
        lat += (dn * J[0][0] - de * J[1][0]) / d
    raise ValueError((e, n))


def pixel_of(lon, lat):
    r = math.radians(lat)
    return (lon + 180) / 360 * WORLD, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * WORLD


def fetch(x, y):
    with urllib.request.urlopen(TILE.format(z=ZOOM, y=y, x=x), timeout=30) as f:
        return Image.open(io.BytesIO(f.read())).convert("RGB")


def square(e, n, half, tile=fetch, wide=WIDE):
    """The picture of a square of the grid. Each pixel's own middle is carried back to the map, so that nothing can be half a step out."""
    nodes = 25
    at = np.linspace(-half, half, nodes)
    G = np.array([[pixel_of(*degrees_of(e + a, n - b)) for a in at] for b in at])
    u = ((np.arange(wide) + 0.5) / wide) * (nodes - 1)          # where the middle of each pixel lies between the nodes, which stand on the very edges
    k = np.minimum(u.astype(int), nodes - 2)
    t = u - k
    R = G[:, k] * (1 - t)[None, :, None] + G[:, k + 1] * t[None, :, None]
    m = R[k] * (1 - t)[:, None, None] + R[k + 1] * t[:, None, None]
    x0, y0 = (int(m[..., i].min() - 2) // 256 for i in (0, 1))
    x1, y1 = (int(m[..., i].max() + 2) // 256 for i in (0, 1))
    big = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256, 3), np.float32)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            big[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = np.asarray(tile(x, y), np.float32)
    px, py = m[..., 0] - x0 * 256 - 0.5, m[..., 1] - y0 * 256 - 0.5
    i, j = np.floor(px).astype(int), np.floor(py).astype(int)
    a, b = (px - i)[..., None], (py - j)[..., None]
    return big[j, i] * (1 - a) * (1 - b) + big[j, i + 1] * a * (1 - b) + big[j + 1, i] * (1 - a) * b + big[j + 1, i + 1] * a * b


def lines(im, e, n, half):
    d, wide = ImageDraw.Draw(im), im.width
    step = next(s for s in (5, 10, 25, 50, 100, 250) if 2 * half / s <= 13)
    for v in np.arange(math.ceil((e - half) / step) * step, e + half, step):
        x = (v - e + half) / (2 * half) * wide
        d.line((x, 0, x, wide), fill=(255, 220, 0))
        d.text((x + 2, 2), str(int(v)), fill=(255, 255, 0))
    for v in np.arange(math.ceil((n - half) / step) * step, n + half, step):
        y = (n + half - v) / (2 * half) * wide
        d.line((0, y, wide, y), fill=(255, 220, 0))
        d.text((2, y + 2), str(int(v)), fill=(255, 255, 0))
    return im


def test():
    worst = 0
    for half in (30, 60, 150, 400):
        e, n = 2750.0, -3850.0
        marks = [(e + a * half, n + b * half) for a in (-0.9, 0, 0.9) for b in (-0.9, 0, 0.9)]
        spots = [pixel_of(*degrees_of(*p)) for p in marks]
        size = max(1.2, half / 150)                               # radius of a mark in pixels of the map

        def sheet(x, y):
            g = np.zeros((256, 256), np.float32)
            Y, X = np.mgrid[0:256, 0:256]
            for sx, sy in spots:
                g = np.maximum(g, 255 * np.exp(-((X + 0.5 + x * 256 - sx) ** 2 + (Y + 0.5 + y * 256 - sy) ** 2) / (2 * size ** 2)))
            return np.repeat(g[..., None], 3, 2)

        im = square(e, n, half, sheet)[..., 0]
        each = 2 * half / WIDE
        Y, X = np.mgrid[0:WIDE, 0:WIDE]
        for (me, mn) in marks:
            cx, cy = (me - e + half) / each, (n + half - mn) / each
            near = (abs(X + 0.5 - cx) < 12 / each * 0.5 + 6) & (abs(Y + 0.5 - cy) < 12 / each * 0.5 + 6)
            w = im * near
            fx, fy = (w * (X + 0.5)).sum() / w.sum(), (w * (Y + 0.5)).sum() / w.sum()
            off = math.hypot(fx - cx, fy - cy) * each
            worst = max(worst, off)
        print(f"  square of {2 * half:4.0f} m: nine marks found, the worst {worst:.3f} m from its place")
    try:
        import pyproj
        t = pyproj.Transformer.from_crs(4326, 32635, always_xy=True)
        from grid import O
        gap = max(math.hypot(t.transform(a, b)[0] - O[0] - utm(a, b)[0], t.transform(a, b)[1] - O[1] - utm(a, b)[1]) for a in (26.75, 26.85, 26.92) for b in (37.08, 37.13, 37.24))
        print(f"  the grid itself against PROJ: {gap * 1000:.2f} mm at the most")
        worst = max(worst, gap)
    except ImportError:
        print("  the grid itself wasn't tried against another program: pyproj isn't installed here")
    print("THE RULER IS TRUE" if worst < 0.05 else "THE RULER IS WRONG: use nothing that it shows")
    return worst < 0.05


def look(src, x0, y0, x1, y1, out, times=4):
    im = Image.open(src).convert("RGB").crop((x0, y0, x1, y1)).resize(((x1 - x0) * times, (y1 - y0) * times), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    step = next(s for s in (5, 10, 20, 50, 100, 200, 500) if (x1 - x0) / s <= 16)
    for v in range((x0 // step + 1) * step, x1, step):
        d.line(((v - x0) * times, 0, (v - x0) * times, 8), fill=(255, 40, 40), width=2)
        d.text(((v - x0) * times + 3, 2), str(v), fill=(255, 40, 40))
    for v in range((y0 // step + 1) * step, y1, step):
        d.line((0, (v - y0) * times, 8, (v - y0) * times), fill=(255, 40, 40), width=2)
        d.text((10, (v - y0) * times - 5), str(v), fill=(255, 40, 40))
    im.save(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["map"]:
        e, n, half = map(float, a[1:4])
        lines(Image.fromarray(np.clip(square(e, n, half), 0, 255).astype(np.uint8)), e, n, half).save(a[4])
    elif a[:1] == ["look"]:
        look(a[1], *map(int, a[2:6]), a[6], int(a[7]) if len(a) > 7 else 4)
    else:
        sys.exit(0 if test() else 1)
