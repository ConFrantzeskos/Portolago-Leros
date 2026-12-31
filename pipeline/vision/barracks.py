"""Caserma Marinai, the sailors' barracks of the naval base (register 21, today the Poseidonio), 1929.

What governs each part
* The survey of July 2021 in the Government Gazette (D 433, 25 May 2023): 61.25 m along the quay, wings 15.07 m deep.
* The sheets "Progetto per la costruzione di una Caserma Marinai, Base Navale di Portolago - Lero", facade and second
  floor, 1:100, by the Genio della Marina (Martinoli and Perotti 1999, p. 243). They give the division into wings and a
  centre with a full second storey under the same frieze, the depth of the setback, the
  corridor through the middle, and the second floor as the sick bay: the legend, read from the library's full scan, has "Infermeria per
  7 letti" (22) and "Infermeria per 3 letti" (2), rooms for the doctors, for dressings, for the orderlies and for petty officers. The ten beds
  and two screens are drawn, and stand here where they are drawn.
* The building as it stands: a frontal photograph (Politecnico di Torino thesis 16504, PDF page 66) measured at
  62.7 px to the metre, three photographs of the end and the front (2010), and p. 243 of the book. They give what
  was really built: single windows in the centre, triple windows in the wings, a pair over the door and on the end walls,
  pointed hoods with cut voussoirs, stepped corbels, channelled ground floor, rock-faced plinth, round stone moulding
  and stone balls at the main door, panelled end doors with a fan of bars, square downpipes, stone steps.
* The parade on the ground behind the building, about 1935 (AIAL's booklet of 2023). The camera has been solved on the
  back wall: with the sizes below, sixteen of its corners and sills fall within two pixels in seventeen hundred. It governs the back (one flat
  wall, five pairs of windows on each floor, doors under the second and fourth, a door at either end of each
  wing), the windows of the second storey, which have a plain surround and no hood, and the roof staff, which stands over the main door and rises to
  23 m.
* The colour slide of the front taken by a German serviceman in 1944 (Schenk). It governs the colour: walls of a pale rose, dressings of much the same tone, no ochre.

The second storey of the centre. The 1929 sheet and the bird's-eye view of the base from before 1934 (p. 230) both show
it across the whole centre, and the book says the volumes of the project were kept. A small roof storey set back
from the front stands there now. The building was bombed in 1943 and repaired. The storey is rebuilt here in objects named
"Lost • ...", with the windows repeating the rhythm of the floor below, as they do in the parade photograph. In the slide of 1944 its eastern bay has gone. The present roof storey is in
"Later • Roof storey as it stands", hidden from renders. show_present(True) swaps the two.

Inferred: the exact tint, and that the slide shows the first paint and not the repainting of 1940, when Allied intelligence reported buildings coloured
to match the earth. The green joinery follows the building today. Also inferred: whatever stood behind the hangings in the middle of the back, storey
floors, room divisions on the ground floor, every interior finish and all furniture. The flag in the parade photograph flies 1.7 m below the
head of its staff, the hangings are dark, and men in white stand under a royal crown between two garlands: a Mass in mourning, it seems, so none of it is copied. A signal mast stands before the front in later photographs. The flag's own staff is on the roof, where the navy's history has sailors climb for it at dawn on
17 November 1943 (USMM XVI, p. 274, which does not say which of the barracks it was). 
Sheet axes: x runs along the front, east positive, from the middle of the door. y runs inland from the face of the wings. z = 0 is the forecourt.
"""

from math import asin, cos, hypot, pi, radians, sin, sqrt
import random

import bpy
import numpy as np
from mathutils import Vector, noise
from mathutils.geometry import delaunay_2d_cdt
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import arredi
import bedding
from kit import Body, Path, arch, pieces
import materials as M
import rooms as R
from customs import bed, curtain, door_leaf, flat, globe, handle, leaf, poche, swung
import canon

X0, X1, SET, DEEP, BACK = 30.625, 15.475, 1.10, 15.07, 14.75
# The outline, anticlockwise from the back of the west wing, so that outside is on the right.
RING = [(-X0, DEEP), (-X0, 0), (-X1, 0), (-X1, SET), (X1, SET), (X1, 0), (X0, 0), (X0, DEEP), (X1, DEEP), (X1, BACK), (-X1, BACK), (-X1, DEEP)]
PAIRS = (-12.06, -4.85, 0.0, 4.85, 12.06)  # the windows of the back, from the parade photograph
T = 0.55
F0, F1, F2 = 0.72, 6.20, 11.45             # floors
C0, C1, C2 = 5.80, 11.00, 15.75            # ceilings
WING, CROWN = 12.55, 16.85                 # tops of the wing and of the centre
SILL = (1.80, 7.22, 12.35)
SPRING = 2.09                              # height from sill to spring of the arch
SINGLE, GROUP = 0.465, 0.375               # radii of the openings
STRING = 6.27
ROOF_STAFF = (0.0, 2.35, 17.2, 23.05)       # place of the staff on the roof, foot of its free part, head

# Carry the open yard level out to the ends. A former fixed grade of
# 2.42 stood 1.32 m above the building's own datum on either side.
YARD = canon.place("barracks")["level"]
SITES = {"barracks": dict(site="21", **canon.place("barracks"),
                          plot=[(-38, -7.5), (38, -7.5), (38, 24), (-38, 24)], grade=[(-54, -7.5, 54, 30, YARD, YARD)], street=[(-60, -15.5), (60, -15.5), (60, -7.5), (-60, -7.5)])}

# The bed drawn beside the front in the navy's bird's-eye view. Its twin on the west made way for the store.
GARDENS = {"barracks": [[(36.0, -7.0), (54.0, -7.0), (54.0, 3.0), (36.0, 3.0)], [(-46.0, -7.0), (-36.0, -7.0), (-36.0, 1.0), (-46.0, 1.0)]]}

# Six small trees along the front, as on the navy's plan drawn after 1934. The colour slide of 1944 still shows two of them, west of the door and nine metres
# apart: a bare stem and a narrow clipped crown, some four metres to the top. The plan has them four to six metres from the wall, the slide one to two;
# three is between. What kind they were is not known (clipped.py).
SHRUBS = {"barracks": [("clipped", x, -3.0, high) for x, high in ((-24.6, 3.1), (-15.6, 3.5), (-6.8, 2.7), (6.8, 3.2), (17.0, 2.9), (25.5, 3.4))]}

