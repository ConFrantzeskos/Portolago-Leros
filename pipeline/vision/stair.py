"""The corner of the Mercato between its tower and its ring: the round stair and its hood, the gallery along the tower, the gate below and the canopy that runs past it.

Until 28 December 2026 this came from the file: the stair a sixth too large and half a metre too far west, the gallery a ledge nobody could have walked on, the canopy a
metre out where it stands out by a metre and a half. It is now built from what there is, and each source was tried against the others:

  - six photographs solved at once with the tower held: two of today from close below, one from the piazza, the print of the 1930s from the piazza, two of today from the
    air. They agree on the middle of the round roof and of the stair's wall to 4 cm. The canopy's edge by the gate is the mean of four of them, which lie within 10 cm of one
    another. The stair's coping is at 5.99 m, on a photograph from the street and on the municipality's front at 1:50 as well;
  - the plan of the first floor of July 1934 (General State Archives, sheet p-021-015), which has the same gallery, 1.50 m wide, and the same three openings on it in the
    same order, 1.96 and 2.31 m apart where they stand 2.05 and 2.03 m apart: a door written 1.20 by 2.40 and two windows;
  - the restorers' measured plan for the gate, the canopy and the round shop: a door in the middle of the round, where the plan of 1934 has an arrow, one shop front, then plain
    wall to the south gate. The round turns on 1.90 m, fitted to the plan's wall edge to 3 cm, and the wall runs 5 cm inside the line of the shops beyond the gate. The gate's
    west jamb mirrors its east one on that plan, and falls on the lit edge beside the gate in the prints of 1935 and about 1940 and on the postcard of October 1940. The front
    stands between 7.2 and 5.1 m west of the middle of the gate on four photographs of today, 2.10 m wide, which is what the joinery sheet of June 1935 writes. Its frame of
    today still has that sheet's three panes over a timber foot.

The circle of the stair is good to 0.10 m, the gallery's width to 0.20 m, heights to 0.08 m. (inferred) that the wall under the gallery's roof was plastered then as it is
now, over the brick at its south end; the heads of the two windows, which the roof hides; the pattern of the gate; and that the round shop's two openings had their transoms, which today are walled up or behind a sign.

The notch in the canopy at the south gate is there today with nothing in it. In the 1930s a palm stood in it: its trunk covers the canopy's edge in both prints from the
south-east (it is 0.84 m thick in the one and 0.82 in the other), and on the aerial of 1940 its crown lies over the same place. A circle of 1.15 m round that trunk goes
through both corners of today's notch and through its deepest point.

Everything in the market's own plan (canon/places.toml, "market"), heights from the floor of the ring."""
import re
from math import atan2, cos, degrees, hypot, pi, radians, sin

import bmesh
import numpy as np
from mathutils import Vector
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import asbuilt
import loggia
from kit import Body, Path

WAS, MIDDLE, SIZE = (-12.45, -11.27), (-12.21, -10.87), 0.885        # the middle of the stair in the file and as it stands, and how much smaller it is
WALL, COPING, THICK = 1.50, 1.65, 0.18                               # its round wall, how far the coping stands out, how thick it is
HOOD, STRIP = 1.55, 1.72                                             # the round roof; the roof over the gallery, out from the tower
RAIL, TOP, GALLERY = 1.55, 5.99, 5.89                                # the gallery's parapet, out from the tower; the copings of the stair and of the gallery
FLOOR, UNDER, ROOF, RIM = 5.075, 7.68, 7.86, 8.00                    # the gallery's floor; under its roof, the dark line round it, and the top of the rim
FACE = 15.216                                                       # the plain wall over the canopy: how far its face stands from the middle of the court
END = -3.21                                                          # the parapet stops here, and one steps out on to the flat roof
CORNER = asbuilt.ride(-13.72, -11.15)                                         # the tower's south-east corner
PLASTER = asbuilt.ride(-14.474, -1.913), asbuilt.ride(-13.744, -8.919)       # its east face from the north corner to where the brick begins
# The middles of the two windows and of the door are the first-floor plan's of 1934, moved on to today's photographs. (inferred) the windows' width, 0.84 m, and their sill at 5.84 m: the parapet hides both
# in every picture we hold.
OPEN = [((-8.03, -7.19), 5.84, 7.30, "window"), ((-5.99, -5.15), 5.84, 7.30, "window"), ((-4.155, -2.955), FLOOR, FLOOR + 2.40, "door")]
PALM, CLEAR = (0.91, -17.04), 1.145                                  # the palm in the south canopy, and the round cut out for it
ROUND, WEST = (4.0, 4.0), (-4.76, asbuilt.BACK + asbuilt.NORTHWARD)      # the canopy's corners, south-east and north-east; where the offices' canopy takes over
GATE = -12.58, (-9.02, -12.758)                                      # the wall with the gate: where it leaves the stair's wall, which comes straight down from its coping, and where the shop begins
JAMBS, HEAD = (-12.25, -10.96), 3.00
SHOP = 1.90, -0.055, -9.02                                           # the round shop: the radius of its corner, where its wall stands from the line of the shops beyond the gate, and its side. All three from the restorers' measured plan
DOOR, WINDOW, SILL = (0.92, 2.02), (-7.24, -5.22), -0.12              # both from the same plan: the door stands in the middle of the round, its jambs square to the curve
SOFFIT, LID = 3.389, 3.517                                           # the canopy's slab
GONE = re.compile(r"Shop • southern stair|Curved landing parapet|Rounded stair landing|External corridor floor|Corridor outer parapet|Round low canopy|Stair landing  /|Upper disc|Line • Stair|"
                  r"Stair canopy  /|Stair \| (parapet return|gallery link|outer link)|Stair return|Stair  /|stair entrance and sunburst|Spiral entrance|southwest_frontage|"
                  r"outer canopy • retained perimeter")


