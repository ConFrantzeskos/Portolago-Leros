"""Dogana, Ufficio Porto and Caserma Finanza (register 23), Rodolfo Petracco, opened 28 November 1933.

What governs each part
* The sheet "Prospetto sviluppato", 1:100, Rodi, II-1933-XI (Martinoli and Perotti 1999, p. 253). It unfolds the
  three public faces into one: the avenue (west), the splayed corner and the sea front (south). Its figures are
  0.15 + 3.50 + 0.15 + 3.50 + 0.40 + 0.30 = 8.00 m on the left and 1.35 + 3.25 + 1.60 + 1.80 = 8.00 m on the right.
  Positions along the wall are read from the print at 32 px to the metre, which closes on 8.00 m in height and on the
  detected roof outline (21.9 by 16.9 m) in plan. The print gives them to about 5 cm, and makes the sea front 22.4 m.
  The outline is good to about half a metre, so the print is followed.
* The text beside it: a period photograph shows brick fields between the openings and no shutters. The sheet draws
  shutters. The brick follows the photograph, so it fills the bands where the shutters are drawn.
* The aerial view of 1938 (Isychos 1989, p. 154, in Aslanidi, NTUA, fig. 6.6): flat roof with white parapets, the
  walled roof enclosure behind the corner, the rear with a brick band, three small lights and three downpipes, a brick
  panel below them, the end of the loading platform, and two ship's boats drawn up behind.
* The maiolica panel photographed on p. 253: 3 by 4 tiles, crown, shield with the Savoy cross, collar, ribbon with
  the motto FERT and the words REGIA DOGANA. The photograph also shows a pair of fasces beside the shield. They are left out here.
  The sheet draws a flag on the staff. The model hangs it there (see dress.py).

Inferred: the corner angle (45 degrees), terrace and canopy depth, everything on the north side, colours, the vestibule,
the plan of the rooms, the stair and all furniture. A later account says the balcony columns were altered after
the war. The columns here are the ones on the sheet.

Sheet axes: x runs along the sea front, away from the avenue. y runs along the avenue, away from the sea. z = 0 is the pavement.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
import random

import bpy
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import arredi
import kit
from kit import Body, Path, coping, ledge, pieces, rect, triangles
import materials as M

DEEP, WIDE, CUT = 16.90, 22.40, 7.25
A, B, END = DEEP - CUT, DEEP - CUT + CUT * sqrt(2), DEEP - CUT + CUT * sqrt(2) + WIDE - CUT
MID, HALF = (A + B) / 2, (B - A) / 2
T = 0.45
GF, FF, TOP, ROOF, HIGH = 0.15, 3.80, 7.30, 7.70, 8.00
LOW, UP = (1.45, 3.10), (4.60, 6.20)     # the two bands of openings and brick
BLOCK = 3.10                             # half the width of the raised block
FRONT = 1.55                             # terrace projection (inferred)
OUT = Polygon([(0, DEEP), (0, CUT), (CUT, 0), (WIDE, 0), (WIDE, DEEP)])
IN = OUT.buffer(-T, join_style=2)
K = sqrt(0.5)

SITES = {"customs": dict(site="23", sheet=(11.2, 8.45), grid=(2873.05, -3936.68), turn=-11.5, level=1.75,
                         plot=[(-2.6, 24), (-2.6, 6.2), (6.2, -2.6), (30, -2.6), (30, 24)],
                         fore=[(-5.0, 18.5), (0.2, 18.5), (0.2, 7.4), (7.4, 0.2), (24.0, 0.2), (24.0, -4.6), (10.5, -4.6), (1.6, -12.4), (-2.6, -9.0), (-5.0, 5.0)],     # cement from the step to the footpath
                         street=[(-12, 30), (-12, -2), (-2, -12), (40, -12), (40, -2.6), (6.2, -2.6), (-2.6, 6.2), (-2.6, 30)])}


def uv(u, v):
    """A point set out from the middle of the splayed corner: u along it, v into the building."""
    return CUT / 2 + (u + v) * K, CUT / 2 + (v - u) * K


def uvbox(u0, v0, u1, v1):
    return Polygon([uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)])


VIEWS = dict(
    corner=dict(at=(-11.5, -9.5, 1.65), to=(4.2, 4.4, 4.1), lens=30, day="1939-03-21", hour=16.0, sky="blue soft"),
    front=dict(at=(*uv(0, -17.5), 1.65), to=(*uv(0, 0), 4.35), lens=30, day="1939-03-21", hour=15.75, sky="blue"),
    sea=dict(at=(29.5, -12.5, 1.65), to=(10.5, 0.4, 3.9), lens=30, day="1939-03-21", hour=16.25, sky="blue"),
    avenue=dict(at=(-9.8, 20.5, 1.65), to=(0.6, 5.5, 4.0), lens=32, day="1939-03-21", hour=15.5, sky="blue"),
    entrance=dict(at=(*uv(-1.9, -6.2), 1.6), to=(*uv(0.3, 1.0), 1.95), lens=35, day="1939-03-21", hour=16.0, sky="blue", stops=0.0),
    canopy=dict(at=(*uv(-6.4, -7.4), 1.6), to=(*uv(-0.6, -0.8), 5.9), lens=55, day="1939-03-21", hour=16.0, sky="blue"),
    arms=dict(at=(-4.6, 11.0, 2.6), to=(0.0, 10.35, 5.1), lens=70, day="1939-03-21", hour=15.0, sky="blue"),
    dock=dict(at=(15.2, -6.6, 1.6), to=(20.2, 0.0, 2.35), lens=38, day="1939-03-21", hour=16.0, sky="blue"),
    brick=dict(at=(-2.3, 6.9, 1.6), to=(0.0, 9.1, 2.25), lens=50, day="1939-03-21", hour=15.5, sky="blue"),
    rear=dict(at=(36.0, 24.0, 1.7), to=(20.0, 7.0, 3.6), lens=30, day="1939-05-21", hour=7.0, sky="blue soft"),
    hall=dict(at=(*uv(-0.9, 2.75), 1.7), to=(*uv(0.35, 8.0), 2.15), lens=18, day="1939-03-21", hour=15.75, sky="blue", stops=4.4),
    landing=dict(at=(*uv(2.1, 5.0), 5.4), to=(*uv(-0.7, -1.0), 5.0), lens=20, day="1939-03-21", hour=15.75, sky="blue", stops=1.6),
    air=dict(at=(-22, -20, 19), to=(9, 7, 3.5), lens=35, day="1939-03-21", hour=16.0, sky="blue"),
)
for _v in VIEWS.values():
    _v["site"] = "customs"

_day = dict(day="1939-03-21", sky="blue")
SHOTS = [
    dict(shot="customs-1-approach", site="customs", light=dict(hour=16.0, **_day), keys=[
        (0, (*uv(-8.6, -19.4), 1.65), (*uv(0.4, 0), 6.7), 24), (4.5, (*uv(-6.2, -14.4), 1.65), (*uv(0.2, 0), 5.7), 25), (9, (*uv(-3.9, -9.8), 1.65), (*uv(0, 0), 3.5), 27)]),
    dict(shot="customs-2-sea-front", site="customs", light=dict(hour=16.25, **_day), keys=[
        (0, (25.2, -9.8, 1.65), (15.0, 0, 4.3), 28), (4, (21.8, -9.6, 1.65), (12.0, 0, 4.7), 28), (8, (18.2, -9.2, 1.65), (7.6, 1.2, 5.1), 28)]),
    dict(shot="customs-3-entrance", site="customs", light=dict(hour=16.0, **_day), keys=[
        (0, (*uv(0.6, -7.6), 1.65), (*uv(0.1, 0), 2.7), 30), (4, (*uv(0.4, -4.6), 1.65), (*uv(0.0, 1.5), 2.0), 30), (8, (*uv(0.2, -2.1), 1.65), (*uv(-0.2, 2.4), 1.45), 30)]),
    dict(shot="customs-4-arms", site="customs", light=dict(hour=15.5, **_day), keys=[
        (0, (-6.4, 15.0, 1.65), (0, 9.4, 3.9), 45), (3.5, (-6.2, 13.0, 1.65), (0, 10.4, 4.6), 52), (8, (-5.9, 11.4, 1.65), (0, 10.65, 5.3), 62)]),
    dict(shot="customs-5-hall", site="customs", light=dict(hour=15.75, exposure=4.4, **_day), keys=[
        (0, (*uv(-1.75, 2.95), 1.68), (*uv(0.9, 8.2), 1.8), 20), (4, (*uv(-0.60, 3.95), 1.68), (*uv(0.1, 8.2), 2.3), 20), (8, (*uv(0.60, 5.0), 1.68), (*uv(-1.0, 8.3), 2.9), 20)]),
]


def palette():
    return dict(
        wall=M.plaster("Customs white", "efeadf"),
        inside=M.plaster("Customs interior", "efe9dc", grain=0.5, dust=0),
        dado=M.paint("Customs dado", "7f9486", 0.42),
        trim=M.plaster("Customs string courses", "eae2d1", rough=0.8, dust=0),
        brick=M.stone("Customs brick", "98594a", "653a33", rough=0.85, scale=1.6),
        joint=M.ground("Brick mortar", "c3b59c", "a99a82", height=0.002),
        kerb=M.stone("Customs dressed stone", "d0c6b0", "b3a68c", rough=0.7),
        joinery=M.paint("Customs joinery", "44574c", 0.36),
        door=M.paint("Customs doors", "384a40", 0.32),
        iron=M.paint("Customs iron", "1d2022", 0.45, 0.4),
        zinc=M.paint("Painted zinc", "4b4a46", 0.5, 0.2),
        glass=M.glass(),
        coppo=M.stone("Canopy tiles", "b8775a", "8a5541", rough=0.85, scale=1.4),
        timber=M.boards("Canopy timber", hexa="6d4a30", rough=0.55),
        roof=M.surface("Customs roof screed", "sandy_gravel", "918877", 0.6, 0.5, 0.004),
        terrace=M.tiles("Customs terrace tile", "b56a4a", "ab6144", 0.20, 0.6, "8b7763", turn=pi / 4),
        hall=M.tiles("Customs hall tile", "d9ccb0", "7c4a3b", 0.20, 0.25, turn=pi / 4),
        step=M.terrazzo("Customs stair terrazzo", "cfc5b2", ["8d8475", "ece7dc", "ad6643", "5b5a55"]),
        boards=M.boards("Deal floor", hexa="95693f", rough=0.5),
        pave=M.surface("Customs pavement", "marble_01", "cbbfa6", 0.7, 0.5, 0.004),
        oak=M.boards("Customs oak", hexa="7f5836", rough=0.42),
        deal=M.timber("Packing deal", "ab9470", 0.85),
        cask=M.boards("Cask staves", hexa="7a6248", rough=0.75),
        cloth=M.plaster("Curtain cotton", "e9e2d0", 0.95, 0.3, 0),
        milk=M.paint("Opal glass", "f4f0e4", 0.2),
        brass=M.paint("Customs brass", "a88746", 0.3, 0.9),
        rope=M.stone("Manila rope", "b99f70", "8f7850", rough=0.95, scale=4),
        boat=M.paint("Boat white", "e4e0d4", 0.35),
        glaze=M.paint("Maiolica ground", "ece5cf", 0.1),
        red=M.paint("Maiolica red", "8e2f24", 0.1),
        blue=M.paint("Maiolica blue", "27446f", 0.1),
        gold=M.paint("Maiolica yellow", "c8922f", 0.1),
        ink=M.paint("Maiolica black", "2a2522", 0.12),
        paper=M.plaster("Paper", "ddd3b8", 0.95, 0.2, 0),
        ledger=M.paint("Ledger cloth", "4b3a2c", 0.7),
    )


# Parts shared with the barracks --------------------------------------------

def flat(b, path, shape, d0, d1, mat):
    b.panel(path, shape, d0, d1, mat, mat, mat, mat)


def leaf(b, g, path, s0, s1, z0, z1, d, rows=3, cols=2, stile=0.055, thick=0.044, mat="joinery", bar=0.022, kick=0.0, foot=0.09):
    """One glazed leaf with stiles, rails, thin bars and putty-line glass. kick gives a panelled foot."""
    outer = box(s0, z0, s1, z1)
    light = box(s0 + stile, z0 + (kick or foot), s1 - stile, z1 - stile)
    x0, y0, x1, y1 = light.bounds
    bars = [box(x0 - 1, y0 + (y1 - y0) * i / rows - bar / 2, x1 + 1, y0 + (y1 - y0) * i / rows + bar / 2) for i in range(1, rows)]
    bars += [box(x0 + (x1 - x0) * i / cols - bar / 2, y0 - 1, x0 + (x1 - x0) * i / cols + bar / 2, y1 + 1) for i in range(1, cols)]
    cut = [light]
    if kick:
        panel = box(s0 + stile, z0 + 0.10, s1 - stile, z0 + kick - 0.07)
        cut.append(panel)
        flat(b, path, panel, d + thick / 2 - 0.012, d - thick / 2 + 0.012, mat)
        flat(b, path, panel.buffer(-0.035, join_style=2), d + thick / 2 - 0.004, d - thick / 2 + 0.004, mat)
    flat(b, path, outer.difference(unary_union(cut)), d + thick / 2, d - thick / 2, mat)
    if bars:
        flat(b, path, light.intersection(unary_union(bars)), d + thick / 2 - 0.006, d - thick / 2 + 0.006, mat)
    flat(g, path, light, d + 0.0015, d - 0.0015, "glass")


def swung(path, hinge, reach, angle, d):
    """A short path for a leaf hinged at s = hinge and opened inwards by an angle in degrees."""
    p, n = path.frame(hinge)
    q, _ = path.frame(hinge + 0.01)
    t = ((q[0] - p[0]) / 0.01, (q[1] - p[1]) / 0.01)
    k, w = (1 if reach > 0 else -1), radians(angle)
    a = (p[0] + n[0] * d, p[1] + n[1] * d)
    e = tuple(a[i] + abs(reach) * (cos(w) * k * t[i] - sin(w) * n[i]) for i in (0, 1))
    return Path.poly([a, e])


def window(b, g, path, s, z, w, h, d=-0.17, rows=3, cols=2, opened=(0, 0), mat="joinery", frame=0.055, kick=0.0, outside=None):
    """A two-leaf casement. opened holds the angle of each leaf."""
    whole = outside or rect(s, z, w, h)
    light = rect(s, z + frame, w - 2 * frame, h - 2 * frame)
    flat(b, path, whole.difference(light), d + 0.035, d - 0.035, mat)
    flat(b, path, light.difference(light.buffer(-0.010, join_style=2)), d + 0.034, d + 0.0255, mat)       # the stop the leaves close against
    x0, y0, x1, y1 = light.bounds
    half = (x1 - x0) / 2 - 0.0015
    for side, a in zip((-1, 1), opened):
        lo, hi = (x0 + 0.003, x0 + half) if side < 0 else (x1 - half, x1 - 0.003)
        if a:
            p = swung(path, x0 if side < 0 else x1, half * -side, a, d)
            leaf(b, g, p, 0.003, p.length, y0 + 0.004, y1 - 0.004, 0.0, rows, cols, mat=mat, kick=kick)
        else:
            leaf(b, g, path, lo, hi, y0 + 0.004, y1 - 0.004, d, rows, cols, mat=mat, kick=kick)
    if not any(opened):
        flat(b, path, box(s - 0.022, y0 + 0.004, s + 0.022, y1 - 0.004), d + 0.034, d + 0.018, mat)
    for x in (x0 + 0.006, x1 - 0.006):
        for y in (y0 + 0.18, y1 - 0.18):
            b.tube([path.map(x, y - 0.045, d + 0.03), path.map(x, y + 0.045, d + 0.03)], 0.007, mat, 8)


def curtain(b, path, s0, s1, z0, z1, d, mat="cloth", folds=7, seed=1, gather=1.0):
    """Cotton hanging in uneven folds from a rod."""
    rnd = random.Random(seed)
    phase = [rnd.uniform(0, 6.28) for _ in range(3)]
    n, m = folds * 10, 10
    grid = []
    for j in range(m + 1):
        v = j / m
        row = []
        for i in range(n + 1):
            u = i / n
            s = s0 + (s1 - s0) * (u if gather == 1.0 else 0.5 + (u - 0.5) * (1 - (1 - gather) * sin(pi * min(v * 1.4, 1)) * 0.5))
            wave = sin(2 * pi * folds * u + phase[0] + 0.5 * v) + 0.35 * sin(2 * pi * folds * 1.7 * u + phase[1]) + 0.3 * sin(2 * pi * u + phase[2])
            row.append(path.map(s, z1 + (z0 - z1) * v + 0.004 * sin(7 * u + phase[0]), d + 0.020 * wave * (0.5 + 0.5 * v)))
        grid.append(row)
    for j in range(m):
        for i in range(n):
            b.face([grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]], mat)
    b.tube([path.map(s0 - 0.05, z1 + 0.01, d), path.map(s1 + 0.05, z1 + 0.01, d)], 0.008, "brass", 8)


def door_leaf(b, path, s0, s1, z0, z1, d, panels, mat="door", thick=0.05):
    """A framed leaf. Panels are (centre, height, width, height) as fractions of the leaf."""
    w, h = s1 - s0, z1 - z0
    cut = [rect(s0 + w * a, z0 + h * (c - k / 2), w * e, h * k) for a, c, e, k in panels]
    flat(b, path, box(s0, z0, s1, z1).difference(unary_union(cut)), d + thick / 2, d - thick / 2, mat)
    for q in cut:
        flat(b, path, q, d + thick / 2 - 0.020, d - thick / 2 + 0.020, mat)
        flat(b, path, q.buffer(-0.018, join_style=2).difference(q.buffer(-0.032, join_style=2)), d + thick / 2 - 0.008, d + thick / 2 - 0.021, mat)
        if min(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1]) > 0.16:
            flat(b, path, q.buffer(-0.055, join_style=2), d + thick / 2 - 0.006, d - thick / 2 + 0.006, mat)


def handle(b, path, s, z, d, way=1, mat="brass"):
    flat(b, path, rect(s, z - 0.11, 0.04, 0.22), d + 0.004, d, mat)
    b.tube([path.map(s, z, d), path.map(s, z, d + 0.05), path.map(s + 0.02 * way, z, d + 0.06), path.map(s + 0.12 * way, z - 0.004, d + 0.055)], 0.009, mat, 10)


def globe(b, x, y, z, drop, r=0.15):
    """An opal globe on a brass rod under a ceiling at height z."""
    c = z - drop
    b.turned(x, y, [(0, z), (0.06, z), (0.055, z - 0.02), (0.012, z - 0.05), (0, z - 0.05)][::-1], "brass", 20)
    b.tube([(x, y, z - 0.04), (x, y, c + r)], 0.007, "brass", 8)
    b.turned(x, y, [(0, c - r)] + [(r * sin(pi * k / 14), c - r * cos(pi * k / 14)) for k in range(1, 14)] + [(0.045, c + r), (0.05, c + r + 0.03), (0, c + r + 0.03)], "milk", 32)


def bed(b, x, y, z, turn, seed=0, blanket="blanket"):
    """An iron barrack bed, head at the origin, 0.80 by 1.95 m. A type of the period, inferred."""
    c, s = cos(radians(turn)), sin(radians(turn))
    rnd = random.Random(seed)
    at = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h)
    w, n = 0.40, 1.95
    for v, high in ((0.03, 1.02), (n, 0.74)):
        b.tube([at(-w, v, 0), at(-w, v, high - 0.08), at(-w + 0.03, v, high - 0.02), at(-w + 0.09, v, high),
                at(w - 0.09, v, high), at(w - 0.03, v, high - 0.02), at(w, v, high - 0.08), at(w, v, 0)], 0.016, "iron", 10)
        for k in range(1, 6):
            u = -w + 2 * w * k / 6
            b.tube([at(u, v, 0.34), at(u, v, high)], 0.007, "iron", 6)
        b.tube([at(-w, v, 0.34), at(w, v, 0.34)], 0.012, "iron", 8)
    for u in (-w, w):
        b.tube([at(u, 0.03, 0.34), at(u, n, 0.34)], 0.014, "iron", 8)
    def slab(u0, v0, u1, v1, h0, h1, mat, puff=0.02):
        nu, nv = 10, 22
        top = [[at(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv,
                   h1 - puff * (max(abs(2 * i / nu - 1) ** 6, abs(2 * j / nv - 1) ** 10)) + rnd.uniform(-0.002, 0.002)) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                b.face([top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]], mat)
        rim = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
        for p, q in zip(rim, rim[1:] + rim[:1]):
            lo = lambda e: at(u0 + (u1 - u0) * e[0] / nu, v0 + (v1 - v0) * e[1] / nv, h0)
            b.face([lo(p), lo(q), top[q[0]][q[1]], top[p[0]][p[1]]], mat)
    slab(-w + 0.02, 0.06, w - 0.02, n - 0.05, 0.35, 0.50, "linen")
    slab(-w + 0.005, 0.62, w - 0.005, n - 0.035, 0.30, 0.518, blanket)
    slab(-w + 0.01, 0.47, w - 0.01, 0.66, 0.42, 0.526, "linen")
    slab(-0.29, 0.10, 0.29, 0.43, 0.50, 0.60, "linen", 0.05)
    slab(-w + 0.03, n - 0.42, w - 0.03, n - 0.10, 0.518, 0.555, blanket)


def poche(b, inner, rooms, doors, z0, z1, head, mat="inside"):
    """Fill everything between the rooms with solid wall, leaving the doorways."""
    solid = inner.difference(unary_union([r.buffer(0.0005, join_style=2) for r in rooms]))
    b.slab(solid.difference(unary_union(doors)) if doors else solid, z0, z1, mat)
    for d in doors:
        b.slab(d.intersection(solid), head, z1, mat)


def brickwork(b, path, shape, mat="brick", long=0.243, high=0.058, joint=0.010, d=0.012, seed=3):
    """Stretcher courses laid one brick at a time, with a small arris on each."""
    rnd = random.Random(seed)
    flat(b, path, shape, 0.005, -0.02, "joint")
    x0, z0, x1, z1 = shape.bounds
    n = round((z1 - z0) / (high + joint))
    rise = (z1 - z0) / n
    for k in range(n):
        lo = z0 + k * rise + joint / 2
        row = shape.intersection(box(x0, lo + rise * 0.3, x1, lo + rise * 0.31))
        for run in pieces(row):
            a, e = run.bounds[0], run.bounds[2]
            s = a - (long + joint) * (0.5 if k % 2 else 0) - rnd.uniform(0, 0.006)
            while s < e:
                p, q = max(s, a) + joint / 2, min(s + long + joint, e) - joint / 2
                s += long + joint
                if q - p < 0.03:
                    continue
                cuts = [p] + [c for c in path.at if p + 0.002 < c < q - 0.002] + [q]
                for p, q in zip(cuts, cuts[1:]):
                    f, m = d + rnd.uniform(-0.0025, 0.0025), 0.0035
                    y0, y1 = lo + rnd.uniform(-0.001, 0.001), lo + rise - joint
                    v = [path.map(*c) for c in ((p, y0, -0.01), (q, y0, -0.01), (q, y1, -0.01), (p, y1, -0.01),
                                                (p, y0, f - m), (q, y0, f - m), (q, y1, f - m), (p, y1, f - m),
                                                (p + m, y0 + m, f), (q - m, y0 + m, f), (q - m, y1 - m, f), (p + m, y1 - m, f))]
                    for i in range(4):
                        j = (i + 1) % 4
                        b.face([v[i], v[j], v[4 + j], v[4 + i]], mat)
                        b.face([v[4 + i], v[4 + j], v[8 + j], v[8 + i]], mat)
                    b.face(v[8:], mat)


def lettering(b, path, text, s, z, r, d, size, mat, middle=-90, step=1.0, font=None):
    """Raise letters round an arc of radius r about (s, z), reading along its lower side."""
    c = bpy.data.curves.new("letter", "FONT")
    c.size, c.resolution_u = size, 3
    if font:
        c.font = font
    o = bpy.data.objects.new("letter", c)
    bpy.context.scene.collection.objects.link(o)
    parts, total = [], 0.0
    for ch in text:
        if ch == " ":
            total += size * 0.32
            continue
        c.body = ch
        bpy.context.view_layer.update()
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        xs = [v.co.x for v in me.vertices]
        lo, hi = min(xs), max(xs)
        parts.append((total - lo, [[(me.vertices[i].co.x, me.vertices[i].co.y) for i in p.vertices] for p in me.polygons], hi - lo, total))
        total += (hi - lo) + size * 0.12 * step
        o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    for shift, polys, wide, start in parts:
        a = radians(middle) + (start + wide / 2 - total / 2) / r
        for poly in polys:
            pts = []
            for x, y in poly:
                x = x + shift - start - wide / 2
                e = r - y
                pts.append(path.map(s + e * cos(a) - x * sin(a), z + e * sin(a) + x * cos(a), d))
            b.face(pts, mat)
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(c)


# The customs house ----------------------------------------------------------

def arms(b, path, s, z):
    """The maiolica panel, 3 by 4 tiles, as photographed. The two fasces are left out."""
    rnd = random.Random(4)
    w, h = 0.60, 0.80
    flat(b, path, rect(s, z - h / 2 - 0.05, w + 0.10, h + 0.10).difference(rect(s, z - h / 2, w, h)), 0.055, 0, "trim")
    for i in range(3):
        for j in range(4):
            flat(b, path, box(s - w / 2 + 0.2 * i + 0.0012, z - h / 2 + 0.2 * j + 0.0012, s - w / 2 + 0.2 * (i + 1) - 0.0012, z - h / 2 + 0.2 * (j + 1) - 0.0012),
                 0.022 + rnd.uniform(-0.0008, 0.0008), 0.0, "glaze")
    U = 0.30
    at = lambda q: affinity.translate(affinity.scale(q, U, U, origin=(0, 0)), s, z)
    put = lambda q, mat, lift=0.0: flat(b, path, at(q), 0.0245 + lift, 0.018, mat)
    edge = box(-0.93, -1.26, 0.93, 1.26)
    put(edge.difference(edge.buffer(-0.018, join_style=2)), "ink")
    side = [(0.36 * cos(t), 0.02 - 0.36 * sin(t) * 0.98) for t in (pi * k / 24 for k in range(25))]
    shield = Polygon([(0.36, 0.50), (0.36, 0.02)] + side[1:-1] + [(-0.36, 0.02), (-0.36, 0.50)]).union(Polygon([(-0.10, -0.28), (0.10, -0.28), (0, -0.42)]))
    put(shield.buffer(0.022, join_style=1), "ink")
    put(shield, "red", 0.0012)
    put(shield.intersection(box(-0.085, -2, 0.085, 2).union(box(-2, 0.085, 2, 0.255))), "glaze", 0.0024)
    crown = unary_union([box(-0.30, 0.60, 0.30, 0.70), Point(0, 0.70).buffer(0.30, 24).intersection(box(-1, 0.70, 1, 1.2))])
    gaps = unary_union([Point(k * 0.13, 0.78).buffer(0.052, 12) for k in (-1.25, 0, 1.25)] + [box(-0.27, 0.632, 0.27, 0.668)])
    put(crown.buffer(0.014), "ink")
    put(crown.difference(gaps), "gold", 0.0012)
    put(unary_union([Point(k * 0.12, 0.715).buffer(0.028, 10) for k in range(-2, 3)] + [Point(0, 1.03).buffer(0.045, 12), box(-0.012, 1.05, 0.012, 1.16), box(-0.045, 1.10, 0.045, 1.124)]), "gold", 0.0022)
    for k in range(23):
        t = pi * k / 22
        put(Point(0.52 * cos(t), 0.20 - 0.80 * sin(t) ** 0.8).buffer(0.034 if k % 2 else 0.024, 10), "gold" if k % 2 else "blue")
    put(Point(0, -0.68).buffer(0.065, 14).difference(Point(0, -0.68).buffer(0.035, 14)), "gold", 0.001)
    swag = [(0.86 * cos(t), -0.10 - 0.68 * sin(t)) for t in (radians(w) for w in range(8, 173, 4))]
    ribbon = LineString(swag).buffer(0.075, cap_style=2)
    put(ribbon.buffer(0.012), "ink", -0.0004)
    put(ribbon, "blue", 0.0008)
    for k in (-1, 1):
        tail = Polygon([(k * 0.86, -0.06), (k * 0.80, 0.16), (k * 0.66, 0.22), (k * 0.60, 0.12), (k * 0.72, 0.06), (k * 0.74, -0.10)])
        put(tail.buffer(0.012), "ink", -0.0004)
        put(tail, "blue", 0.0008)
    for t in (radians(w) for w in (38, 90, 142)):
        p, q = 0.86, 0.68
        n = hypot(q * cos(t), p * sin(t))
        R, x, y = n ** 3 / (p * q), p * cos(t), -0.10 - q * sin(t)
        nx, ny = -q * cos(t) / n, p * sin(t) / n
        lettering(b, path, "FERT", s + U * (x + (R + 0.0) * nx), z + U * (y + R * ny), U * (R + 0.03), 0.0268, 0.030, "glaze", middle=degrees(atan2(-ny, -nx)), step=1.6)
    lettering(b, path, "REGIA DOGANA", s, z + 0.16 * U, 1.24 * U, 0.0262, 0.052, "ink")


def canopy(roof, wood, walls):
    """The hipped tile roof over the terrace, tile by tile, on rafters and boards."""
    low, high, eave = 6.86, 8.06, 5.62
    f, v0 = 3.28, -2.08
    ridge = 1.45
    corner = {k: (k * f, v0, low) for k in (-1, 1)}
    outer = {k: (k * eave, -0.02, low) for k in (-1, 1)}
    top = {k: (k * ridge, 0.02, high) for k in (-1, 1)}
    planes = [[corner[-1], corner[1], top[1], top[-1]], [corner[1], outer[1], top[1]], [outer[-1], corner[-1], top[-1]]]
    from mathutils import Vector
    V = lambda p: Vector((*uv(p[0], p[1]), p[2]))
    rnd = random.Random(11)
    clear = OUT.buffer(0.02)
    for pts in planes:
        q = [V(p) for p in pts]
        e = (q[1] - q[0]).normalized()
        n = e.cross(q[2] - q[0]).normalized()
        if n.z < 0:
            n = -n
        up = n.cross(e)
        flatten = lambda p: ((p - q[0]).dot(e), (p - q[0]).dot(up))
        face = Polygon([flatten(p) for p in q])
        put = lambda a, c, h: q[0] + e * a + up * c + n * h
        # Boards and rafters.
        for a, c, mat in ((-0.004, -0.028, "timber"),):
            for tri in triangles(face):
                wood.face([put(x, y, a) for x, y in tri], mat)
                wood.face([put(x, y, c) for x, y in reversed(tri)], mat)
            ringed = [flatten(p) for p in q]
            for g, h in zip(ringed, ringed[1:] + ringed[:1]):
                wood.face([put(*g, c), put(*h, c), put(*h, a), put(*g, a)], mat)
        x = 0.24
        while x < q[1].__sub__(q[0]).length:
            line = LineString([(x, 0.02), (x, 9)]).intersection(face)
            if not line.is_empty and line.length > 0.15:
                y1 = max(c[1] for c in line.coords)
                v = [put(x + i, y, h) for y in (0.02, y1) for i, h in ((-0.035, -0.028), (0.035, -0.028), (0.035, -0.12), (-0.035, -0.12))]
                for i in range(4):
                    j = (i + 1) % 4
                    wood.face([v[i], v[j], v[4 + j], v[4 + i]], "timber")
                wood.face(v[:4][::-1], "timber")
            x += 0.44
        # Channel and cover tiles in lapped courses.
        wide, course = 0.205, 0.33
        cols = int(face.bounds[2] / wide) + 1
        for i in range(-1, cols + 1):
            for j in range(-1, int(face.bounds[3] / course) + 1):
                for cover in (0, 1):
                    x, y = (i + 0.5 * cover) * wide, j * course - 0.05
                    if not face.buffer(0.045).contains(Point(x, max(y + course * 0.55, 0.01))):
                        continue
                    jx, jy, tilt = rnd.uniform(-0.004, 0.004), rnd.uniform(-0.010, 0.010), rnd.uniform(-0.006, 0.006)
                    r0, r1, span = (0.080, 0.066, 0.42) if cover else (0.070, 0.082, 0.42)
                    lift = 0.040 if cover else 0.074
                    rings = []
                    for t, r, h in ((0.0, r0, lift + 0.016), (span, r1, lift - 0.006)):
                        for rr in (r, r - 0.013):
                            arc = [(rr * cos(pi * k / 8), rr * sin(pi * k / 8) * (1 if cover else -0.85)) for k in range(9)]
                            rings.append([put(x + jx + u + tilt * t, y + jy + t, h + w) for u, w in arc])
                    o0, i0, o1, i1 = rings
                    for k in range(8):
                        roof.face([o0[k], o1[k], o1[k + 1], o0[k + 1]], "coppo")
                        roof.face([i0[k], i0[k + 1], i1[k + 1], i1[k]], "coppo")
                        roof.face([o0[k], o0[k + 1], i0[k + 1], i0[k]], "coppo")
    # Hip and ridge tiles, bedded in mortar.
    for a, c in ((corner[-1], top[-1]), (corner[1], top[1]), (top[-1], top[1])):
        p, q = V(a), V(c)
        t = (q - p).normalized()
        side = t.cross(Vector((0, 0, 1))).normalized()
        n = side.cross(t)
        length, s = (q - p).length, -0.06
        while s < length - 0.12:
            for rr0, rr1, mat in ((0.098, 0.082, "coppo"), (0.078, 0.070, "joint")):
                one = [p + t * s + side * rr0 * cos(pi * k / 10) + n * (rr0 * sin(pi * k / 10) + 0.062) for k in range(11)]
                two = [p + t * (s + 0.40) + side * rr1 * cos(pi * k / 10) + n * (rr1 * sin(pi * k / 10) + 0.052) for k in range(11)]
                for k in range(10):
                    roof.face([one[k], two[k], two[k + 1], one[k + 1]], mat)
                if mat == "joint":
                    roof.face(one[::-1], mat)
            s += 0.33
    # Cement flashing against the wall.
    for k in (-1, 1):
        p, q = V(top[k]), V(outer[k])
        roof.tube([p + Vector((0, 0, 0.10)), q + Vector((0, 0, 0.10))], 0.035, "trim", 8)
    # The beam under the rafters, carried by the columns.
    beam = Path.poly([uv(-HALF + 0.05, 0.02), uv(-3.02, -FRONT), uv(3.02, -FRONT), uv(HALF - 0.05, 0.02)])
    walls.block(beam, 0, beam.length, 6.399, 6.70, 0.0, -0.26, "wall")
    walls.block(beam, 0, beam.length, 6.34, 6.40, 0.02, -0.28, "trim")


def boat(b, x, y, z, turn, long, beam, deep, seed=1):
    """A clinker ship's boat on chocks, lofted from seven strakes a side."""
    c, s = cos(radians(turn)), sin(radians(turn))
    at = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h)
    n, m = 22, 7
    half = lambda t: (1 - abs(2 * t - 0.96) ** 2.6) ** 0.72 if abs(2 * t - 0.96) < 1 else 0.0
    sheer = lambda t: deep * (1 + 0.32 * (2 * t - 1) ** 2)
    keel = lambda t: 0.10 * deep * abs(2 * t - 1) ** 3
    def ring(t, inset=0.0):
        w = max(beam / 2 * half(t) - inset, 0.012)
        pts = []
        for k in range(m + 1):
            f = k / m
            v = w * min(1, sin(f * pi / 2) ** 0.62)
            h = keel(t) + (sheer(t) - keel(t)) * (1 - cos(f * pi / 2)) ** 0.9
            pts.append((v, h))
        return pts
    ts = [0.005 + 0.985 * k / n for k in range(n + 1)]
    for inset, mat, way in ((0.0, "boat", 1), (0.018, "deal", -1)):
        R = [ring(t, inset) for t in ts]
        for i in range(n):
            for k in range(m):
                lap = 0.007 if way > 0 else 0
                for sign in (-1, 1):
                    q = [at(long * ts[i], sign * (R[i][k][0] + lap), R[i][k][1]), at(long * ts[i + 1], sign * (R[i + 1][k][0] + lap), R[i + 1][k][1]),
                         at(long * ts[i + 1], sign * R[i + 1][k + 1][0], R[i + 1][k + 1][1]), at(long * ts[i], sign * R[i][k + 1][0], R[i][k + 1][1])]
                    b.face(q if sign * way < 0 else q[::-1], mat)
                    if lap and k:
                        b.face([at(long * ts[i], sign * R[i][k][0], R[i][k][1]), at(long * ts[i + 1], sign * R[i + 1][k][0], R[i + 1][k][1]), q[1], q[0]], mat)
    for sign in (-1, 1):
        b.tube([at(long * t, sign * ring(t)[-1][0], sheer(t) + 0.01) for t in ts], 0.024, "oak", 8)
    b.tube([at(long * t, 0, keel(t) - 0.02) for t in ts], 0.03, "oak", 8)
    b.tube([at(0.01 * long, 0, 0), at(-0.01 * long, 0, deep * 0.7), at(-0.012 * long, 0, sheer(0) + 0.08)], 0.028, "oak", 8)
    for t in (0.25, 0.42, 0.59, 0.76):
        w = beam / 2 * half(t) - 0.03
        p = [(long * t - 0.11, -w), (long * t + 0.11, -w), (long * t + 0.11, w), (long * t - 0.11, w)]
        h = sheer(t) - 0.17
        for z0, flip in ((h, False), (h - 0.03, True)):
            q = [at(u, v, z0) for u, v in p]
            b.face(q[::-1] if flip else q, "deal")
        for i in range(4):
            j = (i + 1) % 4
            b.face([at(*p[i], h - 0.03), at(*p[j], h - 0.03), at(*p[j], h), at(*p[i], h)], "deal")
    for t in (0.24, 0.74):
        for v in (-0.35, 0.35):
            u = long * t
            q = [(u - 0.06, v - 0.16), (u + 0.06, v - 0.16), (u + 0.06, v + 0.16), (u - 0.06, v + 0.16)]
            b.slab(Polygon([at(*p, 0)[:2] for p in q]), 0.0, z + 0.10, "oak")


