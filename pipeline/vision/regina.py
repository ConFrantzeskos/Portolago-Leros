"""Caserma Regina (register 24), Rodolfo Petracco's proposal of 1934 for the infantry barracks.

Sheet axes: x runs along the front from the axis of the portal, y runs away from the road. z = 0 is the ground at the front.

What governs each part
- The front: the drawn elevation of 1934 (Martinoli and Perotti 1999, PDF 268), read at 0.0334 m to the pixel. The heights,
  strip windows, slot windows, string lines, portholes, two unequal low ends, roof lights, flagstaff and the letters CASERMA REGINA
  are placed from it. The letters are drawn over the full 10.6 m between the rounded corners and are set slightly closer here. Its left and right sides differ slightly and are kept so.
- The plan: the 1:500 site plan on the same sheet (dated Rodi 1934): low front ranges about 3 m ahead of the main block with rounded
  inner ends, two passages, three rounded bays at the back, end wings with rounded backs, and planted beds in front.
  It gives the 67.5 x 14 m of the mapped building.
- The ground: the town plan of 1934 crosses the whole block with one contour line and gives spot heights of 4.70 and 5.90 m, so it was close to level. The present
  survey rises to 8.5 m at the north end, over trees and later building. The front looks east over a street to the square with the monument to the fallen.
- Portal, steps and rounded corners: the photograph of the building as built (same book, PDF 270). Dark smooth stone in three
  deep bays under one heavy moulded lintel, a broad flight of low steps, two thin bands that wrap the corners.
Not built here: the long side ranges round the football field, which the plan draws as additions.

(inferred) Everything behind the front. The slight setback of the portal between the flanks, 0.85 m. The depth of the portal, 1 m. Window
divisions in the low ranges, where the drawing shows sashes only at the ends. Rear and side windows. Three steps of
14 cm. All rooms and colours: white render, grey-brown rubble base, dark grey stone, near-black iron.
"""

import random
from math import asin, cos, degrees, hypot, pi, radians, sin

import bpy
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import arredi
from hospital import settle, Works, common
from kit import Body, Path, ashlar, casement, disc, ledge, rect
import materials as M

SITES = {"regina": dict(site="24", sheet=(0, 0), grid=(2576.214, -3606.221), turn=101.841, level=5.05,
                        plot=[(-36, -18), (36, -18), (36, 9), (-36, 9)], grade=[(-54, -48, 50, 34, 4.70, 5.40)])}
AM = dict(day="1939-03-21", hour=9.25, sky="blue")
VIEWS = dict(
    front=dict(at=(18.5, -27.0, 1.65), to=(-3.5, -3, 3.9), lens=28, **AM),
    frontal=dict(at=(0, -32.0, 1.65), to=(0, -3, 4.6), lens=30, **AM),
    portal=dict(at=(4.9, -13.8, 1.65), to=(-0.7, -3, 3.5), lens=32, **AM),
    corner=dict(at=(3.2, -9.4, 1.65), to=(8.4, -3.0, 4.6), lens=30, **AM),
    ribbon=dict(at=(-9.0, -13.0, 1.65), to=(-13.8, -5.2, 4.2), lens=42, **AM),
    curve=dict(at=(-6.8, -10.8, 1.65), to=(-12.4, -5.8, 2.3), lens=45, **AM),
    gate=dict(at=(18.6, -13.6, 1.65), to=(24.0, -6.5, 1.7), lens=35, **AM),
    stone=dict(at=(4.4, -7.3, 1.55), to=(2.4, -3.8, 1.9), lens=60, **AM),
    vents=dict(at=(27.6, -12.4, 1.65), to=(31.2, -6.8, 2.6), lens=50, **AM),
    hall=dict(at=(1.6, 2.4, 2.0), to=(-0.3, -4.5, 2.5), lens=20, stops=2.4, **AM),
    back=dict(at=(21.0, 21.0, 1.65), to=(4.0, 4.0, 3.6), lens=30, day="1939-03-21", hour=15.0, sky="high"))
VIEWS = {k: dict(site="regina", **v) for k, v in VIEWS.items()}
SHOTS = [
    dict(shot="regina-1-approach", site="regina", light=dict(AM), keys=[
        (0, (9.0, -27.0, 0.4), (-0.5, -3, 4.2), 28), (4.5, (6.0, -23.2, 0.7), (-0.4, -3, 4.3), 29), (9, (3.6, -19.6, 1.7), (-0.2, -3, 4.2), 30)]),
    dict(shot="regina-2-portal", site="regina", light=dict(AM), keys=[
        (0, (0.9, -13.6, 1.7), (0, -3, 3.4), 28), (4, (0.4, -10.4, 1.75), (0, -3, 3.4), 27), (8, (0.1, -7.6, 1.85), (0, -2, 3.3), 25)]),
    dict(shot="regina-3-curve", site="regina", light=dict(AM), keys=[
        (0, (-5.4, -13.8, 1.7), (-11.0, -5, 3.2), 32), (4, (-7.8, -13.3, 1.7), (-13.6, -5, 3.4), 32), (8, (-10.6, -13.0, 1.7), (-16.4, -5, 3.4), 32)]),
    dict(shot="regina-4-corner", site="regina", light=dict(AM), keys=[
        (0, (0.6, -11.6, 1.7), (5.6, -3.4, 3.0), 30), (7, (4.0, -9.4, 1.7), (7.6, -3.4, 5.6), 29)]),
]

