"""The Catholic cemetery at Temenia, 1936: the arched gate and, at the end of the cypresses, the open chapel.

Local axes: y runs in from the gate to the chapel, x to the right, from the middle of the gate's front on the study's grid.

* Rodolfo Petracco's drawings of both, with their figures (Martinoli and Perotti 1999, p. 249), already set out part by part in
  pipeline/atlas/temenia.py, which is used here as it stands.
* Their photograph of the gate, p. 248, and their text: the plinth was bare stone, since rendered over; a broad middle walk planted with
  cypresses; graves along a grid of paths; niches in the stepped enclosing walls; one lodge for the keeper, the other for the dead.
* The enclosure, about 46 by 60 m, and its axis are those mapped today.

(inferred) White walls with paler mouldings, the paving, the height of the cypresses, which are shown as nursery trees of two or three years
because the ground was laid out in 1936 and a visitor of 1941 is quoted as finding them few and stunted, and how the few graves were laid out. No name is shown on any of them.
"""

import random
from math import cos, pi, sin

import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import stage
import materials as M
from gonia import begin, end
from kit import Path

AT, TURN, Z = (3414.7, -3848.7), -19.086, 11.80
IN = 51.8                                                # from the gate's front to the head of the chapel's steps
HALF, FAR = 23.0, 58.6


def floor(x, y):
    """Inside, a slow rise to the chapel; outside, the fall to the left that Petracco drew."""
    inside = 0.0 + np.clip(y - 5, 0, 46) * 0.026
    outside = np.clip(x + 6.6, -16, 0) * 0.075 + np.clip(y + 7.5, -40, 0) * 0.085
    return Z + np.where(y > -1.3, inside, outside)


def coats():
    return dict(plaster=M.plaster("Cemetery white", "ebe5d8", rough=0.93, grain=1.3, dust=0.3), trim=M.plaster("Cemetery mouldings", "ddd3bf", rough=0.9, grain=0.9, dust=0.3), stone=M.stone("Grey steps", "a39b8c", "837b6d", 0.8, 1.4), paving=M.surface("Cement paving", "gravel_concrete_02", "b3a791", 0.45, 0.6, 0.003),
                metal=M.paint("Wrought iron", "23241f", 0.5, 0.6), wood=M.paint("Lodge doors", "46543f", 0.4), roof=M.surface("Lodge roof", "granular_concrete", "b5aa96", 0.5, 0.6, 0.004), ochre=M.paint("Altar brass", "a88a4a", 0.28, 0.9),
                rubble=stage.rubble("Plinth stone", ("9c9280", "8b8272", "aca291", "7d7465", "958975", "857b6a"), "aaa08d", 0.27, "wide_incerta"), marble=M.paint("White marble", "e4e1da", 0.22), earth=M.surface("Raked gravel", "rocky_gravel", "a89c86", 0.35, 1.2, 0.01), wax=M.paint("Candle wax", "efe7d2", 0.4), linen=M.paint("Altar linen", "eeeae0", 0.75))


def drawn(which):
    """One of the two studies made from the drawings, with this scene's materials and its plinth in real rubble."""
    import forms
    import temenia
    paths = []
    kept, temenia._base = temenia._base, lambda side, path: paths.append((side, path))
    forms.parts.clear()
    try:
        getattr(temenia, which)()
    finally:
        temenia._base = kept
    o = begin("Cemetery " + which, **coats())
    use = dict(plaster="plaster", trim="trim", stone="stone", paving="paving", metal="metal", wood="wood", roof="roof", ochre="ochre", glass="glass")
    bodies = dict(metal=o.iron, wood=o.wood, glass=o.panes, ochre=o.iron)
    for (name, mat), (pts, faces) in forms.parts.items():
        kind = "wax" if name == "Altar lights" and mat == "trim" else "marble" if name.startswith(("Altar", "Recess")) and mat in ("stone", "trim") else use[mat]
        body = bodies.get(mat, o.walls if mat == "plaster" else o.trims)
        for f in faces:
            body.face([pts[i] for i in f], kind)
    forms.parts.clear()
    for side, path in paths:
        q = [(side * x, y) for x, y in path]
        line = Path.poly(q if side > 0 else q[::-1])
        deep = -1.9 if side < 0 else -0.8
        o.plinth.profile(line, [(0.075, deep), (0.075, 0.50), (0.05, 0.56), (-0.10, 0.58), (-0.10, deep)], "rubble")
    return o


def cross(o, x, y, z, h=1.05):
    """A plain marble cross on two steps."""
    o.trims.cube(x - 0.30, y - 0.20, z - 0.2, x + 0.30, y + 0.20, z + 0.14, "marble")
    o.trims.cube(x - 0.20, y - 0.13, z + 0.14, x + 0.20, y + 0.13, z + 0.27, "marble")
    o.trims.cube(x - 0.055, y - 0.04, z + 0.27, x + 0.055, y + 0.04, z + 0.27 + h, "marble")
    o.trims.cube(x - 0.30, y - 0.038, z + 0.27 + h * 0.62, x + 0.30, y + 0.038, z + 0.27 + h * 0.62 + 0.11, "marble")


