"""The market at the size it was built.

The market's own file takes its ring from the plan of July 1934: columns on a circle of eighteen metres round an opening of twelve. Its tower and
loggia it takes from the survey made for the restoration (KAAF), in true metres. The two were set together as they were. Laid over the survey's ground
plan the ring comes out too small, and so do the shops round it. Four things say so, each by itself:

  - the survey's plan and its wall sections: everything but the tower and the loggia is 5.6 % larger than drawn, the wall of the ring 15.0 m from its middle
    and not 14.2;
  - two photographs of the 1930s, solved together with the tower held at its surveyed size: 5.8 %, with the tower 60 cm further west than ours;
  - the roofs as mapped from the air, which put the north wall 15.1 m from the middle and the west front where ours has it;
  - the surveyors' own model seen from above, solved in the same way: the four rings within 20 cm of the two photographs.

The photographs also give the steps of the roof, which no published section shows. The three outer ones stand lower than on the elevation of June 1934,
the lowest by some forty centimetres, and the canopy over the pavement by thirty-five. The upper rim is where it was drawn.

So the plan is drawn out by 5.8 % from the middle of the ring, except across the west wing, whose front stays on its line. Tower and loggia keep their size
and move with the survey. The top of the west wing is built anew (wing()), because the file had a thin cornice where the print of 1936, the elevation of
1934 and today's building all have a deep plain band with a line of dark red above and below it. true() gives the same for a single point, for whatever else is placed from the market's drawings."""

import re
from math import atan2, cos, degrees, radians, sin

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from shapely.geometry import LineString, Point, Polygon, box

from kit import Body, Path

SCALE, TOWER = 1.058, (-0.60, -0.42)
WALL, FRONT = -14.3, -22.9      # the ring's wall and the west front, as drawn: between them the wing gives up what the ring takes
SOUTH = -3.6                    # where the wing meets the tower
NORTH = 0.26                    # the tower's north wall stands under the edge of its roof in both photographs, not back from it
END = 0.34                      # the wing's north wall, further out than the file has it: 15.05 m from the middle, by the print, the survey and the air
# Heights as drawn, and as built. Up to 2.6 m, doors, counters and people's hands, nothing changes. Each roof keeps its thickness.
RING = [(0, 0), (2.6, 2.6), (3.555, 3.205), (3.87, 3.52), (5.72, 5.09), (6.16, 5.53), (7.07, 6.48), (7.28, 6.69), (7.62, 7.31), (7.83, 7.52), (8.02, 8.03), (30, 30.01)]
WING = [(0, 0), (2.6, 2.6), (3.555, 3.205), (3.87, 3.52), (4.87, 4.87), (30, 30)]
UPPER = [(0, 0), (4.87, 4.87), (5.93, 5.76), (6.0, 5.83), (7.55, 6.97), (7.6, 7.02), (8.2, 7.70), (8.85, 8.64), (30, 29.8)]     # the wing's windows to the west, as surveyed
BAY = [(0, 0), (5.07, 5.07), (6.08, 5.96), (6.2, 6.08), (8.2, 7.70), (8.36, 7.95), (8.5, 7.99), (30, 29.5)]
HIGH = re.compile(r"Complete upper wing$|[Uu]pper wing  /")
BOW = re.compile(r"Far (bay|curved)|Bow  /|Stair bay")
MIDDLE, WIDER = (-10.73, 13.06), 1.194          # the bay over the north stair, 1.82 m to its glass
GONE = re.compile(r"Complete upper wing roof|Upper wing roof parapet|West projecting cornice|Wing  /  topping|(rolled coping|drip bead)\.00[67]$|Bow  /|Stair bay • oxide|Far curved bay (head cap|sill)")
RIGID = re.compile(r"Arcade|KAAF|Loggia|Piazza|Portico|Cap •|Crown|(East|South|North|West) • (court|street|roof|portico)|North crown|Recessed storey|Roof  /|STR 07|Guard|T1|Terrace  /|Threshold  /|Upper roof|Upper terrace|southwest_arcade|Tower •|Tower roof")
ROUND = re.compile(r"complete_ground_plinth|outer_shop_canopy|outer canopy|southwest_arcade_and_room_terrace|Rounded stair landing|Stair canopy|circular_(roof|riser)_outer|Far curved bay floor|soffit")
LEVEL = re.compile(r"Stair \||(north|south)_curved_stair|Spindle|Boss|Shop fittings")
WINGED = re.compile(r"[Uu]pper wing|Wing|[Cc]orridor|Curved landing|Far bay|Far curved|Round low canopy|Rounded stair|Shop • (northern|southern) stair|west plaza|Stair (landing|return|canopy|bay|drum)|Stair  /|Bow  /|"
                    r"Upper disc|West projecting|market_column_14")


