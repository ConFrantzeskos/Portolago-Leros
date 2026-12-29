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
from math import atan2, cos, degrees, hypot, pi, radians, sin

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import kit
from kit import Body, Path

SCALE, LOGGIA = 1.058, (-0.34, -0.42)
# The walls of the shops, in true metres: x of the face to the east, y of it to the south and to the north, and how far the canopy stands out to the south, east and west. These
# lines and the place of the tower come from one solution of everything at once: five prints of 1935 to 1940, three pictures of today from the air, and the drawings
# (the restorers' plan and axonometrics). Whichever picture is left out, no mark along the shops moves by more than 16 cm; one standard error is about 10.
SLOPES = 0.0885, 0.0570
EAST = lambda y: 15.072 - SLOPES[0] * y
STREET = lambda x: -15.332 - SLOPES[1] * x
BACK, OVER = 15.25, 1.52
NORTHWARD = 1.25                # the canopy to the north, where it stands out less: the drone picture of 2024 to 5 cm, and the air photograph of 1940 asks for no more


def corner(out=0.0):
    """Where the lines of the south and the east front meet, or lines as far out from them."""
    a, b = SLOPES
    e, s = EAST(0) + out * hypot(1, a), STREET(0) - out * hypot(1, b)
    x = (e - a * s) / (1 - a * b)
    return x, s - b * x

# The tower: its south-west corner and its turn, as the file has them and as it stands. It is no plain box. The brick end is 5.63 m wide. The plaster part begins
# 2.36 m north of the south face and stands proud of the brick, 12 cm to the west and 17 cm to the east (the survey's axonometric, and all three prints).
FILE, STANDS = ((-19.13, -11.28), 6.24), ((-19.28, -11.80), 6.09)
def ride(x, y, was=((-19.30, -11.75), 5.95)):
    """What was measured against the tower while it was thought to stand a hand's breadth off, carried with it."""
    t, u, w = radians(STANDS[1] - was[1]), x - was[0][0], y - was[0][1]
    return STANDS[0][0] + u * cos(t) - w * sin(t), STANDS[0][1] + u * sin(t) + w * cos(t)


SEAM, STEP, WIDE, PROUD = 2.2525, 2.36, 5.63, (0.12, 0.17)
WALL, FRONT = -14.3, -22.9      # the ring's wall and the west front, as drawn: between them the wing gives up what the ring takes
WING_FROM = -3.6                # where the wing meets the tower
# The two arched doors from the tower to the loggia's terrace, 0.90 m wide with their heads at 8.38: the middle, the spring and half the width, and what the file has. The plan
# of 1934 writes 0.90 by 3.50. The photograph of the 1930s from the piazza (AIAL, panel 12) has the west one from 0.72 to 1.62 m from the corner, a photograph of today from
# 0.73 to 1.61. The heads: today's 8.29, on the drone's picture and the municipality's elevation, each set by the window above, 8.44 and 8.51, on panel 12 8.44.
ARCHES = {"South": ((1.09, 7.93, 0.45), (1.107, 8.10, 0.50)), "West": ((1.15, 7.93, 0.45), (1.150, 7.95, 0.57))}
LINING = 0.145                                          # the brick round them, seen from the front
LEDGE_DOOR = (4.14, 5.53), 0.50, (17.60, 19.47)   # from and to along the south front, how far back its glass stands, floor and head
JAMB = [(0, 0), (3.70, 3.70), (3.85, 3.99), (3.99, 4.33), (4.07, 4.41), (4.46, 4.70), (4.53, 4.77), (4.92, 5.03), (4.99, 5.10), (5.38, 5.38), (9, 9)]
MAST_OUT = -0.20                               # the flagstaff's middle from the west wall's face
_t = radians(STANDS[1])
MAST = STANDS[0][0] + MAST_OUT * cos(_t) - 8.43 * sin(_t), STANDS[0][1] + MAST_OUT * sin(_t) + 8.43 * cos(_t), 17.70, 19.00, 24.0      # where; shoe, collar, head
NORTH = 0.39                    # the tower's north wall, further out than the file has it: 9.29 m from the south face
END = 0.34                      # the wing's north wall, further out than the file has it, before wider() draws the whole wing out
# Heights as drawn, and as built. Up to 2.6 m, doors, counters and people's hands, nothing changes. Each roof keeps its thickness.
RING = [(0, 0), (2.6, 2.6), (3.555, 3.355), (3.87, 3.58), (5.72, 5.12), (5.92, 5.26), (6.03, 5.55), (6.16, 5.68), (7.07, 6.62), (7.28, 6.83), (7.62, 7.46), (7.83, 7.67), (8.02, 8.19), (30, 30.17)]
SLOPE = {"middle": (7.53, 9.65, 0.28), "upper": (6.35, 7.84, 0.30)}      # the two stepped roofs rise inwards, by the section of July 1934 and today's photographs from the air and from the court: from, to, by how much
EDGES = {"upper": 0.10, "outer": 0.12}      # two of the rolls round the roofs lie further out than the scale of the plan puts them: in the solution of eight pictures their edges come to 7.9 and 15.3 m from the middle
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
NOON = 3.27, 15.65              # the middle of the north dial, across and up, fitted to its twelve marks on the print of 1936. Today it hangs 0.4 m further west, in the middle of the wall: two photographs from the air. The other three hang at the same height within 6 cm
FACE = 4.55, 15.66, 1.335         # the west dial: its middle, along and up, and the reach of its marks, by the twelve of them on the postcard of the west front
DIAL_EAST = 0.40                # the south dial hangs this much further east than in the market's file: 2.17 across from the corner, by its twelve marks on the print with the flag (2.19) and by the view from the jetty of 1944-49 (2.10)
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
    beside = np.clip((-9.0 - x) / 4.0, 0, 1) * np.clip(y / WING_FROM, 0, 1) * (y > -6.0)     # along the tower the wing moves with it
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
            for which, (inner, outer, up) in SLOPE.items():
                rise = up * np.clip((outer - np.hypot(p[:, 0], p[:, 1])) / (outer - inner), 0, 1)
                if f"circular_roof_{which}" in o.name:
                    p[:, 2] += rise
                elif f"circular_riser_{ {'middle': 'upper', 'upper': 'inner'}[which]}" in o.name:      # the wall that stands on it
                    low = p[:, 2] < (p[:, 2].min() + p[:, 2].max()) / 2
                    p[low, 2] += rise[low] - 0.04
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
    along = np.array((-sin(radians(FILE[1])), cos(radians(FILE[1]))))          # the way stand() measures, so that the two points fall on either side of the seam
    at = lambda p, d: p + up * ((d - (p - np.array(FILE[0])) @ along) / (up @ along))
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
    b.tube([(x, y, shoe), (x, y, 19.95)], 0.035, "dark", 14)
    b.tube([(x, y, 19.95), (x, y, head)], 0.020, "dark", 12)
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
                q.x += DIAL_EAST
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
    b.slab(box(wall - 0.05, 5.80, wall + 0.05, 6.23), 13.76, 13.87, "tower")
    b.slab(box(0.88, 9.24, 2.05, 9.34), 17.98, 18.08, "tower")
    o = b.make(mats)
    o.matrix_world = here
    return o


