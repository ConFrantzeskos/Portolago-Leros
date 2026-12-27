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
from math import atan2, cos, degrees, pi, radians, sin

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from kit import Body, Path

SCALE, LOGGIA = 1.058, (-0.34, -0.42)
# The tower: its south-west corner and its turn, as the file has them and as it stands. It is no plain box. The brick end is 5.63 m wide. The plaster part begins
# 2.36 m north of the south face and stands proud of the brick, 12 cm to the west and 17 cm to the east (the survey's axonometric, and all three prints).
FILE, STANDS = ((-19.13, -11.28), 6.24), ((-19.31, -11.54), 5.05)
SEAM, STEP, WIDE, PROUD = 2.2525, 2.36, 5.63, (0.12, 0.17)
WALL, FRONT = -14.3, -22.9      # the ring's wall and the west front, as drawn: between them the wing gives up what the ring takes
SOUTH = -3.6                    # where the wing meets the tower
LEDGE_DOOR = (4.14, 5.53), 0.50, (17.60, 19.47)   # from and to along the south front, how far back its glass stands, floor and head
JAMB = [(0, 0), (3.70, 3.70), (3.85, 3.99), (3.99, 4.33), (4.07, 4.41), (4.46, 4.70), (4.53, 4.77), (4.92, 5.03), (4.99, 5.10), (5.38, 5.38), (9, 9)]
MAST_OUT = -0.20                               # the flagstaff's middle from the west wall's face
_t = radians(STANDS[1])
MAST = STANDS[0][0] + MAST_OUT * cos(_t) - 8.55 * sin(_t), STANDS[0][1] + MAST_OUT * sin(_t) + 8.55 * cos(_t), 17.70, 19.00, 24.0      # where; shoe, collar, head
NORTH = 0.39                    # the tower's north wall, further out than the file has it: 9.29 m from the south face
END = 0.34                      # the wing's north wall, further out than the file has it, before wider() draws the whole wing out
# Heights as drawn, and as built. Up to 2.6 m, doors, counters and people's hands, nothing changes. Each roof keeps its thickness.
RING = [(0, 0), (2.6, 2.6), (3.555, 3.355), (3.87, 3.58), (5.72, 5.24), (6.16, 5.68), (7.07, 6.62), (7.28, 6.83), (7.62, 7.46), (7.83, 7.67), (8.02, 8.19), (30, 30.17)]
EDGES = {"upper": 0.10, "outer": 0.12}      # two of the rolls round the roofs lie further out than the scale of the plan puts them
WING = [(0, 0), (2.6, 2.6), (3.555, 3.355), (3.87, 3.58), (4.87, 4.87), (30, 30)]
UPPER = [(0, 0), (4.87, 4.87), (5.93, 5.91), (6.0, 5.98), (7.55, 7.04), (7.6, 7.09), (8.2, 7.70), (8.85, 8.64), (30, 29.8)]     # the wing's windows close up over the string, by the restorers' west front and a photograph of today
BAY = [(0, 0), (5.07, 5.07), (6.08, 5.96), (6.2, 6.08), (8.2, 7.70), (8.36, 7.95), (8.5, 7.99), (30, 29.5)]
HIGH = re.compile(r"Complete upper wing(\.\d+)?$|[Uu]pper wing  /")
BOW = re.compile(r"Far (bay|curved)|Bow  /|Stair bay")
MIDDLE, WIDER = (-10.73, 13.06), 1.09           # the floor of the bay over the north stair: its middle in the file, and how much larger
# That bay as it stands, fitted to the print of 1936 and to a photograph of today, which agree on its posts to 4 degrees: middle, glass, the round wall below it. The
# wall touches the line of the north front, as on the plan of 1934. Then where the glass begins and its posts stand, in degrees, and the foot, transom and head.
BOW_AT, BOW_GLASS, BOW_WALL = (-9.93, 13.33), 1.87, 1.98
BOW_FROM, BOW_POSTS, BOW_HEIGHTS = -57.0, (-49.6, -34.7, -19.7, -4.8, 10.2, 25.1, 40.2, 55.2, 70.3, 85.3), (5.96, 6.80, 7.645)
STRING = 5.67, 5.86, 5.97                      # the line under the windows, right round the wing: a dark roll, and its pale cap
GONE = re.compile(r"T1  /  (cantilever|inset|half)|Guard  /|Complete upper wing roof|Upper wing roof parapet|West projecting cornice|Wing  /  topping|(rolled coping|drip bead)\.00[67]$|Bow  /|Stair bay • oxide|Far curved bay (head cap|sill|glazing|mullion|opaque)|Far bay return|northern stair . rounded|Wing ground spandrel\.00[35]")
RIGID = re.compile(r"Arcade|KAAF|Loggia|Piazza|Portico|Cap •|Crown|(East|South|North|West) • (court|street|roof|portico)|North crown|Recessed storey|Roof  /|STR 07|Guard|T1|Terrace  /|Threshold  /|Upper roof|Upper terrace|southwest_arcade|Tower •|Tower roof")
LOFTY = re.compile(r"Cap •|Crown|(East|South|North|West) • (court|street|roof|portico)|North crown|Recessed storey|Roof  /|STR 07|Guard|T1|Upper roof|Upper terrace|Tower •|Tower roof|Terracotta")     # of these, what belongs to the tower
# The balcony of the tower, across from the west corner and along from the south face. The heights are the same within 3 cm on all three prints, the posts cross from two.
SLAB, RAIL, RAILS = (1.89, -1.03, 6.67, 2.70), (1.97, -0.94, 6.58, 2.62), (13.11, 13.40, 13.70)
BANDS, UNDER, TOP = (12.575, 12.775), 12.50, 12.83
POSTS = [(2.40, -0.94), (2.78, -0.94), (4.42, -0.94), (5.92, -0.94), (6.58, -0.28), (6.58, 0.90), (6.58, 2.00), (6.58, 2.29)]     # the fourth is hidden in every print: placed like the fifth
NOON = 3.27, 15.65              # the middle of the north dial, across and up, fitted to its twelve marks on the print of 1936. The other three hang at the same height within 6 cm
SOUTH = 0.40                    # the south dial hangs this much further east than in the market's file: 2.17 across from the corner, by its twelve marks on the print with the flag (2.19) and by the view from the jetty of 1944-49 (2.10)
RIM = 0.13                      # the tower's roof runs this much further north than the file has it, flush with the wall
DIAL = re.compile(r"applied hour batons|openwork hand")
BROAD = re.compile(r"Complete upper wing|[Uu]pper wing  /|Far (bay|curved)|Bow  /|Stair bay|Wing ground|northern stair . rounded|west plaza . lintel")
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
    return np.stack([out, y * SCALE * (1 - beside) + (y + LOGGIA[1]) * beside], -1)


