"""Scuola-asilo di Portolago, from the sheets of November 1934 (Rodi, XI 1934 XIII).

Sheet coordinates: x runs along the 62.75 m side towards the sea, y along the
34.80 m side away from the street. Heights are above the forecourt.
Tav. 1 gives the ground floor, Tav. 2 the first floor, Tav. 6 the front to the
sea, and an unnumbered sheet the street front at 1:20. Values marked (inferred)
are read from photographs or fill a gap between those sheets.
"""

from math import cos, pi, radians, sin

import bpy
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import arredi
import kit
from kit import Body, Path, arch, ashlar, casement, coping, disc, ledge, rect, roller, rosette
import materials as M
import rooms as bright
import shops

PT, PO, IP = 0.75, 0.65, 5.50            # ground floor, portico floor, first floor
# Tav. 6 (Rodi, XI 1934), left dimension chain. The oratory opens
# off the second stair landing. Its ceiling and the first floor's align.
ORATORY, CEILING = PT + 3.50 + 0.25, IP + 3.90
LOW, WC, TERRACE, MID, HIGH = 6.30, 4.50, 5.65, 10.00, 11.00
CAP = 0.14
BAYS = [6.49 + 2.48 * k for k in range(5)]
ENTRY = BAYS[3]
# Tav. 6 stands the flagstaff on the pier between the last two arches and
# gives the long window six lights in three rows.
STAFF_X, STAFF_Y, LIGHTS = 50.30, (BAYS[3] + BAYS[4]) / 2, 6
WINDOWS = BAYS[:3] + BAYS[4:]
OPEN, SPRING = 1.58, 7.95
C, R = (54.40, 26.45), 8.35              # centre and outer radius of the ring court

# Where the sheets sit on the island: a sheet point, the same point on the island grid,
# the turn in degrees from sheet x to grid east, and the ground level. The model matches the
# surveyed outline at the ring court, both ends of the portico and the far classrooms.
SITES = {"school": dict(site="18", sheet=(54.40, 26.45), grid=(2939.15, -3984.9), turn=-102.67, level=1.90,
                        plot=[(-7, -4.5), (71, -4.5), (75.5, 8), (76, 42), (-7, 42)], street=[(-60, -13.5), (74, -13.5), (74, -4.5), (-60, -4.5)])}
VIEWS = dict(
    hero=dict(at=(58.4, 15.9, 1.85), to=(52.7, 8.6, 4.35), lens=28, day="1939-03-21", hour=9.6, sky="blue", focus=(4.0, 7.5)),
    sea=dict(at=(84, 1, 1.75), to=(52, 15.5, 4.6), lens=28, day="1939-03-21", hour=16.5),
    street=dict(at=(66, -17, 1.75), to=(43, 10, 4.4), lens=28, day="1939-03-21", hour=16.5),
    arcade=dict(at=(57.6, 3.2, 1.75), to=(52.2, 9.6, 4.0), lens=28, day="1939-03-21", hour=10.2, sky="blue"),
    portico=dict(at=(51.0, -0.4, 1.7), to=(51.0, 12, 2.9), lens=26, hour=16.25),
    close=dict(at=(50.6, 1.2, 1.6), to=(47.6, 5.2, 2.6), lens=45, hour=16.25),
    fan=dict(at=(58.6, 9.6, 1.65), to=(53.3, 17.2, 0.7), lens=28, hour=16.25),
    court=dict(at=(49.9, 26.45, 2.3), to=(58, 26.45, 2.7), lens=20, hour=14.0),
    ring=dict(at=(60.3, 21.2, 2.3), to=(60.2, 30.5, 2.1), lens=22, hour=15.5),
    row=dict(at=(8, -9, 1.7), to=(30, 6, 3.4), lens=26, day="1939-03-21", hour=16.5),
    air=dict(at=(92, -28, 34), to=(42, 16, 2), lens=32, hour=16.0),
    oratory=dict(at=(42.10, 7.75, ORATORY + 1.55), to=(42.10, 1.0, ORATORY + 1.80), lens=20, hour=11.2, stops=4.6, sky="blue"),
    chairs=dict(at=(44.8, 7.6, ORATORY + 1.60), to=(40.6, 2.6, ORATORY + 1.10), lens=20, hour=11.2, stops=4.6, sky="blue"),
    hall=dict(at=(48.9, 17.3, 2.35), to=(41.6, 11.0, 2.3), lens=20, stops=2.0),
    stair=dict(at=(42.6, 14.9, 2.35), to=(43.6, 9.0, 3.3), lens=20, stops=2.0),
    door=dict(at=(40.0, 11.9, IP + 1.60), to=(40.6, 2.0, ORATORY + 1.50), lens=24, stops=2.0))



def palette():
    return dict(
        wall=M.plaster("Wall white", "ece4d3"),
        inside=bright.wall("Interior white", bright.CEILING),
        white=M.plaster("Frame white", "f3eee2", rough=0.8, dust=0.1),
        # The finished school stands in even light in the photograph of the 1930s: ring, vaults and drum print alike, but the end wall of the
        # portico gives back only half as much. That is the "alternation of white and cream" that Raspollini 2020 (p. 61) quotes.
        ochre=M.plaster("Portico cream", "e5d3a9", dust=0.3),
        trim=M.plaster("Cement coping", "a69f92", rough=0.8, dust=0),
        stone=M.stone("Plinth limestone", "aba08c", "7e7565"),
        kerb=M.stone("Dressed stone", "d0c6b0", "b3a68c", rough=0.7),
        mortar=M.ground("Mortar", "a89c86", "8d816c", height=0.002),
        joinery=M.paint("Pale joinery", "b4baa8"),
        door=M.paint("White door", "e6e2d4", 0.34),
        iron=M.paint("Wrought iron", "1d2022", 0.45, 0.4),
        zinc=M.paint("Zinc", "8b8d8a", 0.42, 0.85),
        blind=M.paint("Roller blind", "c3ae84", 0.5),
        glass=M.glass(),
        yellow=M.cathedral("Yellow church glass", "f2dda0"),
        roof=M.roofing("Roof screed"),
        terrace=M.tiles("Terrace tile", "b56a4a", "ab6144", 0.20, 0.6, "8b7763"),
        portico=bright.terrazzo("Portico tile white", bright.WHITES, chip=0.006), step=bright.terrazzo("Portico tile ochre", ("c9ad86", ("d8c19c", "b8986f", "e2d2b6", "c3a47b", "a98a63")), chip=0.006),
        roll=M.plaster("Cream rolls", "eadfc3", rough=0.6, grain=0.5, dust=0.1), bent=bright.veneer("Bentwood", "8a5230", 0.28),
        hall=bright.terrazzo("Hall terrazzo"),
        court=M.pebbles("Court pebbles", "c4beb0", "8b8b88", 30, 0.45),
        white_pebble=M.pebbles("White sea pebbles", "e4dfd2", "c9c1b0", 32, 0.35),
        black_pebble=M.pebbles("Black sea pebbles", "3a3d40", "26282b", 34, 0.6),
        brick=M.stone("Hard brick", "8f4e38", "6b3a2a", rough=0.7, scale=2.0),
        pave=M.surface("Pavement stone", "marble_01", "cbbfa6", 0.7, 0.5, 0.004),
        altar=M.terrazzo("White marble terrazzo", "f0eee8", ["ffffff", "dcdad2", "c9c8c2"], 0.09, 150),
    )


