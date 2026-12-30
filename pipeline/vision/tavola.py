"""The sunlit end of the dining table in the villa's north flat, laid for coffee.

Everything on it is inferred: no source says what stood on such a table. The pot is the Neapolitan flip pot in aluminium, which Italian households used all through the
1930s: it is turned over once the water boils, so the pot with the spout stands below and the boiler, upside down, on top. Cups, spoon and sugar bowl come from
`bar.py`, the croissants from a photographic scan (`scans.py`), the napkin from `wardrobe.py`. The oranges stand for the island's own, which its gardens grew.
"""
from math import cos, pi, sin
import random

import numpy as np
from mathutils import Matrix, Vector

import bar
import life
import materials as M
import scans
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
    """The flip pot when the coffee has run through: the boiler and the sieve are lifted off and the lid is on. turn: where the spout points."""
    drum = [(0.0001, 0), (0.0400, 0), (0.0425, 0.0008), (0.0436, 0.0030), (0.0440, 0.0060), (0.0440, 0.0880), (0.0452, 0.0892), (0.0462, 0.0905), (0.0462, 0.0945), (0.0452, 0.0955)]
    top = [(0.0456, 0.0958), (0.0466, 0.0962), (0.0470, 0.0972), (0.0468, 0.0984), (0.0456, 0.0992), (0.0430, 0.0997), (0.0390, 0.1016), (0.0300, 0.1044), (0.0190, 0.1062), (0.0080, 0.1069), (0.0062, 0.1072), (0.0058, 0.1080), (0.0056, 0.1096), (0.0001, 0.1096)]
    st.turned(x, y, z, drum + top, "alu", 1, 64)
    st.turned(x, y, z, bar.eased([(0.0001, 0.1094), (0.0060, 0.1095), (0.0078, 0.1105), (0.0098, 0.1140), (0.0104, 0.1172), (0.0092, 0.1204), (0.0060, 0.1222), (0.0001, 0.1227)]), "bakelite", 1, 48)
    c, s = cos(turn), sin(turn)
    at = lambda r, h, w=0.0: (x + r * c - w * s, y + r * s + w * c, z + h)
    # The spout: a cone of sheet drawn to a curve, its mouth cut level and turned out to a thin lip, open to the coffee inside.
    axis = life.spline([(0.036, 0.043), (0.052, 0.053), (0.063, 0.069), (0.072, 0.087), (0.080, 0.0965)], 34)
    d = np.gradient(axis, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    wide = np.interp(np.linspace(0, 1, 34), (0, 0.3, 0.6, 0.93, 1), (0.0135, 0.0100, 0.0076, 0.0060, 0.0066))
    far, n = np.linspace(0, 1, 34), 40
    ring = lambda i, r: [at(axis[i][0] - r * cos(q) * d[i][1], axis[i][1] + r * cos(q) * (d[i][0] * (1 - far[i] ** 6) + 0.35 * far[i] ** 6), r * sin(q)) for q in np.arange(n) * 2 * pi / n]
    rows = [ring(i, wide[i]) for i in range(34)] + [ring(33, wide[33] - 0.0003)] + [ring(i, wide[i] - 0.0008) for i in range(32, 9, -1)]
    st.add(sum(rows, []), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)], "alu", True)
    for lo, hi, out in ((0.020, 0.078, 0.034),):                                        # one flat handle, away from the spout
        loop = [(-0.0425, hi), (-0.0425 - out * 0.6, hi + 0.001), (-0.0425 - out, hi - 0.010), (-0.0425 - out, (lo + hi) / 2), (-0.0425 - out * 0.92, lo + 0.010), (-0.0425 - out * 0.55, lo + 0.001), (-0.0425, lo)]
        p = life.spline(loop, 90)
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
    st.turned(x, y, z, bar.eased([(0.0001, 0.0016), (0.0230, 0.0014), (0.0290, 0.0), (0.0322, 0.0012), (0.0335, 0.0050), (0.0337, 0.0300), (0.0335, 0.0560), (0.0320, 0.0610), (0.0292, 0.0645), (0.0288, 0.0690), (0.0300, 0.0708), (0.0304, 0.0724),
                        (0.0298, 0.0742), (0.0280, 0.0748), (0.0264, 0.0736), (0.0261, 0.0690), (0.0265, 0.0640), (0.0294, 0.0600), (0.0311, 0.0550), (0.0313, 0.0300), (0.0311, 0.0090), (0.0285, 0.0056), (0.0001, 0.0050)]), "tumbler", 1, 96)
    # The honey is a hair wider than the hollow it fills, so that no film of air lies between it and the glass, and climbs the wall a little.
    st.turned(x, y, z, bar.eased([(0.0001, 0.0048), (0.0286, 0.0054), (0.0312, 0.0090), (0.03145, 0.0300), (0.0314, 0.0452), (0.0310, 0.0456), (0.0296, 0.0443), (0.0260, 0.0438), (0.0001, 0.0437)]), "honey", 1, 96)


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


def coffee(group, x, y, z):
    """The pot, two cups, sugar, honey and two croissants about (x, y) on a cloth at height z. The napkin is real cloth and comes from wardrobe.py. Light and window are at -y."""
    st = shops.Store((x, y, z), (1, 0, 0), (0, 1, 0))
    st.turned(-0.090, -0.015, 0, [(0.0001, 0), (0.060, 0), (0.0615, 0.0015), (0.0615, 0.0065), (0.060, 0.0080), (0.0001, 0.0080)], "cork", 1, 56)
    napoletana(st, -0.090, -0.015, 0.0082, 2.75)
    bar.saucer(st, 0.075, 0.075, 0, near=True)
    bar.cup(st, 0.075, 0.075, 0.0058, 0.5, full=True, near=True)
    bar.beside(st, 0.075, 0.075, 0, 1.02)
    bar.saucer(st, -0.225, 0.150, 0, near=True)
    bar.cup(st, -0.225, 0.150, 0.0058, 2.2, full="drunk", near=True)
    bar.beside(st, -0.225, 0.150, 0, 1.1)
    bar.sugar(st, 0.050, -0.125, 0)
    honey(st, 0.165, -0.060, 0)
    plate(st, 0.250, 0.075, 0, 0.108)
    for k, (px, py, turn) in enumerate(((0.222, 0.060, 62), (0.277, 0.092, 84))):
        # One scan, but no two alike: the second is the left-handed one, a little longer and flatter, and lies the other way.
        o = scans.put(group, "croissant", f"A North • Croissant {k + 1}", (x + px, y + py, z + 0.0052), turn + 180 * k, size=0.70)
        if k:
            for q in [o] if hasattr(o, "scale") else o:
                q.scale = (q.scale[0] * -1.07, q.scale[1] * 0.96, q.scale[2] * 0.93)
    mats = shops.paints()
    mats.update(alu=life.metal("Flip pot aluminium", "cbc9c3", 0.32, 0.03), honey=amber(),
                bakelite=life.dull("Pot knob", "17120f", 0.30, 0.0), cork=life.pick("Table cork", lambda f: M.plaster(f, "b08a5e", 0.9, 1.4, 0.0)))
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
