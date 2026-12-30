"""Small trees with one bare stem and a clipped crown, such as stood in front of the barracks.

The colour slide of 1944 is the one good look at them: a straight stem as high as a man, and on it a narrow, close crown, taller than it is wide, about
four metres to the top. The trees of the naval base had by then had nine years or so in the ground, so they were of a slow kind and kept short with
shears. Which kind is not known. They are given here as privet, which Italian towns used in just this way: leaves in opposite pairs, oval and glossy.

make(n) returns trees about 3 m high, standing on z = 0. headed() is one tall gum cut back to a round head, for the market.
"""

from functools import cache
from math import pi

import bpy
import numpy as np

import gum
import materials as M
import mastic
import olive


def leaf():
    """Dark and shining above, paler beneath. The newest leaves of the spring are a yellower green."""
    t = M.Tree("Privet leaf")
    g, plant = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeObjectInfo")
    part, under = g.outputs["Random Per Island"], g.outputs["Backfacing"]
    top = t.mix(M.srgb("3d4a2c"), M.srgb("5c6a3c"), part)
    top = t.mix(top, t.mix(M.srgb("44512f"), M.srgb("5a6038"), plant.outputs["Random"]), 0.30)
    top = t.mix(top, M.srgb("7f8c4a"), t.ramp(part, 0.90, 0.94))
    top = t.mix(top, M.srgb("a08a3e"), t.ramp(part, 0.988, 0.992))
    b = t.shader(None, 0.30)
    t.links.new(t.mix(top, t.mix(M.srgb("6d7852"), M.srgb("7f885e"), part), under), b.inputs["Base Color"])
    t.links.new(t.mix((0.28,) * 3 + (1,), (0.62,) * 3 + (1,), under), b.inputs["Roughness"])
    through, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(t.mix(top, M.srgb("8f9f45"), 0.5), through.inputs[0])
    mix.inputs[0].default_value = 0.18
    end = next(n for n in t.mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(through.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], end.inputs["Surface"])
    return t.mat


def bark():
    """Smooth, grey-brown, with fine cracks along the stem and paler scars across it."""
    t = M.Tree("Privet bark")
    here = t.add("ShaderNodeTexCoord").outputs["Object"]
    along, across = t.add("ShaderNodeMapping"), t.add("ShaderNodeMapping")
    along.inputs["Scale"].default_value, across.inputs["Scale"].default_value = (1, 1, 0.12), (1, 1, 5.0)
    t.links.new(here, along.inputs[0])
    t.links.new(here, across.inputs[0])
    crack = t.noise(along.outputs[0], 130, 5, 0.65).outputs[0]
    scar = t.noise(across.outputs[0], 34, 2, 0.5).outputs[0]
    tone = t.mix(M.srgb("6a6154"), M.srgb("8f8574"), t.ramp(crack, 0.35, 0.68))
    tone = t.mix(tone, M.srgb("a79d8a"), t.ramp(scar, 0.66, 0.72))
    tone = t.mix(tone, M.srgb("7f8061"), t.ramp(t.noise(here, 7, 3, 0.6).outputs[0], 0.60, 0.80))
    b = t.shader(None, 0.85)
    t.links.new(tone, b.inputs["Base Color"])
    t.links.new(t.bump(crack, 0.5, 0.004).outputs[0], b.inputs["Normal"])
    return t.mat


def limb(points, radii, sides=9):
    """A round limb through some points. Returns its points and four-cornered faces."""
    p, r = np.array(points, float), np.array(radii, float)
    d = olive.unit(np.gradient(p, axis=0))
    a = olive.unit(np.cross(d, (0.3, 1.0, 0.1)))
    b = np.cross(d, a)
    w = np.linspace(0, 2 * pi, sides, endpoint=False)
    v = (p[:, None] + r[:, None, None] * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])).reshape(-1, 3)
    i = np.arange(len(p) * sides).reshape(len(p), sides)
    return v, np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)


