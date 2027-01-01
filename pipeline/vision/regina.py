"""Caserma Regina (register 24), the infantry barracks as built in 1934-36 to a design by Rodolfo Petracco. The design he drew first is in regina34.py.

Sheet axes: x runs along the front from the axis of the portal, y runs away from the road. z = 0 is the ground before the portal. The street climbs
from left to right, 1.45 in 100.

What governs each part
- The front: the postcard "Porto Lago (Egeo), Caserma 10° R.to Fanteria" of about 1936. Its camera was solved against the mapped length of 67.6 m and
  the even march of the ten windows, to 1.6 pixels in 964. Lengths follow to about 5 cm and heights to about 15 cm. A soldier at the kerb comes out at 1.75 m.
- The portal: a present-day photograph taken square to it. Its proportions, solved together with the postcard, give a frame of cement stone
  11.24 by 5.80 m, two half-round piers and two quarter-round jambs of 82 cm, all mitred with a lintel rolled to the same curve. The doors are drawn from it.
- The number and place of the windows, the raised middle, the two masts and the chimneys: a view of the late 1930s from the square, which also shows
  that the walls were clearly darker than their white bands.
- The bands and rounded corners: the photograph in Martinoli and Perotti 1999, PDF 270.
- Outline, end strips one storey lower, depth of the recess: the present roof seen from above, 67.6 by 14.0 m.
- Storeys of 4.50 m with floors of 30 cm: written on the drawing of 1934. They put the upper sills 1.55 m above the floor, which is where the postcard has them.
- The slope: spot heights of 4.70 and 5.90 m on the town plan of 1934. The postcard gives the same fall.
- The square: two photographs show gravel, a hedge and young trees across the street, one from the late 1930s and one with the monument. In the postcard the ground
  before the left half is still open cement, and it is kept so.
- The passage: a present-day photograph. Tiles of dark red, cream and black set cornerwise between black borders, deep doorways, enamel lamps.

Not built here: the bronze soldier in the square, which the second photograph shows on a stepped base between upright shells.

(inferred) The colour of the walls, a pale ochre, and of the doors, a green near black. The back. The plan behind the doors. The roof behind the parapets.
The kinds and places of the trees.
"""

import random
from math import cos, pi, sin, sqrt

from mathutils import Matrix
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import arredi
import rooms as fittings
import tamarisk
from hospital import Works, common
from kit import Body, Path, casement, rect, roller
import materials as M
import canon

RISE = 0.0145
SITES = {"regina": dict(site="24", **canon.place("regina"), climb=RISE, street=[(-9, -19), (38, -19), (38, -42), (-9, -42)], plot=[(-36, -9.6), (36, -9.6), (36, 10), (-36, 10)],
                        grade=[(-60, -44, 60, 34, 5.30 - 60 * RISE, 5.30 + 60 * RISE)])}
AM = dict(day="1939-04-21", hour=8.6, sky="blue")
VIEWS = dict(
    hero=dict(at=(4.86, -3.44, 1.94), to=(3.48, -2.44, 1.16), lens=33, level=False, day="1939-03-21", hour=8.3, sky="clear", focus=(4.0, 0.95), roof=True),      # the orderly's desk in the hall
    doors=dict(at=(-2.9, -9.4, 1.45), to=(0.35, -5.0, 1.95), lens=45, day="1939-03-21", hour=8.3, sky="clear", focus=(4.0, 2.4)),
    front=dict(at=(-37.0, -32.0, 1.45), to=(-3.0, -5.4, 6.7), lens=27, **AM),
    card=dict(at=(-58.52, -32.97, 1.20), to=(-37.02, -20.02, 2.56), lens=56.6, level=False, day="1939-03-11", hour=11.1, sky="blue"),
    frontal=dict(at=(0, -30.0, 1.65), to=(0, -5, 5.6), lens=30, **AM),
    portal=dict(at=(-5.6, -16.6, 1.60), to=(0.5, -5, 3.9), lens=33, **AM),
    pier=dict(at=(-0.9, -9.6, 1.85), to=(2.5, -5.2, 3.3), lens=35, **AM),
    corner=dict(at=(2.6, -12.8, 1.65), to=(9.6, -5.4, 6.2), lens=30, **AM),
    ribbon=dict(at=(-27.5, -14.6, 1.40), to=(-17.5, -6.9, 5.4), lens=35, **AM),
    niche=dict(at=(12.2, -9.6, 1.70), to=(15.2, -6.9, 3.0), lens=40, **AM),
    end=dict(at=(-47.0, -22.0, 1.30), to=(-31.0, -5.0, 5.2), lens=32, **AM),
    hall=dict(at=(-4.45, -4.10, 1.95), to=(2.6, 0.5, 2.72), lens=20, **AM),
    passage=dict(at=(27.2, 1.95, 2.05), to=(-20.0, 1.95, 2.20), lens=30, **AM),
    back=dict(at=(24.0, 27.0, 1.9), to=(2.0, 7.0, 4.6), lens=30, day="1939-04-21", hour=16.6, sky="high"))
VIEWS = {k: dict(site="regina", **v) for k, v in VIEWS.items()}
SHOTS = [
    dict(shot="regina-1-approach", site="regina", light=dict(AM), keys=[
        (0, (-38.0, -26.0, 0.9), (-8.0, -6.0, 4.8), 30), (4.5, (-29.0, -23.4, 1.3), (-3.0, -6.0, 5.0), 30), (9, (-19.5, -20.6, 1.7), (0.0, -6.0, 5.0), 30)]),
    dict(shot="regina-2-portal", site="regina", light=dict(AM), keys=[
        (0, (-3.4, -17.2, 1.7), (0.2, -5, 4.2), 29), (4, (-2.0, -13.6, 1.75), (0.3, -5, 4.1), 28), (8, (-0.8, -10.2, 1.95), (0.5, -4.8, 3.9), 26)]),
    dict(shot="regina-3-ribbon", site="regina", light=dict(AM), keys=[
        (0, (-31.5, -12.6, 1.5), (-20.0, -6.9, 4.8), 32), (4, (-27.6, -12.3, 1.5), (-16.1, -6.9, 5.0), 32), (8, (-23.2, -12.0, 1.6), (-11.8, -6.6, 5.2), 32)]),
    dict(shot="regina-4-corner", site="regina", light=dict(AM), keys=[
        (0, (-0.8, -12.8, 1.7), (6.0, -5.2, 3.6), 30), (7, (3.2, -11.6, 1.75), (9.0, -5.4, 7.0), 28)]),
    dict(shot="regina-5-passage", site="regina", light=dict(AM), keys=[
        (0, (26.4, 1.95, 2.0), (6.0, 1.95, 2.1), 28), (9, (17.8, 1.95, 2.0), (-6.0, 1.95, 2.1), 28)]),
]

