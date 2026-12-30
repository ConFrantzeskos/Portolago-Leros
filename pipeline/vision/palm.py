"""Date palms, grown from rules: the cut leaf bases up the trunk, the fibre between them, and a crown of arching fronds.

make(trunk, seed, crown, clear) returns one mesh object with its foot at the origin. trunk is the height in metres at which the fronds begin.
clear(points) may be given: it takes an array of points and says which of them would touch a building. A frond that would is left out.
"""

import bpy
import numpy as np

import materials as M

GOLD = np.radians(137.508)
UP = np.array([0.0, 0.0, 1.0])
BOOT, CUT, FIBRE, RIB, LEAF, OLD, STALK = range(7)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def grained(name, dark, mid, pale, rough, along=7.0, across=230.0, relief=0.004):
    """A surface with fibres running along it. The mesh carries metres across and along each piece as its UV."""
    t = M.Tree(name)
    uv, s, g = t.add("ShaderNodeTexCoord"), t.add("ShaderNodeMapping"), t.add("ShaderNodeNewGeometry")
    s.inputs["Scale"].default_value = (across, along, 1)
    t.link(uv, s.inputs[0], "UV")
    t.link(g, s.inputs["Location"], "Random Per Island")
    fine, broad = t.noise(s, 1.0, 6, 0.65), t.noise(t.place(), 9.0, 4, 0.6)
    own = g.outputs["Random Per Island"]
    c = t.mix(M.srgb(dark), M.srgb(mid), t.ramp(fine.outputs[0], 0.34, 0.62))
    c = t.mix(c, M.srgb(pale), t.ramp(broad.outputs[0], 0.50, 0.74))
    c = t.mix(c, t.mix((0.68, 0.66, 0.62, 1), (1.24, 1.22, 1.18, 1), own), 1.0, "MULTIPLY")
    b = t.shader(None, rough)
    t.links.new(c, b.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.75, relief), b.inputs["Normal"])
    return t.mat


def leafy(name, one, two, tip, rough=0.36, through=0.28, dry=0.03):
    """Leaflets: waxy and grey-green, each its own shade, letting some light through."""
    t = M.Tree(name)
    uv, part, g = t.add("ShaderNodeTexCoord"), t.add("ShaderNodeSeparateXYZ"), t.add("ShaderNodeNewGeometry")
    t.link(uv, part.inputs[0], "UV")
    own = g.outputs["Random Per Island"]
    c = t.mix(M.srgb(one), M.srgb(two), own)
    c = t.mix(c, M.srgb(tip), t.ramp(part.outputs[1], 0.86, 1.0))
    c = t.mix(c, M.srgb("9a7f52"), t.ramp(own, 1 - dry, 1 - dry * 0.6))
    c = t.mix(c, t.mix((0.86, 0.86, 0.86, 1), (1.1, 1.1, 1.1, 1), t.noise(t.place(), 1.7, 3).outputs[0]), 1.0, "MULTIPLY")
    b = t.shader(None, rough)
    t.links.new(c, b.inputs["Base Color"])
    glow, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(t.mix(c, M.srgb("a3a85a"), 0.4), glow.inputs[0])
    mix.inputs[0].default_value = through
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(glow.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], t.out.inputs["Surface"])
    return t.mat


def looks():
    have = bpy.data.materials.get("Date palm boots")
    if have:
        return [bpy.data.materials["Date palm " + n] for n in ("boots", "cuts", "fibre", "ribs", "leaflets", "dead leaflets", "stalks")]
    return [grained("Date palm boots", "463b30", "7f7261", "a59a87", 0.88),
            grained("Date palm cuts", "7d6a50", "b09a78", "c3b293", 0.9, 160.0, 160.0, 0.003),
            grained("Date palm fibre", "2e2118", "5a4330", "755c42", 0.95, 5.0, 500.0, 0.001),
            grained("Date palm ribs", "7f8148", "9a9a5c", "a89f64", 0.45, 3.0, 160.0, 0.0008),
            leafy("Date palm leaflets", "5e6f55", "8b9677", "a59a66"),
            leafy("Date palm dead leaflets", "8a7658", "ad9a76", "7f6a4c", 0.6, 0.15, 0.0),
            grained("Date palm stalks", "b5813a", "cf9a48", "d8ab5c", 0.5, 3.0, 120.0, 0.0006)]


