"""The mine and torpedo station at Parteni, on the neck of land between the two northern bays, as it stood in use.

Local axes: x runs along the long sheds, 4 degrees north of east, y to the north, from E -1480, N 2330 on the study's grid.

* Three long pale sheds: a vertical photograph of November 1943 (National Digital Archives of Poland), fitted to the coast with a miss of 9 m,
  gives 83 by 17 m, 49 by 18 m, and 34 by 16 m set across the end. Their shadows say one tall storey and roofs low or flat.
* "Piano regolatore di Parteni-Lero", 1:2000 (General State Archives of Greece), names what they were for: stores for mines, for net gear and
  for detonators, inside one fence with a park for chains, and a track to the mine pier.
* AIAL calls them sheds of masonry for torpedoes, mines and nets.

(inferred) Every opening, the piers between them, the colour, the words over the doors, the height of the roofs, and everything standing in the
yard. About 300 mines were kept here according to the navy's history; those shown are of the common moored kind, round with horns, not a
particular mark.
"""

import random
from functools import cache
from math import cos, pi, radians, sin

import bpy
import numpy as np
from mathutils import Matrix
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import stage
import materials as M
from gonia import begin, end
from kit import Path, casement, ledge, rect
from merikia import concrete, lamp, pose, sentry, smooth, track, wagon

AT, TURN = (-1480.0, 2330.0), 4.0
# West end, south side, length, depth, floor, eaves
MINES = dict(x=-32.3, y=8.9, l=83.0, d=17.0, z=5.70, high=5.20, bays=20, words="DEPOSITO TORPEDINI", number="1")
NETS = dict(x=-27.5, y=-23.8, l=49.0, d=18.0, z=4.10, high=5.90, bays=12, words="DEPOSITO OSTRUZIONI", number="2")
FUSES = dict(x=68.0, y=-2.3, l=16.0, d=34.0, z=6.75, high=3.70, bays=4, words="DETONATORI", number="3")
RAIL = [(-94.0, 26.0), (-84.0, 8.5), (-66.0, 0.2), (-44.0, -0.9), (-20.0, 0.6), (10.0, 1.6), (40.0, 1.6), (60.0, 1.6)]
# Leaves the main line on its own curve: 18 metres of radius to the left, a straight, and 18 to the right.
BRANCH = [(-68.10, 0.73), (-65.17, 0.20), (-62.19, 0.16), (-59.24, 0.61), (-56.41, 1.55), (-53.77, 2.93), (-51.40, 4.74), (-49.34, 6.59), (-47.28, 8.45), (-45.21, 10.30),
          (-43.15, 12.16), (-41.00, 13.96), (-38.59, 15.44), (-35.99, 16.52), (-33.24, 17.18), (-30.42, 17.40), (-27.50, 17.40), (-24.59, 17.40), (-21.67, 17.40), (-18.75, 17.40),
          (-15.83, 17.40), (-12.92, 17.40), (-10.00, 17.40)]


# Where the mines stand before the doors: five by three between the tracks, on a strip of cement
PARK = {(i, j): (-42.6 + 1.45 * i, 4.55 + 1.45 * j) for i in range(5) for j in range(3)}
STRIP = (-43.5, 3.65, -35.9, 8.35)


def yard(x, y):
    """The yard's floor, falling to the south-west as the neck does."""
    return np.interp(y, [-26, -14, 0, 9, 26], [3.9, 4.0, 4.75, 5.55, 5.75]) + np.interp(x, [-120, -75, -35, 50, 100], [-2.9, -2.2, 0.0, 0.35, 1.2])


