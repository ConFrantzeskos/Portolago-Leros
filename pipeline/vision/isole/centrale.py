"""The power station of the SIER at Temenia, 1936, on the new road from Portolago to Lepida.

Local axes: x along the front, the tower at its right-hand end, y back into the block, z from the floor of the machine hall.

* Two photographs and a page of text in Martinoli and Perotti 1999, p. 245: a white block of two storeys, machines below and offices above; a
  small round body that joins it to a workshop of one storey; a tower on the corner with three giant "power sockets", from which, people
  remembered, the lines ran to Portolago, Platano and Lepida; round mouldings along every edge; a balcony railed in steel tube. Not far off
  among trees, the director's house: two storeys, a round tower on its corner, balconies of tube. All of it inside a wall.
* Lengths are taken from the photograph by the height of the door, and the workshop stands about 30 degrees back from the front, as its
  coping shows.

(inferred) The plot: the photograph wants a front to the east with a scrubby hill close behind, and footprint 14 by 9 m at the foot of the
hill at E 3445, N -4396 answers. The part of the front left of the picture, the darker colour of the mouldings, green joinery, the engines,
the garden, the wall and its gate, the poles and the wires.
"""

import random
from math import cos, cosh, pi, radians, sin

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import stage
import materials as M
from gonia import begin, end
from kit import Path, casement, disc, rect

AT, TURN, Z = (3450.0, -4402.0), 102.0, 7.25
WIDE, DEEP, HIGH, TOWER, TOP = 13.6, 8.4, 7.60, 3.65, 10.90
UP = 3.78                                                # the office floor
SOCKET = 8.35


def colours():
    return dict(wash=M.plaster("Station white", "ece7da", rough=0.92, grain=1.0, dust=0.25), roll=M.plaster("Grey-brown moulding", "8a7c69", rough=0.88, grain=0.8, dust=0.25), green=M.paint("Dark green joinery", "2f4236", 0.35), tube=M.paint("Balcony tube", "4b5450", 0.4, 0.4),
                inside=M.plaster("Cream wall", "e9dfc6", grain=0.5, dust=0), tiles=M.surface("Cement tiles", "granular_concrete", "b9a88c", 0.35, 0.4, 0.001), engine=M.paint("Engine green", "3e5a4d", 0.3, 0.3), bright=M.paint("Bright steel", "b9b9b4", 0.18, 0.95),
                board=M.paint("White marble board", "e6e3db", 0.12), black=M.paint("Letter black", "24221f", 0.6), china=M.paint("Insulator china", "e9e6de", 0.12), pole=M.paint("Tarred pole", "3b3129", 0.85), flat=M.surface("Gravelled roof", "gravel_concrete", "a79f8f", 0.6, 1.2, 0.004), soil=M.paint("Garden soil", "5b4a38", 0.95))


def round_roll(o, path, z, r=0.085, out=0.03):
    """The round moulding that runs along the top of every wall."""
    n = 12
    o.trims.profile(path, [(out + r * cos(2 * pi * k / n), z + r * sin(2 * pi * k / n)) for k in range(n)], "roll")


