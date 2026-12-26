"""The Portolago that was lost or never built: a layer that can be switched off.

Objects whose names begin "Lost • " stood and are gone. Objects whose names begin "Unbuilt • " were only drawn.
All pages are from Martinoli and Perotti, Architettura coloniale italiana nel Dodecaneso 1912-1943 (1999).

club (X4), Villa Apostolidi, Circolo degli ufficiali della Marina. Destroyed 1943.
* The sheet "Palazzina Circolo Ufficiali R. Marina, Lero, prospetto laterale, scala 1/100", p. 252, governs the long side: raised
  stone base, stair at the end, three different loggias, quoins, blank panels, tiled hip with a smaller hip, mast, and the low
  hall with five arched doors. The print has no scale bar. It is read at 0.05 m to the pixel on a page 1,043 pixels wide.
* The text of p. 252 gives the garden of geometric paths and beds, the tennis court and the tiled roof. The local history blog
  Atheati Leros gives the round landing, the large glazed doors, different on each floor, and the hall of five doors beside the house.
  The book calls the hall a proposal. The blog says it stood. The hall is a separate object, "Lost • Hall ...".
* The position is the hypothesis in data/atlas/lost-sites.geojson, not a survey.
* (inferred) Heading, level, the whole depth, the second long side as a repeat of the first, both ends, all colours, the plan of
  the garden, the position of the court, the radius of the landing.

ginnasio (U1), secondary school, attributed to Bernabiti, 1938, never built.
* The street front and plan at 1:100, p. 257, and the rear and two flanks, p. 256, govern. Written sizes: 28.50 to the end of the
  hall, 3.40 for the round end of the refectory, 14.30 and 13.70 across, classrooms 7.00 by 5.00, walls 0.40.
* Heights are read from the elevation against the 28.50 m: base 0.85, low roof 5.75, high roof 8.95 (inferred to 10 cm).
* The rear front also gives the arched door and the barred porthole of the lavatories, the lights beside the garden door, the pergola's rafters and the hood.
* Colours, joinery and floors follow the elementary school of 1934, which is Petracco's (inferred). The position is not claimed: no source gives a site.

balilla (D3), Casa del Balilla, Bernabiti, 1933. Pulled down after 1947.
* The perspective "La Casa del Balilla a Lero (Egeo)", p. 232, governs: three stilted arches with spouts between them, a rounded
  room beside them, a tall hall with a glazed corner, the mast and the words OPERA NAZIONALE BALILLA E.F. XI.
* The drawing shows a fascio in two-coloured terrazzo on the corner. Here it is a plain banded shaft with no axe.
* The aerial of about 1938 shows its back. Solved with the survey camera it gives a hall 17.2 by 9.0 m and about 9.3 m high, with
  the vault of one arch, 2.9 m wide, running past its north end, a round-ended room 5 m deep, a lower part and a two-bay loggia
  with a terrace behind (all to about 0.4 m). The hall is longer against its arches than the drawing makes it.
* Porch depth, doors, colours and rooms are inferred.

airmen (U2), Di Fausto, 1923, never built: "Palazzina del Comando" and "Casa Ufficiali", p. 229.
* The two facades at 1:50 and the plans at 1:100 govern. The facades are read against the bay widths (inferred to 10 cm).
* Cut stone in plaster, wooden balconies, leaded lights and iron lanterns are as drawn; every colour is inferred. They were drawn for Lepida, across the bay. The position here is not claimed.
"""

from math import cos, hypot, pi, radians, sin
import random

import bpy
from mathutils import Vector
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import kit
import palestra
import rooms as bright
import scuola
import tennis
from kit import Body, Path, arch, casement, coping, disc, ledge, rect
import materials as M


# Shared parts -----------------------------------------------------------------

def on(path, x, y):
    """The distance along a path of straight lines to the point nearest (x, y)."""
    best = (1e9, 0)
    for i, (p, n) in enumerate(path.parts):
        if p[0] != "line":
            continue
        (ax, ay), (bx, by) = p[1], p[2]
        t = max(0, min(n, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / n))
        q = hypot(ax + (bx - ax) * t / n - x, ay + (by - ay) * t / n - y)
        if q < best[0] - 1e-6:
            best = (q, path.at[i] + t)
    return best[1]


def flat(b, path, shape, d0, d1, mat, step=2.5):
    """A raised piece on a wall, drawn in by 1.5 mm so that no edge shares a plane with an opening."""
    shape = shape.buffer(-0.0015, join_style=2)
    if not shape.is_empty:
        b.panel(path, shape, d0, d1, mat, mat, mat, mat, step)


def curtain(b, path, s0, s1, z0, z1, d, mat="cloth", tie=0.0, seed=1):
    """A hanging cloth in soft folds. tie draws it to the side of s0 at two fifths of its height."""
    r = random.Random(seed)
    n, rows, a, f = max(10, int(abs(s1 - s0) / 0.03)), 10, r.uniform(0, 6), r.uniform(38, 50)
    grid = []
    for j in range(rows + 1):
        v = j / rows
        draw = 1 - tie * max(0, 1 - abs(v - 0.38) / 0.62) ** 0.8
        z = z0 + (z1 - z0) * v
        grid.append([path.map(s0 + (s1 - s0) * draw * i / n, z, d + 0.028 * sin(a + f * abs(s1 - s0) * i / n + 0.5 * sin(3 * v)) * (1.15 - 0.6 * v)) for i in range(n + 1)])
    for j in range(rows):
        for i in range(n):
            b.face([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]], mat)


def globe(b, x, y, top, z, r=0.16, glass="milk", metal="brass"):
    b.tube([(x, y, top), (x, y, z + r)], 0.008, metal, 6)
    b.turned(x, y, [(0, z - r)] + [(r * sin(pi * k / 12), z - r * cos(pi * k / 12)) for k in range(1, 12)] + [(0.05, z + r), (0, z + r)], glass, 24)


def baluster(b, x, y, z, h, r=0.062, mat="trim"):
    b.slab(box(x - r, y - r, x + r, y + r), z, z + 0.05, mat)
    b.slab(box(x - r, y - r, x + r, y + r), z + h - 0.05, z + h, mat)
    line = [(0.55, 0.05), (0.62, 0.09), (0.45, 0.14), (0.62, 0.24), (0.98, 0.34), (0.90, 0.46), (0.55, 0.62), (0.42, 0.76), (0.60, 0.80), (0.45, 0.84), (0.62, 0.95)]
    b.turned(x, y, [(r * p, z + 0.05 + (h - 0.10) * (q - 0.05) / 0.90) for p, q in line], mat, 12)


def balustrade(b, a, c, z0, z1, h=0.80, gap=0.235, mat="trim", rail="kerb", wide=0.20):
    """Turned balusters between a foot and a moulded rail. It may climb."""
    (ax, ay), (cx, cy) = a, c
    n = hypot(cx - ax, cy - ay)
    ux, uy = (cx - ax) / n, (cy - ay) / n

    def bar(lo, hi, half):
        p = []
        for x, y, z in ((ax, ay, z0), (cx, cy, z1)):
            p.append([(x - uy * w, y + ux * w, z + q) for w, q in ((-half, lo), (half, lo), (half, hi), (-half, hi))])
        for i in range(4):
            j = (i + 1) % 4
            b.face([p[0][i], p[1][i], p[1][j], p[0][j]][::-1], rail)
        b.face(p[0], rail)
        b.face(p[1][::-1], rail)

    bar(0.0, 0.09, wide / 2 - 0.01)
    bar(h - 0.10, h - 0.03, wide / 2 - 0.015)
    bar(h - 0.0299, h, wide / 2 + 0.015)
    k = max(1, round(n / gap))
    for i in range(k):
        t = (i + 0.5) / k
        slope = abs(z1 - z0) / n * 0.062
        baluster(b, ax + (cx - ax) * t, ay + (cy - ay) * t, z0 + (z1 - z0) * t + 0.09 - slope, h - 0.19 + 2 * slope, mat=mat)


def shaft(b, x, y, z, h, r, mat="trim", steps=28):
    """A round column with a moulded foot and a plain bell."""
    b.slab(box(x - 1.45 * r, y - 1.45 * r, x + 1.45 * r, y + 1.45 * r), z, z + 0.06, mat)
    b.slab(box(x - 1.5 * r, y - 1.5 * r, x + 1.5 * r, y + 1.5 * r), z + h - 0.07, z + h, mat)
    b.turned(x, y, [(1.35 * r, z + 0.06), (1.35 * r, z + 0.09), (1.12 * r, z + 0.12), (r, z + 0.16), (0.86 * r, z + h - 0.22), (1.0 * r, z + h - 0.21), (1.0 * r, z + h - 0.18),
                    (0.88 * r, z + h - 0.17), (1.35 * r, z + h - 0.07)], mat, steps)


def coppi(b, a, c, top_a, top_c, mat="tile", pitch=0.205, course=0.34, seed=4):
    """Barrel tiles on one slope. a and c are the ends of the eave, seen from outside with a on the left. Rows run up to top_a and top_c."""
    r = random.Random(seed)
    A, C, P, Q = (Vector(p) for p in (a, c, top_a, top_c))
    along = (C - A).normalized()
    up = (P - A) - along * (P - A).dot(along)
    rise = up.length
    up.normalize()
    out = along.cross(up)
    width = (C - A).length
    u0, u1 = (P - A).dot(along), (Q - A).dot(along)
    plan = Polygon([(0, 0), (width, 0), (u1, rise), (u0, rise)] if abs(u1 - u0) > 0.02 else [(0, 0), (width, 0), (u0, rise)])
    for tri in kit.triangles(plan):
        b.face([A + along * u + up * v + out * 0.012 for u, v in tri], "pan")
    rows, cols = int(rise / course) + 1, int(width / pitch)
    inner = plan.buffer(0.10)
    for i in range(cols):
        u = (i + 0.5) * width / cols
        for j in range(rows):
            v = j * course - (0.05 if j == 0 else 0)
            if not inner.contains(Point(u, min(v + course * 0.55, rise))):
                continue
            jog, lift = r.uniform(-0.007, 0.007), r.uniform(-0.004, 0.006)
            near, far = [], []
            for k in range(7):
                w = pi * k / 6
                near.append(A + along * (u + jog - 0.078 * cos(w)) + up * v + out * (0.040 + lift + 0.062 * sin(w)))
                far.append(A + along * (u + jog - 0.062 * cos(w)) + up * min(v + course + 0.05, rise + 0.04) + out * (0.014 + lift + 0.050 * sin(w)))
            for k in range(6):
                b.face([near[k + 1], near[k], far[k], far[k + 1]], mat)
            low = [p - out * 0.013 for p in near]
            for k in range(6):
                b.face([near[k], near[k + 1], low[k + 1], low[k]], mat)


def ridge(b, a, c, mat="tile", r=0.105, length=0.38):
    """Half-round tiles along a hip or a ridge, each lapping the next."""
    A, C = Vector(a), Vector(c)
    n = max(1, round((C - A).length / length))
    t = (C - A).normalized()
    side = t.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(t)
    for i in range(n):
        p, q = A + (C - A) * i / n - t * 0.03, A + (C - A) * (i + 1) / n + t * 0.03
        ring = lambda o, k, e: [o + side * (k * cos(pi * m / 8)) + up * (k * sin(pi * m / 8) * 0.85 + e) for m in range(9)]
        near, far = ring(p, r, 0.028), ring(q, r * 0.86, 0.010)
        for m in range(8):
            b.face([near[m], near[m + 1], far[m + 1], far[m]], mat)
        low = ring(p, r - 0.016, 0.026)
        for m in range(8):
            b.face([near[m + 1], near[m], low[m], low[m + 1]], mat)


def blocks(b, path, s0, s1, z0, z1, d, mat="stone", long=0.98, rows=3, seed=1, holes=(), swell=0.012):
    """Dressed stone in even courses with staggered joints."""
    r = random.Random(seed)
    high = (z1 - z0) / rows
    for j in range(rows):
        s = s0 - (long / 2 if j % 2 else 0)
        while s < s1 - 0.02:
            a, c = max(s, s0), min(s + long, s1)
            s += long
            for h in holes:
                if h[0] < c and h[1] > a:
                    a, c = (h[1], c) if h[0] <= a else (a, h[0])
            if c - a > 0.06:
                kit.stone(b, path, a + 0.006, c - 0.006, z0 + j * high + 0.006, z0 + (j + 1) * high - 0.006, d + r.uniform(-0.004, 0.004), mat, r, swell)


def channels(b, path, spans, z0, z1, high, d=0.022, gap=0.022, mat="wall", holes=()):
    """Wide plaster courses with a sunk joint between them."""
    n = round((z1 - z0) / high)
    each = (z1 - z0) / n
    cut = unary_union(list(holes)) if holes else Polygon()
    for i in range(n):
        band = unary_union([box(a, z0 + i * each + gap / 2, c, z0 + (i + 1) * each - gap / 2) for a, c in spans]).difference(cut)
        flat(b, path, band, d, -0.004, mat)


def quoins(b, path, s, z0, z1, wide=0.52, d=0.05, high=0.42, mat="trim"):
    n = round((z1 - z0) / high)
    each = (z1 - z0) / n
    for i in range(n):
        w = wide / 2 - (0.07 if i % 2 else 0)
        b.block(path, s - w, s + w, z0 + i * each + 0.008, z0 + (i + 1) * each - 0.008, d, -0.004, mat)


def moulding(b, path, z, out, mat, s0=0.0, s1=None, high=0.16):
    """A string course: fillet, ovolo and drip."""
    b.profile(path, [(-0.01, z), (out * 0.35, z), (out * 0.42, z + high * 0.30), (out * 0.80, z + high * 0.52), (out, z + high * 0.56), (out, z + high * 0.92), (-0.01, z + high)], mat, s0, s1)


def surround(b, path, s, z, w, h, mat="trim", sill=True):
    """The dressed frame of the villa's windows: jambs, imposts, a flat arch and a keystone."""
    for k in (-1, 1):
        x = s + k * (w / 2 + 0.077)
        b.block(path, x - 0.075, x + 0.075, z, z + h - 0.10, 0.045, -0.01, mat)
        b.block(path, x - 0.11, x + 0.11, z + h - 0.10, z + h + 0.03, 0.085, -0.01, mat)
    head = Polygon([(s - w / 2 - 0.20, z + h + 0.03), (s + w / 2 + 0.20, z + h + 0.03), (s + w / 2 + 0.26, z + h + 0.24), (s - w / 2 - 0.26, z + h + 0.24)])
    flat(b, path, head, 0.055, -0.01, mat)
    b.block(path, s - w / 2 - 0.30, s + w / 2 + 0.30, z + h + 0.24, z + h + 0.29, 0.10, -0.01, mat)
    flat(b, path, Polygon([(s - 0.08, z + h - 0.02), (s + 0.08, z + h - 0.02), (s + 0.125, z + h + 0.34), (s - 0.125, z + h + 0.34)]), 0.12, -0.01, mat)
    if sill:
        ledge(b, path, s - w / 2 - 0.20, s + w / 2 + 0.20, z - 0.12, 0.15, 0.12, mat, into=0.14)


# Villa Apostolidi, the officers' club -------------------------------------------

LEFT, PIER, END, RIGHT, FAR = -12.65, -9.40, -6.55, -0.20, 15.40
DEEP, CORE, REAR = 5.65, 3.38, 4.66
G, F1, F2, EAVE = 1.45, 5.05, 8.35, 11.00
DOORS = [3.50, 5.75, 8.05, 10.30, 12.55]
LANDING, RADIUS = (-34.7, -7.1), 9.0
COURT = (-13.0, 13.4, 18.0, 28.4)       # clay, with its run-off
NET = 2.5


