"""The post office at Agia Marina, beside the customs house.

Its own axes: x along the front that looks over the pier, y into the building; z = 0 is the pavement. It stands at 45 degrees to the
customs house (footprint 5839).

* The sheet of the customs house (Martinoli and Perotti 1999, p. 255) draws it in plan, hatched and marked RR.PP.: a block 9.9 m wide
  with a slightly narrower part, 8.4 m, set forward over the square. Placed with the rest of that sheet it falls on a building that
  still stands.
* A photograph of 2024 (The Leros Way) shows one corner of it: one floor, white, a flat roof behind a plain projecting band, a door
  in a moulded frame and a flag beside it. The postcard of 1932 shows the same corner before: tall sunk panels over a dark base.

(inferred) Everything on the front beyond that: its middle door and two windows, the letters, the lamps, the letter box and the
bicycles. The heights are taken from the customs house next door. The room behind the windows.
"""

from math import cos, pi, radians, sin

from shapely.geometry import box

import stage  # noqa: F401
import materials as M
from dogana import band, panelled
from gonia import begin, end, rooms
from kit import Path, casement, ledge, rect, steps

HALF, WIDE, STEP, DEEP = 4.20, 4.95, 3.40, 9.60     # half the front, half the main block, how far the front stands out, the depth
FLOOR, TOP = 0.34, 4.92
PLACE = (-14.65, -4.65), 45.0                       # in the axes of the customs house


