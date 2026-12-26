"""The powder depot at Merikia, in the valley behind the bay, as it stood new: the northern magazines, the rails, and the tunnel's mouths.

Local axes are the study's grid moved to E 1500, N -4450: x east, y north. Heights are in metres above the sea.

* The navy's own sheet, "Polveriera di Mericia, piano d'insieme", 1:1000 (General State Archives of Greece), fitted to four sheds that
  still stand, with misses of 0.4 to 3.2 m. From it come the banks of earth round each magazine, the one gap through which the rails run
  in, the line down to the pier, the stream between its walls, and tunnel 18 with its mouths among the magazines.
* AIAL describes four large sheds of concrete, partly cut into the slope and ringed with the spoil.
* The mouth of the tunnel, now the war museum, has been measured from photographs (pipeline/atlas/merikia.py): a ring of brick 2.24 m
  clear, springing at 1.57 m, between pale piers, with folding steel gates.
* The lamp posts are of the type that survives at Merikia: a tapered shaft of concrete on a foot, one capped glass on top.

(inferred) The heights, doors, windows and roof of the magazines, the size of the rails, the wagons and their load, the fire buckets, the
words on the walls, the trees. The museum's sign is left off. The valley floor follows today's survey, smoothed.
"""

import random
from math import atan2, cos, pi, radians, sin

import numpy as np
import shapely
from mathutils import Matrix
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import stage
import materials as M
from gonia import begin, end
from kit import Path, arch, quoins, rect

AT, TURN = (1500.0, -4450.0), 0.0
MAIN = [(29.5, 90.0), (29.6, 68.0), (29.5, 50.0), (26.9, 26.3), (24.4, 12.7), (18.4, -11.1), (14.2, -26.3), (9.8, -40.0), (5.7, -51.8), (0.1, -68.7), (-1.1, -82.3), (4.9, -99.0)]
SPUR = [(16.55, -18.2), (18.15, -11.4), (18.2, -4.0), (16.6, 4.0), (14.9, 11.0), (14.1, 18.0), (14.1, 26.0), (14.1, 36.0)]
WEST = [(37.2, 90), (39.6, 66), (41.0, 51.7), (41.4, 31.3), (38.8, 17.8), (30.3, 0.8), (22.6, -16.1), (18.6, -33.1), (16.2, -50.1), (17.4, -70.4), (24.4, -101)]
EAST = [(43.4, 90), (46.0, 66), (47.6, 51.7), (47.4, 29.7), (43.7, 12.7), (34.7, -4.3), (27.4, -19.5), (23.2, -38.2), (21.2, -53.5), (22.4, -73.8), (29.5, -101)]
# Each magazine: its middle, the turn of its long side from north, the crest of its bank, and the foot of the slope outside
NORTH = dict(mid=(8.9, 29.6), turn=0.0, crest=[(3.0, 21.6), (3.0, 40.2), (17.2, 40.2), (17.2, 21.6)], foot=[(1.0, 13.6), (1.0, 48.0), (24.2, 48.8), (24.4, 12.6), (16.0, 13.2)])
SOUTH = dict(mid=(-7.6, -28.0), turn=-23.0, crest=[(-16.8, -34.5), (-9.4, -17.2), (3.6, -22.8), (-3.8, -40.2)], foot=[(-19.7, -35.1), (-11.2, -15.3), (-0.4, -11.4), (12.8, -16.3), (0.4, -50.6), (-9.0, -46.0)])
HALF, LONG, EAVES, BANK = 3.85, 7.40, 4.10, 3.30
GAP = (HALF - 0.75, HALF + 1.95)                     # where the bank opens, in the magazine's own axes
MOUTH, OUT = (-4.3, -2.4), 118.0                    # the tunnel's mouth between the two magazines, and the bearing it looks along


def fall(x, y):
    """The valley floor, which drops towards the sea."""
    return 13.35 + 0.036 * np.clip(y, -110, 100)


def spin(points, mid, turn):
    c, s = cos(radians(turn)), sin(radians(turn))
    return [(mid[0] + c * x - s * y, mid[1] + s * x + c * y) for x, y in points]


