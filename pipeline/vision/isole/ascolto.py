"""The listening wall on Monte Patella: three curved walls, back to back, that gathered the sound of aircraft still out of sight.

Local axes are the study's own: x east, y north, from the middle of the round chamber.

* Section: the navy's type drawing at 1:25, "Muri di ascolto a generatrice parabolica". Every figure below comes from it: wall 2.25 high,
  back at radius 7.50, foot at 7.00, lip at 6.90, trench between 5.15 and 4.25 with its edge splayed back to 5.65, trench 1.60 deep.
* Plan: three walls of 120 degrees facing north, south-east and south-west, about 18 m across. The radii of the plan were measured from a
  photograph taken straight above; the shadows in it show which way is north.
* Colour: pale ochre plaster with lobes of brick-red camouflage, as one stretch of the trench still shows.

(inferred) That the camouflage ran over the walls as well, the chamber left open to the sky and as high as the walls, the irons down into
the trench, the spacing of the marks, the field telephone and its poles.
"""

from math import cos, degrees, radians, sin

import numpy as np
from mathutils import Matrix
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import stage
import materials as M
from gonia import begin, end

AT, TURN, Z = (-261.5, -4511.0), 0.0, 242.45
AXES = (90, 330, 210)                                    # the way each wall listens
OUT, SPREAD = 10.2, 60.0                                 # from the chamber to the middle of each curve; half its sweep, in degrees
WALL = [(7.00, 0.0), (7.085, 0.50), (7.10, 0.90), (7.075, 1.30), (7.00, 1.80), (6.90, 2.25), (7.40, 2.25), (7.50, 1.80), (7.50, 0.0)]
FLOOR = [(7.62, -0.45), (7.62, 0.0), (5.65, 0.0), (5.15, -0.50), (5.15, -1.60), (5.15, -1.95), (7.62, -1.95)]
BASIN = [(5.16, -1.95), (5.16, -1.60), (4.25, -1.60), (4.25, 0.20), (4.02, 0.20), (4.02, -1.95)]


def camouflage():
    """Lime plaster, painted ochre, with broad round lobes of red earth."""
    mat = M.plaster("Patella plaster", "b9a582", rough=0.94, grain=1.8, dust=0.75)
    t = M.Tree.__new__(M.Tree)
    t.mat, t.nodes, t.links = mat, mat.node_tree.nodes, mat.node_tree.links
    t.out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    s = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    under = s.inputs["Base Color"].links[0].from_socket
    at = t.place()
    spots = t.add("ShaderNodeTexVoronoi", feature="SMOOTH_F1")
    spots.inputs["Scale"].default_value, spots.inputs["Smoothness"].default_value = 0.42, 0.35
    t.link(at, spots.inputs["Vector"])
    hand = t.noise(at, 26, 5, 0.7)
    dry = t.add("ShaderNodeMapRange")
    dry.inputs[3].default_value, dry.inputs[4].default_value = 0.006, 0.115
    k = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    side = t.noise(at, 0.55, 2, 0.5)
    t.links.new(t.ramp(side.outputs[0], 0.44, 0.58), dry.inputs[0])
    t.links.new(dry.outputs[0], k.inputs[1])
    t.links.new(hand.outputs[0], k.inputs[0])
    t.links.new(spots.outputs["Distance"], k.inputs[2])
    red = t.ramp(k.outputs[0], 0.672, 0.676)
    thin = t.noise(at, 5.0, 6, 0.7)
    paint = t.mix(M.srgb("85503c"), M.srgb("9a6a52"), t.ramp(thin.outputs[0], 0.35, 0.70))
    t.links.new(t.mix(under, t.mix(under, paint, 0.88), red), s.inputs["Base Color"])
    return mat


def swept(body, axis, outline, mats, spread=SPREAD, steps=96, closed=True):
    """Carry a section round one curve. mats gives a material for each edge of the outline, or one for all."""
    c = (OUT * cos(radians(axis)), OUT * sin(radians(axis)))
    turns = np.radians(np.linspace(axis + 180 - spread, axis + 180 + spread, steps + 1))
    ring = [[(c[0] + r * cos(a), c[1] + r * sin(a), Z + z) for r, z in outline] for a in turns]
    n = len(outline)
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(outline, outline[1:] + outline[:1]))
    for a, b in zip(ring, ring[1:]):
        for k in range(n if closed else n - 1):
            q = (k + 1) % n
            face = [a[k], b[k], b[q], a[q]]
            body.face(face if area < 0 else face[::-1], mats if isinstance(mats, str) else mats[k])
    for end_, flip in ((ring[0], area < 0), (ring[-1], area > 0)):
        body.face(end_ if flip else end_[::-1], mats if isinstance(mats, str) else mats[0])


def sector(axis, r0, r1, spread=SPREAD, steps=60):
    c = (OUT * cos(radians(axis)), OUT * sin(radians(axis)))
    a = np.radians(np.linspace(axis + 180 - spread, axis + 180 + spread, steps))
    return Polygon([(c[0] + r1 * cos(t), c[1] + r1 * sin(t)) for t in a] + [(c[0] + r0 * cos(t), c[1] + r0 * sin(t)) for t in a[::-1]])