def club_palette():
    return dict(
        wall=M.plaster("Club ochre", "d9b483", dust=0.35), inside=M.plaster("Club interior", "eee6d3", grain=0.5, dust=0),
        soffit=M.plaster("Club soffit", "e9dfc8", grain=0.5, dust=0), trim=M.plaster("Club dressings", "eee4cf", rough=0.8, grain=0.6, dust=0.15),
        stone=M.stone("Club base stone", "cdbd9d", "a08f70"), mortar=M.ground("Club mortar", "a89c86", "8d816c", height=0.002),
        kerb=M.stone("Club dressed stone", "d6ccb6", "bbae96", rough=0.7), joinery=M.paint("Club green joinery", "2f4a3c", 0.36),
        door=M.paint("Club cream doors", "e7e0cc", 0.34), timber=M.paint("Club gallery timber", "35513f", 0.45), iron=M.paint("Club iron", "1d2022", 0.45, 0.4),
        zinc=M.paint("Club zinc", "7f7f78", 0.45, 0.6), glass=M.glass(), tile=M.stone("Club roof tiles", "b9714f", "8d4f38", rough=0.85, scale=1.3),
        pan=M.ground("Club pan tiles", "8f543c", "6d3f2e"), floor=M.tiles("Club loggia tiles", "ddd0b6", "8f4b38", 0.20, 0.3), oak=M.boards("Club oak floor", hexa="8a5f3a", rough=0.35),
        cloth=M.plaster("Club curtains", "eee6d2", 0.95, 0.25, 0), milk=M.paint("Club opal glass", "f4f0e4", 0.2), brass=M.paint("Club brass", "a88746", 0.3, 0.9),
        roof=M.surface("Club terrace", "sandy_gravel", "918877", 0.6, 0.5, 0.004), mast=M.paint("Club mast white", "e9e6dc", 0.35),
        pave=M.surface("Club paving", "marble_01", "c9bda4", 0.7, 0.5, 0.004), path=M.surface("Club garden path", "stadium_limestone_gravel_floor", "cdbf9f"),
        clay=tennis.clay(), tape=M.paint("Tennis tape", "ece7da", 0.7),
        wicker=M.boards("Club wicker", hexa="b48a55", rough=0.6), quay=M.stone("Landing stone", "c6baa0", "988b74"))


def club():
    group = bpy.data.collections.new("Lost • Officers' club")
    bpy.context.scene.collection.children.link(group)
    mats = club_palette()
    make = lambda name, bevel=0.0: Body("Lost • " + name, group, bevel)
    walls, trims, base = make("Villa walls", 0.010), make("Villa dressings", 0.006), make("Villa base", 0.008)
    wood, panes, iron = make("Villa joinery", 0.003), make("Villa glazing"), make("Villa ironwork")
    floors, inner, roof = make("Villa floors", 0.004), make("Villa rooms"), make("Villa roof")
    hall, hallwood, hallglass, hallin = make("Hall walls", 0.008), make("Hall joinery", 0.003), make("Hall glazing"), make("Hall room")

    # Base: a dressed stone box 1.45 m high.
    foot = Path.poly([(LEFT, -DEEP), (RIGHT, -DEEP), (RIGHT, DEEP), (LEFT, DEEP)], closed=True)
    base.wall(foot, 0.6, 0, G - 0.16, face="mortar", back="mortar")
    r1, r2 = on(foot, RIGHT, -DEEP), on(foot, RIGHT, DEEP)
    blocks(base, foot, 0, r1, 0.0, G - 0.16, 0.055, seed=2)
    blocks(base, foot, r2, foot.length, 0.0, G - 0.16, 0.055, seed=3)
    blocks(base, foot, on(foot, RIGHT, REAR + 0.05), r2, 0.0, G - 0.16, 0.055, seed=5, long=0.6)
    trims.profile(foot, [(-0.6, G - 0.158), (0.07, G - 0.158), (0.12, G - 0.11), (0.12, G - 0.03), (0.09, G), (-0.6, G)], "kerb")

    # The house behind the loggias, two storeys, then the top storey.
    body = Path.poly([(LEFT, -CORE), (END, -CORE), (END, -DEEP), (RIGHT, -DEEP), (RIGHT, DEEP), (END, DEEP), (END, CORE), (LEFT, CORE)], closed=True)
    TOP = -8.40
    top = Path.poly([(LEFT, -CORE), (TOP, -CORE), (TOP, -DEEP), (RIGHT, -DEEP), (RIGHT, DEEP), (TOP, DEEP), (TOP, CORE), (LEFT, CORE)], closed=True)
    bay = -4.35
    openings, upper = [], []
    for y in (-1, 1):
        for u in (-11.30, -8.00):
            openings.append((u, y * CORE, G + 0.03, 1.33, 2.62, "door"))
        openings.append((-11.30, y * CORE, F1 + 0.03, 1.33, 2.45, "door"))
        openings += [(bay, y * DEEP, 2.32, 1.25, 1.66, "sash"), (bay, y * DEEP, F1 + 0.19, 1.21, 2.20, "french")]
        openings += [(LEFT, y * 1.55, 2.32, 1.15, 1.80, "sash"), (LEFT, y * 1.55, F1 + 0.70, 1.15, 1.80, "sash"), (RIGHT, y * 2.4, F1 + 1.0, 1.10, 1.55, "sash")]
        upper += [(-10.60, y * CORE, F2 + 0.03, 1.33, 2.00, "door"), (LEFT, y * 1.55, F2 + 0.75, 1.15, 1.35, "sash"), (RIGHT, y * 2.4, F2 + 0.75, 1.10, 1.35, "sash")]
    openings.append((RIGHT, 0.0, F1 + 0.80, 1.0, 2.0, "door"))
    seed = 0
    for path, listed, lo, hi in ((body, openings, G, F2 - 0.02), (top, upper, F2 - 0.02, EAVE)):
        holes = [rect(on(path, x, y), z, w, h) for x, y, z, w, h, _ in listed]
        walls.wall(path, 0.45, lo, hi, holes, back="inside", reveal="trim")
        for x, y, z, w, h, kind in listed:
            s, seed = on(path, x, y), seed + 1
            casement(wood, panes, path, s, z, w, h, 2, 4 if h > 1.9 else 3, -0.17, bars=2 if kind != "sash" else 1)
            if kind == "door":
                # The lower panel of each glazed door.
                for k in (-1, 1):
                    flat(wood, path, rect(s + k * (w - 0.11) / 4, z + 0.10, (w - 0.11) / 2 - 0.09, 0.46), -0.155, -0.185, "joinery")
            surround(trims, path, s, z, w, h, sill=kind == "sash")
            for k in (-1, 1):
                curtain(inner, path, s + k * (w / 2 + 0.05), s + k * 0.04, z + 0.02, z + h + 0.05, -0.52, tie=0.62 if seed % 3 else 0.45, seed=seed * 7 + k)
    for x, z in ((-9.6, F1 - 0.35), (-3.4, F1 - 0.35), (-9.6, F2 - 0.35), (-3.4, F2 - 0.35), (-3.4, EAVE - 0.3)):
        globe(inner, x, -0.8, z, z - 0.75, 0.18)

    # Rooms: floors, ceilings and two cross walls on each storey.
    plan = Polygon([(LEFT, -CORE), (END, -CORE), (END, -DEEP), (RIGHT, -DEEP), (RIGHT, DEEP), (END, DEEP), (END, CORE), (LEFT, CORE)])
    plan2 = Polygon([(LEFT, -CORE), (TOP, -CORE), (TOP, -DEEP), (RIGHT, -DEEP), (RIGHT, DEEP), (TOP, DEEP), (TOP, CORE), (LEFT, CORE)])
    room, room2 = plan.buffer(-0.44, join_style=2), plan2.buffer(-0.44, join_style=2)
    floors.slab(room, G - 0.2, G + 0.02, "oak")
    floors.slab(room, F1 - 0.32, F1 + 0.02, "oak", under="inside")
    floors.slab(room.intersection(room2), F2 - 0.32, F2 + 0.02, "oak", under="inside")
    floors.slab(room2, EAVE - 0.22, EAVE - 0.02, "inside")
    for lo, hi in ((G + 0.02, F1 - 0.32), (F1 + 0.02, F2 - 0.32), (F2 + 0.02, EAVE - 0.22)):
        inner.slab(box(-6.95, -CORE + 0.6, -6.80, CORE - 0.6), lo, hi, "inside")
        inner.slab(box(-6.79, 0.55, RIGHT - 0.46, 0.70), lo, hi, "inside")

    # Loggias: a flat arch below, bracketed posts in the middle, small arches at the top.
    for y in (-1, 1):
        line = Path.poly([(LEFT, -CORE), (LEFT, -DEEP), (END, -DEEP)] if y < 0 else [(END, DEEP), (LEFT, DEEP), (LEFT, CORE)])
        U = lambda u: on(line, u, y * DEEP)
        V = lambda v: on(line, LEFT, y * v)
        span = lambda a, c: tuple(sorted((a, c)))
        lo, hi = span(y * DEEP, y * CORE)
        floors.slab(box(LEFT + 0.004, lo, END, hi), G - 0.12, G + 0.012, "floor")
        floors.slab(box(LEFT, lo, END, hi).buffer(-0.02), F1 - 0.24, F1 + 0.012, "floor", under="soffit")
        crown = box(LEFT, lo, TOP, hi).buffer(-0.02)
        floors.slab(crown, F2 - 0.24, F2 + 0.012, "floor", under="soffit")
        floors.slab(box(TOP + 0.01, lo, END - 0.02, hi).buffer(-0.02), F2 - 0.24, F2 + 0.012, "oak", under="soffit")
        floors.slab(crown, EAVE - 0.16, EAVE - 0.02, "soffit")
        # Ground floor: two wide openings with rounded shoulders, and one at the end.
        cut, quarter = [], [pi / 2 * i / 10 for i in range(11)]
        for a, c in [span(U(LEFT + 0.34), U(PIER - 0.15)), span(U(PIER + 0.15), U(END - 0.16)), span(V(DEEP - 0.34), V(CORE))]:
            q, spring, head = 0.30, 4.42, 4.72
            cut.append(Polygon([(a, G - 1), (c, G - 1)] + [(c - q + q * cos(w), spring + (head - spring) * sin(w)) for w in quarter]
                               + [(a + q - q * cos(w), spring + (head - spring) * sin(w)) for w in quarter[::-1]]))
        walls.wall(line, 0.34, G, F1 - 0.03, cut, back="wall", reveal="trim")
        for u, half in ((LEFT + 0.17, 0.17), (PIER, 0.15), (END - 0.08, 0.08)):
            a, c = span(U(u - half), U(u + half))
            for z, h, d in ((G, 0.30, 0.035), (4.30, 0.12, 0.05)):
                trims.block(line, a - 0.03, c + (0.03 if u != END - 0.08 else 0), z, z + h, d, -0.38 if u == PIER else -0.01, "trim")
        # Balustrades to the ground and first floors.
        for z, x0, h in ((G + 0.012, LEFT + 0.34, 0.80), (F1 + 0.012, LEFT + 0.25, 0.86)):
            v = y * (DEEP - 0.15)
            balustrade(trims, (x0, v), (PIER - 0.15, v), z, z, h)
            balustrade(trims, (PIER + 0.15, v), (END - 0.02, v), z, z, h)
            if z > 3 or y > 0:
                balustrade(trims, (LEFT + 0.15, y * (DEEP - 0.34)), (LEFT + 0.15, y * (CORE + 0.02)), z, z, h)
        # First floor: timber posts, curved braces and a beam with brackets.
        w = y * (DEEP - 0.15)
        run = Path.poly([(LEFT - 1, w), (RIGHT, w)])
        for i, x in enumerate((LEFT + 0.15, PIER, END - 0.12)):
            wood.slab(box(x - 0.14, w - 0.14, x + 0.14, w + 0.14), F1 + 0.012, F1 + 0.10, "kerb")
            wood.slab(box(x - 0.10, w - 0.10, x + 0.10, w + 0.10), F1 + 0.10, 7.72, "timber")
            wood.slab(box(x - 0.15, w - 0.12, x + 0.15, w + 0.12), 7.72, 7.80, "timber")
            for k in ((1,), (-1, 1), (-1,))[i]:
                curve = [(x - LEFT + 1 + k * (0.09 + 0.72 * (1 - cos(t))), 6.98 + 0.80 * sin(t)) for t in quarter]
                flat(wood, run, LineString(curve).buffer(0.055, cap_style=2).intersection(box(-9, 6, 99, 7.80)), 0.055, -0.055, "timber")
        wood.slab(box(LEFT + 0.02, w - 0.11, END - 0.01, w + 0.11), 7.80, 8.02, "timber")
        a, c = span(y * (DEEP - 0.27), y * (CORE + 0.01))
        wood.slab(box(LEFT + 0.04, a, LEFT + 0.26, c), 7.80, 8.02, "timber")
        for i in range(17):
            x = LEFT + 0.18 + i * (END - LEFT - 0.30) / 16
            a, c = span(y * (DEEP - 0.55), y * (DEEP + 0.16))
            wood.slab(box(x - 0.05, a, x + 0.05, c), 8.022, 8.105, "timber")
        # Top floor: a panelled parapet, slim columns, three small arches and a wide one.
        crest = Path.poly([(LEFT, -CORE), (LEFT, -DEEP), (TOP, -DEEP)] if y < 0 else [(TOP, DEEP), (LEFT, DEEP), (LEFT, CORE)])
        W = lambda u: on(crest, u, y * DEEP)
        walls.wall(crest, 0.24, F2 - 0.02, 9.18, back="wall")
        trims.profile(crest, [(-0.30, 9.182), (0.05, 9.182), (0.075, 9.21), (0.075, 9.262), (-0.30, 9.262)], "trim")
        marks, bow = [LEFT + 0.12, -11.80, -11.00, -10.20, TOP - 0.02], [pi * i / 20 for i in range(21)]
        cut = []
        for a, c in zip(marks, marks[1:]):
            half, mid = (c - a) / 2 - 0.085, W((a + c) / 2)
            cut.append(Polygon([(mid - half, 9), (mid + half, 9)] + [(mid + half * cos(t), 10.20 + min(half, 0.60) * sin(t)) for t in bow]))
            flat(trims, crest, rect(mid, 8.52, c - a - 0.16, 0.50).difference(rect(mid, 8.58, c - a - 0.30, 0.38)), 0.028, -0.004, "trim")
        mid, half = on(crest, LEFT, y * ((DEEP + CORE) / 2 - 0.05)), 0.82
        cut.append(Polygon([(mid - half, 9), (mid + half, 9)] + [(mid + half * cos(t), 10.20 + 0.60 * sin(t)) for t in bow]))
        walls.wall(crest, 0.24, 10.12, EAVE, cut, back="wall", reveal="trim")
        for a in marks[:-1]:
            shaft(trims, a, y * (DEEP - 0.12), 9.262, 0.858, 0.085)
        moulding(trims, crest, F2 - 0.16, 0.15, "trim")

    # String courses, quoins, channelled courses and blank panels on both long sides.
    string = Path.poly([(LEFT, -DEEP), (RIGHT, -DEEP), (RIGHT, DEEP), (LEFT, DEEP)], closed=True)
    moulding(trims, string, F1 - 0.17, 0.13, "trim", high=0.17)
    face = Path.poly([(END, -DEEP), (RIGHT, -DEEP)]), Path.poly([(RIGHT, DEEP), (END, DEEP)])
    high = Path.poly([(TOP, -DEEP), (RIGHT, -DEEP)]), Path.poly([(RIGHT, DEEP), (TOP, DEEP)])
    for line, over, y in zip(face, high, (-DEEP, DEEP)):
        at = lambda u: on(line, u, y)
        up = lambda u: on(over, u, y)
        for u in (END + 0.27, RIGHT - 0.28):
            quoins(trims, line, at(u), G + 0.02, F1 - 0.18)
            quoins(trims, line, at(u), F1 + 0.02, F2 - 0.36)
            trims.block(line, at(u) - 0.27, at(u) + 0.27, F2 - 0.35, F2 - 0.20, 0.10, -0.004, "trim")
        a, c = sorted((at(END + 0.56), at(RIGHT - 0.57)))
        channels(walls, line, [(a, c)], G + 0.02, F1 - 0.18, 0.47, holes=[rect(at(bay), 2.32 - 0.14, 1.25 + 0.44, 1.66 + 0.48)])
        moulding(trims, over, F2 - 0.16, 0.15, "trim")
        trims.block(over, 0, over.length, 9.182, 9.262, 0.075, -0.004, "trim")
        trims.block(over, 0, over.length, 9.96, 10.03, 0.05, -0.004, "trim")
        moulding(trims, over, EAVE - 0.12, 0.12, "trim", high=0.12)
        for lo, hi in ((436, 458), (478, 549), (569, 589)):
            a, c = sorted((up((lo - 600) * 0.05), up((hi - 600) * 0.05)))
            flat(trims, over, box(a, 10.10, c, 10.80).difference(box(a + 0.075, 10.175, c - 0.075, 10.725)), 0.035, -0.004, "trim")
        # Small balcony on stone brackets before the tall window.
        s, side = at(bay), -1 if y < 0 else 1
        trims.block(line, s - 1.02, s + 1.02, F1 + 0.001, F1 + 0.15, 0.66, -0.01, "kerb")
        for k in (-0.72, 0.72):
            trims.profile(line, [(-0.01, F1 - 0.40), (0.10, F1 - 0.38), (0.22, F1 - 0.22), (0.50, F1 - 0.10), (0.52, F1), (-0.01, F1)], "trim", s + k - 0.08, s + k + 0.08)
        w = y + side * 0.56
        balustrade(trims, (bay - 0.93, w), (bay + 0.93, w), F1 + 0.15, F1 + 0.15, 0.80, 0.19, wide=0.16)
        for k in (-0.93, 0.93):
            balustrade(trims, (bay + k, y + side * 0.03), (bay + k, w - side * 0.08), F1 + 0.15, F1 + 0.15, 0.80, 0.19, wide=0.16)
    ends = Path.poly([(LEFT, CORE), (LEFT, -CORE)]), Path.poly([(RIGHT, -DEEP), (RIGHT, DEEP)])
    for line in ends:
        moulding(trims, line, F2 - 0.16, 0.15, "trim")
        moulding(trims, line, EAVE - 0.12, 0.12, "trim", high=0.12)
    channels(walls, ends[0], [(0.0, ends[0].length)], G + 0.02, F1 - 0.18, 0.47, holes=[rect(on(ends[0], LEFT, v), 2.32 - 0.14, 1.59, 2.28) for v in (-1.55, 1.55)])

    # The stair at the end, ten risers between climbing balustrades.
    mid, half, going = -(DEEP + CORE) / 2 + 0.1, 0.92, 0.27
    for i in range(9):
        x, z = LEFT - (9 - i) * going, G * (i + 1) / 10
        trims.slab(box(x, mid - half, LEFT - 0.125, mid + half), 0 if i == 0 else z - G / 10, z - 0.045, "kerb")
        trims.slab(box(x - 0.025, mid - half, min(x + going, LEFT - 0.125), mid + half), z - 0.0449, z, "kerb")
    for k in (-1, 1):
        v, foot_ = mid + k * (half + 0.13), LEFT - 9 * going
        run = Path.poly([(foot_ - 0.05, v), (LEFT - 0.13, v)])
        flat(base, run, Polygon([(0, 0), (run.length, 0), (run.length, G - 0.04), (0, 0.14)]), 0.11, -0.11, "stone")
        balustrade(trims, (foot_ + 0.12, v), (LEFT - 0.05, v), 0.24, G + 0.02, 0.78, 0.25)
        x = foot_ - 0.12
        trims.slab(box(x - 0.17, v - 0.17, x + 0.17, v + 0.17), 0, 1.10, "kerb")
        trims.slab(box(x - 0.21, v - 0.21, x + 0.21, v + 0.21), 1.10, 1.17, "kerb")
        trims.turned(x, v, [(0.07, 1.17), (0.07, 1.21)] + [(0.13 * sin(pi * q / 10), 1.33 - 0.13 * cos(pi * q / 10)) for q in range(2, 10)] + [(0, 1.46)], "kerb", 24)

    # Hipped roof in barrel tiles, with a small hip over the wide bay on each side.
    x0, x1, y0, y1, z = LEFT - 0.70, RIGHT + 0.70, -DEEP - 0.70, DEEP + 0.70, EAVE + 0.13
    roof.slab(box(x0, y0, x1, y1), EAVE + 0.045, EAVE + 0.12, "timber")
    n = round((x1 - x0) / 0.5)
    for i in range(n + 1):
        x = x0 + 0.08 + i * (x1 - x0 - 0.16) / n
        for a, c in ((y0 + 0.03, -DEEP + 0.02), (DEEP - 0.02, y1 - 0.03)):
            roof.slab(box(x - 0.04, a, x + 0.04, c), EAVE - 0.075, EAVE + 0.044, "timber")
    n = round((y1 - y0) / 0.5)
    for i in range(1, n):
        v = y0 + i * (y1 - y0) / n
        if abs(v) < DEEP:
            for a, c in ((x0 + 0.03, LEFT + 0.02), (RIGHT - 0.02, x1 - 0.03)):
                roof.slab(box(a, v - 0.04, c, v + 0.04), EAVE - 0.075, EAVE + 0.044, "timber")
    peak = 12.60
    e, f = (-10.20, 0, peak), (-2.79, 0, peak)          # the ends of the ridge on the sheet
    A, B, C, D = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
    for i, q in enumerate(((A, B, e, f), (C, D, f, e), (B, C, f, f), (D, A, e, e))):
        coppi(roof, *q, seed=i + 1)
    for p, q in ((A, e), (D, e), (B, f), (C, f), (e, f)):
        ridge(roof, p, q)
    slope = (peak - z) / -y0
    for k in (-1, 1):
        high_, w = 12.38, 2.95
        l, r = [(bay + q * w, k * (-y0 + 0.05), z + 0.02) for q in ((-1, 1) if k < 0 else (1, -1))]
        t, back = (bay, k * 3.1, high_), (bay, k * (-y0 - (high_ - z) / slope), high_ + 0.01)
        coppi(roof, l, r, t, t, seed=5)
        roof.face([l, t, back], "pan")
        roof.face([r, back, t], "pan")
        for q in range(1, 9):
            for s_ in (l, r):
                ridge(roof, Vector(s_).lerp(Vector(back), q / 9), Vector(t).lerp(Vector(back), q / 9), r=0.07)
        for p, q in ((l, t), (r, t), (t, back)):
            ridge(roof, p, q)
    # Half-round gutter and downpipes.
    rim = Path.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], closed=True)
    ring = [(0.075 + 0.07 * cos(pi + pi * i / 8), z + 0.02 + 0.07 * sin(pi + pi * i / 8)) for i in range(9)]
    ring += [(0.075 + 0.062 * cos(-pi * i / 8), z + 0.02 + 0.062 * sin(-pi * i / 8)) for i in range(9)]
    iron.profile(rim, ring, "zinc")
    for x, y in ((RIGHT + 0.27, -5.0), (RIGHT + 0.27, 5.0), (LEFT - 0.27, 2.75)):
        k = 0.50 if x > RIGHT else -0.50
        iron.tube([(x + k, y, z - 0.04), (x + k, y, z - 0.14), (x, y, EAVE - 0.55), (x, y, 5.9 if x > RIGHT and y < 4.7 else 0.25)], 0.045, "zinc", 12)
    roof.slab(box(-2.95, -0.95, -2.50, -0.50), 11.9, 12.72, "wall")
    roof.slab(box(-3.01, -1.01, -2.44, -0.44), 12.72, 12.79, "kerb")
    for q in (-2.90, -2.63):
        roof.slab(box(q, -0.90, q + 0.08, -0.55), 12.79, 12.94, "tile")
    roof.slab(box(-2.99, -0.99, -2.46, -0.46), 12.94, 12.98, "tile")

    # Mast on the top parapet, bare as drawn.
    x, v = -10.15, -DEEP - 0.42
    iron.tube([(x, -DEEP + 0.05, 9.30), (x, v, 9.30)], 0.03, "iron", 10)
    iron.tube([(x, -DEEP - 0.02, 8.62), (x, v, 9.24)], 0.02, "iron", 8)
    iron.turned(x, v, [(0, 9.10), (0.075, 9.10), (0.075, 9.75), (0.058, 9.78), (0.050, 13.0), (0.034, 17.2), (0, 17.2)], "mast", 18)
    iron.turned(x, v, [(0, 17.2), (0.07, 17.26), (0.07, 17.30), (0, 17.36)], "brass", 18)
    iron.tube([(x + 0.09, v, 10.1), (x + 0.045, v, 17.1)], 0.006, "door", 5)

    # The hall of five arched doors.
    H, HT = 0.14, 5.10
    shell = Path.poly([(RIGHT, -DEEP), (FAR, -DEEP), (FAR, REAR), (RIGHT, REAR)])
    front = lambda u: on(shell, u, -DEEP)
    lights = [(on(shell, u, REAR), 1.05, 1.25, 1.75) for u in DOORS] + [(on(shell, FAR, v), 1.05, 1.25, 1.75) for v in (-3.2, -0.5, 2.2)]
    hall.wall(shell, 0.42, 0, HT + 0.55, [arch(front(u), H, 1.32, 3.15) for u in DOORS] + [arch(s, q, w, h) for s, q, w, h in lights], back="inside", reveal="trim")
    trimmed = [rect(front(u), 0, 1.98, 4.32) for u in DOORS] + [arch(s, q - 0.13, w + 0.30, h + 0.13) for s, q, w, h in lights]
    channels(hall, shell, [(0.03, shell.length - 0.15)], 0.88, HT - 0.12, 0.47, holes=trimmed)
    near, far = front(DOORS[0]) - 1.0, front(DOORS[-1]) + 1.0
    blocks(base, shell, 0.02, shell.length - 0.14, 0, 0.82, 0.05, rows=2, seed=9, holes=[(near, far)])
    for a, c in ((0.02, near), (far, shell.length - 0.14)):
        ledge(base, shell, a, c, 0.82, 0.10, 0.06, "kerb", fall=0.015)
    moulding(hall, shell, HT - 0.10, 0.17, "trim", high=0.18)
    hall.profile(shell, [(-0.47, HT + 0.552), (0.05, HT + 0.552), (0.08, HT + 0.60), (0.08, HT + 0.665), (-0.47, HT + 0.665)], "trim")
    for i, u in enumerate(DOORS):
        s = front(u)
        arched_door(hallwood, hallglass, shell, s, H, 1.32, 3.15)
        for k in (-1, 1):
            x = s + k * (0.66 + 0.165)
            for half, lo, hi, d in ((0.13, 0.0, 0.40, 0.095), (0.105, 0.40, 3.92, 0.065), (0.14, 3.92, 4.04, 0.105)):
                hall.block(shell, x - half, x + half, lo, hi, d, -0.004, "trim")
            curtain(hallin, shell, s + k * 0.70, s + k * 0.05, H + 0.02, 3.9, -0.50, tie=0.62 if i != 2 else 0.35, seed=60 + 3 * i + k)
        hall.block(shell, s - 0.97, s + 0.97, 4.04, 4.12, 0.075, -0.004, "trim")
        moulding(hall, shell, 4.12, 0.20, "trim", s - 1.03, s + 1.03, 0.16)
        flat(hall, shell, arch(s, H, 1.56, 3.15).difference(arch(s, H, 1.32, 3.15)).intersection(box(-99, H + 3.15, 99, 9)), 0.05, -0.004, "trim")
        flat(hall, shell, Polygon([(s - 0.075, H + 3.79), (s + 0.075, H + 3.79), (s + 0.12, 4.13), (s - 0.12, 4.13)]), 0.11, -0.004, "trim")
        hall.slab(box(u - 0.98, -DEEP - 0.42, u + 0.98, -DEEP - 0.10), -0.03, H - 0.01, "kerb")
    for i, (s, q, w, h) in enumerate(lights):
        casement(hallwood, hallglass, shell, s, q, w, h, 2, 4, -0.16, head="arch", mat="door")
        flat(hall, shell, arch(s, q, w + 0.26, h).difference(arch(s, q, w, h)), 0.045, -0.004, "trim")
        ledge(hall, shell, s - w / 2 - 0.2, s + w / 2 + 0.2, q - 0.13, 0.14, 0.12, "kerb", into=0.14)
        for k in (-1, 1):
            curtain(hallin, shell, s + k * 0.72, s + k * 0.12, q, q + h + 0.6, -0.50, tie=0.5, seed=90 + 2 * i + k)
    deck = box(RIGHT + 0.002, -DEEP + 0.41, FAR - 0.41, REAR - 0.41)
    hallin.slab(deck, 0.0, H, "oak")
    hallin.slab(deck, HT - 0.35, HT + 0.06, "roof", under="inside")
    for i in range(1, 5):
        x = RIGHT + (FAR - RIGHT) * i / 5
        hallin.slab(box(x - 0.16, -DEEP + 0.43, x + 0.16, REAR - 0.43), HT - 0.62, HT - 0.351, "inside")
    for u in DOORS[::2]:
        for k in range(6):
            x, v = u + 0.42 * cos(pi * k / 3), -0.5 + 0.42 * sin(pi * k / 3)
            hallin.tube([(u, -0.5, HT - 1.35), (x, v, HT - 1.45)], 0.010, "brass", 6)
            globe(hallin, x, v, HT - 1.40, HT - 1.62, 0.085)
        hallin.tube([(u, -0.5, HT - 0.35), (u, -0.5, HT - 1.42)], 0.014, "brass", 8)
    for i, (x, v) in enumerate([(1.4, 2.9), (4.6, 3.2), (8.0, 3.0), (11.4, 3.2), (13.6, 1.0), (13.4, -2.6)]):
        table(hallin, x, v, H, i)
    for i, (x, v) in enumerate([(-10.2, -4.45), (-8.4, 4.45), (-11.2, 4.5)]):
        table(inner, x, v, G + 0.012, 20 + i, cloth=False)

    grounds(group, mats)
    return group, mats, [b.make(mats) for b in (walls, trims, base, wood, panes, iron, floors, inner, roof, hall, hallwood, hallglass, hallin)]


