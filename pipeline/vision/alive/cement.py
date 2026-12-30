"""The end of a cement path on broken marsh ground: screed that ran out over the soil and set there, with the grass standing up through it.

Everything here is imagined. The path is laid across the furrows, because one local account says the farmers were paid to carry cement on to their own fields.
The path runs along u, away from the lens; v is across it. The unit is the metre and the soil is about z = 0.
"""

from functools import cache
from math import cos, pi, radians, sin

import bpy
import numpy as np

import life
import materials as M

TURN = radians(62)  # the way the path runs, from the x axis
END = np.array([0.02, 0.30])  # the middle of its end
HALF, HIGH = 0.52, 0.052  # half its width, and its top over the soil


@cache
def lattice(n):
    return np.random.default_rng(n).uniform(-1, 1, (256, 256))


def field(x, y, size, seed, octaves=4, rough=0.5):
    """Smooth noise between about -1 and 1. size is the breadth of its largest lumps."""
    out, amp, total = np.zeros(np.broadcast(x, y).shape), 1.0, 0.0
    for k in range(octaves):
        g = lattice(seed * 101 + k)
        a, b = x / size * 2**k + 17.3 * k + 60, y / size * 2**k + 9.1 * k + 60
        i, j = np.floor(a).astype(int), np.floor(b).astype(int)
        f, h = a - i, b - j
        f, h = f * f * f * (f * (f * 6 - 15) + 10), h * h * h * (h * (h * 6 - 15) + 10)
        at = lambda p, q: g[p % 256, q % 256]
        out += amp * ((at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - h) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * h)
        total += amp
        amp *= rough
    return out / total * 1.6


def along(x, y):
    dx, dy = x - END[0], y - END[1]
    return dx * cos(TURN) + dy * sin(TURN), -dx * sin(TURN) + dy * cos(TURN)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def soil(x, y):
    """Furrows gone soft in the rain, clods, and the strip beside the path that was walked on."""
    u, v = along(x, y)
    way = x * 0.985 + y * 0.17 + 0.03 * field(x, y, 1.3, 2, 2)
    ridge = 0.5 + 0.5 * np.cos(2 * pi * way / 0.46)
    walked = 1 - step(0.10, 0.75, np.abs(v) - HALF) * step(-0.2, 0.6, np.abs(v) - HALF + np.maximum(-u, 0) * 0.3)
    walked = np.where(u > -0.8, walked, walked * step(-2.0, -0.8, u))
    z = 0.105 * (ridge**1.25 - 0.45) * (1 - 0.82 * walked) * (0.8 + 0.35 * field(x, y, 0.9, 3, 2))
    lump = field(x, y, 0.085, 4, 3, 0.55)
    z += (0.046 * np.clip(lump - 0.12, 0, None) ** 1.1 + 0.010 * lump) * (1 - 0.70 * walked)
    z += 0.0060 * field(x, y, 0.024, 5, 3) + 0.0018 * field(x, y, 0.007, 6, 2)
    return z + 0.012 * field(x, y, 2.6, 7, 2)


