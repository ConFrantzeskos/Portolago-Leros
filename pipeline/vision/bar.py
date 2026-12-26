"""What stands on the counter of a mescita: the upright coffee machine, its cups, and the small things a barman keeps in reach.

Sources
* The upright machine with a round boiler, two groups, a pressure gauge and a glass for the water is the Italian bar's machine from 1905 until the lever
  machines of the late 1940s. A Victoria Arduino at Amgueddfa Cymru, Museum Wales, stands 0.90 m high; this is a little lower. The makers' show machines,
  such as Arduino's Stile 900 of 1935, were built in a handful and are not for a bar like this one.
* No list of the fittings of a bar in Portolago is known.
Inferred: the machine's exact shape, which follows the common type and copies no maker, and everything else on the counter. No badge, no eagle.

All of it is drawn into a shops.Store, with the front towards -y, in metres. Coffee of the time ran thin and dark, without the foam that came with the levers.
"""
from math import cos, pi, radians, sin

import numpy as np

METAL, HAND = "nickel", "bakelite"
BOTTLE = [(0.0001, 0.006), (0.020, 0.003), (0.030, 0.0), (0.035, 0.002), (0.0372, 0.007), (0.0375, 0.014), (0.0375, 0.150), (0.0370, 0.168), (0.0350, 0.182), (0.0300, 0.198), (0.0230, 0.214), (0.0175, 0.227), (0.0150, 0.240),
          (0.0140, 0.260), (0.0135, 0.283), (0.0160, 0.2845), (0.0162, 0.2905), (0.0142, 0.292), (0.0140, 0.2975), (0.0110, 0.300), (0.0001, 0.300)]


def flask(st, x, y, z, turn=0.0):
    """A fiasco: thin glass blown round, in a coat of upright straw bound twice, standing on a ring of straw."""
    coat = [(0.030, 0.0), (0.044, 0.001), (0.0475, 0.006), (0.0475, 0.012), (0.0520, 0.020), (0.0600, 0.036), (0.0648, 0.054), (0.0660, 0.072), (0.0635, 0.092), (0.0570, 0.110), (0.0470, 0.126), (0.0440, 0.130), (0.0425, 0.1285)]
    n = 114                      # three points to a straw
    q = np.arange(n) * 2 * pi / n
    lie = 1.0 - 0.020 * (np.arange(n) % 3 == 0) + 0.006 * np.sin(5 * q + 9 * turn) + 0.004 * np.sin(11 * q + turn)
    rows = [np.column_stack([x + r * lie * np.cos(q + turn), y + r * lie * np.sin(q + turn), np.full(n, z + h) + (0.0018 * np.sin(7 * q + 3 * turn) if h > 0.11 else 0.0)]) for r, h in coat]
    st.add(np.concatenate(rows), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)], "rush", True)
    for r, h in ((0.0484, 0.0095), (0.0612, 0.036), (0.0582, 0.110)):
        c = np.arange(0, 2 * pi + 0.01, 2 * pi / 48)
        st.rod([(x + (r + 0.0012 * (k % 2)) * cos(a), y + (r + 0.0012 * (k % 2)) * sin(a), z + h + 0.0012 * sin(3 * a + turn)) for k, a in enumerate(c)], 0.0026, "rush", 7)
    st.turned(x, y, z, [(0.0455, 0.124), (0.0440, 0.133), (0.0380, 0.147), (0.0290, 0.163), (0.0210, 0.180), (0.0165, 0.198), (0.0145, 0.220), (0.0132, 0.262), (0.0132, 0.279), (0.0156, 0.2805), (0.0158, 0.2865), (0.0135, 0.288),
                        (0.0110, 0.291), (0.0001, 0.291)], "green", 1, 28)


def voile(name, hexa):
    """Thin cotton at a window: half of the light that falls on it comes through."""
    import bpy
    import materials as M
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    t = M.Tree(name)
    at = t.place()
    n = t.noise(at, 700, 2, 0.6)
    s, back, both = t.add("ShaderNodeBsdfDiffuse"), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    c = t.mix(M.shade(M.srgb(hexa), 0.90), M.srgb(hexa), n.outputs[0])
    t.links.new(c, s.inputs["Color"])
    t.links.new(c, back.inputs["Color"])
    both.inputs[0].default_value = 0.50
    t.link(s, both.inputs[1])
    t.link(back, both.inputs[2])
    t.link(both, t.out.inputs[0])
    return t.mat


