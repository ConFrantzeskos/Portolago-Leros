"""Cinema Teatro of Portolago, Armando Bernabiti, 1936-1938 (the cinema half of register 17).

The hotel half is in hotel.py. x runs towards the hotel, y towards the bay, z = 0 is the footway at the drum.
This is the first drawing's sheet. survey.cinema() takes every point of it to the measured place, and the town
builds only the corrected one. deep(), out() and over() go the other way: they turn a length measured from the
front of the drum, from the axis or from the footway into the sheet's own.

Party line. The side wall towards the hotel is plain. Over the last 3.7 m it bends to follow the hotel's end wall,
and the back wall runs aslant, as surveyed. The portico is open at its end so that it runs on into the hotel's.

Sources
  A  Martinoli and Perotti, p. 251: ground plan by Bernabiti, with 15.00 m written along the hall.
  B  The same, p. 250: his drawing of the front at 1:50.
  C  The square from the sea front, late 1930s; the air photograph of 1940; a photograph of the front from the
     hotel's side after the raids (The Leros Way).
  D  Photographs of today, for the walls that still stand as built. The coping has since been raised by 0.65 m, the
     canopy shortened at both ends, the west grille lowered and the portico rebuilt a little lower.
  E  The restorers' survey of 1994: plans, sections and elevations (Pitsinos 2015).

What governs each part
  Outline, back wall and its windows, exits to the portico   E: 41.0 m long over the drum, 15.2 m wide. A gives the seating, the
                                                             orchestra space, the splayed proscenium and the stage
  Drum, portal, arch, coping                                 C and D, solved with their cameras: coping 10.8 m, portal 9.7. B
                                                             adds a carved frieze and a lettered band. No photograph shows them.
  Porch, its piers and steps, canopy, downpipes, grilles     C where they were altered since, D and E for the rest
  Side fields, street canopy, its exits, round windows       The side street about 1937, C (1940) and the survey of 1994. The
                                                             stone rim round the fields today and the frames of the exits are
                                                             later: neither shows before the war
  Portico                                                    E for its line, C for its south opening, D for its rhythm
  Colours                                                    C and D. The drum prints about 0.65 times as bright as the white
                                                             panel, with pale mottled stone trim, a darker plinth and a very
                                                             dark coping. The Politecnico di Torino thesis, p. 50, names cream
                                                             and red. Red paint still showed in 2002. Exact hues are inferred.

Inferred: every level inside, the slope of the hall floor, the balcony's rake and front (its edge is
set on the axis that A draws at y = 21.1), ceilings, wall lamps, curtains, seats, panelling, screen, ticket desk,
the round lights in the swing doors, posters (lettering inferred, no film named, as no source gives a bill),
exit door leaves, the roof and the width of the footway.
The roof and the side portico were destroyed in the war. They are separate objects named Lost.
"""

from math import asin, atan2, ceil, cos, hypot, pi, radians, sin, tan
import random

import bpy
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import transform, unary_union

import arredi
from kit import Body, Path, arch, casement, disc, light, pieces, rect, triangles
import materials as M
import rooms
import canon
import survey


def deep(s):
    """The sheet's y of a point s metres behind the foremost point of the drum, as measured."""
    return survey.along(survey.FRONT - s, [(b, a) for a, b in survey.DEPTH])


def out(w):
    """The sheet's x of a point w metres from the axis, as measured, towards the hotel."""
    return survey.along(survey.AXIS + w, [(b, a) for a, b in survey.ACROSS])


def over(z):
    """The sheet's z of a height measured above the footway."""
    return survey.along(z, [(b, a) for a, b in survey.RISE])


X0, X1, YN = -15.98, 0.10, -4.89         # street side, portico side and back
CX, CY, R = -7.94, 32.0, 8.04            # the drum
T = 0.60                                 # wall, from the plan
TOP, CAP = 11.46, 11.80                  # wall head and top of the coping
PL = 0.625                               # plinth: its top at 0.61 on the print of 1938, at 0.64 on the photograph after the raids
LAND = 0.60                              # landing and foyer, five risers of 12 cm
SIDE = CY - YN
S0 = SIDE + R * pi / 2                   # the middle of the front, measured along the outside
UP = 4.40                                # upper foyer (inferred)
PX, PY, PTOP = out(11.61), deep(7.62), over(4.41)         # outer faces and top of the portico
FOOT = -0.55                             # the foot of every wall, below the lowest pavement
PARTY = 4.94
STAGE, PROS, REAR = 1.05, 11.0, 29.45     # stage floor (inferred), face of the proscenium and rear wall of the hall, from the plan
DOOR_Y, DOOR_R = 29.80, 6.70             # centre and radius of the wall with the doors, from the plan and two photographs
LOW, TOPROW = 3.72, 5.12                 # balcony floor at the front and at the back (inferred)
BOOTH = 7.27                             # floor of the projection room behind the three lights (inferred)
PORTS = (-0.95, -0.35, 0.35, 0.95)       # openings for the projectors (inner pair) and the operators, from the axis (inferred)
PORT = 8.50                              # sill of those openings, which are 0.26 m square (inferred)
SCREEN = (5.40, 3.94, 7.70, 2.05)        # width, height, y of the face and z of the foot, 1.37 to 1 (inferred)
COURT = tuple((deep(s), 1.66) for s in (13.25, 15.84, 18.35, 20.87, 23.45))  # five exits to the portico: frames in the survey of 1994
HIGH = tuple(deep(s) for s in (15.70, 20.69, 25.69))    # windows over the portico, from a photograph of today and the survey
SILL, LIGHT, TALL = 4.86, 1.46, 2.06     # their sill, width and height
EXITS = deep(12.28), deep(24.05)         # the five exits to the street, the first and last edge
RIB = 0.40                               # the ribs between them
FIELD = (7.62, 29.20, 9.60, 0.075)       # the pale field on each long side: from, to, its top, and how far it lies back. The rim round it today is later
ROUND = ((32.13, 3.48), (32.13, 7.62))   # the two round windows to the street, 1.40 m across
ROOMS = ((38.27, 40.12), ((1.90, 3.17), (4.88, 6.10), (7.65, 8.87)))   # the dressing rooms' windows to the street
BACK = (11.70, 13.38), 0.92, ((1.23, 3.13), (4.15, 5.97), (6.99, 8.83))    # those at the back: two columns, measured from the street corner; the first has the door
GRILLE = 1.44, 0.32, 0.55                 # the pierced screens: sill, width, height, from the photograph taken after the raids
STOOP = 0.57                             # the landing outside that door

SITES = {"cinema": dict(site="17", **canon.place("cinema"),
                        plot=[(-17.35, -8.4), (0.05, -8.4), (0.05, 4.95), (5.1, 4.95), (5.1, 32.9), (2.8, 33.1), (1.1, 36.0), (-0.8, 38.9), (-3.6, 40.9), (-7.94, 41.9), (-12.0, 41.0), (-15.0, 38.9), (-17.0, 35.8), (-17.4, 32.2)],
                        street=[(-25.8, -7.0), (-18.1, -7.0), (-18.1, 32.2), (-25.8, 32.2)])}
MORNING = dict(day="1938-04-21", hour=8.6, sky="blue")
AFTER = dict(day="1938-03-21", hour=15.6, sky="blue")
VIEWS = {
    "front": dict(at=(-7.6, 61.0, 1.45), to=(-7.85, 32.0, 5.55), lens=29, **MORNING),
    "corner": dict(at=(-22.0, 63.0, 1.45), to=(-6.2, 32.0, 5.1), lens=29, **MORNING),
    "postcard": dict(at=(-37.1, 75.2, 1.45), to=(-4.0, 40.0, 4.9), lens=48, day="1938-06-21", hour=9.6, sky="high"),
    "portico": dict(at=(13.4, 50.6, 1.45), to=(-2.2, 30.0, 4.9), lens=26, **AFTER),
    "portal": dict(at=(-14.6, 58.0, 1.6), to=(-7.94, 40.0, 7.0), lens=62, **MORNING),
    "steps": dict(at=(-13.4, 46.4, 1.45), to=(-7.0, 38.4, 1.75), lens=40, **MORNING),
    "grille": dict(at=(3.4, 38.6, 1.5), to=(-0.2, 33.4, 1.55), lens=70, **AFTER),
    "walk": dict(at=(2.5, 30.6, 1.55), to=(2.05, 6.0, 1.75), lens=26, stops=0.5, **AFTER),
    "exits": dict(at=(-21.6, 34.2, 1.5), to=(-15.6, 21.0, 2.8), lens=30, **MORNING),
    "foyer": dict(at=(-11.9, 32.2, 2.15), to=(-3.2, 33.9, 2.58), lens=21, stops=3.0, warmth=-0.5, **MORNING),
    "hall": dict(at=(-9.2, 20.6, 1.85), to=(-7.5, 10.4, 3.7), lens=22, stops=4.0, warmth=-3.8, **MORNING),
    "balcony": dict(at=(-12.6, 28.9, 6.75), to=(-6.6, 10.4, 3.6), lens=22, stops=4.0, warmth=-3.8, **MORNING),
    "stage": dict(at=(-10.2, 10.6, 2.65), to=(-6.9, 29.0, 3.9), lens=20, stops=4.0, warmth=-3.8, **MORNING),
    "hero": dict(at=(-3.02, 35.55, 2.80), to=(-2.933, 34.586, 2.931), lens=34, level=False, focus=(5.6, 0.98), day="1938-04-21", hour=8.6, sky="blue"),
    "air": dict(at=(-34.0, 66.0, 27.0), to=(-7.0, 20.0, 3.0), lens=32, **MORNING),
}
SHOTS = [
    dict(shot="cinema-1-approach", site="cinema", light=dict(MORNING), keys=[
        (0, (-26.5, 71.5, 1.45), (-8.4, 33.0, 8.6), 27), (5, (-22.6, 66.2, 1.45), (-8.0, 36.0, 8.0), 27), (10, (-18.8, 61.0, 1.45), (-7.9, 39.0, 6.8), 27)]),
    dict(shot="cinema-2-steps", site="cinema", light=dict(MORNING), keys=[
        (0, (-11.6, 47.6, 1.55), (-7.4, 39.0, 2.1), 32), (4, (-9.9, 44.8, 1.60), (-7.5, 38.0, 2.1), 32), (8, (-8.6, 42.9, 1.85), (-7.6, 37.0, 2.15), 32)]),
    dict(shot="cinema-3-portico", site="cinema", light=dict(AFTER), keys=[
        (0, (2.35, 36.2, 1.6), (2.0, 20.0, 1.8), 26), (5, (2.25, 32.0, 1.6), (1.95, 14.0, 1.8), 26), (9, (2.15, 28.4, 1.6), (1.95, 8.0, 1.8), 26)]),
    dict(shot="cinema-4-foyer", site="cinema", light=dict(MORNING, exposure=3.0), keys=[
        (0, (-9.3, 34.9, 2.15), (-4.4, 33.9, 2.0), 21), (4, (-10.2, 33.4, 2.15), (-4.4, 35.4, 2.1), 21), (8, (-11.4, 31.9, 2.15), (-4.6, 36.2, 2.1), 21)]),
    dict(shot="cinema-5-hall", site="cinema", light=dict(MORNING, exposure=4.0), keys=[
        (0, (-7.94, 31.4, 2.15), (-7.94, 10.0, 3.0), 22), (5, (-7.94, 27.4, 2.08), (-7.94, 10.0, 3.3), 22), (10, (-7.94, 22.4, 1.92), (-7.94, 10.0, 4.0), 22)]),
]


# Small tools ----------------------------------------------------------------

def exits():
    """The five exits to the street, one list for the wall outside and the lining inside: the middle of each and its clear width."""
    clear = (abs(EXITS[1] - EXITS[0]) - 4 * RIB) / 5
    return [EXITS[0] + (clear / 2 + k * (clear + RIB)) * (1 if EXITS[1] > EXITS[0] else -1) for k in range(5)], clear


def pavement_at(e, n):
    """The portico's floor in measured metres. It runs on from the hotel's arcade without a step, as the first plan draws the two, and climbs 16 cm to
    its front, whose foot shows at the left edge of the photograph of 1944-49."""
    return -0.284 + 0.164 * min(max((n + 3.32) / 25.32, 0.0), 1.0)


def front(a):
    """Distance along the outside at an angle from the middle of the front. Positive angles turn towards the hotel."""
    return S0 - R * a


def west(y):
    return y - YN


def east(y):
    return SIDE + R * pi + CY - y


def polar(a, r, dy=0.0):
    return CX + r * sin(a), CY + dy + r * cos(a)


def roll(n0, n1, out, back, d=0.0, steps=10):
    """A half-round moulding between two offsets, with a tail running back into the wall. Points are (offset, depth)."""
    c, r = (n0 + n1) / 2, (n1 - n0) / 2
    pts = [(c - r * cos(pi * k / steps), d + out * sin(pi * k / steps)) for k in range(steps + 1)]
    return [(n0, back)] + pts + [(n1, back)]


def mould(b, path, line, section, mat, closed=False, step=0.28):
    """Run a moulding round an opening. line is walked clockwise as seen from outside, so that
    positive offsets in the section lie away from the opening. section is a list of (offset, depth)."""
    pts = list(line)
    full = []
    for p, q in zip(pts, pts[1:] + (pts[:1] if closed else [])):
        k = max(1, ceil(abs(q[0] - p[0]) / step))
        full += [(p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k) for i in range(k)]
    if not closed:
        full.append(pts[-1])
    n = len(full)
    way = []
    for i in range(n):
        p, q = full[i], full[(i + 1) % n]
        h = hypot(q[0] - p[0], q[1] - p[1]) or 1
        way.append((-(q[1] - p[1]) / h, (q[0] - p[0]) / h))
    poly = orient(Polygon(section))
    sec = list(poly.exterior.coords)[:-1]
    rings = []
    for i in range(n):
        a = way[i - 1] if i or closed else way[0]
        c = way[i] if i < n - 1 or closed else way[n - 2]
        k = 1 + a[0] * c[0] + a[1] * c[1]
        m = ((a[0] + c[0]) / k, (a[1] + c[1]) / k)
        rings.append([path.map(full[i][0] + m[0] * o, full[i][1] + m[1] * o, d) for o, d in sec])
    for i in range(n if closed else n - 1):
        p, q = rings[i], rings[(i + 1) % n]
        for j in range(len(sec)):
            k = (j + 1) % len(sec)
            b.face([p[j], p[k], q[k], q[j]], mat)
    if not closed:
        for i, flip in ((0, True), (n - 1, False)):
            a = way[0] if i == 0 else way[n - 2]
            for tri in triangles(poly):
                pts = [path.map(full[i][0] + a[0] * o, full[i][1] + a[1] * o, d) for o, d in tri]
                b.face(list(reversed(pts)) if flip else pts, mat)