def shed(g):
    """A long store of rendered masonry between piers of concrete: high steel windows, sliding doors, blind ends with the name over the way in."""
    from customs import lettering
    o = begin("Store " + g["number"], **concrete(), wash=M.plaster("Pale ochre wash", "d8c7a0", rough=0.92, grain=1.1, dust=0.35), pier=M.plaster("Lighter piers", "e5dcc6", rough=0.9, grain=0.9, dust=0.3), base=M.plaster("Grey foot", "9d9482", rough=0.92, grain=1.2, dust=0.4),
              roof=M.surface("Lime-washed roof", "granular_concrete", "cfc7b6", 0.45, 0.6, 0.004), sash=M.paint("Grey sash", "6c7a74", 0.4, 0.2))
    l, d, high = g["l"], g["d"], g["high"]
    path = Path.poly([(0, 0), (l, 0), (l, d), (0, d)], closed=True)
    c = path.at
    holes = []
    pitch = l / g["bays"]
    low = high < 4.5
    sill, tall, wide = (1.30, 1.30, 1.10) if low else (2.75, 1.45, pitch - 1.35)

    def slide(s, w, h, ajar=0.0):
        """A sliding door of boards in an iron frame, hung outside on a rail."""
        holes.append(rect(s, 0, w, h))
        a, b = s - w / 2 - 0.12 - ajar, s + w / 2 + 0.12 - ajar
        o.iron.block(path, s - w * 1.05, s + w / 2 + 0.3, h + 0.16, h + 0.24, 0.17, 0.10, "steel")
        for k in range(5):
            q = s - w * 1.0 + k * (1.5 * w + 0.2) / 4
            o.iron.block(path, q - 0.03, q + 0.03, h + 0.12, h + 0.30, 0.10, -0.02, "steel")
        n = int((b - a) / 0.16)
        for k in range(n):
            o.wood.block(path, a + (b - a) * k / n + 0.002, a + (b - a) * (k + 1) / n - 0.002, 0.04, h + 0.12, 0.125, 0.095, "sash")
        for z in (0.04, h * 0.5, h - 0.02):
            o.iron.block(path, a, b, z, z + 0.12, 0.145, 0.125, "steel")
        for q in (a, b - 0.10):
            o.iron.block(path, q, q + 0.10, 0.04, h + 0.12, 0.146, 0.125, "steel")
        for q in (a + 0.35, b - 0.35):
            o.iron.block(path, q - 0.05, q + 0.05, h, h + 0.27, 0.155, 0.13, "steel")
        o.iron.tube([path.map(b - 0.22, z, 0.19) for z in (1.0, 1.30)], 0.014, "iron", 8)
        o.trims.panel(path, rect(s, 0, w + 0.44, h + 0.22).difference(rect(s, -1, w - 0.002, h + 1)), 0.035, -0.02, "pier", "pier", "pier", "pier")

    ways = dict(south=[c[0] + pitch * (k + 0.5) for k in (() if low else (4, 9, 15) if g["bays"] > 15 else (3, 8))], north=[c[2] + pitch * (k + 0.5) for k in (() if low else (5, 12) if g["bays"] > 15 else (3, 8))])
    for s in ways["south"] + ways["north"]:
        slide(s, 2.5, 3.1)
    west, east = c[3] + d / 2, c[1] + d / 2
    if low:
        slide(west, 1.5, 2.3)
        for k in (-13, -10, -7, -4, 4, 7, 10, 13):
            holes.append(rect(west + k, sill, wide, tall))
            casement(o.wood, o.panes, path, west + k, sill, wide, tall, 2, 3, -0.10, "sash", None, 0.022, 0.05, 0.035)
            ledge(o.trims, path, west + k - wide / 2 - 0.08, west + k + wide / 2 + 0.08, sill - 0.09, 0.07, 0.09, "pier")
    else:
        slide(west, 3.4, 3.7, ajar=2.1 if g["number"] == "2" else 0.0)
        slide(east, 3.4, 3.7)
        for end_ in (west, east):                          # three tall lights either side
            for k in (-1, 1):
                for j in range(3):
                    s = end_ + k * (3.65 + j * 1.15)
                    holes.append(rect(s, 1.15, 0.62, 3.10))
                    casement(o.wood, o.panes, path, s, 1.15, 0.62, 3.10, 1, 7, -0.12, "sash", None, 0.022, 0.05, 0.03)
                o.trims.block(path, end_ + k * 4.80 - 1.62, end_ + k * 4.80 + 1.62, 1.03, 1.15, 0.07, -0.05, "pier")
                o.trims.block(path, end_ + k * 4.80 - 1.62, end_ + k * 4.80 + 1.62, 4.25, 4.37, 0.16, -0.05, "pier")
    for side in (c[0], c[2]):
        for k in range(g["bays"]):
            s = side + pitch * (k + 0.5)
            if min((abs(s - q) for q in ways["south"] + ways["north"]), default=9) < 0.1:
                if not low:
                    holes.append(rect(s, 3.62, 2.0, 0.62))
                    casement(o.wood, o.panes, path, s, 3.62, 2.0, 0.62, 4, 1, -0.10, "sash", None, 0.022, 0.04, 0.028)
                continue
            holes.append(rect(s, sill, wide, tall))
            casement(o.wood, o.panes, path, s, sill, wide, tall, max(2, round(wide / 0.55)), 3, -0.10, "sash", None, 0.022, 0.05, 0.030)
            ledge(o.trims, path, s - wide / 2 - 0.07, s + wide / 2 + 0.07, sill - 0.09, 0.07, 0.09, "pier")
    o.walls.wall(path, 0.32, -1.6, high, holes, "wash", "wash", "pier", "pier")
    # Piers between the bays on the long sides, and a band below the roof
    for side in (c[0], c[2]):
        for k in range(1, g["bays"]):
            s = side + pitch * k
            o.trims.block(path, s - 0.20, s + 0.20, -1.2, high - 0.42, 0.13, -0.02, "pier")
        o.trims.block(path, side, side + l, high - 0.42, high - 0.10, 0.13, -0.02, "pier")
    for a, b in ((c[0], c[1]), (c[1], c[2]), (c[2], c[3]), (c[3], path.length)):       # corner piers, wider
        o.trims.block(path, a, a + 0.62, -1.2, high - 0.42, 0.13, -0.02, "pier")
        o.trims.block(path, b - 0.62, b, -1.2, high - 0.42, 0.13, -0.02, "pier")
    o.foot(path, 0.55, "base", 0.03, gaps=[(s - 1.5, s + 1.5) for s in ways["south"] + ways["north"]] + [(west - (1.0 if low else 1.95), west + (1.0 if low else 1.95)), (east - 1.95, east + 1.95)], z0=-1.3)
    # Roof: a slab that oversails the long sides; the ends rise as plain stepped walls
    rise = 0.30 if low else 0.95
    e = 0.55
    for y0, y1, z0, z1 in ((-e, d / 2, high - 0.02, high + rise), (d + e, d / 2, high - 0.02, high + rise)):
        p = [(0.02, y0, z0 + 0.14), (l - 0.02, y0, z0 + 0.14), (l - 0.02, y1, z1 + 0.14), (0.02, y1, z1 + 0.14)]
        q = [(x, y, z - 0.14) for x, y, z in p]
        up = y1 > y0
        o.walls.face(p if up else p[::-1], "roof")
        o.walls.face(q[::-1] if up else q, "pier")
        f = [q[0], q[1], p[1], p[0]]
        o.walls.face(f if up else f[::-1], "pier")
    if not low:
        for wall, x in ((c[3], 0), (c[1], l)):             # stepped ends
            for a, b, top in ((0.0, d, high + 0.26), (d * 0.17, d * 0.83, high + 0.78), (d * 0.34, d * 0.66, high + 1.42)):
                o.trims.block(path, wall + a, wall + b, high - 0.42 if a == 0 else top - 0.60, top, 0.06 if a else 0.13, -0.42, "wash" if a else "pier")
                o.trims.block(path, wall + a - 0.05, wall + b + 0.05, top, top + 0.09, 0.17, -0.48, "pier")
            lettering(o.trims, path, g["words"], wall + d / 2, high - 0.30 + 900, 900, 0.135, 0.42, "black", step=1.3)
            lettering(o.trims, path, g["number"], wall + d / 2, high + 0.68 + 900, 900, 0.075, 0.52, "black")
    else:
        for a in (0, 1):
            o.trims.block(path, c[1 + 2 * a], c[1 + 2 * a] + d, high - 0.42, high + 0.36, 0.13, -0.42, "pier")
        lettering(o.trims, path, g["words"], west, 2.72 + 900, 900, 0.045, 0.34, "red", step=1.25)
    n = 3 if low else g["bays"] // 4
    for k in range(n):                                     # cowls along the ridge
        x, z = l * (k + 0.5) / n, high + rise + 0.10
        o.iron.turned(x, d / 2, [(0.24, z - 0.05), (0.21, z + 0.03), (0.21, z + 0.50), (0.26, z + 0.50), (0.26, z + 0.55), (0, z + 0.55)], "galv", 20)
        o.iron.turned(x, d / 2, [(0, z + 0.62), (0.40, z + 0.62), (0.41, z + 0.66), (0.05, z + 0.84), (0, z + 0.85)], "galv", 24)
        for j in range(3):
            t = 2 * pi * j / 3
            o.iron.tube([(x + 0.19 * cos(t), d / 2 + 0.19 * sin(t), z + 0.5), (x + 0.19 * cos(t), d / 2 + 0.19 * sin(t), z + 0.66)], 0.012, "galv", 6)
    for s in ([c[0] + 0.9, c[1] - 0.9, c[2] + 0.9, c[3] - 0.9] + ([c[0] + l / 2 + pitch / 2, c[2] + l / 2 + pitch / 2] if not low else [])):   # rainwater
        o.iron.tube([path.map(s, high - 0.12, 0.42), path.map(s, high - 0.45, 0.20), path.map(s, 0.2, 0.20), path.map(s, 0.05, 0.30)], 0.05, "galv", 12)
    o.plinth.slab(box(0.33, 0.33, l - 0.33, d - 0.33), -0.5, 0.0, "floor", "floor")
    for y in np.arange(1.5, d - 1, 3.0):                   # joists seen through the glass and the open door
        o.inner.cube(0.4, y - 0.09, high - 0.34, l - 0.4, y + 0.09, high - 0.06, "frame")
    o.plinth.slab(box(-1.3, -1.3, l + 1.3, d + 1.3).difference(box(0.02, 0.02, l - 0.02, d - 0.02)), -1.4, -0.03, "floor", "base")
    for s, w in [(c[3] + d / 2, 3.8)] + ([(c[1] + d / 2, 3.8)] if not low else []):      # ramps to the doors
        a, b = path.map(s - w / 2, 0, 1.3), path.map(s + w / 2, 0, 1.3)
        out = path.map(s, 0, 4.4)
        q = [(a[0], a[1], -0.03), (b[0], b[1], -0.03), (out[0] + b[0] - path.map(s, 0, 1.3)[0], b[1], -0.75), (out[0] + a[0] - path.map(s, 0, 1.3)[0], a[1], -0.75)]
        o.plinth.face(q[::-1] if q[0][1] > q[1][1] and q[0][0] < q[2][0] else q[::-1] if q[0][1] < q[1][1] and q[0][0] > q[2][0] else q, "floor")
    return end(o)


