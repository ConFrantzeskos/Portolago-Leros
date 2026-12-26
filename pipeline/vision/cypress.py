"""Italian cypresses, grown from rules: dense dark columns of upright sprays round a short bare foot.

make(count, seed, high) returns separate trees, each one mesh with a bark and a leaf material.
"""

import random
from math import cos, pi, sin

import bpy
from mathutils import Matrix, Vector

import materials as M


def leaf():
    t = M.Tree("Cypress sprays")
    g = t.add("ShaderNodeNewGeometry")
    tone = t.mix(M.srgb("34422c"), M.srgb("56623c"), g.outputs["Random Per Island"])
    tone = t.mix(tone, M.srgb("6d6a45"), t.ramp(g.outputs["Random Per Island"], 0.94, 0.96))
    b = t.shader(None, 0.55)
    t.links.new(tone, b.inputs["Base Color"])
    through, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(t.mix(tone, M.srgb("7f8a4a"), 0.35), through.inputs[0])
    mix.inputs[0].default_value = 0.16
    end = next(n for n in t.mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(through.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], end.inputs["Surface"])
    return t.mat


def bark():
    """Grey-brown bark in long shallow strips."""
    t = M.Tree("Cypress bark")
    at = t.place()
    q = t.add("ShaderNodeMapping")
    q.inputs["Scale"].default_value = (1, 1, 0.12)
    t.link(at, q.inputs[0])
    strip, fine = t.noise(q, 38.0, 6, 0.65), t.noise(at, 120, 4, 0.6)
    c = t.mix(M.srgb("6f6354"), M.srgb("93877a"), t.ramp(strip.outputs[0], 0.42, 0.60))
    b = t.shader(None, 0.9)
    t.links.new(c, b.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.3, 0.002, t.bump(strip.outputs[0], 0.8, 0.008)), b.inputs["Normal"])
    return t.mat


def spray(r):
    """A branchlet about a hand long: a stem, shoots to either side, and finer shoots on those, all thin slips."""
    v, f = [], []

    def slip(a, b, w):
        d = (b - a).normalized()
        side = d.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.4)))).normalized()
        n, m = len(v), a.lerp(b, 0.4)
        v.extend([a, m + side * w, b, m - side * w])
        f.append((n, n + 1, n + 2, n + 3))
    long = 0.20
    slip(Vector((0, 0, 0)), Vector((0, 0.015, long)), 0.0045)
    for k in range(13):
        t = 0.06 + 0.86 * k / 12
        w = k * 2.4 + r.uniform(-0.4, 0.4)
        reach = 0.062 * (1.1 - 0.7 * t) * r.uniform(0.8, 1.2)
        a = Vector((0, 0.015 * t, long * t))
        b = a + Vector((reach * cos(w), reach * sin(w), reach * r.uniform(1.0, 1.7)))
        slip(a, b, 0.0036)
        for q in range(3):
            u = 0.3 + 0.27 * q
            e = a.lerp(b, u)
            x = w + (0.9 if q % 2 else -0.9)
            n = reach * 0.5 * (1.1 - 0.5 * u)
            slip(e, e + Vector((n * cos(x), n * sin(x), n * r.uniform(0.9, 1.6))), 0.0030)
    return v, f


def tree(name, seed, high, mats):
    r = random.Random(seed)
    v, f, m = [], [], []
    wide = high * r.uniform(0.085, 0.105) + 0.10         # the widest half-breadth
    foot = r.uniform(0.20, 0.30)

    def girth(t):                                        # t runs from the lowest shoots to the tip
        return wide * min(1.0, 0.50 + 0.50 * (t / 0.20) ** 0.7) * (1 - max(0, (t - 0.25) / 0.75) ** 1.7) ** 0.9 + 0.015
    ring = 9
    levels = [(0.0, 0.062 + high * 0.007), (0.12, 0.040 + high * 0.006), (foot, 0.036 + high * 0.005), (high * 0.5, 0.03), (high * 0.92, 0.008)]
    for z, q in levels:
        v.extend(Vector((q * cos(2 * pi * k / ring), q * sin(2 * pi * k / ring), z - 0.1)) for k in range(ring))
    for j in range(len(levels) - 1):
        for k in range(ring):
            f.append((j * ring + k, j * ring + (k + 1) % ring, (j + 1) * ring + (k + 1) % ring, (j + 1) * ring + k))
            m.append(0)
    # A dark heart, so that no daylight shows through the column
    n, tall = len(v), high - foot
    for j in range(15):
        t = j / 14
        q = girth(t) * (0.30 + 0.36 * min(1, t / 0.12)) if t < 1 else 0.004
        v.extend(Vector((q * (1 + 0.12 * sin(3 * k + j)) * cos(2 * pi * k / 14), q * (1 + 0.12 * cos(2 * k - j)) * sin(2 * pi * k / 14), foot + 0.10 + t * tall * 0.95)) for k in range(14))
    for j in range(14):
        for k in range(14):
            f.append((n + j * 14 + k, n + j * 14 + (k + 1) % 14, n + (j + 1) * 14 + (k + 1) % 14, n + (j + 1) * 14 + k))
            m.append(1)
    kinds = [spray(r) for _ in range(6)]
    # Lobes: the upright boughs bulge a little here and there
    lobes = [(r.uniform(0, 2 * pi), r.uniform(0.02, 0.92), r.uniform(-0.16, 0.24)) for _ in range(22)]
    count = int(3600 * (high / 4) ** 1.5)
    done = 0
    while done < count:
        t = r.random() ** 0.92
        if r.random() > girth(t) / wide + 0.12:
            continue
        w = r.uniform(0, 2 * pi)
        bulge = 1 + sum(a * max(0, cos(w - u)) ** 6 * max(0, 1 - abs(t - h) / 0.22) for u, h, a in lobes)
        q = girth(t) * bulge * (0.70 + 0.30 * r.random() ** 0.6)
        out = Vector((cos(w), sin(w), 0))
        axis = (Vector((0, 0, 1)) + out * r.uniform(0.12, 0.55) + Vector((r.gauss(0, 0.13), r.gauss(0, 0.13), 0))).normalized()
        turn = Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4() @ Matrix.Rotation(r.uniform(0, 2 * pi), 4, "Z")
        low = 0.10 * max(0, 1 - t / 0.10) * sin(3 * w + seed) if t < 0.10 else 0          # the lowest boughs start unevenly
        place = Matrix.Translation(out * q + Vector((0, 0, foot + t * tall * 0.97 - 0.06 + low))) @ turn @ Matrix.Scale(r.uniform(0.8, 1.4), 4)
        a, b = kinds[r.randrange(6)]
        n = len(v)
        v.extend(place @ p for p in a)
        f.extend(tuple(n + i for i in g) for g in b)
        m.extend([1] * len(b))
        done += 1
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for q in mats:
        me.materials.append(q)
    me.polygons.foreach_set("material_index", m)
    me.update()
    o = bpy.data.objects.new(name, me)
    o["tall"] = float(high)
    return o


def make(count=3, seed=11, high=4.0):
    mats = [bark(), leaf()]
    return [tree(f"Cypress {k + 1}", seed + k * 17, high * (0.92 + 0.08 * k), mats) for k in range(count)]
