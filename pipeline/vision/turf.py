"""Spring meadow as it grows on Leros in late April: wild oats and barley, poppies, crown daisies, mayweed and mallow.

A few round patches of real blades and flowers, each about two metres across and thinning towards its rim, are laid
over one another in their thousands. That is far denser than planting single tufts, and takes far less memory.

patches() builds them, lay() repeats them over the ground.
"""

from math import cos, pi, sin

import bpy
import numpy as np
from mathutils import Matrix, Vector

import materials as M

# Colours of leaf, dry leaf and flowers, in the order of the numbers kept in the "part" value of each point.
LEAF, STEM, POPPY, HEART, GOLD, CREAM, WHITE, MALLOW, SEED = range(9)


class Heap:
    """Points and faces gathered in blocks. Every point carries tone (its own plant), up (root to tip) and part."""

    def __init__(self):
        self.v, self.f, self.tone, self.up, self.part, self.n = [], [], [], [], [], 0

    def add(self, v, f, tone, up, part):
        """v is (plants, points, 3); f lists the faces of one plant as rows of three points."""
        k, p = v.shape[:2]
        self.v.append(v.reshape(-1, 3))
        self.f.append((np.asarray(f)[None] + self.n + p * np.arange(k)[:, None, None]).reshape(-1, 3))
        self.tone.append(np.broadcast_to(np.asarray(tone, float).reshape(-1, 1), (k, p)).ravel())
        self.up.append(np.broadcast_to(up, (k, p)).ravel())
        self.part.append(np.full(k * p, part, float))
        self.n += k * p

    def mesh(self, name, mat):
        v, f = np.concatenate(self.v).astype(np.float32), np.concatenate(self.f).astype(np.int32)
        m = bpy.data.meshes.new(name)
        m.vertices.add(len(v))
        m.vertices.foreach_set("co", v.ravel())
        m.loops.add(f.size)
        m.loops.foreach_set("vertex_index", f.ravel())
        m.polygons.add(len(f))
        m.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32))
        m.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
        for n, a in (("tone", self.tone), ("up", self.up), ("part", self.part)):
            m.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", np.concatenate(a).astype(np.float32))
        m.materials.append(mat)
        m.update(calc_edges=True)
        return bpy.data.objects.new(name, m)


def curve(root, high, way, bend, s):
    """Points at shares s along stalks that lean over under their own weight. Returns (stalks, len(s), 3)."""
    s = np.asarray(s)[None, :, None]
    side = np.stack([np.cos(way), np.sin(way), np.zeros_like(way)], -1)[:, None]
    b, h = bend[:, None, None], high[:, None, None]
    out = root[:, None] + h * (side * b * s ** 2 * (1 - 0.15 * b))
    return out + np.array([0, 0, 1.0]) * h * (s - 0.42 * np.clip(b, 0, 1.6) ** 2 * s ** 2.4)


def ribbon(heap, r, root, high, wide, bend, tone, part=LEAF, taper=(1.0, 0.92, 0.62), s=(0, 0.36, 0.72, 1.0)):
    """A flat leaf that narrows to a point, or a stalk. A stalk has three sides: a flat one vanishes when it is seen from its edge."""
    n = len(root)
    way, twist = r.uniform(0, 2 * pi, n), r.uniform(0, 2 * pi, n)
    c = curve(root, high, way, bend, s)
    across = np.stack([np.cos(twist), np.sin(twist), np.zeros(n)], -1)[:, None]
    half = (wide[:, None] * np.array(taper)[None])[..., None] / 2
    k = len(taper)
    if part == STEM:
        rib = [np.stack([np.cos(twist + q), np.sin(twist + q), np.zeros(n)], -1)[:, None] * half for q in (0, 2 * pi / 3, 4 * pi / 3)]
        v = np.concatenate([c[:, :k] + q for q in rib] + [c[:, k:]], 1)
        f = [t for a, b in ((0, k), (k, 2 * k), (2 * k, 0)) for i in range(k - 1) for t in ((a + i, b + i, b + i + 1), (a + i, b + i + 1, a + i + 1))]
        f += [(a + k - 1, b + k - 1, 3 * k) for a, b in ((0, k), (k, 2 * k), (2 * k, 0))]
        heap.add(v, f, tone, np.array([*s[:k]] * 3 + [1.0]), part)
        return c[:, -1], way
    v = np.concatenate([c[:, :k] - across * half, c[:, :k] + across * half, c[:, k:]], 1)
    f = [t for i in range(k - 1) for t in ((i, k + i, k + i + 1), (i, k + i + 1, i + 1))] + [(k - 1, 2 * k - 1, 2 * k)]
    heap.add(v, f, tone, np.array([*s[:k], *s[:k], 1.0]), part)
    return c[:, -1], way


