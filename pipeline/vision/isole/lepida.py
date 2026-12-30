"""The headquarters of the seaplane base "Gianni Rossetti" at Lepida, on its rock above the quay.

Local axes: x along the front, left to right as seen from the quay; y from the quay into the building, 0 on the front of the two
wings. z = 0 is the ground at the foot of the stair. The front looks north-north-east over the bay to Portolago.

* The photograph stamped "Comando R. Aeroporto G. Rossetti, 11 Novembre 1933", on aial.gr, shows the whole front square on, from a
  man's eye level on the quay, 53 m away. That camera was solved from the house itself; its corners fall within about 5 cm of where
  they are on the print. Every height and width on the front was read off the photograph afterwards, plane by plane.
* The depth of each part of the stair comes from the one thing the photograph cannot hide: the stair is the same on both sides. Only
  one distance makes each pair of slopes, slits and corners equal about the middle. The steps then come out at 16 cm by 32 cm, ten to
  the first landing and nine to the second, with nothing left over.
* The plan "Planimetria di Lepida" on aial.gr, drawn after the photograph, gives the same stair on its own: the foot of the steps 30 m
  in front of the house, two landings, side arms 9 m out, and a stair turned a degree and a half away from the house.
* The plot is on today's survey, and a photograph of the 1950s from across the bay shows the building pale and entire.

* A survey by students of the Athens Polytechnic (2016) gives the front, the plan and a section. From it come the low door with its
  splayed steps, the sloping foot of rough stone, and the battered walls under the two wings.
* The wings and the stairs were of cut stone left bare; the whitewash is later (Alberghini, Alle origini del SAR, AIAL 2016, p. 2).
* The hangings are those of 11 November 1933, the king's birthday. Here the day is Sunday 3 June 1934, the
  holiday of the Statute, when the wing whose shield it is was still at Lero. It was dissolved on 1 October 1937.

(inferred) The colour of the plaster. The survey found salmon under today's white, and grey under that, and the plaster is much darker
in 1933 than the white cornices; no text gives the colour. Also what the crowd hides: the last flight of the stair, the opening behind
the shield, the blue of its cloth, and everything round the back.
"""

from math import cos, pi, radians, sin

import bpy
import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import stage
import materials as M
from gonia import begin, end, rooms, shutters
from kit import Path, arch, casement, coping, disc, rect, steps
from unbuilt import arched_door, balustrade, baluster

AT, TURN = (3164.3, -5350.75), 162.6
LIFT = 1.3
# Heights over the street
FIRST, SECOND, SIDE, UPPER, TERRACE, GROUND, FLOOR = 1.60, 3.04, 4.48, 5.92, 8.16, 9.65, 13.86
DOOR = TERRACE + 0.72
RISE, TREAD = 0.16, 0.32
LEVEL = 5.73                                       # under the coping of the side landings, 5.86 at its top
# Across: half the wings, half the centre bay, the inner edge of the loggias
WING, BAY, INNER = 13.30, 5.23, 4.66
DEEP, OUT, LOGGIA = 8.6, 0.45, 2.60          # depth of the house, how far the centre stands forward, and the loggias
WALL, WIDE = -8.80, 17.40                    # the terrace: its front, and half its length


def palette(o):
    o.mats.update(
        wall=M.plaster("Salmon render", "c39d80", rough=0.92, grain=0.9, dust=0.30),
        ashlar=stage.brickwork("Cut stone facing", ("b3a68e", "aa9c84", "bbae97", "a19379", "b6a992"), "978a74", 0.92, 0.42, 0.004, 0.005),
        trim=M.plaster("White dressings", "efe7d6", rough=0.88, grain=0.7, dust=0.25), cap=M.stone("Pale coping", "ddd1b9", "c4b697"),
        step=M.stone("Pale steps", "d6cab2", "bdae91"), under=M.plaster("Loggia plaster", "e9dcc2", 0.92, 0.7, 0.3),
        rough=stage.rubble("Rough stone foot", ("a4967e", "8f8370", "b5a78f", "7d7261", "998a72", "6f6556"), "a99d86", 0.30),
        joinery=M.paint("Dark brown joinery", "4a3527", 0.45), shutter=M.paint("Dark green shutters", "36483d", 0.5), door=M.paint("Oak door", "5b3f29", 0.42),
        paving=M.surface("Terrace flags", "precast_stone_paving", "c4b498", 0.7, 0.5, 0.003), iron=M.paint("Black iron", "1d1e1e", 0.42, 0.6), milk=M.paint("Opal glass", "f4f1e8", 0.12),
        roof=M.surface("Roof tiles", "precast_stone_paving", "bfa98c", 0.6, 0.4, 0.003))
    return o


def ball(b, x, y, z, r=0.24, mat="cap", foot=0.30):
    """A stone ball on a square plinth and a short neck."""
    b.slab(box(x - foot, y - foot, x + foot, y + foot), z, z + 0.11, mat)
    b.turned(x, y, [(r * 0.62, z + 0.11), (r * 0.50, z + 0.15), (r * 0.50, z + 0.18)], mat, 28)
    c = z + 0.16 + r
    b.turned(x, y, [(r * cos(a), c + r * sin(a)) for a in [-1.15 + (1.15 + pi / 2) * k / 16 for k in range(17)]], mat, 36)


