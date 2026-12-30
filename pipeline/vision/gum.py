"""River red gums, grown from rules: the trees the Italians planted to dry the marsh behind the bay.

make(count, seed) returns separate trees about 9 m high, each one mesh with bark, leaves and hanging strips. young(count, seed, high) gives street trees tied to their stakes.
"""

import random
from math import cos, pi, sin

import bpy
from mathutils import Vector, noise

import materials as M

UP = Vector((0, 0, 1))


def bark():
    """Smooth bark that comes away in sheets: cream where it is new, then flesh, then grey, with sharp edges between. The foot keeps its rough old bark."""
    t = M.Tree("Gum bark")
    at = t.place()

    def drawn(x, z):
        m = t.add("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (x, x, z)
        t.link(at, m.inputs[0])
        return m

    fine, dots = t.noise(at, 120, 5, 0.7), t.noise(drawn(26, 95), 1.0, 2, 0.5)
    ages = [t.noise(drawn(k, k * 0.20), 1.0, 5, 0.58) for k in (8.0, 13.0, 21.0)]
    drip = t.noise(drawn(30, 0.8), 1.0, 4, 0.6)
    edge = [t.ramp(n.outputs[0], lo, lo + 0.018) for n, lo in zip(ages, (0.50, 0.55, 0.62))]
    c = t.mix(M.srgb("d6cbb4"), M.srgb("c0a68a"), edge[0])
    c = t.mix(c, M.srgb("a59e8d"), edge[1])
    c = t.mix(c, M.srgb("866f58"), edge[2])
    c = t.mix(c, (0.74, 0.73, 0.70, 1), t.ramp(drip.outputs[0], 0.54, 0.72), "MULTIPLY")
    c = t.mix(c, (0.62, 0.58, 0.52, 1), t.ramp(dots.outputs[0], 0.70, 0.76), "MULTIPLY")
    c = t.mix(c, t.mix((0.80, 0.80, 0.80, 1), (1.13, 1.13, 1.12, 1), fine.outputs[0]), 1.0, "MULTIPLY")
    # The old bark at the foot, furrowed and grey brown, ends raggedly about knee height.
    part, low = t.add("ShaderNodeSeparateXYZ"), t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    t.link(at, part.inputs[0])
    low.inputs[1].default_value = 1.3
    t.links.new(ages[1].outputs[0], low.inputs[0])
    t.links.new(part.outputs[2], low.inputs[2])
    old, rough = t.ramp(low.outputs[0], 1.16, 1.02), t.noise(drawn(70, 11), 1.0, 5, 0.7)
    c = t.mix(c, t.mix(M.srgb("4c4238"), M.srgb("978875"), t.ramp(rough.outputs[0], 0.32, 0.66)), old)
    b = t.shader(None, 0.72)
    t.links.new(c, b.inputs["Base Color"])
    sheets = t.mix(t.mix(edge[0], edge[1], 0.5), edge[2], 0.45)
    n = t.bump(sheets, 0.8, 0.0022)
    n = t.bump(t.mix((0.5, 0.5, 0.5, 1), rough.outputs[0], old), 0.9, 0.0080, n)
    t.link(t.bump(fine.outputs[0], 0.35, 0.0012, n), b.inputs["Normal"])
    return t.mat


def peel():
    """The strips that hang from the trunk before they fall: brown inside, grey outside, and dry."""
    t = M.Tree("Gum peel")
    at, g = t.place(), t.add("ShaderNodeNewGeometry")
    m = t.add("ShaderNodeMapping")
    m.inputs["Scale"].default_value = (60, 60, 5)
    t.link(at, m.inputs[0])
    line = t.noise(m, 1.0, 5, 0.65)
    c = t.mix(M.srgb("8c6a4b"), M.srgb("a3937d"), g.outputs["Backfacing"])
    c = t.mix(c, t.mix((0.62, 0.60, 0.57, 1), (1.18, 1.17, 1.15, 1), t.ramp(line.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    b = t.shader(None, 0.85)
    t.links.new(c, b.inputs["Base Color"])
    t.link(t.bump(line.outputs[0], 0.7, 0.002), b.inputs["Normal"])
    return t.mat


def pole():
    """A stake cut from the scrub, stripped of its bark and gone grey: the grain and its splits run up it."""
    t = M.Tree("Tree stake")
    at = t.place()
    def drawn(x, z):
        m = t.add("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (x, x, z)
        t.link(at, m.inputs[0])
        return m
    grain, split, blot = t.noise(drawn(170, 4.0), 1.0, 5, 0.65), t.noise(drawn(46, 1.1), 1.0, 3, 0.5), t.noise(drawn(14, 3), 1.0, 4, 0.6)
    crack = t.ramp(split.outputs[0], 0.62, 0.66)
    c = t.mix(M.srgb("8f8372"), M.srgb("a89880"), blot.outputs[0])
    c = t.mix(c, t.mix((0.66, 0.65, 0.62, 1), (1.20, 1.19, 1.16, 1), t.ramp(grain.outputs[0], 0.30, 0.70)), 1.0, "MULTIPLY")
    c = t.mix(c, M.srgb("3f362c"), crack)
    b = t.shader(None, 0.86)
    t.links.new(c, b.inputs["Base Color"])
    t.link(t.bump(t.mix(grain.outputs[0], (0, 0, 0, 1), crack), 0.8, 0.0030), b.inputs["Normal"])
    return t.mat


def sacking():
    """Strips torn from an old sack."""
    t = M.Tree("Tree tie")
    at = t.place()
    a = t.scan("hessian_230")
    c = t.tinted("hessian_230", M.srgb("a48c64"), 0.9, a[0])
    dirt = t.noise(at, 40, 4, 0.6)
    c = t.mix(c, (0.62, 0.58, 0.52, 1), t.ramp(dirt.outputs[0], 0.45, 0.75), "MULTIPLY")
    b = t.shader(None, 0.95)
    t.links.new(c, b.inputs["Base Color"])
    t.link(t.bump(a[2], 0.9, 0.0015), b.inputs["Normal"])
    return t.mat


def leaf(name="Gum leaf", tones=("69725a", "8e9176", None)):
    """Dull grey-green blades that let a little light through. The third tone is for the newest growth."""
    t = M.Tree(name)
    g = t.add("ShaderNodeNewGeometry")
    tone = t.mix(M.srgb(tones[0]), M.srgb(tones[1]), g.outputs["Random Per Island"])
    if tones[2]:
        tone = t.mix(tone, M.srgb(tones[2]), t.ramp(g.outputs["Random Per Island"], 0.86, 0.88))
    tone = t.mix(tone, M.srgb("a0764a"), t.ramp(g.outputs["Random Per Island"], 0.978, 0.982))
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

    def tube(self, path, radii, sides, knotty=0.0):
        """A round stem. knotty lets its outline swell and flatten, as grown wood does, by that share of its radius."""
        base, side = len(self.v), None
        for k, (p, rad) in enumerate(zip(path, radii)):
            d = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
            side = (d.cross(Vector((0.3, 1, 0.1))) if side is None else side - d * side.dot(d)).normalized()
            other = d.cross(side)
            for j in range(sides):
                w = 2 * pi * j / sides
                out = side * cos(w) + other * sin(w)
                k_ = 1 + knotty * (noise.noise(out * 0.9 + p * 1.7) + 0.5 * noise.noise(out * 2.1 + p * 6.0)) if knotty else 1
                self.v.append(p + rad * k_ * out)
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

    def bough(self, path, radii, level, parent):
        """Draw a limb with more rings than it was grown with. Where it leaves a thicker one it opens into a collar."""
        fine, wide = [], []
        steps = (6, 4, 2)[level]
        for k in range(len(path) - 1):
            a, b, c, d = path[max(k - 1, 0)], path[k], path[k + 1], path[min(k + 2, len(path) - 1)]
            for i in range(steps):
                u = i / steps
                fine.append(0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
                wide.append(radii[k] + (radii[k + 1] - radii[k]) * u)
        fine.append(path[-1])
        wide.append(radii[-1])
        if parent:
            far = 0.0
            for k in range(len(fine)):
                far += (fine[k] - fine[k - 1]).length if k else 0
                wide[k] = min(wide[k] * (1 + 0.75 * max(0.0, 1 - far / (2.6 * parent)) ** 2), parent * 0.92)
        self.tube(fine, wide, (22, 10, 6)[level], (0.16, 0.12, 0.0)[level])
        if level == 0:
            self.trunk = fine, wide

    def strips(self, count, slot):
        """Bark hanging in ribbons from the trunk."""
        r, (path, wide) = self.own, self.trunk
        up = [k for k, q in enumerate(path) if 0.55 < q.z < 0.75 * path[-1].z]
        for _ in range(count):
            k = r.choice(up)
            c, rad, w = path[k], wide[k], r.uniform(0, 2 * pi)
            held, loose, half, curl = r.uniform(0.03, 0.12), r.uniform(0.08, 0.34), r.uniform(0.004, 0.011), r.uniform(-1.6, 1.6)
            n, steps = len(self.v), 12
            for i in range(steps + 1):
                s = i / steps * (held + loose)
                free = max(0.0, s - held)
                a = w + curl * free * free * 4
                off = rad * 1.02 + 0.0015 + 0.35 * free * free + 0.010 * free
                out, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
                q = Vector((c.x, c.y, c.z - s)) + out * off
                turn = 5.0 * curl * free
                side = side * cos(turn) + out * sin(turn)
                f = half * (1 - 0.75 * i / steps) * (1 + 0.25 * sin(9 * i + w))
                roll = out * (half * 0.55 * (1 + 3 * free))
                self.v += [q - side * f + roll * 0.5, q, q + side * f + roll * 0.5]
            for i in range(steps):
                for j in (0, 1):
                    a = n + 3 * i + j
                    self.f.append((a, a + 1, a + 4, a + 3))
                    self.which.append(slot)

    def tie(self, trunk, r0, post, r1, z, slot):
        """A strip of sacking wound three times in a figure of eight about trunk and stake, with its knot on the stake and two loose ends."""
        r, a, b = self.own, Vector((trunk.x, trunk.y, 0)), Vector((post.x, post.y, 0))
        way = (b - a).normalized()
        side, path = Vector((-way.y, way.x, 0)), []
        for turn in range(3):
            grow = 0.0022 * turn + 0.0015
            for i in range(48):
                u = i / 48
                if u < 0.5:                                       # round the trunk, from the crossing and back to it
                    w = pi * (0.22 + 1.56 * (u / 0.5))
                    q = a + (way * cos(w) + side * sin(w)) * (r0 + grow)
                else:                                             # then round the stake, the other way about
                    w = pi * (0.78 - 1.56 * ((u - 0.5) / 0.5))
                    q = b + (way * cos(w) + side * sin(w)) * (r1 + grow) * Vector((1, 1, 0)).length / 2 ** 0.5
                path.append(q + UP * (z + 0.020 * sin(2 * pi * u + turn) + 0.013 * (turn - 1)))
        n, high = len(self.v), 0.019
        for i, q in enumerate(path):
            c = a if i % 48 < 24 else b
            out = Vector((q.x - c.x, q.y - c.y, 0)).normalized()
            for j in range(5):
                h = (j - 2) / 2
                fold = 0.0030 * noise.noise(Vector((i * 0.35, j * 0.9, z * 7))) + 0.0022 * (1 - h * h)
                self.v.append(q + UP * (h * high * (1 + 0.18 * noise.noise(Vector((i * 0.2, 5, z))))) + out * fold)
        for i in range(len(path) - 1):
            for j in range(4):
                k = n + 5 * i + j
                self.f.append((k, k + 1, k + 6, k + 5))
                self.which.append(slot)
        # the knot, and what is left over
        c, out = b + UP * z + way * (r1 + 0.010), way
        n = len(self.v)
        for i in range(9):
            for j in range(12):
                lat, lon = pi * i / 8, 2 * pi * j / 12
                q = side * sin(lat) * cos(lon) * 0.020 + UP * cos(lat) * 0.016 + out * sin(lat) * sin(lon) * 0.012
                self.v.append(c + q * (1 + 0.35 * noise.noise(q * 90)))
        for i in range(8):
            for j in range(12):
                self.f.append((n + 12 * i + j, n + 12 * i + (j + 1) % 12, n + 12 * i + 12 + (j + 1) % 12, n + 12 * i + 12 + j))
                self.which.append(slot)
        for s in (-1, 1):
            n, long, sway = len(self.v), r.uniform(0.07, 0.15), r.uniform(0.4, 1.0)
            for i in range(9):
                u = i / 8
                q = c + side * s * (0.012 + 0.030 * sway * u) + out * (0.006 + 0.012 * u * (1 - u) * 4) - UP * long * u
                f = 0.013 * (1 - 0.25 * u) * (1 + 0.2 * noise.noise(Vector((i, s, z))))
                t = side * cos(1.2 * u * s) + out * sin(1.2 * u * s)
                self.v += [q - t * f, q + out * 0.004, q + t * f]
            for i in range(8):
                for j in (0, 1):
                    k = n + 3 * i + j
                    self.f.append((k, k + 1, k + 4, k + 3))
                    self.which.append(slot)

    def limb(self, p, d, rad, length, level, parent=0.0):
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
        self.bough(path, radii, level, parent)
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
            self.limb(path[k], way, radii[k] * (0.55, 0.55, 0.4)[level], max(0.3, long), level + 1, radii[k])
        # The end of the limb carries on as a smaller one.
        self.limb(path[-1], dirs[-1], radii[-1] * 0.9, max(0.3, length * (0.42, 0.40, 0.35)[level]), level + 1)

    def blade(self, p, along, broad=1.0, rows=((0.0, 0.10), (0.11, 0.18), (0.28, 0.92), (0.52, 0.94), (0.77, 0.52), (1.0, 0.03))):
        """A sickle-shaped leaf that hangs edge-on to the sun: long, narrow, folded a little along its rib, on a thin stalk."""
        r = self.own
        long, half = r.uniform(0.11, 0.21), r.uniform(0.0055, 0.0095) * broad
        d = (Vector((r.gauss(0, 0.13), r.gauss(0, 0.13), -1.0)) + along).normalized()
        flat = d.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), 0.01))).normalized()
        face = d.cross(flat)
        bend, curl, twist, fold = flat * r.choice((-1, 1)) * r.uniform(0.08, 0.38), face * r.gauss(0, 0.10), r.gauss(0, 0.55), r.uniform(0.10, 0.45)
        q, n = p + Vector((r.gauss(0, 0.012), r.gauss(0, 0.012), r.gauss(0, 0.012))), len(self.v)
        for u, w in rows:
            c = q + d * (long * u) + (bend + curl) * (long * u * u)
            a = twist * u
            x, z = flat * cos(a) + face * sin(a), face * cos(a) - flat * sin(a)
            self.v += [c - x * half * w + z * half * w * fold, c, c + x * half * w + z * half * w * fold]
        for k in range(len(rows) - 1):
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


class Sapling(Gum):
    """A young street tree. The way it branches is the reviewer's, from the entry that won the bake-off: arms set round the stem by the golden angle,
    forks, short spurs and three weeping tips to a spur, with sky left between the spurs. Stem, bark and leaf are the builder's."""

    def __init__(self, seed, high=5.6, full=False):
        """full is for the tall trees of the base: more spurs, more tips, and leaves drawn with fewer faces, since they are seen from further off."""
        self.r = self.own = random.Random(seed)
        self.tips = (-1.15, -0.55, 0.05, 0.60, 1.15) if full else (-0.83, 0.08, 0.82)
        self.rows = dict(rows=((0.0, 0.10), (0.24, 0.90), (0.60, 0.86), (1.0, 0.03))) if full else {}
        self.v, self.f, self.which, self.high = [], [], [], high
        r, k, golden = self.own, high / 5.7, 2.399963
        rand, phase = r.uniform, r.uniform(0, 2 * pi)
        level = lambda a: Vector((cos(a), sin(a), 0))
        lean = level(phase) * rand(0.10, 0.34) * k
        stem = lambda z: UP * z + lean * max(0.0, z / high) ** 1.6 + (level(z * 2.4 / k + phase) * 0.012 * z + level(z * 4.5 / k) * 0.009 * z / high)
        thick = lambda z: k * (0.056 * max(0.0, 1 - z / high) ** 0.75 + 0.034 * max(0.0, 1 - z / (0.40 * k)) ** 3) + 0.004
        path = [stem(-0.25 + (high + 0.25) * i / 90) for i in range(91)]
        wide = [thick(max(q.z, 0)) for q in path]
        self.tube(path, wide, 22, 0.13)
        self.trunk = path, wide
        count, first = 18, 0.27 * high
        for i in range(count):
            u = i / (count - 1)
            z = first + (0.985 * high - first) * u + (rand(-0.09, 0.09) * k if i < count - 1 else 0)
            a = phase + golden * i + rand(-0.43, 0.43)
            reach = (1.36 - 1.02 * u * u) * rand(0.59, 1.23) * k
            rise = min(high + rand(0.0, 0.22) * k - 0.62 * reach - z, rand(0.52, 1.63) * k)
            arm = self.reach(stem(z), level(a) * reach, rise, rand(0.06, 0.37) * k, (0.024 - 0.019 * u) * k, 14, 9, 0, thick(z))
            for j, at in enumerate((5, 6, 8, 10, 12, 14)):
                b = a + (-1) ** j * rand(0.31, 1.45)
                fork = self.reach(arm[at], level(b) * rand(0.24, 0.69) * k, rand(-0.16, 0.36) * k, rand(0.04, 0.17) * k, 0.0072 * k, 8, 6, 0, 0.016 * k)
                for n in (2, 3, 4, 5, 6, 7, 8) if full else (3, 4, 6, 7, 8):
                    c = b + (-1) ** n * rand(0.39, 1.34)
                    twig = self.reach(fork[n], level(c) * rand(0.13, 0.39) * k, rand(-0.20, 0.14) * k, 0.047 * k, 0.0036, 4, 4, 2)
                    self.weep(twig[-1], c, 0.08 * u - 0.10)

    def reach(self, root, out, rise, bow, thick, steps, sides, slot, parent=0.0):
        path = [root + out * t + UP * (rise * t + 4 * bow * t * (1 - t)) for t in (i / steps for i in range(steps + 1))]
        wide, far = [], 0.0
        for i in range(steps + 1):
            far += (path[i] - path[i - 1]).length if i else 0
            w = thick * (1 - 0.86 * i / steps)
            wide.append(min(w * (1 + 0.7 * max(0.0, 1 - far / (2.6 * parent)) ** 2), 0.92 * parent) if parent else w)
        marks = len(self.which)
        self.tube(path, wide, sides, 0.10 if sides > 8 else 0.0)
        self.which[marks:] = [slot] * (len(self.which) - marks)
        return path

    def weep(self, p, a, vigour):
        """Several tips from one spur. The leaves go round each tip and hang from it."""
        r, rand = self.own, self.own.uniform
        for turn in self.tips:
            b = a + turn + rand(-0.32, 0.32)
            tip = self.reach(p, Vector((cos(b), sin(b), 0)) * rand(0.14, 0.34), rand(-0.50, 0.04) + vigour, rand(0.022, 0.10), 0.0023, 6, 3, 2)
            w = rand(0, 2 * pi)
            for i in range(1, 7):
                w += 2.399963
                for side in (0, pi) if i > 2 and r.random() < 0.76 else (0,):
                    self.blade(tip[i], Vector((cos(w + side), sin(w + side), 0)) * rand(0.12, 1.10), rand(1.0, 1.75), **self.rows)


def slots(young=True):
    """The materials in the order the faces count them: bark, leaf, twig, hanging strips, stake and tie. The first design had only bark, leaf and strips."""
    have = lambda name, maker: bpy.data.materials.get(name) or maker()
    out = [have("Gum bark", bark), have("Gum leaf", leaf), have("Gum peel", peel)]
    if young:
        out[1:3] = [have("Gum leaf, young", lambda: leaf("Gum leaf, young", ("4d5a40", "7a8462", "8f9b58"))), have("Gum twig", lambda: M.paint("Gum twig", "7d563c", 0.7))]
        out += [have("Gum peel", peel), have("Tree stake", pole), have("Tree tie", sacking)]
    return out


def young(count=4, seed=31, high=4.4):
    """Trees two to four years in the ground, each tied to its stake. They are grown small, not shrunk: a young tree has leaves as long as an old one's, so its crown is close."""
    mats, out = slots(True), []
    for k in range(count):
        g = Sapling(seed + k, high * (0.88 + 0.10 * k if count > 1 else 1.0))
        path, wide = g.trunk
        g.strips(14, 3)
        z, a = 1.38, 0.9 + 1.7 * k
        i = min(range(len(path)), key=lambda i: abs(path[i].z - z))
        stem, thick = path[i], wide[i]
        far = thick + 0.075                                            # a stake stands a hand off the stem, on the side the wind comes from
        foot = Vector((stem.x + far * cos(a), stem.y + far * sin(a), 0)) + Vector((0.02 * cos(3 * a), 0.02 * sin(3 * a), 0))
        lean = Vector((g.own.gauss(0, 0.012), g.own.gauss(0, 0.012), 1))
        marks, top = len(g.which), g.own.uniform(1.72, 1.86)
        rise = [-0.4 + (top + 0.4) * q / 14 for q in range(15)] + [top + 0.004, top + 0.006]
        g.tube([foot + lean * q for q in rise], [0.029 - 0.004 * max(q, 0) / top for q in rise[:-2]] + [0.020, 0.0005], 14, 0.20)
        g.which[marks:] = [4] * (len(g.which) - marks)
        g.tie(stem, thick * 1.06, foot + lean * z, 0.0285, z, 5)
        o = bpy.data.objects.new(f"Young gum {k}", g.mesh(f"Young gum {k}", mats))
        o["tall"] = max(v.z for v in g.v)
        out.append(o)
    return out


def make(count=3, seed=7, high=9.0):
    """The older trees, planted to dry the marsh: the same tree, taller and without a stake."""
    mats, out = slots(True)[:4], []
    for k in range(count):
        g = Sapling(seed + k, high * (0.9 + 0.12 * k), True)
        g.strips(26, 3)
        o = bpy.data.objects.new(f"Red gum {k}", g.mesh(f"Red gum {k}", mats))
        o["tall"] = max(v.z for v in g.v)
        out.append(o)
    return out
