"""The submarine base at San Giorgio: the crew block, "Sing-Sing" to the men who lived in it, with its quay. 1937-40.

Local axes: x along the front from its middle, east to west; y from the water into the building. z = 0 is the ground at the wall's foot.
The front looks almost due north over the bay of Portolago.

* The photograph of about 1950, when the block was a technical school, was taken from the shore to the east. The camera is solved from the
  corners of the building on the survey of today (footprint 4346) together with the mountain behind it: 3.2 m above the water, with a lens
  equal to 41 mm, tilted up 3.5 degrees. The building alone would allow 39 to 43. With that, every opening on the two fronts can be
  measured on the print: wings of five windows, 1.15 by 2.41 m, on a bay of 4.9 m; a recess of six small windows, 3.65 m back; the door in
  its last bay; the parapet at 20 m. The picture "main" is taken from the same spot.
* The photograph of the motor torpedo boat MS 26, taken from a ship to the west in the war, shows the quay as a sheer dark face, the
  officers' block with its two wings and its loggia, and the masts in front of it.
* The air photographs of 27 November 1942 give the quay line, and show craft lying stern to it: motor boats before the base barracks,
  longer hulls, probably submarines, to the west of them.
* The engineer Filippo Cerenzia's list of the works of 1937-40 has a quay for twelve submarines, its wall of pozzolana concrete faced
  above the water in cut stone; barracks for 500 submariners; and barracks for 50 submarine officers. That these are the two blocks here
  is a deduction, a safe one.

(inferred) The colour of the walls, a light ochre as on the airmen's barracks at Lepida. The rooms. The backs of the buildings. The
banners, the signal mast and the flags on the boats: hung for the first Sunday of June, the national holiday. Which berth a submarine had
in peacetime. The paving of the quay. The Greek letters, the emblem and the ball courts of the school are left out.
"""

import random
from math import atan2, cos, degrees, pi, radians, sin

import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import stage
import materials as M
from gonia import begin, end, rooms
from kit import Body, Path, casement, ledge, rect, steps, stone

AT, TURN = (2573.15, -5702.2), 182.4
LIFT = 1.25
HALF, SET, TOP = 38.58, 3.65, 20.05                                # half the front, the depth of the recess, the parapet
EAST, WEST = -13.55, 12.43                                         # where the recess starts and stops
BAYS = (-35.9, -31.1, -26.3, -21.3, -16.4, 15.4, 20.3, 25.4, 30.45, 35.4)
SILLS, WIDE, HIGH = (1.60, 5.66, 10.42, 15.20), 1.15, 2.41
SMALL, LOW = (-7.3, -3.95, -0.4, 3.0, 6.47, 10.55), (2.52, 6.12, 10.98, 15.84)
FLOORS = [(0.78, 4.52), (4.78, 9.30), (9.56, 14.08), (14.34, 18.86)]
# The edge of the quay, from the rocks at the east end to the spur, and on round it.
EDGE = [(-77.5, -86.0), (-74.0, -69.0), (-67.5, -58.6), (-56.0, -47.6), (-44.0, -39.8), (-28.0, -34.6), (-2.0, -32.6), (60.0, -32.2), (122.0, -32.4), (126.5, -43.6), (133.5, -42.0), (190.0, -14.0)]
OFFICERS = (-99.4, -42.7), degrees(atan2(40.4, 38.0))
STERNS = ((52.0, 0), (67.0, 3))                                    # where the submarines lie
BERTH = -36.4                                                      # the line of their sterns


def looks(o, name="Ochre render", hexa="d2bc95"):
    o.mats.update(wall=M.plaster(name, hexa, rough=0.93, grain=0.9, dust=0.35), base=M.plaster(name + " plinth", "b3a285", 0.93, 1.0, 0.55), trim=M.plaster("Cement dressings", "c9bea6", 0.9, 0.7, 0.35),
                  joinery=M.paint("Grey-green joinery", "5c665a", 0.45), roof=M.surface("Roof tiles", "precast_stone_paving", "a99b84", 0.6, 0.4, 0.003), cap=M.plaster("Parapet cap", "b9ad95", 0.9, 0.7, 0.4),
                  cotton=M.paint("Barrack curtain", "cfc7b2", 0.95), lampiron=M.paint("Black iron", "26282a", 0.45, 0.4))
    return o