def lamp(b, x, y, z, k=1.0):
    """The iron standard of 1933, read off the print at a centimetre to the pixel: a flat frame of three uprights, 24 cm across, with nested
    chevrons at the head and the foot, a thin bar for the ladder, and three opal globes, the middle one higher. The frame is doubled front to
    back (inferred), as the print shows only its face."""
    def bar(p, q, r=0.0075, d=(-0.04, 0.04)):
        for v in d:
            b.tube([(x + a[0] * k, y + v * k, z + a[1] * k) for a in (p, q)], r * k, "iron", 8)
    b.slab(box(x - 0.29 * k, y - 0.10 * k, x + 0.29 * k, y + 0.10 * k), z, z + 0.018 * k, "iron")
    for u in (-0.115, 0.0, 0.115):
        bar((u, 0.0 if u == 0 else 0.17), (u, 1.51), 0.010)
    for i in range(5):
        foot, head = 0.30 - 0.064 * i, 1.19 + 0.062 * i
        for s in (-1, 1):
            bar((0, foot), (s * foot * 0.92, 0.012))
            bar((0, head), (s * (1.51 - head) * 0.95, 1.51))
    for h in (0.30, 0.417, 0.685, 0.80, 0.91, 1.11, 1.20):
        bar((-0.115, h), (0.115, h), 0.0065)
        for u in (-0.115, 0.115):                         # the ties from the front frame to the back
            b.tube([(x + u * k, y - 0.04 * k, z + h * k), (x + u * k, y + 0.04 * k, z + h * k)], 0.0065 * k, "iron", 6)
    for u in (-0.0575, 0.0575):                           # the closer panel in the middle
        for s in (-1, 1):
            bar((u - 0.0575, 1.01 - s * 0.10), (u + 0.0575, 1.01 + s * 0.10), 0.0065)
    bar((-0.30, 0.995), (0.30, 0.995), 0.008, (0.0,))
    for s in (-1, 1):
        b.turned(x + s * 0.30 * k, y, [(0, z + 0.978 * k), (0.015 * k, z + 0.995 * k), (0, z + 1.012 * k)], "iron", 12)
        bar((s * 0.10, 1.515), (s * 0.012, 1.70), 0.009)
    b.slab(box(x - 0.32 * k, y - 0.055 * k, x + 0.32 * k, y + 0.055 * k), z + 1.505 * k, z + 1.528 * k, "iron")
    for dx, low, mid in ((0.0, 1.69, 1.83), (-0.295, 1.528, 1.70), (0.295, 1.528, 1.70)):
        r, c = 0.118 * k, x + dx * k
        b.turned(c, y, [(0.018 * k, z + low * k), (0.018 * k, z + (mid - 0.135) * k), (0.062 * k, z + (mid - 0.118) * k), (0.062 * k, z + (mid - 0.092) * k)], "iron", 20)
        b.turned(c, y, [(r * cos(a), z + mid * k + r * sin(a)) for a in [-1.2 + (1.2 + pi / 2) * i / 14 for i in range(15)]], "milk", 30)


def moulded(o, path, z, out, high, mat="trim", s0=0.0, s1=None):
    """A classical cornice: a bed, a hollow, a flat face and a lip."""
    h = high
    o.trims.profile(path, [(-0.03, z), (0.05, z), (0.05, z + h * 0.16), (out * 0.28, z + h * 0.20), (out * 0.42, z + h * 0.34), (out * 0.70, z + h * 0.46), (out * 0.92, z + h * 0.50), (out * 0.92, z + h * 0.80),
                           (out, z + h * 0.84), (out, z + h * 0.96), (-0.03, z + h)], mat, s0, s1)


def louvred(o, path, s, z, w, h, d=-0.10, form=None, mat="shutter"):
    """Closed shutters filling an opening, square or round-headed."""
    whole = form or rect(s, z, w, h)
    n = int(h / 0.045)
    inner = whole.buffer(-0.075, join_style=2)
    mid = box(s - 0.045, z - 1, s + 0.045, z + h + 9).union(box(s - 9, z + h * 0.45 - 0.04, s + 9, z + h * 0.45 + 0.04))
    clear = inner.difference(mid)
    o.shut.panel(path, whole.difference(clear), d + 0.02, d - 0.02, mat, mat, mat, mat)
    top = whole.bounds[3]
    n = int((top - z) / 0.045)
    for k in range(n):
        v = z + (k + 0.5) * (top - z) / n
        cut = LineString([(s - 9, v), (s + 9, v)]).intersection(clear)
        for q in getattr(cut, "geoms", [cut]):
            if q.length > 0.05:
                o.shut.profile(path, [(d - 0.017, v + 0.022), (d - 0.013, v + 0.026), (d + 0.013, v - 0.018), (d + 0.009, v - 0.022)][::-1], mat, q.bounds[0] - 0.002, q.bounds[2] + 0.002)


