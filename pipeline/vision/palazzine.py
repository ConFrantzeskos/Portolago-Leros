"""The six blocks of flats for non-commissioned officers and their families, from the INCIS sheets of 1935-36.

INCIS sheet 29 (site plan, "Gruppo Case Sottoufficiali") names the type of each block:
  05 is type 1.2, 06 type 3, 07 type 1.1, 08 type 3.1, 09 type 1 and 10 type 1.3.
This corrects the register, which has 1, 3, 1.3, 3, 1 and 1.
Each block holds four flats on two floors, reached at the first floor by outside stairs. Outer walls are 0.40 m.
Types 1.2, 1.3 and 3 follow their own 1:100 plans and elevations. Types 1 and 1.1 survive only as outlines on
sheet 29: rounded front corners, a wide projecting centre and a recessed back. Heights and rooms come from type 1.3
(inferred). Two photographs of blocks with that outline give the rest. One on travel.gr (M. Spanos, 2021) shows the street
front: the paired window on the centre line, half-round frames, the roof slab over the balcony, two rails, brown
timber blinds, pale green joinery and the fence. One on sah.org (A. Elfallah, 2025, fig. 25) shows the side: a straight
stair from the back up to the balcony, the upper flat's glazed door at its head, and a round window on each floor.
In that photograph the frames are ochre. In the two that Martinoli and Perotti print (1999, pp. 236-237) they are as white as
the walls, so the ochre is a later coat. The frames here are white.
The same colours are used on the other blocks (inferred). Type 3.1 is set out as type 3 (inferred).
No front elevation of type 3 is known. Its front follows the plan and a photograph in Martinoli and Perotti 1999.
That photograph also shows the street fence: precast slats between square piers on a low wall.
Colours, blinds, furniture, beds, washing lines and all widths of the central front windows of type 3 are inferred.
"""

from math import cos, radians, sin

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import lettera
import canon
import villas
from kit import Path, rect
from villas import Home, Side, area, at, curve, mirrored, palette

G, F = 0.30, 3.80                          # ground and first floor
UNDER, OVER, TOP = 3.55, 7.00, 7.60        # ceilings and wall top


def floors(h, whole, holes=()):
    """Ground slab, first floor, ceiling and roof inside the walls."""
    deck = whole.buffer(-0.2, join_style=2)
    h.floors.slab(deck, 0.02, G - 0.031, "tile")
    h.floors.slab(deck, UNDER, F - 0.031, "inside", under="inside")
    h.floors.slab(deck, OVER, TOP - 0.24, "roof", under="inside")


def climb(h, side, corner, along, foot, gallery, stop, rise=0.19):
    """The outside stair to a first-floor flat: a short flight up the flank, a corner landing and a long flight along the back.

    corner is the back corner of the house. foot is where the flank flight starts, stop the x where the back flight ends."""
    x0, y1 = corner
    w = 1.10
    n = 7
    tread = (y1 - foot) / n
    side.h.stair(*side.map(x0 - w / 2 - 0.02, foot), side.heading(90), w, n, 0.0, rise, tread, solid=True)
    z = rise * n
    side.bank(box(x0 - w - 0.02, y1 + 0.01, x0 - 0.0, y1 + w + 0.02), z, body="wall")
    m = round((F - z) / rise)
    step = (stop - x0) / (m - 1)
    side.h.stair(*side.map(x0, y1 + w / 2 + 0.02), side.heading(0), w, m - 1, z, (F - z) / m, step)
    end = y1 + w - 0.03
    side.rail([(x0 - w + 0.03, foot + 0.05, 0.12), (x0 - w + 0.03, y1 + 0.02, z), (x0 - w + 0.03, end, z), (x0, end, z), (stop, end, F - 0.02), (gallery, end, F)], high=0.86, bars=4, low=0.22)
    side.curl([(x0 - w + 0.03, foot + 0.30), (x0 - w + 0.03, foot - 0.10)], 0.30, 0.16, 0.12, way=1, r=0.11)


def ribbon(h, r, side, y, z, k, seed, single=False):
    """The band of four windows across the centre block of type 1.3, with half-round piers inside one frame."""
    A = lambda x: r.at(*side.map(x, y))
    for j, x in enumerate((5.72, 7.55)):
        h.window(r, A(x), z, 1.38, 1.40, leaves=2, rows=4, bars=2, trim="band" if single else None, blind=(0.1, 0.35, 0.0, 0.55, 0.22, 0.0, 0.7, 0.12)[(seed + 2 * k + j) % 8], ajar=[(j, 60)] if (seed + j + k) % 3 == 0 else ())
        h.vent(r, A(x), z + 2.36)
    if not single:
        P = r.path
        for x in (6.64,) + ((8.50,) if k == 0 else ()):
            s, q = A(x), 0.19
            pts = [(-q - 0.02, 0.0), (q + 0.02, 0.0)]
            for u, v in zip(range(0, 10), range(1, 11)):
                a, b = radians(180 * u / 10), radians(180 * v / 10)
                h.trim.panel(P, box(s + min(q * cos(a), q * cos(b)), z, s + max(q * cos(a), q * cos(b)), z + 1.40), 0.012 + 0.085 * (sin(a) + sin(b)) / 2, -0.01, "wall", "wall", "wall", "wall")


HIGH, DEEP, HEAD = 7.86, 1.28, 5.20         # centre parapet, balcony depth and stair head of types 1 and 1.1, scaled from the photographs (inferred)