def flap(o, path, s, z, w, h, out=0.52, frame=0.05):
    """A small top-hung window, pushed open at the foot."""
    p = lambda u, t, d: path.map(s + u, z + h * t - (0.02 if t else 0.0), 0.02 + (1 - t) * out + d)
    k = frame / h
    e = w / 2 - 0.02
    for a, b, c, d in ((-e, e, 0, k), (-e, e, 1 - k, 1), (-e, -e + frame, k, 1 - k), (e - frame, e, k, 1 - k), (-0.012, 0.012, k, 1 - k)):
        q = [(a, c), (b, c), (b, d), (a, d)]
        front, back = [p(u, t, 0.018) for u, t in q], [p(u, t, -0.018) for u, t in q]
        o.wood.face(front, "joinery")
        o.wood.face(back[::-1], "joinery")
        for i in range(4):
            j = (i + 1) % 4
            o.wood.face([front[i], back[i], back[j], front[j]], "joinery")
    for d, turn in ((0.002, 1), (-0.002, -1)):
        o.panes.face([p(u, t, d) for u, t in ((-e + frame, k), (e - frame, k), (e - frame, 1 - k), (-e + frame, 1 - k))][::turn], "glass")
    o.wood.panel(path, rect(s, z, w, h).difference(rect(s, z + 0.05, w - 0.10, h - 0.10)), -0.09, -0.15, "joinery", "joinery", "joinery", "joinery")
    for u in (-e + 0.03, e - 0.03):
        o.iron.tube([path.map(s + u, z + 0.10, -0.10), p(u, 0.12, -0.02)], 0.006, "lampiron", 6)


def light(o, path, s, z):
    """A bracket lamp over a door: an iron arm and an enamelled shade."""
    a, b = path.map(s, z, 0.0), path.map(s, z + 0.10, 0.34)
    o.iron.tube([a, path.map(s, z + 0.16, 0.14), b, path.map(s, z + 0.02, 0.42)], 0.014, "lampiron", 8)
    q = path.map(s, z, 0.42)
    o.iron.turned(q.x, q.y, [(0.0, z + 0.03), (0.05, z + 0.02), (0.15, z - 0.06), (0.16, z - 0.08), (0.145, z - 0.075), (0.045, z + 0.0), (0, z + 0.0)], "lampiron", 24)
    o.soft.turned(q.x, q.y, [(0, z - 0.11)] + [(0.045 * sin(pi * k / 8), z - 0.065 - 0.045 * cos(pi * k / 8)) for k in range(1, 8)] + [(0, z - 0.02)], "milk", 16)