FRONT, MAIN, DEEP = -6.99, -3.94, -3.09       # low ranges, flanks, portal wall
F, G = 0.42, 4.25
TOP = 7.90


class Line:
    """A path with a way to find the station of a given x on its front."""

    def __init__(self, *parts, closed=False):
        self.path = Path(*parts, closed=closed)

    def s(self, i, t):
        return self.path.at[i] + t


def flat(m, z):
    return [(p[0], p[1]) for p in m]


def outline(path, step=3):
    return [tuple(path.map(s, 0, 0))[:2] for s in path.cuts(step=step)]


def deep_window(o, path, s, z, w, h, leaves, rows, curtain=None, blind=None, frame=True, hood=0.10, d=-0.24):
    """A strip window between a sill and a hood that run past it, with dark steel bars."""
    o.window(path, s, z, w, h, leaves, rows, d=d, sill=None, mat="steelwork", thin=True, bars=1, curtain=curtain, blind=blind)
    if frame:
        for k in (-1, 1):
            o.trims.block(path, s + k * (w / 2 + 0.035) - 0.035, s + k * (w / 2 + 0.035) + 0.035, z, z + h, 0.05, -0.02, "trim")
    return rect(s, z, w, h)


def band(o, path, s0, s1, z, high=0.09, out=0.11, mat="trim"):
    """A thin projecting shelf with a drip, following the curves."""
    o.trims.profile(path, [(-0.02, z + 0.004), (0.004, z + 0.004), (0.008, z), (out - 0.03, z), (out - 0.03, z + 0.015), (out, z), (out, z + high - 0.02), (-0.02, z + high)], mat, s0, s1)


def portal(o, path, m):
    """Three tall bays between dark stone piers under a single lintel."""
    y0, z0, z1 = DEEP - 0.62, F, 3.92
    inner, outer = [0.72, 1.53], [2.43, 3.07]
    def pier(x0, x1, z0, z1, y=y0, back=DEEP + 0.32):
        """A pier of tall dressed blocks with fine joints and a splayed inner edge."""
        z, k = z0, 0
        while z < z1 - 0.01:
            high = min((0.62, 0.48, 0.55)[k % 3], z1 - z)
            if z1 - z - high < 0.2:
                high = z1 - z
            o.dark.slab(box(x0, y, x1, back), z + 0.0015, z + high - 0.0015, "darkstone")
            z, k = z + high, k + 1
    o.dark.slab(box(-3.05, y0 + 0.012, 3.05, DEEP + 0.31).difference(unary_union([box(-0.74, -9, 0.74, 9), box(-2.41, -9, -1.55, 9), box(1.55, -9, 2.41, 9)])), z0, z1 - 0.01, "joint")
    for k in (-1, 1):
        a, b = sorted((k * 0.72, k * 1.53))
        pier(a, b, z0, z1)
        a, b = sorted((k * 2.43, k * 3.07))
        pier(a, b, z0, z1, y0 - 0.06)
        a, b = sorted((k * 3.07, k * 3.17))
        o.dark.slab(box(a, y0 + 0.05, b, DEEP + 0.02), z0, 4.72, "darkstone")
    # Lintel in three long stones, stepped forward towards the top.
    for a, b in ((-3.07, -1.13), (-1.13, 1.13), (1.13, 3.07)):
        c, e = a + (0.0015 if a > -3 else 0), b - (0.0015 if b < 3 else 0)
        o.dark.slab(box(c, y0 - 0.06, e, DEEP + 0.32), 3.92, 4.40, "darkstone")
        o.dark.slab(box(c, y0 - 0.11, e, DEEP + 0.32), 4.402, 4.54, "darkstone")
        o.dark.slab(box(c, y0 - 0.17, e, DEEP + 0.10), 4.542, 4.72, "darkstone")
    face = Path.poly([(-3.2, DEEP + 0.10), (3.2, DEEP + 0.10)])
    for x, w, n in ((0, 1.44, 2), (-1.98, 0.90, 2), (1.98, 0.90, 2)):
        gate(o, face, 3.2 + x, F + 0.004, w, z1 - F - 0.008, n)


def gate(o, path, s, z, w, h, leaves):
    """Tall iron doors: a grid of square bars over glass, a solid foot and a long pull."""
    each = (w - 0.10) / leaves
    f = "steelwork"
    o.wood.panel(path, rect(s, z, w, h).difference(rect(s, z - 1, w - 0.10, h + 0.95)), 0.05, -0.05, f, f, f, f)
    if leaves == 2:
        o.wood.block(path, s - 0.013, s + 0.013, z + 0.014, z + h - 0.06, 0.035, 0.012, f)
    for k in range(leaves):
        c = s - (w - 0.10) / 2 + (k + 0.5) * each
        leaf = rect(c, z + 0.01, each - 0.008, h - 0.065)
        hole = rect(c, z + 0.62, each - 0.11, h - 0.74)
        o.wood.panel(path, leaf.difference(hole).difference(rect(c, z + 0.13, each - 0.15, 0.38)), 0.026, -0.026, f, f, f, f)
        o.wood.panel(path, rect(c, z + 0.13, each - 0.15, 0.38), 0.008, -0.008, f, f, f, f)
        o.panes.panel(path, hole, 0.003, -0.003, "glass", "glass", "glass", "glass")
        x0, y0, x1, y1 = hole.bounds
        n = 2 if each < 0.5 else 3
        for i in range(1, n):
            u = x0 + (x1 - x0) * i / n
            o.wood.block(path, u - 0.009, u + 0.009, y0, y1, 0.022, 0.004, f)
        for i in range(1, 9):
            v = y0 + (y1 - y0) * i / 9
            o.wood.block(path, x0, x1, v - 0.009, v + 0.009, 0.018, 0.0035, f)
        e = c + (each / 2 - 0.05) * (1 if k < leaves / 2 else -1)
        o.iron.tube([path.map(e, z + 0.86, 0.026), path.map(e, z + 0.86, 0.085), path.map(e, z + 1.42, 0.085), path.map(e, z + 1.42, 0.026)], 0.011, "brass", 10)
        for v in (0.25, h * 0.5, h - 0.3):
            q = c - (each / 2 + 0.002) * (1 if k < leaves / 2 else -1)
            o.iron.tube([path.map(q, z + v - 0.06, 0.034), path.map(q, z + v + 0.06, 0.034)], 0.012, f, 8)