def heights(name):
    return None if LEVEL.search(name) else BAY if BOW.search(name) else UPPER if HIGH.search(name) else WING if WINGED.search(name) else RING


def true(p, tower=False, name=""):
    """One point of the drawings as built. tower: it belongs to the tower or the loggia."""
    p = np.asarray(p, float)
    if tower:
        return tuple(map(float, stand(p[None])[0]))
    way = heights(name)
    return (*map(float, plan(p[:2])), float(p[2] if way is None else np.interp(p[2], *zip(*way))))


def rigid(name, low, high):
    if "Terracotta •" in name:       # copings, named alike: those of the tower and the loggia are known by where they are
        return low[2] > 17 or low[0] < -24.5
    return bool(RIGID.search(name))


def stand(p, name=""):
    """Points of the file's tower where the tower stands, with its step between brick and plaster."""
    turn = lambda a: np.array([[cos(radians(a)), -sin(radians(a))], [sin(radians(a)), cos(radians(a))]])
    q = (p[:, :2] - FILE[0]) @ turn(FILE[1])                       # across, from the west face, and along, from the south face
    u, v = q[:, 0].copy(), q[:, 1].copy()
    near = np.clip(u / WIDE, -0.05, 1.05)
    if DIAL.search(name):
        near = np.full(len(u), np.clip((u.min() + u.max()) / 2 / WIDE, 0, 1))
        v = v - 0.09 * (near == 1)
    q[:, 0] = np.where(v > SEAM, u - PROUD[0] * (1 - near) + PROUD[1] * near, u)
    q[:, 1] = np.where(v < 0, v, np.interp(v, (0, SEAM, 2.90, 60), (0, STEP, 2.90, 60)))
    return np.c_[q @ turn(STANDS[1]).T + STANDS[0], p[:, 2]]


def seam(o, away):
    """Cut a part of the tower where brick and plaster meet, twice, so that the step between them is square."""
    a = radians(FILE[1])
    along = Vector((-sin(a), cos(a), 0))
    to = away @ o.matrix_world
    back = to.inverted()
    v = [(to @ w.co - Vector((*FILE[0], 0))).dot(along) for w in o.data.vertices]
    if min(v) > SEAM - 0.02 or max(v) < SEAM + 0.02:
        return
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for d in (SEAM - 0.0010, SEAM + 0.0010):
        at = Vector((*FILE[0], 0)) + along * d
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=back @ at, plane_no=(back.to_3x3() @ along).normalized())
    bm.to_mesh(o.data)
    bm.free()