def crew():
    """The crew block."""
    o = looks(begin("San Giorgio, crew block"))
    pts = [(-HALF, 0), (EAST, 0), (EAST, SET), (WEST, SET), (WEST, 0), (HALF, 0), (HALF, 26.4), (13.9, 26.4), (13.9, 20.2), (7.7, 20.2), (7.7, 18.85), (-7.5, 18.85), (-7.5, 13.4), (-13.3, 13.4), (-13.3, 23.0), (-HALF, 23.0)]
    path = Path.poly(pts, closed=True)
    at = path.at
    t = 0.48
    front = lambda x: at[0] + x + HALF if x < EAST else at[2] + x - EAST if x < WEST else at[4] + x - WEST
    holes = []

    def tall(s, z, rows=4):
        holes.append(rect(s, z, WIDE, HIGH))
        casement(o.wood, o.panes, path, s, z, WIDE, HIGH, 2, rows, -0.22, "joinery")
        o.beads(path, s, z, WIDE, HIGH, 2, -0.22, "joinery")
        ledge(o.trims, path, s - WIDE / 2 - 0.05, s + WIDE / 2 + 0.05, z - 0.07, 0.055, 0.075, "trim", into=0.19, fall=0.014)
        if o.rnd.random() < 0.6:
            half = WIDE * o.rnd.uniform(0.16, 0.42)
            for k in (-1, 1):
                o.curtain(path, s + k * (WIDE - half) / 2, z - 0.05, half, HIGH + 0.05, -0.46)

    def small(s, z, open_=False):
        w, h = 1.26, 1.32
        holes.append(rect(s, z, w, h))
        if open_:
            flap(o, path, s, z, w, h)
        else:
            casement(o.wood, o.panes, path, s, z, w, h, 2, 2, -0.20, "joinery")
            o.beads(path, s, z, w, h, 2, -0.20, "joinery")
        ledge(o.trims, path, s - w / 2 - 0.05, s + w / 2 + 0.05, z - 0.065, 0.05, 0.07, "trim", into=0.17, fall=0.012)
    for z in SILLS:
        for x in BAYS:
            tall(front(x), z)
        for y in (2.7, 6.55, 10.4, 14.25, 18.1):
            tall(at[15] + 23.0 - y, z)                              # the east end
        for y in (2.7, 6.55, 10.4, 14.25, 18.1, 21.95):
            tall(at[5] + y, z)                                      # the west end
        for x in (17.0, 21.5, 26.0, 30.5, 35.0):
            tall(at[6] + HALF - x, z)
        for x in (-16.5, -21.0, -25.5, -30.0, -35.0):
            tall(at[14] + -13.3 - x, z)
    for k, z in enumerate(LOW):
        for x in SMALL[:-1] if k == 0 else SMALL:
            small(front(x), z, k == 3)
        for x in (5.0, 1.7, -1.7, -5.0):
            small(at[10] + 7.7 - x, z)
    # The door, in the last bay of the recess, on a slab with three steps; a flat hood above.
    s, f = front(10.55), 0.78
    holes.append(rect(s, f, 1.40, 2.96))
    o.door(path, s, f, 1.40, 2.96, leaf=2.30, leaves=2, d=-0.20, mat="joinery")
    o.plinth.slab(box(8.9, SET - 1.75, 12.20, SET), -0.20, f, "trim")
    steps(o.plinth, 8.9, SET - 1.75, 12.20, SET, "x0", 0.156, 0.32, 4, "trim", base=0.0)
    ledge(o.trims, path, s - 1.15, s + 1.15, f + 3.08, 0.85, 0.13, "trim", into=0.02, fall=0.02)
    light(o, path, s + 1.05, 3.45)
    for x in (-5.6, 1.3, 8.4):
        light(o, path, front(x), 8.25)
    o.walls.wall(path, t, -0.8, TOP, holes, "wall", "inside", "wall", "cap")
    o.foot(path, 1.15, "base", 0.018, gaps=[(s - 0.75, s + 0.75)], z0=-0.7)
    # A thin cap on the parapet, the vents of the washrooms, and rainwater in the corners of the recess.
    o.trims.profile(path, [(-t - 0.03, TOP), (0.035, TOP), (0.045, TOP + 0.012), (0.045, TOP + 0.07), (-t - 0.03, TOP + 0.085)], "cap")
    for x in (-5.3, 1.25, 7.9):
        u = front(x)
        o.iron.tube([path.map(u, 0.05, 0.075), path.map(u, 14.10, 0.075), path.map(u, 14.35, 0.10), path.map(u, 14.43, 0.20), path.map(u, 14.31, 0.27)], 0.048, "zinc", 12)
        for z in np.arange(1.2, 14.0, 2.2):
            o.iron.block(path, u - 0.065, u + 0.065, z, z + 0.03, 0.13, 0.002, "zinc")
    for x in (EAST + 0.22, WEST - 0.22):
        o.pipe(path, front(x), 0.05, TOP - 1.0)
    # Roof, floors and the walls behind the windows.
    plan = Polygon(pts).buffer(-t + 0.02, join_style=2)
    o.floors.slab(plan, 19.02, 19.30, "roof", under="inside")
    cross = [((x, 0.4), (x, 7.0)) for x in (-28.8, -18.8, 17.8, 27.9)] + [((-HALF + 0.4, 7.0), (EAST - 0.4, 7.0)), ((WEST + 0.4, 7.0), (HALF - 0.4, 7.0)), ((EAST + 0.4, 9.5), (WEST - 0.4, 9.5))]
    cross += [((x, SET + 0.4), (x, 9.5)) for x in (-5.6, 1.3, 8.4)] + [((x, 7.0), (x, 22.0)) for x in (-24.0, 26.0)]
    rooms(o, plan, FLOORS, cross)
    # Rows of iron bunks stand under the windows: only their ends show.
    for x in BAYS:
        for a, _ in FLOORS:
            for k in (-1, 1):
                u = x + k * 1.45
                for y in (0.75, 2.65):
                    o.inner.tube([(u - 0.40, y, a), (u - 0.40, y, a + 1.55), (u + 0.40, y, a + 1.55), (u + 0.40, y, a)], 0.016, "lampiron", 6)
                for z in (0.42, 1.20):
                    o.inner.slab(box(u - 0.39, 0.76, u + 0.39, 2.64), a + z, a + z + 0.13, "cotton")
    return end(o)


