"""The royal customs house at Agia Marina, as Petracco altered it in 1932-33, with the pier before it.

Local axes: x runs along the sea front towards Alinda, y goes from the sea into the building. z = 0 is the pavement at the door.

* The sheet "Progetto per l'ampliamento della Dogana di S. Marina" (Martinoli and Perotti 1999, p. 255) gives plans, fronts, the
  pier and the post office beside it. Its scale is not written. It is read at 19.2 pixels to the metre from the mapped building, and
  the corners of its pier then fall within 0.5 to 2.5 m of the shore as it is today.
* The sheet shows an enlargement that stayed on paper: a long store at the south-west end and a wider upper floor. Both are left out.
  What was built is in the text of p. 254: one more floor, smaller than the ground floor, so that a terrace with a pergola could run
  along the sea front and on over the portico, and a small wing with an outside stair at the other end. "White render all over."
* The photographs on the same page give the arms in maiolica in their moulded frame, a column of the pergola standing on the
  parapet, and the stair wing: a wall with one framed window, an arched door further back, sloping parapets.
* A postcard of 1932 shows the house before the work: one floor, REGIA DOGANA in white letters on a dark frieze, the round arch of the
  portico, and rowing boats lying where the pier would come. A photograph of 2024 beside it ("Leros Then & Now", The Leros Way) shows
  two round-headed openings on the upper floor behind the terrace, and three of the columns still on the parapet. The room that now
  stands over the portico is taken for a later one.
* Recent photographs of the front, not published here, give the splayed arch of the door with its raised band, the door of
  two leaves with three panels each, the fan above it, the peaked window frames, the iron bars and the columns 3.2 m apart.

(inferred) Heights, from the door. How far the upper floor stands back. The timber of the pergola and its vine. The colour of the
joinery: it and the edges are blue today, but the sheet asks for white all over, and the postcard has no dark edges. Green is a guess.
The paving, the boats and the goods.
"""

import random
from math import cos, pi, radians, sin

import bpy
import numpy as np
from mathutils import Matrix
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import stage
import maiolica as tiles
import materials as M
from gonia import begin, end, rooms
from kit import Body, Path, arch, casement, ledge, rect

W0, W1, PORTICO, DEEP = -7.73, 7.70, 4.66, 10.30     # the sea front from end to end, the back of the portico, the depth
BACK = 3.10                                          # how far the upper floor stands back
FLOOR, EDGE, TOP = 4.70, 5.50, 8.45                  # terrace, top of its parapet, top of the upper floor
AXIS = -1.74
AT, TURN = (2699.9, -1036.75), 240.0                  # the middle of the front, on the study's grid. It looks north-west across the bay
LIFT, QUAY = 1.05, -0.12                             # the door above the study's zero, and the quay below the door
COLUMNS = [-7.30, -4.94, -3.34, -0.14, 3.06, 5.20, 7.27]
PIER = [(40, -4.0), (6.07, -4.0), (6.07, -15.9), (-4.35, -15.9), (-4.35, -5.6), (-8.0, -5.6), (-15.8, -11.6), (-19.5, -16.2)]


def band(o, path, z, high=0.17, out=0.075, s0=0.0, s1=None, t=0.42):
    """The plain projecting edge that crowns every wall, painted."""
    o.trims.profile(path, [(-t - 0.03, z), (0.0, z), (out, z + 0.03), (out, z + high - 0.02), (out - 0.02, z + high), (-t - 0.03, z + high)], "band", s0, s1)


def splay(o, path, s, z, wide, spring, inner, low, deep):
    """The door's round-headed recess, wider at the face than at the door."""
    def line(half, up):
        return [(s + half, z)] + [(s + half * cos(pi * k / 28), z + up + half * sin(pi * k / 28)) for k in range(29)] + [(s - half, z)]
    a, b = line(wide / 2, spring), line(inner / 2, low)
    for i in range(len(a) - 1):
        o.walls.face([path.map(*a[i], 0.0), path.map(*a[i + 1], 0.0), path.map(*b[i + 1], -deep), path.map(*b[i], -deep)], "wall")


