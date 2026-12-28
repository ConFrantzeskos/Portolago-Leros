"""The arcade under the Mercato's tower, brick by brick.

Until 28 December 2026 it was the arcade of the restorers' drawings, laid over the survey by the tower alone: the arches 2.23 m wide and 3.23 to 3.30 m apart. The
aerial of 1940 showed them too wide and too far apart, and Codex caught it. Its size and place now come from everything we have, solved together:

  - two photographs of today from close below and one from the piazza (iefimerida.gr, the-leros-way.com, private), and two from the air (Travel.gr);
  - the print of the 1930s from the piazza (AIAL, exhibition panel 12), taken before the dials were hung, on 17 marks to 1.6 pixels;
  - the aerial of 1940 and the print with the flag, on cameras in which the loggia had no part;
  - the restorers' plan and the plan of July 1934, which writes 10.00 m by 10.00 m, for where the arches stand along each wall and for the wall's angles.

Left out one at a time, no picture moves the two eastern corners by more than 5 cm or the corner to the square by more than 12. Two pictures had no part in it and were laid
over the finished walls: the postcard of the west front (posted in February 1940) and the restorers' own air photograph from the south-west. Both lie on them.
A photograph of today, close up on the three arches of one side, gives the masonry against the 2.63 m between two arches, to a centimetre: openings 1.73 m, a brick
band 28 cm wide that stands 10 cm in front of the plaster, 72 cm deep in all (two bricks and a half), courses of 61 mm, 61 bricks round each head, and a row of
bricks on end round every foot. The foot is read on three photographs of today, on the print with the flag and on one of the 1930s from the piazza (AIAL, panel
12), which agree to 5 cm: the bricks on end stand on a plinth 20 cm below the floor, and in each arch the plinth is cut down to a first tread, 24 cm lower again.

All in the market's own plan (canon/places.toml, "market"), heights from the floor of the ring."""
import re
from math import cos, hypot, pi, sin

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import asbuilt
from kit import Body, Path

# The corners of the plaster, going round with the outside on the right: where the north return leaves the wing, the corner to the piazza, the corner to the square,
# the corner to the street, and where the east return meets the stair.
# The last three were solved again with the stair's round roof on six pictures at once, the tower held: two of today from close below, the print of the 1930s from the piazza,
# today's from the piazza and two from the air. Any one left out moves them by 5 cm or less, the corner to the square by 12.
LINE = [asbuilt.ride(-21.23, -4.74), asbuilt.ride(-24.73, -5.27), (-23.55, -15.21), (-13.70, -15.84), (-13.49, -12.46)]
WAS = [(-21.12, -4.50), (-24.88, -5.11), (-23.82, -15.37), (-13.27, -16.23), (-13.28, -12.52)]          # as the drawings had them
WIDE, BAND, PROUD, WALL, INNER = 1.73, 0.283, 0.105, 0.595, 0.015      # the opening, the brick round it, how far that stands out to the street, the plaster wall, and into the room
CROWN, FOOT, SHELF = 4.46, -0.195, 0.055    # the middle of the head; the plinth's top; the top of the row of bricks on end
TREAD, STEP = 0.36, -0.44                   # the first tread in each arch, cut into the plinth: how deep (inferred: no picture looks down on it), and at what height (three photographs)
COURSE, JOINT, HALF, UPRIGHT = 0.0612, 0.0090, 0.133, 0.0617
FLOOR = -0.18                               # of the walk under the arches in the 1930s. Today's lies 18 cm higher, on a slab laid over the first step: AIAL's panel 12 against three photographs of today
THICK, STEP_UP = 0.45, 0.15                 # the wall of the room behind, and the step under its door and windows
TOP, TERRACE = 5.92, 5.07                   # under the coping, and the terrace the wall's upper part stands on
# Each wall's openings: the middle along the wall from its first corner, and the width. West and south: the restorers' plan, drawn to these walls. East: the same plan and
# two photographs. North: the restorers' plan alone.
SHARE = [[], [1 - 0.7785, 1 - 0.5172, 1 - 0.2500], [0.2394, 0.4966, 0.7522], []]
ENDS = {0: (1.62, 2.07), 3: (1.845, 2.07)}
TODAY = re.compile(r"Loggia masonry|KAAF  /  (54 bonded|73 divisions)|Terrace  /  upstand|Portico  /  bronze lanterns")