_am = dict(site="barracks", day="1939-03-21", hour=8.0, sky="blue")
VIEWS = dict(
    hero=dict(at=(-9.95, 2.7, 12.62), to=(-4.6, 4.15, 12.05), lens=35, day="1939-02-10", hour=12.25, sky="blue", focus=(2.8, 2.17)),
    front=dict(_am, at=(0.0, -33.5, 1.7), to=(0.0, 0, 6.6), lens=24),
    quarter=dict(_am, at=(41.5, -21.0, 1.65), to=(9.0, 1.0, 5.6), lens=30, sky="blue soft"),
    wing=dict(_am, at=(44.0, -9.5, 1.65), to=(27.5, 4.5, 5.9), lens=32),
    door=dict(_am, at=(4.6, -8.2, 1.65), to=(0.0, 1.0, 3.2), lens=38),
    windows=dict(_am, at=(27.4, -9.0, 1.65), to=(22.4, 0.0, 8.7), lens=62),
    frieze=dict(_am, at=(24.6, -8.0, 1.65), to=(29.0, 0.2, 11.2), lens=80),
    plinth=dict(_am, at=(8.6, -2.6, 1.55), to=(4.2, 1.1, 1.75), lens=45),
    along=dict(_am, at=(33.8, -3.4, 1.65), to=(8.0, 0.4, 5.2), lens=32),
    end=dict(_am, at=(43.0, 6.0, 1.65), to=(30.6, 7.7, 4.6), lens=32, hour=7.75),
    corridor=dict(_am, at=(10.4, 7.30, 2.38), to=(30.0, 7.62, 2.12), lens=26, stops=2.8, day="1939-02-10", hour=11.0),
    dormitory=dict(_am, at=(-2.75, 2.35, 13.0), to=(-10.2, 5.2, 12.55), lens=22, stops=1.9, day="1939-02-10", hour=12.25),
    beds=dict(_am, at=(-9.75, 2.25, 12.95), to=(-4.4, 5.2, 12.15), lens=26, stops=1.9, day="1939-02-10", hour=12.25),
    back=dict(_am, at=(38.0, 62.0, 4.2), to=(2.0, 14.7, 7.4), lens=30, hour=17.6, day="1938-06-10"),
    # The camera of the parade photograph, solved, falls inside house no. 29 (gonia.py) at the height of its upper windows, so the photographer probably stood at one.
    # Ours stands 7.55 m further on, just outside that wall, with the lens shortened to match.
    parade=dict(_am, at=(50.71, 107.19, 6.75), to=(-1.66, 49.1, 4.96), lens=45.4, hour=17.6, day="1938-06-10"),
    # The same outlook for the page, clear of that house's own roof, wide enough to take in the drain, and in the early sun that reaches the back of the barracks in June.
    window=dict(_am, at=(48.2, 104.4, 6.9), to=(4.0, 49.0, 4.7), lens=32, hour=7.0, day="1938-06-10"),
    air=dict(_am, at=(52, -52, 34), to=(0, 6, 5), lens=35),
)
_l = dict(day="1939-03-21", sky="blue")
SHOTS = [
    dict(shot="barracks-1-quay", site="barracks", light=dict(hour=8.0, **_l), keys=[
        (0, (43.0, -19.0, 0.6), (14.0, 0, 5.4), 30), (4.5, (38.6, -18.0, 0.6), (9.0, 0, 5.6), 30), (9, (34.2, -17.0, 0.6), (4.0, 0, 5.8), 30)]),
    dict(shot="barracks-2-door", site="barracks", light=dict(hour=8.0, **_l), keys=[
        (0, (2.6, -13.5, 1.7), (0.2, 1, 3.9), 34), (4.5, (1.8, -9.8, 1.7), (0.1, 1, 3.6), 34), (9, (1.0, -6.0, 1.7), (0.0, 1, 3.3), 34)]),
    dict(shot="barracks-3-wing", site="barracks", light=dict(hour=8.0, **_l), keys=[
        (0, (35.4, -5.6, 1.7), (24.0, 0, 6.8), 32), (4, (32.6, -5.4, 1.7), (20.0, 0, 7.0), 32), (8, (29.8, -5.2, 1.7), (16.0, 0, 7.2), 32)]),
    dict(shot="barracks-4-corridor", site="barracks", light=dict(day="1939-02-10", hour=11.0, sky="blue", exposure=2.8), keys=[
        (0, (4.0, 7.35, 2.4), (30.0, 7.6, 2.15), 26), (4.5, (8.0, 7.35, 2.4), (30.0, 7.6, 2.15), 26), (9, (12.0, 7.38, 2.4), (30.0, 7.6, 2.15), 26)]),
    dict(shot="barracks-5-dormitory", site="barracks", light=dict(day="1939-02-10", hour=12.25, sky="blue", exposure=1.9), keys=[
        (0, (-2.75, 2.35, 13.0), (-10.2, 5.2, 12.55), 22), (9, (-3.85, 2.45, 13.0), (-11.2, 5.2, 12.55), 22)]),
]


def palette():
    return dict(
        wall=M.plaster("Barracks pale rose", "ebded6"),
        dress=M.plaster("Pale dressings", "f1e8df", rough=0.8, grain=0.6, dust=0),
        inside=R.wall("Barracks interior"),
        trim=M.plaster("Rose dressings", "ebdfd5", rough=0.85, grain=0.8, dust=0.15),
        channel=M.plaster("Sunk joints", "dccdc3", rough=0.9, grain=0.6, dust=0),
        rock=M.plaster("Rock-faced plinth", "ddcfc4", rough=0.92, grain=1.2, dust=0.6),
        grey=M.stone("Grey island stone", "a5a49b", "7f7e77", rough=0.75),
        ball=M.stone("Turned limestone", "d9d3c4", "bdb6a5", rough=0.7),
        roll=M.plaster("Grey stone roll", "c4c2ba", rough=0.75, grain=0.6, dust=0),
        joinery=M.paint("Barracks joinery", "44574c", 0.36),
        door=M.paint("Barracks doors", "2f4136", 0.3),
        iron=M.paint("Barracks iron", "1d2022", 0.45, 0.4),
        brass=M.paint("Barracks brass", "a88746", 0.3, 0.9),
        milk=M.paint("Barracks opal globe", "f4f0e4", 0.14),
        glass=M.glass(),
        roof=M.roofing("Barracks roof screed"),
        hall=R.octagon("Corridor tile"),
        border=R.terrazzo("Corridor border", R.BLACKS, 0.20, 0.006, 0.2),
        oak=R.veneer("Barrack oak", "a47b4e", 0.34),
        dado=R.oil("Barrack dado", "b7c9b4"),
        stripe=M.paint("Dado line", "2f4a40", 0.4),
        cloth=M.curtain("Barrack curtains", "efe9da", 0.42),
        linen=bedding.cotton("Barrack linen", "f1ede3"),
        blanket=bedding.wool("Navy blanket", "858c90"),
        cover=bedding.cotton("Ward cover", "ece9df"),
        bed=M.paint("Bed enamel", "e6e3d8", 0.32),
        ledger=M.paint("Bound register", "4b3a2c", 0.7),
        paper=M.plaster("Register paper", "ddd3b8", 0.95, 0.2, 0),
        mast=M.paint("Mast paint", "e2ddcf", 0.35),
        rope=M.stone("Halyard", "b99f70", "8f7850", rough=0.95, scale=4),
        pave=M.surface("Barracks pavement", "marble_01", "c6bba4", 0.7, 0.5, 0.004),
        joint=M.ground("Paving mortar", "b3a78f", "9a8f78", height=0.002),
        kerb=M.stone("Barracks kerb", "cfc6b2", "b0a48b", rough=0.75),
    )


def pointed(s, z, a, h, k=0.75, steps=14):
    """The hood outline: two arcs drawn in from upright feet to a point, fitted to the photographs."""
    R, c = a / (1 - k), a * k / (1 - k)
    top = asin(sqrt(1 - k * k))
    m = h / (R * sin(top))
    side = [(R * cos(top * i / steps) - c, m * R * sin(top * i / steps)) for i in range(steps + 1)]
    return Polygon([(s + x, z + y) for x, y in side] + [(s - x, z + y) for x, y in reversed(side[:-1])])


def fan(b, g, path, s, z, r, d, bars=6, hub=0.26, mat="joinery", frame=0.05):
    """A half-round light with bars spreading from a small hub."""
    disc_ = Point(s, z).buffer(r, 24).intersection(box(s - r, z, s + r, z + r + 1))
    inner = Point(s, z).buffer(r - frame, 24).intersection(box(s - r, z + frame, s + r, z + r + 1))
    flat(b, path, disc_.difference(inner), d + 0.03, d - 0.03, mat)
    spokes = [LineString([(s, z), (s + r * cos(pi * k / bars), z + r * sin(pi * k / bars))]).buffer(0.011) for k in range(1, bars)]
    ring_ = Point(s, z).buffer(r * hub + 0.012, 16).difference(Point(s, z).buffer(r * hub - 0.012, 16))
    if hub:
        spokes = [q.difference(Point(s, z).buffer(r * hub, 16)) for q in spokes] + [ring_]
    flat(b, path, unary_union(spokes).intersection(inner), d + 0.02, d - 0.02, mat)
    flat(g, path, inner, d + 0.0015, d - 0.0015, "glass")


class Face:
    """One straight wall: its path, its place on the closed outline and the openings cut in it."""

    def __init__(self, a, c, start):
        self.path, self.start, self.a, self.c = Path.poly([a, c]), start, a, c
        self.holes, self.relief = [], []