@cache
def goods():
    """The things of the yard, each made once: a mine on its sinker, a net float, a length of chain, an anchor, a drum of wire."""
    dark = M.paint("Mine black", "23282a", 0.42, 0.15)
    lead = M.paint("Red lead", "9a4327", 0.6)
    grey = M.paint("Sinker grey", "6f7672", 0.55, 0.2)
    pale = M.paint("Float white", "ddd8ca", 0.5)
    iron = M.paint("Chain iron", "40352d", 0.72, 0.6)
    brass = M.paint("Horn brass", "9a7b3a", 0.35, 0.9)
    wire = M.paint("Drum timber", "8a7657", 0.8)
    rust = M.plaster("Float rust", "6e4630", 0.9, 0.9, 0.3)

    def made(name, build):
        o = begin(name)
        o.mats.update(rust=rust, dark=dark, lead=lead, grey=grey, pale=pale, chain=iron, brass=brass, wire=wire)
        build(o)
        return [q for q in end(o)[0].objects if q.type == "MESH" and len(q.data.vertices)]

    def ball(b, x, y, z, r, mat, n=36, seam=None):
        m = n // 2
        b.turned(x, y, [(r * sin(pi * k / m) if 0 < k < m else 0, z - r * cos(pi * k / m)) for k in range(m + 1)], mat, n)
        if seam:
            b.turned(x, y, [(r - 0.004, z - 0.03), (r + 0.012, z - 0.03), (r + 0.012, z + 0.03), (r - 0.004, z + 0.03)], mat, n)

    def mine(o, coat="dark"):
        r, z = 0.53, 1.12
        ball(o.soft, 0, 0, z, r, coat, 44, True)
        for tilt, ring in ((38, 4), (0, 1)):                # horns: one above, a ring round the shoulder
            for k in range(ring):
                t = 2 * pi * k / ring + pi / 4
                v = np.array([sin(radians(tilt)) * cos(t), sin(radians(tilt)) * sin(t), cos(radians(tilt))])
                p = np.array([0, 0, z]) + v * (r - 0.01)
                o.iron.tube([tuple(p), tuple(p + v * 0.045)], 0.040, coat, 14)
                o.iron.tube([tuple(p + v * 0.04), tuple(p + v * 0.150), tuple(p + v * 0.165)], 0.020, "brass", 10)
        for k in (0, 1):
            o.iron.tube([((r + 0.02) * (1 - 2 * k), 0, z + 0.10), ((r + 0.075) * (1 - 2 * k), 0, z + 0.06), ((r + 0.075) * (1 - 2 * k), 0, z - 0.02), ((r + 0.01) * (1 - 2 * k), 0, z - 0.06)], 0.012, coat, 8)
        # The sinker: an iron box with a cradle, on four small wheels
        o.iron.cube(-0.50, -0.42, 0.16, 0.50, 0.42, 0.52, "grey")
        for x in (-0.50, 0.44):
            o.iron.cube(x, -0.44, 0.14, x + 0.06, 0.44, 0.54, "grey")
        for y in (-0.44, 0.40):
            o.iron.cube(-0.50, y, 0.14, 0.50, y + 0.04, 0.20, "grey")
            o.iron.cube(-0.50, y, 0.48, 0.50, y + 0.04, 0.54, "grey")
        for x, y in ((-0.30, -0.30), (0.30, -0.30), (0.30, 0.30), (-0.30, 0.30)):
            o.iron.tube([(x, y, 0.52), (x * 0.86, y * 0.86, 0.76)], 0.028, "grey", 8)
        for x in (-0.33, 0.33):
            for y in (-0.36, 0.36):
                ring = [(x + 0.11 * cos(2 * pi * i / 20), 0.11 + 0.11 * sin(2 * pi * i / 20)) for i in range(20)]
                f, g_ = [(a, y - 0.03, b) for a, b in ring], [(a, y + 0.03, b) for a, b in ring]
                o.iron.face(f, "chain")
                o.iron.face(g_[::-1], "chain")
                for i in range(20):
                    j = (i + 1) % 20
                    o.iron.face([f[j], f[i], g_[i], g_[j]], "chain")

    def float_(o, coat="lead", band=True):
        ball(o.soft, 0, 0, 0.44, 0.45, coat, 36, True)
        o.iron.tube([(0.07 * cos(t), 0, 0.91 + 0.075 * sin(t)) for t in np.linspace(0, 2 * pi, 17)[:-1]], 0.014, "chain", 8, True)
        if not band:
            return
        o.soft.turned(0, 0, [(0.451 * cos(radians(58)), 0.44 + 0.451 * sin(radians(58))), (0.4535 * cos(radians(50)), 0.44 + 0.4535 * sin(radians(50))), (0.4535 * cos(radians(38)), 0.44 + 0.4535 * sin(radians(38))), (0.451 * cos(radians(30)), 0.44 + 0.451 * sin(radians(30)))][::-1], "pale", 36)

    def chain(o, seed=5, layers=3, tail=(2.6, -0.9)):
        """Studless chain flaked down in a heap, bight over bight, with its end run out over the ground."""
        r = random.Random(seed)
        pts = [(tail[0], tail[1], 0.035), (tail[0] - 0.5, tail[1] + 0.16, 0.035), (tail[0] - 1.0, tail[1] * 0.6, 0.035)]
        for layer in range(layers):
            rows, half = 9 - 2 * layer, 0.95 - 0.17 * layer
            for row in range(rows):
                y, lean, long = (row - (rows - 1) / 2) * 0.115 + r.uniform(-0.03, 0.03), r.uniform(-0.05, 0.05), half * r.uniform(0.78, 1.12)
                xs = np.linspace(-long, long * r.uniform(0.85, 1.1), 15)
                for x in (xs if row % 2 == 0 else xs[::-1]):
                    pts.append((x, y + lean * x + 0.030 * sin(x * r.uniform(2.6, 3.2) + row), 0.035 + 0.062 * layer * (1 - 0.35 * (x / half) ** 2) + 0.010 * r.random()))
        p = np.array(pts)
        run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))])
        gap = 0.105
        for i, s in enumerate(np.arange(0.1, run[-1] - 0.1, gap)):
            q = np.array([np.interp(s, run, p[:, k]) for k in range(3)])
            q2 = np.array([np.interp(s + 0.03, run, p[:, k]) for k in range(3)])
            t = (q2 - q) / np.linalg.norm(q2 - q)
            side = np.cross(t, (0, 0, 1))
            side /= np.linalg.norm(side)
            up = np.cross(side, t)
            a = radians(12 if i % 2 else 78) + r.uniform(-0.25, 0.25)
            v = side * cos(a) + up * sin(a)
            ring = [q + t * ((0.042 if cos(w) > 0 else -0.042) + 0.034 * cos(w)) + v * 0.038 * sin(w) for w in np.linspace(0, 2 * pi, 15)[:-1]]
            o.iron.tube([tuple(k) for k in ring], 0.0125, "chain", 6, True)

    def anchor(o):
        """A stockless anchor lying on its side."""
        o.iron.tube([(0, 0, 0.12), (1.25, 0, 0.09)], 0.055, "chain", 10)
        o.iron.cube(-0.20, -0.36, 0.02, 0.10, 0.36, 0.24, "chain")
        for k in (-1, 1):
            a = [(-0.12, k * 0.36), (0.10, k * 0.36), (0.62, k * 0.30), (0.10, k * 0.18), (-0.12, k * 0.18)]
            o.iron.slab(Polygon(a), 0.05, 0.17, "chain")
        o.iron.tube([(1.25 + 0.10 * cos(t), 0.10 * sin(t), 0.10) for t in np.linspace(0, 2 * pi, 17)[:-1]], 0.02, "chain", 8, True)

    def drum(o):
        """A timber drum of steel wire rope, standing on its rims."""
        n = 40
        for y0, y1, r in ((-0.44, -0.38, 0.62), (0.38, 0.44, 0.62), (-0.38, 0.38, 0.47)):
            mat = "wire" if r > 0.5 else "chain"
            f = [(r * cos(2 * pi * i / n), y0, 0.62 + r * sin(2 * pi * i / n)) for i in range(n)]
            g_ = [(x, y1, z) for x, _, z in f]
            o.wood.face(f, mat)
            o.wood.face(g_[::-1], mat)
            for i in range(n):
                j = (i + 1) % n
                o.wood.face([f[j], f[i], g_[i], g_[j]], mat)
        for k in range(15):
            y = -0.355 + k * 0.0505
            o.iron.tube([(0.478 * cos(t), y, 0.62 + 0.478 * sin(t)) for t in np.linspace(0, 2 * pi, 41)[:-1]], 0.024, "chain", 6, True)
    return dict(mine=made("Mine", mine), primed=made("Mine in red lead", lambda o: mine(o, "lead")), float=made("Net float", float_), white=made("White net float", lambda o: float_(o, "pale")), plain=made("Plain net float", lambda o: float_(o, "grey", False)), old=made("Old net float", lambda o: float_(o, "rust", False)), chain=made("Chain", chain), chain2=made("Chain, second heap", lambda o: chain(o, 9, 4, (-2.9, 1.1))), chain3=made("Chain, small heap", lambda o: chain(o, 14, 2, (1.9, 1.3))), anchor=made("Anchor", anchor), drum=made("Drum", drum))