def screed(u, v):
    """Height of the cement over the datum, and below the soil where there is none."""
    x, y = END[0] + u * cos(TURN) - v * sin(TURN), END[1] + u * sin(TURN) + v * cos(TURN)
    # The finished path: floated flat, its long edges struck off against a board and a little broken since.
    edge = HALF + 0.004 * field(u, v * 0, 0.21, 11, 3) - 0.016 * np.clip(field(u, np.sign(v) * 3.0, 0.16, 12, 3) - 0.55, 0, None) / 0.3
    d = edge - np.abs(v)
    path = HIGH + 0.0022 * field(u, v, 0.5, 13, 2) + 0.0006 * field(u * 0.4, v * 3, 0.05, 14, 3)
    path = np.where(d > 0.007, path, path - 0.007 + np.sqrt(np.clip(0.007**2 - (0.007 - np.clip(d, 0, 0.007)) ** 2, 0, None)))
    path = np.where(d > 0, path, -0.10)
    # The tongue: what was left over, tipped out of the end and dragged a little way.
    a = u + 0.060 * field(u, v, 0.26, 15, 2) + 0.022 * field(u, v, 0.075, 16, 3) + 0.0075 * field(u, v, 0.019, 17, 3)
    b = v + 0.055 * field(u, v, 0.24, 18, 2) + 0.018 * field(u, v, 0.07, 19, 3)
    reach = 0.60 * np.exp(-(((b + 0.20) / 0.21) ** 2)) + 0.40 * np.exp(-(((b - 0.19) / 0.17) ** 2)) + 0.12 * np.exp(-((b / 0.42) ** 4)) - 0.10 * step(0.42, 0.62, np.abs(b))
    g = np.minimum(reach + a, 0.62 - np.abs(b)) * 0.72  # a runs back along the path, so the tongue lies towards -u
    thick = (0.013 + 0.031 * step(-0.40, 0.03, u)) * (0.62 + 0.38 * step(0.0, 0.16, g)) + 0.0035 * field(u, v, 0.11, 20, 3)
    wide = 0.010 + 0.030 * step(-0.2, 0.5, field(u, v, 0.13, 25, 2))  # steep where it broke, long where it ran
    bead = np.clip(1 - (1 - np.clip(g / wide, 0, 1)) ** 2, 0, None) ** 0.62
    drag = 0.0021 * np.sin(2 * pi * (a * 0.9 + 0.35 * b + 0.03 * field(u, v, 0.12, 26, 2)) / 0.058) * step(0.02, 0.10, g) * (0.5 + 0.5 * field(u, v, 0.2, 21, 2))
    tongue = np.where(g > 0, thick * bead + drag + 0.0016 * field(u, v, 0.034, 22, 3) + 0.0007 * np.clip(field(u, v, 0.0065, 23, 2) - 0.2, 0, None), -0.10)
    low = soil(x, y)
    tongue = np.where(g > 0, np.minimum(np.maximum(low, -0.004) * 0.55 + tongue, HIGH + 0.004), -0.10)
    tongue = np.where(u < 0.10, tongue, tongue - 0.10 * step(0.10, 0.20, u))
    # Drops that fell off the shovel
    rnd = np.random.default_rng(8)
    for _ in range(34):
        r = rnd.uniform(0.006, 0.024) * rnd.uniform(0.5, 1)
        cu, cv = rnd.uniform(-1.05, 0.05), rnd.uniform(-0.75, 0.75)
        q = 1 - (np.hypot((u - cu) * rnd.uniform(0.7, 1), v - cv) / r) ** 2
        if (q > 0).any():
            here = np.where(q > 0, low + 0.45 * r * np.sqrt(np.clip(q, 0, 1)), -0.10)
            tongue = np.maximum(tongue, here)
    return np.where(u > 0, np.maximum(path, tongue), np.where(u > -0.03, np.maximum(np.where(path > 0, path - HIGH * 0.55 * step(0, 0.03, -u + 0.006 * field(v, v, 0.05, 24, 3)), path), tongue), tongue))


def lines(*parts):
    """Steps that are fine where the lens looks and coarse elsewhere: (from, to, step) after one another."""
    out = [np.arange(a, b, s) for a, b, s in parts]
    return np.concatenate(out + [[parts[-1][1]]])


def fade(first, last, s0, grow=1.10):
    out, s = [first], s0
    while abs(out[-1] - first) < abs(last - first):
        s *= grow
        out.append(out[-1] + np.sign(last - first) * s)
    return np.array(out[1:])


