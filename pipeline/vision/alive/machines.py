"""Things that move through the film, or lie in it, and are not in life.py: a flying boat, parachutes, a loaf in a cloth, a bunch of basil."""

import sys
from place import OUT  # first: it says where the others are
import bpy
import numpy as np
import random
from math import pi, sin, cos, radians, sqrt
import life

M = life.M
from life import Kit, enamel, metal, dull, canvas, spline, pane, pick


def flat(name, hexa, rough=0.5):
    def make(full):
        t = M.Tree(full)
        s = t.shader(M.srgb(hexa), rough)
        return t.mat

    return pick(name, make)


def foil(k, stations, look, n=26, thick=0.16):
    """A wing through stations of (x of the leading edge, y, z, chord, thickness). Ribs run fore and aft."""
    u = 0.5 * (1 - np.cos(np.linspace(0, pi, n)))
    t = 5 * (0.2969 * np.sqrt(u) - 0.1260 * u - 0.3516 * u**2 + 0.2843 * u**3 - 0.1036 * u**4)
    c = 0.055 * (4 * u * (1 - u))
    rows = []
    for x, y, z, ch, th in stations:
        top = np.stack([x - u * ch, np.full(n, y), z + ch * (c + t * th)], 1)
        bot = np.stack([x - u * ch, np.full(n, y), z + ch * (c * 0.55 - t * th * 0.75)], 1)
        rows.append(np.concatenate([top, bot[::-1][1:-1]]))
    k.grid(np.array(rows), look, True)
    for r, s in ((rows[0], 1), (rows[-1], -1)):
        k.add(r, [tuple(range(len(r)))[::s]], look)