def letters(o, path, text, middle, width, z, high, mat="steelwork"):
    """Solid block capitals standing on the band over the windows, tied back to the wall."""
    cap, bar, gap = high, 0.075, 0.02
    shapes = dict(
        A=(0.86, lambda w: [Polygon([(0, 0), (w * 0.42, 1), (w * 0.58, 1), (w, 0), (w - 0.17, 0), (w * 0.5, 0.80), (0.17, 0)]), box(w * 0.22, 0.24, w * 0.78, 0.38)]),
        C=(0.92, None), S=(0.70, None), E=(0.62, lambda w: [box(0, 0, 0.15, 1), box(0, 0, w, 0.14), box(0, 0.86, w, 1), box(0, 0.43, w * 0.88, 0.57)]),
        R=(0.70, lambda w: [box(0, 0, 0.15, 1), Point(w - 0.29, 0.71).buffer(0.29, 24).union(box(0, 0.42, w - 0.29, 1)).difference(Point(w - 0.29, 0.71).buffer(0.15, 24).union(box(0.15, 0.56, w - 0.29, 0.86))),
                            Polygon([(w * 0.42, 0.46), (w * 0.42 + 0.17, 0.46), (w + 0.03, 0), (w - 0.15, 0)])]),
        M=(1.0, lambda w: [box(0, 0, 0.15, 1), box(w - 0.15, 0, w, 1), Polygon([(0, 1), (0.17, 1), (w / 2 + 0.08, 0.12), (w / 2 - 0.08, 0.12)]), Polygon([(w, 1), (w - 0.17, 1), (w / 2 - 0.08, 0.12), (w / 2 + 0.08, 0.12)])]),
        I=(0.15, lambda w: [box(0, 0, 0.15, 1)]), N=(0.78, lambda w: [box(0, 0, 0.15, 1), box(w - 0.15, 0, w, 1), Polygon([(0, 1), (0.17, 1), (w, 0), (w - 0.17, 0)])]),
        G=(0.95, None))
    def make(ch):
        w, f = shapes[ch]
        if f:
            return w, unary_union(f(w))
        if ch in "CG":
            ring = Point(0.5, 0.5).buffer(0.5, 40).difference(Point(0.5, 0.5).buffer(0.35, 40))
            q = ring.difference(Polygon([(0.5, 0.5), (1.3, 0.92), (1.3, 0.10 if ch == "C" else 0.44)]))
            return w, q if ch == "C" else q.union(box(0.55, 0.36, 0.95, 0.49)).union(box(0.81, 0.18, 0.95, 0.49))
        up = Point(0.35, 0.735).buffer(0.265, 32).difference(Point(0.35, 0.735).buffer(0.125, 32))
        lo = Point(0.35, 0.285).buffer(0.285, 32).difference(Point(0.35, 0.285).buffer(0.145, 32))
        cut = lambda q, a: q.difference(a)
        s = unary_union([cut(up, box(0.35, 0.3, 1, 0.735)), cut(lo, box(-1, 0.285, 0.35, 0.8)), box(0.33, 0.43, 0.37, 0.57)])
        return 0.66, s
    parts, x = [], 0.0
    for ch in text:
        if ch == " ":
            x += 0.62
            continue
        w, q = make(ch)
        parts.append((x, q))
        x += w + 0.30
    k = width / (x - 0.30)
    from shapely.affinity import affine_transform
    for a, q in parts:
        o.iron.panel(path, affine_transform(q, [min(k, high * 1.25), 0, 0, high, middle - width / 2 + a * k, z]).buffer(0), 0.135, 0.035, mat, mat, mat, mat)
        b = affine_transform(q, [min(k, high * 1.25), 0, 0, high, middle - width / 2 + a * k, z]).bounds
        for u, v in ((b[0] + 0.03, b[1] + 0.05), (b[0] + 0.03, b[3] - 0.05), (b[2] - 0.03, b[1] + 0.05)):
            o.iron.tube([path.map(u, v, 0.05), path.map(u, v, -0.01)], 0.006, mat, 6)