def earth(full):
    """Terra rossa in clods: paler and dry on top, darker in the hollows, with grit in it."""
    t = M.Tree(full)
    at = t.place()
    diff, ro, disp = t.scan("rocky_gravel", 1.3, 0.3)
    big, mid, fine = t.noise(at, 1.7, 5, 0.6), t.noise(at, 21, 6, 0.65), t.noise(at, 420, 4, 0.65)
    c = t.tinted("rocky_gravel", M.srgb("63523f"), 0.22, diff)
    c = t.mix(c, M.srgb("826f58"), t.ramp(big.outputs[0], 0.42, 0.78))
    c = t.mix(c, M.srgb("473a2e"), t.ramp(mid.outputs[0], 0.56, 0.86))
    c = t.mix(c, M.srgb("978872"), t.ramp(fine.outputs[0], 0.60, 0.90))
    s = t.shader(None, 0.96)
    s.inputs["Specular IOR Level"].default_value = 0.22
    t.links.new(c, s.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.45, 0.0011, t.bump(mid.outputs[0], 0.5, 0.004, t.bump(disp, 0.9, 0.007))), s.inputs["Normal"])
    return t.mat


def grey(full):
    """Set cement: sand grains, small holes, cloudy where it dried unevenly, dust and earth along its edges."""
    t = M.Tree(full)
    at = t.place()
    big, mid, fine = t.noise(at, 2.6, 6, 0.62), t.noise(at, 30, 6, 0.65), t.noise(at, 760, 3, 0.6)
    pit = t.add("ShaderNodeTexVoronoi")
    pit.inputs["Scale"].default_value = 95
    t.link(at, pit.inputs["Vector"])
    hole = t.ramp(pit.outputs[0], 0.17, 0.05)
    c = t.mix(M.srgb("77746b"), M.srgb("979287"), t.ramp(big.outputs[0], 0.30, 0.70))
    c = t.mix(c, M.srgb("605d55"), t.ramp(mid.outputs[0], 0.55, 0.88))
    c = t.mix(c, M.srgb("b1ab9c"), t.ramp(fine.outputs[0], 0.62, 0.90))
    c = t.mix(c, M.srgb("4a453c"), hole)
    dust = t.add("ShaderNodeAttribute", attribute_name="dust", attribute_type="GEOMETRY")
    n = t.noise(at, 44, 5, 0.7)
    k = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.links.new(dust.outputs["Fac"], k.inputs[0])
    t.links.new(t.ramp(n.outputs[0], 0.25, 0.62), k.inputs[1])
    c = t.mix(c, M.srgb("70604b"), k.outputs[0])
    s = t.shader(None, 0.90)
    s.inputs["Specular IOR Level"].default_value = 0.30
    t.links.new(c, s.inputs["Base Color"])
    t.link(t.bump(hole, -0.7, 0.0016, t.bump(fine.outputs[0], 0.40, 0.0007, t.bump(mid.outputs[0], 0.35, 0.0026))), s.inputs["Normal"])
    return t.mat


def blade(name, a, b):
    def make(full):
        t = M.Tree(full)
        g = t.add("ShaderNodeNewGeometry")
        c = t.mix(M.srgb(a), M.srgb(b), g.outputs["Random Per Island"])
        s = t.shader(None, 0.55)
        s.inputs["Specular IOR Level"].default_value = 0.35
        t.links.new(c, s.inputs["Base Color"])
        glow = t.add("ShaderNodeBsdfTranslucent")
        t.links.new(c, glow.inputs["Color"])
        m = t.add("ShaderNodeMixShader")
        m.inputs[0].default_value = 0.38
        t.link(s, m.inputs[1])
        t.link(glow, m.inputs[2])
        t.link(m, t.out.inputs[0])
        return t.mat

    return life.pick(name, make)


def mesh(name, verts, faces, mats, slots=None, smooth=True):
    me = bpy.data.meshes.new(name)
    n, k = len(verts), faces.shape[1]
    me.vertices.add(n)
    me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(faces), smooth))
    if slots is not None:
        me.polygons.foreach_set("material_index", slots.astype(np.int32))
    for m in mats:
        me.materials.append(m)
    me.update(calc_edges=True)
    return bpy.data.objects.new(name, me)


def quads(nu, nv):
    i = np.arange(nu * nv).reshape(nu, nv)
    return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)