def crisp(profile, ease=0.0011):
    """Give every sharp corner of a turned outline a hair of a round, with a second line beside it so that the flats stay flat in the reflections."""
    p = [np.array(q, float) for q in profile]
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, w = a - b, c - b
        lu, lw = np.linalg.norm(u), np.linalg.norm(w)
        if min(lu, lw) < 1e-7:
            continue
        u, w = u / lu, w / lw
        if u @ w < -0.92:
            out.append(b)
            continue
        e = min(ease, 0.14 * lu, 0.14 * lw)
        out += [b + u * 3 * e, b + u * e, b + (u + w) * 0.29 * e, b + w * e, b + w * 3 * e]
    out.append(p[-1])
    return [tuple(q) for q in out]


def spun(st, o, axis, profile, mat, sides=36):
    """Something turned about any axis: profile is (radius, distance along the axis) from the point o."""
    o, d = np.array(o, float), np.array(axis, float)
    d /= np.linalg.norm(d)
    u = np.cross((0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0), d)
    u /= np.linalg.norm(u)
    w, q = np.cross(d, u), np.arange(sides) * 2 * pi / sides
    rows = [o + d * h + r * (np.cos(q)[:, None] * u + np.sin(q)[:, None] * w) for r, h in profile]
    f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(len(rows) - 1) for j in range(sides)]
    st.add(np.concatenate(rows), f, mat, True)


def knob(st, o, r, mat=HAND, squash=1.0):
    spun(st, o, (0, 0, 1), [(max(1e-4, r * sin(pi * k / 14)), -r * squash * cos(pi * k / 14)) for k in range(15)], mat, 24)


