"""Young tamarisks and agaves, as in the bed before the naval infirmary on a photograph of 1936.

The trees there are no taller than the ground floor, bent by the north-west wind, with a crown of fine grey-green plumes on
one or two crooked stems. The kind is read from their outline and is inferred. tree() returns one mesh with a bark and a leaf
material; agave() returns one plant.
"""

import random
from math import cos, pi, sin

import bpy
from mathutils import Matrix, Vector

import materials as M


def plume():
    """Scale leaves on thread-like twigs: a dull blue-green, paler where the light comes through."""
    t = M.Tree("Tamarisk plumes")
    g = t.add("ShaderNodeNewGeometry")
    tone = t.mix(M.srgb("5f6b56"), M.srgb("8a9476"), g.outputs["Random Per Island"])
    tone = t.mix(tone, M.srgb("a08f68"), t.ramp(g.outputs["Random Per Island"], 0.95, 0.97))
    b = t.shader(None, 0.6)
    t.links.new(tone, b.inputs["Base Color"])
    through, mix = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(t.mix(tone, M.srgb("a9b36e"), 0.4), through.inputs[0])
    mix.inputs[0].default_value = 0.28
    end = next(n for n in t.mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    t.links.new(b.outputs[0], mix.inputs[1])
    t.links.new(through.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], end.inputs["Surface"])
    return t.mat


def bark():
    t = M.Tree("Tamarisk bark")
    at = t.place()
    q = t.add("ShaderNodeMapping")
    q.inputs["Scale"].default_value = (1, 1, 0.2)
    t.link(at, q.inputs[0])
    strip, fine = t.noise(q, 46.0, 6, 0.65), t.noise(at, 130, 4, 0.6)
    c = t.mix(M.srgb("4f443b"), M.srgb("857564"), t.ramp(strip.outputs[0], 0.40, 0.62))
    b = t.shader(None, 0.92)
    t.links.new(c, b.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.3, 0.002, t.bump(strip.outputs[0], 0.9, 0.008)), b.inputs["Normal"])
    return t.mat


def flesh():
    """The skin of an agave leaf: blue-grey with a bloom, yellower at the edges and in old leaves."""
    t = M.Tree("Agave leaf")
    g, at = t.add("ShaderNodeNewGeometry"), t.place()
    cloud = t.noise(at, 5.0, 4, 0.6)
    tone = t.mix(M.srgb("6f8a7c"), M.srgb("94a793"), t.ramp(cloud.outputs[0], 0.35, 0.65))
    tone = t.mix(tone, M.srgb("98986c"), t.ramp(g.outputs["Random Per Island"], 0.94, 0.97))
    b = t.shader(None, 0.42)
    t.links.new(tone, b.inputs["Base Color"])
    t.link(t.bump(t.noise(at, 60, 3, 0.5).outputs[0], 0.15, 0.002), b.inputs["Normal"])
    return t.mat


def limb(v, f, m, points, radii, sides=7):
    """A round branch through the points, its cross-sections carried along without twisting."""
    side = Vector((1, 0, 0))
    first = len(v)
    for i, p in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        d = (b - a).normalized()
        side = (side - d * side.dot(d)).normalized()
        up = d.cross(side)
        v.extend(p + (side * cos(2 * pi * k / sides) + up * sin(2 * pi * k / sides)) * radii[i] for k in range(sides))
    for i in range(len(points) - 1):
        for k in range(sides):
            a, b = first + i * sides + k, first + i * sides + (k + 1) % sides
            f.append((a, b, b + sides, a + sides))
            m.append(0)


def spray(r):
    """One hanging plume, about a hand and a half long: a thread with finer threads on either side, each a thin slip."""
    v, f = [], []

    def slip(a, b, w):
        d = (b - a).normalized()
        side = d.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized()
        n, q = len(v), a.lerp(b, 0.45)
        v.extend([a, q + side * w, b, q - side * w])
        f.append((n, n + 1, n + 2, n + 3))
    long, bend = 0.30, r.uniform(0.05, 0.12)
    at = lambda t: Vector((bend * t * t, 0, long * t))
    for i in range(4):
        slip(at(i / 4), at((i + 1) / 4), 0.0030)
    for k in range(22):
        t = 0.08 + 0.90 * k / 21
        w = k * 2.4 + r.uniform(-0.5, 0.5)
        reach = 0.105 * (1.15 - 0.75 * t) * r.uniform(0.7, 1.25)
        a = at(t)
        b = a + Vector((reach * 0.55 * cos(w), reach * 0.55 * sin(w), reach * r.uniform(0.7, 1.0)))
        slip(a, b, 0.0032)
        for q in (0.35, 0.65):
            e = a.lerp(b, q)
            x = w + r.choice((-1, 1)) * r.uniform(0.6, 1.3)
            n = reach * 0.42
            slip(e, e + Vector((n * 0.6 * cos(x), n * 0.6 * sin(x), n * r.uniform(0.6, 1.0))), 0.0026)
    return v, f