def scene(view=None):
    import cypress
    import town
    s = stage.Stage(AT, TURN, title="Temenia cemetery")
    town.plants()["cypress"] = cypress.make(4)
    inner = view == "chapel"
    eye = (-2.25, 38.2) if inner else (-6.40, -15.5)            # the gate's cross stands clear of the cypresses, and of the cross behind it
    aim = (0.0, IN + 1.0) if inner else (0.1, 0.0)
    s.face(eye, aim, 62)
    plot = Polygon([(-HALF, -1.3), (HALF, -1.3), (HALF, FAR), (-HALF, FAR)])
    s.level(plot, floor, 5.0, rough=0.02)
    s.level(Polygon([(-HALF, -1.3), (-HALF - 2, -8), (-9, -24), (9, -26), (HALF, -9), (HALF, -1.3)]), floor, 6.0, rough=0.03)
    court = unary_union([Polygon([(6.35 * cos(t), -1.5 + 6.35 * sin(t)) for t in np.linspace(pi, 2 * pi, 40)]), box(-3.3, -1.6, 3.3, 0.9), box(-6.35, -1.5, 6.35, 0.1)])
    s.level(court, Z - 0.04, 0.7, "trod")
    way = LineString([(0.0, -7.0), (-0.5, -15.0), (-2.0, -26.0), (-6.0, -44.0)]).buffer(2.4)
    s.level(way, None, 1.2, "trod")
    walks = unary_union([box(-2.35, 4.6, 2.35, IN - 1.5), box(-19, 26.2, 19, 28.2), box(-19, 9.0, 19, 10.6), box(-19, 44.5, 19, 46.2), box(-7.2, 46, 7.2, IN + 5)])
    s.level(walks, None, 0.5, "trod")
    lodges = [box(sx * 1.25 if sx > 0 else -6.4, 0.0, 6.4 if sx > 0 else -1.25, 4.7) for sx in (-1, 1)]
    s.level(unary_union(lodges).buffer(0.05), Z - 0.15, 0.5, "built")
    top = float(floor(0.0, IN + 1.0))
    s.level(box(-3.9, IN + 0.1, 3.9, IN + 4.4), top - 0.1, 0.5, "built")
    s.land(eye, mat=stage.ground(("b3a68e", "a29680")))
    s.put(end(drawn("gate"))[0], 0, 0, Z)
    s.put(end(drawn("chapel"))[0], 0, IN, top)
    o = begin("Enclosure", **coats())
    high = lambda x, y: float(s.height(np.array([x]), np.array([y]))[0][0])
    for sx in (-1, 1):                                   # the portal's feet stand on a cement sill
        o.plinth.slab(box(min(sx * 1.20, sx * 3.32), -0.16, max(sx * 1.20, sx * 3.32), 1.10), Z - 0.5, Z + 0.016, "paving", "paving")
    o.plinth.slab(box(-1.19, -0.16, 1.19, 1.02), Z - 0.5, Z + 0.012, "paving", "paving")
    # The rest of the enclosing wall, in steps down the slope, with its rolled coping
    runs = [((-HALF, -1.3), (-13.85, -1.3), 1.49), ((13.85, -1.3), (HALF, -1.3), 2.10)]
    for k in range(6):
        y0, y1 = -1.3 + (FAR + 1.3) * k / 6, -1.3 + (FAR + 1.3) * (k + 1) / 6
        t = 2.30 + 1.25 * k / 6
        runs += [((-HALF, y1), (-HALF, y0), t), ((HALF, y0), (HALF, y1), t)]
    runs += [((HALF, FAR), (-HALF, FAR), 3.6)]
    for a, b, t in runs:
        p = Path.poly([a, b])
        o.walls.wall(p, 0.40, Z - 2.2, Z + t, [], "plaster", "plaster", "plaster", "plaster")
        coping(o, p, Z + t)
        o.plinth.profile(p, [(0.06, Z - 2.2), (0.06, Z + t - 1.75), (0.03, Z + t - 1.70), (-0.1, Z + t - 1.70), (-0.1, Z - 2.2)], "rubble")
    # The middle walk: raked gravel between cement edges
    for sx in (-1, 1):
        for k in range(24):
            y0 = 5.0 + k * 1.85
            y1 = y0 + 1.84
            z = float(floor(0.0, y0))
            o.plinth.slab(box(sx * 2.42 - 0.08, y0, sx * 2.42 + 0.08, y1), z - 0.4, z + 0.09, "paving", "paving")
    r = random.Random(8)
    graves = []
    for sx in (-1, 1):
        for row, y in enumerate((33.0, 36.4, 39.8)):
            for col in range(4):
                if (row, col, sx) in ((0, 3, 1), (2, 2, 1), (2, 3, 1), (2, 3, -1)):
                    continue
                x = sx * (6.4 + col * 2.3)
                z = high(x, y)
                graves.append(box(x - 0.55, y - 0.2, x + 0.55, y + 2.0))
                cross(o, x, y + 1.75, z)
                for q in (box(x - 0.5, y - 0.08, x + 0.5, y + 0.04), box(x - 0.5, y, x - 0.38, y + 1.6), box(x + 0.38, y, x + 0.5, y + 1.6)):
                    o.trims.slab(q, z - 0.2, z + 0.15, "marble", "marble")
                o.plinth.slab(box(x - 0.38, y + 0.04, x + 0.38, y + 1.55), z - 0.2, z + 0.09, "earth", "earth")
                o.soft.turned(x, y + 1.30, [(0.05, z + 0.09), (0.075, z + 0.12), (0.055, z + 0.20), (0.085, z + 0.31), (0.075, z + 0.31), (0.05, z + 0.2)], "marble", 18)
    o.plinth.slab(unary_union([box(-3.3, IN - 2.1, 3.3, IN + 1.6), box(-3.72, IN - 0.12, 3.72, IN + 1.6)]), top - 0.6, top + 0.012, "paving", "paving")      # a cement sill for the steps and the splayed feet
    s.put(end(o)[0])
    # The altar as it is dressed: linen over the slab, which the drawing leaves out
    b = begin("Altar dressing", **coats())
    b.soft.slab(box(-1.05, IN + 2.29, 1.05, IN + 3.33), top + 2.201, top + 2.207, "linen", "linen")
    b.soft.cube(-1.05, IN + 2.283, top + 1.98, 1.05, IN + 2.289, top + 2.207, "linen")
    for sx in (-1, 1):
        b.soft.cube(sx * 1.05 - 0.003, IN + 2.283, top + 1.62, sx * 1.05 + 0.003, IN + 3.33, top + 2.207, "linen")
    s.put(end(b)[0])
    trees = [(sx * 3.45 + r.uniform(-0.05, 0.05), 7.6 + k * 3.35) for k in range(12) for sx in (-1, 1)]
    more = [(-9.8, 1.6), (9.8, 1.6), (-13.0, 2.2), (13.0, 2.2), (-6.2, IN + 1.5), (6.2, IN + 1.5), (-9.4, IN + 2.5), (9.4, IN + 2.5)]
    s.plant("cypress", trees, (1.5, 2.3), seed=3)
    s.plant("cypress", more, (1.7, 2.5), seed=4)
    b = begin("Basins", soil=M.surface("Dug soil", "rocky_gravel", "8d7a61", 0.75, 1.2, 0.012))
    for x, y in trees + more:                                # each young tree in its watering basin, raked up by hand
        hit, _ = s.on(x, y)
        if hit:
            k = r.uniform(0.85, 1.15)
            a = [r.uniform(0, 2 * pi) for _ in range(2)]
            rings = [(0.05, 0.020), (0.24, 0.012), (0.33, 0.055), (0.41, 0.070), (0.50, 0.045), (0.66, -0.05)]
            turns = np.linspace(0, 2 * pi, 29)
            p = [[(x + k * q * (1 + 0.09 * sin(2 * w + a[0]) + 0.05 * sin(5 * w + a[1])) * cos(w), y + k * q * (1 + 0.09 * sin(2 * w + a[0]) + 0.05 * sin(5 * w + a[1])) * sin(w), hit.z + h * (1 + 0.35 * sin(3 * w + a[1]))) for w in turns] for q, h in rings]
            for one, two in zip(p, p[1:]):
                for j in range(28):
                    b.soft.face([one[j], two[j], two[j + 1], one[j + 1]], "soil")
    s.put(end(b)[0])
    s.keep(court, way, walks, *lodges, box(-4.2, IN - 1.8, 4.2, IN + 5), *graves, *[LineString([a, b_]).buffer(0.5) for a, b_, _ in runs], box(-14, -1.7, 14, 0.1))
    s.meadow(40, dense=0.8)
    near = 14 if not inner else 8
    s.scatter("rock", 5000, 30, 600, (0.25, 1.1), gather=0.9, name="Rocks", seed=2)
    s.scatter("lentisk", 2200, 34, 700, (0.6, 1.7), gather=0.95, name="Lentisk", seed=3)
    s.carpet(30, 650, 0.7, 150000, seed=4)
    s.scatter("grass", 9000, near, 120, (0.12, 0.35), gather=0.5, name="Grass", seed=7)
    s.scatter("olive", 260, 70, 800, (2.8, 5.0), gather=1.0, name="Olives", steepest=0.9, seed=6)
    z = high(*eye)
    lift = 2.6 if inner else 1.7
    return s, dict(main=dict(at=(*eye, z + 1.62), to=(*aim, z + 1.62 + lift), lens=33, day="1938-04-21", hour=15.8, fstop=9),
                   chapel=dict(at=(*eye, z + 1.62), to=(*aim, z + 1.62 + lift), lens=25.5, day="1938-04-21", hour=15.0, fstop=8))


def coping(o, p, z):
    """The rolled coping, thick as the wall, sitting on its middle."""
    o.trims.profile(p, [(-0.2 + 0.262 * cos(2 * pi * k / 16), z + 0.02 + 0.10 * sin(2 * pi * k / 16)) for k in range(16)], "trim")
