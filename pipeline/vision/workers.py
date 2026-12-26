"""The five blocks of workers' flats at the west end of the town, "case economiche", designed in 1938-39.

The site plan (thesis p. 42) names the types: 11 is type 1, 12 and 15 are type A, 13 and 14 are type 2.
Types 2 and A follow their own 1:100 sheets. Type 1 follows the sheet "Casa tipo 1", which the thesis prints among
the officers' housing on p. 46. Its heights, windows and parapets are those of the workers' sheets, and the sheet
of details (p. 43) covers "case tipo 1, 2 e A". Its plan is cut off at the front, so the front rooms and the steps
come from the elevation and section (inferred).
Each block has four flats. Outside stairs with solid guards lead to the two on the first floor. The detail sheet
gives windows of 1.00 by 1.60 m, sills 0.97 m above the floor, doors 1.30 m wide with a barred light above, panelled
at the entrances and glazed at the balconies, and balcony parapets 0.10 m thick.
Martinoli and Perotti 1999, p. 233, describe reddish render, few openings and masonry parapets in place of rails.
Their photograph shows the flank of a type 1 block, whitewashed by then, with an unpainted one behind it that is dark
under a pale cornice. It gives the two round windows of the flank and the guard of the stair: sunk panels between pale
posts, over a pale border. The sheets draw both plainer. The other types take the same guard (inferred).
The exact red, the pale trim, joinery and blind colours, furniture, fences, paths, beds and washing are inferred.
"""

from math import cos, radians, sin

from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import villas
from kit import Path, ledge, rect
from villas import Home, Side, area, mirrored, palette

SILL, WIDE, TALL = 0.97, 1.00, 1.60


def shell(h, P, whole, floors, eaves=8.95, out=0.34):
    """Floors, ceilings and the flat roof with its thin projecting slab."""
    ground, first = floors
    deck = whole.buffer(-0.2, join_style=2)
    h.floors.slab(deck, 0.05, ground - 0.031, "tile")
    h.floors.slab(deck, ground + 3.60, first - 0.031, "inside", under="inside")
    h.floors.slab(deck, first + 3.60, first + 3.72, "inside")
    top = eaves - 0.17
    h.trim.slab(whole.buffer(out, join_style=2), top, eaves - 0.05, "roof", side="band", under="band")
    rim = whole.buffer(out + 0.03, join_style=2)
    h.trim.slab(rim.difference(whole.buffer(out - 0.12, join_style=2)), eaves - 0.0499, eaves + 0.02, "coping")
    return top


def balcony_stair(h, side, foot, first, wall=1.50, end=7.53, wide=1.15):
    """The stair up the flank with its solid guard, running on into the parapet of the balcony over the entrance."""
    n = 24
    rise, tread = first / (n + 1), (foot - wall) / n
    side.stair(-wide / 2 + 0.03, foot, -90, wide - 0.14, n, 0.0, rise, tread, side="wall")
    slab = side.box(-wide + 0.05, 0.05, end, wall).difference(side.h.whole)
    h.floors.slab(slab, first - 0.17, first - 0.075, "wall")
    h.floors.slab(slab.buffer(-0.02), first - 0.0749, first - 0.012, "tile_red")
    side.parapet([(-wide, foot + 0.02, 0.10), (-wide, wall, first), (-wide, 0.0, first), (end - 0.004, 0.0, first)], high=0.80, below=0.27, t=0.10, mat="band", ribs=1.9)
    p = side.box(-wide - 0.05, foot + 0.02, -wide + 0.23, foot + 0.32)
    h.walls.slab(p, -0.3, 1.02, "band")
    h.trim.slab(p.buffer(0.035, join_style=2), 1.02, 1.08, "coping")
    # The guard closes the small gap between the stair and the corner of the house
    return n


def pane(h, r, s, z, seed, high=TALL, wide=WIDE, curtain=None, ajar=True):
    """The standard window: two sashes of four panes under a slatted blind, with a pale surround."""
    share = (0.16, 0.30, 0.0, 0.55, 0.12, 0.42, 0.18, 0.75, 0.0, 0.24)[seed % 10]
    turned = {2: [(0, 68)], 6: [(1, 52)], 8: [(0, 82), (1, 74)]}.get(seed % 10, ()) if ajar else ()
    h.window(r, s, z, wide, high, leaves=2, rows=4, trim="band", blind=share, ajar=turned, curtain=curtain)