def hull(k, rings, look, n=40):
    """A boat's body through rings of (x, z of the keel, z of the chine, z of the deck, half width, fullness)."""
    rows = []
    for x, zk, zc, zd, w, f in rings:
        a = np.linspace(0, 1, n // 2 + 1)
        y, z = [], []
        for s in a:
            if s < 0.30:
                q = s / 0.30
                y.append(w * q)
                z.append(zk + (zc - zk) * q**1.25)
            else:
                q = (s - 0.30) / 0.70 * pi / 2
                y.append(w * max(0, cos(q)) ** (2 / f))
                z.append(zc + (zd - zc) * sin(q) ** (2 / f))
        half = np.stack([np.full(len(a), x), y, z], 1)
        other = half[::-1][1:-1] * [1, -1, 1]
        rows.append(np.concatenate([half, other]))
    k.grid(np.array(rows), look, True)
    k.add(rows[0], [tuple(range(len(rows[0])))[::-1]], look)
    k.add(rows[-1], [tuple(range(len(rows[-1])))], look)


def gabbiano(spin=True):
    """A single-engined flying boat of the CANT Z.501 kind: 22.5 m across, 14.3 m long, wing carried high on struts. Its nose points along +x."""
    k = Kit()
    skin, dark, glass, prop, steel = (
        flat("Aero grey", "aeb1ab", 0.42),
        flat("Aero dark", "2b2c2a", 0.6),
        flat("Aero glass", "1c2226", 0.08),
        flat("Prop blur", "3a3631", 0.5),
        metal("Aero metal", "9a978f", 0.3),
    )
    g, w, r = flat("Tail green", "3f6b48"), flat("Tail white", "d9d5c8"), flat("Tail red", "9c4236")
    hull(
        k,
        [
            (6.1, 0.55, 0.62, 0.80, 0.05, 2.0),
            (5.8, 0.22, 0.55, 1.15, 0.42, 2.2),
            (5.0, -0.05, 0.42, 1.55, 0.78, 2.4),
            (3.6, -0.22, 0.25, 1.85, 0.98, 2.6),
            (2.0, -0.28, 0.16, 1.98, 1.02, 2.6),
            (0.3, -0.26, 0.16, 1.95, 1.0, 2.5),
            (-0.2, -0.10, 0.22, 1.92, 0.97, 2.4),
            (-2.2, 0.05, 0.45, 1.80, 0.80, 2.3),
            (-4.2, 0.42, 0.85, 1.78, 0.55, 2.2),
            (-6.2, 0.95, 1.30, 1.95, 0.32, 2.0),
            (-8.1, 1.55, 1.75, 2.15, 0.12, 2.0),
        ],
        skin,
    )
    # cockpit, and the bow and dorsal posts
    k.turned([(0, 0.42), (0.20, 0.40), (0.36, 0.30), (0.44, 0.14), (0.46, 0)], glass, (3.05, 0, 1.83), n=22)
    k.turned([(0, 0.30), (0.18, 0.27), (0.28, 0.15), (0.31, 0)], glass, (5.05, 0, 1.45), n=18)
    k.turned([(0, 0.34), (0.2, 0.30), (0.32, 0.16), (0.35, 0)], glass, (-1.8, 0, 1.75), n=18)
    # the wing: a straight middle, then two long ellipses
    st = []
    for e in np.linspace(-1, 1, 35):
        y = 11.25 * np.sign(e) * abs(e) ** 0.9
        q = abs(y) / 11.25
        ch = 3.75 * (1.0 if q < 0.28 else sqrt(max(1e-4, 1 - ((q - 0.28) / 0.73) ** 2.3)))
        ch = max(ch, 0.25)
        st.append((1.75 - (3.75 - ch) * 0.32, y, 3.55 + 0.012 * abs(y), ch, 0.155 - 0.05 * q))
    foil(k, st, skin)
    # engine in the wing's middle, with its spinner and a spinning airscrew
    k.turned([(0, 2.35), (0.10, 2.30), (0.17, 2.12), (0.20, 1.98)], steel, (0.7, 0, 3.72), (1, 0, 0), 20)
    k.turned([(0.20, 1.95), (0.46, 1.80), (0.55, 1.35), (0.56, 0.4), (0.42, -1.0), (0.10, -2.6), (0, -2.7)], skin, (0.7, 0, 3.72), (1, 0, 0), 26)
    for i in range(3):
        a = i * 2 * pi / 3 + 0.4
        for s in (np.linspace(0.18, 1.65, 9),):
            p = np.stack([np.full(9, 2.72), s * cos(a), 3.72 + s * sin(a)], 1)
            side = np.array([0.35, -sin(a) * 0.94, cos(a) * 0.94])
            wd = 0.11 * np.sin(np.linspace(0.6, 2.9, 9))
            k.grid(np.stack([p - side * wd[:, None], p + side * wd[:, None]], 1), prop)
    bar = lambda a, b, r_=0.045, look=steel: k.tube(np.linspace(a, b, 4), r_, look, 8, flat=0.45)
    for s in (-1, 1):
        bar((1.1, s * 0.78, 1.72), (1.2, s * 0.75, 3.55))
        bar((-1.0, s * 0.78, 1.72), (-0.9, s * 0.75, 3.55))
        bar((1.2, s * 0.95, 0.95), (0.95, s * 4.6, 3.55), 0.06)
        bar((-0.6, s * 0.95, 0.95), (-0.75, s * 4.6, 3.55), 0.06)
        bar((1.1, s * 0.78, 1.72), (-0.9, s * 0.75, 3.55), 0.03)
        # floats, well out
        y = s * 7.35
        q = [(2.1, 0.02), (1.8, 0.20), (1.1, 0.31), (0.1, 0.34), (-0.9, 0.27), (-1.7, 0.10), (-1.9, 0.02)]
        k.grid(np.array([[(x, y + r_ * cos(t), 0.78 + 0.95 * r_ * sin(t) + 0.05 * max(0, x)) for t in np.linspace(0, 2 * pi, 17)[:-1]] for x, r_ in q]), skin, True)
        bar((0.9, y, 1.02), (0.95, y - s * 0.25, 3.62))
        bar((-0.5, y, 1.0), (-0.6, y - s * 0.25, 3.62))
        bar((0.9, y, 1.02), (0.2, y - s * 1.9, 3.6), 0.03)
        bar((-0.5, y, 1.0), (-0.2, y - s * 1.9, 3.6), 0.03)
        bar((-7.4, s * 0.10, 1.9), (-7.2, s * 1.7, 2.92), 0.035)
    foil(k, [(-6.3 - 0.5 * abs(e) ** 2, 2.55 * e, 2.95, 1.7 * sqrt(max(0.03, 1 - 0.75 * abs(e) ** 3)), 0.09) for e in np.linspace(-1, 1, 15)], skin)
    # fin and rudder, the rudder in three colours
    z = np.linspace(1.9, 4.55, 12)
    q = (z - 1.9) / 2.65
    lead = -5.6 - 1.25 * q**1.6
    hinge = np.full(12, -7.35)
    tail = -8.35 - 0.15 * np.sin(q * pi) + 0.75 * np.clip(q - 0.72, 0, 1) ** 1.2 * 3.2
    for a, b, look in (
        (lead, hinge, skin),
        (hinge, hinge + (tail - hinge) / 3, g),
        (hinge + (tail - hinge) / 3, hinge + (tail - hinge) * 2 / 3, w),
        (hinge + (tail - hinge) * 2 / 3, tail, r),
    ):
        for s in (-1, 1):
            k.grid(np.stack([np.stack([a, np.full(12, s * 0.05), z], 1), np.stack([b, np.full(12, s * 0.03), z], 1)], 1), look)
    return [k.object("Flying boat", 40)]


def parachute(seed=1, colour="b9b7ac", man="3c4036"):
    """A round canopy of 28 gores, its lines, and a man far below: 8.5 m across, seen from a long way off."""
    rnd = random.Random(seed)
    k = Kit()
    silk, cord, body = canvas("Chute " + colour, colour), flat("Chute cord", "56534a"), flat("Chute man", man)
    n = 28
    rows = []
    for a in np.linspace(0.06, 1.22, 14):
        rows.append(
            [
                (
                    (3.55 + 0.10 * (abs((j % 4) - 2) - 1) * a) * sin(a) * cos(j * 2 * pi / (n * 4)),
                    (3.55 + 0.10 * (abs((j % 4) - 2) - 1) * a) * sin(a) * sin(j * 2 * pi / (n * 4)),
                    6.2 + 2.6 * cos(a),
                )
                for j in range(n * 4)
            ]
        )
    k.grid(np.array(rows), silk, True)
    for j in range(0, n, 2):
        t = j * 2 * pi / n
        k.tube([(3.33 * cos(t), 3.33 * sin(t), 7.08), (0, 0, 1.1)], 0.012, cord, 3)
    k.turned([(0, -0.95), (0.10, -0.93), (0.13, -0.4), (0.20, 0.1), (0.24, 0.55), (0.13, 0.72), (0.12, 0.95), (0, 1.02)], body, n=10)
    return [k.object("Parachute", 60)]


def loaf(seed=3):
    """A round country loaf, floured, cut with a cross that has opened in the oven, on a white cloth with a blue stripe that falls in folds."""
    rnd = np.random.default_rng(seed)
    k = Kit()
    LIFT = 0.006

    def crust(full):
        t = M.Tree(full)
        at = t.place()
        a, b, big = t.noise(at, 16, 6, 0.6), t.noise(at, 520, 4, 0.7), t.noise(at, 7, 4, 0.6)
        g = t.add("ShaderNodeNewGeometry")
        up = t.add("ShaderNodeSeparateXYZ")
        t.link(g, up.inputs[0], "Normal")
        c = t.mix(M.srgb("7a4a22"), M.srgb("b87c3c"), t.ramp(a.outputs[0], 0.30, 0.68))
        c = t.mix(c, M.srgb("4f2c14"), t.ramp(big.outputs[0], 0.60, 0.85))
        c = t.mix(t.mix(M.srgb("8a5528"), M.srgb("c08a4c"), t.ramp(a.outputs[0], 0.35, 0.65)), c, t.ramp(up.outputs[2], -0.05, 0.45))
        dust = t.add("ShaderNodeMath", operation="MULTIPLY")
        t.links.new(t.ramp(b.outputs[0], 0.44, 0.60), dust.inputs[0])
        t.links.new(t.ramp(up.outputs[2], 0.10, 0.80), dust.inputs[1])
        d2 = t.add("ShaderNodeMath", operation="MULTIPLY")
        t.link(dust, d2.inputs[0])
        t.links.new(t.ramp(a.outputs[0], 0.40, 0.66), d2.inputs[1])
        c = t.mix(c, M.srgb("e9dfcc"), d2.outputs[0])
        s = t.shader(None, 0.74)
        t.links.new(c, s.inputs["Base Color"])
        bl = t.add("ShaderNodeTexVoronoi")
        bl.inputs["Scale"].default_value = 130
        t.link(at, bl.inputs["Vector"])
        t.link(t.bump(b.outputs[0], 0.30, 0.0006, t.bump(bl.outputs[0], 0.35, 0.0011, t.bump(a.outputs[0], 0.5, 0.004))), s.inputs["Normal"])
        return t.mat

    def crumb(full):
        t = M.Tree(full)
        at = t.place()
        a, b = t.noise(at, 60, 6, 0.65), t.noise(at, 420, 4, 0.7)
        c = t.mix(M.srgb("c08a4a"), M.srgb("e3bf83"), t.ramp(a.outputs[0], 0.35, 0.65))
        c = t.mix(c, M.srgb("8f5a28"), t.ramp(b.outputs[0], 0.55, 0.85))
        s = t.shader(None, 0.85)
        t.links.new(c, s.inputs["Base Color"])
        t.link(t.bump(b.outputs[0], 0.6, 0.0012, t.bump(a.outputs[0], 0.7, 0.005)), s.inputs["Normal"])
        return t.mat

    skin, open_ = pick("Crust", crust), pick("Crust open", crumb)
    na, nt = 230, 640
    a = np.linspace(0, 1, na)[:, None]
    th = np.linspace(0, 2 * pi, nt, endpoint=False)[None]
    # half profile: centre of the top, over the shoulder, the widest place low down, under to a flat base
    pr = np.array(
        [(0, 0.088), (0.04, 0.0865), (0.08, 0.0790), (0.115, 0.0640), (0.140, 0.0470), (0.1515, 0.0300), (0.1500, 0.0140), (0.138, 0.0025), (0.120, 0.0002), (0, 0.0)]
    )
    q = spline(pr, na)
    r0, z0 = np.clip(q[:, 0], 0, None)[:, None], q[:, 1][:, None]
    r0[0] = 0
    wob = 1 + 0.022 * np.sin(3 * th + 1) + 0.014 * np.sin(5 * th + 2.2) + 0.006 * np.sin(11 * th)
    X, Y = r0 * wob * np.cos(th), r0 * wob * np.sin(th)
    Z = np.repeat(z0, nt, 1) + 0.0022 * np.sin(X * 70 + 1) * np.sin(Y * 61) * (z0 > 0.02)
    n1 = 0.0022 * np.sin(X * 95 + 3 * np.sin(Y * 40)) + 0.0012 * np.sin(Y * 160 + X * 60)
    cut = np.full(X.shape, False)
    for an, off in ((0.62, 0.002), (0.62 + pi / 2 + 0.09, -0.004)):
        u, v = X * cos(an) + Y * sin(an), -X * sin(an) + Y * cos(an) - off + n1
        w = 0.0125 * np.clip(1 - (np.abs(u) / 0.118) ** 2.4, 0, 1) ** 0.55 + 1e-6
        e = v / w
        ins = (np.abs(e) < 1) & (z0 > 0.035)
        cut |= ins
        Z += np.where(
            ins,
            -0.0085 * (1 - np.abs(e) ** 3) * (w / 0.0125) + 0.0012 * np.sin(u * 190 + e * 2) * (1 - np.abs(e)) + 0.0010 * np.sin(u * 77 + e * 6) * (1 - np.abs(e)),
            0.0036 * np.exp(-(((np.abs(v) - w) / 0.0045) ** 2)) * (w > 0.002) * (z0 > 0.035),
        )
    P = np.stack([X, Y, Z + LIFT + 0.0045], 2)
    k.grid(P, lambda i, j: open_ if cut[min(i, na - 1), j % nt] else skin, True)
    linen, blue = canvas("Linen", "e2dccd"), canvas("Linen blue", "46618c")
    n = 260
    u = np.linspace(-0.42, 0.42, n)
    X, Y = np.meshgrid(u, u)
    c, s = cos(0.5), sin(0.5)
    P = np.stack([X * c - Y * s, X * s + Y * c, np.zeros_like(X)], 2)
    R_ = np.hypot(X, Y)
    an = np.arctan2(Y, X)
    e = np.clip((R_ - 0.150) / 0.26, 0, 1)
    fold = lambda f, p, k_: np.abs(np.sin(an * f / 2 + p + 0.5 * np.sin(R_ * k_))) ** 1.4
    P[..., 2] = (
        LIFT
        + 0.0040
        + e**0.8 * (0.030 * fold(7, 1.2, 6) + 0.016 * fold(11, 0.3, 9)) * (1 - 0.35 * e)
        + 0.0016 * np.sin(X * 46 + 3 * np.sin(Y * 11)) * np.clip(e * 4, 0, 1)
        - 0.003 * np.exp(-(((R_ - 0.135) / 0.012) ** 2))
    )
    stripe = lambda i: 14 < i < 26 or 29 < i < 33 or n - 27 < i < n - 15 or n - 34 < i < n - 30
    k.grid(P, lambda i, j: blue if stripe(i) or stripe(j) else linen)
    return [k.object("Loaf", 60)]


def basil(seed=4):
    """A bunch of basil with two spikes in flower, tied with cotton and laid on its side: pairs of domed, puckered leaves, each pair square to the last."""
    rnd = np.random.default_rng(seed)
    k = Kit()

    def leafy(name, a, b, vein):
        def make(full):
            t = M.Tree(full)
            at = t.place()
            n, big, isl = t.noise(at, 260, 5, 0.6), t.noise(at, 24, 3, 0.6), t.add("ShaderNodeNewGeometry")
            tone = t.mix(M.srgb(a), M.srgb(b), t.ramp(isl.outputs["Random Per Island"], -0.1, 1.1))
            tone = t.mix(tone, M.srgb(vein), t.ramp(big.outputs[0], 0.52, 0.95))
            tone = t.mix(tone, M.shade(M.srgb(a), 0.8), t.ramp(n.outputs[0], 0.45, 0.9))
            edge = t.noise(at, 900, 3, 0.6)
            tone = t.mix(tone, M.srgb("6b6a2c"), t.ramp(edge.outputs[0], 0.66, 0.95))
            s = t.shader(None, 0.54)
            s.inputs["Specular IOR Level"].default_value = 0.30
            t.links.new(tone, s.inputs["Base Color"])
            bump = t.bump(edge.outputs[0], 0.22, 0.0002, t.bump(n.outputs[0], 0.45, 0.0005))
            t.link(bump, s.inputs["Normal"])
            glow = t.add("ShaderNodeBsdfTranslucent")
            t.links.new(t.mix(tone, M.srgb("a3b43c"), 0.40), glow.inputs["Color"])
            m = t.add("ShaderNodeMixShader")
            m.inputs[0].default_value = 0.30
            t.link(s, m.inputs[1])
            t.link(glow, m.inputs[2])
            t.link(m, t.out.inputs[0])
            return t.mat

        return pick(name, make)

    leaf, young, rib = (
        leafy("Basil leaf", "456030", "658038", "7d964c"),
        leafy("Basil young", "6b8a3a", "8aa34a", "9bb05e"),
        leafy("Basil rib", "7d9655", "8ea463", "a0b274"),
    )
    stem, bract, petal, thread = (
        leafy("Basil stem", "71854a", "8b9458", "7b6f4c"),
        flat("Basil bract", "6b7f4a", 0.6),
        flat("Petal", "ebe8e0", 0.55),
        canvas("Cotton thread", "e8e0cc"),
    )

    def blade(at, d, up, L, wide=0.60, droop=0.35, cup=0.5, small=False):
        """One leaf: d the way it points, up its upper face."""
        d = d / np.linalg.norm(d)
        s = np.cross(d, up)
        s /= np.linalg.norm(s) + 1e-9
        q = np.cross(s, d)
        n, m = (15, 11) if small else (33, 25)
        v = np.linspace(0, 1, n)[:, None]
        e = np.linspace(-1, 1, m)[None]
        ph = rnd.uniform(0, 6.28, 4)
        w = wide * L * 0.5 * np.sin(pi * np.clip(v, 0.0, 1) ** 0.72) ** 0.82 * (1 + 0.025 * np.sin(v * 46 + ph[0]) * np.abs(e) ** 6) + 1e-5
        along = v * L + 0.10 * L * np.abs(e) * (1 - v) * v * 2
        bays = (v - 0.42 * np.abs(e) * (1 - 0.25 * v)) * 6.5
        swell = np.abs(np.sin(pi * bays)) ** 0.55 * np.sin(pi * np.clip(np.abs(e), 0, 1)) ** 0.6 * np.sin(pi * v) ** 0.5
        groove = np.exp(-((e / 0.07) ** 2))
        z = (
            L * (0.30 * v - droop * v**2)
            - cup * w * np.abs(e) ** 2.2
            + 0.050 * L * swell
            - 0.022 * L * groove * np.sin(pi * v) ** 0.4
            + 0.02 * L * np.sin(v * 9 + ph[1]) * e
            + 0.012 * L * np.sin(v * 21 + ph[2]) * np.abs(e) ** 4
        )
        P = np.asarray(at)[None, None] + d * along[..., None] + s * (w * e)[..., None] + q * z[..., None]
        c = m // 2
        k.grid(P, lambda i, j: rib if j in (c - 1, c) and not small and i < n * 0.8 else (young if small else leaf))

    def sprig(base, mid, d, L, seeds, flower):
        """A stem from the tie outwards with its pairs of leaves."""
        t0 = np.linspace(0, 1, 6)
        path = [base, base * 0.62 + mid * 0.38 + np.array([0, rnd.normal(0, 0.0022), rnd.normal(0.0006, 0.0014)]), mid] + [
            mid + d * L * t + np.array([0, 0, 0.018 * t * t]) for t in t0[1:]
        ]
        q = spline(np.array(path), 40)
        k.tube(q, rnd.uniform(0.0011, 0.0018), stem, 8)
        turn = rnd.uniform(0, pi)
        up = np.array([0, 0, 1.0])
        for i, t in enumerate(np.arange(0.30, 0.96, 0.17)):
            c = mid + d * L * t + np.array([0, 0, 0.018 * t * t])
            ax = np.cross(d, up)
            ax /= np.linalg.norm(ax)
            ay = np.cross(ax, d)
            a = turn + i * pi / 2 + rnd.normal(0, 0.15)
            size = (0.043 - 0.020 * t) * rnd.uniform(0.85, 1.15)
            for sgn in (1, -1):
                side = sgn * (ax * cos(a) + ay * sin(a))
                way = side * 0.85 + d * rnd.uniform(0.45, 0.8)
                foot = c + side * 0.004
                k.tube(np.array([c, foot]), 0.0008, stem, 5)
                blade(foot, way, d * 0.9 + up * 0.35 + side * 0.15, size, rnd.uniform(0.56, 0.68), rnd.uniform(0.25, 0.60), rnd.uniform(0.25, 0.6), t > 0.75)
                if t < 0.7:
                    blade(c, side * 0.4 + d, up + side * 0.3, size * 0.36, 0.5, 0.2, 0.4, True)
        tip = mid + d * L + np.array([0, 0, 0.018])
        ax = np.cross(d, up)
        ax /= np.linalg.norm(ax)
        ay = np.cross(ax, d)
        if not flower:
            for j in range(6):
                a = j * 2.4 + turn
                blade(tip, (ax * cos(a) + ay * sin(a)) * (0.35 + 0.1 * j) + d, d + up * 0.3, 0.010 + 0.0022 * j, 0.55, 0.1, 0.5, True)
        else:
            for i in range(9):
                c = tip + d * (0.0065 * i)
                r = 0.0042 * (1 - i / 13)
                k.tube(np.array([c, c + d * 0.0065]), 0.0008, stem, 5)
                for j in range(6):
                    a = j * pi / 3 + i * 0.5
                    o = ax * cos(a) + ay * sin(a)
                    k.turned([(0, 0.0030 * (1 - i / 14)), (0.0013, 0.0020), (0.0015, 0), (0, -0.0008)], bract, c + o * r * 0.6, o + d * 0.6, 7)
                    if i < 6 and rnd.random() < 0.5:
                        blade(c + o * r, o + d * 0.3, d, 0.0062, 0.75, -0.2, 0.2, True)

    # the stems lie packed together where they are tied
    pack = (
        [(0, 0)]
        + [(0.0029 * cos(j * pi / 3), 0.0029 * sin(j * pi / 3)) for j in range(6)]
        + [(0.0056 * cos(j * pi / 6 + 0.2), 0.0056 * sin(j * pi / 6 + 0.2)) for j in range(3)]
    )
    low = 0.0072
    for i, (a, b) in enumerate(pack):
        d = np.array([1, a * 38 + rnd.normal(0, 0.05), max(0.02, b * 34 + 0.16 + rnd.normal(0, 0.05))])
        d /= np.linalg.norm(d)
        base = np.array([-0.066 + rnd.uniform(-0.026, 0.022), a * 3.4 + rnd.normal(0, 0.003), max(0.0024, low + b * 1.3 - 0.001 + rnd.normal(0, 0.0025))])
        sprig(base, np.array([0.002, a, low + b]), d, rnd.uniform(0.095, 0.150), i, i in (2, 5))
    # cotton, wound seven times and knotted
    u = np.linspace(0, 7 * 2 * pi, 420)
    wob = np.interp(u, np.linspace(0, u[-1], 16), rnd.normal(0, 0.0004, 16))
    r = 0.0066 + 0.0003 * np.sin(u * 3 + 1) + 0.00025 * np.sin(u * 0.5)
    k.tube(np.stack([-0.004 + u / (2 * pi) * 0.00115 + wob, r * np.cos(u), low + r * np.sin(u)], 1), 0.00048, thread, 6)
    knot = np.array([0, -0.0066, low + 0.001])
    for pts in (
        ((0, 0, 0), (0.004, -0.006, 0.004), (0.013, -0.012, 0.000), (0.021, -0.014, -0.0060), (0.034, -0.018, -0.0076)),
        ((0, 0, 0), (-0.003, -0.006, 0.003), (-0.010, -0.013, -0.003), (-0.018, -0.022, -0.0074), (-0.030, -0.026, -0.0077)),
    ):
        k.tube(spline(knot + np.array(pts), 30), 0.00048, thread, 6)
    k.turned([(0, 0.0013), (0.0011, 0.0006), (0.0012, -0.0004), (0, -0.0012)], thread, knot, (0, 1, 0), 10)
    return [k.object("Basil", 60)]