def dressing(f, B, xs, sill, r, level, rnd, clear=False):
    """A group of round-headed windows under pointed hoods, with sill, imposts, voussoirs and sashes."""
    walls, trims, wood, panes, iron, inner = (B[k] for k in ("walls", "trims", "wood", "panes", "iron", "inner"))
    p, spring = f.path, sill + SPRING + (SINGLE - r) * 0.6
    ring = 0.150 if r < SINGLE else 0.165
    plain = level == 2
    if plain:
        ring += 0.05
    a, h = (0.70, 1.02) if r < SINGLE else (0.85, 1.19)
    foot = spring - 0.10
    opening = [arch(s, sill, 2 * r, spring - sill, 28) for s in xs]
    f.holes += opening
    band = unary_union([arch(s, sill, 2 * (r + ring), spring - sill, 28) for s in xs])
    cut = unary_union(opening)
    flat(trims, p, band.difference(cut.buffer(-0.004)), 0.045, -0.02, "dress")
    if plain:
        flat(trims, p, band.difference(band.buffer(-0.045)).difference(box(-9, 0, 99, sill + 0.02)), 0.075, 0.03, "trim")
    else:
        hoods(f, trims, xs, spring, foot, a, h, band, rnd)
    lo, hi = min(xs) - r - 0.25, max(xs) + r + 0.25
    trims.profile(p, [(-0.30, sill - 0.13), (0.13, sill - 0.13), (0.13, sill - 0.115), (0.145, sill - 0.115), (0.145, sill - 0.13), (0.165, sill - 0.13), (0.165, sill - 0.015), (-0.30, sill + 0.006)], "trim", lo, hi)
    f.relief.append(box(lo - 0.012, sill - 0.142, hi + 0.012, sill + 0.01))
    sashes(p, wood, panes, iron, inner, xs, sill, spring, r, rnd, clear)


def hoods(f, trims, xs, spring, foot, a, h, band, rnd):
    """The pointed hoods of the two lower floors: a raised edge, cut voussoirs, and stepped imposts at the foot."""
    p = f.path
    hood = unary_union([pointed(s, foot, a, h) for s in xs])
    fillet = unary_union([pointed(s, foot, a - 0.042, h - 0.055) for s in xs])
    body = fillet.difference(band.buffer(0.004)).intersection(box(-9, foot, 99, 99))
    flat(trims, p, hood.difference(fillet).difference(band), 0.095, -0.02, "dress")
    flat(trims, p, hood.difference(fillet).difference(band).buffer(-0.012), 0.110, 0.09, "dress")
    flat(trims, p, body, 0.022, -0.02, "channel")
    f.relief.append(hood.union(band).buffer(0.012, join_style=2))
    for s in xs:
        mine = body.intersection(pointed(s, foot, a, h))
        n = 9
        for k in range(n):
            t0, t1 = (radians(-6 + 192 * (k + j) / n) for j in (0, 1))
            w = Polygon([(s, spring)] + [(s + 3 * cos(t), spring + 3 * sin(t)) for t in (t0, (t0 + t1) / 2, t1)])
            for q in pieces(mine.intersection(w).buffer(-0.0055, join_style=2)):
                if q.area > 0.002:
                    flat(trims, p, q, 0.050 + rnd.uniform(-0.003, 0.003), 0.0, "trim")
    # Imposts at the foot of each hood.
    feet = sorted({round(s + k * (a - 0.03), 3) for s in xs for k in (-1, 1)})
    merged = []
    for q in feet:
        if merged and q - merged[-1] < 0.22:
            merged[-1] = (merged[-1] + q) / 2
        else:
            merged.append(q)
    for q in merged:
        for w, lo, hi, d in ((0.115, 0.0, 0.055, 0.135), (0.09, -0.05, 0.0, 0.105), (0.065, -0.10, -0.05, 0.075)):
            trims.block(p, q - w, q + w, foot + lo, foot + hi, d, -0.02, "dress")
        f.relief.append(box(q - 0.12, foot - 0.11, q + 0.12, foot + 0.06))


def sashes(p, wood, panes, iron, inner, xs, sill, spring, r, rnd, clear):
    """The round-headed casements, with their curtains."""
    d = -0.235
    for i, s in enumerate(xs):
        shape = arch(s, sill, 2 * r, spring - sill, 28)
        rail = spring - 0.03
        lower = box(s - r + 0.05, sill + 0.05, s + r - 0.05, rail - 0.035)
        flat(wood, p, shape.difference(lower).difference(box(s - r + 0.05, rail + 0.03, s + r - 0.05, 99)).difference(Point(s, spring).buffer(r - 0.05, 24).intersection(box(-9, rail, 99, 99))), d + 0.04, d - 0.04, "joinery")
        top = Point(s, spring).buffer(r - 0.05, 24).intersection(box(-9, rail + 0.03, 99, 99)).union(box(s - r + 0.05, rail + 0.03, s + r - 0.05, spring + 0.001))
        flat(wood, p, top.difference(top.buffer(-0.035)), d + 0.028, d - 0.028, "joinery")
        flat(wood, p, box(s - 0.012, rail + 0.03, s + 0.012, 99).intersection(top.buffer(-0.03)), d + 0.02, d - 0.02, "joinery")
        flat(panes, p, top.buffer(-0.03), d + 0.0015, d - 0.0015, "glass")
        x0, y0, x1, y1 = lower.bounds
        half = (x1 - x0) / 2
        opened = rnd.random() < 0.16 and not clear
        for side in (-1, 1):
            turn = rnd.uniform(50, 88) if opened and (side < 0 or rnd.random() < 0.6) else 0
            if turn:
                q = swung(p, x0 if side < 0 else x1, half * -side, turn, d)
                leaf(wood, panes, q, 0.002, q.length - 0.002, y0 + 0.003, y1 - 0.003, 0, 4, 1, stile=0.045, kick=0.0, foot=0.07)
            else:
                lo_, hi_ = (x0 + 0.002, s - 0.0015) if side < 0 else (s + 0.0015, x1 - 0.002)
                leaf(wood, panes, p, lo_, hi_, y0 + 0.003, y1 - 0.003, d, 4, 1, stile=0.045, foot=0.07)
        if not opened:
            flat(wood, p, box(s - 0.018, y0 + 0.004, s + 0.018, y1 - 0.004), d + 0.035, d + 0.020, "joinery")
            iron.tube([p.map(s + 0.03, sill + 0.98, d + 0.0 - 0.03), p.map(s + 0.03, sill + 1.12, d - 0.04)], 0.007, "brass", 8)
        if rnd.random() < 0.62:
            wide = rnd.uniform(0.32, 0.95) * r
            curtain(inner, p, s - r - 0.03, s - r + wide, sill - 0.05, spring + 0.10, -T - 0.06, folds=4, seed=rnd.randrange(9999))
            curtain(inner, p, s + r - wide * rnd.uniform(0.7, 1.15), s + r + 0.03, sill - 0.05, spring + 0.10, -T - 0.06, folds=4, seed=rnd.randrange(9999))


def frieze(trims, path, z0, top, n, s0=0.0, s1=None, seed=0):
    """Small pointed arches on stepped corbels, a plain band and a moulded cornice."""
    s1 = path.length if s1 is None else s1
    pitch = (s1 - s0) / n
    a = pitch / 2 - 0.055
    niche = unary_union([pointed(s0 + pitch * (k + 0.5), z0 + 0.20, a, a * 1.55, steps=8).union(box(s0 + pitch * (k + 0.5) - a, z0 + 0.10, s0 + pitch * (k + 0.5) + a, z0 + 0.201)) for k in range(n)])
    plate = box(s0, z0 + 0.19, s1, top - 0.20).difference(niche)
    trims.panel(path, plate, 0.115, -0.02, "trim", "trim", "dress", "trim")
    for k in range(n + 1):
        s = s0 + pitch * k
        for w, lo, hi, d in ((0.085, 0.13, 0.19, 0.150), (0.062, 0.065, 0.13, 0.110), (0.040, 0.0, 0.065, 0.065)):
            lo_, hi_ = max(s - w, s0), min(s + w, s1)
            trims.block(path, lo_, hi_, z0 + lo, z0 + hi, d, -0.02, "trim" if lo > 0.1 else "dress")
    cornice(trims, path, top, s0, s1)


def cornice(trims, path, top, s0=0.0, s1=None, t=0.40):
    trims.profile(path, [(-t, top - 0.20), (0.13, top - 0.20), (0.135, top - 0.165), (0.175, top - 0.13), (0.185, top - 0.095), (0.235, top - 0.075), (0.245, top - 0.02), (0.235, top), (-t, top)], "trim", s0, s1)