def crate(b, x, y, z, w, d, h, turn=0):
    """A deal packing case with battens."""
    c, s = cos(radians(turn)), sin(radians(turn))
    at = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    quad = lambda u0, v0, u1, v1: Polygon([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)])
    b.slab(quad(0.012, 0.012, w - 0.012, d - 0.012), z + 0.01, z + h - 0.012, "deal")
    n = max(2, round(h / 0.14))
    for k in range(n):
        lo, hi = z + h * k / n + 0.004, z + h * (k + 1) / n - 0.004
        b.slab(quad(0, 0, w, d).difference(quad(0.014, 0.014, w - 0.014, d - 0.014)), lo, hi, "deal")
    for u0, v0, u1, v1 in ((-0.018, -0.018, 0.07, 0.0), (w - 0.07, -0.018, w + 0.018, 0.0), (-0.018, d, 0.07, d + 0.018), (w - 0.07, d, w + 0.018, d + 0.018),
                           (-0.018, 0, 0, 0.07), (-0.018, d - 0.07, 0, d), (w, 0, w + 0.018, 0.07), (w, d - 0.07, w + 0.018, d)):
        b.slab(quad(u0, v0, u1, v1), z, z + h, "deal")
    m = max(2, round(w / 0.16))
    for k in range(m):
        b.slab(quad(w * k / m + 0.002, 0, w * (k + 1) / m - 0.002, d), z + h - 0.010, z + h + 0.008, "deal")