def spot(axis, turn, r):
    """A place on one curve: turn degrees along it from its middle, r metres from the point it is drawn about."""
    a = radians(axis + 180 + turn)
    return OUT * cos(radians(axis)) + r * cos(a), OUT * sin(radians(axis)) + r * sin(a)


def walls():
    o = begin("Listening wall", paint=camouflage(), cement=M.surface("Trodden cement", "granular_concrete", "b9a686", 0.55, 0.7, 0.004), mark=M.paint("Scale red", "8a3426", 0.75),
              case=M.paint("Telephone case", "4b4f3a", 0.5), pole=M.boards("Tarred pole", "wood_table_001", "4a3a2c", 0.8), china=M.paint("China", "ece8dd", 0.15), tube=M.paint("Iron pins", "2a2925", 0.5, 0.6), black=M.paint("Bare wire", "2b2622", 0.45, 0.8))
    for axis in AXES:
        swept(o.walls, axis, WALL, "paint")
        swept(o.trims, axis, FLOOR, ["cement", "cement", "paint", "paint", "cement", "cement", "cement"])
        swept(o.trims, axis, BASIN, ["cement", "cement", "paint", "cement", "cement", "cement"])
        c = (OUT * cos(radians(axis)), OUT * sin(radians(axis)))
        for side in (-1, 1):                             # each end of the trench is closed square
            a = radians(axis + 180 + side * SPREAD)
            b = radians(axis + 180 + side * (SPREAD + 2.4))
            q = Polygon([(c[0] + r * cos(t), c[1] + r * sin(t)) for r, t in ((4.02, a), (7.62, a), (7.62, b), (4.02, b))])
            o.trims.slab(q, Z - 1.95, Z + 0.015, "cement", "paint")
        a0 = radians(axis + 180 - SPREAD)
        for k in range(5):                               # irons down into the trench
            z, r = Z - 0.25 - 0.28 * k, 4.70
            u, v = (cos(a0), sin(a0)), (-sin(a0), cos(a0))
            pts = [(c[0] + (r + w) * u[0] + g * v[0], c[1] + (r + w) * u[1] + g * v[1], z) for w, g in ((-0.17, -0.02), (-0.17, 0.12), (0.17, 0.12), (0.17, -0.02))]
            o.iron.tube(pts, 0.010, "iron", 8)
        # The listener's scale: bearings in red on the edge of the trench, where traces of them survive, one to a degree and longer at fives and tens
        for d in range(-55, 56):
            a = radians(axis + 180 + d)
            long = 0.13 if d % 10 == 0 else 0.095 if d % 5 == 0 else 0.055
            half = 0.005 if d % 5 else 0.008
            u, v = (cos(a), sin(a)), (-sin(a), cos(a))
            q = [(c[0] + r * u[0] + g * v[0], c[1] + r * u[1] + g * v[1], Z + 0.2015) for r, g in ((4.25, -half), (4.25, half), (4.25 - long, half), (4.25 - long, -half))]
            o.trims.face(q[::-1], "mark")
    # The chamber between the three backs, sunk a metre, with steps down from the south
    ring = Point(0, 0).buffer(2.62, 48).difference(Point(0, 0).buffer(2.20, 48)).difference(box(-0.55, -4, 0.55, -1))
    o.walls.slab(ring, Z - 1.5, Z + 2.25, "paint", "paint", "paint")
    o.trims.slab(Point(0, 0).buffer(2.3, 40), Z - 1.4, Z - 1.10, "cement", "cement")
    for k in range(6):
        o.trims.slab(box(-0.55, -4.05 + 0.30 * k, 0.55, -3.75 + 0.30 * k), Z - 1.5, Z - 0.18 * (k + 1), "cement", "cement")
    for sx in (-1, 1):
        o.walls.slab(box(min(sx * 0.55, sx * 0.80), -4.05, max(sx * 0.55, sx * 0.80), -2.3), Z - 1.5, Z + 0.012, "cement", "paint")
    # Flat cement between the walls
    for between in (30, 150, 270):
        a = [radians(between + d) for d in np.linspace(-19.5, 19.5, 12)]
        q = Polygon([(0, 0)] + [(8.75 * cos(t), 8.75 * sin(t)) for t in a])
        q = q.difference(unary_union([sector(x, 3.2, 7.48, SPREAD) for x in AXES])).difference(Point(0, 0).buffer(2.6, 40))
        if between == 270:
            q = q.difference(box(-0.80, -4.05, 0.80, 0))
        o.trims.slab(q, Z - 0.45, Z - 0.004, "cement", "cement")
    return o