class Mesh:
    """Grids of points gathered into one mesh, with a UV and a material for every face."""

    def __init__(self):
        self.v, self.f, self.uv, self.mat, self.n = [], [], [], [], 0

    def grids(self, p, uv, mat, close=False):
        """p is (pieces, along, across, 3) and uv the same with 2. close joins the last column to the first."""
        k, a, b, _ = p.shape
        i, j = np.meshgrid(np.arange(a - 1), np.arange(b if close else b - 1), indexing="ij")
        w = (j + 1) % b
        one = np.stack([i * b + j, i * b + w, (i + 1) * b + w, (i + 1) * b + j], -1).reshape(-1, 4)
        f = (one[None] + (np.arange(k) * a * b)[:, None, None]).reshape(-1, 4)
        self.v.append(p.reshape(-1, 3))
        self.uv.append(uv.reshape(-1, 2)[f])
        self.f.append(f + self.n)
        self.mat.append(np.full(len(f), mat, np.int32))
        self.n += k * a * b

    def object(self, name):
        v, f, uv, mat = (np.concatenate(x) for x in (self.v, self.f, self.uv, self.mat))
        m = bpy.data.meshes.new(name)
        m.vertices.add(len(v))
        m.vertices.foreach_set("co", v.astype(np.float32).ravel())
        m.loops.add(f.size)
        m.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
        m.polygons.add(len(f))
        m.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32))
        m.polygons.foreach_set("material_index", mat)
        m.polygons.foreach_set("use_smooth", mat != CUT)
        m.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
        for x in looks():
            m.materials.append(x)
        m.update(calc_edges=True)
        m.validate()
        return bpy.data.objects.new(name, m)


class Trunk:
    """The line the trunk follows, and its thickness without the leaf bases."""

    def __init__(self, r, high):
        self.high, self.lean, self.bow, self.way = high, r.normal(0, 0.022, 2), r.normal(0, 0.05), r.uniform(0, 2 * np.pi)

    def at(self, z):
        z = np.asarray(z, float)
        s = self.bow * np.sin(np.pi * np.clip(z / max(self.high, 1), 0, 1))
        return np.stack([self.lean[0] * z + s * np.cos(self.way), self.lean[1] * z + s * np.sin(self.way), z], -1)

    def thick(self, z):
        return 0.165 + 0.055 * np.exp(-np.maximum(z, 0) / 0.35) + 0.012 * np.sin(np.asarray(z) * 2.1 + self.way)


