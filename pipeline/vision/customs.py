"""Dogana, Ufficio Porto and Caserma Finanza (register 23), Rodolfo Petracco, opened 28 November 1933, enlarged in 1934.

What governs each part
* Petracco's ground plan, 1:100, Rodi, II-1933-XI (Livadiotti and Rocco 1996, fig. 223, p. 357). Written on it: 22.25 by 16.80 m, walls of 45 cm, a corner cut back
  4.40 m each way, the loggia inside that corner 3.00 m deep, the harbour office 5.00 m wide, the store 15.90 m long with two square piers.
* His unfolded elevation of the same month (Martinoli and Perotti 1999, p. 253): every height. 0.15 + 3.50 + 0.15 + 3.50 + 0.40 + 0.30 = 8.00 m on the left,
  1.35 + 3.25 + 1.60 + 1.80 = 8.00 m on the right.
* The air photograph of 1940: the roof as built, laid flat. Parapets, the walled stair hall behind the corner, three ribs, the canopy, the east wall with its three
  windows and three pipes, the brick bands on the north side.
* Two photographs of the Casa del Balilla with this house behind it (Livadiotti and Rocco 1996, fig. 202, and a postcard of 1936): windows about 1.5 m wide that
  fill the whole height of the brick band, no shutters, and two of about 2.8 m on the avenue. Later they were narrowed to 1.1 m; their middles have stayed.
* Two photographs of the late 1940s from the hill in the east (lerosisland.gr; the first also in Pitsinos 2015, fig. 7): the rear wall whole, its three small windows of
  0.97 m, its pipes and its brick panel, and the west side of the north window. The postcard of 1936 shows that window whole, with brick on both sides.
* Today's photographs, for what still stands: the walls, the middles of the windows, the string courses, the arms.
Place, size and heights come from one solution of all of these (canon/places.toml, canon/shells.toml).

Where they differ. The elevation draws slatted shutters: neither photograph shows any. It puts the street door of the sea front where the plan has a window, and
so does the house. The two western ribs lie half a metre further in than the walls on the plan. The roof was read from the photograph.

The panel over the avenue's door is the maiolica that is still there: 3 by 4 tiles of 20 cm, crown, shield with the Savoy cross, collar, ribbon with the motto
FERT and the words REGIA DOGANA. It is drawn again line by line in maiolica.py; its colours are those of the twin at Agia Marina. The pair of fasces
beside the shield is left out here. The elevation draws a flag on the staff. dress.py hangs it.

Inferred: colours, the panes, the floor of the store, the way the stair turns, the upper floor behind its windows, how the hall was closed at night, all furniture.

Sheet axes: x runs along the sea front, away from the avenue. y runs along the avenue, away from the sea. z = 0 is the pavement before the avenue's front.
"""

from math import cos, pi, radians, sin, sqrt
import random

import bpy
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import arredi
import bedding
import boats
import kit
import maiolica
from kit import Body, Path, ledge, pieces, rect, triangles
import materials as M
import canon

K = sqrt(0.5)
DEEP, WIDE, CUT = 16.80, 22.25, 4.40
A, B, END = DEEP - CUT, DEEP - CUT + CUT * sqrt(2), DEEP - CUT + CUT * sqrt(2) + WIDE - CUT
MID, HALF = (A + B) / 2, (B - A) / 2
T = 0.45
GF, FF, TOP, ROOF, HIGH, CROWN = 0.15, 3.80, 7.30, 7.70, 8.00, 8.82
LOFT, DECK = 6.82, 7.22                    # the store has a roof of its own, half a metre below that of the front rooms
STORE = 1.35                             # the floor of the store, level with the sill of the loading doors
FOOT = -0.55                             # the walls go down past the lowest pavement round the house
LOW, UP = (1.45, 3.10), (4.60, 6.20)     # the two bands of openings and brick
SIDE, BACK = 6.50, 3.45                  # the loggia: where its side walls stand, and how far its back wall lies behind the line of the cut
Q = CUT + BACK / K - SIDE                # where the side walls meet the back wall
STAIR = 3.15, 9.11                       # the stair hall that rises above the roof: half its width, and its back wall
OUT = Polygon([(0, DEEP), (0, CUT), (CUT, 0), (WIDE, 0), (WIDE, DEEP)])
CORE = Polygon([(0, DEEP), (0, SIDE), (Q, SIDE), (SIDE, Q), (SIDE, 0), (WIDE, 0), (WIDE, DEEP)])
LOGGIA = OUT.difference(CORE)
IN = CORE.buffer(-T, join_style=2)

SITES = {"customs": dict(site="23", **canon.place("customs"),
                         plot=[(-2.6, 24), (-2.6, 4.0), (4.0, -2.6), (30, -2.6), (30, 24)],
                         # Join the corner and sea doors to the measured kerb.
                         # Infer the return under the first raised tread of
                         # the loading stair. Its two lowest treads reach grade or less.
                         fore=[(-3, 7), (-3, -8), (14.80, -8), (14.80, 1), (6, 1), (1, 7)],
                         street=[(-12, 30), (-12, -2), (-2, -12), (40, -12), (40, -2.6), (4.0, -2.6), (-2.6, 4.0), (-2.6, 30)])}


def uv(u, v):
    """A point set out from the middle of the splayed corner: u along it, v into the building."""
    return CUT / 2 + (u + v) * K, CUT / 2 + (v - u) * K


def uvbox(u0, v0, u1, v1):
    return Polygon([uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)])


# The walls of the stair hall above the roof. Its seaward side runs out to take the turn of the stair.
RING = [uv(-STAIR[0], BACK), uv(STAIR[0], BACK), uv(3.95, 7.85), uv(3.3, STAIR[1]), uv(-STAIR[0], STAIR[1])]

STAFF = 0.12, 3.80                         # where the flagstaff stands: the photograph of 1940 and one of the 1930s, crossed

# Openings: the middle along each wall, the sill, the width and the height. The avenue counts s from the north corner, the sea front and the north side count x, the
# east side y. "wide" ones are two windows with a post between them.
FULL = lambda band: (band[0] + 0.004, band[1] - band[0] - 0.008)
WEST = [(1.84, UP, 1.50), (4.63, UP, 1.50), (8.50, UP, 2.70), (1.90, LOW, 2.80), (4.63, LOW, 1.50), (8.55, LOW, 1.50)]
SEA = [(9.05, UP, 1.50), (11.95, UP, 1.50), (15.10, UP, 1.50), (9.05, LOW, 1.50), (15.10, LOW, 1.50)]
NORTH = [(4.57, UP, 2.15)]
EAST = [(3.00, UP, 0.97), (8.44, UP, 0.97), (13.89, UP, 0.97)]
DOORS = 6.56, 12.05, 0.95                # the street doors on the avenue (s) and on the sea front (x), and their width
DOCK = 19.30, 2.95, STORE, 4.44          # the loading doors, one on the sea front and one on the north side
PLATE = 16.35, 1.50, 1.20                # the platforms before them: from this x to the corner, how deep, how high