def post(b, path, s, section, z0, z1, mat, side=1):
    """An upright moulding. section is a list of (offset along the wall, depth)."""
    b.slab(Polygon([tuple(path.map(s + side * o, 0, d))[:2] for o, d in section]).buffer(0), z0, z1, mat)


def frame_line(s, z, w, h):
    return [(s - w / 2, z), (s - w / 2, z + h), (s + w / 2, z + h), (s + w / 2, z)]


def ramp(b, x0, y0, x1, y1, z0, z1, mat, thick=0.12):
    """A floor that falls along y, z0 at y0 and z1 at y1."""
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]
    q = [(x, y, z - thick) for x, y, z in p]
    b.face(p, mat)
    b.face(q[::-1], mat)
    for i in range(4):
        j = (i + 1) % 4
        b.face([q[i], q[j], p[j], p[i]], mat)


def drape(b, p, q, z0, z1, mat, folds=8, deep=0.07, seed=1, flare=1.25):
    """A hanging curtain in soft uneven folds."""
    rnd = random.Random(seed)
    n = folds * 10
    ux, uy = q[0] - p[0], q[1] - p[1]
    h = hypot(ux, uy)
    nx, ny = -uy / h, ux / h
    phase = [rnd.uniform(-0.35, 0.35) for _ in range(folds + 1)]
    size = [rnd.uniform(0.7, 1.15) for _ in range(folds + 1)]
    levels = [z0, z0 + (z1 - z0) * 0.35, z0 + (z1 - z0) * 0.75, z1]
    wide = [flare, 1.08, 0.95, 0.8]
    rows = []
    for z, k in zip(levels, wide):
        row = []
        for i in range(n + 1):
            u = i / n
            f = u * folds
            j = min(int(f), folds - 1)
            sway = phase[j] * (1 - f + j) + phase[j + 1] * (f - j)
            o = deep * k * size[j] * sin(2 * pi * f + sway * (1.4 if z == z0 else 1))
            row.append((p[0] + ux * u + nx * o, p[1] + uy * u + ny * o, z))
        rows.append(row)
    for lo, hi in zip(rows, rows[1:]):
        for i in range(n):
            b.face([lo[i], lo[i + 1], hi[i + 1], hi[i]], mat)


def globe(b, x, y, z, r, mat, steps=24):
    b.turned(x, y, [(0, z - r)] + [(r * sin(pi * k / 14), z - r * cos(pi * k / 14)) for k in range(1, 14)] + [(0, z + r)], mat, steps)


def lamp(name, hexa, power):
    """Opal glass with a lamp behind it."""
    t = M.Tree(name)
    s = t.shader(M.srgb("f4eee0"), 0.18)
    s.inputs["Emission Color"].default_value = M.srgb(hexa)
    s.inputs["Emission Strength"].default_value = power
    return t.mat