def spindles(heap, tips, down, size, thick, tone, part=SEED):
    """Seed heads and buds: a slim six-sided double cone."""
    n = len(tips)
    up = down / np.linalg.norm(down, axis=1, keepdims=True)
    a = np.cross(up, np.array([0.3, 0.7, 0.65]))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(up, a)
    ring = [a * cos(q) + b * sin(q) for q in np.arange(4) * pi / 2]
    v = np.stack([tips] + [tips + up * size[:, None] * 0.4 + q * thick[:, None] for q in ring] + [tips + up * size[:, None]], 1)
    f = [(0, i, i % 4 + 1) for i in range(1, 5)] + [(5, i % 4 + 1, i) for i in range(1, 5)]
    heap.add(v, f, tone, np.linspace(0.6, 1, 6), part)


def rosette(heap, r, at, radius, petals, cup, part, tone, round_=0.95, share=1.0):
    """A ring of petals facing roughly up. cup lifts their tips; share is how much of the circle each one fills."""
    n = len(at)
    tilt, turn = r.normal(0, 0.35, (n, 2)), r.uniform(0, 2 * pi, n)
    nz = np.stack([tilt[:, 0], tilt[:, 1], np.ones(n)], -1)
    nz /= np.linalg.norm(nz, axis=1, keepdims=True)
    nx = np.cross(nz, np.array([0.0, 1.0, 0.0]))
    nx /= np.linalg.norm(nx, axis=1, keepdims=True)
    ny = np.cross(nz, nx)
    for k in range(petals):
        q = turn + 2 * pi * k / petals
        out, side = nx * np.cos(q)[:, None] + ny * np.sin(q)[:, None], ny * np.cos(q)[:, None] - nx * np.sin(q)[:, None]
        w = share * pi / petals
        R = radius[:, None] * r.uniform(0.88, 1.1, n)[:, None]
        lift = cup * r.uniform(0.7, 1.3, n)[:, None]
        p = lambda d, e, z: at + out * R * d + side * R * e + nz * R * z * lift
        v = np.stack([p(0.08, 0, 0), p(0.55, -w * 0.62, 0.30), p(0.60, 0, 0.18), p(0.55, w * 0.62, 0.30), p(round_, -w * 0.45, 0.9), p(1.0, 0, 0.8), p(round_, w * 0.45, 0.9)], 1)
        heap.add(v, [(0, 1, 2), (0, 2, 3), (1, 4, 5), (1, 5, 2), (2, 5, 6), (2, 6, 3)], tone, np.array([0, 0.5, 0.5, 0.5, 1, 1, 1]), part)


def roots(r, n, radius, clumps, spread, rim=0.45):
    """Plant n roots in clumps inside a circle, thinning over the outer part of it."""
    c = r.uniform(-1, 1, (clumps, 2)) * radius
    p = c[r.integers(0, clumps, n)] + r.normal(0, spread, (n, 2)) * r.uniform(0.4, 1.6, (n, 1))
    loose = r.random(n) < 0.35
    p[loose] = r.uniform(-1, 1, (loose.sum(), 2)) * radius
    d = np.hypot(*p.T) / radius
    p = p[r.random(n) < np.clip((1 - d) / rim, 0, 1)]
    return np.column_stack([p, np.full(len(p), -0.02)])