def type_1(h, ribboned=True, front=1.0, rear_c=8.1, rear_w=9.7, round_=0.0, seed=0, twin=False):
    """Type 1.3 as drawn. Types 1 and 1.1 are the same rooms behind rounded corners."""
    c = 8.5
    corner = [("arc", (round_, front + round_), round_, 180, 270)] if round_ else [(0, front)]
    P = mirrored([(c, rear_c), (4.23, rear_c), (4.23, rear_w), (0, rear_w), *corner, (3.80, front), (3.80, 0), (c, 0)], c)
    whole = area(P)
    if twin:
        cuts = [at(P, 4.23, rear_c), at(P, 3.80, front), at(P, 13.20, front), at(P, 12.77, rear_c)]
        ends = [0] + cuts + [P.length]
        r = h.run(P, 0.40, -0.6, [(u, v, HIGH if j % 2 == 0 else TOP) for j, (u, v) in enumerate(zip(ends, ends[1:]))])
        roll = lambda s, z, w, high, **o: h.roll(P, s, z, w, high, **o)
    else:
        r = h.run(P, 0.40, -0.6, TOP)
    sides = (Side(h), Side(h, lambda x, y: (2 * c - x, y)))
    for k, side in enumerate(sides):
        A = lambda x, y: r.at(*side.map(x, y))
        for level, (z, sill) in enumerate(((G, 1.18), (F, 4.60))):
            n = seed + 3 * level + k
            if twin:
                # One frame for both flats on the centre line, with a pier between the two windows
                h.window(r, A(7.355, 0), sill, 1.80, 1.36, leaves=3, rows=3, bars=2, trim=None, blind=(0.18, 0.62, 0.0, 0.34, 1.0)[n % 5], ajar=[(1, 62)] if n % 5 == 2 else ())
                h.bead(P, A(8.195, 0), sill, 1.36)
                a = radians(218)
                s = A(round_ + round_ * cos(a), front + round_ + round_ * sin(a))
                h.window(r, s, sill, 1.40, 1.36, leaves=2, rows=3, bars=2, trim=None, blind=(0.0, 0.32, 0.14)[n % 3], ajar=[(0, 48)] if n % 3 == 0 else ())
                roll(s, sill, 1.40, 1.36)
            else:
                ribbon(h, r, side, 0, sill, k, n)
            if twin and level:
                # The upper flat is entered from the balcony, at the head of the side stair
                h.door(r, A(0, 4.36), z, 0.86, 2.30, leaves=1, rows=4, bars=1, kick=0.70, mat="door", ajar=[(0, 64)] if k else (), trim=None)
            elif twin:
                s = A(3.14, front)
                h.door(r, s, z, 1.02, 2.30, leaves=2, rows=3, bars=1, kick=0.55, blind=0.0, ajar=[(0, 66)] if n % 4 == 1 else ())
                roll(s, z, 1.02, 2.30, sill=False)
            else:
                h.door(r, A(3.24, front), z, 0.98, 2.30, leaves=1, rows=5, bars=2, kick=0.42, blind=(0.15, 0.0, 0.3)[n % 3], ajar=[(0, 78)] if n % 4 == 1 else (), trim=None, light=2)
            if level == 0 and not round_:
                h.window(r, A(1.29, front), 1.18, 1.00, 1.40, leaves=2, rows=4, trim="band", blind=(0.2, 0.0, 0.5)[n % 3])
            h.oculus(r, A(0, 5.90 if twin else 5.35), z + (2.05 if twin else 1.80), 0.30, 1, 1, wide=0.12 if twin else 0.10)
            if twin:
                h.window(r, A(2.05, rear_w), sill, 1.30, 1.40, leaves=2, rows=4, bars=2, blind=(0.0, 0.26, 0.6)[n % 3], curtain="none" if level else None)
            else:
                h.window(r, A(0, 8.72), sill, 0.90, 1.40, leaves=2, rows=4, trim="band", blind=(0.0, 0.26, 0.6)[n % 3], curtain="none" if level else None)
            if level == 0:
                if not twin:
                    h.window(r, A(3.10, rear_w), 1.18, 0.90, 1.40, leaves=2, rows=4, blind=(0.5, 0.1)[k])
                h.window(r, A(4.90, rear_c), 1.60, 0.50, 0.90, leaves=1, rows=2, bars=2, blind=False, curtain="none")
                h.door(r, A(7.55, rear_c), G, 0.94, 2.26, leaves=1, rows=4, bars=2, kick=0.45, ajar=[(0, 0)])
                h.window(r, A(6.10, rear_c), 1.18, 1.20, 1.40, leaves=2, rows=4, blind=(0.0, 0.2)[k], curtain="none")
            else:
                h.window(r, A(6.95, rear_c), 4.60, 1.70, 1.40, leaves=3, rows=4, blind=(0.3, 0.0)[k], ajar=[((0, 0), (1, 65))[k]])
                if twin:
                    h.window(r, A(4.95, rear_c), 5.00, 0.50, 0.90, leaves=1, rows=2, bars=2, blind=False, curtain="none")
                    continue
                h.door(r, A(4.95, rear_c), F, 0.90, 2.30, leaves=1, rows=4, bars=2, kick=0.45, light=2)
                h.door(r, A(3.45, rear_w), F, 0.90, 2.30, leaves=1, rows=4, bars=2, kick=0.45, ajar=[((0, 70), (0, 0))[k]])
        # Balcony over the wing, with its rounded end round the flank
        if round_:
            cc = (round_, front + round_)
            out = [(3.80, front - DEEP)] + curve(cc, round_ + DEEP, 270, 180, 24) + [(-DEEP, HEAD)]
            slab = Polygon(out + [(0.2, HEAD), (3.80, front + 1.0)])
        else:
            out = [(3.80, -0.03)] + curve((0.0, front + 0.27), 1.30, 270, 90, 20)
            slab = Polygon(out + [(3.80, front + 1.6)])
        slab = side.shape(slab).difference(whole)
        if twin:
            # The roof slab follows the balcony and shades it
            shade = side.shape(Polygon([(3.80, front - DEEP + 0.16)] + curve(cc, round_ + DEEP - 0.16, 270, 180, 24) + [(0.16 - DEEP, HEAD + 0.30), (0.2, HEAD + 0.30), (3.80, front + 1.0)])).difference(whole)
            h.floors.slab(shade, 6.98, 7.20, "wall")
            h.trim.slab(shade.buffer(0.02).difference(whole), 7.2001, 7.24, "coping")
        h.floors.slab(slab, F - 0.36, F - 0.075, "wall")
        h.floors.slab(slab.buffer(0.025).difference(whole), F - 0.0749, F - 0.012, "tile_red", side="chip")
        mid = cc if round_ else (0.0, front + 0.27)
        pull = lambda x, y: (x, y + 0.07) if x >= mid[0] and y < mid[1] else (mid[0] + (x - mid[0]) * 0.955, mid[1] + (y - mid[1]) * 0.955)
        if twin:
            # One straight flight climbs the side of the house from the back
            n, tread = 20, 0.283
            foot = HEAD + (n - 1) * tread
            side.stair(-0.622, foot, -90, 1.24, n - 1, 0.0, F / n, tread, side="wall", soffit=0.20)
            side.rail([(*pull(x, y), F) for x, y in out[:-1]] + [(-1.20, HEAD, F), (-1.20, foot, 0.12)], high=0.90, bars=2, low=0.46, every=1.5)
        else:
            side.rail([(*pull(x, y), F) for x, y in out], high=0.80, bars=4, low=0.16, every=1.2)
            gallery = box(4.0, rear_c, 5.60, rear_w + 1.10).union(box(3.05, rear_w, 5.60, rear_w + 1.10))
            side.bank(gallery.difference(area(P)) if k == 0 else gallery.difference(side.shape(whole)), F - 0.012, body="wall", foot=F - 0.32)
            climb(h, side, (0, rear_w), 0, rear_w - 2.0, 5.55, 3.05)
            side.rail([(5.54, rear_w + 1.06, F), (5.54, rear_c + 0.05, F)], high=0.86, bars=4, low=0.22)
        # Entrance step and kitchen step
        side.bank(box(2.55, front - 0.42, 3.79, front), G / 2 + 0.01, body="chip")
        side.bank(box(6.95, rear_c, 8.15, rear_c + 0.42), G / 2 + 0.01, body="chip")
        h.lamp(P, A(2.45, front), 2.52)
        h.downpipe(*side.map(4.23, rear_w - 0.35), TOP, side.way(1, 0))
        h.chimney(*side.map(5.1, rear_c - 1.0), TOP - 0.28, 0.60, 0.42, 0.95)
        rooms_1(h, side, whole, front, rear_c, rear_w, k, (3.74, 5.05, 6.55) if twin else (4.45, 4.45, 6.15))
    r.build(plinth=0.26, out=0.02)
    for z in (1.18, 4.60):
        if twin:
            h.roll(P, r.at(8.5, 0), z, 4.09, 1.36)
        else:
            a, b = r.at(4.98, 0), r.at(12.02, 0)
            h.surround(P, rect((a + b) / 2, z, b - a, 1.40), 0.15, 0.12)
    h.inner.wall(Path.poly([(c + 0.2, 0.3), (c + 0.2, rear_c - 0.3)]), 0.40, 0.0, OVER, face="inside_a", back="inside_c")
    floors(h, whole)
    if twin:
        high = box(3.80, -1, 13.20, rear_c).intersection(whole)
        h.walls.wall(Path.poly([(4.22, rear_c), (3.80, rear_c), (3.80, front + 0.01)]), 0.30, 7.36, HIGH, face="wall")
        h.walls.wall(Path.poly([(13.20, front + 0.01), (13.20, rear_c), (12.78, rear_c)]), 0.30, 7.36, HIGH, face="wall")
        h.cap(high, HIGH - 0.05)
        h.cap(whole.difference(high), TOP - 0.05, over=high)
    else:
        h.cap(whole, TOP - 0.05)
    return whole