def face(y):
    """x of the tower's east face, its plastered part."""
    (a, b), (c, d) = PLASTER
    return a + (c - a) * (y - b) / (d - b)


def along(out, y0, y1):
    return (face(y0) + out, y0), (face(y1) + out, y1)


def rounded(points, r):
    """A line through the points with its corners taken as arcs."""
    parts, last = [], np.array(points[0], float)
    free = [0.98] + [0.45] * (len(points) - 3) + [0.98]              # a leg between two corners is shared by both; the first and the last belong to one
    for a, b, c, f, g in zip(points, points[1:], points[2:], free, free[1:]):
        a, b, c = (np.array(q, float) for q in (a, b, c))
        u, w = (b - a) / np.hypot(*(b - a)), (c - b) / np.hypot(*(c - b))
        turn = atan2(u[0] * w[1] - u[1] * w[0], u @ w)
        cut = min(r, f * np.hypot(*(b - a)) / abs(np.tan(turn / 2)), g * np.hypot(*(c - b)) / abs(np.tan(turn / 2)))
        d = cut * abs(np.tan(turn / 2))
        p, q, side = b - u * d, b + w * d, np.sign(turn)
        m = p + side * cut * np.array((-u[1], u[0]))
        a0 = degrees(atan2(p[1] - m[1], p[0] - m[0]))
        parts += [("line", tuple(last), tuple(p)), ("arc", tuple(m), cut, a0, a0 + degrees(turn))]
        last = q
    return parts + [("line", tuple(last), tuple(points[-1]))]


def front():
    """The face of the round shop on the plan, from the gate's wall round to the south gate."""
    line = lambda x: (x, asbuilt.STREET(x) + SHOP[1])
    return Path(*rounded([GATE[1], line(SHOP[2]), line(-2.20)], SHOP[0]))


