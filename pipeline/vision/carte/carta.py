"""Draw the wall map of the island that hangs in the customs house, the school and the barracks.

    python pipeline/vision/carte/carta.py

It is drawn in the manner of an Italian military survey sheet of the 1930s, from the study's own coast and heights
(OpenStreetMap contributors, Copernicus DEM). It is not a copy of a sheet: no map is recorded in these rooms.
Heights printed beside the summits are those of the model, rounded, except Scumbarda, whose battery stood at 334 m.
"""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.path import Path as Outline
from matplotlib.patches import PathPatch
from PIL import Image
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "pipeline/atlas"))
from grid import utm  # noqa: E402

PAPER, SEA, INK, BROWN, BLUE, RED = "#efe6cf", "#dbe3dc", "#2c2a27", "#a4703f", "#53809b", "#a83a2c"
NAMES = [   # town and village names as the Italians wrote them, then bays, then heights
    ("PORTOLAGO", 2560, -3700, 10.5, 0, INK), ("LERO", 2700, -1190, 10.5, 0, INK), ("S. Marina", 3060, -800, 7.6, 0, INK), ("Alinda", 1580, 200, 7.6, 0, INK),
    ("Pandeli", 3260, -1560, 7.2, 0, INK), ("Merichia", 1386, -4480, 7.2, 0, INK), ("Lepida", 3560, -5180, 7.6, 0, INK), ("Parteni", 300, 1900, 7.4, 0, INK), ("Serocampo", 3950, -6250, 7.2, 0, INK)]


def land():
    data = json.loads((ROOT / "data/island/osm/leros.geojson").read_text())["features"][0]["geometry"]
    rings = [data["coordinates"][0]] if data["type"] == "Polygon" else [p[0] for p in data["coordinates"]]
    whole = unary_union([Polygon([utm(*p[:2]) for p in r]).buffer(0) for r in rings])
    whole = whole.buffer(-17).buffer(17)                    # takes away the breakwaters and piers of today, which are all narrow
    return [np.array(p.exterior.coords) for p in getattr(whole, "geoms", [whole]) if p.area > 3000]


def heights():
    z = np.asarray(Image.open(ROOT / "data/island/copernicus/leros-dsm.tif"), float)
    for axis in (0, 1):
        z = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 2, "edge"), np.array([1, 4, 6, 4, 1]) / 16, "valid"), axis, z)
    return z