FRONT, BACK = -6.99, 7.01
F, G = 0.50, 5.30                       # floors
D, R = 1.75, 1.75                       # depth of the recess, radius of the corners that lead into it
END, IN = 33.80, 10.45                  # the ends, where the corners begin
LEFT, RIGHT = -28.90, 29.90             # the ends of the upper volume, from two photographs; the right one is good to 0.4 m
HEAD = 8.32                             # the underside of the upper hood, and so the head of the upper windows
WALL, SKIN = 0.46, 0.28                 # thickness, and how deep the reveals run
CORNICE, COPING, CAP = 9.50, 11.35, 12.17
FACE, JAMB, FRAME = FRONT + 1.53, 5.14, 5.62       # the portal: its front, inner and outer edge
SPRING, LINTEL, ROLL, PIER = 5.77, 6.30, 0.82, 2.18
DOORS = FACE + ROLL + 0.10
FIRST, PITCH, WIDE = 10.73, 3.70, 3.18  # the windows: start, step and width
HALL, PASS = (DOORS + 0.10, 0.60), (0.75, 3.15)
SEEN = (17.7, 10.6, -10.6, -17.7, -24.2)      # cross walls seen through the doors that stand open, walking from the east end
MASTS = dict(left=(-4.75, FRONT + 1.38, 19.4), right=(4.75, FRONT + 1.38, 18.6))
TRIM = 0.21                             # how far the cornice stands out, from the length of its shadow


def outline(path, step=3):
    return [tuple(path.map(s, 0, 0))[:2] for s in path.cuts(step=step)]


def bays(side):
    """The five windows of one side, from left to right."""
    spans = [(FIRST + k * PITCH, FIRST + k * PITCH + WIDE) for k in range(5)]
    return spans if side > 0 else [(-b, -a) for a, b in reversed(spans)]


def band(o, path, s0, s1, z, high, out, mat="trim"):
    """A thin shelf with a drip."""
    o.trims.profile(path, [(-0.02, z + 0.004), (0.004, z + 0.004), (0.008, z), (out - 0.03, z), (out - 0.03, z + 0.012), (out - 0.012, z + 0.012), (out - 0.012, z), (out, z),
                           (out, z + high - 0.02), (-0.02, z + high)], mat, s0, s1)


def lights(o, path, s, z, w, h, leaves, d, low=0.64, open_=None, curtain=None, blind=None):
    """Casements under a row of top lights, as in the end window of the postcard."""
    m = z + h * low
    slim = dict(muntin=0.016, frame=0.036, stile=0.032, depth=0.045)
    casement(o.wood, o.panes, path, s, z, w, m - z, leaves, 1, d, "sash", None, **slim)
    casement(o.wood, o.panes, path, s, m, w, z + h - m, leaves, 1, d, "sash", None, **slim)
    o.wood.block(path, s - w / 2 + 0.004, s + w / 2 - 0.004, m - 0.022, m + 0.022, d + 0.036, d - 0.02, "sash")
    for a, b in ((z, m), (m, z + h)):
        o.beads(path, s, a, w, b - a, leaves, d, "sash", 0.036, 0.045)
    for k in range(1, leaves, 2):
        u = s - w / 2 + k * w / leaves + 0.03
        o.iron.tube([path.map(u, z + 0.28, d + 0.028), path.map(u, z + 0.37, d + 0.040)], 0.006, "brass", 6)
    if blind:
        roller(o.wood, path, s, z, w - 0.08, h, blind, d - 0.06)
    if curtain:
        half = w * curtain / 2
        for k in (-1, 1):
            o.curtain(path, s + k * (w / 2 - half / 2), z - 0.15, half, h + 0.22, d - 0.30)
        o.iron.tube([path.map(s - w / 2 - 0.1, z + h + 0.05, d - 0.30), path.map(s + w / 2 + 0.1, z + h + 0.05, d - 0.30)], 0.011, "brass", 8)


def niche(o, path, out, in_, deep, mat="wall"):
    """The splayed sides and head between an opening in the face of a wall and the smaller one behind it. Each is (s0, s1, z0, z1)."""
    a, b, c, e = out
    p, q, r, t = in_
    v = path.map
    b0 = -0.004                                    # the wall round the opening has a soft edge of 4 mm
    o.reveals.face([v(a, c, b0), v(a, e, b0), v(p, t, -deep), v(p, c, -deep)][::-1], mat)
    o.reveals.face([v(b, c, b0), v(q, c, -deep), v(q, t, -deep), v(b, e, b0)][::-1], mat)
    if abs(e - t) > 0.01:
        o.reveals.face([v(a, e, b0), v(b, e, b0), v(q, t, -deep), v(p, t, -deep)][::-1], mat)