VIEWS = dict(
    corner=dict(at=(-11.5, -9.5, 1.65), to=(4.2, 4.4, 4.1), lens=30, day="1939-03-21", hour=16.0, sky="blue soft"),
    front=dict(at=(*uv(0, -17.5), 1.65), to=(*uv(0, 0), 4.35), lens=30, day="1939-03-21", hour=15.75, sky="blue"),
    sea=dict(at=(29.5, -12.5, 1.65), to=(10.5, 0.4, 3.9), lens=30, day="1939-03-21", hour=16.25, sky="blue"),
    avenue=dict(at=(-9.8, 20.5, 1.65), to=(0.6, 5.5, 4.0), lens=32, day="1939-03-21", hour=15.5, sky="blue"),
    entrance=dict(at=(*uv(-1.9, -6.2), 1.6), to=(*uv(0.3, 1.0), 1.95), lens=35, day="1939-03-21", hour=16.0, sky="blue", stops=0.0),
    canopy=dict(at=(*uv(-6.4, -7.4), 1.6), to=(*uv(-0.6, -0.8), 5.9), lens=55, day="1939-03-21", hour=16.0, sky="blue"),
    arms=dict(at=(-5.6, 11.97, 1.65), to=(0.0, 10.22, 5.45), lens=95, day="1939-03-21", hour=15.0, sky="blue", level=False, focus=(5.6, 7.0)),       # from the pavement, looking up
    dock=dict(at=(15.2, -6.6, 1.6), to=(20.2, 0.0, 2.35), lens=38, day="1939-03-21", hour=16.0, sky="blue"),
    brick=dict(at=(-2.4, 5.0, 1.6), to=(0.0, 7.0, 2.25), lens=50, day="1939-03-21", hour=15.5, sky="blue"),
    rear=dict(at=(36.0, 24.0, 1.7), to=(20.0, 7.0, 3.6), lens=30, day="1939-05-21", hour=7.0, sky="blue soft"),
    hall=dict(at=(*uv(-0.9, 2.75), 1.7), to=(*uv(0.35, 8.0), 2.15), lens=18, day="1939-03-21", hour=15.75, sky="blue", stops=4.4),
    landing=dict(at=(*uv(-0.9, 7.2), 5.4), to=(*uv(0.3, -1.0), 5.0), lens=20, day="1939-03-21", hour=15.75, sky="blue", stops=1.6),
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
        (0, (-6.4, 14.92, 1.65), (0, 9.32, 3.9), 45), (3.5, (-6.2, 12.82, 1.65), (0, 10.02, 4.6), 52), (8, (-5.9, 11.12, 1.65), (0, 10.22, 5.45), 62)]),
    dict(shot="customs-5-hall", site="customs", light=dict(hour=15.75, exposure=4.4, **_day), keys=[
        (0, (*uv(-0.75, 2.35), 1.68), (*uv(0.35, 8.2), 1.6), 20), (4, (*uv(-0.15, 3.55), 1.68), (*uv(0.05, 8.2), 1.7), 20), (8, (*uv(0.55, 4.7), 1.68), (*uv(-0.35, 8.3), 1.9), 20)]),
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
        joinery=M.paint("Customs joinery", "d8d1be", 0.36),
        door=M.paint("Customs doors", "384a40", 0.32),
        iron=M.paint("Customs iron", "1d2022", 0.45, 0.4),
        zinc=M.paint("Painted zinc", "4b4a46", 0.5, 0.2),
        glass=M.glass(),
        coppo=M.stone("Canopy tiles", "b8775a", "8a5541", rough=0.85, scale=1.4),
        timber=M.boards("Canopy timber", hexa="6d4a30", rough=0.55), handrail=M.solid_walnut("Customs handrail", "6d4a30"),
        roof=M.roofing("Customs roof screed"),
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
    """Cotton hanging from a rod: small even folds where it is gathered, which grow wide and narrow below, lean, run together and open towards the hem."""
    rnd = random.Random(seed)
    folds = max(folds, round(abs(s1 - s0) / 0.062))
    wide = [rnd.uniform(0.6, 1.5) for _ in range(folds)]
    edge = [sum(wide[:k]) / sum(wide) for k in range(folds + 1)]
    fade = [rnd.choice((0.0, 0.0, 0.35, 0.8)) for _ in range(folds)]
    way = [(rnd.uniform(0.12, 0.30), rnd.uniform(0.6, 2.2), rnd.uniform(0, 6.28)) for _ in range(3)]
    each, m, pitch = 10, 18, abs(s1 - s0) / folds
    deep, grid = min(0.030, 0.55 * pitch), []
    for j in range(m + 1):
        v = j / m
        loose = min(1.0, v / 0.25) ** 0.7
        row = []
        for i in range(folds * each + 1):
            k = min(i // each, folds - 1)
            t = i / each - k
            u = (k + t) / folds * (1 - loose) + (edge[k] + (edge[k + 1] - edge[k]) * t) * loose
            u += v * sum(a * sin(q * (k + t) + c + 1.1 * v) for a, q, c in way) / folds * min(1, 4 * min(u, 1 - u))
            out = deep * (0.45 + 0.55 * loose * wide[k] ** 0.5) * (1 - fade[k] * v * 0.8) * -cos(2 * pi * t) + 0.004 * sin(6 * v + 1.3 * k)
            u = 0.5 + (u - 0.5) * (1 - (1 - gather) * sin(pi * min(v * 1.4, 1)) * 0.5)
            row.append(path.map(s0 + (s1 - s0) * u, z1 + (z0 - z1) * v, d + out))
        grid.append(row)
    for p, q in zip(grid, grid[1:]):
        for i in range(folds * each):
            b.face([p[i], q[i], q[i + 1], p[i + 1]], mat)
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


def bed(b, x, y, z, turn, seed=0, blanket="blanket", wide=0.80, long=1.95, iron="iron", spare=None):
    """An iron barrack bed, made up, head at the origin. A type of the period, inferred."""
    c, s = cos(radians(turn)), sin(radians(turn))
    at = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h)
    w, n = wide / 2, long
    for v, high in ((0.03, 1.02), (n, 0.74)):
        b.tube(kit.bent([at(-w, v, 0.004), at(-w, v, high), at(w, v, high), at(w, v, 0.004)], 0.105, 9), 0.016, iron, 18)
        for k in range(1, 6):
            u = -w + 2 * w * k / 6
            b.tube([at(u, v, 0.34), at(u, v, high)], 0.007, iron, 10)
        b.tube([at(-w, v, 0.34), at(w, v, 0.34)], 0.012, iron, 14)
        for u in (-w, w):                                        # a cast foot, and the cast knuckle in which the rails meet the leg
            b.turned(*at(u, v, 0)[:2], [(0, z), (0.024, z), (0.026, z + 0.006), (0.021, z + 0.020), (0.0165, z + 0.030), (0, z + 0.030)], iron, 20)
            b.turned(*at(u, v, 0)[:2], [(0, z + 0.300), (0.017, z + 0.300), (0.0235, z + 0.312), (0.0245, z + 0.340), (0.0235, z + 0.368), (0.017, z + 0.380), (0, z + 0.380)], iron, 20)
    for u in (-w, w):
        b.tube([at(u, 0.03, 0.34), at(u, n, 0.34)], 0.014, iron, 14)
    bedding.make(b, at, 2 * w, n, 0.50, seed, "linen", blanket, spare or blanket)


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