def entrance(b):
    """The pebble steps in the corner by the ring court, from the 1:100 detail on the altar sheet.

    Two ramped treads in quarter circles, white pebbles bordered in black, each
    held by a kerb of hard bricks set on edge in rich cement mortar.
    """
    corner = (52.90, 17.90)
    ringed = Polygon([(43.65, 18.10)] + [(C[0] + R * cos(radians(w)), C[1] + R * sin(radians(w))) for w in range(-90, 91, 2)] + [(43.65, 34.80)])
    front = box(52.90, 12.0, 60.0, 21.0).difference(ringed)
    sector = lambda a, c: Point(corner).buffer(c, 64).intersection(front).difference(Point(corner).buffer(a, 64) if a else Polygon())
    brick, border = 0.25, 0.33
    for near, far, top, foot in ((0.0, 2.65, 0.565, 0.51), (2.65, 4.66, 0.395, 0.28)):
        tread = sector(near, far - brick)
        level = lambda r, n=near, f=far - brick, t=top, q=foot: t + (q - t) * max(0, min(1, (r - n) / (f - n)))
        field = tread.buffer(-border, join_style=2)
        b.fan(field, corner, level, "white_pebble")
        b.fan(tread.difference(field), corner, level, "black_pebble")
        r0, r1 = far - brick, far
        count = int(pi * far / 0.068)
        for k in range(count):
            w = -pi / 2 + pi * (k + 0.5) / count
            half = 0.0275
            pts = [(corner[0] + r * cos(w) - o * sin(w), corner[1] + r * sin(w) + o * cos(w)) for r, o in ((r0, -half), (r1, -half), (r1, half), (r0, half))]
            if front.contains(Polygon(pts)):
                b.slab(Polygon(pts), 0.05, foot + 0.006, "brick")
        b.slab(sector(r0 + 0.012, r1 - 0.012), 0.05, foot - 0.006, "mortar")
    return Point(corner).buffer(4.66, 64).intersection(front)


def windows():
    """Every opening, as (path name, s, z, w, h, kind)."""
    rooms, x = [], 2.60
    for part in (0.10, 0.40, 0.15, 0.40, 0):
        rooms.append(x + 3.5)
        x += 7.0 + part
    return rooms


def furnish(b, mats):
    """Classrooms fitted out for their stated use. The furniture itself is inferred."""
    mats.update(dado=bright.oil("School dado", "b9c6bd"), line=M.paint("School dado line", "5d7a72", 0.4), oak=bright.veneer("Oak", "b08a5c", 0.36), board=M.paint("Blackboard", "1c2422", 0.75),
                milk=bright.opal("Opal lamp"), brass=M.paint("Brass", "a88746", 0.3, 0.9))
    z = PT

    def bench(x, y, wide=1.15):
        for k in (0.05, wide - 0.05):
            b.slab(Polygon([(x, y + k - 0.02), (x + 0.78, y + k - 0.02), (x + 0.78, y + k + 0.02), (x, y + k + 0.02)]), z, z + 0.05, "oak")
            for at, top in ((0.08, 0.66), (0.46, 0.40), (0.74, 0.76)):
                b.cube(x + at - 0.025, y + k - 0.02, z + 0.05, x + at + 0.025, y + k + 0.02, z + top, "oak")
        b.cube(x - 0.02, y, z + 0.66, x + 0.36, y + wide, z + 0.69, "oak")
        b.cube(x + 0.04, y + 0.03, z + 0.52, x + 0.32, y + wide - 0.03, z + 0.54, "oak")
        b.cube(x + 0.40, y, z + 0.40, x + 0.70, y + wide, z + 0.43, "oak")
        b.cube(x + 0.725, y, z + 0.52, x + 0.755, y + wide, z + 0.78, "oak")

    x = 2.60
    for part in (0.10, 0.40, 0.15, 0.40, 0):
        for i in range(4):
            for j in range(3):
                bench(x + 2.05 + 1.12 * i, 5.55 + 1.52 * j)
        b.cube(x + 0.012, 6.15, z + 0.85, x + 0.066, 9.35, z + 2.05, "board")
        for e in ((6.10, z + 0.80, 9.40, z + 0.85), (6.10, z + 2.05, 9.40, z + 2.10)):
            b.cube(x + 0.012, e[0], e[1], x + 0.09, e[2], e[3], "oak")
        b.cube(x + 0.75, 7.0, z + 0.72, x + 1.40, 8.4, z + 0.76, "oak")
        b.cube(x + 0.80, 7.06, z, x + 1.30, 7.42, z + 0.72, "oak")
        b.cube(x + 0.80, 7.98, z, x + 1.30, 8.34, z + 0.72, "oak")
        # A washable painted dado, its line at the height of the window sills. Its colour is inferred.
        x0, x1 = x + (0.052 if x < 2.7 else 0.002), x + 6.998
        for lo, hi, mat, out in ((z, z + 1.36, "dado", 0.004), (z + 1.36, z + 1.385, "line", 0.006), (z, z + 0.10, "oak", 0.014)):
            b.cube(x0, 5.252, lo, x0 + out, 10.248, hi, mat)
            b.cube(x1 - out, 5.252, lo, x1, 10.248, hi, mat)
            b.cube(x0, 5.252, lo, x1, 5.252 + out, hi, mat)
            for a, c in ((x0, x + 5.24), (x + 6.36, x1)):
                b.cube(a, 10.248 - out, lo, c, 10.248, hi, mat)
        for u in (2.2, 4.9):
            b.tube([(x + u, 7.75, 5.25), (x + u, 7.75, 4.30)], 0.008, "brass", 6)
            b.turned(x + u, 7.75, [(0, 3.97)] + [(0.17 * sin(pi * k / 12), 4.14 - 0.17 * cos(pi * k / 12)) for k in range(1, 12)] + [(0.05, 4.32), (0, 4.32)], "milk", 24)
        x += 7.0 + part


def panelled(b, path, s, z, w, h, d=-0.08, rows=4):
    """The two-leaf internal door of the 1:10 sheet, shut, with its light above when there is room."""
    leaf = min(h, 2.20)
    for k in (-1, 1):
        c = s + k * w / 4
        whole = rect(c, z + 0.01, w / 2 - 0.006, leaf - 0.02)
        cut = [rect(c, z + 0.20 + 0.50 * i, w / 2 - 0.22, 0.36) for i in range(rows)]
        b.panel(path, whole.difference(unary_union(cut)), d + 0.021, d - 0.021, "door", "door", "door", "door")
        b.panel(path, whole, d + 0.009, d - 0.009, "door", "door", "door", "door")
    if h > leaf + 0.1:
        frame = rect(s, z + leaf, w, h - leaf)
        b.panel(path, frame.difference(unary_union([rect(s + k * w / 4, z + leaf + 0.08, w / 2 - 0.1, h - leaf - 0.14) for k in (-1, 1)])), d + 0.02, d - 0.02, "door", "door", "door", "door")


