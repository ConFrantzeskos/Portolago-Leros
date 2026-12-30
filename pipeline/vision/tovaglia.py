"""Tablecloths that hang as cloth does: flat on the table, straight at the sides, and falling into cones at the corners.

    python tovaglia.py        lets the cloth fall over two tables and writes tovaglia.npz (some minutes). Run it again only to change the fall.

`lay` puts a copy on a table of any size: the top is stretched to fit, and what hangs keeps its own shape. In tovaglia.npz: x along the table from its middle, y across it,
z from the top of the table, in tenths of a millimetre, over a net of points STEP apart. Colours and stripes are inferred.
"""
from math import cos, pi, sin
from pathlib import Path

import numpy as np

FILE = Path(__file__).with_name("tovaglia.npz")
STEP, FALL, TOP = 0.0125, 0.25, 0.0030                    # the net, how far the cloth hangs, and how high its upper face lies over the wood
SIZES = {"small": (1.25, 0.80), "long": (1.65, 0.95)}


# The cloth, once ----------------------------------------------------------------------------------------------------------------------------------

def _table(w, d, r=0.004):
    import bpy
    ring = [(sx * (w / 2 - r) + r * cos(t), sy * (d / 2 - r) + r * sin(t)) for sx, sy, a in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in np.linspace(a * pi / 2, (a + 1) * pi / 2, 5)]
    levels = [(-0.5, 0.0), (-r, 0.0)] + [(-r + r * sin(q), r - r * cos(q)) for q in np.linspace(0, pi / 2, 5)[1:]]
    v = []
    for z, inset in levels:
        v += [(x - np.sign(x) * inset, y - np.sign(y) * inset, z) for x, y in ring]
    n = len(ring)
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(levels) - 1) for i in range(n)] + [tuple(range((len(levels) - 1) * n, len(levels) * n))]
    me = bpy.data.meshes.new("Table")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("Table", me)
    bpy.context.scene.collection.objects.link(o)
    c = o.modifiers.new("Hard", "COLLISION")
    c.settings.thickness_outer, c.settings.cloth_friction = 0.003, 25
    return o


def fall(w, d, seed, frames=120):
    import bpy
    import bedding
    rnd = np.random.default_rng(seed)
    nu, nv = round((w + 2 * FALL) / STEP) + 1, round((d + 2 * FALL) / STEP) + 1
    U, V = np.meshgrid(np.linspace(-w / 2 - FALL, w / 2 + FALL, nu), np.linspace(-d / 2 - FALL, d / 2 + FALL, nv), indexing="ij")
    Z = 0.008 + 0.0015 * sum(np.sin(U * a + V * b + p) for a, b, p in rnd.uniform((-9, -9, 0), (9, 9, 6.28), (4, 3)))
    me = bpy.data.meshes.new("Cloth")
    me.from_pydata(np.stack([U, V, np.maximum(Z, 0.005)], -1).reshape(-1, 3).tolist(), [], bedding._quads(nu, nv).tolist())
    o = bpy.data.objects.new("Cloth", me)
    bpy.context.scene.collection.objects.link(o)
    return bedding._cloth(o, frames, 0.22, 14, 4, 0.35, apart=0.003, own=0.003).reshape(nu, nv, 3)


def main():
    import time
    import bpy
    book = {}
    for name, (w, d) in SIZES.items():
        began = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 25
        _table(w, d)
        p = fall(w, d, 3 + len(book))
        book[name] = np.round(p * 1e4).astype(np.int16)
        print("TABLECLOTH", name, round(time.time() - began), "s", p.shape, p.min((0, 1)).round(3), p.max((0, 1)).round(3), flush=True)
    np.savez_compressed(FILE, **book)
    print("WRITTEN", round(FILE.stat().st_size / 1024), "KB", flush=True)


# On a table ---------------------------------------------------------------------------------------------------------------------------------------