def barrel(b, x, y, z, r=0.27, h=0.78):
    bulge = lambda t: r * (0.84 + 0.16 * sin(pi * t))
    outline = [(0, z + 0.02), (bulge(0) - 0.02, z + 0.02), (bulge(0) - 0.02, z), (bulge(0), z)] + [(bulge(k / 12), z + h * k / 12) for k in range(1, 13)]
    outline += [(bulge(1) - 0.02, z + h), (bulge(1) - 0.02, z + h - 0.03), (0, z + h - 0.03)]
    b.turned(x, y, outline, "cask", 28)
    for t in (0.03, 0.18, 0.32, 0.68, 0.82, 0.97):
        q = bulge(t) + 0.003
        b.turned(x, y, [(q - 0.004, z + h * t - 0.018), (q, z + h * t - 0.018), (q, z + h * t + 0.018), (q - 0.004, z + h * t + 0.018)], "iron", 28)


def coil(b, x, y, z, r=0.26, turns=6, layers=3):
    pts = []
    for k in range(turns * layers * 20):
        a = 2 * pi * k / 20
        lay = k // (turns * 20)
        t = (k % (turns * 20)) / (turns * 20)
        rr = r - 0.15 * (t if lay % 2 == 0 else 1 - t)
        pts.append((x + rr * cos(a), y + rr * sin(a), z + 0.016 + 0.028 * lay))
    b.tube(pts, 0.014, "rope", 7)


