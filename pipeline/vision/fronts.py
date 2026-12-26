"""The market's east side as it was in the 1930s: its shopfronts, its gate jambs, and the long window in the tower.

The market's own file was drawn from what stands today. Two photographs show the same side when it was new: one of 1936 from the north-east, and one in
Bernabiti and Pellicciari 2014, p. 108, from the south-east. Both cameras were solved on the tower, the four rings of the roof and the gate, plan and heights
together. Read off the two pictures separately, the front comes out the same to the left and to the right of the gate, within some 20 cm:

  - the wall by the gate is plain for five and a half metres, where today there are two or three small bays;
  - then come an open bay, a column, a bay, a column, one long bay round the corner, a column, a bay, and a broad pier;
  - the columns are round, dark and without a capital; the bays stand 3.2 m high under a plain head;
  - most bays are closed to 2.4 m with a white front, dark above; one on each side stands open;
  - half a column closes the row where the plain wall begins;
  - the edge of the canopy is white with one fine dark line along it, not red;
  - each gate has a jamb of two flat bands with a groove between, and turns into the passage with a rounded corner;
  - the tower has one long low window to the east, three panes high, where the file has two small ones.

The architects' plan of today (KAAF) has the columns on the south-east corner and the broad pier in the same places. The north end of the north side and the south
end of the south side are seen at a narrow angle, and may be a metre out. What closed the bays is not known: here it is boards painted white.
What the open shops sold, and the timber front beside the south gate, are inferred."""

import re
from math import atan2, degrees, tan

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import materials as M
import shops
from kit import Body, Path, pieces, triangles

OLD = re.compile(r"(east_frontage_north|east_frontage_south|northeast_frontage|southeast_frontage)(_shopfront_(pier|head)| • )|southwest_frontage_shopfront_pier_2|northwest_frontage_shopfront_pier_6")
HEAD, TOP, BOARD = 3.24, 3.575, 2.42   # of the openings, of the wall under the canopy, of the white fronts
THICK, ROUND = 0.30, 0.20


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


NORTH = Front(round_corner((14.67, 1.50), (13.455, 14.655), (1.70, 14.655), 2.7))
SOUTH = Front(round_corner((1.70, -14.885), (15.92, -15.955), (14.905, -1.60), 2.6))


def boards(o, f, a, b, way=None):
    """A white front between two columns, with dark lights over it. way: a stretch left open."""
    p = f.path
    gaps = [(a, b)] if not way else [q for q in ((a, way[0]), (way[1], b)) if q[1] - q[0] > 0.1]
    for u, w in gaps:
        n = max(1, round((w - u) / 0.98))
        for k in range(n):
            s0, s1 = u + (w - u) * k / n + 0.0025, u + (w - u) * (k + 1) / n - 0.0025
            o.block(p, s0, s1, 0.045, BOARD - 0.055, -0.115, -0.150, "board")
        o.block(p, u, w, 0.0, 0.045, -0.100, -0.158, "board")
        o.block(p, u, w, BOARD - 0.055, BOARD, -0.092, -0.158, "board")
        o.block(p, u, w, 0.045, BOARD - 0.055, -0.150, -0.156, "dark")      # behind the joints
    if way:
        o.block(p, *way, BOARD - 0.055, BOARD, -0.092, -0.158, "board")
    o.block(p, a, b, BOARD, HEAD, -0.235, -0.243, "pane")
    o.block(p, a, b, BOARD + 0.39, BOARD + 0.415, -0.165, -0.190, "dark")
    n = max(2, round((b - a) / 0.135))
    for k in range(1, n):
        s = a + (b - a) * k / n
        o.tube([p.map(s, BOARD, -0.178), p.map(s, HEAD, -0.178)], 0.007, "dark", 6)


def timber_front(o, f, a, b):
    """Glazed doors and lights in dark wood, with a row of lights above."""
    p, n = f.path, max(2, round((b - a) / 0.82))
    for k in range(n + 1):
        s = a + (b - a) * k / n
        o.block(p, max(a, s - 0.045), min(b, s + 0.045), 0.0, HEAD, -0.12, -0.19, "wood")
    for z0, z1 in ((0.0, 0.10), (0.62, 0.70), (BOARD - 0.04, BOARD + 0.04), (HEAD - 0.07, HEAD)):
        o.block(p, a, b, z0, z1, -0.125, -0.185, "wood")
    o.block(p, a, b, 0.10, 0.62, -0.145, -0.170, "wood")
    o.block(p, a, b, 0.70, HEAD - 0.07, -0.155, -0.161, "pane")