def machine(st, z):
    """The coffee machine, 0.86 m high, its two groups on the front."""
    way = lambda a, r=1.0: np.array((sin(radians(a)) * r, -cos(radians(a)) * r))
    at = lambda a, r, h: (*way(a, r), z + h)
    ring = lambda profile, mat=METAL, sides=112: st.turned(0, 0, z, crisp(profile), mat, 1, sides)
    # Feet, the burner's housing with its row of air holes, the boiler between two bolted flanges, and the lid.
    for a in (45, 135, 225, 315):
        st.turned(*way(a, 0.135), z, crisp([(0.0001, 0), (0.018, 0), (0.021, 0.010), (0.012, 0.020), (0.012, 0.036)]), HAND, 1, 24)
    ring([(0.10, 0.032), (0.180, 0.032), (0.180, 0.046), (0.172, 0.050), (0.172, 0.108), (0.178, 0.112), (0.178, 0.121), (0.150, 0.133), (0.150, 0.150),
          (0.157, 0.150), (0.157, 0.172), (0.134, 0.173), (0.134, 0.640), (0.157, 0.641), (0.157, 0.664), (0.134, 0.665), (0.134, 0.684)])
    for k in range(30):
        for h in (0.066, 0.092):
            spun(st, at(12 * k, 0.1719, h), (*way(12 * k), 0), [(0.0062, 0.0), (0.0058, 0.0005), (0.0001, 0.0005)], "dark", 14)
    for h in (0.592, 0.604, 0.616):
        ring([(0.1338, h), (0.1366, h + 0.001), (0.1366, h + 0.005), (0.1338, h + 0.006)])
    lid = [(0.034 + 0.100 * cos(radians(t)), 0.684 + 0.092 * sin(radians(t))) for t in range(0, 91, 6)]
    ring([*lid, (0.020, 0.7765), (0.020, 0.794), (0.027, 0.797), (0.027, 0.803), (0.012, 0.808), (0.012, 0.814)])
    knob(st, (0, 0, z + 0.836), 0.024, METAL)
    for a in range(0, 360, 24):
        for h in (0.1725, 0.6645):
            st.turned(*way(a + 12, 0.1465), z + h, crisp([(0.0058, -0.001), (0.0058, 0.0042), (0.0034, 0.0066), (0.0001, 0.0072)], 0.0006), METAL, 1, 6)
    # The two groups: a neck out of the boiler, the head with its valve and lever, and the filter holder locked in under it.
    for a, lean, swing in ((-36, 26, -16), (36, -58, 9)):
        spun(st, at(a, 0.132, 0.374), (*way(a), 0), crisp([(0.034, 0), (0.034, 0.010), (0.023, 0.013), (0.020, 0.020), (0.020, 0.075)]), METAL, 40)
        for k in range(6):
            q, u = radians(60 * k + 30), way(a + 90)
            c = np.array(at(a, 0.142, 0.374)) + 0.0275 * np.array((u[0] * cos(q), u[1] * cos(q), sin(q)))
            spun(st, c, (*way(a), 0), crisp([(0.0040, -0.001), (0.0040, 0.0035), (0.0001, 0.0042)], 0.0005), METAL, 6)
        c = way(a, 0.232)
        st.turned(*c, z, crisp([(0.0001, 0.313), (0.043, 0.313), (0.043, 0.332), (0.034, 0.338), (0.034, 0.396), (0.039, 0.399), (0.039, 0.409), (0.024, 0.421), (0.012, 0.424),
                                (0.012, 0.434), (0.016, 0.436), (0.016, 0.458), (0.0001, 0.462)]), METAL, 1, 56)
        u = way(a + lean)
        for k in (-1, 1):
            st.rod([(c[0] + 0.010 * k * u[0], c[1] + 0.010 * k * u[1], z + 0.447), (c[0] + 0.058 * k * u[0], c[1] + 0.058 * k * u[1], z + 0.447)], (0.0062, 0.0044), METAL, 16)
            knob(st, (c[0] + 0.064 * k * u[0], c[1] + 0.064 * k * u[1], z + 0.447), 0.0115)
        st.turned(*c, z, crisp([(0.036, 0.2925), (0.0455, 0.2935), (0.0455, 0.3075), (0.036, 0.3100)]), METAL, 1, 56)
        st.turned(*c, z, crisp([(0.0001, 0.238), (0.010, 0.238), (0.026, 0.243), (0.0365, 0.258), (0.0392, 0.275), (0.0395, 0.2935)]), METAL, 1, 56)
        d = way(a + swing)
        o, axis = (c[0] + 0.037 * d[0], c[1] + 0.037 * d[1], z + 0.279), (d[0], d[1], -0.13)
        spun(st, o, axis, crisp([(0.0001, 0), (0.0082, 0), (0.0082, 0.026), (0.0125, 0.028), (0.0125, 0.036), (0.0001, 0.0365)]), METAL, 24)
        spun(st, o, axis, [(0.0104, 0.0355), (0.0118, 0.041), (0.0128, 0.052), (0.0122, 0.070), (0.0118, 0.088), (0.0134, 0.110), (0.0158, 0.132), (0.0166, 0.146), (0.0152, 0.157), (0.0100, 0.1635),
                           (0.0001, 0.1655)], HAND, 28)
        u = way(a + 90)
        st.turned(*c, z, [(0.0078, 0.2385), (0.0074, 0.226), (0.0062, 0.219), (0.0001, 0.2175)], METAL, 1, 20)
        for k in (-1, 1):
            st.rod([(c[0], c[1], z + 0.2235), (c[0] + 0.014 * k * u[0], c[1] + 0.014 * k * u[1], z + 0.2215), (c[0] + 0.0185 * k * u[0], c[1] + 0.0185 * k * u[1], z + 0.198)], 0.0056, METAL, 16)
    # A drip tray round the front, under a grille of thin bars.
    arc = lambda r, s=3: [tuple(way(a, r)) for a in range(-78, 79, s)]
    st.slab(arc(0.294)[::-1] + arc(0.174), z + 0.034, z + 0.040, METAL)
    for p, q in ((0.2965, 0.2925), (0.1775, 0.1740)):
        st.slab(arc(p)[::-1] + arc(q), z + 0.034, z + 0.078, METAL)
    for a in (-78, 78):
        i, o = way(a, 0.1745), way(a, 0.2960)
        j, k = way(a + (0.8 if a > 0 else -0.8), 0.1745), way(a + (0.5 if a > 0 else -0.5), 0.2960)
        st.slab([i, o, k, j] if a > 0 else [j, k, o, i], z + 0.034, z + 0.078, METAL)
    st.slab(arc(0.291)[::-1] + arc(0.178), z + 0.0402, z + 0.042, "dark")
    for a in np.arange(-76, 77, 3.0):
        st.rod([at(a, 0.1770, 0.0755), at(a, 0.2935, 0.0755)], 0.0021, METAL, 8)
    st.rod([at(a, 0.2947, 0.0785) for a in range(-78, 79, 3)], 0.0036, METAL, 12)
    for a in (-60, 0, 60):
        st.turned(*way(a, 0.262), z, crisp([(0.0001, 0), (0.012, 0), (0.012, 0.008), (0.008, 0.012), (0.008, 0.036)]), HAND, 1, 20)
    # The pressure gauge between the groups: dial, thirteen strokes and a hand at just under one atmosphere.
    spun(st, at(0, 0.132, 0.520), (0, -1, 0), crisp([(0.019, 0), (0.019, 0.006), (0.008, 0.008), (0.008, 0.026)]), METAL, 30)
    face = 0.132 + 0.024
    spun(st, at(0, face, 0.520), (0, -1, 0), crisp([(0.0001, 0), (0.040, 0), (0.0425, 0.003), (0.0425, 0.018), (0.0385, 0.022), (0.0365, 0.022), (0.0365, 0.0145)]), METAL, 64)
    spun(st, at(0, face, 0.520), (0, -1, 0), [(0.0366, 0.0146), (0.0001, 0.0147)], "china", 48)
    dial = lambda a, r, d: (sin(radians(a)) * r, -(face + d), z + 0.520 + cos(radians(a)) * r)
    for k in range(13):
        a = -135 + 22.5 * k
        st.rod([dial(a, 0.0335, 0.0149), dial(a, 0.0255 if k % 3 == 0 else 0.0290, 0.0149)], 0.0009 if k % 3 == 0 else 0.0005, "dark", 6)
    st.rod([dial(130, 0.009, 0.0162), dial(-50, 0.0290, 0.0162)], (0.0014, 0.0004), "dark", 8)
    spun(st, at(0, face, 0.520), (0, -1, 0), [(0.0034, 0.0146), (0.0034, 0.0172), (0.0001, 0.0176)], METAL, 16)
    spun(st, at(0, face, 0.520), (0, -1, 0), [(0.0366, 0.0190), (0.0366, 0.0200), (0.0250, 0.0208), (0.0001, 0.0212), (0.0001, 0.0204), (0.0250, 0.0199), (0.0366, 0.0190)], "glass", 48)
    # The glass that shows the water, between two cocks on the right.
    s = 88
    for h, k in ((0.232, -1), (0.556, 1)):
        spun(st, at(s, 0.132, h), (*way(s), 0), crisp([(0.015, 0), (0.015, 0.006), (0.0075, 0.009), (0.0075, 0.030)]), METAL, 24)
        spun(st, at(s, 0.170, h - 0.014 * k), (0, 0, k), crisp([(0.0001, 0), (0.0105, 0), (0.0105, 0.030), (0.0082, 0.034), (0.0070, 0.034)]) if k < 0 else
             crisp([(0.0070, -0.006), (0.0082, -0.006), (0.0105, 0), (0.0105, 0.030), (0.0001, 0.031)]), METAL, 6)
        spun(st, at(s, 0.178, h), (*way(s), 0), crisp([(0.0050, 0), (0.0050, 0.016), (0.0001, 0.0165)]), METAL, 16)
        u = way(s + 90)
        st.rod([(*(way(s, 0.196) + 0.017 * q * u), z + h) for q in (-1, 1)], 0.0036, HAND, 12)
    st.rod([at(s, 0.170, 0.250), at(s, 0.170, 0.540)], 0.0058, "glass", 20)
    for q in (-1, 1):
        o = way(s, 0.172) + 0.0095 * q * way(s + 90)
        st.rod([(*o, z + 0.246), (*o, z + 0.546)], 0.0016, METAL, 8)
    # Steam for the milk, on the left, and the safety valve on the lid.
    s = -92
    spun(st, at(s, 0.132, 0.560), (*way(s), 0), crisp([(0.017, 0), (0.017, 0.006), (0.0095, 0.009), (0.0095, 0.046), (0.0070, 0.050), (0.0070, 0.058)]), METAL, 26)
    st.turned(*way(s, 0.164), z + 0.566, crisp([(0.0085, 0), (0.0085, 0.014), (0.0045, 0.018), (0.0045, 0.030), (0.0001, 0.031)]), METAL, 1, 20)
    u = way(s + 35)
    st.rod([(*(way(s, 0.164) + 0.020 * q * u), z + 0.594) for q in (-1, 1)], 0.0048, HAND, 14)
    st.rod([at(s, 0.186, 0.560), at(s, 0.206, 0.557), at(s, 0.214, 0.535), at(s, 0.215, 0.360), at(s, 0.226, 0.235)], 0.0048, METAL, 16)
    st.turned(*way(s, 0.215), z, crisp([(0.0048, 0.380), (0.0092, 0.382), (0.0098, 0.430), (0.0092, 0.478), (0.0048, 0.480)]), HAND, 1, 20)
    spun(st, at(s, 0.2255, 0.240), (way(s)[0] * 0.09, way(s)[1] * 0.09, -1), [(0.0048, 0), (0.0068, 0.004), (0.0062, 0.013), (0.0001, 0.015)], METAL, 16)
    o = way(150, 0.078)
    st.turned(*o, z + 0.752, crisp([(0.013, 0), (0.013, 0.010), (0.0085, 0.013), (0.0085, 0.034), (0.0120, 0.037), (0.0120, 0.046), (0.0030, 0.049), (0.0030, 0.058), (0.0001, 0.058)]), METAL, 1, 24)
    st.rod([(*o, z + 0.8065), (*(o + 0.050 * way(100)), z + 0.8035)], 0.0024, METAL, 10)