def base():
    """The base barracks to the west, three storeys over a row of tall openings, with the low link to the crew block."""
    o = looks(begin("San Giorgio, base barracks"), "Ochre render, base", "d6c19b")
    x0, x1, y0, d, top = 49.8, 97.8, 4.2, 14.2, 13.9
    path = Path.poly([(x0, y0), (x1, y0), (x1, y0 + d + 13.6), (x1 - 12.6, y0 + d + 13.6), (x1 - 12.6, y0 + d), (x0, y0 + d)], closed=True)
    at, t = path.at, 0.45
    holes = []

    def hole(s, z, w, h, rows, leaves=2):
        holes.append(rect(s, z, w, h))
        casement(o.wood, o.panes, path, s, z, w, h, leaves, rows, -0.20, "joinery")
        o.beads(path, s, z, w, h, leaves, -0.20, "joinery")
        ledge(o.trims, path, s - w / 2 - 0.05, s + w / 2 + 0.05, z - 0.065, 0.05, 0.07, "trim", into=0.17, fall=0.012)
    for k in range(12):
        for z in (5.75, 9.90):
            hole(2.35 + 3.85 * k, z, 1.32, 1.55, 2)
    for k in range(16):
        s = 4.5 + 2.78 * k
        if k in (5, 11):
            holes.append(rect(s, 0.30, 1.78, 3.40))
            o.door(path, s, 0.30, 1.78, 3.40, leaf=2.40, leaves=2, d=-0.18, mat="joinery")
        else:
            hole(s, 1.20, 1.78, 2.50, 3, 3)
    for y in (3.2, 7.1, 11.0):
        for z in (5.75, 9.90):
            hole(at[5] + d - y, z, 1.32, 1.55, 2)
    for y in np.arange(3.0, 27, 3.9):
        for z in (1.6, 5.75, 9.90):
            hole(at[1] + y, z, 1.32, 1.55, 2)
    o.walls.wall(path, t, -0.8, top, holes, "wall", "inside", "wall", "cap")
    o.foot(path, 1.0, "base", 0.018, gaps=[(4.5 + 2.78 * k - 0.95, 4.5 + 2.78 * k + 0.95) for k in (5, 11)], z0=-0.7)
    o.trims.profile(path, [(-t - 0.03, top), (0.035, top), (0.045, top + 0.012), (0.045, top + 0.07), (-t - 0.03, top + 0.085)], "cap")
    plan = Polygon([(p[0], p[1]) for p in [(x0, y0), (x1, y0), (x1, y0 + d + 13.6), (x1 - 12.6, y0 + d + 13.6), (x1 - 12.6, y0 + d), (x0, y0 + d)]]).buffer(-t + 0.02, join_style=2)
    o.floors.slab(plan, 13.0, 13.25, "roof", under="inside")
    rooms(o, plan, [(0.30, 4.55), (4.80, 8.80), (9.05, 12.9)], [((x0 + 0.4, y0 + 7.0), (x1 - 0.4, y0 + 7.0))] + [((x, y0 + 0.4), (x, y0 + 7.0)) for x in (61.0, 72.5, 84.0)])
    for k in (2, 8, 14):
        light(o, path, 3.1 + 2.78 * k, 4.35)
    # The link
    p = Path.poly([(HALF - 0.05, y0 + 0.25), (x0 + 0.05, y0 + 0.25)])
    cut = [rect(9.5, 1.20, 1.40, 2.50), rect(5.2, 1.20, 1.40, 2.50), rect(1.9, 0.30, 1.3, 2.6)]
    for q, rows in zip(cut[:2], (3, 3)):
        c = (q.bounds[0] + q.bounds[2]) / 2
        casement(o.wood, o.panes, p, c, 1.20, 1.40, 2.50, 2, rows, -0.20, "joinery")
        ledge(o.trims, p, c - 0.75, c + 0.75, 1.135, 0.05, 0.07, "trim", into=0.17, fall=0.012)
    o.door(p, 1.9, 0.30, 1.3, 2.6, leaf=2.55, leaves=2, d=-0.18, mat="joinery")
    o.walls.wall(p, 0.4, -0.8, 8.5, cut, "wall", "inside", "wall", "cap")
    o.trims.profile(p, [(-0.43, 8.5), (0.035, 8.5), (0.045, 8.51), (0.045, 8.57), (-0.43, 8.585)], "cap")
    o.floors.slab(box(HALF, y0 + 0.62, x0, y0 + 11), 7.7, 7.95, "roof", under="inside")
    o.inner.wall(Path.poly([(HALF, y0 + 6), (x0, y0 + 6)]), 0.12, -0.2, 7.7, face="inside", back="inside")
    return end(o)