def edge():
    """The canopy's outer edge from the gate to the shops and right round them, with the outside on the right."""
    line = lambda x: (x, asbuilt.STREET(x) - asbuilt.OVER)
    # At the gate it stands out by 1.55 m with a round corner; then it steps back a little and sweeps out to the line of the shops.
    sweep = [(-10.20, -14.25), (-10.10, -14.50), (-9.95, -14.80), (-9.73, -15.18), (-9.40, -15.58), (-9.00, -15.93), (-8.50, -16.18), (-7.95, -16.35), line(-7.4), line(-6.0)]
    curve = drawn(sweep)
    lobe = drawn([GATE_END, (-12.59, -12.83), (-12.61, -13.10), (-12.57, -13.40), (-12.45, -13.69), (-12.22, -13.95), (-11.90, -14.12), (-11.45, -14.21), (-10.80, -14.25), sweep[0]], 40)
    # Both lines are the mean of four photographs of today, two from below and two from the air, which agree to 10 cm at the edge's height, 3.62 m.
    # Round the palm: the straight edge, a small round at each corner, and the arc between them.
    n = np.array((asbuilt.SLOPES[1], 1.0)) / hypot(asbuilt.SLOPES[1], 1.0)
    foot = np.array(line(0.0))
    u = np.array((n[1], -n[0]))
    c, r, soft = np.array(PALM), CLEAR, 0.14                        # more than the depth of the edge, 0.122, or its back line crosses itself
    high = float((foot - c) @ n)                                     # from the palm's middle in to the straight edge
    half = (r + soft) ** 2 - (high + soft) ** 2                      # a round of `soft` touching the edge from within and the arc from without
    mid = c + n * high
    left, right = (mid + n * soft + s * u * half ** 0.5 for s in (-1, 1))
    lean = lambda m: degrees(atan2(*(c - m)[::-1]))
    arc = lambda m, a0, a1, q: ("arc", tuple(m), q, a0, a1)
    down = degrees(atan2(*(-n)[::-1]))
    a, b = lean(left), lean(right)
    a += 360 * round((down - a) / 360) if abs(down - a) > 180 else 0
    b += 360 * round((down - b) / 360) if abs(down - b) > 180 else 0
    inner = degrees(atan2(*(left - c)[::-1])), degrees(atan2(*(right - c)[::-1]))
    return Path(*[("line", p, q) for p, q in zip(lobe + curve[1:], (lobe + curve[1:])[1:])], ("line", curve[-1], tuple(left - n * soft)),
                arc(left, down, a, soft), arc(c, inner[0], inner[1], r), arc(right, b, down, soft), *round_the_shops(tuple(right - n * soft)))


GATE_END = (-12.55, -12.58)


def round_the_shops(start):
    """On from the palm: the south side, the corner, the east side, the corner, and the north side."""
    out = asbuilt.OVER
    east = lambda y: (asbuilt.EAST(y) + out * hypot(1, asbuilt.SLOPES[0]), y)
    first = rounded([start, asbuilt.corner(out), east(0.0)], ROUND[0])
    return first + rounded([east(0.0), east(WEST[1]), WEST], ROUND[1])


def drawn(points, n=70):
    """Points of a plan or a photograph, drawn through as one curve."""
    k = np.concatenate([[0], np.cumsum([hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])])])
    q = np.array(points, float)
    for _ in range(3):
        q[1:-1] = 0.25 * q[:-2] + 0.5 * q[1:-1] + 0.25 * q[2:]
    curve = [(float(np.interp(s, k, q[:, 0])), float(np.interp(s, k, q[:, 1]))) for s in np.linspace(0, k[-1], n)]
    for _ in range(6):
        curve = [curve[0]] + [tuple((np.array(a) + 2 * np.array(b) + np.array(c)) / 4) for a, b, c in zip(curve, curve[1:], curve[2:])] + [curve[-1]]
    return curve


def drum():
    """The outside of the stair's wall from the loggia round to the gallery, and all that it holds, solid."""
    c, p = np.array(MIDDLE), np.array(loggia.LINE[-1])
    d = c - p
    n = np.hypot(*d)
    a = atan2(d[1], d[0]) - np.arcsin(WALL / n)                      # the way from the loggia's end that just touches the circle
    t = p + (n * n - WALL * WALL) ** 0.5 * np.array((cos(a), sin(a)))
    first = degrees(atan2(t[1] - c[1], t[0] - c[0]))
    last = next(k for k in np.arange(20.0, 180.0, 0.25) if c[0] + WALL * cos(radians(k)) < face(c[1] + WALL * sin(radians(k))) + RAIL - 0.10)
    way = Path(("line", tuple(p), tuple(t)), ("arc", MIDDLE, WALL, first, last))
    whole = unary_union([Point(MIDDLE).buffer(WALL, quad_segs=60), Polygon([tuple(p), tuple(t), MIDDLE, CORNER])])
    return way, whole


def moved(o, away, way):
    to = away @ o.matrix_world
    back = to.inverted()
    for v in o.data.vertices:
        v.co = back @ Vector(way(*(to @ v.co)))
    o.data.update()