def travertine(name, hexa="dccfb4", dark="a8967a", rough=0.62):
    """Pale stone with the veins and small pits that show in the postcard."""
    t = M.Tree(name)
    at = t.place()
    lie = t.add("ShaderNodeMapping")
    lie.inputs["Scale"].default_value = (0.9, 0.9, 6.0)
    t.link(at, lie.inputs[0])
    vein, cloud, pit = t.noise(lie, 1.7, 8, 0.68), t.noise(at, 1.3, 5, 0.6), t.noise(lie, 9.0, 5, 0.7)
    c = t.mix(M.srgb(hexa), M.srgb(dark), t.ramp(vein.outputs[0], 0.47, 0.88))
    c = t.mix(c, t.mix((0.88, 0.87, 0.85, 1), (1.07, 1.07, 1.06, 1), t.ramp(cloud.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    c = t.mix(c, M.shade(M.srgb(dark), 0.6), t.ramp(pit.outputs[0], 0.68, 0.86))
    s = t.shader(None, rough)
    t.links.new(c, s.inputs["Base Color"])
    down = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.links.new(t.ramp(pit.outputs[0], 0.62, 0.8), down.inputs[0])
    down.inputs[1].default_value = -1.0
    grain = t.noise(at, 120, 4, 0.7)
    t.link(t.bump(down.outputs[0], 0.5, 0.004, t.bump(grain.outputs[0], 0.12, 0.002)), s.inputs["Normal"])
    return t.mat


def velvet(name, hexa):
    t = M.Tree(name)
    at = t.place()
    n = t.noise(at, 30, 3)
    c = M.srgb(hexa)
    s = t.shader(None, 0.85)
    t.links.new(t.mix(M.shade(c, 0.8), M.shade(c, 1.12), n.outputs[0]), s.inputs["Base Color"])
    if "Sheen Weight" in s.inputs:
        s.inputs["Sheen Weight"].default_value = 0.6
        s.inputs["Sheen Tint"].default_value = M.srgb("d98a7a")
    return t.mat


def palette():
    return dict(
        wall=M.plaster("Drum render • cream", "d5c19b", grain=1.35, dust=0.35),
        white=M.plaster("White render", "efe8da", dust=0.35),
        inside=rooms.wall("Interior plaster"),
        hall=rooms.wall("Auditorium walls", "efe6d2"),
        soffit=rooms.wall("Soffit white", rooms.CEILING),
        coping=M.plaster("Oxide red coping", "7f3b2d", rough=0.78, dust=0),
        trim=travertine("Pale travertine"),
        plinth=travertine("Plinth stone", "a4906f", "77664d", 0.8),
        marble=M.surface("Step marble", "marble_01", "d9d2c4", 0.6, 0.35, 0.002, rough=0.38),
        tread=M.marble("Stair marble", ("e2dccf",), 0.24, keep=0.38, wear=0.12), rail=M.solid_walnut("Stair rail walnut"),
        pave=M.surface("Pavement slabs", "precast_stone_paving", "c6bba5", 0.6, 0.6, 0.006),
        kerb=M.stone("Kerb stone", "cdc3ae", "a99d86", rough=0.75),
        joinery=M.paint("Dark walnut joinery", "4a3020", 0.32),
        side=M.paint("Exit doors", "5a4330", 0.42),
        steel=M.paint("Steel lights", "33352f", 0.4, 0.3),
        brass=M.paint("Brass", "a88746", 0.26, 0.9),
        iron=M.paint("Cast iron", "2a2b2a", 0.45, 0.4),
        glass=M.glass(),
        opal=lamp("Opal glass", "ffdba6", 0.25),
        cove=lamp("Cove light", "ffe6c2", 9.0),
        sconce=lamp("Wall lamp", "ffe6c2", 3.0),
        polished=M.surface("Foyer stone", "marble_01", "e2d8c4", 0.55, 0.05, 0.001, rough=0.10),
        terrazzo=rooms.terrazzo("Foyer terrazzo", rough=0.16),
        roof=M.roofing("Roof screed"),
        tile=M.tiles("Portico tile", "d2c3a4", "b89c74", 0.20, 0.4),
        boards=M.boards("Stage boards", hexa="8a6440", rough=0.5),
        lino=rooms.oil("Hall linoleum", "a99574", 0.30),
        walnut=rooms.veneer("Walnut panelling", "a5835c"),
        velvet=velvet("Red velvet", "8a2f29"),
        drape=velvet("Lobby curtain", "cdbb95"),
        cream=velvet("Blind cloth", "b7a67e"),
        screen=M.plaster("Screen", "f1efe9", 0.95, 0.1, 0),
        black=M.paint("Black cloth", "0e0d0d", 0.95),
        ply=rooms.veneer("Seat plywood", "ba986c", 0.26),
        poster=M.paint("Poster ground", "d9cba8", 0.6), red=M.paint("Poster red", "a83a28", 0.6), blue=M.paint("Poster blue", "2f5672", 0.6),
        carpet=M.ground("Red runner", "7c2a22", "64201a", 140, 1.2, 0.003),
        night=M.paint("Stage dark", "2b2723", 0.95),
    )


# The front ------------------------------------------------------------------

def honeycomb(s, z, w, h, pitch=0.072, r=0.026):
    """The pierced screen that shows in the wartime photograph."""
    holes, row = [], 0
    y = z + 0.05
    while y < z + h - 0.03:
        x = s - w / 2 + 0.045 + (pitch / 2 if row % 2 else 0)
        while x < s + w / 2 - 0.03:
            holes.append(disc(x, y, r, 12))
            x += pitch
        y += pitch * 0.87
        row += 1
    return rect(s, z, w, h).difference(unary_union(holes))


PROUD = 0.025                                                    # the noses between the lights stand 0.10 m before the panel in 1938. Today's are nearly flush


def portal(trim, walls, wood, panes, path):
    """The tall panel over the canopy: rolled jambs, three lights and a round-headed door on to the canopy roof."""
    z0, sill, head, face, back = 4.50, 9.02, 10.26, -0.34, -0.72
    nose = [(1.13 + 0.14 * (1 - cos(pi / 2 * k / 6)), -0.125 + 0.14 * sin(pi / 2 * k / 6)) for k in range(7)]
    jamb = [(1.13, back)] + nose + [(1.50, 0.016), (1.725, 0.015), (1.73, 0.0)]
    jamb += [(1.765 - 0.033 * cos(pi * k / 6), 0.034 * sin(pi * k / 6)) for k in range(1, 6)] + [(1.80, 0.0), (1.803, -0.02), (1.856, -0.02)]
    jamb += [(1.955 - 0.097 * cos(pi * k / 10), 0.10 * sin(pi * k / 10)) for k in range(11)] + [(2.052, -0.02), (2.04, -0.02), (2.04, back)]
    for side in (1, -1):
        # Three lengths of stone, with the fine joints of the real one.
        for lo, hi in ((z0, 6.55), (6.553, 8.60), (8.603, head + 0.12)):
            post(trim, path, S0, jamb, lo, hi, "trim", side)
    cap = [(back, head), (0.0, head), (0.0, head + 0.09), (0.015, head + 0.09)]
    cap += [(0.015 + 0.13 * sin(pi * k / 12), 10.475 - 0.125 * cos(pi * k / 12)) for k in range(13)] + [(back, 10.60)]
    trim.profile(path, cap, "trim", S0 - 2.10, S0 + 2.10, step=1.5)
    white = box(S0 - 1.14, z0, S0 + 1.14, head + 0.02)
    lights = box(S0 - 0.93, sill, S0 + 0.93, head + 0.03)
    door = arch(S0, z0, 0.92, 2.26, 24)
    walls.panel(path, white.difference(lights).difference(door), face, back, "white", "inside", "trim", "trim", step=1.5)
    # Round-nosed mullions, and half rounds at the ends. In 1938 each throws a small shadow on the panel below its foot.
    for u in (-0.31, 0.31):
        post(trim, path, S0, [(u - 0.125, back), (u - 0.125, face - PROUD)] + [(u - 0.125 * cos(pi * k / 10), face - PROUD + 0.125 * sin(pi * k / 10)) for k in range(1, 10)] +
             [(u + 0.125, face - PROUD), (u + 0.125, back)], sill, head, "trim")
    for side in (1, -1):
        post(trim, path, S0, [(0.80, back), (0.80, face - PROUD)] + [(0.93 - 0.13 * cos(pi / 2 * k / 6), face - PROUD + 0.125 * sin(pi / 2 * k / 6)) for k in range(1, 7)] +
             [(0.93, back)], sill, head, "trim", side)
    for u in (-0.62 + 0.0025, 0, 0.62 - 0.0025):
        casement(wood, panes, path, S0 + u, sill + 0.01, 0.365, head - sill - 0.02, 1, 3, -0.62, "steel", frame=0.03, stile=0.028, muntin=0.018, depth=0.04)
    # Bullnosed surround of the door, then the door itself.
    line = [(S0 - 0.46, z0)] + [(S0 - 0.46 * cos(pi * k / 24), z0 + 2.26 + 0.46 * sin(pi * k / 24)) for k in range(25)] + [(S0 + 0.46, z0)]
    mould(trim, path, line, roll(-0.05, 0.115, 0.06, face - 0.02, face), "trim")
    mould(trim, path, line, [(-0.05, face - 0.02), (-0.05, face - 0.004), (0.0, face - 0.004), (0.0, back + 0.01), (-0.05, back + 0.01)], "trim")
    casement(wood, panes, path, S0, z0 + 0.06, 0.80, 2.20, 1, 1, -0.62, "joinery", head="arch", frame=0.045, stile=0.06, depth=0.05)
    wood.tube([path.map(S0 + 0.27, 5.50, -0.575), path.map(S0 + 0.27, 5.50, -0.54), path.map(S0 + 0.17, 5.50, -0.54)], 0.008, "brass", 8)


def canopy(trim, b, path):
    z0, z1, out, half = 4.34, 4.55, 1.56, 0.712 * R
    out_line = [(-0.03, z0), (0.70, z0), (0.70, z0 + 0.035), (0.78, z0 + 0.035), (0.78, z0), (out - 0.07, z0), (out - 0.07, z0 + 0.014), (out - 0.05, z0 + 0.014),
                (out - 0.05, z0), (out - 0.012, z0), (out, z0 + 0.012), (out, z1 - 0.012), (out - 0.012, z1), (-0.03, z1 + 0.045)]
    trim.profile(path, out_line, "trim", S0 - half, S0 + half, step=1.5)
    # The soffit is plaster on each side of the ring that the photographs show.
    b.block(path, S0 - half + 0.05, S0 + half - 0.05, z0 - 0.004, z0 + 0.01, 0.695, 0.02, "soffit", step=1.5)
    b.block(path, S0 - half + 0.05, S0 + half - 0.05, z0 - 0.004, z0 + 0.01, out - 0.075, 0.785, "soffit", step=1.5)
    for a in (-0.575, -0.345, -0.115, 0.115, 0.345, 0.575):
        x, y = polar(a, R + 1.12)
        trim.turned(x, y, [(0.062, z0 - 0.003), (0.062, z0 - 0.014), (0.085, z0 - 0.014), (0.092, z0 - 0.003)], "brass", 28)
        trim.turned(x, y, [(0, z0 - 0.012), (0.063, z0 - 0.009)], "opal", 28)
    for side in (1, -1):
        # The pipe that drains the canopy runs down to the pavement, as the photograph taken after the raids shows.
        s = front(side * 0.704)
        p = path.map(s, 0, 0.095)
        trim.tube([(p.x, p.y, -0.30), (p.x, p.y, z0)], 0.045, "wall", 14)
        for z in (0.95, 2.4, 3.9):
            trim.tube([(p.x, p.y, z), (p.x, p.y, z + 0.035)], 0.051, "wall", 14)
            q = path.map(s, 0, -0.02)
            trim.tube([(p.x, p.y, z + 0.017), (q.x, q.y, z + 0.017)], 0.012, "wall", 6)


CASE_Z = 1.98
HALF = 3.88                                                      # half the entrance, along the drum
K = 7.60 / 8.04                                                  # the drum as measured, against the sheet


def alcove(n=20):
    """One side of the porch in plan, from the jamb to the doors: a round recess of 0.85 m, from the survey of 1994."""
    line = [(3.42, 1.70), (3.18, 2.03)] + [(2.88 + 0.85 * sin(radians(158 - 168 * k / n)), 2.78 - 0.85 * -cos(radians(158 - 168 * k / n))) for k in range(1, n + 1)] + [(2.44, 3.60)]
    return [(w / K, CY + R - s / K) for w, s in line]


def case(side):
    """The line on the wall that a poster case hangs on, one each side of the doors."""
    mid, d = (CX + side * 3.62, 36.53), (0.72 * side, 0.694)
    return Path.poly([(mid[0] + d[0] * 0.5 * side, mid[1] + d[1] * 0.5 * side), (mid[0] - d[0] * 0.5 * side, mid[1] - d[1] * 0.5 * side)])


def porch(trim, walls, wood, panes, floors, path):
    """Two round-nosed piers, the landing, the curving side walls and the doors. The layout is the plan's."""
    half, head = HALF, 3.34
    line = [(S0 - half, 0.485), (S0 - half, head), (S0 + half, head), (S0 + half, 0.485)]
    mould(trim, path, line, roll(0.0, 0.15, 0.115, -0.02), "trim")
    trim.profile(path, [(-0.66, head), (-0.002, head), (-0.002, head + 0.13), (-0.66, head + 0.13)], "trim", S0 - half - 0.1, S0 + half + 0.1, step=1.5)
    for side in (1, -1):
        # The jamb runs back on the radius, then a rounded strip, as the plan and the photographs show.
        jamb = [(half, -0.002), (half + 0.125, -0.002), (half + 0.125, -0.62), (half + 0.62, -0.62), (half + 0.62, -1.02), (half - 0.02, -1.02)]
        jamb += [(half - 0.02 - 0.075 * sin(pi * k / 8), -0.90 - 0.12 * cos(pi * k / 8)) for k in range(1, 8)] + [(half - 0.02, -0.78), (half + 0.035, -0.76), (half + 0.035, -0.70), (half, -0.68)]
        post(trim, path, S0, jamb, 0.30, 3.50, "trim", side)
        post(trim, path, S0, [(half - 0.012, -0.62), (half - 0.012, 0.05)] + [(half + 0.0765 - 0.0885 * cos(pi * k / 8), 0.05 + 0.08 * sin(pi * k / 8)) for k in range(1, 8)] +
             [(half + 0.165, 0.05), (half + 0.165, -0.02), (half + 0.12, -0.02), (half + 0.12, -0.62)], -0.40, 0.62, "trim", side)
        # The nose of each pier is a half circle and its sides run straight back.
        a = side * 0.170
        ux, uy = sin(a), cos(a)
        ring = lambda e, r=7.78, d=0.28, b=0.215: Polygon([(CX + (r - d - e) * ux + (b + e) * uy, CY + (r - d - e) * uy - (b + e) * ux)] +
                                         [(CX + r * ux + (b + e) * cos(pi * k / 24) * uy + (b + e) * sin(pi * k / 24) * ux,
                                           CY + r * uy - (b + e) * cos(pi * k / 24) * ux + (b + e) * sin(pi * k / 24) * uy) for k in range(25)] +
                                         [(CX + (r - d - e) * ux - (b + e) * uy, CY + (r - d - e) * uy + (b + e) * ux)])
        trim.slab(ring(0.022), 0.40, 0.735, "trim")
        for lo, hi in ((0.735, 1.62), (1.622, 2.46), (2.462, head + 0.02)):
            trim.slab(ring(0.0), lo, hi, "trim")
    # Treads: one inside the opening, on which the piers stand, and three outside whose ends run straight back to the drum. The survey of 1994 draws the
    # three as parallel curves, each turning back to the drum on a wider corner than the one above it. Their half widths are the mean of that survey (4.14, 4.46, 4.81) and
    # the square's print of 1938 (4.22, 4.57, 4.84). On the photograph of 2012 the lowest one's end is under the pavement, which has risen there. The risers come from the survey of 1994. The pavement lies 7 cm lower than the sheet's zero here, so the first step is the tallest.
    def tread(r, top, chord=0.0, turn=0.12):
        w = (half - 0.004) / R
        near = min(r, R - 0.01)
        shape = Polygon([polar(-w + 2 * w * k / 60, near) for k in range(61)] + [polar(w - 2 * w * k / 60, 6.90) for k in range(61)])
        if chord:
            apron = Point(CX, CY).buffer(r, 120).intersection(box(CX - chord, CY + 2, CX + chord, CY + 20)).buffer(-turn, 12).buffer(turn, 12)
            shape = unary_union([shape.buffer(0.02), apron.difference(Point(CX, CY).buffer(R - 0.03, 120))])
        floors.slab(shape.buffer(-0.025), -0.40, top - 0.035, "marble")
        floors.slab(shape, top - 0.0349, top, "marble")
    floors.slab(landing().buffer(-0.022), -0.10, LAND - 0.035, "marble")
    floors.slab(landing(), LAND - 0.0349, LAND, "marble")
    tread(7.72 / K, 0.48, 3.47 / K, 0.02)
    tread(8.04 / K, 0.36, 4.18 / K, 0.20 / K)
    tread(8.36 / K, 0.24, 4.51 / K, 0.50 / K)
    tread(8.66 / K, 0.12, 4.82 / K, 0.82 / K)
    walls.slab(landing(0.1, 7.62), 3.44, 3.56, "soffit")
    # White side walls that sweep round to the doors.
    for side in (1, -1):
        pts = [(CX + side * u, y) for u, y in alcove()]
        cheek = Path.poly(pts if side > 0 else pts[::-1])
        walls.wall(cheek, 0.10, LAND - 0.05, 3.50, face="white", back="inside")
        trim.block(cheek, 0.4, cheek.length - 0.1, LAND, LAND + 0.12, 0.016, 0, "trim")
        # Glazed cases for the posters. arredi.py prints the bills, whose words are inferred and name no film.
        run = case(side)
        w, h, z, s = 0.80, 1.12, CASE_Z, 0.5
        board = rect(s, z, w, h)
        wood.panel(run, board.difference(rect(s, z + 0.045, w - 0.09, h - 0.09)), 0.075, -0.30, "joinery", "joinery", "joinery", "joinery")
        wood.panel(run, rect(s, z + 0.03, w - 0.06, h - 0.06), 0.030, 0.010, "cream", "cream", "cream", "cream")
        panes.panel(run, rect(s, z + 0.045, w - 0.09, h - 0.09), 0.062, 0.058, "glass", "glass", "glass", "glass")
    # The wall with the doors, a flat curve.
    turn = asin(2.55 / DOOR_R)
    back = Path(("arc", (CX, DOOR_Y), DOOR_R, 90 - turn * 180 / pi, 90 + turn * 180 / pi))
    mid = back.length / 2
    lo, hi, wide = LAND, 3.20, 1.74
    doors = [mid - 0.30 - wide / 2, mid + 0.30 + wide / 2]
    walls.wall(back, 0.30, LAND - 0.05, 4.05, [rect(s, lo - 0.1, wide, hi - lo + 0.1) for s in doors], face="white", back="hall", reveal="trim", step=2.0)
    post(trim, back, mid, [(-0.303, -0.12), (-0.303, 0.004)] + [(-0.24 * cos(pi * k / 16), 0.004 + 0.24 * sin(pi * k / 16)) for k in range(17)] + [(0.303, 0.004), (0.303, -0.12)], LAND, hi, "trim")
    post(trim, back, mid, [(-0.27, 0.0)] + [(-0.27 * cos(pi * k / 16), 0.27 * sin(pi * k / 16)) for k in range(17)], LAND, LAND + 0.13, "trim")
    post(trim, back, mid, [(-0.30, -0.302), (-0.30, -0.18), (0.30, -0.18), (0.30, -0.302)] + [(0.27 * cos(pi * k / 16), -0.302 - 0.27 * sin(pi * k / 16)) for k in range(17)], LAND, 4.03, "inside")
    outer = 0.30 + wide
    pier = [(outer - 0.003, -0.12), (outer - 0.003, 0.05)] + [(outer + 0.10 - 0.10 * cos(pi / 2 * k / 6), 0.05 + 0.10 * sin(pi / 2 * k / 6)) for k in range(1, 7)] + \
           [(outer + 0.27, 0.15), (outer + 0.27, 0.07), (outer + 0.30, 0.07)] + [(outer + 0.38 - 0.08 * cos(pi * k / 8), 0.07 + 0.07 * sin(pi * k / 8)) for k in range(1, 8)] + [(outer + 0.46, 0.07), (outer + 0.46, 0.0)]
    for side in (1, -1):
        post(trim, back, mid, pier, LAND, 3.45, "trim", side)
        post(trim, back, mid, [(outer - 0.008, -0.10), (outer - 0.008, 0.165), (outer + 0.48, 0.165), (outer + 0.48, 0.0)], LAND, LAND + 0.13, "trim", side)
    trim.profile(back, [(-0.12, hi - 0.003), (0.04, hi - 0.003)] + [(0.04 + 0.085 * sin(pi * k / 8), hi + 0.085 - 0.085 * cos(pi * k / 8)) for k in range(1, 8)] + [(0.04, hi + 0.17), (-0.12, hi + 0.17)], "trim", mid - outer, mid + outer, step=1.5)
    for s in doors:
        entrance_door(wood, panes, back, s, lo + 0.012, wide, hi - lo - 0.012)
    for x in (-2.0, 0, 2.0):
        y = 37.95 - 0.06 * x * x
        trim.turned(CX + x, y, [(0.0, 3.365), (0.13, 3.375), (0.16, 3.41), (0.17, 3.44)], "opal", 32)
        trim.turned(CX + x, y, [(0.165, 3.395), (0.185, 3.405), (0.185, 3.44)], "brass", 32)


def landing(back=0.0, nose=7.62):
    """Floor of the porch in plan, between the piers and the doors."""
    u, w = alcove() + [(2.4, 36.0)], (HALF + 0.05) / R
    shape = unary_union([Polygon([(CX + x, y) for x, y in u] + [(CX - x, y) for x, y in reversed(u)]).buffer(0),
                         Polygon([polar(-w + 2 * w * k / 40, nose) for k in range(41)] + [(CX + 3.3, 37.9), (CX - 3.3, 37.9)]).buffer(0)])
    return shape.difference(Point(CX, DOOR_Y).buffer(DOOR_R - 0.15 - back, 96))


def entrance_door(b, g, path, s, z, w, h, d=-0.15):
    """Two leaves of dark timber with three panes over a panel, as the foyer photograph shows."""
    f = 0.055
    b.panel(path, rect(s, z, w, h).difference(rect(s, z - 1, w - 2 * f, h - f + 1)), d + 0.05, d - 0.05, "joinery", "joinery", "joinery", "joinery", step=1)
    # A brass sill, so that no daylight comes in under the leaves
    b.panel(path, rect(s, z - 0.03, w - 2 * f, 0.044), d + 0.032, d - 0.032, "brass", "brass", "brass", "brass", step=1)
    lw, lh = (w - 2 * f) / 2, h - f
    for k in (-1, 1):
        c = s + k * lw / 2
        leaf = rect(c, z + 0.008, lw - 0.006, lh - 0.014)
        cut = [rect(c, z + 0.80 + i * (lh - 0.90) / 3, lw - 0.21, (lh - 0.90) / 3 - 0.075) for i in range(3)]
        low = rect(c, z + 0.23, lw - 0.21, 0.46)
        b.panel(path, leaf.difference(unary_union(cut + [low])), d + 0.024, d - 0.024, "joinery", "joinery", "joinery", "joinery", step=1)
        b.panel(path, low, d + 0.008, d - 0.008, "joinery", "joinery", "joinery", "joinery", step=1)
        b.panel(path, low.buffer(-0.05, join_style=2), d + 0.018, d - 0.018, "joinery", "joinery", "joinery", "joinery", step=1)
        for q in cut:
            g.panel(path, q.buffer(0.008, join_style=2), d + 0.0025, d - 0.0025, "glass", "glass", "glass", "glass", step=1)
        for e in (1, -1):
            off = d + e * 0.024
            b.panel(path, rect(c, z + 0.03, lw - 0.05, 0.13), max(off, off + e * 0.002), min(off, off + e * 0.002), "brass", "brass", "brass", "brass", step=1)
            u = c - k * (lw / 2 - 0.055)
            b.tube([path.map(u, z + 0.98, off), path.map(u, z + 0.98, off + e * 0.055), path.map(u, z + 1.42, off + e * 0.055), path.map(u, z + 1.42, off)], 0.011, "brass", 10)
        for q in (0.25, 1.2, 2.2):
            u = c + k * (lw / 2 + 0.003)
            b.tube([path.map(u, z + q, d + 0.03), path.map(u, z + q + 0.11, d + 0.03)], 0.009, "brass", 8)


# The sides ------------------------------------------------------------------

def exit_door(b, path, s, z, w, h, d=-0.16):
    """Two boarded leaves with a middle rail."""
    b.panel(path, rect(s, z, w, h).difference(rect(s, z - 1, w - 0.12, h - 0.06 + 1)), d + 0.05, d - 0.05, "side", "side", "side", "side")
    lw, lh = (w - 0.12) / 2, h - 0.06
    for k in (-1, 1):
        c = s + k * lw / 2
        leaf = rect(c, z + 0.01, lw - 0.006, lh - 0.016)
        wells = [rect(c, z + 0.18, lw - 0.20, 0.72), rect(c, z + 1.06, lw - 0.20, lh - 1.20)]
        b.panel(path, leaf.difference(unary_union(wells)), d + 0.022, d - 0.022, "side", "side", "side", "side")
        for q in wells:
            x0, y0, x1, y1 = q.bounds
            n = max(3, round((x1 - x0) / 0.11))
            for i in range(n):
                u0, u1 = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                b.panel(path, box(u0 + 0.0015, y0, u1 - 0.0015, y1), d + 0.010, d - 0.010, "side", "side", "side", "side")
    b.tube([path.map(s + 0.06, z + 1.02, d + 0.02), path.map(s + 0.06, z + 1.02, d + 0.06), path.map(s + 0.17, z + 1.02, d + 0.06)], 0.009, "brass", 8)
    b.panel(path, rect(s + 0.06, z + 0.92, 0.05, 0.20), d + 0.026, d + 0.02, "brass", "brass", "brass", "brass")


def sides(trim, walls, wood, panes, path):
    """Windows, exits, the street canopy and the pierced screens."""
    small = roll(0.0, 0.085, 0.045, -0.06)
    for s in (front(1.384), front(-1.384), east(31.05)):
        line = frame_line(s, *GRILLE)
        mould(trim, path, line, small, "trim", closed=True)
        walls.panel(path, honeycomb(s, *GRILLE), -0.07, -0.11, "trim", "trim", "trim", "trim", step=1)
    # High windows over the portico, shut and curtained for the pictures.
    for y in HIGH:
        s = west(y)
        line = frame_line(s, SILL, LIGHT, TALL)
        mould(trim, path, line, roll(0.0, 0.12, 0.05, -0.06, -0.05), "trim", closed=True)
        casement(wood, panes, path, s, SILL, LIGHT, TALL, 2, 4, -0.20, "joinery")
        a, c = path.map(s - LIGHT / 2 + 0.02, 0, -0.33), path.map(s + LIGHT / 2 - 0.02, 0, -0.33)
        # Between showings the curtains stand open and the hall is lit by the sky.
        for p, q in ((a, a.lerp(c, 0.17)), (c.lerp(a, 0.17), c)):
            drape(walls, (p.x, p.y), (q.x, q.y), SILL + 0.02, SILL + TALL - 0.02, "drape", 4, 0.03, int(y))
    for y, wide in COURT:
        s = west(y)
        line = [(u, z if z > 1 else -0.26) for u, z in frame_line(s, 0.10, wide, 2.62)[:4]]
        mould(trim, path, line, roll(0.0, 0.14, 0.06, -0.06, -0.05), "trim")
        exit_door(wood, path, s, 0.10, wide, 2.62, -0.24)
        trim.block(path, s - 0.80, s + 0.80, FOOT, 0.10, 0.02, -0.40, "marble")
    # Five exits to the street under one frame, with round-nosed ribs.
    middles, clear = exits()
    a, c = sorted(east(y) for y in EXITS)
    mould(trim, path, [(a, -0.10), (a, 2.85), (c, 2.85), (c, -0.10)], roll(0.0, 0.16, 0.07, -0.06, -0.05), "trim")
    rib = RIB
    for k, s in enumerate(sorted(east(y) for y in middles)):
        exit_door(wood, path, s, 0.13, clear, 2.70, -0.27)
        trim.block(path, s - clear / 2, s + clear / 2, -0.20, 0.13, -0.02, -0.40, "marble")
        if k < 4:
            u = s + clear / 2 + rib / 2
            post(trim, path, u, [(-rib / 2, -0.40), (-rib / 2, -0.17)] + [(-rib / 2 * cos(pi * j / 12), -0.17 + 0.15 * sin(pi * j / 12)) for j in range(1, 12)] + [(rib / 2, -0.17), (rib / 2, -0.40)], -0.20, 2.855, "trim")
    a, c = east(deep(9.62)), east(deep(26.58))
    z0, z1, reach = over(4.12), over(4.34), 1.35 / K
    trim.profile(path, [(-0.06, z0), (reach - 0.07, z0), (reach - 0.07, z0 + 0.014), (reach - 0.05, z0 + 0.014), (reach - 0.05, z0), (reach - 0.012, z0), (reach, z0 + 0.012),
                        (reach, z1 - 0.012), (reach - 0.012, z1), (-0.06, z1 + 0.04)], "trim", a, c)
    walls.block(path, a + 0.32, c - 0.32, z0 - 0.004, z0 + 0.01, reach - 0.32, 0.22, "soffit")
    # One lamp in the middle, as in the photograph of the street. Today there are several.
    p = path.map((a + c) / 2, 0, 0.72)
    trim.turned(p.x, p.y, [(0, z0 - 0.055), (0.12, z0 - 0.045), (0.17, z0 - 0.02), (0.18, z0 - 0.004)], "opal", 32)
    trim.turned(p.x, p.y, [(0.175, z0 - 0.028), (0.20, z0 - 0.02), (0.20, z0 - 0.004)], "brass", 32)
    # Stair and dressing rooms towards the back.
    for at in ROUND:
        line = porthole(*at, 0.70)[::-1]
        mould(trim, path, line, roll(0.0, 0.17, 0.05, -0.06), "trim", closed=True)
        x0, z0, x1, z1 = Polygon(line).bounds
        s, z = (x0 + x1) / 2, (z0 + z1) / 2
        cross = unary_union([box(s - 0.012, z - 2, s + 0.012, z + 2), box(s - 2, z - 0.012, s + 2, z + 0.012)])
        wood.panel(path, Polygon(line).difference(Polygon(porthole(*at, 0.655)).difference(cross)), -0.17, -0.22, "steel", "steel", "steel", "steel")
        panes.panel(path, Polygon(porthole(*at, 0.66)), -0.193, -0.197, "glass", "glass", "glass", "glass")
    for s, z, w, h in room_windows():
        line = frame_line(s, z, w, h)
        mould(trim, path, line, roll(0.0, 0.20, 0.05, -0.06), "trim", closed=True)
        trim.block(path, s - w / 2 - 0.12, s + w / 2 + 0.12, z - 0.09, z - 0.01, 0.10, -0.05, "trim")
        casement(wood, panes, path, s, z, w, h, 3 if w > 1.5 else 2, 3 if w > 1.5 else 4, -0.18, "joinery")
        p, q = path.map(s - w / 2 + 0.03, 0, -0.42), path.map(s + w / 2 - 0.03, 0, -0.42)
        drape(walls, (p.x, p.y), (q.x, q.y), z - 0.05, z + h + 0.01, "cream", 6, 0.03, int(s * 10 + z))
    # The door at the back, up four steps on a landing against the hotel's end.
    s, w, h = back_door()
    mould(trim, path, frame_line(s, STOOP, w, h), roll(0.0, 0.20, 0.06, -0.06), "trim")
    exit_door(wood, path, s, STOOP, w, h, -0.20)
    for k in range(4):
        walls.block(path, back_s(10.75 - 0.30 * k), back_s(10.75 - 0.30 * (k - 1)) if k else back_s(14.40), -0.2, STOOP * (4 - k) / 4, 1.15, -0.02, "trim")


def back_s(d):
    """Along the outside to a point on the back wall, d metres from the street corner, as measured."""
    return SIDE * 2 + R * pi + d * (X1 - X0) / 14.61


def porthole(s, z, r, n=48):
    """A round window of the street side, on the sheet."""
    return [(east(deep(s + r * cos(2 * pi * k / n))), over(z + r * sin(2 * pi * k / n))) for k in range(n)]


def room_windows():
    """Middle, sill, width and height of the dressing rooms' windows, on the sheet."""
    (a, c), rows = ROOMS
    side = [((east(deep(a)) + east(deep(c))) / 2, over(lo), east(deep(c)) - east(deep(a)), over(hi) - over(lo)) for lo, hi in rows]
    columns, wide, rows = BACK
    wide *= (X1 - X0) / 14.61
    return side + [(back_s(d), over(lo), wide, over(hi) - over(lo)) for d in columns for lo, hi in rows if (d, lo) != (columns[0], rows[0][0])]


def back_door():
    columns, wide, rows = BACK
    return back_s(columns[0]), wide * (X1 - X0) / 14.61, over(rows[0][1]) - STOOP


def portico(group):
    """The arcade towards the square, destroyed in the war and rebuilt here from the plan and the photographs."""
    b, t, f = Body("Lost • Side portico", group, 0.010), Body("Lost • Side portico stone", group, 0.004), Body("Lost • Side portico floor and roof", group)
    # In measured metres, let down on to the pavement by build(). The plinth, the front opening and its head are read from the photograph of 1944-49.
    laid, feet, stairs = Body("Lost • Side portico floor", group, 0.003), Body("Lost • Side portico feet", group, 0.012), Body("Lost • Side portico steps", group, 0.006)
    lie = lambda shape: transform(lambda x, y: survey.cinema(x, y, 0.0)[:2], shape)
    line = Path.poly([(PX, PARTY + 0.004), (PX, PY), (X1 - 0.01, PY)])
    at = lambda y: y - PARTY - 0.004
    n = line.at[1]
    bays = [(deep(c), deep(a)) for a, c in ((28.77, 32.60), (23.67, 27.73), (18.68, 22.66), (13.73, 17.72), (8.81, 12.73))]
    head = over(3.30)
    holes = [box(at(a), -1, at(c), head) for a, c in bays] + [box(n + PX - out(10.31), -1, n + PX - out(8.11), head)]
    b.wall(line, 0.64, FOOT, PTOP - 0.20, holes, face="white", back="white", reveal="white", ends=(0, 0))
    edge = [(-0.018, -0.66), (-0.018, 0.0)] + [(0.05 - 0.068 * cos(pi * k / 8), 0.055 * sin(pi * k / 8)) for k in range(1, 9)] + [(0.118, -0.02), (-0.004, -0.02), (-0.004, -0.66)]
    for h in holes:
        x0, _, x1, _ = h.bounds
        z0, z1 = (over(pavement_at(*survey.cinema(*line.map(x, 0, 0))[:2]) + 0.32) for x in (x0, x1))
        mould(t, line, [(x0, z0), (x0, head), (x1, head), (x1, z1)], edge, "trim")
    # Stone feet, one to each pier.
    solid = box(0, 0, line.length, 1).difference(unary_union(holes))
    for q in getattr(solid, "geoms", [solid]):
        x0, _, x1, _ = q.bounds
        lo = x0 - (0.03 if x0 > 0.1 else 0)
        hi = x1 + (0.03 if x1 < line.length - 0.1 else 0)
        s = [lo] + [n] * (lo < n < hi) + [hi]
        plan = [Polygon([tuple(line.map(a, 0, d))[:2] for a, d in ((u, 0.0), (v, 0.0), (v, -0.64), (u, -0.64))]) for u, v in zip(s, s[1:])]
        if len(plan) > 1:
            plan.append(box(PX - 0.64, PY - 0.64, PX, PY))
        feet.slab(lie(unary_union(plan)).buffer(0.09, join_style=2).intersection(lie(box(X1 + 0.01, PARTY + 0.004, PX + 1, PY + 1))), FOOT, 0.34, "trim")
    c = PTOP - 0.10
    t.profile(line, [(-0.66, PTOP - 0.20), (0.02, PTOP - 0.20)] + [(0.02 + 0.10 * sin(pi * k / 10), c - 0.10 * cos(pi * k / 10)) for k in range(1, 10)] + [(0.02, PTOP), (-0.66, PTOP)], "trim")
    inner = box(X1, PARTY + 0.004, PX - 0.64, PY - 0.64)
    f.slab(inner.buffer(0.01, join_style=2), 3.34, 3.50, "soffit")
    f.slab(inner.buffer(0.01, join_style=2), 3.90, 4.02, "roof", side="roof")
    for y in [(bays[k][1] + bays[k + 1][0]) / 2 for k in range(4)]:
        b.cube(X1 + 0.002, y - 0.16, 3.10, PX - 0.63, y + 0.16, 3.36, "white")
    # Tiles inside a stone margin, level with the pavement outside.
    floor, margin = box(X1, PARTY + 0.004, PX - 0.02, PY - 0.02), box(X1 + 0.26, PARTY - 1, PX - 0.68, PY - 0.68)
    TILED["cinema"] = lie(floor), pavement_at
    laid.slab(lie(floor.intersection(margin)), -0.25, 0.0, "tile")
    laid.slab(lie(floor.difference(margin)), -0.25, 0.0, "marble")
    # The hall lies higher. Two steps lead up to the sill of each exit: inferred.
    e = survey.cinema(X1, 0, 0)[0]
    for y, wide in COURT:
        n = survey.along(y, survey.DEPTH)
        g = pavement_at(e, n)
        for k in (1, 2):
            steps = box(e - 0.02, n - 0.80 - 0.10 * (3 - k), e + 0.30 * (3 - k), n + 0.80 + 0.10 * (3 - k))
            f_ = g + (0.0985 - g) * k / 3
            stairs.slab(steps, FOOT + 0.05, f_, "marble")
    for a, c in bays:
        x, y = (X1 + PX - 0.64) / 2, (a + c) / 2
        t.tube([(x, y, 3.34), (x, y, 3.05)], 0.008, "brass", 8)
        t.turned(x, y, [(0.05, 3.06), (0.055, 3.03), (0.03, 3.0)], "brass", 20)
        globe(t, x, y, 2.90, 0.13, "opal")
    return [b, t, f], [laid, feet, stairs]


def roof(group):
    b = Body("Lost • Roof", group, 0.004)
    ring = Polygon([(X0 + T, YN + T), (X1 - T, YN + T), (X1 - T, CY)] + [polar(pi / 2 - pi * k / 72, R - T) for k in range(1, 72)] + [(X0 + T, CY)]).buffer(0.01, join_style=2)
    # Nearly flush with the coping and quite bare, as the air photograph of 1940 shows it.
    b.slab(ring, 11.46, 11.60, "roof", under="night")
    b.slab(ring.difference(ring.buffer(-0.30, join_style=1)), 11.6001, 11.66, "roof")
    return [b]


# Inside ---------------------------------------------------------------------

def hall_floor(y):
    """The floor falls towards the stage, as the description says. The fall itself is inferred."""
    return 0.05 + 0.55 * max(0.0, min(1.0, (y - 14.0) / (REAR - 14.0)))


def seat(b, x, y, z, up, rnd):
    """A tip-up plywood chair facing the stage. x is its middle, y the back."""
    w, g = 0.529, 10                                             # the back all but fills the space between two standards, 6 mm clear at either side
    rows = []
    for zz, dy, cut in ((0.44, 0.0, 0.0), (0.55, 0.013, 0.0), (0.66, 0.030, 0.0), (0.77, 0.052, 0.0), (0.845, 0.069, 0.0), (0.872, 0.0755, 0.008), (0.886, 0.079, 0.022), (0.892, 0.0805, 0.040)):
        half = (w - 0.04) / 2 - cut
        rows.append([(x + half * (2 * i / g - 1), y + dy + 0.035 * (1 - (half / (w / 2 - 0.02) * (2 * i / g - 1)) ** 2), z + zz) for i in range(g + 1)])
    for off in (0.0, 0.014):
        for lo, hi in zip(rows, rows[1:]):
            for i in range(g):
                q = [lo[i], lo[i + 1], hi[i + 1], hi[i]]
                q = [(a, c + off, e) for a, c, e in q]
                b.face(q if off == 0 else q[::-1], "ply")
    top = rows[-1]
    for i in range(g):
        b.face([(top[i][0], top[i][1], top[i][2]), (top[i + 1][0], top[i + 1][1], top[i + 1][2]), (top[i + 1][0], top[i + 1][1] + 0.014, top[i + 1][2]), (top[i][0], top[i][1] + 0.014, top[i][2])], "ply")
    for lo, hi in zip(rows, rows[1:]):                           # the two edges
        for i, turned in ((0, True), (g, False)):
            q = [lo[i], (lo[i][0], lo[i][1] + 0.014, lo[i][2]), (hi[i][0], hi[i][1] + 0.014, hi[i][2]), hi[i]]
            b.face(q[::-1] if turned else q, "ply")
    # Two iron lugs cast on each standard reach in behind the back, and two bolts go through each.
    for k in (-1, 1):
        for zz, dy in ((0.565, 0.0155), (0.795, 0.0575)):
            a, c = x + k * 0.2508, x + k * 0.196
            deep = lambda q: y + dy + 0.0142 + 0.035 * (1 - ((q - x) / (w / 2 - 0.02)) ** 2)
            plate = [(a, deep(a), z + zz - 0.022), (c, deep(c), z + zz - 0.016), (c, deep(c), z + zz + 0.016), (a, deep(a), z + zz + 0.022)]
            back = [(p, q + 0.004, r) for p, q, r in plate]
            b.face(plate if k > 0 else plate[::-1], "iron")
            b.face(back[::-1] if k > 0 else back, "iron")
            for i in range(4):
                j = (i + 1) % 4
                b.face([plate[i], back[i], back[j], plate[j]] if k > 0 else [plate[j], back[j], back[i], plate[i]], "iron")
            for q in (0.236, 0.210):
                at = x + k * q
                b.tube([(at, deep(at) + 0.003, z + zz), (at, deep(at) + 0.0072, z + zz)], 0.0055, "iron", 8)
                b.tube([(at, deep(at) - 0.0165, z + zz), (at, deep(at) - 0.0136, z + zz)], 0.0060, "iron", 10)
        b.tube([(x + k * 0.2515, y - 0.050, z + 0.418), (x + k * 0.216, y - 0.050, z + 0.418)], 0.0105, "iron", 14)      # the pin the seat tips on
    run = Path.poly([(x - 0.238, y), (x + 0.238, y)])
    if up:
        b.profile(run, [(0.035, z + 0.43), (0.055, z + 0.43), (0.115, z + 0.78), (0.10, z + 0.80), (0.09, z + 0.78)], "ply")
    else:
        b.profile(run, [(0.02, z + 0.405), (0.36, z + 0.43), (0.385, z + 0.425), (0.39, z + 0.44), (0.36, z + 0.45), (0.02, z + 0.425)], "ply")
    for k in (-1, 1):                                            # an iron cheek at each end of the seat takes the pin
        cheek = Path.poly([(x + k * 0.232, y + 0.10), (x + k * 0.232, y - 0.42)])
        cut = [(0.118, 0.395), (0.185, 0.400), (0.190, 0.52), (0.176, 0.56), (0.158, 0.52), (0.130, 0.435)] if up else [(0.128, 0.398), (0.300, 0.412), (0.360, 0.418), (0.355, 0.424), (0.170, 0.436), (0.128, 0.432)]
        b.panel(cheek, Polygon([(p, q + z) for p, q in cut]), 0.004, -0.004, "iron", "iron", "iron", "iron")


def standard(b, x, y, z):
    """The cast-iron end that carries two chairs, with its wooden arm."""
    run = Path.poly([(x, y + 0.10), (x, y - 0.42)])
    side = Polygon([(0.02, 0), (0.34, 0), (0.34, 0.025), (0.22, 0.05), (0.19, 0.22), (0.26, 0.38), (0.36, 0.58), (0.36, 0.62), (0.10, 0.62), (0.08, 0.90), (0.03, 0.90), (0.10, 0.45), (0.12, 0.20), (0.10, 0.05), (0.02, 0.025)])
    b.panel(run, Polygon([(p, q + z) for p, q in side.exterior.coords[:-1]]), 0.012, -0.012, "iron", "iron", "iron", "iron")
    b.cube(x - 0.024, y - 0.30, z + 0.62, x + 0.024, y - 0.0, z + 0.645, "ply")


def rows_of(b, ys, level, blocks, rnd):
    for y in ys:
        z = level(y)
        for x0, count in blocks:
            for k in range(count + 1):
                standard(b, x0 + 0.525 * k, y, z)
            for k in range(count):
                seat(b, x0 + 0.525 * (k + 0.5), y, z, rnd.random() < 0.72, rnd)


def band(b, inner, outer, z0, z1, mat):
    """An upright wall between two lines in plan, with its own foot and head at every point."""
    turn = Polygon([*inner, *reversed(outer)]).exterior.is_ccw
    rows = [[(*p, a), (*q, a), (*q, c), (*p, c)] for p, q, a, c in zip(inner, outer, z0, z1)]
    put = lambda f, flip: b.face(f[::-1] if flip else f, mat)
    for r, t in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            put([r[i], r[j], t[j], t[i]], turn)
    put(rows[0], not turn)
    put(rows[-1], turn)


# The stair of the plan in half: distances from the axis, and y. It leaves the foyer at A to B and climbs to the drum.
SA, SB, SC, TURN = (2.65, 35.40), (4.10, 34.35), (4.72, 35.20), 0.975
WELL, HEAD_Y, RISERS = 5.70, 31.10, 23


def stair_shapes():
    """Plan of every tread for the half with positive distances. Yields (number, polygon)."""
    h = hypot(SC[0] - SB[0], SC[1] - SB[1])
    ex, ey = (SC[0] - SB[0]) / h, (SC[1] - SB[1]) / h
    go = lambda p, t: (p[0] + ex * t, p[1] + ey * t)
    ro = R - T + 0.01
    newel = (SB[0] + ey * 0.06, SB[1] - ex * 0.06)
    start = (SA[0] - (SB[0] - SA[0]) * 0.10, SA[1] - (SB[1] - SA[1]) * 0.10)
    ahead = Polygon([go(SA, 0.0), go(SB, 0.0), go(newel, 0.0), go((SB[0] + 3 * ey, SB[1] - 3 * ex), 0.0), go((SB[0] + 3 * ey, SB[1] - 3 * ex), -3), go((SA[0] - 3 * ey, SA[1] + 3 * ex), -3), go((SA[0] - 3 * ey, SA[1] + 3 * ex), 0.0)])
    for k, off in ((1, 0.58), (2, 0.29)):
        body = LineString([start, newel]).buffer(off, 24)
        yield k, unary_union([body.intersection(ahead), Point(newel).buffer(off, 24).difference(Polygon([go(SA, -0.01), go(SB, -0.01), go(SB, 2), go(SA, 2)]))])
    for k in range(3, 6):
        yield k, Polygon([go(SA, 0.27 * (k - 3)), go(SB, 0.27 * (k - 3)), go(SB, 0.27 * (k - 2)), go(SA, 0.27 * (k - 2))])
    t, end = 0.0, go(SA, 0)
    while hypot(end[0], end[1] - CY) < ro:
        t += 0.01
        end = go(SA, t)
    a0 = atan2(end[0], end[1] - CY)
    arc = [(ro * sin(a0 + (TURN - a0) * i / 12), CY + ro * cos(a0 + (TURN - a0) * i / 12)) for i in range(13)]
    yield 6, Polygon([go(SA, 0.81), *arc, SC, go(SB, 0.81)])
    step = (pi / 2 - TURN) / 13
    at = lambda a, r: (r * sin(a), CY + r * cos(a))
    for k in range(7, 20):
        a = TURN + step * (k - 7)
        yield k, Polygon([at(a, WELL - 0.02), at(a, ro), at(a + step / 2, ro), at(a + step, ro), at(a + step, WELL - 0.02), at(a + step / 2, WELL - 0.02)])
    for k in range(20, 23):
        y = CY - 0.30 * (k - 20)
        yield k, box(WELL - 0.02, y - 0.30, ro, y)


def rail(b, inner, outer, tops, wide=0.205, high=0.074, r=0.026):
    """A handrail with rounded edges on top of a parapet, given by the parapet's two faces and its height. It is mitred where the parapet turns a
    corner. Every point carries its way along the rail, for the grain."""
    inner, outer, tops = (np.array(x, float) for x in (inner, outer, tops))
    mid = (inner + outer) / 2
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(mid, axis=0).T))])
    t = np.linspace(0, s[-1], int(s[-1] / 0.035) + 1)
    turn = np.abs(np.diff(np.arctan2(*np.diff(mid, axis=0).T[::-1])))
    turn = np.minimum(turn, 2 * pi - turn)
    for c, w in zip(s[1:-1][turn > 0.2], turn[turn > 0.2]):              # a sharp corner has a ring of its own, and none so near that it would cross the mitre
        t = np.sort(np.append(t[np.abs(t - c) > (wide / 2 + 0.01) * tan(w / 2) + 0.015], c))
    lay = lambda p: np.stack([np.interp(t, s, p[:, k]) for k in range(p.shape[1])], 1)
    p, across = lay(mid), lay((outer - inner) / 0.15)
    # The knees of its rise are eased out over a hand's breadth; the ends stay.
    w = np.linspace(-0.3, 0.3, 61)
    even = lambda u: np.where(u < 0, 2 * tops[0] - np.interp(-u, s, tops), np.where(u > s[-1], 2 * tops[-1] - np.interp(2 * s[-1] - u, s, tops), np.interp(u, s, tops)))
    k = np.exp(-(w / 0.06) ** 2 / 2)
    z = (even(t[:, None] + w[None]) * k).sum(1) / k.sum()
    q = np.column_stack([p, z])
    across = np.column_stack([across, np.zeros(len(q))])
    way = np.gradient(q, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    up = np.tile((0.0, 0.0, 1.0), (len(q), 1))
    a, c = wide / 2 - r, high / 2 - r
    oval = [(x + r * cos(w), y + r * sin(w)) for x, y, w0 in ((a, c, 0), (-a, c, 90), (-a, -c, 180), (a, -c, 270)) for w in [radians(w0 + 15 * k) for k in range(7)]]
    girth = np.concatenate([[0], np.cumsum([hypot(oval[(k + 1) % 28][0] - oval[k][0], oval[(k + 1) % 28][1] - oval[k][1]) for k in range(28)])])
    rings = []
    nose = [(-0.052 * sin(pi / 2 * k / 7), cos(pi / 2 * k / 7)) for k in range(7, 0, -1)]                 # how far out before the end, and how full there
    for back, full in nose:
        rings.append((q[0] + way[0] * back, across[0], up[0], max(full, 0.02), back))
    rings += [(q[i], across[i], up[i], 1.0, t[i]) for i in range(len(q))]
    made = [[o + e * u * (0.35 + 0.65 * full if full < 1 else 1) * (full if full < 0.05 else 1) + n * (v * full + high / 2 - 0.016) for u, v in oval] for o, e, n, full, _ in rings]
    for m in range(len(made) - 1):
        for k in range(28):
            n = (k + 1) % 28
            f, g = [made[m][k], made[m][n], made[m + 1][n], made[m + 1][k]], [(rings[m][4], girth[k]), (rings[m][4], girth[k + 1]), (rings[m + 1][4], girth[k + 1]), (rings[m + 1][4], girth[k])]
            b.face(f, "rail", g)
    b.face(made[0][::-1], "rail", [(rings[0][4], girth[k]) for k in range(28)][::-1])
    b.face(made[-1], "rail", [(rings[-1][4], girth[k]) for k in range(28)])


def foyer(b, wood, floors, panes):
    """The round hall of the theatre with its two stairs, and the room over it. The plan gives the layout, the levels are inferred."""
    ro = R - T
    drum = unary_union([Point(CX, CY).buffer(ro + 0.01, 90), box(X0 + T - 0.01, REAR + 0.1, X1 - T + 0.01, CY)]).intersection(box(-30, REAR + 0.1, 10, 60))
    oval = unary_union([Point(CX, CY).buffer(WELL - 0.10, 90), box(CX - WELL + 0.10, REAR + 0.1, CX + WELL - 0.10, CY)]).intersection(box(-30, REAR + 0.1, 10, 60))
    stairs = [(k, p) for k, p in stair_shapes()]
    flip = lambda p, side: Polygon([(CX + side * x, y) for x, y in p.exterior.coords]).buffer(0)
    solid = unary_union([flip(p, side) for side in (1, -1) for k, p in stairs if k > 2])
    room = oval.difference(Point(CX, DOOR_Y).buffer(20).difference(Point(CX, DOOR_Y).buffer(DOOR_R - 0.15, 96)).intersection(box(CX - 2.62, 34, CX + 2.62, 50))).difference(solid)
    room = room.difference(unary_union([Polygon([(CX + s * 2.55, 35.75), (CX + s * 2.7, 35.3), (CX + s * 4.4, 37.7), (CX + s * 2.6, 38.5)]) for s in (1, -1)]))
    room = max(getattr(room, "geoms", [room]), key=lambda g: g.area)
    floors.slab(room, LAND - 0.20, LAND, "polished")
    # The plan draws a mat with a raised edge before the door of the hall.
    floors.slab(box(CX - 0.97, 30.78, CX + 0.97, 31.36), LAND, LAND + 0.010, "carpet")
    # The wall to the hall, its one doorway, and the openings for the projectors above.
    line = Path.poly([(X1 - T + 0.02, REAR + 0.30), (X0 + T - 0.02, REAR + 0.30)])
    mid = CX - X0 - T + 0.02
    ports = [rect(mid + o, PORT, 0.26, 0.26) for o in PORTS]
    up = [rect(mid + k * 6.45, TOPROW, 1.10, 2.20) for k in (-1, 1)]
    b.wall(line, 0.30, LAND - 0.3, 10.3, [rect(mid, LAND - 0.2, 2.0, 2.85)] + ports + up, face="inside", back="hall", reveal="trim")
    for k in (-1, 1):
        # Flanking half columns, and the stepped blocks in the two corners.
        x = CX + k * 1.55
        nose = [(x + 0.40 * cos(pi * i / 20), REAR + 0.52 + 0.33 * sin(pi * i / 20)) for i in range(21)]
        b.slab(Polygon([(x + 0.40, REAR + 0.29)] + nose + [(x - 0.40, REAR + 0.29)]), LAND, 4.03, "trim")
        b.slab(Polygon([(x + 0.43, REAR + 0.29)] + [(x + 0.43 * cos(pi * i / 20), REAR + 0.52 + 0.36 * sin(pi * i / 20)) for i in range(21)] + [(x - 0.43, REAR + 0.29)]), LAND, LAND + 0.13, "trim")
        q = [(5.62, REAR + 0.29), (5.62, REAR + 0.80), (4.86, REAR + 0.80), (4.70, REAR + 0.75), (4.60, REAR + 0.62), (4.52, REAR + 0.45), (4.50, REAR + 0.29)]
        b.slab(Polygon([(CX + k * u, y) for u, y in q]).buffer(0), LAND, 4.03, "inside")
        # Vestibule: two hollow curves run into the hall and end in round columns.
        curve = [(0.97 + 1.13 * (1 - sin(pi / 2 * i / 14)), REAR + 0.005 - 1.13 * (1 - cos(pi / 2 * i / 14))) for i in range(15)] + [(0.97, 28.12)]
        inner = [(0.90, REAR + 0.005 - (REAR + 0.005 - 28.12) * i / 15) for i in range(16)]
        band(b, [(CX + k * u, y) for u, y in inner], [(CX + k * u, y) for u, y in curve], [0.3] * 16, [3.34] * 16, "hall")
        b.turned(CX + k * 1.17, 27.97, [(0, 0.35), (0.30, 0.35), (0.30, 3.40), (0, 3.40)], "trim", 44)
        for z in (hall_floor(28) + 0.0, hall_floor(28) + 0.12):
            b.turned(CX + k * 1.17, 27.97, [(0.30, z), (0.318, z), (0.318, z + 0.05), (0.30, z + 0.06)], "brass", 44)
        # The swing leaves, standing open.
        leaf = Path.poly([(CX + k * 0.885, 28.18), (CX + k * 0.80, 29.03)]) if k < 0 else Path.poly([(CX + k * 0.80, 29.03), (CX + k * 0.885, 28.18)])
        wood.panel(leaf, rect(0.427, LAND + 0.012, 0.85, 2.44).difference(disc(0.427, LAND + 1.55, 0.17, 36)), 0.022, -0.022, "walnut", "walnut", "walnut", "walnut")
        panes.panel(leaf, disc(0.427, LAND + 1.55, 0.175, 36), 0.003, -0.003, "glass", "glass", "glass", "glass")
        for d in (0.024, -0.024):
            wood.panel(leaf, disc(0.427, LAND + 1.55, 0.20, 36).difference(disc(0.427, LAND + 1.55, 0.165, 36)), max(d, d * 0.8), min(d, d * 0.8), "brass", "brass", "brass", "brass")
            wood.panel(leaf, rect(0.427, LAND + 0.03, 0.80, 0.20), max(d, d * 0.8), min(d, d * 0.8), "brass", "brass", "brass", "brass")
    floors.slab(box(CX - 0.97, 28.10, CX + 0.97, REAR + 0.12), LAND - 0.2, LAND, "terrazzo")
    b.slab(box(CX - 1.6, 28.05, CX + 1.6, REAR + 0.30), 3.24, 3.36, "soffit")
    b.cube(CX - 0.93, 28.10, 3.05, CX + 0.93, 28.22, 3.30, "hall")
    # Stairs.
    rise = (UP - LAND) / RISERS
    for side in (1, -1):
        for k, p in stairs:
            z = LAND + rise * k
            q = flip(p, side)
            if q.is_empty:
                continue
            floors.slab(q, z - 0.035, z, "tread")
            # The tread stands out over its riser, so that each step has its own line of shade; at the sides the riser still runs into the wall.
            before = unary_union([flip(o, side) for j, o in stairs if j == k - 1])
            base = q.difference(q.boundary.intersection(before.buffer(0.004)).buffer(0.028, cap_style="flat")) if not before.is_empty else q
            base = max(pieces(base), key=lambda g: g.area)
            floors.slab(base, LAND if k < 7 else z - rise - 0.20, z - 0.035, "tread" if k < 7 else "inside")
        x0, x1 = sorted((CX + side * (WELL - 0.15), CX + side * (ro + 0.005)))
        floors.slab(box(x0, REAR + 0.29, x1, HEAD_Y), UP - 0.16, UP, "tread", under="soffit")
        # The solid balustrade.
        h = hypot(SC[0] - SB[0], SC[1] - SB[1])
        ex, ey = (SC[0] - SB[0]) / h, (SC[1] - SB[1]) / h
        pts = [(SB[0] + ex * t, SB[1] + ey * t, 3 + t / 0.27, (ey, -ex)) for t in (-0.03, 0.0, 0.15, 0.27, 0.36, 0.45, 0.54, 0.62, 0.70, 0.76, 0.81)]
        i = len(pts)                                                      # the corner, where the straight flight meets the round one
        pts += [(WELL * sin(a), CY + WELL * cos(a), 6 + (a - TURN) / ((pi / 2 - TURN) / 13), (-sin(a), -cos(a))) for a in [TURN + 0.012 + (pi / 2 - TURN - 0.012) * i / 26 for i in range(27)]]
        pts += [(WELL, y, 19 + (CY - y) / 0.30, (-1, 0)) for y in (31.7, 31.4, HEAD_Y, 30.6, REAR + 0.29)]
        out, inn, top = [], [], []
        for x, y, n, (nx, ny) in pts:
            w = 0.15
            out.append((CX + side * x, y))
            inn.append((CX + side * (x + nx * w), y + ny * w))
            top.append(LAND + rise * min(n, 23) + 0.86)
        # At the corner the two faces meet in a mitre.
        corner = (SC[0] + 0.02, SC[1] - 0.24)
        inn[i] = (CX + side * corner[0], corner[1])
        inn[i - 1] = (CX + side * (corner[0] - ex * 0.05), corner[1] - ey * 0.05)
        # The top runs level through the corner and is ramped down and up on either side of it, so that the two rails meet at one height.
        way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff((np.array(out) + np.array(inn)) / 2, axis=0).T))])
        way, was = way - way[i], np.array(top)
        top = [float(t) if abs(w) > 0.52 else float(np.interp(w, (-0.52, -0.15, 0.15, 0.52), (np.interp(-0.52, way, was), was[i], was[i], np.interp(0.52, way, was)))) for w, t in zip(way, was)]
        band(b, inn, out, [LAND] * len(pts), [min(t, 4.03) for t in top], "inside")
        n = next(i for i, t in enumerate(top) if t > 4.03)
        band(b, inn[:n + 1], out[:n + 1], [4.0301] * (n + 1), [UP + 0.92] * (n + 1), "inside")
        band(b, inn[n:], out[n:], [4.0301] * (len(pts) - n), [UP + 0.92] * (len(pts) - n), "inside")
        # Walnut rail along the top, worked from the solid: it follows the stair in one easy line and ends in a rounded nose.
        keep = [i for i in range(len(pts)) if top[i] < 3.98]
        rail(wood, [inn[i] for i in keep], [out[i] for i in keep], [top[i] for i in keep])
        # The wall between the stair and the porch.
        p, t = SA, 0.0
        while hypot(p[0], p[1] - CY) < ro:
            t += 0.01
            p = (SA[0] + ex * t, SA[1] + ey * t)
        a, c = (CX + side * SA[0], SA[1]), (CX + side * p[0], p[1])
        band(b, [a, c], [(a[0] - side * ey * 0.10, a[1] + ex * 0.10), (c[0] - side * ey * 0.10, c[1] + ex * 0.10)], [LAND - 0.1] * 2, [UP + 0.92] * 2, "hall")
        band(b, [(CX + side * 2.45, 35.70), a], [(CX + side * 2.45, 36.10), (a[0] - side * ey * 0.10, a[1] + ex * 0.10 + 0.25)], [LAND - 0.1] * 2, [4.05] * 2, "hall")
        # The door to the room under the stair.
        near, far = (CX + side * (WELL - 0.15), 30.45), (CX + side * (WELL - 0.15), 31.65)
        run = Path.poly([far, near] if side > 0 else [near, far])
        wood.panel(run, rect(0.6, LAND + 0.005, 0.90, 2.16).difference(rect(0.6, LAND - 1, 0.78, 3.10)), 0.035, 0.0, "joinery", "joinery", "joinery", "joinery")
        wood.panel(run, rect(0.6, LAND + 0.01, 0.77, 2.08).difference(unary_union([rect(0.6, LAND + 0.2, 0.52, 0.72), rect(0.6, LAND + 1.08, 0.52, 0.80)])), 0.024, 0.0, "joinery", "joinery", "joinery", "joinery")
        wood.panel(run, unary_union([rect(0.6, LAND + 0.2, 0.52, 0.72), rect(0.6, LAND + 1.08, 0.52, 0.80)]), 0.010, 0.0, "joinery", "joinery", "joinery", "joinery")
        wood.tube([run.map(0.90, LAND + 1.02, 0.02), run.map(0.90, LAND + 1.02, 0.07), run.map(0.79, LAND + 1.02, 0.07)], 0.009, "brass", 8)
    # Ceiling with the stepped round recess of the photograph.
    lid = room.union(unary_union([flip(p, s) for s in (1, -1) for k, p in stairs if k < 6])).buffer(0.10).intersection(oval.buffer(0.02))
    dome = Point(CX, 32.75)
    b.slab(lid.difference(dome.buffer(3.10, 72)), 4.03, 4.26, "soffit")
    b.slab(dome.buffer(3.11, 72).difference(dome.buffer(2.60, 72)), 4.11, 4.26, "soffit")
    b.slab(dome.buffer(2.61, 72), 4.19, 4.26, "soffit")
    deck = unary_union([lid, landing().buffer(0.3), Polygon([polar(-0.42 + 0.84 * k / 20, ro) for k in range(21)] + [(CX + 2.4, 35.5), (CX - 2.4, 35.5)])]).difference(unary_union([flip(p, s) for s in (1, -1) for k, p in stairs if k > 5]))
    floors.slab(deck, 4.2601, UP, "terrazzo", under="soffit")
    b.slab(drum, BOOTH - 0.12, BOOTH, "soffit")
    # The projection room: framed ports, two projectors on their stands and a lamp.
    view = Path.poly([(X0 + T - 0.02, REAR), (X1 - T + 0.02, REAR)])
    for o in PORTS:
        s = CX + o - X0 - T + 0.02
        wood.panel(view, rect(s, PORT - 0.04, 0.34, 0.34).difference(rect(s, PORT, 0.26, 0.26)), 0.012, -0.02, "steel", "steel", "steel", "steel")
        panes.panel(view, rect(s, PORT - 0.005, 0.27, 0.27), -0.150, -0.154, "glass", "glass", "glass", "glass")
    for o in PORTS[1:3]:
        x, z = CX + o, PORT + 0.13
        wood.tube([(x, REAR + 0.36, z), (x, REAR + 0.72, z)], 0.055, "iron", 20)
        wood.cube(x - 0.13, REAR + 0.72, z - 0.22, x + 0.13, REAR + 1.12, z + 0.24, "iron")
        wood.cube(x - 0.17, REAR + 1.14, z - 0.16, x + 0.17, REAR + 1.72, z + 0.30, "iron")
        for w, r in ((0.52, 0.19), (-0.50, 0.19)):
            wood.tube([(x - 0.05, REAR + 0.92, z + w), (x + 0.05, REAR + 0.92, z + w)], r, "iron", 32)
        wood.cube(x - 0.07, REAR + 0.86, BOOTH, x + 0.07, REAR + 1.30, z - 0.16, "iron")
    b.tube([(CX, 32.6, 10.9), (CX, 32.6, 9.95)], 0.010, "brass", 8)
    globe(b, CX, 32.6, 9.80, 0.15, "opal")
    for w in (90, 210, 330):
        x, y = CX + 1.65 * cos(radians(w)), 32.75 + 1.65 * sin(radians(w))
        b.turned(x, y, [(0.0, 3.93), (0.14, 3.95), (0.25, 4.05), (0.28, 4.18)], "sconce", 36)
        b.turned(x, y, [(0.275, 4.12), (0.305, 4.14), (0.305, 4.19)], "brass", 36)
    for x, y in ((0, 33.6), (-6.55, 33.0), (6.55, 33.0)):
        b.tube([(CX + x, y, BOOTH - 0.12), (CX + x, y, 6.70)], 0.010, "brass", 8)
        globe(b, CX + x, y, 6.55, 0.17, "sconce")
    # A ticket desk against the wall of the hall. It is inferred.
    dx, dy = CX + 2.45, REAR + 0.36
    wood.slab(box(dx, dy, dx + 1.5, dy + 0.55), LAND + 0.05, LAND + 1.02, "walnut")
    wood.slab(box(dx - 0.04, dy - 0.02, dx + 1.54, dy + 0.60), LAND + 1.02, LAND + 1.06, "joinery")
    wood.slab(box(dx + 0.03, dy + 0.03, dx + 1.47, dy + 0.51), LAND, LAND + 0.05, "joinery")
    for k in range(9):
        wood.cube(dx + 0.06 + k * 0.165, dy + 0.55, LAND + 0.12, dx + 0.12 + k * 0.165, dy + 0.562, LAND + 0.96, "walnut")
    wood.turned(dx + 0.28, dy + 0.27, [(0, LAND + 1.06), (0.08, LAND + 1.065), (0.075, LAND + 1.08), (0.012, LAND + 1.10), (0.010, LAND + 1.36), (0, LAND + 1.36)], "brass", 24)
    wood.turned(dx + 0.28, dy + 0.27, [(0.13, LAND + 1.33), (0.12, LAND + 1.37), (0.045, LAND + 1.45), (0.0, LAND + 1.46)], "opal", 28)