def panelled(o, path, s, z, w, h, d, rows, mat="blue"):
    """Two leaves of raised panels with white beads, as the door has today."""
    half = w / 2
    for k in (-1, 1):
        c = s + k * half / 2
        leaf = rect(c, z + 0.01, half - 0.008, h - 0.012)
        fields = [rect(c, z + a, half - 0.23, b - a) for a, b in rows]
        o.wood.panel(path, leaf.difference(unary_union(fields)), d + 0.026, d - 0.026, mat, mat, mat, mat)
        for q in fields:
            o.wood.panel(path, q, d + 0.004, d - 0.016, mat, mat, mat, mat)
            o.wood.panel(path, q.buffer(-0.05, join_style=2), d + 0.013, d, mat, mat, mat, mat)
            o.wood.panel(path, q.buffer(0.018, join_style=2).difference(q.buffer(-0.014, join_style=2)), d + 0.036, d, "bead", "bead", "bead", "bead")
    o.wood.block(path, s - 0.022, s + 0.022, z + 0.012, z + h - 0.01, d + 0.040, d, mat)
    c = path.map(s - 0.09, z + 1.05, d + 0.07)
    o.iron.tube([path.map(s - 0.09, z + 1.05, d + 0.02), c, path.map(s - 0.20, z + 1.05, d + 0.07)], 0.011, "brass", 8)
    o.iron.panel(path, rect(s - 0.09, z + 0.93, 0.045, 0.20), d + 0.031, d + 0.024, "brass", "brass", "brass", "brass")


def peaked(o, path, s, z, w, h, seed, wide=0.17, out=0.055):
    """A window with a raised painted frame that rises to a small point in the middle, iron bars, and casements behind."""
    a, b, t = s - w / 2 - wide, s + w / 2 + wide, z + h + wide
    crown = Polygon([(a, z - 0.02), (b, z - 0.02), (b, t), (s + 0.24, t), (s, t + 0.20), (s - 0.24, t), (a, t)])
    o.trims.panel(path, crown.difference(rect(s, z - 1, w - 0.004, h + 1)), out, -0.01, "band", "band", "band", "band")
    ledge(o.trims, path, a - 0.05, b + 0.05, z - 0.12, 0.12, 0.10, "band", into=0.30)
    casement(o.wood, o.panes, path, s, z, w, h, 2, 4, -0.30, "blue", None, 0.026)
    o.beads(path, s, z, w, h, 2, -0.30, "blue")
    if seed % 2:
        for k in (-1, 1):
            o.curtain(path, s + k * w * 0.32, z, w * 0.40, h, -0.46)
    for k in range(6):
        u = s - w / 2 + w * (k + 0.5) / 6
        o.iron.tube([path.map(u, z + 0.005, -0.10), path.map(u, z + h - 0.005, -0.10)], 0.0095, "iron", 8)
    for v in (z + 0.45, z + h * 0.5, z + h - 0.45):
        o.iron.block(path, s - w / 2, s + w / 2, v - 0.016, v + 0.016, -0.094, -0.106, "iron")
    return rect(s, z, w, h)


def maiolica(o, path, s, z, w=0.60, h=0.80):
    """The twelve tiles over the door, set back a little inside a hollow moulded frame, as in the photograph (Martinoli and Perotti 1999, p. 254)."""
    for m in tiles.hang(lambda u, v, d: path.map(s + u, z + v, d), "Arms of the customs house"):
        o.group.objects.link(m)
    hole = rect(s, z - h / 2 - 0.003, w + 0.006, h + 0.006)
    for grow, deep, last in ((0.05, 0.022, 0.0), (0.09, 0.045, 0.05), (0.125, 0.075, 0.09), (0.16, 0.090, 0.125)):
        o.trims.panel(path, hole.buffer(grow, join_style=2).difference(hole.buffer(last, join_style=2)), deep, -0.01, "band", "band", "band", "band")


def column(b, x, y, z, high=1.95, foot=0.255, head=0.205):
    """A plump white column, tapering, with a round moulding under its cap."""
    rows = [(0, z - 0.02), (foot, z - 0.02)] + [(foot + (head - foot) * k / 6 + 0.006 * sin(pi * k / 6), z + (high - 0.22) * k / 6) for k in range(7)]
    b.turned(x, y, rows, "wall", 36)
    a = z + high - 0.22
    b.turned(x, y, [(head, a)] + [(head + 0.045 * sin(pi * k / 6) + 0.012, a + 0.10 * k / 6) for k in range(7)] + [(head + 0.012, a + 0.105), (head + 0.035, a + 0.15), (head + 0.03, a + 0.20), (head - 0.03, a + 0.22), (0, a + 0.225)], "band", 36)