def arched_door(b, g, path, s, z, w, spring, d=-0.17, mat="door"):
    """Two glazed leaves with low panels under a fanlight."""
    r, f = w / 2, 0.055
    whole, hole = arch(s, z, w, spring), arch(s, z + 0.01, w - 2 * f, spring - 0.01)
    flat(b, path, whole.difference(hole), d + 0.045, d - 0.045, mat)
    lip = z + spring
    flat(b, path, rect(s, lip - 0.05, w - 2 * f, 0.09), d + 0.055, d - 0.045, mat)
    # Fanlight: a small half ring and five spokes.
    cx, cz = s, lip + 0.04
    fan = hole.intersection(box(-99, cz, 99, 99))
    bars = [LineString([(cx + 0.17 * cos(q), cz + 0.17 * sin(q)), (cx + r * cos(q), cz + r * sin(q))]).buffer(0.013, cap_style=2) for q in [pi * k / 6 for k in range(1, 6)]]
    bars += [Point(cx, cz).buffer(0.19).difference(Point(cx, cz).buffer(0.162)), fan.difference(fan.buffer(-0.03))]
    flat(b, path, unary_union(bars).intersection(fan), d + 0.022, d - 0.022, mat)
    flat(g, path, fan, d + 0.002, d - 0.002, "glass")
    leaf = w / 2 - f
    for k in (-1, 1):
        c = s + k * leaf / 2
        outer = rect(c, z + 0.012, leaf - 0.005, spring - 0.065)
        light = rect(c, z + 0.72, leaf - 0.16, spring - 0.065 - 0.72 - 0.08)
        low = rect(c, z + 0.17, leaf - 0.16, 0.43)
        z0, z1 = light.bounds[1], light.bounds[3]
        cut = [box(c - 1, z0 + (z1 - z0) * i / 4 - 0.012, c + 1, z0 + (z1 - z0) * i / 4 + 0.012) for i in (1, 2, 3)] + [box(c - 0.012, 0, c + 0.012, 99)]
        flat(b, path, outer.difference(light).difference(low), d + 0.026, d - 0.026, mat)
        flat(b, path, light.intersection(unary_union(cut)), d + 0.016, d - 0.016, mat)
        flat(b, path, low, d + 0.008, d - 0.008, mat)
        flat(b, path, low.buffer(-0.05, join_style=2), d + 0.018, d + 0.006, mat)
        flat(g, path, light, d + 0.002, d - 0.002, "glass")
    b.tube([path.map(s + 0.07, z + 1.15, d + 0.03), path.map(s + 0.07, z + 1.15, d + 0.075), path.map(s + 0.19, z + 1.15, d + 0.075)], 0.009, "brass", 8)
    flat(b, path, rect(s + 0.07, z + 1.05, 0.035, 0.20), d + 0.031, d + 0.02, "brass")


def table(b, x, y, z, seed, cloth=True):
    """A round table with two or three light chairs, a little out of place."""
    r = random.Random(seed)
    b.turned(x, y, [(0, z), (0.24, z), (0.24, z + 0.03), (0.045, z + 0.07), (0.04, z + 0.70), (0.40, z + 0.71), (0.40, z + 0.735), (0, z + 0.735)], "wicker", 28)
    if cloth:
        n = 60
        wave = lambda k: 0.43 + 0.025 * sin(k * 2 * pi * 9 / n)
        rim = [(x + wave(k) * cos(2 * pi * k / n), y + wave(k) * sin(2 * pi * k / n)) for k in range(n)]
        pin = lambda t: (x + (t[0] - x) * 0.94, y + (t[1] - y) * 0.94, z + 0.742)
        for k in range(n):
            p, q = rim[k], rim[(k + 1) % n]
            b.face([(*p, z + 0.50), (*q, z + 0.50), pin(q), pin(p)], "cloth")
            b.face([pin(p), pin(q), (x, y, z + 0.742)], "cloth")
    for k in range(r.choice((2, 3))):
        w = r.uniform(0, 1) + k * 2.2
        cx, cy, turn = x + 0.78 * cos(w), y + 0.78 * sin(w), w + r.uniform(-0.3, 0.3)
        P = lambda u, v, h: (cx + u * cos(turn) - v * sin(turn), cy + u * sin(turn) + v * cos(turn), z + h)
        for v in (-0.2, 0.2):
            b.tube([P(-0.19, v, 0), P(-0.18, v, 0.44)], 0.014, "wicker", 6)
            b.tube([P(0.22, v, 0), P(0.18, v, 0.44), P(0.26, v * 0.95, 0.90)], 0.014, "wicker", 6)
        b.tube([P(0.26, -0.19, 0.90), P(0.285, 0, 0.93), P(0.26, 0.19, 0.90)], 0.015, "wicker", 6)
        for v in (-0.1, 0, 0.1):
            b.tube([P(0.185, v, 0.45), P(0.27, v, 0.91)], 0.008, "wicker", 5)
        b.slab(Polygon([P(-0.21, -0.22, 0)[:2], P(0.20, -0.21, 0)[:2], P(0.20, 0.21, 0)[:2], P(-0.21, 0.22, 0)[:2]]), z + 0.44, z + 0.465, "wicker")