def framed(o, path, s, z, w, h, leaves, rows, door=False, sill=True):
    """An opening edged with a thin round moulding."""
    r = 0.045
    q = [(s - w / 2 - r, z), (s - w / 2 - r, z + h + r), (s + w / 2 + r, z + h + r), (s + w / 2 + r, z)]
    o.trims.tube([path.map(a, b, 0.012) for a, b in (q if door else q + [q[0]])], r, "roll", 10)
    if sill and not door:
        o.trims.block(path, s - w / 2 - 0.11, s + w / 2 + 0.11, z - 0.075, z + 0.005, 0.085, -0.05, "roll")
    if not door:
        casement(o.wood, o.panes, path, s, z, w, h, leaves, rows, -0.12, "green", None, 0.026, 0.05, 0.045)
        return
    fan = 0.42 if h > 2.2 else 0.0                       # panelled leaves with a light above, or glazed leaves on the balcony
    o.wood.panel(path, rect(s, z, w, h).difference(rect(s, z + 0.04, w - 0.12, h - 0.10)), -0.06, -0.15, "green", "green", "green", "green")
    if fan:
        o.wood.block(path, s - w / 2, s + w / 2, z + h - 0.06 - fan - 0.06, z + h - 0.06 - fan, -0.06, -0.15, "green")
        o.panes.panel(path, rect(s, z + h - 0.06 - fan, w - 0.12, fan), -0.10, -0.104, "glass", "glass", "glass", "glass")
    top = z + h - (0.12 + fan if fan else 0.06)
    for k in (-1, 1):
        a, b = sorted((s + k * 0.004, s + k * (w / 2 - 0.06)))
        panels = 5
        stile, each = 0.085, (top - z - 0.06) / panels
        cut = [box(a + stile, z + 0.06 + each * j + 0.045, b - stile, z + 0.06 + each * (j + 1) - 0.045) for j in range(panels)]
        o.wood.panel(path, box(a, z + 0.03, b, top).difference(unary_union(cut)), -0.085, -0.13, "green", "green", "green", "green")
        for j, q_ in enumerate(cut):
            if not fan and j >= 2:
                o.panes.panel(path, q_, -0.105, -0.109, "glass", "glass", "glass", "glass")
            else:
                o.wood.panel(path, q_, -0.112, -0.125, "green", "green", "green", "green")
                x0, y0, x1, y1 = q_.bounds
                o.wood.panel(path, box(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05), -0.092, -0.115, "green", "green", "green", "green")
    o.iron.tube([path.map(s + 0.07, z + 1.02, -0.03), path.map(s + 0.16, z + 1.02, -0.03)], 0.011, "brass", 8)
    o.iron.tube([path.map(s + 0.07, z + 1.02, -0.085), path.map(s + 0.07, z + 1.02, -0.03)], 0.009, "brass", 8)


def socket(o, path, s):
    """A power socket a metre and a half across: a round recess with a rolled rim, four holes with rims of their own."""
    ring = [path.map(s + 0.665 * cos(t), SOCKET + 0.665 * sin(t), 0.02) for t in np.linspace(0, 2 * pi, 61)[:-1]]
    o.trims.tube(ring, 0.062, "roll", 14, True)
    floor = disc(s, SOCKET, 0.68)
    holes = [Point(s + a, SOCKET + b).buffer(0.062, 24) for a in (-0.19, 0.19) for b in (-0.18, 0.18)]
    o.walls.panel(path, floor.difference(unary_union(holes)), -0.22, -0.34, "wash", "wash", "wash", "black")
    o.walls.panel(path, Point(s, SOCKET).buffer(0.70, 48), -0.44, -0.46, "black", "black", "black", "black")
    for a in (-0.19, 0.19):
        for b in (-0.18, 0.18):
            o.trims.tube([path.map(s + a + 0.080 * cos(t), SOCKET + b + 0.080 * sin(t), -0.205) for t in np.linspace(0, 2 * pi, 29)[:-1]], 0.032, "roll", 10, True)
    return [path.map(s + a, SOCKET + b, -0.18) for a in (-0.19, 0.19) for b in (-0.18, 0.18)]