def shell(o):
    """The outer walls up to the cornice, in two skins so that the splayed reveals have a back."""
    path = Path(("line", (-END, BACK), (-END, FRONT)), ("line", (-END, FRONT), (-IN, FRONT)), ("arc", (-IN, FRONT + R), R, -90, 0),
                ("line", (-IN + R, FRONT + D), (IN - R, FRONT + D)), ("arc", (IN, FRONT + R), R, 180, 270), ("line", (IN, FRONT), (END, FRONT)),
                ("line", (END, FRONT), (END, BACK)), ("line", (END, BACK), (-END, BACK)), closed=True)
    at = path.at
    left, mid, right = (lambda x: at[1] + x + END), (lambda x: at[3] + x + IN - R), (lambda x: at[5] + x - IN)
    west, east, back = (lambda y: at[1] - (y - FRONT)), (lambda y: at[6] + y - FRONT), (lambda x: at[7] + END - x)
    rnd = random.Random(36)
    outer, inner = [], []

    def both(q):
        outer.append(q)
        inner.append(q)

    def strip(s, w, leaves):
        """One light of the upper strip: a raised kerb with the sashes on it, set back from the face."""
        both(rect(s, 6.98, w, HEAD - 6.98))
        o.trims.profile(path, [(-0.33, 6.965), (-0.045, 6.965), (-0.045, 7.085), (-0.055, 7.10), (-0.33, 7.115)], "trim", s - w / 2 + 0.004, s + w / 2 - 0.004)
        way = rnd.random()
        lights(o, path, s, 7.10, w, HEAD - 7.10, leaves, -SKIN, curtain=0.42 if way < 0.35 else None, blind=0.36 if way > 0.86 else None)

    def low(s, w=WIDE, glass=1.95, foot=2.31, head=3.28, leaves=3):
        """One window of the ground floor in its splayed recess."""
        a, b, n, t = s - w / 2, s + w / 2, glass / 2, foot - 2.31
        outer.append(box(a, 2.01, b, 3.83))
        inner.append(rect(s, foot, 2 * n, head - foot))
        niche(o, path, (a, b, 2.01, 3.83), (s - n, s + n, foot, head), SKIN)
        o.trims.profile(path, [(-SKIN - 0.10, 2.215 + t), (-SKIN + 0.165, 2.215 + t), (-SKIN + 0.165, 2.225 + t), (-SKIN + 0.18, 2.215 + t), (-SKIN + 0.18, 2.29 + t), (-SKIN - 0.10, 2.315 + t)], "trim", s - n - 0.045, s + n + 0.045)
        lights(o, path, s, foot, 2 * n, head - foot, leaves, -SKIN - 0.06, curtain=0.40 if rnd.random() < 0.5 else None)

    for side, f in ((-1, left), (1, right)):
        spans = bays(side)
        for a, b in spans:
            strip(f((a + b) / 2), b - a, 4)
            low(f((a + b) / 2))
        a, b = f(spans[0][0]) - 0.19, f(spans[-1][1]) + 0.19
        band(o, path, a, b, 6.85, 0.13, 0.13)
        band(o, path, a, b, HEAD, 0.15, 0.13)
        band(o, path, a, b, 1.88, 0.13, 0.13)
    # The end walls: one long window near the front, whose near edge the postcard has too, and a narrow one behind it on the same bands, as the
    # street picture shows them once its station is solved with the building 14 m deep. The other end is taken to be alike (inferred).
    for f in (west, east):
        for y0, y1, n in ((0.97, 5.30, 6), (6.47, 7.70, 2)):
            strip(f(FRONT + (y0 + y1) / 2), y1 - y0, n)
        # Below, the glass is nearly as wide and the splay beside it the same 0.61 m as on the front: near edge, head and foot from the postcard.
        for y0, y1, n in ((1.13, 5.30, 6), (6.98, 7.66, 1)):
            low(f(FRONT + (y0 + y1) / 2), y1 - y0 + 1.22, y1 - y0, 2.10, 3.34, n)
        for y1, rows in ((7.95, ((6.85, 0.13), (HEAD, 0.15))), (8.50, ((1.88, 0.13),))):
            a, b = sorted((f(FRONT + 0.43), f(FRONT + y1)))
            for z, h in rows:
                band(o, path, a, b, z, h, 0.13)
    # Three windows over the portal, their splayed sides running down to the lintel.
    for a, b, p, q, n in ((-4.78, -2.37, -4.34, -3.02, 2), (-1.86, 1.86, -1.32, 1.32, 4), (2.37, 4.78, 3.02, 4.34, 2)):
        outer.append(box(mid(a), LINTEL - 0.005, mid(b), 8.50))
        inner.append(box(mid(p), 6.62, mid(q), 8.50))
        niche(o, path, (mid(a), mid(b), LINTEL - 0.005, 8.50), (mid(p), mid(q), 6.62, 8.50), SKIN)
        o.trims.profile(path, [(-SKIN - 0.10, 6.55), (-SKIN + 0.07, 6.55), (-SKIN + 0.07, 6.60), (-SKIN - 0.10, 6.625)], "trim", mid(p) - 0.03, mid(q) + 0.03)
        lights(o, path, mid((p + q) / 2), 6.62, q - p, 1.88, n, -SKIN - 0.06, low=0.60, curtain=0.40)
    # The doorway itself is left open behind the frame.
    both(box(mid(-FRAME + 0.10), F - 0.6, mid(FRAME - 0.10), LINTEL - 0.12))
    # The back, towards the yard.
    for k in range(-7, 8):
        x = k * 3.95
        if abs(k) == 7:
            continue
        strip(back(x), 2.30, 3)
        if k:
            both(rect(back(x), 2.01, 2.30, 1.40))
            lights(o, path, back(x), 2.01, 2.30, 1.40, 3, -SKIN)
            band(o, path, back(x) - 1.27, back(x) + 1.27, 1.88, 0.13, 0.13)
        band(o, path, back(x) - 1.27, back(x) + 1.27, 6.85, 0.13, 0.13)
    both(rect(back(0), F, 2.10, 3.10))
    o.door(path, back(0), F, 2.10, 3.10, leaf=2.35, d=-0.24, mat="steelwork", rows=4)
    for k in range(3):
        o.plinth.slab(box(-1.5 - 0.32 * k, BACK - 0.02, 1.5 + 0.32 * k, BACK + 0.95 + 0.32 * k), -0.5, F - 0.02 - 0.16 * k, "stone")
    o.walls.wall(path, SKIN, -0.95, CORNICE - 0.18, outer, back="inside", step=3)
    shape = box(0, -0.95, path.length, CORNICE - 0.18).difference(unary_union(inner))
    o.walls.panel(path, shape, -SKIN, -WALL, "wall", "inside", "wall", "wall", 3, box(0, -0.95, path.length, CORNICE - 0.18))
    # The cornice, carried round the ends, the corners and the recess.
    z = CORNICE
    o.trims.profile(path, [(-WALL - 0.04, z - 0.24), (0.004, z - 0.24), (TRIM - 0.06, z - 0.225), (TRIM - 0.06, z - 0.205), (TRIM - 0.03, z - 0.205), (TRIM - 0.03, z - 0.235), (TRIM, z - 0.235),
                           (TRIM, z - 0.03), (-0.30, z), (-WALL - 0.04, z)], "trim", step=3)
    # The plinth stands out 3 cm. On the left its edge is level, on the right it climbs with the street.
    a, b = left(-END), left(-IN)
    o.plinth.panel(path, Polygon([(a, -0.95), (b, -0.95), (b, 0.77), (a, 0.77)]), 0.03, -0.02, "base", "base", "base", "base")
    o.plinth.panel(path, Polygon([(at[0], -0.95), (at[1], -0.95), (at[1], 0.77), (at[0], 0.77)]), 0.03, -0.02, "base", "base", "base", "base")
    a, b = right(IN + 0.25), right(END)
    o.plinth.panel(path, Polygon([(a, -0.6), (b, -0.6), (b, 1.22), (a, 0.79)]), 0.03, -0.02, "base", "base", "base", "base")
    o.plinth.panel(path, Polygon([(at[6], -0.6), (at[7], -0.6), (at[7], 1.22), (at[6], 1.22)]), 0.03, -0.02, "base", "base", "base", "base")
    for x in (-27.0, -14.0, 14.0, 27.0):
        o.pipe(path, back(x + 1.95), RISE * x, CORNICE - 0.30)
    return path, mid


