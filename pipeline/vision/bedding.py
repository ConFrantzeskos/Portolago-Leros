"""Sheets, blankets and pillows for every bed in the town.

    python bedding.py        lets Blender's cloth fall and writes bedding.npz (ten minutes). Run it again only to change the cloth.

A bed made of boxes looks like stone. Here a sheet and a blanket are laid over a mattress and tucked under it, and a pillow is
filled with air until its seams pull, once for a narrow bed and once for a wide one. `make` sets a copy on any bed, mirrored and
stretched a little, so that no two neighbours are alike.

In bedding.npz: u across the bed from its middle, v from the head to the foot, z from the top of the mattress, in tenths of a
millimetre. The mattress is 0.14 m thick.
"""
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np

FILE = Path(__file__).with_name("bedding.npz")
THICK, STEP = 0.14, 0.015
SIZES = {"narrow": (0.76, 1.86, 2), "wide": (1.52, 1.92, 1)}     # width, length, how many different ones
_BOOK = {}


# The cloth, once ----------------------------------------------------------

def _mattress(w, n, grow=0.0):
    """A soft block with rounded edges, a little higher in the middle."""
    import bpy
    r, nu, nv, rings = 0.045, 40, 80, 7
    v, f = [], []
    around = []
    a, c, e = w / 2 + grow, n + 2 * grow, r + 0.02
    for cx, cy, t0 in ((a - e, c - grow - e, 0), (-a + e, c - grow - e, 90), (-a + e, -grow + e, 180), (a - e, -grow + e, 270)):
        around += [(cx, cy, radians(t0 + 90 * k / 8), e) for k in range(9)]
    levels = [(-r + r * sin(pi / 2 * k / rings) , r - r * cos(pi / 2 * k / rings)) for k in range(rings + 1)]          # height, inset
    levels = [(-THICK + r - r * sin(pi / 2 * k / rings), r - r * cos(pi / 2 * k / rings)) for k in range(rings, -1, -1)] + levels
    m = len(around)
    for z, inset in levels:
        v += [(x + (q - inset) * cos(t), y + (q - inset) * sin(t), z + grow) for x, y, t, q in around]
    for k in range(len(levels) - 1):
        f += [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for i in range(m)]
    f += [tuple(range((len(levels) - 1) * m, len(levels) * m)), tuple(reversed(range(m)))]
    me = bpy.data.meshes.new("Mattress")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("Mattress", me)
    bpy.context.scene.collection.objects.link(o)
    c = o.modifiers.new("Hard", "COLLISION")
    c.settings.thickness_outer, c.settings.cloth_friction = 0.004, 12
    return o


def _cloth(o, frames, mass, tension, shear, bend, pin=None, pressure=None, shrink=0.0, apart=0.004, own=0.004):
    """Let it fall for that many frames and give back where every point ends."""
    import bpy
    s = bpy.context.scene
    m = o.modifiers.new("Cloth", "CLOTH")
    q, c = m.settings, m.collision_settings
    q.quality, q.mass, q.air_damping = 7, mass, 1.5
    q.tension_stiffness = q.compression_stiffness = tension
    q.shear_stiffness, q.bending_stiffness = shear, bend
    q.tension_damping = q.compression_damping = q.shear_damping = 15
    q.bending_damping, q.shrink_min = 1.0, shrink
    if pin:
        q.vertex_group_mass = pin
    if pressure:
        q.use_pressure, q.uniform_pressure_force = True, pressure
    c.collision_quality, c.distance_min, c.use_self_collision, c.self_distance_min, c.self_friction = 3, apart, True, own, 8
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    s.frame_start, s.frame_end = 1, frames
    for k in range(1, frames + 1):
        s.frame_set(k)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    at = np.empty(len(e.data.vertices) * 3, np.float32)
    e.data.vertices.foreach_get("co", at)
    return at.reshape(-1, 3)