def house():
    o = palette(begin("Comando dell'aeroporto Rossetti"))
    path = Path.poly([(-WING, 0), (-BAY, 0), (-BAY, -OUT), (BAY, -OUT), (BAY, 0), (WING, 0), (WING, DEEP), (-WING, DEEP)], closed=True)
    e = path.at
    left = lambda x: x + WING
    mid = lambda x: e[2] + x + BAY
    right = lambda x: e[4] + x - BAY
    holes, faced = [], []

    # The wings above the loggias: tall windows on to the loggia roof, their shutters folded back.
    for f, xs in ((left, (-10.55, -7.20)), (right, (7.20, 10.55))):
        for x in xs:
            q = (f(x), FLOOR + 0.12, 1.12, 2.30)
            holes.append(rect(*q))
            casement(o.wood, o.panes, path, *q, 2, 3, -0.16, "joinery", None, 0.026)
            o.beads(path, *q, 2, -0.16, "joinery")
            if x == 7.20:
                louvred(o, path, *q)
            else:
                shutters(o, path, *q, opened=(176, 176), mat="shutter", d=0.03)
                o.curtain(path, q[0], q[1], q[2], q[3], -0.42)
        for x in (xs[0], xs[1]):              # doors from the house into the loggia
            q = (f(x + (0.12 if x > 0 else -0.12)), GROUND + 0.02, 1.30, 2.65)
            holes.append(rect(*q))
            o.door(path, *q, leaf=2.2, leaves=2, d=-0.18, mat="joinery")
    # The centre: three tall round-headed windows in deep-set round-headed frames.
    for x in (-3.03, 0.02, 3.05):
        s, sill, spring = mid(x), 14.42 if x != 0.02 else FLOOR, 16.42
        frame = arch(s, sill, 1.96, spring - sill, 32)
        inner = arch(s, sill + (0.10 if x != 0.02 else 0.02), 1.20, 16.27 - sill - (0.10 if x != 0.02 else 0.02), 32)
        holes.append(frame)
        o.walls.panel(path, frame.difference(inner), -0.10, -0.40, "wall", "inside", "wall", "wall")
        if x == 0.02:
            casement(o.wood, o.panes, path, s, sill + 0.02, 1.20, 16.27 - sill - 0.02, 2, 4, -0.24, "joinery", "arch", 0.026)
            o.curtain(path, s, sill, 1.2, 2.3, -0.52)
        else:
            louvred(o, path, s, sill + 0.10, 1.20, 1.75, d=-0.20, form=arch(s, sill + 0.10, 1.196, 16.27 - sill - 0.10, 32))
            o.trims.block(path, s - 1.04, s + 1.04, sill - 0.10, sill, 0.055, -0.38, "cap")
            # Stone from the window down to the terrace, with a tall shuttered window in it.
            low = rect(s, GROUND + 0.25, 1.18, 2.75)
            holes.append(low)
            faced.append(box(s - 0.98, GROUND - 0.10, s + 0.98, sill - 0.10).difference(low))
            louvred(o, path, s, GROUND + 0.25, 1.176, 2.75, d=-0.14)
    for k in (-1, 1):                         # shutters of the balcony window, folded back on the wall of the recess
        hinge = mid(0.02) + k * 0.60
        leaf = box(min(hinge, hinge + k * 0.57), FLOOR + 0.06, max(hinge, hinge + k * 0.57), 16.27)
        clear = leaf.buffer(-0.07, join_style=2)
        o.shut.panel(path, leaf.difference(clear), 0.055, 0.015, "shutter", "shutter", "shutter", "shutter")
        for i in range(52):
            v = clear.bounds[1] + (i + 0.5) * (clear.bounds[3] - clear.bounds[1]) / 52
            o.shut.profile(path, [(0.020, v + 0.022), (0.024, v + 0.026), (0.050, v - 0.018), (0.046, v - 0.022)][::-1], "shutter", clear.bounds[0] - 0.002, clear.bounds[2] + 0.002)
    # The door under the balcony, in a broad stone surround.
    s = mid(0.02)
    high = 11.59 - DOOR
    door = arch(s, DOOR, 2.03, high, 32)
    holes.append(door)
    faced.append(box(s - 1.47, GROUND - 0.10, s + 1.47, 13.53).difference(door))
    o.trims.panel(path, arch(s, DOOR, 2.03 + 0.44, high, 32).difference(arch(s, DOOR - 1, 2.026, high + 1, 32)), 0.10, 0.0, "cap", "cap", "cap", "cap")
    arched_door(o.wood, o.panes, path, s, DOOR, 2.03, high, -0.24, "door")
    # The foot of the wall is of rough stone, up to a band at the level of the floor inside.
    foot = box(mid(-BAY), TERRACE - 0.1, mid(BAY), GROUND - 0.16)
    o.trims.panel(path, foot.difference(arch(s, DOOR - 1, 2.47, high + 1, 32)), 0.05, -0.01, "rough", "rough", "rough", "rough")
    o.trims.panel(path, box(mid(-BAY), GROUND - 0.16, mid(BAY), GROUND - 0.02).difference(arch(s, DOOR - 1, 2.47, high + 1, 32)), 0.085, -0.01, "cap", "cap", "cap", "cap")
    # Sides and back, plainly.
    for f, n, length in ((e[6], 3, DEEP), (e[7], 7, 2 * WING), (e[8] if len(e) > 8 else path.length - DEEP, 3, DEEP)):
        for k in range(n):
            for z, h in ((GROUND + 0.95, 1.85), (FLOOR + 0.90, 1.55)):
                q = (f + length * (k + 0.5) / n, z, 1.10, h)
                holes.append(rect(*q))
                casement(o.wood, o.panes, path, *q, 2, 3, -0.16, "joinery", None, 0.026)
                shutters(o, path, *q, opened=(174, 174), mat="shutter", d=0.03)
    o.walls.wall(path, 0.45, GROUND - 1.6, 17.0, holes, back="inside")
    for shape in faced:
        o.trims.panel(path, shape, 0.035, -0.01, "ashlar", "ashlar", "ashlar", "ashlar")

    # Wing cornices and the parapet over them, set back a little; the centre goes on up.
    for a, b in ((0, e[1]), (e[4], e[6] + 0.0), (e[6], path.length)):
        moulded(o, path, 16.52, 0.36, 0.58, s0=a, s1=b)
    ring = Path.poly([(-WING + 0.16, 0.16), (WING - 0.16, 0.16), (WING - 0.16, DEEP - 0.16), (-WING + 0.16, DEEP - 0.16)], closed=True)
    o.walls.wall(ring, 0.28, 17.0, 17.78, back="wall")
    coping(o.trims, ring, 0.28, 17.78, "trim", 0.03, 0.10)
    for x in (-WING + 0.42, WING - 0.42):
        for y in (0.42, DEEP - 0.42):
            o.trims.slab(box(x - 0.34, y - 0.34, x + 0.34, y + 0.34), 17.78, 18.04, "trim")
            ball(o.trims, x, y, 18.04, 0.30, "trim", 0.28)
    top = Path.poly([(-BAY, -OUT), (BAY, -OUT), (BAY, DEEP - 1.4), (-BAY, DEEP - 1.4)], closed=True)
    o.walls.wall(top, 0.45, 17.0, 18.3, [arch(mid(x) - e[2], 14.42, 1.96, 2.0, 32) for x in (-3.03, 0.02, 3.05)], back="wall")
    moulded(o, top, 18.00, 0.50, 0.86)
    rim = Path.poly([(-BAY + 0.10, -OUT + 0.10), (BAY - 0.10, -OUT + 0.10), (BAY - 0.10, DEEP - 1.5), (-BAY + 0.10, DEEP - 1.5)], closed=True)
    o.walls.wall(rim, 0.30, 18.3, 19.44, back="wall")
    coping(o.trims, rim, 0.30, 19.44, "trim", 0.03, 0.10)
    for x in (-BAY + 0.62, BAY - 0.62):
        o.trims.slab(box(x - 0.34, 0.0 - 0.32, x + 0.34, 0.36), 19.44, 19.66, "trim")
        ball(o.trims, x, 0.02, 19.66, 0.30, "trim", 0.28)
    o.floors.slab(box(-WING + 0.4, 0.4, WING - 0.4, DEEP - 0.4), 16.9, 17.1, "roof", under="inside")
    o.floors.slab(box(-BAY + 0.4, 0.1, BAY - 0.4, DEEP - 1.8), 18.3, 18.5, "roof", under="inside")
    for x in (-10.4, -7.0, 7.0, 10.4):        # the small drains under the cornice
        o.iron.tube([(x, 0.0, 16.36), (x, -0.14, 16.34)], 0.035, "iron", 12)

    # Balcony: a stone slab on two scrolled brackets, with a solid front of sunk panels.
    f = Path.poly([(-BAY, -OUT), (BAY, -OUT)])
    c = BAY + 0.02
    o.trims.block(f, c - 1.58, c + 1.58, 13.42, 13.56, 0.92, 0.0, "trim")
    o.trims.block(f, c - 1.52, c + 1.52, 13.56, 13.70, 0.86, 0.0, "cap")
    way = Path.poly([(0.02 - 1.50, -OUT), (0.02 - 1.50, -OUT - 0.84), (0.02 + 1.50, -OUT - 0.84), (0.02 + 1.50, -OUT)])
    whole = box(0, 13.70, way.length, 14.40)
    sunk = [box(way.at[1] + 0.14, 13.80, way.at[2] - 0.14, 14.30), box(0.10, 13.80, way.at[1] - 0.12, 14.30), box(way.at[2] + 0.12, 13.80, way.length - 0.10, 14.30)]
    o.trims.panel(way, whole.difference(unary_union(sunk)), 0.0, -0.12, "cap", "cap", "cap", "cap")
    o.trims.panel(way, unary_union(sunk), -0.035, -0.115, "ashlar", "ashlar", "cap", "cap")
    o.trims.profile(way, [(-0.16, 14.40), (0.03, 14.40), (0.04, 14.43), (0.04, 14.49), (-0.16, 14.49)], "trim")
    for k in (-1, 1):
        s = c + k * 1.30
        o.trims.profile(f, [(0, 12.36), (0.10, 12.34), (0.17, 12.40), (0.18, 12.50), (0.14, 12.58), (0.16, 12.74), (0.26, 12.92), (0.46, 13.08), (0.62, 13.12), (0.70, 13.20), (0.70, 13.34), (0.76, 13.36), (0.76, 13.42), (0, 13.42)],
                        "trim", s - 0.12, s + 0.12)

    # The rooms behind the glass
    rooms(o, box(-WING + 0.5, 0.5, WING - 0.5, DEEP - 0.5), [(GROUND, FLOOR - 0.35), (FLOOR, 16.85)], [((-BAY, 0.6), (-BAY, DEEP - 0.6)), ((BAY, 0.6), (BAY, DEEP - 0.6)), ((-WING + 0.6, 5.2), (WING - 0.6, 5.2))])
    for k in (-1, 1):
        loggia(o, k)
    return end(o)


