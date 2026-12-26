"""The market on a spring morning: the twelve stalls of the inner court laid out, a few minutes before anybody comes.

What governs it
* Martinoli and Perotti 1999, p. 258: inside stood the greengrocers and the butchers, "attrezzati con banchi di vendita in graniglia di marmo lucida";
  outside the fish shop, some shops and a restaurant. The market was built after the drawings but for one small change of 1936.
* The plan of July 1934 (p. 259) draws twelve built stalls round the court, three to a quarter, 1.60 m deep, and the butchers by the west gate. So the
  twelve are the greengrocers'. The figured drawing of the butchers' room gives the same counters, 0.90 m high.
* The day is Thursday 21 April 1938. What lies here is what is ripe or in store on an Aegean island in that week: lemons and the last oranges, artichokes,
  broad beans, carrots, lettuce, old potatoes and onions, garlic, eggs (the Orthodox Easter is on the Sunday), almonds and dried pulses. No tomatoes.

Inferred: every object on the stalls and where it lies, not the trade itself. No photograph of the court at work is known. Coordinates are those of the market drawings, in
metres. A stall is laid out along its own arc: across from its middle, and in from its front edge.
"""

import random
from math import atan2, cos, hypot, pi, radians, sin

import bpy
import numpy as np
from mathutils import Matrix, Vector

import life
import materials as M
import scans
import shops
from sets import FLOOR, Shelf, sacking

TOP, EDGE = 1.216, 13.02                   # the stalls' tops, and the radius of their front edge
STALLS = [(92.8, 109.3), (52.3, 73.9), (25.9, 49.4), (0.3, 20.4), (325.9, 346.3), (294.2, 318.0), (272.9, 290.7), (235.6, 254.1), (208.6, 228.9), (181.2, 200.4), (142.6, 166.6), (115.3, 135.5)]
ELSEWHERE = "lago-28 lago-34 lago-37"      # the years in which the court looks otherwise (sets.py)


REAL = ("lemon",)                                                               # fruit that is a photographic scan and not a model (scans.py)


def looks():
    lit = lambda name, hexa, rough=0.6, metal=0.0: M.paint("Stall " + name, hexa, rough, metal)
    skin = lambda name, one, two, rough, pits=0.0, spots=None: M.fruit("Stall " + name, one, two, rough, pits, spots)
    return dict(deal=M.timber("Stall deal", "b59a6e"), old=M.timber("Stall old deal", "94805e", 0.85), **M.produce("Stall"),
                pod=skin("bean pods", "6f8f3c", "8aa552", 0.42, 0.15), tip=skin("bean stalks", "8a9a5a", "a3a86c", 0.6), carrot=skin("carrots", "c9651c", "d98232", 0.50, 0.2), top=skin("carrot tops", "5d7a34", "77904a", 0.6),
                garlic=skin("garlic", "e6ddcb", "d3c3b8", 0.45, 0.1), egg=skin("eggs", "e3c6a2", "efe0c8", 0.42), egg2=skin("eggs, white", "efe9de", "f3eee4", 0.40), almond=skin("almonds", "b98f5e", "a2784a", 0.75, 0.6),
                walnut=skin("walnuts", "a98659", "977248", 0.6, 0.9), chick=skin("chickpeas", "d3b581", "c2a06a", 0.55), white=skin("white beans", "e6dcc4", "d6c8a8", 0.32), lentil=skin("lentils", "7d6a41", "927c4c", 0.5),
                cane=skin("cane", "a5875a", "8d6f47", 0.55), stake=skin("willow", "8e6c42", "7a5a36", 0.6), jute=[sacking(f"Stall sacking {i}", c, i) for i, c in enumerate(("ab9770", "9c8a66", "b3a17b"))],
                enamel=life.enamel("Stall scale enamel", "2f5144", 0.06), iron=life.iron("Stall weights", "3b3935", 0.55), brass=life.metal("Stall brass", "dbca9e", 0.22, 0.12), gilt=lit("gilt line", "c9a55a", 0.30, 0.6),
                straw=lit("straw", "c8ac6c", 0.75), zinc=lit("zinc", "9ea3a3", 0.34, 0.9), paper=lit("sugar paper", "5b7596", 0.85), twine=lit("twine", "a88c5c", 0.9), wood=M.timber("Stall chair", "7d5c3a", 0.55), rush=lit("rush", "b99f63", 0.8))


# What is loose ------------------------------------------------------------------------------------------------------------------------------------