def lay(s, key, x, y, z, turn=0.0, tilt=0.0, on=Matrix()):
    """Stand a linked copy of one of the goods in the yard. A float that has rolled turns about its own middle and stays on the ground.
    on: the pose of the truck it stands on, if it stands on one."""
    middle = Matrix.Translation((0, 0, 0.44)) if key in ("float", "plain", "white", "old") else Matrix()
    for q in goods()[key]:
        c = bpy.data.objects.new(q.name, q.data)
        s.group.objects.link(c)
        c.matrix_world = on @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z") @ middle @ Matrix.Rotation(radians(tilt), 4, "X") @ middle.inverted()


def fence(o, line, up):
    """Concrete posts with cranked heads, and strands of wire between them."""
    p = np.array(line, float)
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    n = int(run[-1] / 3.0)
    spots = [(np.interp(s, run, p[:, 0]), np.interp(s, run, p[:, 1])) for s in np.linspace(0, run[-1], n + 1)]
    tops = []
    for x, y in spots:
        z = up(x, y)
        o.trims.cube(x - 0.06, y - 0.06, z - 0.5, x + 0.06, y + 0.06, z + 1.95, "frame")
        tops.append((x, y, z))
    for a, b in zip(tops, tops[1:]):
        for h in (0.25, 0.55, 0.85, 1.15, 1.45, 1.75):
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + h - 0.02)
            o.iron.tube([(a[0], a[1], a[2] + h), m, (b[0], b[1], b[2] + h)], 0.0022, "galv", 4)


