"""The two bases across the bay, as they are seen from the town: the seaplane harbour at Lepida and the naval barracks at San Giorgio.

They stand 1,300 to 1,900 metres from the quay. In a picture 1920 wide a hangar is about a hundred pixels long, so walls, openings and
roofs are here and nothing smaller. isole/lepida.py and isole/sangiorgio.py hold the same buildings for the near views.

Places and lengths
* Lepida: roof corners measured on an American air photograph of 27 November 1942, laid on the survey with an error of about 3 m.
  The cranes, the airmen's barracks and the low houses come from the base's own plan, laid on the same survey by the two hangars'
  and the headquarters' places; one crane still stands and falls within 3 m of it.
* San Giorgio: the same photograph, and isole/sangiorgio.py for the front of the long barracks.
Heights
* The long barracks 20 m and its neighbour 14 m from their shadows. The hangars' 16 m from a clear door of 12.5 m (Alberghini) and the
  depth of the beam over it in a film of the 1930s: inferred. The cranes' 15 m by eye.
Paint
* 1939: dark walls with rows of pale dashes, as in a photograph from a flying boat. In the war: large jagged patches, as in a film.
  Which day the one gave way to the other is not known.

Built 1927-30 (Lepida) and 1937-40 (San Giorgio). Left out of the shots set before 1923 and of those set today, when the hangars are gone.
"""

import random
import re
from math import cos, hypot, pi, radians, sin

import bpy
import numpy as np
import shapely
from mathutils import Vector
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import materials as M
from kit import Body

BEFORE = "marsh lago-02"
TODAY = "lago-39 lago-39b lago-40 lago-41 lago-42 lago-43"
WAR = "lago-28 lago-29 lago-30 lago-31 lago-32 lago-33 lago-34 lago-35 lago-36 lago-36b lago-37 lago-38"

GROUNDS = re.compile(r"[Tt]errain|[Hh]ill|[Gg]round|[Ss]hore|[Ll]and")
HANGARS = [[(2883, -5255), (2956, -5273), (2948, -5308), (2875, -5293)], [(2988, -5281), (3060, -5298), (3054, -5329), (2980, -5317)]]
HANGAR, DOOR, CLEAR = 16.0, 51.2, 12.5
CRANES = [(2980.0, -5259.0, 200), (3079.0, -5297.0, 165)]
LEVEL = 1.45                                                           # the quay at Lepida
SHORE = [(2850, -5222), (2873, -5231), (3093, -5286), (3150, -5289), (3205, -5289), (3205, -5420), (2850, -5330)]
JETTIES = [[(2958, -5258), (2962, -5259), (2952, -5229), (2947, -5231)], [(3157, -5291), (3162, -5292), (3167, -5264), (3162, -5263)], [(2873, -5232), (2879, -5233), (2872, -5204), (2866, -5206)]]

BARRACKS, TURN, GROUND = (2573.15, -5702.2), 182.4, 1.25              # the long barracks: the middle of its front, and its measures, as in isole/sangiorgio.py
HALF, SET, TOP, LEFT, RIGHT = 38.58, 3.65, 20.05, -13.55, 12.43
BAYS = (-35.9, -31.1, -26.3, -21.3, -16.4, 15.4, 20.3, 25.4, 30.45, 35.4)
SILLS, WIDE, HIGH = (1.60, 5.66, 10.42, 15.20), 1.15, 2.41
SMALL, LOW = (-7.3, -3.95, -0.4, 3.0, 6.47, 10.55), (2.52, 6.12, 10.98, 15.84)
QUAY = [(2317, -5760), (2317, -5738), (2320, -5724), (2341, -5715.5), (2358, -5706.5), (2374, -5698.5), (2400, -5686), (2438, -5664.5), (2446, -5663), (2451, -5674), (2480, -5673), (2540, -5671.8),
        (2600, -5669), (2622, -5664), (2632, -5655), (2647, -5639), (2647, -5600), (2690, -5600), (2725, -5690), (2690, -5745), (2470, -5760), (2420, -5800), (2355, -5830), (2305, -5830)]
