"""The market's east side as it was in the 1930s: its shopfronts, its gate jambs, and the long window in the tower.

The market's own file was drawn from what stands today. Two photographs show the same side when it was new: one of 1936 from the north-east (General State
Archives, Leros), and one in Graziano Pellicciari's book of 2014, p. 108, from the south-east. Both cameras were solved on the tower, the rings of the roof
and the gate. The line of the front and its columns come from the survey made for the restoration (KAAF), and the plan of July 1934 draws the same ones.
Seen from both cameras each column stands within some 25 cm of its place on the survey. Read off the two pictures separately, on two different streets:

  - the wall by the gate is plain for five and a half metres, where today there are two or three small bays;
  - the columns are round, dark and without a capital, 44 cm thick, and each plain wall ends in half of one;
  - the openings are 2.87 m high in both pictures (the survey's section has 2.905 for others of the same building);
  - white fronts close most bays to 2.11 m, smooth from edge to edge, uniformly dark above;
  - they stand on the middle line of the columns, not at the face of the wall;
  - on the north side half of one bay is open, by the corner; on the south side the bay by the gate wall is, and the one before the broad pier;
  - the edge of the canopy is white with one fine dark line along it, not red;
  - each gate has a jamb in two steps with a groove between, standing out from the wall and rounded;
  - the tower has one long low window to the east, three panes high, where the file has two small ones.

The plan of 1934 names the south-east corner Pescheria, the fish market, with a slab along the wall of the ring and another inside the bays. Its two arrows go
in where the second photograph has open bays. So it is built as that: tiled walls, two plain marble slabs, a gutter in the floor. No sign, no ice.

The white fronts are leaves in the way Codex proposed (film/site/review/ideas/front.py on its branch): joints of 3 mm with a pale rebate behind, a low shoe, a
straight head. On the two corners they are bent to the curve of the wall, because the light runs round them in the second photograph without a break.

(inferred) That they are timber leaves at all, the fittings of the fish market, what the open half bay on the north side sold.

A third photograph, in AIAL's booklet of 2023 (Leros, Battle 80), was taken from the south-east at an unknown date after the block opposite was begun. Its
camera was solved in the same way. It has the column on the south-east corner 26 cm further round than the survey, as the second print does, and the same
long window in the tower with one half of it standing open.

Lengths here are true metres from the middle of the ring, on the market as built (asbuilt.py). Only tower() and edge() work on the older drawing."""

import re
from math import atan2, ceil, cos, degrees, hypot, sin, tan

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union

import asbuilt
import canon
import loggia
import materials as M
import shops
import stair
from kit import Body, Path, light, pieces, triangles

OLD = re.compile(r"(east_frontage_north|east_frontage_south|northeast_frontage|southeast_frontage)(_shopfront_(pier|head)| • )|southwest_frontage_shopfront_pier_2|northwest_frontage|west plaza . lintel")
HEAD, TOP, BOARD = 2.89, 3.405, 2.12   # of the openings, of the wall under the canopy, of the white fronts
THICK, ROUND = 0.42, 0.225
LINE = -ROUND - 0.005                  # the middle of the columns, back from the face of the wall: they stand flush with it
LAST = LINE - 0.115                    # the column at either end of a run of bays stands further back, so that the wall covers part of it
# The floor of the ring is 0. A walk goes round the outside below it, falling with the street, and one or two steps lead down from it: two on the south and as far as
# the east gate, where the street comes up to the lower one, and one from there on. Three levels by place: where the walk meets the wall, its edge, and the foot of
# the step below. From the feet of the columns, jambs and leaves and the lines of the kerbs in the three prints, two prints to a place wherever two see it; they
# agree to 3 cm on average, 8 at worst. The north-west is the survey's section and the run between: no print shows it.
# Towards the loggia the street goes on falling. The levels there are off a photograph of today and the print with the flag, which has the road 10 cm higher: the mean.
# Round the north-east corner the foot of the kerb is read on the print of 1936 and on a photograph of today, which agree to 2 to 5 cm; the walk above it has been raised by 10 cm since.
GROUND = [(1.9, -15.5, -0.31, -0.36, -0.55), (7.1, -15.9, -0.27, -0.33, -0.52), (13.4, -16.3, -0.175, -0.21, -0.40), (16.1, -13.6, -0.165, -0.205, -0.40),
          (15.9, -10.6, -0.17, -0.225, -0.41), (15.6, -7.4, -0.21, -0.255, -0.395), (15.1, -1.7, -0.25, -0.275, -0.385), (14.8, 1.4, -0.225, -0.28, -0.375),
          (14.5, 4.5, -0.17, -0.28, -0.37), (14.3, 7.2, -0.155, -0.28, -0.37), (14.0, 9.9, -0.135, -0.25, -0.31), (13.8, 12.7, -0.09, -0.165, -0.21),
          (13.0, 14.6, -0.08, -0.10, -0.165), (10.9, 15.2, -0.08, -0.087, -0.168), (9.4, 15.2, -0.08, -0.12, -0.205), (8.2, 15.2, -0.08, -0.15, -0.25),
          (6.6, 15.2, -0.09, -0.195, -0.30), (5.0, 15.2, -0.105, -0.21, -0.33), (2.5, 15.2, -0.14, -0.225, -0.35), (-10.0, 15.2, -0.17, -0.235, -0.36),
          (-22.0, 0.0, -0.18, -0.20, -0.37), (-13.2, -14.0, -0.19, -0.46, -0.72), (-9.0, -16.0, -0.22, -0.46, -0.71)]
LOW, FOOT = -0.42, -1.06               # how deep walls go, and the steps
OUT, WIDE, STEP = 1.48, 2.45, 0.40     # the walk's edge from the wall to the east and south, and to the north, where one step is all there is; the tread. All off the survey's plan
RUN = [(-5.5, -16.4985), (-9.0, -15.88), (-13.73, -15.66)]    # the walk's edge from there to the loggia, which it meets 18 cm in from the corner: photographs of today
LEAF = 0.044                           # the white fronts stand forward, 10 cm behind the face of the wall. From 32 edges in the three prints, to 2 cm
K = asbuilt.SCALE
ROOF = 3.19                            # the canopy's underside, inside