ROUNDS = [Point(x, -12.4).buffer(1.5) for x in (-9.0, 0.4, 9.8)]
BEDS = [box(*q).difference(unary_union(ROUNDS).buffer(1.1)) for q in (
    (-24.0, -4.6, -17.6, 0.2), (-24.0, 2.4, -17.6, 7.2), (-14.0, 7.6, -7.6, 11.4), (-5.6, 7.6, 0.8, 11.4), (3.0, 7.6, 14.0, 11.4),
    (-12.6, -15.4, -5.4, -9.4), (-3.2, -15.4, 4.0, -9.4), (6.2, -15.4, 13.4, -9.4))] + ROUNDS
GARDENS = {"club": [q for shape in BEDS for q in kit.pieces(shape.buffer(-0.12))]}


def grounds(group, mats):
    """Garden, tennis court and round landing. They stay out of the list that build() returns, so the town does not take them for rooms."""
    g = Body("Lost • Garden and tennis court", group, 0.004)
    g.slab(unary_union([q.buffer(0.02).difference(q.buffer(-0.10)) for q in BEDS]), -0.10, 0.09, "kerb")
    house = unary_union([box(LEFT, -DEEP, RIGHT, DEEP), box(RIGHT - 0.1, -DEEP, FAR, REAR)])
    apron = box(LEFT - 3.6, -DEEP - 1.3, FAR + 1.0, DEEP + 1.0)
    walks = box(-26.0, -17.2, 16.6, 12.4).difference(unary_union(BEDS).buffer(0.02)).difference(apron)
    g.slab(walks, -0.06, 0.004, "path")
    g.slab(apron.difference(house), -0.05, 0.012, "pave")
    # Its edge is a course of stone that goes down past the street, which lies lower than the garden.
    whole = unary_union([walks, apron, *BEDS]).buffer(0.03)
    g.slab(whole.difference(whole.buffer(-0.24)).difference(unary_union(BEDS).buffer(0.03)).difference(house), -0.75, -0.008, "kerb")
    # Court of 23.77 by 10.97 m on red clay, lines in tape.
    x0, y0, x1, y1 = COURT
    g.slab(box(x0, y0, x1, y1), -0.08, 0.010, "clay")
    g.slab(box(x0 - 0.14, y0 - 0.14, x1 + 0.14, y1 + 0.14).difference(box(x0, y0, x1, y1)), -0.1, 0.05, "kerb")
    cy = (y0 + y1) / 2
    X, Y, S = 23.77 / 2, 10.97 / 2, 8.23 / 2
    tapes = [box(-6.4, -0.025, 6.4, 0.025)]
    for k in (-1, 1):
        tapes += [box(-X, k * Y - 0.025, X, k * Y + 0.025), box(-X, k * S - 0.025, X, k * S + 0.025), box(k * X - 0.05, -Y, k * X + 0.05, Y), box(k * 6.4 - 0.025, -S, k * 6.4 + 0.025, S)]
    g.slab(affinity.translate(unary_union(tapes), NET, cy), 0.0, 0.0135, "tape")
    g.make(mats)
    tennis.set_out(group, (NET, cy), 0.010, y0 + 0.85)

    # The round landing: a stone drum in the sea with a kerb, steps to the boats and mooring posts.
    q = Body("Round landing", group, 0.008)
    (cx, cy), r = LANDING, RADIUS
    drum = Point(cx, cy).buffer(r - 0.05, 48)
    q.slab(Point(cx, cy).buffer(r - 0.55, 48), -0.5, 0.030, "pave")
    q.slab(Point(cx, cy).buffer(r, 48).difference(Point(cx, cy).buffer(r - 0.56, 48)), -0.35, 0.070, "kerb")
    q.slab(drum, -3.2, -0.36, "quay")
    blocks(q, Path(("arc", (cx, cy), r - 0.05, 0, 360), closed=True), 0, 2 * pi * (r - 0.05) - 0.01, -2.9, -0.36, 0.03, "quay", 0.9, 6, 4)
    for k in range(7):
        q.slab(box(cx - 1.1, cy - r - 0.02 - 0.30 * (k + 1), cx + 1.1, cy - r + 0.05 - 0.30 * k), -3.0, -0.16 * (k + 1) + 0.03, "kerb")
    for w in (150, 180, 210, 240, 300, 330):
        x, y = cx + (r - 0.32) * cos(radians(w)), cy + (r - 0.32) * sin(radians(w))
        q.turned(x, y, [(0, 0.07), (0.15, 0.07), (0.15, 0.11), (0.09, 0.14), (0.08, 0.36), (0.14, 0.42), (0.13, 0.47), (0, 0.50)], "iron", 20)
    q.slab(Polygon([(cx + 6, cy - 2.2), (-26.0, -3.4), (-26.0, -0.2), (cx + 6, cy + 2.4)]).difference(Point(cx, cy).buffer(r - 0.02, 48)), -0.35, 0.014, "pave")
    q.make(mats)


# The ginnasio of 1938 -----------------------------------------------------------------

def frame(b, path, s, z, w, h, leaves, rows, bars=1, d=-0.15, head=None, g=None, mat="joinery"):
    """A window frame with its bars. g: where the glass goes; without it there is none."""
    casement(b, g or Body("none", None), path, s, z, w, h, leaves, rows, d, mat, head, bars=bars, muntin=0.03)


def band(b, path, s0, s1, z, h, out=0.09, mat="trim"):
    """The thin projecting sill or lintel that runs a little past each window."""
    b.block(path, s0, s1, z + 0.0015, z + h - 0.0015, out, -0.02, mat)


def ginnasio():
    group = bpy.data.collections.new("Unbuilt • Ginnasio")
    bpy.context.scene.collection.children.link(group)
    # Finished as the town's elementary school was, four years before: the same white, the same cement and the same pale joinery.
    mats = dict(wall=M.plaster("Ginnasio white", "ece4d3"), trim=M.plaster("Ginnasio cement", "a69f92", rough=0.8, dust=0), base=M.plaster("Ginnasio plinth", "8f897d", rough=0.85),
                joinery=M.paint("Ginnasio joinery", "b4baa8"), door=M.paint("White door", "e6e2d4", 0.34), glass=M.glass(), iron=M.paint("Wrought iron", "1d2022", 0.45, 0.4),
                room=bright.wall("Ginnasio rooms", "efe7d5"), hall=bright.terrazzo("Hall terrazzo"), pave=M.surface("Pavement stone", "marble_01", "cbbfa6", 0.7, 0.5, 0.004),
                tread=M.terrazzo("Ginnasio steps", "cfc6b4", ["e9e2d2", "a79d8b", "7d766a"], 0.35, 90), roof=M.roofing("Roof screed"),
                dado=bright.oil("School dado", "b9c6bd"), line=M.paint("School dado line", "5d7a72", 0.4), oak=bright.veneer("Oak", "b08a5c", 0.36), milk=bright.opal("Opal lamp"),
                brass=M.paint("Brass", "a88746", 0.3, 0.9))
    walls, parts, sashes, rooms, panes = (Body("Unbuilt • Ginnasio " + n, group, v) for n, v in (
        ("walls", 0.010), ("details", 0.007), ("window frames", 0.003), ("rooms", 0.005), ("glass", 0)))
    GF, UP, LOW, TOP = 0.82, 4.95, 5.70, 8.90
    T = 0.40
    c1, r1, c2, r2 = (2.9, 12.7), 2.9, (29.5, 11.9), 2.4

    low = Path(("line", (17.9, 9.5), (8.9, 9.5)), ("line", (8.9, 9.5), (8.9, 12.9)), ("line", (8.9, 12.9), (5.8, 12.9)), ("line", (5.8, 12.9), (5.8, 12.7)),
               ("arc", c1, r1, 0, 180), ("line", (0, 12.7), (0, 1.9)), ("line", (0, 1.9), (22.2, 1.9)))
    ground = Path(("line", (22.2, 1.9), (22.2, 0)), ("line", (22.2, 0), (28.5, 0)), ("line", (28.5, 0), (28.5, 9.5)), ("line", (28.5, 9.5), (29.5, 9.5)),
                  ("arc", c2, r2, -90, 90), ("line", (29.5, 14.3), (17.9, 14.3)), ("line", (17.9, 14.3), (17.9, 9.5)))
    upper = Path(("line", (22.2, 0), (28.5, 0)), ("line", (28.5, 0), (28.5, 9.5)), ("line", (28.5, 9.5), (29.5, 9.5)), ("arc", c2, r2, -90, 90),
                 ("line", (29.5, 14.3), (17.9, 14.3)), ("line", (17.9, 14.3), (17.9, 1.9)), ("line", (17.9, 1.9), (22.2, 1.9)), ("line", (22.2, 1.9), (22.2, 0)), closed=True)

    # Openings as (path, s, z, w, h, leaves, rows, bars).
    L = [(low, on(low, x, 1.9), 1.62, 4.10, 1.62, 4, 4, 2) for x in (5.30, 11.45, 17.45)]
    L += [(low, on(low, 0, 9.70), 1.62, 4.10, 1.62, 4, 4, 2), (low, on(low, 16.42, 9.5), 1.72, 2.50, 1.50, 3, 4, 2), (low, on(low, 10.45, 9.5), 1.72, 2.60, 1.50, 3, 4, 2)]
    lower = [(ground, on(ground, 23.68, 0), 1.62, 2.10, 1.62, 2, 4, 2), (ground, on(ground, 28.5, 6.40), 1.62, 2.05, 1.62, 2, 4, 2)]
    lower += [(ground, on(ground, x, 14.3), 1.62, w, 1.62, n, 4, 2) for x, w, n in ((25.6, 1.40, 2), (23.15, 0.90, 1), (20.5, 1.45, 2))]
    above = [(upper, on(upper, 23.68, 0), 5.92, 2.10, 1.45, 2, 4, 2), (upper, on(upper, 28.5, 5.36), 5.92, 4.10, 1.45, 4, 4, 2), (upper, on(upper, 17.9, 10.9), 5.92, 2.50, 1.45, 3, 4, 2)]
    above += [(upper, on(upper, x, 14.3), 5.92, w, 1.45, n, 4, 2) for x, w, n in ((25.6, 1.40, 2), (23.15, 0.90, 1), (20.5, 1.45, 2))]
    prow = radians(70) * r2
    bend = lambda p: next(p.at[i] + p.parts[i][1] / 2 for i in range(len(p.parts)) if p.parts[i][0][0] == "arc")
    lower.append((ground, bend(ground), 1.62, 2 * prow, 1.62, 8, 4, 1))
    above.append((upper, bend(upper), 5.92, 2 * prow, 1.45, 8, 4, 1))
    corner_g, corner_u = on(ground, 28.5, 0), on(upper, 28.5, 0)
    hole = lambda q: rect(q[1], q[2], q[3], q[4])

    door = on(ground, 22.2, 1.0)
    back = on(low, 13.30, 9.5)
    side_door = on(low, 6.45, 12.9)
    s_low, s_gal = on(low, 17.9, 1.9), on(upper, 20.0, 1.9)
    porthole = disc(on(low, 7.85, 12.9), 2.58, 0.50)
    walls.wall(low, T, 0, [(0, LOW), (s_low, LOW), (s_low, UP), (low.length, UP)], [hole(q) for q in L] + [rect(back, GF, 1.10, 2.40), rect(back - 0.93, 1.72, 0.76, 1.50), rect(back + 0.93, 1.72, 0.76, 1.50), arch(side_door, GF, 0.92, 1.72), porthole], face="wall", back="room")
    walls.wall(ground, T, 0, UP, [hole(q) for q in lower] + [rect(door, GF, 1.10, 2.55), rect(corner_g, 1.62, 3.0, 9)], face="wall", back="room")
    arches = [arch(on(upper, 17.9, y), UP + 0.02, 1.90, 1.75) for y in (3.45, 5.80)]
    walls.wall(upper, T, UP, TOP, [hole(q) for q in above] + arches + [disc(s_gal, 7.20, 0.76), rect(corner_u, 0, 3.0, 7.75)], face="wall", back="room")
    for y in (3.45, 5.80):
        frame(sashes, upper, on(upper, 17.9, y), UP + 0.02, 1.90, 1.75, 3, 5, 2, head="arch", g=panes, mat="joinery")
    for q in L + lower + above:
        p, s, z, w, h, leaves, rows, bars = q
        frame(sashes, p, s, z, w, h, leaves, rows, bars, g=panes, mat="joinery")
        over = 0.20 if w < 5 else 0.12
        band(parts, p, s - w / 2 - over, s + w / 2 + over, z - 0.08, 0.08, 0.11, "trim")
        band(parts, p, s - w / 2 - over, s + w / 2 + over, z + h, 0.08, 0.09, "trim")
        for k in (-1, 1):
            parts.block(p, s + k * (w / 2 + 0.037) - 0.035, s + k * (w / 2 + 0.037) + 0.035, z + 0.001, z + h - 0.001, 0.05, -0.02, "trim")
    # The stair light turns the corner and climbs through both floors.
    tall = Path.poly([(26.5, 0), (28.5, 0), (28.5, 2.0)])
    frame(sashes, tall, 2.0, 1.62, 3.0, 6.13, 2, 14, 3, g=panes, mat="joinery")
    band(parts, tall, 0.30, 3.70, 1.54, 0.08, 0.11, "trim")
    band(parts, tall, 0.30, 3.70, 7.75, 0.08, 0.09, "trim")
    for k in (-1, 1):
        parts.block(tall, 2 + k * 1.537 - 0.035, 2 + k * 1.537 + 0.035, 1.621, 7.749, 0.05, -0.02, "trim")
    # Portholes: a moulded ring and a cross of bars.
    for p, s, z, r in ((upper, s_gal, 7.20, 0.76), (low, on(low, 7.85, 12.9), 2.58, 0.50)):
        flat(parts, p, disc(s, z, r + 0.11, 64).difference(disc(s, z, r, 64)), 0.05, -0.01, "trim", step=9)
        flat(parts, p, disc(s, z, r + 0.05, 64).difference(disc(s, z, r - 0.001, 64)), 0.075, -0.01, "trim", step=9)
        if r < 0.6:
            bars = [box(s + k * 0.17 - 0.014, z - r, s + k * 0.17 + 0.014, z + r) for k in (-1, 0, 1)] + [box(s - r, z + k * 0.17 - 0.014, s + r, z + k * 0.17 + 0.014) for k in (-1, 0, 1)]
            flat(sashes, p, disc(s, z, r).difference(disc(s, z, r - 0.06)).union(unary_union(bars).intersection(disc(s, z, r - 0.03))), -0.13, -0.18, "joinery")
            panes.panel(p, disc(s, z, r - 0.05), -0.153, -0.157, "glass", "glass", "glass", "glass")
    # Copings, plinth and the line where the low roof meets the tall block.
    low2 = Path(*[p for p, _ in low.parts[:-1]], ("line", (0, 1.9), (17.9, 1.9)))
    coping(parts, low2, T, LOW, "trim", out=0.06, high=0.12)
    coping(parts, upper, T, TOP, "trim", out=0.07, high=0.13)
    walls_foot = unary_union([rect(back, 0, 1.10, 3), rect(side_door, 0, 0.92, 3), box(on(low, 19.7, 1.9), 0, 99, 1)])
    for p, cut in ((low, walls_foot), (ground, box(0, 0, 1.9, 1))):
        shape = box(0, 0, p.length, GF - 0.02).difference(cut)
        flat(parts, p, shape, 0.045, -0.01, "base")
    band(parts, upper, on(upper, 17.9, 1.9) + 0.01, on(upper, 22.2, 1.9) - 0.01, LOW + 0.03, 0.07, 0.05, "trim")

    # The long canopy over the classrooms, with a thin turned-down edge.
    parts.slab(box(1.93, 0.35, 22.19, 1.91), 3.86, 3.97, "wall")
    parts.slab(box(1.93, 0.35, 22.19, 0.42).union(box(1.93, 0.35, 2.0, 1.91)), 3.80, 3.859, "wall")
    # Entrance steps under it, with a low round-ended wall.
    for k in range(5):
        x = 19.75 + 0.33 * k
        parts.slab(box(x, 0.20, 22.21, 1.89), GF * k / 5 + (0 if k == 0 else 0.001), GF * (k + 1) / 5 - 0.04, "tread")
        parts.slab(box(x - 0.02, 0.20, 22.21, 1.89), GF * (k + 1) / 5 - 0.0399, GF * (k + 1) / 5, "tread")
    cheek = Polygon([(22.19, 0.0), (22.19, 0.18), (19.75, 0.18)] + kit.arc_points((19.75, 0.36), 0.18, 270, 100, 14) + kit.arc_points((19.75, 0.36), 0.36, 100, 270, 20))
    parts.slab(cheek.buffer(0), 0, 1.30, "wall")
    parts.slab(cheek.buffer(0.025, join_style=2).intersection(box(0, -1, 22.19, 9)), 1.301, 1.36, "trim")

    # Two-leaf doors, set open a little so that the hall shows.
    for p, s, w, h in ((ground, door, 1.10, 2.55), (low, back, 1.10, 2.40)):
        z = GF
        flat(sashes, p, rect(s, z, w, h).difference(rect(s, z - 1, w - 0.12, h + 0.94)), -0.12, -0.20, "joinery")
        for k in (-1, 1):
            hinge = p.map(s + k * (w / 2 - 0.06), 0, -0.20)
            a = p.map(s + k * (w / 2 - 0.06), 0, -0.20 - (w / 2 - 0.07))
            leaf = Path.poly([(hinge.x, hinge.y), (a.x, a.y)])
            n = leaf.length
            solid = box(0, z + 0.01, n, z + h - 0.07)
            cut = [box(0.09, z + 0.95 + 0.37 * i, n - 0.09, z + 0.95 + 0.37 * i + 0.33) for i in range(4)]
            flat(sashes, leaf, solid.difference(unary_union(cut)), 0.02, -0.02, "joinery")
            for q in cut:
                panes.panel(leaf, q, 0.002, -0.002, "glass", "glass", "glass", "glass")

    # The lights on either side of the garden door, and the arched door of the lavatories, shut.
    for k in (-1, 1):
        frame(sashes, low, back + k * 0.93, 1.72, 0.76, 1.50, 1, 4, 2, g=panes, mat="joinery")
        band(parts, low, back + k * 0.93 - 0.38, back + k * 0.93 + 0.38, 1.64, 0.08, 0.05, "trim")
    whole = arch(side_door, GF + 0.012, 0.80, 1.72)
    sashes.panel(low, arch(side_door, GF, 0.92, 1.72).difference(arch(side_door, GF - 0.1, 0.80, 1.82)), -0.12, -0.20, "joinery", "joinery", "joinery", "joinery")
    for k in range(9):
        sashes.panel(low, whole.intersection(box(side_door - 0.40 + 0.089 * k, 0, side_door - 0.40 + 0.089 * (k + 1) - 0.004, 9)), -0.145, -0.180, "joinery", "joinery", "joinery", "joinery")

    # Rooms from the plan: three classrooms, corridor, round classroom, kitchen, refectory, office, hall and stair.
    low_in = unary_union([box(0.39, 2.29, 22.5, 9.11), box(0.39, 2.29, 5.41, 12.7), Point(c1).buffer(2.51, 48), box(5.3, 8.9, 8.51, 12.51)])
    high_in = unary_union([box(22.59, 0.39, 28.11, 9.8), box(18.29, 9.89, 29.5, 13.91), Point(c2).buffer(2.01, 48)])
    gallery = box(18.29, 2.29, 22.21, 9.9)
    well = box(25.2, 0.39, 28.11, 4.7)
    rooms.slab(low_in.union(high_in), 0.3, GF + 0.002, "hall", "tread")
    rooms.slab(low_in.difference(gallery).difference(high_in), UP - 0.33, UP + 0.05, "roof", "room", "room")
    rooms.slab(high_in.union(gallery).difference(well), UP - 0.33, UP + 0.02, "hall", "room", "room")
    rooms.slab(high_in.union(gallery.buffer(0.02)), TOP - 0.42, TOP - 0.05, "roof", "room", "room")
    zc = UP - 0.331
    for x in (7.4, 14.8):
        rooms.slab(box(x, 2.31, x + 0.40, 7.29), GF + 0.003, zc, "room")
    hallwall = Path.poly([(0.40, 7.70), (22.2, 7.70)])
    rooms.wall(hallwall, -0.40, GF + 0.003, zc, [rect(x - 0.4, GF, 1.0, 2.25) for x in (6.5, 13.9, 21.3)] + [rect(x - 0.4, 2.0, 1.7, 1.2) for x in (11.0, 17.6)], face="room")
    side = Path.poly([(22.2, 2.31), (22.2, 9.49)])
    rooms.wall(side, 0.39, GF + 0.003, zc, [rect(6.1, GF, 1.2, 2.4)], face="room")
    rooms.wall(side, 0.39, UP + 0.021, TOP - 0.421, [rect(5.6, UP, 1.0, 2.3)], face="room")
    for lo, hi in ((GF + 0.003, zc), (UP + 0.021, TOP - 0.421)):
        rooms.slab(box(22.6, 4.80, 25.1, 5.0), lo, hi, "room")
        cross = Path.poly([(22.6, 9.50), (28.1, 9.50)])
        rooms.wall(cross, -0.39, lo, hi, [rect(1.6, lo, 0.9, 2.2)], face="room")
        rooms.slab(box(23.9, 9.90, 24.1, 13.9), lo, hi, "room")
    # Stair: a straight flight along the end wall, winders, and a landing.
    rise, z = (UP - GF) / 24, GF
    for k in range(10):
        z += rise
        rooms.slab(box(26.95, 0.75 + 0.28 * k, 28.10, 0.75 + 0.28 * (k + 1) + 0.02), z - rise - 0.12, z, "tread")
    pivot = (26.85, 3.62)
    for k in range(5):
        z += rise
        a0, a1 = radians(36 * k), radians(36 * (k + 1))
        rooms.slab(Polygon([pivot, (pivot[0] + 1.5 * cos(a0), pivot[1] + 1.5 * sin(a0)), (pivot[0] + 1.5 * cos((a0 + a1) / 2), pivot[1] + 1.5 * sin((a0 + a1) / 2)), (pivot[0] + 1.5 * cos(a1), pivot[1] + 1.5 * sin(a1))]).intersection(box(25.3, 3.0, 28.1, 4.7)), z - rise - 0.12, z, "tread")
    for k in range(9):
        z += rise
        rooms.slab(box(25.55, 3.6 - 0.28 * (k + 1) - 0.02, 26.70, 3.6 - 0.28 * k), z - rise - 0.12, z, "tread")
    rooms.slab(box(26.74, 0.95, 26.88, 3.6), GF + 0.003, UP + 0.9, "room")

    # Terrace and pergola between the two round ends, with the two round columns of the plan and a half column at either end.
    # Heights from the rear front, read against its 0.88 m of plinth: beam 3.22 to 3.50, rafters every 0.46 m with their ends out in front, and one thin
    # slab edge at 3.86 to 4.04 that runs on beyond the pergola as a hood over the lavatories, 1.35 m deep (the broken line of the plan).
    parts.slab(box(8.86, 9.46, 17.94, 13.45), 0, GF - 0.10, "base")
    parts.slab(box(8.86, 9.46, 17.94, 13.50), GF - 0.0999, GF, "pave", "trim")
    # The arched door stands as high as the terrace and the drawing shows no step to it, so the terrace runs on past it as a landing under the hood (inferred).
    landing = box(5.10, 12.88, 8.861, 14.10).difference(Point(c1).buffer(r1 - 0.02, 64))
    parts.slab(landing, 0, GF - 0.10, "base")
    parts.slab(landing.union(box(5.10, 12.88, 8.861, 14.15).difference(Point(c1).buffer(r1 - 0.02, 64))), GF - 0.0999, GF - 0.0005, "pave", "trim")
    for k in range(4):
        parts.slab(box(11.96, 13.50 + 0.32 * k, 14.56, 13.50 + 0.32 * (k + 1)), 0, GF * (4 - k) / 5, "tread")
    for x in (8.90, 11.78, 14.74, 17.90):
        parts.turned(x, 12.92, [(0.19, GF), (0.19, GF + 0.06), (0.165, GF + 0.08), (0.160, 3.218)], "wall", 40)
    parts.slab(box(8.92, 12.78, 17.88, 13.06), 3.219, 3.50, "wall")
    for k in range(19):
        x = 9.22 + 0.46 * k
        parts.slab(box(x, 9.51, x + 0.10, 13.42), 3.501, 3.859, "wall")
    parts.slab(box(5.10, 12.88, 8.90, 14.25).difference(Point(c1).buffer(r1 - 0.02, 64)).union(box(8.89, 12.80, 17.88, 13.52)), 3.86, 4.04, "wall", "trim", "wall")
    # The hatch in the foot of the terrace, below the kitchen.
    parts.slab(box(16.50, 13.42, 17.60, 13.462), 0.10, 0.70, "iron")
    for k in range(9):
        parts.tube([(16.58 + 0.118 * k, 13.475, 0.12), (16.58 + 0.118 * k, 13.475, 0.69)], 0.009, "iron", 8)

    # The mast on the corner of the tall block.
    for z in (7.75, 8.70):
        parts.slab(box(21.90, -0.22, 22.35, 0.02), z, z + 0.10, "wall")
    parts.turned(22.02, -0.13, [(0, 7.45), (0.06, 7.45), (0.055, 9.2), (0.03, 15.3), (0, 15.3)], "joinery", 18)
    parts.turned(22.02, -0.13, [(0, 15.3), (0.06, 15.36), (0.06, 15.40), (0, 15.45)], "joinery", 18)
    ginnasio_rooms(group, rooms, GF, zc)
    return group, mats, [b.make(mats) for b in (walls, parts, sashes, panes, rooms)]