ARMS = (6.58, 5.45)                      # the middle of the maiolica panel on the avenue's front


def arms(b, path, s, z, group):
    """The maiolica panel over the avenue's door, three tiles by four, in the plain raised border that is still there."""
    w, h = 0.60, 0.80
    flat(b, path, rect(s, z - h / 2 - 0.095, w + 0.19, h + 0.19).difference(rect(s, z - h / 2 - 0.004, w + 0.008, h + 0.008)), 0.055, 0, "trim")
    made = maiolica.hang(lambda u, v, d: path.map(s + u, z + v, d), "Customs maiolica arms")
    for o in made:
        group.objects.link(o)
    return made


def lights(b, g, path, s, z, w, h, n=3, d=-0.17, rows=4, cols=2, opened=None, mat="joinery", frame=0.055, post=0.05):
    """A window of n casements side by side between posts, as on the postcard of 1936. opened: which casement stands open, and how far in degrees."""
    whole, light = rect(s, z, w, h), rect(s, z + frame, w - 2 * frame, h - 2 * frame)
    x0, y0, x1, y1 = light.bounds
    each = (x1 - x0 - (n - 1) * post) / n
    bays = [box(x0 + k * (each + post), y0, x0 + k * (each + post) + each, y1) for k in range(n)]
    flat(b, path, whole.difference(unary_union(bays)), d + 0.035, d - 0.035, mat)
    for k, q in enumerate(bays):
        a, _, c, _ = q.bounds
        flat(b, path, q.difference(q.buffer(-0.010, join_style=2)), d + 0.034, d + 0.0255, mat)
        if opened and opened[0] == k:
            right = k == n - 1
            p = swung(path, c if right else a, -(each - 0.006) if right else each - 0.006, opened[1], d)
            leaf(b, g, p, 0.003, p.length, y0 + 0.004, y1 - 0.004, 0.0, rows, cols, stile=0.045, mat=mat)
        else:
            leaf(b, g, path, a + 0.003, c - 0.003, y0 + 0.004, y1 - 0.004, d, rows, cols, stile=0.045, mat=mat)


EAVE, LAP, PITCH = (0.28, 7.06), 0.30, 0.268     # the eaves stand this far out and this high; past the loggia they lap over the walls; the pitch is 15 degrees


def canopy(roof, wood, walls):
    """The hipped tile roof over the loggia, tile by tile, on rafters and boards. Its three slopes rise at one pitch to the wall of the stair hall."""
    from mathutils import Vector
    out, low = EAVE
    a = CUT * K + BACK                                                   # the wall of the stair hall, as x + y = a / K
    x = a - CUT * K                                                      # where the hip meets that wall: as far from one eave as from the other
    turn, top = (-out, CUT - out / K + out), (x, a / K - x)
    rise = lambda p, d: Vector((p[0], p[1], low + PITCH * (d + out)))
    west = [((-out, SIDE + LAP), -out), (turn, -out), (top, x), ((Q, SIDE), Q), ((-0.02, SIDE), -0.02), ((-0.02, SIDE + LAP), -0.02)]
    left = [rise(p, d) for p, d in west]
    right = [Vector((p.y, p.x, p.z)) for p in left[1:2] + left[:1] + left[:1:-1]]
    planes = [[left[1], right[0], right[-1], left[2]], left, right]
    rnd = random.Random(11)
    for q in planes:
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
            for j in range(int(face.bounds[3] / course) + 1):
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
    # Hip tiles, bedded in mortar.
    for p, q in ((left[1], left[2]), (right[0], right[-1])):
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
    # Cement flashing against the walls.
    for p, q in ((left[2], right[-1]), (left[2], left[3]), (left[3], left[4]), (right[-1], right[-2]), (right[-2], right[-3])):
        roof.tube([p + Vector((0, 0, 0.10)), q + Vector((0, 0, 0.10))], 0.035, "trim", 8)