# The office wing is 13.3 m deep, by the survey, the satellite and the print of 1936, where the file and its scale give 11.6. Its wall towards the court stands a
# metre further east, over the ring of columns, and its west front swings out by ninety centimetres at the north end. From: the walls that scale and END give. To:
# the walls as they stand. Between them the plan is drawn like a sheet of rubber.
CURVE = ((-12.91, 2.01), 4.20, 7.5)             # of the wing's south-east corner: middle, radius, turn
CORNERS = (-10.45, 15.30), (-23.70, 15.19)      # north-east, north-west
WEST_END = -20.78, -8.27                        # where its west front runs out, past the tower: in one line with the wall below, by the restorers' ground plan


def rubber():
    arc = lambda c, r, t: [(c[0] + r * cos(radians(t + a)), c[1] + r * sin(radians(t + a))) for a in (0, -22.5, -45, -67.5, -90)]
    run = lambda a, b, n: [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    old, new = arc((-13.11, 1.63), 3.36, 6.28), arc(*CURVE)
    sets = [(old, new), (run(old[0], (-11.21, 15.05), 6)[1:], run(new[0], CORNERS[0], 6)[1:]), (run((-11.21, 15.05), (-22.79, 15.09), 5)[1:], run(*CORNERS, 5)[1:]),
            (run((-22.79, 15.09), (-20.54, -8.27), 8)[1:], run(CORNERS[1], WEST_END, 8)[1:]), ([(-15.3, -2.0), (-18.0, -5.0)], [(-15.0, -2.4), (-18.0, -5.0)])]
    a, b = (np.array([q for pair in sets for q in pair[i]]) for i in (0, 1))
    kernel = lambda p: (lambda d: np.where(d > 0, d * np.log(np.maximum(d, 1e-12)), 0))(((p[:, None] - a[None]) ** 2).sum(-1))
    n = len(a)
    M = np.zeros((n + 3, n + 3))
    M[:n, :n], M[:n, n:], M[n:, :n] = kernel(a) + np.eye(n) * 1e-4, np.c_[np.ones(n), a], np.c_[np.ones(n), a].T
    w = np.linalg.solve(M, np.r_[b - a, np.zeros((3, 2))])
    return lambda p: p + kernel(p) @ w[:n] + np.c_[np.ones(len(p)), p] @ w[n:]


def wider(p, whole):
    """Move points of the plan out with the wing. whole: a part of the wing itself. Otherwise only the ground west of the ring's wall follows its west front."""
    if whole:
        return RUBBER(p)
    old, new = -22.79 + 0.0963 * (15.09 - p[:, 1]), CORNERS[1][0] + (WEST_END[0] - CORNERS[1][0]) / (CORNERS[1][1] - WEST_END[1]) * (CORNERS[1][1] - p[:, 1])
    share = np.clip((WALL * SCALE - p[:, 0]) / (WALL * SCALE - old), 0, 1) * (p[:, 1] > -8.27)
    return p + np.c_[(new - old) * share, np.zeros(len(p))]


RUBBER = rubber()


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
        if o.type == "MESH" and LOFTY.search(o.name) and RIGID.search(o.name) and len(o.data.vertices):
            if o.data.users > 1:
                o.data = o.data.copy()
            seam(o, place.inverted())
    for o in group.all_objects:
        if "Context •" in o.name and "path" not in o.name and "bed" not in o.name or "Phoenix" in o.name:
            continue        # palms and shrubs are not masonry
        if o.type != "MESH":
            continue
        if o.data.users > 1:
            o.data = o.data.copy()
        if not len(o.data.vertices):
            continue
        me, m = o.data, np.array(o.matrix_world)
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
            if LOFTY.search(o.name) and not ("Terracotta" in o.name and p[:, 2].min() < 17):
                p = stand(p, o.name)
            else:
                p[:, :2] += LOGGIA
            count[0] += 1
        elif "Shop fittings" in o.name:     # a room of furniture moves as one piece
            c = (p.min(0) + p.max(0)) / 2
            p[:, :2] += wider(plan(c[None, :2]), False)[0] - c[:2]
        else:
            p[:, :2] = plan(p[:, :2])
            if BOW.search(o.name):
                p[:, :2] = np.array(MIDDLE) + (p[:, :2] - MIDDLE) * WIDER
            elif HIGH.search(o.name) or "Wing ground spandrel" in o.name:
                p[p[:, 1] > 13.9, 1] += END
            if BOW.search(o.name):
                p[:, :2] += np.array(BOW_AT) - MIDDLE
            else:
                p[:, :2] = wider(p[:, :2], bool(BROAD.search(o.name)))
            for which, out in EDGES.items():
                if re.search(rf"red rounded drip . {which}|circular_(riser|roof)_{which}", o.name):
                    d = np.hypot(p[:, 0], p[:, 1])
                    p[:, :2] *= np.where(d > (7.0 if which == "upper" else 14.9), 1 + out / d, 1)[:, None]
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


def foot(corners=((-19.13, -11.28), (-13.533, -10.668), (-14.53, -1.56), (-20.13, -2.18))):
    """The outline of the tower on the ground, step and all, from the four corners the file has."""
    a = np.array(corners, float)
    up = (a[3] - a[0]) / np.linalg.norm(a[3] - a[0])
    at = lambda p, d: p + up * (d - (p - np.array(FILE[0])) @ up)
    ring = np.array([a[0], a[1], at(a[1], SEAM - 0.001), at(a[1], SEAM + 0.001), a[2], a[3], at(a[0], SEAM + 0.001), at(a[0], SEAM - 0.001)])
    return Polygon(stand(np.c_[ring, np.zeros(len(ring))])[:, :2])


def staff(group, place, mats, name="16 • "):
    """The flagstaff. It isn't on the roof: it is bolted to the outside of the west wall near its north end, in a shoe two metres below the roof's edge.
    The photograph of the hotel's tower shows shoe, collar and head, and the prints of 1936 and about 1940 cross within 15 cm of the same line."""
    b = Body(name + "Tower • flagstaff on the west wall", group, 0.004)
    (x, y), (shoe, collar, head), turn = MAST[:2], MAST[2:], radians(STANDS[1])
    out = lambda d: (x + d * cos(turn), y + d * sin(turn))
    rim = lambda k: [(x + 0.075 * sin(k * pi / 8) * cos(pi * i / 8), y + 0.075 * sin(k * pi / 8) * sin(pi * i / 8), head - 0.075 * cos(k * pi / 8)) for i in range(16)]
    for k in range(8):                                   # its ball
        lo, up = rim(k), rim(k + 1)
        for i in range(16):
            j = (i + 1) % 16
            b.face([q for q, there in ((lo[i], True), (lo[j], k > 0), (up[j], True), (up[i], k < 7)) if there], "dark")
    b.tube([(x, y, shoe), (x, y, 19.95)], 0.055, "dark", 14)
    b.tube([(x, y, 19.95), (x, y, head)], 0.032, "dark", 12)
    for z, high in ((shoe, 0.28), (collar, 0.10)):
        b.tube([(x, y, z - high / 2), (x, y, z + high / 2)], 0.085, "dark", 14)
        b.tube([(*out(0.0), z), (*out(-MAST_OUT + 0.05), z)], 0.035, "dark", 10)
    o = b.make(mats)
    o.matrix_world = place @ o.matrix_world
    return o


def fine(group, away):
    """The last hand's breadths of the tower, read on the three prints and settled in its own frame."""
    hub = None
    for o in group.all_objects:
        if o.type != "MESH" or not len(o.data.vertices):
            continue
        cap = re.search(r"T1  /  projecting|Terracotta •|Tower roof • deep|Roof  /  mineral", o.name)
        dial = "North • roof" in o.name and DIAL.search(o.name)
        south = "South • street" in o.name and DIAL.search(o.name)
        lintel, light = re.search(r"(East • court|South • street)  /  frames", o.name), "North crown  /" in o.name
        roof = re.search(r"North • roof  /  (frames|shaft core)", o.name)
        if not (cap or dial or south or lintel or light or roof):
            continue
        to = away @ o.matrix_world
        back = to.inverted()
        p = [to @ v.co for v in o.data.vertices]
        if cap and min(q.z for q in p) < 19:                   # copings of the loggia, which bear the same name
            continue
        if dial and hub is None:
            marks = next(q for q in group.all_objects if "North • roof  /  12 applied" in q.name)
            w = [away @ marks.matrix_world @ v.co for v in marks.data.vertices]
            hub = [(min(c) + max(c)) / 2 for c in (([q.x for q in w]), ([q.z for q in w]))]
            size = 1.34 / ((max(q.z for q in w) - min(q.z for q in w)) / 2)
        for v, q in zip(o.data.vertices, p):
            if cap and q.y > 8.8:
                q.y += RIM
            elif dial:
                q.x, q.z = NOON[0] + (q.x - hub[0]) * size, NOON[1] + (q.z - hub[1]) * size
            elif south:
                q.x += SOUTH
            elif roof and 4.2 < q.x < 5.45 and 8.7 < q.z < 11.1:   # the door on to the roof of the wing, by today's photograph from the north-east: the old print can't tell
                q.x, q.z = q.x - 0.46, 11.41 if q.z > 10.94 else q.z + 0.42 * max(0, q.z - 8.90) / 2.09
            elif lintel and 15.40 < q.z < 15.50:               # the white band over the corner opening, 22 cm deep
                q.z = 15.54
            elif light and 0.5 < q.x < 1.85 and 17.95 < q.z < 18.95:
                q.x, q.z = 0.95 + (q.x - 0.55) * 0.84, q.z + 0.08
            else:
                continue
            v.co = back @ q
        o.data.update()


def balcony(group, place, mats, name="16 • "):
    """The balcony of the tower: a slab with two rounded bands round its edge and a groove between them, three rails and their posts."""
    here = place @ Matrix.Translation((*STANDS[0], 0)) @ Matrix.Rotation(radians(STANDS[1]), 4, "Z")
    b = Body(name + "Tower • corner balcony", group, 0.003)
    wall = PROUD[1] + WIDE

    def way(x0, y0, x1, y1, r):
        """From the south wall round the corners to the wall in the east, with the outside on the right."""
        return Path(("line", (x0, 0.05), (x0, y0 + r)), ("arc", (x0 + r, y0 + r), r, 180, 270), ("line", (x0 + r, y0), (x1 - r, y0)), ("arc", (x1 - r, y0 + r), r, 270, 360),
                    ("line", (x1, y0 + r), (x1, y1 - r)), ("arc", (x1 - r, y1 - r), r, 0, 90), ("line", (x1 - r, y1), (wall - 0.05, y1)))
    x0, y0, x1, y1 = SLAB
    out = 0.055                                      # the bands stand out by their radius
    edge = way(x0 + out, y0 + out, x1 - out, y1 - out, 0.07)
    ring = Polygon([tuple(edge.map(s, 0))[:2] for s in edge.cuts(0, edge.length, 0.4)] + [(wall - 0.05, 0.05)]).buffer(0)
    b.slab(ring.difference(box(0.05, 0.02, WIDE - 0.02, 2.36).union(box(0.05, 2.36, wall - 0.02, 9))), UNDER + 0.02, TOP - 0.015, "edge")
    b.slab(ring.buffer(-0.10, join_style=2).difference(box(0.05, 0.02, WIDE - 0.02, 2.36).union(box(0.05, 2.36, wall - 0.02, 9))), UNDER, UNDER + 0.03, "wall")
    for z in BANDS:
        b.profile(edge, [(-0.02, z - out), *((out * cos(radians(a)), z + out * sin(radians(a))) for a in range(-90, 91, 15)), (-0.02, z + out)], "edge")
    line = way(*RAIL, 0.10)
    for z in RAILS:
        b.tube([tuple(line.map(s, z)) for s in line.cuts(0, line.length, 0.35)], 0.019, "rail", 10)
    for x, y in POSTS:
        b.tube([(x, y, TOP - 0.03), (x, y, RAILS[-1])], 0.021, "rail", 10)
        b.tube([(x, y, TOP - 0.02), (x, y, TOP + 0.02)], 0.038, "rail", 12)
    # Sills of the slit in the east wall and of the light high in the north wall: each a slab with its shadow under it.
    b.slab(box(wall - 0.05, 5.84, wall + 0.05, 6.27), 13.82, 13.94, "tower")
    b.slab(box(0.88, 9.24, 2.05, 9.34), 17.98, 18.08, "tower")
    o = b.make(mats)
    o.matrix_world = here
    return o


def openings(group, place, mats, name="16 • "):
    """Three openings of the tower, by the photograph of the hotel's tower and the print of about 1940 together, in the tower's own frame: across its south front from the
    west corner, and along to the north. The doorway to the ledge under the roof stands at the east end, its glass half a metre back; the file has a broad light in
    the middle there, which no print shows. The west jamb of the corner opening is a hand's breadth further east and wider. The tall west window is 15 cm further south."""
    here = Matrix.Translation((*STANDS[0], 0)) @ Matrix.Rotation(radians(STANDS[1]), 4, "Z")
    away, paint = here.inverted() @ place.inverted(), {}
    fine(group, away)
    for o in [o for o in group.all_objects if o.type == "MESH" and len(o.data.vertices)]:
        light, south, west = "returns and upper light" in o.name, "South • street  /  frames" in o.name, "West • portico" in o.name
        if not (light or south or west):
            continue
        to = away @ o.matrix_world
        back = to.inverted()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if light:                                         # only the west return stays
            paint = {m.name.split()[-1]: m for m in o.data.materials}
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if any((to @ e.verts[0].co).x > 0.36 or (to @ e.verts[1].co).x > 0.36 for e in v.link_edges) or (to @ v.co).x > 0.36], context="VERTS")
            seen = [v for v in bm.verts if len(v.link_faces) == 0]
            bmesh.ops.delete(bm, geom=seen, context="VERTS")
        for v in bm.verts:
            q = to @ v.co
            if south and q.z > 12.80:
                q.x = float(np.interp(q.x, *zip(*JAMB)))
            elif west and q.z > 9.60 and 6.40 < q.y < 8.80:
                q.y -= 0.15
            else:
                continue
            v.co = back @ q
        bm.to_mesh(o.data)
        bm.free()
    if not paint:
        raise SystemExit("The storey under the tower's roof isn't in the file any more.")
    (a0, a1), deep, (z0, z1) = LEDGE_DOOR
    b = Body(name + "Tower • doorway to the ledge under the roof", group, 0.006)
    b.slab(box(0.30, 2.33, a0, 2.33 + deep), z0, z1, "ochre")
    b.slab(box(a1, 2.36, 5.84, 2.33 + deep).union(box(5.30, 2.33 + deep, 5.84, 8.93)), z0, z1, "ivory")
    y = 2.33 + deep
    bar = lambda x0, x1, w0, w1: b.slab(box(x0, y - 0.06, x1, y), w0, w1, "wood")
    b.slab(box(a0, y - 0.035, a1, y - 0.025), z0, z1, "pane")
    half = (a0 + a1) / 2
    for x0, x1 in ((a0, half - 0.004), (half + 0.004, a1)):          # two leaves
        bar(x0, x0 + 0.075, z0, z1 - 0.02)
        bar(x1 - 0.075, x1, z0, z1 - 0.02)
        for w0, w1 in ((z0, z0 + 0.22), (z0 + 0.92, z0 + 0.98), (z1 - 0.10, z1 - 0.02)):
            bar(x0 + 0.075, x1 - 0.075, w0, w1)
    o = b.make(dict(mats, ochre=paint["ochre"], ivory=paint["ivory"]))
    o.matrix_world = place @ here
    return o