def plinth(b, f, s0, s1, rnd):
    """Rock-faced blocks between narrow joints."""
    p = f.path
    if s1 - s0 < 0.10:
        return
    n = max(1, round((s1 - s0) / 0.81))
    flat(b, p, box(s0, -0.05, s1, 0.965), 0.035, -0.02, "channel")
    for k in range(n):
        a, c = s0 + (s1 - s0) * k / n + 0.006, s0 + (s1 - s0) * (k + 1) / n - 0.006
        # The mason cuts a flat margin along the joints, then splits the rest away in a few blows. Each blow leaves a plane, and
        # the arrises where they meet are sharp. Points are struck at uneven heights, and the planes are stretched between them.
        m, top, off = 0.019, 0.965, rnd.uniform(0, 99)
        ring = [(a, 0.0), (c, 0.0), (c, top), (a, top)]
        spots, high = list(ring), [0.0] * 4
        corners = [(a + m, m), (c - m, m), (c - m, top - m), (a + m, top - m)]
        for (x0, z0), (x1, z1) in zip(corners, corners[1:] + corners[:1]):
            cuts = max(2, round(hypot(x1 - x0, z1 - z0) / 0.17))
            for q in range(cuts):
                w = (q + (rnd.uniform(-0.25, 0.25) if q else 0)) / cuts
                spots.append((x0 + (x1 - x0) * w + (rnd.uniform(-0.004, 0.004) if q else 0), z0 + (z1 - z0) * w + (rnd.uniform(-0.004, 0.004) if q else 0)))
                high.append(0.0)
        struck = []

        def strike(x, z, h, gap):
            if a + 0.045 < x < c - 0.045 and all((x - u) ** 2 + (z - v) ** 2 > gap * gap for u, v in struck):
                struck.append((x, z))
                spots.append((x, z))
                high.append(h)

        for _ in range(60):                               # a steep edge first
            d, along = m + rnd.uniform(0.035, 0.075), rnd.uniform(0.07, top - 0.07)
            across = rnd.uniform(a + 0.07, max(a + 0.071, c - 0.07))
            strike(*((a + d, along), (c - d, along), (across, d), (across, top - d))[rnd.randrange(4)], rnd.uniform(0.022, 0.060), 0.13)
        for _ in range(60):                               # then the broad planes
            strike(rnd.uniform(a, c), rnd.uniform(0.14, top - 0.14), rnd.uniform(0.034, 0.088), 0.16)
        where, _, planes, _, _, _ = delaunay_2d_cdt([Vector(q) for q in spots], [], [], 0, 1e-6)

        # Stone does not break like glass. The arrises wander, the planes are grained, and small flakes have come away along them.
        nx, nz = max(4, round((c - a) / 0.017)), round(top / 0.017)
        S, Z = np.meshgrid(np.linspace(a, c, nx + 1), np.linspace(0.0, top, nz + 1))
        edge = np.minimum(np.minimum(S - a, c - S), np.minimum(Z, top - Z))
        free = np.clip((edge - m) / 0.05, 0.0, 1.0)
        waves = np.array([[(noise.noise((s * 8 + off, z * 8, 0.0)) * 0.020 + noise.noise((s * 27, z * 27 + off, 3.0)) * 0.009,
                            noise.noise((s * 8, z * 8 + off, 7.0)) * 0.020 + noise.noise((s * 27 + off, z * 27, 11.0)) * 0.009,
                            noise.fractal((s * 16 + off, z * 16, off), 0.9, 2.1, 4)) for s, z in zip(*row)] for row in zip(S, Z)])
        U, V, H = S + waves[..., 0] * free, Z + waves[..., 1] * free, np.zeros(S.shape)
        for tri in planes:
            (x0, y0), (x1, y1), (x2, y2) = (where[q] for q in tri)
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-9:
                continue
            u = ((U - x0) * (y2 - y0) - (x2 - x0) * (V - y0)) / area
            v = ((x1 - x0) * (V - y0) - (U - x0) * (y1 - y0)) / area
            inside = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
            H = np.where(inside, high[tri[0]] * (1 - u - v) + high[tri[1]] * u + high[tri[2]] * v, H)
        H = 0.046 + 0.80 * H + waves[..., 2] * np.where(H < 0.002, 0.0006, 0.0052 * np.clip(H / 0.014, 0.0, 1.0))
        at = [[p.map(S[e, g], Z[e, g], H[e, g]) for g in range(nx + 1)] for e in range(nz + 1)]
        for e in range(nz):
            for g in range(nx):
                b.face([at[e][g], at[e][g + 1], at[e + 1][g + 1], at[e + 1][g]], "rock")
        for x, turn in ((a, 1), (c, -1)):                 # the sides, down into the joint
            q = [p.map(x, 0.0, 0.03), p.map(x, 0.0, 0.046), p.map(x, top, 0.046), p.map(x, top, 0.03)]
            b.face(q[::-turn], "rock")


def portal(f, B, s, half, spring, tube, hood, foot, high, end=False, opened=0):
    """A doorway with a thick round moulding, a pointed hood of cut stones and panelled leaves."""
    walls, trims, wood, panes, iron = (B[k] for k in ("walls", "trims", "wood", "panes", "iron"))
    p = f.path
    f.holes.append(arch(s, F0 - 0.012, 2 * half, spring - F0 + 0.012, 32))
    r = half + tube
    line = [(s - r, F0 + 0.40)] + [(s + r * cos(pi - pi * k / 40), spring + r * sin(pi - pi * k / 40)) for k in range(41)] + [(s + r, F0 + 0.40)]
    line = line[:1] + [(s - r, F0 + 0.40 + (spring - F0 - 0.40) * k / 8) for k in range(1, 8)] + line[1:-1] + [(s + r, spring - (spring - F0 - 0.40) * k / 8) for k in range(1, 8)] + line[-1:]
    trims.tube([p.map(a, z, -0.02) for a, z in line], tube + 0.004, "dress" if end else "roll", 24)
    whole = arch(s, F0, 2 * (r + tube), spring - F0, 40)
    f.relief.append(whole)
    outer = pointed(s, foot, hood, high, 0.62)
    f.relief.append(outer.buffer(0.012))
    fillet = pointed(s, foot, hood - 0.07, high - 0.085, 0.62)
    core = arch(s, F0, 2 * (r + tube * 0.75), spring - F0, 40)
    flat(trims, p, outer.difference(fillet).difference(core), 0.13, -0.02, "dress" if end else "trim")
    flat(trims, p, outer.difference(fillet).difference(core).buffer(-0.02), 0.15, 0.12, "dress" if end else "trim")
    body = fillet.difference(core).intersection(box(-9, foot, 99, 99))
    flat(trims, p, body, 0.04, -0.02, "channel")
    n = 11
    for k in range(n):
        t0, t1 = (radians(-4 + 188 * (k + j) / n) for j in (0, 1))
        w = Polygon([(s, spring)] + [(s + 9 * cos(t), spring + 9 * sin(t)) for t in (t0, (t0 + t1) / 2, t1)])
        for q in pieces(body.intersection(w).buffer(-0.007, join_style=2)):
            if q.area > 0.003:
                flat(trims, p, q, 0.082, 0.0, "trim")
    for k in (-1, 1):
        q = s + k * (hood - 0.12)
        for w, lo, hi, d in ((0.20, 0.0, 0.07, 0.19), (0.16, -0.07, 0.0, 0.15), (0.12, -0.14, -0.07, 0.10)):
            trims.block(p, q - w, q + w, foot + lo, foot + hi, d, -0.02, "dress" if end else "trim")
        f.relief.append(box(q - 0.21, foot - 0.15, q + 0.21, foot + 0.08))
        # The moulding stands on a plain block in the plinth.
        a, c = sorted((s + k * (half - 0.008), s + k * (r + tube + 0.10)))
        trims.block(p, a, c, 0.0, 1.13, tube + 0.07, -T + 0.12, "trim")
        trims.block(p, a, c, 1.131, 1.17, tube + 0.035, -T + 0.14, "dress" if end else "roll")
    # Frame, fanlight and two leaves of four raised panels.
    d = -0.36
    flat(wood, p, arch(s, F0, 2 * half, spring - F0, 32).difference(arch(s, F0, 2 * half - 0.12, spring - F0 , 32)), d + 0.05, d - 0.05, "door")
    flat(wood, p, box(s - half + 0.06, spring - 0.09, s + half - 0.06, spring + 0.02), d + 0.06, d - 0.05, "door")
    fan(wood, panes, p, s, spring + 0.02, half - 0.065, d, 9 if not end else 8, mat="door")
    h = spring - 0.09 - F0
    for k in (-1, 1):
        a, c = sorted((s + k * 0.002, s + k * (half - 0.062)))
        rows = 5 if not end else 4
        cols = (0.27, 0.73) if not end else (0.5,)
        wide = 0.34 if not end else 0.66
        panels = [(x, (j + 0.55) / (rows + 0.1) + 0.02, wide, 0.72 / rows) for x in cols for j in range(rows)]
        q, u, v, e = p, a, c, d
        if opened:
            q = swung(p, s + k * (half - 0.062), -k * (c - a), opened, d)
            u, v, e = 0.003, q.length, 0.0
        door_leaf(wood, q, u, v, F0 + 0.01, spring - 0.093, e, panels, thick=0.06)
        flat(iron, q, box(u + 0.02, F0 + 0.02, v - 0.02, F0 + 0.20), e + 0.034, e + 0.029, "brass")
    if opened:
        return
    flat(wood, p, box(s - 0.03, F0 + 0.02, s + 0.03, spring - 0.10), d + 0.045, d + 0.028, "door")
    handle(iron, p, s + 0.10, F0 + 1.08, d + 0.031, 1)
    iron.turned(*p.map(s - 0.10, 0, d + 0.07).to_2d(), [(0, F0 + 1.05), (0.028, F0 + 1.06), (0.034, F0 + 1.08), (0.028, F0 + 1.10), (0, F0 + 1.11)], "brass", 16)