def openings(group, place, mats, name="16 • "):
    """Three openings of the tower, by the photograph of the hotel's tower and the print of about 1940 together, in the tower's own frame: across its south front from the
    west corner, and along to the north. The doorway to the ledge under the roof stands at the east end, its glass half a metre back; the file has a broad light in
    the middle there, which no print shows. The west jamb of the corner opening is a hand's breadth further east and wider. The west wall has a function of its own."""
    here = Matrix.Translation((*STANDS[0], 0)) @ Matrix.Rotation(radians(STANDS[1]), 4, "Z")
    away, paint = here.inverted() @ place.inverted(), {}
    fine(group, away)
    for o in [o for o in group.all_objects if o.type == "MESH" and len(o.data.vertices)]:
        light, south = "returns and upper light" in o.name, "South • street  /  frames" in o.name
        if not (light or south):
            continue
        to = away @ o.matrix_world
        back = to.inverted()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if light:                                         # only the west return stays
            paint = {m.name.split()[-1]: m for m in o.data.materials}
            for k, m in enumerate(o.data.materials):          # the recess under the roof is white on every print of the 1930s, and today: the ochre is the file's
                if m.name.endswith("ochre"):
                    o.data.materials[k] = mats["tower"]
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if any((to @ e.verts[0].co).x > 0.36 or (to @ e.verts[1].co).x > 0.36 for e in v.link_edges) or (to @ v.co).x > 0.36], context="VERTS")
            seen = [v for v in bm.verts if len(v.link_faces) == 0]
            bmesh.ops.delete(bm, geom=seen, context="VERTS")
        for v in bm.verts:
            q = to @ v.co
            if south and q.z > 12.80:
                q.x = float(np.interp(q.x, *zip(*JAMB)))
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
    # Its east side runs on in the wall below, which is a little aslant to the tower's axis; built square it stood out over the wall by up to 4 cm, a ledge that no print has.
    out = lambda y: 5.7965 + 0.00657 * (y - 2.361)
    b.slab(Polygon([(a1, 2.36), (out(2.36), 2.36), (out(8.93), 8.93), (5.30, 8.93), (5.30, 2.33 + deep), (a1, 2.33 + deep)]), z0, z1, "ivory")
    y = 2.33 + deep
    bar = lambda x0, x1, w0, w1: b.slab(box(x0, y - 0.06, x1, y), w0, w1, "wood")
    b.slab(box(a0, y - 0.035, a1, y - 0.025), z0, z1, "pane")
    half = (a0 + a1) / 2
    for x0, x1 in ((a0, half - 0.004), (half + 0.004, a1)):          # two leaves
        bar(x0, x0 + 0.075, z0, z1 - 0.02)
        bar(x1 - 0.075, x1, z0, z1 - 0.02)
        for w0, w1 in ((z0, z0 + 0.22), (z0 + 0.92, z0 + 0.98), (z1 - 0.10, z1 - 0.02)):
            bar(x0 + 0.075, x1 - 0.075, w0, w1)
    o = b.make(dict(mats, ochre=mats["tower"], ivory=mats["tower"]))
    o.matrix_world = place @ here
    joint(group, place @ here, z0)
    heads(group, place @ here, name)
    west(group, place @ here, mats, name)
    return o