def tree(name, seed, mats, high, clear, wide, count=2600):
    """clear: how high the stem is bare. wide: across the crown."""
    r = np.random.default_rng(seed)
    middle, half = np.array([*r.normal(0, 0.05, 2), (clear + high) / 2]), np.array([wide / 2, wide / 2 * r.uniform(0.88, 1.0), (high - clear) / 2])
    phase = r.uniform(0, 2 * pi, 6)

    def skin(u):
        """How far out the crown reaches: clipped, but by hand, and a little broader below than above."""
        lump = 0.055 * np.sin(5 * u[:, 0] + phase[0]) * np.cos(4 * u[:, 2] + phase[1]) + 0.045 * np.sin(7 * u[:, 1] + phase[2]) + 0.03 * np.sin(11 * u[:, 2] + phase[3])
        return (1 + lump) * (1 - 0.13 * u[:, 2:3].ravel())
    parts, faces, kinds, base = [], [], [], 0

    def put(v, f, k):
        nonlocal base
        parts.append(v)
        faces.append(f + base)
        kinds.append(np.broadcast_to(k, len(f)))
        base += len(v)
    # The stem, not quite straight, wider where it enters the ground
    z = np.linspace(-0.12, clear + 0.30, 26)
    bend = np.stack([0.028 * np.sin(2.1 * z + phase[4]) + 0.012 * np.sin(5.3 * z + phase[5]), 0.024 * np.sin(1.8 * z + phase[2]) + 0.010 * np.cos(6.1 * z), z], 1)
    bend[:, :2] += (z / z[-1])[:, None] * (middle[:2] - bend[-1, :2])
    girth = 0.036 * (high / 3.0) * (1 - 0.18 * z / z[-1]) * (1 + 0.75 * np.exp(-np.clip(z, 0, None) / 0.07)) * (1 + 0.035 * np.sin(17 * z + phase[0]))
    put(*limb(bend, girth, 14), 0)
    fork = bend[-3]
    # Limbs from the fork to the inside of the crown, each parting once
    n = int(r.integers(5, 8))
    for k in range(n):
        w, lift = k * 2.399963 + r.uniform(-0.3, 0.3), r.uniform(0.15, 0.95)
        u = np.array([[np.cos(w) * np.cos(lift), np.sin(w) * np.cos(lift), np.sin(lift)]])
        end = middle + (u * half * skin(u)[:, None] * 0.86)[0]
        root = fork - (0, 0, r.uniform(0.0, 0.16))
        t = np.linspace(0, 1, 9)[:, None]
        way = root * (1 - t) + end * t + np.array([0, 0, -0.10]) * np.sin(pi * t) + r.normal(0, 0.006, (9, 3))
        put(*limb(way, 0.019 * (1 - 0.72 * t.ravel()), 7), 0)
        for _ in range(3):
            a = way[int(r.integers(3, 7))]
            q = olive.unit(r.normal(size=(1, 3)) + u * 1.3)
            b = middle + (q * half * skin(q)[:, None] * 0.9)[0]
            put(*limb(a * (1 - t) + b * t + r.normal(0, 0.005, (9, 3)), 0.008 * (1 - 0.7 * t.ravel()), 5), 0)
    # Leaves over the whole outside, thinner below, where the shade has bared the wood, and some further in
    u = olive.unit(r.normal(size=(count * 2, 3)))
    u = u[r.random(len(u)) < 0.62 + 0.38 * np.clip(u[:, 2] + 0.6, 0, 1)][:count]
    deep = np.where(r.random(len(u)) < 0.30, r.uniform(0.62, 0.90, len(u)), r.normal(0.955, 0.03, len(u)))
    seats = middle + u * half * (skin(u) * deep)[:, None]
    oval = ((0.0, 0.12), (0.30, 0.90), (0.68, 0.84), (1.0, 0.07))
    v, f, k = olive.clothe(r, seats, count, 5, (0.02, 0.02, 0.02), (0.07, 0.15), (0.038, 0.062), (0.0095, 0.0150), oval)
    put(v, f, k)
    # A few shoots since the last clipping
    v, f, k = olive.clothe(r, seats[u[: len(seats), 2] > -0.1], 90, 6, (0.02, 0.02, 0.02), (0.18, 0.34), (0.038, 0.060), (0.0085, 0.0130), oval)
    put(v, f, k)
    # The dark inside, that no light comes through
    a, b = np.meshgrid(np.linspace(0, pi, 11), np.linspace(0, 2 * pi, 20, endpoint=False), indexing="ij")
    q = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
    i = np.arange(220).reshape(11, 20)
    put(middle + q * half * (skin(q) * 0.66)[:, None], np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4), 3)
    return mesh(name, mats, parts, faces, kinds, high)


def mesh(name, mats, parts, faces, kinds, high):
    v, f, k = np.concatenate(parts), np.concatenate(faces), np.concatenate(kinds)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(4 * len(f))
    me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(f), 4, dtype=np.int32))
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", k.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.update(calc_edges=True)
    o = bpy.data.objects.new(name, me)
    o["tall"] = float(high)
    print("CLIPPED TREE", name, len(f), "faces", flush=True)
    return o