def auditorium(b, wood, floors, seats):
    """Stalls in four blocks as the plan draws them, with the balcony over the rear two."""
    x0, x1, wide = X0 + T, X1 - T, X1 - X0 - 2 * T
    rnd = random.Random(17)
    (street, clear), court = exits(), [y for y, _ in COURT]
    for side, wy in ((1, court), (-1, street)):
        x = x1 if side > 0 else x0
        line = Path.poly([(x, PROS), (x, REAR)] if side < 0 else [(x, REAR), (x, PROS)])
        at = (lambda y: y - PROS) if side < 0 else (lambda y: REAR - y)
        wd, hd = (COURT[0][1] - 0.04, 2.62) if side > 0 else (clear, 2.85)
        gaps = [rect(at(y), -0.2, wd, hd + 0.3) for y in wy]
        up = [rect(at(y), SILL, LIGHT, TALL) for y in HIGH] if side > 0 else []
        b.panel(line, box(0, -0.4, line.length, 10.3).difference(unary_union(gaps + up)), 0.012, 0.0, "hall", "hall", "trim", "hall")
        # Walnut dado, stepping down with the floor.
        n = 24
        for k in range(n):
            ya, yb = PROS + (REAR - PROS) * k / n, PROS + (REAR - PROS) * (k + 1) / n
            sa, sb = sorted((at(ya), at(yb)))
            za = hall_floor((ya + yb) / 2)
            strip = box(sa + 0.004, za - 0.10, sb - 0.004, za + 1.30).difference(unary_union([g.buffer(0.10, join_style=2) for g in gaps]))
            for q in getattr(strip, "geoms", [strip]):
                if q.area > 0.02:
                    wood.panel(line, q, 0.034, 0.010, "walnut", "walnut", "walnut", "walnut")
                    a, _, c, top = q.bounds
                    if top > za + 1.2:
                        wood.block(line, a, c, za + 1.30, za + 1.345, 0.055, 0.0, "joinery")
        # Wall lamps: half cylinders of opal glass held by brass rings.
        for y, z in ((12.4, 5.4), (15.7, 5.4), (20.0, 5.4), (25.9, 6.9)) if side > 0 else ((12.4, 5.4), (16.0, 5.4), (19.6, 5.4), (25.9, 6.9)):
            s = at(y)
            q = [(-0.14, 0.012)] + [(-0.14 * cos(pi * k / 10), 0.012 + 0.14 * sin(pi * k / 10)) for k in range(1, 10)] + [(0.14, 0.012)]
            post(b, line, s, q, z, z + 0.86, "sconce")
            for zz in (z - 0.05, z + 0.25, z + 0.55, z + 0.86):
                post(b, line, s, [(o * 1.13, 0.012 + (d - 0.012) * 1.13) for o, d in q], zz, zz + 0.05, "brass")
        # Door curtains on brass poles, some pulled further than others.
        for y in wy:
            for k in (-1, 1):
                reach = rnd.uniform(0.20, 0.42)
                p, r = (x - side * 0.10, y + k * (wd / 2 + 0.10)), (x - side * 0.13, y + k * wd * reach)
                drape(b, p, r, hall_floor(y) + 0.03, 2.98, "velvet", 5, 0.05, int(y * 10 + k + side))
            wood.tube([(x - side * 0.12, y - wd / 2 - 0.2, 3.0), (x - side * 0.12, y + wd / 2 + 0.2, 3.0)], 0.018, "brass", 10)
            for k in (-1, 1):
                globe(wood, x - side * 0.12, y + k * (wd / 2 + 0.215), 3.0, 0.032, "brass", 14)
    # Floor falling to the pit, with a runner in the middle.
    pit = box(CX - 5.15, 11.15, CX + 5.15, 13.40)
    ramp(floors, x0, 14.0, x1, REAR + 0.02, 0.05, hall_floor(REAR), "lino")
    floors.slab(box(x0, PROS, x1, 14.0).difference(pit), -0.10, 0.05, "lino")
    ramp(floors, CX - 0.62, 13.9, CX + 0.62, 28.1, 0.056, hall_floor(28.1) + 0.007, "carpet", 0.006)
    floors.slab(pit, -0.12, 0.02, "boards")
    # Rail of the orchestra pit. The plan rounds its corners.
    corner = 0.35
    rim = [(CX + 5.15, 11.10), (CX + 5.15, 13.40 - corner)] + [(CX + 5.15 - corner + corner * cos(pi / 2 * k / 6), 13.40 - corner + corner * sin(pi / 2 * k / 6)) for k in range(1, 7)]
    rim = rim + [(2 * CX - x, y) for x, y in reversed(rim)]
    rail = Path.poly(rim)
    b.wall(rail, 0.13, -0.1, 0.93, face="hall", back="hall")
    wood.profile(rail, [(-0.175, 0.93), (0.045, 0.93), (0.055, 0.955), (0.04, 0.985), (-0.17, 0.985), (-0.185, 0.955)], "walnut")
    for z in (0.32, 0.50, 0.68):
        wood.block(rail, 0.02, rail.length - 0.02, z, z + 0.028, 0.014, -0.01, "brass")
    # Seats. Four blocks, eleven chairs to each side of the middle.
    blocks = [(CX - 0.65 - 11 * 0.522, 11), (CX + 0.65, 11)]
    rows_of(seats, [15.10 + 0.86 * k for k in range(7)], hall_floor, blocks, rnd)
    rows_of(seats, [22.35 + 0.86 * k for k in range(7)], hall_floor, blocks, rnd)
    # Balcony. The plan draws its edge over the cross aisle at y = 21.1.
    lip, going, rake, count = 21.10, 0.92, 0.20, 8
    for k in range(count):
        ya = lip + 0.95 + going * k if k else lip + 0.30
        yb = lip + 0.95 + going * (k + 1) if k < count - 1 else REAR + 0.01
        floors.slab(box(x0, ya, x1, yb), LOW + rake * k - 0.30, LOW + rake * k, "lino", side="hall")
    ramp(b, x0, lip + 0.30, x1, REAR + 0.01, 3.44, 3.80, "soffit", 0.05)
    bow = 0.62
    rad = ((wide / 2) ** 2 + bow ** 2) / (2 * bow)
    half = asin(wide / 2 / rad) * 180 / pi
    edge = Path(("arc", (CX, lip + rad - bow), rad, 270 - half, 270 + half))
    b.wall(edge, 0.14, 3.26, LOW + 0.78, face="hall", back="hall", step=1.0)
    chord = Polygon([tuple(edge.map(edge.length * k / 40, 0, -0.10))[:2] for k in range(41)] + [(x1, lip + 0.35), (x0, lip + 0.35)]).buffer(0)
    floors.slab(chord, LOW - 0.28, LOW, "lino", side="hall", under="soffit")
    b.slab(chord, 3.34, 3.43, "soffit")
    top = LOW + 0.78
    wood.profile(edge, [(-0.17, top), (0.03, top), (0.045, top + 0.03), (0.02, top + 0.06), (-0.16, top + 0.06), (-0.185, top + 0.03)], "walnut", step=1.0)
    for z in (3.30, 3.48, 3.66):
        b.profile(edge, [(0.0, z)] + [(0.05 * sin(pi * k / 8), z + 0.05 - 0.05 * cos(pi * k / 8)) for k in range(1, 8)] + [(0.0, z + 0.10)], "trim", step=1.0)
    rows_of(seats, [lip + 0.95 + going * k + 0.60 for k in range(count - 1)], lambda y: LOW + rake * int((y - lip - 0.95) / going), blocks, rnd)
    for y in (22.9, 25.4, 27.6):
        for u in (-4.6, 0.0, 4.6):
            z = 3.39 + (y - lip - 0.3) * 0.0449 - 0.006
            b.turned(CX + u, y, [(0, z - 0.09), (0.13, z - 0.075), (0.20, z - 0.02), (0.21, z + 0.01)], "sconce", 32)
            b.turned(CX + u, y, [(0.205, z - 0.03), (0.232, z - 0.02), (0.232, z + 0.01)], "brass", 32)
    # Ceiling in three shallow steps, with the light hidden behind each.
    for k, (ya, yb) in enumerate(((PROS - 0.1, 15.4), (15.4, 21.4), (21.4, REAR + 0.01))):
        z = 9.20 + 0.36 * k
        b.slab(box(x0, ya, x1, yb), z + 0.02, z + 0.12, "soffit")
        if k < 2:
            b.cube(x0, yb - 0.05, z - 0.03, x1, yb - 0.001, z + 0.019, "soffit")
            b.cube(x0, yb, z + 0.06, x1, yb + 0.26, z + 0.10, "soffit")
            b.cube(x0, yb + 0.24, z + 0.10, x1, yb + 0.26, z + 0.17, "soffit")
            b.slab(box(x0 + 0.2, yb + 0.05, x1 - 0.2, yb + 0.19), z + 0.105, z + 0.135, "cove")
    for u in (-5.2, 5.2):
        for y in (13.2, 18.4):
            z = 9.22 if y < 15 else 9.58
            b.turned(CX + u, y, [(0, z - 0.10), (0.17, z - 0.08), (0.26, z - 0.02), (0.27, z + 0.01)], "sconce", 32)
            b.turned(CX + u, y, [(0.265, z - 0.03), (0.295, z - 0.02), (0.295, z + 0.01)], "brass", 32)