def joint(group, here, z):
    """The wall under the tower's roof stands on the wall below, flush, and the plaster runs over the joint. The file rounds the lower edge of the upper wall, which drew
    a dark line round the tower; the rounding is cut off and the wall brought straight down."""
    away = here.inverted()
    for o in [o for o in group.all_objects if o.type == "MESH" and re.search(r"Recessed storey|North crown|doorway to the ledge", o.name)]:
        to = away @ o.matrix_world
        back = to.inverted()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        low = {v for v in bm.verts if z - 0.004 < (to @ v.co).z < z + 0.0125}
        ends = [e for e in bm.edges if (e.verts[0] in low) != (e.verts[1] in low) and max((to @ v.co).z for v in e.verts) > z + 0.3]
        for e in ends:                                   # an upright edge comes straight down from its upper end
            foot = min(e.verts, key=lambda v: (to @ v.co).z)
            p = to @ foot.co
            foot.co = back @ Vector((p.x, p.y, z))
        done = {v for e in ends for v in e.verts if v in low}
        for v in low - done:                                 # and the rest of the rounding closes up against it
            p = to @ v.co
            near = min((to @ q.co for q in done), key=lambda q: (q - p).length, default=None)
            if near is not None and (near - p).length < 0.02:
                v.co = back @ near
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
        bm.to_mesh(o.data)
        bm.free()
        kit.light(o.data)


def outlets(group, place, mats, name):
    """The five spouts that drain the flat roof through the wall over the canopy, a hand's breadth under the coping. Three show on the postcard of October 1940, one of them on
    the print with the flag too, three on the print of 1936; and today's downpipes hang from the places of three. The sight lines of two prints meet in the wall's face, so
    they are holes flush with the plaster and not pipes standing out of it. On the upper rings there are none."""
    b = Body(name + "Court • spouts of the flat roof", group, 0.002)
    for a, z in ((-53.8, 5.26), (-19.8, 5.30), (11.35, 5.32), (43.5, 5.25), (77.1, 5.26)):
        a = radians(a)
        at = lambda r: (r * cos(a), r * sin(a), z)
        b.tube([at(15.10), at(15.232)], 0.058, "dark", 16)
    o = b.make(mats)
    o.matrix_world = place @ o.matrix_world
    return o