def sides():
    """Each wall: its first corner, its direction, the way out, its length, and its openings as (middle, width)."""
    for k, (a, b) in enumerate(zip(LINE, LINE[1:])):
        n = hypot(b[0] - a[0], b[1] - a[1])
        u = np.array(((b[0] - a[0]) / n, (b[1] - a[1]) / n))
        yield np.array(a), u, np.array((u[1], -u[0])), n, [(x * n, WIDE) for x in SHARE[k]] + ([ENDS[k]] if k in ENDS else [])


def offset(d):
    path = Path.poly(LINE)
    return [tuple(path.map(s, 0, d))[:2] for s in path.at]


def plan():
    """On the ground: the outline, the line of the open sides, and the piers. The masonry is brick at the foot, so all of it lies a hand in front of the plaster."""
    out, back = offset(PROUD), offset(-WALL - INNER)
    line, holes = LineString(out), []
    for a, u, n, _, found in sides():
        for c, w in found:
            p, q = a + u * (c - w / 2), a + u * (c + w / 2)
            holes.append(Polygon([p + n, q + n, q - n * 1.2, p - n * 1.2]))
    return Polygon(out), line, Polygon(out + back[::-1]).difference(unary_union(holes))


def moved(p):
    """Points that went with the drawings' walls, brought to where the walls stand. What lies at the tower stays."""
    p = np.array(p, float)
    was, shift = LineString(WAS), np.array(LINE) - WAS
    at = [0.0]
    for a, b in zip(WAS, WAS[1:]):
        at.append(at[-1] + hypot(b[0] - a[0], b[1] - a[1]))
    room = Polygon(WAS)
    for q in p:
        here = Point(q[0], q[1])
        s, deep = was.project(here), was.distance(here) if room.contains(here) else 0.0
        q[:2] += [np.interp(s, at, shift[:, i]) * min(1.0, max(0.0, 1 - (deep - 0.8) / 2.0)) for i in (0, 1)]
    return p


# A brick: six faces, the twelve edges between them and the eight corners, each taken off by a hair.
CORNERS = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
POINT = {(c, k): 3 * i + k for i, c in enumerate(CORNERS) for k in range(3)}        # point k of a corner lies on the face across axis k


def _faces():
    found = []
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3
        for t in (-1, 1):
            ring = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = [0, 0, 0]
                c[k], c[i], c[j] = t, a, b
                ring.append(POINT[tuple(c), k])
            found.append(ring if t > 0 else ring[::-1])
            for s in (-1, 1):                       # the edge between face i = t and face j = s, which runs along k
                lo, hi = [0, 0, 0], [0, 0, 0]
                lo[k], hi[k] = -1, 1
                lo[i] = hi[i] = t
                lo[j] = hi[j] = s
                lo, hi = tuple(lo), tuple(hi)
                ring = [POINT[lo, i], POINT[hi, i], POINT[hi, j], POINT[lo, j]]
                found.append(ring[::-1] if t * s > 0 else ring)
    for c in CORNERS:
        ring = [POINT[c, 0], POINT[c, 1], POINT[c, 2]]
        found.append(ring if c[0] * c[1] * c[2] > 0 else ring[::-1])
    return found


FACES = _faces()


class Bricks:
    """Bricks by the thousand, each between two corners in the frame of its own wall or arch."""

    def __init__(self, seed):
        self.rnd, self.v, self.n = np.random.default_rng(seed), [], 0

    def lay(self, boxes, put, size=(1.0, 1.0, 1.0), edge=0.003, rough=0.0012):
        """boxes: ((x0, x1), (y0, y1), (z0, z1)) in a frame that put() turns into points; size: metres to one unit along each axis."""
        b = np.array(boxes, float).reshape(-1, 3, 2)
        lo, hi, size = b.min(2), b.max(2), np.array(size)
        wag = lambda: self.rnd.normal(0, rough, lo.shape).clip(-2 * rough, 2 * rough) / size
        lo, hi = lo + wag(), hi + wag()
        q = np.empty((len(b), 24, 3))
        for (c, k), i in POINT.items():
            for axis in range(3):
                in_ = 0.0 if axis == k else edge / size[axis]
                q[:, i, axis] = hi[:, axis] - in_ if c[axis] > 0 else lo[:, axis] + in_
        self.v.append(put(q.reshape(-1, 3)))
        self.n += len(b)

    def make(self, name, group, mats):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(np.concatenate(self.v), [], [[24 * k + i for i in f] for k in range(self.n) for f in FACES])
        for m in mats:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", np.repeat(self.rnd.integers(0, len(mats), self.n), len(FACES)))
        mesh.update()
        ob = bpy.data.objects.new(name, mesh)
        group.objects.link(ob)
        return ob