def _sheet(w, n, head, seed, wool):
    """Laid flat above the mattress, then its edges are carried round and under it. The corners at the foot are left to fold as they like."""
    import bpy
    rnd = np.random.default_rng(seed)
    over, tail = 0.235, 0.235
    us = np.arange(-w / 2 - over, w / 2 + over + 1e-6, STEP)
    vs = np.arange(head if wool else -tail, n + tail + 1e-6, STEP)
    nu, nv = len(us), len(vs)
    U, V = np.meshgrid(us, vs, indexing="ij")
    slack = 0.004 if wool else 0.006
    Z = 0.012 + slack * sum(np.sin(U * a + V * b + p) for a, b, p in rnd.uniform((-14, -14, 0), (14, 14, 6.28), (5, 3)))
    flat = np.stack([U, V, np.maximum(Z, 0.008)], -1).reshape(-1, 3)
    i = np.arange(nu * nv).reshape(nu, nv)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("Cloth")
    me.from_pydata(flat.tolist(), [], f.tolist())
    o = bpy.data.objects.new("Cloth", me)
    bpy.context.scene.collection.objects.link(o)
    side = (np.abs(U) > w / 2 + over - 0.03) & (V < n - 0.16) & (V > (head - 1 if wool else 0.16))
    foot = ((V > n + tail - 0.03) | ((V < -tail + 0.03) if not wool else False)) & (np.abs(U) < w / 2 - 0.13)
    g = o.vertex_groups.new(name="held")
    g.add(np.flatnonzero((side | foot).ravel()).tolist(), 1.0, "REPLACE")
    # Where the hands carry the edges: out and down, then under.
    o.shape_key_add(name="Basis")
    way = [(8, 0.045, -0.10), (18, 0.020, -THICK - 0.045), (30, -0.075, -THICK - 0.012)]
    for k, (when, out, down) in enumerate(way):
        key = o.shape_key_add(name=f"way {k}", from_mix=False)
        to = flat.reshape(nu, nv, 3).copy()
        beyond = np.abs(U) - (w / 2 + over - 0.03)
        to[..., 0] = np.where(side, np.sign(U) * (w / 2 + out - (beyond if k == 2 else 0)), to[..., 0])
        to[..., 2] = np.where(side | foot, down - (0 if k == 2 else 1) * np.maximum(beyond, 0) * side, to[..., 2])
        end = np.where(V > n / 2, n + out - (np.maximum(V - n - tail + 0.03, 0) if k == 2 else 0), -out + (np.maximum(-tail + 0.03 - V, 0) if k == 2 else 0))
        to[..., 1] = np.where(foot, end, to[..., 1])
        key.data.foreach_set("co", to.astype(np.float32).ravel())
        before = way[k - 1][0] if k else 1
        after = way[k + 1][0] if k + 1 < len(way) else None
        for frame, value in ((before, 0.0), (when, 1.0), (after, 0.0)):
            if frame:
                key.value = value
                key.keyframe_insert("value", frame=frame)
        for curve in (o.data.shape_keys.animation_data.action.fcurves):
            for p in curve.keyframe_points:
                p.interpolation = "LINEAR"
    hard = dict(mass=0.45, tension=25, shear=8, bend=1.6) if wool else dict(mass=0.18, tension=18, shear=4, bend=0.12)
    at = _cloth(o, 75, pin="held", shrink=-0.012 if wool else -0.018, apart=0.004, **hard)
    return at.reshape(nu, nv, 3)


def _pillow(seed, w=0.60, d=0.40):
    """Two layers sewn round the edge and filled until the seam pulls."""
    import bpy
    rnd = np.random.default_rng(seed)
    nu, nv = round(w / 0.0125), round(d / 0.0125)
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nu + 1), np.linspace(-d / 2, d / 2, nv + 1), indexing="ij")
    bulge = 0.018 * (1 - np.abs(2 * x / w) ** 6) * (1 - np.abs(2 * y / d) ** 6) + 0.0004
    top = np.stack([x, y, 0.05 + bulge], -1).reshape(-1, 3)
    low = np.stack([x, y, 0.05 - bulge], -1).reshape(-1, 3)
    i = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1)
    rim = np.zeros_like(i, bool)
    rim[[0, -1], :] = rim[:, [0, -1]] = True
    j = i.copy()
    j[~rim] = len(top) + np.arange((~rim).sum())
    v = np.concatenate([top, low[(~rim).ravel()]])
    v[: len(top)][rim.ravel(), 2] = 0.05
    v[:, 2] += rnd.uniform(-0.0008, 0.0008, len(v))
    quad = lambda k: np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
    f = np.concatenate([quad(i), quad(j)[:, ::-1]])
    me = bpy.data.meshes.new("Pillow")
    me.from_pydata(v.tolist(), [], f.tolist())
    o = bpy.data.objects.new("Pillow", me)
    bpy.context.scene.collection.objects.link(o)
    at = _cloth(o, 70, 0.35, 15, 5, 0.25, pressure=38 + 3 * seed, shrink=-0.01, apart=0.005, own=0.003)
    return at, f