def desk(b, x, y, z, turn=0, w=1.4, d=0.75):
    c, s = cos(radians(turn)), sin(radians(turn))
    at = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    quad = lambda u0, v0, u1, v1: Polygon([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)])
    b.slab(quad(-0.03, -0.03, w + 0.03, d + 0.03), z + 0.74, z + 0.775, "oak")
    for u in (0, w - 0.42):
        b.slab(quad(u, 0.02, u + 0.42, d - 0.02), z + 0.06, z + 0.74, "oak")
        for k in range(4):
            b.slab(quad(u + 0.02, 0.0, u + 0.40, 0.02), z + 0.10 + 0.16 * k, z + 0.24 + 0.16 * k, "oak")
            b.slab(quad(u + 0.17, -0.018, u + 0.25, 0.0), z + 0.165 + 0.16 * k, z + 0.18 + 0.16 * k, "brass")
    b.slab(quad(0.42, d - 0.06, w - 0.42, d - 0.04), z + 0.30, z + 0.74, "oak")
    b.slab(quad(w * 0.35, 0.12, w * 0.35 + 0.40, 0.42), z + 0.776, z + 0.80, "ledger")
    b.slab(quad(w * 0.35 + 0.01, 0.13, w * 0.35 + 0.19, 0.41), z + 0.80, z + 0.803, "paper")
    b.slab(quad(w * 0.35 + 0.21, 0.13, w * 0.35 + 0.39, 0.41), z + 0.80, z + 0.803, "paper")