def round_corner(a, b, c, r):
    """From a to c by way of b, with the corner taken as an arc. Turns to the left, as a plan walked with the outside on the right does."""
    a, b, c = Vector(a), Vector(b), Vector(c)
    u, w = (b - a).normalized(), (c - b).normalized()
    turn = atan2(u.x * w.y - u.y * w.x, u.dot(w))
    p, q = b - u * r * tan(turn / 2), b + w * r * tan(turn / 2)
    m = p + Vector((-u.y, u.x)) * r
    a0 = degrees(atan2(p.y - m.y, p.x - m.x))
    return Path(("line", tuple(a), tuple(p)), ("arc", tuple(m), r, a0, a0 + degrees(turn)), ("line", tuple(q), tuple(c)))


class Front:
    """One side, from gate to gate, with its places found from points on the plan."""

    def __init__(self, path):
        self.path = path
        self.line = LineString([tuple(path.map(s, 0))[:2] for s in np.linspace(0, path.length, 400)])

    def s(self, x, y):
        return self.line.project(Point(x, y)) / self.line.length * self.path.length

    def spot(self, s, d=0.0, z=0.0):
        return self.path.map(s, z, d)

    def strip(self, a, b, d0, d1, step=0.12):
        """The ground between two lines along the front."""
        S = np.linspace(a, b, max(2, int((b - a) / step)))
        return Polygon([tuple(self.spot(s, d0))[:2] for s in S] + [tuple(self.spot(s, d1))[:2] for s in S[::-1]]).buffer(0)


def k(x, y):
    return x * K, y * K


# The lines of the front, from everything solved together (asbuilt.py). The east side is one straight line from corner to corner.
EAST, STREET, BACK, GATE = asbuilt.EAST, asbuilt.STREET, asbuilt.BACK, (-1.41, 1.70)      # the walls' faces, and the sides of the east gate
_corner = asbuilt.corner()
SOUTH = Front(round_corner((1.95, STREET(1.95)), _corner, (EAST(GATE[0]), GATE[0]), 2.55))
# The shops east of the north gate stand 10 cm further out than the middle of that side does in the drawings. On the print of 1936 every column, panel and jamb from the corner
# to the gate wants it by 7 to 14 cm, and the wall over the canopy west of the gate, read from the air, stands at 15.30 to 15.36 too.
SHOPS = 15.35
NORTH = Front(round_corner((EAST(GATE[1]), GATE[1]), (EAST(SHOPS), SHOPS), (1.72, SHOPS - 0.04), 2.75))


# Under the offices, from the north gate round the corner to the west gate, the file had a row of glass shopfronts that nobody drew. The plan of July 1934, its
# elevation and the restorers' measured plan have a plain wall there with a rounded corner and five openings, and the print of 1936 shows the first of them where
# they put it, to 20 cm. OPENINGS along the north wall by x, along the west wall by y: an iron gate to the round stair, a shop's door, a shop's window; then two of 3.60 m.
EDGE = (-23.70, 15.20), (-21.22, -4.72)              # the corner before it is rounded, and where the west wall runs into the loggia
WEST = lambda y: EDGE[0][0] + (EDGE[1][0] - EDGE[0][0]) * (EDGE[0][1] - y) / (EDGE[0][1] - EDGE[1][1])
OFFICES = Front(round_corner((-2.27, BACK - 0.08), EDGE[0], (WEST(1.33), 1.33), 0.95))
SPUR = Front(Path.poly([(WEST(-1.72), -1.72), EDGE[1]]))
OPENINGS = [((-7.50, -9.65), "gate"), ((-14.28, -15.95), "door"), ((-18.70, -21.10), "window"), ((13.03, 9.40), "door"), ((8.05, 4.46), "door")]
COVER = asbuilt.OVER, 1.25, -3.15, 0.90               # the canopy: how far out (as over the shops: from the air the edge runs on without a step), its round corner, where it ends short of the loggia, and that corner


def ground(x, y, line=0):
    """The level in the direction of a point: of the walk at the wall (0), of its edge (1), of the foot of its step (2)."""
    a = sorted((atan2(q[1], q[0]), q[2 + line]) for q in GROUND)
    t = [q[0] for q in a]
    at = np.linspace(-0.06, 0.06, 7) + atan2(y, x)
    return float(np.mean(np.interp((at + np.pi) % (2 * np.pi) - np.pi, [t[-1] - 2 * np.pi, *t, t[0] + 2 * np.pi], [a[-1][1], *(q[1] for q in a), a[0][1]])))


def lay(o, shape, top, low, mat, cell=0.6):
    """A solid with a level foot whose top follows the ground. top: height for a point."""
    edges, high = {}, {}
    x0, y0, x1, y1 = shape.bounds
    for u in np.arange(x0, x1, cell):
        for w in np.arange(y0, y1, cell):
            for q in pieces(shape.intersection(box(u, w, u + cell, w + cell))):
                for tri in triangles(q):
                    for p in tri:
                        high.setdefault((round(p[0], 4), round(p[1], 4)), top(*p))
                    c = [(round(x, 4), round(y, 4)) for x, y in tri]
                    if len(set(c)) < 3:
                        continue
                    o.face([(*p, high[p]) for p in c], mat)
                    for e in zip(c, c[1:] + c[:1]):
                        if e[::-1] in edges:
                            del edges[e[::-1]]
                        else:
                            edges[e] = True
    for a, b in edges:
        o.face([(*a, low), (*b, low), (*b, high[b]), (*a, high[a])], mat)


def boards(o, f, a, b, way=None):
    """A white front between two columns, dark above. way: a stretch left open. The leaves are Codex's."""
    p, d = f.path, LEAF
    o.block(p, a, b, BOARD, HEAD, d - 0.194, d - 0.204, "pane")
    o.block(p, a, b, BOARD - 0.052, BOARD, d - 0.128, d - 0.205, "board")
    for u, w in [(a, b)] if not way else [q for q in ((a, way[0]), (way[1], b)) if q[1] - q[0] > 0.05]:
        n = ceil((w - u) / 0.80)
        foot = lambda s: ground(*tuple(f.spot(s))[:2])
        for i in range(n):
            x0, x1 = u + (w - u) * i / n, u + (w - u) * (i + 1) / n
            z = min(foot(x0), foot(x1))
            o.block(p, x0, x1, z + 0.012, z + 0.054, d - 0.126, d - 0.201, "board")
            o.block(p, x0 + 0.0015, x1 - 0.0015, z + 0.054, BOARD - 0.052, d - 0.149, d - 0.178, "board", 1.25)      # on the corner each leaf is bent to the curve
            if i:
                o.block(p, x0 - 0.014, x0 + 0.014, z + 0.054, BOARD - 0.052, d - 0.178, d - 0.193, "board")