WEST = [(2474.5, -5708), (2528, -5708), (2528, -5722), (2487, -5722), (2487, -5736.5), (2474.5, -5736.5)]
OFFICERS = [(2651.3, -5690.1), (2644.8, -5684.8), (2634.4, -5697.4), (2645.3, -5706.3), (2655.1, -5694.5), (2658.7, -5697.4), (2659.7, -5696.3), (2663.5, -5699.5), (2688.2, -5669.8), (2670.7, -5655.4), (2661.0, -5667.2), (2666.5, -5671.8)]
SHEDS = [([(2702, -5679), (2720, -5694), (2683, -5737), (2659, -5716)], 6.0), ([(2344.5, -5741), (2378.8, -5727.3), (2380.7, -5734), (2346.3, -5747.6)], 4.8), ([(2321.7, -5777), (2390.6, -5747.6), (2395.7, -5757.5), (2326, -5791)], 6.5),
         ([(2360, -5789), (2415.8, -5762.5), (2418.7, -5767.5), (2362, -5794.5)], 4.5), ([(2309.5, -5799.5), (2322, -5797.5), (2327.3, -5822), (2314.6, -5826)], 6.5), ([(2325.5, -5796.7), (2332, -5795.7), (2340, -5815.5), (2334.5, -5818.6)], 4.5),
         ([(2339.5, -5792.5), (2348, -5788), (2355.5, -5810), (2348.5, -5812.3)], 5.0), ([(2429.3, -5739), (2455.4, -5721.7), (2467.4, -5733.7), (2440, -5752)], 5.5)]
DOCK = [(2131, -5575.5), (2237, -5594), (2234, -5614), (2131, -5598)]


def ccw(points):
    p = Polygon(points)
    return list((p if p.exterior.is_ccw else Polygon(points[::-1])).exterior.coords)[:-1]


def turned(x, y, w, d, turn):
    """A plain oblong: its middle, its size, its turn."""
    return ccw(list(translate(rotate(box(-w / 2, -d / 2, w / 2, d / 2), turn, origin=(0, 0)), x, y).exterior.coords)[:-1])


class Far:
    def __init__(self, name, group):
        self.b = Body(name, group, 0)

    def block(self, points, z0, z1, mat, roof="roof", over=0.0):
        shape = Polygon(points)
        self.b.slab(shape, z0, z1, roof, mat, mat)
        if over:
            self.b.slab(shape.buffer(over, join_style=2), z1, z1 + 0.45, roof, mat, mat)

    def sheet(self, a, b, shape, mat, off=0.06):
        """A flat piece of paint or glass on the wall from a to b, given along the wall and up. The outside is on the right."""
        long = hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / long, (b[1] - a[1]) / long
        for q in getattr(shape, "geoms", [shape]):
            if q.geom_type == "Polygon" and q.area > 0.01:
                ring = list((q if q.exterior.is_ccw else Polygon(q.exterior.coords[::-1])).exterior.coords)[:-1]
                self.b.face([(a[0] + ux * s + uy * off, a[1] + uy * s - ux * off, z) for s, z in ring], mat)

    def windows(self, a, b, rows, wide, high, count=None, at=None, mat="glass"):
        long = hypot(b[0] - a[0], b[1] - a[1])
        at = at or [long * (k + 0.5) / count for k in range(count)]
        for z in rows:
            for s in at:
                self.sheet(a, b, box(s - wide / 2, z, s + wide / 2, z + high), mat)


def dashes(rnd, long, high):
    """1939: rows of pale dashes, one over another like loose courses of stone."""
    out, z = [], 1.0
    while z < high - 0.8:
        s = rnd.uniform(-6, 2)
        while s < long:
            n = rnd.uniform(2.5, 11)
            if rnd.random() < 0.55:
                out.append(box(max(s, 0.2), z, min(s + n, long - 0.2), z + rnd.uniform(0.32, 0.75)))
            s += n + rnd.uniform(1.0, 7.0)
        z += rnd.uniform(0.95, 1.7)
    return out