def plan(p):
    """Points of the drawings, but for the tower and the loggia, where they were built."""
    x, y = p[..., 0], p[..., 1]
    west = np.clip((WALL - x) / (WALL - FRONT), 0, 1)
    out = np.where(x >= WALL, x * SCALE, WALL * SCALE + west * (FRONT - WALL * SCALE) + np.minimum(x - FRONT, 0))
    beside = np.clip((-9.0 - x) / 4.0, 0, 1) * np.clip(y / SOUTH, 0, 1) * (y > -6.0)     # along the tower the wing moves with it
    return np.stack([out, y * SCALE * (1 - beside) + (y + TOWER[1]) * beside], -1)


def heights(name):
    return None if LEVEL.search(name) else BAY if BOW.search(name) else UPPER if HIGH.search(name) else WING if WINGED.search(name) else RING


def true(p, tower=False, name=""):
    """One point of the drawings as built. tower: it belongs to the tower or the loggia."""
    p = np.asarray(p, float)
    if tower:
        return (p[0] + TOWER[0], p[1] + TOWER[1], p[2])
    way = heights(name)
    return (*map(float, plan(p[:2])), float(p[2] if way is None else np.interp(p[2], *zip(*way))))


def rigid(name, low, high):
    if "Terracotta •" in name:       # copings, named alike: those of the tower and the loggia are known by where they are
        return low[2] > 17 or low[0] < -24.5
    return bool(RIGID.search(name))


def snug(p):
    """The tower's roof as wide as its walls. It hangs over the loggia to the south only: both prints, and today's photographs, show it flush on the other sides."""
    a, u = np.array((-20.25, -2.26)), np.array((5.87, 0.70)) / 5.912
    w = (p[:, :2] - a) @ u
    high = p[:, 2] > 19.1
    p[high, :2] += np.outer((w[high] - 2.956) * -0.29 / 5.912, u)


def correct(group, place):
    """Move every part of the market that stands in this collection. place: from its plan to the world."""
    to, away, count = np.array(place), np.array(place.inverted()), [0, 0]
    for o in [o for o in group.all_objects if GONE.search(o.name)]:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in group.all_objects:
        if "Context •" in o.name and "path" not in o.name and "bed" not in o.name or "Phoenix" in o.name:
            continue        # palms and shrubs are not masonry
        if o.type != "MESH":
            continue
        if o.data.users > 1:
            o.data = o.data.copy()
        me, m = o.data, np.array(o.matrix_world)
        if not len(me.vertices):
            continue
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        full = away @ m
        p = v.reshape(-1, 3).astype(float) @ full[:3, :3].T + full[:3, 3]
        if rigid(o.name, p.min(0), p.max(0)):
            if re.search(r"Roof  /|T1|Terracotta|Crown  /|Upper roof|Cap •", o.name):
                snug(p)
            else:
                far = (p[:, 1] > -2.7) & (p[:, 1] < -0.9) & (p[:, 0] > -21) & (p[:, 0] < -13.6) & (p[:, 2] > 5.0) & (p[:, 2] < 19.6)
                p[far, 1] += NORTH
            p[:, :2] += TOWER
            count[0] += 1
        elif "Shop fittings" in o.name:     # a room of furniture moves as one piece
            c = (p.min(0) + p.max(0)) / 2
            p[:, :2] += plan(c[:2]) - c[:2]
        else:
            p[:, :2] = plan(p[:, :2])
            if BOW.search(o.name):
                p[:, :2] = np.array(MIDDLE) + (p[:, :2] - MIDDLE) * WIDER
            elif HIGH.search(o.name) or "Wing ground spandrel" in o.name:
                p[p[:, 1] > 13.9, 1] += END
            way = heights(o.name)
            if way:
                p[:, 2] = np.interp(p[:, 2], *zip(*way)) + np.minimum(p[:, 2], 0)
            count[1] += 1
        back = np.linalg.inv(m) @ to
        me.vertices.foreach_set("co", (p @ back[:3, :3].T + back[:3, 3]).astype(np.float32).ravel())
        me.update()
    print("MARKET AS BUILT", count[0], "parts of the tower and loggia moved,", count[1], "drawn out", flush=True)