def hallway(b, iron, wood, floors):
    """The atrium, its two round columns and the stair, from Tav. 1 and Tav. 2."""
    line = Path.poly([(39.05, 13.10), (49.55, 13.10)])
    b.wall(line, -0.45, PT, 5.25, [box(0.45, PT, 6.0, 4.85), rect(7.4, PT, 1.20, 2.70)], face="inside", reveal="inside")
    panelled(wood, line, 7.4, PT, 1.20, 2.70, 0.10)
    b.wall(Path.poly([(45.10, 5.20), (45.10, 12.65)]), -0.45, PT, 5.25, [rect(4.1, PT, 1.20, 2.20)], face="inside", reveal="inside")
    room = Path.poly([(39.05, 7.90), (45.10, 7.90)])
    b.wall(room, 0.15, PT, ORATORY - 0.25, [rect(0.72, PT, 1.20, 2.20)], face="inside", reveal="inside")
    for x in (41.2, 43.2):
        b.turned(x, 12.875, [(0, PT), (0.24, PT), (0.24, PT + 0.10), (0.20, PT + 0.13), (0.195, 4.62), (0.21, 4.66), (0.26, 4.76), (0.27, 4.85), (0, 4.85)], "hall", 48)
    # Petracco draws two inlaid lines round the atrium floor.
    whole = box(38.20, 13.10, 49.55, 18.10)
    for far, near, mat in ((0.42, 0.60, "band"), (0.95, 1.02, "band")):
        floors.slab(whole.buffer(-far, join_style=2).difference(whole.buffer(-near, join_style=2)), PT, PT + 0.0012, mat)
    # Retain the plan runs and ten, eleven and six treads. The landings
    # supply the last riser of each flight. The split of rises is inferred.
    rise, go, z, wide = (ORATORY - PT) / 23, 0.28, PT, 1.46
    last = (IP - ORATORY) / 7
    def tread(x0, y0, x1, y1, top):
        b.slab(box(x0, y0, x1, y1), top - 0.045, top, "hall")
        b.slab(box(x0 + 0.012, y0 + 0.012, x1 - 0.012, y1 - 0.012), top - rise - 0.16, top - 0.045, "inside")
    y = 12.62
    for k in range(10):
        z += rise
        tread(45.10 - wide, y - go * (k + 1) - 0.02, 45.10, y - go * k, z)
    z += rise
    floors.slab(box(43.62, 7.90, 45.10, y - 2.78), z - 0.18, z, "hall", under="inside")
    for k in range(11):
        z += rise
        tread(43.62 - go * (k + 1), 7.90, 43.62 - go * k + 0.02, 7.90 + wide, z)
    z += rise
    floors.slab(box(39.05, 7.90, 40.56, 9.40), z - 0.18, z, "hall", under="inside")
    first, rise = rise, last
    for k in range(6):
        z += rise
        tread(39.05, 9.40 + go * k - 0.02, 40.51, 9.40 + go * (k + 1), z)
    level = IP
    rail = [(43.60, 12.55, PT + 0.9 + first), (43.60, 9.84, PT + 0.9 + 11 * first), (43.60, 9.42, PT + 0.9 + 11.6 * first),
            (43.50, 9.40, PT + 0.9 + 12 * first), (40.60, 9.40, ORATORY + 0.9), (40.56, 9.50, ORATORY + 0.9 + 0.6 * last), (40.56, 11.10, level + 0.9)]
    iron.tube(rail, 0.021, "rail", 12)
    for a, c, n in ((rail[0], rail[1], 11), (rail[3], rail[4], 12), (rail[5], rail[6], 7)):
        for k in range(n):
            u = (k + 0.5) / n
            q = [a[i] + (c[i] - a[i]) * u for i in range(3)]
            iron.tube([(q[0], q[1], q[2] - 0.88), tuple(q)], 0.007, "iron", 6)
    guard = [(40.56, 11.08, level + 0.95), (40.56, 9.75, level + 0.95), (45.08, 9.75, level + 0.95)]
    iron.tube(guard, 0.021, "rail", 12)
    iron.tube([(x, y, level + 0.12) for x, y, _ in guard], 0.011, "iron", 8)
    for a, c, n in ((guard[0], guard[1], 13), (guard[1], guard[2], 36)):
        for k in range(n + 1):
            x, y = a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n
            iron.tube([(x, y, level + (0 if k % 6 == 0 else 0.12)), (x, y, level + 0.95)], 0.012 if k % 6 == 0 else 0.007, "iron", 6)
    b.turned(43.9, 15.6, [(0, 4.05)] + [(0.24 * sin(pi * k / 14), 4.29 - 0.24 * cos(pi * k / 14)) for k in range(1, 14)] + [(0.06, 4.54), (0, 4.55)], "milk", 32)
    b.tube([(43.9, 15.6, 5.25), (43.9, 15.6, 4.54)], 0.009, "brass", 8)


def upstairs(b, wood, mats):
    """First-floor walls from Tav. 2, and the oratory fitted out from the 1:20 altar sheet."""
    mats.update(floorboard=M.boards("Predella boards"), walnut=bright.veneer("Walnut", "76522f", 0.34), **{"walnut long": bright.veneer("Walnut, along the board", "76522f", 0.34, lying=True)},
                silver=M.paint("White metal", "c9c8c4", 0.22, 1.0), icaro=M.paint("Icaro tile glaze", "2d5f86", 0.12),
                icarus=M.paint("Icaro tile ground", "efe9da", 0.12), linen=M.plaster("Altar linen", "f3efe6", 0.95, 0.25, 0),
                wax=M.paint("Candle wax", "f1e8cf", 0.4), brass=M.paint("Brass", "a88746", 0.3, 0.9))
    top, f = CEILING, IP
    north = Path.poly([(39.05, 13.10), (49.55, 13.10)])
    b.wall(north, -0.45, f, top, [rect(3.4, f, 1.40, 2.70), rect(8.8, f, 1.40, 2.70)], face="inside", reveal="inside")
    for c in (3.4, 8.8):
        panelled(wood, north, c, f, 1.40, 2.70, 0.10)
    east = Path.poly([(45.10, 5.20), (45.10, 12.65)])
    b.wall(east, -0.45, f, top, [rect(6.7, f, 1.40, 2.70)], face="inside", reveal="inside")
    panelled(wood, east, 6.7, f, 1.40, 2.70, 0.10)
    f = ORATORY
    door = Path.poly([(39.05, 7.90), (45.10, 7.90)])
    b.wall(door, 0.20, f, top, [rect(0.72, f, 1.20, 2.70)], face="inside", reveal="inside")
    b.wall(Path.poly([(41.35, 13.10), (41.35, 18.10)]), 0.40, IP, top, [rect(2.5, IP, 1.40, 2.40)], face="inside", reveal="inside")
    for k in (-1, 1):
        # Two panelled leaves, standing open into the oratory.
        hinge = 39.77 + k * 0.60
        leaf = Path.poly([(hinge, 7.88), (hinge + 0.03 * k, 7.29)])
        shape = box(0, f + 0.01, leaf.length, f + 2.20)
        cut = [rect(leaf.length / 2, f + 0.20 + 0.50 * i, 0.34, 0.36) for i in range(4)]
        wood.panel(leaf, shape.difference(unary_union(cut)), 0.02, -0.02, "door", "door", "door", "door")
        wood.panel(leaf, shape, 0.008, -0.008, "door", "door", "door", "door")

    # Altar, tabernacle and shelves "in white cement with white marble chips, smoothed and polished".
    c = 42.10
    apse = Point(c, 2.45).buffer(2.02, 48).intersection(box(39, 0, 46, 2.62)).union(box(40.08, 2.4, 44.12, 2.62))
    b.slab(apse, f, f + 0.15, "altar")
    b.slab(box(c - 1.0, 0.52, c + 1.0, 2.36).intersection(apse), f + 0.15, f + 0.30, "altar")
    b.slab(box(c - 0.72, 1.47, c + 0.72, 2.28), f + 0.30, f + 0.312, "floorboard")
    b.slab(box(c - 0.78, 0.66, c + 0.78, 1.38), f + 0.30, f + 0.36, "altar")
    b.slab(box(c - 0.70, 0.70, c + 0.70, 1.32), f + 0.36, f + 1.13, "altar")
    b.slab(box(c - 0.90, 0.62, c + 0.90, 1.45), f + 1.17, f + 1.25, "altar")
    b.slab(box(c - 0.80, 0.66, c + 0.80, 1.38), f + 1.13, f + 1.17, "altar")
    for k, (wide, near) in enumerate(((1.0, 0.90), (0.96, 0.75))):
        b.slab(box(c - wide, 0.55, c + wide, near).intersection(apse), f + 1.25 + 0.15 * k, f + 1.40 + 0.15 * k, "altar")
    face = Path.poly([(c + 1.5, 0.92), (c - 1.5, 0.92)])
    niche = arch(1.5, f + 1.25, 0.60, 0.70, 32).difference(arch(1.5, f + 1.25, 0.46, 0.70, 32))
    b.panel(face, niche, 0.0, -0.34, "altar", "altar", "altar", "altar")
    b.panel(face, arch(1.5, f + 1.25, 0.50, 0.70, 32), -0.20, -0.34, "altar", "altar", "altar", "altar")
    b.slab(box(c - 0.17, 0.74, c + 0.17, 0.98), f + 1.25, f + 1.66, "silver")
    b.slab(box(c - 0.20, 0.72, c + 0.20, 1.0), f + 1.66, f + 1.69, "silver")
    b.slab(box(c - 0.012, 0.86, c + 0.012, 0.88), f + 1.69, f + 1.98, "silver")
    b.slab(box(c - 0.075, 0.86, c + 0.075, 0.88), f + 1.86, f + 1.884, "silver")
    for k in range(24):
        w = 2 * pi * k / 24
        r = 0.16 if k % 2 else 0.12
        b.tube([(c + 0.05 * cos(w), 0.735, f + 2.03 + 0.05 * sin(w)), (c + r * cos(w), 0.735, f + 2.03 + r * sin(w))], 0.004, "brass", 5)
    front = Path.poly([(c + 1, 1.32), (c - 1, 1.32)])
    b.panel(front, rect(1.0, f + 0.62, 0.22, 0.22), 0.008, -0.01, "icarus", "icarus", "icarus", "icarus")
    b.panel(front, unary_union([rect(1.0, f + 0.64, 0.045, 0.18), rect(1.0, f + 0.7075, 0.18, 0.045)]), 0.010, 0.0, "icaro", "icaro", "icaro", "icaro")
    b.slab(box(c - 0.905, 0.95, c + 0.905, 1.452), f + 1.25, f + 1.254, "linen")
    b.cube(c - 0.905, 1.451, f + 1.08, c + 0.905, 1.455, f + 1.254, "linen")
    for k in (-0.78, -0.56, 0.56, 0.78):
        b.turned(c + k, 0.82, [(0, f + 1.40), (0.05, f + 1.40), (0.045, f + 1.43), (0.014, f + 1.46), (0.02, f + 1.55), (0.012, f + 1.62), (0.034, f + 1.66), (0, f + 1.665)], "brass", 20)
        b.turned(c + k, 0.82, [(0, f + 1.66), (0.013, f + 1.66), (0.012, f + 1.94), (0, f + 1.945)], "wax", 12)

    # The chapel chair of the measured sketch: 72 cm deep, seat at 40, kneeler behind the back.
    side = [(0.10, 0.0), (0.82, 0.0), (0.82, 0.04), (0.77, 0.05), (0.80, 0.10), (0.745, 0.13), (0.79, 0.20), (0.60, 0.23), (0.555, 0.20),
            (0.52, 0.30), (0.485, 0.39), (0.565, 0.84), (0.39, 0.865), (0.32, 0.41), (0.02, 0.41), (0.02, 0.375), (0.07, 0.36), (0.05, 0.31), (0.11, 0.28),
            (0.10, 0.23), (0.15, 0.19), (0.13, 0.13), (0.17, 0.10), (0.15, 0.05), (0.10, 0.04)]
    flower = unary_union([Point(0.36 + 0.028 * cos(w), 0.24 + 0.028 * sin(w)).buffer(0.026, 8) for w in (0, pi / 2, pi, 3 * pi / 2)])
    # The four lobes leave a loose diamond at their common centre. Cut it away too.
    panel = Polygon(side).buffer(0).difference(Polygon(flower.exterior))
    for row in range(3):
        for x0 in (40.02, 42.55):
            # Preserve the footprint [y0 - .80, y0 + .02]. Seat towards
            # the altar (small y), kneeler behind the back (large y).
            start, wide = 7.02 - 0.98 * row - 0.80, 1.95
            for x in (x0, x0 + wide):
                run = Path.poly([(x, start), (x, start + 1.0)])
                b.panel(run, affinity.translate(panel, 0, f), 0.016, -0.016, "walnut", "walnut", "walnut", "walnut")
            b.cube(x0 - .016, start + .02, f + .41, x0 + wide + .016, start + .32, f + .435, "walnut long")
            # Every board uses the same stations as the two end panels.
            # kit.Path runs along +x, so a positive station is negative depth.
            seat = Path.poly([(x0, start), (x0 + wide, start)])
            def board(points):
                b.profile(seat, [(-station, f + h) for station, h in points], "walnut long")
            board([(.790, .198), (.600, .228), (.600, .250), (.790, .220)])
            for lo, hi in ((.50, .60), (.66, .78)):
                a, c1 = (.320 + .070 * (z - .410) / .455 for z in (lo, hi))
                board([(a + .026, lo), (a + .004, lo), (c1 + .004, hi), (c1 + .026, hi)])
            board([(.565, .837), (.390, .862), (.390, .884), (.565, .859)])
    b.tube([(c, 5.9, top), (c, 5.9, f + 2.75)], 0.006, "brass", 6)
    b.turned(c, 5.9, [(0, f + 2.4)] + [(0.16 * sin(pi * k / 12), f + 2.56 - 0.16 * cos(pi * k / 12)) for k in range(1, 12)] + [(0.05, f + 2.73), (0, f + 2.74)], "milk", 28)