def boat(b, x, y, z, turn, long, beam, coat):
    """A ship's boat laid up on two chocks, its stern at x, y."""
    c, s = cos(radians(turn)), sin(radians(turn))
    for u in (0.24 * long, 0.74 * long):
        for v in (-0.24 * beam, 0.24 * beam):
            q = [(u - 0.06, v - 0.16), (u + 0.06, v - 0.16), (u + 0.06, v + 0.16), (u - 0.06, v + 0.16)]
            b.slab(Polygon([(x + p * c - r * s, y + p * s + r * c) for p, r in q]), 0.0, z + 0.13, "oak")
    return boats.ashore(f"laid up {round(long * 10)}", b.collection, x + long / 2 * c, y + long / 2 * s, z, radians(turn), long, beam, coat)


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
    plaque = Body("Customs border of the arms", group, 0.006)
    goods = Body("Customs yard and dock", group, 0.003)
    paving = Body("Pavement", group, 0.004)                      # for pictures of the house alone. The town lays its own

    # Two ways round the house: along the street faces, corner included, and along the walls themselves, which turn in at the loggia.
    around = Path.poly(list(OUT.exterior.coords)[:-1], closed=True)
    core = Path.poly(list(CORE.exterior.coords)[:-1], closed=True)
    assert abs(around.frame(1.0)[0][0]) < 1e-6 and abs(core.frame(1.0)[0][0]) < 1e-6
    sea, east, north = (lambda x: B + x - CUT), (lambda y: END + y), (lambda x: END + DEEP + WIDE - x)
    turn = DEEP - SIDE, DEEP - SIDE + Q, DEEP - SIDE + Q + (SIDE - Q) * sqrt(2), DEEP - SIDE + 2 * Q + (SIDE - Q) * sqrt(2)       # the corners of the loggia, along the walls
    middle = (turn[1] + turn[2]) / 2

    windows = [(s, *FULL(band), w, band is UP) for s, band, w in WEST] + [(sea(x), *FULL(band), w, band is UP) for x, band, w in SEA]
    windows = [(s, z, w, h, up) for s, z, h, w, up in windows + [(north(x), *FULL(band), w, True) for x, band, w in NORTH]]
    high = [(east(y), FULL(band)[0], w, FULL(band)[1]) for y, band, w in EAST]
    hatch = (sea(10.70), 2.37, 0.56, 0.67)
    doors = [(DOORS[0], DOORS[2]), (sea(DOORS[1]), DOORS[2])]
    docks = [sea(DOCK[0]), north(DOCK[0])]
    holes = [rect(s, z, w, h) for s, z, w, h, _ in windows] + [rect(*q) for q in high + [hatch]] + [rect(s, GF - 0.01, w, LOW[1] - GF + 0.01) for s, w in doors]
    holes += [rect(s, DOCK[2], DOCK[1], DOCK[3] - DOCK[2]) for s in docks]
    # Behind the loggia: the open hall with its counter, the glazed doors above it, and a barred window in each side wall.
    entry, french = rect(middle, GF - 0.01, 3.00, 2.88 - GF + 0.01), rect(middle, FF - 0.01, 4.40, 6.03 - FF + 0.01)
    beside = [(s, z, 1.10, h) for s in (turn[0] + 1.70, turn[3] - 1.47) for z, h in ((LOW[0], 1.55), (UP[0], 1.43))]
    inside = [entry, french] + [rect(*q) for q in beside]
    # The street walls are one piece, corner included, so that no joint shows where the loggia begins. Behind it stand the three walls round the loggia.
    top, near, k = HIGH - 0.14, 0.57, 0.0015
    first, last, spring = DEEP - SIDE, sea(SIDE), 6.80
    line = [(0, top), (first, top), (first, spring), (last, spring), (last, top), (around.length, top)]
    porch = [box(a, GF - 0.02, c, LOW[1]) for a, c in ((first, A - near), (A + near, B - near), (B + near, last))] + [box(first, UP[0] - 0.02, last, UP[1])]
    walls.wall(around, T, FOOT, line, holes + porch, back="inside", cap="wall")
    back = Path.poly([(0.012, SIDE - k), (Q - k * 0.4, SIDE - k), (SIDE - k, Q - k * 0.4), (SIDE - k, 0.012)])
    a = Q - k * 0.4 - 0.012
    c = back.length - a
    line = [(0, top), (a, top), (a, ROOF), (c, ROOF), (c, top), (back.length, top)]
    walls.wall(back, T, FOOT, line, [affinity.translate(q, -turn[0] - 0.012) for q in inside], back="inside", cap="wall")

    # The loggia: two pillars that wrap the corners, a solid parapet, two squat columns on it, a deep beam under the eaves.
    band = OUT.difference(OUT.buffer(-T, join_style=2))
    pier = unary_union([band.intersection(box(-1, CUT - 0.3, T, CUT + near)), band.intersection(uvbox(-9, 0, near - HALF, T)).intersection(box(-1, -1, 9, CUT + 0.3))])
    pier = max(pieces(pier.buffer(0.002, join_style=2).buffer(-0.002, join_style=2)), key=lambda q: q.area)
    flip = lambda q: Polygon([(y, x) for x, y in q.exterior.coords])
    prow = Path.poly([(0, SIDE), (0, CUT), (CUT, 0), (SIDE, 0)])
    floors.slab(LOGGIA.intersection(OUT.buffer(-0.02, join_style=2)), FOOT, GF - 0.004, "kerb")
    edge = LOGGIA.difference(OUT.buffer(-0.32, join_style=2))
    floors.slab(edge.buffer(-0.001, join_style=2), GF - 0.004, GF, "kerb")
    floors.slab(LOGGIA.difference(edge).buffer(-0.001, join_style=2), GF - 0.004, GF, "hall")
    trims.block(prow, 0, prow.length, UP[0] - 0.021, UP[0] + 0.002, 0.0, -T - 0.03, "trim")
    floors.slab(LOGGIA.intersection(OUT.buffer(-T + 0.001, join_style=2)), 3.44, FF - 0.05, "terrace", under="wall")
    for shape in (pier, flip(pier)):
        trims.slab(shape.buffer(0.022, join_style=2).intersection(OUT.buffer(0.022, join_style=2)), GF, GF + 0.12, "kerb")
    lining = OUT.buffer(-T + 0.002, join_style=2).difference(OUT.buffer(-T - 0.002, join_style=2)).intersection(LOGGIA)      # the street walls are cream within, white on the loggia
    for shape, z0, z1 in ((lining.intersection(unary_union([pier, flip(pier)]).buffer(0.01, join_style=2)), GF, LOW[1]), (lining, FF, UP[0] - 0.02), (lining, UP[1], spring)):
        for q in pieces(shape):
            parts.slab(q, z0, z1, "wall")
    k = T / 2 * (sqrt(2) - 1)
    for x, y, face in ((T / 2, CUT + k, 22.5), (CUT + k, T / 2, 67.5)):
        z = UP[0]
        trims.turned(x, y, [(0, z), (0.235, z), (0.235, z + 0.05), (0.21, z + 0.075), (0.195, z + 0.09), (0.197, z + 0.55), (0.178, z + 1.27), (0.200, z + 1.29), (0.200, z + 1.315),
                            (0.182, z + 1.33), (0.182, z + 1.36), (0.27, z + 1.45), (0, z + 1.45)], "wall", 40)
        trims.slab(affinity.rotate(box(x - 0.345, y - 0.345, x + 0.345, y + 0.345), face, origin=(x, y)), z + 1.449, UP[1], "wall")
    canopy(tiles, beams, walls)
    gutter = Path.poly([(0, SIDE + LAP), (0, CUT), (CUT, 0), (SIDE + LAP, 0)])
    trims.profile(gutter, [(-0.02, 6.80), (0.055, 6.80), (0.06, 6.84), (0.10, 6.87), (0.115, 6.90), (0.19, 6.93), (0.225, 6.965), (0.23, 7.03), (-0.02, 7.03)], "trim")

    # Brick between the openings, each opening in a plain rendered margin. Where two stand close, and round the arms, the wall is plaster, as the photograph shows it.
    margin = lambda q, m=0.16: q.buffer(m, join_style=2)
    corner = 0.15
    fields = [box(corner, LOW[0], DEEP - SIDE - corner, LOW[1]), box(sea(SIDE + corner), LOW[0], sea(16.45), LOW[1]), box(north(15.15), LOW[0], north(corner), LOW[1])]
    fields += [box(corner, UP[0], DEEP - SIDE - corner, UP[1]), box(sea(SIDE + corner), UP[0], sea(WIDE - corner), UP[1])]
    fields += [box(east(corner), UP[0], east(DEEP - corner), UP[1]), box(north(WIDE - corner), UP[0], north(corner), UP[1])]
    plain = unary_union([margin(q) for q in holes] + [box(WEST[1][0], UP[0], WEST[2][0], UP[1])] + [box(s - w / 2 - 0.3, 0, s + w / 2 + 0.3, LOW[1]) for s, w in doors])
    for i, field in enumerate(fields):
        for j, q in enumerate(pieces(field.difference(plain))):
            if q.bounds[2] - q.bounds[0] > 0.6:
                brickwork(bricks, around, q, seed=10 * i + j)
    brickwork(bricks, around, box(east(5.87), 1.58, east(11.00), 3.05), seed=77)
    for q in [rect(s, z, w, h) for s, z, w, h, _ in windows] + [rect(*q) for q in high + [hatch]]:
        ring = margin(q).difference(q.buffer(-0.004, join_style=2)).intersection(box(0, q.bounds[1] - 0.001, 99, q.bounds[3] - 0.02))
        flat(trims, around, ring, 0.018, -0.02, "wall")

    # The four string courses and the coping. A runs along every parapet on the sheet.
    def string(path, s0, s1, z, high=0.12, out=0.07):
        trims.profile(path, [(-0.02, z), (out - 0.025, z), (out - 0.02, z + 0.02), (out, z + 0.035), (out, z + high - 0.02), (-0.02, z + high)], "trim", s0, s1)

    def crown(path, s0, s1, z, t, back=0.05):
        trims.profile(path, [(-t - back, z), (0.045, z), (0.05, z + 0.05), (0.085, z + 0.08), (0.085, z + 0.14), (-t - back, z + 0.14)], "trim", s0, s1)

    ends = sea(16.60), north(15.30)                              # the two lower strings stop before the loading doors, on both sides of the house
    breaks = [d + k * (w / 2 + 0.12) for d, w in doors for k in (-1, 1)]
    for a, c in ((0, breaks[0]), (breaks[1], DEEP - SIDE), (sea(SIDE), breaks[2]), (breaks[3], ends[0]), (ends[1], around.length)):
        string(around, a, c, LOW[0] - 0.12)
    string(around, 0, ends[0], LOW[1])
    string(around, ends[1], around.length, LOW[1])
    string(around, 0, around.length, UP[0] - 0.12)
    string(around, 0, around.length, UP[1])
    trims.block(around, ends[0], ends[0] + 0.09, PLATE[2], UP[0] - 0.12, 0.05, -0.02, "trim")
    rim = Path.poly([(SIDE, Q - 0.45), (SIDE, 0), (WIDE, 0), (WIDE, DEEP), (0, DEEP), (0, SIDE), (Q - 0.45, SIDE)])
    crown(rim, 0, rim.length, HIGH - 0.14, T)

    # Two flat roofs: over the front rooms, along the avenue and the sea, and lower over the store. Between them the wall shows as a white step with a low kerb.
    # The stair hall rises through the upper one, open to the sky.
    hollow = Polygon(RING)
    front = unary_union([box(0.30, 6.0, 5.95, DEEP - 0.30), box(6.0, 0.30, 16.85, 6.25)])
    step = unary_union([box(5.50, 9.5, 5.95, DEEP - T + 0.01), box(9.5, 5.80, 16.85, 6.25), box(16.40, T - 0.01, 16.85, 6.25)]).difference(hollow.buffer(-0.2))
    kerb = unary_union([box(5.75, 9.5, 5.95, DEEP - T + 0.01), box(9.5, 6.05, 16.85, 6.25), box(16.65, T - 0.01, 16.85, 6.25)]).difference(hollow.buffer(-0.2))
    upper = front.difference(step).difference(hollow.buffer(-0.2)).intersection(IN.buffer(0.001))
    for q in pieces(upper) + [hollow.buffer(-0.2, join_style=2)]:
        floors.slab(q, TOP, ROOF, "roof", under="inside")
    for q in pieces(IN.buffer(0.001).difference(front).difference(hollow.buffer(-0.2))):
        floors.slab(q, LOFT, DECK, "roof", under="inside")
    for q in pieces(step.buffer(0.004, join_style=2)):
        walls.slab(q, DECK - 0.05, ROOF + 0.012, "wall")
    for q in pieces(kerb.buffer(0.004, join_style=2)):
        walls.slab(q, ROOF, ROOF + 0.10, "wall")
    ring = Path.poly(RING, closed=True)
    walls.wall(ring, T, DECK - 0.05, CROWN - 0.14)
    crown(ring, 0, ring.length, CROWN - 0.14, T)
    # Inside it: the rounded cover over the head of the stair, and the water tank on its stand, as the photograph of 1940 shows them.
    head = Polygon([uv(*q) for q in ((3.1, 4.95), (2.55, 5.10), (2.16, 5.45), (2.02, 6.10), (2.07, 6.90), (2.18, 7.65), (2.37, 8.30), (2.62, 8.80), (3.4, 8.90), (3.95, 7.60))])
    walls.slab(head.intersection(hollow.buffer(-T + 0.02, join_style=2)), ROOF, CROWN - 0.16, "wall")
    walls.slab(uvbox(-2.64, 3.92, -1.52, 4.60), ROOF, ROOF + 0.30, "wall")
    iron.slab(uvbox(-2.60, 3.96, -1.56, 4.56), ROOF + 0.30, ROOF + 0.98, "zinc")

    # The flagstaff in its iron shoe, just behind the front of the stair hall. dress.py hangs the flag.
    x, y = uv(*STAFF)
    iron.turned(x, y, [(0, ROOF), (0.125, ROOF), (0.125, 10.30), (0.115, 10.46), (0.07, 10.52), (0, 10.52)], "iron", 20)
    for z in (9.10, 9.75, 10.24):
        iron.turned(x, y, [(0.12, z), (0.142, z), (0.142, z + 0.06), (0.12, z + 0.06)], "iron", 20)
    wood.turned(x, y, [(0.05, 10.45), (0.045, 12.0), (0.030, 13.86), (0, 13.86)], "boat", 16)
    iron.turned(x, y, [(0, 13.86)] + [(0.05 * sin(pi * k / 10), 13.91 - 0.05 * cos(pi * k / 10)) for k in range(1, 10)] + [(0, 13.96)], "brass", 18)
    iron.tube([(x + 0.14, y - 0.03, 10.0), (x + 0.045, y - 0.02, 13.8)], 0.004, "rope", 5)

    # Windows, three casements each; the wide ones are two of them with a post between. A few stand open.
    rnd = random.Random(23)
    tilt = {1: (0, 62), 5: (2, 58), 7: (0, 74), 9: (2, 66), 11: (2, 40)}
    for i, (s, z, w, h, up) in enumerate(windows):
        if w > 2:
            half = (w - 0.12) / 2
            flat(wood, around, rect(s, z, 0.12, h), -0.125, -0.235, "joinery")
            for k in (-1, 1):
                lights(wood, panes, around, s + k * (half + 0.12) / 2, z, half, h, opened=(0, 50) if (i, k) == (2, 1) else None)
        else:
            lights(wood, panes, around, s, z, w, h, opened=tilt.get(i))
        ledge(trims, around, s - w / 2 - 0.02, s + w / 2 + 0.02, z - 0.03, 0.095, 0.05, "trim", into=0.13)
        wood.block(around, s - w / 2 - 0.02, s + w / 2 + 0.02, z - 0.035, z + 0.007, -T + 0.12, -T - 0.05, "joinery")
        if up or i % 2:
            wide = rnd.uniform(0.24, 0.34) * min(w, 1.8)
            curtain(inner, around, s - w / 2 - 0.02, s - w / 2 + wide, z - 0.25, z + h + 0.10, -T - 0.09, folds=4, seed=i)
            curtain(inner, around, s + w / 2 - wide * rnd.uniform(0.8, 1.1), s + w / 2 + 0.02, z - 0.25, z + h + 0.10, -T - 0.09, folds=4, seed=i + 50)
    for s, z, w, h in high + [hatch]:
        flat(wood, around, rect(s, z, w, h).difference(rect(s, z + 0.05, w - 0.10, h - 0.10)), -0.12, -0.19, "joinery")
        leaf(wood, panes, around, s - w / 2 + 0.053, s + w / 2 - 0.053, z + 0.053, z + h - 0.053, -0.155, 2 if h < 0.7 else 4, 2 if h < 0.7 else 3, stile=0.045, foot=0.045)
        ledge(trims, around, s - w / 2 - 0.02, s + w / 2 + 0.02, z - 0.03, 0.07, 0.05, "trim", into=0.11)

    # On the loggia: barred windows in its side walls, three glazed doors above, and the counter of the hall below.
    for s, z, w, h in beside:
        flat(wood, core, rect(s, z, w, h).difference(rect(s, z + 0.05, w - 0.10, h - 0.10)), -0.12, -0.19, "joinery")
        leaf(wood, panes, core, s - w / 2 + 0.053, s + w / 2 - 0.053, z + 0.053, z + h - 0.053, -0.155, 4, 3, stile=0.045, foot=0.045)
        ledge(trims, core, s - w / 2 - 0.02, s + w / 2 + 0.02, z - 0.03, 0.06, 0.05, "trim", into=0.11)
        if z < FF:
            for k in range(8):
                iron.tube([core.map(s - w / 2 + w * (k + 0.5) / 8, z - 0.01, -0.06), core.map(s - w / 2 + w * (k + 0.5) / 8, z + h + 0.01, -0.06)], 0.008, "iron", 8)
            for q in (0.34, 0.67):
                iron.tube([core.map(s - w / 2 - 0.01, z + h * q, -0.06), core.map(s + w / 2 + 0.01, z + h * q, -0.06)], 0.009, "iron", 8)
    glass = [(-1.955, -0.835), (-0.645, 0.645), (0.835, 1.955)]                   # between posts 0.19 and 0.245 wide
    flat(wood, core, rect(middle, FF, 4.40, 6.03 - FF).difference(unary_union([box(middle + a, FF, middle + c, 5.98) for a, c in glass])), -0.12, -0.21, "door")
    for k, (a, c) in enumerate(glass):
        a, c = middle + a + 0.002, middle + c - 0.002
        if k == 1:
            half = (c - a) / 2 - 0.002
            for hinge, reach, angle in ((a, half, 97), (c, -half, 84)):
                p = swung(core, hinge, reach, angle, -0.175)
                leaf(wood, panes, p, 0.003, p.length, FF + 0.012, 5.976, 0.0, 4, 2, kick=0.36, mat="door")
        else:
            leaf(wood, panes, core, a, c, FF + 0.012, 5.976, -0.165, 4, 3, kick=0.36, mat="door")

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
        floors.slab(Polygon([p.to_2d() for p in (p0, p1, q1, q0)]), FOOT, GF, "kerb")

    panel = arms(plaque, around, *ARMS, group)

    # The two loading doors: sixteen panels, a roll 15 cm wide at the jambs (detail C) and a louvre over them. One stands towards the sea, one towards the north.
    w, z0, z1 = DOCK[1:]
    for s in docks:
        for k in (-1, 1):
            c = s + k * (w / 2 + 0.075)
            x, y = around.map(c, 0, 0.0)[:2]
            trims.turned(x, y, [(0.075, PLATE[2]), (0.075, z1 + 0.03)], "trim", 28)
            flat(trims, around, box(min(c, c + k * 0.20), PLATE[2], max(c, c + k * 0.20), z1 + 0.03), 0.03, -0.02, "trim")
        for k in range(6):
            wood.profile(around, [(-0.18, z1 - 0.045 - 0.045 * k), (-0.10, z1 - 0.075 - 0.045 * k), (-0.10, z1 - 0.065 - 0.045 * k), (-0.18, z1 - 0.033 - 0.045 * k)], "door", s - w / 2 + 0.05, s + w / 2 - 0.05)
        flat(wood, around, rect(s, z0, w, z1 - z0).difference(unary_union([rect(s, z0, w - 0.10, z1 - z0 - 0.36), rect(s, z1 - 0.32, w - 0.10, 0.29)])), -0.09, -0.19, "door")
        for k in (-1, 1):
            a, c = sorted((s + k * 0.003, s + k * (w / 2 - 0.053)))
            door_leaf(wood, around, a, c, z0 + 0.012, z1 - 0.363, -0.14, [(0.27 + 0.46 * i, 0.135 + 0.2433 * j, 0.36, 0.175) for i in (0, 1) for j in range(4)], thick=0.06)
            for j in (0.10, 0.5, 0.9):
                zz = z0 + (z1 - z0 - 0.36) * j
                flat(iron, around, box(min(s + k * 1.41, s + k * 1.01), zz - 0.02, max(s + k * 1.41, s + k * 1.01), zz + 0.02), -0.102, -0.112, "iron")
            iron.tube([around.map(s + k * 0.09, z0 + 1.0, -0.11), around.map(s + k * 0.09, z0 + 1.02, -0.06), around.map(s + k * 0.09, z0 + 1.28, -0.06), around.map(s + k * 0.09, z0 + 1.30, -0.11)], 0.010, "iron", 8)

    # A platform before each, with its steps along the wall.
    left, deep, high_ = PLATE
    for y, k in ((0.0, -1), (DEEP, 1)):
        strip = lambda a, c, near, far: box(a, min(y + k * near, y + k * far), c, max(y + k * near, y + k * far))
        floors.slab(strip(left, WIDE, 0.001, deep), FOOT, high_ - 0.12, "wall")
        floors.slab(strip(left - 0.02, WIDE + 0.04, 0.001, deep + 0.04), high_ - 0.12, high_, "kerb")
        iron.tube([(left, y + k * (deep + 0.035), high_ - 0.01), (WIDE + 0.03, y + k * (deep + 0.035), high_ - 0.01)], 0.02, "iron", 8)
        for j in range(8):
            z = high_ - 0.1714 * (j + 1)
            floors.slab(strip(left - 0.27 * (j + 1), left - 0.27 * j + 0.001, 0.001, 1.18), FOOT, z - 0.045, "kerb")
            floors.slab(strip(left - 0.27 * (j + 1) - 0.022, left - 0.27 * j + 0.001, 0.001, 1.20), z - 0.0449, z, "kerb")

    # Downpipes and hoppers: three towards the east and two towards the north, as in 1940.
    for s in [east(y) for y in (0.48, 9.48, 16.35)] + [north(x) for x in (12.75, 5.95)]:
        iron.tube([around.map(s, 7.42, 0.0), around.map(s, 7.40, 0.10), around.map(s, 7.30, 0.12), around.map(s, 0.25, 0.12), around.map(s, 0.12, 0.20)], 0.05, "zinc", 14)
        x, y = around.map(s, 0, 0.12)[:2]
        iron.turned(x, y, [(0.05, 7.05), (0.06, 7.12), (0.115, 7.34), (0.125, 7.36), (0.125, 7.44), (0.10, 7.44)], "zinc", 20)
        for z in (0.9, 2.6, 4.2, 5.8):
            iron.turned(x, y, [(0.052, z), (0.060, z), (0.060, z + 0.035), (0.052, z + 0.035)], "zinc", 14)
            iron.tube([around.map(s, z + 0.018, 0.0), around.map(s, z + 0.018, 0.07)], 0.01, "zinc", 6)

    rooms(inner, parts, floors, wood, panes, iron, mats)
    yard(paving, goods)
    objects = [b.make(mats) for b in (walls, trims, bricks, wood, panes, iron, floors, inner, parts, tiles, beams, plaque, goods, paving)] + panel
    arredi.customs(group, uv, GF)
    return group, mats, objects