def chair(b, x, y, z, turn=0):
    c, s = cos(radians(turn)), sin(radians(turn))
    at = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h)
    for u in (-0.19, 0.19):
        b.tube([at(u, 0.19, 0), at(u, 0.18, 0.45)], 0.016, "oak", 8)
        b.tube([at(u, -0.21, 0), at(u, -0.18, 0.45), at(u, -0.24, 0.88)], 0.016, "oak", 8)
        b.tube([at(u, 0.185, 0.18), at(u, -0.195, 0.18)], 0.010, "oak", 6)
    b.slab(Polygon([at(u, v, 0)[:2] for u, v in ((-0.21, -0.20), (0.21, -0.20), (0.22, 0.21), (-0.22, 0.21))]), z + 0.44, z + 0.465, "oak")
    for h in (0.60, 0.74, 0.86):
        v = -0.18 - 0.06 * (h - 0.45) / 0.43
        b.tube([at(-0.19, v, h), at(0, v - 0.02, h), at(0.19, v, h)], 0.014, "oak", 8)


def shelves(b, path, s0, s1, z, d0, seed=1, high=2.1, deep=0.30):
    """Open shelves of ledgers against a wall. d0 is the room face of the wall along the path."""
    rnd = random.Random(seed)
    lay = lambda a, c, lo, hi, near, far, mat: b.block(path, a, c, lo, hi, near, far, mat)
    lay(s0, s1, z, z + high, d0 - 0.001, d0 - 0.015, "oak")
    n = max(1, round((s1 - s0) / 0.9))
    for k in range(n + 1):
        s = s0 + (s1 - s0 - 0.03) * k / n
        lay(s, s + 0.03, z, z + high, d0 - 0.015, d0 - deep, "oak")
    for j in range(6):
        h = z + 0.06 + (high - 0.09) * j / 5
        lay(s0 + 0.001, s1 - 0.001, h, h + 0.025, d0 - 0.016, d0 - deep + 0.004, "oak")
        if j < 5:
            s = s0 + 0.05
            while s < s1 - 0.10:
                w, t = rnd.uniform(0.03, 0.07), rnd.uniform(0.26, 0.34)
                if rnd.random() < 0.86 and all(abs(s + w / 2 - (s0 + (s1 - s0 - 0.03) * k / n) - 0.015) > w / 2 + 0.02 for k in range(n + 1)):
                    lay(s, s + w - 0.003, h + 0.026, h + 0.026 + t, d0 - 0.03, d0 - rnd.uniform(0.22, 0.27), rnd.choice(["ledger", "ledger", "paper", "red", "oak"]))
                s += w