def patches(rnd, long, high):
    """The war: large jagged patches with bitten edges."""
    out = []
    for _ in range(int(long * high / 85)):
        x, z, r = rnd.uniform(0, long), rnd.uniform(0, high), rnd.uniform(2.0, 5.5)
        ring = [(x + r * rnd.uniform(0.45, 1.25) * 1.4 * cos(t * pi / 9), z + r * rnd.uniform(0.45, 1.25) * sin(t * pi / 9)) for t in range(18)]
        out.append(Polygon(ring).buffer(0))
    return [unary_union(out).intersection(box(0.2, 0.2, long - 0.2, high - 0.2))]


def lepida(group, dress):
    """The seaplane harbour. dress = {"1939": collection, "war": collection} for the painted walls of the hangars."""
    f = Far("Far shore • Lepida", group)
    f.block(ccw(SHORE), -3.0, LEVEL, "quay", "quay")
    for q in JETTIES:
        f.block(ccw(q), -3.0, LEVEL - 0.15, "quay", "quay")
    for k, q in enumerate(HANGARS):
        q = ccw(q)
        f.block(q, 0, HANGAR, "dark", "pale", 0.35)
        n = max(range(4), key=lambda i: (q[i][1] + q[(i + 1) % 4][1]) / 2)            # the side to the sea
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            long = hypot(b[0] - a[0], b[1] - a[1])
            top = CLEAR if i == n else HANGAR - 2.2
            keep = box(0, 0, long, top)
            if i == n:                                                                 # the doors stand a little open in the middle
                f.sheet(a, b, box(long / 2 - 1.7, LEVEL, long / 2 + 1.7, LEVEL + CLEAR), "black", 0.10)
                f.sheet(a, b, box(0, LEVEL + CLEAR, long, LEVEL + CLEAR + 0.5), "black", 0.08)
                for s in (-1, 1):
                    f.sheet(a, b, box(long / 2 + s * (DOOR / 2 + 0.3) - 0.3, LEVEL, long / 2 + s * (DOOR / 2 + 0.3) + 0.3, LEVEL + CLEAR), "black", 0.08)
                keep = keep.difference(box(long / 2 - 2.2, 0, long / 2 + 2.2, top))
            for name, make in (("1939", dashes), ("war", patches)):
                g = Far(f"Far shore • hangar paint {name} {k}{i}", dress[name])
                shape = unary_union(make(random.Random(100 * k + i), long, top)).intersection(keep)
                g.sheet(a, b, translate(shape, 0, LEVEL), "light", 0.05)
                g.b.make(looks())
        a, b = q[n], q[(n + 1) % 4]                                                    # a strip along the sea side of the roof is darker
        w = LineString([a, b]).buffer(7.5, single_sided=True).intersection(Polygon(q))
        f.b.slab(w.buffer(-0.4), HANGAR + 0.45, HANGAR + 0.50, "roof", "roof", "roof")
    f.block(ccw([(2958, -5272), (2980, -5277), (2972, -5309), (2951, -5304)]), 0, 8.2, "white", "pale", 0.2)
    f.block(ccw([(3064, -5282), (3083, -5287), (3080, -5301), (3061, -5298)]), 0, 6.0, "white", "pale", 0.2)
    a, b = (2980, -5277), (2958, -5272)
    f.windows(a, b, (2.6, 5.6), 1.1, 1.5, 6)
    # The old shed: a dark flat roof on pale posts, open to the sea
    q = ccw([(3078, -5310), (3138, -5311), (3133, -5333), (3081, -5333)])
    f.block(q, 7.2, 8.2, "dark", "roof", 0.6)
    f.block(ccw([(3081, -5326), (3135, -5327), (3133, -5333), (3081, -5333)]), 0, 7.2, "dark", "roof")
    for k in range(13):
        x = 3079.5 + 57.0 * k / 12
        f.b.cube(x - 0.28, -5311.9, 0, x + 0.28, -5311.3, 7.2, "white")
    f.b.cube(3078.5, -5311.8, 6.3, 3137.5, -5311.4, 7.2, "white")
    # The headquarters on its terrace, two wings and a middle a little higher and further out
    h = [(3150, -5347), (3181, -5353), (3176, -5368), (3146, -5362)]
    face = ccw(h)
    f.block(ccw([(3143, -5338.5), (3187, -5347), (3180, -5372), (3142, -5364)]), 0, 4.62, "stone", "quay")
    f.block(ccw([(3143, -5338.5), (3187, -5347), (3186.9, -5347.4), (3142.9, -5338.9)]), 4.62, 5.55, "white", "white")
    f.block(face, 4.62, 4.62 + 10.5, "white", "pale", 0.35)
    f.block(ccw([(3158.5, -5347.6), (3171.0, -5350.1), (3167.4, -5366.0), (3155.2, -5363.6)]), 4.62, 4.62 + 11.6, "white", "pale", 0.35)
    a, b = (3181, -5353), (3150, -5347)
    f.windows(a, b, (6.0, 10.4), 1.3, 2.5, at=(3.0, 6.6, 25.0, 28.6))
    f.sheet((3171.0, -5350.1), (3158.5, -5347.6), box(1.6, 5.4, 11.1, 9.0), "glass", 0.12)
    f.sheet((3171.0, -5350.1), (3158.5, -5347.6), box(1.6, 10.2, 11.1, 13.4), "glass", 0.12)
    for k in range(4):
        f.sheet((3171.0, -5350.1), (3158.5, -5347.6), box(1.6 + 2.4 * k + 1.7, 5.4, 1.6 + 2.4 * k + 2.2, 13.4), "white", 0.2)
    # The long low house east of it, the airmen's barracks behind the ground, four houses on the way up to it
    q = turned(3211, -5346, 47, 15, -12)
    f.block(q, 0, 7.5, "white", "roof", 0.4)
    f.windows(q[1], q[2], (2.4, 5.0), 1.0, 1.5, 12)
    q = turned(3287, -5512, 70, 15, -21)
    f.block(q, 0, 20.0, "white", "pale", 0.3)
    f.windows(q[1], q[2], (8.2, 12.4, 16.4), 1.2, 1.9, 15)
    f.sheet(q[1], q[2], unary_union([box(0, z, 70, z + 1.9) for z in (8.2, 12.4, 16.4)]), "stone", 0.03)
    for x, y, w, d in ((3240, -5423, 34, 14), (3207, -5422, 21, 14), (3222, -5394, 35, 14), (3196, -5397, 21, 12)):
        q = turned(x, y, w, d, 41)
        f.block(q, 0, 13.0, "white", "roof", 0.4)
        f.windows(q[1], q[2], (7.0, 10.0), 1.0, 1.5, max(3, int(w / 4)))
    f.b.make(looks())
    for x, y, turn in CRANES:
        crane(group, x, y, turn)


