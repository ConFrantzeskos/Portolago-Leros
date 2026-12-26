"""The older town round the Italian buildings of Agia Marina: Platanos on its saddle, and the houses that climbed towards the castle.

* Where houses still stand their places and sizes are today's footprints (Microsoft), with the largest and a share of the rest left out.
* A postcard of 1929, "Veduta Lero (Egeo)", was taken from the beach at Alinda. Its skyline fits the island's heights to within two
  parts in six hundred, and through that camera today's houses fall on its white patches. But the white goes on where nothing stands
  now: on the south-west spur of the castle hill the houses of 1929 climb to 104-110 m above the sea, where today's stop at 90-96 m,
  and they stand almost wall to wall. Many were lost in the bombing of autumn 1943. OLD is the outline of that white, on the grid.
* The same card shows what was open. The north face above the harbour is dark scrub. So is a ravine in the middle of the town (RAVINE), and
  the southern hills and the plain behind the beach have only scattered houses, where today they are thickly built (thin).

(inferred) Each single house in OLD: the card shows how far the town went and how thick it stood, not one house from another. The outline
on the far side of the spur, which the card cannot see. The looks of all of them, which follow what still stands and the street views of
1932, 1938 and 1943: cubes with flat roofs, mostly white and mostly of two storeys, some in dark render, and hardly ever a roof in tiles.

What the photograph of 1943 from Spilia adds: above the top row of houses there is rock and low scrub up to the wall, with no ruins standing.
The village that lay higher up was left in the middle of the nineteenth century (Martinoli and Perotti 1999, p. 126, note 8). A memoir says that
the raid of 26 October 1943 left only a few walls of the houses between the old Tsigada road and Agia Paraskevi.
"""

import json
import random
from functools import cache
from math import atan2, cos, degrees, hypot, radians, sin

import numpy as np
import shapely
from mathutils import Matrix
from shapely.geometry import Polygon, box

import stage
import bpy
import materials as M
from gonia import course, shutters
from hospital import Works, settle
from kit import Body, Path, rect
from unbuilt import coppi, ridge

# The town of 1929 on the spur below the castle, in metres on the grid. West and top edges read off the postcard.
OLD = [(2934, -1152), (3007, -1184), (3053, -1200), (3103, -1214), (3111, -1231), (3119, -1251), (3125, -1272), (3150, -1296), (3215, -1322), (3262, -1338), (3240, -1400), (3165, -1440),
       (3090, -1475), (3020, -1470), (2950, -1390), (2880, -1315), (2835, -1245), (2885, -1212), (2940, -1200), (2915, -1172)]

RAVINE = [(3022, -1222), (2960, -1206), (2905, -1204), (2873, -1218), (2896, -1250), (2966, -1281), (3012, -1277), (3034, -1252)]

HILL = [(2700, -1130), (2800, -900), (2930, -780), (3150, -740), (3370, -880), (3420, -1120), (3330, -1290), (3150, -1262), (3060, -1240), (2900, -1195), (2760, -1190)]


def bare(e, n, h):
    """The north face of the castle hill. The card of 1929 and the photographs of the 1930s show scrub there, and houses only along the shore."""
    return e > 2760 and n > -1200 and h > 13


def thin(e, n):
    """Where the card of 1929 shows open country with a house here and there."""
    return e < 2540 or n < -1300 and e < 2800


WASH = ("efeade", "f1ede4", "ece4d2", "e6d3a8", "dfc49a", "e3c4a8", "d9b29a", "c9d3d3", "b7ada0", "a3978a")   # the last two are the dark renders of the 1932, 1938 and 1943 photographs
SHUT = ("5d7f86", "4a6b54", "6f5a44", "8a8d86", "3f5f78", "7a4a38")


@cache
def palette():
    out = dict(inside=M.plaster("House interior", "8f8674", 0.95, 0.3, 0), iron=M.paint("House iron", "24272a", 0.5, 0.3), glass=M.glass(), brass=M.paint("House brass", "a88746", 0.3, 0.9),
               tile=M.plaster("House tile", "b86f50", 0.88, 0.9, 0.35), tile2=M.plaster("House pale tile", "c78d6d", 0.88, 0.9, 0.35), pan=M.plaster("House tile bed", "9b5e44", 0.9, 0.9, 0.3),
               stone=M.stone("House stone", "c9bda5", "ab9c83", rough=0.8), roof=M.plaster("House flat roof", "cfc6b4", 0.96, 1.2, 0.8), cloth=M.plaster("House curtain", "e9e2d2", 0.95, 0.25, 0),
               eaves=M.paint("House eaves", "87785f", 0.65), rubble=M.surface("House rubble", "rock_wall_08", None, 0.8, 1.0, 0.03) if "rock_wall_08" in M.SIZE else M.stone("House rubble", "b5a88f", "8f826b", rough=0.9))
    for k, c in enumerate(WASH):
        out[f"wash{k}"] = M.plaster(f"House wash {k}", c, 0.93, 1.2, 0.45)
    for k, c in enumerate(SHUT):
        out[f"shut{k}"] = M.paint(f"House shutters {k}", c, 0.55)
    out["trim"] = M.plaster("House trim", "e9e2d0", 0.9, 0.8, 0.4)
    return out