def station():
    from customs import lettering
    o = begin("Power station", **colours())
    leads = []
    path = Path.poly([(0, 0), (WIDE, 0), (WIDE, DEEP), (0, DEEP)], closed=True)
    c = path.at
    holes = []
    for x in (1.75, 4.35, 6.95):                          # the front: three wide windows to each floor, then the way in under the tower
        holes += [rect(x, 1.25, 1.75, 1.90), rect(x, UP + 0.87, 1.75, 1.30)]
        framed(o, path, x, 1.25, 1.75, 1.90, 4, 3)
        framed(o, path, x, UP + 0.87, 1.75, 1.30, 4, 3)
    way = WIDE - 1.79
    holes += [rect(way, 0.0, 1.02, 2.60), rect(way, UP + 0.24, 1.02, 1.80)]
    framed(o, path, way, 0.0, 1.02, 2.60, 2, 0, door=True)
    framed(o, path, way, UP + 0.24, 1.02, 1.80, 2, 0, door=True)
    for k in (-1, 1):                                    # the mouldings of the door run on up to the balcony
        o.trims.tube([path.map(way + k * 0.555, 2.6, 0.012), path.map(way + k * 0.555, UP - 0.10, 0.012)], 0.045, "roll", 10)
    right = c[1] + 5.4
    holes += [rect(right, UP + 0.87, 1.60, 1.30)]
    framed(o, path, right, UP + 0.87, 1.60, 1.30, 3, 3)
    for s, z, h in ((c[3] + 2.2, 1.25, 1.90), (c[3] + 5.6, 1.25, 1.90), (c[3] + 2.2, UP + 0.87, 1.30), (c[3] + 5.6, UP + 0.87, 1.30)):
        holes.append(rect(s, z, 1.75, h))
        framed(o, path, s, z, 1.75, h, 4, 3)
    o.walls.wall(path, 0.32, -0.9, HIGH, holes, "wash", "inside", "wash", "wash")
    # The tower stands up out of the corner; its two outer faces are one with the walls below
    t = Path.poly([(WIDE - TOWER, 0), (WIDE, 0), (WIDE, TOWER), (WIDE - TOWER, TOWER)], closed=True)
    eyes = [t.at[0] + TOWER / 2, t.at[1] + TOWER / 2, t.at[3] + TOWER / 2]
    o.walls.wall(t, 0.36, HIGH, TOP, [Point(s, SOCKET).buffer(0.67, 48) for s in eyes], "wash", "inside", "wash", "wash")
    for s in eyes:
        leads.append(socket(o, t, s))
    o.walls.slab(box(WIDE - TOWER + 0.3, 0.3, WIDE - 0.3, TOWER - 0.3), TOP - 0.30, TOP - 0.16, "flat", "inside")
    round_roll(o, t, TOP)
    low = Path.poly([(WIDE - TOWER - 0.02, 0), (0, 0), (0, DEEP), (WIDE, DEEP), (WIDE, TOWER + 0.02)][::-1])
    round_roll(o, low, HIGH)
    o.walls.slab(box(0.3, 0.3, WIDE - 0.3, DEEP - 0.3).difference(box(WIDE - TOWER - 0.01, -1, WIDE + 1, TOWER + 0.01)), HIGH - 0.38, HIGH - 0.24, "flat", "inside")
    # Balcony: a deep slab and two rails of tube
    b0, b1, out = 0.55, WIDE - 1.08, 0.98
    o.walls.slab(box(b0, -out, b1, 0.02), UP - 0.12, UP + 0.24, "wash", "wash")
    for z in (UP + 0.62, UP + 1.10):
        o.iron.tube([(b0 + 0.05, -0.02, z), (b0 + 0.05, -out + 0.05, z), (b1 - 0.05, -out + 0.05, z), (b1 - 0.05, -0.02, z)], 0.023, "tube", 12)
    for x in np.linspace(b0 + 0.05, b1 - 0.05, 7):
        o.iron.tube([(x, -out + 0.05, UP + 0.2), (x, -out + 0.05, UP + 1.10)], 0.021, "tube", 10)
    for x in (WIDE - 1.8,):                               # the small lamp over the balcony door
        o.soft.turned(x, -0.14, [(0, UP + 2.50), (0.05, UP + 2.51), (0.075, UP + 2.57), (0.075, UP + 2.66), (0.05, UP + 2.70), (0, UP + 2.70)], "china", 20)
        o.iron.tube([(x, 0.02, UP + 2.72), (x, -0.14, UP + 2.72), (x, -0.14, UP + 2.69)], 0.016, "tube", 8)
    o.plinth.slab(box(-0.6, -1.7, WIDE + 0.5, 0.0).union(box(WIDE - 2.8, -2.6, WIDE - 0.8, 0)), -0.5, -0.03, "tiles", "tiles")
    # The round body and the workshop, which is turned back from the front
    cx, cy = WIDE + 0.95, 4.55
    a = np.linspace(-0.62 * pi, 0.62 * pi, 40)
    bow = Path.poly([(cx + 1.55 * cos(k), cy + 1.55 * sin(k)) for k in a])
    o.walls.wall(bow, 0.22, -0.9, 2.95, [], "wash", "inside", "wash", "wash")
    round_roll(o, bow, 2.95, 0.07)
    o.walls.slab(Point(cx, cy).buffer(1.50, 40).difference(box(0, 0, WIDE - 0.02, DEEP)), 2.66, 2.80, "flat", "inside")
    turn = radians(30)
    at = lambda u, v: (cx + 0.35 + u * cos(turn) - v * sin(turn), cy + u * sin(turn) + v * cos(turn))
    shop = Path.poly([at(0, -1.2), at(10.4, -1.2), at(10.4, 5.0), at(0, 5.0)], closed=True)
    q = shop.at
    more = []
    for k in range(4):
        s = q[0] + 2.75 + k * 2.15
        z, w, h = (1.35, 1.45, 1.75)
        if k == 1:
            more.append(rect(s, 0.0, 1.9, 2.75))
            framed(o, shop, s, 0.0, 1.9, 2.75, 2, 0, door=True)
            continue
        more.append(rect(s, z, w, h))
        framed(o, shop, s, z, w, h, 3, 3)
    more.append(rect(q[1] + 3.1, 1.35, 2.4, 1.75))
    framed(o, shop, q[1] + 3.1, 1.35, 2.4, 1.75, 5, 3)
    o.walls.wall(shop, 0.30, -0.9, 4.15, more, "wash", "inside", "wash", "wash")
    round_roll(o, shop, 4.15)
    o.walls.slab(Polygon([at(0.28, -0.92), at(10.12, -0.92), at(10.12, 4.72), at(0.28, 4.72)]), 3.80, 3.94, "flat", "inside")
    o.foot(shop, 0.35, "roll", 0.025, z0=-0.9, gaps=[(q[0] + 2.75 + 2.15 - 1.1, q[0] + 2.75 + 2.15 + 1.1)])
    o.foot(path, 0.35, "roll", 0.025, z0=-0.9, gaps=[(way - 0.62, way + 0.62)])
    # Inside, seen through the wide windows: tiles, engines, the marble switchboard
    o.inner.slab(box(0.32, 0.32, WIDE - 0.32, DEEP - 0.32), -0.10, 0.0, "tiles", "inside")
    o.inner.slab(box(0.32, 0.32, WIDE - 0.32, DEEP - 0.32), UP - 0.28, UP, "tiles", "inside")
    o.inner.cube(WIDE - TOWER - 0.12, 0.32, 0, WIDE - TOWER, DEEP - 0.32, UP - 0.28, "inside")
    o.inner.cube(WIDE - TOWER - 0.12, 0.32, UP, WIDE - TOWER, DEEP - 0.32, HIGH - 0.38, "inside")
    for x in (2.6, 6.6):
        engine(o, x, 3.6)
    o.inner.cube(1.2, DEEP - 0.62, 0.35, 8.6, DEEP - 0.55, 2.65, "board")
    for k in range(9):
        x = 1.65 + k * 0.81
        for z, r in ((2.25, 0.13), (1.85, 0.10)):
            ring = [(x + r * cos(w), DEEP - 0.66, z + r * sin(w)) for w in np.linspace(0, 2 * pi, 25)[:-1]]
            o.iron.tube(ring, 0.014, "black", 8, True)
        o.iron.tube([(x, DEEP - 0.63, 1.25), (x, DEEP - 0.76, 1.42)], 0.012, "black", 6)
    for x in (2.6, 6.6):
        o.globe(x, 3.6, UP - 0.28, 0.75, 0.17)
    for x in (2.2, 5.2, 8.2):
        o.globe(x, 4.0, HIGH - 0.38, 0.70, 0.15)
    lettering(o.trims, path, "S I E R", 4.35, UP + 2.68 + 900, 900, 0.012, 0.46, "roll", step=1.0)
    return end(o), leads