def attic(o):
    """The upper volume. Over the two blocks it is set back 30 cm. The rounded corners and the middle rise sheer from the pavement to the parapet."""
    y = FRONT + 0.30
    corner = lambda k, r: ("arc", (-IN, FRONT + R), r, -90, 0) if k < 0 else ("arc", (IN, FRONT + R), r, 180, 270)
    ring = Path(("line", (LEFT, BACK - 0.3), (LEFT, y)), ("line", (LEFT, y), (-IN, y)), ("line", (-IN, y), (-IN, FRONT)), corner(-1, R),
                ("line", (-IN + R, FRONT + D), (IN - R, FRONT + D)), corner(1, R), ("line", (IN, FRONT), (IN, y)),
                ("line", (IN, y), (RIGHT, y)), ("line", (RIGHT, y), (RIGHT, BACK - 0.3)), ("line", (RIGHT, BACK - 0.3), (LEFT, BACK - 0.3)), closed=True)
    o.walls.wall(ring, 0.30, CORNICE - 0.04, COPING - 0.16, back="wall", step=3)
    c = lambda z, h, out, t=0.30: [(-t - 0.05, z - h), (0.004, z - h), (out - 0.05, z - h + 0.012), (out - 0.05, z - h + 0.03), (out - 0.025, z - h + 0.03), (out - 0.025, z - h), (out, z - h), (out, z - 0.025), (-t - 0.05, z)]
    o.trims.profile(ring, c(COPING, 0.20, 0.17), "trim", step=3)
    # The parapet is a hair behind the wall it stands on. It returns into the roof at both ends, where its coping stops short.
    e, far = 0.015, FRONT + 3.4
    top = Path(("line", (-IN, far), (-IN, FRONT + e)), corner(-1, R - e), ("line", (-IN + R - e, FRONT + R), (-IN + R - e, FRONT + D + e)), ("line", (-IN + R - e, FRONT + D + e), (IN - R + e, FRONT + D + e)),
               ("line", (IN - R + e, FRONT + D + e), (IN - R + e, FRONT + R)), corner(1, R - e), ("line", (IN, FRONT + e), (IN, far)))
    o.walls.wall(top, 0.26, COPING - 0.10, CAP - 0.16, back="wall", step=3)
    o.trims.profile(top, c(CAP, 0.22, 0.17, 0.26), "trim", top.at[1], top.at[-2], step=3)
    for k in (-1, 1):
        x0, x1 = sorted((k * IN + k * 0.02, k * IN - k * 0.30))
        o.trims.slab(box(x0, FRONT + 0.40, x1, far + 0.02), CAP - 0.16, CAP - 0.10, "trim")
    inside = Polygon(outline(ring)).buffer(-0.28, join_style=2)
    o.floors.slab(inside, 10.10, 10.62, "roof", under="inside")
    for x0, x1 in ((-END + 0.40, LEFT + 0.02), (RIGHT - 0.02, END - 0.40)):
        o.floors.slab(box(x0, FRONT + 0.40, x1, BACK - 0.40), 9.10, 9.32, "roof", under="inside")
    # Two chimneys at each end of the upper roof, the front one in both photographs, the second in the street picture. The second on the right is (inferred).
    for x, front in ((LEFT + 0.62, FRONT + 1.42), (RIGHT - 0.62, FRONT + 1.10)):
        for py in (front, FRONT + 8.46):
            o.walls.slab(box(x - 0.24, py - 0.24, x + 0.24, py + 0.24), 10.55, 11.98, "wall")
            for u, v in ((-0.19, -0.19), (0.19, -0.19), (0.19, 0.19), (-0.19, 0.19)):
                o.walls.slab(box(x + u - 0.05, py + v - 0.05, x + u + 0.05, py + v + 0.05), 11.98, 12.16, "wall")
            o.trims.slab(box(x - 0.29, py - 0.29, x + 0.29, py + 0.29), 12.16, 12.24, "trim")


def portal(o):
    """The frame of cement stone: flat jambs and lintel, a rolled soffit, and piers of the same curve mitred into it."""
    b, m, n, joint = o.cast, "cast", 22, F + 3.42
    y1 = FRONT + D + 0.35
    e = 0.0012
    # Lintel in three lengths, jambs in two.
    for x0, x1 in ((-FRAME, -PIER), (-PIER, PIER), (PIER, FRAME)):
        b.slab(box(x0 + (e if x0 > -FRAME else 0), FACE, x1 - (e if x1 < FRAME else 0), y1), SPRING + e, LINTEL, m)
    for k in (-1, 1):
        x0, x1 = sorted((k * JAMB, k * FRAME))
        for z0, z1 in ((F - 0.30, joint - e), (joint + e, SPRING - e)):
            b.slab(box(x0, FACE, x1, y1), z0, z1, m)
    b.slab(box(-FRAME + 0.02, FACE + 0.02, FRAME - 0.02, y1 - 0.02).difference(box(-JAMB - 0.02, -99, JAMB + 0.02, 99)), F - 0.2, SPRING, "joint")
    turn = [pi / 2 * i / n for i in range(n + 1)]
    deep, half = (lambda a: FACE + ROLL * (1 - cos(a))), (lambda a: ROLL * sin(a))
    # The roll of the soffit between the piers.
    for x0, x1 in ((-JAMB, -PIER), (-PIER, PIER), (PIER, JAMB)):
        for a, c in zip(turn, turn[1:]):
            b.face([(x0 + half(a), deep(a), SPRING - half(a)), (x0 + half(c), deep(c), SPRING - half(c)), (x1 - half(c), deep(c), SPRING - half(c)), (x1 - half(a), deep(a), SPRING - half(a))], m)
        b.slab(box(x0 + ROLL, FACE + ROLL, x1 - ROLL, DOORS + 0.14), SPRING - ROLL, SPRING - ROLL + 0.3, m)
    # Half-round piers and quarter-round jambs.
    for x, ks in ((-PIER, (-1, 1)), (PIER, (-1, 1)), (-JAMB, (1,)), (JAMB, (-1,))):
        for k in ks:
            for a, c in zip(turn, turn[1:]):
                p, q = (x + k * half(a), deep(a)), (x + k * half(c), deep(c))
                for z0, za, zc in ((F - 0.02, joint - e, joint - e), (joint + e, SPRING - half(a), SPRING - half(c))):
                    f = [(*p, z0), (*q, z0), (*q, zc), (*p, za)]
                    b.face(f if k > 0 else f[::-1], m)
                b.face([(x, FACE + ROLL, joint), (*q, joint), (*p, joint)], "joint")
    for x0, x1 in ((-PIER - ROLL, -PIER + ROLL), (PIER - ROLL, PIER + ROLL), (-FRAME + 0.02, -JAMB + ROLL), (JAMB - ROLL, FRAME - 0.02)):
        b.slab(box(x0, FACE + ROLL, x1, DOORS + 0.14), F - 0.02, SPRING, m)
    line = Path.poly([(-6, DOORS), (6, DOORS)])
    top = SPRING - ROLL
    each = PIER - ROLL
    for k in (-1, 1):
        leaf(o, line, 6 + k * each / 2, F + 0.012, each - 0.006, top - F - 0.02, k, False)
        w = JAMB - PIER - 2 * ROLL
        leaf(o, line, 6 + k * (PIER + ROLL + w / 2), F + 0.012, w - 0.012, top - F - 0.02, -k, True)
    o.wood.block(line, 6 - 0.017, 6 + 0.017, F + 0.02, top - 0.02, 0.044, 0.026, "steelwork")