def rooms_1(h, side, whole, front, rear_c, rear_w, k, depth=(4.45, 4.45, 6.15)):
    """Partitions, floors and a little furniture near the windows, for one half of types 1 to 1.3."""
    q, (y0, y1, y2) = whole.buffer(-0.40, join_style=2), depth
    door = lambda s, turn=0, wide=0.86, high=2.30: (s, wide, high, turn)
    for level, (z, top) in enumerate(((G, UNDER), (F, OVER))):
        a, b = (("inside_a", "inside_b"), ("inside_d", "inside_c"), ("inside_c", "inside_a"), ("inside_b", "inside_a"))[level * 2 + k]
        room = lambda xa, ya, xb, yb, mat, **o: side.room(q.intersection(box(xa, ya, xb, yb)), z, top, mat, **o)
        mid = (rear_c + 0.0) / 2 + 0.05
        side.inside((4.23, 0.38), (4.23, rear_c - 0.40), z, top, 0.40, [door(1.90, 65), door(mid + 0.55 if y1 == y0 else 4.02)], face=a, back="inside")
        side.inside((4.21, mid - 0.2), (8.32, mid - 0.2), z, top, 0.10, [door(0.70, -40)], face=a, back=b)
        side.inside((0.38, y0), (3.85, y0), z, top, 0.10, [door(2.90)], face=b, back="inside")
        if y1 > y0:
            side.inside((0.38, y1), (3.85, y1), z, top, 0.10, [door(2.90)], face="inside")
            room(0.3, y0 + 0.1, 3.83, y1, "tile")
        side.inside((0.38, y2), (3.85, y2), z, top, 0.10, [door(2.90)], face="inside", back=a)
        side.inside((2.35, y1 + 0.08), (2.35, y2 + 0.02), z, top, 0.10, [door(0.80)], face="inside")
        room(0.3, front, 3.83, y0, "tile_red")
        room(0.3, y1 + 0.1, 2.25, y2, "tile_grey", lamp=False)
        room(2.35, y1 + 0.1, 3.83, y2, "tile", lamp=False)
        room(0.3, y2 + 0.1, 3.83, rear_w, "tile_grey")
        room(4.23, 0.3, 8.3, mid - 0.2, "tile_red")
        room(4.23, mid - 0.1, 8.3, rear_c, "tile")
        side.place("bed", 8.24, 2.5, z, 90, 1.60)
        side.place("cupboard", 5.9, mid - 0.22, z, 180, 1.2)
        h.table(*side.map(6.3, rear_c - 1.9), z, 1.3, 0.85, spread="sheet")
        for x, y, w in ((5.95, -2.55, 0), (6.7, -2.55, 0), (5.95, -1.25, 180), (6.7, -1.25, 180)):
            side.place("chair", x, rear_c + y, z, w)
        if level:
            side.place("kitchen", 1.5, y2 + 0.12, z, 0, 1.8)
        else:
            side.place("bed", 0.45, 7.4, z, -90)
        dy = y0 - 4.45
        h.table(*side.map(1.95, 3.65 + dy), z, 0.95, 0.7, mat="walnut")
        side.place("chair", 1.95, 3.0 + dy, z, 0, "walnut", "walnut")
        side.place("chair", 2.75, 3.65 + dy, z, 90, "walnut", "walnut")