def cement(seed=3):
    rnd = np.random.default_rng(seed)
    out = []
    # Ground
    near = lines((-1.3, -0.62, 0.007), (-0.62, 0.92, 0.0032), (0.92, 1.9, 0.008))
    x = np.concatenate([fade(-1.3, -45, 0.008)[::-1], near, fade(1.9, 45, 0.010)])
    deep = lines((-1.1, -0.75, 0.007), (-0.75, 0.80, 0.0032), (0.80, 2.6, 0.009))
    y = np.concatenate([fade(-1.1, -6, 0.012)[::-1], deep, fade(2.6, 60, 0.012)])
    X, Y = np.meshgrid(x, y, indexing="ij")
    Z = soil(X, Y)
    U, V = along(X, Y)
    Z = np.where((U > 0.02) & (np.abs(V) < HALF - 0.03), np.minimum(Z, HIGH - 0.03), Z)
    out.append(mesh("Marsh ground", np.stack([X, Y, Z], 2).reshape(-1, 3), quads(*X.shape), [life.pick("Marsh ground", earth)]))
    # Cement, over a grid of its own that is dense across the edges of the path
    u = np.concatenate([lines((-1.10, 0.30, 0.0030)), fade(0.30, 26, 0.004, 1.07)])
    e = np.concatenate([lines((HALF - 0.035, HALF + 0.012, 0.0012)), lines((HALF + 0.014, 0.80, 0.0030))])
    v = np.concatenate([-e[::-1], lines((-HALF + 0.037, HALF - 0.037, 0.0030)), e])
    U, V = np.meshgrid(u, v, indexing="ij")
    Z = screed(U, V)
    x, y = END[0] + U * cos(TURN) - V * sin(TURN), END[1] + U * sin(TURN) + V * cos(TURN)
    low = soil(x, y)
    f = quads(*U.shape)
    keep = (Z.ravel()[f] > -0.09).any(1)
    o = mesh("Cement", np.stack([x, y, np.maximum(Z, low - 0.02)], 2).reshape(-1, 3), f[keep], [life.pick("Set cement", grey)])
    a = o.data.attributes.new("dust", "FLOAT", "POINT")
    a.data.foreach_set("value", np.clip(1.0 - (Z - low) / 0.022, 0, 1).astype(np.float32).ravel() * 0.85)
    out.append(o)
    # Small stones in the soil
    verts, faces, n = [], [], 0
    a, b = np.linspace(0, 2 * pi, 13)[:-1], np.linspace(-pi / 2, pi / 2, 8)
    A, B = np.meshgrid(a, b, indexing="ij")
    ball = np.stack([np.cos(B) * np.cos(A), np.cos(B) * np.sin(A), np.sin(B)], 2).reshape(-1, 3)
    i = np.arange(12 * 8).reshape(12, 8)
    i = np.concatenate([i, i[:1]], 0)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    for _ in range(900):
        r = 0.0035 * rnd.pareto(2.2) + 0.003
        px, py = rnd.uniform(-1.4, 1.9), rnd.uniform(-1.0, 2.6)
        if r > 0.030 or screed(*(np.array([c]) for c in along(px, py)))[0] > -0.09:
            continue
        w = ball * [1, rnd.uniform(0.6, 0.95), rnd.uniform(0.45, 0.8)]
        w = w * (1 + 0.16 * np.sin(ball @ rnd.uniform(-3, 3, 3) + rnd.uniform(0, 6))[:, None])
        for _ in range(4):
            d = rnd.normal(size=3)
            d /= np.linalg.norm(d)
            over = np.clip(w @ d - rnd.uniform(0.5, 0.8), 0, None)
            w = w - over[:, None] * d
        t = rnd.uniform(0, 2 * pi)
        w = np.stack([w[:, 0] * cos(t) - w[:, 1] * sin(t), w[:, 0] * sin(t) + w[:, 1] * cos(t), w[:, 2]], 1) * r
        verts.append(w + [px, py, soil(np.array([px]), np.array([py]))[0] + r * 0.12])
        faces.append(q + n)
        n += len(w)
    o = mesh("Grit", np.concatenate(verts), np.concatenate(faces), [M.surface("Field stones", "stadium_limestone_gravel_floor", "a08d74", 0.5, 0.6, 0.004)], smooth=False)
    out.append(o)
    # Grass: some of it was there first, and came up through the cement
    verts, faces, slots, n = [], [], [], 0

    def spear(px, py, z, high, lean, way, wide, slot, bend):
        nonlocal n
        k = 9
        t = np.linspace(0, 1, k)
        reach = high * (lean * t + bend * t**2.2)
        up = high * (t - 0.32 * bend * t**2.5)
        cx, cy = px + reach * cos(way), py + reach * sin(way)
        w = wide / 2 * np.clip(1.12 - t**1.7 * 1.10, 0.03, 1)
        s = way + pi / 2 + rnd.uniform(-0.7, 0.7)
        c = np.stack([cx, cy, z - 0.012 + up], 1)
        side = np.array([cos(s), sin(s), 0.0])
        fold = np.array([0, 0, -0.25])
        verts.append(np.stack([c - side * w[:, None], c + fold * w[:, None], c + side * w[:, None]], 1).reshape(-1, 3))
        i = np.arange(k * 3).reshape(k, 3) + n
        g = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        faces.append(g)
        slots.append(np.full(len(g), slot))
        n += k * 3

    def tuft(px, py, count, high, spread, green=0.55, away=False):
        flat = soil(np.array([px]), np.array([py]))[0] if away else None
        for _ in range(count):
            a, r = rnd.uniform(0, 2 * pi), spread * abs(rnd.normal())
            x_, y_ = px + r * cos(a), py + r * sin(a)
            z = flat if away else max(soil(np.array([x_]), np.array([y_]))[0], screed(*(np.array([c]) for c in along(x_, y_)))[0])
            spear(x_, y_, z, high * rnd.uniform(0.45, 1.15), rnd.uniform(0.05, 0.45), a + rnd.normal() * 0.6, rnd.uniform(0.0016, 0.0036), 0 if rnd.random() < green else 1, rnd.uniform(0.0, 0.75))

    back = lambda u_, v_: (END[0] + u_ * cos(TURN) - v_ * sin(TURN), END[1] + u_ * sin(TURN) + v_ * cos(TURN))
    for u_, v_, count, high in ((-0.33, -0.15, 13, 0.175), (-0.20, 0.17, 9, 0.135), (-0.10, -0.31, 6, 0.100), (-0.47, -0.21, 8, 0.120), (-0.27, 0.02, 5, 0.085), (-0.04, 0.34, 5, 0.110)):  # through the screed
        tuft(*back(u_, v_), count, high, 0.010, 0.8)
    for _ in range(120):  # beside it
        u_, s = rnd.uniform(-1.1, 2.6), rnd.choice([-1, 1])
        tuft(*back(u_, s * (HALF + abs(rnd.normal()) * 0.20 + 0.02)), int(rnd.integers(5, 20)), rnd.uniform(0.06, 0.19), 0.016, 0.45)
    for _ in range(2600):  # and over the field, thinly, dry stalks of last year with the new grass
        far = 0.2 + 22 * rnd.random() ** 1.7
        px, py = rnd.uniform(-1, 1) * (0.9 + 0.8 * far), far - 1.0
        p = along(px, py)
        if p[0] > -0.75 and abs(p[1]) < HALF + 0.05:
            continue
        tuft(px, py, int(rnd.integers(3, 12)), rnd.uniform(0.06, 0.24), 0.020, 0.35, True)
    grass = mesh("Grass", np.concatenate(verts), np.concatenate(faces), [blade("Field grass, green", "5f7434", "8c9a4c"), blade("Field grass, dry", "b39a62", "cdb981")], np.concatenate(slots))
    out.append(grass)
    return out