def leaf(o, path, s, z, w, h, hand, glazed):
    """One iron leaf: glass in thirds over a sheeted foot, and in front of it bars that bend from upright to upright.

    All four leaves carry the same pattern. The two of the main door have a plain panel over the glass. hand is the side of the lock."""
    f, k = "steelwork", h / 4.40
    zt = z + h
    down = lambda v: zt - v * k
    whole = rect(s, z, w, h)
    a, b = s - w / 2 + 0.07, s + w / 2 - 0.07
    q = (b - a) / 4
    foot, head = down(2.20), down(0.08 if glazed else 0.31)
    light = box(a, foot, b, head)
    o.wood.panel(path, whole.difference(light).difference(box(a, z + 0.09, b, foot - 0.03)), 0.026, -0.026, f, f, f, f)
    o.wood.panel(path, box(a - 0.01, z + 0.08, b + 0.01, foot - 0.02), 0.006, -0.006, f, f, f, f)
    o.panes.panel(path, light.buffer(0.004, join_style=2), 0.003, -0.003, "glass", "glass", "glass", "glass")
    rows = 7 if glazed else 6
    for i in range(1, 3):
        u = a + (b - a) * i / 3
        o.wood.block(path, u - 0.008, u + 0.008, foot, head, 0.018, 0.004, f)
        o.wood.block(path, u - 0.008, u + 0.008, foot, head, -0.004, -0.018, f)
    for i in range(1, rows):
        v = foot + (head - foot) * i / rows
        o.wood.block(path, a, b, v - 0.008, v + 0.008, 0.016, 0.0035, f)
        o.wood.block(path, a, b, v - 0.008, v + 0.008, -0.0035, -0.016, f)
    wide, d1, d0 = 0.038, 0.048, 0.020

    def bent(u0, v0, u1, end, relief=False):
        """A bar that leaves the upright at u0 level, turns down over one quarter and runs on to a depth."""
        r = abs(u1 - u0)
        n = 14
        side = 1 if u1 > u0 else -1
        out = [(u0 + side * r * sin(pi / 2 * i / n), down(v0) - r * (1 - cos(pi / 2 * i / n))) for i in range(n + 1)] + [(u1, down(end))]
        out = [out[0]] + [p for p, prev in zip(out[1:], out) if abs(p[0] - prev[0]) + abs(p[1] - prev[1]) > 1e-4]
        shape = LineString(out).buffer(wide / 2, cap_style=2, join_style=1)
        o.wood.panel(path, shape, 0.026 if relief else d1, 0.004 if relief else d0, f, f, f, f, step=99)

    bar = lambda u0, u1, v, relief=False: o.wood.panel(path, box(u0, down(v) - wide / 2, u1, down(v) + wide / 2), 0.0265 if relief else d1 + 0.001, 0.004 if relief else d0, f, f, f, f)
    bent(a, 0.33, a + q, 1.84)
    bent(b, 0.33, b - q, 1.84)
    o.wood.panel(path, box(a + 2 * q - wide / 2, down(0.63), a + 2 * q + wide / 2, down(0.31)), d1, d0, f, f, f, f)
    bar(a - 0.03, b + 0.03, 0.63)
    bar(a - 0.03, b + 0.03, 1.84)
    bent(a + q, 0.94, a + 2 * q, 2.20)
    bent(a, 2.22, a + q, 4.30, True)
    bent(a + 2 * q, 2.22, a + 3 * q, 4.30, True)
    o.wood.panel(path, box(a + 2 * q - wide / 2, down(3.09), a + 2 * q + wide / 2, down(2.20)), 0.026, 0.004, f, f, f, f)
    bar(a, b, 3.09, True)
    bent(a + q, 3.40, a + 2 * q, 4.30, True)
    e = s + hand * (w / 2 - 0.045) * -1
    o.iron.tube([path.map(e, z + 0.98, 0.026), path.map(e, z + 0.98, 0.085), path.map(e, z + 1.40, 0.085), path.map(e, z + 1.40, 0.026)], 0.011, "brass", 10)
    for v in (0.30, h * 0.5, h - 0.30):
        u = s + hand * (w / 2 + 0.001)
        o.iron.tube([path.map(u, z + v - 0.07, 0.034), path.map(u, z + v + 0.07, 0.034)], 0.013, f, 8)


def flight(o, path):
    """Four low steps that run from one rounded corner to the other. The slope of the street buries them one by one towards the right."""
    walls = Polygon(outline(path)).buffer(0)
    for k in range(4):
        y = FRONT + 1.30 - 0.33 * k
        q = box(-IN, y, IN, FRONT + D + 0.25 if k == 0 else y + 0.36).difference(walls.difference(box(-FRAME, -99, FRAME, 99)))
        o.plinth.slab(q, -0.55, F - 0.155 * k - (0.001 if k else 0), "tread")
    o.floors.slab(box(-FRAME + 0.3, FACE + 0.02, FRAME - 0.3, DOORS + 0.4), F - 0.25, F - 0.0015, "tread")


