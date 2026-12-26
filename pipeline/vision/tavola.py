"""The sunlit end of the dining table in the villa's north flat, laid for coffee.

Everything on it is inferred: no source says what stood on such a table. The pot is the Neapolitan flip pot in aluminium, which Italian households used all through the
1930s: it is turned over once the water boils, so the pot with the spout stands below and the boiler, upside down, on top. Cups, spoon and sugar bowl come from
`bar.py`, the rolls from `shops.py`. The oranges stand for the island's own, which its gardens grew.
"""
from math import cos, pi, sin
import random

import numpy as np
from mathutils import Matrix, Vector

import bar
import life
import materials as M
import shops


def amber(name="Breakfast honey"):
    """Thyme honey: clear, dark amber, lit from behind."""
    def make(full):
        t = M.Tree(full)
        s = t.shader(M.srgb("c97a1c"), 0.03)
        s.inputs["Transmission Weight"].default_value = 0.92
        s.inputs["IOR"].default_value = 1.49
        return t.mat
    return life.pick(name, make)


def napoletana(st, x, y, z, turn):
    """The flip pot after it has been turned over. turn: where the spout points."""
    drum = [(0.0001, 0), (0.0400, 0), (0.0425, 0.0008), (0.0436, 0.0030), (0.0440, 0.0060), (0.0440, 0.0880), (0.0452, 0.0892), (0.0462, 0.0905), (0.0462, 0.0945), (0.0452, 0.0955)]
    top = [(0.0452, 0.0960), (0.0460, 0.0968), (0.0460, 0.1008), (0.0450, 0.1020), (0.0432, 0.1032), (0.0428, 0.1060), (0.0426, 0.1740), (0.0418, 0.1772), (0.0396, 0.1788), (0.0360, 0.1793), (0.0355, 0.1786), (0.0001, 0.1783)]
    st.turned(x, y, z, drum + top, "alu", 1, 64)
    c, s = cos(turn), sin(turn)
    at = lambda r, h, w=0.0: (x + r * c - w * s, y + r * s + w * c, z + h)
    st.rod([at(0.040, 0.046), at(0.052, 0.055), at(0.062, 0.070), at(0.071, 0.087), at(0.078, 0.094)], (0.0115, 0.0098, 0.0080, 0.0066, 0.0058), "alu", 24)
    for lo, hi, out in ((0.020, 0.078, 0.034), (0.110, 0.164, 0.032)):                  # two flat handles, one above the other, away from the spout
        loop = [(-0.0425, hi), (-0.0425 - out * 0.6, hi + 0.001), (-0.0425 - out, hi - 0.010), (-0.0425 - out, (lo + hi) / 2), (-0.0425 - out * 0.92, lo + 0.010), (-0.0425 - out * 0.55, lo + 0.001), (-0.0425, lo)]
        p = life.spline(loop, 40)
        d = np.gradient(p, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        rows = []
        for w, t in ((-0.0052, -0.0011), (0.0052, -0.0011), (0.0058, 0.0), (0.0052, 0.0011), (-0.0052, 0.0011), (-0.0058, 0.0)):
            rows.append([at(q[0] - t * e[1], q[1] + t * e[0], w) for q, e in zip(p, d)])
        n = len(p)
        st.add(sum(rows, []), [(i * n + j, i * n + j + 1, (i + 1) % 6 * n + j + 1, (i + 1) % 6 * n + j) for i in range(6) for j in range(n - 1)], "alu", True)
        for h in (lo, hi):
            st.ball(*at(-0.0445, h), 0.0028, "alu")


def plate(st, x, y, z, r=0.098):
    k = r / 0.098
    st.turned(x, y, z, [(q * k, h) for q, h in [(0.0001, 0.0030), (0.044, 0.0030), (0.046, 0.0004), (0.049, 0.0), (0.052, 0.0024), (0.066, 0.0085), (0.080, 0.0125), (0.0965, 0.0175), (0.0980, 0.0188), (0.0968, 0.0199),
                                                (0.080, 0.0152), (0.067, 0.0112), (0.055, 0.0058), (0.048, 0.0050), (0.0001, 0.0050)]], "china", 1, 72)
    st.turned(x, y, z, [(q * k, h) for q, h in ((0.0905, 0.01846), (0.0925, 0.01895), (0.0945, 0.01950))], "blue", 1, 72)


def honey(st, x, y, z):
    """A low glass jar, two thirds full."""
    st.turned(x, y, z, [(0.0001, 0), (0.0300, 0), (0.0325, 0.0015), (0.0335, 0.0050), (0.0335, 0.0560), (0.0320, 0.0610), (0.0290, 0.0640), (0.0290, 0.0700), (0.0302, 0.0712), (0.0302, 0.0735), (0.0285, 0.0745),
                        (0.0262, 0.0735), (0.0262, 0.0640), (0.0288, 0.0600), (0.0305, 0.0550), (0.0305, 0.0070), (0.0290, 0.0050), (0.0001, 0.0048)], "glass", 1, 56)
    st.turned(x, y, z, [(0.0001, 0.0046), (0.0291, 0.0048), (0.0307, 0.0068), (0.0307, 0.0455), (0.0300, 0.0446), (0.0001, 0.0444)], "honey", 1, 56)


def orange(k, r, at, size, look):
    """One fruit: a hair flattened, a dimple at the stalk with its small green star, never upright."""
    way = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.2, 1))).normalized()
    turn = Vector((0, 0, 1)).rotation_difference(way).to_matrix().to_4x4()
    m = Matrix.Translation(at) @ turn @ Matrix.Rotation(r.uniform(0, 6), 4, "Z")
    n, rows, phase = 48, [], r.uniform(0, 6)
    for a in np.linspace(0.02, pi - 0.02, 34):
        high = size * 0.965 * cos(a) - size * 0.075 * np.exp(-(a / 0.20) ** 2)
        rows.append([m @ Vector((size * sin(a) * (1 + 0.010 * cos(3 * q + phase) * sin(a)) * cos(q), size * sin(a) * (1 + 0.010 * cos(2 * q - phase)) * sin(q), high)) for q in np.arange(n) * 2 * pi / n])
    k.grid(rows, look, True)
    star, foot = [], size * 0.89
    for i in range(10):
        q, w = i * pi / 5, 0.0044 if i % 2 == 0 else 0.0020
        star.append(m @ Vector((w * cos(q), w * sin(q), foot + 0.0014)))
    k.add(star + [m @ Vector((0, 0, foot + 0.0026))], [(i, (i + 1) % 10, 10) for i in range(10)], life.pick("Orange stalk", lambda f: M.paint(f, "5b6a34", 0.7)))