def railhead(o, line, up, seed):
    """Where the line stops for the time being: the ballast runs out past the rails, with the next sleepers laid on it and spare ones stacked."""
    r = random.Random(seed)
    (x0, y0), (x1, y1) = line[-2], line[-1]
    a = np.arctan2(y1 - y0, x1 - x0)
    at = lambda s, v: (x1 + s * cos(a) - v * sin(a), y1 + s * sin(a) + v * cos(a))
    cols, rows = 26, 9
    grid = []
    for i in range(cols + 1):
        s = -1.2 + 5.6 * i / cols
        half = 1.02 * (1 + 0.10 * sin(2.1 * s + seed)) * max(0.0, min(1.0, (4.4 - s) / 2.2)) ** 0.5
        row = []
        for j in range(rows + 1):
            v = -1 + 2 * j / rows
            p = at(s, v * half)
            row.append((*p, up(*p) - 0.16 + 0.165 * (1 - abs(v) ** 3) * min(1.0, (4.4 - s) / 1.6) + r.uniform(-0.008, 0.008)))
        grid.append(row)
    for i in range(cols):
        for j in range(rows):
            o.soft.face([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], "ballast")

    def sleeper(s, v, z, turn):
        c = at(s, v)
        w = a + turn
        quad = [(c[0] + p * cos(w) - q * sin(w), c[1] + p * sin(w) + q * cos(w)) for p, q in ((-0.065, -0.48), (0.065, -0.48), (0.065, 0.48), (-0.065, 0.48))]
        o.iron.slab(Polygon(quad), z - 0.05, z + 0.004, "rail")
    for k in range(4):
        s = 0.30 + 0.62 * k + r.uniform(-0.03, 0.03)
        sleeper(s, r.uniform(-0.03, 0.03), up(*at(s, 0)) + 0.012, r.uniform(-0.05, 0.05) * (1 + k))
    for k in range(9):                                       # the stack beside the line
        s, v = 1.6 + 0.17 * (k % 3), 1.75
        sleeper(s, v + r.uniform(-0.03, 0.03), up(*at(1.7, v)) + 0.055 * (k // 3 + 1), r.uniform(-0.05, 0.05))


def scene(view=None):
    import life
    s = stage.Stage(AT, TURN, title="Parteni")
    hill = view == "hill"
    eye = (74.0, -108.0) if hill else (-70.0, -4.4)
    aim = (-52.0, 62.0) if hill else (0.0, 0.8)
    s.face(eye, aim, 66)
    stores = (MINES, NETS, FUSES)
    floor = {g["number"]: box(g["x"] - 1.6, g["y"] - 1.6, g["x"] + g["l"] + 1.6, g["y"] + g["d"] + 1.6) for g in stores}
    ground = Polygon([(-104, 30), (-88, 0), (-70, -26), (-30, -33), (30, -31), (62, -12), (90, -8), (90, 36), (56, 33), (-40, 33), (-70, 30)])
    s.level(ground, yard, 9.0, rough=0.02)
    worn = unary_union([LineString([(-86, 10), (-66, 0), (-30, 1.4), (60, 1.6)]).buffer(5.2), box(-46, -20, -30, 24), LineString([(-46, -14), (-68, -14)]).buffer(4), box(-62.5, -12.5, -41.5, 10.5).buffer(1.5)])     # and where the floats and chains are laid out
    s.level(worn, None, 2.6, "trod")
    for g in stores:
        s.level(floor[g["number"]], g["z"] - 0.14, 1.6, "built")
    road = LineString([(-112, -58), (-86, -40), (-40, -33.5), (20, -31), (62, -19), (100, 3), (150, 38)])
    s.level(road.buffer(2.7), lambda x, y: np.maximum(yard(x, y) - 0.25, 1.2) + np.interp(x, [60, 150], [0, 3.0]), 4.0, "trod", rough=0.02)
    beds = unary_union([LineString(q).buffer(0.95) for q in (RAIL, BRANCH)])
    s.level(beds, lambda x, y: yard(x, y) - 0.10, 0.5, "trod")
    if hill:      # no invented crags at the photographer's feet: a slope of scrub and loose stone
        s.level(Point(eye).buffer(85), None, 14.0, "calm")
    s.land(eye, mat=stage.ground(("a89a80", "9a8b73")))
    s.sea()
    up = lambda x, y: float(yard(x, y)) + 0.03
    for g in stores:
        s.put(shed(g)[0], g["x"], g["y"], g["z"])
    o = begin("Yard", **concrete(), rail=M.paint("Rail brown", "6a5646", 0.8, 0.3), worn=M.paint("Rail top", "8d8a84", 0.28, 0.95), ballast=M.surface("Ballast", "stadium_limestone_gravel_floor", "8a8071", 1.2, 1.6, 0.015, 1.4), opal=M.paint("Unlit glass", "dfe2dc", 0.15))
    drawn = [smooth(q, 0.35) for q in (RAIL, BRANCH)]
    main = track(o, RAIL, up, others=[drawn[1]], later=[False])
    spur = track(o, BRANCH, up, others=[drawn[0]], later=[True])
    # The strip the mines stand on, poured in bays that follow the fall of the yard
    stand_up = lambda x, y: float(yard(x, y)) + 0.075
    xs, ys = np.linspace(STRIP[0], STRIP[2], 4), np.linspace(STRIP[1], STRIP[3], 3)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            top = [(x, y, stand_up(x, y)) for x, y in ((a + 0.008, c + 0.008), (b - 0.008, c + 0.008), (b - 0.008, d - 0.008), (a + 0.008, d - 0.008))]
            o.plinth.face(top, "floor")
            for q, w in zip(top, top[1:] + top[:1]):
                o.walls.face([q, (q[0], q[1], q[2] - 0.4), (w[0], w[1], w[2] - 0.4), w], "floor")
    railhead(o, RAIL, up, 5)
    railhead(o, BRANCH, up, 9)
    for x, y in ((-22.0, -4.4), (-6.0, 5.9), (24.0, -2.6), (56.0, 6.0)):
        lamp(o, x, y, float(yard(x, y)), 4.6)
    high = lambda x, y: float(s.height(np.array([x]), np.array([y]))[0][0])
    fence(o, [(-52, 32.5), (62, 32.5), (91, 34)], high)
    fence(o, [(-62, 30), (-78.5, 5.2)], high)
    fence(o, [(-80.5, -4.5), (-70, -24.5), (-30, -29.0), (30, -28), (62, -12), (91, -8)], high)
    s.put(end(o)[0])
    r = random.Random(41)
    # Mines on their sinkers, drawn up on a strip of cement between the two tracks, and none nearer to a track than a loaded truck needs
    for (i, j), (x, y) in PARK.items():
        lay(s, "primed" if i == 4 and j < 2 else "mine", x + r.uniform(-0.02, 0.02), y + r.uniform(-0.02, 0.02), stand_up(x, y), r.uniform(-1.5, 1.5) + 90)
    # The chain park: floats, chain, anchors and drums on the near side
    for i in range(9):
        for j in range(3):
            x, y = -59.5 + i * 1.04 + 0.5 * (j % 2), -9.4 - j * 0.95
            if (i, j) in ((8, 0), (8, 1), (4, 2)):                 # one gone, one rolled out of its rank
                continue
            lay(s, r.choice(("float", "float", "float", "plain", "white", "old")), x + r.uniform(-0.06, 0.06), y + r.uniform(-0.06, 0.06), up(x, y) - 0.02, r.uniform(0, 360), r.uniform(-75, 75))
    lay(s, "float", -50.0, -8.1, up(-50.0, -8.1) - 0.02, 40, 62)
    for key, x, y, t in (("chain", -61.9, -5.7, 12), ("chain2", -58.3, -6.3, -9), ("chain3", -55.2, -5.3, 63), ("chain", -52.6, -6.6, 171)):
        lay(s, key, x, y, up(x, y) - 0.005, t)
    for i in range(4):
        lay(s, "anchor", -48.6 + i * 1.75, -10.6, up(-47, -10.6), 90 + r.uniform(-5, 5))
    for x, y, t in ((-42.2, -6.4, 14), (-40.6, -6.0, 8), (-41.3, -8.0, 95)):
        lay(s, "drum", x, y, up(x, y) - 0.01, t)
    for line, x, load, seed in ((main, -49.0, 0, 3), (main, -46.4, 0, 5), (main, 14.0, 1, 7), (spur, -46.8, 0, 9), (spur, -44.9, 0, 11), (spur, -43.0, 0, 13)):
        stand = pose(*line, line[0][int(np.abs(line[0][:, 0] - x).argmin())])
        s.put(wagon(load, seed)[0], pose=stand)
        if not load:                                         # a mine on the boards of the truck
            lay(s, "mine", 0, 0, 0.492, on=stand)
    s.put(sentry()[0], -77.5, 7.6, high(-77.5, 7.6) - 0.02, turn=-64)
    lorry = life.cars(["truck grey"])["truck grey"]
    for q in lorry:
        if not q.users_collection:
            s.group.objects.link(q)
    s.put(lorry, -31.0, -2.9, up(-31.0, -2.9), turn=176) if hill else s.put(lorry, -1.5, -2.6, up(-1.5, -2.6), turn=4)
    f = life.flag("state", 2.40, 1.60, 0.62, 77, 10.5, 0)
    for q in f:
        if not q.users_collection:
            s.group.objects.link(q)
    s.put(f, -34.6, 4.2, up(-34.6, 4.2) - 0.1, turn=-66)
    s.keep(*floor.values(), worn, road.buffer(2.8), beds, box(-64, -14, -40, 12))
    s.meadow(60)
    s.scatter("rock", 5200, 30, 700, (0.25, 1.2), gather=0.9, name="Rocks", seed=2)
    s.scatter("lentisk", 2200, 30, 800, (0.5, 1.5), gather=0.95, name="Lentisk", seed=3)
    s.carpet(25, 750, 0.7, 180000, seed=4)
    s.scatter("grass", 22000, 15, 170, (0.15, 0.45), gather=0.5, name="Grass", seed=7)
    if hill:
        s.scatter("rock", 420, 4, 95, (0.15, 0.7), gather=0.8, name="Near rocks", seed=12, spread=1.3)
        s.scatter("lentisk", 90, 7, 95, (0.5, 1.3), gather=0.9, name="Near lentisk", seed=13, spread=1.3)
        s.carpet(4, 95, 0.8, 9000, name="Near", seed=14)
    s.scatter("olive", 260, 60, 900, (2.6, 4.6), gather=1.0, name="Olives", steepest=0.8, seed=6)
    s.plant("olive", [(70, -14.5), (77, -11), (84, -14), (92, -9), (58, -26), (48, -36.5), (30, -37.5), (8, -38)], (3.4, 5.0), seed=9)
    z = high(*eye)
    return s, dict(main=dict(at=(*eye, z + 1.65), to=(*aim, z + 1.65 + 3.4), lens=29, day="1938-06-05", hour=17.0, fstop=9),
                   hill=dict(at=(*eye, z + 2.2), to=(*aim, z - 14.5), lens=30, day="1938-04-21", hour=9.3, fstop=9))
