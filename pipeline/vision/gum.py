"""River red gums, grown from rules: the trees the Italians planted to dry the marsh behind the bay.

make(count, seed) returns separate trees about 9 m high, each one mesh with a bark and a leaf material.
"""

import random
from math import cos, pi, sin

import bpy
from mathutils import Vector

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
    tone = t.mix(M.srgb("69725a"), M.srgb("8e9176"), g.outputs["Random Per Island"])
    tone = t.mix(tone, M.srgb("a0764a"), t.ramp(g.outputs["Random Per Island"], 0.965, 0.975))
    b = t.shader(None, 0.42)
    t.links.new(tone, b.inputs["Base Color"])
    b.inputs["Transmission Weight"].default_value = 0.0
    through, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(t.mix(tone, M.srgb("a2a668"), 0.40), through.inputs[0])
    mix.inputs[0].default_value = 0.30
    end = next(n for n in t.mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(through.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], end.inputs["Surface"])
    return t.mat


class Gum:
    def __init__(self, seed, high=9.0, girth=0.017):
        self.r, self.own, self.v, self.f, self.which = random.Random(seed), random.Random(seed + 1000), [], [], []
        self.high = high
        lean = Vector((self.r.gauss(0, 0.07), self.r.gauss(0, 0.07), 1)).normalized()
        self.limb(Vector((0, 0, -0.25)), lean, girth * high, high * self.r.uniform(0.62, 0.74), 0)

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

    def spray(self, p, d, rad, length):
        """The last growth: a long thin twig that weeps under its own leaves, which hang from it singly, first to one side and then the other."""
        r = self.r
        n = max(3, int(length / 0.16))      # the limbs take their shapes from the same draws, so the draws of the first design are still made
        for _ in range(3 * n):
            r.gauss(0, 1)
        for _ in range(n):
            for _ in range(r.choice((3, 4, 4, 5, 6))):
                r.uniform(0, 1), r.uniform(0, 1), r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1), r.uniform(0, 1)
        r = self.own
        length *= r.uniform(1.05, 1.75)
        n = max(5, int(length / 0.062))
        path, hand = [p.copy()], r.choice((-1, 1))
        for k in range(1, n + 1):
            u = k / n
            d = (d + Vector((r.gauss(0, 0.07), r.gauss(0, 0.07), r.gauss(0, 0.05))) - UP * (0.03 + 0.34 * u)).normalized()
            p = p + d * (length / n)
            path.append(p.copy())
            if u > 0.12:
                side = d.cross(UP)
                side = side.normalized() if side.length > 0.05 else Vector((1, 0, 0))
                hand = -hand
                self.blade(p, d * 0.30 + side * hand * r.uniform(0.10, 0.45))
                if r.random() < 0.35 or k == n:
                    self.blade(p, d * 0.30 - side * hand * r.uniform(0.05, 0.40))
        path = path[::2] + ([path[-1]] if n % 2 else [])
        self.tube(path, [rad * (1 - 0.75 * i / (len(path) - 1)) for i in range(len(path))], 4)

    def limb(self, p, d, rad, length, level):
        if level == 3:
            return self.spray(p, d, rad, length)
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
        """A sickle-shaped leaf that hangs edge-on to the sun: long, narrow, folded a little along its rib, on a thin stalk."""
        r = self.own
        long, half = r.uniform(0.11, 0.21), r.uniform(0.0055, 0.0095)
        d = (Vector((r.gauss(0, 0.13), r.gauss(0, 0.13), -1.0)) + along).normalized()
        flat = d.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), 0.01))).normalized()
        face = d.cross(flat)
        bend, curl, twist, fold = flat * r.choice((-1, 1)) * r.uniform(0.08, 0.38), face * r.gauss(0, 0.10), r.gauss(0, 0.55), r.uniform(0.10, 0.45)
        q, n = p + Vector((r.gauss(0, 0.012), r.gauss(0, 0.012), r.gauss(0, 0.012))), len(self.v)
        for u, w in ((0.0, 0.10), (0.11, 0.18), (0.28, 0.92), (0.52, 0.94), (0.77, 0.52), (1.0, 0.03)):
            c = q + d * (long * u) + (bend + curl) * (long * u * u)
            a = twist * u
            x, z = flat * cos(a) + face * sin(a), face * cos(a) - flat * sin(a)
            self.v += [c - x * half * w + z * half * w * fold, c, c + x * half * w + z * half * w * fold]
        for k in range(5):
            a = n + 3 * k
            self.f += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
            self.which += [1, 1]

    def mesh(self, name, mats):
        m = bpy.data.meshes.new(name)
        m.from_pydata([tuple(q) for q in self.v], [], self.f)
        for x in mats:
            m.materials.append(x)
        m.polygons.foreach_set("material_index", self.which)
        m.polygons.foreach_set("use_smooth", [True] * len(self.which))
        m.update()
        return m


def grown(k, seed=7, high=9.0):
    return Gum(seed + k, high * (0.9 + 0.12 * k))


def young(count=4, seed=31, high=4.4):
    """Trees two or three years in the ground, each tied to its stake. They are grown small, not shrunk: a young tree has leaves as long as an old one's, so its crown is close."""
    mats = [bpy.data.materials.get("Gum bark") or bark(), bpy.data.materials.get("Gum leaf") or leaf(), M.timber("Tree stake", "8d7a5e"), M.paint("Tree tie", "a08a63", 0.95)]
    out = []
    for k in range(count):
        g = Gum(seed + k, high * (0.88 + 0.10 * k), 0.0115)
        a = 0.9 + 1.7 * k
        foot, sides = Vector((0.17 * cos(a), 0.17 * sin(a), 0)), len(g.which)
        g.tube([foot + UP * z for z in (-0.4, 0.5, 1.75, 1.80)], [0.030, 0.030, 0.027, 0.016], 10)
        g.which[sides:] = [2] * (len(g.which) - sides)
        near, sides = min((v for v in g.v[:14 * 12]), key=lambda v: abs(v.z - 1.45)), len(g.which)
        trunk = sum((v for v in g.v[:14 * 12] if abs(v.z - near.z) < 0.03), Vector()) / max(1, sum(abs(v.z - near.z) < 0.03 for v in g.v[:14 * 12]))
        post = foot + UP * 1.45
        for h in (0.0, 0.03):
            g.tube([post + UP * h - (trunk - post) * 0.25, trunk + UP * (1.45 - trunk.z + h) + (trunk - post) * 0.20], [0.034, 0.042], 8)
        g.which[sides:] = [3] * (len(g.which) - sides)
        o = bpy.data.objects.new(f"Young gum {k}", g.mesh(f"Young gum {k}", mats))
        o["tall"] = max(v.z for v in g.v)
        out.append(o)
    return out


def make(count=3, seed=7, high=9.0):
    mats, out = [bark(), leaf()], []
    for k in range(count):
        g = grown(k, seed, high)
        o = bpy.data.objects.new(f"Red gum {k}", g.mesh(f"Red gum {k}", mats))
        o["tall"] = max(v.z for v in g.v)
        out.append(o)
    return out