def type_12(h, seed=3):
    """Type 1.2: flush wings with corner windows, and a recessed centre under a balcony and a canopy."""
    c, rear, face = 8.5, 8.70, 0.57
    P = mirrored([(c, rear), (0, rear), (0, 0), (4.30, 0), (4.30, face), (c, face)], c)
    whole = area(P)
    r = h.run(P, 0.40, -0.6, TOP)
    for k, side in enumerate((Side(h), Side(h, lambda x, y: (2 * c - x, y)))):
        A = lambda x, y: r.at(*side.map(x, y))
        for level, (z, sill) in enumerate(((G, 1.08), (F, 4.68))):
            n = seed + 2 * level + 3 * k
            h.corner(r, A(0, 0), 1.45, 1.45, sill, 1.46, 2, 2, rows=4, trim="box", blind=(0.18, 0.0, 0.45, 0.3)[n % 4], ajar=[((0, 0), (3, 62), (1, 50), (0, 0))[n % 4]])
            if level == 0:
                h.door(r, A(5.03, face), G, 0.90, 2.26, leaves=1, rows=4, bars=2, kick=0.45, blind=(0.12, 0.2)[k], ajar=[((0, 0), (0, 70))[k]])
                h.window(r, A(7.36, face), 1.18, 1.58, 1.36, leaves=2, rows=4, bars=2, trim="sill", blind=(0.1, 0.36)[k])
            else:
                h.door(r, A(6.945, face), F, 0.78, 2.30, leaves=1, rows=4, bars=2, kick=0.42, blind=(0.0, 0.25)[k], ajar=[((0, 76), (0, 0))[k]], curtain="none")
                h.window(r, A(7.74, face), 4.68, 0.80, 1.42, leaves=2, rows=4, trim=None, blind=(0.0, 0.25)[k], curtain="none")
            h.oculus(r, A(0, 5.0), z + 1.80, 0.30, 1, 1, wide=0.10)
            h.window(r, A(7.27, rear), sill + 0.10, 1.55, 1.40, leaves=2, rows=4, bars=2, blind=(0.0, 0.5, 0.15, 0.3)[n % 4], ajar=[((0, 0), (0, 0), (1, 70), (0, 0))[n % 4]])
            h.door(r, A(3.05 if level == 0 else 3.55, rear), z, 0.86, 2.28, leaves=1, rows=4, bars=2, kick=0.45, ajar=[((0, 60), (0, 0))[(k + level) % 2]])
            if level:
                h.door(r, A(4.95, rear), F, 0.88, 2.28, leaves=1, rows=4, bars=2, kick=0.45)
        h.window(r, A(1.45, rear), 1.35, 0.80, 1.15, leaves=2, rows=3, blind=(0.0, 0.2)[k], curtain="none")
        side.bank(box(3.0, rear, 5.65, rear + 1.10), F - 0.012, body="wall", foot=F - 0.32)
        climb(h, side, (0, rear), 0, rear - 2.6, 5.60, 3.02)
        side.rail([(5.60, rear + 1.06, F), (5.60, rear + 0.05, F)], high=0.86, bars=4, low=0.22)
        side.bank(box(4.42, -0.02, 5.70, face), G / 2 + 0.01, body="chip")
        side.bank(box(2.35, rear, 3.75, rear + 0.45), G / 2 + 0.01, body="chip")
        h.lamp(P, A(5.85, face), 2.52)
        h.downpipe(*side.map(6.05, rear), TOP, (0, 1))
        h.chimney(*side.map(3.6, rear - 1.0), TOP - 0.28, 0.60, 0.42, 0.95)
        rooms_1(h, side, whole, 0, rear, rear, k)
        for x, rr in ((4.62, 0.13), (8.2, 0.12)):
            h.pot(*side.map(x, -0.28), F - 0.012, rr)
    r.build(plinth=0.90, out=0.02)
    # Balcony and canopy between the wings
    for z0, z1, top in ((F - 0.30, F - 0.012, "tile_red"), (6.33, 6.60, "coping")):
        plate = box(4.02, -0.53, 12.98, face + 0.01).difference(whole)
        h.floors.slab(plate, z0, z1 - 0.06, "wall")
        h.floors.slab(plate.buffer(0.025, join_style=2).difference(whole), z1 - 0.0599, z1, top, side="chip" if top != "coping" else "coping")
    h.rail([(4.32, -0.04, F), (4.32, -0.46, F), (12.68, -0.46, F), (12.68, -0.04, F)], high=0.85, bars=4, low=0.18, every=1.4)
    h.trim.block(P, r.at(c, face) - 0.05, r.at(c, face) + 0.05, F, 6.33, 0.50, 0.0, "wall")
    h.chair(9.6, 0.12, F, 200, "joinery", "joinery")
    h.inner.wall(Path.poly([(c + 0.2, 0.8), (c + 0.2, rear - 0.3)]), 0.40, 0.0, OVER, face="inside_a", back="inside_c")
    floors(h, whole)
    h.cap(whole, TOP - 0.05)
    return whole


BAY = (3.45, 3.40)