def crane(group, x, y, turn):
    """A lattice tower banded dark and light, a cabin low down, a jib with a box of weights."""
    f = Far(f"Far shore • crane {int(x)}", group)
    f.b.cube(x - 3.4, y - 3.4, -3.0, x + 3.4, y + 3.4, LEVEL + 0.5, "quay")
    f.b.cube(x - 2.4, y - 2.4, LEVEL + 1.4, x + 2.4, y + 2.4, LEVEL + 4.0, "dark")
    z0, z1 = LEVEL + 4.0, LEVEL + 13.5
    bars = 6
    for k in range(bars):
        a, b = z0 + (z1 - z0) * k / bars, z0 + (z1 - z0) * (k + 1) / bars
        mat = "white" if k % 2 else "dark"
        c = [(-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)]
        for i in range(4):
            p, q = c[i], c[(i + 1) % 4]
            f.b.tube([(x + p[0], y + p[1], a), (x + p[0], y + p[1], b)], 0.13, mat, 5)
            f.b.tube([(x + p[0], y + p[1], a), (x + q[0], y + q[1], b)], 0.08, mat, 4)
            f.b.tube([(x + q[0], y + q[1], a), (x + p[0], y + p[1], b)], 0.08, mat, 4)
            f.b.tube([(x + p[0], y + p[1], b), (x + q[0], y + q[1], b)], 0.09, mat, 4)
    c, s = cos(radians(90 - turn)), sin(radians(90 - turn))
    tip, tail, top = (x + 12.5 * c, y + 12.5 * s, z1 - 1.6), (x - 6.5 * c, y - 6.5 * s, z1 + 0.4), (x, y, z1 + 1.8)
    for w in (-0.7, 0.7):
        d = (-s * w, c * w)
        up = (x + d[0], y + d[1], z1 + 1.5)
        low = (x + d[0], y + d[1], z1 - 0.6)
        for end in (tip, tail):
            f.b.tube([up, end], 0.10, "dark", 5)
            f.b.tube([low, end], 0.10, "dark", 5)
            for k in range(1, 7):
                m = lambda a, b, q: tuple(a[i] + (b[i] - a[i]) * q for i in range(3))
                f.b.tube([m(up, end, k / 7), m(low, end, (k - 0.5) / 7)], 0.05, "dark", 4)
    f.b.tube([top, (x, y, z0)], 0.12, "dark", 5)
    f.b.cube(tail[0] - 1.0, tail[1] - 1.0, tail[2] - 0.9, tail[0] + 1.0, tail[1] + 1.0, tail[2] + 0.9, "dark")
    f.b.make(looks())