def tree(name, seed, mats, crown, wind=(0.8, -0.6), stems=1, early=False):
    """A young tree given by its crown, as measured in a photograph: middle (x, y) from the foot, breadth, lowest and highest point.

    early: the stem forks low down, into a long bough that carries the crown sideways and a shorter one that stands up, both in easy bends.
    One or two bare crooked stems lead to the crown. Its limbs grow towards points scattered through a flattened ball, each
    from the nearest wood already there, so that they fork and crowd as real ones do. Plumes clothe the outer wood alone."""
    r = random.Random(seed)
    v, f, m = [], [], []
    cx, cy, wide, low, high = crown
    middle, half = Vector((cx, cy, low + (high - low) * 0.46)), Vector((wide / 2, wide / 2, (high - low) / 2))
    blow = Vector((wind[0], wind[1], 0)).normalized()
    nodes, limbs = [], []                                # wood already grown: place, limb and position along it

    def crooked(a, b, n, sway, rise=0.0):
        pts, off = [], Vector((0, 0, 0))
        for i in range(n + 1):
            s = i / n
            off = off + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.5))) * sway * (b - a).length / n
            pts.append(a.lerp(b, s) + off * sin(pi * s) + Vector((0, 0, rise * sin(pi * s))))
        return pts

    def add(pts, parent):
        limbs.append([pts, parent, 0.0])
        nodes.extend((p, len(limbs) - 1, i) for i, p in enumerate(pts) if i)
    fork = Vector((cx * 0.72, cy * 0.72, low + (high - low) * 0.12))
    if early:
        # The foot rises a little against the lean, the fork stands at a third of the way, and the long bough sweeps up out of it.
        toward = Vector((cx, cy, 0)).normalized()
        aside = Vector((-toward.y, toward.x, 0))
        reach = Vector((cx, cy, 0)).length

        def sweep(a, b, c, d, n, wobble):
            """A bend drawn by four points, with the small unevenness of living wood."""
            q = [Vector((r.gauss(0, 1), r.gauss(0, 1), 0)) * wobble for _ in range(3)]
            out = []
            for i in range(n + 1):
                s = i / n
                p = a * (1 - s) ** 3 + b * 3 * s * (1 - s) ** 2 + c * 3 * s * s * (1 - s) + d * s ** 3
                out.append(p + (q[0] * sin(2 * pi * s) + q[1] * sin(3.1 * pi * s) * 0.6 + q[2] * sin(5.3 * pi * s) * 0.3) * sin(pi * s))
            return out
        root, split = Vector((0, 0, -0.12)), toward * reach * 0.13 + aside * 0.05 + Vector((0, 0, low * 0.40))
        add(sweep(root, Vector((0, 0, low * 0.10)), split - Vector((toward.x * 0.05, toward.y * 0.05, low * 0.14)), split, 9, 0.018), None)
        add(sweep(split, split + toward * 0.10 + Vector((0, 0, low * 0.22)), fork - toward * reach * 0.34 - Vector((0, 0, low * 0.16)), fork, 14, 0.030), (0, 9))
        head = toward * reach * 0.42 - aside * wide * 0.16 + Vector((0, 0, low + (high - low) * 0.22))
        add(sweep(split, split - aside * 0.05 + Vector((0, 0, low * 0.25)), head - Vector((0, 0, low * 0.30)), head, 12, 0.028), (0, 9))
        stems = 0
    bare = {1, 2} if early else ()
    for k in range(stems):
        w = 0.7 + pi * k
        root = Vector((0.09 * cos(w), 0.09 * sin(w), -0.12)) if stems > 1 else Vector((0, 0, -0.12))
        head = fork + (Vector((cos(w), sin(w), 0)) * wide * 0.16 if stems > 1 else Vector((0, 0, 0)))
        stem = crooked(root, head, 14, 0.50)
        for _ in range(3):                                # living wood bends, it has no elbows
            stem = [stem[0], *((stem[i - 1] + stem[i] * 2 + stem[i + 1]) / 4 for i in range(1, 14)), stem[-1]]
        add(stem, None)
    first = len(nodes)
    # Limbs start from the upper end of each stem: with an early fork, from the last places of both boughs.
    ends = [n for n in nodes if n[1] in bare and n[2] >= len(limbs[n[1]][0]) - 4] if early else nodes[max(0, first - 4 * stems):]
    aims = []
    while len(aims) < int(46 + 24 * wide):
        q = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
        lump = 1.0 + 0.16 * sin(3 * q.x + seed) + 0.14 * cos(4 * q.y + 2 * q.z + seed)
        if 0.30 < q.length < lump and (q.z > -0.55 or q.to_2d().length > 0.45):
            aims.append(middle + Vector((q.x * half.x, q.y * half.y, q.z * half.z)))
    aims.sort(key=lambda p: (p - fork).length)
    for p in aims:
        near = ends + nodes[first:]
        q, limb_, i = min(near, key=lambda n: (n[0] - p).length + 0.35 * max(0, n[0].z - p.z + 0.05))
        if (p - q).length > 0.10:
            add(crooked(q, p, max(3, int((p - q).length / 0.14)), 0.35, 0.05 * (p - q).length), (limb_, i))
    # Each limb is as thick as what it carries.
    load = [1.0] * len(limbs)
    for k in range(len(limbs) - 1, -1, -1):
        if limbs[k][1]:
            load[limbs[k][1][0]] += load[k]
    base = 0.028 + 0.013 * high
    size = [base * (q / max(load)) ** 0.47 for q in load]
    for k, (pts, parent, _) in enumerate(limbs):
        a = min(size[k], size[parent[0]] * 0.9 if parent else 9)
        b = a * (0.72 if parent is None or k in bare else 0.42)
        limb(v, f, m, pts, [a + (b - a) * i / (len(pts) - 1) for i in range(len(pts))], 9 if parent is None or k in bare else 5)
    kinds = [spray(r) for _ in range(7)]
    for k, (pts, parent, _) in enumerate(limbs):
        if parent is None or k in bare:
            continue
        for i in range(1, len(pts)):
            p, d = pts[i], (pts[i] - pts[i - 1]).normalized()
            q = p - middle
            deep = Vector((q.x / half.x, q.y / half.y, q.z / half.z)).length      # nothing green in the shaded heart
            n = int((4 + 16 * (i / (len(pts) - 1)) ** 1.5) * min(1.0, max(0.0, (deep - 0.28) / 0.35)))
            for _ in range(n):
                out = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0.45, 0.7))).normalized()
                axis = (d * 0.6 + out * 0.9 + q.normalized() * 0.55 + blow * 0.22).normalized()
                turn = Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4() @ Matrix.Rotation(r.uniform(0, 2 * pi), 4, "Z")
                place = Matrix.Translation(p + out * r.uniform(0, 0.07)) @ turn @ Matrix.Scale(r.uniform(0.7, 1.3), 4)
                a, b = kinds[r.randrange(7)]
                n0 = len(v)
                v.extend(place @ e for e in a)
                f.extend(tuple(n0 + j for j in g) for g in b)
                m.extend([1] * len(b))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for q in mats:
        me.materials.append(q)
    me.polygons.foreach_set("material_index", m)
    me.polygons.foreach_set("use_smooth", [k == 0 for k in m])
    me.update()
    o = bpy.data.objects.new(name, me)
    o["tall"] = float(high)
    return o