def type_3(h, seed=0):
    """Type 3: a straight centre between two rounded living rooms, each wrapped by a balcony."""
    c = 10.40
    P = mirrored([(c, 7.40), (8.05, 7.40), (8.05, 8.90), (0, 8.90), (0, 5.15), (1.35, 5.15), ("arc", BAY, 2.10, 180, 270), (5.70, 1.30), (5.70, 0), (c, 0)], c)
    whole = area(P)
    notch = sorted((at(P, 6.15, 8.90), at(P, 14.65, 8.90)))
    r = h.run(P, 0.40, -0.6, [(0, notch[0], 7.14), (notch[0], notch[1], TOP), (notch[1], P.length, 7.14)])
    for k, side in enumerate((Side(h), Side(h, lambda x, y: (2 * c - x, y)))):
        A = lambda x, y: r.at(*side.map(x, y))
        turn = lambda a, rr=2.10: (BAY[0] + rr * cos(radians(a)), BAY[1] + rr * sin(radians(a)))
        for level, (z, sill) in enumerate(((G, 1.25), (F, 4.72))):
            n = seed + 2 * level + 3 * k
            a, b = A(*turn(181)), A(4.02, 1.30)
            h.window(r, (a + b) / 2, sill, abs(b - a), 1.36, leaves=5, rows=3, bars=2, trim="box", blind=(0.0, 0.14, 0.3, 0.0)[n % 4], ajar=[((1, 58), (0, 0), (3, 62), (0, 0))[n % 4]])
            h.door(r, A(5.05, 1.30), z, 0.96, 2.34, leaves=1, rows=4, bars=2, kick=0.42, blind=(0.0, 0.2, 0.0, 0.4)[n % 4], ajar=[((0, 74), (0, 0), (0, 0), (0, 40))[n % 4]])
            h.window(r, A(8.42, 0), sill, 2.45, 1.36, leaves=3, rows=3, bars=2, trim="box", blind=(0.4, 0.0, 0.16, 0.26)[n % 4], ajar=[((0, 0), (1, 66), (0, 0), (2, 55))[n % 4]])
            # Back windows between string courses
            h.window(r, A(2.88, 8.90), sill, 0.84, 1.36, leaves=2, rows=4, trim=None, blind=(0.2, 0.0, 0.6, 0.1)[n % 4])
            if level == 0:
                h.door(r, A(5.18, 8.90), G, 0.95, 2.31, leaves=1, rows=5, bars=2, kick=0.40)
            else:
                h.window(r, A(5.18, 8.90), sill, 0.95, 1.36, leaves=2, rows=4, trim=None, blind=(0.0, 0.3)[k], curtain="none", ajar=[((0, 72), (0, 0))[k]])
            h.oculus(r, A(6.76, 8.90), z + 1.80, 0.30, 2, 2, wide=0.12)
            h.window(r, A(8.81, 7.40), sill, 0.90, 1.36, leaves=2, rows=4, trim=None, blind=(0.0, 0.25, 0.0, 0.5)[n % 4])
            for lo, hi in ((sill - 0.09, sill - 0.0015), (sill + 1.3615, sill + 1.45)):
                for x0, x1, y in ((2.30, 5.76, 8.90), (8.07, c, 7.40)):
                    s0, s1 = sorted((A(x0, y), A(x1, y)))
                    if s1 - s0 < 6:
                        if level == 0 and y == 8.90 and lo < sill:
                            s0, s1 = sorted((A(2.30, y), A(4.70, y)))
                        h.trim.block(P, s0, s1, lo, hi, 0.07, -0.02, "band")
        h.door(r, A(1.35, 4.42), F, 0.86, 2.30, leaves=1, rows=4, bars=2, kick=0.45)
        # Terrace and balcony round the bay
        ring = [(0.05, 5.15)] + curve(BAY, 3.40, 180, 270, 28) + [(5.70, 0.0)]
        plate = side.shape(Polygon(ring + [(5.70, 1.30), (3.45, 1.30)] + curve(BAY, 2.10, 270, 180, 28) + [(1.35, 5.15)]).buffer(0)).difference(whole)
        h.floors.slab(plate, -0.3, G - 0.075, "plinth")
        h.floors.slab(plate.buffer(0.025).difference(whole), G - 0.0749, G - 0.012, "tile_red", side="chip")
        h.floors.slab(plate, F - 0.30, F - 0.075, "wall")
        h.floors.slab(plate.buffer(0.025).difference(whole), F - 0.0749, F - 0.012, "tile_red", side="chip")
        arc = [(0.11, 5.10)] + curve(BAY, 3.33, 180, 270, 26)
        side.rail([(x, y, F) for x, y in arc + [(5.66, 0.07)]], high=0.84, bars=4, low=0.18, every=1.25)
        side.rail([(x, y, G) for x, y in arc + [(4.25, 0.07)]], high=0.80, bars=3, low=0.24, every=1.25)
        side.bank(box(4.42, -0.36, 5.66, 0.0), G / 2 + 0.01, body="chip")
        # Dog-leg stair at the end of the block
        w, rise = 1.02, 0.19
        h.stair(*side.map(-1.60, 6.22), side.heading(90), w, 7, 0.0, rise, 0.255, solid=True)
        z = rise * 7
        side.bank(box(-2.13, 8.005, 0.0, 8.90), z, body="wall")
        n = 12
        h.stair(*side.map(-0.545, 8.005), side.heading(-90), w, n, z, (F - z) / (n + 1), 0.232)
        side.bank(Polygon([(-1.08, 5.21), (0.0, 5.21), (0.0, 5.15), (1.35, 5.15), (1.35, 3.95), (-1.08, 3.95)]).difference(Polygon(ring + [(6, 6)]).buffer(0.03)), F - 0.012, body="wall", foot=F - 0.30)
        side.h.walls.slab(side.box(-1.06, 3.98, -0.76, 4.28), -0.3, F - 0.30, "wall")
        side.rail([(-2.07, 6.25, 0.12), (-2.07, 8.02, z), (-2.07, 8.84, z), (-0.02, 8.84, z)], high=0.84, bars=4, low=0.22)
        side.rail([(-0.99, 8.07, z), (-1.02, 7.90, z + 0.06), (-1.02, 5.21, F), (-1.02, 4.01, F), (0.05, 4.01, F)], high=0.84, bars=4, low=0.22)
        side.curl([(-2.07, 6.40), (-2.07, 6.08)], 0.30, 0.16, 0.12, way=1, r=0.11)
        side.bank(box(4.45, 8.90, 5.90, 9.32), G / 2 + 0.01, body="chip")
        h.lamp(P, A(4.42, 1.30), 2.75)
        h.downpipe(*side.map(8.05, 8.45), TOP, side.way(1, 0))
        h.chimney(*side.map(4.7, 7.6), TOP - 0.28, 0.60, 0.42, 0.95)
        h.pot(*side.map(1.05, 1.55), G - 0.012, 0.15)
        h.pot(*side.map(2.2, 0.62), F - 0.012, 0.13)
        rooms_3(h, side, whole, k)
    r.build(plinth=G, out=0.02)
    h.inner.wall(Path.poly([(c + 0.2, 0.3), (c + 0.2, 7.1)]), 0.40, 0.0, OVER, face="inside_c", back="inside_a")
    floors(h, whole)
    rim(h, P, notch)
    return whole