def loggia(o, k):
    """A block of cut stone in front of each wing: two broad arches with slits between and beside them, and a flat roof to walk on."""
    x0, x1 = sorted((k * INNER, k * 13.42))
    path = Path.poly([(x0, 0), (x0, -LOGGIA), (x1, -LOGGIA), (x1, 0)])
    a = path.at
    on = lambda x: a[1] + (abs(x) - INNER if k > 0 else 13.42 - abs(x))
    holes, sill = [], 10.58
    for c, w in ((7.36, 1.94), (10.83, 1.94)):
        holes.append(arch(on(c), GROUND, w, 12.02 - GROUND, 36))
        x = k * c
        balustrade(o.trims, (x - w / 2 + 0.02, -LOGGIA + 0.22), (x + w / 2 - 0.02, -LOGGIA + 0.22), GROUND, GROUND, 0.93, 0.215, "cap", "cap", 0.24)
    for c in (5.63, 9.10, 12.55):
        s = rect(on(c), sill, 0.50, 1.50)
        holes.append(s)
        o.panes.panel(path, s, -0.20, -0.21, "glass", "glass", "glass", "glass")
        o.iron.panel(path, s.difference(s.buffer(-0.035, join_style=2)).union(rect(on(c), sill, 0.025, 1.50)).union(box(on(c) - 0.25, sill + 0.74, on(c) + 0.25, sill + 0.765)), -0.18, -0.215, "iron", "iron", "iron", "iron")
    for q in (a[1] / 2, a[2] + (path.length - a[2]) / 2):      # one arch in each side
        holes.append(arch(q, GROUND, 1.30, 12.02 - GROUND, 30))
    o.walls.wall(path, 0.42, GROUND - 1.6, 13.86, holes, "ashlar", back="under", reveal="ashlar")
    for c in (5.60, 12.55):                                    # white roundels
        s = on(c)
        o.trims.panel(path, disc(s, 13.40, 0.33), 0.05, -0.01, "trim", "trim", "trim", "trim")
        o.trims.panel(path, disc(s, 13.40, 0.33).difference(disc(s, 13.40, 0.27)), 0.075, 0.0, "trim", "trim", "trim", "trim")
        o.trims.panel(path, disc(s, 13.40, 0.17).difference(disc(s, 13.40, 0.13)), 0.065, 0.0, "trim", "trim", "trim", "trim")
    moulded(o, path, 13.86, 0.24, 0.44, "cap")
    o.trims.block(path, 0, path.length, 14.26, 14.34, 0.05, -0.36, "cap")
    inside = box(x0 + 0.40, -LOGGIA + 0.40, x1 - 0.40, 0.0)
    o.floors.slab(inside, GROUND - 0.15, GROUND, "paving")
    o.floors.slab(inside, 13.45, 13.75, "paving", under="under")
    o.trims.block(path, 0, path.length, GROUND - 0.16, GROUND - 0.02, 0.10, -0.02, "cap")
    o.trims.profile(path, [(-0.04, TERRACE - 0.1), (0.40, TERRACE - 0.1), (0.055, GROUND - 0.16), (-0.04, GROUND - 0.16)], "rough")