def light(o, path, s, z, w, h, mat, rnd, fine):
    """A window: a frame with glass, and shutters that are open, half open or closed."""
    o.window(path, s, z, w, h, 2, 3 if h > 1.3 else 2, d=-0.20, sill="trim", curtain=0.6 if rnd.random() < 0.6 else None, mat="frame")
    mood = rnd.random()
    if mood < 0.62:
        opened = (rnd.uniform(160, 174), rnd.uniform(160, 174))
    elif mood < 0.80:
        opened = (rnd.uniform(4, 40), rnd.uniform(4, 60))
    else:
        opened = (0, 0)
    if fine:
        shutters(o, path, s, z, w, h, opened, mat, d=0.03, gap=0.06)
    else:
        for k, turn in zip((-1, 1), opened):
            a, b = (s + k * w, s + k * w / 2) if turn > 90 else (s + k * w / 2, s)
            o.shut.block(path, min(a, b), max(a, b), z + 0.01, z + h - 0.01, 0.055, 0.025, mat)


def leafdoor(o, path, s, z, w, h, mat):
    """Two plain panelled leaves with a light above."""
    o.wood.panel(path, rect(s, z, w, h).difference(rect(s, z - 1, w - 0.12, h + 0.94)), -0.15, -0.24, "frame", "frame", "frame", "frame")
    for k in (-1, 1):
        c, each = s + k * (w - 0.12) / 4, (w - 0.12) / 2 - 0.006
        leaf = rect(c, z + 0.01, each, h - 0.62)
        holes = [rect(c, z + 0.16, each - 0.20, 0.55), rect(c, z + 0.84, each - 0.20, h - 1.66)]
        o.wood.panel(path, leaf.difference(holes[0]).difference(holes[1]), -0.175, -0.22, mat, mat, mat, mat)
        for q in holes:
            o.wood.panel(path, q, -0.19, -0.21, mat, mat, mat, mat)
    o.wood.block(path, s - w / 2 + 0.06, s + w / 2 - 0.06, z + h - 0.61, z + h - 0.55, -0.15, -0.23, "frame")
    o.panes.panel(path, rect(s, z + h - 0.55, w - 0.12, 0.49), -0.195, -0.2, "glass", "glass", "glass", "glass")


def balcony(o, path, s, z, wide, fine):
    """A stone slab on two consoles with an iron rail."""
    o.trims.block(path, s - wide / 2, s + wide / 2, z - 0.13, z, 0.85, -0.05, "trim")
    for k in (-1, 1):
        o.trims.profile(path, [(-0.02, z - 0.55), (0.10, z - 0.50), (0.32, z - 0.30), (0.70, z - 0.20), (0.74, z - 0.13), (-0.02, z - 0.13)], "trim", s + k * (wide / 2 - 0.35) - 0.09, s + k * (wide / 2 - 0.35) + 0.09)
    rail = [path.map(s - wide / 2 + 0.05, z + 0.95, 0.0), path.map(s - wide / 2 + 0.05, z + 0.95, 0.79), path.map(s + wide / 2 - 0.05, z + 0.95, 0.79), path.map(s + wide / 2 - 0.05, z + 0.95, 0.0)]
    o.iron.tube(rail, 0.018, "iron", 8)
    o.iron.tube([(*p[:2], z + 0.10) for p in rail], 0.010, "iron", 6)
    n = int(wide / (0.11 if fine else 0.18))
    for k in range(n + 1):
        u = s - wide / 2 + 0.05 + (wide - 0.10) * k / n
        o.iron.tube([path.map(u, z + 0.10, 0.79), path.map(u, z + 0.94, 0.79)], 0.0075, "iron", 5)
    for k in (-1, 1):
        for e in range(1, 6):
            o.iron.tube([path.map(s + k * (wide / 2 - 0.05), z + 0.10, 0.79 * e / 6), path.map(s + k * (wide / 2 - 0.05), z + 0.94, 0.79 * e / 6)], 0.0075, "iron", 5)


def parapet(o, path, top, rnd):
    """The top of a flat-roofed front: a cornice, and a low wall over it."""
    course(o, path, top - 1.02, 0.16, 0.20, "trim")
    o.edge(path, 0.4, top, "wall")