def eaves(group, place, mats, name="16 • "):
    """The tower's roof has a deep edge under its roll: 72 cm in section T1 of the survey, 63 on the prints of the 1930s. The file gives the plate alone, 34 cm."""
    edge = np.array([(-19.25, -11.54, 20.0), (-13.38, -10.84, 20.0), (-14.38, -1.56, 20.0), (-20.25, -2.26, 20.0)])
    snug(edge)
    edge = foot(edge[:, :2])
    b = Body(name + "Tower roof • deep edge", group, 0.004)
    b.slab(edge.difference(edge.buffer(-0.13, join_style=2)), 19.22, 19.47, "tower", "tower", "tower")
    o = b.make(mats)
    o.matrix_world = place @ o.matrix_world
    return o


# The upper storey of the west wing, in true metres. Heights and places along its court side are read off the print of 1936 with the camera solved for the
# shopfronts. (0, 0) of that side is the point of its wall 12.85 m from the north-east corner, and ALONG runs north from it.
FOOT, CREST, FLAT = 8.05, 9.43, 8.97
WINDOWS = [(1.96, 3.46, 7.12), (4.97, 6.46, 7.12), (-2.90, -1.40, 6.79), (-5.75, -4.30, 6.79), (-6.75, -6.45, 6.79)]     # from, to, sill. The last three from today's