def engine(o, x, y):
    """An upright oil engine of three cylinders with its flywheel and dynamo on one bed."""
    b = o.iron
    b.cube(x - 0.55, y - 1.7, 0.0, x + 0.55, y + 1.9, 0.30, "tiles")
    b.cube(x - 0.42, y - 1.2, 0.30, x + 0.42, y + 0.55, 1.05, "engine")
    for k in range(3):
        v = y - 0.88 + k * 0.58
        b.turned(x, v, [(0.25, 1.05), (0.25, 1.72), (0.28, 1.74), (0.28, 1.84), (0.20, 1.92), (0, 1.94)], "engine", 24)
        b.tube([(x + 0.27, v, 1.80), (x + 0.42, v, 1.80), (x + 0.42, v, 1.20)], 0.022, "bright", 8)
        b.tube([(x - 0.10, v, 1.93), (x - 0.10, v, 2.06)], 0.02, "bright", 8)
    b.tube([(x - 0.36, y - 1.05, 1.62), (x - 0.36, y + 0.45, 1.62)], 0.075, "black", 14)
    b.tube([(x - 0.36, y + 0.45, 1.62), (x - 0.36, y + 0.75, 1.85), (x - 0.36, y + 0.75, 3.4)], 0.075, "black", 14)
    for r0, r1, mat, u0, u1 in ((0.50, 0.66, "bright", 0.62, 0.78), (0.0, 0.12, "bright", 0.55, 0.95), (0.0, 0.42, "engine", 1.02, 1.62)):
        ring = lambda r, u: [(x + r * cos(t), y + u, 0.82 + r * sin(t)) for t in np.linspace(0, 2 * pi, 41)[:-1]]
        a, c = ring(r1, u0), ring(r1, u1)
        for i in range(40):
            j = (i + 1) % 40
            b.face([a[i], a[j], c[j], c[i]][::-1], mat)
        if r0:
            d, e = ring(r0, u0), ring(r0, u1)
            for i in range(40):
                j = (i + 1) % 40
                b.face([d[i], d[j], e[j], e[i]], mat)
                b.face([a[i], a[j], d[j], d[i]], mat)
                b.face([c[j], c[i], e[i], e[j]], mat)
        else:
            b.face(a, mat)
            b.face(c[::-1], mat)
    for k in range(6):
        t = pi * k / 3
        b.tube([(x + 0.1 * cos(t), y + 0.70, 0.82 + 0.1 * sin(t)), (x + 0.54 * cos(t), y + 0.70, 0.82 + 0.54 * sin(t))], 0.03, "engine", 8)


