"""The Carabinieri barracks at Agia Marina, Petracco and Bernabiti, 1934-35, with its terrace on the sea.

Local axes: x along the sea front, left to right as seen from the water; y from the sea into the building. z = 0 is the ground line
of the drawing. The sea front looks north-north-west across the bay to Alinda.

* The sheet "Caserma CC.RR. di S. Marina, Lero", Rodi 1934, 1:50 (Martinoli and Perotti 1999, p. 239), gives both long fronts with
  their figures. Everything on those two fronts comes from it unless a photograph shows otherwise.
* The photograph printed in 1946 (same book, p. 240) shows the house as built, with its quay. Fifteen corners of known size, the
  skyline of the castle hill behind and a corner of the stone house across the road place that camera: at the water's edge, 38 m from
  the near corner, the eye level with the coping of the quay. Solved with it came the depth of the house, 10 m, the depth of the
  loggia, 2.55 m, the top of the quay wall, 1.37 m over the ground line, and where the beach, the barrels, the boat and the trestle
  were. Corners of the house fall within one part in a hundred of where they are on the print. The picture here is taken from there.
  The skyline then gives the way the house faces: turned as its footprint is, the walls of the castle, the saddle before them and the
  chapel of Prophet Elias on its knoll all stand where the print has them. The windows of the stone house are set out from it too.
  It also shows what the sheet does not: dark edges on every parapet, the corner windows turning into the side wall, the broad recess
  between them, the flagstaff.
* Two photographs of the house as it is today, taken from the quay to the east, show what the old one hides. The left wing stands
  back from the tower, by about 0.65 m; the tall glazed stair of the sheet is there in the angle; the balcony runs out past the
  tower's face. Where today's yellow has flaked off, the coat beneath is white, on grey cement.
* The plot is footprint 6749 of today's survey. The stone house's corner, worked out from the photograph alone, lands 2 m from a real
  corner across the road; the brick house beyond falls on footprint 4317; and the quay runs along the shore as it is mapped now.
* The photograph of the 1990s beside it gives the small panes of the corner window and the tubular rails.

(inferred) The back of the plan and the rooms. The colour of the frames, dark in the photograph. Whatever the photograph hides of the
neighbours. The fall of the beach.
"""

from math import cos, pi, sin

import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import stage
import materials as M
from gonia import begin, end, rooms, shutters
from kit import Body, Path, casement, rect
from mathutils import Matrix

AT, TURN = (2608.0, -1108.5), 195.0
LIFT = -0.15
L, D, WING, TOWER, LOGGIA = 18.27, 10.00, 6.63, 12.38, 2.55      # length, depth, where the tower starts and stops, the loggia's depth
SLAB, HEAD, TERRACE, TOP, CROWN = 4.30, 7.03, 7.97, 8.55, 11.93  # first floor, loggia ceiling, roof terrace's edge, main parapet, tower
BACK = 4.50                                                      # how far the tower's top storey runs back
QUAY = 1.27
SET, OUT = 0.65, 1.20            # how far the left wing stands back from the tower, and how far its balcony runs out past it


def band(o, path, z, s0=0.0, s1=None, t=0.35, mat="edge"):
    """The dark line on every parapet: a thin slab, just proud of the wall."""
    o.trims.profile(path, [(-t - 0.025, z), (0.030, z), (0.040, z + 0.015), (0.040, z + 0.085), (0.028, z + 0.10), (-t - 0.025, z + 0.10)], mat, s0, s1)


def rail(o, pts, z, high=0.52, bars=(0.26, 0.52), gap=1.55, r=0.021):
    """Two tubes on short posts."""
    path = Path.poly(pts)
    for h in bars:
        o.iron.tube([(p[0], p[1], z + h * high / bars[-1]) for p in pts], r, "rail", 12)
    n = max(1, round(path.length / gap))
    for k in range(n + 1):
        p = path.map(path.length * k / n, 0, 0)
        o.iron.tube([(p.x, p.y, z - 0.03), (p.x, p.y, z + high)], r, "rail", 12)


def panes(o, path, s, z, w, h, cols, rows, d=-0.12, leaves=1):
    """A window of small panes in a dark frame."""
    casement(o.wood, o.panes, path, s, z, w, h, leaves, rows, d, "joinery", None, 0.026, bars=cols)
    o.beads(path, s, z, w, h, leaves, d, "joinery")