def rim(h, P, notch):
    """A thin coping that steps down over the middle of the back wall."""
    for a, b, z in ((0, notch[0], 7.14), (notch[0], notch[1], TOP), (notch[1], P.length, 7.14)):
        h.trim.block(P, a, b, z, z + 0.05, 0.045, -0.40, "coping")


def rooms_3(h, side, whole, k):
    q = whole.buffer(-0.40, join_style=2)
    door = lambda s, turn=0, wide=0.86, high=2.30: (s, wide, high, turn)
    for level, (z, top) in enumerate(((G, UNDER), (F, OVER))):
        a, b = (("inside_b", "inside_a"), ("inside_a", "inside_c"), ("inside_a", "inside_d"), ("inside_c", "inside_a"))[level * 2 + k]
        side.inside((6.13, 0.38), (6.13, 8.52), z, top, 0.40, [door(3.10, 70), door(4.25)], face=b, back=a)
        side.inside((6.11, 3.90), (10.22, 3.90), z, top, 0.10, [door(0.65)], face=b, back=b)
        side.inside((1.33, 5.08), (5.72, 5.08), z, top, 0.40, [door(1.20, -50), door(3.70)], face=a, back="inside")
        side.inside((3.50, 5.46), (3.50, 8.52), z, top, 0.10, face="inside", back=b)
        side.inside((7.45, 3.98), (7.45, 8.52), z, top, 0.10, [door(0.55), door(2.30)], face=a, back="inside")
        room = lambda x0, y0, x1, y1, mat, **o: side.room(q.intersection(box(x0, y0, x1, y1)), z, top, mat, **o)
        room(1.2, 1.2, 5.70, 5.08, "tile_red", lamp=False)
        room(0.2, 5.48, 3.40, 8.6, "tile_grey")
        room(3.50, 5.48, 5.70, 8.6, "tile_grey")
        room(6.13, 0.2, 10.2, 3.90, "tile_red")
        room(6.13, 4.0, 7.35, 8.6, "tile", lamp=False)
        room(7.45, 4.0, 10.2, 8.6, "tile")
        side.place("bed", 10.14, 2.2, z, 90, 1.60)
        side.place("bed", 0.46, 7.6, z, -90)
        side.place("bed", 10.14, 5.4, z, 90)
        side.place("kitchen", 4.6, 5.50, z, 0, 1.8)
        side.place("cupboard", 8.0, 3.88, z, 180, 1.2)
        h.table(*side.map(3.6, 3.35), z, 1.15, 1.15, round_=True, spread=None)
        if level and k:                                 # the flat whose master has left his cap on this table (wardrobe.py)
            lettera.letter(h.group, *side.map(3.43, 3.595), z + 0.7602, 145)
        for w in (35, 125, 215, 305):
            side.place("chair", 3.6 + 0.9 * cos(radians(w)), 3.35 + 0.9 * sin(radians(w)), z, w + 90)
        side.place("sideboard", 5.66, 3.9, z, 90, 1.3)
        side.place("radio", 5.45, 3.75, z + 0.95, 90)
        h.rugs(*side.map(3.6, 3.35), z, 2.0, 2.0)
        h.pendant(*side.map(3.6, 3.35), top, 1.15)


# Sites --------------------------------------------------------------------------