def villa():
    """The director's house: a compact white block, a round tower on its corner, balconies railed in tube. 9.6 by 8.6 m. (inferred) its sizes."""
    o = begin("Director's house", **colours())
    w, d, high = 9.6, 8.6, 6.9
    r, cx, cy = 1.75, 9.6 - 0.75, 0.75
    path = Path.poly([(0, 0), (w, 0), (w, d), (0, d)], closed=True)
    c = path.at
    holes = []
    for s in (2.0, 5.2):
        holes += [rect(s, 0.95, 1.35, 1.45), rect(s, 4.25, 1.35, 1.45)]
        framed(o, path, s, 0.95, 1.35, 1.45, 3, 3)
        framed(o, path, s, 4.25, 1.35, 1.45, 3, 3)
    for s in (c[1] + 4.2, c[1] + 6.8, c[3] + 2.4, c[3] + 6.0):
        holes += [rect(s, 0.95, 1.2, 1.45), rect(s, 4.25, 1.2, 1.45)]
        framed(o, path, s, 0.95, 1.2, 1.45, 2, 3)
        framed(o, path, s, 4.25, 1.2, 1.45, 2, 3)
    drum = Point(cx, cy).buffer(r - 0.1, 48)
    o.walls.wall(path, 0.30, -0.9, high, holes, "wash", "inside", "wash", "wash")
    ring = Path.poly([(cx + r * cos(t), cy + r * sin(t)) for t in np.linspace(-pi, 0.5 * pi, 73)])
    wins = []
    for a in (0.30, 0.50, 0.70):
        s = ring.length * a
        for z, h in ((1.0, 1.5), (4.3, 1.5), (7.2, 0.62)):
            wins.append(rect(s, z, 0.72, h))
            framed(o, ring, s, z, 0.72, h, 1, 3 if h > 1 else 1)
    o.walls.wall(ring, 0.26, -0.9, 8.35, wins, "wash", "inside", "wash", "wash")
    full = Path.poly([(cx + r * cos(t), cy + r * sin(t)) for t in np.linspace(0, 2 * pi, 73)[:-1]], closed=True)
    back = Path.poly([(cx + r * cos(t), cy + r * sin(t)) for t in np.linspace(0.5 * pi, pi, 25)])
    o.walls.wall(back, 0.26, high - 0.4, 8.35, [], "wash", "inside", "wash", "wash")
    round_roll(o, full, 8.35, 0.075)
    o.walls.slab(drum.buffer(-0.1), 8.0, 8.12, "flat", "inside")
    round_roll(o, path, high)
    o.walls.slab(box(0.28, 0.28, w - 0.28, d - 0.28).difference(drum), high - 0.36, high - 0.22, "flat", "inside")
    for z in (0.0, 3.3):
        o.inner.slab(box(0.3, 0.3, w - 0.3, d - 0.3).union(drum.buffer(-0.1)), z - 0.2, z, "tiles", "inside")
    o.walls.slab(box(0.5, -1.1, 6.7, 0.02), 3.05, 3.32, "wash", "wash")
    for z in (3.72, 4.20):
        o.iron.tube([(0.55, 0, z), (0.55, -1.04, z), (6.65, -1.04, z), (6.65, 0, z)], 0.022, "tube", 10)
    for x in np.linspace(0.55, 6.65, 5):
        o.iron.tube([(x, -1.04, 3.3), (x, -1.04, 4.20)], 0.02, "tube", 8)
    o.foot(path, 0.35, "roll", 0.025, z0=-0.9, s1=w - 2.4)
    o.foot(ring, 0.35, "roll", 0.025, z0=-0.9)
    return end(o)