def outline():
    """The outer face of the wing's walls from the tower round to the tower, with the outside on the right."""
    (c, r, turn), (corner, far) = CURVE, CORNERS
    c = Vector(c)
    at = lambda a: (c.x + r * cos(radians(a)), c.y + r * sin(radians(a)))
    u = Vector((cos(radians(turn)), sin(radians(turn))))
    first, bend = at(turn - 90), at(turn)
    start = tuple(Vector(first) - u * 2.36)
    west = (Vector(WEST_END) - Vector(far)).normalized()        # the west front, which runs on past the tower over its balcony
    b = Vector((-20.74, -8.62))
    p, q = b - west * 0.35, b + Vector((0.994, 0.110)) * 0.35
    m = p + Vector((-west.y, west.x)) * 0.35
    a0 = degrees(atan2(p.y - m.y, p.x - m.x))
    return Path(("line", start, first), ("arc", tuple(c), r, turn - 90, turn), ("line", bend, corner), ("line", corner, far),
                ("line", far, tuple(p)), ("arc", tuple(m), 0.35, a0, a0 + 90), ("line", tuple(q), (-19.62, -8.52)))


def bow(b, line):
    """The wall between the canopy and the windows, the string along its top, and the glazed bay over the north stair. The string runs without a break from the round wall of the
    stair along the north front and the west one to the loggia, whose parapet has the same height: so the elevations of 1934, the restorers' and a photograph of today."""
    (x, y), r, wall = BOW_AT, BOW_GLASS, BOW_WALL
    (a, z), far = CORNERS[0], CORNERS[1]
    slope = (far[1] - z) / (far[0] - a)
    north = lambda u: z + slope * (u - a)
    c = (x, north(x) - wall)
    u = (Vector(WEST_END) - Vector(far)).normalized()
    end = Vector(far) + u * ((-4.72 - far[1]) / u.y)
    belt = Path(("arc", c, wall, -100, 90), ("line", (c[0], c[1] + wall), far), ("line", far, tuple(end)))
    low, high, cap = STRING
    b.block(belt, 0.0, belt.length, 3.40, low + 0.03, 0.0, -0.28, "wall")
    b.block(belt, 0.0, belt.length, low + 0.03, cap - 0.03, 0.0, -0.28, "edge")
    h = high - low
    b.profile(belt, [(-0.05, low), (0.0, low), *[(0.075 * sin(pi * i / 10), low + h * (1 - cos(pi * i / 10)) / 2) for i in range(1, 10)], (0.0, high), (-0.05, high)], "column")
    b.profile(belt, [(-0.29, high - 0.01), (0.10, high - 0.01), (0.115, high + 0.02), (0.10, cap - 0.015), (0.0, cap), (-0.29, cap)], "edge")
    # The band under the roof comes down at the north-west corner as a strip 1.45 m wide on either side.
    k = belt.at[2]
    b.block(belt, k - 1.45, k + 1.45, cap - 0.01, FOOT + 0.01, 0.045, -0.05, "tower")
    # The bay: glass between posts of 7 cm from the foot to the head, one transom, and a flat roof 20 cm deep.
    foot, middle, head = BOW_HEIGHTS
    top = north(a) - y                                         # the glass comes round to the north front just inside its line
    pane = Path(("arc", (x, y), r, BOW_FROM, 90), ("line", (x, y + r), (a + 0.02, y + r)))
    s = lambda t: radians(t - BOW_FROM) * r
    full = pane.length
    b.block(pane, 0.0, full, foot, head, -0.045, -0.050, "pane")
    for z0, z1, d in ((foot - 0.02, foot + 0.06, 0.01), (middle - 0.0225, middle + 0.0225, -0.01), (head - 0.06, head + 0.01, 0.0)):
        b.block(pane, 0.0, full, z0, z1, d, -0.085, "wood")
    for at in (0.035, *map(s, BOW_POSTS), full - 0.035):
        b.block(pane, at - 0.035, at + 0.035, foot, head, 0.005, -0.09, "wood")
    line = [tuple(pane.map(q, 0, 0.0))[:2] for q in pane.cuts(0.0, full)]
    first = line[0]
    inside = [(a - 0.35, y + r), (a - 0.35, y - r - 0.1), (first[0], first[1])]
    room = Polygon([*line, *inside]).buffer(0)
    south = Path(("arc", (x, y), r, -100, BOW_FROM))           # its south end is wall
    b.block(south, 0.0, south.length, cap - 0.02, head + 0.02, 0.0, -0.15, "tower")
    lid = unary_union([room, Polygon([tuple(south.map(q, 0, 0.0))[:2] for q in south.cuts(0.0, south.length)] + [(a - 0.35, y), (a - 0.35, y - r)]).buffer(0)])
    lid = lid.buffer(0.06, quad_segs=24).difference(box(-30, north(a) + 0.13, 0, 40)).difference(box(-30, -30, a - 0.30, 40))
    b.slab(lid, head, head + 0.205, "edge", "edge", "edge")
    b.slab(lid.buffer(0.012), head + 0.16, head + 0.195, "column", "column", "column")
    b.block(belt, belt.at[1] + (x - a) - 0.005, belt.at[1] + (x - a) + 0.33, cap - 0.02, head + 0.4, 0.0, -0.30, "tower")      # the wall it ends against
    print("MARKET BAY", round(top - r, 3), "m between its glass and the line of the front", flush=True)
    # The terrace over the loggia goes on round the corner to the wing in a quarter circle, on the plan of 1934 and on the restorers'. They have an open rail on it;
    # (inferred) that it was like the one on the tower.
    x0, y0, y1 = -22.86, -4.60, -2.97
    wall = Vector(far) + u * ((y1 - far[1]) / u.y)
    rim = Path(("line", (wall.x, y1), (x0 + 1.0, y1)), ("arc", (x0 + 1.0, y1 - 1.0), 1.0, 90, 180), ("line", (x0, y1 - 1.0), (x0, y0)))
    edge = [tuple(rim.map(q, 0, 0.0))[:2] for q in rim.cuts(0.0, rim.length)]
    b.slab(Polygon([*edge, (wall.x + 0.6, y0), (wall.x + 0.2, y1)]).buffer(0), 4.83, 5.08, "edge", "edge", "wall")
    for z, w in ((5.28, 0.016), (5.49, 0.016), (5.70, 0.016), (5.92, 0.022)):
        b.tube([tuple(rim.map(q, z, -0.06)) for q in rim.cuts(0.0, rim.length)], w, "rail", 10)
    for at in (0.05, 0.62, rim.length / 2, rim.length - 0.75, rim.length - 0.10):
        b.tube([tuple(rim.map(at, 5.07, -0.06)), tuple(rim.map(at, 5.92, -0.06))], 0.018, "rail", 10)