def boots(m, r, trunk):
    """The stubs left when old fronds were cut: curved and tapering, wrapped round the trunk in a spiral, each with a rough pale cut."""
    rise = 0.0158
    z = np.arange(-0.10, trunk.high + 0.16, rise)
    n = len(z)
    a = np.arange(n) * GOLD + r.normal(0, 0.07, n)
    up = np.clip(z / trunk.high, 0, 1)
    worn = np.clip(1.15 - 1.3 * up, 0, 1)      # the oldest, near the ground, are weathered back almost to the trunk
    long = (0.225 - 0.085 * worn) * r.lognormal(0, 0.17, n)
    tilt = np.radians(23 - 8 * worn + r.normal(0, 5.5, n))
    half, thick = (0.130 + 0.012 * up) * r.uniform(0.82, 1.12, n), (0.046 - 0.012 * worn) * r.uniform(0.85, 1.15, n)
    out, side = np.stack([np.cos(a), np.sin(a), 0 * a], -1), np.stack([-np.sin(a), np.cos(a), 0 * a], -1)
    foot, wide = trunk.at(z), trunk.thick(z)
    # A cross-section seen from above: a crescent, thick in the middle and thin at the horns, that hugs the trunk.
    q = np.array([-1.0, -0.86, -0.56, -0.20, 0.20, 0.56, 0.86, 1.0, 0.72, 0.30, -0.30, -0.72])
    outer = np.array([0.0, 0.42, 0.82, 1.0, 1.0, 0.82, 0.42, 0.0, -0.10, -0.16, -0.16, -0.10])
    s = np.array([-0.55, -0.15, 0.10, 0.34, 0.60, 0.84, 0.965, 1.0])
    skew = r.normal(0, 0.020, n)
    slope, twist = r.normal(-0.18, 0.13, n), r.normal(0, 0.16, n)
    rings, uvs = [], []
    for k, u in enumerate(s):
        w = half * (1 - 0.58 * max(u, 0) ** 0.75) * (0.93 if k == len(s) - 1 else 1.0)
        d = thick * (1 - 0.18 * u) * (0.86 if k == len(s) - 1 else 1.0) * (0.45 if u < 0 else 1.0)
        c = foot + out * (wide * 0.90 + long * u * np.sin(tilt) + 0.012 * np.sin(3 * u) + 0.030 * min(u, 0))[:, None] + UP * (long * u * np.cos(tilt))[:, None] + side * (skew * max(u, 0) ** 1.6)[:, None]
        x = w[:, None] * q + r.normal(0, 0.0014, (n, len(q)))
        wrap = wide[:, None] * (1 - np.sqrt(np.clip(1 - (0.92 * x / np.maximum(wide[:, None], 0.12)) ** 2, 0.05, 1))) * (1 - 0.75 * max(u, 0))
        y = d[:, None] * outer * 0.62 - wrap + r.normal(0, 0.0012, (n, len(q)))
        lift = (slope[:, None] * y + twist[:, None] * x) * max(u, 0) ** 3 * 1.4 + (r.normal(0, 0.0032, (n, len(q))) if u == 1.0 else 0)
        rings.append(c[:, None] + side[:, None] * x[..., None] + out[:, None] * y[..., None] + UP * lift[..., None])
        uvs.append(np.stack([x + a[:, None] % 7, long[:, None] * u + 0 * x + (z[:, None] * 13) % 5], -1))
    p, uv = np.stack(rings, 1), np.stack(uvs, 1)
    m.grids(p, uv, BOOT, True)
    # The cut, a little hollow, with splinters standing round it.
    end = p[:, -1]
    mid = end.mean(1, keepdims=True)
    inner = mid + (end - mid) * 0.55 - out[:, None] * 0.0 - UP * 0.006
    lid = np.stack([end, inner, np.repeat(mid - UP * 0.009, len(q), 1)], 1)
    m.grids(lid, lid[..., :2] * 1.0 + lid[..., 2:3] * 0.7, CUT, True)
    return rise


def core(m, r, trunk):
    z = np.linspace(-0.3, trunk.high + 0.25, int(trunk.high * 45))
    w = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    c, t = trunk.at(z), trunk.thick(z)[:, None] * 0.985 + np.abs(r.normal(0, 0.006, (len(z), 72)))
    p = c[:, None] + t[..., None] * np.stack([np.cos(w), np.sin(w), 0 * w], -1)[None]
    uv = np.stack(np.broadcast_arrays(w[None] * 0.17, z[:, None]), -1)
    m.grids(p[None], uv[None], FIBRE, True)


def fibre(m, r, trunk, each=9000):
    """Loose brown threads caught between the stubs, thickest near the crown."""
    n = int(each * trunk.high / 2)
    z = trunk.high * r.beta(1.35, 1.0, n) - 0.02
    a, turn = r.uniform(0, 2 * np.pi, n), r.normal(0, 1.1, n)
    long, wide = r.uniform(0.05, 0.19, n), r.uniform(0.0006, 0.0013, n)
    stand = np.where(r.random(n) < 0.12, 0.085, 0.030)      # most lie in the mat, a few stand clear of it
    u = np.linspace(0, 1, 5)
    rows = []
    for k in u:
        h = z + long * k * np.cos(turn)
        b = a + long * k * np.sin(turn) / 0.23
        far = trunk.thick(h) + 0.004 + stand * np.sin(np.pi * k) * r.uniform(0.3, 1.3, n)
        c = trunk.at(h) + np.stack([np.cos(b) * far, np.sin(b) * far, 0 * b], -1)
        s = np.stack([-np.sin(b), np.cos(b), 0.4 + 0 * b], -1) * (wide * (1 - 0.7 * k))[:, None]
        rows.append(np.stack([c - s, c + s], 1))
    p = np.stack(rows, 1)
    uv = np.stack(np.broadcast_arrays((np.arange(n) % 97)[:, None, None] * 0.01 + np.array([0, 0.002]), (long[:, None] * u)[..., None]), -1)
    m.grids(p, uv, FIBRE)