def headed(name="Headed gum", seed=1936, high=10.5, clear=6.1, wide=4.1, heads=46, shoots=230):
    """The round-headed tree opposite the market's east gate. The photograph from the south-east shows it whole, the air photograph of 1940 from above.
    A straight bare stem, and on it a close, dark, lumpy ball, wider above than below. So tall a tree in so young a town can hardly be anything but a gum, and a
    gum grows like this when it has been cut back and has sprouted again; but that is inferred."""
    r = np.random.default_rng(seed)
    middle, half = np.array([0.10, -0.06, (clear + high) / 2]), np.array([wide / 2, wide / 2 * 0.95, (high - clear) / 2])
    parts, faces, kinds, base = [], [], [], 0

    def put(v, f, k):
        nonlocal base
        parts.append(v)
        faces.append(f + base)
        kinds.append(np.broadcast_to(k, len(f)))
        base += len(v)
    z = np.linspace(-0.20, clear + 0.55, 60)
    bend = np.stack([0.045 * np.sin(0.9 * z + 0.6) + 0.10 * (z / z[-1]) ** 2, 0.040 * np.sin(0.7 * z + 2.0) - 0.06 * (z / z[-1]) ** 2, z], 1)
    girth = 0.118 * (1 - 0.24 * z / z[-1]) * (1 + 0.55 * np.exp(-np.clip(z, 0, None) / 0.16)) * (1 + 0.018 * np.sin(5.1 * z) + 0.012 * np.sin(12.7 * z + 1))
    put(*limb(bend, girth, 26), 0)
    # One tuft of shoots at the end of each cut limb. The tufts sit evenly over the head and each stands out a little differently.
    k = np.arange(heads) + 0.5
    lift, turn = np.arccos(1 - 2 * k / heads), k * 2.399963
    u = olive.unit(np.stack([np.sin(lift) * np.cos(turn), np.sin(lift) * np.sin(turn), np.cos(lift)], 1) + r.normal(0, 0.10, (heads, 3)))
    size = r.uniform(0.44, 0.68, heads)
    broad = np.where(u[:, 2] < 0, 1 + 0.42 * u[:, 2], 1.0)        # drawn in below
    middles = middle + u * half * (np.stack([broad, broad, np.ones(heads)], 1)) * (1 - size / half.mean() * r.uniform(0.72, 0.92, heads))[:, None]
    t = np.linspace(0, 1, 10)[:, None]
    for c, a in zip(middles, u):
        root = bend[-1] - (0, 0, r.uniform(0.0, 0.75))
        way = root * (1 - t) + c * t + np.array([0, 0, 0.14]) * np.sin(pi * t) + r.normal(0, 0.012, (10, 3))
        put(*limb(way, 0.046 * (1 - 0.62 * t.ravel()), 9), 0)
    oval = ((0.0, 0.10), (0.16, 0.62), (0.42, 1.0), (0.72, 0.62), (1.0, 0.05))
    for c, a, w in zip(middles, u, size):
        q = olive.unit(r.normal(size=(1400, 3)) + a * 0.75)
        seats = c + q * w * np.where(r.random(1400) < 0.25, r.uniform(0.45, 0.85, 1400), r.normal(0.97, 0.05, 1400))[:, None] * (1, 1, 0.92)
        v, f, kind = olive.clothe(r, seats, shoots, 4, (0.03, 0.03, 0.03), (0.12, 0.26), (0.075, 0.125), (0.0085, 0.0140), oval)
        put(v, f, kind)
    a, b = np.meshgrid(np.linspace(0, pi, 9), np.linspace(0, 2 * pi, 14, endpoint=False), indexing="ij")
    q = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
    i = np.arange(126).reshape(9, 14)
    ball = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
    for c, w in zip(middles, size):
        put(c + q * w * 0.66, ball, 3)
    have = lambda n, maker: bpy.data.materials.get(n) or maker()
    mats = [have("Gum bark", gum.bark), have("Gum twig", lambda: M.paint("Gum twig", "7d563c", 0.7)), have("Gum leaf", gum.leaf), have("Mastic heart", mastic.heart)]
    return mesh(name, mats, parts, faces, kinds, high)


@cache
def make(n=6):
    twig = M.paint("Privet twig", "6f7150", 0.8)
    mats = [bark(), twig, leaf(), mastic.heart()]
    shapes = ((3.1, 1.45, 1.10), (3.4, 1.60, 1.20), (2.7, 1.30, 0.92), (3.2, 1.40, 1.30), (2.9, 1.55, 1.00), (3.3, 1.50, 1.12))
    return [tree(f"Clipped tree {k}", 1934 + k, mats, *shapes[k % len(shapes)]) for k in range(n)]