def pergola(o):
    """Round poles on the columns, thinner ones across, and a vine with its first leaves of April."""
    rnd = random.Random(33)
    z = EDGE + 0.17 + 1.95
    jog = lambda k: rnd.uniform(-k, k)

    def pole(a, b, r, mat="pole"):
        n = 8
        pts = [tuple(a[i] + (b[i] - a[i]) * k / n + (jog(0.012) if 0 < k < n else 0) for i in range(3)) for k in range(n + 1)]
        o.wood.tube(pts, r, mat, 10)
        return pts
    front = 0.30
    pole((W0 - 0.35, front, z + 0.06), (W1 + 0.30, front, z + 0.06), 0.062)
    pole((W1 - 0.42, 0.0, z + 0.06), (W1 - 0.42, DEEP + 0.2, z + 0.06), 0.058)
    pole((PORTICO + 0.10, BACK - 0.2, z - 0.10), (PORTICO + 0.10, DEEP, z - 0.10), 0.05)
    lines = []
    for k in range(27):
        x = W0 + 0.2 + (W1 - W0 - 0.5) * k / 26 + jog(0.04)
        far = BACK + 0.05 if x < PORTICO else DEEP - 0.1
        lines.append(pole((x, -0.32 + jog(0.06), z + 0.14), (x, min(far, BACK + 0.4) if x < PORTICO else BACK + 0.6, z + (0.10 if x < PORTICO else 0.14)), rnd.uniform(0.026, 0.036)))
    for k in range(13):
        y = BACK + 0.8 + 0.5 * k
        if y < DEEP - 0.1:
            lines.append(pole((PORTICO - 0.1, y, z - 0.02), (W1 + 0.05, y, z + 0.14), rnd.uniform(0.026, 0.034)))
    # The vine climbs two of the columns and spreads along the poles.
    rng, at, out = np.random.default_rng(1933), [], []
    for x, y in ((W0 + 0.42, 0.42), (3.06, 0.42)):
        p = [(x + 0.24 * cos(0.9 * k), y + 0.05 + 0.24 * sin(0.9 * k), EDGE - 0.8 + (z - EDGE + 0.9) * k / 14) for k in range(15)]
        o.wood.tube(p, 0.028, "vine", 8)
    for k in range(38):
        a = lines[rnd.randrange(len(lines))]
        x, y, h = a[rnd.randrange(len(a))]
        reach = rnd.uniform(1.2, 3.4) * rnd.choice((-1, 1))
        run = [(min(max(x + reach * t, W0 - 0.4), W1 + 0.4), y + 0.35 * sin(5 * t + k), h + 0.05 + 0.03 * sin(9 * t + k)) for t in np.linspace(0, 1, 14)]
        o.wood.tube(run, 0.009, "vine", 6)
        for q in run:
            n = rnd.randint(2, 9)
            at += [np.array(q) + rng.normal(0, (0.10, 0.10, 0.045)) for _ in range(n)]
            out += [np.array((rng.normal(0, 0.5), rng.normal(0, 0.5), 0.8)) for _ in range(n)]
    leaves(o.green, np.array(at), np.array(out), rng)


def leaves(b, at, out, rng, size=(0.07, 0.13)):
    """Young vine leaves, five-pointed, a little folded along the middle."""
    out = out / np.linalg.norm(out, axis=1)[:, None]
    for p, n in zip(at, out):
        s = np.cross(n, rng.normal(0, 1, 3))
        s /= np.linalg.norm(s)
        t, k = np.cross(n, s), rng.uniform(*size)
        shape = [(0, 0), (-0.42, 0.05), (-0.52, 0.42), (-0.26, 0.62), (0, 1.0), (0.26, 0.62), (0.52, 0.42), (0.42, 0.05)]
        pts = [tuple(p + s * u * k + t * v * k + n * abs(u) * 0.28 * k) for u, v in shape]
        b.face([pts[0], pts[1], pts[2], pts[3], pts[4]], "young")
        b.face([pts[0], pts[4], pts[5], pts[6], pts[7]], "young")