def wing(group, place, mats, name="16 • "):
    """A band 1.26 m deep right round the top, between two rolls of dark red, and the windows of the court side close up under it."""
    away = place.inverted()
    path = outline()
    n = 600
    line = LineString([tuple(path.map(path.length * i / n, 0))[:2] for i in range(n + 1)])
    corner = path.at[3]                                             # the north-east corner
    zero = corner - 12.85
    east = LineString([tuple(path.map(corner * i / n, 0))[:2] for i in range(n + 1)])
    strip = LineString([tuple(path.map(max(0.05, corner * i / n), 0, -0.16))[:2] for i in range(n + 1)]).buffer(0.21, cap_style=2)
    # Out with the court side of the file, wall and windows.
    for o in [o for o in group.all_objects if o.type == "MESH" and HIGH.search(o.name)]:
        to = away @ o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(o.data)
        near = strip.buffer(0.02 if "Complete" in o.name else 0.16)
        inside = {v.index for v in bm.verts if near.contains(Point(*(to @ v.co)[:2])) and (to @ v.co).y < 15.42}
        if "Complete" in o.name:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in inside for v in f.verts)], context="FACES")
        else:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in inside], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()

    # The file's floor ran out through the wall and showed there as a ledge.
    room = Polygon([tuple(path.map(s, 0, -0.12))[:2] for s in path.cuts(0.0, path.length)]).buffer(0)
    for o in [o for o in group.all_objects if o.type == "MESH" and "Complete upper wing floor" in o.name]:
        to = away @ o.matrix_world
        back = to.inverted()
        for w in o.data.vertices:
            p = to @ w.co
            if p.x < -11.5 and p.y > -4.6 and not room.contains(Point(p.x, p.y)):
                q = room.exterior.interpolate(room.exterior.project(Point(p.x, p.y)))
                w.co = back @ Vector((q.x, q.y, p.z))
    b = Body(name + "Upper wing • court side and band", group, 0.005)
    holes = [box(zero + u, sill, zero + w, FOOT - 0.02) for u, w, sill in WINDOWS]
    bay = [line.project(Point(BOW_AT[0], BOW_AT[1] - BOW_GLASS + 0.10)) / line.length * path.length, corner + 1.0]
    wall = box(0, 5.07, corner, 8.64)
    for h in (*holes, box(bay[0], 5.12, bay[1], BOW_HEIGHTS[2])):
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
    b.profile(path, roll(out - 0.012, CREST - 0.075, 0.09), "column", 0.02)
    b.profile(path, roll(out - 0.010, FOOT - 0.04, 0.048), "column", 0.02)
    ring = [tuple(path.map(s, 0, -0.10))[:2] for s in path.cuts(0.0, path.length)]
    roof = Polygon(ring).buffer(0)
    tower = foot().buffer(-0.05, join_style=2)
    b.slab(roof.difference(tower), 8.62, FLAT, "roof", "edge", "edge")
    b.slab(roof.intersection(box(-30, -30, 0, -4.05)).difference(tower), FOOT + 0.02, 8.30, "edge", "edge", "edge")
    bow(b, line)
    o = b.make(mats)
    o.matrix_world = place @ o.matrix_world
    print("MARKET WING", round(east.length, 2), "m of court side,", len(WINDOWS), "windows and a band", flush=True)
    return o