def steps(b, f, s, top, count, tread, half, mat="grey"):
    """Steps on three sides of a landing, each tread with a rounded nose."""
    rise = top / count
    for k in range(count):
        z = top - rise * k
        w, out = half + tread * k, 0.62 + tread * k
        for lo, hi, g in ((z - rise - 0.02, z - 0.045, 0.0), (z - 0.0449, z, 0.022)):
            b.block(f.path, s - w - g, s + w + g, lo, hi, out + g, 0.0, mat)


def pipe(iron, trims, path, s, top, foot=0.55):
    """A square painted downpipe with a flared head, as photographed on the end walls."""
    z = top
    for lo, hi, w, d in ((z - 0.34, z - 0.22, 0.085, 0.15), (z - 0.22, z - 0.05, 0.11, 0.19), (z - 0.05, z, 0.13, 0.21)):
        trims.block(path, s - w, s + w, lo, hi, d, 0.0, "dress")
    trims.block(path, s - 0.065, s + 0.065, 1.15, z - 0.34, 0.137, 0.0, "dress")
    iron.tube([path.map(s, 1.2, 0.07), path.map(s, 0.30, 0.13), path.map(s, 0.16, 0.24)], 0.05, "dress", 12)
    k = 2.2
    while k < z - 0.6:
        trims.block(path, s - 0.085, s + 0.085, k, k + 0.04, 0.150, 0.0, "dress")
        k += 1.9


def show_present(on=True):
    """Swap the lost second storey for the roof storey that stands today."""
    for o in bpy.data.objects:
        if o.name.startswith("Lost • "):
            o.hide_render = o.hide_viewport = on
        if o.name.startswith("Later • "):
            o.hide_render = o.hide_viewport = not on


def build(key="barracks"):
    group = bpy.data.collections.new("Caserma Marinai")
    bpy.context.scene.collection.children.link(group)
    mats = palette()
    names = dict(walls=("walls", 0.010), trims=("dressings", 0.004), wood=("joinery", 0.002), panes=("glazing", 0), iron=("ironwork", 0), inner=("interior", 0.004))
    main = {k: Body("Barracks " + n, group, v) for k, (n, v) in names.items()}
    lost = {k: Body("Lost • Second storey " + n, group, v) for k, (n, v) in names.items()}
    floors = Body("Barracks floors and roofs", group, 0.005)
    base = Body("Barracks plinth", group)
    ground = Body("Barracks steps and forecourt", group, 0.006)
    rnd = random.Random(1929)

    ring = RING
    around = Path.poly(ring, closed=True)
    F = [Face(a, c, s) for a, c, s in zip(ring, ring[1:] + ring[:1], around.at)]
    west, wing_w, centre, wing_e, east, rear_e, rear, rear_w = (F[i] for i in (0, 1, 3, 5, 6, 7, 9, 11))

    # Windows, all measured on the photographs.
    W, C = wing_w.path.length / 2, centre.path.length / 2
    three, ones = (-1.29, 0, 1.29), (3.80, 6.92, 10.0, 13.08)
    for level in (0, 1):
        for f in (wing_w, wing_e, rear_e, rear_w):
            dressing(f, main, [W + q for q in three], SILL[level], GROUP, level, rnd)
            for q in (-5.08, 5.08):
                if level or f in (wing_w, wing_e):
                    dressing(f, main, [W + q], SILL[level], SINGLE, level, rnd)
        for q in ones:
            for k in (-1, 1):
                dressing(centre, main, [C + k * q], SILL[level], SINGLE, level, rnd)
        for q in PAIRS:
            if level or abs(q) != 4.85:
                dressing(rear, main, [C + q - 0.69, C + q + 0.69], SILL[level], GROUP, level, rnd)
    dressing(centre, main, [C - 0.67, C + 0.67], SILL[1], GROUP, 1, rnd)
    E = DEEP / 2
    for f in (west, east):
        dressing(f, main, [E - 0.645, E + 0.645], SILL[1], GROUP, 1, rnd)
        for q in (-4.75, 4.75):
            dressing(f, main, [E + q], SILL[0], SINGLE, 0, rnd)
    portal(centre, main, C, 1.165, 3.71, 0.245, 2.04, 3.75, 2.47)
    for f in (west, east):
        portal(f, main, E, 0.575, 3.72, 0.13, 1.13, 3.60, 1.72, end=True, opened=0)
    back = [(rear, C - 4.85), (rear, C + 4.85)] + [(f, W + q) for f in (rear_e, rear_w) for q in (-5.08, 5.08)]
    for f, q in back:
        portal(f, main, q, 0.575, 3.72, 0.13, 1.13, 3.60, 1.72, end=True, opened=0)

    # The wall itself, up to the frieze of the wings and the string under the second storey.
    holes = [affinity.translate(h, f.start, 0) for f in F for h in f.holes]
    low, tall = 11.42, WING - 0.15
    top = [(0, tall), (F[2].start, tall), (F[2].start, low), (F[5].start, low), (F[5].start, tall), (F[8].start, tall), (F[8].start, low), (F[10].start, low), (F[10].start, tall), (around.length, tall)]
    main["walls"].wall(around, T, 0.0, top, holes, back="inside", cap="wall")

    # Channelled ground floor: bands 18 mm proud, with sunk joints between them, carried round every corner.
    joints = [1.83 + 0.49 * k for k in range(9)]
    clear = unary_union([affinity.translate(q, f.start, 0) for f in F for q in f.relief + f.holes])
    for a, c in zip([1.12] + joints, joints + [STRING + 0.02]):
        for q in pieces(box(0, a + (0.014 if a > 1.2 else 0), around.length, c - 0.014).difference(clear)):
            if q.area > 0.01:
                main["walls"].panel(around, q, 0.018, -0.01, "wall", "wall", "channel", "channel")
    for z in joints:
        flat(main["walls"], around, box(0, z - 0.0141, around.length, z + 0.0141).difference(clear), 0.004, -0.01, "channel")

    # Plinth, string course, frieze, cornice and downpipes. Outer corners have a smooth pier.
    turns, arm = {0, 1, 2, 5, 6, 7, 8, 11}, 0.52
    breaks = []
    for i, f in enumerate(F):
        L = f.path.length
        a, c = (arm if i in turns else 0.0), (arm if (i + 1) % len(F) in turns else 0.0)
        gap = [(C - 1.80, C + 1.80)] if f is centre else [(E - 0.95, E + 0.95)] if f in (west, east) else sorted((q - 0.95, q + 0.95) for g, q in back if g is f)
        breaks += [(f.start + q0, f.start + q1) for q0, q1 in gap]
        marks = [a] + [q for g in gap for q in g] + [L - c]
        for s0, s1 in zip(marks[::2], marks[1::2]):
            plinth(base, f, s0, s1, rnd)
    for i in turns:
        (ax, ay), (x, y), (bx, by) = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
        la, lb = hypot(x - ax, y - ay), hypot(bx - x, by - y)
        ta, tb = min(arm, la) / la, min(arm, lb) / lb
        p = Path.poly([(x + (ax - x) * ta, y + (ay - y) * ta), (x, y), (x + (bx - x) * tb, y + (by - y) * tb)])
        main["trims"].block(p, 0, p.length, -0.05, 0.969, 0.075, -0.02, "trim")
    edges = [0.0] + [q for g in sorted(breaks) for q in g] + [around.length]
    for s0, s1 in zip(edges[::2], edges[1::2]):
        main["trims"].profile(around, [(-0.02, 0.97), (0.10, 0.97), (0.12, 1.0), (0.12, 1.06), (0.085, 1.10), (0.03, 1.125), (-0.02, 1.13)], "trim", s0, s1)
    main["trims"].profile(around, [(-0.02, STRING), (0.055, STRING), (0.06, STRING + 0.05), (0.095, STRING + 0.075), (0.125, STRING + 0.085), (0.125, STRING + 0.15), (0.05, STRING + 0.175), (-0.02, STRING + 0.185)], "trim")
    for pts in ([(-X1, DEEP), (-X0, DEEP), (-X0, 0), (-X1, 0)], [(X1, 0), (X0, 0), (X0, DEEP), (X1, DEEP)]):
        p = Path.poly(pts)
        for i in range(3):
            n = 31
            frieze(main["trims"], p, 11.44, WING, n, p.at[i], p.at[i + 1])
    sides = [(-X1, 0, SET), (X1, 0, SET)]
    for x, y0, y1 in sides:
        k = -1 if x < 0 else 1
        p = Path.poly([(x, y0), (x, y1)] if k < 0 else [(x, y1), (x, y0)])
        cornice(main["trims"], p, WING)
    for f in (west, east):
        for q in (1.75, DEEP - 1.75):
            pipe(main["iron"], main["trims"], f.path, q, 11.36)
    for q in (0.22, centre.path.length - 0.22):
        pipe(main["iron"], main["trims"], centre.path, q, 11.30)

    # The second storey of the centre, from the 1929 sheet and the parade photograph.
    up = [(-X1, SET), (X1, SET), (X1, BACK), (-X1, BACK)]
    high = Path.poly(up, closed=True)
    H = [Face(a, c, s) for a, c, s in zip(up, up[1:] + up[:1], high.at)]
    for q in ones:
        for k in (-1, 1):
            dressing(H[0], lost, [C + k * q], SILL[2], SINGLE, 2, rnd, clear=True)
    dressing(H[0], lost, [C - 0.67, C + 0.67], SILL[2], GROUP, 2, rnd)
    for q in PAIRS:
        dressing(H[2], lost, [C + q - 0.69, C + q + 0.69], SILL[2], GROUP, 2, rnd)
    # Three vent pipes behind the parapet, near the north-west corner.
    for x in (-13.6, -14.1, -14.7):
        lost["trims"].turned(x, BACK - 0.30, [(0.062, CROWN - 0.05), (0.062, CROWN + 0.30), (0.085, CROWN + 0.31), (0.085, CROWN + 0.36), (0, CROWN + 0.40)], "roll", 16)
    lost["walls"].wall(high, T, low, CROWN - 0.15, [affinity.translate(h, f.start, 0) for f in H for h in f.holes], back="inside", cap="wall")
    lost["trims"].profile(high, [(-0.02, 11.36), (0.055, 11.36), (0.06, 11.41), (0.095, 11.435), (0.125, 11.445), (0.125, 11.51), (0.05, 11.535), (-0.02, 11.545)], "trim")
    for i, f in enumerate(H):
        frieze(lost["trims"], high, CROWN - 1.11, CROWN, max(2, round(f.path.length / 0.489)), high.at[i], high.at[i + 1])

    interiors(main["inner"], lost["inner"], main["wood"], main["panes"], main["iron"], lost["wood"], floors)
    forecourt(ground, main["wood"], main["iron"], centre, F, west, east, C, E, back)
    present = roof_storey(group, rnd)
    objects = [b.make(mats, 20 if b is base else 32) for b in [*main.values(), *lost.values(), floors, base, ground, present] if b.f]      # the planes of split stone meet in sharp lines
    for o in objects:
        if o.name.startswith("Later • "):
            o.hide_render = o.hide_viewport = True
    return group, mats, objects