def officers():
    """The submarine officers' block: two wings and a loggia between them. Its own axes: x along the front, y into the building."""
    o = looks(begin("San Giorgio, officers' block"), "Officers' render", "e4dac4")
    pts = [(0, 0), (15.3, 0), (15.3, 7.3), (39.1, 7.3), (39.1, 0), (55.4, 0), (55.4, 14.1), (39.4, 14.1), (38.2, 22.8), (0, 22.8)]
    path = Path.poly(pts, closed=True)
    at, t, top = path.at, 0.42, 8.6
    holes = []

    def hole(s, z, w, h, rows, leaves=2, open_=False):
        holes.append(rect(s, z, w, h))
        if open_:
            flap(o, path, s, z, w, h, 0.42)
        else:
            casement(o.wood, o.panes, path, s, z, w, h, leaves, rows, -0.18, "joinery")
            o.beads(path, s, z, w, h, leaves, -0.18, "joinery")
        ledge(o.trims, path, s - w / 2 - 0.05, s + w / 2 + 0.05, z - 0.065, 0.05, 0.07, "trim", into=0.15, fall=0.012)
    for k in range(5):
        hole(2.45 + 2.6 * k, 5.55, 1.15, 1.10, 1, open_=True)
        hole(2.45 + 2.6 * k, 1.55, 1.15, 1.45, 2)
    for k in range(3):
        hole(at[4] + 3.4 + 4.6 * k, 5.55, 1.35, 1.10, 1, open_=True)
        holes.append(rect(at[4] + 3.4 + 4.6 * k, 0.35, 1.35, 2.75))
        o.door(path, at[4] + 3.4 + 4.6 * k, 0.35, 1.35, 2.75, leaf=2.3, leaves=2, d=-0.18, mat="joinery")
    for k in range(5):
        hole(at[5] + 2.2 + 2.45 * k, 5.55, 1.05, 1.10, 1, open_=True)
        hole(at[5] + 2.2 + 2.45 * k, 1.55, 1.05, 1.45, 2)
    for y in (2.6, 5.0):                                            # the sides of the wings, on the court
        hole(at[1] + y, 5.55, 1.0, 1.10, 1)
        hole(at[3] + 7.3 - y, 5.55, 1.0, 1.10, 1)
    for k in range(9):                                              # behind the loggia
        s = at[2] + 1.75 + 2.54 * k
        holes += [rect(s, 0.35, 1.35, 2.75), rect(s, 4.75, 1.35, 2.35)]
        o.door(path, s, 0.35, 1.35, 2.75, leaf=2.3, leaves=2, d=-0.18, mat="joinery")
        casement(o.wood, o.panes, path, s, 4.75, 1.35, 2.35, 2, 3, -0.18, "joinery")
        o.beads(path, s, 4.75, 1.35, 2.35, 2, -0.18, "joinery")
    o.walls.wall(path, t, -0.8, top, holes, "wall", "inside", "wall", "cap")
    o.trims.profile(path, [(-t - 0.03, top), (0.035, top), (0.045, top + 0.012), (0.045, top + 0.07), (-t - 0.03, top + 0.085)], "cap", 0, at[2])
    o.trims.profile(path, [(-t - 0.03, top), (0.035, top), (0.045, top + 0.012), (0.045, top + 0.07), (-t - 0.03, top + 0.085)], "cap", at[3], None)
    # The gallery and the roof of the loggia, carried across between the wings.
    o.floors.slab(box(15.3, 3.6, 39.1, 7.3), 4.25, 4.62, "roof", "wall", "inside")
    o.floors.slab(box(15.3, 2.6, 39.1, 7.3), 7.95, 8.60, "roof", "wall", "inside")
    front = Path.poly([(15.3, 3.6), (39.1, 3.6)])
    o.walls.wall(front, 0.18, 4.6, 5.50, (), "wall", "wall", "wall", "cap")
    for k in range(7):
        x = 15.3 + 23.8 * (k + 0.5) / 7
        o.walls.slab(box(x - 0.17, 3.66, x + 0.17, 4.0), 0.0, 4.26, "wall")
        o.walls.slab(box(x - 0.13, 3.62 + 0.20, x + 0.13, 4.08), 4.6, 7.96, "wall")
    o.plinth.slab(box(15.3, 2.2, 39.1, 7.3), -0.3, 0.34, "trim")
    o.plinth.slab(box(15.3, 1.8, 39.1, 2.2), -0.3, 0.17, "trim")
    plan = Polygon(pts).buffer(-t + 0.02, join_style=2)
    o.floors.slab(plan, 7.75, 7.95, "roof", under="inside")
    rooms(o, plan, [(0.34, 4.1), (4.4, 7.7)], [((0.4, 7.0), (14.9, 7.0)), ((39.5, 7.0), (55.0, 7.0)), ((15.3, 12.4), (39.1, 12.4))])
    return end(o)