def sangiorgio(group):
    f = Far("Far shore • San Giorgio", group)
    f.block(ccw(QUAY), -3.0, GROUND, "quay", "quay")
    c, s = cos(radians(TURN)), sin(radians(TURN))
    g = lambda x, y: (BARRACKS[0] + c * x - s * y, BARRACKS[1] + s * x + c * y)
    deep = 26.0
    f.block(ccw([g(*p) for p in ((-HALF, 0), (LEFT, 0), (LEFT, SET), (RIGHT, SET), (RIGHT, 0), (HALF, 0), (HALF, deep), (-HALF, deep))]), 0, GROUND + TOP, "ochre", "roof")
    for x0, x1, at in ((-HALF, LEFT, [q for q in BAYS if q < 0]), (RIGHT, HALF, [q for q in BAYS if q > 0])):
        f.windows(g(x0, 0), g(x1, 0), [GROUND + z for z in SILLS], WIDE, HIGH, at=[q - x0 for q in at])
    f.windows(g(LEFT, SET), g(RIGHT, SET), [GROUND + z for z in LOW], 0.95, 1.05, at=[q - LEFT for q in SMALL])
    side = [deep * (k + 0.5) / 5 for k in range(5)]
    f.windows(g(-HALF, deep), g(-HALF, 0), [GROUND + z for z in SILLS], WIDE, HIGH, at=side)
    f.windows(g(HALF, 0), g(HALF, deep), [GROUND + z for z in SILLS], WIDE, HIGH, at=side)
    q = ccw(WEST)
    f.block(q, 0, GROUND + 14.2, "ochre", "roof")
    f.windows((2528, -5708), (2474.5, -5708), [GROUND + z for z in (1.6, 5.9, 10.3)], 1.15, 2.2, 11)
    f.windows((2474.5, -5708), (2474.5, -5736.5), [GROUND + z for z in (1.6, 5.9, 10.3)], 1.15, 2.2, 6)
    q = ccw(OFFICERS)
    f.block(q, 0, GROUND + 8.1, "white", "roof", 0.3)
    f.windows((2688.2, -5669.8), (2670.7, -5655.4), [GROUND + z for z in (1.2, 4.9)], 1.2, 2.0, 5)
    f.windows((2670.7, -5655.4), (2661.0, -5667.2), [GROUND + z for z in (1.2, 4.9)], 1.2, 2.0, 3)
    f.windows((2666.5, -5671.8), (2651.3, -5690.1), [GROUND + z for z in (1.2, 4.9)], 1.6, 2.2, 6)
    f.windows((2644.8, -5684.8), (2634.4, -5697.4), [GROUND + z for z in (1.2, 4.9)], 1.2, 2.0, 4)
    for q, high in SHEDS:
        f.block(ccw(q), 0, GROUND + high, "white" if high > 5.2 else "stone", "roof", 0.3)
    f.b.make(looks())


def dock(group):
    """The floating dock at its moorings west of the base, where it lies in the photograph of November 1942."""
    f = Far("Far shore • floating dock", group)
    q = ccw(DOCK)
    f.block(q, -3.0, 0.9, "grey", "grey")
    long = max(((q[i], q[(i + 1) % 4]) for i in range(4)), key=lambda e: hypot(e[0][0] - e[1][0], e[0][1] - e[1][1]))
    line = LineString(long)
    for off in (1.8, 20.0):
        wall = line.parallel_offset(off, "left").buffer(1.6, cap_style=2)
        f.block(ccw(list(wall.exterior.coords)[:-1]), 0.9, 10.4, "grey", "grey", 0.3)
    f.b.make(looks())