def jamb(o, f, s0, s1, corner):
    """Two flat bands with a groove between them; the one by the passage turns the corner in a curve. corner: +1 if the passage lies at s1, -1 if at s0."""
    m = (s0 + s1) / 2
    plan = lambda a, b, d0, d1: Polygon([tuple(f.spot(s, d))[:2] for s, d in ((a, d0), (b, d0), (b, d1), (a, d1))])
    bands = [plan(s0, m - 0.012, 0.055, -0.60), plan(m + 0.012, s1, 0.055, -0.60)]
    k = 1 if corner > 0 else 0
    r = 0.14
    bands[k] = bands[k].buffer(-r, join_style=2).buffer(r, quad_segs=8)
    # Only the corner by the passage is round: square the other side and the back.
    bands[k] = unary_union([bands[k], plan(m + 0.012, s1 - r, 0.055, -0.60) if k else plan(s0 + r, m - 0.012, 0.055, -0.60)])
    bands.append(plan(m - 0.012, m + 0.012, 0.028, -0.60))
    for q in bands:
        o.slab(q, -0.02, TOP, "wall")


def side(o, f, wall0, wall1, stops, bays, gate0, gate1):
    """wall0, wall1: where the plain wall ends at either end. stops: (from, to, round or broad). bays: (from, to, kind, way)."""
    p, L = f.path, f.path.length
    o.panel(p, box(0, -0.02, L, TOP).difference(box(wall0, -1, wall1, HEAD)), 0.0, -THICK, "wall", "wall", "wall", "wall")
    for a, b, kind in [(wall0, wall0 + 0.24, "broad"), *stops, (wall1 - 0.24, wall1, "broad")]:
        if kind == "round":
            c = p.map((a + b) / 2, 0, -ROUND - 0.005)
            o.tube([(c.x, c.y, -0.02), (c.x, c.y, HEAD + 0.004)], ROUND, "column", 40)
        else:
            o.block(p, a, b, -0.02, HEAD + 0.004, -0.004, -0.30, "column")
    for a, b, kind, way in bays:
        (timber_front(o, f, a, b) if kind == "wood" else boards(o, f, a, b, way) if kind == "white" else boards(o, f, a, b, (a, b)))
    jamb(o, f, 0.0, 0.72, -1)
    jamb(o, f, L - 0.72, L, 1)
    for s, lie in ((0.0, gate0), (L, gate1)):       # from the gate in the ring to the front
        o.slab(lie, -0.02, TOP, "wall")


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


def tower(objects, back, o):
    """One long window in the east wall, 3.5 m by 1.3 m, its sill 9.93 m up. Both photographs give it within 10 cm, and the narrow one above it stays."""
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
    a, b, z0, z1 = s(-7.95), s(-4.45), 9.93, 11.23
    hole = box(a, z0, b, z1)
    # The skin alone is laid afresh, one sheet, because the sides of the other openings are still there behind it.
    for q in pieces(box(0, 5.07, p.length, 17.6).difference(unary_union([hole, box(-1, 12.87, s(-8.44), 15.31), box(s(-7.73), 5.0, s(-6.79), 7.23), box(s(-4.80), 13.93, s(-4.50), 14.93)]))):
        for tri in triangles(q):
            o.face([p.map(x, z, 0) for x, z in tri], "tower")
    o.panel(p, hole.buffer(0.02, join_style=2).difference(hole), -0.001, -0.34, "tower", "tower", "tower", "tower")
    o.block(p, a - 0.05, b + 0.05, z0 - 0.055, z0, 0.045, -0.12, "tower")
    f = 0.05
    for z in np.linspace(z0, z1, 4):
        w = f if z in (z0, z1) else 0.022
        z = min(max(z, z0 + w / 2), z1 - w / 2)
        o.block(p, a, b, z - w / 2, z + w / 2, -0.14, -0.185, "steel")
    for k, q in enumerate(np.linspace(a, b, 9)):
        w = f if k % 4 == 0 else 0.022
        q = min(max(q, a + w / 2), b - w / 2)
        o.block(p, q - w / 2, q + w / 2, z0, z1, -0.138, -0.187, "steel")
    o.block(p, a, b, z0, z1, -0.160, -0.165, "pane")