def entrance(h, r, s, z, high=2.62, panels=5, ajar=()):
    h.door(r, s, z, 1.30, high, leaves=2, panels=panels, top=0.40 if panels == 5 else 0.46, light=4, trim="band", ajar=ajar)


def balcony_door(h, r, s, z, seed):
    h.door(r, s, z, 1.30, 2.62, leaves=2, rows=4, bars=1, kick=0.42, top=0.40, light=4, trim="band", blind=(0.0, 0.3, 0.12, 0.5)[seed % 4], ajar=[(0, 76)] if seed % 4 == 0 else ())


def type_1(h):
    """Workers' type 1: a centre that comes forward, and wings behind long solid balconies."""
    c, first = 12.03, 4.75
    P = mirrored([(c, 8.80), (7.93, 8.80), (7.93, 10.20), (2.98, 10.20), (2.98, 8.80), (0, 8.80), (0, 1.50), (7.53, 1.50), (7.53, 0), (c, 0)], c)
    whole = h.whole = area(P)
    r = h.run(P, 0.40, -0.6, 8.80)
    for k, side in enumerate((Side(h), Side(h, lambda x, y: (2 * c - x, y)))):
        A = lambda x, y: r.at(*side.map(x, y))
        for level, z in enumerate((0.90, first)):
            n = 3 * level + 5 * k
            pane(h, r, A(2.62, 1.5), z + SILL, n + 1)
            pane(h, r, A(9.90, 0), z + SILL, n + 6)
            pane(h, r, A(5.42, 10.20), z + SILL, n + 3)
            pane(h, r, A(9.90, 8.80), z + SILL, n + 8)
            pane(h, r, A(1.45, 8.80), z + 1.35, n, 1.10, 0.80, curtain="none")
            h.oculus(r, A(0, 5.36), (4.02, 6.72)[level], 0.30, 1, 1, wide=0.13)
        entrance(h, r, A(6.22, 1.5), 0.90, ajar=[((0, 0), (0, 64))[k]])
        balcony_door(h, r, A(6.22, 1.5), first, k + 3)
        balcony_stair(h, side, 8.80, first)
        # Entrance steps between a cheek wall and the side of the centre block
        side.bank(box(5.38, 1.16, 7.53, 1.5), 0.90, body="plinth")
        side.flight(6.46, 1.16, -90, 2.10, 4, 0.90, 0.28)
        h.walls.slab(side.box(5.10, 0.06, 5.38, 1.5), -0.3, 0.92, "band")
        h.trim.slab(side.box(5.07, 0.03, 5.41, 1.5), 0.92, 0.98, "coping")
        h.lamp(P, A(7.20, 1.5), 3.05)
        h.downpipe(*side.map(2.72, 8.80), 8.70, (0, 1))
        h.downpipe(*side.map(8.12, 8.80), 8.70, (0, 1))
        h.chimney(*side.map(1.1, 4.0), 8.88, 0.62, 0.42, 0.87)
        rooms(h, side, whole, (0.90, first), k, 7.53, c, 1.5, 8.80, 10.20, projecting=True)
    r.build(plinth=0.88, out=0.025)
    h.inner.wall(Path.poly([(c + 0.2, 0.3), (c + 0.2, 8.5)]), 0.40, 0.2, first + 3.6, face="inside_a", back="inside_c")
    shell(h, P, whole, (0.90, first))
    return whole