def terrace():
    """The long terrace in front of the house, its wall broken by panels of balusters."""
    o = palette(begin("Terrace of the headquarters"))
    gap = 2.05                                    # half the opening at the head of the stair
    top = TERRACE + 0.95
    back = 7.0
    panels = [(-16.05, -14.00), (-10.65, -8.20), (-5.00, -2.85), (2.85, 5.00), (8.20, 10.65), (14.00, 16.05)]
    for x0, x1 in ((-WIDE, -gap), (gap, WIDE)):
        line = Path.poly([(x0, WALL), (x1, WALL)])
        cut = [box(a - x0, TERRACE + 0.12, b - x0, top + 1) for a, b in panels if x0 < a < x1]
        o.walls.panel(line, box(0, 1.5, line.length, top - 0.10).difference(unary_union(cut)), 0.0, -0.34, "ashlar", "ashlar", "cap", "cap")
        o.trims.block(line, -0.0, line.length, top - 0.10, top, 0.05, -0.39, "cap")
        o.trims.block(line, 0, line.length, TERRACE - 0.04, TERRACE + 0.10, 0.05, 0.0, "cap")
        for a, b in panels:
            if x0 < a < x1:
                n = round((b - a) / 0.235)
                for i in range(n):
                    baluster(o.trims, a + (b - a) * (i + 0.5) / n, WALL + 0.17, TERRACE + 0.12, top - 0.22 - TERRACE, mat="cap")
    o.walls.panel(Path.poly([(-gap, WALL), (gap, WALL)]), box(0, 1.5, 2 * gap, TERRACE - 0.06), 0.0, -0.34, "ashlar", "ashlar", "ashlar", "ashlar")
    for k in (-1, 1):
        line = Path.poly([(-WIDE, back), (-WIDE, WALL)] if k < 0 else [(WIDE, WALL), (WIDE, back)])
        o.walls.wall(line, 0.34, 1.5, top - 0.10, (), "ashlar", back="ashlar", ends=(0.34, 0) if k > 0 else (0, 0.34))
        o.trims.block(line, 0, line.length, top - 0.10, top, 0.05, -0.39, "cap")
        x = k * (gap + 0.16)
        o.trims.slab(box(x - 0.24, WALL - 0.06, x + 0.24, WALL + 0.42), TERRACE - 0.4, top + 0.04, "cap")
        lamp(o.iron, x, WALL + 0.18, top + 0.04, 0.84)
    o.floors.slab(box(-WIDE + 0.3, WALL + 0.3, WIDE - 0.3, back), TERRACE - 0.3, TERRACE, "paving")
    # Five steps up to the door, splayed at the corners, each running round the one above.
    head = Polygon([(-1.42, 0.0), (-1.42, -OUT - 0.42), (-0.86, -OUT - 0.98), (0.86, -OUT - 0.98), (1.42, -OUT - 0.42), (1.42, 0.0)])
    for k in range(5):
        tread = head.buffer(0.36 * k, join_style=2).intersection(box(-9, -9, 9, -OUT + 0.02))
        o.floors.slab(tread, TERRACE - 0.05, DOOR - 0.144 * k, "step")
    return end(o)


def sloped(o, path, line, thick, mat="cap", over=0.045, high=0.13):
    """A pale coping that follows a stepped or sloping line of (s, z) points along the path."""
    for (s0, z0), (s1, z1) in zip(line, line[1:]):
        p, q = path.map(s0, 0, 0), path.map(s1, 0, 0)
        u = (q - p).normalized()
        side = path.map(s0, 0, 1) - p
        c = []
        for w, z in ((p, z0), (q, z1)):
            c.append([(w.x + side.x * d, w.y + side.y * d, z + h) for d, h in ((over, 0), (over, high), (-thick - over, high), (-thick - over, 0))])
        for i in range(4):
            j = (i + 1) % 4
            o.trims.face([c[0][i], c[0][j], c[1][j], c[1][i]], mat)
        o.trims.face(c[0][::-1], mat)
        o.trims.face(c[1], mat)
    return u