def cut(o, away, planes, gone):
    """Cut a part across at each plane, given by a point and the way it faces, and take away the faces that gone() names by their middle."""
    to = away @ o.matrix_world
    back = to.inverted()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for at, normal in planes:
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=back @ Vector(at), plane_no=(to.to_3x3().transposed() @ Vector(normal)).normalized())
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if gone(to @ f.calc_center_median())], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def crest(b, path, top, back, s0=0.0, s1=None):
    """The coping: a pale top, a roll of dark red in front of it and a bead below, like the one on the loggia."""
    out = COPING - WALL
    b.block(path, s0, path.length if s1 is None else s1, top - 0.10, top, out - 0.07, back, "cap")
    ring = lambda d, z, r: [(d + r * cos(k * pi / 8), z + r * sin(k * pi / 8)) for k in range(16)]
    b.profile(path, ring(out - 0.062, top - 0.066, 0.064), "column", s0, s1)
    b.profile(path, ring(0.030, top - 0.158, 0.036), "column", s0, s1)


def lipped(b, path):
    """The edge of the canopy, all round the house."""
    b.block(path, 0.0, path.length, SOFFIT, 3.512, 0.0, -0.042, "edge")
    b.block(path, 0.0, path.length, 3.512, 3.560, 0.016, -0.122, "column")
    b.block(path, 0.0, path.length, 3.560, 3.620, 0.0, -0.122, "edge")