def rooms(b, parts, floors, wood, panes, iron, mats):
    """The ground floor by Petracco's plan: harbour office, guard room and cell on the avenue, the hall with its counter and the stair behind the loggia, the barracks' entry
    and the customs rooms on the sea front, and the store behind them all. How the stair turns, the floor of the store and the upper floor are inferred."""
    mats.update(blanket=bedding.wool("Grey blanket", "6d6f6b"), linen=bedding.cotton("Bed linen", "f1ede3"))
    tower, back = Polygon(RING), STAIR[1] - T
    shaft = tower.buffer(-T, join_style=2)                       # the stair hall between its walls
    front = BACK + T
    port, passage, cell = box(T, 11.37, 5.50, DEEP - T), box(T, 9.80, 2.55, 10.92), box(T, SIDE + T, 2.55, 9.68)
    post = box(2.67, 0, 9, 10.92).intersection(uvbox(-9, front, -1.77, back))
    rise, start, go = (FF - GF) / 22, 4.75, 0.25
    inner, far = 1.77, start + 11 * go                           # where the stair turns
    hall, stair = uvbox(-1.65, front, 1.65, back).union(uvbox(1.6, far, inner - 0.001, back)), shaft.intersection(uvbox(inner, front, 9, back))
    entry = unary_union([box(SIDE + T, T, 9.40, 5.0), box(SIDE + T, T, 10.25, 2.25)]).difference(tower)
    closet, corridor = box(10.37, T, 11.30, 2.25), box(9.52, 2.37, 11.30, 6.4).difference(tower).intersection(uvbox(-9, -9, 9, back))
    customs, scales = box(11.42, T, 16.40, 3.50), box(11.42, 3.62, 16.40, 5.80)
    taken = unary_union([box(-1, 10.92, 5.95, 20), uvbox(-30, -30, 30, STAIR[1]).intersection(box(-1, -1, 11.42, 20)), box(-1, -1, 16.85, 5.92)])
    store = max(pieces(IN.difference(taken)), key=lambda q: q.area)
    below = [port, passage, cell, post, hall, stair, entry, closet, corridor, customs, scales, store]
    ways = [box(1.0, 10.8, 1.9, 11.5), box(2.5, 9.92, 2.7, 10.80), box(2.5, 7.9, 2.7, 8.7), uvbox(-1.9, 7.3, -1.6, 8.2), uvbox(1.6, 3.95, 1.9, 4.70), uvbox(2.6, 3.95, 3.7, 4.70),
            box(9.35, 2.5, 9.57, 3.3), box(10.45, 2.2, 11.2, 2.42), box(11.25, 2.55, 11.47, 3.4), box(11.25, 4.5, 11.47, 5.4), box(15.2, 3.45, 16.1, 3.67)]
    poche(parts, IN, below, ways, GF, 3.65, 2.45)
    north_, south_ = box(T, 11.37, 5.50, DEEP - T), box(T, SIDE + T, 5.50, 11.25).difference(tower)
    mess, sleep = box(SIDE + T, T, 13.10, 5.80).difference(tower), box(13.22, T, 16.40, 5.80)
    above = [north_, south_, shaft, mess, sleep, store]
    doors = [box(2.4, 11.2, 3.3, 11.42), uvbox(-3.25, 5.75, -2.6, 6.65), uvbox(2.6, 3.95, 3.6, 4.70), box(13.05, 2.6, 13.27, 3.5)]
    poche(parts, IN, above, doors, 3.65, TOP, 6.05)
    piers = [box(x, 10.92, x + T, 10.92 + T) for x in (10.95, 16.40)]                  # the two pillars of the store, and the beam they carry
    for q in piers:
        b.slab(q, STORE, LOFT - 0.60, "inside")
    b.slab(box(5.95, 10.92, WIDE - T, 10.92 + T), LOFT - 0.60, LOFT + 0.001, "inside")

    floors.slab(IN.buffer(0.001).difference(store), FOOT, GF - 0.004, "boards")
    floors.slab(store.buffer(0.001, join_style=2), FOOT, STORE, "step")
    paved = unary_union([hall, stair, post, passage, entry, corridor] + ways[:1] + ways[1:2] + ways[3:7]).union(uvbox(-1.50, BACK, 1.50, front + 0.01))
    floors.slab(paved, GF - 0.004, GF, "hall")

    # Stair: eleven steps along the wall of the hall, four round the corner, seven across the back.
    lane = shaft.intersection(uvbox(inner, start, 9, back))
    well = lane.union(uvbox(0.0, far, inner + 0.001, back))
    laid = []                                                                       # every step, so that a baluster can find the one it stands on

    def tread(shape, top, solid=True):
        shape = max(pieces(shape), key=lambda q: q.area)
        laid.append((shape, top))
        b.slab(shape, GF if solid else top - 0.26, top - 0.045, "inside")
        b.slab(shape.buffer(0.004, join_style=2).intersection(shaft), top - 0.0449, top, "step")
    for k in range(11):
        tread(lane.intersection(uvbox(inner, start + go * k, 9, start + go * (k + 1))), GF + rise * (k + 1))
    for k in range(4):                                                              # the winders turn about the end of the wall
        a, c = radians(90 / 4 * k), radians(90 / 4 * (k + 1))
        fan = Polygon([uv(inner, far)] + [uv(inner + 9 * cos(w), far + 9 * sin(w)) for w in (a, (a + c) / 2, c)])
        tread(lane.intersection(fan), GF + rise * (12 + k))
    for k in range(7):
        tread(uvbox(inner - go * (k + 1), far, inner - go * k, back), GF + rise * (16 + k), False)
    # The wall between hall and stair has to carry the turn: it stands to the floor above, and the well has a rail.
    floors.slab(IN.difference(store.buffer(0.002, join_style=2)).difference(well).buffer(0.001), 3.65, FF - 0.004, "inside", under="inside")
    floors.slab(IN.difference(store.buffer(0.002, join_style=2)).difference(shaft), FF - 0.004, FF, "boards")
    floors.slab(shaft.difference(well).union(uvbox(-2.2, BACK, 2.2, front)), FF - 0.004, FF, "hall")
    H = 0.92
    rail = [(inner + 0.06, start - 0.05, GF + H), (inner + 0.06, far, GF + H + 11 * rise)]
    iron.tube([(*uv(p, q), h) for p, q, h in rail], 0.024, "handrail", 16, grain=True)
    rails = [[(inner - 0.04, start - 0.04), (2.92, start - 0.04)], [(inner - 0.04, start - 0.04), (inner - 0.04, far - 0.04), (0.04, far - 0.04)]]
    for line in rails:
        way = Path.poly([uv(*q) for q in line])
        for h, r in ((0.95, 0.024), (0.10, 0.010)):
            iron.tube([(*uv(*q), FF + h) for q in line], r, "handrail" if h > 0.5 else "iron", 16 if h > 0.5 else 8, grain=h > 0.5)
        for k in range(int(way.length / 0.115) + 1):
            p = way.map(min(0.02 + 0.115 * k, way.length), 0)
            iron.tube([(p.x, p.y, FF + 0.10), (p.x, p.y, FF + 0.95)], 0.0075, "iron", 6)

    # Painted dado round the hall, with a skirting, and the counter that the elevation shows through the opening: two panels under a heavy top.
    for a, c in (((-1.65, 7.25), (-1.65, front)), ((1.65, 4.74), (1.65, far)), ((-1.65, back), (-1.65, 8.25))):
        path = Path.poly([uv(*c), uv(*a)])
        path = path if Polygon(hall).buffer(-0.005).contains(Point(path.map(path.length / 2, 0, 0.05)[:2])) else Path.poly([uv(*a), uv(*c)])
        b.block(path, 0, path.length, GF + 0.12, GF + 1.25, 0.004, -0.01, "dado")
        b.block(path, 0, path.length, GF, GF + 0.12, 0.014, -0.01, "step")
        b.block(path, 0, path.length, GF + 1.25, GF + 1.28, 0.010, -0.01, "oak")
    desk_ = Path.poly([uv(-1.50, 6.62), uv(1.50, 6.62)])
    b.block(desk_, 0.10, 2.90, GF, GF + 0.60, 0.0, -0.46, "oak")
    b.block(desk_, 0.0, 3.0, GF + 0.60, GF + 0.77, 0.05, -0.50, "oak")
    for c in (0.80, 2.20):
        frame = rect(c, GF + 0.12, 1.10, 0.36)
        flat(b, desk_, frame.difference(frame.buffer(-0.05, join_style=2)), 0.018, -0.01, "oak")

    for spot, z, drop, r in ((uv(0, 5.2), 3.65, 0.62, 0.17), (uv(-0.4, 5.0), TOP, 1.0, 0.18), (uv(1.2, 7.6), TOP, 1.35, 0.20), (uv(0, 1.6), 3.43, 0.52, 0.16)):
        globe(b, *spot, z, drop, r)
    for x, y in ((2.9, 13.0), (2.9, 15.2), (4.3, 9.3), (8.2, 1.7), (13.9, 2.0), (13.9, 4.7)):
        globe(b, x, y, 3.65, 0.7, 0.14)
    for x, y in ((2.9, 13.0), (2.9, 9.2), (9.8, 2.6), (14.8, 2.9)):
        globe(b, x, y, TOP, 0.7, 0.14)

    # The scales stand in their own room, by the opening to the store. Offices: desks, chairs and ledgers.
    x0, y0 = 13.2, 4.2
    iron.slab(box(x0, y0, x0 + 0.70, y0 + 0.90), GF, GF + 0.14, "iron")
    iron.slab(box(x0 + 0.04, y0 + 0.04, x0 + 0.66, y0 + 0.86), GF + 0.14, GF + 0.155, "zinc")
    iron.tube([(x0 + 0.35, y0 + 0.95, GF), (x0 + 0.35, y0 + 0.95, GF + 1.25)], 0.032, "iron", 14)
    iron.slab(box(x0 + 0.02, y0 + 0.92, x0 + 0.70, y0 + 0.98), GF + 1.24, GF + 1.30, "iron")
    iron.slab(box(x0, y0 + 0.935, x0 + 0.74, y0 + 0.95), GF + 1.34, GF + 1.365, "brass")
    iron.turned(x0 + 0.12, y0 + 0.9425, [(0, GF + 1.05), (0.045, GF + 1.05), (0.045, GF + 1.13), (0.01, GF + 1.15), (0.006, GF + 1.34), (0, GF + 1.34)], "brass", 18)
    crate(b, x0 + 0.12, y0 + 0.35, GF + 0.156, 0.46, 0.36, 0.30, 4)
    desk(b, 1.7, 11.9, GF, 90)
    chair(b, 2.25, 12.6, GF, 90)
    desk(b, 1.7, 14.3, GF, 90)
    chair(b, 2.25, 14.9, GF, 78)
    shelves(b, Path.poly([(5.50, DEEP - T), (T, DEEP - T)]), 0.3, 3.9, GF, 0.0, 3)
    shelves(b, Path.poly([(16.40, 3.50), (11.42, 3.50)]), 1.5, 4.5, GF, 0.0, 5)
    desk(b, 15.9, 2.2, GF, 180, 1.6)
    chair(b, 15.1, 2.8, GF, 180)
    b.slab(box(13.3, T + 0.9, 13.36, 2.85), GF, GF + 1.02, "oak")
    b.slab(box(13.12, T + 0.85, 13.50, 2.90), GF + 1.02, GF + 1.06, "oak")
    # Upstairs, the quarters of the Guardia di Finanza named in the title of the sheet.
    for k in range(3):
        bed(b, 5.42, 12.3 + 1.5 * k, FF, 90, k)
    for k in range(3):
        bed(b, 10.55 + 1.05 * k, 5.74, FF, 180, k + 9)
    for k in range(2):
        bed(b, 13.95 + 1.55 * k, 5.74, FF, 180, k + 13)