def stair():
    """The double stair, in axes of its own: x from its middle, y as in the house, but from the terrace wall."""
    o = palette(begin("Stair of the headquarters"))
    y = lambda v: v - WALL                         # written with the house's own depths, moved to the terrace wall
    clear, thick = 2.50, 0.64
    front, rear = -20.40, -18.40                   # the walls in front of the side flights and behind them
    foot = -29.90
    mid = 5.70                                     # how far out the middle wall reaches on either hand
    # Two flights up the middle
    one, two = foot + 10 * TREAD, -24.40 + 9 * TREAD
    steps(o.floors, -clear, y(one - TREAD), clear, y(one), "y0", RISE, TREAD, 9, "step", 0.025, 0.0)
    o.floors.slab(box(-clear, y(one - TREAD), clear, y(-24.40)), -0.3, FIRST, "step")
    steps(o.floors, -clear, y(two - TREAD), clear, y(two), "y0", RISE, TREAD, 8, "step", 0.025, FIRST)
    o.floors.slab(box(-clear, y(two - TREAD), clear, y(rear)), 0.5, SECOND, "step")
    # Broad cheeks to either side, rising in one straight line from a pedestal at the foot to a pedestal against the wall.
    low, high = (foot - 0.35, 1.18), (front - 0.30, 4.20)
    for k in (-1, 1):
        x0, x1 = sorted((k * clear, k * (clear + thick)))
        side = Path.poly([(k * clear, y(low[0])), (k * clear, y(high[0]))])
        run = side.length
        shape = Polygon([(0, -0.3), (run, -0.3), (run, high[1]), (0, low[1])])
        d = (0.0, k * thick * (1 if side.map(0, 0, 1).x > k * clear else -1))
        o.walls.panel(side, shape, max(d), min(d), "ashlar", "ashlar", "ashlar", "ashlar")
        out = [[(x0 - 0.04, y(low[0]), low[1]), (x1 + 0.04, y(low[0]), low[1])], [(x0 - 0.04, y(high[0]), high[1]), (x1 + 0.04, y(high[0]), high[1])]]
        t = 0.12
        a, b = out
        q = [a[0], a[1], b[1], b[0]]
        up = [(p[0], p[1], p[2] + t) for p in q]
        o.trims.face(up, "cap")
        o.trims.face(q[::-1], "cap")
        for i in range(4):
            j = (i + 1) % 4
            o.trims.face([q[i], q[j], up[j], up[i]], "cap")
        xm = (x0 + x1) / 2
        o.trims.slab(box(x0 - 0.02, y(foot - 1.0), x1 + 0.02, y(foot - 0.30)), -0.3, 1.16, "ashlar")
        o.trims.slab(box(x0 - 0.07, y(foot - 1.05), x1 + 0.07, y(foot - 0.25)), 1.16, 1.27, "cap")
        ball(o.trims, xm, y(foot - 0.65), 1.27, 0.25)
        o.trims.slab(box(x0 + 0.0, y(front - 0.36), x1 - 0.0, y(front + 0.24)), 0.5, 4.34, "ashlar")
        o.trims.slab(box(x0 - 0.05, y(front - 0.41), x1 + 0.05, y(front + 0.29)), 4.34, 4.44, "cap")
        ball(o.trims, xm, y(front - 0.06), 4.44, 0.23)
        at = -25.6                                 # the lamp stands on the cheek
        z = low[1] + (high[1] - low[1]) * (at - low[0]) / (high[0] - low[0])
        o.trims.slab(box(xm - 0.30, y(at) - 0.30, xm + 0.30, y(at) + 0.30), z - 0.1, z + 0.20, "cap")
        lamp(o.iron, xm, y(at), z + 0.20, 1.0)

        # The side flight, out to a landing and back.
        # Its coping is one straight line on the print, on both hands, from the cheek to 6.65 m out and 5.86 m up, where it turns level.
        # The banners lie over that corner. The flight behind runs steeper, and a stone ball ends its wall at 5.97 m.
        inner, far, end_, back = clear + thick, 6.12, 10.95, mid - 0.06
        tread = (far - inner) / 8
        for i in range(8):
            a, b = sorted((k * (inner - 0.02 + i * tread), k * (inner + (i + 1) * tread)))
            o.floors.slab(box(a, y(front + 0.3), b, y(rear)), 0.5, SECOND + RISE * (i + 1), "step")
        a, b = sorted((k * far, k * end_))
        o.floors.slab(box(a, y(front + 0.3), b, y(rear + 2.0)), 0.5, SIDE, "step")
        a, b = sorted((k * back, k * (far + 0.02)))
        o.floors.slab(box(a, y(rear + 0.3), b, y(rear + 2.0)), 0.5, SIDE - 0.004, "step")
        a, b = sorted((k * clear, k * inner))
        o.floors.slab(box(a, y(front + 0.24), b, y(rear)), 0.5, SECOND, "step")
        wall = Path.poly([(k * inner, y(front)), (k * end_, y(front))] if k > 0 else [(k * end_, y(front)), (k * inner, y(front))])
        s = (lambda x: abs(x) - inner) if k > 0 else (lambda x: end_ - abs(x))
        line = [(s(inner), 4.24), (s(6.65), LEVEL), (s(end_), LEVEL)]
        line.sort()
        o.walls.panel(wall, Polygon([(0, -0.6), (wall.length, -0.6), *line[::-1]]), 0.0, -0.32, "ashlar", "ashlar", "ashlar", "ashlar")
        sloped(o, wall, line, 0.32)
        edge = Path.poly([(k * end_, y(front)), (k * end_, y(rear + 2.0))] if k > 0 else [(k * end_, y(rear + 2.0)), (k * end_, y(front))])
        o.walls.wall(edge, 0.32, -0.6, LEVEL, (), "ashlar", back="ashlar", ends=(0.32, 0) if k > 0 else (0, 0.32))
        sloped(o, edge, [(0, LEVEL), (edge.length, LEVEL)], 0.32)
        for x, v, foot_, r in ((mid + 0.27, rear, 5.70, 0.21), (end_ - 0.42, front, LEVEL + 0.12, 0.25)):
            o.trims.slab(box(k * x - 0.27, y(v) - 0.06, k * x + 0.27, y(v) + 0.40), SIDE - 0.1 if v == rear else LEVEL - 0.2, foot_, "cap")
            ball(o.trims, k * x, y(v) + 0.17, foot_, r, "cap", 0.24)
        # and back up behind the middle wall
        for i in range(8):
            a, b = sorted((k * (back - (i + 1) * (back - inner) / 8), k * (back - i * (back - inner) / 8 + 0.02)))
            o.floors.slab(box(a, y(rear + 0.3), b, y(rear + 2.0)), 0.5, SIDE + RISE * (i + 1), "step")
    # The middle wall: a doorway and two slits.
    half, face = clear + 0.32, Path.poly([(-mid, y(rear)), (mid, y(rear))])
    c = mid
    holes = [rect(c, SECOND, 1.24, 2.26), *(rect(c + k * 1.78, 3.90, 0.54, 1.45) for k in (-1, 1))]
    cap = [(0, 5.52), (c - half, 6.84), (c + half, 6.84), (2 * c, 5.52)]
    o.walls.panel(face, Polygon([(0, 0.5), (2 * c, 0.5), *cap[::-1]]).difference(unary_union(holes)), 0.0, -0.34, "ashlar", "ashlar", "ashlar", "ashlar")
    sloped(o, face, cap[:2], 0.34)
    sloped(o, face, cap[2:], 0.34)
    o.trims.block(face, c - half - 0.03, c + half + 0.03, 6.70, 6.84, 0.05, -0.36, "cap")
    o.trims.block(face, c - half - 0.10, c + half + 0.10, 6.84, 7.00, 0.12, -0.42, "cap")
    o.door(face, c, SECOND, 1.22, 2.24, leaf=2.2, leaves=2, d=-0.20, mat="door", glazed=False)
    for k in (-1, 1):
        o.inner.slab(box(k * 1.78 - 0.5, y(rear) + 0.36, k * 1.78 + 0.5, y(rear) + 0.40), 3.6, 5.6, "inside")
        for i in range(4):
            o.iron.tube([face.map(c + k * 1.78 - 0.27 + 0.54 * (i + 0.5) / 4, 3.90, -0.16), face.map(c + k * 1.78 - 0.27 + 0.54 * (i + 0.5) / 4, 5.35, -0.16)], 0.009, "iron", 8)
        for h in (4.3, 4.95):
            o.iron.tube([face.map(c + k * 1.78 - 0.27, h, -0.16), face.map(c + k * 1.78 + 0.27, h, -0.16)], 0.009, "iron", 8)
    # The upper landing and the last flight, between low walls.
    top = -13.35
    o.floors.slab(box(-half, y(rear + 0.3), half, y(top)), 5.4, UPPER, "step")
    for i in range(13):
        a = y(top) + i * (WALL - top) / 13
        o.floors.slab(box(-1.95, a, 1.95, y(WALL) + 0.35), UPPER + RISE * i, UPPER + RISE * (i + 1), "step")
    o.floors.slab(box(-1.95, y(WALL) - 0.05, 1.95, y(WALL) + 0.45), TERRACE - 0.3, TERRACE, "step")
    for k in (-1, 1):
        side = Path.poly([(k * 2.25, y(top - 0.2)), (k * 2.25, y(WALL))])
        n = side.length
        o.walls.panel(side, Polygon([(0, 4.5), (n, 4.5), (n, TERRACE + 0.80), (0, UPPER + 0.80)]), 0.15, -0.15, "ashlar", "ashlar", "ashlar", "ashlar")
        sloped(o, Path.poly([(k * 2.25, y(top - 0.2)), (k * 2.25, y(WALL))]), [(0, UPPER + 0.80), (n, TERRACE + 0.80)], 0.15, over=0.19)
        a, b = sorted((k * 2.25, k * half))
        o.walls.wall(Path.poly([(a, y(top)), (b, y(top))]), 0.3, 4.5, UPPER + 0.85, (), "ashlar", back="ashlar")
    return end(o)