def type_2(h, seed=0):
    """Workers' type 2: the same front with wings that also run back beyond the centre."""
    c, first = 11.30, 4.75
    P = mirrored([(c, 8.20), (7.0, 8.20), (7.0, 10.10), (0, 10.10), (0, 1.50), (7.0, 1.50), (7.0, 0), (c, 0)], c)
    whole = h.whole = area(P)
    r = h.run(P, 0.40, -0.6, 8.80)
    for k, side in enumerate((Side(h), Side(h, lambda x, y: (2 * c - x, y)))):
        A = lambda x, y: r.at(*side.map(x, y))
        for level, z in enumerate((0.90, first)):
            n = seed + 3 * level + 5 * k
            pane(h, r, A(2.40, 1.5), z + SILL, n + 2)
            pane(h, r, A(9.30, 0), z + SILL, n + 7)
            pane(h, r, A(2.30, 10.10), z + SILL, n + 4)
            pane(h, r, A(5.10, 10.10), z + 1.35, n + 1, 1.10, 0.90, curtain="none")
            pane(h, r, A(9.33, 8.20), z + SILL, n + 9)
            h.window(r, A(7.0, 9.05), z + 1.45, 0.50, 0.95, leaves=1, rows=3, bars=2, trim="band", blind=False, curtain="none")
        entrance(h, r, A(5.85, 1.5), 0.90, ajar=[((0, 58), (0, 0))[(k + seed) % 2]])
        balcony_door(h, r, A(5.85, 1.5), first, k + seed)
        balcony_stair(h, side, 8.60, first, end=7.0)
        side.bank(box(5.02, 1.16, 7.0, 1.5), 0.90, body="plinth")
        side.flight(6.01, 1.16, -90, 1.94, 4, 0.90, 0.28)
        h.walls.slab(side.box(4.74, 0.06, 5.02, 1.5), -0.3, 0.92, "band")
        h.trim.slab(side.box(4.71, 0.03, 5.05, 1.5), 0.92, 0.98, "coping")
        h.lamp(P, A(6.72, 1.5), 3.05)
        h.downpipe(*side.map(7.0, 9.75), 8.70, side.way(1, 0))
        h.chimney(*side.map(8.0, 6.4), 8.88, 0.62, 0.42, 0.87)
        rooms(h, side, whole, (0.90, first), k, 7.0, c, 1.5, 8.20, 10.10, projecting=False)
    r.build(plinth=0.88, out=0.025)
    h.inner.wall(Path.poly([(c + 0.2, 0.3), (c + 0.2, 7.9)]), 0.40, 0.2, first + 3.6, face="inside_a", back="inside_c")
    shell(h, P, whole, (0.90, first))
    return whole


def rooms(h, side, whole, floors, k, cross, c, front, rear_c, rear_w, projecting):
    """Partitions, floors and plain furniture for one half of types 1 and 2."""
    q = whole.buffer(-0.40, join_style=2)
    door = lambda s, turn=0, wide=0.86, high=2.52: (s, wide, high, turn)
    for level, z in enumerate(floors):
        top = z + 3.60
        a, b = (("inside_a", "inside_b"), ("inside_c", "inside_a"), ("inside_b", "inside_d"), ("inside_a", "inside_c"))[level * 2 + k]
        side.inside((cross + 0.43, 0.38), (cross + 0.43, rear_c - 0.38), z, top, 0.40, [door(2.90, 70), door(5.10)], face=a, back="inside")
        side.inside((cross + 0.41, 4.35), (c - 0.18, 4.35), z, top, 0.10, face=a, back=b)
        side.inside((4.45, front + 0.38), (4.45, 4.72), z, top, 0.10, [door(1.70, 62)], face="inside", back=b)
        side.inside((0.38, 4.70), (cross + 0.02, 4.70), z, top, 0.10, [door(5.60)], face=b, back="inside")
        side.inside((0.38, 6.20), (cross + 0.02, 6.20), z, top, 0.10, [door(1.70), door(4.70)], face="inside", back=a)
        side.inside((3.45, 6.28), (3.45, (rear_c if projecting else rear_w) - 0.38), z, top, 0.10, face=a, back="inside")
        room = lambda x0, y0, x1, y1, mat, **o: side.room(q.intersection(box(x0, y0, x1, y1)), z, top, mat, **o)
        room(0.3, 1.8, 4.35, 4.70, "tile_red")
        room(4.45, 1.8, cross, 4.70, "tile", lamp=False)
        room(0.3, 4.80, cross, 6.20, "tile", lamp=False)
        room(0.3, 6.30, 3.35, 10.2, "tile_grey")
        room(3.45, 6.30, cross + 0.1, 10.2, "tile_red")
        room(cross + 0.43, 0.3, c - 0.2, 4.35, "tile_red")
        room(cross + 0.43, 4.45, c - 0.2, rear_c, "tile_red")
        # The kitchen is the living room of the flat
        side.place("kitchen", 1.45, 4.66, z, 180, 1.9)
        # The table stands clear of the range, so that its doors open. Nobody sits with their back to the fire.
        h.table(*side.map(3.02, 2.90), z, 1.25, 0.80, spread="check")
        for x, y, w in ((2.69, 2.23, 0), (3.35, 2.23, 0), (2.12, 2.90, -90), (3.38, 3.57, 180)):
            side.place("chair", x, y, z, w)
        h.dishes(*side.map(2.87, 2.87), z + 0.765)
        side.place("cupboard", 0.42, 2.75, z, -90, 1.05, 0.45, 1.90, "oak")
        h.rugs(*side.map(5.85, 3.4), z, 0.8, 1.6)
        side.place("bed", c - 0.24, 2.4, z, 90, 1.50, 2.0, "check" if k else "wool", "oak")
        side.place("cupboard", cross + 1.6, 4.33, z, 180, 1.2, 0.55, 1.95, "oak")
        side.place("bed", c - 0.24, 6.4, z, 90, 0.92, 1.95, "wool" if k else "check", "oak")
        side.place("chair", cross + 1.0, 7.0, z, -90)