def bend(group, place):
    """Corners the file gives as a few long straights, drawn as the curves they stand for. Every new point lies on the curve through the old ones."""
    away, count = place.inverted(), 0
    for o in group.all_objects:
        if o.type != "MESH" or not ROUND.search(o.name) or not len(o.data.polygons):
            continue
        to = away @ o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(to)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        key = lambda v: (round(v.co.x, 3), round(v.co.y, 3))
        rim, near = {}, {}
        for e in bm.edges:                       # the outline: a level edge with an upright face on one side
            p, q = e.verts
            if abs(p.co.z - q.co.z) < 1e-3 and (p.co - q.co).length > 1e-3 and any(abs(f.normal.z) < 0.2 for f in e.link_faces):
                rim.setdefault(frozenset((key(p), key(q))), []).append(e)
        for pair in rim:
            if len(pair) == 2:
                p, q = pair
                near.setdefault(p, set()).add(q)
                near.setdefault(q, set()).add(p)
        way = lambda p, q: Vector((q[0] - p[0], q[1] - p[1]))

        def tangent(p, q):
            """The direction of the curve at p on its way to q, and how far it turns there."""
            before = near[p] - {q}
            if len(before) != 1:
                return way(p, q).normalized(), 0.0
            w, u = way(before.copy().pop(), p), way(p, q)
            turn = degrees(w.angle_signed(u, 0))
            if w.length > 2.5 * u.length:        # a long straight runs into the bend
                return w.normalized(), turn
            if u.length > 2.5 * w.length:
                return u.normalized(), turn
            return (w.normalized() * u.length + u.normalized() * w.length).normalized(), turn

        plans = []
        for pair, edges in rim.items():
            if len(pair) != 2:
                continue
            p, q = sorted(pair)
            (t0, a0), (t1, a1) = tangent(p, q), tangent(q, p)
            t1 = -t1
            chord, long = way(p, q).normalized(), way(p, q).length
            swing = degrees(abs(t0.angle_signed(chord, 0))) + degrees(abs(chord.angle_signed(t1, 0)))
            if long < 0.12 or max(abs(a0), abs(a1)) > 32 or min(abs(a0), abs(a1)) < 2 or not 3 < swing < 45:
                continue
            plans.append((p, q, t0, t1, long, max(1, min(12, int(swing / 2.5))), edges))
        for p, q, t0, t1, long, cuts, edges in plans:
            edges = [e for e in edges if e.is_valid]
            made = bmesh.ops.subdivide_edges(bm, edges=edges, cuts=cuts, use_grid_fill=True)
            P, Q = Vector(p), Vector(q)
            u = (Q - P) / long
            for v in {g for g in made["geom_inner"] if isinstance(g, bmesh.types.BMVert)}:
                here = Vector(v.co[:2])
                t = (here - P).dot(u) / long
                if not 0.001 < t < 0.999 or abs((here - P).cross(u)) > 0.002:
                    continue
                h = (P * (2 * t ** 3 - 3 * t * t + 1) + t0 * long * (t ** 3 - 2 * t * t + t) + Q * (3 * t * t - 2 * t ** 3) + t1 * long * (t ** 3 - t * t))
                v.co.x, v.co.y = h
        if plans:
            count += 1
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.transform(to.inverted())
            bm.to_mesh(o.data)
            for f in o.data.polygons:
                f.use_smooth = True
            o.data.set_sharp_from_angle(angle=radians(28))
        bm.free()
    print("MARKET CURVES", count, "parts given their curves", flush=True)


