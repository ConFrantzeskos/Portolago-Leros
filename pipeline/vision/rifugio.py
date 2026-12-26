"""The rock shelter of the naval hospital at Gonià, fitted out as an underground hospital in 1943, as it stood in that autumn.

Local axes: the mouth is at (0, 0), x runs across the gallery, y into the hill. z = 0 is the floor.

What governs each part
- Section, doors, tiles, floor, cupboards, cables and operating table: the five photographs published by The Leros Way in 2023, measured off the
  20 cm wall tiles. They are for measuring only and are not shown. Gallery and operating room 2.40 m wide, walls upright to 1.50 m, a flattened
  vault over them, crown at 2.43 in the gallery and 2.15 in the room. White tiles seven rows high over a dark red skirting. Red tiles on the floor.
  Cupboards let into the walls in blue-green frames. A door of two leaves, 0.97 by 1.90, with a round hole 0.30 across in the wall beside it.
- Three mouths and an escape shaft, about 150 m in all, steel doors against gas a few metres in, concrete troughs with taps along the wall, a
  trough in the floor for shoes before the operating room, 150 double wooden bunks put together in November 1943, wood, brick and concrete, never
  finished: the article with those photographs. The navy's history (USMM XVI, pp. 320 and 328) has the length, the lining of tiles and timber, and
  Captain Pasquale Morello, who began the fitting out early in 1943.

(inferred) How the parts follow one another along the gallery. The bunks along both walls: 150 of them, 1.9 m long, head to foot on both sides, fill
150 m of gallery and hold the 300 that the article gives. Their joinery, bedding, the lamps, the look of the steel door and every colour that the
photographs do not show. The unlined side gallery on timber props stands for the part that was never finished.
"""

from math import cos, pi, radians, sin
from pathlib import Path as File
import random
import sys