def post(o, path, s, z, h, d=-0.12, half=0.05):
    """The timber upright where a window turns the corner."""
    p = path.map(s, 0, 0)
    x, y = p.x, p.y
    sx, sy = (-1 if x > L / 2 else 1), (1 if y < D / 2 else -1)
    cx, cy = x + sx * -d, y + sy * -d
    o.wood.slab(box(cx - half, cy - half, cx + half, cy + half), z, z + h, "joinery")


def house():
    o = begin("Caserma dei Carabinieri")
    o.mats.update(wall=M.plaster("White barracks render", "f0ece2", rough=0.92, grain=0.9, dust=0.30), edge=M.paint("Dark coping", "3a342e", 0.62), joinery=M.paint("Dark green joinery", "2f3f36", 0.45),
                  rail=M.paint("Pale tube", "c9c6bb", 0.42, 0.3), shutter=M.paint("Green shutters", "41564a", 0.5), plinthstone=M.plaster("Cement plinth", "b8b0a0", 0.92, 0.9, 0.5), slats=M.paint("Rolling shutter", "7c7f78", 0.45, 0.5),
                  roof=M.surface("Terrace tiles", "precast_stone_paving", "bfb19a", 0.6, 0.4, 0.003))
    path = Path.poly([(0, SET), (WING, SET), (WING, 0), (L, 0), (L, D), (0, D)], closed=True)
    e = path.at
    side, road = e[3], e[4]
    f = lambda x: x + SET                      # a place on the tower or the loggia, by its x
    r = lambda x: road + (L - x)               # a place on the road front, by its x
    holes, floor = [], 0.45

    def hole(s, z, w, h):
        holes.append(rect(s, z, w, h))
        return s, z, w, h
    # Left wing: two french windows under louvred shutters on the balcony, two small windows and a door below.
    for x in (1.15, 5.15):
        q = hole(x, SLAB + 0.02, 0.92, 2.78)
        panes(o, path, *q, cols=2, rows=5, d=-0.16, leaves=2)
        o.curtain(path, x, SLAB, 0.92, 2.8, -0.42)
        shutters(o, path, *q, opened=(172, 172), mat="shutter", d=0.03)
    for x, w in ((4.06, 0.60), (5.57, 1.00)):
        q = hole(x, 2.40, w, 0.74)
        panes(o, path, *q, cols=2, rows=2)
    q = hole(1.25, floor, 0.95, 2.35)
    o.door(path, *q, leaf=2.33, leaves=1, d=-0.14, mat="joinery")
    # The tower
    q = hole(f(8.12), 8.89, 1.90, 1.18)
    panes(o, path, *q, cols=2, rows=4, leaves=2)
    for z in (2.35, 5.32):
        q = hole(f(8.25), z, 0.60, 1.12)
        panes(o, path, *q, cols=2, rows=4)
    q = hole(f(11.30), 4.88, 1.00, 1.52)
    panes(o, path, *q, cols=2, rows=4, leaves=2)
    holes += [rect(f(9.44), floor, 0.90, 3.02), box(f(9.89), 1.29, f(10.99), floor + 3.02)]
    o.door(path, f(9.44), floor, 0.88, 3.0, leaf=2.35, leaves=1, d=-0.14, mat="joinery")
    panes(o, path, f(10.44), 1.29, 1.10, floor + 3.02 - 1.29, cols=4, rows=5)
    # Under the loggia: a door, a wide window of small panes, a pier, and the window that turns the corner.
    a, b = 1.25, 3.45
    holes += [rect(f(12.86), floor, 0.90, 3.02), box(f(13.31), a, f(15.74), b + 0.02)]
    o.door(path, f(12.86), floor, 0.88, 3.0, leaf=2.35, leaves=1, d=-0.14, mat="joinery")
    panes(o, path, f(14.52), a, 2.43, b + 0.02 - a, cols=4, rows=5, leaves=2)
    turn_s = side
    holes.append(box(turn_s - 1.60, a, turn_s + LOGGIA - 0.12, b))
    panes(o, path, turn_s - 0.86, a, 1.48, b - a, cols=5, rows=6)
    panes(o, path, turn_s + (LOGGIA - 0.12) / 2 + 0.06, a, LOGGIA - 0.24, b - a, cols=4, rows=6, leaves=2)
    post(o, path, turn_s, a, b - a)
    # The loggia is an opening through both walls.
    holes.append(box(f(TOWER), SLAB, turn_s + LOGGIA, HEAD))
    # The windows at the far corner turn it too, on both floors.
    for z, h in ((1.05, 2.40), (4.74, 2.55)):
        holes.append(box(road - 1.50, z, road + 1.50, z + h))
        panes(o, path, road - 0.81, z, 1.38, h, cols=4, rows=6)
        panes(o, path, road + 0.81, z, 1.38, h, cols=4, rows=6)
        post(o, path, road, z, h)
    # The road front
    for x, z, w, h, c, k in ((13.4, 6.30, 1.40, 1.00, 4, 2), (4.85, 6.30, 1.40, 1.00, 4, 3), (4.85, 1.25, 1.40, 1.90, 4, 4)):
        q = hole(r(x), z, w, h)
        panes(o, path, *q, cols=c // 2, rows=k, leaves=2)
    holes += [rect(r(2.0), 0.0, 2.50, 3.0), box(road + L - 1.20, 4.74, road + L + 0.0, 7.29)]
    o.wood.panel(path, rect(r(2.0), 0.0, 2.50, 3.0), -0.16, -0.18, "slats", "slats", "slats", "slats")
    for k in range(38):
        o.wood.profile(path, [(-0.16, 0.02 + k * 0.078), (-0.146, 0.035 + k * 0.078), (-0.146, 0.075 + k * 0.078), (-0.16, 0.09 + k * 0.078)], "slats", r(2.0) - 1.24, r(2.0) + 1.24)
    panes(o, path, road + L - 0.62, 4.74, 1.16, 2.55, cols=4, rows=6)
    # The entrance bay: a deep porch with the stair, and a ribbon window over it.
    holes += [box(r(12.0), 0.0, r(7.15), 3.45), box(r(12.0), SLAB + 0.1, r(7.15), 7.30)]
    porch = Path.poly([(12.0, D - 0.35), (12.0, D - 2.3), (7.15, D - 2.3), (7.15, D - 0.35)])
    ps = porch.at[1]
    slots = [rect(ps + 1.45, floor, 1.50, 2.25), box(ps + 0.35, SLAB + 1.0, ps + 4.0, SLAB + 2.4), box(ps + 4.05, SLAB + 0.05, ps + 4.75, SLAB + 2.4)]
    o.walls.wall(porch, 0.25, -0.3, 7.6, slots, back="inside")
    o.door(porch, ps + 1.45, floor, 1.50, 2.25, leaf=2.2, leaves=2, d=-0.12, mat="joinery")
    panes(o, porch, ps + 2.175, SLAB + 1.0, 3.65, 1.40, cols=2, rows=2, leaves=5)
    o.door(porch, ps + 4.40, SLAB + 0.05, 0.70, 2.35, leaf=2.3, leaves=1, d=-0.12, mat="joinery")
    rail(o, [(12.0, D + 0.02), (7.15, D + 0.02)], SLAB + 0.02, 0.80, (0.27, 0.54, 0.80))
    p0, p1 = side + 5.35, road - 1.50
    holes.append(box(p0, -9, p1 + 0.01, 7.29))
    # The stair window: one sheet of small panes, two storeys high, in the angle behind the tower.
    holes.append(box(WING - 0.96, 4.73, WING - 0.02, 10.05))
    panes(o, path, WING - 0.49, 4.73, 0.92, 5.32, cols=3, rows=16)
    o.walls.wall(Path.poly([(WING - 0.96, SET + 0.34), (WING - 0.96, BACK)]), 0.2, TOP - 0.8, 10.67, back="inside")
    o.floors.slab(box(WING - 0.95, SET + 0.02, WING + 0.05, BACK), 10.10, 10.25, "roof", under="inside")
    # One wall round the whole house: its top steps up over the tower and down under the roof terrace.
    top = [(0, TOP), (WING - 0.96, TOP), (WING - 0.96, 10.67), (WING, 10.67), (WING, CROWN), (f(TOWER), CROWN), (f(TOWER), TERRACE), (side + LOGGIA, TERRACE), (side + LOGGIA, TOP), (path.length, TOP)]
    o.walls.wall(path, 0.35, -0.6, top, holes, back="inside")
    # The broad recess in the side wall, up to the corner windows
    o.walls.wall(Path.poly([(L - 0.30, p0 - side - 0.05), (L - 0.30, D - 1.45)]), 0.12, -0.6, 7.4, back="inside")
    # Inner walls of the loggia
    inner = Path.poly([(TOWER, 0.33), (TOWER, LOGGIA), (L - 0.33, LOGGIA)])
    k = inner.at[1]
    doors = [rect(1.20, SLAB, 0.75, 2.35), rect(k + 3.20, SLAB, 1.10, 2.55)]
    o.door(inner, 1.20, SLAB, 0.73, 2.33, leaf=2.3, leaves=1, d=-0.12, mat="joinery")
    o.door(inner, k + 3.20, SLAB, 1.08, 2.53, leaf=2.1, leaves=2, d=-0.12, mat="joinery")
    o.walls.wall(inner, 0.30, 3.6, TOP - 0.1, doors, back="inside")
    o.floors.slab(box(TOWER - 0.02, 0.33, L - 0.33, LOGGIA + 0.02), SLAB - 0.25, SLAB - 0.10, "roof", under="wall")
    o.floors.slab(box(TOWER - 0.02, 0.02, L - 0.02, LOGGIA + 0.02), HEAD, HEAD + 0.18, "wall", under="wall")
    o.floors.slab(box(TOWER - 0.02, 0.33, L - 0.33, D - 0.33), HEAD + 0.35, HEAD + 0.50, "roof", under="inside")
    # The tower's top storey
    crown = Path.poly([(TOWER, 0.34), (TOWER, BACK), (WING, BACK), (WING, 0.34)])
    q = (0.85, HEAD + 0.52, 0.88, 2.55)
    o.walls.wall(crown, 0.35, 7.4, CROWN, [rect(*q)], back="inside")
    o.door(crown, *q, leaf=2.1, leaves=1, d=-0.14, mat="joinery")
    o.floors.slab(box(WING + 0.02, 0.02, TOWER - 0.02, BACK - 0.02), CROWN - 0.75, CROWN - 0.55, "roof", under="inside")
    full = Path.poly([(WING, 0), (TOWER, 0), (TOWER, BACK), (WING, BACK)], closed=True)
    band(o, full, CROWN)
    # Dark edges
    band(o, path, TOP, 0, WING - 0.96)
    band(o, path, 10.67, WING - 0.96, WING - 0.03)
    band(o, path, TERRACE, f(TOWER) + 0.36, side + LOGGIA)
    o.trims.block(path, side + LOGGIA - 0.02, side + LOGGIA + 0.10, TERRACE, TOP + 0.10, 0.035, -0.38, "edge")
    band(o, path, TOP, side + LOGGIA, path.length)
    rail(o, [(TOWER + 0.1, 0.16), (L - 0.16, 0.16), (L - 0.16, LOGGIA - 0.1)], TERRACE + 0.10, 0.45, (0.22, 0.45))
    rail(o, [(TOWER + 0.05, 0.16), (L - 0.16, 0.16), (L - 0.16, LOGGIA - 0.05)], SLAB, 0.50, (0.25, 0.50))
    # The balcony of the left wing, rounded at its free end
    u = -OUT
    slab = unary_union([box(0.0, u, WING - 0.05, SET + 0.02), box(0.0, u, WING + 0.30, -0.02), box(-0.55, u + 0.55, 0.2, SET + 0.02), Polygon([(0.55 * cos(t), u + 0.55 + 0.55 * sin(t)) for t in [pi + pi / 2 * k / 12 for k in range(13)]] + [(0.0, u + 0.55)])])
    o.walls.slab(slab, 3.88, SLAB, "wall")
    rail(o, [(WING + 0.22, -0.06), (WING + 0.22, u + 0.08), (0.0, u + 0.08), (-0.33, u + 0.22), (-0.47, u + 0.55), (-0.47, SET - 0.02)], SLAB, 0.62, (0.31, 0.62))
    # Floors, ceilings, a few walls inside
    rooms(o, unary_union([box(0.35, SET + 0.35, L - 0.35, D - 0.35), box(WING + 0.35, 0.35, L - 0.35, 2)]), [(floor, 3.75)], [((WING, SET + 0.4), (WING, D - 0.4)), ((TOWER, 0.4), (TOWER, D - 2.4))])
    rooms(o, unary_union([box(0.35, SET + 0.35, TOWER - 0.3, D - 0.35), box(WING + 0.35, 0.35, TOWER - 0.3, 2), box(TOWER - 0.4, LOGGIA + 0.3, L - 0.35, D - 0.35)]), [(SLAB, HEAD + 0.3)], [((WING, BACK), (WING, D - 0.4)), ((TOWER - 0.4, LOGGIA + 0.4), (TOWER - 0.4, D - 2.4))])
    o.floors.slab(box(0.33, SET + 0.33, WING - 0.9, D - 0.33), TOP - 0.75, TOP - 0.55, "roof", under="inside")
    o.floors.slab(box(WING - 0.95, BACK - 0.1, TOWER + 0.1, D - 0.33), TOP - 0.75, TOP - 0.55, "roof", under="inside")
    o.foot(path, 1.02, "plinthstone", 0.03, gaps=[(0.7, 1.8), (f(8.95), f(9.93)), (f(12.38), f(13.34)), (r(12.0), r(7.15)), (r(3.3), r(0.7))], s0=0, s1=side - 0.0, z0=-0.6)
    # The staff stands against the tower's corner and carries the flag well above the roof.
    o.iron.tube([(TOWER + 0.16, -0.14, 8.3), (TOWER + 0.16, -0.14, 15.2)], 0.045, "rail", 14)
    for z in (8.6, 10.2, 11.6):
        o.iron.block(path, f(TOWER) + 0.02, f(TOWER) + 0.30, z, z + 0.06, 0.20, -0.02, "edge")
    return end(o)


def fillet(a, c, b, r, n=16):
    """The points of a rounded corner at c between lines from a and to b."""
    import numpy as np
    a, c, b = (np.array(p, float) for p in (a, c, b))
    u, v = (a - c) / np.linalg.norm(a - c), (b - c) / np.linalg.norm(b - c)
    half = np.arccos(np.clip(u @ v, -1, 1)) / 2
    m = c + (u + v) / np.linalg.norm(u + v) * r / sin(half)
    p, q = c + u * r / np.tan(half) - m, c + v * r / np.tan(half) - m
    t0, turn = np.arctan2(p[1], p[0]), pi - 2 * half
    if p[0] * q[1] - p[1] * q[0] < 0:
        turn = -turn
    return [tuple(float(k) for k in m + r * np.array([cos(t0 + turn * i / n), sin(t0 + turn * i / n)])) for i in range(n + 1)]


QUAYLINE = [(-16.0, -5.2), *fillet((-16.0, -5.2), (34.0, -7.8), (23.3, 11.2), 3.2), (23.3, 11.2)]


def quay():
    """The terrace: a pale wall straight out of the sea, round at the corner, with a dark coping and two rails."""
    o = begin("Terrace of the barracks")
    o.mats.update(wall=M.plaster("Sea wall render", "d8cfbd", rough=0.95, grain=1.7, dust=0.0), edge=M.paint("Dark coping", "3a342e", 0.62), rail=M.paint("Pale tube", "c9c6bb", 0.42, 0.3),
                  slabs=M.surface("Terrace cement", "brushed_concrete_2", "b9b0a0", 0.8, 0.7, 0.004), wet=M.plaster("Wet wall", "6f6a55", rough=0.55, grain=1.6, dust=0))
    line = Path.poly(QUAYLINE)
    o.walls.wall(line, 0.45, -2.6, QUAY, back="wall")
    o.walls.panel(line, box(0, -2.6, line.length, -0.02), 0.006, -0.01, "wet", "wet", "wet", "wet")
    band(o, line, QUAY, t=0.45)
    o.floors.slab(Polygon([*QUAYLINE, (-16.0, 11.2)]).buffer(-0.3), -0.3, 0.10, "slabs")
    pts = [line.map(line.length * k / 120, 0, -0.22) for k in range(121)]
    rail(o, [(p.x, p.y) for p in pts], QUAY + 0.10, 0.38, (0.17, 0.38), gap=2.0)
    return end(o)


def townhouse(name, w, d, first, top, wall, bays, side, pale="ded5c2", dressed=True, balcony=True, crown="balustrade", arched=True, seed=3, front=None, beside=None, doors=None):
    """A merchant's house of the older town: two floors, pale surrounds, and what stands on its roof.

    front and beside give the middles of the bays on the front and round the corner, where a photograph shows them. doors says which are doors."""
    from unbuilt import balustrade
    from kit import arch, ledge
    o = begin(name)
    o.mats.update(wall=wall, dressed=stage.brickwork("Dressed blocks", ("8f836e", "7d715d", "9c907a", "6d6352"), "b7ab95", 0.62, 0.31, 0.012, 0.014), trim=M.plaster("Pale surrounds", pale, 0.9, 0.9, 0.3), joinery=M.paint("House door paint", "5a4a3a", 0.55))
    path = Path.poly([(0, 0), (w, 0), (w, d), (0, d)], closed=True)
    e = path.at
    holes = []
    step, back = (w - 1.6) / bays, (d - 1.4) / side
    spans = [(e[0] + 0.8 + step * (k + 0.5), 0) for k in range(bays)] + [(e[1] + 0.7 + back * (k + 0.5), 1) for k in range(side)]
    if front:
        spans = [(e[0] + c, 0) for c in front] + [(e[1] + c, 1) for c in beside]
    for n, (s, face) in enumerate(spans):
        door = face == 0 and (n in doors if doors else n % 3 == 1)
        z, h = (0.10, 2.75) if door else (0.95, 1.95)
        holes.append(rect(s, z, 1.10, h))
        o.trims.panel(path, box(s - 0.78, z - (0 if door else 0.16), s + 0.78, z + h + 0.24).difference(rect(s, z, 1.096, h)), 0.085, -0.01, "trim", "trim", "trim", "trim")
        if door:
            o.door(path, s, z, 1.08, h, leaf=2.1, leaves=2, d=-0.2, mat="joinery", glazed=False)
        else:
            o.window(path, s, z, 1.08, h, 2, 4, d=-0.2, sill=None, mat="joinery")
        low, high = (first + 0.05, 2.05) if balcony and face == 0 else (first + 0.75, 1.45)
        form = (lambda c, z, w, h: arch(c, z, w, h)) if arched else rect
        holes.append(form(s, low, 1.00, high))
        o.trims.panel(path, form(s, low - 0.12, 1.36, high + 0.12).difference(form(s, low, 0.996, high)), 0.05, -0.01, "trim", "trim", "trim", "trim")
        casement(o.wood, o.panes, path, s, low, 1.0, high, 2, 4, -0.2, "trim", "arch" if arched else None, 0.028)
    o.walls.wall(path, 0.55, -1.5, top, holes, back="inside")
    if dressed:
        low = [q for q in holes if q.bounds[1] < first - 0.5]
        o.trims.panel(path, box(0.0, -0.5, e[1], first - 0.2).difference(unary_union(low)), 0.05, -0.01, "dressed", "dressed", "dressed", "dressed")
        o.trims.panel(path, box(e[1], -0.5, e[2], first - 0.2).difference(unary_union(low)), 0.04, -0.01, "trim", "trim", "trim", "trim")
    ledge(o.trims, path, 0, e[2], first - 0.22, 0.12, 0.20, "trim")
    long = e[1] - 0.95
    if balcony:
        o.trims.block(path, 0.5, e[1] - 0.9, first - 0.16, first, 0.95, 0.0, "trim")
        for k in range(int(w / 2.2)):
            s = 0.9 + 2.2 * k
            o.trims.profile(path, [(0, first - 0.75), (0.14, first - 0.68), (0.45, first - 0.38), (0.86, first - 0.25), (0.86, first - 0.16), (0, first - 0.16)], "trim", s - 0.1, s + 0.1)
        for z, r in ((first + 0.95, 0.02), (first + 0.12, 0.012)):
            o.iron.tube([path.map(0.55, z, 0), path.map(0.55, z, 0.88), path.map(long, z, 0.88), path.map(long, z, 0)], r, "iron", 8)
        for k in range(int((long - 0.55) / 0.12)):
            o.iron.tube([path.map(0.6 + 0.12 * k, first + 0.1, 0.88), path.map(0.6 + 0.12 * k, first + 0.95, 0.88)], 0.0095, "iron", 5)
    ledge(o.trims, path, 0, path.length, top, 0.16, 0.22, "trim")
    if crown == "balustrade":
        for a, b in (((0, 0.2), (w, 0.2)), ((w - 0.2, 0.2), (w - 0.2, d))):
            n = max(1, round(Path.poly([a, b]).length / 2.6))
            for k in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                o.trims.slab(box(x - 0.2, y - 0.2, x + 0.2, y + 0.2), top + 0.2, top + 1.18, "trim")
                o.trims.slab(box(x - 0.25, y - 0.25, x + 0.25, y + 0.25), top + 1.18, top + 1.26, "trim")
                if k < n:
                    q = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
                    balustrade(o.trims, (x, y), q, top + 0.2, top + 0.2, 0.85, 0.27, "trim", "trim")
    elif crown == "bars":
        # Slender upright bars under a plain rail, between narrow piers a bay apart, as the print shows them against the sky.
        k = w - 0.17
        front_ = [k - 2.90 * i for i in range(6) if k - 2.90 * i > 0.1] + [0.17]
        rows = [[(x, 0.17) for x in front_], [(k, 0.17 + (d - 0.34) * i / 4) for i in range(5)]]
        for n, row in enumerate(rows):
            for i, (x, y) in enumerate(row):
                if not (n and not i):
                    o.trims.slab(box(x - 0.17, y - 0.17, x + 0.17, y + 0.17), top + 0.2, top + 1.10, "trim")
                    o.trims.slab(box(x - 0.20, y - 0.20, x + 0.20, y + 0.20), top + 1.10, top + 1.15, "trim")
                if i:
                    (ax, ay), long_ = row[i - 1], np.hypot(x - row[i - 1][0], y - row[i - 1][1])
                    if long_ < 0.5:
                        continue
                    ux, uy = (x - ax) / long_, (y - ay) / long_
                    for z, h in ((top + 0.98, 0.022), (top + 0.27, 0.014)):
                        o.iron.tube([(ax + ux * 0.16, ay + uy * 0.16, z), (x - ux * 0.16, y - uy * 0.16, z)], h, "iron", 8)
                    m = max(1, round((long_ - 0.34) / 0.23))
                    for j in range(1, m):
                        t = 0.17 + (long_ - 0.34) * j / m
                        o.iron.tube([(ax + ux * t, ay + uy * t, top + 0.27), (ax + ux * t, ay + uy * t, top + 0.98)], 0.0105, "iron", 6)
    elif crown == "merlons":
        o.walls.wall(path, 0.35, top + 0.18, top + 0.55, back="wall")
        n = round(path.length / 1.5)
        for k in range(n):
            s = path.length * (k + 0.5) / n
            o.trims.block(path, s - 0.36, s + 0.36, top + 0.55, top + 1.15, 0.02, -0.36, "trim")
    rooms(o, box(0.6, 0.6, w - 0.6, d - 0.6), [(0.0, first - 0.4), (first, top - 0.3)], [((w / 2, 0.7), (w / 2, d - 0.7))])
    o.floors.slab(box(0.5, 0.5, w - 0.5, d - 0.5), top - 0.1, top + 0.1, "roof", under="inside")
    return end(o)


def neighbour():
    """The stone house across the road: field stone above, dressed stone below, arched windows, a long balcony, and a rail of slender bars round the roof."""
    return townhouse("Stone house beyond the road", 15.3, 11.0, 4.15, 8.10, stage.rubble(), 4, 3, front=(2.87, 6.14, 9.51, 12.69), beside=(1.55, 5.3, 9.0), doors=(2,), crown="bars")


def brick():
    """The brick house beyond, on what is now footprint 4317."""
    return townhouse("Brick house", 26.0, 9.6, 3.85, 7.40, stage.brickwork(), 9, 3, balcony=False, dressed=False, crown=None, arched=False, seed=5)


def battlements():
    """A small house with a battlemented roof and pale corners, further along the shore."""
    return townhouse("Battlemented house", 9.0, 8.0, 3.7, 7.30, stage.rubble("Darker rubble", ("7d705d", "6d614f", "8d806b", "5f5445", "7a6a55")), 3, 3, balcony=False, dressed=False, crown="merlons", arched=False, seed=8)


def beach_things(s):
    """Barrels, an upturned boat and a trestle, where the photograph has them."""
    from customs import barrel, boat, palette
    group = s.group
    b = Body("Barrels on the shingle", group, 0.004)
    for x, y, r in ((34.4, -2.0, 0.42), (35.95, -1.9, 0.44), (36.1, -0.55, 0.42)):
        hit, _ = s.on(x, y)
        barrel(b, x, y, hit.z - 0.04, r, 1.05)
    b.make(palette())
    b = Body("Upturned boat", group, 0.003)
    boat(b, 0, 0, 0, 0, 2.8, 1.10, 0.48, 3)
    o = b.make(palette())
    hit, _ = s.on(41.1, -3.75)   # seen from its end
    o.matrix_world = Matrix.Translation((41.1, -3.75, hit.z + 0.50)) @ Matrix.Rotation(-0.84, 4, "Z") @ Matrix.Rotation(pi + 0.12, 4, "X")
    b = Body("Trestle", group, 0.004)
    hit, _ = s.on(43.4, -2.8)
    b.slab(box(-1.05, -0.20, 1.05, 0.20), 0.52, 0.58, "deal")
    for x in (-0.72, 0.72):
        for k in (-1, 1):
            b.tube([(x + 0.05 * k, 0.30 * k, -0.06), (x, 0.09 * k, 0.53)], 0.03, "deal", 8)
        b.tube([(x, -0.21, 0.18), (x, 0.21, 0.18)], 0.018, "deal", 6)
    b.make(palette()).matrix_world = Matrix.Translation((43.4, -2.8, hit.z)) @ Matrix.Rotation(1.18, 4, "Z")


def scene(view=None):
    from village import castle, green, settle_in, village
    s = stage.Stage(AT, TURN, title="Carabinieri")
    shore = [(33.6, -6.5), (37.2, -6.6), (41.8, -7.3), (44.4, -7.9), (47.2, -9.4), (49.2, -10.4), (52, -12.2), (58, -15), (75, -18)]
    s.drown(Polygon([(-16, -90), (110, -90), (110, -14), (75, -12), (49, -8), (30, -2), (-16, -2)]))
    s.reclaim(Polygon([*QUAYLINE[:-1], *shore, (75, 40), (-16, 40)]))
    eye = (53.68, -13.13)
    s.face(eye, (18.3, -1.4), 42)
    s.dredge(Polygon([(-16, -40), (33.5, -40), (33.6, -7.0), *QUAYLINE[:-4][::-1]]), -2.4, 3.0)
    s.level(Polygon([*QUAYLINE, (-16, 11.2)]).buffer(-0.25), LIFT - 0.25, 0.6, "built")
    s.level(box(-60, 11.2, 75, 15.4), lambda x, y: LIFT + 0.62 + 0 * x, 1.5, "trod")
    s.level(box(-46, -8, -16.2, 11), LIFT + 0.4, 1.0, "trod")
    # The shingle climbs steeply for its first metres, as the feet of the barrels show, and then gently to the road. It goes on under the water.
    inland = Polygon([(8, -6.3), *shore, (95, -20), (95, 60), (8, 60)])

    def fall(x, y):
        d = -stage.apart(inland, x, y)
        return np.where(d > 0, stage.SEA - 0.02 + 0.42 * stage.smooth(d / 3.4) + (LIFT + 0.70 - stage.SEA - 0.40) * np.clip((d - 1.5) / 14.0, 0, 1), stage.SEA - 0.02 + 0.10 * np.maximum(d, -14))

    strip = Polygon([*shore, (75, 10.8), (24.0, 10.8)])
    wash = unary_union([strip, Polygon([(33.75, -6.7), *shore[1:], (75, -26), (52, -21), (42, -14), (33.75, -11)])])
    s.level(wash, fall, 1.6, "trod", rough=0.02)
    # On the print the ground runs level under the side door of the stone house, with no bank against its wall.
    s.level(box(20, 14.6, 85, 48), LIFT + 0.64, 6.0, "trod")
    homes = village(s, eye, 900, 0.9, avoid=unary_union([box(-46, -60, 75, 15.4), box(5, 15, 24, 28)]), dry=LIFT + 0.6)
    s.land(eye, mat=stage.ground(painted=0.4))
    s.sea(chop=2.6)
    s.beach(wash, stage.strand(hexa="b8ae9c", wet_low=0.5), 0.08, wet=0.17)
    s.put(quay()[0], z=LIFT)
    s.put(house()[0], z=LIFT)
    s.put(neighbour()[0], 7.0, 15.6, LIFT + 0.62)
    s.put(brick()[0], -31.0, -3.2, LIFT + 0.4)
    s.put(battlements()[0], -45.0, -11.0, LIFT + 0.4)
    settle_in(s, homes)
    castle(s)
    beach_things(s)
    s.pebbles(120000, 0.9, 15, (0.007, 0.022), "Fine shingle", 1)
    s.pebbles(30000, 1.2, 30, (0.014, 0.045), "Shingle stones", 2)
    s.pebbles(500, 2.5, 38, (0.05, 0.14), "Cobbles", 3, sunk=0.45, deep=0.5)
    green(s)
    import boats
    boats.fleet([("caique", -26, -17, 0.4), ("varka", -10, -12.5, 2.9), ("skiff", -35, -16, 0.2), ("blue", -44, -24, 2.6)], stage.SEA, s.group)
    import life
    for f in life.flag("state", 1.45, 0.97, 0.7, 5, 1.2, 0):
        if f.name not in s.group.objects:
            s.group.objects.link(f)
        f.matrix_world = Matrix.Translation((TOWER + 0.16, -0.14, LIFT + 14.1)) @ Matrix.Rotation(0.5, 4, "Z") @ f.matrix_world
    return s, dict(main=dict(at=(*eye, LIFT + 1.245), to=(eye[0] - 9.514, eye[1] + 3.081, LIFT + 1.245 + 0.438), lens=37.4, shift=0.0357, day="1938-04-21", hour=15.7, fstop=11))


if __name__ == "__main__":
    house()