def ginnasio_rooms(group, rooms, level, ceiling):
    """Dado, lamps and furniture. The plan names the rooms: three classrooms with a fourth in the round end, a kitchen, a refectory and the head's room. All the fittings are inferred."""
    z = level + 0.003
    for n, x in enumerate((0.40, 7.80, 15.20)):
        a, b = x + 0.002, x + 6.998
        for lo, hi, mat, out in ((z, z + 1.30, "dado", 0.004), (z + 1.30, z + 1.325, "line", 0.006), (z, z + 0.10, "oak", 0.014)):
            rooms.cube(a, 2.312, lo, a + out, 7.298, hi, mat)
            rooms.cube(b - out, 2.312, lo, b, 7.298, hi, mat)
        for u in (2.2, 4.9):
            rooms.tube([(x + u, 4.8, ceiling - 0.002), (x + u, 4.8, ceiling - 0.60)], 0.008, "brass", 8)
            rooms.turned(x + u, 4.8, [(0, ceiling - 0.94)] + [(0.17 * sin(pi * k / 12), ceiling - 0.77 - 0.17 * cos(pi * k / 12)) for k in range(1, 12)] + [(0.05, ceiling - 0.60), (0, ceiling - 0.60)], "milk", 24)
        scuola.classroom(group, level + 0.002, (x + 0.007, 4.80), [(x + 2.43 + 1.12 * i, 3.175 + 1.52 * j) for i in range(4) for j in range(3)], seed=20 + n)
    for lo, hi, mat, out in ((z, z + 0.10, "oak", 0.014),):                                           # skirting of the refectory, broken at its doors
        rooms.cube(24.11, 9.912, lo, 29.5, 9.912 + out, hi, mat)
        rooms.cube(24.11, 13.888 - out, lo, 29.5, 13.888, hi, mat)
    for x in (25.9, 28.9):
        rooms.tube([(x, 11.9, ceiling - 0.002), (x, 11.9, ceiling - 0.60)], 0.008, "brass", 8)
        rooms.turned(x, 11.9, [(0, ceiling - 0.94)] + [(0.17 * sin(pi * k / 12), ceiling - 0.77 - 0.17 * cos(pi * k / 12)) for k in range(1, 12)] + [(0.05, ceiling - 0.60), (0, ceiling - 0.60)], "milk", 24)
    scuola.refectory(group, level + 0.002, (25.70, 11.90), (29.70, 11.90))


# Casa del Balilla ---------------------------------------------------------------------

GLYPHS = {
    "O": [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]], "P": [[(0, 0), (0, 1), (1, 1), (1, 0.45), (0, 0.45)]], "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.8, 0.5)]],
    "R": [[(0, 0), (0, 1), (1, 1), (1, 0.5), (0, 0.5)], [(0.35, 0.5), (1, 0)]], "A": [[(0, 0), (0, 0.55), (0.5, 1), (1, 0.55), (1, 0)], [(0, 0.38), (1, 0.38)]],
    "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]], "Z": [[(0, 1), (1, 1), (0, 0), (1, 0)]], "I": [[(0.5, 0), (0.5, 1)]], "L": [[(0, 1), (0, 0), (1, 0)]],
    "B": [[(0, 0), (0, 1), (0.85, 1), (0.85, 0.54), (0, 0.54)], [(0.85, 0.54), (1, 0.5), (1, 0), (0, 0)]], "F": [[(0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.8, 0.5)]], "X": [[(0, 0), (1, 1)], [(0, 1), (1, 0)]],
    ".": [[(0.42, 0.04), (0.58, 0.04)]]}


def letter(b, path, c, s, z, w, h, mat="letters", thick=0.034):
    shape = unary_union([LineString([(s + p * w, z + q * h) for p, q in line]).buffer(thick / 2, cap_style=3, join_style=2) for line in GLYPHS[c]])
    flat(b, path, shape, 0.045, -0.005, mat)


def balilla_palette():
    return dict(
        wall=M.plaster("Balilla white", "ece2cd"), inside=M.plaster("Balilla interior", "efe9dc", grain=0.5, dust=0), ochre=M.plaster("Balilla cream", "eadcba", dust=0.25),
        trim=M.plaster("Balilla cement coping", "a69f92", rough=0.85, dust=0), kerb=M.stone("Balilla dressed stone", "d0c6b0", "b3a68c", rough=0.7),
        plinth=M.plaster("Balilla plinth", "cdbf9f", grain=1.5, dust=0.5), joinery=M.paint("Balilla joinery", "3d5a50", 0.36), door=M.paint("Balilla doors", "4a5f52", 0.32),
        iron=M.paint("Balilla iron", "1d2022", 0.45, 0.4), zinc=M.paint("Balilla zinc", "8b8d8a", 0.42, 0.7), glass=M.glass(), letters=M.paint("Balilla letters", "3a3733", 0.4, 0.3),
        dark=M.terrazzo("Balilla dark terrazzo", "4a3a34", ["2f2a26", "8d8475", "6b4a3a"], 0.3), pale=M.terrazzo("Balilla pale terrazzo", "d8cdb8", ["8d8475", "f1ebdf", "ad6643"], 0.3),
        floor=M.tiles("Balilla porch tiles", "ddd0b6", "a8695a", 0.20, 0.33), boards=palestra.floor("Balilla gymnasium floor"), roof=M.surface("Balilla roof", "sandy_gravel", "918877", 0.6, 0.5, 0.004),
        milk=M.paint("Balilla opal glass", "f4f0e4", 0.2), brass=M.paint("Balilla brass", "a88746", 0.3, 0.9), cloth=M.plaster("Balilla curtains", "e9e2d0", 0.95, 0.3, 0),
        mast=M.paint("Balilla mast", "e9e6dc", 0.35), pave=M.surface("Balilla pavement", "marble_01", "cbbfa6", 0.7, 0.5, 0.004))