def pole(o, x, y, z, turn, high=8.6):
    """A tarred pole with two arms and four china insulators. Gives back the places where the wires are tied."""
    o.wood.turned(x, y, [(0.135, z - 1.0), (0.13, z + 0.1), (0.085, z + high), (0.05, z + high + 0.06), (0, z + high + 0.07)], "pole", 14)
    c, s = cos(radians(turn)), sin(radians(turn))
    ties = []
    for h in (high - 0.30, high - 0.95):
        q = Polygon([(x + a * c - b * s, y + a * s + b * c) for a, b in ((-0.62, 0.09), (0.62, 0.09), (0.62, 0.19), (-0.62, 0.19))])
        o.wood.slab(q, z + h - 0.05, z + h + 0.06, "pole")
        for a in (-0.52, 0.52):
            u, v = x + a * c - 0.14 * s, y + a * s + 0.14 * c
            o.iron.tube([(u, v, z + h + 0.05), (u, v, z + h + 0.17)], 0.011, "tube", 6)
            o.soft.turned(u, v, [(0.0, z + h + 0.15), (0.045, z + h + 0.15), (0.05, z + h + 0.20), (0.032, z + h + 0.23), (0.042, z + h + 0.26), (0.030, z + h + 0.30), (0, z + h + 0.31)], "china", 16)
            ties.append((u, v, z + h + 0.27))
    return ties


def wire(o, a, b, sag=0.03):
    a, b = np.array(a), np.array(b)
    span = np.linalg.norm(b - a)
    t = np.linspace(0, 1, 29)
    drop = sag * span * (cosh(1.0) - np.cosh(2 * t - 1)) / (cosh(1.0) - 1) * 0.5
    o.iron.tube([tuple(a + (b - a) * k - np.array([0, 0, g])) for k, g in zip(t, drop)], 0.0052, "black", 5)