def scene(view=None):
    from centrale import pole, wire
    s = stage.Stage(AT, TURN, title="Monte Patella")
    within = view == "within"                            # standing on the cement of the south-east wall, looking along its curve
    eye, aim = spot(330, -47, 6.35), spot(330, 26, 6.75)
    if not within:
        eye, aim = (3.0, -23.5), (0.2, -1.0)
    s.face(eye, aim, 64)
    disc = Point(0, 0).buffer(9.4, 48)
    s.level(Point(0, 0).buffer(12.5, 48), Z - 0.03, 7.0, rough=0.05)
    worn = [((10.6 + 1.5 * sin(3 * t + 1) + 1.1 * sin(5 * t)) * cos(t), (10.6 + 1.5 * sin(3 * t + 1) + 1.1 * sin(5 * t)) * sin(t)) for t in np.linspace(0, 2 * np.pi, 60)[:-1]]
    s.level(Polygon(worn), None, 2.2, "trod")
    s.level(Point(0, 0).buffer(9.7, 48), Z - 0.13, 0.9, "built", rough=0.045)
    for axis in AXES:
        s.level(sector(axis, 0.0, 3.98, 80), Z + 0.03, 0.6, rough=0.05)     # the earth comes up to the rim, as it does today
        s.level(sector(axis, 4.12, 7.1, SPREAD + 0.8), Z - 1.98, 0.04, "built")
    s.level(Point(0, 0).buffer(2.35, 40).union(box(-0.7, -4.0, 0.7, 0)), Z - 1.6, 0.05, "built")
    path = Polygon([(-1.8, -8.6), (1.8, -8.6), (4.5, -20), (9.5, -60), (6.5, -60), (1.0, -20)])
    s.level(path, None, 1.2, "trod")
    s.land(eye, mat=stage.ground(("9a7a5e", "836650")))
    o = walls()
    high = lambda x, y: float(s.height(np.array([x]), np.array([y]))[0][0])
    # A field telephone on the rim, and the line that carried the bearing to the command post down the hill
    c = (OUT * cos(radians(330)), OUT * sin(radians(330)))
    a = radians(330 + 180 + 34)
    x, y = c[0] + 3.72 * cos(a), c[1] + 3.72 * sin(a)
    o.soft.cube(x - 0.14, y - 0.09, Z + 0.02, x + 0.14, y + 0.09, Z + 0.27, "case")
    o.soft.cube(x - 0.146, y - 0.096, Z + 0.27, x + 0.146, y + 0.096, Z + 0.295, "case")
    o.iron.tube([(x + 0.14, y, Z + 0.18), (x + 0.19, y, Z + 0.18), (x + 0.19, y, Z + 0.13)], 0.006, "iron", 8)
    ties = []
    for px, py in ((-13.5, 15.5), (-27.0, 52.0), (-39.0, 90.0)):
        ties.append(pole(o, px, py, high(px, py), degrees(np.arctan2(37, -13)) + 90, 6.2))
    for one, two in zip(ties, ties[1:]):
        for p, q in zip(one, two):
            wire(o, p, q)
    group, _, made = end(o)
    for q in made:                                       # the plaster gathers dust at its own foot, not at the sea's
        q.data.transform(Matrix.Translation((0, 0, -Z)))
        q.matrix_world = Matrix.Translation((0, 0, Z)) @ q.matrix_world
    s.put(group)
    # Stones lie thick over the red earth, trodden or not. Plants keep off the path.
    works = unary_union([sector(a, 3.98, 7.55, SPREAD + 2.4) for a in AXES] + [Point(0, 0).buffer(8.8, 48).difference(unary_union([sector(a, 0, 4.0, 80) for a in AXES]))])
    s.keep(works)
    s.scatter("stone", 90000, 1.5, 70, (0.02, 0.09), gather=0.15, name="Gravel", trodden=True, seed=8)
    s.scatter("stone", 60000, 1.5, 90, (0.05, 0.20), gather=0.35, name="Stones", seed=2)
    s.keep(disc.buffer(0.6), path.buffer(0.7), Polygon(worn).buffer(0.2))
    s.meadow(34, dense=0.3)
    s.scatter("rock", 1500, 9, 260, (0.15, 0.45), gather=0.8, name="Rocks", seed=3)
    s.scatter("heath", 6500, 2.5, 160, (0.22, 0.55), gather=0.55, name="Lavender and thyme", seed=4)
    s.scatter("spurge", 1600, 6, 200, (0.3, 0.7), gather=0.8, name="Spurge", seed=5)
    s.scatter("lentisk", 5200, 13, 700, (0.7, 1.9), gather=0.95, name="Lentisk", seed=6)
    s.scatter("grass", 9000, 1.5, 70, (0.10, 0.28), gather=0.5, name="Grass", seed=7)
    s.sea()
    z = high(*eye)
    return s, dict(main=dict(at=(*eye, z + 8.6), to=(*aim, Z + 0.4), lens=28, day="1938-04-21", hour=9.6, fstop=8, level=False),
                   within=dict(at=(*eye, Z + 1.60), to=(*aim, Z + 1.05), lens=26, day="1938-04-21", hour=8.7, fstop=9))