def flank():
    """The field-stone wall that carries on to the left, with its battered end."""
    o = palette(begin("Field-stone wall"))
    o.mats["wall"] = stage.rubble()
    line = Path.poly([(-44.0, -20.9), (-11.2, -20.9)])
    o.walls.wall(line, 0.6, -0.8, 5.0, (), "wall", back="wall")
    o.trims.block(line, 0, line.length, 5.0, 5.12, 0.05, -0.62, "cap")
    return end(o)


def dress(s):
    """The hangings of the photograph of 1933, each measured on it."""
    import banners
    import life
    c, d = cos(radians(1.5)), sin(radians(1.5))
    at = lambda x, y: (c * x - d * (y - WALL), WALL + d * x + c * (y - WALL))
    # On the landings: five metres and a quarter by three, tied to the coping. The inner corner follows the coping down.
    x, y = at(-10.88, -20.45)
    s.put([banners.hang("savoy", 5.30, 3.02, 3, slope=(4.23, 0.46), name="Banner, left landing")], x, y, LIFT + 5.85, turn=1.5)
    x, y = at(5.36, -20.45)
    s.put([banners.hang("savoy", 5.30, 3.02, 8, lead=(1.29, 0.55, 0.55), name="Banner, right landing")], x, y, LIFT + 5.85, turn=1.5)
    for k, seed in ((-1, 5), (1, 6)):                             # over the arches of the wings
        s.put([banners.hang("savoy", 4.23, 2.62, seed, slack=0.8, name=f"Banner, wing {k}")], k * 9.04 - 2.115 + (0.33 if k < 0 else -0.05), -LOGGIA - 0.27, LIFT + 14.27)
    x, y = at(-0.86, -18.46)
    s.put([banners.hang("savoy", 1.70, 1.27, 11, slack=0.5, name="Flag over the stair door")], x, y - 0.10, LIFT + 6.98, turn=1.5)
    x, y = at(-0.80, -18.44)
    s.put([banners.hang("airfield", 1.60, 2.86, 12, slack=0.35, name="Shield of the airfield")], x, y, LIFT + 5.92, turn=1.5)
    x, y = at(4.35, -20.42)
    small = life.flag("state", 1.20, 0.80, 0.25, 9, 1.7, 48)
    for o in small:
        if not o.users_collection:
            s.group.objects.link(o)
    s.put(small, x, y, LIFT + 4.75, turn=1.5)


def crag(x, y):
    """The living rock to the right of the stair: it climbs from the street to the foot of the landing, in broken ledges."""
    import shore
    up = np.clip((y + 29.0 + 0.10 * np.clip(x - 14, 0, 20)) / 7.5, 0, 1) ** 0.9 * (1 + 0.05 * np.clip(x - 11, 0, 20))
    return LIFT + 0.05 + up * (1.35 + 0.35 * shore.noise(x, y, 3.4, 3, 0.5, False, 31)) + 0.10 * shore.noise(x, y, 0.9, 3, 0.5, False, 32) * (0.3 + up)


def bank(x, y):
    """The pale broken rock behind the side landings, up to the foot of the terrace wall."""
    import shore
    return LIFT + 5.25 + 1.9 * np.clip((y + 16.4) / 7.0, 0, 1) ** 0.8 + 0.42 * shore.noise(x, y, 2.3, 3, 0.5, False, 33) + 0.13 * shore.noise(x, y, 0.7, 3, 0.5, False, 34)


# The great rounded rocks beside the stair, read off the photograph of 1933: where each lies, how high its head stands above the street
# and how tall the stone is.
ROCKS = [(5.7, -23.3, 1.75, 2.0), (6.9, -22.4, 2.55, 2.6), (8.5, -22.6, 3.15, 3.0), (7.7, -24.7, 1.75, 2.0), (10.1, -22.6, 2.95, 2.7), (9.7, -24.9, 2.05, 2.2), (11.7, -22.4, 3.25, 2.8), (11.6, -24.7, 2.10, 2.2),
         (13.5, -22.6, 3.00, 2.7), (13.6, -24.8, 1.70, 1.9), (6.3, -25.7, 1.10, 1.5), (8.5, -26.8, 1.05, 1.4), (10.9, -27.0, 0.90, 1.3), (13.2, -27.0, 0.75, 1.2), (15.6, -23.6, 2.45, 2.4), (17.8, -22.6, 2.50, 2.4), (16.4, -26.0, 1.1, 1.5), (20.5, -22.4, 2.2, 2.2)]


def rocks(s):
    import hills
    import town
    # Only the scans with ledges and broken faces: the rock in the photograph is bedded, not water-worn.
    all_, r = town.plants(), np.random.default_rng(6)
    pick = lambda key, tail: next(o for o in all_[key] if tail in o.name)
    kinds = [pick("boulder", "_b_"), pick("rock", "_c_"), pick("boulder", "_b_"), pick("rock", "_d_"), pick("rock", "_c_")]
    for n, (x, y, head, tall) in enumerate(ROCKS):
        k = np.array([tall / kinds[n % len(kinds)]["tall"]])
        hills.sow(bpy, f"Rock of the stair {n}", kinds[n % len(kinds)], np.array([[x, y, LIFT + head - tall + 0.05 * k[0], 1, r.uniform(0, 6.28)]]), k, s.group)