def pitched(o, w, d, z, rise, over, seed):
    """A hipped roof in round tiles over a boarded eave."""
    x0, x1, y0, y1 = -w / 2 - over, w / 2 + over, -over, d + over
    a, b = x1 - x0, y1 - y0
    half = min(a, b) / 2
    top = z + half * rise
    c = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    if a >= b:
        r0, r1 = (x0 + half, y0 + half, top), (x1 - half, y0 + half, top)
        sides = [(c[0], c[1], r0, r1), (c[1], c[2], r1, r1), (c[2], c[3], r1, r0), (c[3], c[0], r0, r0)]
        hips = [(c[0], r0), (c[3], r0), (c[1], r1), (c[2], r1)]
    else:
        r0, r1 = (x0 + half, y0 + half, top), (x0 + half, y1 - half, top)
        sides = [(c[0], c[1], r0, r0), (c[1], c[2], r0, r1), (c[2], c[3], r1, r1), (c[3], c[0], r1, r0)]
        hips = [(c[0], r0), (c[1], r0), (c[2], r1), (c[3], r1)]
    for k, (p, q, tp, tq) in enumerate(sides):
        coppi(o.tiles, p, q, tp, tq, "tile" if (seed + k) % 3 else "tile2", pitch=0.22, course=0.38, seed=seed + k)
    for p, q in hips + ([(r0, r1)] if hypot(r1[0] - r0[0], r1[1] - r0[1]) > 0.1 else []):
        ridge(o.tiles, p, q, "tile")
    rim = Path.poly([p[:2] for p in c], closed=True)
    o.trims.block(rim, 0, rim.length, z - 0.07, z + 0.0, 0.0, -over - 0.1, "eaves")


def house(w, d, kind, seed, floors=2, fine=True, deep=3.0):
    """One house: its front on y = 0, centred on x = 0, the ground at z = 0. Its walls go down deep metres, so that it can stand on a slope.

    kind: town, with a tiled roof; flat, the same front under a flat roof; cube, small and plain."""
    flat, kind = kind == "flat", "town" if kind == "flat" else kind
    rnd = random.Random(seed)
    mats = dict(palette())
    mats["wall"] = mats[f"wash{rnd.choice((0, 0, 0, 1, 1, 2, 2, 3, 4, 5, 6, 7, 8, 9)) if kind == 'town' else rnd.choice((0, 0, 0, 1, 1, 2, 8))}"]
    if kind == "cube" and rnd.random() < 0.28:
        mats["wall"] = mats["rubble"]           # field stone, never plastered
    mats["frame"] = mats["trim"]
    shut = f"shut{rnd.randrange(len(SHUT))}"
    o = Works(f"House {seed}", mats)
    o.rnd = rnd
    o.shut, o.tiles = Body("Shutters", o.group), Body("Tiles", o.group)
    path = Path.poly([(-w / 2, 0), (w / 2, 0), (w / 2, d), (-w / 2, d)], closed=True)
    e = path.at
    each = rnd.uniform(3.35, 3.75) if kind == "town" else rnd.uniform(2.85, 3.1)
    top = each * floors + (0.95 if flat else 0.25 if kind == "town" else 0.42)
    holes = []
    sides = [(e[0], w), (e[1], d), (e[2], w), (e[3], d)]
    for k, (s0, long) in enumerate(sides):
        n = max(1, round((long - 0.8) / (2.6 if kind == "town" else 3.2)))
        for j in range(n):
            s = s0 + long * (j + 0.5) / n + (0 if kind == "town" else rnd.uniform(-0.35, 0.35))
            for f in range(floors):
                z = 0.25 + each * f
                middle = k == 0 and j == n // 2
                if middle and f == 0:
                    leafdoor(o, path, s, 0.25, 1.15, 2.75 if kind == "town" else 2.35, shut)
                    holes.append(rect(s, 0.25, 1.15, 2.75 if kind == "town" else 2.35))
                    continue
                if kind != "town" and rnd.random() < 0.25 or k and rnd.random() < 0.18:
                    continue
                if middle and f == 1 and kind == "town" and w > 7:
                    q = (0.98, 2.35, 0.05)
                    balcony(o, path, s, z + 0.05, 2.3, fine)
                else:
                    q = (0.92, 1.72, 0.85) if kind == "town" else (0.72, 1.05, 1.05)
                holes.append(rect(s, z + q[2], q[0], q[1]))
                light(o, path, s, z + q[2], q[0], q[1], shut, rnd, fine)
    o.walls.wall(path, 0.5, -deep, top, holes, back="inside")
    clear = Polygon([(-w / 2 + 0.05, 0.05), (w / 2 - 0.05, 0.05), (w / 2 - 0.05, d - 0.05), (-w / 2 + 0.05, d - 0.05)])
    for f in range(floors + 1):
        o.floors.slab(clear, 0.0 + each * f, 0.22 + each * f, "roof" if f == floors else "inside", under="inside")
    if deep > 4:
        # the street before the door, on a wall of field stone that runs on past the house to either side
        out = 1.5 + 0.35 * rnd.random()
        a, b = w * (0.62 + 0.30 * rnd.random()), w * (0.62 + 0.30 * rnd.random())
        o.plinth.slab(box(-a, -out, b, 0.1), -deep, -0.02, "rubble")
        o.plinth.slab(box(-a - 0.05, -out - 0.05, b + 0.05, -out + 0.38), -0.05, 0.34 if rnd.random() < 0.5 else 0.06, "rubble")
    o.plinth.slab(rect(0, -1.05, 1.5, 1.05), -2.0, 0.12, "stone")
    if kind == "town":
        # Strips at the corners, a string course between the floors, a cornice under the eave.
        for c in (e[0], e[1], e[2], e[3], path.length):
            for u in (c - 0.23, c + 0.23):
                if 0 < u < path.length:
                    o.trims.block(path, u - 0.23, u + 0.23, 0.0, top - 0.02, 0.045, -0.01, "trim")
        for f in range(1, floors):
            course(o, path, each * f + 0.12, 0.09, 0.16, "trim")
        if flat:
            parapet(o, path, top, rnd)
        else:
            course(o, path, top - 0.22, 0.20, 0.26, "trim")
            pitched(o, w, d, top + 0.03, 0.42, 0.28, seed)
    else:
        o.edge(path, 0.5, top, "wall")
    if rnd.random() < 0.7:
        x, y = rnd.uniform(-w / 3, w / 3), d - 1.0
        o.walls.wall(Path.poly([(x - 0.3, y - 0.3), (x + 0.3, y - 0.3), (x + 0.3, y + 0.3), (x - 0.3, y + 0.3)], closed=True), 0.12, top - 0.6, top + 1.35)
        o.floors.slab(box(x - 0.36, y - 0.36, x + 0.36, y + 0.36), top + 1.35, top + 1.43, "trim")
    return o.make() + [settle(b.make(o.mats)) for b in (o.shut, o.tiles) if b.f]