def balilla():
    group = bpy.data.collections.new("Lost • Casa del Balilla")
    bpy.context.scene.collection.children.link(group)
    mats = balilla_palette()
    make = lambda name, bevel=0.0: Body("Lost • Balilla " + name, group, bevel)
    walls, trims, wood, panes, iron, floors, inner = make("walls", 0.012), make("dressings", 0.006), make("joinery", 0.003), make("glazing"), make("ironwork"), make("floors and roofs"), make("rooms", 0.005)
    # Measured on the aerial of about 1938, to some 0.4 m: hall 17.2 by 9.0 and 9.3 high, low part behind it, loggia with a
    # terrace on top, the vault of the first arch and the round room. The front follows the perspective of 1933.
    P, H, LOW, REAR_, TER = 0.85, 9.30, 6.20, 6.20, 4.25    # plinth, hall, round room, rear, terrace
    F, V, E0, E1 = -3.50, -1.40, 7.55, 13.25                # porch front, hall front, hall back, rear front
    X0, X1, X2, X3, XR, XL = -0.50, 8.10, 3.10, 20.35, 9.00, -2.40
    R, CX, CY, B = 2.60, -2.55, -0.90, 1.70                  # round end of the low room, and its back wall
    D, T = V - F, 0.42

    def glazed(path, s, z, w, h, leaves, rows, bars=2, d=-0.16, blind=None, sill=True, mat=None):
        casement(wood, panes, path, s, z, w, h, leaves, rows, d, bars=bars, muntin=0.03)
        if sill:
            ledge(trims, path, s - w / 2 - 0.10, s + w / 2 + 0.10, z - 0.11, 0.12, 0.12, "kerb", into=0.14)

    # The round-ended room beside the arches.
    low = Path(("line", (X0, B), (CX, B)), ("arc", (CX, CY), R, 90, 270), ("line", (CX, F), (X0, F)))
    turn = lambda deg: low.at[1] + radians(deg - 90) * R
    bend, wide, north = turn(222), radians(62) * R, turn(142)
    terrace_door = on(low, -1.45, B)
    walls.wall(low, T, 0, LOW - 0.12, [rect(bend, 1.95, wide, 2.70), rect(north, 1.95, 1.30, 2.70), rect(terrace_door, TER, 1.10, 1.45)], back="inside", reveal="ochre")
    glazed(low, bend, 1.95, wide, 2.70, 5, 6, 2)
    glazed(low, north, 1.95, 1.30, 2.70, 2, 6)
    casement(wood, panes, low, terrace_door, TER, 1.10, 1.45, 2, 3, -0.16, mat="door")
    coping(trims, low, T, LOW - 0.12, "trim")

    # The tall hall, blind but for its glazed corner and a tall door to the terrace.
    hall = Path.poly([(X2, V), (X3, V), (X3, E0), (X2, E0)], closed=True)
    c = on(hall, X3, V)
    f1, f2, tall = c - 1.24, c + 1.62, 7.30
    doors = [on(hall, x, V) for x in (X0 + 8.6 / 2 + 0.35, X0 + 8.6 * 5 / 6)]
    out = on(hall, 5.25, E0)
    holes = [rect(f1, P, 1.06, tall), rect(f2, P, 1.62, tall), rect(out, TER, 1.40, 3.95)] + [arch(s, P, 1.05, 2.2) for s in doors]
    walls.wall(hall, T, 0, H - 0.14, holes, back="inside", reveal="ochre")
    for s, w, n in ((f1, 1.06, 2), (f2, 1.62, 2)):
        glazed(hall, s, P, w, tall, n, 14, 2, sill=False)
    # A sunk frame in two steps round each tall light, open towards the corner shaft.
    for s, w, side in ((f1, 1.06, -1), (f2, 1.62, 1)):
        far = lambda k: s + side * (w / 2 + k)
        near = c + side * 0.30
        light = rect(s, P - 1, w, tall + 1)
        one = box(min(near, far(0.34)), P, max(near, far(0.34)), P + tall + 0.30)
        two = box(min(near, far(0.92)), P, max(near, far(0.92)), P + tall + 0.62)
        flat(trims, hall, one.difference(light), 0.05, -0.01, "wall")
        flat(trims, hall, two.difference(one.buffer(0.001, join_style=2)).difference(light), 0.12, -0.01, "ochre")
    glazed(hall, out, TER, 1.40, 3.95, 2, 7, 2, sill=False)
    coping(trims, hall, T, H - 0.14, "trim", out=0.06)
    # The plinth runs round the front and the south side.
    porch_cut = box(-1, -1, on(hall, X1 + 0.02, V), 9)
    for path, cut in ((low, box(-1, -1, on(low, CX, B), 9)), (hall, porch_cut.union(box(on(hall, X3, E0), -1, 99, 9)))):
        flat(trims, path, box(0, 0, path.length, P - 0.05).difference(cut), 0.05, -0.01, "plinth")
        flat(trims, path, box(0, P - 0.0499, path.length, P).difference(cut), 0.075, -0.01, "kerb")

    # The corner shaft: two colours of terrazzo in bands, plain, and the mast above it.
    x, y = X3 + 0.02, V - 0.02
    step = (H - 0.45 - P) / 12
    for k in range(12):
        z0 = P + 0.02 + k * step
        iron.turned(x, y, [(0, z0), (0.235, z0), (0.235, z0 + step - 0.12), (0, z0 + step - 0.12)], "pale" if k % 2 else "dark", 40)
        iron.turned(x, y, [(0, z0 + step - 0.12), (0.265, z0 + step - 0.12), (0.265, z0 + step), (0, z0 + step)], "kerb", 40)
    z0 = H - 0.43
    iron.turned(x, y, [(0, z0), (0.23, z0), (0.23, z0 + 0.50), (0.17, z0 + 0.60), (0.09, z0 + 0.67), (0.06, z0 + 0.68), (0.045, z0 + 5.6), (0, z0 + 5.6)], "mast", 28)
    iron.turned(x, y, [(0, z0 + 5.6), (0.07, z0 + 5.66), (0.07, z0 + 5.71), (0, z0 + 5.76)], "brass", 18)
    iron.tube([(x - 0.08, y - 0.02, z0 + 0.75), (x - 0.05, y - 0.02, z0 + 5.5)], 0.005, "zinc", 5)

    # The low part behind the hall, on a cellar.
    UP = 1.50
    tail = Path.poly([(X3, E0), (X3, E1), (XR, E1), (XR, E0)])
    rear = lambda x: on(tail, x, E1)
    holes = [rect(rear(18.65), 2.45, 2.40, 1.80), rect(rear(15.05), UP, 0.95, 2.55)]
    holes += [rect(rear(x), 3.45, 0.50, 0.60) for x in (12.95, 11.60, 10.25)] + [rect(rear(x), 0.40, 0.62, 0.62) for x in (17.9, 12.6, 11.4, 10.1)]
    walls.wall(tail, T, 0, REAR_ - 0.14, holes, back="inside", reveal="ochre")
    glazed(tail, rear(18.65), 2.45, 2.40, 1.80, 3, 4, 2)
    casement(wood, panes, tail, rear(15.05), UP, 0.95, 2.55, 2, 5, -0.16, mat="door")
    for x in (12.95, 11.60, 10.25):
        glazed(tail, rear(x), 3.45, 0.50, 0.60, 1, 2, 1, sill=False)
    for x in (17.9, 12.6, 11.4, 10.1):
        for k in range(5):
            q = rear(x) - 0.24 + 0.12 * k
            iron.tube([tail.map(q, 0.40, -0.10), tail.map(q, 1.02, -0.10)], 0.009, "iron", 6)
    coping(trims, tail, T, REAR_ - 0.14, "trim")
    flat(trims, tail, box(on(tail, X3, E0), 0, on(tail, X3, E1), P - 0.05), 0.05, -0.01, "plinth")
    flat(trims, tail, box(on(tail, X3, E0), P - 0.0499, on(tail, X3, E1), P), 0.075, -0.01, "kerb")
    # A straight flight along the wall, with a solid parapet.
    for k in range(9):
        floors.slab(box(15.65 - 0.001 + 0.29 * k, E1, 15.65 + 0.29 * (k + 1), E1 + 1.05), 0, UP - (k + 1) * UP / 10, "kerb")
    floors.slab(box(14.45, E1, 15.65, E1 + 1.05), 0, UP - 0.01, "kerb")
    guard = Path.poly([(18.26, E1 + 1.12), (14.38, E1 + 1.12), (14.38, E1 + 0.002)])
    flat(walls, guard, Polygon([(0, 0), (guard.length, 0), (guard.length, UP + 0.85), (2.61, UP + 0.85), (0, 0.85)]), 0.07, -0.07, "wall", 5)

    # The loggia at the back, two wide bays under the terrace.
    logg = Path.poly([(XR, E1), (XL, E1), (XL, B)])
    face = lambda x: on(logg, x, E1)
    side = on(logg, XL, 11.7)
    walls.wall(logg, 0.40, 0, TER + 0.22, [rect(face(6.30), 0.90, 4.60, 3.05), rect(face(0.85), 0.90, 4.70, 3.05), rect(side, 0.90, 1.50, 3.05)], back="ochre", reveal="ochre")
    trims.block(logg, 0.001, logg.length - 0.001, TER + 0.2201, TER + 0.30, 0.05, -0.45, "kerb")
    trims.block(logg, 0.001, logg.length - 0.001, 0.84, 0.904, 0.05, -0.42, "kerb")
    walls.wall(Path.poly([(X2 + 0.001, E0), (XL + 0.40, E0)]), 0.24, 0.90, TER - 0.30, [arch(1.35, 0.90, 1.05, 2.1), rect(3.9, 1.8, 1.3, 1.5)], face="ochre", back="inside", reveal="ochre")
    back = Path.poly([(X2 + 0.001, E0), (XL + 0.40, E0)])
    casement(wood, panes, back, 1.35, 0.90, 1.05, 2.1, 2, 5, -0.12, mat="door", head="arch", bars=2)
    casement(wood, panes, back, 3.9, 1.8, 1.3, 1.5, 2, 3, -0.12, bars=2)
    deck = unary_union([box(XL + 0.39, B + 0.001, X2 - 0.001, E0), box(XL + 0.39, E0, XR - 0.001, E1 - 0.39)])
    floors.slab(deck, 0.60, 0.90, "floor")
    floors.slab(deck, TER - 0.30, TER, "pave", under="wall")
    for x in (X2 - 0.15, 3.62):
        inner.slab(box(x - 0.16, E0 + 0.001, x + 0.16, E1 - 0.40), TER - 0.62, TER - 0.301, "wall")

    # The porch: three stilted arches whose vaults show outside. The first vault runs on past the end of the hall.
    front = Path.poly([(X0, F), (X1, F)])
    pitch, spring, r = (X1 - X0) / 3, 6.15, 1.05
    mids = [pitch * (k + 0.5) for k in range(3)]
    big = pitch / 2 - 0.02
    crest = [(m + big * cos(pi - pi * i / 28), spring + 0.02 + big * sin(pi * i / 28)) for m in mids for i in range(29)]
    outline = Polygon([(0, 0)] + crest + [(front.length, 0)]).buffer(0)
    opening = [arch(m, P, 2 * r, spring - P, 28) for m in mids]
    walls.panel(front, outline.difference(unary_union(opening)), 0, -0.42, "wall", "ochre", "ochre", "wall", 9)
    over = outline.intersection(box(0, spring - 0.85, 99, 99)).difference(unary_union(opening))
    long = B - F
    walls.panel(front, over.intersection(box(pitch, 0, 99, 99)), -0.42, -D + 0.001, "wall", "ochre", "ochre", "wall", 9)
    walls.panel(front, over.intersection(box(-1, 0, pitch, 99)), -0.42, -long + 0.30, "wall", "ochre", "ochre", "wall", 9)
    # Its back wall stands on the terrace.
    end = outline.intersection(box(-1, 0, pitch, 99))
    walls.panel(front, end, -long + 0.30, -long, "wall", "inside", "ochre", "wall", 9)
    line, clear = LineString(crest), box(-0.05, spring, front.length + 0.05, 99)
    for part, depth in ((box(pitch, 0, 99, 99), D), (box(-1, 0, pitch, 99), long)):
        flat(trims, front, line.buffer(0.05, cap_style=2).difference(outline.buffer(0.003)).intersection(clear).intersection(part), 0.05, -depth + 0.01, "wall", 9)
    flat(trims, front, line.buffer(0.080, cap_style=2).difference(outline.buffer(0.052)).intersection(clear), 0.066, -0.24, "trim", 9)
    flat(trims, front, unary_union([box(0, 0, front.length, P - 0.05)]), 0.05, -0.01, "plinth")
    trims.block(front, 0.001, front.length - 0.001, P - 0.0499, P + 0.004, 0.075, -0.40, "kerb")
    for m in (pitch, 2 * pitch):
        # The drawn water spouts: a stone box on two steps in each valley.
        trims.block(front, m - 0.11, m + 0.11, spring - 0.02, spring + 0.17, 0.40, -0.02, "kerb")
        trims.block(front, m - 0.09, m + 0.09, spring - 0.10, spring - 0.021, 0.28, -0.02, "kerb")
        trims.block(front, m - 0.07, m + 0.07, spring - 0.18, spring - 0.101, 0.16, -0.02, "kerb")
    # The gap between the first vault and the hall is roofed low.
    floors.slab(box(X0 + pitch - 0.01, V + 0.01, X2 + 0.001, B - 0.29), spring - 0.40, spring - 0.20, "roof", under="inside")
    walls.wall(Path.poly([(X2 + 0.001, B), (X0 + pitch, B)]), 0.29, 0, spring - 0.10, [], back="inside")
    # First bay glazed, the other two open behind three bars.
    s = mids[0]
    casement(wood, panes, front, s, P, 2 * r, spring - P, 3, 12, -0.24, bars=2, head="arch", muntin=0.03)
    for m in mids[1:]:
        for z in (P + 0.28, P + 0.56, P + 0.84):
            iron.tube([front.map(m - r - 0.02, z, -0.22), front.map(m + r + 0.02, z, -0.22)], 0.017, "iron", 10)
        for k in (-1, 0, 1):
            iron.tube([front.map(m + k * 0.72, P, -0.22), front.map(m + k * 0.72, P + 0.84, -0.22)], 0.014, "iron", 8)
    # The end wall of the porch has a tall arch over the steps and a smaller one beside it.
    cheek = Path.poly([(X1, F + 0.42), (X1, V)])
    walls.wall(cheek, 0.36, 0, spring - 0.84, [arch(0.62, 0, 0.96, 3.0 + P), arch(1.40, P + 0.9, 0.36, 1.45)], back="ochre", reveal="ochre")
    walls.wall(Path.poly([(X0 + pitch, V), (X0 + pitch, F + 0.42)]), 0.24, P, spring - 0.84, [arch(0.85, P, 1.00, 2.10)], face="ochre", back="inside", reveal="ochre")
    s0, s1 = F + 0.42 + 0.14, F + 0.42 + 1.10
    for k in range(4):
        floors.slab(box(X1 - 0.30, s0, X1 + 0.10 + 0.31 * (4 - k), s1), 0 if k == 0 else P * k / 5, P * (k + 1) / 5 - 0.04, "kerb")
        floors.slab(box(X1 - 0.30, s0, X1 + 0.12 + 0.31 * (4 - k), s1), P * (k + 1) / 5 - 0.0399, P * (k + 1) / 5, "kerb")
    for v in (s0 - 0.12, s1 + 0.12):
        flank = Path.poly([(X1 + 0.002, v), (X1 + 1.50, v)])
        flat(trims, flank, Polygon([(0, 0), (1.5, 0), (1.5, 0.42), (0, P + 0.42)]), 0.11, -0.11, "wall")
    porch = box(X0 + 0.01, F + 0.41, X1 - 0.35, V + 0.01)
    floors.slab(porch, P - 0.25, P + 0.004, "floor")

    # Doors behind the arches.
    for s in doors:
        casement(wood, panes, hall, s, P, 1.05, 2.2, 2, 5, -0.16, mat="door", head="arch", bars=2)
    # The words of the drawing, in raised letters.
    top, foot = H - 0.85, H - 3.35
    s0 = on(hall, X3 - 5.05, V)
    for k, (word, lift) in enumerate((("OPERA", -0.12), ("NAZIONALE", 0.0), ("BALILLA", 0.12))):
        n = len(word)
        each = (top - foot) / n
        for i, ch in enumerate(word):
            letter(iron, hall, ch, s0 + 0.62 * k, top + lift - each * (i + 1) + 0.03, min(0.32, 0.85 * each), 0.70 * each)
    for i, ch in enumerate("E.F.XI"):
        letter(iron, hall, ch, s0 + (0.0, 0.21, 0.44, 0.65, 0.93, 1.20)[i], foot - 0.62, 0.25, 0.32)

    # Floors, ceilings and roofs. The hall is a gymnasium with bars along the inner wall.
    lowin = Polygon([(X0 + 0.02, B - 0.41), (CX, B - 0.41)] + kit.arc_points((CX, CY), R - 0.40, 90, 270, 28) + [(X0 + 0.02, F + 0.41)])
    first = box(X0 - 0.001, F + 0.42, X0 + pitch - 0.001, B - 0.29)
    floors.slab(lowin.union(first), 0.4, P + 0.002, "floor")
    floors.slab(lowin, LOW - 0.75, LOW - 0.45, "roof", under="inside")
    inner.wall(Path.poly([(X0, F + 0.41), (X0, B - 0.30)]), 0.23, P, spring - 0.84, [arch(2.3, P, 1.6, 2.6)], face="ochre", back="inside", reveal="ochre")
    shade = unary_union(opening + [box(0, P, X1 - X0 - 0.36, spring - 0.85)]).intersection(box(X2 - X0 + 0.002, P, X1 - X0 - 0.36, 99))
    flat(walls, hall, affinity.translate(shade, X0 - X2, 0).difference(unary_union([arch(s, P, 1.05, 2.2) for s in doors])), 0.012, -0.004, "ochre", 9)
    hallin = box(X2 + 0.41, V + 0.41, X3 - 0.41, E0 - 0.41)
    floors.slab(hallin, 0.4, P, "boards")
    floors.slab(hallin, H - 0.80, H - 0.50, "roof", under="inside")
    for k in range(1, 5):
        x = X2 + (X3 - X2) * k / 5
        inner.slab(box(x - 0.15, V + 0.42, x + 0.15, E0 - 0.42), H - 1.35, H - 0.801, "inside")
        globe(inner, x + 1.7, 1.4, H - 0.8, 5.6, 0.17)
        globe(inner, x + 1.7, 4.9, H - 0.8, 5.6, 0.17)
    gym = palestra.fit(group, hallin.bounds, P, H - 1.35)       # its ropes hang from the second beam
    tailin = box(XR + 0.41, E0 + 0.01, X3 - 0.41, E1 - 0.41)
    floors.slab(tailin, UP - 0.25, UP, "floor")
    floors.slab(tailin, REAR_ - 0.8, REAR_ - 0.5, "roof", under="inside")
    curtain(inner, low, bend - wide / 2 - 0.1, bend - wide / 2 + 0.7, 1.7, 4.8, -0.52, seed=2)
    curtain(inner, low, bend + wide / 2 + 0.1, bend + wide / 2 - 0.5, 1.7, 4.8, -0.52, seed=5)
    globe(inner, CX, CY, LOW - 0.75, 3.6, 0.16)
    for m in mids[1:]:
        globe(inner, X0 + m, F + 1.2, spring + r - 0.02, 4.4, 0.14)
    for m in (0.85, 6.30):
        globe(inner, m, 10.4, TER - 0.30, 3.2, 0.14)
    iron.tube([(XL - 0.07, 9.0, TER - 0.1), (XL - 0.07, 9.0, 0.2)], 0.045, "zinc", 12)
    # A narrow pavement round the front.
    body = unary_union([lowin.buffer(0.55), box(X0, F, X1, V), box(X2, V, X3, E1), box(XL, B, XR, E1)])
    floors.slab(body.buffer(1.3, join_style=1).difference(body.buffer(0.04, join_style=2)).difference(box(X1 - 0.3, s0 - 0.25, X1 + 1.75, s1 + 0.25)).difference(box(14.2, E1, 18.4, E1 + 1.25)), -0.40, 0.03, "pave")
    return group, mats, [b.make(mats) for b in (walls, trims, wood, panes, iron, floors, inner)] + gym