def stair(o):
    """The wing at the other end: an outside stair in two flights to an arched door, and a wall with one framed window beside it."""
    A = Path.poly([(-10.35, 1.40), (W0 + 0.02, 1.40)])
    hole = rect(A.length - 1.42, 5.62, 0.86, 1.18)
    o.walls.wall(A, 0.40, -0.3, 7.95, [hole], back="inside")
    o.walls.wall(Path.poly([(-10.35, 8.4), (-10.35, 1.40)]), 0.40, -0.3, 7.95, back="inside", ends=(0, 0.40))
    o.walls.wall(Path.poly([(W0, 8.4), (-10.35, 8.4)]), 0.40, -0.3, 7.95, back="inside", ends=(0, 0.40))
    o.floors.slab(box(-10.33, 1.42, W0, 8.38), 7.35, 7.62, "roof", under="inside")
    o.floors.slab(box(-10.33, 1.42, W0, 8.38), FLOOR - 0.2, FLOOR, "planks", under="inside")
    s = A.length - 1.42
    o.window(A, s, 5.62, 0.86, 1.18, 2, 2, d=-0.20, sill=None, curtain=0.5, mat="blue")
    o.trims.panel(A, rect(s, 5.62, 0.86, 1.18).buffer(0.17, join_style=2).difference(rect(s, 5.62, 0.852, 1.172)), 0.05, -0.01, "wall", "wall", "wall", "wall")
    ring = Path.poly([(W0, 8.4), (-10.35, 8.4), (-10.35, 1.40), (W0, 1.40)])
    band(o, ring, 7.95)
    # The lobby with the arched door
    L = Path.poly([(-12.70, 5.45), (-10.35, 5.45)])
    door = arch(1.36, FLOOR, 1.02, 2.10)
    o.walls.wall(L, 0.35, -0.3, 7.40, [door], back="inside")
    o.walls.wall(Path.poly([(-12.70, 8.4), (-12.70, 5.45)]), 0.35, -0.3, 7.40, back="inside", ends=(0, 0.35))
    o.walls.wall(Path.poly([(-10.35, 8.4), (-12.70, 8.4)]), 0.35, -0.3, 7.40, back="inside", ends=(0, 0.35))
    o.floors.slab(box(-12.68, 5.47, -10.34, 8.38), 6.95, 7.2, "roof", under="inside")
    o.floors.slab(box(-12.68, 5.47, -10.34, 8.38), FLOOR - 0.2, FLOOR, "planks", under="inside")
    band(o, Path.poly([(-10.35, 8.4), (-12.70, 8.4), (-12.70, 5.45), (-10.35, 5.45)]), 7.40)
    panelled(o, L, 1.36, FLOOR, 0.98, 2.08, -0.20, ((0.14, 0.62), (0.74, 1.12), (1.24, 1.94)))
    fan(o, L, 1.36, FLOOR + 2.08, 0.51, -0.20)
    # Two flights, solid underneath, between parapets
    rise, tread = FLOOR / 27, 0.265
    x, z = -8.10, 0.0
    for k in range(12):
        z += rise
        o.plinth.slab(box(x - tread * (k + 1) - 0.0, 0.02, x - tread * k + 0.02, 1.38), -0.3, z, "stone", side="wall")
    x1 = x - 12 * tread
    o.plinth.slab(box(-12.70, 0.02, x1 + 0.01, 1.42), -0.3, z, "stone", side="wall")
    zl = z
    for k in range(15):
        z = zl + rise * (k + 1)
        o.plinth.slab(box(-12.68, 1.40 + tread * k - 0.02, -10.36, 1.40 + tread * (k + 1)), -0.3, min(z, FLOOR), "stone", side="wall")
    guard = 0.86
    front = Path.poly([(-12.95, 0.0), (-7.98, 0.0)])
    u = lambda v: v + 12.95
    o.walls.wall(front, 0.25, -0.3, [(0, zl + guard), (u(x1 - 0.05), zl + guard), (u(x + 0.02), guard + 0.12), (front.length, guard + 0.12)], (), back="wall")
    side = Path.poly([(-12.95, 5.45), (-12.95, 0.0)])
    o.walls.wall(Path.poly([(-12.95, 5.45), (-12.95, 0.25)]), 0.25, -0.3, [(0, FLOOR + guard), (5.45 - 1.4 - 15 * tread, FLOOR + guard), (5.45 - 1.40, zl + guard), (5.20, zl + guard)], (), back="wall")
    for path, line in ((front, [(0, zl + guard), (u(x1 - 0.05), zl + guard), (u(x + 0.02), guard + 0.12), (front.length, guard + 0.12)]), (side, [(0.0, FLOOR + guard), (5.45 - 1.4 - 15 * tread, FLOOR + guard), (5.45 - 1.40, zl + guard), (5.45, zl + guard)])):
        for (s0, z0), (s1, z1) in zip(line, line[1:]):
            if s1 - s0 < 0.02:
                continue
            sec = [(-0.285, -0.004), (0.035, -0.004), (0.045, 0.02), (0.045, 0.075), (0.03, 0.09), (-0.28, 0.09), (-0.295, 0.075), (-0.295, 0.02)]
            a, b = [path.map(s0, z0 + h, d) for d, h in sec], [path.map(s1, z1 + h, d) for d, h in sec]
            n = len(sec)
            for i in range(n):
                o.trims.face([a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]], "band")
            o.trims.face(a[::-1], "band")
            o.trims.face(b, "band")