class Heap:
    """Things dropped one by one into a box or a basket. Each comes to rest on what lies under it, across two high places, as things do."""

    def __init__(self, k, r, wide, deep, floor=0.010, round_=False, fine=0.004):
        self.k, self.r, self.a, self.b, self.round, self.s = k, r, wide / 2, deep / 2, round_, fine
        n, m = int(wide / fine) + 1, int(deep / fine) + 1
        self.x, self.y = np.meshgrid(np.linspace(-self.a, self.a, n), np.linspace(-self.b, self.b, m), indexing="ij")
        self.h = np.full((n, m), floor)

    def inside(self, x, y):
        return hypot(x / self.a, y / self.b) < 1 if self.round else abs(x) < self.a and abs(y) < self.b

    def rest(self, x, y, turn, half, thick):
        """The slope and the height at which a rod of this length and thickness lies there."""
        ts = np.linspace(-half, half, 9)
        px, py = x + ts * cos(turn), y + ts * sin(turn)
        i = np.clip(((px + self.a) / self.s).round().astype(int), 0, self.h.shape[0] - 1)
        j = np.clip(((py + self.b) / self.s).round().astype(int), 0, self.h.shape[1] - 1)
        h = self.h[i, j]
        p, q = int(h[:5].argmax()), 4 + int(h[4:].argmax())
        if p == q:
            p, q = 0, 8
        slope = float(np.clip((h[q] - h[p]) / (ts[q] - ts[p]), -0.7, 0.7))
        base = float((h - slope * ts).max())
        return slope, base + thick * 0.86

    def drop(self, count, half, thick, make, dome=0.05, along=None, spread=0.5, tries=9):
        for _ in range(count):
            best = None
            for _ in range(tries):
                turn = self.r.uniform(0, 2 * pi) if along is None else along + self.r.gauss(0, spread) + pi * self.r.randint(0, 1)
                x, y = self.r.uniform(-self.a, self.a), self.r.uniform(-self.b, self.b)
                if not all(self.inside(x + e * half * cos(turn), y + e * half * sin(turn)) for e in (-1, 1)):
                    continue
                slope, z = self.rest(x, y, turn, half, thick)
                want = z - dome * (1 - (x / self.a) ** 2) * (1 - (y / self.b) ** 2)          # heaped in the middle
                if best is None or want < best[0]:
                    best = want, x, y, z, turn, slope
            if not best:
                continue
            _, x, y, z, turn, slope = best
            make(self.k, self.r, Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(-atan2(slope, 1), 4, "Y"), half, thick)
            u, v = (self.x - x) * cos(turn) + (self.y - y) * sin(turn), -(self.x - x) * sin(turn) + (self.y - y) * cos(turn)
            out = np.hypot(np.maximum(np.abs(u) - half + thick, 0), v) / thick
            up = z + slope * u + thick * np.sqrt(np.clip(1 - out ** 2, 0, 1))
            self.h = np.where(out < 1, np.maximum(self.h, up), self.h)


def ball(k, m, look, size, long=1.0, shape=None, n=12, rows=9, ribs=0, deep=0.0):
    """A round thing along x: size is half its thickness. shape(t) changes its girth from end to end."""
    a = np.linspace(0, pi, rows)
    b = np.arange(n) * 2 * pi / n
    g = np.sin(a) * (np.array([shape(t) for t in np.linspace(0, 1, rows)]) if shape else 1)
    rib = 1 + deep * np.cos(ribs * b) if ribs else np.ones(n)
    p = np.stack([np.repeat((-np.cos(a) * long)[:, None], n, 1), np.outer(g, np.cos(b) * rib), np.outer(g, np.sin(b) * rib)], -1) * size
    p = np.array([(m @ Vector(q))[:] for q in p.reshape(-1, 3)]).reshape(p.shape)
    k.grid(p, look, True)


def pod(L):
    def make(k, r, m, half, thick):
        """A broad bean in its pod: a little curved, swollen over each bean, with a hooked tip and a stalk."""
        n, bend, beans = 22, r.uniform(-0.35, 0.35), r.randint(4, 6)
        t = np.linspace(-1, 1, n)
        girth = np.clip(1 - np.abs(t) ** 7, 0.10, 1) * (0.86 + 0.14 * np.cos((t + 1) * pi * beans))
        path = np.column_stack([t * half, bend * half * 0.5 * (t ** 2 - 0.4), 0.10 * half * bend * t])
        path = [(m @ Vector(p))[:] for p in path]
        k.tube(path, girth * thick * 1.06, L["pod"], 9, flat=0.74, up=(m.to_3x3() @ Vector((0, 0, 1)))[:])
        a, b = np.array(path[-1]), np.array(path[-2])
        d = (a - b) / np.linalg.norm(a - b)
        k.tube([a - d * 0.002, a + d * 0.007, a + d * 0.013 + (0, 0, 0.002)], [thick * 0.24, thick * 0.16, thick * 0.20], L["tip"], 6)
        a, b = np.array(path[0]), np.array(path[1])
        d = (a - b) / np.linalg.norm(a - b)
        k.tube([a - d * 0.002, a + d * 0.010], [thick * 0.12, 0.0004], L["tip"], 5)
    return make


def carrot(L):
    def make(k, r, m, half, thick):
        n = 14
        t = np.linspace(0, 1, n)
        path = np.column_stack([half - 2 * half * t, r.uniform(-0.08, 0.08) * half * np.sin(pi * t), 0 * t])
        ring = np.array([r.uniform(0.97, 1.03) for _ in range(n)])
        path = [(m @ Vector(p))[:] for p in path]
        k.tube(path, thick * ring * np.interp(t, [0, 0.03, 0.10, 0.6, 0.93, 1], [0.35, 0.80, 1.0, 0.72, 0.28, 0.05]), L["carrot"], 11)
        a, d = np.array(path[0]), (np.array(path[0]) - np.array(path[1]))
        d /= np.linalg.norm(d)
        for _ in range(4):                                                      # the tops are cut short
            q = np.array([r.gauss(0, 0.3) for _ in range(3)])
            k.tube([a - d * 0.002, a + (d + 0.4 * q) * r.uniform(0.008, 0.022)], [0.0024, 0.0017], L["top"], 5)
    return make