def smooth(points, step=0.5):
    """A line drawn through the points without corners."""
    p = np.array(points, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.arange(0, s[-1], step)
    m = np.empty_like(p)
    m[1:-1] = (p[2:] - p[:-2]) / (s[2:] - s[:-2])[:, None]
    m[0], m[-1] = (p[1] - p[0]) / (s[1] - s[0]), (p[-1] - p[-2]) / (s[-1] - s[-2])
    k = np.clip(np.searchsorted(s, t, "right") - 1, 0, len(p) - 2)
    h = (s[k + 1] - s[k])[:, None]
    u = ((t - s[k]) / (s[k + 1] - s[k]))[:, None]
    return (2 * u ** 3 - 3 * u ** 2 + 1) * p[k] + (u ** 3 - 2 * u ** 2 + u) * h * m[k] + (-2 * u ** 3 + 3 * u ** 2) * p[k + 1] + (u ** 3 - u ** 2) * h * m[k + 1]


def concrete():
    return dict(quoin=M.stone("Corner stones", "a99d86", "8f8470"), fair=M.plaster("Fair concrete", "b7ae9c", rough=0.92, grain=1.3, dust=0.35), frame=M.plaster("Concrete frame", "c3baa8", rough=0.9, grain=1.0, dust=0.30), slab=M.surface("Roof concrete", "granular_concrete", "b3a996", 0.6, 0.6, 0.004),
                steel=M.paint("Grey-green steel", "56645a", 0.45, 0.25), dark=M.paint("Tarred foot", "3a3833", 0.8), red=M.paint("Fire red", "9c2a20", 0.35, 0.2), black=M.paint("Stencil black", "23221f", 0.7),
                white=M.paint("Enamel plate", "ece8dc", 0.22), copper=M.paint("Lightning copper", "6f8a78", 0.5, 0.7), floor=M.surface("Platform cement", "gravel_concrete", "ada38f", 0.6, 0.6, 0.003), galv=M.paint("Cowl zinc", "9aa09f", 0.42, 0.8))


def magazine(number):
    """A shed of reinforced concrete: frames every three metres, panels between, a low roof with cowls, iron doors to the rails."""
    from customs import lettering
    o = begin(f"Magazine {number}", **concrete())
    w, l = HALF, LONG
    path = Path.poly([(-w, -l), (w, -l), (w, l), (-w, l)], closed=True)
    c = path.at
    holes = []

    def doors(s, z, wide, high):
        """Two iron leaves with ribs, on strap hinges."""
        holes.append(rect(s, z, wide, high))
        o.trims.panel(path, rect(s, z, wide + 0.36, high + 0.18).difference(rect(s, z - 1, wide - 0.002, high + 1)), 0.05, -0.02, "frame", "frame", "frame", "frame")
        for k in (-1, 1):
            a, b = sorted((s + k * 0.008, s + k * wide / 2))
            o.iron.block(path, a, b, z + 0.02, z + high - 0.01, -0.10, -0.14, "steel")
            for q in (z + 0.02, z + high * 0.36, z + high * 0.68, z + high - 0.10):
                o.iron.block(path, a, b, q, q + 0.08, -0.075, -0.10, "steel")
            for q in (a, b - 0.08):
                o.iron.block(path, q, q + 0.08, z + 0.02, z + high - 0.01, -0.07, -0.10, "steel")
            for q in (z + 0.30, z + high - 0.42):
                o.iron.tube([path.map(s + k * (wide / 2 - 0.02), q, -0.045), path.map(s + k * (wide / 2 - 0.02), q + 0.18, -0.045)], 0.022, "steel", 10)
        o.iron.block(path, s - 0.42, s + 0.42, z + 1.14, z + 1.19, -0.05, -0.07, "iron")
        o.iron.block(path, s - 0.05, s + 0.05, z + 1.05, z + 1.17, -0.03, -0.07, "iron")
    south, east = c[0] + w, c[1] + l
    doors(south, 0.02, 2.30, 2.70)
    for y in (-3.0, 3.0):
        doors(east + y, 0.62, 2.10, 2.30)
        o.trims.block(path, east + y - 1.5, east + y + 1.5, 3.22, 3.34, 0.95, -0.02, "frame")
    # High windows with iron shutters, one to a bay
    for side, spots in ((east, (-6.0, 0.0, 6.0)), (c[3] + l, (-6.0, -3.0, 0.0, 3.0, 6.0)), (c[2] + w, (-2.2, 2.2))):
        for y in spots:
            holes.append(rect(side + y, 2.85, 1.10, 0.62))
            o.iron.block(path, side + y - 0.545, side + y + 0.545, 2.855, 3.465, -0.12, -0.15, "steel")
            for k in range(4):
                o.iron.block(path, side + y - 0.50, side + y + 0.50, 2.93 + k * 0.13, 2.98 + k * 0.13, -0.09, -0.12, "steel")
    o.walls.wall(path, 0.22, -0.8, EAVES, holes, "fair", "fair", "frame", "frame")
    # The frame, standing out from the panels
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4)):
        run = (c[b] if b < 4 else path.length) - c[a]
        n = 5 if run > 10 else 2
        for k in range(n + 1):
            q = c[a] + run * k / n
            lo, hi = (q, q + 0.30) if k == 0 else (q - 0.30, q) if k == n else (q - 0.17, q + 0.17)
            if any(h.buffer(0.02).intersects(box(lo, 0.5, hi, 2)) for h in holes):
                continue
            o.trims.block(path, lo, hi, -0.6, EAVES - 0.36, 0.10, -0.02, "frame")
        o.trims.block(path, c[a], c[a] + run, EAVES - 0.36, EAVES, 0.10, -0.02, "frame")
    o.foot(path, 0.42, "dark", 0.02, gaps=[(south - 1.32, south + 1.32)], z0=-0.6)
    # Roof: two slopes in one slab with a dripping edge, cowls along the ridge
    e, rise = 0.55, 0.62
    for k in (-1, 1):
        x0, x1 = 0.0, k * (w + e)
        p = [(x0, -l - e, EAVES + rise + 0.16), (x1, -l - e, EAVES + 0.10), (x1, l + e, EAVES + 0.10), (x0, l + e, EAVES + rise + 0.16)]
        q = [(x, y, z - 0.16) for x, y, z in p]
        o.walls.face(p if k > 0 else p[::-1], "slab")
        o.walls.face(q[::-1] if k > 0 else q, "frame")
        for i, j in ((0, 1), (1, 2), (2, 3)):
            f = [q[i], q[j], p[j], p[i]]
            o.walls.face(f if k > 0 else f[::-1], "frame")
    for y in (-l, l):                                       # the gables under it
        side = -1 if y < 0 else 1
        f = [(-w, y, EAVES), (w, y, EAVES), (0, y, EAVES + rise)]
        o.walls.face(f if side < 0 else f[::-1], "fair")
    for y in (-4.6, 0.0, 4.6):
        z = EAVES + rise + 0.14
        o.iron.turned(0, y, [(0.20, z - 0.05), (0.17, z + 0.02), (0.17, z + 0.42), (0.22, z + 0.42), (0.22, z + 0.46), (0.17, z + 0.46), (0.17, z + 0.50), (0, z + 0.50)], "galv", 24)
        o.iron.turned(0, y, [(0, z + 0.56), (0.33, z + 0.56), (0.34, z + 0.59), (0.05, z + 0.74), (0, z + 0.75)], "galv", 28)
        for k in range(3):
            t = 2 * pi * k / 3
            o.iron.tube([(0.16 * cos(t), y + 0.16 * sin(t), z + 0.44), (0.16 * cos(t), y + 0.16 * sin(t), z + 0.60)], 0.012, "galv", 6)
    for y in (-l + 0.15, l - 0.15):                         # lightning rods and their straps
        o.iron.tube([(0, y, EAVES + rise), (0, y, EAVES + rise + 2.4)], 0.016, "copper", 8)
        o.iron.turned(0, y, [(0, EAVES + rise + 2.36), (0.02, EAVES + rise + 2.38), (0.002, EAVES + rise + 2.66)], "copper", 8)
    # Platform along the rails
    o.plinth.slab(box(w + 0.02, -l + 0.6, w + 0.62, l - 0.6), -0.6, 0.60, "floor", "fair")
    o.plinth.slab(box(-1.45, -l - 1.3, 1.45, -l - 0.02), -0.6, 0.0, "floor", "fair")
    # Words and number, and what stands ready in case of fire
    lettering(o.trims, path, "VIETATO FUMARE", south, 3.02 + 900, 900, 0.102, 0.26, "red", step=1.5)
    lettering(o.trims, path, number, south + 2.62, 2.10 + 900, 900, 0.102, 0.62, "black")
    for k in range(4):
        x = -2.75 + k * 0.34 - 0.35
        o.iron.turned(x, -l - 0.30, [(0, 1.02), (0.085, 1.02), (0.135, 1.30), (0.142, 1.30), (0.142, 1.312), (0.125, 1.312), (0.09, 1.10), (0, 1.10)], "red", 20)
        o.iron.tube([(x - 0.13, -l - 0.30, 1.30)] + [(x + 0.13 * cos(t), -l - 0.30, 1.30 + 0.17 * sin(t)) for t in np.linspace(pi, 0, 9)], 0.005, "iron", 6)
        o.iron.tube([(x, -l - 0.08, 1.50), (x, -l - 0.30, 1.50), (x, -l - 0.30, 1.47)], 0.008, "iron", 6)
    return end(o)