def eaves(group, place, mats, name="16 • "):
    """The tower's roof has an edge 72 cm deep under its roll (section T1 of the survey). The file gives the plate alone, 34 cm."""
    edge = np.array([(-19.25, -11.54, 20.0), (-13.38, -10.84, 20.0), (-14.38, -1.56, 20.0), (-20.25, -2.26, 20.0)])
    snug(edge)
    edge = Polygon(edge[:, :2] + TOWER)
    b = Body(name + "Tower roof • deep edge", group, 0.004)
    b.slab(edge.difference(edge.buffer(-0.13, join_style=2)), 19.13, 19.47, "tower", "tower", "tower")
    o = b.make(mats)
    o.matrix_world = place @ o.matrix_world
    return o


# The upper storey of the west wing, in true metres. Heights and places along its court side are read off the print of 1936 with the camera solved for the
# shopfronts. (0, 0) of that side is the point of its wall at y = 2.36, and ALONG runs north from it.
FOOT, CREST, FLAT = 8.04, 9.30, 8.86
WINDOWS = [(2.01, 3.46, 7.15), (4.94, 6.39, 7.15), (-2.90, -1.40, 6.79), (-5.75, -4.30, 6.79), (-6.75, -6.45, 6.79)]     # from, to, sill. The last three from today's


def outline():
    """The outer face of the wing's walls from the tower round to the tower, with the outside on the right."""
    c, r, turn = Vector((-13.11, 1.63)), 3.36, 6.28
    at = lambda a: (c.x + r * cos(radians(a)), c.y + r * sin(radians(a)))
    u = Vector((cos(radians(turn)), sin(radians(turn))))
    first, bend, corner = at(turn - 90), at(turn), (-11.21, 15.05)
    start = tuple(Vector(first) - u * 2.36)
    west = Vector((2.25, -23.36)).normalized()                       # the west front, which runs on past the tower over its balcony
    b = Vector((-20.50, -8.62))
    p, q = b - west * 0.35, b + Vector((0.994, 0.110)) * 0.35
    m = p + Vector((-west.y, west.x)) * 0.35
    a0 = degrees(atan2(p.y - m.y, p.x - m.x))
    return Path(("line", start, first), ("arc", tuple(c), r, turn - 90, turn), ("line", bend, corner), ("line", corner, (-22.79, 15.09)),
                ("line", (-22.79, 15.09), tuple(p)), ("arc", tuple(m), 0.35, a0, a0 + 90), ("line", tuple(q), (-19.62, -8.52)))