def bond(odd):
    """One course of the lining, seen from above: across the band from the opening, and into the wall from the street. A whole brick on the face, then a half and a half."""
    a, b, j = PROUD, -WALL - INNER, JOINT
    long = (a - b - HALF - 2 * j) / 2
    laid = [((0, BAND), (0, HALF)), ((0, HALF), (HALF + j, HALF + j + long)), ((0, HALF), (HALF + 2 * j + long, a - b)), ((HALF + j, BAND), (HALF + 2 * j + long, a - b))]
    return [(q, (b + d[0], b + d[1]) if odd else (a - d[1], a - d[0])) for q, d in laid]


def build(group, place, sliced):
    """Take away the arcade of the drawings, with the lanterns and floodlights of our own day, and put up this one. sliced: fronts.sliced, which cuts a wall across."""
    away = place.inverted()
    old = [o for o in group.all_objects if o.type == "MESH"]
    mats = {m.name: m for o in old for m in o.data.materials if m}
    clay = [mats[k] for k in sorted(mats) if re.fullmatch(r"Brick \d+", k)]
    looks = dict(plaster=mats["Wall ivory"], joint=mats["Wall joint"], pale=mats["Market pale paint"])
    room = sliced([o for o in old if "southwest_room_east" in o.name], away, 4.40)
    for o in old:
        if TODAY.search(o.name) or re.search(r"southwest_room_(west|south)|terrazzo modules|split lights, steps", o.name):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        to = away @ o.matrix_world
        if re.search(r"southwest_arcade_and_room_terrace|Terracotta •", o.name):
            p = np.array([to @ v.co for v in o.data.vertices])
            if "Terracotta" in o.name and (p[:, 0].min() > -24.5 or p[:, 2].max() > 7):
                continue                     # the same coping on the tower and the stair
            back = to.inverted()
            for v, q in zip(o.data.vertices, moved(p)):
                if "terrace" in o.name and q[1] > -4.6:          # the floor of the rooms ends behind the wing's west front
                    (x, y), (u, w) = asbuilt.CORNERS[1], asbuilt.WEST_END
                    q[0] = max(q[0], x + (u - x) * (y - q[1]) / (y - w) + 0.12)
                v.co = back @ Vector(q)
            o.data.update()
        elif "recessed room doorways" in o.name or "southwest_room_east_wall_2" in o.name:
            trim(o, to)
    # The room's section was taken before its east wall was cut: cut it by the same line.
    a, c = (np.array(shops().map(shops().at[1] + s, 0, -THICK / 2)[:2]) for s in (0.0, 1.0))
    along, over = (c - a) / np.hypot(*(c - a)), np.array((a[1] - c[1], c[0] - a[0])) / np.hypot(*(c - a))
    room = room.intersection(Polygon([tuple(a - 40 * along), tuple(a + 40 * along), tuple(a + 40 * along + 40 * over), tuple(a - 40 * along + 40 * over)]))
    path = Path.poly(LINE)
    b, bricks = Body("16 • Loggia  /  plaster, mortar and cornice", group), Bricks(1934)
    holes = []
    for i, ((a, u, n, long, found), s0) in enumerate(zip(sides(), path.at)):
        put = lambda q, a=a, u=u, n=n: np.c_[a[0] + q[:, 0] * u[0] + q[:, 2] * n[0], a[1] + q[:, 0] * u[1] + q[:, 2] * n[1], q[:, 1]]
        for c, w in found:
            r = w / 2
            spring = CROWN - r
            holes.append(arched(s0 + c, r + BAND - 0.012, -0.5, spring))
            b.panel(path, arched(s0 + c, r + BAND - 0.005, FOOT - 0.02, spring).difference(arched(s0 + c, r + 0.005, -1, spring)), PROUD - 0.005, -WALL - INNER + 0.005,
                    "joint", "joint", "joint", "joint")
            rows = round((spring - SHELF) / COURSE)
            high = (spring - SHELF) / rows
            for side in (-1, 1):
                bricks.lay([((c + side * (r + q[0]), c + side * (r + q[1])), (SHELF + k * high + JOINT / 2, SHELF + (k + 1) * high - JOINT / 2), d)
                            for k in range(rows) for q, d in bond((rows - k) % 2)], put)
            count = 2 * round(61 * (r + BAND / 2) / (WIDE / 2 + BAND / 2) / 2 - 0.5) + 1
            step, mid = pi / count, r + BAND / 2
            head = lambda q, c=c, r=r, z=spring, put=put: put(np.c_[c + (r + q[:, 0]) * np.cos(q[:, 1]), z + (r + q[:, 0]) * np.sin(q[:, 1]), q[:, 2]])
            bricks.lay([(q, (k * step + JOINT / 2 / mid, (k + 1) * step - JOINT / 2 / mid), d) for k in range(count) for q, d in bond(k % 2)], head, (1, mid, 1))
            # The bricks on end, along both sides of the opening.
            for side in (-1, 1):
                x = sorted((c + side * r, c + side * (r + HALF)))
                bricks.lay(upright(-WALL - INNER + HALF, PROUD - HALF, lambda p, q, x=x: (x, (FOOT + 0.002, SHELF - JOINT), (p, q))), put)
        # And along the street and the room, from opening to opening. At a corner the last brick is cut to the corner's own line.
        cuts = [0.0] + [v for c, w in found for v in (c - w / 2, c + w / 2)] + [long]
        for x0, x1 in zip(cuts[::2], cuts[1::2]):
            for face, deep in ((PROUD, PROUD - HALF), (-WALL - INNER, -WALL - INNER + HALF)):
                end = {0.0: 0, long: 1}
                ends = [corner(i, end[x], face) if x in end else x for x in (x0, x1)]
                if ends[1] - ends[0] < 0.1:
                    continue
                skew = [(corner(i, end[x], deep) - corner(i, end[x], face)) / (deep - face) if x in end else 0.0 for x in (x0, x1)]
                lean = lambda q, e=ends, k=skew, f=face, put=put: put(np.c_[mitred(q, e, k, f), q[:, 1], q[:, 2]])
                bricks.lay(upright(*ends, lambda p, q: ((p, q), (FOOT + 0.002, SHELF - JOINT), (face, deep))), lean)
    # The mortar behind the bricks on end.
    _, _, piers = plan()
    b.slab(piers.buffer(-0.006, join_style=2), FOOT - 0.02, SHELF - 0.006, "joint")
    shape = Polygon([(0, -0.30), (path.length, -0.30), (path.length, TOP), (0, TOP)]).difference(unary_union(holes))
    # The parapet over the arches is 0.35 m thick (inferred); the wall under it has the full depth measured on the masonry.
    b.panel(path, shape, 0.0, -0.35, "plaster", "plaster", "plaster", "plaster")
    b.panel(path, shape.intersection(Polygon([(0, -0.30), (path.length, -0.30), (path.length, TERRACE - 0.02), (0, TERRACE - 0.02)])), -0.35, -WALL, "plaster", "plaster", "plaster", "plaster")
    # A white band goes round the room under the ceiling, over the heads of the arches, on every photograph of today. The recessed panels and the lanterns came from no source.
    # (inferred) the band's height, 13 cm down from the ceiling.
    front = shops()
    inside = Polygon(offset(-WALL)).difference(unary_union([room, behind(front)]).buffer(0.001))
    inside = max(getattr(inside, "geoms", [inside]), key=lambda q: q.area)
    open_ = LineString([LINE[0], LINE[-1]]).buffer(0.35)
    band = inside.buffer(0.02, join_style=2).difference(inside.buffer(-0.03, join_style=2)).difference(open_)
    b.slab(band, 4.76, 4.892, "pale")
    b.slab(room, 4.42, 4.892, "plaster")          # the walls of the room under the tower, which the drawings leave 39 cm short of the ceiling
    fronts(b, front)
    looks.update({k: mats[m] for k, m in dict(wood="Market timber", glass="Shop glass", step="Market limestone", brass="Market bronze").items()})
    made = [b.make(looks), floor(group, front, [mats[k] for k in sorted(mats) if k.startswith("Terrazzo")], mats["Wall joint"]), bricks.make("16 • Loggia  /  brick bands, heads and foot", group, clay)]
    for o in made:
        o.matrix_world = place @ o.matrix_world
    print("LOGGIA", bricks.n, "bricks", flush=True)
    return made