def portal():
    """The mouth of the tunnel: its face is y = 0, looking towards -y. The ring, the piers, the gates, and the first metres of the vault."""
    o = begin("Mouth of the tunnel", **concrete(), rubble=stage.rubble("Depot rubble", ("a3977f", "94886f", "b0a48b", "8a7d66", "9d8d72", "7d715d"), "aca089", 0.24), brick=M.stone("Ring brick", "a05d47", "74402f", rough=0.88, scale=2.2), joint=M.plaster("Lime joint", "cdc3ae", 0.95),
              pale=M.plaster("Portal render", "d9d1c0", rough=0.92, grain=1.1, dust=0.35))
    spring, r, half, high = 1.57, 1.12, 2.08, 3.50
    face = Path.poly([(-half, 0), (half, 0)])
    hole = arch(half, -0.02, 2 * 1.39, spring)
    o.walls.panel(face, box(0, -0.5, 2 * half, high).difference(hole).difference(box(half - 1.39, -1, half + 1.39, 0)), 0.0, -0.42, "pale", "pale", "pale", "frame")
    o.trims.block(face, -0.08, 2 * half + 0.08, high, high + 0.16, 0.10, -1.70, "frame")
    # Two rings of voussoirs and the jambs below them
    n = 30
    for row, a in enumerate((r, r + 0.135)):
        for k in range(n):
            t0, t1 = pi * k / n + 0.006, pi * (k + 1) / n - 0.006
            q = Polygon([(half + a * cos(t0), spring + a * sin(t0)), (half + (a + 0.127) * cos(t0), spring + (a + 0.127) * sin(t0)), (half + (a + 0.127) * cos(t1), spring + (a + 0.127) * sin(t1)), (half + a * cos(t1), spring + a * sin(t1))])
            o.plinth.panel(face, q, 0.035, -0.30, "brick", "brick", "brick", "brick")
    back = Polygon([(half + 1.385 * cos(t), spring + 1.385 * sin(t)) for t in np.linspace(0, pi, 60)] + [(half + 1.125 * cos(t), spring + 1.125 * sin(t)) for t in np.linspace(pi, 0, 60)])
    o.walls.panel(face, back, 0.022, -0.31, "joint", "joint", "joint", "joint")
    for k in (-1, 1):
        a, b = sorted((half + k * r, half + k * 1.385))
        for j in range(21):
            z = j * spring / 21
            o.plinth.block(face, a + (0.003 if j % 2 else 0), b, z + 0.005, z + spring / 21 - 0.005, 0.035, -0.30, "brick")
        o.walls.block(face, a + 0.006, b - 0.004, -0.4, spring, 0.022, -0.31, "joint")
    # The bore: rubble to the springing, brick above, lamps down the crown. Each side is walked so that its face looks into the bore and its thickness lies in the hill.
    long = 9.0
    for k in (-1, 1):
        side = Path.poly([(k * r, long), (k * r, 0.30)] if k > 0 else [(k * r, 0.30), (k * r, long)])
        o.inner.wall(side, 0.3, -0.2, spring, face="rubble", back="rubble")
    m = 40
    for i in range(m):
        t0, t1 = pi * i / m, pi * (i + 1) / m
        o.inner.face([(r * cos(t0), 0.28, spring + r * sin(t0)), (r * cos(t0), long, spring + r * sin(t0)), (r * cos(t1), long, spring + r * sin(t1)), (r * cos(t1), 0.28, spring + r * sin(t1))], "brick")
    o.inner.face([(-r, long, -0.1), (r, long, -0.1), (r, long, spring + r), (-r, long, spring + r)], "dark")
    o.plinth.slab(box(-r - 0.02, -1.6, r + 0.02, long), -0.4, 0.0, "floor", "fair")
    # Gates folded back against the piers
    for k in (-1, 1):
        leaf = Path.poly([(k * 1.14, -0.05), (k * 1.50, -1.13)] if k > 0 else [(k * 1.50, -1.13), (k * 1.14, -0.05)])
        w = leaf.length
        o.iron.block(leaf, 0, w, 0.05, 2.55, 0.013, -0.013, "steel")
        for z in (0.05, 0.92, 1.70, 2.49):
            o.iron.block(leaf, 0, w, z, z + 0.06, 0.035, -0.035, "steel")
        for s in (0, w - 0.05):
            o.iron.block(leaf, s, s + 0.05, 0.05, 2.55, 0.035, -0.035, "steel")
    # Wing walls that hold the hill back, falling as the slope falls
    for k in (-1, 1):
        a, b = (k * half, 0.0), (k * (half + 1.9), -6.2)
        wing = Path.poly([a, b] if k > 0 else [b, a])
        l = wing.length
        steps_ = 9
        quoins(o.trims, wing, -0.45, high - 0.10 - 2.55 * 8 / 9, "quoin", 0.45, k < 0, 4 + k, joint="fair")
        for j in range(steps_):
            f0, f1 = j / steps_, (j + 1) / steps_
            z = high - 0.10 - 2.55 * (f0 if k > 0 else 1 - f1)
            o.walls.block(wing, l * f0, l * f1, -0.8, z, 0.0, -0.45, "rubble")
            o.trims.block(wing, l * f0 - 0.01, l * f1 + 0.01, z, z + 0.09, 0.05, -0.50, "frame")
    return end(o)