def jamb(o, f, s0, s1, corner, near_=0.43, far_=0.25):
    """The end of the wall at a gate: two steps out from it with a groove between, the outer one by the passage. corner: +1 if the passage lies at s1.
    near_, far_: how far out the two steps stand. The canopy's shadow on the card of October 1940 climbs 43 cm out on the first and 25 on the second, about 80 cm along the
    wall in all, and round the corner to the passage. By the south gate four other pictures see 28 to 35 cm and the restorers' plan has 33, so there the mean stands."""
    at = (lambda s: s1 - s) if corner > 0 else (lambda s: s0 + s)          # from the passage inwards
    wide = s1 - s0
    plan = lambda a, b, d0, d1: Polygon([tuple(f.spot(at(s), d))[:2] for s, d in ((a, d0), (b, d0), (b, d1), (a, d1))]).buffer(0)
    soft = lambda q, r: q.buffer(-r, join_style=2).buffer(r, quad_segs=10)
    m = wide * 0.61
    near = unary_union([soft(plan(0, m - 0.013, near_, -0.78), 0.20), plan(0, m - 0.013, 0.0, -0.78), plan(m * 0.6, m - 0.013, near_ - 0.06, -0.78)])
    far = unary_union([soft(plan(m + 0.013, wide, far_, -0.60), 0.12), plan(m + 0.013, wide, 0.0, -0.60), plan(m + 0.013, m + 0.12, far_, -0.60)])
    for q in (near, far, plan(m - 0.014, m + 0.014, far_ - 0.045, -0.60)):
        o.slab(q, LOW, TOP, "wall")


def side(o, f, wall0, wall1, stops, bays, wide=(0.86, 0.86), plain=False, out=((0.43, 0.25), (0.43, 0.25))):
    """wall0, wall1: where the plain wall ends at either end, with a column before it, or without one at wall0 (plain). wide: the jambs there. stops: (from, to, round or broad). bays: (from, to, white or open, way)."""
    p, L = f.path, f.path.length
    low = LOW
    o.panel(p, box(0, low, L, TOP).difference(box(wall0, -1, wall1, HEAD)), 0.0, -THICK, "wall", "wall", "wall", "wall")
    ends = [(w - ROUND, w + ROUND, "round") for w in (wall0, wall1)[plain:]]
    for a, b, kind in [*ends, *stops]:
        if kind == "round":
            c = p.map((a + b) / 2, 0, LAST if (a, b, kind) in ends else LINE)
            o.tube([(c.x, c.y, low), (c.x, c.y, HEAD + 0.004)], ROUND, "column", 40)
        else:
            o.block(p, a, b, low, HEAD + 0.004, -0.004, -THICK + 0.004, "wall")
    for a, b, kind, way in bays:
        boards(o, f, a, b, way if kind == "white" else (a, b)) if kind != "door" else None
    jamb(o, f, 0.0, wide[0], -1, *out[0])
    jamb(o, f, L - wide[1], L, 1, *out[1])


def rounded(points, radii):
    """A path through the points with the corners between them taken as arcs. All turn to the left."""
    P, parts, last = [Vector(q) for q in points], [], Vector(points[0])
    for a, b, c, r in zip(P, P[1:], P[2:], radii):
        u, w = (b - a).normalized(), (c - b).normalized()
        turn = atan2(u.x * w.y - u.y * w.x, u.dot(w))
        p, q = b - u * r * tan(turn / 2), b + w * r * tan(turn / 2)
        m = p + Vector((-u.y, u.x)) * r
        a0 = degrees(atan2(p.y - m.y, p.x - m.x))
        parts += [("line", tuple(last), tuple(p)), ("arc", tuple(m), r, a0, a0 + degrees(turn))]
        last = q
    return Path(*parts, ("line", tuple(last), tuple(P[-1])))


def round_offices(out, start):
    """The line that lies a given way out from the walls under the offices: from x = start on the north side round the corner, and back to the west wall short of the loggia.
    out: from the north wall and from the west one."""
    north, west = out
    far, foot = Vector(EDGE[0]), Vector(EDGE[1])
    u = (foot - far).normalized()
    n = Vector((u.y, -u.x))
    line = far + n * west
    corner = line + u * ((BACK + north - line.y) / u.y)
    end = far + u * ((COVER[2] - far.y) / u.y)
    return rounded([(start, BACK + north), corner, end + n * west, end - n * 0.10], [COVER[1], COVER[3]])


def glazed(o, f, a, b, door):
    """A shopfront as drawn in June 1935 for the shops under the tower (General State Archives, sheet p-023-020), which the elevation of the north side draws too: 3.00 m high with
    its 15 cm step, a transom at 2.20, three panes one above the other, a timber foot, and the leaf of 90 cm. (inferred) that these five had the same, and on which side the leaf hangs."""
    p, w, back = f.path, 0.065, (-0.20, -0.265)
    o.block(p, a, b, -0.02, 0.035, -0.02, -THICK, "edge")
    o.block(p, a, b, 0.035, HEAD, -0.232, -0.237, "pane")
    for z0, z1 in ((HEAD - w, HEAD), (2.20, 2.27)):
        o.block(p, a, b, z0, z1, *back, "wood")
    parts = [(a, b)] if not door else [(a, b - 0.90), (b - 0.90, b)]
    for u, v in parts:
        leaf = door and v == b
        s = 0.095 if leaf else w
        for x in (u, v - s):
            o.block(p, x, x + s, 0.035, 2.20 if leaf else HEAD, back[0] + 0.004 * leaf, back[1], "wood")
        o.block(p, u + s, v - s, 0.035, 0.38, back[0] - 0.012, back[1], "wood")
        for z in (0.98, 1.58):
            o.block(p, u + s, v - s, z - 0.0175, z + 0.0175, back[0] - 0.012, back[1] + 0.008, "wood")
    if door:
        for x in (b - 0.90 + 0.05,):
            c = f.spot(x, back[0] + 0.045, 1.05)
            d = f.spot(x + 0.10, back[0] + 0.045, 1.05)
            o.tube([f.spot(x, back[0], 1.05), c, d], 0.009, "rail", 10)