def build(key="customs"):
    group = bpy.data.collections.new("Dogana")
    bpy.context.scene.collection.children.link(group)
    mats = palette()
    walls = Body("Customs walls", group, 0.008)
    trims = Body("Customs strings and copings", group, 0.005)
    bricks = Body("Customs brick fields", group)
    wood = Body("Customs joinery", group, 0.002)
    panes = Body("Customs glazing", group)
    iron = Body("Customs ironwork", group)
    floors = Body("Customs floors and roofs", group, 0.004)
    inner = Body("Customs interior", group, 0.004)
    parts = Body("Customs partitions", group)
    tiles = Body("Customs canopy", group)
    beams = Body("Customs canopy timber", group, 0.003)
    plaque = Body("Customs maiolica arms", group)
    goods = Body("Customs yard and dock", group, 0.003)

    around = Path.poly([(0, DEEP), (0, CUT), (CUT, 0), (WIDE, 0), (WIDE, DEEP)], closed=True)
    E0, N0 = END, END + DEEP                                   # where the rear and north walls begin
    W, H = 1.12, 1.62

    # Openings: avenue, corner and sea front from the sheet.
    west, sea = (2.14, 4.55, 7.94), (22.27, 25.03, 27.86)
    windows = [(s, LOW[0] + 0.02, W, H, 0) for s in west + (sea[0], sea[2])]
    windows += [(s, UP[0] - 0.01, W, H, 1) for s in west + sea]
    small = [(MID + k * 4.11, z, 0.86, H, i) for k in (-1, 1) for i, z in enumerate((LOW[0] + 0.02, UP[0] - 0.01))]
    doors = [(6.22, 0.95), (25.06, 0.95)]
    hatch = (23.94, 2.42, 0.56, 0.67)
    dock = (32.30, 2.90, 1.20, 4.32)
    entry = rect(MID, GF - 0.01, 3.10, 2.83)
    french = rect(MID, FF - 0.01, 4.00, 2.42)
    # Small high lights at the rear (three, from the aerial) and on the north side (inferred).
    rear = [(E0 + x, 5.10, 0.85, 0.80) for x in (3.05, 8.15, 13.65)]
    north = [(N0 + x, 5.10, 0.85, 0.80) for x in (3.0, 7.4, 11.8, 16.2, 20.2)] + [(N0 + x, 2.30, 0.85, 0.55) for x in (3.0, 7.4, 11.8, 16.2)]
    holes = [rect(s, z, w, h) for s, z, w, h, _ in windows + small] + [rect(s, GF - 0.01, w, LOW[1] - GF + 0.01) for s, w in doors]
    holes += [rect(*hatch), rect(dock[0], dock[2], dock[1], dock[3] - dock[2]), entry, french] + [rect(*q) for q in rear + north]
    line = [(0, HIGH - 0.14), (MID - BLOCK, HIGH - 0.14), (MID - BLOCK, 8.66), (MID + BLOCK, 8.66), (MID + BLOCK, HIGH - 0.14), (around.length, HIGH - 0.14)]
    walls.wall(around, T, 0.0, line, holes, back="inside", cap="wall")

    # Brick between the openings, held in a plain rendered margin at each opening.
    margin = lambda q, m=0.09: q.buffer(m, join_style=2)
    ground = [box(0.12, LOW[0], A - 0.10, LOW[1]), box(B + 0.10, LOW[0], 29.5, LOW[1])]
    above = [box(0.12, UP[0], around.length - 0.12, UP[1])]
    cut = unary_union([margin(q) for q in holes])
    for i, band in enumerate(ground + above):
        for j, q in enumerate(pieces(band.difference(cut))):
            brickwork(bricks, around, q, seed=10 * i + j)
    panel = box(E0 + 5.9, 1.95, E0 + 10.9, 2.75)
    brickwork(bricks, around, panel, seed=77)
    for s, z, w, h, _ in windows + small:
        q = rect(s, z, w, h)
        flat(trims, around, margin(q).difference(q.buffer(-0.004, join_style=2)).intersection(box(0, z - 0.001, 99, z + h - 0.02)), 0.018, -0.02, "wall")
    for q in rear + north:
        flat(trims, around, margin(rect(*q), 0.08).difference(rect(*q).buffer(-0.004, join_style=2)), 0.018, -0.02, "wall")

    # The four string courses and the coping. A runs along every parapet on the sheet.
    def string(path, s0, s1, z, high=0.12, out=0.07):
        trims.profile(path, [(-0.02, z), (out - 0.025, z), (out - 0.02, z + 0.02), (out, z + 0.035), (out, z + high - 0.02), (-0.02, z + high)], "trim", s0, s1)

    gaps = lambda s0, s1, blocks: [(a, c) for a, c in zip([s0] + [q for _, q in blocks], [p for p, _ in blocks] + [s1]) if c - a > 0.02]
    for z, blocks in ((LOW[0] - 0.12, [(d - w / 2 - 0.12, d + w / 2 + 0.12) for d, w in doors] + [(MID - 1.556, MID + 1.556)]), (LOW[1], [])):
        for a, c in gaps(0, 29.6, sorted(blocks)):
            string(around, a, c, z)
    string(around, 0, MID - 2.0, UP[0] - 0.12)
    string(around, MID + 2.0, around.length, UP[0] - 0.12)
    string(around, 0, around.length, UP[1])
    def crown(path, s0, s1, z, t, back=0.05):
        trims.profile(path, [(-t - back, z), (0.045, z), (0.05, z + 0.05), (0.085, z + 0.08), (0.085, z + 0.14), (-t - back, z + 0.14)], "trim", s0, s1)

    crown(around, 0, MID - BLOCK - 0.001, HIGH - 0.14, 0.30)
    crown(around, MID + BLOCK + 0.001, around.length, HIGH - 0.14, 0.30)

    # Roof, parapet back and the walled enclosure behind the corner.
    walls.slab(OUT.buffer(-0.30, join_style=2).difference(OUT.buffer(-T - 0.002, join_style=2)), ROOF - 0.2, ROOF - 0.19, "wall")
    enclosure = uvbox(-BLOCK, 0, BLOCK, 5.30)
    floors.slab(IN.buffer(0.001), TOP, ROOF, "roof", under="inside")
    ring = Path.poly([uv(BLOCK, T), uv(BLOCK, 5.30), uv(-BLOCK, 5.30), uv(-BLOCK, T)])
    walls.wall(ring, 0.25, ROOF, 8.66)
    lid = Path.poly([uv(-BLOCK, 0), uv(BLOCK, 0), uv(BLOCK, 5.30), uv(-BLOCK, 5.30)], closed=True)
    crown(lid, 0, lid.length, 8.66, 0.27)
    # Low upstands seen across the roof in the aerial.
    walls.slab(box(16.7, 0.31, 16.95, 5.6), ROOF, ROOF + 0.32, "wall")
    walls.slab(box(4.4, 9.4, 4.65, DEEP - 0.31), ROOF, ROOF + 0.32, "wall")
    walls.slab(uvbox(-2.6, 2.6, -0.9, 4.7), ROOF, ROOF + 0.78, "wall")
    trims.slab(uvbox(-2.68, 2.52, -0.82, 4.78), ROOF + 0.78, ROOF + 0.86, "trim")
    iron.turned(*uv(1.5, 3.6), [(0, ROOF), (0.62, ROOF), (0.62, ROOF + 0.9), (0.60, ROOF + 0.92), (0, ROOF + 0.94)], "zinc", 36)

    # Flagstaff on its turned foot. dress.py hangs the flag.
    x, y = uv(0, 0.20)
    trims.turned(x, y, [(0, 8.79), (0.26, 8.79), (0.26, 8.95), (0.17, 9.02), (0.13, 9.30), (0.16, 9.36), (0.16, 9.42), (0.09, 9.52), (0.075, 9.95), (0.10, 10.0), (0.10, 10.05), (0, 10.06)], "trim", 28)
    wood.turned(x, y, [(0.05, 10.0), (0.045, 11.5), (0.032, 13.0), (0, 13.0)], "boat", 16)
    iron.turned(x, y, [(0, 13.0)] + [(0.06 * sin(pi * k / 10), 13.05 - 0.06 * cos(pi * k / 10)) for k in range(1, 10)] + [(0, 13.11)], "brass", 18)
    iron.tube([(x + 0.06, y - 0.03, 10.2), (x + 0.045, y - 0.02, 12.95)], 0.004, "rope", 5)

    # Terrace over the entrance: slab, solid parapet carrying the string courses, two piers and two columns.
    prow = [uv(-HALF, 0), uv(-3.02, -FRONT), uv(3.02, -FRONT), uv(HALF, 0)]
    edge = Path.poly(prow)
    deck = Polygon(prow)
    walls.wall(edge, 0.16, LOW[1] + 0.12, UP[0] - 0.12, ends=(0.0, 0.0))
    walls.block(edge, 0, edge.length, LOW[1] - 0.02, LOW[1] + 0.12, 0.0, -0.24, "wall")
    string(edge, 0.0, edge.length, LOW[1])
    trims.profile(edge, [(-0.20, UP[0] - 0.122), (0.045, UP[0] - 0.122), (0.05, UP[0] - 0.10), (0.072, UP[0] - 0.085), (0.072, UP[0] + 0.002), (-0.20, UP[0] + 0.012)], "trim")
    floors.slab(deck.buffer(-0.15, join_style=2).difference(OUT.buffer(0.001)), 3.42, 3.72, "terrace", under="wall")
    for k in (-1, 1):
        pier = uvbox(k * 3.02 - 0.52, -FRONT + 0.02, k * 3.02 + 0.52, -FRONT + 0.66)
        walls.slab(pier, 0.14, LOW[1] - 0.02, "wall")
        trims.slab(pier.buffer(0.045, join_style=2), 0.125, 0.52, "kerb")
        c = uv(k * 2.92, -FRONT + 0.21)
        z = UP[0]
        trims.turned(*c, [(0, z), (0.27, z), (0.27, z + 0.07), (0.235, z + 0.11), (0.205, z + 0.14), (0.212, z + 0.6), (0.195, z + 1.48), (0.215, z + 1.50), (0.215, z + 1.54),
                          (0.20, z + 1.56), (0.25, z + 1.64), (0.25, z + 1.66), (0, z + 1.66)], "wall", 40)
        trims.slab(Point(c).buffer(0.42, 1).envelope.intersection(uvbox(k * 2.92 - 0.26, -FRONT - 0.05, k * 2.92 + 0.26, -FRONT + 0.47)), z + 1.66, 6.341, "wall")
    canopy(tiles, beams, walls)
    podium = Polygon([uv(-HALF, 0.02), uv(-3.75, -FRONT - 0.15), uv(3.75, -FRONT - 0.15), uv(HALF, 0.02)])
    floors.slab(podium, -0.02, GF - 0.02, "kerb")
    globe(inner, *uv(0, -0.62), 3.42, 0.52, 0.16)

    # Windows. Some sashes stand open.
    rnd = random.Random(23)
    tilt = {(1, 1): (0, 62), (4, 0): (74, 58), (6, 0): (0, 80), (8, 1): (0, 0), (7, 1): (55, 0), (10, 1): (0, 66)}
    for i, (s, z, w, h, level) in enumerate(windows + small):
        window(wood, panes, around, s, z, w, h, opened=tilt.get((i, level), (0, 0)) if w > 1 else (0, 0), cols=2 if w > 1 else 1)
        ledge(trims, around, s - w / 2 - 0.02, s + w / 2 + 0.02, z - 0.03, 0.095, 0.05, "trim", into=0.13)
        floor = GF if level == 0 else FF
        wood.block(around, s - w / 2 - 0.06, s + w / 2 + 0.06, z - 0.035, z + 0.007, -T + 0.12, -T - 0.05, "joinery")
        if level or i % 2:
            wide = rnd.uniform(0.30, 0.44) * w
            curtain(inner, around, s - w / 2 - 0.04, s - w / 2 + wide, z - 0.25, z + h + 0.10, -T - 0.09, folds=4, seed=i)
            curtain(inner, around, s + w / 2 - wide * rnd.uniform(0.8, 1.1), s + w / 2 + 0.04, z - 0.25, z + h + 0.10, -T - 0.09, folds=4, seed=i + 50)
    for s, z, w, h in rear + north + [hatch]:
        flat(wood, around, rect(s, z, w, h).difference(rect(s, z + 0.05, w - 0.10, h - 0.10)), -0.12, -0.19, "joinery")
        leaf(wood, panes, around, s - w / 2 + 0.053, s + w / 2 - 0.053, z + 0.053, z + h - 0.053, -0.155, 1 if h < 0.7 else 2, 2, stile=0.045, foot=0.045)
        ledge(trims, around, s - w / 2 - 0.02, s + w / 2 + 0.02, z - 0.03, 0.07, 0.05, "trim", into=0.11)

    # The glazed doors to the terrace: four leaves, two standing open.
    frame = rect(MID, FF, 4.00, 2.41).difference(rect(MID, FF, 3.88, 2.35))
    flat(wood, around, frame, -0.14, -0.21, "joinery")
    for k in range(4):
        a, c = MID - 1.94 + 0.97 * k + 0.002, MID - 1.94 + 0.97 * (k + 1) - 0.002
        if k in (1, 2):
            p = swung(around, a if k == 1 else c, 0.966 if k == 1 else -0.966, 96 if k == 1 else 84, -0.175)
            leaf(wood, panes, p, 0.003, p.length, FF + 0.012, FF + 2.346, 0.0, 4, 2, kick=0.42)
        else:
            leaf(wood, panes, around, a, c, FF + 0.012, FF + 2.346, -0.175, 4, 2, kick=0.42)
            handle(iron, around, c - 0.03 if k == 0 else a + 0.03, FF + 1.05, -0.150, -1 if k == 0 else 1)

    # Two panelled street doors with a light above.
    for s, w in doors:
        surround = box(s - w / 2 - 0.12, GF, s + w / 2 + 0.12, LOW[1]).difference(box(s - w / 2 + 0.004, GF, s + w / 2 - 0.004, LOW[1] - 0.004))
        flat(trims, around, surround, 0.05, -0.02, "trim")
        flat(trims, around, surround.buffer(-0.03, join_style=2), 0.065, 0.04, "trim")
        head = 2.42
        flat(wood, around, box(s - w / 2, GF, s + w / 2, LOW[1]).difference(unary_union([box(s - w / 2 + 0.05, GF, s + w / 2 - 0.05, head), box(s - w / 2 + 0.05, head + 0.06, s + w / 2 - 0.05, LOW[1] - 0.05)])), -0.10, -0.18, "door")
        leaf(wood, panes, around, s - w / 2 + 0.052, s + w / 2 - 0.052, head + 0.062, LOW[1] - 0.052, -0.14, 1, 5, stile=0.035, foot=0.035, mat="door")
        a, c = s - w / 2 + 0.053, s + w / 2 - 0.053
        door_leaf(wood, around, a, c, GF + 0.008, head - 0.003, -0.135, [(0.5, 0.20, 0.72, 0.24)] + [(0.5 + k * 0.255, 0.66, 0.205, 0.54) for k in (-1, 0, 1)])
        flat(iron, around, box(a + 0.03, GF + 0.03, c - 0.03, GF + 0.17), -0.107, -0.111, "brass")
        handle(iron, around, c - 0.06, 1.18, -0.109, -1)
        flat(iron, around, rect(s, 0.98, 0.26, 0.07).difference(rect(s, 1.0, 0.20, 0.03)), -0.105, -0.112, "brass")
        p0, p1 = around.map(s - w / 2 - 0.14, 0, 0.36), around.map(s + w / 2 + 0.14, 0, 0.36)
        q0, q1 = around.map(s - w / 2 - 0.14, 0, -0.10), around.map(s + w / 2 + 0.14, 0, -0.10)
        floors.slab(Polygon([p.to_2d() for p in (p0, p1, q1, q0)]), -0.02, GF, "kerb")

    arms(plaque, around, 6.23, 5.43)

    # Loading door: twenty panels, a roll 15 cm wide at the jambs (detail C) and a louvre over it.
    s, w, z0, z1 = dock
    for k in (-1, 1):
        c = s + k * (w / 2 + 0.075)
        x, y = around.map(c, 0, 0.0)[:2]
        trims.turned(x, y, [(0.075, z0), (0.075, z1 + 0.06)], "trim", 28)
        flat(trims, around, box(min(c, c + k * 0.22), z0, max(c, c + k * 0.22), z1 + 0.06), 0.03, -0.02, "trim")
    trims.block(around, s - w / 2 - 0.30, s + w / 2 + 0.30, z1 - 0.004, z1 + 0.14, 0.11, -0.02, "trim")
    for k in range(6):
        wood.profile(around, [(-0.18, z1 - 0.045 - 0.045 * k), (-0.10, z1 - 0.075 - 0.045 * k), (-0.10, z1 - 0.065 - 0.045 * k), (-0.18, z1 - 0.033 - 0.045 * k)], "door", s - w / 2 + 0.05, s + w / 2 - 0.05)
    flat(wood, around, rect(s, z0, w, z1 - z0).difference(unary_union([rect(s, z0, w - 0.10, z1 - z0 - 0.36), rect(s, z1 - 0.32, w - 0.10, 0.29)])), -0.09, -0.19, "door")
    for k in (-1, 1):
        a, c = sorted((s + k * 0.003, s + k * (w / 2 - 0.053)))
        door_leaf(wood, around, a, c, z0 + 0.012, z1 - 0.363, -0.14, [(0.27 + 0.46 * i, 0.115 + 0.1925 * j, 0.36, 0.135) for i in (0, 1) for j in range(5)], thick=0.06)
        for j in (0.10, 0.5, 0.9):
            zz = z0 + (z1 - z0 - 0.36) * j
            flat(iron, around, box(min(s + k * 1.38, s + k * 0.98), zz - 0.02, max(s + k * 1.38, s + k * 0.98), zz + 0.02), -0.102, -0.112, "iron")
        iron.tube([around.map(s + k * 0.09, z0 + 1.0, -0.11), around.map(s + k * 0.09, z0 + 1.02, -0.06), around.map(s + k * 0.09, z0 + 1.28, -0.06), around.map(s + k * 0.09, z0 + 1.30, -0.11)], 0.010, "iron", 8)

    # The platform and its steps along the wall.
    left, right = 16.95, WIDE + 0.0
    floors.slab(box(left, -1.45, right, -0.001), -0.02, 1.08, "wall")
    floors.slab(box(left - 0.02, -1.49, right + 0.04, -0.001), 1.08, 1.20, "kerb")
    iron.tube([(left, -1.485, 1.19), (right + 0.03, -1.485, 1.19)], 0.02, "iron", 8)
    for k in range(6):
        z = 1.20 - 0.1714 * (k + 1)
        floors.slab(box(left - 0.27 * (k + 1), -1.18, left - 0.27 * k + 0.001, -0.001), -0.02, z - 0.045, "kerb")
        floors.slab(box(left - 0.27 * (k + 1) - 0.022, -1.20, left - 0.27 * k + 0.001, -0.001), z - 0.0449, z, "kerb")
    floors.slab(box(left - 1.72, -1.34, left - 0.001, -1.179), -0.02, 0.10, "wall")

    # Downpipes and hoppers at the rear, where the aerial shows them.
    for s in (E0 + 0.55, E0 + 9.15, E0 + 16.35):
        iron.tube([around.map(s, 7.42, 0.0), around.map(s, 7.40, 0.10), around.map(s, 7.30, 0.12), around.map(s, 0.25, 0.12), around.map(s, 0.12, 0.20)], 0.05, "zinc", 14)
        x, y = around.map(s, 0, 0.12)[:2]
        iron.turned(x, y, [(0.05, 7.05), (0.06, 7.12), (0.115, 7.34), (0.125, 7.36), (0.125, 7.44), (0.10, 7.44)], "zinc", 20)
        for z in (0.9, 2.6, 4.2, 5.8):
            iron.turned(x, y, [(0.052, z), (0.060, z), (0.060, z + 0.035), (0.052, z + 0.035)], "zinc", 14)
            iron.tube([around.map(s, z + 0.018, 0.0), around.map(s, z + 0.018, 0.07)], 0.01, "zinc", 6)

    rooms(inner, parts, floors, wood, panes, iron, mats)
    yard(floors, goods, walls)
    objects = [b.make(mats) for b in (walls, trims, bricks, wood, panes, iron, floors, inner, parts, tiles, beams, plaque, goods)]
    arredi.customs(group, uv, GF)
    return group, mats, objects