def scene(view=None):
    s = stage.Stage(AT, TURN, title="Lepida")
    eye = (-2.41, -53.09)
    s.face(eye, (0.0, -10.0), 34)
    quay = Polygon([(-150, -56.5), (20, -56.9), (87, -39.6), (120, -31), (120, -29), (-150, -29)])
    s.reclaim(quay)
    s.dredge(Polygon([(-150, -57), (20, -57.4), (120, -31.5), (140, -120), (-150, -120)]), -4.0, 3.0)
    # The street, the made ground behind the walls, and the rock the stair climbs.
    s.level(box(-44, -20.5, -11.3, -14.5), LIFT + 4.75, 2.6)
    s.level(box(-11, -20.0, 11, -13.0), LIFT + 3.2, 1.0)
    s.level(box(-WIDE - 0.2, WALL - 1.2, WIDE + 0.2, WALL + 0.1), LIFT + 6.6, 3.0)
    for k in (-1, 1):
        s.level(box(min(k * 3.4, k * 13.0), -16.2, max(k * 3.4, k * 13.0), WALL - 0.1), bank, 1.2, "crag")
    s.level(box(-WIDE + 0.2, WALL + 0.3, WIDE - 0.2, 13.5), LIFT + TERRACE - 0.35, 1.5)
    s.level(Polygon([(3.3, -29.3), (46, -29.6), (46, -22), (27, -18), (18, -15), (11.4, -15), (11.3, -20.4), (3.3, -20.6)]), crag, 1.6, "crag")
    s.level(Polygon([(-150, -56.2), (20, -56.6), (87, -39.4), (87, -30), (12, -29.4), (3.2, -29.8), (3.2, -20.1), (-3.2, -20.3), (-11.1, -20.5), (-11.2, -20.7), (-150, -20.7)]), LIFT, 0.3, "trod", rough=0.02)
    s.land(eye)
    s.sea()
    s.put(house()[0], z=LIFT)
    s.put(terrace()[0], z=LIFT)
    s.put(stair()[0], 0.0, WALL, LIFT, turn=1.5)
    s.put(flank()[0], z=LIFT)
    dress(s)
    things = [box(-WIDE - 1, WALL - 0.6, WIDE + 1, 13), Polygon([(-11.6, -21.3), (11.8, -21.3), (11.8, -16), (-11.6, -16)]), box(-3.6, -31.4, 4.4, -8), box(-45, -21.8, -11, -20.2)]
    # Rough scrub comes right up to the end of the terrace, as on the photograph of 1933.
    end_ = unary_union([box(12.2, -19.0, WIDE + 6.5, WALL - 0.1), box(WIDE + 0.15, WALL - 0.2, WIDE + 6.5, 5.0)])
    for key, n, size, gather, seed in (("heath", 420, (0.24, 0.55), 0.2, 21), ("lentisk", 34, (0.45, 1.05), 0.4, 22), ("rock", 90, (0.12, 0.45), 0.3, 23)):
        s.scatter(key, n, 5, 90, size, gather=gather, where=end_, spread=1.0, name=f"Terrace end {key}", steepest=2.5, seed=seed)
    s.keep(*things)
    # Living rock comes through on both sides of the stair.
    rocks(s)
    s.boulders([(5.2, -28.4), (9.5, -28.4), (15.0, -27.4), (24.0, -25.4)], 34, (0.10, 0.45), 1.0, "rock", seed=4)
    s.keep(box(3.0, -29.6, 15.5, -20.0))                         # nothing tall in front of the landing wall
    s.boulders([(-10.5, -14.0), (-6.0, -13.0), (-4.2, -11.5)], 26, (0.5, 1.5), 1.8, "boulder", seed=6)
    s.boulders([(4.2, -11.5), (7.0, -13.0), (12.0, -14.0), (16.5, -14.5)], 26, (0.5, 1.4), 1.8, "boulder", seed=7)
    s.keep(box(-13.0, -21.0, 13.0, WALL))                        # on the print it is bare
    s.scatter("rock", 900, 14, 90, (0.25, 0.9), gather=0.9, name="Ledges", lowest=LIFT + 1.5, seed=2)
    s.scatter("lentisk", 420, 20, 75, (0.7, 2.1), gather=0.7, name="Lentisk", lowest=LIFT + 1.5, seed=3)
    s.carpet(18, 80, 0.8, 20000, lowest=LIFT + 1.2, name="Near", seed=4)
    s.scatter("lentisk", 3500, 60, 900, (0.7, 1.9), gather=0.9, name="Far lentisk", seed=5)
    s.carpet(80, 850, 0.6, 150000, name="Far", seed=6)
    s.scatter("rock", 2500, 60, 900, (0.5, 1.8), gather=0.9, name="Far rock", seed=7)
    s.scatter("olive", 60, 55, 300, (3.0, 5.5), gather=1.0, name="Olives", steepest=0.7, seed=8)
    s.keep(box(3.0, -30.5, 15.5, -19.0))
    s.plant("olive", [(20.5, -13.0), (24.0, -16.5), (28.0, -12.0), (22.5, -5.0), (30.0, -3.0), (27.0, 5.0), (35.0, 2.0), (-22.3, 12.0), (-25.6, 14.0), (-33.0, 9.0)], (3.8, 5.6), seed=9)
    s.plant("young", [(-6.3, -22.0), (-9.6, -22.1), (-15.0, -22.2), (-20.5, -22.2)], (1.9, 2.8), seed=10)
    s.meadow(24, None, 0.5)
    return s, dict(main=dict(at=(*eye, LIFT + 1.82), to=(eye[0] + sin(0.0691) * 10, eye[1] + cos(0.0691) * 10, LIFT + 1.82 + 0.92), lens=38.5, shift=0.013, day="1934-06-03", hour=7.0, fstop=11, shape=500 / 707))


if __name__ == "__main__":
    house()