def footprints(s, radius):
    """Today's houses near a stage's origin, in its own axes: centre, width, depth, the way the front faces."""
    from grid import utm
    data = json.loads((stage.ROOT / "data/island/microsoft/footprints.geojson").read_text())
    for f in data["features"]:
        q = np.array([utm(*p[:2]) for p in f["geometry"]["coordinates"][0]])
        if hypot(*(q.mean(0) - s.at)) > radius:
            continue
        x, y = s.local(q[:, 0], q[:, 1])
        yield Polygon(np.stack([x, y], 1)).buffer(0)


def kinds(rnd, size, town):
    """What a house is. The photographs of 1932, 1938 and 1943 show flat roofs almost everywhere, two storeys as a rule and now and then three. A tiled roof is a rarity by the harbour."""
    p = rnd.random()
    kind = "town" if p < town * 0.10 else "flat" if p < town else "cube"
    q = rnd.random()
    floors = (3 if q < 0.10 and size > 60 else 2 if q < 0.86 else 1) if kind != "cube" and size > 40 else 2 if size > 40 and q < 0.62 else 1
    return dict(kind=kind, floors=floors)


def village(s, eye, radius=330, share=0.8, avoid=None, near=(), town=0.55, big=230, seed=7, fine=70, dry=1.2, highest=112.0, old=True, close=170.0):
    """Choose the houses, and level a shelf for each that is near. Call before s.land(). Then stand them with settle_in()."""
    rnd, out = random.Random(seed), []
    gone, ravine = (Polygon([tuple(float(v) for v in s.local(*p)) for p in q]).buffer(0) for q in (OLD, RAVINE))

    def odds(x, y):
        """The share of today's houses that stood already."""
        p = shapely.Point(x, y)
        return 0.25 if ravine.contains(p) else 1.0 if gone.contains(p) else 0.3 * share if thin(*(float(v) for v in s.grid(x, y))) else share

    def crowded(x, y, size, gap):
        return any(hypot(x - o["mid"][0], y - o["mid"][1]) < (size + max(o["w"], o["d"])) / 2 * gap for o in out)

    def lie(x, y):
        """Height, and the way downhill in degrees with the slope."""
        h = s.natural(np.array([x, x + 6, x - 6, x, x]), np.array([y, y, y, y + 6, y - 6]), np.zeros(5))[0]
        gx, gy = (h[1] - h[2]) / 12, (h[3] - h[4]) / 12
        return float(h[0]), degrees(atan2(-gy, -gx)), float(hypot(gx, gy))

    for q in list(near) + list(footprints(s, radius)):
        own = any(q is n for n in near)
        if not own and (q.area < 28 or q.area > big or avoid is not None and avoid.intersects(q)):
            continue
        r = q.minimum_rotated_rectangle
        c = np.array(r.exterior.coords)[:4]
        mid = c.mean(0)
        if not own and (not s.seen(*mid, close=45) or rnd.random() > odds(*mid)):
            continue
        sides = [(c[(k + 1) % 4] - c[k]) for k in range(2)]
        a, b = (float(np.hypot(*v)) for v in sides)
        # The front looks as nearly as it can to the open side: towards the camera.
        ways = [k * 90 + degrees(atan2(sides[0][1], sides[0][0])) for k in range(4)]
        to = degrees(atan2(eye[1] - mid[1], eye[0] - mid[0]))
        way = min(ways, key=lambda g: abs((g - 90 - to + 180) % 360 - 180))   # the front's x axis; outside lies 90 degrees to its right
        w, d = (a, b) if round((way - ways[0]) / 90) % 2 == 0 else (b, a)
        w, d = min(w, 13.0), min(d, 12.0)
        if crowded(*mid, max(w, d), 0.82):
            continue
        h, _, slope = lie(*mid)
        if not own and (h > highest or bare(*(float(v) for v in s.grid(*mid)), h) and not gone.contains(shapely.Point(*mid))):
            continue
        far = hypot(eye[0] - mid[0], eye[1] - mid[1])
        out.append(dict(mid=mid, w=w, d=d, way=way, z=max(h, dry), far=far, seed=seed * 1000 + len(out), fine=far < fine, slope=slope, **kinds(rnd, w * d, town)))
        if far < close:
            s.level(Polygon(c).buffer(0.7, join_style=2), max(h, dry), 3.0, "built")
    today = len(out)
    if old:
        # Fill the outline of 1929, row above row along the slope, until no more houses fit between those that are there.
        a, b, c, d = gone.bounds
        for _ in range(9000):
            x, y = rnd.uniform(a, c), rnd.uniform(b, d)
            if not s.seen(x, y, close=45) or not gone.contains(shapely.Point(x, y)) or ravine.contains(shapely.Point(x, y)) or avoid is not None and avoid.distance(shapely.Point(x, y)) < 8:
                continue
            w, deep = rnd.uniform(5.5, 9.5), rnd.uniform(5.0, 7.5)
            if crowded(x, y, max(w, deep), rnd.uniform(0.92, 1.35)):
                continue
            h, way, slope = lie(x, y)
            far = hypot(eye[0] - x, eye[1] - y)
            if h > highest or h < dry or slope > 0.95 or far < close:
                continue
            out.append(dict(mid=np.array([x, y]), w=w, d=deep, way=way + 90 + rnd.gauss(0, 7), z=h, far=far, seed=seed * 1000 + len(out), fine=False, slope=slope, **kinds(rnd, w * deep, town * 0.6)))
    print("HOMES", today, "on today's plots,", len(out) - today, "more from the postcard", flush=True)
    s.homes = out
    for h in out:
        if h["far"] >= close:
            s.no.append(shapely.Point(*h["mid"]).buffer(max(h["w"], h["d"]) * 0.62))
    s.gardens = gone.difference(ravine).buffer(15), ravine.buffer(8)
    return out