def heads(group, here, name):
    """The brick round the two arched windows of the tower. The file stops its courses short of the arch in steps, and the plaster shows between them: a mason cuts his
    bricks to the arch. And the course on end that closes the wall at the top is the darkest thing on it, on the prints of 1936 and 1940 and on the one with the flag."""
    away = here.inverted()
    def tone(m):
        return max(sum(s.default_value[:3]) for n in m.node_tree.nodes if n.type == "MIX" for s in n.inputs if s.type == "RGBA" and not s.is_linked)
    for o in [o for o in group.all_objects if o.type == "MESH" and "bonded clay" in o.name and any(w in o.name for w in ("South • street", "West • portico", "East • court"))]:
        to = away @ o.matrix_world
        p = np.array([to @ v.co for v in o.data.vertices])
        order = sorted((k for k, m in enumerate(o.data.materials) if m.name.startswith("Brick ")), key=lambda k: tone(o.data.materials[k]))
        for f in o.data.polygons:
            if p[f.vertices[0], 2] > 17.45 and o.data.materials[f.material_index].name.startswith("Brick "):
                f.material_index = order[f.index // 6 % 2]
        if "South" not in o.name:                                 # at the two corners the south wall's bricks close the top: the others lie in the same place
            bm, twice = bmesh.new(), []
            bm.from_mesh(o.data)
            seen = set()
            for v in bm.verts:
                if v in seen or (to @ v.co).z < 17.40:
                    continue
                one, todo = {v}, [v]
                while todo:
                    for e in todo.pop().link_edges:
                        for q in e.verts:
                            if q not in one:
                                one.add(q)
                                todo.append(q)
                seen |= one
                if len(one) < 200 and sum((to @ q.co).y for q in one) / len(one) < 0.30:
                    twice += one
            bmesh.ops.delete(bm, geom=twice, context="VERTS")
            bm.to_mesh(o.data)
            bm.free()
    for side in ARCHES:
        arch(group, here, side, name)


def arch(group, here, side, name):
    """One of the two arched doors set to its size, and the courses of the wall laid up to it again, each cut to the arch."""
    import loggia
    (mid, spring, half), (mid0, spring0, half0) = ARCHES[side]
    a, sign, sill, reach = (0, 1, 5.18, half + LINING + 0.004) if side == "South" else (1, -1, 5.18, half + LINING + 0.004)
    away = here.inverted()

    def fit(p):
        """A point of the file's door in the new one: the brick round it keeps its width."""
        d, z = p[a] - mid0, p[2]
        r = abs(d) if z <= spring0 else hypot(d, z - spring0)
        k = (half / half0 if r < half0 else (r - half0 + half) / r) if r > 1e-6 else 1.0
        q = p.copy()
        q[a] = mid + d * k
        q[2] = spring + (z - spring0) * k if z > spring0 else z if z < sill else sill + (z - sill) * (spring - sill) / (spring0 - sill)
        return q

    near = lambda p, over: p[2] < spring0 and abs(p[a] - mid0) < half0 + over or p[2] >= spring0 and hypot(p[a] - mid0, p[2] - spring0) < half0 + over
    walls = None
    for o in [o for o in group.all_objects if o.type == "MESH" and any(w in o.name for w in (side + " • street", side + " • portico"))]:
        over = 0.2 if "frames" in o.name else 0.03 if "shaft core" in o.name else 0.0
        walls = o if "bonded clay" in o.name else walls
        if over:
            to = away @ o.matrix_world
            back = to.inverted()
            for v in o.data.vertices:
                p = to @ v.co
                if near(p, over):
                    q = fit(p)
                    if over < 0.1:                       # the plaster keeps behind the brick
                        out = Vector((q[a] - mid, max(0.0, q[2] - spring)))
                        out = out * (1 + 0.03 / max(out.length, 0.05))
                        q[a], q[2] = mid + out.x, max(q[2], spring + out.y) if q[2] > spring else q[2]
                    v.co = back @ q
            o.data.update()
    # The wall, brick by brick: what the arch and the courses beside it were goes, and each course is carried on to the new arch.
    m, to = walls.data, away @ walls.matrix_world
    p = np.array([to @ v.co for v in m.vertices])
    ends = np.array([e.vertices[:] for e in m.edges])
    lab = np.arange(len(p))
    while True:
        new = lab.copy()
        np.minimum.at(new, ends[:, 0], lab[ends[:, 1]])
        np.minimum.at(new, ends[:, 1], lab[ends[:, 0]])
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    _, lab = np.unique(lab, return_inverse=True)
    n = lab.max() + 1
    lo, hi, mean = np.full((n, 3), 9e9), np.full((n, 3), -9e9), np.zeros((n, 3))
    for k in range(3):
        np.minimum.at(lo[:, k], lab, p[:, k])
        np.maximum.at(hi[:, k], lab, p[:, k])
        mean[:, k] = np.bincount(lab, p[:, k]) / np.bincount(lab)
    mat = np.zeros(n, int)
    for f in m.polygons:
        mat[lab[f.vertices[0]]] = f.material_index
    clay = np.array([q.name.startswith("Brick ") for q in m.materials])[mat]
    r = np.hypot(mean[:, a] - mid0, mean[:, 2] - spring0)
    gone = set(np.flatnonzero(clay & (mean[:, 2] > spring0) & (r > half0) & (r < half0 + LINING - 0.02)))           # the bricks on end of the old arch
    top = max(spring0 + half0, spring + half) + LINING + 0.09
    rows = np.flatnonzero((mean[:, 2] > 5.06) & (mean[:, 2] < top) & (hi[:, 2] - lo[:, 2] < 0.075) & ~np.isin(np.arange(n), list(gone)))
    wide = lambda z: np.where(z < spring, reach, np.sqrt(np.clip(reach ** 2 - np.clip(z - spring, 0, None) ** 2, 0, None)))
    bricks, level = loggia.Bricks(1936), {}
    for i in rows:
        level.setdefault((bool(clay[i]), round(mean[i, 2] / 0.03)), []).append(i)
    keys, joined = sorted(level), {}
    for key in keys:                                     # two neighbouring thirds of a course are one course
        old = next((q for q in joined if q[0] == key[0] and abs(q[1] - key[1]) == 1 and abs(mean[level[key][0], 2] - mean[joined[q][0], 2]) < 0.02), None)
        joined.setdefault(old or key, []).extend(level[key])
    for (is_clay, _), row in joined.items():
        left = [i for i in row if hi[i, a] < mid0 and mean[i, a] < mid0]
        right = [i for i in row if lo[i, a] > mid0]
        if not left or not right or any(lo[i, a] < mid0 < hi[i, a] for i in row):
            continue
        i, j = max(left, key=lambda q: hi[q, a]), min(right, key=lambda q: lo[q, a])
        z0, z1 = lo[i, 2], hi[i, 2]
        w = wide(np.array([z0, z1]))
        if not is_clay:
            for q, s in ((i, -1), (j, 1)):
                at = np.flatnonzero(lab == q)
                end = at[abs(p[at, a] - (hi if s < 0 else lo)[q, a]) < 0.006]
                p[end, a] = mid + s * wide(p[end, 2])
            continue
        gone |= {i, j}
        spans = [(lo[i, a], hi[j, a], 0)] if w.max() < 1e-6 else [(lo[i, a], mid - w.min(), -1), (mid + w.min(), hi[j, a], 1)]
        depth = tuple(sorted(-lo[[i, i], 1 - a] + (0, lo[i, 1 - a] - hi[i, 1 - a])))
        for x0, x1, s in spans:
            whole = [x0, x1]
            while whole[-1] - whole[-2] > 0.31:          # whole bricks from the wall's side, and the cut one at the arch
                at = whole[-2] + 0.284 if s <= 0 else whole[-1] - 0.284
                whole = whole[:-1] + [at, x1] if s <= 0 else whole
                if s > 0:
                    whole = None
                    break
            if whole is None:
                cuts = [x1]
                while cuts[-1] - x0 > 0.31:
                    cuts.append(cuts[-1] - 0.284)
                whole = [x0] + cuts[::-1]
            if len(whole) > 2:
                b, c = (-3, -1) if s <= 0 else (0, 2)
                if min(whole[-1] - whole[-2], whole[1] - whole[0]) < 0.07:
                    whole[-2 if s <= 0 else 1] = (whole[b] + whole[c]) / 2
            boxes = []
            for u, v in zip(whole, whole[1:]):
                u, v = u + (0.002 if u != x0 or s > 0 else 0.0), v - (0.002 if v != x1 or s < 0 else 0.0)
                boxes.append((sorted((sign * u, sign * v)), (z0, z1), depth))
            def put(q, s=s):
                x = sign * q[:, 0]
                if s:
                    x = np.minimum(x, mid - wide(q[:, 1])) if s < 0 else np.maximum(x, mid + wide(q[:, 1]))
                return np.stack([x, -q[:, 2], q[:, 1]] if a == 0 else [-q[:, 2], x, q[:, 1]], 1)
            bricks.lay(boxes, put)
        if z0 < spring + reach < z1:                    # the cut piece over the crown
            bricks.lay([(sorted((sign * (mid - 0.13), sign * (mid + 0.13))), (spring + reach - 0.004, z1), (depth[0], depth[1] + 0.001))], lambda q: put(q, 0))
    count = 2 * round(pi * (half + LINING / 2) / 0.0617 / 2) + 1
    mid_, step = half + LINING / 2, pi / count
    def head(q):
        x, z = sign * mid + (half + q[:, 0]) * np.cos(q[:, 1]), spring + (half + q[:, 0]) * np.sin(q[:, 1])
        return np.stack([sign * x, -q[:, 2], z] if a == 0 else [-q[:, 2], sign * x, z], 1)
    bricks.lay([((0.0, LINING), (k * step + 0.004 / mid_, (k + 1) * step - 0.004 / mid_), (-0.26, 0.018)) for k in range(count)], head, (1, mid_, 1))
    back = to.inverted()
    for v, q in zip(m.vertices, p):
        v.co = back @ Vector(q)
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[k] for k in np.flatnonzero(np.isin(lab, list(gone)))], context="VERTS")
    bm.to_mesh(m)
    bm.free()
    m.update()
    bricks.make(name + side + " • bricks round the terrace door", group, [q for q in m.materials if q.name.startswith("Brick ")]).matrix_world = here


