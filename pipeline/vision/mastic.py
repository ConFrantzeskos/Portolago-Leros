"""Mastic bushes (Pistacia lentiscus), the dark cushions that cover the hills of Leros.

Wind, salt and goats clip them into low domes that sit on the ground like clouds, thick enough to hide their own wood. So each
bush is a heap of rounded heads. Leafy shoots stand over the whole outside, and behind them is a dark heart that no light passes.
A leaf is a hand's breadth less: eight to twelve leathery leaflets in pairs. Young shoots are copper red in spring.

make(n) returns bushes about 1.2 m high, standing on z = 0.
"""

from functools import cache
from math import cos, pi, sin

import bpy
import numpy as np

import materials as M


def leaf():
    """Leathery and dark, with a dull shine, lighter where the sun comes through. Each leaflet has its own shade."""
    t = M.Tree("Mastic leaf")
    g, plant = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeObjectInfo")
    part = g.outputs["Random Per Island"]
    tone = t.mix(M.srgb("434a33"), M.srgb("6b704c"), part)
    tone = t.mix(tone, t.mix(M.srgb("5c5a40"), M.srgb("434d3c"), plant.outputs["Random"]), 0.35)
    young = t.add("ShaderNodeAttribute")
    young.attribute_name = "young"
    tone = t.mix(tone, t.mix(M.srgb("8a9a45"), M.srgb("8d5534"), part), young.outputs["Fac"])
    tone = t.mix(tone, M.srgb("8a7a4e"), t.ramp(part, 0.975, 0.985))
    b = t.shader(None, 0.38)
    b.inputs["Specular IOR Level"].default_value = 0.55
    t.links.new(tone, b.inputs["Base Color"])
    through, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(t.mix(tone, M.srgb("828c4a"), 0.45), through.inputs[0])
    mix.inputs[0].default_value = 0.24
    end = next(n for n in t.mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(through.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], end.inputs["Surface"])
    return t.mat


def heart():
    t = M.Tree("Mastic heart")
    n = t.noise(t.place(), 24, 4, 0.7)
    b = t.shader(None, 1.0)
    b.inputs["Specular IOR Level"].default_value = 0.0
    t.links.new(t.mix(M.srgb("1c1f15"), M.srgb("343325"), t.ramp(n.outputs[0], 0.35, 0.7)), b.inputs["Base Color"])
    return t.mat


def shoot(r):
    """A twig about 12 cm long with its leaves spread round it, growing along +z. Faces of four corners, and which of them are young."""
    v, young = [], []
    count = r.integers(6, 9)
    for k in range(count):
        h = 0.015 + 0.105 * k / (count - 1)
        w, lift = k * 2.4 + r.uniform(-0.4, 0.4), 0.25 + 0.95 * (k / (count - 1)) ** 1.4 + r.uniform(-0.15, 0.15)
        d = np.array([cos(w) * cos(lift), sin(w) * cos(lift), sin(lift)])
        side = np.array([-sin(w), cos(w), 0.0])
        up = np.cross(d, side)
        long, pairs = r.uniform(0.055, 0.085) * (1.0 - 0.25 * k / count), int(r.integers(4, 6))
        for j in range(pairs):
            root = np.array([0, 0, h]) + d * long * (0.22 + 0.78 * j / (pairs - 1)) - up * 0.10 * long * (j / pairs) ** 2
            for s in (-1, 1):
                a = d * 0.42 + side * s * 0.90 + up * (0.22 + r.normal(0, 0.10))
                a /= np.linalg.norm(a)
                n = r.uniform(0.022, 0.032) * (1 - 0.15 * j / pairs)
                b = np.cross(up, a)
                b /= np.linalg.norm(b)
                m = root + a * n * 0.52 - up * 0.0012
                v.append([root, m + b * n * 0.21, root + a * n, m - b * n * 0.21])
                young.append(k >= count - 2)
    return np.array(v), np.array(young)


def heads(r, wide, high):
    """The rounded heads that make up one bush: middles and half-sizes."""
    out = [(np.array([0, 0, high * 0.42]), np.array([wide * 0.26, wide * 0.24, high * 0.44]))]
    lean = r.uniform(0.75, 1.15, 2)                      # no bush is round
    for k in range(int(r.integers(11, 17))):
        a, d = k * 2.399963 + r.uniform(-0.4, 0.4), r.uniform(0.35, 1.0) ** 0.6
        size = wide * r.uniform(0.10, 0.22) * (1.15 - 0.30 * d)
        top = high * (1.0 - 0.62 * d ** 2.2) * r.uniform(0.68, 1.10)
        tall = min(size * r.uniform(0.85, 1.1), top * 0.75)
        out.append((np.array([cos(a) * d * wide * 0.38 * lean[0], sin(a) * d * wide * 0.36 * lean[1], top - tall]), np.array([size * r.uniform(0.9, 1.1), size * r.uniform(0.9, 1.1), tall])))
    # Skirts that touch the earth all round
    for k in range(11):
        a = 2 * pi * k / 11 + r.uniform(-0.2, 0.2)
        size, far = wide * r.uniform(0.09, 0.17), r.uniform(0.82, 1.10)
        out.append((np.array([cos(a) * wide * 0.37 * lean[0] * far, sin(a) * wide * 0.36 * lean[1] * far, size * 0.35]), np.array([size, size, size * r.uniform(0.75, 1.0)])))
    return out