def masts(o):
    """Two masts on iron arms before the middle wall. The postcard and the later view both show the flag on the right-hand one."""
    y = FRONT + 1.38
    for x, _, top in MASTS.values():
        o.iron.turned(x, y, [(0, 9.74), (0.062, 9.74), (0.066, 9.80), (0.066, 11.6), (0.058, 13.2), (0.036, top), (0, top)], "staff", 20)
        o.iron.turned(x, y, [(0, top - 0.005), (0.075, top), (0.075, top + 0.03), (0.02, top + 0.045)] + [(0.05 * sin(pi * k / 10), top + 0.095 - 0.05 * cos(pi * k / 10)) for k in range(1, 10)] + [(0, top + 0.145)], "staff", 20)
        for z in (9.84, 10.11, 10.40, 11.10, 11.41):
            o.iron.turned(x, y, [(0.064, z), (0.096, z), (0.096, z + 0.075), (0.064, z + 0.075)], "steelwork", 20)
        for z in (10.15, 11.45):
            for k in (-1, 1):
                o.iron.tube([(x + k * 0.085, y, z), (x + k * 0.085, FRONT + D + 0.34, z)], 0.017, "steelwork", 8)
            o.iron.slab(box(x - 0.17, FRONT + D + 0.285, x + 0.17, FRONT + D + 0.31), z - 0.11, z + 0.11, "steelwork")
        for k in (-1, 1):
            o.iron.tube([(x + k * 0.085, y, 9.84), (x + k * 0.085, y, 11.47)], 0.011, "steelwork", 8)
        o.iron.tube([(x + 0.078, y - 0.03, top - 0.02), (x + 0.088, y - 0.04, 14.0), (x + 0.08, y - 0.075, 10.4)], 0.004, "cloth", 6)
        o.iron.tube([(x + 0.05, y - 0.075, 10.30), (x + 0.05, y - 0.13, 10.36), (x + 0.05, y - 0.13, 10.48)], 0.008, "steelwork", 6)


def tiles(o, x0, y0, x1, y1, edge=0.40, size=0.20):
    """Cement tiles set cornerwise: red squares of four, small black ones at their corners, cream between, and two rows of black at the sides."""
    j, z = 0.0012, F
    put = lambda q, m: o.tile.slab(q, z - 0.010, z, m) if q.area > 2e-4 else None
    o.tile.slab(box(x0, y0, x1, y1), z - 0.03, z - 0.0015, "joint")
    field = box(x0, y0 + edge, x1, y1 - edge)
    n = int((x1 - x0) / size)
    for k in range(n + 1):
        for v in range(int(edge / size)):
            for base in (y0 + v * size, y1 - edge + v * size):
                put(box(x0 + k * size + j, base + j, min(x0 + (k + 1) * size, x1) - j, base + size - j), "blacktile")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    reach = int(((x1 - x0) + (y1 - y0)) / size) + 3
    k = sqrt(0.5)
    for a in range(-reach, reach):
        for b in range(-reach, reach):
            u, v = (a + 0.5) * size, (b + 0.5) * size
            px, py = cx + (u - v) * k, cy + (u + v) * k
            if not (x0 - size < px < x1 + size and y0 + edge - size < py < y1 - edge + size):
                continue
            s = size / 2 - j
            q = Polygon([(px + (du - dv) * k, py + (du + dv) * k) for du, dv in ((-s, -s), (s, -s), (s, s), (-s, s))])
            if not field.contains(q):
                q = q.intersection(field.buffer(-j, join_style=2))
            p = (a % 3, b % 3)
            put(q, "blacktile" if p == (2, 2) else "redtile" if 2 not in p else "creamtile")


def architrave(q, wide):
    """The flat moulding round a doorway, open at the floor."""
    x0, y0, x1, y1 = q.bounds
    return box(x0 - wide, y0, x1 + wide, y1 + wide).difference(box(x0, y0 - 1, x1, y1))


def lamp(o, x, y, ceiling, drop=1.25, bulb="milk"):
    """A white enamel cone on a cord."""
    z = ceiling - drop
    o.iron.turned(x, y, [(0, ceiling), (0.05, ceiling), (0.045, ceiling - 0.035), (0, ceiling - 0.04)], "white", 20)
    o.iron.tube([(x, y, ceiling - 0.03), (x, y, z + 0.17)], 0.004, "iron", 6)
    o.iron.turned(x, y, [(0.018, z + 0.18), (0.028, z + 0.16), (0.032, z + 0.10), (0.21, z), (0.216, z - 0.008), (0.205, z - 0.004), (0.028, z + 0.092), (0.0, z + 0.092)], "white", 32)
    o.soft.turned(x, y, [(0, z - 0.035)] + [(0.045 * sin(pi * k / 10), z + 0.01 - 0.045 * cos(pi * k / 10)) for k in range(1, 9)] + [(0.018, z + 0.085)], bulb, 20)