def woven(name, hexa, stripe=None, pitch=0.18, wide=0.075, hem=0.016, pressed=0.0007):
    """Cotton for the table, seen from near: threads, a stitched hem, the creases of the press in the linen cupboard, and stripes dyed in the yarn. A hem wider than
    30 mm is joined by a row of drawn threads."""
    import bpy
    import materials as M
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    t = M.Tree(name)
    uv, xy = t.add("ShaderNodeUVMap", uv_map="UVMap"), t.add("ShaderNodeSeparateXYZ")          # metres from the middle of the cloth
    t.link(uv, xy.inputs[0])
    edge = t.add("ShaderNodeAttribute", attribute_name="edge").outputs["Fac"]                    # metres from the hem

    def do(kind, *given):
        n = t.add("ShaderNodeMath", operation=kind)
        for v, q in zip(given, n.inputs):
            if hasattr(v, "is_output"):
                t.links.new(v, q)
            else:
                q.default_value = v
        return n.outputs[0]
    x, y = xy.outputs[0], xy.outputs[1]
    slub = do("MULTIPLY", t.noise(uv, 120.0, 2, 0.5).outputs[0], 0.0004)
    threads = do("MULTIPLY", *(do("SINE", do("MULTIPLY", do("ADD", c, slub), 2 * pi / 0.0016)) for c in (x, y)))
    yarn = t.add("ShaderNodeMapping", vector_type="TEXTURE")
    yarn.inputs["Scale"].default_value = (0.05, 0.0009, 1)
    t.link(uv, yarn.inputs[0])
    streak = t.noise(yarn, 1.0, 2, 0.6)                                                          # no two threads took the bleach alike
    c = M.srgb(hexa)
    colour = t.mix(M.shade(c, 0.93), M.shade(c, 1.03), streak.outputs[0])
    if stripe:
        at = do("PINGPONG", do("ADD", y, slub), pitch / 2)
        band = do("MAXIMUM", t.ramp(at, wide / 2 + 0.0006, wide / 2 - 0.0006), do("COMPARE", at, wide / 2 + 0.010, 0.0022))
        s = M.srgb(stripe)
        colour = t.mix(colour, t.mix(M.shade(s, 0.86), M.shade(s, 1.12), streak.outputs[0]), band)
    colour = t.mix(t.mix(colour, (0.86, 0.85, 0.84, 1), 1.0, "MULTIPLY"), colour, do("ADD", do("MULTIPLY", threads, 0.5), 0.5))
    if hem > 0.030:                                                                              # threads drawn out and the rest tied in bundles: a row of small ladders
        rungs = t.ramp(do("PINGPONG", do("ADD", x, y), 0.0016), 0.0007, 0.0010)
        gone = do("MULTIPLY", do("COMPARE", edge, hem, 0.0024), rungs)
        colour = t.mix(colour, t.mix(colour, (0.42, 0.40, 0.37, 1), 1.0, "MULTIPLY"), gone)
    press = None
    for a, gap in ((x, 0.40), (y, 0.34)):
        q = do("PINGPONG", do("ADD", a, 0.013), gap / 2)
        ridge = do("POWER", 2.718, do("MULTIPLY", do("POWER", do("DIVIDE", q, 0.0045), 2.0), -1.0))
        press = ridge if press is None else do("MAXIMUM", press, ridge)
    crumple = t.noise(uv, 9.0, 4, 0.55)
    high = do("ADD", do("ADD", do("MULTIPLY", threads, 0.00010), do("MULTIPLY", do("COMPARE", edge, hem, 0.0005), -0.0003)), do("ADD", do("MULTIPLY", press, pressed), do("MULTIPLY", crumple.outputs[0], 0.0022)))
    b = t.add("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 0.6, 1.0
    t.links.new(high, b.inputs["Height"])
    s, thin, both = t.shader(None, 0.9), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    s.inputs["Sheen Weight"].default_value = 0.12
    t.links.new(colour, s.inputs["Base Color"])
    t.links.new(b.outputs[0], s.inputs["Normal"])
    t.links.new(colour, thin.inputs[0])
    both.inputs[0].default_value = 0.10
    t.link(s, both.inputs[1])
    t.link(thin, both.inputs[2])
    t.link(both, t.out.inputs[0])
    return t.mat


def _mesh(w, d, look):
    import bpy
    import bedding
    name = f"Tablecloth {w:.2f} x {d:.2f}, {look.name}"
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    size = min(SIZES, key=lambda k: abs(SIZES[k][0] - w) + abs(SIZES[k][1] - d))
    p, was = np.load(FILE)[size].astype(float) / 1e4, SIZES[size]
    nu, nv = p.shape[:2]
    for _ in range(2):                                                                # folds finer than the net end in teeth: ease them
        p[1:-1, 1:-1] += 0.20 * (p[2:, 1:-1] + p[:-2, 1:-1] + p[1:-1, 2:] + p[1:-1, :-2] - 4 * p[1:-1, 1:-1])
    flat = np.stack(np.meshgrid(np.linspace(-was[0] / 2 - FALL, was[0] / 2 + FALL, nu), np.linspace(-was[1] / 2 - FALL, was[1] / 2 + FALL, nv), indexing="ij"), -1)
    on = np.minimum(np.clip((was[0] / 2 - np.abs(p[..., 0])) / 0.03, 0, 1), np.clip((was[1] / 2 - np.abs(p[..., 1])) / 0.03, 0, 1))
    level = np.median(p[..., 2][on >= 1])
    p[..., 2] += TOP - level
    p[..., 2] = np.where(on > 0, p[..., 2] * (1 - on) + on * (TOP + np.clip(0.5 * (p[..., 2] - TOP), -0.0009, 0.0005)), p[..., 2])
    for a, (new, old) in enumerate(zip((w, d), was)):                                 # the top is stretched, the hanging part only moves out
        for q in (p[..., a], flat[..., a]):
            half = old / 2
            q[...] = np.where(np.abs(q) < half, q * new / old, np.sign(q) * (np.abs(q) - half + new / 2))
    me = bpy.data.meshes.new(name)
    faces = bedding._quads(nu, nv)
    me.from_pydata(p.reshape(-1, 3).tolist(), [], faces.tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", flat.reshape(-1, 2)[faces.ravel()].astype(np.float32).ravel())
    edge = np.minimum(w / 2 + FALL - np.abs(flat[..., 0]), d / 2 + FALL - np.abs(flat[..., 1]))
    me.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", edge.astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.materials.append(look)
    return me


def board(w, d):
    """The top of a table that carries a cloth of ours. It never shows."""
    from shapely.geometry import box
    return box(-w / 2 + 0.007, -d / 2 + 0.007, w / 2 - 0.007, d / 2 - 0.007).buffer(-0.02).buffer(0.02)


def lay(group, x, y, z, w, d, turn, look):
    """A cloth over a table of w by d metres whose top is at z, its middle at (x, y). turn in degrees."""
    import bpy
    from mathutils import Matrix
    o = bpy.data.objects.new("Tablecloth", _mesh(w, d, look))
    o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(np.radians(turn), 4, "Z")
    m = o.modifiers.new("Soft", "SUBSURF")
    m.levels, m.render_levels = 1, 1
    group.objects.link(o)
    return o


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
