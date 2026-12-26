"""Olive trees (Olea europaea).

The scanned tree that stood for them has a good old trunk, twisted and split, and the leaves of another tree. So the wood is kept and it is
clothed again, leaf by leaf: slender shoots the length of a forearm, that rise and then bow, with narrow stiff leaves in opposite pairs, each pair
square to the last. An olive leaf is dull green above and silver beneath, which is why the whole tree pales when the wind turns it.

make(n) returns trees about 3.4 m high, standing on z = 0.
"""

from functools import cache
from math import pi

import bpy
import numpy as np

import materials as M

SCAN = "island_tree_02"


def leaf():
    """Two sides, two colours. Each leaf has its own shade, and the odd one is yellow and about to fall."""
    t = M.Tree("Olive leaf")
    g, plant = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeObjectInfo")
    part, under = g.outputs["Random Per Island"], g.outputs["Backfacing"]
    top = t.mix(M.srgb("545e3f"), M.srgb("7a8158"), part)
    top = t.mix(top, t.mix(M.srgb("5b6348"), M.srgb("76794f"), plant.outputs["Random"]), 0.35)
    top = t.mix(top, M.srgb("b09a48"), t.ramp(part, 0.984, 0.988))
    tone = t.mix(top, t.mix(M.srgb("9a9f86"), M.srgb("b7baa2"), part), under)
    b = t.shader(None, 0.45)
    t.links.new(tone, b.inputs["Base Color"])
    t.links.new(t.mix((0.40,) * 3 + (1,), (0.78,) * 3 + (1,), under), b.inputs["Roughness"])
    through, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(t.mix(top, M.srgb("a0a552"), 0.45), through.inputs[0])
    mix.inputs[0].default_value = 0.16                                 # thick as leather, so little light comes through
    end = next(n for n in t.mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(through.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], end.inputs["Surface"])
    return t.mat


def grey(m, much=0.42, light=1.25):
    """The bark of the scan is brown. That of an old olive is grey."""
    n, l = m.node_tree.nodes, m.node_tree.links
    for b in [x for x in n if x.type == "BSDF_PRINCIPLED"]:
        into = b.inputs["Base Color"]
        if into.is_linked and not into.links[0].from_node.name.startswith("Olive grey"):
            h = n.new("ShaderNodeHueSaturation")
            h.name = "Olive grey"
            h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = much, light
            l.new(into.links[0].from_socket, h.inputs["Color"])
            l.new(h.outputs[0], into)
    return m


def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


@cache
def wood():
    """The scan taken apart: its wood, and where its leaves were."""
    from town import ASSETS
    with bpy.data.libraries.load(str(ASSETS / SCAN / f"{SCAN}.blend")) as (src, dst):
        dst.objects = [q for q in src.objects if q == f"{SCAN}_LOD1"]
    o = dst.objects[0]
    me = o.data
    v, start, count = np.empty(len(me.vertices) * 3), np.empty(len(me.polygons), int), np.empty(len(me.polygons), int)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) * np.array(o.scale)
    me.polygons.foreach_get("loop_start", start)
    me.polygons.foreach_get("loop_total", count)
    slot, corner, uv = np.empty(len(me.polygons), int), np.empty(len(me.loops), int), np.empty(len(me.loops) * 2)
    me.polygons.foreach_get("material_index", slot)
    me.loops.foreach_get("vertex_index", corner)
    me.uv_layers.active.data.foreach_get("uv", uv)
    names = [m.name.split(".")[0] for m in me.materials]
    green = slot == names.index(f"{SCAN}_leaves")
    middle = v[corner[start[green]]]
    rows = [(corner[a:a + n], uv.reshape(-1, 2)[a:a + n], s) for a, n, s in zip(start[~green], count[~green], slot[~green])]
    keep = np.unique(np.concatenate([r[0] for r in rows]))
    new = np.full(len(v), -1)
    new[keep] = np.arange(len(keep))
    faces = [new[r[0]] for r in rows]
    maps = [r[1] for r in rows]
    bark, twig = [grey(me.materials[names.index(k)]) for k in (SCAN, f"{SCAN}_branches")]
    which = np.array([0 if names[r[2]] == SCAN else 1 for r in rows])
    return v[keep], faces, maps, which, middle, (bark, twig)