def yard(paving, goods):
    """Paving round the house for pictures of it alone, two boats on chocks behind it as in the air photograph of 1938, and goods on the platform (inferred)."""
    walk = OUT.buffer(2.2, join_style=1).difference(box(WIDE + 0.001, -9, 99, 99)).difference(OUT.buffer(-0.02))
    left, deep, _ = PLATE
    keep = unary_union([box(left - 2.2, -deep - 0.04, WIDE + 0.1, 0), box(left - 2.2, DEEP, WIDE + 0.1, DEEP + deep + 0.04)])
    inside = walk.buffer(-0.16, join_style=1)
    paving.slab(walk.difference(inside).difference(keep), -0.14, 0.022, "kerb")
    field = inside.difference(keep)
    paving.slab(field, -0.14, 0.004, "joint")
    x0, y0, x1, y1 = walk.bounds
    size = 0.50
    for i in range(int((x1 - x0) / size) + 1):
        for j in range(int((y1 - y0) / size) + 1):
            q = box(x0 + size * i + 0.004, y0 + size * j + 0.004, x0 + size * (i + 1) - 0.004, y0 + size * (j + 1) - 0.004).intersection(field)
            for p in pieces(q):
                if p.area > 0.004:
                    paving.slab(p, 0.0, 0.017 + 0.0015 * ((i * 7 + j * 13) % 3 - 1), "pave")
    boat(goods, 23.7, 2.8, 0.14, 88, 5.1, 1.65, 0)
    boat(goods, 24.0, 10.25, 0.14, 91, 5.95, 1.85, 3)
    crate(goods, 16.65, -0.95, 1.20, 0.62, 0.46, 0.44, 4)
    crate(goods, 16.72, -0.90, 1.648, 0.46, 0.34, 0.32, 13)
    crate(goods, 21.25, -0.80, 1.20, 0.80, 0.52, 0.50, -6)
    barrel(goods, 17.35, -0.42, 1.20)
    barrel(goods, 21.15, -1.10, 1.20)
    coil(goods, 17.65, -1.05, 1.20)