def irons(o, f, a, b):
    """The gate before the round stair: the plan of 1934 marks it with the dots it gives the market's own gates, and it is dark in the elevation and in the print. (inferred) its bars."""
    p, m = f.path, (a + b) / 2
    o.block(p, a, b, -0.02, 0.035, -0.02, -THICK, "edge")
    for z in (0.10, 1.10, 2.20, HEAD - 0.03):
        o.block(p, a, b, z - 0.02, z + 0.02, -0.17, -0.18, "dark")
    for u, v in ((a, m - 0.004), (m + 0.004, b)):
        n = ceil((v - u) / 0.11)
        for i in range(n + 1):
            r = 0.018 if i in (0, n) else 0.008
            x = u + r + (v - u - 2 * r) * i / n
            o.block(p, x - r, x + r, 0.055, HEAD - 0.012, -0.175 + r, -0.175 - r, "dark")


def offices(o, group, back):
    """The ground floor under the offices, and the canopy that goes round it."""
    for q in [q for q in group.all_objects if q.type == "MESH" and re.search(r"Wing ground support|north door . return opening|southwest_room_west_wall_1|(East|South) . folded iron gate|Gate irons", q.name)]:
        to, me = back @ q.matrix_world, q.data
        v = [to @ w.co for w in me.vertices]
        x0, x1, y0 = min(w.x for w in v), max(w.x for w in v), min(w.y for w in v)
        away = to.inverted()
        if "support" in q.name and ((y0 > 14.5 and (x0 < -23 or -21 < x0 < -20)) or (x1 < -20.5 and y0 > -4.5)):
            bpy.data.objects.remove(q, do_unlink=True)          # props of the older study that would stand in the new openings
        elif "iron" in q.name:                                  # the southern leaf of the east gate lies against its jamb, further out than the file has it: print of 1936
            for w, c in zip(me.vertices, v):
                if 12.8 < c.x < 15 and -2.2 < c.y < -0.6 and c.z < 2.1:
                    w.co = away @ (c + Vector((0.54, 0.11, 0)))
                elif abs(c.x) < 2.6 and c.y < -12.5 and c.z < 2.1:      # and those of the south gate: the photograph of the 1930s from the piazza shows the eastern one
                    w.co = away @ (c + Vector((-0.17 if c.x > 0 else 0.0, -0.54, 0)))
        elif "west_wall" in q.name:                             # behind the loggia it stays; before that the wall is ours
            low = [w for w, c in zip(me.vertices, v) if c.y < -5]
            for w, c in zip(me.vertices, v):
                if c.y > -5:
                    d = min((back @ q.matrix_world @ g.co for g in low), key=lambda g: (g - c).to_2d().length + 9 * abs(g.z - c.z))
                    w.co = away @ (c + (d - c) * ((c.y + 4.60) / (c.y - d.y)))
        elif "return opening" in q.name:
            for w, c in zip(me.vertices, v):
                w.co = away @ Vector((c.x, min(c.y, BACK - 0.15), c.z))
    f, p = OFFICES, OFFICES.path
    spans = [(sorted((f.s(u, BACK) if u < 0 else f.s(WEST(u), u), f.s(w, BACK) if u < 0 else f.s(WEST(w), w))), kind) for (u, w), kind in OPENINGS]
    holes = unary_union([box(a, -0.02, b, HEAD) for (a, b), _ in spans])
    o.panel(p, box(0, LOW, p.length, TOP).difference(holes), 0.0, -THICK, "wall", "wall", "wall", "wall")
    for (a, b), kind in spans:
        irons(o, f, a, b) if kind == "gate" else glazed(o, f, a, b, kind == "door")
    jamb(o, f, 0.0, 0.80, -1)
    # At the west gate each jamb is one round pier, 72 cm wide and 42 out from the wall (the restorers' plan).
    o.panel(SPUR.path, box(0, LOW, SPUR.path.length, TOP), 0.0, -THICK, "wall", "wall", "wall", "wall")
    # Between its end and the first wall of the loggia the two outlines leave a hand's breadth.
    q, r = SPUR.path, loggia.shops()
    o.slab(Polygon([tuple(v)[:2] for v in (q.map(q.length, 0, 0), q.map(q.length, 0, -THICK), r.map(0, 0, -THICK), r.map(0, 0, 0))]), LOW, TOP, "wall")
    for g, a, b in ((f, p.length - 0.72, p.length), (SPUR, 0.0, 0.72)):
        plan = lambda d0, d1: Polygon([tuple(g.spot(s, d))[:2] for s, d in ((a, d0), (b, d0), (b, d1), (a, d1))]).buffer(0)
        o.slab(unary_union([plan(0.42, -0.60).buffer(-0.21, join_style=2).buffer(0.21, quad_segs=12), plan(0.0, -0.60)]), LOW, TOP, "wall")
    # The canopy, with the edge it has on the other sides.
    c = round_offices((asbuilt.NORTHWARD, COVER[0]), stair.WEST[0])
    line = [tuple(c.map(s, 0))[:2] for s in c.cuts(0.0, c.length)]
    o.slab(Polygon([*line, (WEST(COVER[2]) + 0.35, COVER[2]), (EDGE[0][0] + 0.40, EDGE[0][1] - 0.35), (-4.75, BACK - 0.35)]).buffer(0), stair.SOFFIT, stair.LID, "roof", "wall", "wall")
    o.block(c, 0.0, c.length, 3.355, stair.SOFFIT, 0.0, -0.334, "ivory")
    stair.lipped(o, c)


def level(o, back, z, near=0.012):
    """The outline of what a part has lying level at a height, on the plan."""
    to, me = back @ o.matrix_world, o.data
    v = [to @ q.co for q in me.vertices]
    flat = [Polygon([v[i][:2] for i in q.vertices]) for q in me.polygons if all(abs(v[i].z - z) < near for i in q.vertices)]
    return unary_union([q.buffer(0.0005) for q in flat if q.area > 1e-7]).buffer(-0.0005)


def sliced(objects, back, z):
    """What a cut at a height goes through, on the plan."""
    lines = []
    for o in objects:
        to, me = back @ o.matrix_world, o.data
        v = [to @ q.co for q in me.vertices]
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            a, cut = [v[i] for i in t.vertices], []
            for p, q in zip(a, a[1:] + a[:1]):
                if (p.z - z) * (q.z - z) < 0:
                    k = (z - p.z) / (q.z - p.z)
                    cut.append((round(p.x + k * (q.x - p.x), 4), round(p.y + k * (q.y - p.y), 4)))
            if len(cut) == 2 and cut[0] != cut[1]:
                lines.append(LineString(cut))
    return unary_union([q for q in polygonize(unary_union(lines)) if q.area > 0.02])


