"""The low thorny cushions that carpet every grazed hill of Leros: thorny burnet, thyme and spiny spurge.

Photographs of the castle hill, taken across the harbour in three lights, show what the slopes are covered with. It is not dark bush but
a close carpet of cushions, knee high and an arm's length across, grey-brown and olive, with stones between them. Bigger, darker mastic
keeps to the gullies and the feet of walls. Pictures of 1912 and 1927 show the same, barer still, for goats and ovens took the rest.

Thorny burnet (Sarcopoterium spinosum) is a net of forked grey twigs with small leaves in it, new green in April with rust-red fruit.
Thyme is closer and greyer. Spiny spurge (Euphorbia acanthothamnos) is a perfect dome, and in April the brightest yellow-green there is.

heath(n), spurge(n) return cushions standing on z = 0. Each remembers its height in o["tall"].
"""

from functools import cache
from math import pi

import bpy
import numpy as np

import materials as M
from mastic import frame


def leafage(name, tones, twig, tip, share, rough=0.75):
    """Many shades, blade by blade. The dry ones are the colour of the twigs, and a few carry the colour of the tips."""
    t = M.Tree(name)
    g, plant, dry = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeObjectInfo"), t.add("ShaderNodeAttribute")
    dry.attribute_name = "dry"
    part = g.outputs["Random Per Island"]
    tone = t.mix(t.mix(M.srgb(tones[0]), M.srgb(tones[1]), part), t.mix(M.srgb(tones[1]), M.srgb(tones[2]), part), plant.outputs["Random"])
    tone = t.mix(tone, M.srgb(tip), t.ramp(part, 1 - share, 1 - share + 0.01))
    wood = t.mix(M.srgb(twig[0]), M.srgb(twig[1]), part)
    # Every cushion has its own age: some green all over, some half dead on one side.
    old = t.add("ShaderNodeMath", operation="ADD")
    t.links.new(dry.outputs["Fac"], old.inputs[0])
    t.links.new(plant.outputs["Random"], old.inputs[1])
    tone = t.mix(tone, wood, t.ramp(old.outputs[0], 0.95, 1.15))
    b = t.shader(None, rough)
    b.inputs["Specular IOR Level"].default_value = 0.30
    t.links.new(tone, b.inputs["Base Color"])
    through, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(tone, through.inputs[0])
    mix.inputs[0].default_value = 0.22
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(through.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], t.out.inputs["Surface"])
    return t.mat


def heart(name, one, two):
    t = M.Tree(name)
    n = t.noise(t.place(), 60, 4, 0.8)
    b = t.shader(None, 1.0)
    b.inputs["Specular IOR Level"].default_value = 0.0
    t.links.new(t.mix(M.srgb(one), M.srgb(two), t.ramp(n.outputs[0], 0.35, 0.65)), b.inputs["Base Color"])
    return t.mat