def simulate():
    """Each piece is kept as soon as it is done, and a second start goes on from there. Delete bedding.npz to begin anew."""
    import time

    import bpy
    book = dict(np.load(FILE)) if FILE.exists() else {}

    def keep(**new):
        book.update(new)
        np.savez_compressed(FILE, **book)
    for k in range(3):
        if f"pillow-{k}" in book:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 25
        _mattress(0.76, 1.0)
        bpy.data.objects["Mattress"].location.y = -0.5
        at, f = _pillow(k)
        keep(**{f"pillow-{k}": np.round(at * 1e4).astype(np.int16), "pillow-faces": f.astype(np.int16)})
        print("PILLOW", k, at.min(0).round(3), at.max(0).round(3), flush=True)
    for size, (w, n, many) in SIZES.items():
        for k in range(many):
            for name, head, wool in (("blanket", 0.50, True), ("sheet", 0.0, False)):
                if f"{size}-{name}-{k}" in book:
                    continue
                began = time.time()
                bpy.ops.wm.read_factory_settings(use_empty=True)
                bpy.context.scene.render.fps = 25
                _mattress(w, n, 0.004 if wool else 0.0)
                at = _sheet(w, n, head, 10 * k + wool, wool)
                keep(**{f"{size}-{name}-{k}": np.round(at * 1e4).astype(np.int16)})
                print("CLOTH", size, name, k, round(time.time() - began), "s", at.shape, at.min((0, 1)).round(3), at.max((0, 1)).round(3), flush=True)
    print("BEDDING", round(FILE.stat().st_size / 1024), "KB", flush=True)


# On a bed -----------------------------------------------------------------

def wool(name, hexa):
    """A milled blanket: matt, with a short nap that catches the light at its edge."""
    import materials as M
    t = M.Tree(name)
    at, c = t.place(), M.srgb(hexa)
    nap, cloud = t.noise(at, 700, 4, 0.7), t.noise(at, 9, 4, 0.6)
    s = t.shader(None, 0.95)
    t.links.new(t.mix(t.mix(M.shade(c, 0.80), M.shade(c, 1.16), nap.outputs[0]), M.shade(c, 0.90), cloud.outputs[0]), s.inputs["Base Color"])
    s.inputs["Sheen Weight"].default_value, s.inputs["Sheen Roughness"].default_value = 0.35, 0.45
    s.inputs["Specular IOR Level"].default_value = 0.2
    t.link(t.bump(nap.outputs[0], 0.7, 0.0010), s.inputs["Normal"])
    return t.mat


def cotton(name, hexa):
    """A washed sheet: matt white, the weave only just there, creases left by the iron and the shelf."""
    import materials as M
    t = M.Tree(name)
    at, c = t.place(), M.srgb(hexa)
    weave, crease = t.noise(at, 900, 2), t.noise(at, 26, 5, 0.6)
    s = t.shader(None, 0.88)
    t.links.new(t.mix(M.shade(c, 0.95), M.shade(c, 1.02), weave.outputs[0]), s.inputs["Base Color"])
    s.inputs["Sheen Weight"].default_value, s.inputs["Specular IOR Level"].default_value = 0.10, 0.25
    s.inputs["Subsurface Weight"].default_value, s.inputs["Subsurface Radius"].default_value = 0.12, (0.004, 0.004, 0.004)
    t.link(t.bump(weave.outputs[0], 0.4, 0.0003, t.bump(crease.outputs[0], 0.35, 0.0012)), s.inputs["Normal"])
    return t.mat


def _read(name):
    if not _BOOK:
        _BOOK.update(np.load(FILE))
    a = _BOOK[name]
    return a if name.endswith("faces") else a.astype(float) / 1e4


