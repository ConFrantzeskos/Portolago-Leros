"""Field walls laid dry: every stone its own shape, two faces and a cope, no mortar.

    build("Parapet", group, material, line, base=0.45, courses=3, thick=0.6, seed=4)

line is a list of (x, y) points along the inner face, the wall standing to its right. base is a height or a function of (x, y).
"""

import bpy
import numpy as np


def ball(level=3):
    """An evenly divided ball: points and triangles."""
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=level, radius=1.0)
    v, f = np.array([p.co[:] for p in b.verts]), np.array([[q.index for q in g.verts] for g in b.faces])
    b.free()
    return v, f


def quarry(count=36, seed=1, level=4):
    """Stones about one unit in each direction: a squared lump, split along a few flat breaks, then weathered."""
    r = np.random.default_rng(seed)
    v0, f = ball(level)
    out = []
    for _ in range(count):
        p = np.sign(v0) * np.abs(v0) ** r.uniform(0.34, 0.50)
        p /= np.abs(p).max(0)
        for _ in range(r.integers(13, 20)):
            n = r.normal(size=3)
            n /= np.linalg.norm(n)
            over = p @ n - r.uniform(0.66, 1.12)
            p = p - np.maximum(over, 0)[:, None] * n
        for _ in range(2):
            k, a = r.normal(size=(5, 3)) * 3.2, r.uniform(0, 6.28, 5)
            p = p * (1 + 0.012 * np.sin(p @ k.T + a).sum(1))[:, None]
        k, a = r.normal(size=(9, 3)) * 13, r.uniform(0, 6.28, 9)
        p = p * (1 + 0.007 * np.sin(p @ k.T + a).sum(1))[:, None]
        lo, hi = p.min(0), p.max(0)
        out.append((p - (lo + hi) / 2) / (hi - lo))
    return out, f


def build(name, group, mat, line, base=0.0, courses=3, thick=0.6, high=0.17, seed=1, cope=True, level=4, long=(0.20, 0.46), tilt=1.0):
    r = np.random.default_rng(seed)
    shapes, f = quarry(36, seed, level)
    line = np.array(line, float)
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    ground = base if callable(base) else (lambda x, y: base)
    V, F, n = [], [], 0

    def place(s, out, z, w, d, h, twist, tip):
        nonlocal n
        x, y = np.interp(s, run, line[:, 0]), np.interp(s, run, line[:, 1])
        q = np.array([np.interp(min(s + 0.05, run[-1]), run, line[:, k]) - np.interp(max(s - 0.05, 0), run, line[:, k]) for k in (0, 1)])
        q /= np.linalg.norm(q)
        side = np.array([q[1], -q[0]])
        p = shapes[r.integers(len(shapes))] * r.choice([-1, 1], 3) * (w, d, h)
        a, b, c = np.radians([twist, *tip])
        m = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]) @ np.array([[np.cos(c), 0, np.sin(c)], [0, 1, 0], [-np.sin(c), 0, np.cos(c)]])
        p = p @ m.T
        o = np.array([x, y]) + side * out
        V.append(np.stack([o[0] + p[:, 0] * q[0] + p[:, 1] * side[0], o[1] + p[:, 0] * q[1] + p[:, 1] * side[1], ground(*o) + z + p[:, 2]], 1))
        F.append(f + n)
        n += len(p)
    for c in range(courses + (1 if cope else 0)):
        top = c == courses
        for face in ((0,) if top else (0, 1)):
            s = r.uniform(-0.1, 0.1)
            while s < run[-1]:
                w = r.uniform(*long) * (1.1 if top else 1.0)
                h = high * r.uniform(0.86, 1.22) * (1.15 if top else 1.0)
                d = thick * (r.uniform(0.62, 1.0) if top else r.uniform(0.50, 0.64))
                out = thick / 2 + r.normal(0, 0.03) if top else (d / 2 if face == 0 else thick - d / 2) + r.normal(0, 0.012)
                if not (top and r.random() < 0.10):
                    place(s + w / 2, out, high * (c + 0.5) + r.normal(0, 0.008), w * 1.05, d, h * 1.06, r.normal(0, 9 if top else 4), (tilt * r.normal(0, 7 if top else 3), tilt * r.normal(0, 9 if top else 4)))
                if r.random() < 0.45 and not top:        # a pinning stone in the gap
                    place(s, (0.05 if face == 0 else thick - 0.05), high * (c + r.uniform(0.2, 0.95)), r.uniform(0.05, 0.10), 0.10, r.uniform(0.04, 0.07), r.uniform(0, 90), (r.normal(0, 12), r.normal(0, 12)))
                s += w * r.uniform(0.98, 1.06)
    V, F = np.concatenate(V), np.concatenate(F)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(3 * len(F))
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 3)
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    if group is not None:
        group.objects.link(o)
    return o


def fieldstone(name="Field stone", light="b4ab99", dark="8b8271"):
    """Grey limestone picked off the hill: each stone its own tone, lichen in rosettes, earth in the pits."""
    import materials as M
    t = M.Tree(name)
    at = t.place()
    g = t.add("ShaderNodeNewGeometry")
    n, f, spot = t.noise(at, 5, 8, 0.65), t.noise(at, 60, 7, 0.72), t.noise(at, 17, 5, 0.6)
    tone = t.mix(M.srgb(light), M.srgb(dark), t.ramp(g.outputs["Random Per Island"], -0.1, 1.25))
    tone = t.mix(tone, M.srgb("a08a69"), t.mix((0, 0, 0, 1), (0.55, 0.55, 0.55, 1), t.ramp(n.outputs[0], 0.50, 0.72)))
    tone = t.mix(tone, M.srgb("5f5a4e"), t.mix((0, 0, 0, 1), (0.75, 0.75, 0.75, 1), t.ramp(spot.outputs[0], 0.58, 0.64)))
    tone = t.mix(tone, M.srgb("cfc9b8"), t.mix((0, 0, 0, 1), (0.6, 0.6, 0.6, 1), t.ramp(spot.outputs[0], 0.40, 0.34)))
    s = t.shader(None, 0.92)
    t.links.new(t.mix(tone, t.mix((0.78, 0.78, 0.77, 1), (1.12, 1.12, 1.11, 1), t.ramp(f.outputs[0], 0.35, 0.65)), 1.0, "MULTIPLY"), s.inputs["Base Color"])
    t.link(t.bump(f.outputs[0], 0.7, 0.006, t.bump(n.outputs[0], 0.7, 0.03)), s.inputs["Normal"])
    return t.mat