def cushion(name, seed, mats, wide, high, thick, blade, spread=0.55, lumps=9, rough=0.05, dry=0.35):
    """One cushion. thick: sprigs on a square metre of its outside. blade: how many to a sprig, their length and their breadth."""
    r = np.random.default_rng(seed)
    count, long, broad = blade
    half = np.array([wide / 2 * r.uniform(0.88, 1.12), wide / 2 * r.uniform(0.88, 1.12), high])
    a, up = np.arange(lumps) * 2.399963 + r.uniform(0, 6.28), r.uniform(0.05, 0.95, lumps)
    way = np.stack([np.cos(a) * np.sqrt(1 - up ** 2), np.sin(a) * np.sqrt(1 - up ** 2), up], 1)
    big, grow = r.uniform(0.30, 0.60, lumps), r.uniform(0.04, 0.20, lumps)

    def skin(u):
        """How far out the cushion reaches in a direction: a dome with soft lumps where it has grown fastest."""
        near = 1 - (u @ way.T)
        out = 1 + (grow * np.exp(-near / (big ** 2 / 2))).sum(1)
        return out * (1 - 0.10 * np.clip(0.25 - u[:, 2], 0, 1) * 4)          # drawn in where it meets the ground

    n = int(thick * 2 * pi * ((half[0] * half[1]) ** 1.6 / 3 + (half[0] * high) ** 1.6 / 3 + (half[1] * high) ** 1.6 / 3) ** (1 / 1.6))
    u = r.normal(size=(n, 3))
    u[:, 2] = np.abs(u[:, 2])
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    p = u * half * (skin(u) * (1 + r.normal(0, rough, n) - 0.12 * r.random(n) ** 3))[:, None]
    out = u / half
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    turn = frame(out * 0.85 + np.array([0, 0, 0.40]) + r.normal(0, 0.30, (n, 3)), r.uniform(0, 2 * pi, n))
    w = np.arange(count) * 2 * pi / count + r.uniform(-0.6, 0.6, (n, count))
    lean = r.uniform(0.10, 1.0, (n, count)) * spread * pi / 2
    d = np.stack([np.cos(w) * np.sin(lean), np.sin(w) * np.sin(lean), np.cos(lean)], -1)
    side = np.stack([-np.sin(w), np.cos(w), np.zeros_like(w)], -1)
    ln, br = long * r.uniform(0.6, 1.25, (n, count, 1)), broad * r.uniform(0.7, 1.3, (n, count, 1)) / 2
    q = np.stack([d * 0, d * ln * 0.55 + side * br, d * ln, d * ln * 0.55 - side * br], 2)
    v = (np.einsum("nij,nkcj->nkci", turn, q) + (p - out * long * 0.55)[:, None, None, :]).reshape(-1, 3)
    v[:, 2] = np.maximum(v[:, 2], 0.0)
    # Which blades are dry: whole sides of a cushion rather than single ones.
    side_ = r.normal(size=3)
    old = np.clip(dry + 0.45 * (u @ (side_ / np.linalg.norm(side_))) - 0.35 * u[:, 2] + r.normal(0, 0.22, n), 0, 1)
    old = np.clip(np.repeat(old, count) + r.normal(0, 0.10, n * count), 0, 1)
    rows, cols = 8, 20
    s, c = np.meshgrid(np.linspace(0, pi / 2, rows + 1), np.linspace(0, 2 * pi, cols, endpoint=False), indexing="ij")
    e = np.stack([np.sin(s) * np.cos(c), np.sin(s) * np.sin(c), np.cos(s)], -1).reshape(-1, 3)
    core = e * half * (skin(e) * (1 - min(0.30, 1.1 * long / min(half))))[:, None]
    i = len(v) + np.arange((rows + 1) * cols).reshape(rows + 1, cols)
    cf = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
    faces = np.concatenate([np.arange(len(v)).reshape(-1, 4), cf]).astype(np.int32)
    blades = n * count
    v = np.concatenate([v, core])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", (np.arange(len(faces)) >= blades).astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.arange(len(faces)) >= blades)
    me.attributes.new("dry", "FLOAT", "FACE").data.foreach_set("value", np.concatenate([old, np.zeros(len(cf))]).astype(np.float32))
    o = bpy.data.objects.new(name, me)
    o["tall"] = float(np.percentile(v[:, 2], 99.5))
    print("CUSHION", name, len(faces), "faces", round(o["tall"], 2), "m high", flush=True)
    return o


@cache
def heath(n=6):
    """Burnet and thyme, mixed as they grow: two cushions of the first to one of the second."""
    burnet = [leafage("Burnet", ("7f8752", "9a9a66", "8c8a5e"), ("a3917a", "877763"), "8f4f38", 0.05), heart("Burnet heart", "4a4132", "655a47")]
    thyme = [leafage("Thyme", ("7c8468", "95997c", "8a8868"), ("9b8b74", "7d6f5c"), "9a7f8c", 0.04), heart("Thyme heart", "453f33", "5d5545")]
    shapes = ((0.95, 0.42), (0.72, 0.36), (1.20, 0.48), (0.60, 0.33), (0.85, 0.30), (1.05, 0.52))
    out = []
    for k in range(n):
        wide, high = shapes[k % len(shapes)]
        if k % 3 == 2:
            out.append(cushion(f"Thyme {k}", 200 + k, thyme, wide * 0.8, high * 0.8, 2600, (6, 0.034, 0.0042), 0.60, 12, 0.05, 0.25))
        else:
            out.append(cushion(f"Burnet {k}", 200 + k, burnet, wide, high, 1500, (7, 0.052, 0.0052), 0.72, 9, 0.07, 0.40))
    return out


@cache
def spurge(n=4):
    mats = [leafage("Spiny spurge", ("868f4a", "a3a558", "939850"), ("a08f74", "8a7a62"), "b5b05a", 0.14), heart("Spurge heart", "4b4a2c", "666342")]
    shapes = ((0.80, 0.40), (1.05, 0.50), (0.62, 0.34), (0.90, 0.38))
    return [cushion(f"Spurge {k}", 300 + k, mats, *shapes[k % 4], 2400, (6, 0.036, 0.0065), 0.62, 14, 0.035, 0.12) for k in range(n)]