def _add(b, points, faces, mat):
    k, n = b.slot(mat), len(b.v)
    b.v += [tuple(p) for p in points.tolist()]
    b.f += [tuple(i + n for i in f) for f in faces.tolist()]
    b.m += [k] * len(faces)


def _quads(nu, nv, flip=False):
    i = np.arange(nu * nv).reshape(nu, nv)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    return f[:, ::-1] if flip else f


def _ironed(p, w, n, head=False, times=16):
    """The two corners at the foot (or head) fell into creases finer than the weave of points, which end in teeth. They are eased into soft folds."""
    nu, nv = p.shape[:2]
    u = np.abs(np.arange(nu) - (nu - 1) / 2) * STEP
    v = (-0.235 if head else p[nu // 2, 0, 1]) + np.arange(nv) * STEP
    much = np.clip((u[:, None] - w / 2 + 0.10) / 0.08, 0, 1) * np.clip(((0.10 - v if head else v - n + 0.10)[None]) / 0.08, 0, 1)
    p = p.copy()
    for _ in range(times):
        q = np.pad(p, ((1, 1), (1, 1), (0, 0)), "reflect", reflect_type="odd")
        p += 0.5 * much[..., None] * ((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4 - p)
    return p


def _creased(p, seed, finer=2):
    """A coverlet of washed cotton: the folds it was put away in, and the pulls left by the hand that smoothed it."""
    nu, nv = p.shape[:2]
    a, c = np.linspace(0, nu - 1, (nu - 1) * finer + 1), np.linspace(0, nv - 1, (nv - 1) * finer + 1)
    i, j = np.minimum(a.astype(int), nu - 2), np.minimum(c.astype(int), nv - 2)
    s, t = (a - i)[:, None, None], (c - j)[None, :, None]
    p = (p[i][:, j] * (1 - s) + p[i + 1][:, j] * s) * (1 - t) + (p[i][:, j + 1] * (1 - s) + p[i + 1][:, j + 1] * s) * t
    u, v = np.meshgrid((np.arange(p.shape[0]) - (p.shape[0] - 1) / 2) * STEP / finer, np.arange(p.shape[1]) * STEP / finer, indexing="ij")
    r, up = np.random.default_rng(700 + seed), np.zeros(u.shape)
    for line, way in ((u, 1), (v - v.max() * 0.32, -1), (v - v.max() * 0.66, 1)):                  # put away folded in two one way and in three the other
        up += way * 0.0011 * np.exp(-(line / 0.006) ** 2)
    for _ in range(46):
        x, y, w = r.uniform(u.min(), u.max()), r.uniform(0, v.max()) ** 1.0, r.normal(0.5 * np.pi, 0.55)
        long, wide, high = r.uniform(0.10, 0.34), r.uniform(0.009, 0.020), r.uniform(0.0010, 0.0034)
        along, across = (u - x) * np.cos(w) + (v - y) * np.sin(w), -(u - x) * np.sin(w) + (v - y) * np.cos(w)
        across = across + r.uniform(-0.5, 0.5) * along ** 2
        up += high * np.exp(-(along / long) ** 2 * 1.6) * (np.exp(-(across / wide) ** 2) - 0.45 * np.exp(-((np.abs(across) - 2.1 * wide) / (1.1 * wide)) ** 2))
    q = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))
    q /= np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9
    return p + q * (np.sign(q[u.shape[0] // 2, u.shape[1] // 2, 2]) * up)[..., None]


def make(b, at, wide, long, top, seed=0, sheet="linen", cover="blanket", folded="blanket"):
    """Make up a bed. folded: the look of the blanket lying ready at the foot, or None. b: a kit.Body. at(u, v, h) gives the place in the building, v running from the head. top: the mattress's upper side."""
    rnd = np.random.default_rng(1000 + seed)
    size = "narrow" if wide < 1.2 else "wide"
    w, n, many = SIZES[size]
    k, way = int(rnd.integers(many)), 1 if rnd.random() < 0.5 else -1
    grow = np.array([way * (wide - 0.04) / w, (long - 0.09) / n, 1.0])
    e = [np.array(at(0, 0, 0), float), np.array(at(1, 0, 0), float), np.array(at(0, 1, 0), float), np.array(at(0, 0, 1), float)]
    turn = np.stack([e[1] - e[0], e[2] - e[0], e[3] - e[0]])
    flip = np.linalg.det(turn) * way < 0
    lay = lambda p: (p * grow + (0, 0.06, top)) @ turn + e[0]

    def tucked(p):
        """What still hangs below the mattress at the corners is pushed in under it, as a nurse does it, before the bed is let go."""
        p = p.copy()
        low = np.maximum(0.0, -THICK - 0.012 - p[..., 2])
        out = np.maximum(np.maximum(np.abs(p[..., 0]) - (w / 2 - 0.02), 0), np.maximum(np.abs(p[..., 1] - n / 2) - (n / 2 - 0.02), 0))
        side = np.abs(p[..., 0]) - w / 2 > np.abs(p[..., 1] - n / 2) - n / 2
        inward = low * 0.9 + np.where(low > 0, np.minimum(out, low), 0)
        p[..., 0] -= np.sign(p[..., 0]) * np.where(side, inward, 0.55 * low)
        p[..., 1] -= np.sign(p[..., 1] - n / 2) * np.where(side, 0.55 * low, inward)
        p[..., 2] = np.where(low > 0, -THICK - 0.012 - 0.06 * low, p[..., 2])
        return p
    for name, mat in (("sheet", sheet), ("blanket", cover)):
        p = _read(f"{size}-{name}-{k}")
        if name == "sheet":
            # The two fell separately, so under the blanket the sheet would come through it here and there. It stops a hand's breadth in.
            p = tucked(_ironed(p, w, n, head=True))[:, : int(np.argmax(p[p.shape[0] // 2, :, 1] > 0.50 + 0.12))]
        else:
            p = tucked(_ironed(p, w, n))
        cloth = p if folded or name == "sheet" else _creased(p, seed)
        _add(b, lay(cloth.reshape(-1, 3)), _quads(*cloth.shape[:2], flip), mat)
    # The sheet turned back over the blanket's edge: the blanket's own first hand's breadths, lifted, with a round fold at the front.
    p, q = p[:, :16], np.zeros_like(p[:, :16])
    du, dv = np.gradient(p, axis=0), np.gradient(p, axis=1)
    q = np.cross(du, dv)
    q /= np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9
    lift = np.full(16, 0.0065) + 0.0015 * np.sin(np.arange(16) * 0.8 + seed)
    over = p + q * lift[None, :, None]
    nose = [p[:, 0] + q[:, 0] * h + np.array((0, -d, 0)) for h, d in ((-0.0045, -0.03), (-0.0045, 0.004), (0.0005, 0.0075), (0.0045, 0.005))]
    hem = [p[:, 15] + q[:, 15] * 0.0035 + np.array((0, 0.006, 0)), p[:, 15] + q[:, 15] * 0.0008 + np.array((0, 0.004, 0))]
    turned = np.stack([*nose, *over.transpose(1, 0, 2), *hem], 1)
    _add(b, lay(turned.reshape(-1, 3)), _quads(*turned.shape[:2], flip), sheet)
    # Pillows
    f, two = _read("pillow-faces"), wide > 1.2
    for c in ((-0.25, 0.25) if two else (0.0,)):
        # No two pillows alike: turned over left for right or not, plumped a little more or less, and dented where the last head lay.
        way_ = 1.0 if rnd.random() < 0.5 else -1.0
        p = _read(f"pillow-{int(rnd.integers(3))}") * (way_ * float(rnd.uniform(0.96, 1.04)), float(rnd.uniform(0.95, 1.05)), float(rnd.uniform(0.88, 1.08)))
        p = p.copy()
        dent, off = float(rnd.uniform(0.004, 0.016)), rnd.uniform(-0.07, 0.07, 2)
        p[:, 2] -= dent * np.exp(-((p[:, 0] - off[0]) / 0.13) ** 2 - ((p[:, 1] - off[1] * 0.5) / 0.09) ** 2) * np.clip(p[:, 2] / 0.06, 0, 1)
        a = radians(float(rnd.uniform(-2.5, 2.5)))
        x = p[:, 0] * cos(a) - p[:, 1] * sin(a) + c * wide + float(rnd.uniform(-0.01, 0.01))
        y = p[:, 0] * sin(a) + p[:, 1] * cos(a) + 0.285
        _add(b, np.stack([x, y, p[:, 2] + top + 0.006], -1) @ turn + e[0], f if np.linalg.det(turn) * way_ > 0 else f[:, ::-1], sheet)
    if folded:
        spare(b, at, 0, long - 0.27, top + 0.020, wide - 0.14, 0.30, rnd, folded)


def spare(b, at, u, v, z, wide, deep, rnd, mat, layers=6, thick=0.0050):
    """A blanket folded in layers. The folds are round and none lies quite over the one below."""
    layers, deep, thick = layers + int(rnd.random() < 0.3), deep * float(rnd.uniform(0.90, 1.08)), thick * float(rnd.uniform(0.94, 1.12))
    yaw, slip = float(rnd.uniform(-0.055, 0.055)), rnd.uniform(-0.016, 0.009, (2, layers + 1))          # nobody folds two alike, and the ends never lie flush
    line, lay = [], []
    for k in range(layers):
        s, h = 1 if k % 2 == 0 else -1, z + (2 * k + 1) * thick
        a = deep / 2 - 0.002 * k + float(rnd.uniform(-0.0045, 0.0045))
        line += [(s * t * a, h) for t in np.linspace(-1, 1, 7)]
        lay += [k] * 7
        if k + 1 < layers:
            line += [(s * (a + thick * sin(t)), h + thick - thick * cos(t)) for t in np.linspace(0.5, pi - 0.5, 5)]
            lay += [k + t for t in np.linspace(0.15, 0.85, 5)]
    line = np.array(line)
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.stack([-d[:, 1], d[:, 0]], 1) * thick * 0.82
    ring = np.concatenate([line + side, (line - side)[::-1]])
    us = np.concatenate([[-wide / 2 + 0.002], np.linspace(-wide / 2 + 0.006, wide / 2 - 0.006, 21), [wide / 2 - 0.002]])
    wave = [float(x) for x in rnd.uniform(0, 6.28, 4)]
    rows = []
    for i, x in enumerate(us):
        s = 0.55 if i in (0, len(us) - 1) else 1.0
        c = np.concatenate([line, line[::-1]])
        p = c + (ring - c) * s
        up = np.interp(np.r_[lay, lay[::-1]], np.arange(layers + 1), np.arange(layers + 1)) / layers
        sag = (0.0035 * np.sin(x * 7 + wave[0] + p[:, 0] * 9) + 0.002 * np.sin(x * 15 + wave[1]) - 0.004 * np.cos(x * 9 + wave[2]) ** 2) * (0.3 + up) - 0.034 * up * max(0, abs(x) / (wide / 2) - 0.62) ** 1.3 + 0.0045 * up * np.sin(p[:, 0] * 24 + 5 * x + wave[3]) * np.cos(x * 6 + wave[1])
        near = max(0.0, abs(x) / (wide / 2) - 0.70) / 0.30
        ends = np.interp(np.r_[lay, lay[::-1]], np.arange(layers + 1), slip[int(x > 0)]) * near ** 2 * (1 if x > 0 else -1)
        row = []
        for (y, h), g, e in zip(p.tolist(), sag.tolist(), ends.tolist()):
            a, b_ = x + e + 0.002 * sin(9 * y + wave[2]), y + 0.004 * sin(6 * x + wave[3])
            row.append(at(u + a * cos(yaw) - b_ * sin(yaw), v + a * sin(yaw) + b_ * cos(yaw), h + g))
        rows.append(row)
    rows = np.array(rows)
    m = rows.shape[1]
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(us) - 1) for j in range(m)]
    half = m // 2
    for i, turned in ((0, False), (len(us) - 1, True)):          # the ends, layer by layer, so that the folds show from the side
        for j in range(half - 1):
            q = (i * m + j, i * m + j + 1, i * m + m - 2 - j, i * m + m - 1 - j)
            f.append(q[::-1] if turned else q)
    _add(b, rows.reshape(-1, 3), np.array(f), mat)


if __name__ == "__main__":
    import os
    import sys
    simulate()
    sys.stdout.flush()
    os._exit(0)