def stage(b, wood, floors):
    """The splayed proscenium with its two side doors, the stage and the room behind it."""
    x0, x1 = X0 + T, X1 - T
    line = Path.poly([(x1 + 0.02, PROS), (x0 - 0.02, PROS)])
    mid = line.length / 2
    wide, tall, half, head, deep = 5.05, 8.05, 4.0, 7.10, 9.65
    side = [rect(mid + k * 6.35, 0.56, 1.20, 2.35) for k in (-1, 1)]
    b.wall(line, 0.60, -0.95, 10.3, [box(mid - wide, -2, mid + wide, tall)] + side, face="hall", back="night", reveal="trim")
    # The splay: three faces that funnel to the opening.
    a = [(CX + wide, STAGE - 0.1), (CX + wide, tall), (CX - wide, tall), (CX - wide, STAGE - 0.1)]
    c = [(CX + half, STAGE - 0.1), (CX + half, head), (CX - half, head), (CX - half, STAGE - 0.1)]
    for i in range(3):
        p = [(a[i][0], PROS - 0.0005, a[i][1]), (a[i + 1][0], PROS - 0.0005, a[i + 1][1]), (c[i + 1][0], deep, c[i + 1][1]), (c[i][0], deep, c[i][1])]
        b.face(p, "hall")
        # Two shallow ribs follow the splay round.
        for f in (0.34, 0.67):
            q = lambda t, lift: [tuple(a[j][m] + (c[j][m] - a[j][m]) * t - ((0.05 * lift, 0)[m] * (1 if a[j][0] > CX else -1) if m == 0 else 0.05 * lift * (1 if j in (1, 2) else 0)) for m in (0, 1)) for j in (i, i + 1)]
            strip = []
            for t, lift in ((f - 0.045, 0), (f - 0.03, 0.8), (f, 1.1), (f + 0.03, 0.8), (f + 0.045, 0)):
                y = PROS + (deep - PROS) * t + 0.04 * lift
                strip.append([(x, y, z) for x, z in q(t, lift)])
            for r, s in zip(strip, strip[1:]):
                b.face([r[0], r[1], s[1], s[0]], "trim")
    lay = lambda w, h: [(mid - w, STAGE - 0.06), (mid - w, h), (mid + w, h), (mid + w, STAGE - 0.06)]
    mould(b, line, lay(wide, tall), [(0.0, -0.01)] + [(0.13 - 0.13 * cos(pi * k / 12), 0.12 * sin(pi * k / 12)) for k in range(1, 12)] + [(0.26, 0.0), (0.26, -0.01)], "trim")
    mould(b, line, lay(wide, tall), [(0.33, -0.01)] + [(0.38 - 0.05 * cos(pi * k / 8), 0.05 * sin(pi * k / 8)) for k in range(9)] + [(0.43, -0.01)], "trim")
    near = Path.poly([(x1 + 0.02, deep), (x0 - 0.02, deep)])
    b.wall(near, 0.12, STAGE, 10.3, [box(mid - half, -2, mid + half, head)], face="night", back="night", reveal="trim")
    mould(b, near, lay(half, head), [(-0.10, -0.10), (-0.10, 0.03)] + [(-0.03 - 0.07 * cos(pi * k / 8), 0.03 + 0.07 * sin(pi * k / 8)) for k in range(1, 8)] + [(0.04, 0.03), (0.04, -0.10)], "trim")
    # The side doors with their three round steps, as the plan has them.
    for k in (-1, 1):
        u = CX - k * 6.35
        for i in range(3):
            r = 1.15 - 0.30 * i
            floors.slab(Point(u, PROS).buffer(r, 32).intersection(box(u - 2, PROS - 0.05, u + 2, PROS + 2)).intersection(box(x0, 0, x1, 40)), 0.05, 0.05 + 0.17 * (i + 1), "marble")
        s = mid + k * 6.35
        mould(b, line, frame_line(s, 0.56, 1.20, 2.35), roll(0.0, 0.12, 0.05, -0.01), "trim")
        wood.panel(line, rect(s, 0.56, 1.20, 2.35).difference(unary_union([rect(s + o, z, 0.40, h) for o in (-0.285, 0.285) for z, h in ((0.74, 0.70), (1.60, 1.12))])), -0.12, -0.16, "walnut", "walnut", "walnut", "walnut")
        wood.panel(line, rect(s, 0.57, 1.18, 2.33), -0.135, -0.15, "walnut", "walnut", "walnut", "walnut")
        wood.block(line, s - 0.002, s + 0.002, 0.56, 2.91, -0.1185, -0.13, "black")
        wood.tube([line.map(s + 0.06, 1.55, -0.12), line.map(s + 0.06, 1.55, -0.07), line.map(s + 0.17, 1.55, -0.07)], 0.009, "brass", 8)
    # Boards, with the front edge that the plan rounds off at each end.
    lip = [(CX + 5.03, PROS), (CX + 5.03, 11.12)] + [(CX + 4.10 + 0.93 * cos(pi / 2 * k / 10), 11.12 + 0.53 * sin(pi / 2 * k / 10)) for k in range(1, 11)]
    apron = Polygon(lip + [(2 * CX - x, y) for x, y in reversed(lip)] + [(CX - half, deep - 0.1), (CX + half, deep - 0.1)])
    floors.slab(apron.buffer(0.03, join_style=1).difference(box(-40, -40, 40, PROS - 0.2).difference(box(CX - wide, 0, CX + wide, 40))), STAGE - 0.05, STAGE, "boards")
    b.slab(apron.buffer(-0.04), -0.1, STAGE - 0.05, "hall")
    floors.slab(box(x0, 0.36, x1, deep - 0.05), STAGE - 0.05, STAGE - 0.002, "boards")
    b.wall(Path.poly([(x1, 0.35), (x0, 0.35)]), 0.60, STAGE - 0.2, 10.3, face="night", back="inside")
    for x, s in ((x0, 1), (x1, -1)):
        b.cube(min(x, x + 0.03 * s), 0.36, STAGE, max(x, x + 0.03 * s), deep - 0.13, 10.3, "night")
    b.cube(x0, 0.36, 10.20, x1, deep - 0.12, 10.3, "night")
    # Screen of 1.37 to 1 with a black surround.
    sw, sh, sy, sz = SCREEN
    b.cube(CX - sw / 2, sy - 0.02, sz, CX + sw / 2, sy, sz + sh, "screen")
    for q in ((-sw / 2 - 0.9, sz - 0.95, sw / 2 + 0.9, sz), (-sw / 2 - 0.9, sz + sh, sw / 2 + 0.9, sz + sh + 1.2), (-sw / 2 - 0.9, sz, -sw / 2, sz + sh), (sw / 2, sz, sw / 2 + 0.9, sz + sh)):
        b.cube(CX + q[0], sy - 0.02, q[1], CX + q[2], sy + 0.03, q[3], "black")
    # House curtain, drawn back, and its pelmet.
    drape(b, (CX - half - 0.5, deep - 0.65), (CX - 2.88, deep - 0.62), STAGE + 0.02, head + 0.4, "velvet", 11, 0.13, 3, 1.1)
    drape(b, (CX + 2.95, deep - 0.62), (CX + half + 0.5, deep - 0.65), STAGE + 0.02, head + 0.4, "velvet", 11, 0.13, 4, 1.1)
    drape(b, (CX - half - 0.4, deep - 0.42), (CX + half + 0.4, deep - 0.42), 6.42, head + 0.5, "velvet", 36, 0.07, 5, 1.0)
    b.cube(CX - half - 0.4, deep - 0.46, 6.385, CX + half + 0.4, deep - 0.38, 6.43, "brass")
    # Footlights in a trough at the front of the boards.
    for k in range(15):
        x = CX - 3.92 + 0.56 * k
        b.turned(x, 11.47, [(0.055, STAGE), (0.055, STAGE + 0.05), (0.03, STAGE + 0.075), (0, STAGE + 0.08)], "sconce", 14)
    # The floors of the dressing rooms, seen through the windows at the back.
    for z in (0.55, over(3.62), over(6.45)):
        floors.slab(box(x0, YN + T, x1, -0.24), z - 0.18, z, "boards", under="soffit")
    b.slab(box(x0, YN + T, x1, -0.24), 10.60, 10.70, "soffit")
    for x in (-11.7, -7.9, -4.1):
        b.cube(x - 0.06, YN + T, STAGE, x + 0.06, -0.26, 10.6, "inside")


