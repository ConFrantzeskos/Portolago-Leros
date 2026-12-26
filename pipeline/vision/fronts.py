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
from shapely.ops import unary_union

import asbuilt
import materials as M
import shops
from kit import Body, Path, pieces, triangles

OLD = re.compile(r"(east_frontage_north|east_frontage_south|northeast_frontage|southeast_frontage)(_shopfront_(pier|head)| • )|southwest_frontage_shopfront_pier_2|northwest_frontage_shopfront_pier_6")
HEAD, TOP, BOARD = 2.88, 3.225, 2.12   # of the openings, of the wall under the canopy, of the white fronts
THICK, ROUND = 0.42, 0.22
LINE = -ROUND - 0.005                  # the middle of the columns, back from the face of the wall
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


# Places are written as they were read off the survey, which was laid over the older drawing, and drawn out here with the rest.
NORTH = Front(round_corner(k(14.07, 1.45), k(12.83, 14.20), k(1.70, 14.20), 2.6 * K))
SOUTH = Front(round_corner(k(1.80, -14.87), k(15.64, -15.94), k(14.34, -1.62), 2.4 * K))


def boards(o, f, a, b, way=None):
    """A white front between two columns, dark above. way: a stretch left open. The leaves are Codex's, set on the middle line of the columns."""
    p, d = f.path, LINE + 0.075
    o.block(p, a, b, BOARD, HEAD, d - 0.194, d - 0.204, "pane")
    o.block(p, a, b, BOARD - 0.052, BOARD, d - 0.128, d - 0.205, "board")
    for u, w in [(a, b)] if not way else [q for q in ((a, way[0]), (way[1], b)) if q[1] - q[0] > 0.05]:
        n = ceil((w - u) / 0.80)
        o.block(p, u, w, 0.0, 0.042, d - 0.126, d - 0.201, "board")
        for i in range(n):
            x0, x1 = u + (w - u) * i / n, u + (w - u) * (i + 1) / n
            o.block(p, x0 + 0.0015, x1 - 0.0015, 0.042, BOARD - 0.052, d - 0.149, d - 0.178, "board", 1.25)      # on the corner each leaf is bent to the curve
            if i:
                o.block(p, x0 - 0.014, x0 + 0.014, 0.042, BOARD - 0.052, d - 0.178, d - 0.193, "board")


def jamb(o, f, s0, s1, corner):
    """The end of the wall at a gate: two steps out from it with a groove between, the outer one by the passage. corner: +1 if the passage lies at s1."""
    at = (lambda s: s1 - s) if corner > 0 else (lambda s: s0 + s)          # from the passage inwards
    wide = s1 - s0
    plan = lambda a, b, d0, d1: Polygon([tuple(f.spot(at(s), d))[:2] for s, d in ((a, d0), (b, d0), (b, d1), (a, d1))]).buffer(0)
    soft = lambda q, r: q.buffer(-r, join_style=2).buffer(r, quad_segs=10)
    m = wide * 0.52
    near = unary_union([soft(plan(0, m - 0.013, 0.42, -0.60), 0.17), plan(0, m - 0.013, 0.0, -0.60), plan(m * 0.6, m - 0.013, 0.36, -0.60)])
    far = unary_union([soft(plan(m + 0.013, wide, 0.27, -0.60), 0.14), plan(m + 0.013, wide, 0.0, -0.60), plan(m + 0.013, m + 0.12, 0.27, -0.60)])
    for q in (near, far, plan(m - 0.014, m + 0.014, 0.225, -0.60)):
        o.slab(q, -0.02, TOP, "wall")


def side(o, f, wall0, wall1, stops, bays, wide=0.86):
    """wall0, wall1: where the plain wall ends at either end. stops: (from, to, round or broad). bays: (from, to, white or open, way)."""
    p, L = f.path, f.path.length
    o.panel(p, box(0, -0.02, L, TOP).difference(box(wall0, -1, wall1, HEAD)), 0.0, -THICK, "wall", "wall", "wall", "wall")
    ends = [(w - ROUND, w + ROUND, "round") for w in (wall0, wall1)]
    for a, b, kind in [*ends, *stops]:
        if kind == "round":
            c = p.map((a + b) / 2, 0, LINE)
            o.tube([(c.x, c.y, -0.02), (c.x, c.y, HEAD + 0.004)], ROUND, "column", 40)
        else:
            o.block(p, a, b, -0.02, HEAD + 0.004, -0.004, -THICK + 0.004, "wall")
    for a, b, kind, way in bays:
        boards(o, f, a, b, way if kind == "white" else (a, b)) if kind != "door" else None
    jamb(o, f, 0.0, wide, -1)
    jamb(o, f, L - wide, L, 1)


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
                if all(on) or (min(high) > 9.5 and max(high) < 10.95 and min(off) > 2.6 and max(off) < 6.3):
                    gone.append(g)
            bmesh.ops.delete(bm, geom=gone, context="FACES")
        else:
            gone = [v for v in bm.verts if 9.5 < (to @ v.co).z < 10.95 and 2.6 < (to @ v.co - A).dot(u) < 6.3 and abs((to @ v.co - A).dot(n)) < 0.9]
            bmesh.ops.delete(bm, geom=gone, context="VERTS")
        bm.to_mesh(q.data)
        bm.free()
    p = Path.poly([tuple(A)[:2], tuple(B)[:2]])
    s = lambda y: (y - A.y) / u.y
    a, b, z0, z1 = 2.92, 6.27, 9.78, 10.88                          # both prints, within 10 cm of each other
    hole = box(a, z0, b, z1)
    # The skin alone is laid afresh, one sheet, because the sides of the other openings are still there behind it.
    for q in pieces(box(0, 5.07, p.length, 17.6).difference(unary_union([hole, box(-1, 12.87, s(-8.44), 15.31), box(s(-7.73), 5.0, s(-6.79), 7.23), box(s(-4.80), 13.93, s(-4.50), 14.93)]))):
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