def roof_storey(group, rnd):
    """The band and the set-back roof storey seen in the photographs, seven lights grouped 3, 1, 3. Hidden by default."""
    b = Body("Later • Roof storey as it stands", group, 0.006)
    up = Path.poly([(-X1, SET), (X1, SET)])
    b.profile(up, [(-0.4, 11.42), (0.06, 11.42), (0.10, 11.50), (0.10, 11.56), (0.05, 11.60), (0.05, 12.36), (0.20, 12.42), (0.20, 12.55), (-0.4, 12.55)], "trim")
    f = Face((-7.45, 5.0), (7.45, 5.0), 0)
    B = dict(walls=b, trims=b, wood=b, panes=b, iron=b, inner=b)
    for q in (-4.15, 4.15):
        dressing(f, B, [7.45 + q - 1.12, 7.45 + q, 7.45 + q + 1.12], 11.62, GROUP, 2, rnd)
    dressing(f, B, [7.45], 11.62, SINGLE, 2, rnd)
    shell = Path.poly([(-7.45, 5.0), (7.45, 5.0), (7.45, 11.0), (-7.45, 11.0)], closed=True)
    b.wall(shell, 0.4, 11.45, 15.6, f.holes)
    cornice(b, shell, 15.75)
    b.slab(box(-7.0, 5.42, 7.0, 10.58), 15.35, 15.5, "roof", under="inside")
    return b