def main_block(o):
    r = 0.85
    path = Path(("line", (-16.85, 4.89), (-16.85, MAIN)), ("line", (-16.85, MAIN), (-5.55, MAIN)), ("arc", (-5.55, DEEP), r, -90, 0),
                ("line", (-4.70, DEEP), (4.70, DEEP)), ("arc", (5.55, DEEP), r, 180, 270), ("line", (5.55, MAIN), (16.85, MAIN)),
                ("line", (16.85, MAIN), (16.85, 4.89)), ("arc", (14.75, 4.89), 2.10, 0, 180), ("line", (12.65, 4.89), (12.65, 4.30)),
                ("line", (12.65, 4.30), (5.70, 4.30)), ("line", (5.70, 4.30), (5.70, 3.26)), ("line", (5.70, 3.26), (1.35, 3.26)),
                ("line", (1.35, 3.26), (1.35, 4.90)), ("arc", (0, 4.90), 1.35, 0, 180), ("line", (-1.35, 4.90), (-1.35, 3.26)),
                ("line", (-1.35, 3.26), (-5.70, 3.26)), ("line", (-5.70, 3.26), (-5.70, 4.30)), ("line", (-5.70, 4.30), (-12.65, 4.30)),
                ("line", (-12.65, 4.30), (-12.65, 4.89)), ("arc", (-14.75, 4.89), 2.10, 0, 180), closed=True)
    left, mid, right = (lambda x: path.at[1] + x + 16.85), (lambda x: path.at[3] + x + 4.70), (lambda x: path.at[5] + x - 5.55)
    holes = []
    # Upper strip: three long lights a side. Lower strip: two.
    rnd = random.Random(24)
    for f, spans in ((left, ((-16.60, -13.14), (-12.80, -9.37), (-9.03, -5.60))), (right, ((5.60, 9.03), (9.37, 12.80), (13.14, 16.60)))):
        for a, b in spans:
            holes.append(deep_window(o, path, f((a + b) / 2), 5.87, b - a, 0.97, 4, 3, blind=rnd.choice((None, None, 0.35, 0.7)), frame=False))
    for f, spans in ((left, ((-12.45, -9.45), (-9.10, -5.95))), (right, ((5.95, 9.10), (9.45, 12.45)))):
        for a, b in spans:
            holes.append(deep_window(o, path, f((a + b) / 2), 2.68, b - a, 1.08, 4, 4, curtain=rnd.choice((0.3, 0.45)), frame=False))
        a, b = f(spans[0][0]), f(spans[-1][1])
        band(o, path, a - 0.12, b + 0.12, 2.59, 0.09, 0.13)
        band(o, path, a - 0.12, b + 0.12, 3.76, 0.09, 0.17)
    # Slot windows beside the portal.
    for x in (-3.93, 3.93):
        for z, h in ((1.72, 0.68), (4.72, 0.80)):
            holes.append(deep_window(o, path, mid(x), z, 1.42, h, 3, 2 if h < 0.7 else 3, frame=False))
            band(o, path, mid(x - 0.76), mid(x + 0.76), z - 0.08, 0.08, 0.10)
            band(o, path, mid(x - 0.76), mid(x + 0.76), z + h, 0.08, 0.12)
    # Portal opening and the three windows above it.
    holes += [rect(mid(0), F, 1.50, 3.54), rect(mid(-1.98), F, 0.96, 3.54), rect(mid(1.98), F, 0.96, 3.54)]
    for x, w, n in ((0, 1.46, 3), (-1.98, 0.92, 2), (1.98, 0.92, 2)):
        holes.append(rect(mid(x), 4.77, w, 1.56))
        o.window(path, mid(x), 4.77, w, 1.56, n, 4, d=-0.26, sill=None, mat="steelwork", thin=True, curtain=0.35)
        # A splayed dark head over each light, as drawn.
        s, z = mid(x), 6.33
        o.trims.panel(path, Polygon([(s - w / 2 - 0.03, z), (s + w / 2 + 0.03, z), (s + w / 2 + 0.14, z + 0.16), (s - w / 2 - 0.14, z + 0.16)]), 0.09, -0.01, "darkstone", "darkstone", "darkstone", "darkstone")
    # Back and ends.
    for i, z, h, spans in ((9, 1.75, 1.4, (1.75, 5.2)), (17, 1.75, 1.4, (1.75, 5.2)), (9, 5.6, 1.25, (1.75, 5.2)), (17, 5.6, 1.25, (1.75, 5.2)),
                           (11, 5.6, 1.25, (2.2,)), (15, 5.6, 1.25, (2.2,)), (11, 1.75, 1.4, (2.2,)), (15, 1.75, 1.4, (2.2,)), (0, 5.6, 1.25, (2.3, 6.2)), (6, 5.6, 1.25, (2.5, 6.4))):
        for u in spans:
            holes.append(deep_window(o, path, path.at[i] + u, z, 2.7 if i not in (0, 6) else 2.4, h, 3, 4, blind=rnd.choice((None, 0.4)), frame=False))
            band(o, path, path.at[i] + u - 1.45, path.at[i] + u + 1.45, z - 0.09, 0.09, 0.11)
    for i, rad in ((7, 2.10), (13, 1.35), (19, 2.10)):
        n = pi * rad
        for z in (1.6, 5.0):
            for q in (0.25, 0.5, 0.75):
                holes.append(rect(path.at[i] + n * q, z, 0.55, 1.75))
                o.window(path, path.at[i] + n * q, z, 0.55, 1.75, 1, 5, d=-0.2, sill="trim", mat="steelwork", thin=True)
    o.walls.wall(path, 0.40, -0.2, TOP, holes, back="inside", step=4)
    # Two bands round the building, at the heads of the upper strip and at the roof.
    for a, b in ((0, path.at[7]),):
        band(o, path, a + path.at[1] - 0.0, b, 6.84, 0.10, 0.16)
    band(o, path, left(-16.85), left(-5.55), 5.77, 0.10, 0.13)
    band(o, path, right(5.55), right(16.85), 5.77, 0.10, 0.13)
    o.trims.profile(path, [(-0.44, TOP), (0.09, TOP), (0.09, TOP + 0.015), (0.12, TOP), (0.12, TOP + 0.11), (-0.44, TOP + 0.14)], "trim")
    letters(o, path, "CASERMA", mid(-2.56), 4.36, 6.942, 0.54)
    letters(o, path, "REGINA", mid(2.62), 4.10, 6.942, 0.54)
    # Rubble base, higher on the left as drawn.
    for a, b, high, seed in ((path.at[1] + 5.0, left(-5.55) + pi / 2 * r + 1.45, 1.10, 5), (path.at[4] - 1.45, right(12.6), 0.75, 6)):
        cut = Sub(path, a, b)
        ashlar(o.stones, cut, -0.12, high - 0.05, "rubble", seed, 0.05, 0.016, swell=0.022)
        o.stones.block(path, a, b, high - 0.05, high, 0.075, 0.0, "stone")
    o.foot(path, 0.42, "stone", 0.05, s0=path.at[7], s1=path.length)
    plan = Polygon(outline(path))
    inner = plan.buffer(-0.05, join_style=2)
    hall = box(-4.5, DEEP + 0.42, 4.5, 2.84)
    o.floors.slab(inner, F - 0.25, F - 0.01, "hall", under="inside")
    o.paving(hall, F, 0.333)
    o.floors.slab(inner, G - 0.28, G, "hall", under="inside")
    o.floors.slab(inner, TOP - 0.75, TOP - 0.45, "roof", under="inside")
    for x in (-4.6, 4.6, -10.9, 10.9):
        o.inner.wall(Path.poly([(x, 2.8 if abs(x) < 5 else 3.85), (x, DEEP + 0.42 if abs(x) < 5 else MAIN + 0.42)]), 0.12, F, G - 0.28, face="inside", back="inside")
        o.inner.wall(Path.poly([(x, 2.8 if abs(x) < 5 else 3.85), (x, DEEP + 0.42 if abs(x) < 5 else MAIN + 0.42)]), 0.12, G, TOP - 0.75, face="inside", back="inside")
    for x, y in ((-2.4, 0), (2.4, 0), (-7.8, 0), (7.8, 0), (-13.8, 0), (13.8, 0)):
        o.globe(x, y, G - 0.28, 0.6, 0.18)
        o.globe(x, y, TOP - 0.75, 0.6, 0.18)
    for i, u in ((9, 0.3), (17, 6.6), (11, 4.1), (15, 0.25)):
        o.pipe(path, path.at[i] + u, 0, TOP - 0.1)
    portal(o, path, mid(0))
    # Steps running on past the portal as a low terrace.
    for k in range(3):
        o.stones.slab(box(-4.68 - 0.36 * (2 - k), DEEP - 1.55 - 0.36 * (2 - k), 4.68 + 0.36 * (2 - k), DEEP + 0.02).difference(unary_union([Point(q, DEEP).buffer(r + 0.06, 32) for q in (-5.55, 5.55)] + [box(-9, MAIN - 0.06, -5.55, 0), box(5.55, MAIN - 0.06, 9, 0)])),
                      -0.12 if k == 0 else 0.14 * k - 0.012, 0.14 * (k + 1), "stone")
    # Roof: landing, glazed light on either side of the staff, and the flagstaff on its brackets.
    o.walls.wall(Path.poly([(-5.7, -1.9), (5.6, -1.9), (5.6, 1.7), (-5.7, 1.7)], closed=True), 0.25, TOP - 0.5, 8.42, back="inside")
    o.trims.slab(box(-5.8, -2.0, 5.7, 1.8), 8.42, 8.52, "trim")
    tower = Path.poly([(-1.45, -2.55), (1.45, -2.55), (1.45, 0.2), (-1.45, 0.2)], closed=True)
    slots = [rect(tower.at[0] + 1.45 + k * 0.92, 8.72, 0.78, 1.02) for k in (-1, 1)] + [rect(tower.at[1] + 1.375, 8.72, 1.9, 1.02), rect(tower.at[3] + 1.375, 8.72, 1.9, 1.02)]
    o.walls.wall(tower, 0.2, TOP - 0.5, 9.88, slots, back="inside")
    for q in slots:
        a, z0, b, z1 = q.bounds
        o.window(tower, (a + b) / 2, z0, b - a, z1 - z0, 2 if b - a < 1 else 4, 4, d=-0.09, sill=None, mat="steelwork", thin=True, bars=0)
    o.trims.slab(box(-1.56, -2.66, 1.56, 0.31), 9.88, 9.97, "trim")
    x, y = 0.0, DEEP - 0.34
    o.iron.turned(x, y, [(0, 6.62), (0.05, 6.62), (0.115, 6.80), (0.115, 7.86), (0.085, 7.96), (0.07, 8.0), (0.062, 9.6), (0.055, 11.2), (0.042, 13.30), (0, 13.30)], "staff", 24)
    o.iron.turned(x, y, [(0, 13.29), (0.09, 13.30), (0.09, 13.34), (0.02, 13.36)] + [(0.062 * sin(pi * k / 10), 13.43 - 0.062 * cos(pi * k / 10)) for k in range(1, 10)] + [(0, 13.492)], "staff", 24)
    for z in (6.98, 7.72):
        o.iron.slab(box(x - 0.18, y - 0.16, x + 0.18, DEEP + 0.03), z, z + 0.09, "steelwork")
    for z in (8.72, 9.42):
        o.iron.turned(x, y, [(0.066, z), (0.10, z), (0.10, z + 0.10), (0.066, z + 0.10)], "steelwork", 20)
        for k in (-1, 1):
            o.iron.tube([(x + k * 0.07, y, z + 0.05), (x + k * 0.34, -2.54, z + 0.05)], 0.018, "steelwork", 8)
    o.iron.tube([(x + 0.075, y - 0.05, 13.28), (x + 0.10, y - 0.06, 10.6), (x + 0.085, y - 0.07, 8.35)], 0.005, "cloth", 6)
    o.iron.tube([(x + 0.07, y - 0.10, 8.42), (x + 0.07, y - 0.15, 8.35), (x + 0.07, y - 0.10, 8.28)], 0.009, "steelwork", 6)