def terraces(s, seed=3, low=11.0, high=92.0):
    """The old fields on the hill of the castle. Faccioli's photograph of 1912-13, taken from the water, shows their walls as long broken lines, one above
    another, two thirds of the way up. (inferred) Where each one ran: they follow the height, as such walls do, five to eight metres apart."""
    import drystone
    rnd = random.Random(seed)
    hill = Polygon([tuple(float(v) for v in s.local(e, n)) for e, n in HILL])
    gone = Polygon([tuple(float(v) for v in s.local(*p)) for p in OLD]).buffer(6)
    a, b, c, d = hill.bounds
    step = 3.0
    xs, ys = np.arange(a, c, step), np.arange(b, d, step)
    gx, gy = np.meshgrid(xs, ys)
    h = s.natural(gx.ravel(), gy.ravel(), np.zeros(gx.size))[0].reshape(gx.shape)
    for _ in range(3):                                     # the builders cut through every small bump
        q = np.pad(h, 1, "edge")
        h = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + 2 * q[1:-1, 1:-1]) / 6
    dy, dx = np.gradient(h, step)

    def at(f, x, y):
        u, v = min(max((x - a) / step, 0), len(xs) - 1.001), min(max((y - b) / step, 0), len(ys) - 1.001)
        i, j = int(u), int(v)
        u, v = u - i, v - j
        return (f[j, i] * (1 - u) + f[j, i + 1] * u) * (1 - v) + (f[j + 1, i] * (1 - u) + f[j + 1, i + 1] * u) * v

    homes = np.array([o["mid"] for o in s.homes]) if s.homes else np.zeros((0, 2))
    lines, taken = [], np.zeros((0, 3))
    for _ in range(2600):
        x, y = rnd.uniform(a, c), rnd.uniform(b, d)
        z, spot = at(h, x, y), shapely.Point(x, y)
        if not low < z < high or not hill.contains(spot) or gone.contains(spot) or not s.seen(x, y, close=40) or rnd.random() < (z - low) / (high - low) * 0.75:
            continue
        long, run = rnd.uniform(24, 95), [[], []]
        for side in (0, 1):
            px, py, sign = x, y, 1 - 2 * side
            for _ in range(int(long / 2 / 1.5)):
                u, v = at(dx, px, py), at(dy, px, py)
                g = hypot(u, v)
                if not 0.16 < g < 1.05:
                    break
                px, py = px - sign * v / g * 1.5, py + sign * u / g * 1.5
                off = (z - at(h, px, py)) / g
                px, py = px + u / g * off, py + v / g * off
                p = shapely.Point(px, py)
                if not hill.contains(p) or gone.contains(p) or len(homes) and np.hypot(*(homes - (px, py)).T).min() < 9:
                    break
                if len(taken) and (np.hypot(*(taken[:, :2] - (px, py)).T).min() < 6.5):
                    break
                run[side].append((px, py))
        way = run[1][::-1] + [(x, y)] + run[0]
        if len(way) < 9 or len(taken) and np.hypot(*(taken[:, :2] - (x, y)).T).min() < 6.5:
            continue
        lines.append((np.array(way), z))
        taken = np.concatenate([taken, np.column_stack([way, np.full(len(way), z)])])
    V, F = [], []
    box8 = np.array([(i, j, k) for k in (0, 1) for j in (0, 1) for i in (0, 1)], float)
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]
    r = np.random.default_rng(seed)
    for way, _ in lines:
        seg = np.hypot(*np.diff(way, axis=0).T)
        s0 = np.concatenate([[0], np.cumsum(seg)])
        wave = r.uniform(0, 6, 3)
        tall = r.uniform(0.75, 1.35)
        # The foot of each wall stands on the hill as it is drawn, at its lower face. The smoothed height it was laid out on can be a metre off.
        foot = []
        for x, y in way:
            g = np.array([at(dx, x, y), at(dy, x, y)])
            g /= np.hypot(*g) + 1e-9
            spots = [s.on(float(x - g[0] * d), float(y - g[1] * d)) for d in (0.0, 0.5)]
            foot.append(min([q[0].z for q in spots if q and q[0]] or [float(at(h, x, y))]))
        for row in range(6):
            u = r.uniform(0, 0.4)
            while u < s0[-1] - 0.6:
                wide, up = r.uniform(0.28, 0.66), 0.235
                m = u + wide / 2
                keep = tall * (0.72 + 0.34 * sin(m / 5.3 + wave[0]) + 0.22 * sin(m / 1.9 + wave[1])) * min(1, 0.25 + m / 3, 0.25 + (s0[-1] - m) / 3)
                keep *= min(1.0, max(0.0, 1.35 + 1.5 * sin(m / 4.1 + wave[2]) + 0.8 * sin(m / 1.7 + wave[0])))       # fallen here and there
                if row * up < keep:
                    x, y = np.interp(m, s0, way[:, 0]), np.interp(m, s0, way[:, 1])
                    k = min(np.searchsorted(s0, m), len(way) - 1)
                    t = (way[k] - way[k - 1]) / seg[k - 1]
                    g = np.array([at(dx, x, y), at(dy, x, y)])
                    down = -g / (np.hypot(*g) + 1e-9)
                    q = box8 - (0.5, 0.5, 0) + r.uniform(-0.13, 0.13, (8, 3))
                    z = float(np.interp(m, s0, foot)) - 0.15 + row * up
                    out = 0.10 * r.uniform(-1, 1) - 0.05 * row
                    pts = np.column_stack([x + q[:, 0] * wide * 1.02 * t[0] + (q[:, 1] * 0.5 + out) * down[0], y + q[:, 0] * wide * 1.02 * t[1] + (q[:, 1] * 0.5 + out) * down[1], z + q[:, 2] * up * 1.12])
                    n = 8 * len(V)
                    V.append(pts)
                    # The box is wound for a right-handed frame: along, down the hill, up.
                    F += [tuple(n + i for i in (f if t[0] * down[1] - t[1] * down[0] > 0 else f[::-1])) for f in faces]
                u += wide
    if not V:
        return
    me = bpy.data.meshes.new("Terrace walls")
    me.from_pydata(np.concatenate(V).tolist(), [], F)
    me.materials.append(drystone.fieldstone("Terrace stone", "8f8674", "655e50"))      # a century of lichen: no paler than the rock they were gathered from
    o = bpy.data.objects.new("Terrace walls", me)
    s.group.objects.link(o)
    # Thorn and mastic have seeded themselves in the walls and along the strips above them.
    ways = [w for w, _ in lines]
    s.along("heath", ways, 0.62, 1.1, (0.25, 0.62), "Terrace thorn", seed=71)
    s.along("lentisk", ways, 6.5, 1.0, (0.5, 1.2), "Terrace mastic", seed=72)
    print("TERRACES", len(lines), "walls,", len(V), "stones", flush=True)