def arched(s, r, z, spring, steps=64):
    return Polygon([(s - r, z), (s + r, z)] + [(s + r * cos(pi * k / steps), spring + r * sin(pi * k / steps)) for k in range(steps + 1)])


def mitred(q, ends, skew, face):
    """The bricks of one row along the wall, cut to the corner's line at either end: the last brick is drawn out to it, and whatever crosses it is cut back."""
    x, deep = q[:, 0].copy(), q[:, 2] - face
    x += deep * (skew[0] * (x < ends[0] + 0.03) * (deep * skew[0] < 0) + skew[1] * (x > ends[1] - 0.03) * (deep * skew[1] > 0))
    return np.clip(x, ends[0] + deep * skew[0], ends[1] + deep * skew[1])


def corner(k, end, d):
    """How far along wall k its first or last corner lies at a given depth. Where the arcade ends against the house, it is cut square."""
    a, b = np.array(LINE[k]), np.array(LINE[k + 1])
    if k + end in (0, len(LINE) - 1):
        return end * float(np.hypot(*(b - a)))
    q = np.array(offset(d)[k + end])
    return float((q - a) @ (b - a) / np.hypot(*(b - a)))


def upright(a, b, box):
    lo, hi = min(a, b), max(a, b)
    n = max(1, round((hi - lo) / UPRIGHT))
    w = (hi - lo) / n
    return [box(lo + k * w + (JOINT / 2 if k else 0), lo + (k + 1) * w - (JOINT / 2 if k < n - 1 else 0)) for k in range(n)]