def quay(s):
    """The quay: cut stone above the water, a worn stone kerb, a strip of cement and the made ground behind it."""
    line = Path.poly(EDGE)
    e = LineString(EDGE)
    strip = lambda a, b: e.buffer(b, cap_style=2, join_style=2, single_sided=True).difference(e.buffer(a, cap_style=2, join_style=2, single_sided=True)) if a else e.buffer(b, cap_style=2, join_style=2, single_sided=True)
    group = s.group
    mats = dict(cut=M.harbour("Quay ashlar", "9f927b", "7d7260"), mortar=M.harbour("Quay joints", "7b705e", "5d5446"), kerb=M.harbour("Quay kerb", "a89c86", "867b68"), cement=M.cast(M.surface("Quay cement", "brushed_concrete_2", "a99e8a", 0.75, 0.7, 0.004)),
                yard=M.cast(M.surface("Yard cement", "brushed_concrete_2", "aea38e", 0.7, 0.6, 0.004, turn=0.4)),
                iron=M.paint("Ring iron", "33302c", 0.6, 0.5), rope=M.paint("Hemp", "9c8a66", 0.95))
    b = Body("Quay • core", group, 0.0)
    b.slab(strip(0, 5.2), -6.0, LIFT - 0.36, "mortar")
    b.make(mats)
    b = Body("Quay • cut stone", group, 0.0)
    # Large squared blocks in even courses, laid one by one where a camera can see them.
    r = random.Random(12)
    tops = [-0.75, -0.30, 0.13, 0.55, LIFT - 0.36]
    for j, (z0, z1) in enumerate(zip(tops, tops[1:])):
        u = -r.uniform(0.2, 0.9)
        while u < line.length:
            w = r.uniform(0.75, 1.35)
            a, c = max(u, 0) + 0.006, min(u + w, line.length) - 0.006
            u += w
            p = line.map((a + c) / 2, 0, 0)
            if c - a < 0.1 or not s.seen(np.array([p.x]), np.array([p.y])) and abs(p.x) > 60:
                continue
            stone(b, line, a, c, z0 + 0.006, z1 - 0.006, 0.035 + r.uniform(-0.008, 0.008), "cut", r, 0.022)
    b.make(mats)
    b = Body("Quay • kerb", group, 0.014)
    u = 0.0
    while u < line.length - 0.3:
        w = min(r.uniform(1.1, 1.7), line.length - u)
        b.block(line, u + 0.004, u + w - 0.004, LIFT - 0.358, LIFT - 0.10 + r.uniform(-0.004, 0.004), 0.06, -0.62, "kerb")
        u += w
    b.make(mats)
    b = Body("Quay • cement", group, 0.004)
    joints = [LineString([line.map(q, 0, -0.5)[:2], line.map(q, 0, -4.62)[:2]]).buffer(0.006) for q in np.arange(1.5, line.length, 3.0)]
    b.slab(strip(0.63, 4.60).difference(unary_union(joints)), LIFT - 0.34, LIFT - 0.105, "cement")
    # A flush course of stone parts the quay's bays, which follow the water, from the yard's, which follow the building.
    course = [LineString([line.map(q, 0, -4.3)[:2], line.map(q, 0, -5.3)[:2]]).buffer(0.004) for q in np.arange(0.55, line.length, 1.1)]
    b.slab(strip(4.612, 4.99).difference(unary_union(course)), LIFT - 0.34, LIFT - 0.104, "kerb")
    # The parade ground behind it, cast in bays of four metres.
    ground = Polygon([EDGE[0], *EDGE[1:9], (122, -7), (100, -4.5), (47, -4.5), (45, -2.0), (HALF + 3, -2.0), (-HALF - 3, -2.0), (-56, -14), (-74, -34), (-120, -30)]).buffer(0)
    yard = ground.difference(strip(0, 5.0).buffer(0.004))
    lines = [LineString([(x, -110), (x, 10)]).buffer(0.007) for x in np.arange(-80, 124, 4.0)] + [LineString([(-90, y), (130, y)]).buffer(0.007) for y in np.arange(-70, 0, 4.0)]
    b.slab(yard.difference(unary_union(lines)), LIFT - 0.34, LIFT - 0.106, "yard")
    # The joints are filled with mortar to just below the surface.
    b.slab(ground.union(strip(0, 5.02)).buffer(0.05).buffer(-0.68), LIFT - 0.36, LIFT - 0.112, "mortar")
    b.make(mats)
    return mats