def green(s):
    """Scrub over the open hills as far as the eye goes, thicker in the ravine; figs, olives and almonds between the houses."""
    gardens, ravine = s.gardens
    s.scatter("lentisk", 9000, 120, 1900, (0.6, 1.7), gather=0.9, name="Far mastic", spread=1.0, seed=1)
    s.carpet(90, 1100, 0.5, 90000, name="Far", seed=2)
    s.scatter("rock", 5000, 260, 1700, (0.3, 1.3), gather=0.7, name="Far rock", spread=1.0, seed=3)
    s.scatter("olive", 700, 60, 1900, (2.4, 4.8), gather=0.4, name="Garden tree", where=gardens, spread=1.0, seed=4)
    s.scatter("lentisk", 1500, 60, 1900, (1.0, 2.6), gather=0.3, name="Ravine", where=ravine, spread=1.0, seed=5)
    s.scatter("olive", 380, 60, 1900, (2.6, 5.0), gather=0.4, name="Ravine tree", where=ravine, spread=1.0, steepest=1.0, seed=6)
    s.scatter("olive", 700, 65, 1200, (3.0, 5.2), gather=0.8, name="Grove", steepest=0.35, seed=7)
    # The hill of the castle fills the sky line behind the harbour, so it is planted bush by bush.
    hill = Polygon([tuple(float(v) for v in s.local(e, n)) for e, n in HILL])
    s.scatter("heath", 230000, 100, 1500, (0.24, 0.62), gather=0.30, name="Hill thyme", where=hill, spread=1.0, steepest=1.6, seed=8)
    s.scatter("lentisk", 1500, 100, 1500, (0.4, 1.2), gather=0.95, name="Hill mastic", where=hill, spread=1.0, steepest=1.5, seed=9)
    s.scatter("spurge", 14000, 100, 1500, (0.28, 0.60), gather=0.9, name="Hill spurge", where=hill, spread=1.0, steepest=1.5, seed=11)
    s.scatter("rock", 40000, 100, 1500, (0.15, 0.9), gather=0.6, name="Hill rock", where=hill, spread=1.0, steepest=1.7, seed=10)