# Di Fausto's two buildings for the airmen of Lepida, 1923 ---------------------------------

def lattice(sashes, panes, path, s, z, w, h):
    """An arched light in two leaves, leaded in diamonds as the sheets draw it."""
    outer, inner = arch(s, z, w, h, 24), arch(s, z + 0.055, w - 0.11, h - 0.055, 24)
    sashes.panel(path, outer.difference(inner), -0.12, -0.18, "joinery", "joinery", "joinery", "joinery")
    glass = []
    for k in (-1, 1):
        leaf = inner.intersection(box(s + 0.003, -99, s + 9, 99) if k > 0 else box(s - 9, -99, s - 0.003, 99))
        light = leaf.buffer(-0.045, join_style=2)
        sashes.panel(path, leaf.difference(light), -0.130, -0.170, "joinery", "joinery", "joinery", "joinery")
        glass.append(light)
    pitch, bars = 0.150, []
    for lean in (-1, 1):                                    # diamonds half as high again as they are wide
        for i in range(-40, 60):
            x = s + pitch * i
            bars.append(LineString([(x - 9, z - lean * 13.5), (x + 9, z + lean * 13.5)]).buffer(0.0048, cap_style=2))
    lead = unary_union(bars)
    for q in glass:
        sashes.panel(path, q.intersection(lead), -0.1455, -0.1545, "lead", "lead", "lead", "lead")
        panes.panel(path, q, -0.149, -0.151, "glass", "glass", "glass", "glass")


def facade_kit(b, sashes, panes, path):
    """The shared vocabulary of the two sheets, as small functions on one wall. What is carved is stone, what opens is wood."""
    B = "stone"

    def voussoirs(s, spring, r, wide, count, rise=None):
        """A ring of cut stones, each a little proud of the next."""
        rise = rise or r
        for k in range(count):
            a0, a1 = pi * k / count + 0.012, pi * (k + 1) / count - 0.012
            pts = [(s + q * cos(a), spring + (rise + q - r) * sin(a)) for q, turn in ((r + 0.002, (a0, (a0 + a1) / 2, a1)), (r + wide, (a1, (a0 + a1) / 2, a0))) for a in turn]
            flat(b, path, Polygon(pts).buffer(0), 0.045 if k % 2 else 0.032, -0.01, B)

    def light(s, z, w, h, rows=5):
        """One arched light of a two or three part window: ring, sill and lattice frame."""
        lattice(sashes, panes, path, s, z, w, h)
        flat(b, path, arch(s, z, w + 0.16, h, 24).difference(arch(s, z, w, h, 24)).intersection(box(-99, z + h, 99, 99)), 0.05, -0.01, B)

    def plaque(s, z, w, h, shield=True):
        flat(b, path, rect(s, z, w, h).difference(rect(s, z + 0.09, w - 0.18, h - 0.18)), 0.07, -0.01, B)
        flat(b, path, rect(s, z + 0.09, w - 0.18, h - 0.18), 0.02, -0.01, B)
        if shield:
            q, c = min(w, h) * 0.24, z + h / 2
            flat(b, path, Polygon([(s - q, c + q), (s + q, c + q), (s + q, c - q * 0.2), (s, c - q * 1.1), (s - q, c - q * 0.2)]), 0.05, 0.01, B)

    def square(s, z, w, h, crown=True):
        """The small framed window with a curly head."""
        frame(sashes, path, s, z, w, h, 2, 3, 1, g=panes, mat="joinery")
        flat(b, path, rect(s, z - 0.13, w + 0.30, h + 0.28).difference(rect(s, z, w, h)), 0.06, -0.01, B)
        ledge(b, path, s - w / 2 - 0.24, s + w / 2 + 0.24, z - 0.20, 0.14, 0.09, B)
        if crown:
            top = z + h + 0.15
            flat(b, path, Polygon([(s - w / 2 - 0.15, top), (s + w / 2 + 0.15, top), (s + w / 2 + 0.10, top + 0.08), (s + w * 0.24, top + 0.10), (s + w * 0.16, top + 0.24), (s, top + 0.32),
                                   (s - w * 0.16, top + 0.24), (s - w * 0.24, top + 0.10), (s - w / 2 - 0.10, top + 0.08)]), 0.075, -0.01, B)

    return voussoirs, light, plaque, square


def corner_stones(b, path, ends, z0, z1, seed):
    """The scattered corner stones of the sheets: long and short, with plaster left between some of them."""
    r = random.Random(seed)
    for s, k in ends:
        z = z0
        while z < z1 - 0.32:
            h = r.uniform(0.26, 0.36)
            if r.random() < 0.72:
                w = r.choice((0.42, 0.55, 0.72, 0.95))
                b.block(path, *sorted((s, s + k * w)), z + 0.008, z + h - 0.008, r.uniform(0.022, 0.040), -0.01, "stone")
            z += h


def cornice(b, path, z):
    b.profile(path, [(-0.4, z), (0.06, z), (0.08, z + 0.10), (0.16, z + 0.16), (0.17, z + 0.24), (0.28, z + 0.30), (0.30, z + 0.42), (0.24, z + 0.46), (-0.4, z + 0.46)], "stone")
    n = int(path.length / 0.5)
    for k in range(n):
        s = (k + 0.5) * path.length / n
        b.block(path, s - 0.07, s + 0.07, z - 0.14, z - 0.001, 0.13, -0.01, "stone")


def command(walls, parts, sashes, rooms, panes, X):
    """Palazzina del Comando: five arches on columns, three arched balconies above."""
    B, W, D, H, UP, LOG = "stone", 18.75, 16.40, 10.20, 4.55, 3.40
    outline = Path.poly([(X, 0), (X + W, 0), (X + W, D), (X, D)], closed=True)
    at = lambda px: (px - 200) * 0.05
    centres, spring, r = [at(p) for p in (248, 317, 387, 456, 526)], 2.28, 1.42
    flank = [on(outline, X + W, y) for y in (5.6, 9.2, 12.8)] + [on(outline, X, y) for y in (5.6, 9.2, 12.8)]
    back = [on(outline, X + x, D) for x in (2.0, 5.2, 9.4, 13.6, 16.8)]
    ends = [on(outline, X + W, LOG / 2 + 0.2), on(outline, X, LOG / 2 + 0.2)]
    bays = [at(245.5), at(364), at(385), at(406), at(527.5)]
    squares = [at(303), at(467)]
    holes = [arch(s, 0, 2 * r, spring, 28) for s in centres] + [arch(s, 0, 2.3, 2.3, 24) for s in ends]
    holes += [arch(s, UP + 0.72, 0.86, 2.35, 20) for s in bays] + [rect(s, 7.05, 0.95, 1.30) for s in squares]
    holes += [rect(s, z, 1.05, 1.65) for s in flank + back for z in (1.25, 6.05)]
    walls.wall(outline, 0.45, 0, H, holes, face="wall", back="room")
    voussoirs, light, plaque, square = facade_kit(parts, sashes, panes, outline)
    for s in centres:
        voussoirs(s, spring, r, 0.30, 15)
    for s in ends:
        voussoirs(s, 2.3, 1.15, 0.28, 13)
    # Four short columns with block capitals carry the arches. The end piers are cut stone.
    for a, c in zip(centres, centres[1:]):
        m = (a + c) / 2
        gap = (c - a) / 2 - r
        parts.block(outline, m - gap - 0.10, m + gap + 0.10, spring - 0.24, spring - 0.10, 0.07, -0.52, B)
        parts.block(outline, m - gap - 0.16, m + gap + 0.16, spring - 0.10, spring + 0.001, 0.11, -0.56, B)
        p = outline.map(m, 0, -0.225)
        parts.slab(box(p.x - 0.38, p.y - 0.38, p.x + 0.38, p.y + 0.38), 0, 0.20, B)
        parts.turned(p.x, p.y, [(0.37, 0.20), (0.37, 0.27), (0.32, 0.30), (0.34, 0.35), (0.285, 0.40), (0.25, spring - 0.42), (0.28, spring - 0.40), (0.28, spring - 0.36), (0.25, spring - 0.34), (0.36, spring - 0.24)], B, 32)
    corner_stones(parts, outline, [(0.0, 1), (W, -1)], 2.0, H - 0.2, 3)
    corner_stones(parts, outline, [(W, 1), (W + D, -1), (W + D, 1), (2 * W + D, -1), (2 * W + D, 1), (outline.length, -1)], 0.1, H - 0.2, 4)
    corner_stones(parts, outline, [(0.0, 1), (W, -1)], 0.05, 1.98, 5)
    cornice(parts, outline, H)
    # Arched windows with box balconies on brackets.
    for group_ in ([bays[0]], bays[1:4], [bays[4]]):
        for s in group_:
            light(s, UP + 0.72, 0.86, 2.35, 6)
            parts.turned(*outline.map(s, 0, 0.03)[:2], [(0, 8.12), (0.05, 8.12), (0.035, 8.20), (0.085, 8.27), (0.06, 8.36), (0, 8.42)], B, 16)
        a, c = group_[0] - 0.62, group_[-1] + 0.62
        parts.block(outline, a, c, UP + 0.55, UP + 0.72, 0.74, -0.01, "wood")
        parts.block(outline, a - 0.03, c + 0.03, UP + 1.60, UP + 1.70, 0.77, -0.01 + 0.60, "wood")
        for k in (a, c - 0.10):
            parts.block(outline, k, k + 0.10, UP + 0.72, UP + 1.60, 0.73, 0.63, "wood")
            parts.block(outline, k + 0.01, k + 0.09, UP + 1.60, UP + 1.69, 0.60, 0.0, "wood")
            parts.block(outline, k + 0.02, k + 0.08, UP + 0.72, UP + 1.60, 0.62, 0.0, "wood")
        # A pierced front: a lattice of small rounds.
        n = max(4, round((c - a - 0.2) / 0.21))
        each = (c - a - 0.2) / n
        panel = box(a + 0.10, UP + 0.72, c - 0.10, UP + 1.60).difference(unary_union([disc(a + 0.10 + each * (i + 0.5), UP + 0.83 + 0.22 * j, 0.075, 14) for i in range(n) for j in range(4)]))
        flat(parts, outline, panel, 0.71, 0.65, "wood")
        for k in range(len(group_) + 1):
            s = a + 0.14 + (c - a - 0.28) * k / len(group_)
            parts.profile(outline, [(-0.01, UP + 0.02), (0.14, UP + 0.05), (0.34, UP + 0.22), (0.62, UP + 0.40), (0.66, UP + 0.55), (-0.01, UP + 0.55)], "wood", s - 0.08, s + 0.08)
    for a, c in zip(bays[1:3], bays[2:4]):
        s = (a + c) / 2
        parts.turned(*outline.map(s, 0, -0.10)[:2], [(0.09, UP + 0.72), (0.09, UP + 0.80), (0.06, UP + 0.84), (0.055, UP + 2.92), (0.09, UP + 3.05)], B, 18)
    for s in squares:
        square(s, 7.05, 0.95, 1.30)
    plaque(at(315), 4.72, 1.20, 0.72)
    plaque(at(385.5), 3.96, 1.24, 0.86)
    plaque(at(490), 4.45, 0.58, 0.90, False)
    for s in flank + back:
        for z in (1.25, 6.05):
            square(s, z, 1.05, 1.65, False)
    # Two iron lanterns at the corners, six-sided, glazed.
    for s, k in ((0.0, -1), (W, 1)):
        p = outline.map(s, 0, 0)
        x, y = p.x + k * 0.55, p.y + 0.25
        parts.tube([(p.x, y, 3.02), (p.x + k * 0.30, y, 2.92), (x, y, 3.02)], 0.016, "iron", 10)
        parts.turned(x, y, [(0, 2.98), (0.04, 3.0), (0.10, 3.06), (0.155, 3.075), (0.155, 3.09), (0, 3.09)], "iron", 6)
        parts.turned(x, y, [(0.185, 3.455), (0.22, 3.47), (0.225, 3.485), (0.12, 3.64), (0.03, 3.72), (0.02, 3.80), (0, 3.86)], "iron", 6)
        for e in range(6):
            c, d = cos(pi * e / 3), sin(pi * e / 3)
            parts.tube([(x + 0.150 * c, y + 0.150 * d, 3.08), (x + 0.180 * c, y + 0.180 * d, 3.46)], 0.0075, "iron", 6)
        panes.turned(x, y, [(0.147, 3.085), (0.176, 3.458)], "glass", 6)
        parts.turned(x, y, [(0, 3.09), (0.028, 3.09), (0.028, 3.12), (0.018, 3.13), (0.018, 3.17), (0, 3.17)], "iron", 16)
        parts.turned(x, y, [(0, 3.17), (0.020, 3.175), (0.040, 3.215), (0.042, 3.245), (0.028, 3.285), (0, 3.297)], "milk", 20)

    # Portico, stair and rooms behind.
    inner = Path.poly([(X + 0.44, LOG), (X + W - 0.44, LOG)])
    doors = [rect(s - 0.44, 0.95, 1.15, 1.85) for i, s in enumerate(centres) if i != 2]
    rooms.wall(inner, 0.45, 0, UP - 0.35, doors + [arch(centres[2] - 0.44, 0, 2.3, 2.45, 24)], face="wall", back="room")
    for i, s in enumerate(centres):
        if i != 2:
            frame(sashes, inner, s - 0.44, 0.95, 1.15, 1.85, 2, 4, 2, g=panes, mat="joinery")
    for k in range(6):
        rooms.slab(box(X + centres[2] - 1.14, LOG + 0.10 + 0.32 * k, X + centres[2] + 1.14, LOG + 0.10 + 0.32 * (k + 1) + (5 if k == 5 else 0.02)), 0.02, 0.17 * (k + 1), B)
    fill = lambda q: box(X + q, q, X + W - q, D - q)
    rooms.slab(fill(0.44), -0.05, 0.02, "cotto")
    rooms.slab(fill(0.44), UP - 0.35, UP, "cotto", "room", "room")
    rooms.slab(fill(0.44), H - 0.35, H - 0.05, "roof", "room", "room")
    for lo, hi in ((0.021, UP - 0.351), (UP + 0.001, H - 0.351)):
        for x in (7.7, 10.7):
            rooms.slab(box(X + x - 0.15, LOG + (0.46 if lo < 1 else -LOG + 0.46), X + x + 0.15, D - 0.46), lo, hi, "room")
        rooms.slab(box(X + 0.46, 8.1, X + 7.54, 8.3).union(box(X + 10.86, 8.1, X + W - 0.46, 8.3)), lo, hi, "room")