def dress(s, mats, wind):
    """What stands on the quay and what flies over it on the first Sunday of June."""
    import banners
    import boats
    import customs
    import life
    import ships
    from mathutils import Matrix, Vector

    def link(objects):
        for o in objects:
            if not o.users_collection:
                s.group.objects.link(o)
        return objects
    top = LIFT - 0.10
    # On the fronts
    for x, y, seed in ((-26.3, 0.0, 21), (25.4, 0.0, 22), (1.25, SET, 23)):
        s.put([banners.hang("savoy", 3.35, 2.05, seed, slack=1.5, ties=3, name="Banner")], x - 1.675, y - 0.16, LIFT + 15.06)
    s.put(link(life.flag("state", 2.10, 1.40, 0.30, 31, 3.1, 40)), 10.55, SET - 0.02, LIFT + 4.75)
    # The signal mast on the quay: a pole with a yard and a gaff, its stays, the flag at the gaff and signals on the halyards.
    b = Body("Signal mast", s.group, 0.0)
    looks_ = dict(mats, spar=M.paint("White spar", "e6e0d0", 0.45), stay=M.paint("Mast wire", "3a3a38", 0.5, 0.6), block=M.plaster("Mast block", "b9ad95"))
    mx, my, z = -8.0, -24.5, top
    b.slab(box(mx - 0.7, my - 0.7, mx + 0.7, my + 0.7), z - 0.2, z + 0.42, "block")
    b.turned(mx, my, [(0, z + 0.4), (0.115, z + 0.4), (0.105, z + 8.0), (0.060, z + 14.6), (0.085, z + 14.62), (0.085, z + 14.70), (0, z + 14.74)], "spar", 24)
    b.tube([(mx - 3.2, my, z + 10.2), (mx, my - 0.10, z + 10.2), (mx + 3.2, my, z + 10.2)], 0.040, "spar", 12)
    gaff = (mx + 2.6, my + 0.25, z + 11.6)
    b.tube([(mx, my, z + 9.3), gaff], 0.036, "spar", 10)
    for a in range(4):
        q = pi / 4 + a * pi / 2
        b.tube([(mx, my, z + 9.9), (mx + 4.2 * cos(q), my + 4.2 * sin(q), z)], 0.007, "stay", 5)
    for u in (-3.1, 3.1):
        b.tube([(mx + u, my, z + 10.18), (mx + u * 0.16, my - 0.1, z + 1.4)], 0.004, "stay", 4)
    b.tube([gaff, (mx + 0.2, my, z + 1.5)], 0.004, "stay", 4)
    b.make(looks_)
    ensign = link(life.flag("state", 2.40, 1.60, 0.42, 33, 2.2, 0))
    s.put(ensign, gaff[0], gaff[1], gaff[2] - 2.15)
    # No signals on the halyard: dressing overall is known for ships in commission, and for nothing ashore.
    # The submarines, stern to the quay, dressed overall.
    first = None
    for n, (x, off) in enumerate(STERNS):
        if first is None:
            first = link(ships.submarine())
            boat = first
        else:
            boat = [o.copy() for o in first]
            for o in boat:
                s.group.objects.link(o)
                o.matrix_world = Matrix()
        y = BERTH - 30.1 - off * 0.3
        s.put(boat, x, y, stage.SEA, turn=-90 + (0.7 if n else -0.5))
        turn = Matrix.Translation((x, y, stage.SEA)) @ Matrix.Rotation(radians(-90 + (0.7 if n else -0.5)), 4, "Z")
        at = lambda *p: turn @ Vector(p)
        banners.overall([at(*p) for p in ships.DRESS], (0.62, 0.52), 0.09, wind, 40 + n, f"Signals, submarine {n + 1}")
        # Its gangway, its stern lines and the ropes to the bollards
        g = Body("Gangway", s.group, 0.004)
        looks2 = dict(plank=M.boards("Gangway boards", "wood_table_001", "a48c66", 0.7), rail=M.paint("Gangway iron", "5d625f", 0.5, 0.5))
        a, c = at(-23.5, 0.0, 1.42), Vector((x + 0.2, -31.0, top + 0.03))
        way = c - a
        side = Vector((way.y, -way.x, 0)).normalized()
        for k in (-1, 0, 1):
            q = [a + side * (k * 0.27 - 0.13), c + side * (k * 0.27 - 0.13), c + side * (k * 0.27 + 0.13), a + side * (k * 0.27 + 0.13)]
            up = Vector((0, 0, 0.04))
            g.face([tuple(p + up) for p in q[::-1]], "plank")
            g.face([tuple(p) for p in q], "plank")
            for i in range(4):
                j = (i + 1) % 4
                g.face([tuple(q[i]), tuple(q[i] + up), tuple(q[j] + up), tuple(q[j])], "plank")
        for k in (-0.42, 0.42):
            for t in np.linspace(0.02, 0.98, 6):
                p = a.lerp(c, t) + side * k
                g.tube([tuple(p), tuple(p + Vector((0, 0, 0.95)))], 0.014, "rail", 8)
            for h in (0.50, 0.93):
                g.tube([tuple(a.lerp(c, t) + side * k + Vector((0, 0, h - 0.05 * sin(pi * (t * 5 % 1))))) for t in np.linspace(0.02, 0.98, 31)], 0.009, "rail", 6)
        g.make(looks2)
        for k in (-1, 1):
            boats.rope(at(-23.2, k * 0.95, 1.52), (x + k * 7.0, -31.2, top + 0.34), 0.45, mats["rope"], s.group, "Stern line")
    for x in (-52, -40, -28, -16, -4, 8, 20, 30, 45, 59, 60.5, 74, 88, 102, 116):
        y = np.interp(x, [p[0] for p in EDGE[:9]], [p[1] for p in EDGE[:9]])
        s.put(link(life.bollard()), x, y + 1.25, top)
    # Stores on the quay
    b = Body("Quay stores", s.group, 0.003)
    m = dict(customs.palette())
    r = np.random.default_rng(8)
    for x, y in ((14.0, -27.5), (15.4, -27.2), (14.7, -26.0), (66.0, -26.0), (67.4, -26.4), (-36.0, -29.0), (-37.3, -28.4), (-35.6, -27.7), (-38.2, -29.9)):
        customs.crate(b, x, y, top, r.uniform(0.9, 1.25), r.uniform(0.6, 0.8), r.uniform(0.5, 0.75), r.uniform(-14, 14))
    customs.crate(b, 14.5, -27.1, top + 0.72, 0.9, 0.6, 0.5, 22)
    for x, y in ((17.2, -27.0), (17.8, -26.7), (-33.8, -29.4), (-33.2, -28.9), (-33.9, -28.6), (68.9, -25.8)):
        customs.barrel(b, x, y, top)
    for x, y in ((-26.8, -32.0), (33.2, -29.6), (57.4, -29.8), (10.4, -30.2)):
        customs.coil(b, x, y, top)
    b.make(m)