def stoa(group, back):
    """The loggia on the plan: its outline, the line of its open sides, its piers. The projecting plinth and steps of the file go: the old photograph from the
    west (AIAL, panel 12) and the restorers' plan both have the piers come straight down and the steps lie within the arches."""
    hull, line, piers = loggia.plan()
    near = hull.buffer(2.0)
    for o in [o for o in group.all_objects if o.type == "MESH" and re.search(r"corner plinth returns|continuous stone steps|split lights, steps", o.name)]:
        whole, to, bm, gone = "split lights" not in o.name, back @ o.matrix_world, bmesh.new(), []
        bm.from_mesh(o.data)
        seen = set()
        for first in bm.verts:
            if first in seen:
                continue
            stack, body = [first], []
            seen.add(first)
            while stack:
                v = stack.pop()
                body.append(v)
                for e in v.link_edges:
                    q = e.other_vert(v)
                    if q not in seen:
                        seen.add(q)
                        stack.append(q)
            at = [to @ v.co for v in body]
            m = sum(at, Vector()) / len(at)
            if max(q.z for q in at) < (0.20 if whole else 0.03) and near.contains(Point(m.x, m.y)):
                gone += body
        bmesh.ops.delete(bm, geom=gone, context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
    return hull, line, piers


def walk(group, back, white, name):
    """The floor, and the walk with its two steps, in the place of a floor that ran out level to the kerb. white: where the white fronts reach down to the walk."""
    part = lambda key: next(o for o in group.all_objects if o.type == "MESH" and key in o.name)
    floor, rim = part("complete_ground_plinth"), part("exterior thresholds")
    inside, round_ = level(floor, back, 0.0), level(rim, back, 0.0, 0.05)
    full = lambda q: unary_union([Polygon(g.exterior) for g in getattr(q, "geoms", [q])])
    out = full(unary_union([inside, round_]).buffer(0.05, join_style=2).buffer(-0.05, join_style=2))
    kerb = Polygon(canon.on_sheet("market", canon.line(canon.layer("streets")["lines"]["market"])))       # the foot of the lower step
    turn = 4.0
    walk_ = Polygon([(-60, STREET(-60) - OUT), asbuilt.corner(OUT), (EAST(BACK + WIDE) + OUT, BACK + WIDE), (-60, BACK + WIDE)])
    walk_ = walk_.buffer(-turn, quad_segs=24).buffer(turn, quad_segs=24)
    near = walk_.intersection(unary_union([box(-5.5, -40, 40, 0), box(-12.0, 0, 40, 40)]))
    # Round the offices the walk has the line of the canopy over it, 1.50 m from the west wall on both plans.
    c = round_offices((WIDE, OUT), -10.0)
    near = unary_union([near, Polygon([*[tuple(c.map(s, 0))[:2] for s in c.cuts(0.0, c.length)], (-19.0, COVER[2]), (-10.0, 0.0)]).buffer(0),
                        Polygon([(WEST(-1.5) - OUT, -1.5), (WEST(-4.9) - OUT, -4.9), (-19.0, -4.9), (-19.0, -1.5)])])
    # At the south-west the walk runs up to the loggia with its step, by the print with the flag and two photographs of today. The restorers' plan has it sweep in before.
    corner = box(-13.95, -40, -5.3, -12.4)
    swept = Polygon([(-5.3, -12.3), (-5.3, STREET(-5.3) - OUT), *stair.drawn(RUN), (-13.80, -12.3)])
    out = full(unary_union([out.difference(unary_union([corner, box(-40, -4.9, -19.0, 40), box(-40, 0.0, -10.0, 40)])), near, swept]))
    # The lower step goes out to the kerb. North of the east gate the road has come up to it, and it lies flush.
    west = out.buffer(STEP - 0.03, join_style=1, quad_segs=24).difference(unary_union([corner, box(-5.4, -40, 40, 40), box(-23.4, BACK, 40, 40)]))
    # The house: what lies within the faces of the walls on the three shopping sides, and all there is west of them.
    hull, line, piers = stoa(group, back)
    beside = line.buffer(1.6, join_style=2).difference(hull)
    out, west = stair.clear(out.difference(beside.difference(corner)).difference(hull)), west.difference(beside).difference(hull)
    step = unary_union([west, kerb.intersection(unary_union([box(-5.4, -40, 40, 40), corner]))]).difference(hull)
    side_ = lambda f, d=0.0: [tuple(f.spot(s, d))[:2] for s in np.linspace(0, f.path.length, 160)]
    plot = lambda d: Polygon([(-5.29, STREET(-5.29) + stair.SHOP[1]), *side_(SOUTH, d), *side_(NORTH, d), *side_(OFFICES, d), *side_(SPUR, d), (-60, EDGE[1][1]), (-60, -40), (-5.29, -40)]).buffer(0)
    house, room = plot(0.0), plot(-0.03)              # the floor stops short of the walls' faces
    shop = stair.front()
    shop = Polygon([tuple(shop.map(s, 0, -0.03))[:2] for s in shop.cuts(0.0, shop.length)] + [(-2.2, -11.0), (stair.SHOP[2] + 0.03, -11.0)]).buffer(0)
    room = room.difference(unary_union([box(stair.SHOP[2], -40, -5.2, stair.GATE[1][1]), box(-10.5, -40, stair.SHOP[2], -13.13)]).difference(shop))      # and so behind the round shop's
    sills = [Polygon([(x, y) for x, y in q]) for q in (
        [(EAST(y) + d, y) for y, d in ((GATE[0], -0.6), (GATE[0], 0.44), (GATE[1], 0.44), (GATE[1], -0.6))],
        [(-2.17, STREET(-2.17) + 0.6), (-2.17, STREET(-2.17) - 0.44), (1.95, STREET(1.95) - 0.44), (1.95, STREET(1.95) + 0.6)],
        [(-2.27, BACK - 0.6), (-2.27, BACK + 0.44), (1.72, SHOPS + 0.44), (1.72, BACK - 0.6)])]
    fronts = unary_union([f.strip(a, b, -0.155, 0.6, 0.06) for f, a, b in white])
    dry = unary_union([inside.intersection(room), *sills]).difference(fronts).buffer(-0.004).buffer(0.004)
    edge = line.buffer(loggia.PROUD + loggia.WALL + loggia.INNER - 0.02, join_style=2)
    room = hull.difference(edge).intersection(loggia.behind(loggia.shops()))
    dry = dry.difference(edge).difference(hull).union(room)
    b = Body(name + "Market • floor, walk and steps", group, 0.010)
    b.slab(dry, FOOT, 0.0, "floor")
    b.slab(hull.difference(edge).difference(room), FOOT, loggia.FLOOR - 0.012, "stone")
    # Under the house nothing is seen: the walk goes 40 cm in behind the walls, and to the sills of the gates.
    under = house.difference(unary_union(sills)).buffer(-0.45).intersection(box(-5.0, -40, 40, 40))
    def walk_at(x, y):
        k = min(1.0, house.distance(Point(x, y)) / (WIDE if y > BACK and x < 11 else OUT))
        return ground(x, y) * (1 - k) + ground(x, y, 1) * k
    lay(b, out.difference(under), walk_at, FOOT, "stone")
    lay(b, step.difference(out.buffer(-0.15)), lambda x, y: ground(x, y, 2) - 0.03 * min(1.0, out.distance(Point(x, y)) / STEP), FOOT, "stone")
    # The loggia's foot: a plinth all round under the bricks, cut down in each arch to a first tread. Where the walk comes up to it, the walk covers it.
    tread = line.buffer(loggia.TREAD, join_style=2).difference(piers.buffer(0.01, join_style=2))
    foot = hull.buffer(0.015, join_style=2).difference(hull.buffer(-1.0, join_style=2))
    b.slab(foot.difference(tread), FOOT, loggia.FOOT, "stone")
    b.slab(foot.intersection(tread), FOOT, loggia.STEP, "stone")
    made = b.make(dict(floor=floor.data.materials[0], stone=rim.data.materials[0]))
    for o in (floor, rim):
        bpy.data.objects.remove(o, do_unlink=True)
    return made


def shop(kind, f, a, b, deep, group):
    """A room behind an open bay."""
    made = shops.room(kind, b - a, deep, HEAD - 0.02, group, sill=0.45, door=None, sign=True, seed=16)
    m = (a + b) / 2
    p, n = f.path.map(m, 0.004, -THICK - 0.01), f.path.frame(m)[1]
    along = Vector((-n[1], n[0], 0))
    turn = Matrix(((along.x, -n[0], 0, p.x), (along.y, -n[1], 0, p.y), (0, 0, 1, p.z), (0, 0, 0, 1)))
    for o in made:
        o.matrix_world = turn @ o.matrix_world
        o.name = f"Shop fittings • market {kind}"
    return made


def fishmonger(f, a, b, group, ring=15.045):
    """The corner room between the front and the wall of the ring, from a to b along the front, fitted as a fish market."""
    o = Body("Shop fittings • market fish", group, 0.003)
    inner = f.strip(a, b, -THICK, -9.0, 0.10)
    room = inner.difference(Point(0, 0).buffer(ring, quad_segs=160))
    room = max(getattr(room, "geoms", [room]), key=lambda q: q.area).simplify(0.002)
    wide = Point(0, 0).buffer(ring + 0.03, quad_segs=160)
    o.slab(room, 0.004, 0.012, "floor")
    o.slab(room, HEAD + 0.08, HEAD + 0.10, "ceiling")
    # The wall round the back and the two ends: tiles to 2.00 m, which the hygiene decree of 1928 (R.D. 3298, art. 29) asked for, limewash above.
    line = list(room.exterior.coords)[:-1]
    front = f.strip(a, b, -THICK + 0.02, -THICK - 0.02)
    for p, q in zip(line, line[1:] + line[:1]):
        if LineString([p, q]).interpolate(0.5, normalized=True).within(front):
            continue
        for z0, z1, mat in ((0.012, 0.10, "border"), (0.10, 2.00, "tile"), (2.00, 2.03, "border"), (2.03, HEAD + 0.08, "plain")):
            o.face([(*q, z0), (*p, z0), (*p, z1), (*q, z1)], mat)
    # One slab follows the ring, the other stands inside the white bays, 80 cm deep as the plan writes. Each tips a little to its gutter.
    keep = room.buffer(-0.05, join_style=2)
    clear = unary_union([f.strip(max(a, u - 0.35), min(b, w + 0.35), -THICK, -1.75) for u, w in f.open])
    along = Point(0, 0).buffer(ring + 0.80, quad_segs=160).intersection(keep).difference(wide).buffer(-0.02).buffer(0.02)
    inside = f.strip(*f.counter, -THICK - 0.10, -THICK - 0.90, 0.06).intersection(keep).difference(clear)
    for top in (along, inside):
        for q in pieces(top):
            if q.area < 0.6:
                continue
            o.slab(q, 0.862, 0.905, "marble", "marble", "marble")
            o.slab(q.difference(q.buffer(-0.035, join_style=2)), 0.905, 0.925, "marble")
            # Piers of brick under tiles, one every metre and a half or so.
            axis = LineString([c for c in q.buffer(-0.36, join_style=2).exterior.coords]) if not q.buffer(-0.36, join_style=2).is_empty and q.buffer(-0.36, join_style=2).geom_type == "Polygon" else q.exterior
            for i in range(max(2, int(axis.length / 2 / 1.5))):
                c = axis.interpolate((i + 0.5) / max(2, int(axis.length / 2 / 1.5)) * axis.length / 2)
                r = hypot(c.x, c.y)
                u, w = np.array((c.x, c.y)) / r, np.array((-c.y, c.x)) / r
                foot = Polygon([tuple(np.array((c.x, c.y)) + u * i1 * 0.30 + w * j1 * 0.12) for i1, j1 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).intersection(q.buffer(-0.03))
                if foot.area > 0.05:
                    o.slab(foot, 0.012, 0.862, "tile")
    # Two round gullies in the floor, and a brass tap on the wall of the ring above each (inferred).
    for q in (0.34, 0.68):
        c = f.spot(a + (b - a) * q, -1.0)
        t = atan2(c.y, c.x)
        c = Point((ring + 1.30) * cos(t), (ring + 1.30) * sin(t))
        if not room.buffer(-0.20).contains(c):
            continue
        o.slab(c.buffer(0.11), 0.012, 0.0145, "iron")
        for j in range(-3, 4):
            wide = (0.092 ** 2 - (j * 0.026) ** 2) ** 0.5
            o.slab(box(c.x - wide, c.y + j * 0.026 - 0.006, c.x + wide, c.y + j * 0.026 + 0.006), 0.0145, 0.0150, "dark")
        out = Vector((cos(t), sin(t), 0))
        foot = out * (ring + 0.028) + Vector((0, 0, 1.22))
        o.tube([foot, foot + out * 0.10], 0.011, "brass", 12)
        o.tube([foot + out * 0.09 + Vector((0, 0, 0.045)), foot + out * 0.09, foot + out * 0.115 + Vector((0, 0, -0.045))], 0.010, "brass", 12)
        side_ = Vector((-out.y, out.x, 0)) * 0.032
        o.tube([foot + out * 0.09 + Vector((0, 0, 0.05)) - side_, foot + out * 0.09 + Vector((0, 0, 0.05)) + side_], 0.006, "brass", 10)
    mats = shops.paints()
    made = o.make(dict(floor=M.tiles("Market fish floor", "b9b2a2", "a9a294", 0.20, rough=0.45, plain=True), border=mats["border"], tile=mats["tile"], plain=mats["wall"], ceiling=mats["ceiling"], marble=mats["marble"], iron=mats["iron"], dark=M.paint("Market gully", "0b0a09", 0.8),
                       brass=M.paint("Market brass", "a07f3c", 0.32, 1.0)))
    return [made]


def tower(objects, back, o):
    """One long window in the east wall, 3.35 m by 1.10 m, its sill 9.78 m up. The narrow one above it stays."""
    core = next(q for q in objects if re.search(r"East • court\s+/\s+shaft core", q.name))
    frames = next(q for q in objects if re.search(r"East • court\s+/\s+frames, fanlights", q.name))
    A, B = Vector((-13.54, -10.637, 0)), Vector((-14.503, -1.824, 0))       # the wall's foot, south to north
    u = (B - A).normalized()
    n = Vector((u.y, -u.x, 0))
    for q in (core, frames):
        to = back @ q.matrix_world
        bm = bmesh.new()
        bm.from_mesh(q.data)
        if q is core:
            gone = []
            for g in bm.faces:
                P = [to @ v.co for v in g.verts]
                on, high = [abs((v - A).dot(n)) < 0.02 for v in P], [v.z for v in P]
                off = [(v - A).dot(u) for v in P]
                if all(on) or (min(high) > 9.5 and max(high) < 10.95 and min(off) > 2.6 and max(off) < 6.3) or (max(high) < 7.3 and min(off) > 2.8 and max(off) < 4.1):
                    gone.append(g)
            bmesh.ops.delete(bm, geom=gone, context="FACES")
        else:
            gone = [v for v in bm.verts if (9.5 < (to @ v.co).z < 10.95 or (to @ v.co).z < 7.5) and 2.6 < (to @ v.co - A).dot(u) < 6.3 and abs((to @ v.co - A).dot(n)) < 0.9]
            bmesh.ops.delete(bm, geom=gone, context="VERTS")
        bm.to_mesh(q.data)
        bm.free()
    p = Path.poly([tuple(A)[:2], tuple(B)[:2]])
    s = lambda y: (y - A.y) / u.y
    a, b, z0, z1 = 2.84, 6.20, 9.72, 10.85                          # all three prints, within 5 cm of each other
    hole = box(a, z0, b, z1)
    # The skin alone is laid afresh, one sheet, because the sides of the other openings are still there behind it. Under the gallery's roof the wall is stair.py's.
    for q in pieces(box(0, 7.60, p.length, 17.6).difference(unary_union([hole, box(-1, 12.87, s(-8.44), 15.31), box(s(-4.835), 13.94, s(-4.525), 14.92)]))):
        for tri in triangles(q):
            o.face([p.map(x, z, 0) for x, z in tri], "tower")
    o.panel(p, hole.buffer(0.02, join_style=2).difference(hole), -0.001, -0.34, "tower", "tower", "tower", "tower")
    o.block(p, a - 0.05, b + 0.05, z0 - 0.055, z0, 0.045, -0.12, "tower")
    f = 0.05
    mid = (a + b) / 2
    # The southern leaf is shut and its glass pale; the northern one is folded back inside, and the room behind it is dark. So in all the prints.
    for z in np.linspace(z0, z1, 4):
        w = f if z in (z0, z1) else 0.022
        z = min(max(z, z0 + w / 2), z1 - w / 2)
        o.block(p, a, b if w == f else mid, z - w / 2, z + w / 2, -0.14, -0.185, "steel")
    for q in [*np.linspace(a, mid, 5), b]:
        w = f if q in (a, mid, b) else 0.022
        q = min(max(q, a + w / 2), b - w / 2)
        o.block(p, q - w / 2, q + w / 2, z0, z1, -0.138, -0.187, "steel")
    o.block(p, a, mid, z0, z1, -0.160, -0.165, "frost")
    o.block(p, mid, b, z0, z1, -0.330, -0.335, "night")


def edge(objects, back, pale, low=3.772):
    """Leave the canopy's edge dark only along its top, as a fine line, and white below it."""
    for q in objects:
        if not re.search(r"outer canopy • retained perimeter|oxide fasc|lintel and display fronts", q.name):
            continue
        dark = [i for i, m in enumerate(q.data.materials) if m and re.search(r"[Oo]xblood", m.name)]
        if not dark:
            continue
        to = back @ q.matrix_world
        away = to.inverted()
        bm = bmesh.new()
        bm.from_mesh(q.data)
        there = lambda g: g.material_index in dark and min((to @ v.co).z for v in g.verts) > 3.45
        faces = [g for g in bm.faces if there(g)]
        bmesh.ops.bisect_plane(bm, geom=faces + list({e for g in faces for e in g.edges}) + list({v for g in faces for v in g.verts}), dist=1e-5,
                               plane_co=away @ Vector((0, 0, low)), plane_no=(away.to_3x3() @ Vector((0, 0, 1))).normalized())
        q.data.materials.append(pale)
        for g in bm.faces:
            if there(g) and (to @ g.calc_center_median()).z < low:
                g.material_index = len(q.data.materials) - 1
        bm.to_mesh(q.data)
        bm.free()


def build(group, place, mats, name="16 • "):
    """Bring the market to the size it was built, and put the fronts of the 1930s in the place of today's. place: from the market's plan to the world."""
    objects, back = [q for q in group.all_objects if q.type == "MESH"], place.inverted()
    t = Body(name + "Tower • long east window", group, 0.004)
    tower(objects, back, t)
    edge(objects, back, mats["edge"])
    gone = [q for q in objects if OLD.search(q.name)]
    count = len(gone)
    # The storey under the roof is white to the edge like the wall below it.
    for q in objects:
        if re.search(r"Recessed storey|North crown", q.name):
            for i, m in enumerate(q.data.materials):
                if m and "ivory" in m.name.lower():
                    q.data.materials[i] = mats["tower"]
    for q in gone:
        bpy.data.objects.remove(q, do_unlink=True)
    window = t.make(mats)
    window.matrix_world = place @ window.matrix_world
    bpy.context.view_layer.update()
    asbuilt.correct(group, place)
    asbuilt.bend(group, place)
    light(window.data)                      # the points have moved since it was made
    asbuilt.eaves(group, place, mats, name)
    asbuilt.wing(group, place, mats, name)
    asbuilt.staff(group, place, mats, name)
    asbuilt.openings(group, place, mats, name)
    asbuilt.outlets(group, place, mats, name)
    asbuilt.balcony(group, place, mats, name)
    loggia.build(group, place, sliced)
    stair.build(group, place, mats, level, name)

    b = Body(name + "East side of the 1930s", group, 0.006)
    col = lambda f, x, y: (f.s(x, y) - ROUND, f.s(x, y) + ROUND, "round")
    east, street = lambda y: (EAST(y), y), lambda x: (x, STREET(x))
    n, s = NORTH, SOUTH
    a = [col(n, *east(10.08)), col(n, *east(12.87)), col(n, 10.97, SHOPS), col(n, 8.27, SHOPS)]
    w0, w1 = n.s(*east(7.47)), n.s(5.85, SHOPS)
    n.fork = a[0][1] + 1.03
    door = n.s(9.62, SHOPS)             # one leaf shut and the rest of the bay dark in the print of 1936, where today's photograph has a door
    side(b, n, w0, w1, a, [(w0 + ROUND, a[0][0], "white", None), (a[0][1], a[1][0], "white", (a[0][1], n.fork)), (a[1][1], a[2][0], "white", None),
                           (a[2][1], a[3][0], "white", (door, a[3][0])), (a[3][1], w1 - ROUND, "white", None)], (0.86, 0.80))
    c = [(s.s(*street(6.90)), s.s(*street(7.69)), "broad"), col(s, *street(10.78)), col(s, *street(13.65)), col(s, *east(-13.29)), col(s, *east(-10.35))]
    e0, e1 = s.s(*street(5.15)), s.s(*east(-7.07))
    side(b, s, e0, e1, c, [(e0, c[0][0], "open", None), (c[0][1], c[1][0], "open", None), (c[1][1], c[2][0], "white", None), (c[2][1], c[3][0], "white", None),
                           (c[3][1], c[4][0], "white", None), (c[4][1], e1 - ROUND, "open", None)], (0.72, 0.76), plain=True, out=((0.36, 0.20), (0.43, 0.25)))
    s.open, s.counter = [(c[0][1], c[1][0]), (c[4][1], e1 - ROUND)], (c[1][0], c[4][1])
    # A door in the narrow bay by the south gate, and the far jambs of the north and south gates, so that each gate is a pair.
    b.block(s.path, e0, c[0][0], 0.02, BOARD, LINE - 0.02, LINE - 0.06, "wood")
    b.block(s.path, e0, c[0][0], BOARD, BOARD + 0.07, LINE + 0.02, LINE - 0.08, "wood")
    # A dark post stands back from the face of the broad pier, on its eastern side, in both prints from the south-east.
    b.block(s.path, c[0][1], c[0][1] + 0.09, 0.0, HEAD, -0.13, -0.30, "wood")
    # Its wall stands on the line of the shops beyond the gate, and its jamb is the other's mirror: the restorers' measured plan. The near edge of the jamb lies on three prints of the 1930s.
    f = Front(Path.poly([(-5.29, STREET(-5.29) + stair.SHOP[1]), (-2.17, STREET(-2.17) + stair.SHOP[1])]))
    jamb(b, f, f.path.length - 0.81, f.path.length, 1, 0.37, 0.20)
    offices(b, group, back)
    b.block(s.path, e0, c[0][0], LOW, 0.02, LINE - 0.02, LINE - 0.06, "wood")
    white = [(n, w0, a[0][0]), (n, n.fork, a[1][0]), (n, a[1][1], a[2][0]), (n, a[2][1], door), (n, a[3][1], w1), (s, c[1][1], c[2][0]), (s, c[2][1], c[3][0]), (s, c[3][1], c[4][0])]
    made = [b.make(dict(mats, ivory=bpy.data.materials["Wall ivory"])), walk(group, back, white, name)]
    made += shop("frutta", n, a[0][1] - 0.30, a[1][0] + 0.25, 2.45, group)
    made += fishmonger(s, c[0][0] + 0.02, e1 + 0.20, group)
    for q in made:
        q.matrix_world = place @ q.matrix_world
    print("MARKET FRONTS", count, "pieces of today out,", len(made) + 1, "of the 1930s in", flush=True)
    return made


def looks(found=None):
    """The materials, given those of the market where they exist."""
    get = lambda name, make: (found or {}).get(name) or make()
    return dict(wall=get("Honey", lambda: M.plaster("Wall honey", "ebddbd")), tower=get("Stucco", lambda: M.plaster("Wall stucco", "e9e0cd")), edge=M.plaster("Market canopy edge", "ece5d5", rough=0.85, dust=0.15), board=M.paint("Market boards", "ece7da", 0.55),
                column=get("Oxblood", lambda: M.paint("Market oxblood", "6a2a22", 0.42)), dark=get("Dark", lambda: M.paint("Market dark metal", "24201e", 0.42)),
                steel=M.paint("Market window steel", "3a3430", 0.45), rail=get("Steel", lambda: M.paint("Market steel", "8a9092", 0.35, 1.0)), wood=get("Timber", lambda: M.paint("Market timber", "57301f", 0.36)), frost=M.paint("Market pale glass", "c9ccc4", 0.18), night=M.paint("Market open window", "0c0b0a", 0.9), roof=get("Roof membrane", lambda: M.plaster("Market roof", "a99f92", rough=0.95)), pane=get("Pane", lambda: M.paint("Market pane", "33352f", 0.03)))