PAVED = {}         # the footway, filled by build(): in the town the street lays it
TILED = {}         # side portico floor in measured metres and its fall


def footway():
    """Outline of the kerbed footway that rounds the drum. Its width is inferred from the photographs of 2010."""
    shape = unary_union([Point(CX, CY).buffer(R + 2.35, 90).intersection(box(-40, CY, 40, 60)), box(X0 - 1.85, YN - 1.7, X0 + 0.3, CY + 0.5), box(X0, YN - 1.7, X1, YN + 0.3),
                         box(X1 - 0.3, CY - 1, PX + 1.15, PY + 1.2), box(PX - 0.6, PARTY + 0.004, PX + 1.15, PY + 0.6)])
    shape = shape.buffer(0.9, join_style=1).buffer(-0.9, join_style=1).buffer(-0.8, join_style=1).buffer(0.8, join_style=1)
    return shape.difference(box(X1 - 0.01, -30, 60, PARTY + 0.004))


def pavement(group):
    b = Body("Pavement", group, 0.012)
    shape = footway()
    PAVED["cinema"] = [q for q in getattr(shape, "geoms", [shape])]
    solid = unary_union([box(X0 + 0.1, YN + 0.1, X1 - 0.1, CY), Point(CX, CY).buffer(R - 0.2, 60), box(X1 - 0.2, PARTY, PX - 0.1, PY - 0.1)])
    walk = shape.difference(solid)
    edge = walk.difference(shape.buffer(-0.24, join_style=1)).difference(box(X1 - 0.5, PARTY - 1, PX, PARTY + 0.3))
    b.slab(walk.difference(edge.buffer(0.004)), -0.12, 0.006, "pave")
    # Kerb stones about a metre long, with open joints.
    line = shape.exterior if shape.geom_type == "Polygon" else max(shape.geoms, key=lambda g: g.area).exterior
    n = int(line.length / 0.95)
    for k in range(n):
        s0, s1 = line.length * k / n, line.length * (k + 1) / n
        pts = [line.interpolate(s0 + (s1 - s0) * j / 6) for j in range(7)]
        strip = LineString(pts).buffer(0.30, cap_style=2).intersection(edge).buffer(-0.004, join_style=2)
        for q in getattr(strip, "geoms", [strip]):
            if q.geom_type == "Polygon" and q.area > 0.02:
                b.slab(q, -0.35, 0.016, "kerb")
    return b