CUP = [(0.0001, 0.0022), (0.0150, 0.0022), (0.0160, 0.0004), (0.0175, 0.0), (0.0190, 0.0006), (0.0198, 0.0030), (0.0214, 0.0072), (0.0252, 0.0150), (0.0282, 0.0255), (0.0300, 0.0380),
       (0.0312, 0.0505), (0.0311, 0.0523), (0.0302, 0.0531), (0.0292, 0.0523), (0.0286, 0.0480), (0.0274, 0.0360), (0.0254, 0.0240), (0.0218, 0.0145), (0.0150, 0.0092), (0.0001, 0.0082)]


def cup(st, x, y, z, turn=0.0, full=False, over=False):
    """A thick white coffee cup. over: standing on its rim."""
    tall = CUP[12][1]
    st.turned(x, y, z, [(r, tall - h) for r, h in CUP[::-1]] if over else CUP, "china", 1, 44)
    c, s = cos(turn), sin(turn)
    loop = [(0.0288, 0.0430), (0.0400, 0.0455), (0.0490, 0.0405), (0.0485, 0.0285), (0.0385, 0.0185), (0.0262, 0.0165)]
    st.rod([(x + r * c, y + r * s, z + (tall - h if over else h)) for r, h in loop], (0.0044, 0.0036, 0.0034, 0.0034, 0.0036, 0.0044), "china", 14)
    if full:
        st.turned(x, y, z, [(0.0277, 0.0388), (0.0268, 0.0382), (0.0001, 0.0382)], "coffee", 1, 40)


