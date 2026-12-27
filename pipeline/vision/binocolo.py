"""A pair of 7 x 50 naval glasses, as an Italian officer of the watch had round his neck in the 1930s.

The type is general: Porro prisms, so the front tubes stand wider apart than the eyepieces; bodies of light alloy covered in grained black leathercloth; black
enamel elsewhere, worn to the brass where hands and buttons rub. No maker's name is drawn. That a pair stood on this rail is inferred.
Measures: about 18.5 cm high and 20 cm wide, front lenses 50 mm, eyepieces 65 mm apart.

They stand on their front rims, on z = 0, with the hinge along z. The user's side is -y.
"""
from math import cos, pi, radians, sin

import numpy as np
from mathutils import Matrix

import materials as M
from life import Kit, pick

WIDE, NEAR = 0.0590, 0.0325                     # half the distance between the front tubes, and between the eyepieces


def grain(name="Binocular leathercloth"):
    """Pressed black leathercloth: small rounded pebbles, a dull sheen on their tops and grey salt between them."""
    def make(full):
        t = M.Tree(full)
        at = t.place()
        cell = t.add("ShaderNodeTexVoronoi", feature="SMOOTH_F1")
        t.link(at, cell.inputs["Vector"])
        cell.inputs["Scale"].default_value = 780
        wide = t.noise(at, 28, 5, 0.6)
        s = t.shader(None, 0.42)
        low = t.ramp(cell.outputs["Distance"], 0.35, 0.75)
        c = t.mix(M.srgb("1d1c1b"), M.srgb("3a3834"), low)
        t.links.new(t.mix(c, M.srgb("4a4741"), t.mix((0, 0, 0, 1), (0.35, 0.35, 0.35, 1), t.ramp(wide.outputs[0], 0.55, 0.8))), s.inputs["Base Color"])
        t.links.new(t.mix((0.40,) * 3 + (1,), (0.66,) * 3 + (1,), low), s.inputs["Roughness"])
        inv = t.add("ShaderNodeMath", operation="SUBTRACT")
        inv.inputs[0].default_value = 1.0
        t.link(cell, inv.inputs[1], "Distance")
        t.link(t.bump(inv.outputs[0], 0.75, 0.00045), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


def enamel(name="Binocular enamel", rubbed=0.0):
    """Stoved black enamel. rubbed: how much of it has gone, down to brass."""
    def make(full):
        t = M.Tree(full)
        at = t.place()
        s = t.shader(None, 0.24)
        fine, wide = t.noise(at, 420, 4, 0.7), t.noise(at, 60, 5, 0.6)
        edge = t.add("ShaderNodeMath", operation="MULTIPLY_ADD", use_clamp=True)
        t.link(wide, edge.inputs[0], "Fac")
        edge.inputs[1].default_value, edge.inputs[2].default_value = 1.0, rubbed - 0.5
        bare = t.ramp(edge.outputs[0], 0.46, 0.52)
        t.links.new(t.mix(M.srgb("141414"), M.srgb("94805a"), bare), s.inputs["Base Color"])
        t.links.new(bare, s.inputs["Metallic"])
        t.links.new(t.mix((0.17,) * 3 + (1,), (0.265,) * 3 + (1,), fine.outputs[0]), s.inputs["Roughness"])
        t.link(t.bump(fine.outputs[0], 0.10, 0.0002), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


def through(points, each=14):
    """A smooth line through every point (Catmull and Rom's), `each` steps from one to the next."""
    p = np.asarray(points, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for t in np.linspace(0, 1, each, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def hull(x0, r0, x1, r1, n=30):
    """Outline round two circles on the x axis, anticlockwise."""
    s = 1 if x1 > x0 else -1
    a = np.arccos((r0 - r1) / abs(x1 - x0))
    far = [(x1 + r1 * cos(q), r1 * sin(q)) for q in np.linspace(-a, a, n)]
    near = [(x0 + r0 * cos(q), r0 * sin(q)) for q in np.linspace(a, 2 * pi - a, n)]
    pts = [(x0 + abs(x - x0) * (1 if x >= x0 else -1), y) for x, y in far + near]
    return pts if s > 0 else [(2 * x0 - x, y) for x, y in pts][::-1]


def body(k, side, skin, black, worn, glass):
    x = side * WIDE
    e = side * NEAR
    # Front tube: a rim that has stood on many rails, a ring, the covered barrel, then the cone up to the prism box.
    k.turned([(0.0262, 0.004), (0.0270, 0.0004), (0.0290, 0.0), (0.0308, 0.0008), (0.0314, 0.0030), (0.0314, 0.0085), (0.0306, 0.0100)], worn, (x, 0, 0), n=72)
    k.turned([(0.0306, 0.0100), (0.0296, 0.0106), (0.0296, 0.0128)], black, (x, 0, 0), n=72)
    k.turned([(0.0296, 0.0128), (0.0303, 0.0134), (0.0303, 0.0660), (0.0296, 0.0668)], skin, (x, 0, 0), n=72)
    k.turned([(0.0296, 0.0668), (0.0300, 0.0674), (0.0300, 0.0708), (0.0288, 0.0722), (0.0235, 0.0920), (0.0226, 0.0960), (0.0226, 0.0985), (0.0262, 0.0990), (0.0262, 0.1015)], black, (x, 0, 0), n=72)
    k.turned([(0.0262, 0.004), (0.0258, 0.020), (0, 0.0225)], glass, (x, 0, 0), n=48)
    # Prism box, covered, between two plates.
    inner = side * 0.0285
    plan = lambda grow: hull(x, 0.0300 + grow, inner, 0.0225 + grow) if side < 0 else hull(inner, 0.0225 + grow, x, 0.0300 + grow)

    def layer(z0, z1, look, grow, ease=0.0010):
        rings = []
        for z, g in ((z0, grow - ease), (z0 + ease, grow), (z1 - ease, grow), (z1, grow - ease)):
            rings.append([(px, py, z) for px, py in plan(g)])
        k.grid(rings, look, True)
        n = len(rings[0])
        k.add(rings[0], [tuple(range(n))[::-1]], look)
        k.add(rings[-1], [tuple(range(n))], look)
    layer(0.1010, 0.1040, worn, 0.0012)
    layer(0.1040, 0.1462, skin, 0.0, 0.0004)
    layer(0.1462, 0.1496, worn, 0.0014)
    for px, py in ((x + side * 0.0215, 0.0135), (x + side * 0.0215, -0.0135), (x - side * 0.010, 0.0245), (x - side * 0.010, -0.0245)):
        k.turned([(0.0024, 0.1494), (0.0023, 0.1500), (0.0008, 0.1503), (0, 0.1503)], worn, (px, py, 0), n=16)
        k.box(px - 0.0019, px + 0.0019, py - 0.0002, py + 0.0002, 0.1500, 0.15036, black, 0)
    # Eyepiece: a stem, a milled ring with its scale, the cup.
    k.turned([(0.0205, 0.1494), (0.0205, 0.1520), (0.0168, 0.1530), (0.0168, 0.1580)], black, (e, 0, 0), n=60)
    teeth = 90
    a = np.arange(teeth * 4) * 2 * pi / (teeth * 4)
    mill = 1 - 0.022 * (np.sin(a * teeth) > 0)
    k.grid([[(e + r * m * cos(q), r * m * sin(q), z) for q, m in zip(a, mill if deep else np.ones_like(mill))] for r, z, deep in (
        (0.0168, 0.1580, 0), (0.0200, 0.1583, 0), (0.0207, 0.1590, 1), (0.0207, 0.1652, 1), (0.0200, 0.1660, 0), (0.0172, 0.1663, 0))], worn, True)
    k.turned([(0.0172, 0.1663), (0.0172, 0.1700), (0.0186, 0.1712), (0.0206, 0.1780), (0.0214, 0.1832), (0.0212, 0.1846), (0.0200, 0.1850), (0.0178, 0.1822), (0.0150, 0.1786), (0.0128, 0.1772)],
             pick("Binocular cups", lambda f: M.paint(f, "17130f", 0.16)), (e, 0, 0), n=60)
    k.turned([(0.0130, 0.1773), (0.0080, 0.1786), (0, 0.1790)], glass, (e, 0, 0), n=40)
    # The lug for the strap.
    lug = [(x + side * 0.0296, 0, 0.1165), (x + side * 0.0352, 0, 0.1180), (x + side * 0.0372, 0, 0.1225), (x + side * 0.0352, 0, 0.1270), (x + side * 0.0296, 0, 0.1285)]
    k.tube(through(lug, 8), 0.0015, worn, 10)
    return lug[2]


def binocular(strap=()):
    """The glasses with their strap. strap: runs of points for it to follow, each with the way its face looks."""
    k = Kit()
    skin, black, worn = grain(), enamel(), enamel("Binocular enamel, rubbed", 0.36)
    glass = pick("Binocular lens", lambda f: M.paint(f, "0b1016", 0.03))
    lugs = [body(k, s, skin, black, worn, glass) for s in (-1, 1)]
    # Hinge: an axle, an arm from each body above and below, the scale for the eyes' distance on top.
    k.turned([(0, 0.0905), (0.0058, 0.0905), (0.0066, 0.0915), (0.0066, 0.1610), (0.0100, 0.1614), (0.0104, 0.1622), (0.0104, 0.1650), (0.0096, 0.1658), (0, 0.1660)], worn, (0, 0, 0), n=48)
    for z0, z1 in ((0.0935, 0.1005), (0.1498, 0.1560)):
        for s in (-1, 1):
            a, b = (z0, (z0 + z1) / 2 - 0.0002) if s < 0 else ((z0 + z1) / 2 + 0.0002, z1)
            k.turned([(0.0070, a), (0.0100, a + 0.0004), (0.0100, b - 0.0004), (0.0070, b)], black, (0, 0, 0), n=48)
            k.box(min(s * 0.0080, s * 0.0300), max(s * 0.0080, s * 0.0300), -0.0065, 0.0065, a, b, black, 0.0008)
    look = pick("Binocular strap", lambda f: strapping(f))
    for run in strap:
        if len(run) > 1:
            band(k, run, look)
    return k.object("Life • Naval glasses", 40), lugs


def strapping(full):
    """Brown harness leather, dark from hands and salt, with a cracked shine."""
    t = M.Tree(full)
    at = t.place()
    s = t.shader(None, 0.46)
    wide, fine = t.noise(at, 22, 5, 0.62), t.noise(at, 260, 5, 0.7)
    t.links.new(t.mix(M.srgb("3d2618"), M.srgb("6a4429"), t.ramp(wide.outputs[0], 0.32, 0.72)), s.inputs["Base Color"])
    t.links.new(t.mix((0.34,) * 3 + (1,), (0.62,) * 3 + (1,), fine.outputs[0]), s.inputs["Roughness"])
    t.link(t.bump(fine.outputs[0], 0.35, 0.0004), s.inputs["Normal"])
    return t.mat


def band(k, run, look, wide=0.0115, thick=0.0021):
    """A strap through points given as (x, y, z, ux, uy, uz): the place, and the way its face looks."""
    p = through([q[:3] for q in run])
    u = through([q[3:6] for q in run])
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    u = u - (u * d).sum(1)[:, None] * d
    u /= np.linalg.norm(u, axis=1)[:, None]
    w = np.cross(d, u)
    sec = [(-0.5, -0.30), (-0.46, -0.5), (0.46, -0.5), (0.5, -0.30), (0.5, 0.30), (0.46, 0.5), (0.40, 0.46), (-0.40, 0.46), (-0.46, 0.5), (-0.5, 0.30)]
    k.grid(np.stack([p + w * a * wide + u * b * thick for a, b in sec], 1), look, True)


def on_rail(group, at, turn, half, face=None, drop=0.24):
    """Stand the glasses on a rail that runs along x at a height z: at = (x, y, z). half: half the width of the rail's flat top; face: how far out its side stands,
    if it is bevelled over 4 cm. The strap lies on the rail in a loop and hangs over the user's side."""
    face = face or half
    x1 = WIDE + 0.0372
    up, out = (0, 0, 1), (0, -1, 0)
    t = 0.0012
    edge, side = -(half + 0.001), -(face + 0.002)
    slant = (0, -0.8, 0.6) if face > half else (0, -1, 0.2)
    over = lambda x, back: [(x, edge + 0.022, t, *up), (x + 0.005 * back, edge + 0.003, t - 0.0005, 0, -0.4, 0.9), (x + 0.008 * back, (edge + side) / 2 - 0.002, -0.020, *slant), (x + 0.011 * back, side - 0.002, -0.046, 0, -1, 0.3)]
    # From the left lug it falls to the stone, runs along it and goes over the edge; it hangs in a bow, comes up again, and crosses the stone to the right lug.
    run = [(-x1, 0, 0.1225, -1, 0, 0.1), (-x1 - 0.010, -0.004, 0.105, -1, 0, 0.35), (-x1 - 0.028, -0.014, 0.050, -0.9, -0.1, 0.55), (-x1 - 0.044, -0.030, 0.010, -0.5, -0.2, 0.9), (-x1 - 0.050, -0.050, t, 0, -0.1, 1)]
    run += over(-x1 - 0.040, 1) + [(-x1 - 0.018, side - 0.003, -0.10, *out), (-x1 + 0.018, side - 0.004, -drop + 0.035, *out), (-x1 + 0.062, side - 0.005, -drop, *out), (-x1 + 0.104, side - 0.005, -drop + 0.040, *out),
                                   (-x1 + 0.126, side - 0.004, -0.10, *out)] + over(-x1 + 0.140, -1)[::-1]
    run += [(x1 - 0.026, -0.060, t, 0.1, 0, 1), (x1 + 0.016, -0.046, 0.0065, 0.3, -0.2, 1), (x1 + 0.030, -0.024, 0.040, 0.95, -0.2, 0.4), (x1 + 0.013, -0.006, 0.100, 1, 0, 0.3), (x1, 0, 0.1225, 1, 0, 0.1)]
    o, _ = binocular((run,))
    group.objects.link(o)
    o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(radians(turn), 4, "Z")
    return o