def wing(group, place, mats, name="16 • "):
    """A band 1.26 m deep right round the top, between two rolls of dark red, and the windows of the court side close up under it."""
    away = place.inverted()
    path = outline()
    n = 600
    line = LineString([tuple(path.map(path.length * i / n, 0))[:2] for i in range(n + 1)])
    corner = path.at[3]                                             # the north-east corner
    zero = line.project(Point(-9.775, 2.36)) / line.length * path.length
    east = LineString([tuple(path.map(corner * i / n, 0))[:2] for i in range(n + 1)])
    strip = LineString([tuple(path.map(max(0.05, corner * i / n), 0, -0.16))[:2] for i in range(n + 1)]).buffer(0.21, cap_style=2)
    # Out with the court side of the file, wall and windows.
    for o in [o for o in group.all_objects if o.type == "MESH" and HIGH.search(o.name)]:
        to = away @ o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(o.data)
        near = strip.buffer(0.02 if "Complete" in o.name else 0.16)
        inside = {v.index for v in bm.verts if near.contains(Point(*(to @ v.co)[:2])) and (to @ v.co).y < 15.2}
        if "Complete" in o.name:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in inside for v in f.verts)], context="FACES")
        else:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in inside], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()

    b = Body(name + "Upper wing • court side and band", group, 0.005)
    holes = [box(zero + u, sill, zero + w, FOOT - 0.02) for u, w, sill in WINDOWS]
    bay = [zero + (y - 2.36) / 0.994 for y in (MIDDLE[1] - 1.70, MIDDLE[1] + 1.70)]
    wall = box(0, 5.07, corner, 8.64)
    for h in (*holes, box(bay[0], 5.12, bay[1], 7.70)):
        wall = wall.difference(h)
    b.panel(path, wall, 0.0, -0.31, "tower", "tower", "tower", "tower")
    for (u, w, sill), wide in zip(WINDOWS, (3, 3, 3, 3, 1)):
        u, w, top = zero + u, zero + w, FOOT - 0.02
        b.block(path, u - 0.05, w + 0.05, sill - 0.05, sill, 0.04, -0.10, "tower")
        b.block(path, u, w, sill, top, -0.150, -0.155, "pane")
        for z0, z1 in ((sill, sill + 0.055), (top - 0.055, top)):
            b.block(path, u, w, z0, z1, -0.12, -0.18, "wood")
        for i in range(wide + 1):
            x = u + 0.0275 + (w - u - 0.055) * i / wide
            b.block(path, x - 0.0275, x + 0.0275, sill, top, -0.12, -0.18, "wood")
        b.block(path, u, w, top - (top - sill) * 0.42 - 0.014, top - (top - sill) * 0.42 + 0.014, -0.13, -0.17, "wood")
    # The band, its two rolls, and the roof behind it. South of the wing it goes on as the eaves of the tower's west balcony.
    out = 0.07
    b.block(path, 0.02, path.length, FOOT, CREST, out, -0.18, "wall")
    b.block(path, 0.02, path.length, CREST, CREST + 0.03, out + 0.01, -0.20, "edge")
    roll = lambda d, z, r: [(d + r * cos(radians(a)), z + r * sin(radians(a))) for a in range(0, 360, 24)]
    b.profile(path, roll(out + 0.012, CREST - 0.02, 0.055), "column", 0.02)
    b.profile(path, roll(out + 0.004, FOOT + 0.022, 0.026), "column", 0.02)
    ring = [tuple(path.map(s, 0, -0.10))[:2] for s in path.cuts(0.0, path.length)]
    roof = Polygon(ring).buffer(0)
    tower = Polygon([(x + TOWER[0], y + TOWER[1]) for x, y in ((-19.10, -11.2), (-13.70, -10.5), (-14.62, -1.9), (-20.0, -2.5))])
    b.slab(roof.difference(tower), 8.62, FLAT, "roof", "edge", "edge")
    b.slab(roof.intersection(box(-30, -30, 0, -4.05)).difference(tower), FOOT + 0.02, 8.30, "edge", "edge", "edge")
    # The roof of the bay goes up under the lower roll, pale at its edge in 1936.
    c = Point(*MIDDLE).buffer(1.99, quad_segs=32).difference(Polygon([tuple(path.map(s, 0, d))[:2] for s, d in ((bay[0] - 1, -0.05), (corner, -0.05), (corner, -3.0), (bay[0] - 1, -3.0))]))
    b.slab(c, 7.71, 7.975, "edge", "edge", "edge")
    b.slab(Point(*MIDDLE).buffer(1.93, quad_segs=32).difference(Point(*MIDDLE).buffer(1.70, quad_segs=32)).intersection(c), 5.95, 6.09, "edge", "edge", "edge")
    o = b.make(mats)
    o.matrix_world = place @ o.matrix_world
    print("MARKET WING", round(east.length, 2), "m of court side,", len(WINDOWS), "windows and a band", flush=True)
    return o