def rooms(o, path):
    """The hall behind the doors, the long passage, and enough of the rooms for the windows to look into."""
    plan = Polygon(outline(path)).buffer(-WALL + 0.02, join_style=2)
    o.floors.slab(plan, F - 0.30, F - 0.032, "hall", under="inside")
    o.floors.slab(plan, G - 0.30, G, "hall", under="inside")
    o.floors.slab(plan.intersection(box(LEFT, -99, RIGHT, 99)), 9.80, 10.10, "inside", under="inside")        # the end strips have their own roof, below the cornice
    y0, y1 = HALL
    p0, p1 = PASS
    c = G - 0.30
    side = 5.30
    tiles(o, -side + 0.01, DOORS + 0.08, side - 0.01, y1 + 0.16)
    tiles(o, LEFT + 0.4, p0 + 0.005, RIGHT - 0.4, p1 - 0.005)
    # Hall: side walls, and the screen towards the passage with a glazed door on the axis and an opening on each side.
    for k in (-1, 1):
        x = k * side
        ends = [(x, y1), (x, FRONT + D + 0.40)]
        o.inner.wall(Path.poly(ends if k < 0 else ends[::-1]), 0.14, F, c, face="inside", back="inside")
    screen = Path.poly([(-side, y1), (side, y1)])
    ways = [rect(side, F, 2.60, 3.55), rect(side - 3.55, F, 1.50, 2.70), rect(side + 3.55, F, 1.50, 2.70)]
    o.inner.wall(screen, 0.15, F, c, ways, face="inside", back="inside")
    glass_door(o, screen, side, 2.60, 3.55)
    for s in (side - 3.55, side + 3.55):
        q = rect(s, F, 1.50, 2.70)
        o.inner.panel(screen, architrave(q, 0.09), 0.018, -0.168, "door", "door", "door", "door")
    for x in (-2.75, 0.0, 2.75):
        o.inner.slab(box(x - 0.16, DOORS + 0.10, x + 0.16, y1 + 0.01), c - 0.34, c + 0.01, "inside")
    for x in (-1.38, 1.38, -4.0, 4.0):
        o.globe(x, -1.6, c, 0.85, 0.17)
    # Passage: deep doorways on both sides, flat beams, a rail at the height of their heads, a light at each end.
    doors = [9.0, 13.4, 15.6, 19.8, 22.0, 26.2]
    ajar = {(1, 13.4), (1, 19.8), (1, 26.2), (-1, 9.0), (-1, 15.6), (-1, 22.0)}   # doors on the street side that stand open and let the morning in
    lo, hi = LEFT + 0.35, RIGHT - 0.35
    for y, flip in ((p0, 1), (p1, -1)):
        # Each wall is drawn with its face to the passage, so that its thickness runs away from it.
        face = Path.poly([(lo, y), (hi, y)]) if flip < 0 else Path.poly([(hi, y), (lo, y)])
        at = (lambda x: x - lo) if flip < 0 else (lambda x: hi - x)
        ways = [(k, x) for x in doors for k in (-1, 1)]
        holes = [rect(at(k * x), F, 1.02, 2.48) for k, x in ways]
        skip = [box(min(at(-side), at(side)), 0, max(at(-side), at(side)), 9)] if flip > 0 else [rect(at(0), F, 2.10, 2.90)]
        shape = box(0, F, hi - lo, c).difference(unary_union(holes + skip))
        o.inner.panel(face, shape, 0.0, -0.32, "inside", "inside", "inside", "inside")
        for q, way in zip(holes, ways):
            s = (q.bounds[0] + q.bounds[2]) / 2
            open_ = flip > 0 and way in ajar
            leaf_ = Path.poly([(face.map(s - 0.50, 0, -0.30).x, p0 - 0.33), (face.map(s - 0.50, 0, -0.30).x, p0 - 1.33)]) if open_ else face
            off, u = (0.28, 0.50) if open_ else (0.0, s)
            o.inner.panel(face, architrave(q, 0.07), 0.014, -0.01, "door", "door", "door", "door")
            o.wood.panel(leaf_, rect(u, F + 0.006, 1.00, 2.46).difference(unary_union([rect(u, F + 0.16, 0.74, 0.86), rect(u, F + 1.18, 0.74, 1.12)])), off - 0.255, off - 0.30, "door", "door", "door", "door")
            for v, g in ((0.16, 0.86), (1.18, 1.12)):
                o.wood.panel(leaf_, rect(u, F + v - 0.01, 0.76, g + 0.02), off - 0.268, off - 0.287, "door", "door", "door", "door")
            o.iron.tube([leaf_.map(u + 0.42, F + 1.06, off - 0.255), leaf_.map(u + 0.42, F + 1.06, off - 0.205), leaf_.map(u + 0.31, F + 1.06, off - 0.205)], 0.009, "brass", 8)
            x = face.map(s, 0, 0).x
            o.tile.slab(box(x - 0.51, min(y, y - flip * 0.32), x + 0.51, max(y, y - flip * 0.32)), F - 0.03, F - 0.0005, "blacktile")
        cuts = unary_union([q.buffer(0.07) for q in holes] + skip)
        rail = box(0, F + 2.55, hi - lo, F + 2.59).difference(cuts)
        o.inner.panel(face, rail, 0.016, -0.005, "inside", "inside", "inside", "inside")
        o.inner.panel(face, box(0, F, hi - lo, F + 0.12).difference(cuts), 0.014, -0.005, "blacktile", "blacktile", "blacktile", "blacktile")
    for x in [k * (6.4 + 4.6 * i) for i in range(5) for k in (-1, 1)] + [0.0]:
        o.inner.slab(box(x - 0.15, p0 - 0.02, x + 0.15, p1 + 0.02), c - 0.36, c + 0.01, "inside")
    for x in [k * (8.7 + 4.6 * i) for i in range(5) for k in (-1, 1)] + [-3.2, 3.2]:
        # Keep the last three shades. The unlit bulbs leave the fanlight visible from the east end.
        lamp(o, x, (p0 + p1) / 2, c, bulb="off" if x < -17 else "milk")
    for k in (-1, 1):
        x = (LEFT if k < 0 else RIGHT) - k * 0.35
        line = Path.poly([(x, p0 - 0.1), (x, p1 + 0.1)] if k < 0 else [(x, p1 + 0.1), (x, p0 - 0.1)])
        mid = line.length / 2
        way, over = rect(mid, F, 1.20, 2.40), rect(mid, F + 2.95, 1.50, 0.62)
        o.inner.wall(line, 0.14, F, c, [way, over], face="inside", back="inside")
        casement(o.wood, o.panes, line, mid, F + 2.95, 1.50, 0.62, 3, 1, -0.07, "sash", None, muntin=0.02, frame=0.04, stile=0.035)
        o.door(line, mid, F, 1.20, 2.40, leaf=2.40, leaves=1, d=-0.07, mat="door", rows=2)
        # Beyond it the end of the building has a window of its own, so daylight reaches the passage.
        o.globe(k * 31.2, (p0 + p1) / 2, c, 0.7, 0.16)
    # The wall you see through each open door is painted green to the height of a shoulder, as barracks rooms were, with a dark line on top.
    for x in SEEN:
        o.inner.cube(x + 0.055, FRONT + WALL, F, x + 0.066, p0 - 0.31, F + 1.42, "door")
        o.inner.cube(x + 0.055, FRONT + WALL, F + 1.42, x + 0.068, p0 - 0.31, F + 1.45, "blacktile")
    # Cross walls and lamps of the rooms on either side, on both floors.
    for lo_, hi_ in ((F, c), (G, 9.80)):
        for x in (-28.7, -24.2, -17.7, -10.6, 10.6, 17.7, 24.2, 28.7):
            for a, b in ((FRONT + WALL - 0.02, p0 - 0.30), (p1 + 0.30, BACK - WALL + 0.02)):
                o.inner.wall(Path.poly([(x, a), (x, b)]), 0.12, lo_, hi_, face="inside", back="inside")
        for x in (-21.0, -14.2, 14.2, 21.0):
            o.globe(x, -3.2, hi_, 0.9, 0.17)
            o.globe(x, 5.0, hi_, 0.9, 0.17)
    for y in (p0 - 0.15, p1 + 0.15):
        o.inner.wall(Path.poly([(LEFT + 0.4, y), (RIGHT - 0.4, y)]), 0.12, G, 9.80, face="inside", back="inside")
    for x in (-3.2, 3.2):
        o.globe(x, -2.6, 9.80, 0.9, 0.17)