def grass(heap, r, radius, per_metre, high, wide, bend=0.7, clumps=60, spread=0.07, dry=0.12):
    p = roots(r, int(per_metre * 4 * radius ** 2), radius, clumps, spread)
    n = len(p)
    # Neighbouring clumps differ in height, as they do where the soil is thin.
    local = 0.75 + 0.5 * (0.5 + 0.5 * np.sin(p[:, 0] * 5.1 + 2.0) * np.cos(p[:, 1] * 4.3 + 0.7))
    h = np.clip(r.lognormal(np.log(high), 0.38, n), 0.25 * high, 2.4 * high) * local
    tone = np.where(r.random(n) < dry, r.uniform(0.75, 1.0, n), r.uniform(0.0, 0.62, n))
    ribbon(heap, r, p, h, wide * r.uniform(0.6, 1.35, n), np.abs(r.normal(bend, 0.35, n)), tone)


def oats(heap, r, radius, count, high):
    """Wild oats and barley: thin stalks with hanging or upright heads."""
    p = roots(r, count, radius, 9, 0.16)
    n = len(p)
    tone = r.uniform(0.35, 0.95, n)
    h = high * r.uniform(0.7, 1.25, n)
    tip, way = ribbon(heap, r, p, h, np.full(n, 0.0022), np.abs(r.normal(0.35, 0.15, n)), tone, STEM, (1.0, 0.9, 0.7))
    side = np.stack([np.cos(way), np.sin(way), np.zeros(n)], -1)
    for k in range(5):
        at = tip + np.column_stack([r.normal(0, 0.012, (n, 2)), -0.018 * k + r.normal(0, 0.004, n)]) - side * 0.006 * k
        spindles(heap, at, side * 0.5 + np.column_stack([r.normal(0, 0.4, (n, 2)), np.full(n, -0.75)]), r.uniform(0.016, 0.026, n), np.full(n, 0.0026), tone)