STOCK = {}


def stock(kind, floors, k):
    """A small stock of houses for the far slopes, built once and stood many times."""
    if (kind, floors, k) not in STOCK:
        made = house(8.0, 6.8, kind, 500 + 37 * k + 11 * floors + len(kind), floors, False, deep=7.0)
        for o in made:
            for c in list(o.users_collection):
                c.objects.unlink(o)
        STOCK[kind, floors, k] = [(o.data, o.matrix_world.copy()) for o in made]
    return STOCK[kind, floors, k]


def settle_in(s, homes, close=170.0):
    """Stand every chosen house: near ones built each for itself on its shelf, far ones from the stock, dug into the slope."""
    n = far = 0
    for h in homes:
        t = radians(h["way"])
        # The front edge's middle lies half the depth before the centre.
        x, y = h["mid"][0] + sin(t) * h["d"] / 2, h["mid"][1] - cos(t) * h["d"] / 2
        if h["far"] < close:
            m = Matrix.Translation((x, y, h["z"])) @ Matrix.Rotation(t, 4, "Z")
            for o in house(h["w"], h["d"], h["kind"], h["seed"], h["floors"], h["fine"]):
                o.matrix_world = m @ o.matrix_world
                n += len(o.data.polygons)
            continue
        far += 1
        m = Matrix.Translation((x, y, h["z"] + 0.22 * h["slope"] * h["d"])) @ Matrix.Rotation(t, 4, "Z") @ Matrix.Diagonal((h["w"] / 8.0, h["d"] / 6.8, 0.94 + 0.12 * (h["seed"] * 0.618 % 1), 1))
        for data, own in stock(h["kind"], h["floors"], h["seed"] % (13 if h["kind"] == "cube" else 9)):
            o = bpy.data.objects.new("Far house", data)
            o.matrix_world = m @ own
            s.group.objects.link(o)
    print("VILLAGE", len(homes), "houses,", far, "from the stock;", n + sum(len(d.polygons) for v in STOCK.values() for d, _ in v), "faces", flush=True)


def weathered(mat):
    """Old rubble seen from far off: patches of grey lichen, warm where stone has fallen away, and dark streaks under the top."""
    t = M.Tree.__new__(M.Tree)
    t.mat, t.nodes, t.links = mat, mat.node_tree.nodes, mat.node_tree.links
    shade = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    colour, at = shade.links[0].from_socket, t.place()
    patch, fleck = t.noise(at, 0.22, 7, 0.68), t.noise(at, 1.5, 5, 0.7)
    tone = t.mix((0.66, 0.68, 0.70, 1), (1.22, 1.14, 1.02, 1), t.ramp(patch.outputs[0], 0.34, 0.66))
    tone = t.mix(tone, t.mix((0.72, 0.72, 0.72, 1), (1.18, 1.18, 1.18, 1), t.ramp(fleck.outputs[0], 0.35, 0.65)), 1.0, "MULTIPLY")
    t.links.new(t.mix(colour, tone, 1.0, "MULTIPLY"), shade)
    return mat