def quarters(walls, parts, sashes, rooms, panes, X):
    """Casa Ufficiali: three low arches and one long balcony under arched lights."""
    B, W, D, H, UP, LOG = "stone", 18.90, 12.50, 7.45, 3.55, 2.90
    outline = Path.poly([(X, 0), (X + W, 0), (X + W, D), (X, D)], closed=True)
    at = lambda px: (px - 800) * 0.05
    centres, half, spring, rise = [at(875), at(989), at(1103)], 2.36, 1.62, 1.50
    low = lambda s: Polygon([(s - half, 0), (s + half, 0)] + [(s + half * cos(pi * k / 32), spring + rise * sin(pi * k / 32)) for k in range(33)])
    triples = [at(901), at(925), at(964), at(989), at(1014), at(1050), at(1074)]
    flank = [on(outline, X + W, y) for y in (5.2, 8.6)] + [on(outline, X, y) for y in (5.2, 8.6)]
    back = [on(outline, X + x, D) for x in (1.8, 5.4, 9.4, 13.4, 17.0)]
    ends = [on(outline, X + W, 1.7), on(outline, X, 1.7)]
    lone, small, niche = at(850), at(1135), at(1135)
    holes = [low(s) for s in centres] + [arch(s, 0, 1.9, 2.0, 24) for s in ends] + [arch(s, UP + 0.14, 0.98, 1.85, 20) for s in triples]
    holes += [arch(lone, 4.75, 0.90, 0.75, 20), rect(small, 5.25, 0.70, 0.85), arch(niche, 3.78, 0.42, 0.55, 16)] + [rect(s, z, 1.0, 1.4) for s in flank + back for z in (1.15, 4.75)]
    walls.wall(outline, 0.45, 0, H, holes, face="wall", back="room")
    voussoirs, light, plaque, square = facade_kit(parts, sashes, panes, outline)
    for s in centres:
        voussoirs(s, spring, half, 0.26, 19, rise)
    for s in ends:
        voussoirs(s, 2.0, 0.95, 0.24, 11)
    for a, c in zip(centres, centres[1:]):
        m, gap = (a + c) / 2, (c - a) / 2 - half
        parts.block(outline, m - gap - 0.10, m + gap + 0.10, spring - 0.16, spring + 0.001, 0.09, -0.54, B)
        parts.block(outline, m - gap - 0.06, m + gap + 0.06, 0, 0.18, 0.06, -0.51, B)
    corner_stones(parts, outline, [(0.0, 1), (W, -1)], 0.05, H - 0.2, 7)
    corner_stones(parts, outline, [(W, 1), (W + D, -1), (W + D, 1), (2 * W + D, -1), (2 * W + D, 1), (outline.length, -1)], 0.05, H - 0.2, 8)
    cornice(parts, outline, H)
    for s in triples:
        light(s, UP + 0.14, 0.98, 1.85, 6)
    for a, c in zip(triples, triples[1:]):
        if c - a < 1.4:
            parts.turned(*outline.map((a + c) / 2, 0, -0.06)[:2], [(0.10, UP + 0.14), (0.10, UP + 0.24), (0.065, UP + 0.28), (0.058, UP + 1.86), (0.085, UP + 1.90), (0.12, UP + 1.99)], B, 18)
    # The long balcony on paired brackets, with a plain barred rail.
    a, c = at(885), at(1104)
    parts.block(outline, a, c, UP - 0.06, UP + 0.12, 1.05, -0.01, "wood")
    n = 12
    for k in range(n + 1):
        s = a + 0.12 + (c - a - 0.24) * k / n
        parts.profile(outline, [(-0.01, UP - 0.46), (0.12, UP - 0.44), (0.40, UP - 0.26), (0.92, UP - 0.16), (0.95, UP - 0.06), (-0.01, UP - 0.06)], "wood", s - 0.07, s + 0.07)
    parts.block(outline, a + 0.02, c - 0.02, UP + 1.06, UP + 1.13, 1.02, 0.95, "wood")
    m = round((c - a) / 0.13)
    for k in range(m + 1):
        s = a + 0.05 + (c - a - 0.10) * k / m
        w = 0.030 if k % 12 == 0 else 0.013
        parts.block(outline, s - w, s + w, UP + 0.121, UP + 1.059, 0.985 + w, 0.985 - w, "wood")
    for s in (a + 0.02, c - 0.09):
        parts.block(outline, s, s + 0.07, UP + 1.06, UP + 1.129, 0.949, 0.0, "wood")
        for k in range(7):
            parts.block(outline, s + 0.022, s + 0.048, UP + 0.121, UP + 1.059, 0.10 + 0.125 * k + 0.026, 0.10 + 0.125 * k, "wood")
    # Shuttered window, small window, arched niche and two plaques.
    light(lone, 4.75, 0.90, 0.75, 3)
    ledge(parts, outline, lone - 0.62, lone + 0.62, 4.62, 0.14, 0.12, B)
    for k in (-1, 1):
        s = lone + k * 0.70
        flat(sashes, outline, arch(s, 4.76, 0.44, 0.98, 12).difference(unary_union([rect(s, 4.86 + 0.075 * i, 0.32, 0.035) for i in range(13)])), 0.055, 0.022, "shutter")
    square(small, 5.25, 0.70, 0.85, False)
    frame(sashes, outline, niche, 3.78, 0.42, 0.55, 1, 3, 1, head="arch", g=panes, mat="joinery")
    flat(parts, outline, arch(niche, 3.70, 0.66, 0.68, 20).difference(arch(niche, 3.78, 0.42, 0.55, 20)), 0.06, -0.01, B)
    plaque(at(989), H - 0.98, 1.45, 0.76)
    plaque(at(1101), 5.10, 0.86, 0.72)
    for s in flank + back:
        for z in (1.15, 4.75):
            square(s, z, 1.0, 1.4, False)
    inner = Path.poly([(X + 0.44, LOG), (X + W - 0.44, LOG)])
    wide = [(centres[0] - 0.44, 1.0, 2.5, 1.35, 4), (centres[1] - 0.44, 0.85, 1.15, 1.75, 2), (at(1072) - 0.44, 0.85, 1.05, 1.75, 2), (at(1138) - 0.44, 0.10, 1.0, 2.45, 2)]
    rooms.wall(inner, 0.45, 0, UP - 0.35, [rect(s, z, w, h) for s, z, w, h, _ in wide], face="wall", back="room")
    for s, z, w, h, n in wide:
        frame(sashes, inner, s, z, w, h, n, 4, 1, g=panes, mat="joinery")
    fill = box(X + 0.44, 0.44, X + W - 0.44, D - 0.44)
    rooms.slab(fill, -0.05, 0.02, "cotto")
    rooms.slab(fill, UP - 0.35, UP + 0.10, "cotto", "room", "room")
    rooms.slab(fill, H - 0.30, H - 0.02, "roof", "room", "room")
    for lo, hi in ((0.021, UP - 0.351), (UP + 0.101, H - 0.301)):
        for x in (7.3, 11.6, 15.0):
            rooms.slab(box(X + x - 0.12, (LOG + 0.46) if lo < 1 else 0.46, X + x + 0.12, 7.4), lo, hi, "room")
        rooms.slab(box(X + 0.46, 7.401, X + W - 0.46, 7.6), lo, hi, "room")


def airmen():
    group = bpy.data.collections.new("Unbuilt • Lepida airmen's buildings")
    bpy.context.scene.collection.children.link(group)
    # The sheets draw cut stone breaking through plaster, wooden balconies, leaded lights and iron lanterns. The colours are inferred from Di Fausto's work on Rhodes and Kos.
    mats = dict(wall=M.plaster("Lepida plaster", "e6d9bd", dust=0.3), stone=M.stone("Lepida stone", "cdbea0", "a19074"), wood=M.timber("Lepida chestnut", "5f4732", 0.46, 0.10),
                joinery=M.paint("Lepida sashes", "5a4632", 0.40), lead=M.paint("Lepida lead", "4a4b4c", 0.45, 0.6), glass=M.glass(), iron=M.paint("Wrought iron", "1d2022", 0.45, 0.4),
                shutter=M.paint("Lepida shutters", "4f6152", 0.42), room=bright.wall("Lepida rooms", "eee4cf"), cotto=M.terrazzo("Lepida floor", "a5694a", ["b97f5e", "8f5539", "c79473"], 0.40, 60),
                roof=M.roofing("Roof screed"), milk=bright.opal("Opal lamp"))
    out = []
    for name, make, X in (("Palazzina del Comando", command, 0.0), ("Casa Ufficiali", quarters, 25.0)):
        bodies = [Body(f"Unbuilt • {name} {n}", group, v) for n, v in (("walls", 0.010), ("details", 0.006), ("window frames", 0.003), ("rooms", 0.005), ("glass", 0))]
        make(*bodies, X)
        out += [b.make(mats) for b in bodies]
    return group, mats, out


# Sites, views and shots -----------------------------------------------------------

_eve = dict(day="1939-04-21", hour=17.25, sky="clear")
_pm = dict(day="1939-03-21", hour=16.25, sky="blue")
_am = dict(day="1939-03-21", hour=8.25, sky="clear")
SITES = {
    "club": dict(site="X4", sheet=(0, 0), grid=(2476.0, -4029.0), turn=128.0, level=1.80, court=COURT,
                 plot=[(-15, 29), (19, 29), (19, -20), (-22, -20), (-30, -14), (-30, 2), (-22, 14)]),
    "ginnasio": dict(site="U1", sheet=(16.0, 7.0), grid=(2490.0, -3780.0), turn=-100.0, level=5.15),
    "balilla": dict(site="D3", sheet=(10.2, 6.7), grid=(2877.0, -3905.0), turn=-101.5, level=1.85, plot=[(-7.0, -8.5), (22.6, -8.5), (22.6, 19.0), (-7.0, 19.0)]),
    "airmen": dict(site="U2", sheet=(21.95, 0.0), grid=(2440.0, -3680.0), turn=-85.0, level=7.10),
}
VIEWS = {
    # A racket in its press on the bench, late on an April afternoon.
    "racket": dict(site="club", at=(-1.80, 15.40, 1.08), to=(-0.42, 13.55, 0.66), lens=35, level=False, focus=(4.0, 1.25), **_eve),
    "evening": dict(site="club", at=(5.2, 24.6, 1.65), to=(-7.6, 3.4, 5.2), lens=30, **_eve),
    "drawn": dict(site="club", at=(1.4, -34.0, 1.65), to=(1.4, -5.6, 6.6), lens=31, **_am),
    "corner": dict(site="club", at=(-27.0, -17.5, 1.65), to=(-8.0, -2.0, 5.6), lens=30, **_am),
    "stair": dict(site="club", at=(-18.6, -9.6, 1.6), to=(-11.6, -4.2, 3.6), lens=36, **_am),
    "doors": dict(site="club", at=(1.0, -13.2, 1.6), to=(7.4, -5.6, 2.6), lens=38, **_am),
    "prow": dict(site="ginnasio", at=(42.5, -13.5, 1.6), to=(23.5, 5.2, 4.1), lens=28, **_eve),
    "street": dict(site="ginnasio", at=(17.0, -29.0, 1.6), to=(16.2, 1.0, 4.6), lens=30, **_eve),
    "entrance": dict(site="ginnasio", at=(12.6, -8.4, 1.6), to=(21.6, 1.0, 3.9), lens=32, **_eve),
    # A midday in January: only then does the sun stand low enough, and straight enough before the round end, to reach the table.
    "refectory": dict(site="ginnasio", at=(25.35, 11.35, 2.42), to=(27.9, 12.05, 1.62), lens=28, level=False, focus=(5.6, 1.3), day="1939-01-21", hour=13.3, sky="blue"),
    "pergola": dict(site="ginnasio", at=(11.0, 24.5, 1.7), to=(12.6, 11.5, 2.9), lens=26, day="1939-04-21", hour=9.3, sky="clear"),
    "garden": dict(site="ginnasio", at=(3.5, 32.0, 1.6), to=(16.0, 11.0, 3.6), lens=30, **_am),
    # The gymnasium on a March afternoon: the sun comes in through the tall lights at the corner and falls on the horse.
    "hero": dict(site="balilla", at=(16.55, -0.55, 2.05), to=(14.95, 2.75, 1.78), lens=35, level=False, focus=(5.6, 3.5), day="1939-03-21", hour=14.8, sky="blue"),
    "arches": dict(site="balilla", at=(27.5, -18.5, 1.5), to=(9.4, -1.0, 4.6), lens=26, **_pm),
    "facade": dict(site="balilla", at=(7.8, -26.0, 2.3), to=(7.8, 0.0, 4.6), lens=30, **_pm),
    "porch": dict(site="balilla", at=(12.4, -10.2, 1.6), to=(4.6, -2.0, 4.2), lens=26, **_pm),
    "words": dict(site="balilla", at=(13.6, -9.6, 1.6), to=(17.6, -1.4, 6.0), lens=36, **_pm),
    "rear": dict(site="balilla", at=(-9.0, 28.0, 1.6), to=(9.0, 9.0, 4.0), lens=26, day="1939-05-21", hour=8.0, sky="blue soft"),
    "square": dict(site="airmen", at=(21.95, -49.0, 1.95), to=(21.95, 0.0, 5.4), lens=38, **_eve),
    "wood": dict(site="airmen", at=(4.9, -7.4, 1.65), to=(9.0, 0.0, 5.6), lens=42, level=False, trim=-0.4, **_eve),
    "command": dict(site="airmen", at=(-5.5, -17.5, 2.2), to=(9.4, 0.6, 5.0), lens=30, **_eve),
    "officers": dict(site="airmen", at=(49.0, -13.0, 2.05), to=(34.0, 0.4, 3.9), lens=30, **_eve),
    "court": dict(site="club", at=(14.6, 27.0, 1.6), to=(-5.0, 6.0, 3.6), lens=30, **_eve),
}
SHOTS = [
    dict(shot="club-1-landing", site="club", light=dict(_eve), keys=[(0, (6.6, 24.8, 1.6), (-7.2, 3.6, 4.9), 32), (4, (4.4, 23.8, 1.6), (-8.0, 3.4, 4.9), 32), (8, (2.1, 22.7, 1.6), (-9.0, 3.2, 4.8), 32)]),
    dict(shot="club-2-doors", site="club", light=dict(_am), keys=[(0, (-3.6, -17.6, 1.6), (4.6, -5.6, 3.4), 32), (4, (-1.2, -17.2, 1.6), (6.4, -5.6, 3.0), 32), (8, (1.4, -16.9, 1.6), (8.0, -5.6, 2.7), 32)]),
    # Twenty degrees round the prow at a steady walk, 6 m in 8 s.
    dict(shot="ginnasio-1-prow", site="ginnasio", light=dict(_eve), keys=[(2 * i, (29.0 + 17.2 * cos(radians(a)), 6.0 + 17.2 * sin(radians(a)), 1.6), (25.0, 5.4, 4.2), 28) for i, a in enumerate((-36, -41, -46, -51, -56))]),
    dict(shot="ginnasio-2-long-side", site="ginnasio", light=dict(_eve), keys=[(0, (3.0, -12.5, 1.6), (13.0, 1.9, 3.4), 30), (4, (6.2, -12.0, 1.6), (16.0, 1.9, 3.6), 30), (8, (9.4, -11.4, 1.6), (19.5, 1.9, 4.0), 30)]),
    dict(shot="balilla-1-arches", site="balilla", light=dict(_pm), keys=[(0, (27.2, -18.4, 1.6), (9.6, -1.0, 4.7), 27), (4, (24.2, -17.2, 1.6), (8.6, -1.0, 4.6), 27), (8, (21.2, -16.0, 1.6), (7.6, -1.0, 4.5), 27)]),
    # Locked, square to the front.
    dict(shot="airmen-1-front", site="airmen", light=dict(_eve), keys=[(0, (21.95, -64.0, 1.95), (21.95, 0.0, 5.2), 50), (5, (21.95, -64.0, 1.95), (21.95, 0.0, 5.2), 50)]),
]


def build(key="club"):
    return dict(club=club, ginnasio=ginnasio, balilla=balilla, airmen=airmen)[key]()


if __name__ == "__main__":
    build()