def napkin(st, r, x, y, turn, wide=0.150, deep=0.118):
    """A linen napkin folded in three, laid down by hand: one cloth running back and forth, thick and round at its folds, with a hem, and its free corner a little up."""
    n, m, a = 30, 34, wide / 2
    gap = lambda d: 0.0016 + 0.0046 * np.exp(-d / 0.016)                                     # between two leaves, d from their common fold
    low = lambda u: np.full_like(u, 0.0009)
    one = lambda u: low(u) + gap(a - u)
    two = lambda u: one(u) + gap(a + u)
    path, leafs = [], []

    def go(u, w, leaf):
        path.extend(zip(u, w))
        leafs.extend([leaf] * len(u))

    def turned(side, z0, z1, leaf):
        t = np.linspace(-pi / 2, pi / 2, 9)[1:-1]
        rad = (z1 - z0) / 2
        go(side * (a + 1.25 * rad * np.cos(t)), (z0 + z1) / 2 + rad * np.sin(t), leaf)
    u = np.linspace(-a + 0.004, a, n)
    go(u, low(u), 0.0)
    turned(1, float(low(np.array(a))), float(one(np.array(a))), 0.5)
    u = np.linspace(a, -a, n)
    go(u, one(u), 1.0)
    turned(-1, float(one(np.array(-a))), float(two(np.array(-a))), 1.5)
    u = np.linspace(-a, a - 0.007, n)
    go(u, two(u), 2.0)
    p, leafs = np.array(path), np.array(leafs)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    out = np.column_stack([-d[:, 1], d[:, 0]]) * 0.00055
    b = np.linspace(-1, 1, m)
    ph = [r.uniform(0, 6) for _ in range(5)]

    def skin(side):
        rows = []
        for (px, pz), (ox, oz), leaf in zip(p, out, leafs):
            edge = 1 + 0.010 * sin(26 * px + ph[0] + leaf) + 0.008 * (leaf - 1) * cos(ph[1])
            top = min(leaf / 2, 1.0)
            hem = 0.00035 * (abs(b) * deep / 2 > deep / 2 - 0.006)
            puff = top * (0.0011 * np.sin(31 * px + 2.4 * b + ph[2]) * np.cos(2.1 * b + ph[3]) + 0.0007 * np.sin(4.3 * b - 17 * px + ph[4])) + top * 0.0010
            corner = 0.010 * max(0.0, (px + a) / (2 * a)) ** 7 * np.clip(b, 0, 1) ** 7 * (leaf == 2.0)
            sway = 0.0010 * np.sin(2.6 * b + ph[1]) * (1 + leaf) * 0.6
            rows.append([(px + side * ox + sw, bb * edge * deep / 2, max(pz + side * oz + pu + co + side * he, 0.0003 if side < 0 else 0.0010)) for bb, pu, co, sw, he in zip(b, puff, corner, sway, hem)])
        return np.array(rows)
    up, under = skin(1), skin(-1)
    c, e = len(p), len(p) * m
    f = [(k * m + q, (k + 1) * m + q, (k + 1) * m + q + 1, k * m + q + 1) for k in range(c - 1) for q in range(m - 1)]
    rim = [k * m for k in range(c)] + [(c - 1) * m + q for q in range(1, m)] + [k * m + m - 1 for k in range(c - 2, -1, -1)] + [q for q in range(m - 2, 0, -1)]
    with st.at(x, y, turn):
        st.add([tuple(v) for v in up.reshape(-1, 3)] + [tuple(v) for v in under.reshape(-1, 3)],
               [g[::-1] for g in f] + [tuple(e + k for k in g) for g in f] + [(rim[k], rim[(k + 1) % len(rim)], e + rim[(k + 1) % len(rim)], e + rim[k]) for k in range(len(rim))], "linen", True)