def house():
    from customs import lettering
    o = begin("Regie Poste")
    o.mats.update(wall=M.plaster("Post office limewash", "efeadd", rough=0.93, grain=1.1, dust=0.30), band=M.plaster("Edge limewash", "e9e4d6", rough=0.9, grain=0.8, dust=0.35), dark=M.plaster("Dark base", "8b8271", rough=0.93, grain=1.0, dust=0.5),
                  blue=M.paint("Green joinery", "4c6656", 0.46), bead=M.paint("Pale bead", "7f9482", 0.5), letter=M.paint("Letter blue", "2d3d56", 0.5), red=M.paint("Letter box red", "8c2a22", 0.32, 0.2),
                  roof=M.plaster("Limewashed roof", "e6e0d2", rough=0.95, grain=1.0, dust=0.5), milk=M.paint("Unlit globe", "e9e6dc", 0.12), counter=M.boards("Counter", "wood_table_001", "5f4128", 0.35), enamel=M.paint("Enamel white", "ece8dc", 0.2))
    pts = [(-HALF, 0), (HALF, 0), (HALF, STEP), (WIDE, STEP), (WIDE, DEEP), (-WIDE, DEEP), (-WIDE, STEP), (-HALF, STEP)]
    path = Path.poly(pts, closed=True)
    c, t = path.at, 0.45
    holes = []
    # The door in its raised frame, with a light over it
    s = HALF
    holes.append(rect(s, FLOOR, 1.36, 3.02))
    panelled(o, path, s, FLOOR, 1.30, 2.24, -0.24, ((0.14, 0.66), (0.78, 1.20), (1.32, 2.12)))
    o.wood.panel(path, rect(s, FLOOR, 1.36, 3.02).difference(rect(s, FLOOR - 1, 1.30, 3.98)), -0.20, -0.28, "blue", "blue", "blue", "blue")
    o.wood.block(path, s - 0.66, s + 0.66, FLOOR + 2.24, FLOOR + 2.32, -0.19, -0.29, "blue")
    casement(o.wood, o.panes, path, s, FLOOR + 2.32, 1.30, 0.66, 1, 1, -0.24, "blue", None, 0.024, bars=4)
    o.trims.panel(path, rect(s, FLOOR, 1.36 + 0.44, 3.02 + 0.22).difference(rect(s, FLOOR - 1, 1.356, 4.02)), 0.065, -0.01, "band", "band", "band", "band")
    ledge(o.trims, path, s - 1.06, s + 1.06, FLOOR + 3.24, 0.20, 0.12, "band", into=0.02)
    # Two tall windows with bars, and the sunk panels of the postcard at the corners
    for x in (-2.35, 2.35):
        u = s + x
        holes.append(rect(u, 1.22, 1.16, 2.14))
        casement(o.wood, o.panes, path, u, 1.22, 1.16, 2.14, 2, 4, -0.24, "blue", None, 0.026)
        o.beads(path, u, 1.22, 1.16, 2.14, 2, -0.24, "blue")
        o.trims.panel(path, rect(u, 1.22 - 0.02, 1.16 + 0.32, 2.14 + 0.18).difference(rect(u, 0.2, 1.156, 3.162)), 0.05, -0.01, "band", "band", "band", "band")
        ledge(o.trims, path, u - 0.80, u + 0.80, 1.08, 0.12, 0.10, "band", into=0.22)
        for k in range(6):
            q = u - 0.58 + 1.16 * (k + 0.5) / 6
            o.iron.tube([path.map(q, 1.225, -0.08), path.map(q, 3.355, -0.08)], 0.0095, "iron", 8)
        for z in (1.70, 2.88):
            o.iron.block(path, u - 0.58, u + 0.58, z, z + 0.03, -0.07, -0.09, "iron")
    sunk = []
    for a, wide in ((c[1] + STEP / 2, 1.7), (c[7] + STEP / 2, 1.7)):
        sunk.append(rect(a, 1.05, wide, 2.95))
    for a in (c[3] + 1.9, c[3] + 4.4, c[5] + 1.6, c[5] + 4.2):
        holes.append(rect(a, 1.35, 0.95, 1.75))
        o.window(path, a, 1.35, 0.95, 1.75, 2, 3, d=-0.20, sill="band", curtain=0.5, mat="blue")
    for q in (-2.7, 2.7):
        holes.append(rect(c[4] + WIDE + q, 1.35, 1.0, 1.75))
        o.window(path, c[4] + WIDE + q, 1.35, 1.0, 1.75, 2, 3, d=-0.20, sill="band", curtain=0.5, mat="blue")
    holes.append(rect(c[4] + WIDE, 0.12, 1.2, 2.7))
    panelled(o, path, c[4] + WIDE, 0.12, 1.18, 2.68, -0.24, ((0.14, 0.70), (0.84, 1.30), (1.44, 2.54)))
    o.walls.wall(path, t, -0.5, TOP, holes + sunk, back="inside")
    for q in sunk:
        o.walls.panel(path, q.buffer(0.01, join_style=2), -0.07, -t, "wall", "inside", "wall", "wall")
    band(o, path, TOP, 0.18, 0.085, t=t)
    o.trims.profile(path, [(-0.02, 4.02), (0.03, 4.02), (0.045, 4.045), (0.03, 4.07), (-0.02, 4.07)], "band", 0.0, c[1])
    o.foot(path, 0.62, "dark", 0.030, gaps=[(s - 0.95, s + 0.95), (c[4] + WIDE - 0.62, c[4] + WIDE + 0.62)], z0=-0.4)
    lettering(o.trims, path, "REGIE POSTE E TELEGRAFI", s, 4.33 + 900, 900, 0.03, 0.30, "letter", step=1.5)
    steps(o.plinth, -1.35, -0.02, 1.35, 0.3, "y0", 0.17, 0.32, 2, "stone", base=0.0)
    # Letter box, name plate, lamps, flagstaff
    u = s + 1.32
    o.iron.block(path, u - 0.17, u + 0.17, 1.18, 1.72, 0.17, 0.0, "red")
    o.iron.block(path, u - 0.19, u + 0.19, 1.72, 1.76, 0.20, 0.0, "red")
    o.iron.block(path, u - 0.12, u + 0.12, 1.58, 1.61, 0.176, 0.16, "iron")
    o.iron.block(path, u - 0.11, u + 0.11, 1.30, 1.46, 0.174, 0.16, "enamel")
    for x in (-1.28, 1.28):
        a = path.map(s + x, 3.05, 0.0)
        o.iron.tube([a, path.map(s + x, 3.12, 0.12), path.map(s + x, 3.05, 0.24)], 0.013, "iron", 8)
        p = path.map(s + x, 0, 0.24)
        o.iron.turned(p.x, p.y, [(0, 3.07), (0.045, 3.06), (0.05, 2.99), (0, 2.99)], "iron", 16)
        o.soft.turned(p.x, p.y, [(0, 2.76)] + [(0.115 * sin(pi * k / 12), 2.875 - 0.115 * cos(pi * k / 12)) for k in range(1, 12)] + [(0, 2.99)], "milk", 24)
    # The public room: a counter with a grille, a bench, a tiled floor
    plan = box(-HALF + t, t, HALF - t, DEEP - t)
    rooms(o, plan, [(FLOOR, 4.35)], [((-HALF + t, 6.4), (HALF - t, 6.4))])
    o.inner.slab(box(-HALF + t, 4.1, HALF - t, 4.75), FLOOR, FLOOR + 1.08, "counter")
    for k in range(38):
        x = -HALF + t + 0.1 + k * 0.196
        o.inner.tube([(x, 4.16, FLOOR + 1.08), (x, 4.16, FLOOR + 2.05)], 0.008, "brass", 6)
    o.inner.tube([(-HALF + t, 4.16, FLOOR + 2.05), (HALF - t, 4.16, FLOOR + 2.05)], 0.02, "brass", 8)
    o.floors.slab(box(-WIDE + t - 0.02, STEP + t, WIDE - t + 0.02, DEEP - t + 0.02), 4.42, 4.60, "roof", under="inside")
    o.floors.slab(box(-HALF + t - 0.02, t - 0.02, HALF - t + 0.02, STEP + t), 4.42, 4.60, "roof", under="inside")
    o.globe(0.0, 2.3, 4.35, 0.9)
    return end(o)


def furnish(s, x0, y0, z, turn):
    """The flag beside the door and two postmen's bicycles against the wall. turn: the building's own, in degrees."""
    import life
    a, b = cos(radians(turn)), sin(radians(turn))
    at = lambda x, y: (x0 + a * x - b * y, y0 + b * x + a * y)

    def put(objects, x, y, up, more=0.0):
        for o in objects:
            if not o.users_collection:
                s.group.objects.link(o)
        s.put(objects, *at(x, y), z + up, turn=turn + more)
    put(life.flag("state", 1.50, 1.00, 0.62, 41, 2.3, 40), 3.42, -0.02, 3.30)
    put(life.bicycle(False, "2f4a38", 40.0, 0.0, "rear"), 3.3, -0.85, 0.0, 78)
    put(life.bicycle(False, "1b1c1d", -38.0, 0.0, "rear"), 4.1, -0.80, 0.0, 83)