def rooms(b, parts, floors, wood, panes, iron, mats):
    """Vestibule, hall and open stair behind the corner, offices on both streets. All inferred from the openings."""
    mats.update(blanket=M.plaster("Grey blanket", "6d6f6b", 0.98, 0.6, 0), linen=M.plaster("Bed linen", "eae5d8", 0.95, 0.4, 0))
    porch, hall = uvbox(-2.70, T, 2.70, 2.35), uvbox(-2.75, 2.55, 2.75, 8.40)
    lobby = uvbox(-2.75, T, 2.75, 8.40)
    side = lambda k: uvbox(*((-30, -9, -2.95, 30) if k < 0 else (2.95, -9, 30, 30)))
    west = IN.intersection(box(-1, 0, 4.70, 30)).intersection(side(-1))
    south = IN.intersection(box(0, -1, 16.45, 5.40)).intersection(side(1))
    store = IN.intersection(box(16.70, 0, 99, 5.40))
    back = IN.intersection(box(4.95, 5.65, 99, 99)).difference(uvbox(-2.95, 0, 2.95, 8.60))
    cross = [uvbox(-3.2, 3.05, -2.6, 4.0), uvbox(2.6, 3.05, 3.2, 4.0)]
    front = [uvbox(-2.61, 2.2, -1.66, 2.7), uvbox(1.66, 2.2, 2.61, 2.7)]
    hole = uvbox(-1.55, -1, 1.55, T + 0.01)
    poche(parts, IN, [porch, hall, west, south, store, back], cross + front, GF, 3.65, 2.55)
    poche(parts, IN, [lobby, west, south, store, back], cross, 3.65, TOP, 6.10)
    well = uvbox(-2.75, 5.35, 2.75, 8.40)
    floors.slab(IN.buffer(0.001), -0.01, GF - 0.004, "boards")
    for q, mat in ((unary_union([porch, hall] + front + cross).union(hole.difference(uvbox(-9, -9, 9, 0.0))), "hall"),):
        floors.slab(q, GF - 0.004, GF, mat)
    floors.slab(IN.buffer(0.001).difference(well.buffer(0.02, join_style=2)).union(uvbox(-2.75, 5.0, 2.75, 5.35)), 3.65, FF - 0.004, "inside", under="inside")
    floors.slab(IN.difference(lobby.buffer(0.02, join_style=2)), FF - 0.004, FF, "boards")
    floors.slab(uvbox(-2.75, T - 0.001, 2.75, 5.35).union(uvbox(-2.0, 0.0, 2.0, T)), FF - 0.004, FF, "hall")

    # Stair: 6 + 10 + 6 risers round an open well.
    rise, go, wide = (FF - GF) / 22, 0.30, 1.20
    z, v = GF, 5.35 + 0.25
    def tread(u0, v0, u1, v1, top, nose):
        b.slab(uvbox(u0, v0, u1, v1), GF, top - 0.045, "inside")
        n = {"v0": (0, -0.02, 0, 0), "u0": (-0.02, 0, 0, 0), "v1": (0, 0, 0, 0.02)}[nose]
        b.slab(uvbox(u0 + n[0], v0 + n[1], u1 + n[2], v1 + n[3]), top - 0.0449, top, "step")
    for k in range(5):
        z += rise
        tread(-2.75, v + go * k, -2.75 + wide, v + go * (k + 1), z, "v0")
    z += rise
    corner = v + go * 5
    tread(-2.75, corner, -2.75 + wide, 8.40, z, "v0")
    run = (5.50 - 2 * wide) / 9
    for k in range(9):
        z += rise
        tread(-2.75 + wide + run * k, 8.40 - wide, -2.75 + wide + run * (k + 1), 8.40, z, "u0")
    z += rise
    tread(2.75 - wide, 8.40 - wide, 2.75, 8.40, z, "u0")
    fall = (8.40 - wide - 5.35) / 6
    for k in range(5):
        z += rise
        tread(2.75 - wide, 8.40 - wide - fall * (k + 1), 2.75, 8.40 - wide - fall * k, z, "v1")
    b.slab(uvbox(2.75 - wide, 5.35, 2.75, 8.40 - wide - fall * 5), 3.66, FF, "step")
    r = -2.75 + wide - 0.05
    H = 0.92
    rail = [(r, v - 0.10, GF + H), (r, corner - 0.05, GF + H + 6 * rise), (r, 8.40 - wide + 0.05 - 0.08, GF + H + 6 * rise + 0.03), (r + 0.10, 8.40 - wide + 0.05, GF + H + 6.6 * rise),
            (-r - 0.10, 8.40 - wide + 0.05, GF + H + 15.6 * rise), (-r, 8.40 - wide - 0.08, GF + H + 16 * rise + 0.03), (-r, 5.42, FF + 0.95)]
    iron.tube([(*uv(p, q), h) for p, q, h in rail], 0.024, "timber", 12)
    for (p0, q0, h0), (p1, q1, h1), n in ((rail[0], rail[1], 12), (rail[3], rail[4], 24), (rail[5], rail[6], 14)):
        for k in range(n):
            t = (k + 0.5) / n
            x, y = uv(p0 + (p1 - p0) * t, q0 + (q1 - q0) * t)
            h = h0 + (h1 - h0) * t
            iron.tube([(x, y, h - H + 0.02), (x, y, h)], 0.0075, "iron", 6)
    guard = [(-2.70, 5.42), (1.50, 5.42)]
    iron.tube([(*uv(*q), FF + 0.95) for q in guard], 0.024, "timber", 12)
    iron.tube([(*uv(*q), FF + 0.10) for q in guard], 0.010, "iron", 8)
    for k in range(38):
        x, y = uv(guard[0][0] + 0.05 + 4.1 * k / 37, 5.42)
        iron.tube([(x, y, FF + 0.10), (x, y, FF + 0.95)], 0.0075, "iron", 6)
    x, y = uv(r, v - 0.14)
    iron.turned(x, y, [(0, GF), (0.045, GF), (0.045, GF + 0.06), (0.024, GF + 0.09), (0.022, GF + 0.86), (0.045, GF + 0.92), (0.05, GF + 0.97), (0.03, GF + 1.02), (0, GF + 1.03)], "iron", 20)

    # Painted dado round the hall, with a skirting.
    loop = Path.poly([uv(-2.75, 5.5), uv(-2.75, 2.55), uv(2.75, 2.55), uv(2.75, 5.5)][::-1])
    marks = [(5.5 - 4.0, 5.5 - 3.05), (2.95 + 0.14, 2.95 + 1.09), (2.95 + 4.41, 2.95 + 5.36), (2.95 + 5.5 + 0.5, 2.95 + 5.5 + 1.45)]
    cuts = [0] + [c for m in marks for c in m] + [loop.length]
    for a, c in zip(cuts[::2], cuts[1::2]):
        b.block(loop, a, c, GF + 0.12, GF + 1.25, 0.004, -0.01, "dado")
        b.block(loop, a, c, GF, GF + 0.12, 0.014, -0.01, "step")
        b.block(loop, a, c, GF + 1.25, GF + 1.28, 0.010, -0.01, "oak")

    # Vestibule: the bench drawn on the sheet, and a glazed door on either side of it (the doors are inferred).
    back_ = Path.poly([uv(-2.70, 2.35), uv(2.70, 2.35)])
    seat = Path.poly([uv(-1.55, 2.35), uv(1.55, 2.35)])
    b.block(seat, 0, 3.10, GF + 0.40, GF + 0.45, 0.46, 0.0, "oak")
    b.block(seat, 0, 3.10, GF + 0.50, GF + 0.92, 0.05, 0.02, "oak")
    b.block(seat, 0, 3.10, GF + 0.92, GF + 0.97, 0.075, 0.0, "oak")
    for s in (0.06, 1.51, 2.96):
        b.block(seat, s, s + 0.08, GF, GF + 0.40, 0.40, 0.03, "oak")
        b.block(seat, s, s + 0.08, GF + 0.45, GF + 0.92, 0.065, 0.0, "oak")
    b.block(seat, 0.10, 3.0, GF + 0.12, GF + 0.17, 0.36, 0.32, "oak")
    for c, a in ((-2.135, 78), (2.135, 97)):
        s = c + 2.70
        flat(wood, back_, rect(s, GF, 0.95, 2.40).difference(rect(s, GF, 0.87, 2.36)), 0.02, -0.12, "door")
        if a:
            p = swung(back_, s - 0.435, 0.868, a, -0.05)
            leaf(wood, panes, p, 0.003, p.length, GF + 0.01, GF + 2.355, 0.0, 3, 2, stile=0.09, mat="door", kick=0.85)
        else:
            leaf(wood, panes, back_, s - 0.432, s + 0.432, GF + 0.01, GF + 2.355, -0.05, 3, 2, stile=0.09, mat="door", kick=0.85)
            handle(iron, back_, s - 0.385, GF + 1.05, -0.026, 1)
    for k in (-1, 1):
        # Plain panelled doors from the hall to the offices, and above.
        for f, head in ((GF, 2.55), (FF, 6.10)):
            p = Path.poly([uv(-2.75, 4.0), uv(-2.75, 3.05)] if k < 0 else [uv(2.75, 3.05), uv(2.75, 4.0)][::1])
            if k < 0:
                p = Path.poly([uv(-2.75, 3.05), uv(-2.75, 4.0)])
            else:
                p = Path.poly([uv(2.75, 4.0), uv(2.75, 3.05)])
            L = p.length
            flat(wood, p, box(0, f, L, head).difference(box(0.05, f, L - 0.05, head - 0.05)), 0.03, -0.10, "door")
            door_leaf(wood, p, 0.052, L - 0.052, f + 0.01, head - 0.053, -0.04, [(0.5, 0.17, 0.68, 0.20), (0.5, 0.47, 0.68, 0.30), (0.5, 0.80, 0.68, 0.26)])
            handle(iron, p, L - 0.11, f + 1.02, -0.015, -1)

    globe(b, *uv(0, 1.35), 3.65, 0.55, 0.15)
    globe(b, *uv(0, 3.9), 3.65, 0.62, 0.17)
    globe(b, *uv(0, 6.6), TOP, 1.35, 0.20)
    globe(b, *uv(0, 2.9), TOP, 0.8, 0.17)
    for x, y in ((2.6, 10.6), (2.6, 14.6), (9.3, 2.9), (13.6, 2.9)):
        globe(b, x, y, 3.65, 0.7, 0.14)
        globe(b, x, y, TOP, 0.7, 0.14)

    # Hall: a weighing machine and parcels waiting. Offices: desks, chairs and ledgers.
    x, y = uv(1.95, 4.55)
    quad = lambda u0, v0, u1, v1: uvbox(u0, v0, u1, v1)
    iron.slab(quad(1.60, 4.05, 2.30, 4.95), GF, GF + 0.14, "iron")
    iron.slab(quad(1.64, 4.09, 2.26, 4.91), GF + 0.14, GF + 0.155, "zinc")
    iron.tube([(*uv(1.95, 5.0), GF), (*uv(1.95, 5.0), GF + 1.25)], 0.032, "iron", 14)
    iron.slab(quad(1.62, 4.97, 2.30, 5.03), GF + 1.24, GF + 1.30, "iron")
    iron.slab(quad(1.60, 4.985, 2.34, 5.0), GF + 1.34, GF + 1.365, "brass")
    iron.turned(*uv(1.72, 4.9925), [(0, GF + 1.05), (0.045, GF + 1.05), (0.045, GF + 1.13), (0.01, GF + 1.15), (0.006, GF + 1.34), (0, GF + 1.34)], "brass", 18)
    crate(b, *uv(1.72, 4.62), GF + 0.156, 0.46, 0.36, 0.30, -42)
    desk(b, 1.5, 11.2, GF, 90)
    chair(b, 2.05, 11.9, GF, 90)
    desk(b, 1.6, 14.4, GF, 90)
    chair(b, 2.15, 15.0, GF, 78)
    wall_n = Path.poly([(4.70, DEEP - T), (0.45, DEEP - T)])
    shelves(b, wall_n, 0.3, 3.9, GF, 0.0, 3)
    wall_s = Path.poly([(16.45, 5.40), (9.9, 5.40)])
    shelves(b, wall_s, 0.5, 4.9, GF, 0.0, 5)
    desk(b, 11.0, 3.2, GF, 180, 1.6)
    chair(b, 10.2, 3.9, GF, 180)
    b.slab(box(12.6, 1.4, 12.66, 5.0), GF, GF + 1.02, "oak")
    b.slab(box(12.42, 1.35, 12.80, 5.05), GF + 1.02, GF + 1.06, "oak")
    # Upstairs, the quarters of the Guardia di Finanza named in the title of the sheet.
    for k in range(3):
        bed(b, 0.52, 9.4 + 2.3 * k + 0.6, FF, -90, k)
    for k in range(4):
        bed(b, 10.4 + 1.55 * k, 5.35, FF, 180, k + 9)