def egg(L):
    def make(k, r, m, half, thick):
        ball(k, m @ Matrix.Rotation(r.uniform(0, 6.28), 4, "X"), L["egg"] if r.random() < 0.7 else L["egg2"], thick, 1.30, lambda t: 1.0 - 0.16 * (t - 0.5), 18, 13)
    return make


def nut(look, long, ribs=0, deep=0.0, shape=None, n=9, rows=7):
    def make(k, r, m, half, thick):
        ball(k, m @ Matrix.Rotation(r.uniform(0, 6.28), 4, "X"), look, thick * r.uniform(0.90, 1.08), long, shape, n, rows, ribs, deep)
    return make


def garlic(L):
    def make(k, r, m, half, thick):
        m = m @ Matrix.Rotation(r.uniform(-0.5, 0.9), 4, "Y") @ Matrix.Rotation(r.uniform(0, 6.28), 4, "X")
        ball(k, m, L["garlic"], thick, 0.80, lambda t: 1.06 - 0.12 * t, 27, 10, 9, 0.045)
        a, b = m @ Vector((thick * 0.66, 0, 0)), m @ Vector((thick * 2.1, thick * r.uniform(-0.5, 0.5), 0))
        k.tube([a[:], a.lerp(b, 0.4)[:], b[:]], [thick * 0.42, thick * 0.20, thick * 0.17], L["garlic"], 8)
        for _ in range(7):                                                      # the roots
            q = m @ Vector((-thick * 0.76, 0, 0))
            k.tube([q[:], (q + (m.to_3x3() @ Vector((-1, r.gauss(0, 0.7), r.gauss(0, 0.7)))) * thick * 0.24)[:]], [0.0009, 0.0004], L["twine"], 4)
    return make


# What holds it ------------------------------------------------------------------------------------------------------------------------------------

def crate(L, r, what, name):
    """The shops' shallow crate, filled. An empty one lies about too, and serves upside down as a step."""
    k = life.Kit()
    shelf = Shelf(k, dict(L, deal=L["old"]) if what is None else L, Matrix())
    shelf.real = REAL
    shops.crate(shelf, r, 0, 0, 0, what if what in shops.FRUIT or what == "greens" else None)
    shelf.put()
    if what == "beans":
        Heap(k, r, 0.425, 0.285).drop(125, 0.083, 0.0098, pod(L), 0.055, 0.0, 0.55)
    if what == "carrots":
        Heap(k, r, 0.425, 0.285).drop(64, 0.082, 0.0150, carrot(L), 0.060, 0.0, 0.25)
    if what == "garlic":
        Heap(k, r, 0.425, 0.285).drop(70, 0.022, 0.0245, garlic(L), 0.060)
    box = k.mesh(f"Stall • Crate, {name}")
    return (box, scans.heap(what, f"Stall • In the crate, {name}", shelf.fruit)) if shelf.fruit else box


def basket(L, r, name, wide=0.235, high=0.20, what=None):
    """A round basket of split cane on willow stakes, woven over and under, with a plaited rim and two ears."""
    k = life.Kit()
    many = 27                                                                   # an odd number of stakes, so that the weave closes
    out = lambda h: wide * (0.74 + 0.26 * min(1.0, h / high) ** 0.6)
    turns = int(high / 0.0085)
    t = np.linspace(0, 2 * pi * turns, turns * many * 4)
    h = t / (2 * pi * turns) * high
    w = np.array([out(x) for x in h]) + 0.0038 * np.sin(t * many / 2) + np.interp(h, [0, high], [0, 0.002])
    k.tube(np.column_stack([w * np.cos(t), w * np.sin(t), h + 0.006]), 0.0043, L["cane"], 6)
    for i in range(many):
        a = 2 * pi * (i + 0.25) / many
        k.tube([(out(z) * cos(a), out(z) * sin(a), z + 0.004) for z in np.linspace(0, high, 7)], 0.0036, L["stake"], 6)
    for f in (0, pi):                                                           # the plait of the rim
        t = np.linspace(0, 2 * pi, 301)[:-1]
        k.tube(np.column_stack([(out(high) + 0.0065 * np.cos(17 * t + f)) * np.cos(t), (out(high) + 0.0065 * np.cos(17 * t + f)) * np.sin(t), high + 0.010 + 0.0065 * np.sin(17 * t + f)]), 0.0066, L["cane"], 7, True)
    for s in (0, pi):
        for f in (0, pi):
            t = np.linspace(-0.30, 0.30, 26)
            up = 0.062 * (1 - (t / 0.30) ** 2) ** 0.5
            k.tube(np.column_stack([(out(high) + 0.004 * np.cos(30 * t + f)) * np.cos(t + s), (out(high) + 0.004 * np.cos(30 * t + f)) * np.sin(t + s), high + 0.012 + up + 0.004 * np.sin(30 * t + f)]), 0.0050, L["cane"], 6)
    k.turned([(0, 0.010), (out(0) - 0.004, 0.010)], L["stake"], n=many)
    floor = high * dict(eggs=0.80, lemons=0.66, walnuts=0.82, almonds=0.90).get(what, 0.6)
    if what:
        k.turned([(0, floor), (out(floor) - 0.006, floor - 0.004)], L["straw"], n=36)
    inner = 2 * (out(high) - (0.034 if what == "lemons" else 0.012))
    heap = Heap(k, r, inner, inner, floor, True)
    if what == "eggs":
        for _ in range(420):                                                    # straw under them and sticking out at the rim
            a, q, e = r.uniform(0, 6.28), inner / 2 * r.uniform(0.2, 1.0) ** 0.5, r.uniform(0, 6.28)
            c = np.array([q * cos(a), q * sin(a), floor + r.uniform(0.0, 0.030)])
            d = np.array([cos(e), sin(e), r.uniform(-0.15, 0.35)]) * r.uniform(0.02, 0.06)
            k.tube([c - d, c + (0, 0, r.uniform(-0.006, 0.010)), c + d], 0.0011, L["straw"], 4)
        heap.drop(66, 0.0275, 0.0212, egg(L), 0.050)
    if what == "almonds":
        heap.drop(620, 0.0150, 0.0088, nut(L["almond"], 1.75, shape=lambda t: 1.05 - 0.35 * t), 0.060, tries=5)
    if what == "walnuts":
        heap.drop(300, 0.0180, 0.0165, nut(L["walnut"], 1.12, 2, 0.05, n=12, rows=9), 0.060, tries=6)
    if what == "lemons":
        lie, girth = [], 0.0343                                                 # half the scan's own thickness
        heap.drop(44, 0.0345, 0.0285, lambda k, r, m, half, thick: lie.append(m @ Matrix.Rotation(r.uniform(0, 6.28), 4, "X") @ Matrix.Rotation(pi / 2, 4, "Y") @ Matrix.Scale(thick / girth, 4)), 0.060)
        return k.mesh(f"Stall • Basket, {name}"), scans.heap("lemon", f"Stall • In the basket, {name}", lie)
    return k.mesh(f"Stall • Basket, {name}")