def trim(o, to):
    """Of the file's three doorways only the one to the court stays. The wall it stands in ends at the new south wall."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    if "doorways" in o.name:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (to @ v.co).x < -15.6 or (to @ v.co).y < -10.0], context="VERTS")
    else:
        path = shops()
        a, c = (Vector((*path.map(path.at[1] + s, 0, -THICK / 2)[:2], 0)) for s in (0.0, 1.0))
        back = to.inverted()
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=back @ a, plane_no=(to.to_3x3().transposed() @ Vector((a.y - c.y, c.x - a.x, 0))).normalized(), clear_inner=True, dist=1e-5)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def shops():
    """The street faces of the room under the tower, from the wing's west front round the corner to the arcade's east side. The plan of 1934 writes three metres clear
    between them and the arcade, and the restorers' measured plan has the same within a hand."""
    a, c, d = offset(-WALL - INNER - 3.0)[2], *(np.array(q) for q in LINE[3:5])
    u = np.array(LINE[3]) - LINE[2]
    k = np.linalg.solve(np.c_[u, c - d], c - a)[0]
    return Path.poly([LINE[0], a, tuple(a + k * u)])


def behind(path):
    a, c, d = (np.array(path.map(s, 0, 0))[:2] for s in path.at)
    return Polygon([a, c, d, d + (0.8, 9), a + (0.4, 3)])


def fronts(b, path):
    """Two walls with a shop door and two windows, by the sheet of June 1935 at 1:20, "Details of the joinery of the shops under the porticoes of the tower". It writes the
    door's opening 2.60 wide with a leaf of 0.90, the windows 2.10, all 3.00 high over a step of 0.15, the leaf 2.20 high, the wall 0.45 thick. The bars are read off it at
    its scale. A photograph of today from the piazza has the frames still, white with a dark red guide inside, and gives both widths to 2 cm and the place of the door and of
    the window beside it to 5 cm: the restorers' plan has that window 40 cm too near the door. The south window stands by their plan and by a photograph of today from the
    south-east. The step shows on the photograph of the 1930s (AIAL, panel 12). The colour of the joinery is taken from the building's other windows."""
    top, corner, z, guide = 4.892, path.at[1], FLOOR + STEP_UP, 0.088
    spots = [(corner - 0.73 - 2.60, 2.60, True), (corner - 4.356 - 2.10, 2.10, False), (corner + 2.40, 2.10, False)]
    wall = box(0, -0.30, path.length, top).difference(unary_union([box(s - guide, z, s + w + guide, z + 3.0 + guide) for s, w, _ in spots]))
    b.panel(path, wall, 0.0, -THICK, "plaster", "plaster", "plaster", "plaster")
    pier = [LINE[4], np.array(LINE[4]) - _across() * (WALL + INNER)]
    b.slab(Polygon([*pier, *(np.array(q) + (np.array(path.map(path.length, 0, 0))[:2] - LINE[4]) for q in pier[::-1])]).buffer(0.001), -0.30, top, "plaster")
    for s, w, door in spots:
        b.block(path, s - 0.255, s + w + 0.255, FLOOR - 0.03, z, 0.075, -THICK, "step")
        # The frame: a white moulding in two steps, 12 cm wide, and inside it the wooden guide of the shutter. At its foot the white comes forward over the guide.
        for lo, hi, out, back, mat in ((0.0, guide, -0.012, -0.30, "wood"), (guide, 0.150, 0.022, -0.01, "pale"), (0.150, 0.215, 0.042, -0.01, "pale")):
            b.block(path, s - hi, s + w + hi, z + 3.0 + lo, z + 3.0 + hi, out, back, mat)
            for side in (-1, 1):
                at = sorted((s + (side > 0) * w + side * lo, s + (side > 0) * w + side * hi))
                b.block(path, *at, z + (0.0 if mat == "wood" else 0.18), z + 3.0 + lo, out, back, mat)
        for side in (-1, 1):
            at = sorted((s + (side > 0) * w + side * 0.004, s + (side > 0) * w + side * 0.218))
            b.block(path, *at, z, z + 0.18, 0.046, -0.01, "pale")
        glazed(b, path, s, w, z, door)