def sentry():
    """A sentry box of boards under a pitched cap, in the grey-green of the services. Its open front looks along -y. (inferred)"""
    o = begin("Sentry box")
    o.mats.update(green=M.paint("Sentry grey-green", "6a7363", 0.55), inside=M.boards("Sentry boards", "wood_table_001", "8b7253", 0.7), zinc=M.paint("Sentry zinc", "8d9391", 0.45, 0.8))
    w, d, high = 0.46, 0.90, 2.12
    walls_ = Path.poly([(w, 0), (w, d), (-w, d), (-w, 0)])
    n = 21
    for k in range(n):                                     # boards on the slant would be finer work; these run level, a hand high
        z0, z1 = 0.08 + (high - 0.08) * k / n, 0.08 + (high - 0.08) * (k + 1) / n
        o.wood.block(walls_, 0, walls_.length, z0 + 0.002, z1 - 0.002, 0.0, -0.022, "green")
    front = Path.poly([(-w, 0), (w, 0)])
    hole = arch(w, -0.1, 0.64, 1.62)
    o.wood.panel(front, box(0, 0.08, 2 * w, high).difference(hole), 0.012, -0.012, "green", "inside", "green", "green")
    o.wood.cube(-w + 0.02, 0.02, 0.04, w - 0.02, d - 0.02, 0.08, "inside")
    peak = [(0, d / 2, high + 0.42)]
    e = 0.09
    rim = [(-w - e, -e, high), (w + e, -e, high), (w + e, d + e, high), (-w - e, d + e, high)]
    for i in range(4):
        o.iron.face([rim[i], rim[(i + 1) % 4], peak[0]], "zinc")
    o.iron.face(rim[::-1], "zinc")
    for a, b in ((-w, 0.06), (w - 0.07, 0.06), (-w, d - 0.13), (w - 0.07, d - 0.13)):
        o.wood.cube(a, b, -0.05, a + 0.07, b + 0.07, 0.05, "inside")
    return end(o)


def lamp(o, x, y, z, high=3.9):
    """The surviving type: an octagonal shaft of concrete that narrows upwards, on a square foot, one glass with a cap."""
    b = o.trims
    for r0, r1, z0, z1, n, turn in ((0.21, 0.185, -0.2, 0.44, 4, pi / 4), (0.112, 0.074, 0.44, high, 8, pi / 8)):
        ring = [[(x + r * cos(turn + 2 * pi * k / n), y + r * sin(turn + 2 * pi * k / n), z + h) for k in range(n)] for r, h in ((r0, z0), (r1, z1))]
        for k in range(n):
            j = (k + 1) % n
            b.face([ring[0][k], ring[0][j], ring[1][j], ring[1][k]], "frame")
        b.face(ring[1], "frame")
    t = z + high
    o.iron.turned(x, y, [(0.085, t - 0.02), (0.085, t + 0.05), (0.060, t + 0.08), (0.060, t + 0.20), (0.10, t + 0.23), (0.10, t + 0.25), (0, t + 0.25)], "galv", 20)
    o.soft.turned(x, y, [(0.085, t + 0.25), (0.120, t + 0.36), (0.125, t + 0.44), (0.150, t + 0.46), (0.165, t + 0.60), (0.190, t + 0.62), (0.195, t + 0.68), (0, t + 0.68)], "opal", 28)
    o.iron.turned(x, y, [(0.215, t + 0.67), (0.215, t + 0.69), (0.15, t + 0.80), (0.075, t + 0.86), (0.06, t + 0.90), (0.02, t + 0.93), (0, t + 0.93)], "galv", 28)