def saucer(st, x, y, z):
    st.turned(x, y, z, [(0.0001, 0.0030), (0.0200, 0.0030), (0.0215, 0.0002), (0.0240, 0.0), (0.0262, 0.0030), (0.0420, 0.0085), (0.0560, 0.0143), (0.0592, 0.0166), (0.0590, 0.0184), (0.0572, 0.0186),
                        (0.0420, 0.0128), (0.0270, 0.0078), (0.0215, 0.0062), (0.0200, 0.0052), (0.0001, 0.0052)], "china", 1, 52)


def spoon(st, x, y, z, turn, tip=0.0, long=0.108, size=1.0, mat=None):
    """A coffee spoon lying with its bowl at x, y, or standing on it when tip is near a right angle."""
    c, s, n = cos(turn), sin(turn), 13
    a = np.linspace(0, 1, n)
    along = a * long
    wide = np.interp(a, (0, 0.03, 0.10, 0.18, 0.25, 0.31, 0.6, 0.9, 0.97, 1.0), (0.001, 0.0060, 0.0094, 0.0090, 0.0052, 0.0022, 0.0021, 0.0040, 0.0036, 0.0010))
    up = np.interp(a, (0, 0.12, 0.25, 0.35, 0.65, 1.0), (0.0042, 0.0012, 0.0034, 0.0080, 0.0092, 0.0046))
    dip = np.interp(a, (0, 0.03, 0.12, 0.22, 0.28, 1), (0, 0.0012, 0.0030, 0.0016, 0, 0))
    v = []
    for t in (0.0007, -0.0007):
        for k in (-1, -0.5, 0, 0.5, 1):
            for i in range(n):
                q, w, h = along[i], wide[i] * k, up[i] + t * (1 - 0.6 * abs(k)) - dip[i] * (1 - k * k)
                q, h = q * cos(tip) - h * sin(tip), q * sin(tip) + h * cos(tip)
                v.append((x + size * (q * c - w * s), y + size * (q * s + w * c), z + size * h))
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(4) for i in range(n - 1)]
    f += [tuple(5 * n + q for q in g[::-1]) for g in f]
    f += [(i, 5 * n + i, 5 * n + i + 1, i + 1) for i in range(n - 1)] + [(4 * n + i + 1, 9 * n + i + 1, 9 * n + i, 4 * n + i) for i in range(n - 1)]
    st.add(v, f, mat or METAL, True)