def fan(o, path, s, z, r, d):
    """The half-round light over a door, with three bars."""
    half = arch(s, z, 2 * r, 0.0)
    o.wood.panel(path, half.difference(arch(s, z + 0.055, 2 * r - 0.11, 0.0)), d + 0.03, d - 0.03, "blue", "blue", "blue", "blue")
    o.panes.panel(path, arch(s, z + 0.04, 2 * r - 0.08, 0.0), d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")
    for w in (45, 90, 135):
        c, t = cos(radians(w)), sin(radians(w))
        a = [(s - 0.016 * t, z + 0.03 + 0.016 * c), (s + 0.016 * t, z + 0.03 - 0.016 * c), (s + (r - 0.04) * c + 0.016 * t, z + (r - 0.04) * t - 0.016 * c), (s + (r - 0.04) * c - 0.016 * t, z + (r - 0.04) * t + 0.016 * c)]
        o.wood.panel(path, Polygon(a), d + 0.022, d - 0.022, "blue", "blue", "blue", "blue")


def house():
    o = begin("Regia Dogana")
    blue = M.paint("Green joinery", "4c6656", 0.46)
    o.mats.update(wall=M.plaster("White limewash", "efebe0", rough=0.93, grain=1.35, dust=0.30), band=M.plaster("Edge limewash", "e9e4d6", rough=0.9, grain=0.8, dust=0.35), blue=blue,
                  bead=M.paint("Pale bead", "7f9482", 0.5), pole=M.plaster("Peeled poles", "8d7a5e", 0.85, 0.7, 0.2), vine=M.plaster("Vine wood", "6a5540", 0.95, 1.0, 0.2), young=young_leaf(),
                  roof=M.plaster("Limewashed roof", "e6e0d2", rough=0.95, grain=1.0, dust=0.5), flags=M.surface("Terrace paving", "precast_stone_paving", "b9ab92", 0.7, 0.5, 0.004))
    path = Path.poly([(W0, 0), (W1, 0), (W1, DEEP), (W0, DEEP)], closed=True)
    u = lambda x: x - W0
    c = path.at
    holes = [arch(u(AXIS), 0.10, 2.02, 2.48, 28)]
    for k, x in enumerate((-5.15, 1.80)):
        holes.append(peaked(o, path, u(x), 0.46, 1.14, 2.38, k))
    holes.append(arch(u((PORTICO + W1) / 2 + 0.05), 0.0, 2.10, 2.45, 28))
    side = [c[1] + v for v in (1.95, 5.15, 8.35)]
    holes += [arch(s, 0.0, 2.30, 2.30, 28) for s in side]
    holes.append(arch(c[2] + 1.55, 0.0, 2.10, 2.45, 28))
    for s in (c[2] + 5.0, c[2] + 12.6):
        holes.append(peaked(o, path, s, 0.95, 1.05, 1.75, 1))
    holes.append(rect(c[2] + 8.8, 0.06, 1.35, 2.45))
    panelled(o, path, c[2] + 8.8, 0.06, 1.33, 2.43, -0.25, ((0.14, 0.70), (0.84, 1.30), (1.44, 2.30)))
    o.walls.wall(path, 0.60, -0.4, EDGE, holes, back="inside")
    band(o, path, EDGE, t=0.60)
    # The door
    s = u(AXIS)
    splay(o, path, s, 0.10, 2.02, 2.48, 1.50, 2.42, 0.46)
    ring = arch(s, 0.10, 2.02 + 0.30, 2.48, 40).difference(arch(s, 0.09, 2.02 + 0.02, 2.49, 40)).difference(box(-99, -9, 99, 2.56))
    o.trims.panel(path, ring, 0.060, -0.01, "band", "band", "band", "band")
    o.wood.panel(path, arch(s, 0.10, 1.52, 2.42, 28).difference(arch(s, 0.05, 1.40, 2.47, 28)), -0.42, -0.50, "blue", "blue", "blue", "blue")
    panelled(o, path, s, 0.12, 1.40, 2.36, -0.47, ((0.14, 0.62), (0.76, 1.20), (1.34, 2.22)))
    o.wood.block(path, s - 0.72, s + 0.72, 2.47, 2.56, -0.42, -0.52, "blue")
    fan(o, path, s, 2.55, 0.69, -0.47)
    o.plinth.slab(box(AXIS - 1.01, -0.02, AXIS + 1.01, 0.60), -0.3, 0.10, "stone")
    for v, r in ((0.20, 0.0),):
        p = path.map(s, 2.48 + 1.01 + 0.10 - 0.16, -0.20)
        o.soft.turned(p.x, p.y, [(0, p.z - 0.075)] + [(0.075 * sin(pi * k / 10), p.z - 0.075 * cos(pi * k / 10)) for k in range(1, 10)] + [(0, p.z + 0.075)], "milk", 20)
    maiolica(o, path, s, 4.42)
    # The portico: its inner wall, floor and flat ceiling
    inner = Path.poly([(PORTICO, DEEP - 0.6), (PORTICO, 0.6)])
    gate = rect(inner.length / 2, 0.06, 1.35, 2.5)
    o.walls.wall(inner, 0.45, -0.3, FLOOR - 0.22, [gate], face="wall", back="inside")
    panelled(o, inner, inner.length / 2, 0.06, 1.33, 2.48, -0.22, ((0.14, 0.70), (0.84, 1.30), (1.44, 2.34)))
    o.floors.slab(box(PORTICO, 0.02, W1 - 0.02, DEEP - 0.02), -0.2, 0.055, "portico")
    o.floors.slab(box(PORTICO - 0.02, 0.58, W1 - 0.58, DEEP - 0.58), FLOOR - 0.22, FLOOR - 0.02, "flags", under="wall")
    o.mats["portico"] = M.tiles("Portico tile", "8c9196", "6f757b", 0.30, 0.42, "9a9384", turn=pi / 4)
    # Terrace, columns, pergola
    o.floors.slab(box(W0 + 0.58, 0.58, PORTICO, BACK + 0.1), FLOOR - 0.22, FLOOR, "flags", under="inside")
    for x in COLUMNS:
        column(o.trims, x, 0.30, EDGE + 0.17)
    for y in (3.55, 6.65, 9.90):
        column(o.trims, W1 - 0.42, y, EDGE + 0.17)
    pergola(o)
    # The upper floor
    up = Path.poly([(W0, BACK), (PORTICO, BACK), (PORTICO, DEEP), (W0, DEEP)], closed=True)
    holes = []
    for x in (-4.55, -2.75, 0.95, 2.75):
        s = u(x)
        holes.append(arch(s, FLOOR + 0.02, 1.12, 1.95, 28))
        o.door(up, s, FLOOR + 0.02, 1.12, 1.95, 1.93, d=-0.16, mat="blue")
        fan(o, up, s, FLOOR + 1.97, 0.56, -0.16)
        o.trims.panel(up, arch(s, FLOOR + 0.02, 1.12 + 0.30, 1.95, 28).difference(arch(s, FLOOR - 1, 1.12, 2.97, 28)), 0.04, -0.01, "band", "band", "band", "band")
    e = up.at
    holes.append(rect(e[1] + 3.6, FLOOR + 0.02, 1.05, 2.35))
    o.door(up, e[1] + 3.6, FLOOR + 0.02, 1.05, 2.35, 2.33, d=-0.16, mat="blue")
    for s in (e[2] + 2.0, e[2] + 6.0, e[2] + 10.0):
        holes.append(rect(s, FLOOR + 0.92, 0.95, 1.35))
        o.window(up, s, FLOOR + 0.92, 0.95, 1.35, 2, 2, d=-0.18, sill="wall", curtain=0.5, mat="blue")
    o.walls.wall(up, 0.40, FLOOR - 0.3, TOP, holes, back="inside")
    band(o, up, TOP, t=0.40)
    stair(o)
    rooms(o, box(W0 + 0.6, 0.6, PORTICO - 0.45, DEEP - 0.6), [(0.05, FLOOR - 0.25)], [((-0.2, 0.62), (-0.2, 6.5)), ((-7.0, 6.5), (4.0, 6.5))])
    rooms(o, box(W0 + 0.4, BACK + 0.4, PORTICO - 0.4, DEEP - 0.4), [(FLOOR + 0.01, TOP - 0.55)], [((-3.6, BACK + 0.42), (-3.6, DEEP - 0.42)), ((0.4, DEEP - 0.42), (0.4, BACK + 0.42))])
    o.floors.slab(box(W0 + 0.38, BACK + 0.38, PORTICO - 0.38, DEEP - 0.38), TOP - 0.48, TOP - 0.30, "roof", under="inside")
    # A flagstaff over the door
    o.iron.tube([(AXIS, 0.34, EDGE), (AXIS, 0.34, EDGE + 6.2)], 0.034, "bead", 12)
    o.iron.turned(AXIS, 0.34, [(0, EDGE + 6.18), (0.06, EDGE + 6.22), (0.06, EDGE + 6.27), (0, EDGE + 6.31)], "brass", 16)
    return end(o)


def young_leaf():
    t = M.Tree("Young vine leaf")
    n = t.add("ShaderNodeNewGeometry")
    c = t.mix(M.srgb("8ea04a"), M.srgb("a9b562"), n.outputs["Random Per Island"])
    s = t.shader(None, 0.55)
    t.links.new(c, s.inputs["Base Color"])
    thin = t.add("ShaderNodeBsdfTranslucent")
    t.links.new(c, thin.inputs[0])
    m = t.add("ShaderNodeMixShader")
    m.inputs[0].default_value = 0.42
    t.link(s, m.inputs[1])
    t.link(thin, m.inputs[2])
    t.link(m, t.out.inputs[0])
    return t.mat


def waterfront(o):
    """The pier and quay of the sheet: dressed stone down to the bed and a coping. The paving is pebbled cement cast in panels between
    smooth bands, as the square has it today; the postcard of 1932 shows cobbles there, inside the same stone edge."""
    from unbuilt import blocks
    line = Path.poly([(-60, -56), (-34, -34), *PIER[::-1], (90, -8)])
    o.mats.update(quay=M.stone("Quay stone", "b9ad96", "938770", rough=0.85), coping=M.stone("Coping", "cbc0aa", "a99c84", rough=0.8), slabs=M.surface("Pebbled cement", "gravel_concrete_02", "b6ab96", 0.85, 1.4, 0.006), bands=M.surface("Cement bands", "gravel_concrete", "b9ae9a", 0.6, 0.6, 0.003),
                  iron=M.paint("Mooring iron", "33302c", 0.6, 0.6))
    z = QUAY
    blocks(o.plinth, line, 0, line.length, -2.2 - LIFT, z - 0.24, 0.0, "quay", long=0.92, rows=6, seed=5, swell=0.022)
    r = random.Random(4)
    ends = [(-60, -56), (-34, -34), *PIER[::-1], (90, -8)]
    way = [np.subtract(q, p) / np.hypot(*np.subtract(q, p)) for p, q in zip(ends, ends[1:])]

    def edge(k, d):
        """The corner of the quay moved d inland, along the mitre of its two sides."""
        n = [np.array([-w[1], w[0]]) for w in (way[max(k - 1, 0)], way[min(k, len(way) - 1)])]
        m = (n[0] + n[1]) / (1 + n[0] @ n[1])
        return np.array(ends[k], float) + m * d
    for k, w in enumerate(way):                              # the stones at the corners are cut on the mitre, so that the edge runs round unbroken
        n = np.array([-w[1], w[0]])
        a, b = np.array(ends[k], float), np.array(ends[k + 1], float)
        long = float(np.hypot(*(b - a)))
        cuts = [0.0]
        while cuts[-1] < long - 2.4:
            cuts.append(cuts[-1] + r.uniform(1.1, 1.8))
        cuts = cuts[:-1] + [long] if len(cuts) > 2 and long - cuts[-1] < 0.9 else cuts + [long]
        for i, (s0, s1) in enumerate(zip(cuts, cuts[1:])):
            one = [edge(k, -0.05), edge(k, 0.62)] if i == 0 else [a + w * (s0 + 0.004) + n * v for v in (-0.05, 0.62)]
            two = [edge(k + 1, -0.05), edge(k + 1, 0.62)] if i == len(cuts) - 2 else [a + w * (s1 - 0.004) + n * v for v in (-0.05, 0.62)]
            o.trims.slab(Polygon([tuple(one[0]), tuple(two[0]), tuple(two[1]), tuple(one[1])]), z - 0.25, z + 0.012 + r.uniform(-0.004, 0.004), "coping")
    shape = Polygon([(-60, -56), (-34, -34), *PIER[::-1], (90, -8), (90, 6), (30, 6), (30, 11), (9.6, 11), (9.6, 6), (-60, 6)])
    whole = shape.buffer(-0.6)
    grid = unary_union([box(x - 0.055, -60, x + 0.055, 12) for x in np.arange(-59.2, 90, 1.95)] + [box(-70, y - 0.055, 95, y + 0.055) for y in np.arange(-57.6, 11, 1.95)] + [shape.difference(shape.buffer(-0.86))])
    for part, up, look in ((whole.difference(grid.buffer(0.004)), 0.0085, "slabs"), (whole.intersection(grid), 0.0100, "bands"), (whole.buffer(-0.02), 0.0045, "bands")):
        for g in getattr(part, "geoms", [part]):
            if g.area > 0.001:
                o.floors.slab(g, z - 0.4, z + up, look)
    # Iron posts to tie up to
    for x, y in ((4.9, -14.7), (-3.2, -14.7), (4.9, -8.0), (-3.2, -7.4), (13.0, -4.9), (22.0, -5.0)):
        o.iron.turned(x, y, [(0, z), (0.17, z), (0.16, z + 0.05), (0.115, z + 0.09), (0.105, z + 0.36), (0.18, z + 0.44), (0.17, z + 0.52), (0.09, z + 0.57), (0, z + 0.575)], "iron", 24)
    return shape


def goods(o):
    """What a customs house looks at all day: casks, crates, sacks, a scale, rope."""
    from customs import barrel, coil, crate, palette
    b = Body("Goods on the quay", o.group, 0.004)
    z = QUAY + 0.012
    for x, y in ((5.05, -11.8), (4.45, -11.3), (5.15, -11.05), (4.75, -12.4)):
        barrel(b, x, y, z)
    for x, y, h, w, d, k, t in ((-3.1, -11.9, 0, 0.95, 0.62, 0.55, 8), (-3.15, -12.75, 0, 0.8, 0.6, 0.5, -5), (-3.05, -11.95, 0.55, 0.7, 0.5, 0.42, 14), (6.9, -1.6, 0, 0.9, 0.6, 0.5, 4), (6.95, -1.55, 0.5, 0.7, 0.5, 0.4, -9)):
        crate(b, x, y, z + h, w, d, k, t)
    coil(b, 3.6, -14.6, z)
    coil(b, -2.2, -8.4, z)
    b.make(dict(o.mats, **palette()))


def scene(view=None):
    from village import castle, green, settle_in, terraces, village
    s = stage.Stage(AT, TURN, title="Dogana")
    land = Polygon([(-60, -56), (-34, -34), *PIER[::-1], (90, -8), (90, 40), (-60, 40)])
    s.drown(Polygon([(-140, -140), (-20, -110), (30, -60), (90, -40), *[(x, y) for x, y in ((90, -8), *PIER, (-34, -34), (-60, -56))], (-90, -30)]))
    s.reclaim(land)
    s.level(Polygon([(-60, -54), (-34, -32), *[(x, y + 1.0) for x, y in PIER[::-1]], (90, -6), (90, 6), (-60, 6)]), LIFT + QUAY - 0.35, 1.5, "built")
    s.level(box(-13.6, -1, 8.4, 11), LIFT - 0.25, 2.5, "built")
    import poste
    post = view == "post"
    eye, to = ((5.3, -11.2), (-15.0, -4.0)) if post else ((5.0, -40.0), (-0.6, 0))
    s.face(eye, to, 38 if post else 34)
    s.dredge(Polygon([(-120, -120), (90, -120), (90, -8), *PIER, (-34, -34), (-60, -56)]).buffer(0.25))
    s.level(box(-60, 11, 90, 17), None, 3.0, "trod")
    # The two houses beside the portico stand on the postcard of 1932: two floors, plain, with iron balconies.
    homes = village(s, eye, 900, 0.92, avoid=unary_union([box(-14.5, -90, 9.2, 13), box(-25.5, -9, -10.8, 6.2), box(-60, -120, 90, 5.5), box(-26, -9, -10, 6)]), near=[box(11.0, 3.2, 19.6, 10.6), box(20.3, 2.6, 28.8, 10.4)], dry=LIFT + 0.05)
    for h in homes[:2]:                                      # the two houses stand on the quay itself: the paving runs to their doors
        h["z"] = LIFT + QUAY + 0.015
    s.level(box(9.4, 1.0, 30.0, 11.4), LIFT + QUAY - 0.30, 1.0, "built")
    s.land(eye, mat=stage.ground(painted=0.4))
    s.sea()
    o = begin("Quay")
    waterfront(o)
    goods(o)
    s.put(end(o)[0], z=LIFT)
    s.put(house()[0], z=LIFT)
    s.put(poste.house()[0], *poste.PLACE[0], LIFT + QUAY, turn=poste.PLACE[1])
    poste.furnish(s, *poste.PLACE[0], LIFT + QUAY, poste.PLACE[1])
    settle_in(s, homes)
    castle(s)
    if not post:
        terraces(s)
    green(s)
    import boats
    way = s.group
    boats.fleet([("caique", 8.8, -12.2, 1.55, (4.9, -8.0, LIFT + QUAY + 0.4)), ("varka", -7.4, -9.6, 1.2, (-4.0, -6.4, LIFT + QUAY + 0.3)), ("blue", 15.5, -7.6, 0.1, (13.0, -4.9, LIFT + QUAY + 0.4)), ("skiff", -11.0, -20.0, 0.7)], stage.SEA, way)
    import life
    for f in life.flag("state", 1.6, 1.07, 0.55, 3, 6.2, 0):
        way.objects.link(f) if f.name not in way.objects else None
        f.matrix_world = Matrix.Translation((AXIS, 0.34, LIFT + EDGE)) @ f.matrix_world
    if post:
        return s, dict(post=dict(at=(*eye, LIFT + QUAY + 1.62), to=(-14.6, -3.75, LIFT + QUAY + 2.55), lens=33, hour=16.6, fstop=9))
    return s, dict(main=dict(at=(5.0, -40.0, 1.55), to=(-0.6, 0, 6.0), lens=36, hour=16.75), near=dict(at=(12.5, -17.0, 1.7), to=(-1.0, 0, 3.4), lens=26, hour=16.75))


if __name__ == "__main__":
    house()