def ground(mats, M, Body, group, key):
    """For check pictures only: the rolled surface of the square."""
    mats["square"] = M.surface("Square, rolled gravel", "tarred_gravel", "a89e8c", 0.5, 0.7, 0.006)
    b = Body("Check ground", group)
    b.slab(box(-400, -400, 400, 400), -0.8, -0.15, "square")
    b.make(mats)


def build(key="cinema"):
    group = bpy.data.collections.new("Cinema Teatro")
    bpy.context.scene.collection.children.link(group)
    mats = palette()
    walls, trim = Body("Walls", group, 0.008), Body("Stone trim", group, 0.003)
    wood, panes = Body("Joinery", group, 0.0025), Body("Glazing", group)
    floors, inner = Body("Floors and steps", group, 0.005), Body("Interior", group, 0.004)
    seats = Body("Seats", group)

    path = Path(("line", (X1, YN), (X1, CY)), ("arc", (CX, CY), R, 0, 180), ("line", (X0, CY), (X0, YN)), ("line", (X0, YN), (X1, YN)), closed=True)
    whole = box(0, FOOT, path.length, TOP)
    holes = [box(S0 - 2.04, 4.50, S0 + 2.04, 10.58), box(S0 - HALF - 0.12, -1, S0 + HALF + 0.12, 3.36)]
    holes += [rect(s, *GRILLE) for s in (front(1.384), front(-1.384), east(31.05))]
    holes += [rect(west(y), SILL, LIGHT, TALL) for y in HIGH] + [rect(west(y), -1, wide, 3.72) for y, wide in COURT]
    holes += [box(east(EXITS[0]), -1, east(EXITS[1]), 2.85)] + [Polygon(porthole(*at, 0.70)) for at in ROUND]
    door, wide, high = back_door()
    holes += [rect(s, z, w, h) for s, z, w, h in room_windows()] + [rect(door, -1, wide, high + STOOP + 1)]
    cut = unary_union(holes)
    # On each long side a pale field lies back in the wall behind one sharp edge, as the photograph of the side street has it.
    near, far, top, back = FIELD
    fields = unary_union([box(west(PARTY), PL, west(deep(near)), over(top)), box(east(deep(near)), PL, east(deep(far)), over(top))])
    walls.panel(path, whole.difference(cut).difference(fields), 0.0, -back, "wall", "wall", "wall", "wall", step=1.5, outer=whole)
    walls.panel(path, whole.difference(cut), -back, -T, "white", "inside", "trim", "wall", step=1.5, outer=whole)
    # Plinth with a light sloping fillet, broken at every door and by the hotel.
    gaps = unary_union([box(S0 - HALF - 0.24, -1, S0 + HALF + 0.24, 2), box(east(EXITS[0]) - 0.16, -1, east(EXITS[1]) + 0.16, 2), box(back_s(9.80), -1, path.length + 1, 3)] +
                       [rect(west(y), -1, wide + 0.28, 3) for y, wide in COURT] + [box(-1, -1, west(PARTY), 2)])
    for q in getattr(box(0, 0, path.length, PL).difference(gaps), "geoms", []):
        a, _, c, _ = q.bounds
        trim.profile(path, [(-0.06, FOOT), (0.045, FOOT), (0.045, PL - 0.08), (-0.06, PL - 0.08)], "plinth", a, c, step=1.5)
        trim.profile(path, [(-0.06, PL - 0.08), (0.055, PL - 0.08), (0.055, PL - 0.04), (0.0, PL), (-0.06, PL)], "trim", a, c, step=1.5)
    c, r = 11.645, 0.155
    trim.profile(path, [(-T - 0.05, TOP), (0.055, TOP), (0.055, TOP + 0.03), (0.06, TOP + 0.03)] + [(0.06 + r * sin(pi * k / 12), c - r * cos(pi * k / 12)) for k in range(1, 12)] +
                 [(0.06, CAP), (-T - 0.05, CAP)], "coping", step=1.5)

    portal(trim, walls, wood, panes, path)
    canopy(trim, walls, path)
    porch(trim, walls, wood, panes, floors, path)
    sides(trim, walls, wood, panes, path)
    foyer(inner, wood, floors, panes)
    auditorium(inner, wood, floors, seats)
    stage(inner, wood, floors)
    side, (laid, feet, stairs) = portico(group)
    extra = side + roof(group) + [pavement(group)]
    objects = [b.make(mats) for b in [walls, trim, wood, panes, floors, inner, seats] + extra]
    # The footway in the check pictures follows the measured ground, as the town's does.
    level = canon.place("cinema")["level"]
    for v in objects[-1].data.vertices:
        v.co.z += survey.back(float(canon.pavement(*canon.on_grid("cinema", [survey.cinema(v.co.x, v.co.y, 0)[:2]])[0])) - level, survey.RISE)
    for b in (laid, feet, stairs):
        o = b.make(mats)
        o["surveyed"] = True
        if b is not stairs:
            for v in o.data.vertices:
                v.co.z += pavement_at(v.co.x, v.co.y)
            light(o.data)
        objects.append(o)
    arredi.cinema(group, LAND, CX, CY, [(case(side), CASE_Z + 0.56) for side in (1, -1)])
    return group, mats, objects