def main(west, north):
    rings, z = land(), heights()
    j, i = np.mgrid[:z.shape[0], :z.shape[1]]
    grid = np.array([[utm(west + (c + 0.5) / 3600, north - (r + 0.5) / 3600) for c in range(0, z.shape[1])] for r in range(0, z.shape[0])])
    x, y = grid[..., 0], grid[..., 1]
    every = np.concatenate(rings)
    (x0, y0), (x1, y1) = every.min(0) - 900, every.max(0) + 900
    wide, high = (x1 - x0) / 25000, (y1 - y0) / 25000 + 0.05        # metres of paper at 1:25,000
    for f in (ROOT / "film/short/fonts").glob("Baskervville*.ttf"):
        font_manager.fontManager.addfont(str(f))
    plt.rcParams["font.family"] = ["Baskervville", "DejaVu Serif"]
    fig = plt.figure(figsize=(wide / 0.0254, high / 0.0254), facecolor=PAPER)
    m = 0.030
    ax = fig.add_axes([m / wide, m / high, 1 - 2 * m / wide, 1 - (2 * m + 0.05) / high])
    ax.set(xlim=(x0, x1), ylim=(y0, y1), aspect="equal", facecolor=SEA, xticks=[], yticks=[])
    codes, verts = [], []
    for r in rings:
        verts += r.tolist() + [r[0].tolist()]
        codes += [Outline.MOVETO] + [Outline.LINETO] * (len(r) - 1) + [Outline.CLOSEPOLY]
    shape = Outline(verts, codes)
    for k in range(1, 6):
        ax.add_patch(PathPatch(shape, fc="none", ec=BLUE, lw=0.35 + 9 * k / 3, alpha=0.055, zorder=1, joinstyle="round"))
    ax.add_patch(PathPatch(shape, fc=PAPER, ec="none", zorder=2))
    clip = PathPatch(shape, fc="none", ec="none", transform=ax.transData)
    ax.add_patch(clip)
    gy, gx = np.gradient(z, 30.9, 24.6)
    shade = np.clip(0.5 + 1.1 * (gx * 0.7 - gy * -0.7), 0, 1)
    im = ax.pcolormesh(x, y, np.where(z > 1, shade, 0.5), cmap="Greys", vmin=-0.2, vmax=3.2, shading="gouraud", alpha=0.42, zorder=3, rasterized=True)
    im.set_clip_path(clip)
    for step, lw in ((10, 0.22), (50, 0.55)):
        c = ax.contour(x, y, z, levels=np.arange(step, 340, step), colors=BROWN, linewidths=lw, zorder=4)
        c.set_clip_path(clip)
    ax.add_patch(PathPatch(shape, fc="none", ec=INK, lw=0.8, zorder=5))
    for name, px, py, size, turn, ink in NAMES:
        ax.text(px, py, name, fontsize=size, rotation=turn, color=ink, ha="center", va="center", zorder=8)
    # Summits: the highest point of the model within 400 m of the batteries that stood on them.
    for name, a, b, given in (("M. Scumbarda", 2731, -7367, 334), ("M. Meraviglia", 2505, -1805, None), ("M. Appetici", 4000, -1480, None), ("M. Clidi", 1057, 1166, None), ("M. Patella", -262, -4511, None)):
        near = np.hypot(x - a, y - b) < 400
        r, c = np.unravel_index(np.where(near, z, -1).argmax(), z.shape)
        ax.plot(x[r, c], y[r, c], marker="^", ms=2.6, color=INK, zorder=9)
        ax.text(x[r, c] + 70, y[r, c] + 40, f"{name}\n{given or round(z[r, c])}", fontsize=5.6, style="normal", color=INK, zorder=9, linespacing=0.95)
    for k in np.arange(np.ceil(x0 / 1000), x1 / 1000) * 1000:
        ax.axvline(k, color=INK, lw=0.18, alpha=0.5, zorder=6)
    for k in np.arange(np.ceil(y0 / 1000), y1 / 1000) * 1000:
        ax.axhline(k, color=INK, lw=0.18, alpha=0.5, zorder=6)
    for s in ax.spines.values():
        s.set(linewidth=1.6, color=INK)
    fig.add_artist(plt.Rectangle((0.021 / wide, 0.021 / high), 1 - 0.042 / wide, 1 - (0.042 + 0.05) / high, fill=False, ec=INK, lw=0.5))
    fig.text(0.5, 1 - 0.036 / high, "ISOLA DI LERO", fontsize=30, ha="center", va="center", color=INK)
    fig.text(m / wide, 1 - 0.0585 / high, "Isole Italiane dell’Egeo", fontsize=9.5, ha="left", va="center", color=INK)
    fig.text(1 - m / wide, 1 - 0.0585 / high, "Scala 1 : 25 000", fontsize=9.5, ha="right", va="center", color=INK)
    out = HERE.with_name("lero.jpg")
    fig.savefig(HERE.with_name("lero.png"), dpi=110, facecolor=PAPER)
    Image.open(HERE.with_name("lero.png")).convert("RGB").save(out, quality=86, optimize=True)
    HERE.with_name("lero.png").unlink()
    k = np.unravel_index(z.argmax(), z.shape)
    print("highest point", round(z.max()), "m at", round(x[k]), round(y[k]))
    print("sheet %.3f by %.3f m" % (wide, high), Image.open(out).size, out.stat().st_size)


if __name__ == "__main__":
    main(*map(float, sys.argv[1:3])) if len(sys.argv) > 2 else main(26.75, 37.22)
