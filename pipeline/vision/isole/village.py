"""The older houses that stand round the Italian buildings of Agia Marina, Platanos and Pandeli.

(inferred) Every one of them. Their places and sizes are today's footprints (Microsoft), with the largest and a share of the rest left out.
Their look follows what still stands on the island: two-storey houses in limewash with hipped tile roofs, corner strips, tall shuttered
windows and a small iron balcony, and beside them plain white cubes with flat roofs.
"""

import json
import random
import sys
from functools import cache
from math import atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path as File

import bpy
import numpy as np
from mathutils import Matrix
from shapely.geometry import Polygon, box

import stage
import materials as M
from gonia import course, shutters
from hospital import Works, settle
from kit import Body, Path, rect
from unbuilt import coppi, ridge

WASH = ("efeade", "f1ede4", "ece4d2", "e6d3a8", "dfc49a", "e3c4a8", "d9b29a", "c9d3d3")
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


def house(w, d, kind, seed, floors=2, fine=True):
    """One house: its front on y = 0, centred on x = 0, the ground at z = 0. Its walls go down three metres, so that it can stand on a slope."""
    rnd = random.Random(seed)
    mats = dict(palette())
    mats["wall"] = mats[f"wash{rnd.choice((0, 0, 1, 1, 2, 3, 4, 5, 6, 7)) if kind == 'town' else rnd.choice((0, 0, 1))}"]
    mats["frame"] = mats["trim"]
    shut = f"shut{rnd.randrange(len(SHUT))}"
    o = Works(f"House {seed}", mats)
    o.rnd = rnd
    o.shut, o.tiles = Body("Shutters", o.group), Body("Tiles", o.group)
    path = Path.poly([(-w / 2, 0), (w / 2, 0), (w / 2, d), (-w / 2, d)], closed=True)
    e = path.at
    each = rnd.uniform(3.35, 3.75) if kind == "town" else rnd.uniform(2.85, 3.1)
    top = each * floors + (0.25 if kind == "town" else 0.42)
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
    o.walls.wall(path, 0.5, -3.0, top, holes, back="inside")
    clear = Polygon([(-w / 2 + 0.05, 0.05), (w / 2 - 0.05, 0.05), (w / 2 - 0.05, d - 0.05), (-w / 2 + 0.05, d - 0.05)])
    for f in range(floors + 1):
        o.floors.slab(clear, 0.0 + each * f, 0.22 + each * f, "roof" if f == floors else "inside", under="inside")
    o.plinth.slab(rect(0, -1.05, 1.5, 1.05), -2.0, 0.12, "stone")
    if kind == "town":
        # Strips at the corners, a string course between the floors, a cornice under the eave.
        for c in (e[0], e[1], e[2], e[3], path.length):
            for u in (c - 0.23, c + 0.23):
                if 0 < u < path.length:
                    o.trims.block(path, u - 0.23, u + 0.23, 0.0, top - 0.02, 0.045, -0.01, "trim")
        for f in range(1, floors):
            course(o, path, each * f + 0.12, 0.09, 0.16, "trim")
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


def village(s, eye, radius=330, share=0.8, avoid=None, near=(), town=0.55, big=230, seed=7, fine=70, dry=1.2):
    """Choose the houses, and level a shelf for each. Call before s.land(). Then stand them with settle_in()."""
    rnd, out = random.Random(seed), []
    for q in list(near) + list(footprints(s, radius)):
        own = any(q is n for n in near)
        if not own and (q.area < 28 or q.area > big or rnd.random() > share or avoid is not None and avoid.intersects(q)):
            continue
        r = q.minimum_rotated_rectangle
        c = np.array(r.exterior.coords)[:4]
        mid = c.mean(0)
        sides = [(c[(k + 1) % 4] - c[k]) for k in range(2)]
        a, b = (float(np.hypot(*v)) for v in sides)
        # The front looks as nearly as it can to the open side: towards the camera.
        ways = [k * 90 + degrees(atan2(sides[0][1], sides[0][0])) for k in range(4)]
        to = degrees(atan2(eye[1] - mid[1], eye[0] - mid[0]))
        way = min(ways, key=lambda g: abs((g - 90 - to + 180) % 360 - 180))   # the front's x axis; outside lies 90 degrees to its right
        w, d = (a, b) if round((way - ways[0]) / 90) % 2 == 0 else (b, a)
        w, d = min(w, 13.0), min(d, 12.0)
        if out and any(hypot(mid[0] - o["mid"][0], mid[1] - o["mid"][1]) < (max(w, d) + max(o["w"], o["d"])) / 2 * 0.82 for o in out):
            continue
        h = float(s.natural(np.array([mid[0]]), np.array([mid[1]]), np.zeros(1))[0][0])
        if h < dry:
            h = dry
        far = hypot(eye[0] - mid[0], eye[1] - mid[1])
        out.append(dict(mid=mid, w=w, d=d, way=way, z=h, far=far, kind="town" if rnd.random() < town else "cube", floors=2 if w * d > 45 and rnd.random() < 0.75 else 1, seed=seed * 1000 + len(out), fine=far < fine))
        s.level(Polygon(c).buffer(0.7, join_style=2), h, 3.0, "built")
    return out


def settle_in(s, homes):
    """Build every chosen house on its shelf."""
    n = 0
    for h in homes:
        made = house(h["w"], h["d"], h["kind"], h["seed"], h["floors"], h["fine"])
        t = radians(h["way"])
        # The front edge's middle lies half the depth before the centre.
        x, y = h["mid"][0] + sin(t) * h["d"] / 2, h["mid"][1] - cos(t) * h["d"] / 2
        m = Matrix.Translation((x, y, h["z"])) @ Matrix.Rotation(t, 4, "Z")
        for o in made:
            o.matrix_world = m @ o.matrix_world
            n += len(o.data.polygons)
    print("VILLAGE", len(homes), "houses", n, "faces", flush=True)


if __name__ == "__main__":
    house(9, 8, "town", 3)