def interiors(b, up, wood, panes, iron, upwood, floors):
    """The corridor from end to end, rooms on either side of it, and the second-floor sick bay of the 1929 plan."""
    outline = Polygon(RING)
    inside = outline.buffer(-T, join_style=2)
    y0, y1, w = 6.24, 8.84, 0.40
    corridor = box(-X0 + T, y0, X0 - T, y1)
    hall = box(-1.95, SET + T, 1.95, y0 + 0.01)
    divide = lambda cuts, lo, hi: [box(a + 0.1, lo, c - 0.1, hi) for a, c in zip(cuts, cuts[1:])]
    south = [box(-X0, 0, -X0 + 5.0, y0 - w), box(-X0 + 5.2, 0, -X1 - 0.3, y0 - w)] + divide([-X1 - 0.2, -8.45, -2.15], 0, y0 - w) + divide([2.15, 8.45, X1 + 0.2], 0, y0 - w) + [box(X1 + 0.3, 0, X0 - 5.2, y0 - w), box(X0 - 5.0, 0, X0, y0 - w)]
    north = divide([-X0 - 1, -20.2, -X1, -9.2, -2.3, 2.3, 9.2, X1, 20.2, X0 + 1], y1 + w, 20)
    clip = lambda rooms: [r.intersection(inside) for r in rooms]
    south, north = clip(south), clip(north)
    doors = []
    way = lambda x, y: box(x - 0.52, y - 0.05, x + 0.52, y + w + 0.05)
    at_s, at_n = [-27.6, -20.5, -12.0, -5.2, 5.2, 12.0, 20.5, 27.6], [-26.0, -18.6, -12.4, -3.2, 3.2, 12.4, 18.6, 26.0]
    doors = [way(x, y0 - w) for x in at_s] + [way(x, y1) for x in at_n]
    poche(b, inside, [corridor, hall] + south + north, doors, F0, C0, 3.42)
    poche(b, inside, [corridor, box(-2.05, SET + T, 2.05, y0 - w)] + south + north, doors + [way(0.0, y0 - w)], F1, C1, F1 + 2.7)
    floors.slab(inside.buffer(0.001), 0.3, F0 - 0.004, "hall")
    field = unary_union([corridor.buffer(-0.40, join_style=2), hall.buffer(-0.40, join_style=2).union(box(-1.55, 4.5, 1.55, y0 + 0.45))])
    tiled = unary_union([corridor, hall, box(-1.16, SET + 0.2, 1.16, SET + T + 0.01), box(-X0 + 0.2, 6.97, X0 - 0.2, 8.10)] + doors)
    floors.slab(field, F0 - 0.004, F0, "hall")
    floors.slab(tiled.difference(field), F0 - 0.004, F0, "border")
    floors.slab(inside.buffer(0.001), C0, F1, "hall", under="inside")
    floors.slab(inside.buffer(0.001), C1, 11.40, "roof", under="inside")
    for k in (-1, 1):
        a, c = sorted((k * (X1 + 0.02), k * (X0 - 0.42)))
        floors.slab(box(a, 0.42, c, DEEP - 0.42), 11.41, 11.95, "roof")
    # Corridor ceiling beams, dado, skirting and the doors, most of them standing open.
    for x in (-24.0, -15.6, -8.45, -2.15, 2.15, 8.45, 15.6, 24.0):
        b.slab(box(x - 0.17, y0 + 0.001, x + 0.17, y1 - 0.001), C0 - 0.38, C0 - 0.001, "inside")
    lengths = {}
    for side, xs, y in ((-1, at_s, y0), (1, at_n, y1)):
        p = Path.poly([(-X0 + T, y), (X0 - T, y)] if side > 0 else [(X0 - T, y), (-X0 + T, y)])
        total = p.length
        pos = lambda x: x + X0 - T if side > 0 else X0 - T - x
        gaps = sorted([(pos(x) - 0.62, pos(x) + 0.62) for x in xs] + ([(pos(1.95), pos(-1.95))] if side < 0 else []))
        edges = [0] + [q for g in gaps for q in g] + [total]
        for a, c in zip(edges[::2], edges[1::2]):
            b.block(p, a, c, F0 + 0.16, F0 + 1.45, 0.004, -0.02, "dado")
            b.block(p, a, c, F0 + 1.45, F0 + 1.485, 0.005, -0.02, "stripe")
            b.block(p, a, c, F0, F0 + 0.16, 0.016, -0.02, "border")
        rnd = random.Random(side + 5)
        for x in xs:
            s = pos(x)
            hole = box(s - 0.52, F0, s + 0.52, 3.42)
            flat(wood, p, box(s - 0.61, F0, s + 0.61, 3.51).difference(hole.buffer(-0.004, join_style=2)), 0.022, -0.02, "door")
            flat(wood, p, hole.difference(unary_union([box(s - 0.48, F0, s + 0.48, F0 + 2.12), box(s - 0.48, F0 + 2.18, s + 0.48, 3.38)])), -0.02, -0.12, "door")
            leaf(wood, panes, p, s - 0.478, s + 0.478, F0 + 2.182, 3.378, -0.07, 1, 3, stile=0.045, foot=0.045, mat="door")
            turn = rnd.choice([84, 97, 90, 76, 88] if side < 0 else [0, 84, 97, 90, 0, 76])
            panels = [(0.5, 0.16, 0.66, 0.20), (0.5, 0.45, 0.66, 0.28), (0.5, 0.80, 0.66, 0.28)]
            if turn:
                q = swung(p, s - 0.475, 0.95, turn, -0.09)
                door_leaf(wood, q, 0.002, q.length, F0 + 0.01, F0 + 2.115, 0.0, panels)
                handle(iron, q, q.length - 0.07, F0 + 1.03, 0.026, -1)
            else:
                door_leaf(wood, p, s - 0.476, s + 0.476, F0 + 0.01, F0 + 2.115, -0.075, panels)
                handle(iron, p, s + 0.41, F0 + 1.03, -0.049, -1)
    for x in (-27.0, -19.8, -12.0, -5.3, 0.0, 5.3, 12.0, 19.8, 27.0):
        globe(b, x, (y0 + y1) / 2, C0, 1.25, 0.16)
    # Benches and coat pegs along the south wall.
    for x in (8.8, -9.0, 16.2, -16.6):
        n = Path.poly([(x + 1.0, y0), (x - 1.0, y0)])
        for z, d0, d1 in ((0.43, 0.42, 0.02),):
            for k in range(4):
                b.block(n, 0, 2.0, F0 + z, F0 + z + 0.028, 0.03 + 0.10 * k + 0.092, 0.03 + 0.10 * k, "oak")
        for s in (0.12, 1.80):
            b.block(n, s, s + 0.06, F0, F0 + 0.43, 0.40, 0.05, "oak")
        b.block(n, 0, 2.0, F0 + 1.72, F0 + 1.82, 0.028, 0, "oak")
        for k in range(7):
            s = 0.16 + 0.28 * k
            b.tube([n.map(s, F0 + 1.77, 0.02), n.map(s, F0 + 1.77, 0.09), n.map(s, F0 + 1.80, 0.12)], 0.011, "oak", 8)
    # Rooms that show through open doors and windows.
    arredi.barracks(b.collection, F0, y0, y1, (8.8, -9.0, 16.2, -16.6), [(x, 3.15, 180) for x in (-12.4, -5.0, 5.6, 12.6)])
    for x in (-12.4, -5.0, 5.6, 12.6):
        globe(b, x, 3.7, C0, 1.3, 0.14)
        globe(b, x, 11.6, C0, 1.3, 0.14)
    for x in (-23.0, 23.0):
        for y in (3.0, 12.0):
            globe(b, x, y, C0, 1.3, 0.14)
            globe(b, x, y, C1, 1.3, 0.14)
    for x in (-12, -5.2, 5.2, 12):
        globe(b, x, 3.7, C1, 1.3, 0.14)

    # Second floor: the sick bay in front of the corridor, set out as the sheet of 1929 draws it. Its beds are 77 cm wide and stand 1.264 m from
    # middle to middle, so half a metre lies between them, as the Enciclopedia Italiana gives it for barracks (s.v. Caserma, 1931).
    deck = box(-X1, SET, X1, BACK).buffer(-T, join_style=2)
    ward, alcove = box(-11.98, 0, -2.13, y0 - w), box(-1.79, 0, 1.88, y0 - w)
    front = [box(-99, 0, -13.45, y0 - w), box(-13.25, 0, -12.18, y0 - w), ward, alcove, box(2.25, 0, 8.45, y0 - w), box(8.65, 0, 99, y0 - w)]
    rest = [box(a + 0.1, y1 + w, c - 0.1, 99) for a, c in zip([-99, -9.2, -3.0, 3.0, 9.2], [-9.2, -3.0, 3.0, 9.2, 99])]
    across = box(-99, y0, 99, y1)
    gate = box(-2.18, 1.86, -1.74, 2.96)
    ways = [way(x, y0 - w) for x in (-14.25, -12.72, -10.81, -0.98, 5.2, 12.0)] + [way(x, y1) for x in (-12.4, -6.0, 0.0, 6.0, 12.4)] + [gate]
    poche(up, deck, [r.intersection(deck) for r in front + rest + [across]], ways, F2, C2, F2 + 2.65)
    up.slab(deck.buffer(0.001), 11.405, F2 - 0.02, "inside")
    # Cement tiles with a dark margin, as in the corridor below. Tiles upstairs are inferred.
    x0, x1 = -X1 + T, X1 - T
    middle = unary_union([box(a, SET + T, c, y0 - w).buffer(-0.40, join_style=2) for a, c in ((-11.98, -2.13), (-1.79, 1.88))])
    up.slab(box(x0, SET + T, x1, BACK - T).difference(middle.buffer(0.20, join_style=2)), F2 - 0.02, F2, "hall")
    up.slab(middle.buffer(0.20, join_style=2).difference(middle), F2 - 0.02, F2, "border")
    up.slab(middle, F2 - 0.02, F2, "hall")
    up.slab(deck.buffer(0.001), C2, 16.35, "roof", under="inside")
    for x in (-8.60, -5.36, 4.0, 9.0):
        up.slab(box(x - 0.15, SET + T + 0.001, x + 0.15, y0 - w - 0.001), C2 - 0.30, C2 - 0.001, "inside")

    # Oil paint to the height of a shoulder with a dark line over it, and a skirting, on every wall that has no window.
    def lined(points, gaps=()):
        q = Path.poly(points)
        edges = [0] + [e for g in gaps for e in g] + [q.length]
        for a, c in zip(edges[::2], edges[1::2]):
            up.block(q, a, c, F2 + 0.14, F2 + 1.40, 0.004, -0.02, "dado")
            up.block(q, a, c, F2 + 1.40, F2 + 1.43, 0.005, -0.02, "stripe")
            up.block(q, a, c, F2, F2 + 0.14, 0.018, -0.02, "border")
        return q
    top, sill = y0 - w, SET + T
    for a, c in ((-11.98, -2.13), (-1.79, 1.88)):                # the window wall: the paint runs on under the sills and up between the windows
        q = Path.poly([(c, sill), (a, sill)])
        seen = [(c - x, r) for x, r in [(k * v, SINGLE) for v in (3.80, 6.92, 10.0) for k in (-1, 1)] + [(-0.67, GROUP), (0.67, GROUP)] if a < x < c]
        holes = unary_union([box(s - r, SILL[2] - 0.035, s + r, 99) for s, r in seen])
        flat(up, q, box(0, F2 + 0.14, c - a, F2 + 1.40).difference(holes), 0.004, -0.02, "dado")
        flat(up, q, box(0, F2 + 1.40, c - a, F2 + 1.43).difference(holes), 0.005, -0.02, "stripe")
        up.block(q, 0, c - a, F2, F2 + 0.14, 0.018, -0.02, "border")
        for s, r in seen:
            up.block(q, s - r - 0.05, s + r + 0.05, SILL[2] - 0.035, SILL[2] - 0.001, 0.045, -0.10, "ball")
    for a, c, x in ((-11.98, -2.13, -10.81), (-1.79, 1.88, -0.98)):
        s = x - a
        heads = lined([(a, top), (c, top)], [(s - 0.60, s + 0.60)])
        flat(upwood, heads, box(s - 0.60, F2, s + 0.60, F2 + 2.74).difference(box(s - 0.516, F2 - 1, s + 0.516, F2 + 2.646)), 0.022, -0.02, "door")
        door_leaf(upwood, heads, s - 0.515, s + 0.515, F2 + 0.01, F2 + 2.645, -0.05, [(0.5, 0.15, 0.66, 0.18), (0.5, 0.42, 0.66, 0.26), (0.5, 0.77, 0.66, 0.34)])
        handle(up, heads, s + 0.44, F2 + 1.03, -0.024, -1)
    lined([(-11.98, sill), (-11.98, top)])
    lined([(-2.13, top), (-2.13, sill)], [(top - gate.bounds[3], top - gate.bounds[1])])
    lined([(-1.79, sill), (-1.79, top)], [(gate.bounds[1] - sill, gate.bounds[3] - sill)])
    lined([(1.88, top), (1.88, sill)])
    # Six beds in the row, one by itself behind a screen, three in the alcove.
    beds = [(-9.26 + 1.264 * k, top - 0.09, 180) for k in range(6)] + [(-11.98 + 0.09, sill + 0.80, -90)] + [(1.88 - 0.09, top - 0.95 - 1.20 * k, 90) for k in range(3)]
    for k, (x, y, turn) in enumerate(beds):
        bed(up, x, y, F2, turn, k, "cover", 0.77, 1.88, "bed", "blanket")
    arredi.ward(up.collection, F2, beds, top, sill)
    for x in (-8.60 + 1.62, -3.75, 0.05):
        globe(up, x, 3.6, C2, 1.35, 0.15)