def type_a(h, seed=0):
    """Workers' type A: a porch between piers at the front, and stairs with solid guards on the back wall."""
    c, g, first = 9.75, 1.05, 4.90
    P = mirrored([(c, 11.20), (0, 11.20), (0, 0), (4.45, 0), (4.45, 1.50), (c, 1.50)], c)
    whole = h.whole = area(P)
    r = h.run(P, 0.40, -0.6, 8.95)
    band = lambda s0, s1, z0, z1, d: h.trim.block(P, s0, s1, z0, z1, d, -0.01, "band")
    for k, side in enumerate((Side(h), Side(h, lambda x, y: (2 * c - x, y)))):
        A = lambda x, y: r.at(*side.map(x, y))
        for level, (z, high) in enumerate(((g, 2.00), (first, 1.60))):
            n = seed + 3 * level + 5 * k
            pane(h, r, A(7.66, 1.5), z + SILL, n + 1, high)
            pane(h, r, A(8.32, 11.20), z + SILL, n + 4, high)
            for j, y in enumerate((1.70, 4.80, 6.52, 9.60)):
                pane(h, r, A(0, y), z + SILL, n + 2 * j, high, curtain="none" if j in (1, 2) else None)
            if level:
                pane(h, r, A(5.34, 1.5), z + SILL, n + 7, high, curtain="none")
        entrance(h, r, A(5.36, 1.5), g, 2.97, panels=4, ajar=[((0, 0), (0, 70))[(k + seed) % 2]])
        entrance(h, r, A(4.90, 11.20), first, 2.62, panels=4, ajar=[((0, 60), (0, 0))[(k + seed) % 2]])
        # Pilasters, frieze and string course
        for x0, x1, y in ((0.0, 0.50, 0), (4.00, 4.45, 0), (0.0, 0.55, 11.2), (3.30, 3.75, 11.2), (6.45, 6.90, 11.2)):
            s0, s1 = sorted((A(max(x0, 0.001), y), A(x1, y)))
            band(s0, s1, g, 4.99, 0.05)
        band(*sorted((A(9.52, 11.2), A(9.7495, 11.2))), g, 4.99, 0.05)
        for y0, y1 in ((0.0, 0.53), (2.72, 3.20), (5.42, 5.88), (8.05, 8.52), (10.67, 11.199)):
            band(*sorted((A(0, max(y0, 0.001)), A(0, y1))), g, 4.99, 0.05)
        # Rear stair: flank flight, corner landing, long flight to the first-floor door
        w = 1.15
        side.stair(-w / 2 + 0.05, 8.30, 90, w - 0.12, 11, 0.0, 0.18, 2.90 / 11)
        z = 0.18 * 12
        h.walls.slab(side.box(-w + 0.02, 11.21, 0.0, 11.20 + w - 0.02), -0.3, z - 0.06, "wall")
        h.floors.slab(side.box(-w + 0.02, 11.201, 0.02, 11.18 + w), z - 0.0599, z, "chip")
        n = 14
        side.stair(0.02, 11.20 + w / 2 - 0.03, 0, w - 0.12, n, z, (first - z) / (n + 1), 3.98 / n)
        h.floors.slab(side.box(4.0, 11.201, 5.85, 11.20 + w - 0.05), first - 0.20, first - 0.075, "wall")
        h.floors.slab(side.box(4.0, 11.201, 5.85, 11.20 + w - 0.05), first - 0.0749, first - 0.012, "chip")
        y = 11.20 + w
        side.parapet([(5.90, 11.21, first), (5.90, y, first), (4.02, y, first), (0.02, y, z), (-w, y, z), (-w, 11.20, z), (-w, 8.32, 0.10)], high=0.95, below=0.30, t=0.10, mat="band", ribs=1.9)
        p = side.box(-w - 0.05, 8.02, -w + 0.23, 8.32)
        h.walls.slab(p, -0.3, 1.08, "band")
        h.trim.slab(p.buffer(0.035, join_style=2), 1.08, 1.14, "coping")
        # Front steps
        side.flight(5.35, 0.0, -90, 1.78, 5, g, 0.28)
        h.lamp(P, A(6.45, 1.5), 3.55)
        h.downpipe(*side.map(6.17, 11.20), 8.75, (0, 1))
        h.chimney(*side.map(3.2, 5.2), 8.95, 1.55, 0.55, 0.92)
        h.pot(*side.map(6.05, 0.75), g - 0.004, 0.16)
        rooms_a(h, side, whole, (g, first), k)
    # The porch: floor, piers, parapets and the terrace over it
    f = h.floors
    porch = box(4.45, 0.0, 15.05, 1.50)
    f.slab(porch, -0.3, g - 0.075, "plinth")
    f.slab(porch.buffer(0.02).difference(whole), g - 0.0749, g - 0.004, "tile", side="chip")
    front = Path.poly([(4.45, 0.0), (15.05, 0.0)])
    piers = [(6.25 - 4.45, 6.75 - 4.45), (8.55 - 4.45, 8.95 - 4.45)]
    piers += [(10.60 - b, 10.60 - a) for a, b in reversed(piers)]
    for a, b in piers:
        h.walls.block(front, a, b, g - 0.02, 4.99, 0.0, -0.40, "band")
    for a, b in zip(piers, piers[1:]):
        s0, s1 = a[1], b[0]
        h.walls.block(front, s0 - 0.005, s1 + 0.005, g - 0.02, 1.78, -0.14, -0.26, "band")
        h.trim.block(front, s0, s1, 1.78, 1.86, -0.08, -0.32, "coping")
        for z in (1.17, 1.47):
            h.trim.block(front, s0 + 0.06, s1 - 0.06, z, z + 0.22, -0.115, -0.145, "band")
    h.walls.block(front, 0, 10.60, 4.985, 5.66, 0.0, -0.30, "band")
    f.slab(box(4.45, 0.30, 15.05, 1.50), 4.62, 4.88, "roof", under="inside")
    r.build(plinth=g - 0.02, out=0.03)
    # Frieze and string course run round the whole block, over the porch as well
    line = mirrored([(c, 11.20), (0, 11.20), (0, 0), (c, 0)], c)
    h.trim.block(line, 0, line.length, 4.99, 5.65, 0.05, -0.01, "band")
    h.trim.profile(line, [(-0.02, 5.65), (0.09, 5.65), (0.17, 5.74), (0.17, 5.85), (-0.02, 5.89)], "coping")
    h.inner.wall(Path.poly([(c + 0.2, 1.8), (c + 0.2, 10.9)]), 0.40, 0.2, first + 3.6, face="inside_a", back="inside_c")
    shell(h, P, whole, (g, first), 9.10, 0.30)
    return whole