def plot(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


FOOT = {
    "1.2": lambda: unary_union([box(0, 0, 17, 9.8), box(-1.15, 6.0, 18.15, 9.8)]),
    "1.3": lambda: unary_union([box(3.8, 0, 13.2, 8.1), box(0, 1, 17, 10.8), box(-1.15, 7.6, 18.15, 10.8)]),
    "1": lambda: unary_union([box(3.8, 0, 13.2, 8.1), box(1.4, 1.8, 15.6, 10.6), box(0, 3.2, 17, 9.7), box(-1.28, 3.6, 18.28, 10.75)]),
    "3": lambda: unary_union([box(3.45, 0, 17.35, 8.9), Point(3.45, 3.4).buffer(3.4), Point(17.35, 3.4).buffer(3.4), box(0, 3.4, 20.8, 8.9), box(-2.15, 6.2, 22.95, 8.9)]),
}
# Outlines and walls to the street follow INCIS sheet 29. The depth of each garden and the back walls are inferred.
P1 = lambda x: box(x - 0.75, -5.0, x + 0.75, 1.0)
LAND = {
    "palazzina-05": dict(kind="1.2", plot=plot(-3.6, 19.65, -5, 17), gates=[5.05, 11.95]),
    "palazzina-06": dict(kind="3", plot=plot(-3.75, 24.15, -5, 17), gates=[5.05, 15.75]),
    "palazzina-07": dict(kind="1", plot=plot(-2.4, 20.9, -5, 17), gates=[3.2, 13.8]),
    "palazzina-08": dict(kind="3", plot=plot(-4.5, 25.3, -5, 17), gates=[5.05, 15.75]),
    "palazzina-09": dict(kind="1", plot=plot(-3.9, 20.9, -5, 17), gates=[3.2, 13.8]),
    "palazzina-10": dict(kind="1.3", plot=plot(-3.9, 20.9, -5, 17), gates=[3.2, 13.8]),
}
for g in LAND.values():
    (x0, y0), (x1, _), (_, y1), _ = g["plot"]
    g.update(foot=FOOT[g["kind"]], fence=[(x0, y0), (x1, y0)], paths=[box(x - 0.70, y0, x + 0.70, 1.2) for x in g["gates"]],
             gates=[(x, y0, 1.15) for x in g["gates"]], walls=[], backs=[[(x1, y0 + 0.2), (x1, y1), (x0, y1), (x0, y0 + 0.2)]],
             planted=[box(x0, y0, x1, 3.0)], strips=[box(x0, 15.0, x1, 17.0), box(x0, 11.5, x0 + 2.0, 15.0)])
villas.LAND.update(LAND)
place = lambda number, key: dict(site=number, **canon.place(key), plot=LAND[key]["plot"], walled=True,
                                 street=[(LAND[key]["plot"][0][0], -12.0), (LAND[key]["plot"][1][0], -12.0), (LAND[key]["plot"][1][0], -5.0), (LAND[key]["plot"][0][0], -5.0)])
SITES = {
    "palazzina-05": place("05", "palazzina-05"),
    "palazzina-06": place("06", "palazzina-06"),
    "palazzina-07": place("07", "palazzina-07"),
    "palazzina-08": place("08", "palazzina-08"),
    "palazzina-09": place("09", "palazzina-09"),
    "palazzina-10": place("10", "palazzina-10"),
}

# Fence and planting geometry follow the same absolute levels as the
# earth in town.py. On sheet 29 the pavement and the beds have separate
# spot marks, sometimes nearly a metre apart.
SPOTS = canon.layer("land")["flat_gardens"]


def fall(key, x, y):
    """Height of the soil relative to the entrance datum. The interpolation
    is inferred, exact at each garden spot and bounded by those on its plot."""
    total = weight = 0.0
    for a, b, z in SPOTS[key]:
        w = 1 / ((x - a)**2 + (y - b)**2 + 1e-10)
        total += z * w
        weight += w
    return total / weight - SITES[key]["level"]


def garden(h, key):
    """The street supports the front fence, the lower soil the returns.
    Each gate has a paved approach to the level footing of the house."""
    g, yard = LAND[key], h.yard
    plot, foot = Polygon(g["plot"]), g["foot"]()
    x0, y0, x1, _ = plot.bounds
    base = SITES[key]["level"]
    bottom = min(z for _, _, z in SPOTS[key]) - base - 0.25
    # Use the street at the two ends of the fence, with a straight fall
    # between. The heights of the wall and the depth of fill are inferred.
    a, b = (canon.pavement(e, n) - base for e, n in canon.on_grid(key, g["fence"]))

    def street(x):
        return a + (b - a) * (x - x0) / (x1 - x0)

    def lift(body, start, height):
        body.v[start:] = [(x, y, z + height(x, y)) for x, y, z in body.v[start:]]

    n, bars = len(yard.v), len(h.iron.v)
    h.fence(g["fence"], [(x - x0, w) for x, _, w in g["gates"]], foot=bottom)
    lift(yard, n, lambda x, y: street(x))
    lift(h.iron, bars, lambda x, y: street(x))
    for run in g["backs"]:
        n = len(yard.v)
        h.fence(run, comb=False, base=1.05, high=0.98, post=0.24, foot=-0.35)
        lift(yard, n, lambda x, y: fall(key, x, y))

    # A deep slab carries the existing zero of the stairs and the apron.
    # Its fill used to be supplied by a level garden across the whole site.
    apron = foot.buffer(0.95).intersection(plot)
    yard.slab(apron.difference(foot.buffer(-0.02)), bottom, 0.045, "pave", side="plinth")
    yard.slab(foot.buffer(-0.01), bottom + 0.02, -0.04, "plinth")
    for p in g["paths"]:
        n = len(yard.v)
        yard.slab(p.intersection(plot).difference(foot.buffer(0.94)), bottom, 0.03, "path", side="plinth")
        lift(yard, n, lambda x, y: street(x) * max(0, (-0.95 - y) / (-0.95 - y0)))
    n = len(yard.v)
    h.beds([q.segmentize(1.0) for q in villas.beds_of(key)])
    lift(yard, n, lambda x, y: fall(key, x, y))


GREEN, IVORY, TIMBER, WHITE = "7f9a8d", "ddd6c3", "7d654d", "f0ebde"      # the green and the brown as seen on the block in the photograph
PLAN = {
    "palazzina-05": (lambda h: type_12(h), "Palazzina type 1.2", 21, dict(joinery=GREEN, blind=TIMBER, band=WHITE)),
    "palazzina-06": (lambda h: type_3(h, 0), "Palazzina type 3", 22, dict(joinery=GREEN, blind="8d7152", band=WHITE, wall="efe8da")),
    "palazzina-07": (lambda h: type_1(h, front=1.8, rear_c=7.8, round_=1.8, seed=1, twin=True), "Palazzina type 1.1", 23, dict(joinery=GREEN, blind=TIMBER, band=WHITE, wall="ece4d3")),
    "palazzina-08": (lambda h: type_3(h, 1), "Palazzina type 3.1", 24, dict(joinery=IVORY, blind=TIMBER, band=WHITE)),
    "palazzina-09": (lambda h: type_1(h, front=1.8, rear_c=7.8, round_=1.8, seed=2, twin=True), "Palazzina type 1", 25, dict(joinery=GREEN, blind="8d7152", band=WHITE)),
    "palazzina-10": (lambda h: type_1(h, seed=0), "Palazzina type 1.3", 26, dict(joinery=GREEN, blind=TIMBER, band=WHITE, wall="efe8da")),
}
GARDENS = {key: villas.garden_shapes(key) for key in LAND}
PM = dict(day="1939-03-21", hour=15.5, sky="clear", stops=-0.6)       # 05, 06 and 07 face west by north
EVE = dict(day="1939-05-21", hour=17.6, sky="clear", stops=-0.7)      # 08 faces west by south
AM = dict(day="1939-03-21", hour=8.25, sky="clear", stops=-0.7)       # 09 faces east by north
DAWN = dict(day="1939-05-21", hour=6.7, sky="clear", stops=-0.7)      # 10 faces east by south, as do the backs of 05 to 07
VIEWS = {
    "12-front": dict(site="palazzina-05", at=(21.5, -12.0, 1.6), to=(8.8, 1.0, 4.0), lens=30, **PM),
    "12-square": dict(site="palazzina-05", at=(8.5, -19.0, 1.7), to=(8.5, 0, 4.0), lens=30, **PM),
    "12-balcony": dict(site="palazzina-05", at=(14.6, -8.0, 1.6), to=(8.2, 0.2, 4.6), lens=50, **PM),
    "12-back": dict(site="palazzina-05", at=(20.0, 16.4, 1.6), to=(12.0, 8.0, 3.5), lens=26, **DAWN),
    "3-front": dict(site="palazzina-06", at=(26.0, -11.5, 1.6), to=(12.2, 1.5, 4.0), lens=28, **PM),
    "3-square": dict(site="palazzina-06", at=(10.4, -21.0, 1.7), to=(10.4, 0, 4.0), lens=28, **PM),
    "3-bay": dict(site="palazzina-06", at=(20.5, -8.2, 1.6), to=(17.3, 1.4, 4.2), lens=42, **PM),
    "3-stair": dict(site="palazzina-06", at=(26.5, -3.8, 1.6), to=(21.0, 5.6, 3.3), lens=32, **PM),
    "letter": dict(site="palazzina-06", at=(17.99, 3.64, 4.89), to=(17.27, 3.49, 4.60), lens=35, level=False, focus=(5.6, 0.62), day="1939-04-06", hour=15.5, sky="clear"),
    "3-living": dict(site="palazzina-06", at=(15.55, 4.72, 5.35), to=(18.7, 1.9, 4.95), lens=19, trim=3.0, **PM),
    "11-front": dict(site="palazzina-07", at=(21.0, -11.5, 1.6), to=(8.6, 1.5, 3.9), lens=30, **PM),
    "11-square": dict(site="palazzina-07", at=(8.5, -16.5, 1.65), to=(8.5, 0, 4.1), lens=27, **PM),
    "31-front": dict(site="palazzina-08", at=(-5.5, -11.5, 1.6), to=(8.5, 1.5, 4.0), lens=28, **EVE),
    "1-front": dict(site="palazzina-09", at=(21.0, -11.5, 1.6), to=(8.8, 1.5, 3.9), lens=30, **AM),
    "1-curve": dict(site="palazzina-09", at=(19.6, -7.4, 1.6), to=(15.4, 2.6, 4.2), lens=48, **AM),
    "1-side": dict(site="palazzina-09", at=(-14.0, 3.4, 1.65), to=(0.0, 5.2, 4.0), lens=32, **AM),
    "13-front": dict(site="palazzina-10", at=(-4.5, -12.0, 1.6), to=(8.0, 1.0, 3.9), lens=30, **DAWN),
    "13-square": dict(site="palazzina-10", at=(8.5, -19.0, 1.7), to=(8.5, 0, 4.0), lens=30, **DAWN),
    "13-ribbon": dict(site="palazzina-10", at=(3.6, -7.0, 1.6), to=(6.9, 0.0, 4.5), lens=50, **DAWN),
    "13-balcony": dict(site="palazzina-10", at=(-3.2, -6.7, 1.6), to=(1.0, 0.8, 4.0), lens=48, **DAWN),
}
# Every path stays on the street or the pavement, clear of the beds in GARDENS.
SHOTS = [
    dict(shot="palazzina-05-walk", site="palazzina-05", light=PM, keys=[(0, (22.0, -9.4, 1.6), (9.6, 1.0, 3.9), 28), (9, (14.6, -9.0, 1.6), (6.4, 0.6, 4.0), 28)]),
    dict(shot="palazzina-06-bay", site="palazzina-06", light=PM, keys=[(0, (26.5, -9.6, 1.6), (15.4, 1.0, 3.8), 28), (9, (19.0, -8.6, 1.6), (15.6, 1.2, 4.1), 28)]),
    dict(shot="palazzina-06-gate", site="palazzina-06", light=PM, keys=[(0, (15.8, -9.0, 1.6), (17.2, 1.4, 3.6), 30), (8, (15.75, -2.6, 1.6), (17.0, 1.4, 3.4), 30)]),
    dict(shot="palazzina-07-walk", site="palazzina-07", light=PM, keys=[(0, (21.0, -9.4, 1.6), (9.0, 1.4, 3.8), 28), (9, (13.6, -8.8, 1.6), (6.0, 1.0, 3.9), 28)]),
    dict(shot="palazzina-08-walk", site="palazzina-08", light=EVE, keys=[(0, (-6.0, -9.6, 1.6), (6.4, 1.4, 3.8), 28), (9, (2.0, -9.0, 1.6), (6.0, 1.3, 4.0), 28)]),
    dict(shot="palazzina-09-curve", site="palazzina-09", light=AM, keys=[(0, (21.6, -9.0, 1.6), (13.0, 1.6, 3.8), 30), (9, (15.0, -8.4, 1.6), (11.6, 0.8, 4.0), 30)]),
    dict(shot="palazzina-10-ribbon", site="palazzina-10", light=DAWN, keys=[(0, (-5.0, -9.4, 1.6), (6.6, 0.8, 3.8), 28), (9, (3.0, -8.8, 1.6), (8.2, 0.2, 4.1), 28)]),
]


def build(key="palazzina-10"):
    make, title, seed, colours = PLAN[key]
    h = Home(title, palette(**colours), seed)
    make(h)
    garden(h, key)
    return h.finish()


def ground(mats, M, Body, group, key):
    villas.check_ground(mats, M, Body, group, SITES[key])