class Sub:
    """A stretch of another path, measured from its own start."""

    def __init__(self, path, a, b):
        self.path, self.a, self.length, self.closed = path, a, b - a, False

    def map(self, s, z, d=0.0):
        return self.path.map(self.a + s, z, d)

    def cuts(self, s0=0.0, s1=None, step=2.5):
        s1 = self.length if s1 is None else s1
        return [round(s - self.a, 6) for s in self.path.cuts(self.a + s0, self.a + s1, step)]


def wing(o, side):
    """The low range in front, its rounded inner end and the end wing. side -1 is the left one."""
    left = side < 0
    top, z0, z1 = (3.47, 1.93, 2.67) if left else (3.05, 1.50, 2.25)
    joint, tip = (-18.30, -11.20) if left else (18.04, 12.64)
    gate_x = (-23.20, -21.30) if left else (21.0, 23.0)
    base = 1.10 if left else 0.75
    high = 4.77 if left else 4.55
    out, r_end = side * 33.75, 1.725
    # Low range and end wing.
    if left:
        path = Path(("line", (joint, MAIN), (-30.30, MAIN)), ("line", (-30.30, MAIN), (-30.30, 3.70)), ("arc", (-32.025, 3.70), r_end, 0, 180),
                    ("line", (-33.75, 3.70), (-33.75, FRONT)), ("line", (-33.75, FRONT), (joint, FRONT)))
        front, x_of = 4, lambda x: path.at[4] + x + 33.75
    else:
        path = Path(("line", (joint, FRONT), (33.75, FRONT)), ("line", (33.75, FRONT), (33.75, 3.70)), ("arc", (32.025, 3.70), r_end, 0, 180),
                    ("line", (30.30, 3.70), (30.30, MAIN)), ("line", (30.30, MAIN), (joint, MAIN)))
        front, x_of = 0, lambda x: path.at[0] + x - joint
    lo, hi = min(joint, out), max(joint, out)
    holes = []
    # Strip lights between the two string lines, broken at the passage. Sashes are drawn at the ends only.
    spans = [(-33.58, -31.75), (-31.40, -28.95), (-28.60, -26.15), (-25.80, -23.60), (-20.90, -18.65)] if left else \
            [(18.40, 20.60), (23.75, 26.10), (26.45, 29.05), (29.40, 31.45), (31.80, 33.58)]
    for k, (a, b) in enumerate(spans):
        holes.append(deep_window(o, path, x_of((a + b) / 2), z0, b - a, z1 - z0, 3, 3, blind=(None, 0.5, None, None, 0.35)[k], frame=False, d=-0.2))
    for u, v in ((lo, gate_x[0]), (gate_x[1], hi)):         # The sill line is drawn across the passage; it stops here so that people can pass.
        band(o, path, x_of(u), x_of(v), z0 - 0.09, 0.09, 0.11)
    band(o, path, x_of(lo), x_of(hi), z1, 0.09, 0.15)
    # The passage through to the yard, with a low iron gate.
    a, b = gate_x
    mid = (a + b) / 2
    way = 2.67 if left else 2.25
    holes.append(rect(x_of(mid), -0.02, b - a, way))
    back = (lambda x: path.at[0] + joint - x) if left else (lambda x: path.at[4] + 30.30 - x)
    holes.append(rect(back(mid), -0.02, b - a, way))
    for k in range(3):
        x = side * (19.6 if k == 0 else 25.6 + 2.6 * (k - 1))
        holes.append(deep_window(o, path, back(x), 1.2, 1.7, 1.25, 2, 3, curtain=0.4, frame=False))
        band(o, path, back(x) - 0.95, back(x) + 0.95, 1.11, 0.09, 0.11)
    end = 3 if left else 1
    for u in (2.6, 5.4, 8.4):
        s = path.at[end] + (u if left else 10.69 - u)
        holes.append(deep_window(o, path, s, z0, 1.9, z1 - z0, 3, 3, frame=False))
        band(o, path, s - 1.05, s + 1.05, z0 - 0.09, 0.09, 0.11)
    o.walls.wall(path, 0.32, -0.2, top, holes, back="inside", step=4)
    o.trims.profile(path, [(-0.36, top), (0.07, top), (0.07, top + 0.012), (0.10, top), (0.10, top + 0.09), (-0.36, top + 0.115)], "trim")
    for u, v, seed in (((x_of(lo) if left else 0), x_of(a), 11), (x_of(b), x_of(hi), 12)):
        cut = Sub(path, u, v)
        ashlar(o.stones, cut, -0.12, base - 0.05, "rubble", seed + side, 0.05, 0.016, swell=0.022)
        o.stones.block(path, u, v, base - 0.05, base, 0.075, 0.0, "stone")
    s0, s1 = (path.at[3] - 3, path.at[4]) if left else (path.at[1], path.at[1] + 13)
    cut = Sub(path, s0, s1)
    ashlar(o.stones, cut, -0.12, base - 0.05, "rubble", 21 + side, 0.05, 0.016, swell=0.022)
    o.stones.block(path, s0, s1, base - 0.05, base, 0.075, 0.0, "stone")
    plan = Polygon(outline(path)).buffer(-0.04, join_style=2)
    room = plan.difference(box(a - 0.14, -9, b + 0.14, 0))
    o.floors.slab(room, 0.02, 0.24, "hall", under="inside")
    o.floors.slab(plan, top - 0.55, top - 0.33, "roof", under="inside")
    for x in (a - 0.12, b + 0.12):
        face = [(x, MAIN - 0.31), (x, FRONT + 0.31)] if x < mid else [(x, FRONT + 0.31), (x, MAIN - 0.31)]
        o.walls.wall(Path.poly(face[::-1] if x < mid else face[::-1]), 0.12, -0.2, top - 0.55, back="inside")
    o.stones.slab(box(a + 0.01, FRONT - 0.02, b - 0.01, MAIN + 0.02), -0.12, 0.015, "stone")
    iron_gate(o, path, x_of(a), x_of(b), 1.50)
    for x in ((-32, -27.4, -19.8) if left else (32, 27.4, 19.6)):
        o.globe(x, (FRONT + MAIN) / 2, top - 0.55, 0.45, 0.14)
    for x in (side * 24.6, side * 30.2):
        o.inner.wall(Path.poly([(x, MAIN - 0.33), (x, FRONT + 0.33)]), 0.1, 0.24, top - 0.55, face="inside", back="inside")
    o.pipe(path, back(side * 29.6), 0, top - 0.06)
    # Raised box with three round vents at the far right end.
    if not left:
        e = Path.poly([(29.20, FRONT + 0.001), (33.749, FRONT + 0.001), (33.749, MAIN), (29.20, MAIN)], closed=True)
        vents = [disc(1.05 + 1.25 * k, 3.40 + 0.02, 0.235, 40) for k in range(3)]
        o.walls.wall(e, 0.24, top + 0.10, 3.88, vents, back="inside")
        o.trims.slab(box(29.10, FRONT - 0.10, 33.85, MAIN + 0.10), 3.88, 3.98, "trim")
        o.floors.slab(box(29.4, FRONT + 0.22, 33.55, MAIN - 0.2), top - 0.3, top + 0.12, "roof")
        for k in range(3):
            c = 1.05 + 1.25 * k
            o.panes.panel(e, disc(c, 3.42, 0.225, 32), -0.10, -0.104, "glass", "glass", "glass", "glass")
            o.wood.panel(e, disc(c, 3.42, 0.234, 40).difference(disc(c, 3.42, 0.20, 40)), -0.07, -0.12, "steelwork", "steelwork", "steelwork", "steelwork")
            for q in (box(c - 0.21, 3.411, c + 0.21, 3.429), box(c - 0.009, 3.21, c + 0.009, 3.63)):
                o.wood.panel(e, q, -0.085, -0.115, "steelwork", "steelwork", "steelwork", "steelwork")
    # The taller block with its quarter-round inner end.
    r = FRONT - MAIN
    r = abs(r)
    if left:
        path = Path(("line", (joint, MAIN + 0.02), (joint, FRONT)), ("line", (joint, FRONT), (tip - r, FRONT)), ("arc", (tip - r, MAIN), r, -90, 0))
        lights = [(path.at[1] + (-17.27 - joint), path.at[1] + (-14.70 - joint)), (path.at[1] + (-14.44 - joint), path.at[2] + 1.62)]
        z, h = 1.87, 1.06
    else:
        path = Path(("arc", (tip + r, MAIN), r, 180, 270), ("line", (tip + r, FRONT), (joint, FRONT)), ("line", (joint, FRONT), (joint, MAIN + 0.02)))
        lights = [(path.at[1] - 2.62, path.at[1] - 1.30), (path.at[1] - 1.02, path.at[1] + 1.30)]
        z, h = 1.55, 1.06
    holes = []
    for a, b in lights:
        s, w = (a + b) / 2, b - a
        holes.append(deep_window(o, path, s, z, w, h, 3, 4, frame=False, curtain=0.35 if w > 2 else None))
    a, b = lights[0][0], lights[-1][1]
    band(o, path, a - 0.12, b + 0.12, z - 0.09, 0.09, 0.13)
    band(o, path, a - 0.12, b + 0.12, z + h, 0.09, 0.17)
    o.walls.wall(path, 0.36, -0.2, high, holes, back="inside", step=3)
    o.trims.profile(path, [(-0.40, high), (0.09, high), (0.09, high + 0.012), (0.12, high), (0.12, high + 0.11), (-0.40, high + 0.14)], "trim")
    s0, s1 = (path.at[1], path.length) if left else (0, path.at[2])
    ashlar(o.stones, Sub(path, s0, s1), -0.12, base - 0.05, "rubble", 31 + side, 0.05, 0.016, swell=0.022)
    o.stones.block(path, s0, s1, base - 0.05, base, 0.075, 0.0, "stone")
    pts = outline(path) + [(tip, MAIN), (joint, MAIN)]
    plan = Polygon(pts).buffer(0).buffer(-0.04, join_style=2)
    o.floors.slab(plan, 0.02, F, "hall", under="inside")
    o.floors.slab(plan, high - 0.60, high - 0.36, "roof", under="inside")
    o.globe(side * 15.2, -5.4, high - 0.6, 0.6, 0.16)
    for x in (tip + side * 0.4, joint):
        pass