def rooms_a(h, side, whole, floors, k):
    q = whole.buffer(-0.40, join_style=2)
    door = lambda s, turn=0, wide=0.86, high=2.52: (s, wide, high, turn)
    for level, z in enumerate(floors):
        top = z + 3.60
        a, b = (("inside_b", "inside_a"), ("inside_a", "inside_c"), ("inside_c", "inside_a"), ("inside_d", "inside_b"))[level * 2 + k]
        side.inside((4.05, 1.88), (4.05, 10.82), z, top, 0.10, [door(1.30, 60), door(3.40), door(6.60)], face="inside", back=b)
        side.inside((6.20, 1.88), (6.20, 10.82), z, top, 0.10, [door(2.60, -66), door(6.60)], face=a, back="inside")
        side.inside((6.18, 6.20), (9.57, 6.20), z, top, 0.40, face=a, back=b)
        side.inside((0.38, 3.85), (3.97, 3.85), z, top, 0.10, face=b, back="inside")
        side.inside((0.38, 7.35), (3.97, 7.35), z, top, 0.10, face="inside", back=a)
        side.inside((0.38, 5.55), (3.97, 5.55), z, top, 0.10, face="inside")
        room = lambda x0, y0, x1, y1, mat, **o: side.room(q.intersection(box(x0, y0, x1, y1)), z, top, mat, **o)
        room(0.3, 0.3, 3.95, 3.85, "tile_red")
        room(0.3, 3.95, 3.95, 5.55, "tile_grey", lamp=False)
        room(0.3, 5.65, 3.95, 7.35, "tile_grey", lamp=False)
        room(0.3, 7.45, 3.95, 10.9, "tile_red")
        room(4.05, 1.8, 6.10, 10.9, "tile")
        room(6.20, 1.8, 9.6, 6.20, "tile_red")
        room(6.20, 6.60, 9.6, 10.9, "tile_red")
        side.place("kitchen", 1.4, 0.42, z, 0, 1.8)
        h.table(*side.map(2.5, 2.6), z, 1.2, 0.8, spread="check")
        for x, y, w in ((2.2, 1.95, 0), (2.85, 1.95, 0), (2.2, 3.25, 180), (2.85, 3.25, 180)):
            side.place("chair", x, y, z, w)
        side.place("bath", 0.45, 5.70, z, 0)
        side.place("bed", 9.50, 4.2, z, 90, 1.50, 2.0, "wool", "oak")
        side.place("bed", 9.50, 8.6, z, 90, 1.50, 2.0, "check", "oak")
        side.place("bed", 0.45, 9.2, z, -90, 0.92, 1.95, "wool", "oak")
        side.place("cupboard", 7.2, 6.18, z, 180, 1.2, 0.55, 1.95, "oak")