def edge(objects, back, pale, low=3.812):
    """Leave the canopy's edge dark only along its top, as a fine line, and white below it."""
    for q in objects:
        if not re.search(r"outer canopy • retained perimeter|oxide fascia|lintel and display fronts", q.name):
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
                if m and "Ivory" in m.name:
                    q.data.materials[i] = mats["tower"]
    for q in gone:
        bpy.data.objects.remove(q, do_unlink=True)
    window = t.make(mats)
    window.matrix_world = place @ window.matrix_world
    bpy.context.view_layer.update()
    asbuilt.correct(group, place)
    asbuilt.bend(group, place)
    asbuilt.eaves(group, place, mats, name)
    asbuilt.wing(group, place, mats, name)

    b = Body(name + "East side of the 1930s", group, 0.006)
    col = lambda f, x, y: (f.s(*k(x, y)) - ROUND, f.s(*k(x, y)) + ROUND, "round")
    n, s = NORTH, SOUTH
    a = [col(n, 13.3, 9.25), col(n, 13.0, 11.88), col(n, 10.50, 14.2), col(n, 8.00, 14.2)]
    w0, w1 = n.s(*k(13.5, 6.90)), n.s(*k(5.20, 14.2))
    n.fork = a[0][1] + 1.03
    side(b, n, w0, w1, a, [(w0 + ROUND, a[0][0], "white", None), (a[0][1], a[1][0], "white", (a[0][1], n.fork)), (a[1][1], a[2][0], "white", None),
                           (a[2][1], a[3][0], "white", None), (a[3][1], w1 - ROUND, "white", None)])
    c = [(s.s(*k(6.45, -15.3)), s.s(*k(6.92, -15.3)), "broad"), col(s, 10.10, -15.5), col(s, 12.90, -15.7), col(s, 15.4, -13.20), col(s, 15.1, -10.45)]
    e0, e1 = s.s(*k(4.75, -15.1)), s.s(*k(14.9, -7.50))
    side(b, s, e0, e1, c, [(e0 + ROUND, c[0][0], "open", None), (c[0][1], c[1][0], "open", None), (c[1][1], c[2][0], "white", None), (c[2][1], c[3][0], "white", None),
                           (c[3][1], c[4][0], "white", None), (c[4][1], e1 - ROUND, "open", None)])
    s.open, s.counter = [(c[0][1], c[1][0]), (c[4][1], e1 - ROUND)], (c[1][0], c[4][1])
    # A door in the narrow bay by the south gate, and the far jambs of the north and south gates, so that each gate is a pair.
    b.block(s.path, e0 + ROUND, c[0][0], 0.02, BOARD, LINE - 0.02, LINE - 0.06, "wood")
    b.block(s.path, e0 + ROUND, c[0][0], BOARD, BOARD + 0.07, LINE + 0.02, LINE - 0.08, "wood")
    # A dark post stands back from the face of the broad pier, on its eastern side, in both prints from the south-east.
    b.block(s.path, c[0][1], c[0][1] + 0.09, 0.0, HEAD, -0.13, -0.30, "wood")
    for f in (Front(Path.poly([k(-2.15, 14.24), k(-5.0, 14.27)])), Front(Path.poly([k(-5.0, -14.50), k(-2.05, -14.47)]))):
        jamb(b, f, *((0.0, 0.86, -1) if f.spot(0).y > 0 else (f.path.length - 0.86, f.path.length, 1)))
    made = [b.make(mats)]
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
                steel=M.paint("Market window steel", "3a3430", 0.45), wood=get("Timber", lambda: M.paint("Market timber", "57301f", 0.36)), frost=M.paint("Market pale glass", "c9ccc4", 0.18), night=M.paint("Market open window", "0c0b0a", 0.9), roof=get("Roof membrane", lambda: M.plaster("Market roof", "a99f92", rough=0.95)), pane=get("Pane", lambda: M.paint("Market pane", "33352f", 0.03)))