def sack(L, r, k, x, y, look, name, size=1.0, fill=None, grain=0.0052, long=1.0, flat=1.0):
    """A full sack with its neck rolled down, as the shops have it, but of real jute, and with every pea of the top layers lying there."""
    n, m = 96, 46
    a, h = np.meshgrid(np.arange(n + 1) * 2 * pi / n, np.linspace(0, 1, m))
    p = [r.uniform(0, 2 * pi) for _ in range(8)]
    knots = [0, 0.03, 0.12, 0.35, 0.62, 0.82, 0.88, 0.93, 0.965, 0.985, 1]
    body = np.interp(h, knots, [0.150, 0.190, 0.222, 0.232, 0.222, 0.199, 0.208, 0.2145, 0.2125, 0.204, 0.186])
    up = np.interp(h, knots, [0.0, 0.004, 0.050, 0.180, 0.330, 0.432, 0.436, 0.448, 0.466, 0.470, 0.462])
    slump = 0.016 * np.sin(2 * a + p[0] + 2 * h) + 0.010 * np.sin(3 * a + p[1] - 4 * h)
    fold = lambda many, q, w: np.abs(np.sin(many * a / 2 + q + w * np.sin(3 * a + q))) ** 0.6 - 0.6
    top, foot = np.clip((h - 0.52) / 0.32, 0, 1) * np.clip((1.0 - h) / 0.10, 0, 1), np.clip((0.30 - h) / 0.25, 0, 1)
    crease = 0.012 * top * fold(18, p[2], 0.5) + 0.009 * foot * fold(14, p[3], 0.6) + 0.004 * np.sin(9 * a + 14 * h + p[4]) * np.sin(11 * h + p[5])
    rad = (body + slump * np.sin(pi * np.clip(h, 0, 0.9)) + crease) * size
    lean = 0.030 * h ** 1.5
    cx, cy = x + 0.030 * cos(p[6]), y + 0.030 * sin(p[6])
    q = np.stack([x + rad * np.cos(a) + lean * np.cos(p[6]), y + rad * np.sin(a) + lean * np.sin(p[6]), (up + 0.010 * h * np.sin(2 * a + p[7])) * size], -1)
    q[:, -1] = q[:, 0]
    first = k.n
    k.grid(q, L["jute"][r.randrange(3)])
    way = np.concatenate([np.zeros((1, n + 1)), np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=2), 0)])
    k.laid.append((first, np.stack([a * 0.21 * size, way, 0 * a], -1).reshape(-1, 3)))
    # The pease within: a dull bed, and the top two layers grain by grain
    R, z0 = 0.176 * size, 0.432 * size
    bed = lambda d: z0 + 0.046 * size * (1 - (d / R) ** 2)
    k.grid([[(cx + d * cos(t), cy + d * sin(t), bed(d) - grain * 0.9) for t in np.linspace(0, 2 * pi, 37)] for d in np.linspace(0.0005, R * 1.09, 8)], L[look], flip=True)
    step = grain * 1.80
    for layer in range(2):
        count = int((R / step) ** 2 * 3.5 * (1.0 if layer == 0 else 0.55))
        for i in range(count):
            d, t = R * 0.985 * ((i + 0.5) / count) ** 0.5, i * 2.39996 + layer
            d, t = d + r.gauss(0, grain * 0.28), t + r.gauss(0, grain * 0.28) / max(d, 0.01)
            c = (cx + d * cos(t), cy + d * sin(t), bed(d) + layer * grain * 1.15 + r.gauss(0, grain * 0.22))
            e = Matrix.Translation(c) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(r.gauss(0, 0.35), 4, "Y") @ Matrix.Rotation(r.gauss(0, 0.35), 4, "X") @ Matrix.Scale(flat, 4, (0, 0, 1))
            ball(k, e, L[look], grain * r.uniform(0.90, 1.08), long, (lambda t: 0.90 + 0.42 * (2 * t - 1) ** 2) if long > 1.2 else None, 8, 7)