# Sites ----------------------------------------------------------------------------

MAKE = {"1": (type_1, 24.06, 10.2), "2": (type_2, 22.6, 10.1), "A": (type_a, 19.5, 11.2)}
FOOT = {
    "1": lambda: unary_union([box(-1.2, 0, 25.26, 9.2), box(2.98, 0, 21.08, 10.2)]),
    "2": lambda: unary_union([box(-1.2, 0, 23.8, 10.1)]),
    "A": lambda: unary_union([box(-1.2, 7.9, 20.7, 12.4), box(0, 0, 19.5, 11.2), box(4.4, -1.4, 6.3, 0), box(13.2, -1.4, 15.1, 0)]),
}
GATE = {"1": 6.46, "2": 6.01, "A": 5.35}
KIND = {"workers-11": ("1", 0), "workers-12": ("A", 1), "workers-13": ("2", 0), "workers-14": ("2", 4), "workers-15": ("A", 0)}
EDGE = {"workers-12": (-3.6, 23.1, -5.0, 16.6), "workers-13": (-3.0, 26.2, -5.0, 17.0), "workers-15": (-3.6, 21.6, -3.8, 18.5)}   # kept clear of neighbours and streets
LAND = {}
for key, (kind, _) in KIND.items():
    wide = MAKE[kind][1]
    x0, x1, y0, y1 = EDGE.get(key, (-3.6, wide + 3.6, -5.0, 18.5))
    gate = GATE[kind]
    gates = [gate, wide - gate]
    LAND[key] = dict(plot=[(x0, y0), (x1, y0), (x1, y1), (x0, y1)], foot=FOOT[kind], mat="band", fence=[(x0, y0), (x1, y0)], gates=[(x, y0, 1.10) for x in gates],
                     paths=[box(x - 0.65, y0, x + 0.65, 0.3) for x in gates], walls=[], style=dict(comb=False, base=0.72, high=0.66, post=0.28), backs=[[(x1, y0 + 0.2), (x1, y1), (x0, y1), (x0, y0 + 0.2)]],
                     planted=[box(x0, y0, x1, 0.4)], strips=[box(x0, y1 - 2.4, x1, y1)])
