"""River red gums, grown from rules: the trees the Italians planted to dry the marsh behind the bay.

make(count, seed) returns separate trees about 9 m high, each one mesh with a bark and a leaf material.
"""

import random
from math import cos, pi, sin, sqrt

import bpy
from mathutils import Matrix, Vector

import materials as M

UP = Vector((0, 0, 1))


def bark():
    """Smooth pale bark that sheds in long strips, over older grey and fresh cream."""
    t = M.Tree("Gum bark")
    at = t.place()
    s = t.add("ShaderNodeMapping")
    s.inputs["Scale"].default_value = (1, 1, 0.22)
    t.link(at, s.inputs[0])
    broad, strip, fine = t.noise(s, 5.0, 5, 0.55), t.noise(s, 16.0, 6, 0.6), t.noise(at, 90, 5, 0.7)
    c = t.mix(M.srgb("d3c7b1"), M.srgb("a39a88"), t.ramp(broad.outputs[0], 0.44, 0.56))
    c = t.mix(c, M.srgb("8a6f55"), t.ramp(strip.outputs[0], 0.60, 0.68))
    c = t.mix(c, t.mix((0.8, 0.8, 0.8, 1), (1.12, 1.12, 1.12, 1), fine.outputs[0]), 1.0, "MULTIPLY")
    b = t.shader(None, 0.72)
    t.links.new(c, b.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.3, 0.003, t.bump(strip.outputs[0], 0.7, 0.008)), b.inputs["Normal"])
    return t.mat


def leaf():
    """Dull grey-green blades that let a little light through."""
    t = M.Tree("Gum leaf")
    g = t.add("ShaderNodeNewGeometry")
    tone = t.mix(M.srgb("66754c"), M.srgb("8a9068"), g.outputs["Random Per Island"])
    tone = t.mix(tone, M.srgb("a0764a"), t.ramp(g.outputs["Random Per Island"], 0.965, 0.975))
    b = t.shader(None, 0.42)
    t.links.new(tone, b.inputs["Base Color"])
    b.inputs["Transmission Weight"].default_value = 0.0
    through, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(t.mix(tone, M.srgb("a9b45a"), 0.45), through.inputs[0])
    mix.inputs[0].default_value = 0.32
    end = next(n for n in t.mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(through.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], end.inputs["Surface"])
    return t.mat


class Gum:
    def __init__(self, seed, high=9.0):
        self.r, self.v, self.f, self.which, self.smooth = random.Random(seed), [], [], [], []
        self.high = high
        lean = Vector((self.r.gauss(0, 0.07), self.r.gauss(0, 0.07), 1)).normalized()
        self.limb(Vector((0, 0, -0.25)), lean, 0.017 * high, high * self.r.uniform(0.62, 0.74), 0)

    def tube(self, path, radii, sides):
        base, side = len(self.v), None
        for k, (p, rad) in enumerate(zip(path, radii)):
            d = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
            side = (d.cross(Vector((0.3, 1, 0.1))) if side is None else side - d * side.dot(d)).normalized()
            other = d.cross(side)
            for j in range(sides):
                w = 2 * pi * j / sides
                self.v.append(p + rad * (side * cos(w) + other * sin(w)))
        for k in range(len(path) - 1):
            for j in range(sides):
                a, b = base + k * sides + j, base + k * sides + (j + 1) % sides
                self.f.append((a, b, b + sides, a + sides))
                self.which.append(0)

    def limb(self, p, d, rad, length, level):
        r = self.r
        n = max(3, int(length / (0.35 if level < 2 else 0.16)))
        path, radii, dirs = [p.copy()], [rad * (1.45 if level == 0 else 1.0)], [d.copy()]
        for k in range(1, n + 1):
            u = k / n
            wander = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))) * (0.05, 0.10, 0.14, 0.18)[min(level, 3)]
            pull = UP * (0.05, 0.10, 0.02, -0.16)[min(level, 3)]
            d = (d + wander + pull).normalized()
            p = p + d * (length / n)
            path.append(p.copy())
            dirs.append(d.copy())
            radii.append(rad * (1 - 0.62 * u) * (1 + 0.45 * max(0.0, 1 - 12 * u) if level == 0 else 1) if level < 3 else rad * (1 - 0.7 * u))
        self.tube(path, radii, (14, 9, 6, 4)[min(level, 3)])
        if level == 3:
            for q, e in zip(path[1:], dirs[1:]):
                for _ in range(r.choice((3, 4, 4, 5, 6))):
                    self.blade(q, e)
            return
        kids = {0: r.randint(7, 9), 1: r.randint(7, 9), 2: r.randint(8, 11)}[level]
        start = (0.36, 0.30, 0.18)[level]
        turn = r.uniform(0, 2 * pi)
        for i in range(kids):
            u = start + (1 - start) * (i + r.uniform(0.2, 0.9)) / kids
            k = min(n, max(1, round(u * n)))
            e = dirs[k]
            turn += 2.4 + r.gauss(0, 0.35)
            a = e.cross(Vector((0.2, 1, 0.3))).normalized()
            out = a * cos(turn) + e.cross(a) * sin(turn)
            spread = (r.uniform(0.7, 1.15), r.uniform(0.6, 1.1), r.uniform(0.8, 1.5))[level]
            way = (e + out * spread + UP * (0.25 if level < 2 else 0)).normalized()
            size = (r.uniform(0.40, 0.58) * (1.25 - 0.7 * u), r.uniform(0.30, 0.48), r.uniform(0.22, 0.42))[level]
            long = length * size if level < 2 else r.uniform(0.35, 0.75)
            self.limb(path[k], way, radii[k] * (0.55, 0.55, 0.4)[level], max(0.3, long), level + 1)
        # The end of the limb carries on as a smaller one.
        self.limb(path[-1], dirs[-1], radii[-1] * 0.9, max(0.3, length * (0.42, 0.40, 0.35)[level]), level + 1)

    def blade(self, p, along):
        """A sickle-shaped leaf that hangs edge-on to the sun."""
        r = self.r
        long, wide = r.uniform(0.09, 0.17), r.uniform(0.012, 0.021)
        d = (Vector((r.gauss(0, 0.45), r.gauss(0, 0.45), -1.0)) + along * 0.35).normalized()
        flat = d.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), 0.01))).normalized()
        bend = flat * r.uniform(-0.30, 0.30)
        p = p + d * 0.018
        n = len(self.v)
        for u, w in ((0.0, 0.12), (0.28, 0.95), (0.62, 0.72), (1.0, 0.03)):
            c = p + d * (long * u) + bend * (long * u * u)
            self.v += [c - flat * wide * w, c + flat * wide * w]
        for k in range(3):
            a = n + 2 * k
            self.f.append((a, a + 1, a + 3, a + 2))
            self.which.append(1)

    def mesh(self, name, mats):
        m = bpy.data.meshes.new(name)
        m.from_pydata([tuple(q) for q in self.v], [], self.f)
        for x in mats:
            m.materials.append(x)
        m.polygons.foreach_set("material_index", self.which)
        m.polygons.foreach_set("use_smooth", [w == 0 for w in self.which])
        m.update()
        return m


def make(count=3, seed=7, high=9.0):
    mats, out = [bark(), leaf()], []
    for k in range(count):
        g = Gum(seed + k, high * (0.9 + 0.12 * k))
        o = bpy.data.objects.new(f"Red gum {k}", g.mesh(f"Red gum {k}", mats))
        o["tall"] = max(v.z for v in g.v)
        out.append(o)
    return out