def glass_door(o, path, s, w, h):
    """The inner doors on the axis: iron again, with small panes to the top, as they are seen through the open leaves today."""
    f = "steelwork"
    z = F
    o.wood.panel(path, rect(s, z, w, h).difference(rect(s, z - 1, w - 0.10, h + 0.95)), -0.045, -0.105, f, f, f, f)
    m = z + 2.52
    o.wood.block(path, s - w / 2 + 0.05, s + w / 2 - 0.05, m, m + 0.06, -0.045, -0.105, f)
    for a, b, z0, z1 in ((s - 1.25, s - 0.003, z + 0.01, m), (s + 0.003, s + 1.25, z + 0.01, m), (s - 1.25, s + 1.25, m + 0.06, z + h - 0.05)):
        frame = box(a, z0, b, z1)
        foot = 0.34 if z0 < m else 0.05
        light = box(a + 0.06, z0 + foot, b - 0.06, z1 - 0.05)
        o.wood.panel(path, frame.difference(light), -0.055, -0.095, f, f, f, f)
        o.panes.panel(path, light, -0.073, -0.077, "glass", "glass", "glass", "glass")
        x0, y0, x1, y1 = light.bounds
        n, r = round((x1 - x0) / 0.36), round((y1 - y0) / 0.36)
        for i in range(1, n):
            u = x0 + (x1 - x0) * i / n
            o.wood.block(path, u - 0.008, u + 0.008, y0, y1, -0.060, -0.090, f)
        for i in range(1, r):
            v = y0 + (y1 - y0) * i / r
            o.wood.block(path, x0, x1, v - 0.008, v + 0.008, -0.062, -0.088, f)
    for k in (-1, 1):
        o.iron.tube([path.map(s + k * 0.05, z + 0.95, -0.055), path.map(s + k * 0.05, z + 0.95, 0.0), path.map(s + k * 0.05, z + 1.30, 0.0), path.map(s + k * 0.05, z + 1.30, -0.055)], 0.009, "brass", 8)


HEDGES = [[(-8.6, -33.0), (-8.6, -21.3), (-2.2, -21.3)], [(8.2, -21.3), (22.0, -21.3)], [(24.5, -21.3), (36.5, -21.3)]]
# Foot of each tree and its crown: middle from the foot, breadth, lowest and highest point, stems, seed
TREES = [(-6.4, -24.0, (0.1, 0.0, 2.3, 1.7, 3.4), 1, 41), (-6.0, -30.2, (-0.2, 0.1, 2.6, 1.8, 3.8), 1, 42), (9.8, -24.2, (0.2, 0.1, 2.5, 1.7, 3.7), 1, 43), (15.6, -23.8, (0.0, -0.2, 2.2, 1.6, 3.3), 2, 44),
         (21.4, -24.4, (0.3, 0.0, 2.8, 1.8, 4.0), 1, 45), (27.4, -23.9, (-0.1, 0.2, 2.4, 1.7, 3.6), 1, 46), (33.6, -24.3, (0.1, 0.0, 2.7, 1.8, 3.9), 2, 47), (12.6, -31.0, (0.2, 0.0, 2.5, 1.7, 3.7), 1, 48),
         (24.6, -31.6, (0.0, 0.1, 2.3, 1.6, 3.4), 1, 49), (34.5, -32.4, (-0.2, 0.0, 2.6, 1.7, 3.8), 1, 50)]


def square(group, mats):
    """The near side of the square across the street: a low hedge, young trees and tufts in the gravel, all following the slope."""
    s = Works("Piazza", mats, group)
    rnd = random.Random(24)
    for points in HEDGES:
        s.hedge(points, 0.40, 0.48)
    for x, y, *_ in TREES:
        s.border(Point(x, y).buffer(0.55), 0.0, dense=10.0, tall=(0.06, 0.16))
    for _ in range(26):
        s.border(Point(rnd.uniform(-7, 36), rnd.uniform(-36, -23)).buffer(rnd.uniform(0.15, 0.5)), 0.0, dense=12.0, tall=(0.05, 0.18))
    out = s.make()
    plume, bark = tamarisk.plume(), tamarisk.bark()
    for x, y, crown, stems, seed in TREES:
        ob = tamarisk.tree("Piazza • tamarisk", seed, (bark, plume), crown, stems=stems)
        ob.data.transform(Matrix.Translation((x, y, 0)))
        out.append(ob)
        group.objects.link(ob)
    for ob in out:
        ob.name = ob.name if ob.name.startswith("Piazza") else f"Piazza • {ob.name}"
        ob.data.transform(Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (RISE, 0, 1, 0), (0, 0, 0, 1))))


def build(key="regina"):
    mats = common()
    tile = lambda name, c: M.tiles(name, c, c, size=40.0, rough=0.20, plain=True)
    mats.update(wall=M.plaster("Barracks ochre render", "ceb48c", grain=1.1, dust=0.25), trim=M.plaster("Barracks white cement", "ebe5d6", grain=0.6, dust=0.2),
                base=M.plaster("Barracks plinth render", "a99a82", grain=1.2, dust=0.5), sash=M.paint("Barracks green sash", "3a463d", 0.42),
                steelwork=M.paint("Barracks green iron", "26332d", 0.42, 0.25), cast=M.plaster("Cement stone", "a19a8a", rough=0.82, grain=1.5, dust=0.35),
                tread=M.plaster("Cement tread", "b4aa97", rough=0.86, grain=1.2, dust=0.5), staff=M.paint("Varnished staff", "62564a", 0.4),
                door=M.paint("Barracks door green", "7f9384", 0.36), white=M.paint("White enamel", "efece2", 0.18),
                redtile=tile("Red cement tile", "61302a"), creamtile=tile("Cream cement tile", "cbbd9c"), blacktile=tile("Black cement tile", "2a2826"))
    mats["off"] = fittings.opal("Bulb in daylight", day=0.)
    o = Works("Caserma Regina", mats)
    o.reveals = Body("Splayed reveals", o.group, 0.004)
    o.cast = Body("Portal of cement stone", o.group, 0.004)
    o.tile = Body("Cement tiles", o.group)
    path, mid = shell(o)
    attic(o)
    portal(o)
    flight(o, path)
    masts(o)
    rooms(o, path)
    arredi.regina(o.group, F)
    square(o.group, mats)            # not among the parts returned, or the street would be led round the hedge
    return o.group, mats, o.make() + [b.make(mats) for b in (o.reveals, o.cast, o.tile)]