def frame(axis, spin):
    """Matrices that turn +z onto each axis, after a spin about it."""
    z = axis / np.linalg.norm(axis, axis=1, keepdims=True)
    help_ = np.where(np.abs(z[:, 2:3]) < 0.9, [[0.0, 0.0, 1.0]], [[1.0, 0.0, 0.0]])
    x = np.cross(help_, z)
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    y = np.cross(z, x)
    c, s = np.cos(spin)[:, None], np.sin(spin)[:, None]
    return np.stack([x * c + y * s, y * c - x * s, z], 2)


def bush(name, seed, mats, wide=2.5, high=1.2, thick=330):
    """One bush. thick is how many shoots stand on a square metre of its outside."""
    r = np.random.default_rng(seed)
    group = heads(r, wide, high)
    twigs = [shoot(r) for _ in range(6)]
    quads, young = [], []
    for k, (c, h) in enumerate(group):
        area = 4 * pi * ((h[0] * h[1]) ** 1.6 / 3 + (h[0] * h[2]) ** 1.6 / 3 + (h[1] * h[2]) ** 1.6 / 3) ** (1 / 1.6)
        n = int(area * thick)
        u = r.normal(size=(n, 3))
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        # A few shoots stick out, and the skin of a head is uneven.
        swell = 1 + 0.07 * np.sin(7 * u[:, 0] + k) * np.cos(6 * u[:, 1] + 2 * k) + r.normal(0, 0.05, n) - 0.10 * r.random(n) ** 3 + 0.22 * (r.random(n) > 0.985)
        p = c + u * h * swell[:, None]
        ok = p[:, 2] > 0.0
        for j, (c2, h2) in enumerate(group):
            if j != k:
                ok &= (((p - c2) / (h2 * 0.93)) ** 2).sum(1) > 1
        p, out = p[ok], (u / h)[ok]
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        axis = out * 0.9 + np.array([0, 0, 0.45]) + r.normal(0, 0.28, (len(p), 3))
        turn, size, who = frame(axis, r.uniform(0, 2 * pi, len(p))), r.uniform(0.75, 1.25, len(p)), r.integers(0, 6, len(p))
        fresh = r.random(len(p)) < 0.16 * np.clip(out[:, 2] + 0.35, 0, 1)
        for w, (leaves, tip) in enumerate(twigs):
            m = who == w
            if m.any():
                q = np.einsum("nij,abj->nabi", turn[m], leaves) * size[m][:, None, None, None] + (p[m] - 0.05 * out[m])[:, None, None, :]
                quads.append(q.reshape(-1, 3))
                young.append((fresh[m][:, None] & tip[None]).ravel())
    v = np.concatenate(quads)
    n = len(v) // 4
    loops = np.arange(4 * n, dtype=np.int32)
    # The dark heart: the same heads, a hand smaller
    cv, cf = [], []
    rows, cols = 7, 14
    for c, h in group:
        first = len(v) + sum(map(len, cv))
        a, b = np.meshgrid(np.linspace(0, pi, rows + 1), np.linspace(0, 2 * pi, cols, endpoint=False), indexing="ij")
        cv.append((c + np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1) * np.maximum(h - 0.075, h * 0.55)).reshape(-1, 3))
        i = np.arange((rows + 1) * cols).reshape(rows + 1, cols)
        cf.append(first + np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4))
    v, cf = np.concatenate([v, *cv]), np.concatenate(cf)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    loops = np.concatenate([loops, cf.ravel().astype(np.int32)])
    me.loops.add(len(loops))
    me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(len(loops) // 4)
    me.polygons.foreach_set("loop_start", np.arange(0, len(loops), 4, dtype=np.int32))
    me.update(calc_edges=True)
    for q in mats:
        me.materials.append(q)
    me.polygons.foreach_set("material_index", np.concatenate([np.zeros(n, np.int32), np.ones(len(cf), np.int32)]))
    me.attributes.new("young", "FLOAT", "FACE").data.foreach_set("value", np.concatenate([np.concatenate(young), np.zeros(len(cf))]).astype(np.float32))
    me.polygons.foreach_set("use_smooth", np.concatenate([np.zeros(n, bool), np.ones(len(cf), bool)]))
    o = bpy.data.objects.new(name, me)
    o["tall"] = float(v[:, 2].max())
    print("MASTIC", name, len(loops) // 4, "faces", round(o["tall"], 2), "m high", flush=True)
    return o


@cache
def make(n=5):
    mats = [leaf(), heart()]
    shapes = ((2.5, 1.2), (3.1, 1.15), (2.0, 1.25), (3.6, 1.3), (2.3, 0.95), (1.8, 1.2))
    return [bush(f"Mastic {k}", 70 + k, mats, *shapes[k % len(shapes)]) for k in range(n)]