# The seafront road cuts the corner of plot 15.
g = LAND["workers-15"]
cut = [(16.0, -3.8), (21.6, -0.9)]
g.update(plot=[(-3.6, -3.8), *cut, (21.6, 18.5), (-3.6, 18.5)], fence=[(-3.6, -3.8), *cut], backs=[[(21.6, -0.7), (21.6, 18.5), (-3.6, 18.5), (-3.6, -3.6)]])
villas.LAND.update(LAND)
SHEET = {"1": (12.03, 5.10), "2": (11.30, 5.05), "A": (9.75, 5.60)}      # centre of each block on the site plan
GRID = {"workers-11": ("11", (2512.63, -3888.53), -159.116, 4.6456), "workers-12": ("12", (2481.65, -3900.71), -159.116, 5.1445),
        "workers-13": ("13", (2470.72, -3935.69), -58.801, 3.9870), "workers-14": ("14", (2492.69, -3965.60), -50.255, 3.3696),
        "workers-15": ("15", (2535.73, -3978.16), 15.122, 2.3334)}
lane = lambda x0, x1, y: [(x0, y - 6.5), (x1, y - 6.5), (x1, y), (x0, y)]
SITES = {key: dict(site=n, sheet=SHEET[KIND[key][0]], grid=xy, turn=turn, level=z, plot=LAND[key]["plot"], street=lane(LAND[key]["plot"][0][0], LAND[key]["plot"][1][0], LAND[key]["plot"][0][1]))
         for key, (n, xy, turn, z) in GRID.items()}
GARDENS = {key: villas.garden_shapes(key) for key in LAND}
RED = dict(wall="ae8a79", joinery="5a4632", blind="6e7b5e", rail="4a4a46", plinth="a1998f", coping="d2c7b1")
PAINT = {"workers-11": RED, "workers-12": dict(RED, wall="ab8574", joinery="4f5f4c", blind="7d6a4c"), "workers-13": dict(RED, wall="b0907f", joinery="4f5f4c"),
         "workers-14": dict(RED, wall="a98475", blind="7d6a4c"), "workers-15": dict(RED, wall="b08d7d", joinery="4d5a63", blind="6e7b5e")}