def clothe(rng, seats, count, pairs, spread=(0.13, 0.13, 0.10), shoots=(0.15, 0.31), blade=(0.042, 0.072), half=(0.0050, 0.0078), outline=((0.0, 0.16), (0.42, 1.0), (1.0, 0.05))):
    """Shoots at some of the places where the scan had leaves, and round them. Returns points and four-cornered faces, and for each face whether it is leaf.
    blade and half are the length of a leaf and half its width in metres; outline is its shape, as shares of both from the stalk to the tip."""
    heart = np.array([*seats[:, :2].mean(0), np.quantile(seats[:, 2], 0.35)])
    p = seats[rng.integers(len(seats), size=count)] + rng.normal(0, spread, (count, 3))
    out = unit(p - heart)
    a = unit(out * (1, 1, 0.55) + (0, 0, 0.55) + rng.normal(0, 0.36, (count, 3)))
    long = rng.uniform(*shoots, count)
    bow = rng.uniform(0.15, 0.75, count) * long
    side = unit(np.cross(a, rng.normal(0, 1, (count, 3))))
    other = np.cross(a, side)
    line = lambda u: p + a * (long * u)[:, None] - np.array([0, 0, 1.0]) * (bow * u * u)[:, None]
    way = lambda u: unit(a * long[:, None] - np.array([0, 0, 2.0]) * (bow * u)[:, None])
    v, f, kind, base = [], [], [], 0
    # The shoot itself, three-sided
    ring, steps = 3, 4
    for k in range(steps + 1):
        u = np.full(count, k / steps)
        r = 0.0021 * (1 - 0.75 * k / steps)
        for j in range(ring):
            w = 2 * pi * j / ring
            v.append(line(u) + r * (side * np.cos(w) + other * np.sin(w)))
    idx = lambda k, j: base + (k * ring + j % ring) * count + np.arange(count)
    for k in range(steps):
        for j in range(ring):
            f.append(np.stack([idx(k, j), idx(k, j + 1), idx(k + 1, j + 1), idx(k + 1, j)], 1))
            kind.append(np.full(count, 1))
    base += (steps + 1) * ring * count
    phase = rng.uniform(0, 2 * pi, count)
    for k in range(pairs):
        u = np.full(count, (k + 0.9) / (pairs + 0.1)) + rng.normal(0, 0.012, count)
        for s in (0, 1):
            d, w = way(u), phase + pi / 2 * k + pi * s + rng.normal(0, 0.30, count)
            r = unit(side * np.cos(w)[:, None] + other * np.sin(w)[:, None])
            r = unit(r - d * (r * d).sum(1)[:, None])
            open_ = np.radians(rng.normal(52 - 14 * k / pairs, 9, count))[:, None]
            l, n = d * np.cos(open_) + r * np.sin(open_), d * np.sin(open_) - r * np.cos(open_)       # along the leaf, and out of its upper side
            c = np.cross(n, l)
            reach, broad = rng.uniform(*blade, count) * (1 - 0.25 * k / pairs), rng.uniform(*half, count)
            curl = rng.normal(-0.10, 0.12, count) * reach
            q = line(u)
            for t, wide in outline:
                m = q + l * (reach * t)[:, None] + n * (curl * t * t)[:, None]
                h, z = (broad * wide)[:, None], n * (broad * wide * -0.35)[:, None]
                v += [m - c * h + z, m, m + c * h + z]
            at = lambda i, j: base + (3 * i + j) * count + np.arange(count)
            for i in range(len(outline) - 1):
                for j in range(2):
                    f.append(np.stack([at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)], 1))
                    kind.append(np.full(count, 2))
            base += 3 * len(outline) * count
    return np.concatenate(v), np.concatenate(f), np.concatenate(kind)


@cache
def make(n=3, count=5400, pairs=8, seed=12):
    """Trees of one scanned trunk: every other one its mirror image, each with a stretch, a turn of the crown and shoots of its own."""
    bv, bf, bm, bw, seats, (bark, twig) = wood()
    green, out = leaf(), []
    for k in range(n):
        rng = np.random.default_rng(seed + k)
        flip, tall, wide = (-1 if k % 2 else 1), (1.0, 1.10, 0.92, 1.05)[k % 4], (1.0, 0.94, 1.12, 1.04)[k % 4]
        lean = rng.normal(0, 0.05, 2)

        def shape(q):
            q = q * (flip * wide, wide, tall)
            w = 0.55 * k * np.clip(q[:, 2] / 3.4, 0, 1.2) * 0.5             # the crown is wrung a little further round in each
            x, y = q[:, 0] * np.cos(w) - q[:, 1] * np.sin(w), q[:, 0] * np.sin(w) + q[:, 1] * np.cos(w)
            return np.stack([x + lean[0] * q[:, 2], y + lean[1] * q[:, 2], q[:, 2]], 1)
        lv, lf, lk = clothe(rng, shape(seats), count, pairs)
        v = np.concatenate([shape(bv), lv])
        old = [q[::flip] for q in bf]
        sizes = np.array([len(q) for q in old] + [4] * len(lf))
        corner = np.concatenate([np.concatenate(old), (lf + len(bv)).reshape(-1)])
        me = bpy.data.meshes.new(f"Olive {k}")
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.reshape(-1).astype(np.float32))
        me.loops.add(len(corner))
        me.loops.foreach_set("vertex_index", corner.astype(np.int32))
        me.polygons.add(len(sizes))
        me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32))
        for m in (bark, twig, green):
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.concatenate([bw, lk]).astype(np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(sizes), bool))
        uv = np.zeros((len(corner), 2), np.float32)
        old = np.concatenate([q[::flip] for q in bm])
        uv[:len(old)] = old
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.reshape(-1))
        me.update(calc_edges=True)
        me.validate()
        o = bpy.data.objects.new(f"Olive {k}", me)
        o["tall"] = float(np.quantile(lv[:, 2], 0.998))
        out.append(o)
    return out