def west(group, here, mats, name):
    """The tower's west wall by the postcard of its front, posted in February 1940, with the camera solved on the tower's own edges and dial. Over the wing's band it has
    one small window where the file, drawn from the building of today, has two; under the band is the door to the loggia's terrace, which the plan of 1934 has too (0.90 wide).
    The tall window of the stairs is four lights wide with a bar every 84 cm; today's has two lights, and a bar every 42. That plan has a second door, from the landing to
    the terrace: its south jamb and its head stand to this day, its width is a reading of the plan."""
    away = here.inverted()
    S0, S1 = 2.36, 8.42                                    # the piece of wall that is made anew, from the edge of the brick to beyond the file's own tall window
    plaster, ends = None, []
    for o in [o for o in group.all_objects if o.type == "MESH" and "West • portico" in o.name and ("shaft" in o.name or "frames" in o.name)]:
        to = away @ o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(o.data)
        at = lambda v: to @ v.co
        if "frames" in o.name:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if at(v).y > 3.5 and at(v).z > 9.4], context="VERTS")
        else:
            plaster = o.data.materials[0]
            for y in (S0, S1):
                cut = to.inverted() @ Vector((0, y, 0))
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=cut, plane_no=(to.to_3x3().transposed() @ Vector((0, 1, 0))).normalized())
            for y in (S1, S0):
                xs = [at(v).x for v in bm.verts if abs(at(v).y - y) < 2e-3]
                ends.append((min(xs), y))
            z0, z1 = min(at(v).z for v in bm.verts), max(at(v).z for v in bm.verts)
            inside = [f for f in bm.faces if all(S0 - 2e-3 < at(v).y < S1 + 2e-3 for v in f.verts) and max(at(v).y for v in f.verts) - min(at(v).y for v in f.verts) > 0.01]
            jambs = [f for f in bm.faces if f not in inside and all(S0 + 0.01 < at(v).y < S1 - 0.01 for v in f.verts)]
            bmesh.ops.delete(bm, geom=inside + jambs, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    if not plaster:
        raise SystemExit("The tower's west wall isn't in the file any more.")
    dial = [o for o in group.all_objects if o.type == "MESH" and "West • portico" in o.name and DIAL.search(o.name)]
    w = [away @ o.matrix_world @ v.co for o in dial if "hour" in o.name for v in o.data.vertices]
    y0, mid = [(min(c) + max(c)) / 2 for c in ([q.y for q in w], [q.z for q in w])]
    size = FACE[2] / ((max(q.z for q in w) - min(q.z for q in w)) / 2)
    for o in dial:
        to = away @ o.matrix_world
        for v in o.data.vertices:
            q = to @ v.co
            v.co = to.inverted() @ Vector((q.x, FACE[0] + (q.y - y0) * size, FACE[1] + (q.z - mid) * size))
        o.data.update()
    path = Path.poly(ends)
    s = lambda y: (S1 - y) * path.length / (S1 - S0)
    hole = lambda y0, y1, w0, w1: box(s(y1), w0, s(y0), w1)
    tall, small, door, landing = (6.91, 8.24, 9.65, 16.38), (4.21, 5.04, 9.82, 10.93), (4.20, 5.05, 5.12, 7.70), (6.85, 7.80, 5.12, 7.59)
    wall = box(0, z0, path.length, z1)
    for q in (tall, small, door, landing):
        wall = wall.difference(hole(*q))
    b = Body(name + "Tower • west wall and its openings", group, 0.0)
    b.panel(path, wall, 0.0, -0.42, "plaster", "plaster", "plaster", "plaster")

    def frame(q, lights, rows, f, back, bar):
        """A window or a glazed door in the wall: a frame, its bars, and one sheet of glass."""
        a, c, w0, w1 = s(q[1]), s(q[0]), q[2], q[3]
        b.block(path, a, c, w0, w1, -back - 0.028, -back - 0.034, "pane")
        for k in range(lights + 1):
            x, w = a + (c - a) * k / lights, f if k in (0, lights) else bar
            x = min(max(x, a + w / 2), c - w / 2)
            b.block(path, x - w / 2, x + w / 2, w0, w1, -back, -back - 0.055, "wood")
        for k, z in enumerate(rows):
            w = f if k in (0, len(rows) - 1) else bar
            z = min(max(z, w0 + w / 2), w1 - w / 2)
            b.block(path, a, c, z - w / 2, z + w / 2, -back + 0.002, -back - 0.053, "wood")

    frame(tall, 4, [9.585 + 0.839 * k for k in range(9)], 0.075, 0.13, 0.055)
    frame(small, 1, small[2:], 0.05, 0.14, 0.05)
    frame(door, 1, (door[2], door[2] + 0.75, door[3]), 0.09, 0.14, 0.09)
    frame(landing, 1, (landing[2], landing[2] + 0.75, landing[3]), 0.09, 0.14, 0.09)
    b.block(path, s(8.32) if s(8.32) > 0 else 0.0, s(6.85), 9.57, 9.65, 0.11, -0.13, "ledge")
    o = b.make(dict(mats, plaster=plaster, ledge=mats["tower"]))
    o.matrix_world = here
    return o


def eaves(group, place, mats, name="16 • "):
    """The tower's roof has a deep edge under its roll: 72 cm in section T1 of the survey, 63 on the prints of the 1930s. The file gives the plate alone, 34 cm.
    The coping over it is one fine dark line with a white band above: so the postcard of 1940, the sharpest print there is, and the three before it. The file has two rolls."""
    edge = np.array([(-19.25, -11.54, 20.0), (-13.38, -10.84, 20.0), (-14.38, -1.56, 20.0), (-20.25, -2.26, 20.0)])
    snug(edge)
    edge = foot(edge[:, :2])
    for o in [o for o in group.all_objects if o.type == "MESH" and "projecting roof plate" in o.name]:       # the file's plate runs aslant from the overhang to the wall, through the line under the cap
        mats = dict(mats, plate=o.data.materials[0])
        bpy.data.objects.remove(o, do_unlink=True)
    b = Body(name + "Tower roof • deep edge", group, 0.004)
    b.slab(edge.difference(edge.buffer(-0.13, join_style=2)), 19.22, 19.47, "tower", "tower", "tower")
    for q in [q for q in group.all_objects if q.type == "MESH" and "Terracotta •" in q.name and min((place.inverted() @ q.matrix_world @ v.co).z for v in q.data.vertices) > 19]:
        bpy.data.objects.remove(q, do_unlink=True)
    b.slab(edge.buffer(-0.006, join_style=2), 19.462, 19.80, "plate")
    rim = Path.poly([tuple(q) for q in edge.exterior.coords[:-1]][::1 if edge.exterior.is_ccw else -1], closed=True)
    b.block(rim, 0.0, rim.length, 19.793, 19.958, 0.012, -0.20, "edge")
    b.profile(rim, [(0.012 + 0.036 * cos(pi * k / 8), 19.757 + 0.036 * sin(pi * k / 8)) for k in range(16)], "column")
    o = b.make(mats)
    o.matrix_world = place @ o.matrix_world
    return o


# The upper storey of the west wing, in true metres. Heights and places along its court side are read off the print of 1936 with the camera solved for the
# shopfronts. (0, 0) of that side is the point of its wall 12.85 m from the north-east corner, and ALONG runs north from it.
FOOT, CREST, FLAT = 8.05, 9.43, 8.97
OUT, FIELD, PIER = 0.07, -0.045, 1.62           # how far the band stands out from the walls' line; how far back the white field lies to the north and west; the pier at their corner
# The street fronts of the upper floor: from the north-east corner to the north-west one, and from there south. From and to in metres from the corner, and how many lights
# wide. Two pictures of today from the air, each laid flat on the wall through its solved camera, agree on their places with the plan of July 1934 to half a metre and with
# the 1934 elevations on their number. The plan writes the west ones 3.00, 1.80, 1.80 and 3.00 wide and 1.20 high; the photographs give 3.1, 1.6, 1.6, 3.1.
NORTHERN = [(2.98, 5.03, 4), (8.15, 10.20, 4)]
WESTERN = [(2.75, 5.87, 6), (7.50, 9.10, 3), (10.75, 12.35, 3), (14.00, 17.10, 6)]
HEAD, GLASS, WEST_LONG = 7.17, -0.215, 18.75     # their head, where their glass stands, and how long the west wall is: from the air 18.7, on the plan of 1934 18.6
WINDOWS = [(1.96, 3.46, 7.12), (4.97, 6.46, 7.12), (-2.90, -1.40, 6.79), (-5.75, -4.30, 6.79), (-6.75, -6.45, 6.79), (-8.56, -7.96, 6.25)]     # from, to, sill. The last is the lavatory's, beside the tower: on the plan of 1934 and there today. The three before it are read off today's photographs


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
    p, q = b - west * 0.35, b + Vector((0.994, 0.110)) * 0.35         # (inferred) the radius of this turn, 0.35 m
    m = p + Vector((-west.y, west.x)) * 0.35
    a0 = degrees(atan2(p.y - m.y, p.x - m.x))
    return Path(("line", start, first), ("arc", tuple(c), r, turn - 90, turn), ("line", bend, corner), ("line", corner, far),
                ("line", far, tuple(p)), ("arc", tuple(m), 0.35, a0, a0 + 90), ("line", tuple(q), ride(-19.68, -8.52)))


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
    # The band under the roof comes down at the north-west corner as a pier, in one plane with it: so the two elevations of 1934, and the building seen from the air today.
    k = belt.at[2]
    b.block(belt, k - PIER + 0.02, k + PIER - 0.02, cap - 0.01, FOOT + 0.01, OUT - 0.03, -0.29, "wall")      # its face is drawn with the band's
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
    x0, y1, (c, d) = -22.86, -2.97, (ride(-21.23, -4.74), ride(-24.73, -5.27))
    beyond = lambda x: c[1] + (d[1] - c[1]) * (x - c[0]) / (d[0] - c[0]) - 0.02      # the loggia's north face
    y0 = beyond(x0)
    wall = Vector(far) + u * ((y1 - far[1]) / u.y)
    rim = Path(("line", (wall.x, y1), (x0 + 1.0, y1)), ("arc", (x0 + 1.0, y1 - 1.0), 1.0, 90, 180), ("line", (x0, y1 - 1.0), (x0, y0)))
    edge = [tuple(rim.map(q, 0, 0.0))[:2] for q in rim.cuts(0.0, rim.length)]
    b.slab(Polygon([*edge, (wall.x + 0.6, beyond(wall.x + 0.6)), (wall.x + 0.2, y1)]).buffer(0), 4.83, 5.08, "edge", "edge", "wall")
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
        # And out with its two street fronts, which stood half a metre inside the line to the north and up to 13 cm outside it to the west, and never met at the corner.
        front = lambda p: CORNERS[1][0] + (WEST_END[0] - CORNERS[1][0]) * (CORNERS[1][1] - p.y) / (CORNERS[1][1] - WEST_END[1])
        if "Complete" in o.name:
            way = (Vector(WEST_END) - Vector(CORNERS[1])).normalized()          # its faces run on through the house: cut them loose first
            for at, across in (((CORNERS[1][0] + 0.45, CORNERS[1][1], 0), (-way.y, way.x, 0)), ((0, 14.05, 0), (0, 1, 0)), ((0, -4.4, 0), (0, 1, 0))):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=to.inverted() @ Vector(at), plane_no=(to.to_3x3().transposed() @ Vector(across)).normalized())
            bm.verts.index_update()
        street = {v.index for v in bm.verts if (p := to @ v.co).y > (14.04 if "Complete" in o.name else 12.9) or -4.5 < p.y and p.x < front(p) + 0.55 or -4.5 < p.y < -3.2 and p.x < -19.5}
        if "Complete" in o.name:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in street for v in f.verts)], context="FACES")
        else:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in street], context="VERTS")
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
            elif p.y > 14.1:                                        # and stopped short of the north one
                w.co = back @ Vector((p.x, CORNERS[0][1] - 0.15, p.z))
    b = Body(name + "Upper wing • court side and band", group, 0.005)
    holes = [box(zero + u, sill, zero + w, FOOT - 0.02) for u, w, sill in WINDOWS]
    bay = [line.project(Point(BOW_AT[0], BOW_AT[1] - BOW_GLASS + 0.10)) / line.length * path.length, corner + 1.0]
    wall = box(0, 5.07, corner, 8.64)
    for h in (*holes, box(bay[0], 5.12, bay[1], BOW_HEIGHTS[2])):
        wall = wall.difference(h)
    b.panel(path, wall, 0.0, -0.31, "tower", "tower", "tower", "tower")
    for (u, w, sill), wide in zip(WINDOWS, (3, 3, 3, 3, 1, 1)):
        u, w, top = zero + u, zero + w, FOOT - 0.02
        b.block(path, u - 0.05, w + 0.05, sill - 0.05, sill, 0.04, -0.10, "tower")
        b.block(path, u, w, sill, top, -0.150, -0.155, "pane")
        for z0, z1 in ((sill, sill + 0.055), (top - 0.055, top)):
            b.block(path, u, w, z0, z1, -0.12, -0.18, "wood")
        for i in range(wide + 1):
            x = u + 0.0275 + (w - u - 0.055) * i / wide
            b.block(path, x - 0.0275, x + 0.0275, sill, top, -0.12, -0.18, "wood")
        b.block(path, u, w, top - (top - sill) * 0.42 - 0.014, top - (top - sill) * 0.42 + 0.014, -0.13, -0.17, "wood")
    # The two street fronts: a white field sunk between the band, the pier at the corner and the string, and windows that stand on the string.
    turn, sill = path.at[4], STRING[2]
    street = [(corner + u, corner + w, n) for u, w, n in NORTHERN] + [(turn + u, turn + w, n) for u, w, n in WESTERN]
    field = box(corner, 5.07, turn + WEST_LONG, 8.64)
    for u, w, n in street:
        field = field.difference(box(u, sill, w, HEAD))
    b.panel(path, field, FIELD, -0.31, "tower", "tower", "tower", "tower")
    a, along, inward = Vector(tuple(path.map(turn + WEST_LONG, 0, FIELD))[:2]), Vector(WEST_END) - Vector(CORNERS[1]), Vector(tuple(path.map(turn + WEST_LONG, 0, -1))[:2]) - Vector(tuple(path.map(turn + WEST_LONG, 0, 0))[:2])
    back = -along.normalized() * 0.30                               # the end wall, from there to the tower
    b.slab(Polygon([tuple(q) for q in (a, a + inward * 1.6, a + inward * 1.6 + back, a + back)]).difference(foot().buffer(-0.03, join_style=2)), 5.07, 8.64, "tower")
    for u, w, n in street:
        b.block(path, u, w, sill - 0.01, sill + 0.05, FIELD - 0.005, GLASS, "tower")
        b.block(path, u, w, sill + 0.05, HEAD, GLASS, GLASS - 0.005, "pane")
        for z0, z1 in ((sill + 0.05, sill + 0.105), (HEAD - 0.055, HEAD)):
            b.block(path, u, w, z0, z1, GLASS + 0.03, GLASS - 0.03, "wood")
        for i in range(n + 1):
            x = u + 0.0275 + (w - u - 0.055) * i / n
            b.block(path, x - 0.0275, x + 0.0275, sill + 0.05, HEAD, GLASS + 0.03, GLASS - 0.03, "wood")
        z = HEAD - (HEAD - sill - 0.05) * 0.42                       # (inferred) one bar, as on the court side
        b.block(path, u, w, z - 0.014, z + 0.014, GLASS + 0.02, GLASS - 0.02, "wood")
    # The band, its two rolls, and the roof behind it. South of the wing it goes on as the eaves of the tower's west balcony.
    out = OUT
    b.panel(path, box(0.02, FOOT, path.length, CREST).union(box(turn - PIER, STRING[2] - 0.01, turn + PIER, FOOT)), out, -0.18, "wall", "wall", "wall", "wall")
    b.block(path, 0.02, path.length, CREST, CREST + 0.03, out + 0.01, -0.20, "edge")
    roll = lambda d, z, r: [(d + r * cos(radians(a)), z + r * sin(radians(a))) for a in range(0, 360, 24)]
    b.profile(path, roll(out - 0.012, CREST - 0.075, 0.09), "column", 0.02)
    under = roll(out - 0.010, FOOT - 0.04, 0.048)                # the lower roll turns down on either side of the pier, and frames the field
    b.profile(path, under, "column", 0.02, turn - PIER)
    b.profile(path, under, "column", turn + PIER, path.length)
    for s in (turn - PIER, turn + PIER):
        x, y = tuple(path.map(s, 0, out - 0.010))[:2]
        b.tube([(x, y, sill - 0.01), (x, y, FOOT - 0.04)], 0.048, "column", 15)
    ring = [tuple(path.map(s, 0, -0.10))[:2] for s in path.cuts(0.0, path.length)]
    roof = Polygon(ring).buffer(0)
    tower = foot().buffer(-0.05, join_style=2)
    b.slab(roof.difference(tower), 8.62, FLAT, "roof", "edge", "edge")
    b.slab(roof.intersection(box(-30, -30, 0, -3.30)).difference(tower), FOOT + 0.02, 8.30, "edge", "edge", "edge")
    bow(b, line)
    o = b.make(mats)
    o.matrix_world = place @ o.matrix_world
    print("MARKET WING", round(east.length, 2), "m of court side,", len(WINDOWS), "windows and a band", flush=True)
    return o