def scene(view=None):
    s = stage.Stage(AT, TURN, title="San Giorgio")
    eyes = dict(main=(-72.03, -55.86), quay=(95.0, -125.0))
    eye = eyes[view or "quay"]
    s.face(eye, (20.0, 0.0), 40)
    land = Polygon(EDGE + [(190, 60), (-77.5, 60)])
    s.reclaim(land)
    s.drown(Polygon(EDGE + [(190, -170), (-60, -170)]))
    inner = LineString(EDGE).buffer(1.6, cap_style=2, join_style=2, single_sided=True)     # hidden under the quay itself
    s.dredge(Polygon(EDGE + [(190, -170), (-60, -170)]).union(inner), -8.0, 0.8)
    s.level(Polygon(EDGE[1:] + [(190, 6), (112, 6), (102, 34), (80, 34), (40, 30), (-38, 27), (-52, 12), (-62, 0), (-120, -26), (-101, -47), (-82, -62)]), LIFT - 0.13, 3.0, "trod", rough=0.03)
    s.level(Polygon(EDGE[1:9] + [(122, -8), (100, -5.5), (47, -5.5), (45, -3.0), (-HALF - 2, -3.0), (-55, -15), (-73, -35)]), LIFT - 0.30, 0.8, "trod")
    s.land(eye)
    s.sea(chop=1.0)
    s.put(crew()[0], z=LIFT)
    s.put(base()[0], z=LIFT)
    if (view or "quay") == "quay":
        s.put(officers()[0], *OFFICERS[0], LIFT, turn=OFFICERS[1])
    # A light air: off the hill in the evening, off the water in the morning.
    dress(s, quay(s), (-0.80, -0.60) if (view or "quay") == "quay" else (-0.94, 0.34))
    s.keep(box(-HALF - 1.5, -34, HALF + 1.5, 28), box(HALF, -34, 99.5, 34), Polygon(EDGE + [(190, 4), (-62, 0), (-120, -26)]))
    s.scatter("rock", 5200, 18, 420, (0.4, 1.9), gather=0.9, name="Rocks", lowest=LIFT + 0.6, seed=2)
    s.scatter("lentisk", 6500, 20, 620, (0.7, 2.1), gather=0.85, name="Lentisk", lowest=LIFT + 0.4, seed=3)
    s.carpet(20, 480, 0.7, 120000, lowest=LIFT + 0.4, name="Near", seed=4)
    # From the quay the hill is seen between 500 m and 1,400 m off.
    s.carpet(480, 1450, 0.9, 210000, name="Far", stones=0.35, seed=14)
    s.scatter("lentisk", 3500, 500, 1450, (0.5, 1.5), gather=0.95, name="Far lentisk", seed=5)
    s.scatter("olive", 90, 60, 700, (2.8, 5.0), gather=1.0, name="Wild olives", steepest=0.9, seed=6)
    s.plant("gum", [(66.0, -5.5), (71.5, -4.8), (90.0, -5.0)], (3.6, 5.2), seed=9)
    turn = radians(42.03)
    views = dict(
        quay=dict(at=(*eyes["quay"], 3.1), to=(95.0 - 10 * cos(radians(55.5)), -125.0 + 10 * sin(radians(55.5)), 3.75), lens=38.0, day="1939-06-04", hour=18.0, fstop=9, shape=0.625),
        main=dict(at=(*eyes["main"], 3.22), to=(eyes["main"][0] + 10 * cos(turn), eyes["main"][1] + 10 * sin(turn), 3.22 + 0.616), lens=41.03, level=False, day="1939-06-04", hour=6.6, fstop=11, shape=920 / 1404))
    return s, {k: v for k, v in views.items() if k == (view or "quay")}