def scene(view=None):
    import life
    from customs import lettering
    s = stage.Stage(AT, TURN, title="Temenia")
    eye = (25.0, -20.5)
    aim = (9.6, 0.5)
    s.face(eye, aim, 62)
    ground = lambda x, y: -0.12 + np.clip(-(y + 14.5), 0, 40) * -0.035
    pad = Polygon([(-34, -15.0), (34, -15.0), (34, 15.0), (24, 19.0), (-6, 13.0), (-34, 14.5)])
    s.level(pad, lambda x, y: Z + ground(x, y), 5.0, rough=0.02)
    lane = Polygon([(-60, -22.5), (60, -23.5), (60, -17.0), (-60, -16.0)])
    s.level(lane, lambda x, y: Z - 0.42 + 0 * x, 4.0, "trod", rough=0.02)
    yard_ = Polygon([(5.0, -15.2), (22.0, -15.2), (22.5, -3.0), (26, 5.0), (15.5, 3.0), (14.5, -0.8), (-1.0, -1.2), (-1.0, -5.0), (5.0, -5.6)])
    s.level(yard_, None, 0.8, "trod")
    plots = [box(-0.8, -1.9, 26.5, 15.0), box(-25.5, 0.2, -12.5, 11.5)]
    s.level(plots[0].buffer(-0.2), Z - 0.35, 1.2, "built")
    s.level(plots[1], Z - 0.30, 1.2, "built")
    s.land(eye, mat=stage.ground(("a8987c", "968770")))
    (body, *_), leads = station()
    s.put(body, 0, 0, Z)
    s.put(villa()[0], -23.6, 1.6, Z + 0.02)
    o = begin("Station yard", **colours(), rubble=stage.rubble())
    high = lambda x, y: float(s.height(np.array([x]), np.array([y]))[0][0])
    # Paving before the workshop, and the wall round it all with a rolled top
    apron = Polygon([(15.6, -0.8), (15.6, 2.4), (25.6, 8.2), (27.2, 5.4), (19.5, -1.0)])
    o.plinth.slab(apron.difference(box(-1, -5, WIDE + 0.55, 9)), Z - 0.5, Z - 0.05, "tiles", "tiles")
    gate = (12.2, 16.2)
    for a, b in (((-34, -15.2), (gate[0], -15.2)), ((gate[1], -15.2), (34, -15.2))):
        p = Path.poly([a, b])
        o.walls.wall(p, 0.25, Z - 1.2, Z + 0.72, [], "wash", "wash", "wash", "wash")
        round_roll(o, p, Z + 0.72, 0.15, -0.125)
        o.foot(p, Z - 0.20, "roll", 0.02, z0=Z - 1.2)
    for k, x in enumerate(gate):
        o.walls.turned(x + (-0.36 if k == 0 else 0.36), -15.08, [(0.40, Z - 1.2), (0.40, Z + 2.05), (0, Z + 2.05)], "wash", 40)
        o.trims.turned(x + (-0.36 if k == 0 else 0.36), -15.08, [(0.36, Z + 2.02)] + [(0.39 + 0.075 * cos(t), Z + 2.10 + 0.075 * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 9)] + [(0, Z + 2.175)], "roll", 40)
        o.soft.turned(x + (-0.36 if k == 0 else 0.36), -15.08, [(0.09, Z + 2.17), (0.10, Z + 2.26)] + [(0.17 * sin(t), Z + 2.42 - 0.17 * cos(t)) for t in np.linspace(0.6, pi, 14)], "china", 28)
    for k in (0, 1):                                     # two leaves of tube standing open into the yard
        x, out = gate[k], (1 if k == 0 else -1)
        dx, dy = out * 0.42, 1.80
        frame = [(x, -15.0, Z + 0.02), (x, -15.0, Z + 1.70), (x + dx, -15.0 + dy, Z + 1.70), (x + dx, -15.0 + dy, Z + 0.02)]
        o.iron.tube(frame + [frame[0]], 0.026, "tube", 10)
        for u in np.linspace(0.1, 0.9, 9):
            o.iron.tube([(x + dx * u, -15.0 + dy * u, Z + 0.02), (x + dx * u, -15.0 + dy * u, Z + 1.70)], 0.011, "tube", 8)
        o.iron.tube([(x, -15.0, Z + 0.85), (x + dx, -15.0 + dy, Z + 0.85)], 0.02, "tube", 8)
    face = Path.poly([(16.95, -15.2), (21.6, -15.2)])
    lettering(o.trims, face, "CENTRALE ELETTRICA", 2.3, Z + 0.22 + 900, 900, 0.012, 0.30, "black", step=1.2)
    # Three lines, each from its own socket: to Platano, to Portolago, to Lepida
    posts = [((27.5, -31.0), 0), ((52.0, -9.0), 80), ((-32.0, -13.0), 100)]
    for lead, ((x, y), turn) in zip(leads, posts):
        ties = pole(o, x, y, high(x, y), turn)
        own = [(p[0], p[1], p[2] + Z) for p in lead]
        for p, q in zip(sorted(own, key=lambda v: (round(v[2], 2), v[0] + v[1])), sorted(ties, key=lambda v: (round(v[2], 2), v[0] + v[1]))):
            wire(o, p, q)
        nx, ny = {0: (36.0, -66.0), 80: (98.0, -14.0), 100: (-74.0, -20.0)}[turn]
        z = high(nx, ny)
        far = pole(o, nx, ny, z, turn)
        for p, q in zip(sorted(ties, key=lambda v: (round(v[2], 2), v[0] + v[1])), sorted(far, key=lambda v: (round(v[2], 2), v[0] + v[1]))):
            wire(o, p, q)
    # Beds along the front with a clipped hedge, and round the director's house
    beds = [box(-1.0, -5.0, 9.6, -2.6), box(-11.5, -3.6, -3.0, 10.0), box(-26.0, -4.5, -12.4, -1.6)]
    for q in beds:
        o.trims.slab(q.buffer(0.10, join_style=2).difference(q), Z - 0.5, Z + 0.06, "roll", "roll")
        o.plinth.slab(q, Z - 0.5, Z - 0.02, "soil", "soil")
    s.put(end(o)[0])
    car = life.cars(["balilla green"])["balilla green"]
    for q in car:
        if not q.users_collection:
            s.group.objects.link(q)
    s.put(car, 18.6, -5.6, high(18.6, -5.6) + 0.01, turn=128)
    bike = life.bicycle(False, "1d211f", 26.0, 0.0, "rear")
    for q in bike:
        if not q.users_collection:
            s.group.objects.link(q)
    s.put(bike, 9.6, -0.42, Z - 0.03, turn=181)
    f = life.flag("kingdom", 1.80, 1.20, 0.58, 91, 5.2, 0)
    for q in f:
        if not q.users_collection:
            s.group.objects.link(q)
    s.put(f, WIDE - 0.45, 3.0, Z + TOP - 0.2, turn=28)
    r = random.Random(6)
    s.keep(*plots, yard_, lane, *beds, apron, LineString([(-35, -15.1), (35, -15.1)]).buffer(0.6))
    s.meadow(55)
    s.plant("lentisk", [(x + r.uniform(-0.1, 0.1), -3.8 + r.uniform(-0.2, 0.2)) for x in np.arange(-0.2, 9.2, 0.85)], (0.95, 1.20), seed=4)
    s.plant("young", [(-4.6, 1.5), (-9.5, -1.0), (-7.0, 6.0), (-13.6, -3.0), (-19.5, -3.2), (-28.5, 4.0), (-27.5, 11.5), (-10.5, 12.0)], (3.2, 4.8), seed=5)
    s.scatter("rock", 6500, 25, 600, (0.25, 1.2), gather=0.9, name="Rocks", seed=2)
    s.scatter("lentisk", 16000, 25, 600, (0.6, 1.8), gather=0.8, name="Lentisk", seed=3)
    s.scatter("heath", 26000, 22, 600, (0.25, 0.7), gather=0.6, name="Heath", seed=4)
    s.scatter("spurge", 6000, 20, 260, (0.3, 0.7), gather=0.8, name="Spurge", seed=5)
    s.scatter("grass", 16000, 15, 150, (0.15, 0.4), gather=0.5, name="Grass", seed=7)
    s.scatter("olive", 220, 45, 700, (2.6, 4.6), gather=1.0, name="Olives", steepest=0.9, seed=6)
    z = high(*eye)
    return s, dict(main=dict(at=(*eye, z + 1.77), to=(*aim, z + 1.77 + 3.75), lens=30, day="1938-04-21", hour=9.6, fstop=9))