def tumbler(st, x, y, z, over=False):
    """A pressed bar glass with a thick bottom."""
    p = [(0.0001, 0.0), (0.0215, 0.0), (0.0232, 0.0015), (0.0250, 0.020), (0.0312, 0.0900), (0.0305, 0.0912), (0.0296, 0.0900), (0.0238, 0.0220), (0.0205, 0.0125), (0.0001, 0.0110)]
    st.turned(x, y, z, [(r, 0.0912 - h) for r, h in p[::-1]] if over else p, "glass", 1, 36)


def sugar(st, x, y, z):
    """A nickelled sugar bowl with its lid."""
    st.turned(x, y, z, crisp([(0.0001, 0), (0.030, 0), (0.032, 0.004), (0.026, 0.009), (0.034, 0.018), (0.047, 0.036), (0.050, 0.056), (0.0520, 0.058), (0.0520, 0.0615), (0.049, 0.0630), (0.040, 0.0745),
                              (0.022, 0.0825), (0.006, 0.0850), (0.006, 0.090)], 0.0008), METAL, 1, 52)
    knob(st, (x, y, z + 0.0965), 0.0085)


def linen(st, x0, x1, y0, y1, z):
    """A bar cloth folded in four, blue lines woven near its ends."""
    for k in range(4):
        d = 0.0015 * (k % 2)
        st.soft(x0 + d, x1 - d, y0 + 0.002 * (k % 3), y1 - d, z + 0.0032 * k, z + 0.0032 * (k + 1), "linen", 0.0015)
    top = z + 0.01285
    for q in (0.10, 0.13, 0.17):
        a = x0 + (x1 - x0) * q
        st.box(a, a + 0.0035, y0 + 0.003, y1 - 0.003, top - 0.0001, top + 0.0002, "blue")


def service(st, r, x, y, z, room):
    """The counter to the right of the machine as it stands before the first guests: cups on their rims, saucers, sugar, spoons in a glass, and one coffee poured.
    x, y: the machine's middle in the counter's own frame, the barman at +y. room: how much counter is left beside the machine."""
    a = x + 0.40
    if room > 0.75:
        linen(st, a - 0.01, a + 0.235, y - 0.155, y + 0.02, z)
        for i in range(3):
            for j in range(2):
                for k in range(2 if (i, j) != (2, 1) else 1):
                    cup(st, a + 0.036 + 0.078 * i + r.uniform(-0.002, 0.002), y - 0.115 + 0.075 * j + r.uniform(-0.002, 0.002), z + 0.0130 + 0.0535 * k, r.uniform(-0.5, 0.5) + (0.9 if j else -0.9), over=True)
        for n, (px, py) in ((11, (a + 0.055, y + 0.115)), (7, (a + 0.185, y + 0.128))):
            for k in range(n):
                saucer(st, px + r.uniform(-0.0012, 0.0012), py + r.uniform(-0.0012, 0.0012), z + 0.0062 * k)
        a += 0.32
    if room > 1.05:
        sugar(st, a + 0.03, y - 0.09, z)
        tumbler(st, a + 0.02, y + 0.075, z)
        saucer(st, a + 0.035, y + 0.182, z)
        cup(st, a + 0.035, y + 0.182, z + 0.0058, 2.3, full=True)
        spoon(st, a + 0.075, y + 0.196, z + 0.0125, 1.95)
        for k in range(7):
            w = 2 * pi * k / 7 + 0.3
            spoon(st, a + 0.02 - 0.012 * cos(w), y + 0.075 - 0.012 * sin(w), z + 0.0135, w, radians(76 + 3 * (k % 3)), 0.112)