def edge(objects, back, pale, low=3.812):
    """Leave the canopy's edge dark only along its top, as a fine line, and white below it."""
    for q in objects:
        if not re.search(r"outer canopy • retained perimeter|oxide fascia|lintel and display fronts", q.name):
            continue
        dark = [k for k, m in enumerate(q.data.materials) if m and re.search(r"[Oo]xblood", m.name)]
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
    """Put the fronts of the 1930s in the place of today's. place: from the market's plan to the world."""
    objects, back = [q for q in group.all_objects if q.type == "MESH"], place.inverted()
    b = Body(name + "East side of the 1930s", group, 0.006)
    t = Body(name + "Tower • long east window", group, 0.004)
    tower(objects, back, t)
    edge(objects, back, mats["edge"])
    gone = [q for q in objects if OLD.search(q.name)]
    n, s = NORTH, SOUTH
    # Columns by their middles: along the east as measured, round the corner by both pictures and the plan.
    col = lambda f, x, y: (f.s(x, y) - ROUND, f.s(x, y) + ROUND, "round")
    a = [col(n, 14.0, 9.43), col(n, 13.7, 12.05), col(n, 10.75, 14.6), (n.s(7.35, 14.6), n.s(6.55, 14.6), "broad")]
    w0, w1 = n.s(14.2, 6.95), n.s(4.20, 14.6)
    fork = a[0][1] + 1.02
    side(b, n, w0, w1, a, [(w0 + 0.24, a[0][0], "white", None), (a[0][1], a[1][0], "white", (a[0][1], fork)), (a[1][1], a[2][0], "white", None), (a[2][1], a[3][0], "white", None),
                           (a[3][1], w1 - 0.24, "white", None)], box(13.90, 1.53, 14.50, 1.92), box(1.53, 13.80, 1.92, 14.50))
    c = [(s.s(6.50, -15.3), s.s(7.30, -15.3), "broad"), col(s, 10.45, -15.5), col(s, 15.6, -13.62), col(s, 15.5, -10.72)]
    e0, e1 = 0.72, s.s(15.4, -7.46)
    side(b, s, e0, e1, c, [(e0 + 0.24, c[0][0], "wood", None), (c[0][1], c[1][0], "white", None), (c[1][1], c[2][0], "white", None), (c[2][1], c[3][0], "white", None),
                           (c[3][1], e1 - 0.24, "open", None)], box(1.53, -14.65, 1.92, -13.80), box(13.90, -1.92, 14.72, -1.53))
    # The far jambs of the north and south gates, so that each gate is a pair.
    for f in (Front(Path.poly([(-1.70, 14.655), (-4.6, 14.62)])), Front(Path.poly([(-4.6, -14.62), (-1.70, -14.80)]))):
        jamb(b, f, *((0.0, 0.72, -1) if f.spot(0).y > 0 else (f.path.length - 0.72, f.path.length, 1)))
    made = [b.make(mats), t.make(mats)]
    made += shop("frutta", n, a[0][1] - 0.30, a[1][0] + 0.25, 2.45, group)
    made += shop("salsamenteria", s, c[3][1] - 0.30, e1 + 0.25, 2.55, group)
    for q in made:
        q.matrix_world = place @ q.matrix_world
    for q in gone:
        bpy.data.objects.remove(q, do_unlink=True)
    print("MARKET FRONTS", len(gone), "pieces of today out,", len(made), "of the 1930s in", flush=True)
    return made


def looks(found=None):
    """The materials, given those of the market where they exist."""
    get = lambda name, make: (found or {}).get(name) or make()
    return dict(wall=get("Honey", lambda: M.plaster("Wall honey", "ebddbd")), tower=get("Stucco", lambda: M.plaster("Wall stucco", "e9e0cd")), edge=M.plaster("Market canopy edge", "ece5d5", rough=0.85, dust=0.15), board=M.paint("Market boards", "ece7da", 0.55),
                column=get("Oxblood", lambda: M.paint("Market oxblood", "6a2a22", 0.42)), dark=get("Dark", lambda: M.paint("Market dark metal", "24201e", 0.42)),
                steel=M.paint("Market window steel", "3a3430", 0.45), wood=get("Timber", lambda: M.paint("Market timber", "57301f", 0.36)), pane=get("Pane", lambda: M.paint("Market pane", "33352f", 0.03)))