def iron_gate(o, path, s0, s1, high):
    """Two sheeted leaves in a frame of flats, one left ajar."""
    w = (s1 - s0) / 2 - 0.02
    f = "steelwork"
    for k in (0, 1):
        hinge = s0 + 0.03 if k == 0 else s1 - 0.03
        turn = 0 if k == 0 else radians(38)
        a, n = path.map(hinge, 0, -0.16), 1 if k == 0 else -1
        along = path.map(hinge + n * 0.5, 0, -0.16) - a
        along.normalize()
        inward = path.map(hinge, 0, -1.16) - a
        inward.normalize()
        u = along * cos(turn) + inward * sin(turn)
        leaf = Path.poly([tuple(a)[:2], tuple(a + u * w)[:2]])
        o.wood.panel(leaf, box(0, 0.07, leaf.length, high), 0.004, -0.004, f, f, f, f)
        for q in (box(0, 0.07, 0.05, high), box(leaf.length - 0.05, 0.07, leaf.length, high), box(0.05, 0.07, leaf.length - 0.05, 0.13), box(0.05, high - 0.06, leaf.length - 0.05, high),
                  box(0.05, 0.78, leaf.length - 0.05, 0.83)):
            o.wood.panel(leaf, q, 0.022, -0.022, f, f, f, f)
        for i in range(1, 6):
            v = leaf.length * i / 6
            o.wood.block(leaf, v - 0.012, v + 0.012, 0.13, high - 0.06, 0.012, 0.0035, f)
        for i in range(12):
            for v in (0.10, high - 0.03):
                c = leaf.map(leaf.length * (i + 0.5) / 12, v, 0.024)
                o.iron.tube([c, leaf.map(leaf.length * (i + 0.5) / 12, v, 0.031)], 0.008, f, 6)
        o.iron.tube([leaf.map(0, 0.02, 0.0), leaf.map(0, high + 0.03, 0.0)], 0.018, f, 10)