def yard(floors, goods, walls):
    """Pavement, two boats on chocks behind the building as in the 1938 aerial, and goods on the platform (inferred)."""
    walk = OUT.buffer(2.2, join_style=1).union(Polygon([uv(-HALF - 1, 0), uv(-4.6, -FRONT - 1.6), uv(4.6, -FRONT - 1.6), uv(HALF + 1, 0)]))
    walk = walk.difference(box(WIDE + 0.001, -9, 99, 99)).difference(OUT.buffer(-0.02))
    keep = unary_union([box(16.95 - 1.72, -1.45, WIDE, 0), Polygon([uv(-HALF, 0.02), uv(-3.75, -FRONT - 0.15), uv(3.75, -FRONT - 0.15), uv(HALF, 0.02)])])
    inside = walk.buffer(-0.16, join_style=1)
    floors.slab(walk.difference(inside).difference(keep.buffer(0.001)), -0.14, 0.022, "kerb")
    joints = []
    x0, y0, x1, y1 = walk.bounds
    field = inside.difference(keep.buffer(0.001))
    floors.slab(field, -0.14, 0.004, "joint")
    size = 0.50
    for i in range(int((x1 - x0) / size) + 1):
        for j in range(int((y1 - y0) / size) + 1):
            q = box(x0 + size * i + 0.004, y0 + size * j + 0.004, x0 + size * (i + 1) - 0.004, y0 + size * (j + 1) - 0.004).intersection(field)
            for p in pieces(q):
                if p.area > 0.004:
                    floors.slab(p, 0.0, 0.017 + 0.0015 * ((i * 7 + j * 13) % 3 - 1), "pave")
    walls.slab(box(WIDE - 0.30, DEEP + 0.001, WIDE, DEEP + 1.7), 0, 1.0, "wall")
    boat(goods, 24.0, 2.9, 0.14, 88, 4.9, 1.65, 0.62)
    boat(goods, 24.3, 9.4, 0.14, 91, 5.9, 1.85, 0.70)
    crate(goods, 17.25, -0.95, 1.20, 0.62, 0.46, 0.44, 4)
    crate(goods, 17.32, -0.90, 1.648, 0.46, 0.34, 0.32, 13)
    crate(goods, 21.35, -0.80, 1.20, 0.80, 0.52, 0.50, -6)
    barrel(goods, 18.25, -0.42, 1.20)
    barrel(goods, 21.05, -0.36, 1.20)
    coil(goods, 20.55, -1.05, 1.20)