LINES = {"workers-11": (6.0, 14.4), "workers-13": (13.6, 14.4), "workers-15": (2.5, 15.0)}
LATE = dict(day="1939-05-07", hour=17.3, sky="clear", stops=-0.4)     # 11 and 12 face north by west: the sun rakes across
WEST = dict(day="1939-05-21", hour=17.5, sky="clear", stops=-0.6)     # 13 and 14 face west
SEA = dict(day="1939-03-21", hour=8.4, sky="clear", stops=-0.5)       # 15 faces the bay
VIEWS = {
    "hero": dict(site="workers-13", at=(3.95, 4.05, 2.12), to=(1.7, 2.55, 1.66), lens=40, day="1939-04-21", hour=16.5, sky="blue", focus=(2.8, 1.3)),
    "1-front": dict(site="workers-11", at=(28.0, -13.0, 1.6), to=(12.8, 1.0, 4.3), lens=28, **LATE),
    "1-square": dict(site="workers-11", at=(12.03, -21.5, 1.7), to=(12.03, 0, 4.4), lens=28, **LATE),
    "1-stair": dict(site="workers-11", at=(27.4, 13.6, 1.6), to=(23.8, 4.0, 2.8), lens=32, day="1939-05-07", hour=17.3, sky="clear", stops=0.0),
    "a-front": dict(site="workers-15", at=(24.5, -12.5, 1.6), to=(10.6, 1.0, 4.4), lens=28, **SEA),
    "a-square": dict(site="workers-15", at=(9.75, -20.5, 1.7), to=(9.75, 0, 4.4), lens=28, **SEA),
    "a-door": dict(site="workers-15", at=(6.9, -6.2, 1.6), to=(5.5, 1.5, 2.9), lens=42, **SEA),
    "a-back": dict(site="workers-15", at=(-3.4, 18.4, 1.6), to=(6.0, 11.0, 3.9), lens=26, day="1939-05-21", hour=17.3, sky="clear", stops=-0.2),
    "a2-front": dict(site="workers-12", at=(24.0, -12.5, 1.6), to=(10.6, 1.0, 4.4), lens=28, **LATE),
    "2-front": dict(site="workers-13", at=(-5.5, -13.0, 1.6), to=(9.4, 1.0, 4.3), lens=28, **WEST),
    "2-square": dict(site="workers-13", at=(11.3, -21.5, 1.7), to=(11.3, 0, 4.4), lens=28, **WEST),
    "2-door": dict(site="workers-13", at=(4.8, -6.4, 1.6), to=(5.7, 1.5, 2.6), lens=42, **WEST),
    "2-threshold": dict(site="workers-13", at=(5.9, -4.5, 1.6), to=(5.9, 1.5, 1.68), lens=32, **WEST),            # its pair is villas a1-threshold
    "2-kitchen": dict(site="workers-13", at=(4.18, 4.42, 2.42), to=(1.0, 2.35, 1.72), lens=20, trim=3.4, **WEST),
    "2-range": dict(site="workers-13", at=(4.15, 2.15, 2.42), to=(0.9, 4.35, 1.72), lens=20, trim=3.4, **WEST),
    "2b-front": dict(site="workers-14", at=(28.0, -13.0, 1.6), to=(13.0, 1.0, 4.3), lens=28, **WEST),
}
# Every path stays on the street, the pavement or a path, clear of the beds in GARDENS.
SHOTS = [
    dict(shot="workers-11-walk", site="workers-11", light=LATE, keys=[(0, (28.5, -9.6, 1.6), (14.0, 1.0, 4.2), 26), (9, (20.6, -9.0, 1.6), (11.0, 0.8, 4.2), 26)]),
    dict(shot="workers-12-porch", site="workers-12", light=LATE, keys=[(0, (22.0, -9.4, 1.6), (10.4, 1.0, 4.0), 26), (9, (14.6, -8.6, 1.6), (10.0, 1.2, 3.4), 26)]),
    dict(shot="workers-13-walk", site="workers-13", light=WEST, keys=[(0, (-6.0, -9.6, 2.35), (8.0, 1.0, 4.1), 26), (9, (2.0, -9.0, 1.85), (9.4, 0.8, 4.2), 26)]),
    dict(shot="workers-13-steps", site="workers-13", light=WEST, keys=[(0, (6.1, -9.4, 1.6), (5.9, 1.5, 2.6), 30), (8, (6.0, -3.6, 1.6), (5.8, 1.5, 2.5), 30)]),
    dict(shot="workers-13-kitchen", site="workers-13", light=WEST, keys=[(0, (4.20, 4.35, 2.42), (1.6, 2.2, 1.75), 21), (7, (4.12, 2.40, 2.42), (0.9, 3.7, 1.70), 21)]),
    dict(shot="workers-15-sea", site="workers-15", light=SEA, keys=[(0, (23.0, -9.4, 1.6), (10.8, 1.0, 4.1), 26), (9, (15.6, -8.6, 1.6), (9.8, 1.2, 3.6), 26)]),
    dict(shot="workers-15-door", site="workers-15", light=SEA, keys=[(0, (5.6, -8.8, 1.6), (6.4, 1.5, 2.9), 30), (8, (5.4, -3.2, 1.6), (6.2, 1.5, 2.8), 30)]),
]


def build(key="workers-11"):
    kind, seed = KIND[key]
    make = MAKE[kind][0]
    h = Home(f"Case operaie type {kind}", palette(**PAINT[key]), 30 + int(key[-2:]))
    h.splash = "tiled"
    h.whole = None
    make(h) if kind == "1" else make(h, seed)
    villas.garden(h, key)
    if key in LINES:
        x, y = LINES[key]
        h.washing((x, y), (x + 6.6, y + 0.3), [(0.35, 1.45, 1.35, "sheet"), (0.7, 0.55, 0.75, "check"), (2.0, 0.62, 0.8, "sheet"), (1.6, 1.5, 1.3, "sheet"), (2.8, 0.42, 0.62, "check"),
                                                  (3.6, 0.7, 0.85, "sheet"), (3.4, 1.42, 1.32, "sheet"), (4.6, 0.6, 0.7, "sheet"), (5.2, 0.55, 0.72, "check")])
    return h.finish()


def ground(mats, M, Body, group, key):
    villas.check_ground(mats, M, Body, group, SITES[key])