def forecourt(o):
    """Planted beds and the paved way to the portal, from the 1934 plan."""
    beds = [box(-33.7, -17.2, -22.5, -8.0), box(22.0, -17.2, 33.7, -8.0),
            box(-20.2, -17.2, -13.2, -8.0).difference(Point(-13.2, -17.2).buffer(2.0, 24)), box(12.4, -17.2, 19.6, -8.0).difference(Point(12.4, -17.2).buffer(2.0, 24)),
            box(-3.9, -17.2, -2.5, -9.4), box(2.5, -17.2, 3.9, -9.4)]
    for q in beds:
        o.beds.slab(q.difference(q.buffer(-0.14, join_style=2)), -0.15, 0.12, "stone")
        o.beds.slab(q.buffer(-0.13, join_style=2), -0.15, 0.06, "bed")
        r = q.buffer(-0.42, join_style=2)
        pts = list(r.exterior.simplify(0.03).coords)[:-1]
        if not Polygon(pts).exterior.is_ccw:
            pts.reverse()
        o.hedge(pts, 0.36, 0.45, closed=True)
        o.border(r.buffer(-0.35), 0.06)
    o.beds.slab(box(-2.49, -17.2, 2.49, -5.4), -0.15, 0.045, "slabs")


TREES = [(-32.6, -9.8), (-32.6, -12.8), (-32.6, -15.9), (-29.8, -15.9), (-26.6, -15.9), (-23.7, -15.9), (-23.7, -12.8), (-23.7, -9.8),
         (-19.2, -9.8), (-19.2, -12.8), (-19.0, -15.8), (-16.4, -15.9), (-14.4, -9.8), (-14.4, -12.9), (-3.2, -10.6), (-3.2, -13.4), (-3.2, -16.2),
         (3.2, -10.6), (3.2, -13.4), (3.2, -16.2), (13.4, -9.8), (13.6, -12.8), (16.2, -15.8), (18.4, -15.8), (18.5, -9.8), (18.5, -12.2),
         (23.0, -9.8), (23.0, -12.8), (23.0, -15.8), (26.0, -15.8), (28.8, -15.8), (32.6, -9.6), (32.6, -12.4), (32.6, -15.6)]


def build(key="regina"):
    mats = common()
    mats.update(wall=M.plaster("Barracks white render", "e9e4d8"), trim=M.plaster("Barracks trim", "ded7c8", grain=0.6, dust=0.3),
                steelwork=M.paint("Dark green-black iron", "20262a", 0.42, 0.3), rubble=M.stone("Barracks rubble", "a3957c", "7b6d58"),
                mortar=M.plaster("Lime mortar", "b9ad95", dust=0), darkstone=M.stone("Dark portal stone", "55524d", "3d3b38", rough=0.55, scale=1.4),
                staff=M.paint("White staff", "ddd9cc", 0.35), slabs=M.surface("Cement paving", "precast_stone_paving", "c5b9a1", 0.7, 0.6, 0.006))
    o = Works("Caserma Regina", mats)
    o.dark = Body("Portal", o.group, 0.004)
    o.stones = Body("Rubble base and steps", o.group, 0.006)
    o.beds = Body("Forecourt beds • 1934 plan", o.group, 0.008)
    main_block(o)
    wing(o, -1)
    wing(o, 1)
    forecourt(o)
    arredi.regina(o.group, F)
    return o.group, mats, o.make() + [settle(b.make(mats)) for b in (o.dark, o.stones, o.beds)]