def level(scene):
    """Cut the ground down to both quays, and take away whatever was sown there. The land of the survey is a wide mesh that runs through walls."""
    done = sown = 0
    for shape, z in ((Polygon(SHORE), LEVEL), (Polygon(QUAY), GROUND)):
        x0, y0, x1, y1 = shape.buffer(3).bounds
        shape = shape.buffer(3.0)
        shapely.prepare(shape)
        for o in scene.objects:
            if o.type != "MESH" or o.name.startswith("Far shore") or not len(o.data.vertices) or o.name.startswith("Sea"):
                continue
            host = o.instance_type == "FACES"
            if not host and not GROUNDS.search(o.name):
                continue
            box_ = [o.matrix_world @ Vector(c) for c in o.bound_box]
            if min(c.x for c in box_) > x1 or max(c.x for c in box_) < x0 or min(c.y for c in box_) > y1 or max(c.y for c in box_) < y0:
                continue
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            m = np.array(o.matrix_world)
            w = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            near = np.flatnonzero((w[:, 0] > x0) & (w[:, 0] < x1) & (w[:, 1] > y0) & (w[:, 1] < y1) & (w[:, 2] > (z - 0.4 if not host else -20)))
            near = near[shapely.contains_xy(shape, w[near, 0], w[near, 1])] if len(near) else near
            if not len(near):
                continue
            w[near, 2] = np.minimum(w[near, 2], z - 0.4) if not host else -60.0
            done, sown = done + len(near) * (not host), sown + len(near) * host
            o.data.vertices.foreach_set("co", ((w - m[:3, 3]) @ np.linalg.inv(m[:3, :3]).T).astype(np.float32).ravel())
            o.data.update()
    print("FAR SHORE levelled", done, "points of ground,", sown, "of planting", flush=True)


def looks():
    """Made once and shared."""
    kept = bpy.app.driver_namespace.setdefault("far looks", {})
    names = [m.name for m in kept.values()] if kept else []
    if not kept or any(n not in bpy.data.materials for n in names):
        kept.clear()
        kept.update(
            white=M.plaster("Far white", "e6dfcf", 0.92, 0.6, 0.2), ochre=M.plaster("Far barracks render", "d3bd94", 0.92, 0.6, 0.25), stone=M.plaster("Far stone", "bfae92", 0.93, 0.8, 0.3),
            dark=M.plaster("Far hangar paint", "73746a", 0.90, 0.5, 0.35), light=M.plaster("Far hangar dashes", "b5ad97", 0.92, 0.5, 0.3), black=M.paint("Far opening", "121313", 0.9),
            glass=M.paint("Far window", "20282b", 0.14), pale=M.plaster("Far pale roof", "bcb09a", 0.95, 0.8, 0.5), roof=M.plaster("Far roof", "8d8577", 0.95, 0.8, 0.5),
            grey=M.paint("Far dock grey", "8a8d8b", 0.6), quay=M.harbour("Far quay", "b9ad97", "7c7362"))
    return kept


def build(scene):
    """Both bases, each part hidden from the shots of years in which it did not stand."""
    def group(name, **when):
        c = bpy.data.collections.new("Far shore • " + name)
        scene.collection.children.link(c)
        for k, v in when.items():
            c[k] = v
        return c

    lepida(group("Lepida", **{"not": f"{BEFORE} {TODAY}"}), {"1939": group("hangar paint 1939", **{"not": f"{BEFORE} {TODAY} {WAR}"}), "war": group("hangar paint war", only=WAR)})
    sangiorgio(group("San Giorgio", **{"not": BEFORE}))
    dock(group("floating dock", only=WAR))
    level(scene)
    n = sum(len(o.data.polygons) for c in bpy.data.collections if c.name.startswith("Far shore") for o in c.objects)
    print("FAR SHORE", n, "faces", flush=True)