def forecourt(b, wood, iron, centre, F, west, east, C, E, back):
    """Steps, stone balls, the paved strip and the signal mast."""
    steps(b, centre, C, F0 - 0.002, 5, 0.31, 2.35)
    for f in (west, east):
        steps(b, f, E, F0 - 0.002, 4, 0.31, 1.25)
    for f, q in back:
        steps(b, f, q, F0 - 0.002, 4, 0.31, 1.25)
    for k in (-1, 1):
        x, y, r, z = k * 2.05, SET - 0.40, 0.29, F0
        b.turned(x, y, [(0, z - 0.004), (0.20, z - 0.004), (0.20, z + 0.05), (0.13, z + 0.075)] + [(r * sin(t), z + 0.05 + r - r * cos(t)) for t in (pi * (0.14 + 0.86 * j / 18) for j in range(19))], "ball", 40)
    ring = Polygon(RING)
    walk = box(-X0 - 2, -2, X0 + 2, DEEP + 2).difference(ring.buffer(0.03, join_style=2)).difference(box(-X1 + 1.97, -3, X1 - 1.97, SET - 2))
    walk = walk.union(box(-4.2, -7.4, 4.2, -1.9)).difference(ring.buffer(0.03, join_style=2))
    clear = unary_union([box(-3.65, SET - 1.92, 3.65, SET + 1)] + [box(k * (X0 + 0.8) - 0.85, E - 2.25, k * (X0 + 0.8) + 0.85, E + 2.25) for k in (-1, 1)] + [Polygon([(o.x + s, o.y + t) for s, t in ((-2.25, -0.3), (2.25, -0.3), (2.25, 1.62), (-2.25, 1.62))]) for o in (f.path.map(q, 0, 0) for f, q in back)])
    inside = walk.buffer(-0.15, join_style=2).union(walk.intersection(ring.buffer(0.3, join_style=2))).intersection(walk)
    b.slab(walk.difference(inside), -0.15, 0.09, "kerb")
    b.slab(inside, -0.15, 0.066, "joint")
    size, x0, y0 = 0.60, -34, -8
    for i in range(int(68 / size)):
        for j in range(int(26 / size)):
            q = box(x0 + size * i + 0.004, y0 + size * j + 0.004, x0 + size * (i + 1) - 0.004, y0 + size * (j + 1) - 0.004)
            for p in pieces(q.intersection(inside)):
                if p.area > 0.01 and not clear.contains(p):
                    b.slab(p, 0.0, 0.082 + 0.0015 * ((i * 7 + j * 13) % 3 - 1), "pave")
    # The flagstaff on the roof, over the door: a cement foot on the screed, an iron shoe, a painted pole with a button and a halyard.
    x, y, _, head = ROOF_STAFF
    b.slab(box(x - 0.34, y - 0.34, x + 0.34, y + 0.34), 16.34, 16.72, "kerb")
    b.slab(box(x - 0.26, y - 0.26, x + 0.26, y + 0.26), 16.721, 16.86, "kerb")
    iron.turned(x, y, [(0, 16.85), (0.095, 16.85), (0.095, 16.88), (0.066, 16.90), (0.066, 17.20), (0.05, 17.20)], "iron", 20)
    wood.turned(x, y, [(0.052, 16.88), (0.050, 18.6), (0.032, head), (0, head)], "mast", 18)
    iron.turned(x, y, [(0, head), (0.062, head + 0.005), (0.062, head + 0.045), (0.02, head + 0.075), (0, head + 0.08)], "brass", 18)
    iron.tube([(x + 0.058, y - 0.02, head + 0.01), (x + 0.075, y - 0.03, 20.1), (x + 0.062, y - 0.02, 17.35)], 0.004, "rope", 5)
    # The mast: a lower mast, a topmast and one yard, with stays and halyards.
    x, y = 7.4, -4.9
    b.slab(box(x - 0.55, y - 0.55, x + 0.55, y + 0.55), -0.1, 0.28, "kerb")
    b.slab(box(x - 0.40, y - 0.40, x + 0.40, y + 0.40), 0.281, 0.50, "kerb")
    wood.turned(x, y, [(0.13, 0.50), (0.13, 0.9), (0.11, 0.95), (0.095, 7.4), (0.09, 7.5)], "mast", 24)
    wood.turned(x, y, [(0, 7.35), (0.14, 7.35), (0.14, 7.42), (0, 7.42)], "iron", 24)
    wood.turned(x + 0.15, y, [(0, 6.6), (0.06, 6.62), (0.055, 9.5), (0.035, 13.6), (0, 13.62)], "mast", 18)
    iron.turned(x + 0.15, y, [(0, 13.6), (0.09, 13.61), (0.09, 13.66), (0.02, 13.70), (0, 13.70)], "brass", 18)
    wood.tube([(x - 2.0, y - 0.08, 10.2), (x - 1.0, y - 0.08, 10.2), (x + 1.3, y - 0.08, 10.2), (x + 2.3, y - 0.08, 10.2)], 0.036, "mast", 12)
    for dx in (-1.9, 2.2):
        iron.tube([(x + dx, y - 0.08, 10.17), (x + dx * 0.12, y - 0.13, 1.2)], 0.004, "rope", 5)
        iron.tube([(x + dx, y - 0.08, 10.2), (x + 0.15, y, 12.0)], 0.005, "iron", 5)
    # Three stays of wire. Each comes down to a bottle screw, and that to a ring in a block of cement.
    for dx, dy in ((-1.45, 1.35), (1.75, 1.35), (0.2, -2.3)):
        a, e = Vector((x + 0.13, y, 9.4)), Vector((x + dx, y + dy, 0.16))
        way = (e - a).normalized()
        iron.tube([a, e - way * 0.55], 0.005, "iron", 6)
        iron.tube([e - way * 0.56, e - way * 0.40], 0.008, "iron", 8)
        iron.tube([e - way * 0.42, e - way * 0.18], 0.017, "iron", 10)
        iron.tube([e - way * 0.20, e - way * 0.03], 0.008, "iron", 8)
        iron.tube([e + Vector((0.042 * cos(q), 0, 0.042 * sin(q) - 0.01)) for q in (pi * k / 6 for k in range(13))], 0.008, "iron", 6)
        b.slab(box(e.x - 0.19, e.y - 0.19, e.x + 0.19, e.y + 0.19), -0.15, 0.10, "kerb")