sys.path.insert(0, str(File(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from shapely.geometry import Polygon, box

from kit import Body, Path, triangles
from life import Kit, canvas, dull, enamel, fillet, iron, metal
import arredi
import materials as M
import rooms as R

HALF, SPRING, CROWN, LOW_CROWN = 1.20, 1.50, 2.43, 2.15
GAS, WARD, TAPS, SHOES, SIDE, DOOR, ROOM = 5.6, (7.2, 23.4), (25.0, 27.4), (28.6, 29.7), (30.3, 31.5), 33.0, 37.45
LEFT, RIGHT, WALL = ((-9.0, -3.7), (-1.02, 0.0)), ((1.02, 0.0), (9.0, 0.0)), 1.90       # the walls that hold the slope, one on each side of the mouth
SITES = {"rifugio": dict(site="20b", sheet=(0, 0), grid=(2189.9, -3689.2), turn=28.4, level=12.64, street=[(-9, -7.5), (9, -6.5), (9, 0), (-9, -3.7)],
                         terrace=[([(-9.0, -3.45), (-1.02, 0.25), (9.0, 0.25), (9.0, -6.5), (-9.0, -7.5)], -0.01)],
                         over=[[(-10.5, -4.2, 1.80), (-1.02, 0.25, 1.80), (-1.02, 8.0, 4.70), (-10.5, 7.0, 5.99)], [(-1.02, 0.25, 1.80), (10.5, 0.25, 1.80), (10.5, 8.0, 4.70), (-1.02, 8.0, 4.70)],
                               [(-2.3, 0.26, 2.95), (2.3, 0.26, 2.95), (2.3, 3.6, 4.0), (-2.3, 3.6, 4.0)]])}
AUTUMN = dict(day="1943-11-10", hour=11.0, sky="blue", lamps=1.0)
VIEWS = dict(
    ward=dict(at=(0.10, 6.6, 1.58), to=(-0.05, 18.0, 1.32), lens=26, **AUTUMN),
    bunk=dict(at=(0.42, 9.2, 1.45), to=(-0.95, 11.6, 0.95), lens=32, **AUTUMN),
    taps=dict(at=(0.80, 23.9, 1.52), to=(-0.75, 27.2, 0.98), lens=28, **AUTUMN),
    door=dict(at=(0.10, 27.3, 1.90), to=(-0.02, 33.0, 1.32), lens=25, **AUTUMN),
    table=dict(at=(0.10, 33.45, 1.50), to=(0.02, 37.4, 1.12), lens=24, **AUTUMN),
    out=dict(at=(0.25, 5.2, 1.55), to=(0.0, 0.0, 1.35), lens=30, **AUTUMN),
    mouth=dict(at=(4.4, -8.2, 1.60), to=(-0.5, 0.2, 1.62), lens=30, day="1943-11-10", hour=13.4, sky="blue", lamps=1.0),
    step=dict(at=(0.9, -3.6, 1.55), to=(-0.05, 1.5, 1.30), lens=30, day="1943-11-10", hour=13.4, sky="blue", lamps=1.0),
)


def section(crown, half=HALF, grow=0.0, n=30, low=0.0):
    """The outline of the gallery, from the foot of the left wall over the crown to the foot of the right one: (x, z)."""
    a = np.linspace(pi, 0, n)
    left = [(-half - grow, z) for z in np.linspace(low, SPRING, 9)[:-1]]
    return left + [((half + grow) * cos(t), SPRING + (crown - SPRING + grow) * sin(t)) for t in a] + [(-x, z) for x, z in left[::-1]]


def uneven(x, y, z, much=0.007):
    """How far a hand-laid coat of lime stands off the true line."""
    return much * (sin(1.9 * y + 2.2 * z + 0.7) + 0.8 * sin(3.7 * y - 4.1 * x + 1.1) + 0.6 * sin(6.3 * z + 1.3 * y) + 0.35 * sin(11.0 * y + 7.0 * x))


def lining(k, y0, y1, crown, look, low=0.0, gaps=(), much=0.007, step=0.14):
    """Walls and vault from y0 to y1. gaps: (side, from, to, height), openings in a wall."""
    line = section(crown, low=low)
    cuts = sorted({y0, y1, *np.linspace(y0, y1, max(2, int((y1 - y0) / step))), *(q for g in gaps for q in g[1:3])})
    rows = []
    for y in cuts:
        row = []
        for x, z in line:
            d = uneven(x, y, z, much) * min([1.0, *(max(0.0, (max(a - y, y - e, 0) - 0.05) / 0.6) for s, a, e, _ in gaps if s * x > 0)])      # true beside an opening
            n = np.array((x, max(z - SPRING, 0) * 1.4))
            n = n / (np.linalg.norm(n) + 1e-9)
            row.append((x + d * n[0], y, z + d * n[1]))
        rows.append(row)
    rows = np.array(rows)
    faces = []
    for i in range(len(cuts) - 1):
        for j in range(len(line) - 1):
            (xa, za), (xb, zb), m = line[j], line[j + 1], (cuts[i] + cuts[i + 1]) / 2
            if any(s * xa > HALF - 0.01 and s * xb > HALF - 0.01 and a < m < b and (za + zb) / 2 < h for s, a, b, h in gaps):
                continue
            faces.append((i * len(line) + j, (i + 1) * len(line) + j, (i + 1) * len(line) + j + 1, i * len(line) + j + 1))
    k.add(rows.reshape(-1, 3), faces, look)


def across(b, y, crown, holes, face, thick=0.24, way=1, back=None):
    """A wall across the gallery, seen from the mouth's side. holes are shapes in (x, z)."""
    path = Path(("line", (-2.0, y), (2.0, y)))
    move = lambda q: Polygon([(x + 2.0, z) for x, z in q])
    shape = move(section(crown, grow=0.03))
    for h in holes:
        shape = shape.difference(Polygon([(x + 2.0, z) for x, z in h.exterior.coords]))
    shape = shape.segmentize(0.12)              # short edges, or a triangle is lost beside a door
    b.panel(path, shape, 0.0, -thick, face, back or face, face, face)


def door_leaf(k, x, y, w, h, turn, looks, eye=False):
    """One leaf: a frame with a boarded field, hung on its edge at (x, y) and swung by turn. w is negative for a leaf that hangs on its right."""
    m = Matrix.Translation((x, y, 0.012)) @ Matrix.Rotation(radians(turn), 4, "Z")
    s, a = (1 if w > 0 else -1), abs(w)
    paint, dark, brass = looks
    bx = lambda x0, x1, y0, y1, z0, z1, look, r=0.003: k.box(min(s * x0, s * x1), max(s * x0, s * x1), y0, y1, z0, z1, look, r, m)
    for z0, z1 in ((0, 0.17), (0.86, 0.98), (h - 0.11, h)):
        bx(0.10, a - 0.10, -0.022, 0.018, z0, z1, paint)
    for x0 in (0, a - 0.10):
        bx(x0, x0 + 0.10, -0.022, 0.018, 0, h, paint)
    n = 4
    for i in range(n):
        p = (a - 0.2) / n
        for z0, z1 in ((0.165, 0.865), (0.975, 1.30 if eye else h - 0.105), *(((1.62, h - 0.105),) if eye else ())):
            bx(0.10 + i * p + 0.0012, 0.10 + (i + 1) * p - 0.0012, -0.010, 0.006, z0, z1, paint, 0.002)
    if eye:
        for z0, z1 in ((1.295, 1.335), (1.585, 1.625)):
            bx(0.10, a - 0.10, -0.018, 0.014, z0, z1, paint)
        bx(0.10, a - 0.10, -0.003, 0.0, 1.33, 1.59, dark, 0)
    for z in (0.28, 1.62):
        k.turned([(0, -0.055), (0.009, -0.055), (0.009, 0.055), (0, 0.055)], brass, m @ Vector((s * -0.004, -0.024, z)), n=14)
    if s > 0:
        q = lambda *p: tuple(m @ Vector(p))
        k.tube([q(a - 0.05, -0.022, 1.02), q(a - 0.05, -0.062, 1.02), q(a - 0.07, -0.070, 1.02), q(a - 0.165, -0.068, 1.016)], 0.0075, brass, 12)


def gas_door(k, y, looks):
    """A steel door against gas, standing open against the wall: ribs, a rubber edge, four dogs and a round eye. The frame is set in concrete."""
    steel, rubber, bright, pane = looks
    w, h = 1.02, 1.88
    for x0, x1, z0, z1 in ((-w / 2 - 0.07, -w / 2, 0, h + 0.07), (w / 2, w / 2 + 0.07, 0, h + 0.07), (-w / 2 - 0.07, w / 2 + 0.07, h, h + 0.07)):
        k.box(x0, x1, y - 0.035, y + 0.012, z0, z1, steel, 0.003)
    m = Matrix.Translation((w / 2 + 0.01, y - 0.05, 0.02)) @ Matrix.Rotation(radians(97), 4, "Z")
    bx = lambda *a, look=steel, r=0.003: k.box(*a, look, r, m)
    bx(-w, 0, -0.008, 0.0, 0, h)
    for z0, z1 in ((0, 0.05), (0.60, 0.64), (1.22, 1.26), (h - 0.05, h)):
        bx(-w, 0, -0.045, -0.008, z0, z1)
    for x0 in (-w, -0.05):
        bx(x0, x0 + 0.05, -0.045, -0.008, 0.05, h - 0.05)
    edge = [(-w + 0.02, 0.006, 0.02), (-0.02, 0.006, 0.02), (-0.02, 0.006, h - 0.02), (-w + 0.02, 0.006, h - 0.02)]
    k.tube([tuple(m @ Vector(p)) for p in edge], 0.011, rubber, 8, True)
    at = lambda *p: tuple(m @ Vector(p))
    for z in (0.40, 1.46):
        k.tube([at(-w + 0.09, -0.012, z), at(-w + 0.09, -0.080, z)], 0.012, bright, 14)
        k.tube([at(-w + 0.09, -0.076, z), at(-w + 0.15, -0.080, z + 0.05), at(-w + 0.24, -0.082, z + 0.09)], [0.012, 0.010, 0.013], bright, 12)
    c, n = at(-w / 2, -0.03, 1.52), (m.to_3x3() @ Vector((0, -1, 0)))
    k.turned([(0.062, -0.026), (0.092, -0.026), (0.092, 0.008), (0.084, 0.016), (0.062, 0.016)], steel, c, n, 36)
    k.turned([(0, 0.004), (0.063, 0.004)], pane, c, n, 36)
    for i in range(6):
        a = i * pi / 3
        p = np.array(c) + np.array(m.to_3x3() @ Vector((0.077 * cos(a), 0, 0.077 * sin(a))))
        k.turned([(0, 0.026), (0.008, 0.026), (0.008, 0.014)], bright, p, n, 6)


def bunk(seed, looks):
    """Two beds one over the other, knocked together from sawn pine: posts, rails, a ladder of slats, a sack of straw and a blanket to each."""
    pine, post, sack, nail = looks
    r, k = random.Random(seed), Kit()
    long, wide = 1.90, 0.70
    j = lambda q=0.004: r.uniform(-q, q)
    for x in (0.0, wide - 0.05):
        for y in (0.0, long - 0.05):
            k.box(x + j(), x + 0.05 + j(), y + j(), y + 0.05 + j(), 0, 1.66 + r.uniform(-0.03, 0.03), post, 0.002)
    for z in (0.30, 1.06):
        for x in (-0.022, wide):
            k.box(x, x + 0.022, -0.02 + j(0.01), long + 0.02 + j(0.01), z + j(), z + 0.115 + j(), pine, 0.0015)
        for y in (0.05, long - 0.072):
            k.box(0.05, wide - 0.05, y, y + 0.022, z, z + 0.10, pine, 0.0015)
        for i in range(8):
            y = 0.09 + i * (long - 0.28) / 7 + j(0.012)
            k.box(0.002, wide - 0.002, y, y + 0.09 + j(0.006), z + 0.070 + 0.002 * (i % 2), z + 0.088 + 0.002 * (i % 2), pine, 0.001)
        for x in (-0.022, wide + 0.022):
            for y in (0.02, 0.034, long - 0.03, long - 0.016):
                k.turned([(0, 0.0006), (0.0032, 0.0004), (0.0036, -0.001)], nail, (x, y + j(0.003), z + 0.055 + j(0.03)), (-1 if x < 0 else 1, 0, 0), 8)
        # The sack: full in the middle, thin at the seams, pressed where somebody has lain.
        nu, nv, top, under = 30, 64, [], []
        ph = r.uniform(0, 6)
        heaps = [(r.uniform(-0.9, 0.9), r.uniform(-0.95, 0.95), r.uniform(0.22, 0.5), r.uniform(0.07, 0.16), r.uniform(-0.010, 0.012)) for _ in range(26)]
        for i in range(nu + 1):
            u = 2 * i / nu - 1
            a, b = [], []
            for q in range(nv + 1):
                v = 2 * q / nv - 1
                edge = max(0.0, (1 - abs(u) ** 5) * (1 - abs(v) ** 9)) ** 0.5
                lump = sum(h * np.exp(-((u - p) / du) ** 2 - ((v - q_) / dv) ** 2) for p, q_, du, dv, h in heaps)          # straw lies in heaps, not in waves
                lie = -0.022 * np.exp(-(u / 0.55) ** 2 - ((v + 0.1) / 0.6) ** 2)
                x, y = wide / 2 + u * (wide / 2 - 0.035) * (1 - 0.02 * cos(3 * v + ph)), long / 2 + v * (long / 2 - 0.045)
                a.append((x, y, z + 0.092 + edge * (0.115 + lump + lie)))
                b.append((x, y, z + 0.091 + 0.004 * (1 - edge)))
            top.append(a)
            under.append(b)
        cloth = np.array(top)
        girth = np.concatenate([np.zeros((1, nv + 1)), np.cumsum(np.linalg.norm(np.diff(cloth, axis=0), axis=2), 0)])
        girth -= girth[nu // 2]
        k.laid.append((k.n, np.stack([girth + 1.0, cloth[:, :, 1], cloth[:, :, 2]], -1).reshape(-1, 3)))
        k.grid(cloth, sack)
        k.grid(np.array(under), sack, False, True)
        for s in (0, -1):
            k.tube(np.array(top)[s, ::2] + (0, 0, 0.0), 0.006, sack, 6)
            k.tube(np.array(top)[::2, s] + (0, 0, 0.0), 0.006, sack, 6)
    return k.mesh("Wooden bunk")


def bulkhead(k, y, crown, looks):
    """A cast lamp close under the crown: ring, glass and wire guard."""
    cast, glass = looks
    at = (0, y, crown)
    k.turned([(0, 0.012), (0.105, 0.012), (0.108, -0.022), (0.098, -0.030), (0.078, -0.030)], cast, at, n=40)
    k.turned([(0.080, -0.026), (0.078, -0.055), (0.064, -0.088), (0.036, -0.108), (0.0, -0.114)], glass, at, n=40)
    for a in (0.0, pi / 2, pi / 4, -pi / 4):
        k.tube([(0.094 * cos(a) * cos(t), y + 0.094 * sin(a) * cos(t), crown - 0.028 - 0.100 * sin(t)) for t in np.linspace(0, pi, 19)], 0.0022, cast, 7)
    k.tube([(0.080 * cos(t), y + 0.080 * sin(t), crown - 0.082) for t in np.linspace(0, 2 * pi, 40, endpoint=False)], 0.0022, cast, 7, True)


def wiring(k, lead, clip, y0, y1, lamps, crown):
    """Lead-covered cable on clips along the springing, with a drop over the vault to every lamp."""
    line = lambda y: (-HALF + 0.024 + 0.004 * sin(2.1 * y), y, SPRING + 0.20 + 0.006 * sin(1.3 * y))
    vault = lambda t, y, off: ((HALF - off) * cos(t), y, SPRING + (crown - SPRING - off) * sin(t))
    start = pi - np.arcsin(0.20 / (crown - SPRING))
    ys = np.arange(y0, y1, 0.25)
    k.tube([(vault(start, y, 0.014)[0], y, line(y)[2]) for y in ys], 0.006, lead, 9)
    for y in np.arange(y0 + 0.2, y1, 0.62):
        x = vault(start, y, 0.012)[0]
        k.box(x - 0.012, x + 0.009, y - 0.007, y + 0.007, SPRING + 0.187, SPRING + 0.213, clip, 0.002)
    for y in lamps:
        k.tube([vault(t, y - 0.13 * (1 - (start - t) / (start - pi / 2)) ** 2, 0.014) for t in np.linspace(start, pi / 2 + 0.10, 26)], 0.0055, lead, 9)
        for t in np.linspace(start - 0.15, pi / 2 + 0.25, 4):
            p = vault(t, y - 0.13 * (1 - (start - t) / (start - pi / 2)) ** 2, 0.012)
            k.turned([(0, 0.011), (0.010, 0.009), (0.012, -0.004)], clip, p, (-cos(t), 0, -sin(t)), 12)
        x, z = vault(start, y - 0.13, 0.03)[0], SPRING + 0.20
        k.turned([(0, 0.030), (0.030, 0.030), (0.034, 0.022), (0.036, -0.016)], clip, (x, y - 0.13, z), (1, 0, -0.25), 24)


def trough(k, y0, y1, looks):
    """A long concrete basin on two piers, four brass taps over it on one pipe."""
    cement, pipe, brass, steel = looks
    x0, x1, z0, z1, t = -HALF - 0.01, -HALF + 0.43, 0.58, 0.86, 0.055
    k.box(x0, x1 - 0.008, y0 + 0.008, y1 - 0.008, z0 + 0.004, z0 + t, cement, 0.006)
    k.box(x1 - t, x1, y0, y1, z0, z1, cement, 0.010)
    k.box(x0, x0 + 0.05, y0, y1, z0 + 0.004, z1 + 0.10, cement, 0.008)
    for a in (y0, y1 - t):
        k.box(x0, x1 - 0.004, a + 0.002, a + t - 0.002, z0 + 0.002, z1 - 0.002, cement, 0.010)
    for a in (y0 + 0.30, y1 - 0.52):
        k.box(x0, x1 - 0.10, a, a + 0.20, 0, z0 + 0.004, cement, 0.008)
    x, z = -HALF + 0.032, 1.16
    k.tube([(x, y, z + 0.002 * sin(3 * y)) for y in np.linspace(y0 - 0.10, y1 - 0.12, 30)], 0.0135, pipe, 14)
    k.tube(fillet([(x, y1 - 0.12, z), (x, y1 - 0.04, z), (x, y1 - 0.04, 0.02)], 0.035), 0.0135, pipe, 14)
    for i in range(5):
        y = y0 + 0.02 + i * (y1 - y0 - 0.24) / 4
        k.box(x - 0.034, x + 0.004, y - 0.012, y + 0.012, z - 0.018, z + 0.018, steel, 0.003)
    for i in range(4):
        y = y0 + 0.30 + i * (y1 - y0 - 0.60) / 3
        k.turned([(0, 0), (0.019, 0), (0.019, 0.012), (0.012, 0.016), (0.012, 0.050), (0.017, 0.054), (0.017, 0.086), (0, 0.088)], brass, (x, y, z), (1, 0, 0), 20)
        k.tube(fillet([(x + 0.07, y, z), (x + 0.125, y, z + 0.004), (x + 0.135, y, z - 0.055)], 0.024), 0.0095, brass, 14)
        k.turned([(0.0095, 0), (0.013, -0.002), (0.013, -0.014), (0.010, -0.015)], brass, (x + 0.135, y, z - 0.050), n=18)
        k.turned([(0.012, 0.0), (0.012, 0.028), (0.006, 0.034), (0.006, 0.052)], brass, (x + 0.068, y, z + 0.010), n=16)
        k.tube([(x + 0.068, y - 0.030, z + 0.060), (x + 0.068, y, z + 0.063), (x + 0.068, y + 0.030, z + 0.060)], [0.0065, 0.005, 0.0065], brass, 10)
    k.turned([(0, 0.002), (0.028, 0.002), (0.030, 0.0)], steel, (x0 + 0.24, (y0 + y1) / 2, z0 + t), n=24)


def cupboard(b, k, path, s, z, w, h, looks):
    """A cupboard let into the wall: a painted frame, a rail across, two boarded leaves above and two below."""
    blue, wood, knob = looks
    f = 0.045
    b.panel(path, box(s - w / 2, z, s + w / 2, z + h).difference(box(s - w / 2 + f, z + f * (z > 0.05), s + w / 2 - f, z + h - f)), 0.014, -0.03, "blue", "blue", "blue", "blue")
    b.panel(path, box(s - w / 2, z, s + w / 2, z + h), -0.045, -0.06, "wood", "wood", "wood", "wood")
    mid = z + h * 0.50
    b.panel(path, box(s - w / 2 + f, mid - 0.018, s + w / 2 - f, mid + 0.018), 0.012, -0.03, "blue", "blue", "blue", "blue")
    for z0, z1, top in ((z + f * (z > 0.05) + 0.003, mid - 0.021, False), (mid + 0.021, z + h - f - 0.003, True)):
        for side in (-1, 1):
            a, c = sorted((s + side * 0.0015, s + side * (w / 2 - f - 0.003)))
            for i in range(3):
                p = (c - a) / 3
                b.panel(path, box(a + i * p + 0.0008, z0, a + (i + 1) * p - 0.0008, z1), 0.0, -0.022, "wood", "wood", "wood", "wood")
            q = path.map(s + side * 0.035, z0 + (z1 - z0) * (0.45 if top else 0.6), 0.0)
            n = path.map(s + side * 0.035, z0, 1.0) - path.map(s + side * 0.035, z0, 0.0)
            k.turned([(0, 0.022), (0.009, 0.021), (0.011, 0.014), (0.005, 0.008), (0.005, 0)], knob, q, n, 16)


def table(k, x, y, looks):
    """The operating table: a round iron foot, a column, and a top in three plates on a frame, with a hoop for the ether screen at its head."""
    green, dark, chrome, pad = looks
    k.turned([(0, 0.13), (0.15, 0.13), (0.205, 0.115), (0.235, 0.080), (0.250, 0.035), (0.262, 0.022), (0.262, 0.0), (0, 0)][::-1], green, (x, y, 0), n=64)
    k.turned([(0.145, 0.125), (0.150, 0.150), (0.135, 0.185), (0.098, 0.215), (0.080, 0.260), (0.076, 0.47)], green, (x, y, 0), n=48)
    k.turned([(0.079, 0.45), (0.086, 0.455), (0.086, 0.490), (0.058, 0.495), (0.055, 0.70)], green, (x, y, 0), n=48)
    k.turned([(0.0565, 0.50), (0.0565, 0.66)], chrome, (x, y, 0), n=40)
    k.box(x - 0.13, x + 0.13, y - 0.16, y + 0.16, 0.695, 0.755, green, 0.014)
    # The top: foot towards the door, a narrow plate in the middle, the head lifted a little.
    def plate(y0, y1, z0, z1, w0, w1):
        n, rows = 9, []
        for i, u in enumerate(np.linspace(0, 1, n)):
            w, yy, z = w0 + (w1 - w0) * u, y + y0 + (y1 - y0) * u, z0 + (z1 - z0) * u
            rows.append((w, yy, z))
        tilt = np.arctan2(z1 - z0, y1 - y0)
        m = Matrix.Translation((x, y + (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Rotation(tilt, 4, "X")
        half = np.hypot(y1 - y0, z1 - z0) / 2
        w = (w0 + w1) / 2
        k.box(-w, w, -half, half, -0.030, 0.0, green, 0.008, m)
        k.box(-w + 0.018, w - 0.018, -half + 0.016, half - 0.016, 0.0, 0.012, pad, 0.006, m)
        for sx in (-1, 1):
            k.tube([tuple(m @ Vector((sx * (w + 0.016), q, -0.014))) for q in (-half + 0.03, half - 0.03)], 0.007, chrome, 12)
            for q in (-half + 0.06, half - 0.06):
                k.turned([(0, 0.004), (0.007, 0.003), (0.008, 0)], chrome, tuple(m @ Vector((sx * (w - 0.045), q, 0.0115))), tuple(m.to_3x3() @ Vector((0, 0, 1))), 12)
    plate(-0.96, -0.28, 0.785, 0.80, 0.255, 0.255)
    plate(-0.262, -0.10, 0.80, 0.80, 0.255, 0.255)
    plate(-0.082, 0.62, 0.80, 0.885, 0.255, 0.235)
    k.tube(fillet([(x - 0.20, y + 0.60, 0.88), (x - 0.20, y + 0.66, 1.03), (x - 0.115, y + 0.67, 1.10), (x + 0.115, y + 0.67, 1.10), (x + 0.20, y + 0.66, 1.03), (x + 0.20, y + 0.60, 0.88)], 0.05), 0.0055, chrome, 10)
    k.turned([(0, -0.03), (0.050, -0.03), (0.062, -0.02), (0.062, 0.016), (0.050, 0.024), (0, 0.024)], pad, (x, y + 0.665, 0.915), (0, -0.25, 1), 32)
    k.tube([(x - 0.12, y - 0.06, 0.725), (x - 0.31, y - 0.06, 0.725)], 0.008, chrome, 12)
    k.turned([(0, 0.010), (0.062, 0.010), (0.068, 0.0), (0.062, -0.010), (0, -0.010)], dark, (x - 0.315, y - 0.06, 0.725), (1, 0, 0), 36)
    k.tube([(x - 0.33, y - 0.105, 0.725), (x - 0.385, y - 0.105, 0.725)], 0.009, dark, 12)


def stand(k, x, y, looks):
    """A small enamelled table on wheels, a bowl and a covered dish on it."""
    white, chrome, blue = looks
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(x + 0.21 * sx, y + 0.15 * sy, 0.05), (x + 0.21 * sx, y + 0.15 * sy, 0.82)], 0.009, white, 12)
            k.turned([(0, -0.011), (0.026, -0.011), (0.028, 0), (0.026, 0.011), (0, 0.011)], blue, (x + 0.21 * sx, y + 0.15 * sy, 0.028), (1, 0, 0), 20)
    for z in (0.36, 0.80):
        k.box(x - 0.23, x + 0.23, y - 0.17, y + 0.17, z, z + 0.012, white, 0.004)
        k.tube([(x - 0.23, y - 0.17, z + 0.026), (x + 0.23, y - 0.17, z + 0.026), (x + 0.23, y + 0.17, z + 0.026), (x - 0.23, y + 0.17, z + 0.026)], 0.005, white, 8, True)
    k.turned([(0, 0.004), (0.060, 0.004), (0.115, 0.055), (0.122, 0.060), (0.120, 0.064), (0.110, 0.058), (0.056, 0.010), (0, 0.010)], lambda i: blue if i == 3 else white, (x - 0.085, y + 0.01, 0.812), n=48)
    k.box(x + 0.055, x + 0.205, y - 0.11, y + 0.10, 0.812, 0.850, white, 0.012)
    k.box(x + 0.050, x + 0.210, y - 0.115, y + 0.105, 0.850, 0.862, white, 0.005)
    k.tube([(x + 0.13, y - 0.035, 0.861), (x + 0.13, y - 0.028, 0.880), (x + 0.13, y + 0.018, 0.880), (x + 0.13, y + 0.025, 0.861)], 0.004, chrome, 8)


def stretcher(looks):
    """A folded field stretcher: two ash poles with the canvas rolled between them. It stands on end."""
    ash, cloth, black = looks
    k = Kit()
    for x in (-0.045, 0.045):
        k.tube([(x, 0, z) for z in np.linspace(0, 2.12, 12)], [0.013, 0.016, 0.0185] + [0.0185] * 6 + [0.0185, 0.016, 0.013], ash, 16)
    ring = []
    for z in np.linspace(0.20, 1.92, 40):
        ring.append([((0.062 + 0.006 * sin(3 * t + 5 * z)) * cos(t), 0.034 + (0.036 + 0.004 * sin(2 * t + 7 * z)) * sin(t), z) for t in np.linspace(0, 2 * pi, 24, endpoint=False)])
    k.grid(np.array(ring), cloth, True)
    for z in (0.45, 1.06, 1.66):
        k.tube([(0.071 * cos(t), 0.034 + 0.045 * sin(t), z + 0.004 * sin(2 * t)) for t in np.linspace(0, 2 * pi, 28, endpoint=False)], 0.0055, black, 6, True, 0.4)
    for z in (0.32, 1.80):
        k.box(-0.05, 0.05, -0.024, -0.017, z, z + 0.022, black, 0.002)
    return k.mesh("Stretcher")


def props(k, y0, y1, looks):
    """The unlined gallery on the left: rough rock held by pine props and boards, dying away in the dark."""
    rock, pine, lime = looks
    r, m = random.Random(5), (y0 + y1) / 2
    n, rows = 26, []
    for x in np.linspace(-HALF - 0.02, -HALF - 6.0, 44):
        row = []
        for j, t in enumerate(np.linspace(-0.35, pi + 0.35, n)):
            d = 0.06 * sin(4.1 * x + 3 * t) + 0.05 * sin(9.0 * x - 5 * t + 1) + 0.03 * sin(17 * x + 11 * t) + r.uniform(-0.018, 0.018)
            if x > -HALF - 0.1:
                d = 0.05
            row.append((x, m + (0.80 + d) * cos(t), 1.05 + (1.10 + d) * sin(t)))
        rows.append(row)
    k.grid(np.array(rows), rock)
    x0, x1 = -HALF - 6.1, -HALF - 0.05
    for a in ((x0, x1, m - 1.6, m + 1.6, -0.2, 0.0), (x0, x1, m - 1.6, m + 1.6, 2.7, 2.8), (x0, x1, m - 1.7, m - 1.6, -0.2, 2.8), (x0, x1, m + 1.6, m + 1.7, -0.2, 2.8), (x0 - 0.1, x0, m - 1.7, m + 1.7, -0.2, 2.8)):
        k.box(*a, rock, 0)
    # The jambs and head of the opening, as thick as the lining, and rock from there to the first prop
    for a in ((x1 - 0.22, -HALF, y0 - 0.45, y0, 0, 1.97), (x1 - 0.22, -HALF, y1, y1 + 0.45, 0, 1.97), (x1 - 0.22, -HALF - 0.17, y0 - 0.45, y1 + 0.45, 1.96, 2.7)):
        k.box(*a, lime, 0.004)
    for x in (-HALF - 0.55, -HALF - 1.75, -HALF - 2.95, -HALF - 4.15):
        for s in (-1, 1):
            k.tube([(x, m + s * (0.62 + 0.03 * z), z) for z in np.linspace(0, 1.86, 9)], [0.062 + 0.004 * sin(5 * q + x) for q in range(9)], pine, 14)
        k.tube([(x, m + q, 1.93 + 0.01 * sin(4 * q)) for q in np.linspace(-0.82, 0.82, 9)], 0.068, pine, 14)
        for i in range(6):
            q = -0.72 + i * 0.27
            k.box(x - 1.22 + r.uniform(-0.05, 0.05), x + 0.08, m + q, m + q + 0.19, 2.0 + r.uniform(0, 0.012), 2.028, pine, 0.002)


def red_tiles(b, x0, y0, x1, y1):
    """The floor of the operating room: small red tiles laid in courses, each its own colour, some a hair high."""
    r = random.Random(20)
    long, wide, joint = 0.20, 0.10, 0.004
    for i in range(int((y1 - y0) / wide) + 1):
        for j in range(-1, int((x1 - x0) / long) + 2):
            a = x0 + j * long + (i % 2) * long / 2
            xa, xb, ya, yb = max(a + joint / 2, x0), min(a + long - joint / 2, x1), y0 + i * wide + joint / 2, min(y0 + (i + 1) * wide - joint / 2, y1)
            if xb - xa < 0.01 or yb - ya < 0.01:
                continue
            h = r.uniform(-0.0008, 0.0006)
            b.face([(xa, ya, h), (xb, ya, h), (xb, yb, h), (xa, yb, h)], "red tile")
    b.face([(x0, y0, -0.0025), (x1, y0, -0.0025), (x1, y1, -0.0025), (x0, y1, -0.0025)], "joint")


def clay(name, one, two):
    """Pressed clay tiles, worn dull along the middle of the room."""
    t = M.Tree(name)
    g, at = t.add("ShaderNodeNewGeometry"), t.place()
    n, f = t.noise(at, 7.0, 5, 0.6), t.noise(at, 120.0, 3, 0.6)
    colour = t.mix(M.srgb(one), M.srgb(two), g.outputs["Random Per Island"])
    colour = t.mix(colour, t.mix((0.72, 0.70, 0.68, 1), (1.10, 1.08, 1.06, 1), t.ramp(n.outputs[0], 0.30, 0.68)), 1.0, "MULTIPLY")
    s = t.shader(None, 0.5)
    t.links.new(colour, s.inputs["Base Color"])
    t.links.new(t.mix((0.62, 0.62, 0.62, 1), (0.34, 0.34, 0.34, 1), t.ramp(n.outputs[0], 0.35, 0.65)), s.inputs["Roughness"])
    t.link(t.bump(f.outputs[0], 0.25, 0.0006), s.inputs["Normal"])
    return t.mat


def palette():
    lit = R.opal("Shelter opal glass", 26.0, "fff2dc")
    lit["glow"] = 26.0
    return {"lime": M.cast(M.plaster("Shelter limewash", "e4dfd1", 0.94, 1.5, 0), 0.05, 0.30), "floor": M.plaster("Shelter cement floor", "a49b8a", 0.72, 1.2, 0.15), "concrete": M.cast(M.plaster("Shelter concrete", "b0a895", 0.88, 1.2, 0.2)),
            "tile": R.glazed("Shelter white tiles", "eeeade", 0.20, 0.16), "skirting": R.glazed("Shelter red skirting", "6b2a20", 0.20, 0.22), "red tile": clay("Shelter red floor", "8f4532", "a8604a"),
            "block": M.cast(M.plaster("Shelter cement blocks", "bdb4a2", 0.9, 1.3, 0.2), 0.10, 0.4), "joint": M.plaster("Shelter floor joints", "8c8271", 0.95, 1.0, 0), "blue": M.paint("Shelter cupboard frames", "5f8f8c", 0.42), "wood": M.timber("Shelter stained boards", "5a3a26", 0.48, 0.4),
            "lit": lit, "rock": M.surface("Shelter bare rock", "sandy_gravel", "8f8272", 0.7, 1.4, 0.03)}


def lamp(group, x, y, z, watts, size, down=False):
    """What a lamp gives to the room. The glass itself only shows that it is lit."""
    light = bpy.data.lights.new("Shelter lamp", "SPOT" if down else "POINT")
    light.color, light.shadow_soft_size, light.energy = (1.0, 0.80, 0.56), size, watts
    if down:
        light.spot_size, light.spot_blend = radians(128), 0.45
    o = bpy.data.objects.new("Shelter lamp", light)
    o.location, o["glow"] = (x, y, z), float(watts)
    group.objects.link(o)


def portal(group, mats):
    """The mouth, as the photograph of 2023 shows it without its later paint: two concrete piers and a lintel that stand out of the slope, an arched opening set back
    between them, a slab upright above that holds the earth, and a wall of cement blocks on either side. The one on the left comes forward at an angle."""
    b = Body("Shelter mouth", group, 0.006)
    for s in (-1, 1):
        b.cube(min(s * 0.62, s * 1.02), -0.30, -0.3, max(s * 0.62, s * 1.02), 0.62, 2.26, "concrete")
    b.cube(-1.10, -0.36, 2.255, 1.10, 0.62, 2.47, "concrete")
    b.cube(-1.05, 0.10, 2.46, 1.05, 0.27, 3.06, "concrete")
    b.cube(-0.625, -0.30, -0.12, 0.625, -0.004, 0.0, "concrete")
    r = random.Random(43)
    for p0, p1 in (LEFT, RIGHT):
        path = Path(("line", p0, p1))
        long, high = 0.62, 0.38
        rows = round(WALL / high)
        for i in range(rows):
            s = -long * (0.5 * (i % 2))
            while s < path.length - 0.02:
                a, c = max(0.0, s) + 0.004, min(path.length, s + long) - 0.004
                if c - a > 0.05:
                    d = r.uniform(-0.004, 0.004)
                    b.block(path, a, c, i * high + 0.003, (i + 1) * high - 0.003, d, -0.24, "block")
                s += long
        b.block(path, 0.0, path.length, -0.5, WALL - 0.01, -0.012, -0.235, "joint")
        b.block(path, 0.0, path.length, WALL, WALL + 0.07, 0.03, -0.27, "concrete")
    return b.make(mats)


def build(key="rifugio"):
    """The mouth goes into the first collection, which the town treats as a building. The gallery is a second one, under the hill, and the town leaves its ground alone."""
    front = bpy.data.collections.new("Rifugio, the mouth")
    group = bpy.data.collections.new("Rifugio under the hill")
    for c in (front, group):
        bpy.context.scene.collection.children.link(c)
    mats = palette()
    mouth = portal(front, mats)
    put = lambda k, name, sharp=38: group.objects.link(k.object(name, sharp))
    white, green = enamel("Shelter white enamel", "e6e3d8", 0.12, 0, 0.6, 0.24), enamel("Operating table enamel", "8fa893", 0.12, 0, 0.6, 0.30)
    chrome, brass = metal("Chrome", "cfcbc2", 0.16, 0.10), metal("Brass tap", "a98a4c", 0.30, 0.25)
    lead, clip, grey = dull("Lead cable", "77756f", 0.62, 0.3), dull("Cable clips", "9a968b", 0.7, 0.3), enamel("Gas door grey", "6d766c", 0.30, 0, 0.7, 0.42)
    post = M.timber("Sawn pine posts", "b39c78", 0.9, 1.0, True)
    pine, rubber, black = M.timber("Sawn pine", "b39c78", 0.9, 1.2), dull("Black rubber", "1d1c1b", 0.8, 0.2), iron("Shelter iron", "2d2f2e", 0.35)
    oak = M.timber("Shelter door paint", "77806f", 0.55, 0.0)
    pane = R.opal("Shelter dark glass", 0.0, "39403d")

    # The shell: gallery, operating room, end walls and floors.
    shell = Kit()
    lining(shell, 0.62, DOOR, CROWN, mats["lime"], gaps=[(-1, *SIDE, 1.96)])
    lining(shell, DOOR + 0.24, ROOM, LOW_CROWN, mats["lime"], low=SPRING - 0.001, much=0.004)
    put(shell, "Shelter vault", 60)
    # The hill closes round it, so that no daylight finds a way in behind the lining.
    hill = Kit()
    for q in ((-7.6, 2.0, 5.0, ROOM + 1, -0.9, -0.3), (-7.6, 2.0, 5.0, ROOM + 1, 3.0, 3.3), (-7.9, -7.6, 5.0, ROOM + 1, -0.9, 3.3), (2.0, 2.3, 5.0, ROOM + 1, -0.9, 3.3),
              (-7.6, 2.0, ROOM + 0.7, ROOM + 1, -0.9, 3.3), (-7.6, -1.22, 5.0, 5.2, -0.9, 3.3), (1.22, 2.0, 5.0, 5.2, -0.9, 3.3), (-1.3, 1.3, 5.0, 5.2, 2.46, 3.3), (-1.3, 1.3, 5.0, 5.2, -0.9, -0.125)):
        hill.box(*q, mats["rock"], 0)
    put(hill, "Shelter hill")
    b = Body("Shelter walls", group)                # no bevel: it tears a wall beside a door
    x = -0.43
    across(b, 0.62, CROWN, [Polygon([(-0.55, -1), (0.55, -1), (0.55, 1.55)] + [(0.55 * cos(a), 1.55 + 0.55 * sin(a)) for a in np.linspace(0.1, pi - 0.1, 20)] + [(-0.55, 1.55)])], "lime", 0.30)
    across(b, GAS + 0.02, CROWN, [Polygon([(-0.52, -1), (0.52, -1), (0.52, 1.90), (-0.52, 1.90)])], "lime", 0.28)
    hole = Polygon([(0.75 + 0.15 * cos(a), 1.12 + 0.15 * sin(a)) for a in np.linspace(0, 2 * pi, 40, endpoint=False)])
    across(b, DOOR, CROWN, [Polygon([(x - 0.485, -1), (x + 0.485, -1), (x + 0.485, 1.90), (x - 0.485, 1.90)]), hole], "lime")
    room = Body("Shelter operating room", group, 0.0015)
    L, W = ROOM - DOOR - 0.24, 2 * HALF
    # Seen from inside, the room's wall is on the left of the way round it.
    cup = [(L * 0.52, 0.34, 0.92, 0.98), (L + W / 2 - 0.03, 0.0, 0.88, 1.645), (L + W + L * 0.45, 0.34, 0.92, 0.98)]
    way = [box(2 * L + W + W / 2 + x - 0.485, -1, 2 * L + W + W / 2 + x + 0.485, 1.90), Polygon([(p[0] + 2 * L + W + W / 2, p[1]) for p in hole.exterior.coords])]
    shape = box(0, 0.10, 2 * L + 2 * W, SPRING)
    foot = box(0, 0, 2 * L + 2 * W, 0.10)
    for s, z, w, h in cup:
        shape, foot = shape.difference(box(s - w / 2, z - 0.01, s + w / 2, z + h)), foot.difference(box(s - w / 2, z - 0.01, s + w / 2, z + h))
    for q in way:
        shape, foot = shape.difference(q), foot.difference(q)
    room_wall(room, shape, "tile", 0.006)
    room_wall(room, foot, "skirting", 0.010)
    ends = Kit()
    for y, s in ((ROOM, -1), (DOOR + 0.24, 1)):              # over the tiles, limewash up to the vault
        line = [(p, z) for p, z in section(LOW_CROWN, grow=0.02) if z >= SPRING - 0.001]
        if s > 0:                                            # the head of the door stands above the tiles
            cut = Polygon(line).difference(box(x - 0.485, 0, x + 0.485, 1.90))
            for g in getattr(cut, "geoms", [cut]):
                for p in triangles(g):
                    ends.add([(u, y + 0.001, z) for u, z in p], [(0, 1, 2)], mats["lime"])
        else:
            ends.add([(u, y - 0.001, z) for u, z in line], [tuple(range(len(line)))], mats["lime"])
    put(ends, "Shelter end walls")
    things = Kit()
    knob = brass
    for (s, z, w, h), (p0, p1) in zip(cup, (((HALF, ROOM), (HALF, DOOR + 0.24)), ((-HALF, ROOM), (HALF, ROOM)), ((-HALF, DOOR + 0.24), (-HALF, ROOM)))):
        path = Path(("line", p0, p1))
        at = {0: L - L * 0.52, 1: W / 2 + 0.03, 2: L - L * 0.45}[cup.index((s, z, w, h))]
        cupboard(room, things, path, at, z, w, h, (None, None, knob))
    red_tiles(room, -HALF, DOOR + 0.24, HALF, ROOM)
    floor = Body("Shelter floor", group, 0.004)
    a, c = SHOES
    for x0, y0, x1, y1 in ((-HALF - 0.02, -0.004, HALF + 0.02, a), (-HALF - 0.02, a, -0.62, c), (0.62, a, HALF + 0.02, c), (-HALF - 0.02, c, HALF + 0.02, DOOR + 0.24)):
        floor.cube(x0, y0, -0.12, x1, y1, 0.0, "floor")
    floor.cube(-0.62, a, -0.14, 0.62, c, -0.055, "concrete")
    for body in (b, room, floor):
        body.make(mats)
    water = Kit()
    water.box(-0.619, 0.619, a + 0.001, c - 0.001, -0.050, -0.024, M.paint("Shelter disinfectant", "a89f80", 0.07))
    put(water, "Shelter shoe trough")

    # What stands and hangs in it.
    gas_door(things, GAS, (grey, rubber, black, pane))
    trough(things, *TAPS, (mats["concrete"], dull("Galvanised pipe", "8f918d", 0.5, 0.4), brass, black))
    door_leaf(things, x - 0.485, DOOR - 0.005, 0.483, 1.88, -83, (oak, pane, black), eye=True)
    door_leaf(things, x + 0.485, DOOR - 0.005, -0.483, 1.88, 80, (oak, pane, black))
    table(things, 0.06, 35.45, (green, black, chrome, dull("Table pads", "4c5148", 0.55, 0.2)))
    stand(things, 0.86, 36.45, (white, chrome, enamel("Blue enamel", "2c4a78", 0.1, 0, 0.5, 0.2)))
    props(things, *SIDE, (mats["rock"], pine, mats["lime"]))
    lamps = [2.9, 8.4, 13.2, 18.0, 22.8, 27.2, 31.6]
    for y in lamps:
        bulkhead(things, y, CROWN - 0.004, (black, mats["lit"]))
    wiring(things, lead, clip, 0.9, DOOR - 0.02, lamps, CROWN)
    # Over the table: a wide enamel shade on a short rod
    z = 1.90
    things.tube([(0.04, 35.5, LOW_CROWN), (0.04, 35.5, z + 0.10)], 0.008, chrome, 12)
    things.turned([(0.030, 0.12), (0.045, 0.10), (0.050, 0.055), (0.110, 0.040), (0.215, -0.030), (0.222, -0.040), (0.216, -0.036), (0.108, 0.030), (0.046, 0.045)], white, (0.04, 35.5, z), n=64)
    things.turned([(0.030, 0.045), (0.044, 0.010), (0.047, -0.018), (0.034, -0.046), (0.0, -0.056)], mats["lit"], (0.04, 35.5, z), n=32)
    put(things, "Furniture and fittings • Shelter fittings", 40)

    sack = canvas("Straw sack", "cbc2ab", "8b8f97", 0.0125, True)
    beds = [bunk(s, (pine, post, sack, black)) for s in (1, 2, 3, 4)]
    r = random.Random(1943)
    n = int((WARD[1] - WARD[0]) / 2.02)
    rest = [arredi.folded(colour=c, seed=s) for s, c in enumerate(("6f6a60", "7a766b", "5f6257", "857b69"), 3)]
    for o in rest:
        for q in list(o.users_collection):
            q.objects.unlink(o)
    for side in (-1, 1):
        for i in range(n):
            y = WARD[0] + 2.02 * i + r.uniform(-0.02, 0.02) + (0.10 if side > 0 else 0)
            m = Matrix.Translation((0.045 - HALF if side < 0 else HALF - 0.045 - 0.70, y, 0)) @ Matrix.Rotation(radians(r.uniform(-0.4, 0.4)), 4, "Z")
            o = bpy.data.objects.new("Furniture and fittings • Wooden bunk", beds[r.randrange(4)])
            o.matrix_world = m
            group.objects.link(o)
            for top in (0.505, 1.265):
                if r.random() < 0.94:
                    foot = r.random() < 0.75
                    q = bpy.data.objects.new("Furniture and fittings • Grey blanket", rest[r.randrange(4)].data)
                    q.matrix_world = m @ Matrix.Translation((0.35 + r.uniform(-0.03, 0.03), 1.62 if foot else 0.26, top - 0.018)) @ Matrix.Rotation(radians(r.uniform(-7, 7) + (180 if r.random() < 0.5 else 0)), 4, "Z")
                    group.objects.link(q)
    roll = stretcher((M.timber("Ash poles", "a98a5e", 0.5, 0.1), canvas("Stretcher canvas", "a59a78"), black))
    for i, (y, lean) in enumerate(((3.75, 7.0), (3.98, 8.2), (4.24, 6.5))):
        o = bpy.data.objects.new("Furniture and fittings • Stretcher", roll)
        o.matrix_world = Matrix.Translation((-0.90, y, 0.0)) @ Matrix.Rotation(radians(-lean), 4, "Y") @ Matrix.Rotation(radians(-90 + 6 * i), 4, "Z")
        group.objects.link(o)
    for y in lamps:
        lamp(group, 0, y, CROWN - 0.17, 9.0, 0.06)
    lamp(group, 0.04, 35.5, 1.845, 26.0, 0.05, True)
    lamp(group, -HALF - 4.7, (SIDE[0] + SIDE[1]) / 2, 1.45, 0.8, 0.03)
    return front, mats, [mouth]


def room_wall(b, shape, mat, proud):
    """The tiles of the operating room, laid on the unrolled walls: s runs up the right wall, along the end, down the left one and back along the door."""
    L, W = ROOM - DOOR - 0.24, 2 * HALF
    y0, y1 = DOOR + 0.24, ROOM
    legs = [(0, L, lambda s: (HALF - proud, y0 + s)), (L, L + W, lambda s: (HALF - s, y1 - proud)), (L + W, 2 * L + W, lambda s: (-HALF + proud, y1 - s)), (2 * L + W, 2 * L + 2 * W, lambda s: (-HALF + s, y0 + proud))]
    for a, c, f in legs:
        part = shape.intersection(box(a, -1, c, 9))
        if part.is_empty:
            continue
        far, near = f(c - a), f(0)
        # The path runs with the room on its left, so the face looks to the left: thickness goes to the right, behind it.
        turned = Path(("line", far, near))
        long = c - a
        for g in getattr(part, "geoms", [part]):
            if g.geom_type != "Polygon" or g.area < 1e-5:
                continue
            flip = lambda ring: [(long - (s - a), z) for s, z in ring.coords]
            b.panel(turned, Polygon(flip(g.exterior), [flip(q) for q in g.interiors]), 0.0, -0.05, mat, mat, mat, mat)


def main():
    """blender -b -P rifugio.py -- FOLDER WIDTH SAMPLES [view ...]     The shelter was dug in 1943, so it stands apart from the town of 1938 and is drawn by itself."""
    from PIL import Image
    import develop
    import light
    import lightcheck
    import shoot
    words = sys.argv[sys.argv.index("--") + 1:]
    out, width, samples = File(words[0]), int(words[1]), int(words[2])
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    s = bpy.context.scene
    light.setup(s)
    shoot.device(s)
    for name in words[3:] or VIEWS:
        d = VIEWS[name]
        shoot.quality(s, width, samples)
        light.light(s, d["day"], d["hour"], d["sky"])
        shoot.lamps(s, d["lamps"])
        shoot.aim(shoot.camera(s), Matrix(), d["at"], d["to"], d["lens"], 8, True, 0.0)
        s.render.filepath = str(out / f"rifugio-{name}.exr")
        bpy.ops.render.render(write_still=True)
        a = shoot.read(s.render.filepath)
        inside = lightcheck.kind(a, d) == "room"
        Image.fromarray(develop.develop(develop.room(a), 0.0) if inside else develop.develop(a)).save(out / f"rifugio-{name}.png")
        print("PICTURE", name, flush=True)


if __name__ == "__main__":
    main()