def build(key="school"):
    scene = bpy.context.scene
    group = bpy.data.collections.new("Scuola asilo")
    scene.collection.children.link(group)
    mats = palette()
    walls = Body("Walls", group, 0.012)
    trims = Body("Copings, sills and hoods", group, 0.006)
    plinth = Body("Plinth", group, 0.010)
    wood = Body("Joinery", group, 0.004)
    panes = Body("Glazing", group)
    iron = Body("Ironwork", group)
    floors = Body("Floors and roofs", group)
    inner = Body("Interior", group, 0.006)

    def window(path, s, z, w, h, leaves=2, rows=3, sill=True, hood=0.0, blind=0.0, head=None, d=-0.14, bars=1):
        casement(wood, panes, path, s, z, w, h, leaves, rows, d, head=head, bars=bars)
        if sill:
            ledge(trims, path, s - w / 2 - 0.12, s + w / 2 + 0.12, z - 0.11, 0.13, 0.12, "white", into=0.14)
        if hood:
            ledge(trims, path, s - w / 2 - 0.18, s + w / 2 + 0.18, z + h + 0.0, hood, 0.17, "wall")
        if blind:
            roller(wood, path, s, z, w, h, blind)

    # Classroom range. Two 2.50 m lights and a 1.07 m pier to each 7.00 m room.
    street = Path.poly([(2.20, 13.10), (2.20, 4.80), (38.65, 4.80)])
    row = [8.30 + r - 2.20 for r in windows()]
    lights = [c + k * 1.785 for c in row for k in (-1, 1)]
    walls.wall(street, 0.45, 0, LOW - CAP, [rect(s, 2.25, 2.50, 1.40) for s in lights], reveal="white", back="inside")
    drops = [0.0, 0.0, 0.35, 0.35, 0.0, 0.62, 0.0, 0.0, 0.35, 0.35]
    for s, drop in zip(lights, drops):
        window(street, s, 2.25, 2.50, 1.40, 4, 3, sill=False, blind=drop)
    for c in row:
        ledge(trims, street, c - 3.35, c + 3.35, 3.65, 0.50, 0.20, "wall")
        ledge(trims, street, c - 3.25, c + 3.25, 2.09, 0.16, 0.16, "wall", into=0.16)
    coping(trims, street, 0.45, LOW - CAP, "trim")
    ashlar(plinth, street, 0, PT - 0.06, "stone", 3, swell=0.022)
    trims.block(street, 0, street.length, PT - 0.06, PT, 0.06, 0, "kerb")

    yard = Path.poly([(37.75, 13.10), (8.30, 13.10)])
    lights = [37.75 - (11.9 + 4.45 * k) for k in range(6)]
    walls.wall(yard, 0.40, 0, LOW - CAP, [rect(s, 2.35, 2.80, 1.30) for s in lights], reveal="white", back="inside")
    for s in lights:
        window(yard, s, 2.35, 2.80, 1.30, 4, 3, hood=0.35)
    coping(trims, yard, 0.40, LOW - CAP, "trim")
    ashlar(plinth, yard, 0, PT - 0.06, "stone", 4, swell=0.022)

    lav = Path(("line", (8.30, 13.10), (8.30, 14.85)), ("line", (8.30, 14.85), (2.075, 14.85)),
               ("arc", (2.075, 12.775), 2.075, 90, 270))
    small = [1.75 + 1.2 + 1.35 * k for k in range(4)] + [1.75 + 6.225 + 2.075 * radians(a) for a in (35, 90, 145)]
    walls.wall(lav, 0.40, 0, WC - CAP, [rect(s, 2.80, 0.95, 0.60) for s in small], reveal="white", back="inside")
    for s in small:
        window(lav, s, 2.80, 0.95, 0.60, 2, 2)
    coping(trims, lav, 0.40, WC - CAP, "trim")
    ashlar(plinth, lav, 0, PT - 0.06, "stone", 5, swell=0.022)

    # Central block: work room below, oratory above, and the head's office.
    front = Path(("line", (38.65, 13.10), (38.65, 3.30)), ("line", (38.65, 3.30), (39.65, 3.30)),
                 ("line", (39.65, 3.30), (39.65, 2.45)), ("arc", (42.10, 2.45), 2.45, 180, 360),
                 ("line", (44.55, 2.45), (44.55, 3.30)), ("line", (44.55, 3.30), (45.55, 3.30)),
                 ("line", (45.55, 3.30), (45.55, 4.80)), ("line", (45.55, 4.80), (50.00, 4.80)),
                 ("line", (50.00, 4.80), (50.00, 18.10)))
    a = front.at
    turn = lambda w: a[3] + radians(w - 180) * 2.45
    # The drum's windows from the plan (three lights between slim posts) and from the photograph of the finished school: a broad window
    # of five lights in the middle, a narrow one on each side, one white frame round them and one sill under all.
    apse = [(turn(270 - 57.6), 1.12, 2), (turn(270), 2.84, 5), (turn(270 + 57.6), 1.12, 2)]
    office = a[7] + 2.2
    back = lambda y: a[8] + y - 4.80
    holes = [rect(s, 2.05, w, 1.40) for s, w, _ in apse] + [rect(office, 2.25, 2.60, 1.20)]
    holes += [rect(a[0] + 9.80 - 0.75, 2.05, 0.70, 1.70), rect(a[6] + 0.75, 2.05, 0.70, 1.70)]
    holes += [rect(back(y), 1.95, 1.30, 1.90) for y in WINDOWS] + [rect(back(ENTRY), PO, 1.30, 3.20)]
    holes += [arch(back(y), 6.60, 1.30, 1.30) for y in BAYS]
    holes += [disc(turn(270), 8.45, 0.72)]
    side = a[0] + 13.10 - 5.95
    holes += [rect(side, 7.20, 2.80, 1.10)]
    walls.wall(front, 0.45, 0, MID - CAP, holes, reveal="white", back="inside")
    def surround(lights, wide=0.11):
        """The raised white frame round one window or round a row of them."""
        lights = [rect(*q) for q in lights]
        whole = unary_union(lights).envelope.buffer(wide, join_style=2)
        trims.panel(front, whole.difference(unary_union(lights)), 0.025, -0.02, "wall", "wall", "wall", "wall")

    for s, w, n in apse:
        casement(wood, panes, front, s, 2.05, w, 1.40, n, 3, -0.14)
    surround([(s, 2.05, w, 1.40) for s, w, _ in apse])
    ledge(trims, front, turn(270 - 77), turn(270 + 77), 1.90, 0.15, 0.13, "white", into=0.02)
    window(front, office, 2.25, 2.60, 1.20, 4, 3, sill=False)
    surround([(office, 2.25, 2.60, 1.20)])
    ledge(trims, front, office - 1.52, office + 1.52, 2.09, 0.17, 0.14, "white", into=0.02)
    # A framed plaque hung beside the portico. The photograph shows a small dark emblem on it that can't be read, so the field is left plain.
    plaque = rect(office + 1.36, 3.62, 0.66, 0.86)
    trims.panel(front, plaque, 0.035, -0.01, "kerb", "kerb", "kerb", "kerb")
    trims.panel(front, plaque.buffer(-0.075, join_style=2), 0.040, 0.0, "white", "white", "white", "white")
    before = len(panes.m)
    casement(wood, panes, front, side, 7.20, 2.80, 1.10, 4, 2, -0.16)
    panes.m[before:] = [panes.slot("yellow")] * (len(panes.m) - before)
    ledge(trims, front, side - 1.52, side + 1.52, 7.09, 0.13, 0.12, "ochre", into=0.14)
    for s in (a[0] + 9.05, a[6] + 0.75):
        window(front, s, 2.05, 0.70, 1.70, 1, 4)
        surround([(s, 2.05, 0.70, 1.70)], 0.08)
    for y in WINDOWS:
        window(front, back(y), 1.95, 1.30, 1.90, 2, 4)
    for y in BAYS:
        window(front, back(y), 6.60, 1.30, 1.30, 2, 4, head="arch", bars=2)
    ashlar(plinth, Path(*[p for p, _ in front.parts[1:8]]), 0, PT - 0.06, "stone", 6, swell=0.022)
    trims.block(front, a[1], a[8], PT - 0.06, PT, 0.06, 0, "kerb")

    # A cross seen from both sides, with yellow glass between: "traforo croce visibile interno ed esterno".
    s, z, r = turn(270), 8.43, 0.69
    # Its form is in the photograph of the 1930s and, sharper, in an old colour print: a cross whose arms swell into round lobes, a slim
    # point in each inner angle, a long lower arm that spreads at the foot, and a small disc under each side arm, against the ring.
    leaf = lambda k: Polygon([(s + 0.08 * cos(k + 1.3), z + 0.08 * sin(k + 1.3)), (s + 0.22 * cos(k + 0.17), z + 0.22 * sin(k + 0.17)), (s + 0.37 * cos(k), z + 0.37 * sin(k)),
                              (s + 0.22 * cos(k - 0.17), z + 0.22 * sin(k - 0.17)), (s + 0.08 * cos(k - 1.3), z + 0.08 * sin(k - 1.3))])
    foot = [(0.10, 0.0), (0.10, -0.34), (0.125, -0.44), (0.175, -0.53), (0.26, -0.62), (0.32, -0.72)]
    cross = unary_union([box(s - 0.10, z, s + 0.10, z + 0.45), box(s - 0.45, z - 0.10, s + 0.45, z + 0.10), Polygon([(s + a, z + c) for a, c in foot] + [(s - a, z + c) for a, c in reversed(foot)]),
                         disc(s, z + 0.455, 0.178), disc(s - 0.448, z, 0.188), disc(s + 0.448, z, 0.188)] + [leaf(pi / 4 + pi / 2 * k) for k in range(4)])
    cross = unary_union([cross.buffer(-0.012).buffer(0.024).buffer(-0.012), disc(s - 0.39, z - 0.375, 0.118), disc(s + 0.39, z - 0.375, 0.118)])
    ringed = disc(s, z, r).difference(disc(s, z, r - 0.045))
    walls.panel(front, unary_union([cross.intersection(disc(s, z, r)), ringed]), -0.07, -0.38, "ochre", "ochre", "ochre", "ochre")
    panes.panel(front, disc(s, z, r - 0.05), -0.20, -0.215, "yellow", "yellow", "yellow", "yellow")

    # An iron cross over the drum. Two bent bars climb the wall, step out round the coping and hold it from in front.
    top = MID
    for k in (-1, 1):
        rise = [(top - 0.52, -0.02), (top - 0.52, 0.030), (top - 0.49, 0.055), (top - 0.38, 0.135), (top - 0.32, 0.160), (top - 0.08, 0.165), (top + 0.36, 0.165), (top + 0.40, 0.145), (top + 0.40, -0.14)]
        iron.tube([front.map(s + k * 0.15, q, e) for q, e in rise], 0.021, "iron", 10)
    iron.tube([front.map(s - 0.17, top + 0.40, -0.14), front.map(s + 0.17, top + 0.40, -0.14)], 0.013, "iron", 8)
    iron.tube([front.map(s, top - 0.02, -0.14), front.map(s, top + 1.46, -0.14)], 0.021, "iron", 12)
    iron.tube([front.map(s, top + 0.55, -0.14), front.map(s, top + 0.62, -0.14)], 0.036, "iron", 14)
    iron.tube([front.map(s - 0.325, top + 1.12, -0.14), front.map(s + 0.325, top + 1.12, -0.14)], 0.021, "iron", 12)

    # Glazed doors. The 1:10 sheet draws one iron grille to each leaf. A photograph of the doors as built shows six low
    # panes one above another, each with a bar that ends in two loops, and four small lights to each leaf overhead.
    def portal(path, s, z, w, h, leaf=2.30, d=-0.16):
        casement(wood, panes, path, s, z + leaf + 0.06, w, h - leaf - 0.06, 2, 2, d, mat="door", muntin=0.05)
        each = w / 2
        for k in (-1, 1):
            c = s + k * each / 2
            wide = each - 0.17
            outer = rect(c, z + 0.01, each - 0.012, leaf)
            pitch = (leaf - 0.60) / 6
            lights = [rect(c, z + 0.51 + pitch * i, wide, pitch - 0.085) for i in range(6)]
            low = rect(c, z + 0.19, wide, 0.23)
            wood.panel(path, outer.difference(unary_union(lights + [low])), d + 0.028, d - 0.028, "door", "door", "door", "door")
            wood.panel(path, low, d + 0.012, d - 0.012, "door", "door", "door", "door")
            for q in lights:
                panes.panel(path, q, d - 0.008, d - 0.012, "glass", "glass", "glass", "glass")
                x0, z0, x1, z1 = q.bounds
                y, r = (z0 + z1) / 2, 0.30 * (z1 - z0)
                bar = lambda pts: iron.tube([path.map(p, e, d + 0.010) for p, e in pts], 0.0055, "iron", 6)
                for side, edge in ((1, x0), (-1, x1)):
                    bend = edge + side * (0.26 * wide - r)
                    bar([(edge, y - r)] + [(bend + side * r * cos(u), y + r * sin(u)) for u in [-pi / 2 + pi * i / 8 for i in range(9)]] + [(edge, y + r)])
                bar([(x0 + 0.26 * wide, y), (x1 - 0.26 * wide, y)])
                bar([(c, z0), (c, z1)])
            handle = c - k * (each / 2 - 0.05)
            iron.tube([path.map(handle, z + 1.02, d + 0.028), path.map(handle, z + 1.02, d + 0.07), path.map(handle + k * 0.10, z + 1.02, d + 0.07)], 0.009, "iron", 8)
        wood.block(path, s - w / 2, s + w / 2, z + leaf, z + leaf + 0.07, d + 0.04, d - 0.04, "door")

    portal(front, back(ENTRY), PO, 1.30, 3.20)

    # Upper parts that stand on the ring court.
    upper = Path.poly([(50.00, 18.10), (48.55, 18.10), (48.55, 22.00), (43.65, 22.00)])
    walls.wall(upper, 0.40, 4.70, MID - CAP, [rect(3.3, IP, 0.90, 2.30), rect(7.2, 6.70, 1.40, 1.20)], reveal="white", back="inside", ends=(0.45, 0))
    window(upper, 7.2, 6.70, 1.40, 1.20, 2, 3)
    casement(wood, panes, upper, 3.3, IP, 0.90, 2.30, 1, 5, mat="door")
    brow = Path(*[p for p, _ in front.parts], ("line", (50.00, 18.10), (48.55, 18.10)),
                ("line", (48.55, 18.10), (48.55, 22.00)), ("line", (48.55, 22.00), (43.65, 22.00)))
    coping(trims, brow, 0.45, MID - CAP, "trim")

    # North range, two storeys, with the rounded washroom tower.
    west = Path.poly([(37.75, 30.30), (37.75, 13.10)])
    at = lambda y: 30.30 - y
    ground = [(28.1, 2.40), (24.45, 3.80), (20.9, 2.40)]
    first = [(28.1, 2.40), (24.45, 3.80), (21.1, 1.40), (16.2, 2.80)]
    holes = [rect(at(y), 2.25, w, 1.40) for y, w in ground] + [rect(at(y), 7.00, w, 1.20) for y, w in first]
    holes += [rect(at(15.2), PT, 1.70, 3.20)]
    walls.wall(west, 0.45, 0, HIGH - CAP, holes, reveal="white", back="inside")
    for y, w in ground:
        window(west, at(y), 2.25, w, 1.40, 4 if w > 2 else 2, 3, blind=0.35 if w > 3 else 0)
    for y, w in first:
        window(west, at(y), 7.00, w, 1.20, 4 if w > 2 else 2, 3, hood=0.40)
    portal(west, at(15.2), PT, 1.70, 3.20)
    ashlar(plinth, west, 0, PT - 0.06, "stone", 7, holes=[rect(at(15.2), 0, 2.6, 0.8)], swell=0.022)
    tower = Path(("line", (37.75, 34.80), (36.10, 34.80)), ("arc", (36.10, 32.55), 2.25, 90, 270),
                 ("line", (36.10, 30.30), (37.75, 30.30)))
    bend = lambda w: 1.65 + radians(w - 90) * 2.25
    holes = [rect(bend(w), z, 1.10, h) for w in (125, 215) for z, h in ((2.55, 0.90), (7.30, 0.90))]
    walls.wall(tower, 0.40, 0, HIGH - CAP, holes, reveal="white", back="inside")
    for w in (125, 215):
        window(tower, bend(w), 2.55, 1.10, 0.90, 2, 2)
        window(tower, bend(w), 7.30, 1.10, 0.90, 2, 2)
    ashlar(plinth, tower, 0, PT - 0.06, "stone", 8, swell=0.022)
    north = Path.poly([(43.65, 34.80), (37.75, 34.80)])
    walls.wall(north, 0.45, 0, HIGH - CAP, [rect(3.1, 2.25, 4.00, 1.30), rect(3.1, 7.00, 2.40, 1.20)], reveal="white", back="inside", ends=(0.45, 0))
    window(north, 3.1, 2.25, 4.00, 1.30, 5, 3, hood=0.35)
    window(north, 3.1, 7.00, 2.40, 1.20, 3, 3)
    # The raised block. Tav. 6 carries its left edge down at y 13.10 and its corner at 18.10, and the photograph of the finished school puts
    # that corner at x 50.0: so the block stands over the atrium, flush with the wall of the portico, and only behind it falls back to
    # the dormitory. The lower coping runs on across its face.
    crest_ = Path.poly([(37.75, 13.10), (50.00, 13.10), (50.00, 18.10), (43.65, 18.10), (43.65, 34.80)])
    walls.wall(crest_, 0.45, MID - 0.01, HIGH - CAP, back="inside", ends=(0.45, 0.45))
    walls.wall(Path.poly([(37.75, 13.10), (49.55, 13.10)]), 0.45, 9.40, MID - 0.01, back="inside", ends=(0.45, 0))
    walls.wall(Path.poly([(49.60, 18.10), (43.65, 18.10), (43.65, 34.80)]), 0.45, 9.40, MID - 0.01, back="inside", ends=(0, 0.45))
    lower = Path.poly([(43.65, 22.00), (43.65, 34.80)])
    y1 = lambda y: y - 22.00
    walls.wall(lower, 0.45, 4.70, 9.40, [rect(y1(28.2), IP + 1.50, 6.40, 1.20), rect(y1(33.1), IP, 0.90, 2.30)], reveal="white", back="inside")
    window(lower, y1(28.2), IP + 1.50, 6.40, 1.20, LIGHTS, 3, hood=0.45)
    casement(wood, panes, lower, y1(33.1), IP, 0.90, 2.30, 1, 5, mat="door")
    crown = Path(("line", (37.75, 30.30), (37.75, 13.10)), ("line", (37.75, 13.10), (50.00, 13.10)),
                 ("line", (50.00, 13.10), (50.00, 18.10)), ("line", (50.00, 18.10), (43.65, 18.10)),
                 ("line", (43.65, 18.10), (43.65, 34.80)), ("line", (43.65, 34.80), (36.10, 34.80)),
                 ("arc", (36.10, 32.55), 2.25, 90, 270), ("line", (36.10, 30.30), (37.75, 30.30)), closed=True)
    coping(trims, crown, 0.45, HIGH - CAP, "trim")

    # The five-arched portico. Its vaults show on the outside.
    pier = Path.poly([(52.90, 4.80), (52.90, 18.10)])
    crest = []
    for k, y in enumerate(BAYS):
        for i in range(25):
            u = pi - pi * i / 24
            wide = 1.69 if (k == 0 and u > pi / 2) or (k == 4 and u < pi / 2) else 1.24
            crest.append((y - 4.80 + wide * cos(u), SPRING + 1.24 * sin(u)))
    outline = Polygon([(0, 0)] + crest + [(13.30, 0)]).buffer(0)
    opening = [arch(y - 4.80, PO, OPEN, SPRING - PO) for y in BAYS]
    walls.panel(pier, outline.difference(unary_union(opening)), 0, -0.90, "wall", "ochre", "wall", "wall")

    def bead(path, s, z, w, spring, d, inwards=-1, r=0.028):
        """The half-round bead on the edge of an arch. It stops a hand above the floor. In the print of about 1937 it is as dark as the copings."""
        q, e = w / 2 + 0.019, d + inwards * 0.019
        pts = [path.map(s - q, z + 0.12, e), path.map(s - q, z + spring, e)] + [path.map(s + q * cos(pi - pi * k / 32), z + spring + q * sin(pi * k / 32), e) for k in range(1, 32)]
        trims.tube(pts + [path.map(s + q, z + spring, e), path.map(s + q, z + 0.12, e)], r, "trim", 12)

    for y in BAYS:
        bead(pier, y - 4.80, PO, OPEN, SPRING - PO, 0)
    above = outline.intersection(box(0, 6.20, 14, 12))
    walls.panel(pier, above.difference(unary_union(opening)), -0.90, -2.90, "wall", "ochre", "ochre", "wall")
    # Photographs of the 1930s show the rims in the wall colour under a thin dark coping,
    # with a short rainwater spout in each valley.
    line, clear = LineString(crest), box(-0.05, SPRING - 0.02, 13.35, 12)
    rim = line.buffer(0.05, cap_style=2).intersection(clear)
    trims.panel(pier, rim, 0.045, -2.90, "wall", "wall", "wall", "wall")
    trims.panel(pier, line.buffer(0.078, cap_style=2).difference(outline.buffer(0.048)).intersection(clear), 0.062, -0.22, "trim", "trim", "trim", "trim")
    for y in [b + 1.24 for b in BAYS[:4]]:
        s = y - 4.80
        iron.tube([pier.map(s, SPRING + 0.09, -0.35), pier.map(s, SPRING + 0.05, 0.02), pier.map(s, SPRING + 0.03, 0.24)], 0.042, "zinc", 14)
    for y in [b + 1.24 for b in BAYS[:4]]:
        fin = Path.poly([(50.00, y - 0.45), (52.00, y - 0.45)])
        walls.wall(fin, 0.90, PO, 6.20, [arch(1.0, PO, 1.76, 4.50)], face="ochre", reveal="ochre")
        bead(fin, 1.0, PO, 1.76, 4.50, 0)
        bead(fin, 1.0, PO, 1.76, 4.50, -0.90, 1)
    ends = Path.poly([(50.00, 4.80), (52.00, 4.80)])
    walls.wall(ends, 0.90, 0, 6.20, [arch(1.0, PO, 1.90, 4.45)], back="ochre", reveal="ochre")
    bead(ends, 1.0, PO, 1.90, 4.45, 0.004)
    bead(ends, 1.0, PO, 1.90, 4.45, -0.90, 1)
    skin = Path.poly([(50.00, 4.80), (52.90, 4.80)])
    walls.panel(skin, box(0.002, PT, 2.898, SPRING).difference(arch(1.0, PO, 1.90, 4.45)), 0.004, -0.004, "ochre", "ochre", "ochre", "ochre")
    far = Path.poly([(50.00, 17.20), (52.00, 17.20)])
    walls.wall(far, 0.90, PO, 6.20, [rect(1.0, PO, 1.30, 3.20)], face="ochre", back="inside", reveal="ochre")
    portal(far, 1.0, PO, 1.30, 3.20)
    ashlar(plinth, pier, 0, PO - 0.05, "stone", 9, swell=0.022)
    trims.block(pier, 0, 13.30, PO - 0.05, PO, 0.05, 0, "kerb")
    # Rails in four of the arches: three bars between posts, 0.90 m high, as in the same print.
    for y in BAYS[:4]:
        s = y - 4.80
        for z in (PO + 0.27, PO + 0.585, PO + 0.90):
            iron.tube([pier.map(s - OPEN / 2 - 0.02, z, -0.30), pier.map(s + OPEN / 2 + 0.02, z, -0.30)], 0.013, "iron", 10)
        for u in (s - OPEN / 2 + 0.07, s, s + OPEN / 2 - 0.07):
            iron.tube([pier.map(u, PO - 0.01, -0.30), pier.map(u, PO + 0.90, -0.30)], 0.015, "iron", 10)

    # Ring court.
    c, r = C, R
    ringwall = Path(("line", (52.00, 18.10), (54.40, 18.10)), ("arc", c, r, -90, 90), ("line", (54.40, 34.80), (43.65, 34.80)))
    q = lambda w: 2.40 + radians(w + 90) * r
    eyes = [q(w) for w in (-60, -19, 19, 60)] + [2.40 + pi * r + t for t in (2.4, 5.6)]
    walls.wall(ringwall, 0.45, 0, TERRACE - CAP, [disc(s, 4.00, 0.45) for s in eyes], reveal="wall", back="inside")
    for s in eyes:
        rosette(iron, ringwall, s, 4.00, 0.43, -0.10)
        panes.panel(ringwall, disc(s, 4.00, 0.44), -0.20, -0.204, "glass", "glass", "glass", "glass")
        trims.panel(ringwall, disc(s, 4.00, 0.53).difference(disc(s, 4.00, 0.45)), 0.03, -0.02, "wall", "wall", "wall", "wall")
    coping(trims, ringwall, 0.45, TERRACE - CAP, "trim")
    ashlar(plinth, ringwall, 0, PO - 0.05, "stone", 10, swell=0.022)
    trims.block(ringwall, 0, ringwall.length, PO - 0.05, PO, 0.05, 0, "kerb")
    inner.block(ringwall, 0.1, ringwall.length, PO, PO + 0.24, -0.45, -0.48, "kerb")

    court = Path(("line", (48.95, 30.95), (54.40, 30.95)), ("arc", c, 4.50, 90, -90),
                 ("line", (54.40, 21.95), (48.95, 21.95)), ("line", (48.95, 21.95), (48.95, 30.95)), closed=True)
    bow = lambda w: 5.45 + radians(90 - w) * 4.50
    gaps = [(0.40, 2.50), (3.50, bow(86.5)), (bow(73.5), bow(46.5)), (bow(33.5), bow(6.5))]
    whole = 5.45 * 2 + pi * 4.50
    gaps += [(whole - b, whole - a) for a, b in gaps]
    gaps += [(whole + 1.0, whole + 8.0)]
    walls.wall(court, 0.40, 0.45, TERRACE - CAP, [box(a, PO, b, 3.75) for a, b in gaps], face="wall", back="inside", reveal="ochre")
    coping(trims, court, 0.40, TERRACE - CAP, "trim", out=0.03)
    # Every opening is framed by a cream half-round, standing on a plain block at each side, as photographs show it.
    for a, b in gaps:
        for s in (a, b):
            p = court.map(s, 0, -0.20)
            trims.turned(p[0], p[1], [(0.0, PO + 0.42), (0.165, PO + 0.42), (0.165, 3.76), (0.0, 3.76)], "roll", 32)
            walls.block(court, s - 0.172, s + 0.172, PO, PO + 0.42, 0.012, -0.412, "wall")
        n = max(2, int((b - a) / 0.25))
        trims.tube([court.map(a + (b - a) * i / n, 3.75, -0.20) for i in range(n + 1)], 0.165, "roll", 20)
    trims.block(court, 0, court.length, 0.50, PO, 0.30, 0, "kerb")
    well = Polygon([(48.95, 21.95)] + [(c[0] + 4.5 * cos(radians(w)), c[1] + 4.5 * sin(radians(w))) for w in range(-90, 91, 4)] + [(48.95, 30.95)])
    outside = Polygon([(43.65, 18.10)] + [(c[0] + r * cos(radians(w)), c[1] + r * sin(radians(w))) for w in range(-90, 91, 3)] + [(43.65, 34.80)])
    floors.slab(well.buffer(0.02), 0.30, 0.52, "court")
    ringroof = outside.buffer(-0.2).difference(well.buffer(0.2))
    # White and ochre terrazzo tiles, read from a photograph of the floor as it stands: a margin along the court,
    # then ochre steps between white bands.
    walkway = outside.buffer(-0.2).difference(well)
    margin = walkway.intersection(well.buffer(0.90, join_style=2)).difference(well.buffer(0.40, join_style=2))
    floors.slab(walkway, 0.45, PO - 0.003, "portico")
    floors.slab(margin, PO - 0.003, PO + 0.004, "step")
    bright.basket(floors.slab, walkway.difference(margin), PO + 0.004, "portico", "step", origin=(48.95 - 0.90, 21.95), thick=0.007)
    # Bentwood chairs along the inner wall. The photograph shows such chairs here; when they came is not known.
    st = shops.Store((0, 0, PO + 0.004), (1, 0, 0), (0, 1, 0))
    for x, y, turn in ((44.55, 25.2, 1.45), (44.60, 25.95, 1.66), (44.52, 27.5, 1.50), (44.66, 28.2, 1.75), (45.5, 26.7, -1.35)):
        shops.chair(st, x, y, turn)
    shops.table(st, 44.95, 26.75)
    mats.setdefault("marble", bright.marble("School table marble"))
    st.make("Portico chairs", mats, group)
    floors.slab(ringroof, 4.65, 4.90, "terrace", under="inside")
    raised = box(43.65, 22.00, 48.95, 31.30)
    floors.slab(raised.buffer(-0.02), 4.90, 5.55, "wall")
    lift = Path.poly([(48.95, 22.00), (48.95, 31.30), (43.65, 31.30)])
    walls.wall(lift, 0.30, 5.40, 6.65 - CAP)
    coping(trims, lift, 0.30, 6.65 - CAP, "trim")
    floors.slab(raised, 6.30, 6.45, "roof")
    hall = Path.poly([(43.65, 18.10), (43.65, 34.80)])
    walls.wall(hall, 0.45, PO, 4.65, [rect(2.3, PO, 1.20, 2.40), rect(14.4, PO, 1.20, 2.40)], face="inside", reveal="inside")
    south = Path.poly([(50.00, 18.55), (43.65, 18.55)])
    walls.wall(south, 0.45, PO, 4.65, [rect(1.9, PT, 1.30, 3.20), rect(3.9, PT, 1.30, 3.20)], face="inside", reveal="inside", ends=(0.45, 0))
    portal(south, 1.9, PT, 1.30, 3.20)
    portal(south, 3.9, PT, 1.30, 3.20)
    for s in (2.3, 14.4):
        for k in (-1, 1):
            leaf = rect(s + k * 0.30, PO + 0.01, 0.59, 2.38)
            cut = [rect(s + k * 0.30, PO + 0.30 + 0.41 * i, 0.40, 0.29) for i in range(5)]
            wood.panel(hall, leaf.difference(unary_union(cut)), -0.08, -0.125, "door", "door", "door", "door")
            wood.panel(hall, leaf, -0.095, -0.115, "door", "door", "door", "door")

    # Floors, ceilings and flat roofs.
    ranges = [(box(2.40, 5.00, 38.90, 12.95), 5.25, LOW - 0.75), (box(0.6, 11.0, 8.1, 14.6).buffer(-0.2), 3.75, WC - 0.45)]
    for shape, ceiling, top in ranges:
        floors.slab(shape, 0.50, PT, "hall")
        floors.slab(shape, ceiling, top, "roof", under="inside")
    middle = unary_union([box(38.90, 3.50, 45.30, 18.00), box(45.30, 5.00, 49.80, 18.00), Point(42.10, 2.45).buffer(2.25), box(39.9, 2.4, 44.3, 3.6)])
    floors.slab(middle, 0.50, PT, "hall")
    chapel = middle.intersection(box(38.90, 0, 45.10, 7.90))
    # Return the upper floor to the head of the third flight. The first
    # flight fits under the landing with more than 2.70 m to the soffit.
    well_ = unary_union([box(39.05, 7.90, 40.56, 9.40 + 6 * 0.28),
                         box(40.56, 7.90, 45.10, 9.75)])
    floors.slab(chapel, ORATORY - 0.25, ORATORY, "hall", under="inside")
    floors.slab(middle.difference(chapel.union(well_)), IP - 0.25, IP, "hall", under="inside")
    floors.slab(middle.union(box(43.4, 17.9, 48.3, 21.8)), CEILING, CEILING + 0.30, "roof", under="inside")
    northrange = unary_union([box(38.0, 13.3, 43.4, 34.6), box(36.1, 30.5, 38.1, 34.6), Point(36.10, 32.55).buffer(2.0)])
    floors.slab(northrange.difference(middle), 0.50, PT, "hall")
    floors.slab(northrange.difference(middle), 5.25, IP, "hall", under="inside")
    floors.slab(northrange, 10.00, 10.25, "roof", under="inside")
    floors.slab(box(43.3, 13.35, 49.75, 17.85), 10.00, 10.25, "roof", under="inside")
    porch = box(49.9, 4.83, 52.87, 17.9)
    floors.slab(porch, 0.45, PO - 0.003, "portico")
    bright.basket(floors.slab, porch, PO + 0.004, "portico", "step", origin=(49.98, 4.83), thick=0.007)

    # Interior walls, from Tav. 1.
    for y0_, y1_, x0, x1, holes in (
            (10.65, 10.25, 2.60, 38.65, [rect(windows()[k] + 2.3 - 2.60, PT, 1.0, 2.70) for k in range(5)]),):
        mid = Path.poly([(x1, y0_), (x0, y0_)])
        width = x1 - x0
        cut = [box(width - h.bounds[2], h.bounds[1], width - h.bounds[0], h.bounds[3]) for h in holes]
        inner.wall(mid, y0_ - y1_, PT, 5.25, cut, face="inside", reveal="inside")
    x = 2.60
    for part in (0.10, 0.40, 0.15, 0.40):
        x += 7.0 + part
        inner.cube(x - part, 5.25, PT, x, 10.25, 5.25, "inside")
    hallway(inner, iron, wood, floors)

    # Steps: at the street end of the portico, under the last two arches, and at the yard door.
    walk = 0.12
    kit.steps(floors, 50.02, 4.80, 51.98, 4.90, "y0", (PO - walk) / 4, 0.33, 3, "kerb", base=walk)
    kit.steps(floors, 37.75, 14.15, 37.80, 16.25, "x0", (PT - walk) / 4, 0.33, 3, "kerb", base=walk)
    fan = entrance(floors)
    outline = unary_union([box(2.20, 4.80, 38.70, 13.10), Polygon([(8.30, 13.0), (8.30, 14.85), (2.075, 14.85)] + kit.arc_points((2.075, 12.775), 2.075, 90, 270) + [(2.3, 10.7)]).buffer(0),
                           box(38.65, 3.30, 45.55, 13.2), Point(42.10, 2.45).buffer(2.45, 32), box(39.65, 2.4, 44.55, 3.4), box(45.4, 4.80, 52.90, 18.2),
                           box(37.75, 13.0, 43.8, 34.80), box(36.10, 30.30, 38, 34.80), Point(36.10, 32.55).buffer(2.25, 32), outside])
    kerbed = unary_union([outline.buffer(1.10, join_style=1), fan.buffer(1.10, join_style=1), box(49.0, 3.2, 53.0, 4.8)]).difference(outline).difference(fan)
    edge = kerbed.difference(unary_union([outline, fan, box(49.0, 3.2, 53.0, 4.8)]).buffer(0.97, join_style=1))
    floors.slab(kerbed.difference(edge), -0.05, walk, "pave")
    floors.slab(edge, -0.05, walk + 0.004, "kerb")
    for x in (49.72, 52.0):
        cheek = unary_union([box(x, 3.62, x + 0.28 + (0.3 if x > 50 else 0), 4.80), Point(x + (0.14 if x < 50 else 0.29), 3.62).buffer(0.14 if x < 50 else 0.29)])
        floors.slab(cheek, 0, PO, "kerb")

    furnish(inner, mats)

    # The flagstaff. Tav. 6 clamps a cast socket to the face of the high parapet between the last two arches, its foot below the coping and
    # its collar a metre above. The photograph gives the same collar (12.0) and a head at about 15.2 m, a little lower than the sheet's 16.
    x = STAFF_X
    iron.tube([(x, STAFF_Y, HIGH + 0.9), (x, STAFF_Y, 15.20)], 0.030, "door", 10)
    iron.turned(x, STAFF_Y, [(0, 15.17), (0.06, 15.22), (0, 15.30)], "iron", 16)
    iron.turned(x, STAFF_Y, [(0, HIGH - 0.58), (0.02, HIGH - 0.55), (0.035, HIGH - 0.42), (0.085, HIGH - 0.34), (0.095, HIGH - 0.10), (0.095, HIGH + 0.10), (0.080, HIGH + 0.14),
                             (0.070, HIGH + 0.88), (0.10, HIGH + 0.92), (0.10, HIGH + 0.99), (0.062, HIGH + 1.03), (0.078, HIGH + 1.28), (0.034, HIGH + 1.34), (0, HIGH + 1.34)], "iron", 24)
    for z in (HIGH - 0.26, HIGH + 0.04):
        iron.cube(49.96, STAFF_Y - 0.13, z - 0.03, x + 0.02, STAFF_Y + 0.13, z + 0.03, "iron")

    upstairs(inner, wood, mats)
    mats.update(band=M.terrazzo("Dark terrazzo", "4d4238", ["2f2a26", "8d8475", "6b4a3a"]), rail=M.paint("Stair rail", "5b3a26", 0.3))

    objects = [b.make(mats) for b in (walls, trims, plinth, wood, panes, iron, floors, inner)]
    arredi.school(group, PT)
    return group, mats, objects


if __name__ == "__main__":
    build()