def ballast(o, p, up, beds=()):
    """The bed of broken stone under a line of rails. Where it lies within the bed of a line laid before it, it dips under that one."""
    d = np.gradient(p, axis=0)
    d /= np.hypot(*d.T)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    r = np.random.default_rng(7)
    under = np.zeros(len(p))
    for q in beds:
        far = np.array([np.hypot(*(np.asarray(q) - c).T).min() for c in p])
        under = np.maximum(under, 0.05 * np.clip((0.75 - far) / 0.35, 0, 1))
    rows = []
    for a, h in ((-1.02, -0.17), (-0.82, -0.060), (-0.62, -0.016), (-0.46, -0.010), (-0.30, -0.012), (0.0, -0.014), (0.30, -0.012), (0.46, -0.010), (0.62, -0.016), (0.82, -0.060), (1.02, -0.17)):
        q = p + n * (a + r.uniform(-0.03, 0.03, len(p)) * (abs(a) > 0.5))[:, None]
        rows.append([(x, y, up(x, y) + h + g - u) for (x, y), g, u in zip(q, r.uniform(-0.006, 0.006, len(p)), under)])
    for one, two in zip(rows, rows[1:]):
        for i in range(len(p) - 1):
            o.soft.face([one[i], two[i], two[i + 1], one[i + 1]], "ballast")
    # Loose stones on the bed, some of them kicked up on to the sleepers. The rails themselves stay clear.
    corner = [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    side = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
    for _ in range(int(150 * 0.35 * len(p))):
        i, a = int(r.integers(0, len(p))), float(np.clip(r.normal(0, 0.48), -0.95, 0.95))
        if abs(abs(a) - 0.30) < 0.055 or under[i] > 0.01:
            continue
        x, y = p[i] + n[i] * a + d[i] * r.uniform(-0.18, 0.18)
        size = r.uniform(0.011, 0.030) * (0.6 if abs(a) < 0.5 else 1.0)
        z = up(x, y) - 0.012 - max(0.0, abs(a) - 0.62) * 0.22 + size * 0.25
        w = r.uniform(0, 6.28)
        c, q = np.cos(w) * size, np.sin(w) * size
        v = [(x + (c * e * r.uniform(0.7, 1.3) - q * f * r.uniform(0.6, 1.0)), y + (q * e * r.uniform(0.7, 1.3) + c * f * r.uniform(0.6, 1.0)), z + g * size * r.uniform(0.5, 0.8)) for e, f, g in corner]
        for t in side:
            o.soft.face([v[k] for k in t], "ballast")


def kept(p, d, n, k, gauge, others, later):
    """Where a rail runs, along a track's middle p: the stretches of it that stand, as pairs of places counted in points of p, and the open blade's shift.

    Where it crosses a rail of another track both leave the flange of the wheels its passage, 45 mm wide, on the inner side of the rail they cross.
    Where two tracks part, their rails lie together: only the first of the two is laid, and the blade of the later one lies closed against it on one
    side and stands 45 mm open on the other."""
    fine = np.arange(0, len(p) - 1 + 1e-6, 0.03)
    i = np.minimum(fine.astype(int), len(p) - 2)
    f = (fine - i)[:, None]
    q = p[i] * (1 - f) + p[i + 1] * f + (n[i] * (1 - f) + n[i + 1] * f) * k * gauge / 2
    stand, shift = np.ones(len(fine), bool), np.zeros(len(fine))
    half = gauge / 2
    for other, after in zip(others, later):
        way = LineString(other)
        s = shapely.line_locate_point(way, shapely.points(q))
        a, b = (shapely.get_coordinates(shapely.line_interpolate_point(way, np.clip(s + e, 0, way.length))) for e in (-0.05, 0.05))
        t = (b - a) / np.maximum(np.hypot(*(b - a).T), 1e-9)[:, None]
        v = t[:, 0] * (q - (a + b) / 2)[:, 1] - t[:, 1] * (q - (a + b) / 2)[:, 0]
        on = (s > 0.02) & (s < way.length - 0.02)
        same = np.sign((d[i] * t).sum(1))                     # the two may have been drawn from opposite ends
        w, own = np.abs(v), np.sign(v) * same == np.sign(k)
        # A rail that has crossed over to the other side of a track goes through the rail there. One still on its own side is parting from its fellow.
        stand &= ~(on & ~own & (w > half - 0.063) & (w < half - 0.018))
        if after:
            middle = shapely.distance(way, shapely.points(p[i] * (1 - f) + p[i + 1] * f))
            joined = np.flatnonzero(middle < 0.025)
            if len(joined):
                stand[: joined[-1] + 1] = False
            stand &= ~(on & own & (np.abs(w - half) < 0.030))
            if k < 0:
                blade = on & own & (w < half - 0.030) & (w > half - 0.12)
                shift = np.where(blade, 0.045 * (w - (half - 0.12)) / 0.09, shift)
    edge = np.flatnonzero(np.diff(np.r_[False, stand, False].astype(int)))
    return [(fine[a], fine[b - 1]) for a, b in zip(edge[::2], edge[1::2]) if fine[b - 1] - fine[a] > 0.15], fine, shift


def track(o, line, up, gauge=0.60, others=(), later=()):
    """Light rails on pressed steel sleepers, half sunk in ballast. others are the middle lines of the tracks it meets; later says which of them were laid first."""
    p = smooth(line, 0.35)
    ballast(o, p, up, [w for w, after in zip(others, later) if after])
    d = np.gradient(p, axis=0)
    d /= np.hypot(*d.T)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    z = np.array([up(*q) for q in p])
    for k in (-1, 1):
        stretches, fine, shift = kept(p, d, n, k, gauge, others, later)
        for s0, s1 in stretches:
            at = np.unique(np.r_[s0, np.arange(np.ceil(s0 + 0.01), s1, 1.0), s1])
            i = np.minimum(at.astype(int), len(p) - 2)
            f = (at - i)[:, None]
            mix = lambda c: c[i] * (1 - f) + c[i + 1] * f
            m_, c_, y = mix(n), mix(p), mix(z[:, None])[:, 0]
            q = c_ + m_ * (k * gauge / 2 - k * np.interp(at, fine, shift))[:, None]
            for w, z0, z1 in ((0.030, 0.0, 0.012), (0.006, 0.010, 0.060), (0.018, 0.055, 0.072)):
                a, b = q - m_ * w, q + m_ * w
                ring = lambda j: [(*a[j], y[j] + z1), (*b[j], y[j] + z1), (*b[j], y[j] + z0), (*a[j], y[j] + z0)]
                for j in range(len(at) - 1):
                    A, B, F, E = ring(j)
                    D, C, G, H = ring(j + 1)
                    o.iron.face([B, A, D, C], "worn")
                    o.iron.face([A, E, H, D], "rail")
                    o.iron.face([F, B, C, G], "rail")
                o.iron.face(ring(0), "rail")
                o.iron.face(ring(len(at) - 1)[::-1], "rail")
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    first = [LineString(w) for w, after in zip(others, later) if after]
    for s in np.arange(0.3, run[-1], 0.62):                   # each at its own place on the curve, square to it
        on = lambda c: np.array([np.interp(s, run, v) for v in c.T])
        c, t, lie = on(p), on(d), float(np.interp(s, run, z))
        if any(w.distance(shapely.Point(c)) < 0.16 for w in first):   # where two tracks still lie together one row of sleepers carries both
            continue
        t /= np.hypot(*t)
        m = np.array([-t[1], t[0]])
        quad = [c + m * a + t * b for a, b in ((-0.48, -0.065), (0.48, -0.065), (0.48, 0.065), (-0.48, 0.065))]
        o.iron.slab(Polygon([tuple(v) for v in quad]), lie - 0.06, lie + 0.004, "rail")
        for a in (-gauge / 2, gauge / 2):                      # a clip and a bolt on each side of each rail
            for k in (-0.048, 0.048):
                e = c + m * (a + k)
                o.iron.slab(Polygon([tuple(e + m * u + t * v) for u, v in ((-0.020, -0.022), (0.020, -0.022), (0.020, 0.022), (-0.020, 0.022))]), lie, lie + 0.018, "rail")
                o.iron.slab(Polygon([tuple(e + m * 0.012 * cos(w * pi / 3) + t * 0.012 * sin(w * pi / 3)) for w in range(6)]), lie + 0.016, lie + 0.034, "rail")
    return p, z


def pose(p, z, near):
    """How a truck stands on a track: p and z are what track() gives back, near a point beside the place. Both axles rest on the rails, on a
    slope and in a bend. After the reviewer's railseat.py."""
    q = np.column_stack((p, z))
    run = np.r_[0, np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()]
    s = np.clip(run[int(np.hypot(*(np.asarray(p) - near).T).argmin())], 0.5, run[-1] - 0.5)
    rear, front = (np.array([np.interp(s + a, run, v) for v in q.T]) for a in (-0.48, 0.48))
    along = (front - rear) / np.linalg.norm(front - rear)
    across = np.array([-along[1], along[0], 0]) / np.hypot(*along[:2])
    rise = np.cross(along, across)
    m = Matrix(np.column_stack((along, across, rise)).tolist()).to_4x4()
    m.translation = (front + rear) / 2 + (0, 0, 0.072) - rise * 0.072        # its treads are 72 mm above its own zero
    return m


def wagon(load=0, seed=1):
    """A flat truck for the light railway, with packing cases on it. Its wheels stand on z = 0.072, along x."""
    from customs import crate, palette
    r = random.Random(seed)
    o = begin("Flat truck")
    o.mats.update(rail=M.paint("Rail steel", "4a4038", 0.6, 0.6), planks=M.boards("Truck boards", "wood_table_001", "7d664a", 0.7), paint=M.paint("Truck grey", "5d625c", 0.5, 0.3), deal=palette()["deal"])
    z = 0.072
    for x in (-0.48, 0.48):
        o.iron.tube([(x, -0.36, z + 0.15), (x, 0.36, z + 0.15)], 0.022, "rail", 10)
        for k in (-1, 1):
            for r0, r1, a, b in ((0, 0.150, 0.275, 0.325), (0, 0.175, 0.262, 0.276)):
                ring = [(x + r1 * cos(2 * pi * i / 28), k * a, z + 0.15 + r1 * sin(2 * pi * i / 28)) for i in range(28)]
                ring2 = [(p[0], k * b, p[2]) for p in ring]
                o.iron.face(ring if k > 0 else ring[::-1], "rail")
                o.iron.face(ring2[::-1] if k > 0 else ring2, "rail")
                for i in range(28):
                    j = (i + 1) % 28
                    f = [ring[i], ring[j], ring2[j], ring2[i]]
                    o.iron.face(f[::-1] if k > 0 else f, "rail")
            o.iron.cube(x - 0.10, k * 0.345 - 0.035, z + 0.08, x + 0.10, k * 0.345 + 0.035, z + 0.26, "paint")
    for k in (-1, 1):
        o.iron.cube(-0.95, k * 0.345 - 0.03, z + 0.26, 0.95, k * 0.345 + 0.03, z + 0.36, "paint")
        o.iron.cube(k * 0.95 - 0.03, -0.45, z + 0.24, k * 0.95 + 0.03, 0.45, z + 0.38, "paint")
        o.iron.cube(k * 1.04 - 0.06, -0.09, z + 0.26, k * 1.04 + 0.06, 0.09, z + 0.35, "rail")
    for k in range(7):
        y = -0.50 + k / 7
        o.wood.cube(-1.0, y + 0.003, z + 0.38, 1.0, y + 1 / 7 - 0.003, z + 0.42, "planks")
    for j in range(load):
        for x, y in ((-0.93, -0.46), (-0.29, -0.45), (0.33, -0.46), (-0.92, 0.03), (-0.30, 0.02), (0.34, 0.03)):
            if j and r.random() < 0.35:
                continue
            crate(o.wood, x + r.uniform(-0.01, 0.01), y, z + 0.42 + j * 0.30, 0.58, 0.42, 0.29, r.uniform(-2, 2))
    return end(o)


def ringed(m, z):
    """Set the ground of a magazine: the bank with its slopes, then the yard inside, then the gap where the rails come in."""
    crest = Polygon(m["crest"])
    foot = Polygon(m["foot"])
    yard = Polygon(spin([(-HALF - 1.15, -LONG - 1.6), (HALF + 2.75, -LONG - 1.6), (HALF + 2.75, LONG + 1.3), (-HALF - 1.15, LONG + 1.3)], m["mid"], m["turn"]))

    def slope(x, y):
        a, b = stage.apart(crest.buffer(0.1), x, y), stage.apart(foot, x, y)
        t = np.clip(np.where(a <= 0, 1.0, -b / np.maximum(-b + a, 1e-6)), 0, 1)
        return fall(x, y) * (1 - t) + (z + BANK) * t
    return foot, slope, yard


def walls(o, m, z, gap):
    """Rubble walls that hold the bank up round the yard, open at the gap."""
    yard = [(-HALF - 1.15, -LONG - 1.6), (-HALF - 1.15, LONG + 1.3), (HALF + 2.75, LONG + 1.3), (HALF + 2.75, -LONG - 1.6)]
    line = Path.poly(spin(yard, m["mid"], m["turn"]))
    o.walls.wall(line, 0.55, z - 1.0, z + BANK + 0.05, face="rubble", back="rubble")
    o.trims.profile(line, [(0.06, z + BANK + 0.05), (0.06, z + BANK + 0.17), (-0.60, z + BANK + 0.17), (-0.60, z + BANK + 0.05)], "frame")
    # The south side, up to the gap, and the splayed wings that lead in
    a, b = gap
    for x0, x1, tip in ((-HALF - 1.15, a, (a - 1.6, -LONG - 9.0)), (HALF + 2.75, b, (b + 1.5, -LONG - 9.0))):
        q = [(x0, -LONG - 1.6), (x1, -LONG - 1.6), tip]
        path = Path.poly(spin(q[::-1] if x0 < x1 else q, m["mid"], m["turn"]))
        inner = abs(x1 - x0)
        l = path.length
        quoins(o.trims, path, z - 1.6, z + BANK + 0.05 - (BANK - 0.35) * (1 - l / 30 / (l - inner)), "quoin", 0.50, x0 < x1, 11, joint="fair")
        cuts = np.linspace(0, l, 16)
        for u, v in zip(cuts, cuts[1:]):
            far = ((u + v) / 2 if x0 < x1 else l - (u + v) / 2)
            wing = max(0.0, (l - inner - far) / (l - inner)) if far < l - inner else 0.0
            top = z + BANK + 0.05 - (BANK - 0.35) * wing
            low = z - 1.0 - 0.6 * wing
            o.walls.block(path, u, v, low, top, 0.0, -0.50, "rubble")
            o.trims.block(path, u - 0.005, v + 0.005, top, top + 0.11, 0.05, -0.55, "frame")


def scene(view=None):
    import life
    import ships
    from customs import crate, palette
    s = stage.Stage(AT, TURN, title="Merikia")
    eye = (7.4, -9.4) if view == "tunnel" else (18.9, -23.5)
    way = atan2(MOUTH[1] - eye[1], MOUTH[0] - eye[0]) if view == "tunnel" else radians(117.0)
    look = (eye[0] + 40 * cos(way), eye[1] + 40 * sin(way))
    s.face(eye, look, 48)
    # The floor of the valley, between the foot of the hill and the far bank of the stream
    s.level(Polygon([(-1, -100), (0, -52), (13, -17), (1.5, -10.5), (3, 8), (6, 14), (24, 14), (24.4, 49), (6, 50), (8, 95), (62, 95), (60, 30), (52, 0), (40, -30), (36, -100)]), fall, 7.0, rough=0.06)
    s.level(unary_union([LineString(smooth(MAIN)).buffer(1.3), LineString(smooth(SPUR)).buffer(1.6), Polygon([(-1.0, -4.5), (3.5, -10.0), (16, -14), (17.0, 4), (12, 13.5), (3, 9)]).buffer(-1.2)]), None, 1.0, "trod")
    banks = []
    for m in (NORTH, SOUTH):
        z = float(fall(*m["mid"])) + 0.05
        foot, slope, yard = ringed(m, z)
        s.level(foot, slope, 1.6)
        banks.append((m, z, yard))
    for m, z, yard in banks:
        s.level(yard.buffer(0.18, join_style=2), z - 0.03, 0.42, "built")
        gate = Polygon(spin([(GAP[0] - 0.12, -LONG - 1.4), (GAP[1] + 0.12, -LONG - 1.4), (GAP[1] + 1.75, -LONG - 10.0), (GAP[0] - 1.85, -LONG - 10.0)], m["mid"], m["turn"]))
        s.level(gate, lambda x, y: fall(x, y) + 0.0, 0.42, "trod")
    # The tunnel's mouth, in a cutting
    zm = float(fall(*MOUTH)) + 0.10
    turn = -OUT + 180.0                                      # the face looks along OUT
    c, d = cos(radians(turn)), sin(radians(turn))

    def shoulder(x, y):
        """The ground behind the wing walls: level with their tops, and up the hill behind the face."""
        out = d * (x - MOUTH[0]) - c * (y - MOUTH[1])
        return zm + np.where(out > 0, np.clip(3.45 - out * 2.55 / 6.2, 0.55, 3.45), 3.52 + np.clip(-out - 1.80, 0, 20) * 0.62)          # the hill begins to climb behind the coping, which covers the first 1.7 m
    s.level(Polygon(spin([(-5.6, 9.0), (5.6, 9.0), (5.6, -6.6), (-5.6, -6.6)], MOUTH, turn)), shoulder, 4.0)
    cut = Polygon(spin([(-2.1, 0.12), (2.1, 0.12), (4.05, -6.3), (-4.05, -6.3)], MOUTH, turn))
    s.level(cut, lambda x, y: zm - 0.04 + 0 * x, 0.36, "trod")
    s.level(Polygon(spin([(-3.6, -5.5), (3.6, -5.5), (4.6, -9.5), (-4.6, -9.5)], MOUTH, turn)), lambda x, y: zm - 0.04 + (fall(x, y) - zm) * 0.6, 1.4, "trod")
    bore = Polygon(spin([(-1.3, -0.2), (1.3, -0.2), (1.3, 0.62), (-1.3, 0.62)], MOUTH, turn))
    s.cut.append(bore)
    # The stream in its walls
    bed = Polygon(WEST + EAST[::-1])
    s.level(bed.buffer(-0.12), lambda x, y: fall(x, y) - 1.75, 0.45, "trod", rough=0.10)
    s.level(unary_union([LineString(smooth(q)).buffer(0.95) for q in (MAIN, SPUR)]), lambda x, y: fall(x, y) - 0.10, 0.5, "trod")
    s.land(eye, mat=stage.ground(("a08f73", "93856c")))
    s.keep(bore, cut, bed)
    for k in (-1, 1):                                        # nothing grows out of the wing walls or their corner stones
        s.keep(Polygon(spin([(k * 2.02, 0.1), (k * 2.75, 0.1), (k * 4.65, -6.5), (k * 3.92, -6.5)], MOUTH, turn)))
    o = begin("Depot", **concrete(), rubble=stage.rubble("Depot rubble", ("a3977f", "94886f", "b0a48b", "8a7d66", "9d8d72", "7d715d"), "aca089", 0.24), rail=ships.plate("Rail brown", "4b3e35", 0.8, 0.9, 6, 3), worn=M.paint("Rail top", "8d8a84", 0.28, 0.95), ballast=M.surface("Ballast", "stadium_limestone_gravel_floor", "8a8071", 1.2, 1.6, 0.015, 1.4), opal=M.paint("Unlit glass", "dfe2dc", 0.15))
    for m, z, _ in banks:
        s.put(magazine("7")[0], *m["mid"], z, turn=m["turn"])
        walls(o, m, z, GAP)
    s.put(portal()[0], *MOUTH, zm, turn=turn)
    # Stream walls with a coping, a hand's breadth above the ground
    for line, side in ((WEST, 1), (EAST, -1)):
        p = smooth(line, 1.6)
        path = Path.poly([tuple(q) for q in (p if side > 0 else p[::-1])])
        marks = np.linspace(0, path.length, int(path.length / 1.6))
        for u, v in zip(marks, marks[1:]):
            x, y, _ = path.map((u + v) / 2, 0, 0)
            top = float(fall(x, y)) + 0.22
            o.walls.block(path, u, v, top - 2.3, top, 0.0, -0.45, "rubble")
            o.trims.block(path, u + 0.004, v - 0.004, top, top + 0.10, 0.04, -0.49, "frame")
    up = lambda x, y: float(fall(x, y)) + 0.03
    ways = [MAIN, SPUR, [(0.1, -68.7), (-1.0, -60.0), *spin([(HALF + 1.35, q) for q in (-LONG - 8.0, -LONG, LONG - 1)], SOUTH["mid"], SOUTH["turn"])]]
    drawn = [smooth(w, 0.35) for w in ways]
    laid = []
    for i, way in enumerate(ways):
        laid.append(track(o, way, up, others=[w for j, w in enumerate(drawn) if j != i], later=[j < i for j in range(3) if j != i]))
    x, y = 15.2, -17.4
    z = up(x, y)
    o.iron.slab(box(x - 0.55, y - 0.10, x + 0.9, y + 0.10), z - 0.05, z + 0.03, "rail")
    # The lever of the points lies over to one side under its weight, a black disc with a white face.
    o.iron.tube([(x - 0.30, y, z + 0.05), (x - 0.66, y, z + 0.46), (x - 0.80, y, z + 0.62)], 0.015, "black", 10)
    o.iron.tube([(x - 0.56, y - 0.055, z + 0.345), (x - 0.56, y + 0.055, z + 0.345)], 0.115, "black", 24)
    o.iron.tube([(x - 0.56, y - 0.058, z + 0.345), (x - 0.56, y + 0.058, z + 0.345)], 0.075, "frame", 24)
    o.iron.turned(x - 0.30, y, [(0.07, z + 0.03), (0.07, z + 0.09), (0.03, z + 0.12), (0, z + 0.12)], "rail", 16)
    for x, y in ((22.6, 6.0), (26.4, 34.0), (12.2, -20.5), (28.6, 62.0), (5.4, 11.8)):
        lamp(o, x, y, float(fall(x, y)))
    s.put(end(o)[0])
    # Trucks pushed as far as the turnout, and one at the platform
    spur = smooth(SPUR, 0.35)
    for y, load, seed in ((-3.2, 2, 3), (-0.6, 1, 4)):
        s.put(wagon(load, seed)[0], pose=pose(*laid[1], spur[int(np.abs(spur[:, 1] - y).argmin())]))
    s.put(wagon(1, 8)[0], pose=pose(*laid[0], (14.1, 17.0)))
    bx, by = spin([(3.0, -6.9)], MOUTH, turn)[0]
    s.put(sentry()[0], bx, by, float(fall(bx, by)) + 0.03, turn=turn + 8)
    # Cases waiting in the yard, some still on their battens
    r = random.Random(12)
    o2 = begin("Cases")
    o2.mats.update(palette())
    for x, y, high in ((11.2, 6.6, 2), (11.9, 6.8, 3), (12.6, 6.6, 1), (11.3, 7.4, 1), (12.1, 7.6, 2), (10.4, 6.0, 1)):
        for k in range(high):
            crate(o2.wood, x + r.uniform(-0.02, 0.02), y + r.uniform(-0.02, 0.02), up(x, y) + 0.05 + 0.33 * k, 0.62, 0.62, 0.32, r.uniform(-3, 3))
    s.put(end(o2)[0])
    lorry = life.cars(["truck grey"])["truck grey"]
    for q in lorry:
        if not q.users_collection:
            s.group.objects.link(q)
    s.put(lorry, 8.6, 4.4, up(8.6, 4.4), turn=158)
    # The state's flag on a short mast by the mouth
    f = life.flag("state", 1.80, 1.20, 0.60, 61, 6.4, 0)
    for q in f:
        if not q.users_collection:
            s.group.objects.link(q)
    fx, fy = spin([(6.6, -8.2)], MOUTH, turn)[0]
    s.put(f, fx, fy, float(s.height(np.array([fx]), np.array([fy]))[0][0]) - 0.1, turn=20)
    trackbed = unary_union([LineString(q).buffer(0.75) for q in (MAIN, SPUR)])
    s.keep(trackbed, *[b.buffer(0.5) for _, _, b in banks])
    grassy = unary_union([Polygon(m["foot"]).buffer(3) for m in (NORTH, SOUTH)])
    s.meadow(60)
    s.scatter("grass", 26000, 4, 70, (0.18, 0.5), gather=0.4, name="Grass on the banks", where=grassy, trodden=True, seed=12)
    s.keep(grassy)
    s.scatter("rock", 5200, 25, 420, (0.25, 1.1), gather=0.9, name="Rocks", seed=2)
    s.scatter("lentisk", 2600, 26, 620, (0.5, 1.5), gather=0.95, name="Lentisk", seed=3)
    s.carpet(20, 640, 0.75, 180000, seed=4)
    s.scatter("grass", 12000, 20, 75, (0.15, 0.4), gather=0.5, name="Hill grass", seed=7)
    s.scatter("olive", 120, 45, 700, (2.8, 5.0), gather=1.0, name="Wild olives", steepest=0.9, seed=6)
    s.plant("olive", [(-1.0, 12.5), (20.6, 47.0), (22.0, 58.0), (49.0, 8.5), (52.5, 20.0), (53.5, 33.0)], (3.6, 5.2), seed=9)
    return s, dict(main=dict(at=(*eye, float(fall(*eye)) + 0.32 + 1.62), to=(look[0], look[1], float(fall(*eye)) + 0.32 + 1.62 + 2.6), lens=28, day="1938-04-21", hour=8.9, fstop=9),
                   tunnel=dict(at=(7.4, -9.4, zm + 1.62), to=(MOUTH[0] + 0.6, MOUTH[1], zm + 1.95), lens=30, day="1938-04-21", hour=8.6, fstop=8))