def poppies(heap, r, radius, count):
    p = roots(r, count, radius, 5, 0.22)
    n = len(p)
    tone = r.random(n)
    tip, _ = ribbon(heap, r, p, r.uniform(0.22, 0.46, n), np.full(n, 0.0026), np.abs(r.normal(0.22, 0.12, n)), tone * 0.5, STEM, (1.0, 0.9, 0.8))
    rosette(heap, r, tip, r.uniform(0.021, 0.034, n), 4, 0.75, POPPY, tone, 0.93, 1.5)
    spindles(heap, tip, np.tile([0.0, 0.0, 1.0], (n, 1)), np.full(n, 0.009), np.full(n, 0.0045), tone, HEART)
    # Buds hang their heads.
    p = roots(r, count // 2, radius, 5, 0.22)
    n = len(p)
    tip, _ = ribbon(heap, r, p, r.uniform(0.16, 0.34, n), np.full(n, 0.0022), np.abs(r.normal(0.5, 0.15, n)), r.random(n) * 0.5, STEM, (1.0, 0.9, 0.8))
    spindles(heap, tip, np.tile([0.1, 0.0, -1.0], (n, 1)), np.full(n, 0.017), np.full(n, 0.005), r.random(n) * 0.4, STEM)


def daisies(heap, r, radius, count, high, size, petals, part):
    """Crown daisies (gold, or gold with cream tips) and mayweed (white), on branching leafy stalks."""
    p = roots(r, count, radius, max(3, count // 14), 0.12)
    n = len(p)
    tone = r.random(n)
    tip, _ = ribbon(heap, r, p, high * r.uniform(0.6, 1.3, n), np.full(n, 0.003), np.abs(r.normal(0.25, 0.12, n)), tone * 0.45, STEM, (1.0, 0.9, 0.8))
    rad = size * r.uniform(0.75, 1.2, n)
    rosette(heap, r, tip, rad, petals, 0.18, part, tone, 0.97, 0.98)
    # The raised yellow middle.
    a = 2 * pi * np.arange(8) / 8
    rim = np.stack([np.cos(a), np.sin(a), np.full(8, 0.25)], -1)
    v = np.concatenate([tip[:, None] + rad[:, None, None] * 0.34 * rim[None], tip[:, None] + rad[:, None, None] * np.array([0, 0, 0.30])], 1)
    heap.add(v, [(i, (i + 1) % 8, 8) for i in range(8)], tone, np.full(9, 0.1), GOLD)
    for k in range(6):
        at = p + np.column_stack([r.normal(0, 0.012, (n, 2)), high * r.uniform(0.1, 0.55, n)])
        ribbon(heap, r, at, r.uniform(0.03, 0.07, n), np.full(n, 0.009), np.abs(r.normal(1.0, 0.3, n)), tone * 0.4)


def mallows(heap, r, radius, count):
    p = roots(r, count, radius, 3, 0.10)
    n = len(p)
    for k in range(3):
        tip, _ = ribbon(heap, r, p, r.uniform(0.18, 0.42, n), np.full(n, 0.0035), np.abs(r.normal(0.4, 0.2, n)), r.random(n) * 0.4, STEM, (1.0, 0.9, 0.8))
        rosette(heap, r, tip, r.uniform(0.014, 0.021, n), 5, 0.35, MALLOW, r.random(n), 0.96, 0.95)
        leaf = p + np.column_stack([r.normal(0, 0.05, (n, 2)), r.uniform(0.05, 0.28, n)])
        rosette(heap, r, leaf, r.uniform(0.025, 0.045, n), 5, 0.25, LEAF, r.random(n) * 0.35, 0.96, 1.05)


def clover(heap, r, radius, count):
    """Low broad leaves that fill the bottom of the sward."""
    p = roots(r, count, radius, 40, 0.09)
    p[:, 2] = r.uniform(0.008, 0.045, len(p))
    rosette(heap, r, p, r.uniform(0.010, 0.022, len(p)), 3, 0.25, LEAF, r.random(len(p)) * 0.5, 0.95, 1.1)


def material():
    """Leaves let light through, which is what makes a meadow glow against the sun."""
    t = M.Tree("Meadow")
    get = lambda n: t.add("ShaderNodeAttribute", attribute_name=n).outputs["Fac"]
    tone, up, part = get("tone"), get("up"), get("part")
    where = t.add("ShaderNodeNewGeometry")
    drift = t.add("ShaderNodeTexNoise")
    drift.inputs["Scale"].default_value, drift.inputs["Detail"].default_value = 0.22, 4
    t.links.new(where.outputs["Position"], drift.inputs["Vector"])
    fresh = t.mix(M.srgb("5f7434"), M.srgb("8b9a4c"), t.ramp(tone, 0.0, 0.62))
    fresh = t.mix(fresh, M.srgb("a7a35c"), t.ramp(drift.outputs[0], 0.44, 0.72))
    old = t.mix(fresh, M.srgb("c9b98a"), t.ramp(tone, 0.70, 0.78))
    # Tips yellow first, roots stay pale.
    leaf = t.mix(old, M.srgb("b3a867"), t.ramp(up, 0.70, 1.25))
    leaf = t.mix(M.srgb("7d7f4d"), leaf, t.ramp(up, 0.0, 0.22))

    def pick(c, n, other):
        near = t.add("ShaderNodeMath", operation="COMPARE")
        near.inputs[1].default_value, near.inputs[2].default_value = n, 0.3
        t.links.new(part, near.inputs[0])
        return t.mix(c, other, near.outputs[0])
    c = pick(leaf, STEM, t.mix(M.srgb("7f8a4b"), M.srgb("bdae7c"), t.ramp(tone, 0.4, 0.9)))
    c = pick(c, POPPY, t.mix(M.srgb("a5140c"), M.srgb("cf2f17"), tone))
    c = pick(c, HEART, M.srgb("2a2a22"))
    c = pick(c, GOLD, t.mix(M.srgb("d49a13"), M.srgb("e6b524"), tone))
    c = pick(c, CREAM, t.mix(M.srgb("dfa91c"), M.srgb("efe6c4"), t.ramp(up, 0.42, 0.62)))
    c = pick(c, WHITE, M.srgb("e9e7dd"))
    c = pick(c, MALLOW, t.mix(M.srgb("7d3f7e"), M.srgb("a568a3"), tone))
    c = pick(c, SEED, t.mix(M.srgb("a9a26a"), M.srgb("cdbd8b"), tone))
    b = t.shader(None, 0.55)
    b.inputs["Specular IOR Level"].default_value = 0.35
    t.links.new(c, b.inputs["Base Color"])
    glow, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    warm = t.mix(c, M.srgb("c9d06a"), 0.18)
    t.links.new(warm, glow.inputs[0])
    mix.inputs[0].default_value = 0.38
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(glow.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], t.out.inputs["Surface"])
    return t.mat


RADIUS = 1.1


def patches(seed=38):
    """All kinds of patch, each in a few versions, as hidden objects ready for lay()."""
    mat, out = material(), {}

    def make(kind, versions, fill):
        out[kind] = []
        for k in range(versions):
            r, heap = np.random.default_rng((seed, len(out), k)), Heap()
            fill(heap, r)
            out[kind].append(heap.mesh(f"Turf {kind} {k}", mat))

    def sward(h, r):
        grass(h, r, RADIUS, 900, 0.13, 0.0055, 0.8, 70)
        clover(h, r, RADIUS, 1500)
        daisies(h, r, RADIUS, 10, 0.14, 0.012, 9, WHITE)

    def tall(h, r):
        grass(h, r, RADIUS, 760, 0.22, 0.0058, 0.75, 46, 0.09, 0.2)
        oats(h, r, RADIUS, 110, 0.46)
        clover(h, r, RADIUS, 600)

    def flowers(h, r):
        grass(h, r, RADIUS, 640, 0.17, 0.0055, 0.8, 50)
        clover(h, r, RADIUS, 900)
        oats(h, r, RADIUS, 26, 0.40)
        poppies(h, r, RADIUS, 26)
        daisies(h, r, RADIUS, 46, 0.30, 0.022, 13, CREAM if r.random() < 0.5 else GOLD)

    def mayweed(h, r):
        grass(h, r, RADIUS, 620, 0.14, 0.0055, 0.8, 50)
        clover(h, r, RADIUS, 900)
        daisies(h, r, RADIUS, 120, 0.20, 0.012, 10, WHITE)
        mallows(h, r, RADIUS, 6)

    def thin(h, r):
        grass(h, r, RADIUS, 210, 0.085, 0.005, 1.0, 16, 0.05, 0.25)
        clover(h, r, RADIUS, 260)
        daisies(h, r, RADIUS, 7, 0.11, 0.011, 9, WHITE)

    def far(h, r):
        grass(h, r, 2.4, 150, 0.19, 0.016, 0.7, 60, 0.20, 0.2)
        daisies(h, r, 2.4, 34, 0.26, 0.026, 6, GOLD)

    for kind, n, fill in (("sward", 5, sward), ("tall", 4, tall), ("flowers", 5, flowers), ("mayweed", 3, mayweed), ("thin", 4, thin), ("far", 5, far)):
        make(kind, n, fill)
    return out


def lawn(versions=4, seed=7):
    """Mown grass: round pieces 30 cm in radius, thick and four or five centimetres high, for beds with a kerb."""
    mat, out = material(), []
    for k in range(versions):
        r, h = np.random.default_rng((seed, k)), Heap()
        grass(h, r, 0.30, 15000, 0.042, 0.0030, 0.9, 150, 0.05, 0.07)
        clover(h, r, 0.30, 22)
        if k == 0:
            daisies(h, r, 0.30, 3, 0.05, 0.008, 9, WHITE)
        out.append(h.mesh(f"Turf lawn {k}", mat))
    return out


def lay(name, thing, places, group):
    """Repeat an object at (point, normal, turn, scale), one small face for each."""
    if not places:
        return
    v = []
    for p, up, turn, k in places:
        m = Matrix.Translation(p) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(turn, 4, "Z")
        for a in (0.25, 0.75, 1.25, 1.75):
            v.append(tuple(m @ Vector((k * cos(a * pi) / 2 ** 0.5, k * sin(a * pi) / 2 ** 0.5, 0))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v, [], [tuple(range(i, i + 4)) for i in range(0, len(v), 4)])
    o = bpy.data.objects.new(name, mesh)
    group.objects.link(o)
    o.instance_type, o.use_instance_faces_scale = "FACES", True
    o.show_instancer_for_render = o.show_instancer_for_viewport = False
    c = bpy.data.objects.new(f"{thing.name} • {name}", thing.data)
    group.objects.link(c)
    c.parent = o