def castle(s, seed=11):
    """The castle of Pandeli on its ridge, 160 to 175 m up.

    Its parts stand where today's survey has walls and where photographs from the south-west and from the west put them against the
    skyline: a long outer wall climbing from the north-west corner; the great bastion with its sloping foot; the inner ward with its
    tower and small battlements; and the wall that drops along the south-west edge to the cliff. (inferred) The heights, to a metre or
    two, and the whole of the far side."""
    rnd = random.Random(seed)
    o = Works("Castle", dict(wall=weathered(M.surface("Castle stone", "sandstone_blocks_08", "9a8b71", 0.9, 1.2, 0.07)), inside=M.plaster("Castle dark", "4a4338", 0.95, 0.3, 0)))
    spot = lambda e, n: tuple(float(v) for v in s.local(e, n))

    def ground(x, y):
        hit, _ = s.on(x, y)
        return hit.z if hit else 0.0

    def run(pts, high, t=1.6, teeth=0.0, closed=False, batter=0.0, even=False):
        """A wall along pts, high metres above the ground at each point (or level, when even)."""
        pts = [spot(*p) for p in pts]
        if closed and not Polygon(pts).exterior.is_ccw:
            pts, high = pts[::-1], high[::-1] if isinstance(high, list) else high
        foot = [ground(*p) for p in pts]
        high = high if isinstance(high, list) else [high] * len(pts)
        top = [max(foot) + h if even else f + h for f, h in zip(foot, high)]
        n = len(pts)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            path = Path.poly([pts[i], pts[j]])
            z0 = min(foot[i], foot[j]) - 6
            # The top is broken here and there, as four centuries have left it.
            steps, u = [(0.0, top[i])], 0.0
            while (u := u + rnd.uniform(4, 9)) < path.length - 2:
                steps.append((u, top[i] + (top[j] - top[i]) * u / path.length - rnd.choice((0, 0, 0.3, 0.7))))
            steps.append((path.length, top[j]))
            o.walls.wall(path, t, z0, steps, back="wall")
            if batter:
                a, b = min(foot[i], foot[j]) - 3, max(foot[i], foot[j]) + batter
                o.walls.profile(path, [(0.0, b), (1.7, a), (1.7, a - 2), (0.0, a - 2)], "wall", -1.0, path.length + 1.0)
            if teeth:
                m = int(path.length / 1.9)
                for e in range(m):
                    if rnd.random() < 0.86:
                        u = path.length * (e + 0.5) / m
                        z = top[i] + (top[j] - top[i]) * u / path.length
                        o.walls.block(path, u - 0.55, u + 0.55, z - 0.8, z + teeth, 0.0, -0.5, "wall")
        return top
    # The outer wall, from the north-west corner, round the far side to the cliff and back along the south-west edge.
    run([(3240, -1192), (3252, -1214), (3270, -1229), (3289, -1238), (3312, -1236)], [6.0, 5.5, 5.5, 6.0, 5.0])
    run([(3312, -1236), (3318, -1205), (3298, -1163), (3266, -1138), (3200, -1141)], [5.0, 6.0, 7.0, 7.5, 7.0])
    run([(3200, -1141), (3211, -1154), (3224, -1168)], [7.0, 7.0, 6.5])
    # The bastion
    base = [(3222, -1168), (3239, -1163), (3244, -1187), (3228, -1191)]
    top = max(run(base, 9.5, 2.2, closed=True, batter=4.5, even=True))
    o.floors.slab(Polygon([spot(*p) for p in base]), top - 1.4, top - 1.1, "wall")
    for a, b in (((3229, -1170), (3233, -1169)), ((3236, -1172), (3240, -1171))):
        o.walls.wall(Path.poly([spot(*a), spot(*b)]), 0.8, top - 1.5, top + 2.1, back="wall")
    # The inner ward and its tower
    run([(3248, -1174), (3264, -1171), (3284, -1184), (3301, -1202), (3294, -1215), (3268, -1207), (3250, -1196)], [5.5, 5.5, 5.0, 4.0, 4.0, 5.5, 6.0], 1.4, 0.95, closed=True)
    keep = [(3250, -1176), (3259, -1174), (3261, -1183), (3252, -1185)]
    # The chapel of Prophet Elias on the knoll to the west, where the photograph of about 1935 has a small dark block on the skyline.
    # (inferred) Its shape: the one there now is later.
    chapel = Polygon([spot(*p) for p in ((3088, -1019), (3095, -1017), (3094, -1012.5), (3087, -1014.5))])
    z = min(ground(*p) for p in chapel.exterior.coords)
    o.walls.slab(chapel, z - 2, z + 3.0, "wall")
    o.walls.slab(chapel.buffer(-1.0), z + 3.0, z + 3.7, "wall")
    top = max(run(keep, 9.0, 1.2, 0.95, closed=True, even=True))
    o.floors.slab(Polygon([spot(*p) for p in keep]), top - 1.0, top - 0.7, "wall")
    return o.make()


if __name__ == "__main__":
    house(9, 8, "town", 3)