def sweep(start, way, long, droop, bend, n):
    """A curve that leaves in one direction and is carried over by its own weight."""
    p, d, path, dirs = start.copy(), unit(way), [start], [unit(way)]
    for k in range(1, n):
        u = k / (n - 1)
        d = unit(d - UP * droop * u ** 0.75 * (0.25 + np.hypot(d[0], d[1])) + bend * u)
        p = p + d * (long / (n - 1))
        path.append(p)
        dirs.append(d)
    return np.array(path), np.array(dirs)


def frond(m, r, start, way, long, droop, dead=False, clear=None):
    n = 26
    level = unit(np.cross(way, UP) + 1e-6)
    path, dirs = sweep(start, way, long, droop, level * r.normal(0, 0.020), n)
    roll = r.normal(0, 0.22) + np.linspace(0, r.normal(0, 0.75), n)
    side = unit(np.cross(dirs, UP) + 1e-6)
    top = np.cross(side, dirs)
    side, top = side * np.cos(roll)[:, None] + top * np.sin(roll)[:, None], top * np.cos(roll)[:, None] - side * np.sin(roll)[:, None]
    u = np.linspace(0, 1, n)
    # Leaflets, from the first stiff spines to the tip.
    count = int(long / 0.0195)
    s = np.linspace(0.13, 0.997, count) ** 0.97
    s = np.repeat(s, 2) + r.normal(0, 0.0018, 2 * count)
    hand = np.tile([-1.0, 1.0], count)
    at = lambda q: np.stack([np.interp(s, u, q[:, k]) for k in range(3)], -1)
    P, D, S, T = at(path), unit(at(dirs)), unit(at(side)), unit(at(top))
    grow = np.interp(s, (0.12, 0.17, 0.24, 0.36, 0.62, 0.88, 1.0), (0.05, 0.09, 0.62, 1.0, 0.94, 0.62, 0.30))
    size = grow * 0.43 * (long / 3.4) ** 0.5 * r.uniform(0.86, 1.10, len(s))
    open_ = np.radians(np.interp(s, (0.12, 0.25, 0.6, 1.0), (58, 58, 44, 17)) + r.normal(0, 5, len(s)))
    # They stand in small groups that point different ways, so the frond is ruffled and not a flat comb.
    group = np.repeat(np.arange(count) // 1 % 3, 2)
    lift = np.radians(np.choose(group, (34, 8, -16)) * np.interp(s, (0.1, 0.8, 1.0), (1.0, 0.75, 0.2)) + r.normal(0, 7, len(s)))
    if dead:
        lift, open_, size = lift - np.radians(38), open_ * 0.75, size * 0.92
    d = unit(D * np.cos(open_)[:, None] + (S * hand[:, None] * np.cos(lift)[:, None] + T * np.sin(lift)[:, None]) * np.sin(open_)[:, None])
    flat = unit(np.cross(d, T) * hand[:, None])
    face = unit(np.cross(flat, d) * hand[:, None])
    half = 0.0125 * np.interp(size, (0.0, 0.10, 0.4), (0.35, 0.55, 1.0)) * r.uniform(0.85, 1.15, len(s)) * (0.62 if dead else 1.0)
    fold, sag = r.uniform(0.45, 0.85, len(s)) * (1.5 if dead else 1.0), r.uniform(0.05, 0.22, len(s)) * (3.0 if dead else 1.0)
    curl = r.normal(0, 0.10, len(s))
    rows, uvs = [], []
    for k, w in ((0.0, 0.30), (0.10, 0.80), (0.34, 1.0), (0.64, 0.80), (0.87, 0.40), (1.0, 0.04)):
        c = P + d * (size * k)[:, None] - UP * (sag * size * k * k)[:, None] + flat * (curl * size * k * k)[:, None]
        x = flat * (half * w)[:, None]
        z = face * (half * w * fold)[:, None]
        rows.append(np.stack([c - x + z, c, c + x + z], 1))
        uvs.append(np.stack(np.broadcast_arrays(np.array([-1.0, 0, 1.0])[None] * half[:, None] * w, k), -1))
    p = np.stack(rows, 1)
    if clear is not None and (clear(path).any() or clear(p[:, -1, 1]).any()):
        return False
    m.grids(p, np.stack(uvs, 1), OLD if dead else LEAF)
    # The rib: broad and flat where it clasped the trunk, a thin wire at the tip.
    w = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    wide = np.interp(u, (0, 0.05, 0.14, 0.5, 1), (0.062, 0.030, 0.017, 0.010, 0.0022))
    deep = np.interp(u, (0, 0.05, 0.14, 0.5, 1), (0.026, 0.018, 0.013, 0.009, 0.0020))
    ring = path[:, None] + side[:, None] * (wide[:, None] * np.cos(w))[..., None] + top[:, None] * (deep[:, None] * np.where(np.sin(w) > 0, 0.55, 1.0) * np.sin(w))[..., None]
    m.grids(ring[None], np.stack(np.broadcast_arrays(w[None] * 0.02, (u * long)[:, None]), -1)[None], OLD if dead else RIB, True)
    return True


def sprays(m, r, start, way, long):
    """A flower stalk of the year before: a flat orange strap that arches out and ends in a tassel."""
    path, dirs = sweep(start, way, long, 0.24, np.zeros(3), 14)
    side = unit(np.cross(dirs, UP) + 1e-6)
    top = np.cross(side, dirs)
    w = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    u = np.linspace(0, 1, 14)
    ring = path[:, None] + side[:, None] * ((0.021 - 0.010 * u)[:, None] * np.cos(w))[..., None] + top[:, None] * (0.006 * np.sin(w))[None, :, None]
    m.grids(ring[None], np.stack(np.broadcast_arrays(w[None] * 0.02, (u * long)[:, None]), -1)[None], STALK, True)
    for _ in range(46):
        k = r.uniform(0.80, 1.0)
        p = np.array([np.interp(k, u, path[:, i]) for i in range(3)])
        d = unit(dirs[-1] + side[-1] * r.normal(0, 0.42) + top[-1] * r.normal(0, 0.42))
        q, e = sweep(p, d, r.uniform(0.28, 0.46), 0.55, np.zeros(3), 7)
        a = unit(np.cross(e, UP) + 1e-6)
        b = np.cross(a, e)
        v = np.linspace(0, 2 * np.pi, 4, endpoint=False)
        tube = q[:, None] + 0.0021 * (a[:, None] * np.cos(v)[None, :, None] + b[:, None] * np.sin(v)[None, :, None])
        m.grids(tube[None], np.stack(np.broadcast_arrays(v[None] * 0.002, np.linspace(0, 0.4, 7)[:, None]), -1)[None], STALK, True)


def make(trunk=5.0, seed=1, crown=1.0, clear=None, name="Date palm", count=74):
    r = np.random.default_rng(seed)
    line, m = Trunk(r, trunk), Mesh()
    core(m, r, line)
    boots(m, r, line)
    fibre(m, r, line)
    kept = 0
    for i in range(count):
        age = (i + 0.5) / count                       # 0 is the spear just opened, 1 the lowest frond
        a = i * GOLD + r.normal(0, 0.10)
        out = np.array([np.cos(a), np.sin(a), 0.0])
        high = np.radians(84 - 80 * age ** 0.86 + r.normal(0, 4))
        start = line.at(trunk + 0.34 - 0.36 * age) + out * (0.03 + 0.17 * age ** 0.6)
        long = crown * np.interp(age, (0, 0.12, 0.35, 1.0), (1.9, 2.9, 3.6, 3.3)) * r.uniform(0.93, 1.07)
        kept += frond(m, r, start, out * np.cos(high) + UP * np.sin(high), long, 0.075 + 0.030 * age, clear=clear)
    for i in range(4):                                # a few dead ones not yet cut
        a = r.uniform(0, 2 * np.pi)
        out = np.array([np.cos(a), np.sin(a), 0.0])
        frond(m, r, line.at(trunk - 0.05) + out * 0.20, out * 0.9 - UP * r.uniform(0.05, 0.5), crown * r.uniform(2.3, 2.9), 0.21, True, clear)
    for i in range(5):
        a = r.uniform(0, 2 * np.pi)
        out = np.array([np.cos(a), np.sin(a), 0.0])
        sprays(m, r, line.at(trunk + 0.12) + out * 0.16, out * 0.55 + UP * 0.8, crown * r.uniform(1.0, 1.4))
    o = m.object(name)
    print(name, len(o.data.polygons), "faces", kept, "of", count, "fronds", flush=True)
    return o