def agave(name, seed, high, mats, count=20):
    """An American agave: stiff channelled swords that rise from one point, the outer ones leaning well out, each ending in a dark thorn."""
    r = random.Random(seed)
    v, f, m = [], [], []
    for k in range(count):
        t = k / (count - 1)                              # from the outer leaves to the spear in the middle
        a = k * 2.399963 + r.uniform(-0.2, 0.2)
        long = high * (0.86 + 0.18 * t) * r.uniform(0.86, 1.1)
        rise = 0.52 + 0.98 * t ** 0.8 + r.uniform(-0.09, 0.09)
        droop = 0.42 * (1 - t) * r.uniform(-0.5, 1.4)
        fold = r.uniform(1.0, 2.1) if t < 0.34 and r.random() < 0.55 else 0.0      # an old outer leaf gives way half-way and hangs
        broad = 0.090 * high * (1.05 - 0.42 * t)
        out, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        n, rows = 12, []
        p, w = Vector((0, 0, -0.02 + 0.10 * t * high)) + out * 0.04 * high, rise
        for i in range(n + 1):
            s = i / n
            half = broad * (0.60 + 1.35 * s - 0.55 * s * s) * (1 - s ** 2.6) ** 0.85 if s < 1 else 0.0
            d = out * cos(w) + Vector((0, 0, sin(w)))
            up = -out * sin(w) + Vector((0, 0, cos(w)))
            thick = 0.026 * high * (1 - 0.85 * s)
            cup = half * (0.75 - 0.25 * s)
            rows.append([p - side * half + up * cup, p - side * half * 0.55 + up * cup * 0.32, p, p + side * half * 0.55 + up * cup * 0.32, p + side * half + up * cup,
                         p + side * half * 0.55 + up * (cup * 0.32 - thick), p - up * thick * 1.4, p - side * half * 0.55 + up * (cup * 0.32 - thick)])
            p = p + d * (long / n)
            p.z = max(p.z, 0.03 * high)
            w -= droop / n * (0.4 + 1.6 * s) + fold / n * (3.0 if 0.42 < s < 0.75 else 0.15)
        first = len(v)
        for row in rows:
            v.extend(row)
        for i in range(n):
            for j in range(8):
                x, y = first + i * 8 + j, first + i * 8 + (j + 1) % 8
                f.append((x, x + 8, y + 8, y))
                m.append(0)
        tip = len(v)
        d = (rows[-1][2] - rows[-2][2]).normalized()
        q = rows[-1][2] - d * 0.012
        v.extend([q + side * 0.006, q - side * 0.003 + d.cross(side) * 0.005, q - side * 0.003 - d.cross(side) * 0.005, q + d * 0.045])
        f.extend([(tip, tip + 1, tip + 3), (tip + 1, tip + 2, tip + 3), (tip + 2, tip, tip + 3)])
        m.extend([1, 1, 1])
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for q in mats:
        me.materials.append(q)
    me.polygons.foreach_set("material_index", m)
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.update()
    return bpy.data.objects.new(name, me)