def glazed(b, path, s, w, z, door, at=-0.33, wood="wood", glass="glass", brass="brass"):
    """The joinery of one shop opening by that sheet: from s, w wide, standing on z. door: with the leaf of 90 cm at its far end. at: how far back it stands."""
    bar = lambda p, q, z0, z1, thick=0.045: b.block(path, s + p, s + q, z + z0, z + z1, at + thick / 2, at - thick / 2, wood)
    b.block(path, s + 0.01, s + w - 0.01, z + 0.30, z + 2.98, at + 0.003, at - 0.003, glass)
    leaf = w - 0.90 if w > 1.20 else 0.0            # nothing but the leaf where the opening is hardly wider
    for p, q in ((0.0, 0.055), (w - 0.055, w)):
        bar(p, q, 0.0, 3.0, 0.07)
    bar(0.055, w - 0.055, 2.20, 2.33, 0.08)
    bar(0.055, w - 0.055, 2.955, 3.0, 0.07)
    end = leaf - 0.11 if door else w - 0.055
    if end > 0.055:
        bar(0.055, end, 0.0, 0.37)
        for r in (0.957, 1.565):
            bar(0.055, end, r - 0.016, r + 0.016, 0.04)
    if door:
        if leaf:
            bar(leaf - 0.11, leaf, 0.0, 2.20, 0.07)
        for p, q in ((max(leaf, 0.055) + 0.003, max(leaf, 0.055) + 0.11), (w - 0.16, w - 0.058)):
            bar(p, q, 0.006, 2.196)
        bar(leaf + 0.11, w - 0.16, 0.006, 0.40)
        bar(leaf + 0.11, w - 0.16, 2.10, 2.196)
        for r in (0.985, 1.57):
            bar(leaf + 0.11, w - 0.16, r - 0.016, r + 0.016, 0.04)
        b.block(path, s + leaf + 0.04, s + leaf + 0.075, z + 0.78, z + 0.94, at + 0.030, at + 0.020, brass)
        b.block(path, s + leaf + 0.045, s + leaf + 0.17, z + 0.885, z + 0.90, at + 0.068, at + 0.053, brass)
        b.block(path, s + leaf + 0.045, s + leaf + 0.060, z + 0.885, z + 0.90, at + 0.053, at + 0.030, brass)


def _across():
    """The way out of the arcade's last side."""
    return list(sides())[3][2]


def floor(group, path, stones, joint):
    """The terrazzo of the walk, as the file has it, in squares of 30 cm along the south side: laid again now that the walls behind stand where they stood."""
    walk = Polygon(offset(-WALL - INNER + 0.03)).difference(behind(path).buffer(-0.02, join_style=2)).difference(box(-15, -12.5, -10, 0))
    walk = max(getattr(walk, "geoms", [walk]), key=lambda q: q.area)
    b = Body("16 • Loggia  /  terrazzo floor", group, 0.0012)
    b.slab(walk, FLOOR - 0.02, FLOOR + 0.004, "joint")
    a, u = np.array(LINE[2]), np.array(LINE[3]) - LINE[2]
    u /= np.hypot(*u)
    v, pick = np.array((-u[1], u[0])), np.random.default_rng(1935)
    for i in range(-8, 42):
        for j in range(0, 40):
            p = a + u * i * 0.30 + v * j * 0.30
            q = Polygon([p, p + u * 0.2965, p + u * 0.2965 + v * 0.2965, p + v * 0.2965]).intersection(walk)
            if q.area > 0.002 and q.geom_type == "Polygon":
                b.slab(q, FLOOR + 0.002, FLOOR + 0.010 + pick.uniform(-4e-4, 4e-4), f"t{pick.integers(len(stones))}")
    return b.make(dict({f"t{k}": m for k, m in enumerate(stones)}, joint=joint))