def coffee(group, x, y, z, seed=8):
    """The pot, two cups, sugar, honey, rolls and a folded napkin about (x, y) on a cloth at height z. Light and window are at -y."""
    r = random.Random(seed)
    st = shops.Store((x, y, z), (1, 0, 0), (0, 1, 0))
    st.turned(-0.090, -0.015, 0, [(0.0001, 0), (0.060, 0), (0.0615, 0.0015), (0.0615, 0.0065), (0.060, 0.0080), (0.0001, 0.0080)], "cork", 1, 56)
    napoletana(st, -0.090, -0.015, 0.0082, 2.75)
    bar.saucer(st, 0.075, 0.075, 0)
    bar.cup(st, 0.075, 0.075, 0.0058, 0.5, full=True)
    bar.spoon(st, 0.058, 0.110, 0.0125, 1.02)
    bar.saucer(st, -0.225, 0.150, 0)
    bar.cup(st, -0.225, 0.150, 0.0058, 2.2)
    bar.spoon(st, -0.262, 0.182, 0.0135, 1.1)
    bar.sugar(st, 0.050, -0.125, 0)
    honey(st, 0.165, -0.060, 0)
    plate(st, 0.250, 0.075, 0, 0.108)
    for px, py, turn, up in ((0.216, 0.066, 1.25, 0.0050), (0.280, 0.080, 1.60, 0.0050)):
        shops.loaf(st, px, py, up, turn, "small", bake="crust")
    napkin(st, r, -0.060, 0.235, 0.30)
    mats = shops.paints()
    mats.update(alu=life.metal("Flip pot aluminium", "cbc9c3", 0.32, 0.03), honey=amber(), crust=M.crust("Refectory rolls", "c39a62", "9a6c3c"),
                cork=life.pick("Table cork", lambda f: M.plaster(f, "b08a5e", 0.9, 1.4, 0.0)))
    return st.make("A North • Coffee on the table", mats, group)


def fill(group, x, y, z, seed=3):
    """Five oranges in the glazed bowl on the table. z: the table's height."""
    r, k = random.Random(seed), life.Kit()
    skin = life.pick("Table oranges", lambda f: M.fruit(f, "e8891c", "f09a2a", 0.40, 1.0))
    size = 0.0375
    for i in range(4):
        q = i * pi / 2 + 0.4
        orange(k, r, (x + 0.0565 * cos(q), y + 0.0565 * sin(q), z + 0.0705), size * r.uniform(0.97, 1.02), skin)
    orange(k, r, (x + 0.002, y - 0.001, z + 0.121), size, skin)
    o = k.object("A North • Oranges", 60)
    group.objects.link(o)
    return o