def build(group, place, mats, level, name="16 • "):
    """level: fronts.level, which reads what lies flat at a height."""
    away = place.inverted()
    old = [o for o in group.all_objects if o.type == "MESH"]
    known = {m.name: m for o in old for m in o.data.materials if m}
    mats = dict(mats, ivory=known["Wall ivory"], cap=mats["edge"], stone=known["Market limestone"])
    find = lambda what: next(o for o in old if re.search(what, o.name))
    c = np.array(MIDDLE)
    shift = lambda x, y, z: (c[0] + SIZE * (x - WAS[0]), c[1] + SIZE * (y - WAS[1]), z)
    way, whole = drum()
    hollow = Point(MIDDLE).buffer(WALL - THICK, quad_segs=60)
    platform = Polygon([*along(-0.05, -11.0, -1.5), *along(RAIL, -1.5, -11.0)])

    # What the file has lying flat, before it goes.
    landing = level(find("Rounded stair landing"), away, 5.07)
    well = max((Polygon(r) for q in getattr(landing, "geoms", [landing]) for r in q.interiors), key=lambda q: q.area)
    well = Polygon([shift(*p, 0)[:2] for p in well.exterior.coords])
    lid = level(find("outer_shop_canopy"), away, SOFFIT, 0.02)
    lid = max(getattr(lid, "geoms", [lid]), key=lambda q: q.area)
    flat = find("circular_roof_outer")
    heights = sorted({round((away @ flat.matrix_world @ v.co).z, 3) for v in flat.data.vertices})
    roof = level(flat, away, heights[-1])
    roof = max(getattr(roof, "geoms", [roof]), key=lambda q: q.area)

    for o in old:
        to = away @ o.matrix_world
        z = [(to @ v.co) for v in o.data.vertices] if "Terracotta •" in o.name else []
        if GONE.search(o.name) or (z and max(p.z for p in z) < 5.60 and min(p.x for p in z) > -15) or o in (find("outer_shop_canopy"), flat):
            o.hide_render = True
        elif re.search(r"south_curved_stair|Stair \| south nose", o.name):
            moved(o, away, shift)
        elif re.search(r"Spindle|Boss", o.name):
            moved(o, away, lambda x, y, z: (x + c[0] - WAS[0], y + c[1] - WAS[1], min(z, UNDER) if z < 7.0 or "Spindle" in o.name else z + UNDER - 7.72))
    # The low wall round the flat roof ends where it meets the stair; from there to the wing the roof runs up to the gallery.
    meets = max((p for p in Point(0, 0).buffer(15.2, quad_segs=720).exterior.coords if Point(MIDDLE).distance(Point(p)) < WALL - THICK / 2), key=lambda p: atan2(p[1], p[0]) % (2 * pi))
    until = atan2(meets[1], meets[0]) % (2 * pi)
    side = (-sin(until), cos(until), 0)
    start = pi * 0.98
    first = ((15 * cos(start), 15 * sin(start), 0), (-sin(start), cos(start), 0))
    beyond = lambda p: start < atan2(p.y, p.x) % (2 * pi) < until and hypot(p.x, p.y) > 14.4
    for what in (r"Court  /  outer roof upstand", r"Court • red rounded drip • outer"):
        cut(find(what), away, [((*meets, 0), side), first], beyond)
    # The file sets this low wall 11 cm back from the wall below, on the edge of the roof slab. On the prints of 1936, about 1937 and about 1940, and on today's photograph,
    # there is no ledge: one plain wall runs from the canopy up to the coping. So the low wall comes out to the face and down to the top of the wall below.
    riser = max((away @ find("circular_riser_outer").matrix_world @ v.co).z for v in find("circular_riser_outer").data.vertices)
    face_ = level(find("circular_riser_outer"), away, riser)
    lines = unary_union([q.exterior for q in getattr(face_, "geoms", [face_])])

    def on(a):
        """How far out the face of the wall below stands in one direction: it is drawn in short straight lengths, and the two walls have to make one plane."""
        q = LineString([(14 * cos(a), 14 * sin(a)), (16 * cos(a), 16 * sin(a))]).intersection(lines)
        far = max((hypot(p.x, p.y) for p in getattr(q, "geoms", [q]) if p.geom_type == "Point"), default=FACE)
        return far if abs(far - FACE) < 0.01 else FACE

    outwards = lambda x, y: tuple(on(atan2(y, x)) * k / hypot(x, y) for k in (x, y))
    moved(find(r"Court  /  outer roof upstand"), away, lambda x, y, z: (*(outwards(x, y) if hypot(x, y) > 14.9 else (x, y)), riser if z < 5.4 else z))
    # What is left of the file's wall across the tower's corner, and of a door on to the gallery that no plan or picture has.
    bounds = lambda x0, x1, y0, y1: [((x, 0, 0), (1, 0, 0)) for x in (x0, x1)] + [((0, y, 0), (0, 1, 0)) for y in (y0, y1)]
    cut(find(r"Complete upper wing(\.\d+)?$"), away, bounds(-16.0, -12.6, -3.0, -1.5), lambda p: -16.0 < p.x < -12.6 and -3.0 < p.y < -1.5)
    cut(find("landings, access, return flights"), away, [], lambda p: -14.95 < p.x < -13.6 and -8.95 < p.y < -7.1 and 4.99 < p.z < 7.35)
    for what in (r"circular_riser_outer", r"Court  /  west soffit return"):
        moved(find(what), away, lambda x, y, z: (x, y, min(z, 4.98) if whole.union(platform).buffer(0.05).contains(Point(x, y)) else z))
    import bpy
    for o in [o for o in old if o.hide_render and (GONE.search(o.name) or "Terracotta •" in o.name or "outer_shop_canopy" in o.name or o is flat)]:
        bpy.data.objects.remove(o, do_unlink=True)

    b = Body(name + "Stair corner  /  walls, gallery and hood", group, 0.004)
    # The stair's wall, from the canopy to its coping. On the gallery's side it is open.
    shell = whole.difference(hollow)
    joint = FLOOR - 0.13                        # not at the height of the gallery's underside: three parts in one plane leave a crack
    b.slab(shell, 3.45, joint, "wall")
    b.slab(shell.difference(Polygon([*along(-0.4, -10.98, -8), *along(RAIL - 0.20, -8, -10.98)])), joint, TOP - 0.10, "wall")
    crest(b, way, TOP, -THICK)
    # Between the loggia and the canopy the same wall runs down to the ground: three photographs of today.
    p, t = (np.array(q[:2]) for q in (way.map(0.0, 0, 0.0), way.map(0.5, 0, 0.0)))
    leaves = p + (t - p) * (GATE[0] - p[0]) / (t[0] - p[0])
    inner = np.array((p[1] - t[1], t[0] - p[0])) / np.hypot(*(t - p)) * 0.30
    b.slab(Polygon([tuple(v) for v in (p, leaves, leaves + inner, p + inner)]), -0.42, 3.45, "wall")
    top = shell.difference(Polygon([tuple(way.map(s, 0, 0.0))[:2] for s in way.cuts(0.0, way.length)] + [MIDDLE]).buffer(0)).difference(Polygon([*along(-0.4, -10.98, -8), *along(RAIL, -8, -10.98)]))
    b.slab(top.buffer(-0.02).buffer(0.024, join_style=2), TOP - 0.10, TOP, "cap")          # without the slivers that two ways of dividing the round leave
    # The gallery: its floor, which is also the stair's landing, and its parapet.
    (x0, y0), (x1, y1) = along(RAIL, MIDDLE[1] + WALL - 0.03, END)
    wing = LineString([(-14.75, -2.46), (-12.36, -2.15), (-11.0, -1.9)])
    floor = unary_union([hollow.buffer(0.02), Polygon([*along(-0.02, -10.98, -2.3), (face(-2.3) + RAIL - 0.02, -2.0), (face(-9.4) + RAIL - 0.02, -9.4), (MIDDLE[0], MIDDLE[1])]).buffer(0)]).difference(well)
    b.slab(floor, FLOOR - 0.10, FLOOR, "ivory")
    par = Path.poly([(x0, y0), (x1, y1)])
    b.block(par, 0.0, par.length, FLOOR - 0.10, GALLERY - 0.10, 0.0, -0.20, "wall")
    crest(b, par, GALLERY, -0.20, 0.0, par.length + 0.0)
    # The last of the low wall round the flat roof: its inner face runs on past the stair to the gallery.
    ray = lambda a, r: (r * cos(a), r * sin(a))
    last = [until + 0.012 - 0.208 * k / 40 for k in range(41)]
    # 14.655 is the upstand's inner face in the drawing's own file, which the piece has to meet.
    piece = Polygon([ray(a, on(a)) for a in last] + [ray(a, 14.655) for a in reversed(last)]).difference(whole.union(Polygon([*along(-3.0, -11.0, -1.5), *along(RAIL, -1.5, -11.0)])))
    b.slab(max(getattr(piece, "geoms", [piece]), key=lambda q: q.area), riser, 5.6565, "wall")
    # Under its band the riser of the court was taken down with the stair's floor: outside, the wall goes on up to the band.
    past = [until - 0.02 + 0.09 * k / 24 for k in range(25)]
    b.slab(Polygon([ray(a, on(a) - 0.0015) for a in past] + [ray(a, 15.0) for a in reversed(past)]).difference(whole), 4.90, riser, "wall")
    # The tower's wall under the gallery's roof: plaster, flush with the plaster above, and over the brick at the south end, where its edge shows.
    foot = -11.105
    east = Path.poly(along(0.012, foot, -2.55))
    s = lambda y: (y - foot) * hypot(1, 0.1042)
    holes = [box(s(a), z0, s(z), z1) for (a, z), z0, z1, _ in OPEN]
    b.panel(east, box(0, FLOOR - 0.12, east.length, UNDER + 0.02).difference(unary_union(holes)), 0.0, -0.30, "wall", "wall", "wall", "edge")
    for (y0, y1), z0, z1, kind in OPEN:
        a, z = s(y0), s(y1)
        if kind == "door":                                           # the plan's C: a leaf of plywood, flush
            b.block(east, a, z, z0 - 0.03, z0 + 0.02, 0.015, -0.29, "stone")
            for u, v in ((a, a + 0.07), (z - 0.07, z)):
                b.block(east, u, v, z0 + 0.02, z1, -0.10, -0.19, "wood")
            b.block(east, a, z, z1 - 0.07, z1, -0.10, -0.19, "wood")
            m = (a + z) / 2
            for u, v in ((a + 0.073, m - 0.002), (m + 0.002, z - 0.073)):
                b.block(east, u, v, z0 + 0.03, z1 - 0.073, -0.125, -0.165, "wood")
            b.tube([tuple(east.map(m + 0.06, z0 + 1.05, d)) for d in (-0.13, -0.075)] + [tuple(east.map(m + 0.17, z0 + 1.05, -0.075))], 0.009, "rail", 10)
            continue
        b.block(east, a - 0.05, z + 0.05, z0 - 0.05, z0, 0.045, -0.12, "tower")
        b.block(east, a, z, z0, z1, -0.150, -0.155, "pane")
        b.block(east, a, z, z0, z1, -0.285, -0.290, "night")
        m = (a + z) / 2
        for u, v in ((a, a + 0.055), (m - 0.05, m + 0.05), (z - 0.055, z)):
            b.block(east, u, v, z0, z1, -0.115, -0.175, "wood")
        for q, w in ((z0 + 0.03, 0.06), (z1 - 0.0275, 0.055), (z0 + (z1 - z0) * 0.36, 0.026), (z0 + (z1 - z0) * 0.68, 0.026)):
            b.block(east, a, z, q - w / 2, q + w / 2, -0.125, -0.170, "wood")
    # The hood, which is one slab with the gallery's roof.
    disc = Point(MIDDLE).buffer(HOOD, quad_segs=90)
    strip = Polygon([*along(-0.16, -11.0, -2.60), (face(-2.3) - 0.1, -2.42), (face(-2.3) + STRIP, -2.08), *along(STRIP, -2.2, -11.0)]).buffer(0)
    over = disc.union(strip.difference(box(-20, -20, 0, MIDDLE[1])))
    turn = next(k for k in np.arange(20.0, 180.0, 0.25) if c[0] + HOOD * cos(radians(k)) < face(c[1] + HOOD * sin(radians(k))) + STRIP)
    joint = (c[0] + HOOD * cos(radians(turn)), c[1] + HOOD * sin(radians(turn)))
    rim = Path(("arc", MIDDLE, HOOD, 178, 360 + turn))
    line = Path.poly([joint, (face(-2.12) + STRIP, -2.12)])
    short = Path.poly([(face(MIDDLE[1]) - 0.10, MIDDLE[1]), (MIDDLE[0] - HOOD + 0.05, MIDDLE[1])])      # from the tower's corner to the round
    b.slab(over.buffer(-0.02), UNDER + 0.012, ROOF - 0.03, "wall", "edge")
    b.slab(over.buffer(-0.03).difference(Point(MIDDLE).buffer(HOOD - 0.17, quad_segs=90).symmetric_difference(disc).buffer(0.002)), ROOF - 0.032, ROOF - 0.02, "roof")
    for p in (rim, line, short):                                     # two pale bands and a fine dark line between them: the postcard of 1940
        b.block(p, 0.0, p.length, UNDER, RIM, 0.0, -0.17, "edge")
        b.profile(p, [(0.002 + 0.015 * cos(k * pi / 8), ROOF - 0.006 + 0.015 * sin(k * pi / 8)) for k in range(16)], "column")

    # The gate's wall, its white surround, and the gate.
    wall = Path.poly([tuple(leaves), GATE[1]])
    g = lambda x: (x - leaves[0]) * wall.length / (GATE[1][0] - leaves[0])
    a, z = g(JAMBS[0]), g(JAMBS[1])
    b.panel(wall, box(0, -0.42, wall.length, SOFFIT + 0.02).difference(box(a, 0.0, z, HEAD)), 0.0, -0.30, "wall", "wall", "edge", "wall")
    b.panel(wall, box(a - 0.20, -0.30, z + 0.17, HEAD + 0.22).difference(box(a, -0.5, z, HEAD)), 0.018, -0.02, "edge", "edge", "edge", "edge")
    b.block(wall, a - 0.02, z + 0.02, -0.42, 0.03, 0.06, -0.32, "stone")
    iron = lambda u, v, z0, z1, d=-0.10, w=0.012: b.block(wall, u, v, z0, z1, d, d - w, "dark")
    cross, m = 2.24, (a + z) / 2
    for u, v, z0, z1 in ((a, a + 0.035, 0.05, HEAD), (z - 0.035, z, 0.05, HEAD), (a, z, HEAD - 0.035, HEAD), (a, z, cross - 0.02, cross + 0.02), (a, z, 0.05, 0.085)):
        iron(u, v, z0, z1, -0.092, 0.028)
    for u, v in ((a + 0.045, m - 0.005), (m + 0.005, z - 0.045)):      # two leaves of upright bars
        for q in (0.115, 1.10, cross - 0.055):
            iron(u, v, q - 0.018, q + 0.018)
        n = 6
        for i in range(n + 1):
            q = u + (v - u) * i / n
            b.tube([tuple(wall.map(min(max(q, u + 0.009), v - 0.009), h, -0.106)) for h in (0.10, cross - 0.045)], 0.012 if i in (0, n) else 0.007, "dark", 8)
    half, tall = (z - a) / 2 - 0.035, HEAD - 0.035 - cross
    small = 0.20
    b.tube([tuple(wall.map(m + small * cos(radians(k)), cross + small * sin(radians(k)), -0.106)) for k in range(0, 181, 10)], 0.008, "dark", 8)
    for k in range(15, 180, 15):                                     # the rays of the fan
        u, v = cos(radians(k)), sin(radians(k))
        far = min(half / abs(u) if abs(u) > 1e-6 else 9, tall / v)
        b.tube([tuple(wall.map(m + r * u, cross + r * v, -0.106)) for r in (small, far)], 0.007, "dark", 8)
    # The face of the round shop: a door in the round, as the plan of 1934 has it, a shop front of 2.10 m, and plain wall on to the gate.
    curve = front()
    a, z = (curve.length - (-2.20 - x) * hypot(1, asbuilt.SLOPES[1]) for x in WINDOW)
    b.panel(curve, box(0, -0.60, curve.length, SOFFIT + 0.02).difference(unary_union([box(DOOR[0], SILL, DOOR[1], SILL + 3.0), box(a, SILL, z, SILL + 3.0)])), 0.0, -0.40, "wall", "wall", "wall", "wall")
    flat = Path.poly([tuple(curve.map(s, 0, -0.08))[:2] for s in DOOR])               # the frame stands flat between the jambs, 8 cm back at its ends
    for path, s, w, door, at in ((flat, 0.0, flat.length, True, -0.04), (curve, a, z - a, False, -0.12)):
        loggia.glazed(b, path, s, w, SILL, door, at, glass="pane", brass="rail")
        b.block(path, s, s + w, SILL, SILL + 3.0, at - 0.27, at - 0.275, "night")
    # The step under both, as the architects' sheet has it under the shops of the loggia: 15 cm high, a hand wider than the opening, 75 mm out.
    for u, v in (DOOR, (a, z)):
        b.block(curve, u - 0.20, v + 0.20, -0.60, SILL, 0.075, -0.385, "stone")

    # The canopy: slab, white border under it, white edge, one fine dark line, and a pale lip over that. So the postcard of 1940; the restorers' front has the top at 3.62.
    rim = edge()
    lipped(b, rim)
    line = [tuple(rim.map(q, 0, -0.016))[:2] for q in rim.cuts(0.0, rim.length)]
    ring = Point(0, 0).buffer(15.02, quad_segs=180)
    beyond = Polygon([*line, (WEST[0], 0.0), (-13.52, -12.0), (-13.52, -12.47)]).buffer(0).difference(ring)
    keep = Polygon(lid.exterior, [r for r in lid.interiors if Polygon(r).area > 50]).intersection(unary_union([ring, box(-40, 0, WEST[0], 40)]))
    slab = unary_union([keep, beyond]).buffer(0.003).buffer(-0.003).difference(hollow)
    b.slab(slab, SOFFIT, LID, "roof", "wall", "wall")
    # The border is cut from the plan of the slab, so that it closes at the two sharp corners by the palm.
    plan = Polygon([tuple(rim.map(q, 0, 0.0))[:2] for q in rim.cuts(0.0, rim.length)] + [(WEST[0], 0.0), (-13.52, -12.0), (-13.52, -12.47)]).buffer(0)
    along_it = LineString([tuple(rim.map(q, 0, 0.0))[:2] for q in rim.cuts(0.0, rim.length)]).buffer(0.334, cap_style=2, quad_segs=24)
    border = plan.buffer(0.006, join_style=2).intersection(along_it.buffer(0.001))
    b.slab(max(getattr(border, "geoms", [border]), key=lambda q: q.area), 3.355, SOFFIT, "ivory")

    # The flat roof round the ring, up to the gallery and round the stair.
    flat = roof.difference(unary_union([whole, Polygon([*along(-3.0, -10.6, -1.2), *along(RAIL, -1.2, -10.6)])]))
    flat = flat.intersection(unary_union([Point(0, 0).buffer(15.0, quad_segs=180), Polygon([(0, 0), *[ray(start + (until - start) * k / 40, 18.0) for k in range(41)]])]))          # its edge ends inside the wall
    flat = max(getattr(flat, "geoms", [flat]), key=lambda q: q.area)
    flat = max(getattr(flat, "geoms", [flat]), key=lambda q: q.area)
    b.slab(flat, heights[0], heights[-1], "roof", "ivory", "ivory")
    made = b.make(mats)
    made.matrix_world = place @ made.matrix_world
    print("MARKET STAIR corner built; the canopy's edge", round(rim.length, 2), "m, slab", round(slab.area, 1), "m2, flat roof", round(flat.area, 1), "m2,", len(wing.coords), flush=True)
    return made


def clear(shape):
    """The walk without the round that the palm at the south gate stands in."""
    return shape.difference(Point(PALM).buffer(0.62, quad_segs=24))