def scoop(L, k, m):
    """A tinned scoop with a wooden handle."""
    t = np.linspace(-1.9, 1.9, 15)
    rows = [[(m @ Vector((x, w * sin(a), w * (0.55 - cos(a)))))[:] for a in t] for x, w in ((0.0, 0.034), (0.012, 0.040), (0.09, 0.044), (0.13, 0.043))]
    k.grid(rows, L["zinc"])
    k.grid([[(Vector(q) + (m.to_3x3() @ Vector((0, 0, 0.0008))))[:] for q in row] for row in rows], L["zinc"], flip=True)
    k.grid([rows[0], [np.mean(rows[0], axis=0)] * 15], L["zinc"])
    k.tube([(m @ Vector(p))[:] for p in ((0.002, 0, 0.012), (-0.020, 0, 0.016), (-0.060, 0, 0.022), (-0.105, 0, 0.026))], [0.007, 0.010, 0.013, 0.010], L["wood"], 10)


def balance(L):
    """A counter scale of the kind named after Roberval: an iron stand, two pointers that meet when it is level, and two brass pans above the beam."""
    k = life.Kit()
    e, b, i = L["enamel"], L["brass"], L["iron"]
    # The stand is cast hollow, swelling to its foot, with a gilt line round it
    out = lambda u, w, r: [(u * cx + r * cos(a), w * cy + r * sin(a)) for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [radians(a0 + 15 * q) for q in range(7)]]
    rows = [(0.232, 0.098, 0.018, 0.014), (0.232, 0.098, 0.018, 0.026), (0.222, 0.090, 0.018, 0.034), (0.205, 0.076, 0.018, 0.046), (0.196, 0.066, 0.020, 0.075), (0.190, 0.058, 0.022, 0.098), (0.180, 0.048, 0.022, 0.108), (0.05, 0.02, 0.012, 0.112)]
    ring = [[(x, y, z) for x, y in out(u - r, w - r, r)] for u, w, r, z in rows]
    k.grid(ring, e, True)
    k.add(ring[-1], [tuple(range(28))], e)
    k.add(ring[0], [tuple(range(28))[::-1]], e)
    for u, w, r, z in ((0.2065, 0.0775, 0.018, 0.0452),):
        k.tube([(x, y, z) for x, y in out(u - r, w - r, r)], 0.0012, L["gilt"], 6, True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.turned([(0, 0), (0.013, 0), (0.015, 0.005), (0.011, 0.015), (0, 0.015)], i, (sx * 0.200, sy * 0.070, 0), n=16)
    # The beam shows at the two ends, with its forks and the pans' rods
    for s in (-1, 1):
        k.box(*sorted((s * 0.120, s * 0.172)), -0.013, 0.013, 0.100, 0.117, i, 0.003)
        k.turned([(0.0065, 0.100), (0.0065, 0.150), (0.030, 0.152), (0.030, 0.156), (0, 0.156)], i, (s * 0.146, 0, 0), n=20)
        for a in range(4):
            t = pi / 4 + a * pi / 2
            k.tube([(s * 0.146 + 0.010 * cos(t), 0.010 * sin(t), 0.150), (s * 0.146 + 0.045 * cos(t), 0.045 * sin(t), 0.1555), (s * 0.146 + 0.070 * cos(t), 0.070 * sin(t), 0.1628)], [0.0045, 0.0040, 0.0034], i, 8)
        # A spun brass pan, 24 cm across, with a rolled lip
        pan = [(0, 0.1660), (0.060, 0.1668), (0.088, 0.1720), (0.106, 0.1830), (0.1165, 0.1985), (0.1190, 0.2045), (0.1212, 0.2050), (0.1212, 0.2030), (0.1180, 0.1965), (0.1072, 0.1815), (0.0888, 0.1705), (0.060, 0.1652), (0, 0.1645)]
        k.turned(pan[::-1], b, (s * 0.146, 0, 0), n=72)
    # Two swan's-neck pointers in the middle
    for s in (-1, 1):
        k.tube([(s * 0.050, 0, 0.108), (s * 0.044, 0, 0.128), (s * 0.018, 0, 0.140), (s * 0.0045, 0, 0.150), (s * 0.0030, 0, 0.166)], [0.0042, 0.0040, 0.0034, 0.0026, 0.0010], b, 10)
    k.box(-0.0165, 0.0165, -0.060, -0.0575, 0.066, 0.082, b, 0.0008)                              # the maker's plate, left blank
    return k.mesh("Stall • Balance")


def weights(L, r):
    """Iron weights with a ring let into the top, and the small brass ones in their block."""
    k = life.Kit()
    x = 0.0
    for size in (0.043, 0.035, 0.028, 0.023):                                   # two kilos, one, a half, two hundred grammes
        x += size
        c, turn = (x, r.uniform(-0.006, 0.006), 0), r.uniform(0, 1.05)
        k.turned([(0, 0), (size * 0.94, 0), (size, size * 0.07), (size * 0.90, size * 1.15), (size * 0.82, size * 1.24), (size * 0.40, size * 1.24), (size * 0.36, size * 1.14), (0, size * 1.14)], L["iron"], c, n=6, start=turn)
        k.tube([(c[0] + size * 0.26 * cos(t), c[1] + size * 0.26 * sin(t), size * 1.19 + 0.0015) for t in np.linspace(0, 2 * pi, 25)[:-1]], size * 0.055, L["iron"], 7, True)
        x += size + 0.012
    k.box(x + 0.004, x + 0.150, -0.021, 0.021, 0, 0.026, L["wood"], 0.003)
    for i, size in enumerate((0.0125, 0.0105, 0.0088, 0.0070, 0.0056)):
        c = (x + 0.024 + 0.026 * i, 0, 0.020)
        k.turned([(0, 0), (size, 0), (size, size * 2.1), (size * 0.92, size * 2.2), (size * 0.34, size * 2.2), (size * 0.30, size * 2.6), (size * 0.62, size * 3.0), (size * 0.66, size * 3.4), (size * 0.40, size * 3.8), (0, size * 3.9)], L["brass"], c, n=28)
    return k.mesh("Stall • Weights")


def stool(L):
    """A low chair with a rush seat, the kind that stands behind every stall in the Aegean."""
    k = life.Kit()
    w, d, z = 0.185, 0.170, 0.42
    for sx in (-1, 1):
        k.tube([(sx * w, -d, 0), (sx * w, -d, z + 0.025)], 0.0165, L["wood"], 12)
        k.tube([(sx * (w + 0.004), d + 0.028, 0), (sx * w, d, z), (sx * (w - 0.004), d + 0.052, 0.84)], [0.0155, 0.0170, 0.0140], L["wood"], 12)
        for h in (0.13, 0.26):
            k.tube([(sx * w, -d, h), (sx * w, d + 0.012, h)], 0.0095, L["wood"], 9)
    for y in (-d, d + 0.010):
        for h in (0.17, 0.30):
            k.tube([(-w, y, h), (w, y, h)], 0.0095, L["wood"], 9)
    for h in (0.60, 0.72, 0.82):
        y = d + 0.052 * (h - z) / (0.84 - z)
        a = np.linspace(-w, w, 11)
        k.grid([[(x, y + 0.014 * (1 - (x / w) ** 2) + o, h + e) for x in a] for e, o in ((-0.024, 0.0045), (0.024, 0.0045), (0.024, -0.0045), (-0.024, -0.0045), (-0.024, 0.0045))], L["wood"])
    for i in range(46):                                                         # rush cord wound round the frame from the four sides
        t = -1 + 2 * (i + 0.5) / 46
        dip = 0.010 * (1 - t * t)
        for a, b, along in ((w, d, 0), (d, w, 1)):
            e = abs(t)
            run = [(t * a, s * b * q) for s, q in ((-1, 1.05), (-1, e), (1, e), (1, 1.05))]
            top = [((x, y) if not along else (y, x)) + (z + 0.012 - dip * (abs(y) < b), ) for x, y in run]
            for m in (top[:2], top[2:]):
                k.tube([m[0], tuple((np.array(m[0]) + np.array(m[1])) / 2), m[1]], 0.0052, L["rush"], 6)
    return k.mesh("Stall • Rush chair")


# Where it stands ----------------------------------------------------------------------------------------------------------------------------------

def spot(stall, across, back, z=0.0, turn=0.0, tip=0.0, floor=False):
    """across from the stall's middle to the right as the customer sees it, back from its front edge towards the wall. tip lifts the far side."""
    a, b = STALLS[stall]
    r = EDGE + back
    w = radians((a + b) / 2) - across / (EDGE + 0.6)
    return Matrix.Translation((r * cos(w), r * sin(w), (FLOOR if floor else TOP) + z)) @ Matrix.Rotation(w - pi / 2 + radians(turn), 4, "Z") @ Matrix.Rotation(radians(tip), 4, "X")


ORDER = (                                   # by stall: what each crate column holds from front to back, and what stands between
    ("potato potato potato", "potato potato onion", "onion onion onion", "SCALE", "carrots carrots garlic", "artichoke artichoke artichoke"),
    ("greens greens", "greens greens artichoke", "artichoke artichoke artichoke", "artichoke artichoke artichoke", "SCALE", "beans beans beans", "beans beans", "BASKET lemons"),
    ("onion onion onion", "onion onion potato", "potato potato potato", "potato potato potato", "SACKS", "garlic garlic onion", "SCALE", "carrots carrots carrots"),
    ("orange orange orange", "orange orange orange", "SCALE", "lemon lemon lemon", "lemon lemon lemon", "BASKET lemons"),
    ("BASKET eggs", "BASKET eggs", "SCALE", "BASKET almonds", "BASKET walnuts", "garlic garlic garlic", "onion onion onion"),
    ("carrots carrots", "greens greens greens", "greens greens", "SCALE", "artichoke artichoke beans", "beans beans beans", "beans beans beans", "BASKET eggs"),
    ("lemon lemon lemon", "SCALE", "orange orange orange", "orange orange orange", "BASKET lemons"),
    ("SACKS", "BASKET almonds", "SCALE", "BASKET walnuts", "garlic garlic", "potato potato onion"),
    ("beans beans beans", "artichoke artichoke artichoke", "SCALE", "greens greens greens", "greens greens", "carrots carrots carrots"),
    ("orange orange orange", "orange orange lemon", "lemon lemon lemon", "SCALE", "BASKET eggs", "EMPTY"),
    ("artichoke artichoke", "orange orange orange", "orange orange lemon", "lemon lemon lemon", "SCALE", "lemon lemon lemon", "orange orange orange", "BASKET lemons"),
    ("EMPTY", "greens greens", "beans beans greens", "SCALE", "lemon lemon lemon", "orange orange orange"),
)
SACKS = {2: ("white", "chick", "lentil"), 7: ("chick", "white", "lentil", "chick"), 4: ("lentil", "white")}


def tops():
    """The counters, front and top: polished terrazzo with chips of marble, as the book has them."""
    made = M.terrazzo("Market stalls", "d3cbba", ("efeae0", "a79f92", "c3a58c", "7f7a72"), 0.20, 110)
    n = 0
    for o in bpy.data.objects:
        if o.type == "MESH" and "counter_" in o.name:
            for i in range(len(o.data.materials)):
                o.data.materials[i] = made
            n += 1
    return n


def clear_floor(home):
    """The plan of 1934 draws sixteen columns in the ring and nothing else. The older study stood two square props of the upper wing on its floor: out."""
    n = 0
    for o in [o for o in bpy.data.objects if o.type == "MESH" and "Wing ground support" in o.name]:
        p = home.inverted() @ (sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8)
        if hypot(p.x, p.y) < 14.4:
            bpy.data.objects.remove(o, do_unlink=True)
            n += 1
    return n


def stock(scene, matrix):
    """Lay out the twelve stalls. Crates and baskets are drawn a few times each and used over and over, turned about, so that the court stays light."""
    L, r = looks(), random.Random(1938)
    group = bpy.data.collections.new("Set • Market morning")
    group["not"] = ELSEWHERE
    scene.collection.children.link(group)
    store, home, count = {}, Matrix(matrix), 0

    def one(kind, make, many):
        if kind not in store:
            store[kind] = [make(i) for i in range(many)]
        return r.choice(store[kind])

    def put(mesh, place):
        nonlocal count
        if isinstance(mesh, tuple):                                             # a crate and what is in it
            for m in mesh:
                put(m, place)
            return
        count += 1
        o = bpy.data.objects.new(f"{mesh.name} • {count}", mesh)
        o.matrix_world = home @ place
        group.objects.link(o)

    full = lambda what: one(what, lambda i: crate(L, random.Random(f"{what} {i}"), what, f"{what} {i}"), 3)
    empty = lambda: one("empty", lambda i: crate(L, random.Random(f"empty {i}"), None, f"empty {i}"), 3)
    held = lambda what: one("basket " + what, lambda i: basket(L, random.Random(f"{what} {i}"), f"{what} {i}", what=what), 2)
    over = Matrix.Translation((0, 0, 0.140)) @ Matrix.Rotation(pi, 4, "X")       # a crate turned over, standing on the ends of its posts
    k = life.Kit()                                                              # what is made once and lies in one place alone

    def batten(place, z):
        k.box(-0.225, 0.225, 0.118, 0.142, 0.001, z, L["old"], 0.002, place)

    for stall, plan in enumerate(ORDER):
        wide = {"SCALE": 0.66, "BASKET": 0.53, "SACKS": 0.62, "EMPTY": 0.52}
        size = [wide.get(c.split()[0], 0.488) for c in plan]
        a, b = STALLS[stall]
        room = radians(b - a) * (EDGE + 0.6) - 0.36
        gap = max(0.0, (room - sum(size)) / (len(plan) - 1))
        x = -(sum(size) + gap * (len(plan) - 1)) / 2
        if x < -room / 2 - 0.02:
            print("STALL", stall + 1, "is overfull by", round(-2 * x - room, 2), "m", flush=True)
        for c, w in zip(plan, size):
            m, words = x + w / 2, c.split()
            if words[0] == "SCALE":
                turn = r.uniform(-7, 7)
                put(one("scale", lambda i: balance(L), 1), spot(stall, m, 0.36, 0, turn))
                put(one("weights", lambda i: weights(L, r), 1), spot(stall, m - 0.17, 0.115, 0, r.uniform(-5, 5)))
                shelf = Shelf(k, L, spot(stall, m, 0.36, 0.166, turn))
                shelf.real = REAL
                if stall != 10:                                                 # this one is seen from behind (moves.py, the market's "hero")
                    put(empty(), spot(stall, m + 0.02, 1.02, 0.0, r.uniform(-6, 6)))
                    put(empty(), spot(stall, m + 0.03, 1.02, 0.128, r.uniform(-9, 9)))
                here = plan.index("SCALE")
                neighbour = next((q.split()[0] for q in (*plan[here + 1:here + 2], *plan[here - 1:here]) if q.split()[0] in shops.FRUIT and q.split()[0] != "artichoke"), None)
                if neighbour:                                # some still have their last purchase in one pan and the iron weight in the other: they stand level
                    s, long, tip, flat = shops.FRUIT[neighbour]
                    for u, v, h in ((-1.12, -0.80, 0), (1.10, -0.72, 0), (0.0, 1.12, 0), (0.02, -0.05, 1)):
                        shops.lump(shelf, 0.146 + u * s, v * s, 0.0035 + s + (0.0026 if abs(u) > 1 else 0) + h * 1.60 * s, s, neighbour, r, long, tip, flat)
                    size, c = 0.035, (-0.146, 0.004, 0.0008)
                    own = life.Kit()
                    own.turned([(0, 0), (size * 0.94, 0), (size, size * 0.07), (size * 0.90, size * 1.15), (size * 0.82, size * 1.24), (size * 0.40, size * 1.24), (size * 0.36, size * 1.14), (0, size * 1.14)], L["iron"], c, n=6, start=0.4)
                    own.tube([(c[0] + size * 0.26 * cos(t), c[1] + size * 0.26 * sin(t), size * 1.19 + 0.0025) for t in np.linspace(0, 2 * pi, 25)[:-1]], size * 0.055, L["iron"], 7, True)
                    o = spot(stall, m, 0.36, 0.166, turn)
                    k.join(own, lambda v: np.array([(o @ Vector(q))[:] for q in v]))
                shelf.put()
                if shelf.fruit:
                    put(scans.heap(neighbour, "Stall • In the pan", shelf.fruit, 1.0), Matrix())
            elif words[0] == "BASKET":
                put(held(words[1]), spot(stall, m, 0.30, 0, r.uniform(0, 360)))
                put(held(words[1]), spot(stall, m + r.uniform(-0.03, 0.03), 0.84, 0, r.uniform(0, 360)))
            elif words[0] == "EMPTY":
                for i in range(4):
                    put(empty(), spot(stall, m + r.uniform(-0.02, 0.02), 0.55 + r.uniform(-0.02, 0.02), 0.128 * i, r.uniform(-5, 5) + 180 * (i % 2)))
            elif words[0] != "SACKS":
                for i, what in enumerate(words):                                # stepped up from the front, each row on crates turned over
                    back, z, tip = 0.215 + 0.345 * i, 0.141 * i, 9.0
                    turn = r.gauss(0, 1.2)
                    put(full(what), spot(stall, m + r.gauss(0, 0.004), back, z + 0.002, turn + 180 * r.randint(0, 1) * 0, tip))
                    batten(spot(stall, m, back, z), 0.045)
                    for h in range(i):
                        put(empty(), spot(stall, m + r.gauss(0, 0.004), back, 0.141 * h) @ over)
                if len(words) == 2 and r.random() < 0.6:
                    put(full(words[-1]), spot(stall, m, 0.98, 0.0, r.gauss(0, 3)))
            x += w + gap
        # Sacks stand on the floor before the stall, and the stallholder's chair in the gap beside it
        if stall in SACKS:
            grains = dict(white=(0.0056, 1.55, 0.78), chick=(0.0050, 1.08, 0.96), lentil=(0.0036, 1.0, 0.48))
            for i, what in enumerate(SACKS[stall]):
                own, (g, long, flat) = life.Kit(), grains[what]
                sack(L, r, own, 0, 0, what, what, r.uniform(0.94, 1.04), grain=g, long=long, flat=flat)
                if i % 2 == 0:
                    scoop(L, own, Matrix.Translation((0.03, -0.05, 0.505)) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(-0.30, 4, "Y"))
                put(own.mesh(f"Stall • Sack of {what}"), spot(stall, (i - (len(SACKS[stall]) - 1) / 2) * 0.545 + (0.9 if stall == 2 else -0.8 if stall == 7 else 0.0), -0.27 + r.uniform(-0.02, 0.02), 0, r.uniform(0, 360), 0, True))
        if stall in (0, 2, 5, 8, 10):
            put(one("chair", lambda i: stool(L), 1), spot(stall, -(room / 2 + 0.62), 0.55, 0, 180 + r.uniform(-28, 28), 0, True))
        for i in range((3, 0, 5, 2, 0, 4, 0, 3, 0, 6, 0, 4)[stall]):             # empties go to the end of the stall, on the floor
            put(empty(), spot(stall, room / 2 + 0.52 + r.uniform(-0.02, 0.02), 0.95 + r.uniform(-0.02, 0.02), 0.128 * i, 90 + r.uniform(-5, 5), 0, True))
    if k.n:
        o = k.object("Set • Market morning, small things")
        o.matrix_world = home
        group.objects.link(o)
    print("MARKET MORNING", tops(), "tops,", clear_floor(home), "props out,", count, "things of", sum(len(v) for v in store.values()), "kinds,", sum(len(m.vertices) for v in store.values() for q in v for m in (q if isinstance(q, tuple) else (q,))), "points", flush=True)
    return group
