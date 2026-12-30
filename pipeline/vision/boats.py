"""The small boats of the bay: rowing boats and double-ended caiques of the kind built across the Dodecanese.

The hulls are drawn from the general type (full round ends, strong sheer, stem and stern posts that stand above the rail),
not from any one recorded boat. The rig of the two with masts is taken from the postcard "Isola di Lero (Egeo) - Velieri nella baia di
Porto Lago" (General State Archives, Leros, ABE 290), measured on the print in lengths of the hull: a mast less than one hull long, a third of
the way back from the bow, and a spar half as long again as the boat, carried high over the stern. On one boat it is a sprit that stands at the foot of
the mast, on the other a yard slung from it at two thirds of its height. Which boats lay at Portolago in 1938 no photograph used here shows.

fleet() builds a few, afloat with the waterline at zero, and moors them where it is told.
"""

import random
from math import cos, pi, sin, sqrt

import bpy
import numpy as np
from mathutils import Matrix, Vector

import life
import materials as M

COATS = [("e6e1d3", "2f5f86", "8c3b2c", "b9c4c0"), ("dfe3e0", "7f2f28", "5a3a2c", "d8cdb0"), ("3f6f8f", "e8e2d2", "7d3528", "c9b78f"),
         ("e9e4d6", "3f6b4c", "8c3b2c", "c2a76f"), ("d9c07c", "2c4b62", "6e3428", "d9d3c3")]


def worn(name, hexa, rough=0.45, chips="7a6a56", grime=0.0):
    """Oil paint that has had a season or two of salt, streaked below the rail. grime stains the band above the water."""
    t = M.Tree(name)
    at = t.place()
    s = t.add("ShaderNodeMapping")
    s.inputs["Scale"].default_value = (1, 1, 0.25)
    t.link(at, s.inputs[0])
    broad, fine, run = t.noise(at, 2.2, 5, 0.6), t.noise(at, 26, 6, 0.7), t.noise(s, 14, 5, 0.6)
    a = M.srgb(hexa)
    c = t.mix(M.shade(a, 0.86), M.shade(a, 1.06), broad.outputs[0])
    c = t.mix(c, M.shade(a, 0.70), t.ramp(run.outputs[0], 0.60, 0.86))
    # Each plank has moved a little, and the paint has cracked along the seams.
    s = t.add("ShaderNodeMapping")
    s.inputs["Scale"].default_value = (0.10, 0.6, 7.0)
    t.link(at, s.inputs[0])
    seam = t.noise(s, 1.6, 3, 0.5)
    c = t.mix(c, M.shade(a, 0.62), times(t, t.ramp(seam.outputs[0], 0.53, 0.50), t.ramp(seam.outputs[0], 0.47, 0.50), 0.55))
    c = t.mix(c, M.srgb(chips), t.ramp(fine.outputs[0], 0.66, 0.71))
    if grime:
        z = t.add("ShaderNodeSeparateXYZ")
        t.link(at, z.inputs[0])
        up = t.add("ShaderNodeMath", operation="ADD")
        t.links.new(z.outputs["Z"], up.inputs[0])
        wob = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        wob.inputs[1].default_value, wob.inputs[2].default_value = 0.35, -0.17
        t.links.new(run.outputs[0], wob.inputs[0])
        t.link(wob, up.inputs[1])
        c = t.mix(c, M.srgb("6f6a4c"), times(t, t.ramp(up.outputs[0], 0.30, 0.04), grime))
    b = t.shader(None, rough)
    t.links.new(c, b.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.35, 0.002, t.bump(seam.outputs[0], 0.35, 0.010)), b.inputs["Normal"])
    return t.mat


def times(t, *parts):
    """Multiply shares together."""
    last = parts[0]
    for p in parts[1:]:
        m = t.add("ShaderNodeMath", operation="MULTIPLY")
        t.links.new(last, m.inputs[0])
        if hasattr(p, "is_output"):
            t.links.new(p, m.inputs[1])
        else:
            m.inputs[1].default_value = p
        last = m.outputs[0]
    return last


class Shell:
    def __init__(self):
        self.v, self.f, self.m, self.smooth = [], [], [], []

    def grid(self, p, mat, flip=False, smooth=True):
        """A sheet of points (rows, columns, 3). mat may be a function of the row."""
        r, c = p.shape[:2]
        n = len(self.v)
        self.v += [tuple(q) for q in p.reshape(-1, 3)]
        for i in range(r - 1):
            for j in range(c - 1):
                q = (n + i * c + j, n + i * c + j + 1, n + (i + 1) * c + j + 1, n + (i + 1) * c + j)
                self.f.append(q[::-1] if flip else q)
                self.m.append(mat(i, j) if callable(mat) else mat)
                self.smooth.append(smooth)

    def bar(self, path, w, h, mat, up=Vector((0, 0, 1))):
        """A square timber along a run of points."""
        path = [Vector(p) for p in path]
        rows = []
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            s = d.cross(up).normalized()
            u = s.cross(d).normalized()
            rows.append([p + s * a * w / 2 + u * b * h / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
        self.grid(np.array(rows), mat, smooth=False)
        for row, turn in ((rows[0], 1), (rows[-1], -1)):
            n = len(self.v)
            self.v += [tuple(q) for q in row[:4]]
            self.f.append(tuple(range(n, n + 4))[::turn])
            self.m.append(mat)
            self.smooth.append(False)

    def rod(self, a, b, ra, rb, mat, sides=8):
        a, b = Vector(a), Vector(b)
        z = (b - a).normalized()
        x = z.cross(Vector((0.3, 0.5, 0.8))).normalized()
        y = z.cross(x)
        ring = lambda p, r: [p + (x * cos(2 * pi * k / sides) + y * sin(2 * pi * k / sides)) * r for k in range(sides + 1)]
        self.grid(np.array([ring(a, ra), ring(b, rb), ring(b, 0.0)]), mat)

    def make(self, name, mats):
        m = bpy.data.meshes.new(name)
        m.from_pydata(self.v, [], self.f)
        for x in mats:
            m.materials.append(x)
        m.polygons.foreach_set("material_index", np.array(self.m, np.int32))
        m.polygons.foreach_set("use_smooth", np.array(self.smooth, bool))
        m.update()
        return m


HULL, TRIM, BOTTOM, INSIDE, WOOD, ROPE, CLOTH, DARK, MAST, YARD, DECK = range(11)


def planks(name, hexa, pitch=0.092):
    """A deck of narrow planks laid fore and aft, painted often and scrubbed every morning: seams of pitch, bare wood where feet go."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    t = M.Tree(name)
    at, part = t.place(), t.add("ShaderNodeSeparateXYZ")
    t.link(at, part.inputs[0])
    def maths(op, a, b):
        n = t.add("ShaderNodeMath", operation=op)
        for v, q in zip((a, b), n.inputs):
            t.links.new(v, q) if hasattr(v, "is_output") else setattr(q, "default_value", v)
        return n.outputs[0]
    board = maths("DIVIDE", part.outputs[1], pitch)
    seam = maths("LESS_THAN", maths("ABSOLUTE", maths("SUBTRACT", maths("FRACT", board, 0.0), 0.5), 0.0), 0.028)
    each = t.add("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    t.links.new(maths("FLOOR", maths("ADD", board, 0.5), 0.0), each.inputs["W"])
    long = t.add("ShaderNodeMapping")
    long.inputs["Scale"].default_value = (1.4, 46, 46)
    t.link(at, long.inputs[0])
    grain, trod = t.noise(long, 1.0, 5, 0.6), t.noise(at, 2.1, 4, 0.6)
    c = M.srgb(hexa)
    tone = t.mix(M.shade(c, 0.88), M.shade(c, 1.04), each.outputs[0])
    tone = t.mix(tone, M.srgb("a39479"), times(t, t.ramp(trod.outputs[0], 0.50, 0.70), t.ramp(grain.outputs[0], 0.40, 0.60), 0.85))
    tone = t.mix(tone, M.srgb("2b2620"), times(t, seam, 0.9))
    b = t.shader(None, 0.66)
    t.links.new(tone, b.inputs["Base Color"])
    t.link(t.bump(grain.outputs[0], 0.35, 0.0012), b.inputs["Normal"])
    return t.mat


def pole(name, hexa, way):
    """A pine trunk scraped round and oiled, gone grey in the sun, its grain running along it. way: which way the spar points."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    t = M.Tree(name)
    lie = t.add("ShaderNodeMapping")
    lie.inputs["Rotation"].default_value = Vector(way).rotation_difference(Vector((0, 0, 1))).to_euler()
    t.link(t.place(), lie.inputs[0])
    def lay(across, along):
        m = t.add("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (across, across, along)
        t.link(lie, m.inputs[0])
        return m
    c = M.srgb(hexa)
    figure, crack, cloud = t.noise(lay(38, 0.9), 1.0, 5, 0.6), t.noise(lay(120, 1.6), 1.0, 4, 0.6), t.noise(lay(2.5, 0.7), 1.0, 3)
    tone = t.mix(M.shade(c, 0.70), M.shade(c, 1.12), t.ramp(figure.outputs[0], 0.32, 0.68))
    tone = t.mix(tone, M.srgb("9a948a"), t.ramp(cloud.outputs[0], 0.45, 0.80))
    tone = t.mix(tone, M.shade(c, 0.34), t.ramp(crack.outputs[0], 0.68, 0.76))
    b = t.shader(None, 0.62)
    t.links.new(tone, b.inputs["Base Color"])
    t.link(t.bump(crack.outputs[0], 0.5, 0.0015), b.inputs["Normal"])
    return t.mat


def spar_of(long, rail, slung):
    """The two ends of the long spar, off the postcard, before it is set beside the mast."""
    if slung:
        return Vector((0.37 * long, 0, rail + 0.14 * long)), Vector((-0.68 * long, 0, rail + 1.27 * long))
    return Vector((0.185 * long, 0, rail + 0.055 * long)), Vector((-0.61 * long, 0, rail + 1.31 * long))


def tapered(s, a, b, radii, mat, sides=20):
    """A round spar whose thickness changes along it, closed at both ends."""
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    x = z.cross(Vector((0.3, 0.9, 0.2))).normalized()
    y = z.cross(x)
    rows = [(0.0, 1e-4)] + [(u, q) for u, q in radii] + [(1.0, 1e-4)]
    s.grid(np.array([[a.lerp(b, u) + (x * cos(2 * pi * k / sides) + y * sin(2 * pi * k / sides)) * q for k in range(sides + 1)] for u, q in rows]), mat)


def gathered(s, a, b, q, tie, r):
    """A sail drawn together along a spar and tied: soft folds that run with it, squeezed by a turn of line every so often."""
    a, b = Vector(a), Vector(b)
    far, z = (b - a).length, (b - a).normalized()
    x = z.cross(Vector((0.2, 1.0, 0.1))).normalized()
    y = z.cross(x)
    knots = max(2, round(far / tie))
    n, sides = knots * 12, 44
    f1, f2, f3 = (r.uniform(0, 2 * pi) for _ in range(3))
    fat = [r.uniform(0.82, 1.18) for _ in range(knots + 1)]
    rows = []
    for i in range(n + 1):
        u = i / n
        d = u * far
        near = abs((u * knots) - round(u * knots)) / knots * far                 # to the nearest tie
        w = q * np.interp(u * knots, range(knots + 1), fat) * (1 - 0.42 * np.exp(-(near / 0.055) ** 2)) * sqrt(max(0.02, 1 - (2 * u - 1) ** 8))
        row = []
        for k in range(sides + 1):
            t = 2 * pi * k / sides
            fold = 1 + 0.12 * sin(3 * t + 1.3 * d + f1) + 0.09 * sin(5 * t - 2.1 * d + f2) + 0.055 * sin(9 * t + 3.4 * d + f3)
            row.append(a.lerp(b, u) + (x * cos(t) + y * sin(t)) * (w * fold))
        rows.append(row)
    s.grid(np.array(rows), CLOTH)
    for k in range(1, knots):
        c, w = a.lerp(b, k / knots), q * fat[k] * 0.66
        loop = [c + (x * cos(t) + y * sin(t)) * w for t in np.linspace(0, 2 * pi, 17)]
        for u, v in zip(loop, loop[1:]):
            s.rod(u, v, 0.007, 0.007, ROPE, 6)


def rig(s, long, wide, rail, draft, sheer, width_at, slung, r):
    """Mast, long spar, the sail tied up and the standing lines. slung: the spar is a yard hung from the mast, otherwise a sprit that stands at its foot."""
    foot, thick = Vector((0.18 * long, 0, -draft * 0.5)), 0.0082 * long
    head = Vector((0.18 * long - (0.11 if slung else 0.02) * long, 0, rail + (0.86 if slung else 0.90) * long))
    tapered(s, foot, head, [(0, thick), (0.35, thick * 0.98), (0.8, thick * 0.80), (0.985, thick * 0.62), (0.99, thick * 0.70), (1.0, thick * 0.66)], MAST)
    deck = float(np.interp(foot.x, np.linspace(-long / 2, long / 2, len(sheer)), sheer)) - 0.10
    s.bar([(foot.x - 0.19, 0, deck + 0.045), (foot.x + 0.17, 0, deck + 0.045)], 0.34, 0.10, WOOD)                       # the block that holds it at the deck
    a, b = spar_of(long, rail, slung)
    side = Vector((0, thick * 0.9 + 0.0058 * long + (0.012 if slung else 0.0), 0))                                     # it lies against the mast, never in it
    a, b = a + side, b + side
    reach = (b - a).length
    tapered(s, a, b, [(0, 0.0038 * long), (0.2, 0.0056 * long), (0.4, 0.0060 * long), (0.75, 0.0046 * long), (1.0, 0.0026 * long)], YARD)
    line = lambda p, q, w=0.008, sag=0.0: [s.rod(u, v, w, w, ROPE, 6) for u, v in (lambda c: zip(c, c[1:]))([Vector(p).lerp(Vector(q), k / 8) - Vector((0, 0, sag * 4 * (k / 8) * (1 - k / 8))) for k in range(9)])]
    bow, stern = Vector((0.49 * long, 0, sheer[-1] + 0.02)), Vector((-0.47 * long, 0, sheer[0] + 0.02))
    top = foot.lerp(head, 0.97)
    if slung:
        # Slung by its halyard where it crosses the mast, with a parrel of rope round both. The sail is tied up under it.
        share = min(range(101), key=lambda k: abs(a.lerp(b, k / 100).x - foot.lerp(head, (a.lerp(b, k / 100).z - foot.z) / (head.z - foot.z)).x)) / 100
        cross = a.lerp(b, share)
        line(top + side, cross, 0.011)
        line(foot.lerp(head, 0.96) - side * 0.8, (foot.x - 0.10, -0.10 * wide, rail + 0.10), 0.009, 0.05)
        for k in (-0.03, 0.0, 0.03):
            c, w = cross - side * 0.5 + Vector((0, 0, k)), (thick * 1.25, thick * 0.9 + 0.0065 * long)
            loop = [c + Vector((w[0] * cos(t), w[1] * sin(t), 0)) for t in np.linspace(0, 2 * pi, 19)]
            for u, v in zip(loop, loop[1:]):
                s.rod(u, v, 0.009, 0.009, ROPE, 6)
        under = Vector((0, 0.03, -0.0075 * long))
        gathered(s, a.lerp(b, 0.06) + under, a.lerp(b, share - 0.045) + under, 0.0095 * long, 0.62, r)
        gathered(s, a.lerp(b, share + 0.02) + under, a.lerp(b, 0.93) + under, 0.0085 * long, 0.62, r)
        line(a, bow, 0.009)
    else:
        # The sprit stands in a loop of rope at the foot of the mast. The sail is drawn in to the mast and tied.
        for k in (0.0, 0.035):
            loop = [Vector((foot.x + (thick * 1.3) * cos(t), side.y * 0.5 + (thick + 0.012 * long * 0.6) * sin(t), a.z + 0.05 + k)) for t in np.linspace(0, 2 * pi, 19)]
            for u, v in zip(loop, loop[1:]):
                s.rod(u, v, 0.010, 0.010, ROPE, 6)
        ahead = Vector((thick * 1.9, -thick * 0.6, 0))
        gathered(s, foot.lerp(head, 0.30) + ahead, foot.lerp(head, 0.90) + ahead, 0.0135 * long, 0.55, r)
        line(top + side, a.lerp(b, 0.62), 0.009)                                                                        # the lift that holds the sprit up
    # The peak is held to both quarters, the mast to both sides and to the bow.
    for q in (1, -1):
        line(b - (b - a).normalized() * 0.12, (stern.x + 0.05 * long, q * width_at(-0.42 * long), sheer[0]), 0.007, 0.10)
        for at in (0.13, 0.05):
            line(top, (at * long, q * width_at(at * long) * 1.02, rail + 0.02), 0.009)
    line(top, bow, 0.010)
    print(f"RIG {long:.1f} m: mast {(head - foot).length:.1f} m, spar {reach:.1f} m", flush=True)


def build(name, long, wide, coat, decked=False, seed=1, stowed=False):
    """One boat, bow towards +x. The waterline is at z = 0. stowed: laid up ashore, with its oars and ropes taken out and its keel to be seen."""
    r, s = random.Random(seed), Shell()
    draft, rail = 0.11 * wide + 0.10, 0.30 * wide
    u = np.linspace(-1, 1, 41)
    x = u * long / 2
    half = wide / 2 * np.clip(1 - np.abs(u) ** 2.5, 0, 1) ** 0.72
    sheer = rail + np.where(u > 0, 0.30, 0.20) * wide * np.abs(u) ** 2.1
    keel = -draft + (sheer + draft) * 0.42 * np.abs(u) ** 7
    # One row of points runs along the painted waterline, so that the two colours meet in a clean line.
    line = np.clip((0.05 - keel) / (sheer - keel), 0, 1) ** (1 / 1.5)
    v = np.concatenate([np.linspace(0, 1, 6)[:, None] * line, line + np.linspace(0, 1, 13)[1:, None] * (1 - line)])

    def skin(inset):
        out = np.zeros((len(v), len(u), 3))
        for i, k in enumerate(v):
            fine = 1.0 - 0.45 * np.abs(u) ** 3    # rounder amidships, sharper at the ends
            y = np.clip(half - inset, 0, None) * np.sin(pi / 2 * k ** (0.62 / fine)) ** 0.9
            out[i] = np.stack([x * (1 - inset / long * 1.6), y, keel + inset + (sheer - keel - inset) * k ** 1.5], -1)
        return out
    shell = skin(0.0)

    def coat_at(i, j):
        return BOTTOM if i < 5 else TRIM if i >= len(v) - 3 else HULL
    mirror = np.array([1, -1, 1])
    s.grid(shell, coat_at, flip=True)
    s.grid(shell * mirror, coat_at)
    inner = skin(0.035)
    s.grid(inner, INSIDE)
    s.grid(inner * mirror, INSIDE, flip=True)
    edge = shell[-1]
    for side in (1, -1):
        s.bar(edge * [1, side, 1] + [0, 0, 0.012], 0.062, 0.034, WOOD)
        s.bar((edge * [1, side, 1] + np.array([0, side * 0.012, -0.085]))[2:-2], 0.030, 0.035, WOOD)
    # Posts at bow and stern stand up above the rail.
    for q in (1, -1):
        e = x[-1] * q
        top = sheer[-1 if q > 0 else 0]
        s.bar([(e - q * 0.16 * wide, 0, -draft * 0.9), (e - q * 0.02, 0, -draft * 0.2), (e + q * 0.03, 0, top * 0.5), (e + q * 0.045, 0, top + (0.24 if q > 0 else 0.12) * min(1.3, wide / 1.7))], 0.055, 0.085, WOOD, up=Vector((q, 0, 0)))
    floor = keel.min() + 0.13
    # The floorboards end where the hull closes in on them.
    room = np.array([np.interp(floor - 0.012, inner[:, i, 2], inner[:, i, 1], left=0.0) for i in range(len(u))])
    for k in range(-3, 4):
        fits = x[room > (abs(k) * 0.10 + 0.0425) * wide + 0.012]
        if len(fits) < 2:
            continue
        a, b = max(-0.36 * long, fits.min()), min(0.34 * long, fits.max())
        s.bar([(a, k * 0.10 * wide, floor), (b, k * 0.10 * wide, floor)], 0.085 * wide, 0.018, INSIDE)
    width_at = lambda at, z=0.0: float(np.interp(at, x, half)) * 0.93
    for q in np.linspace(-0.40, 0.40, 11):
        # Ribs.
        i = int(np.argmin(np.abs(u - q * 2)))
        for m in (np.array([1, 1, 1]), mirror):
            s.bar((inner[2:, i] * m), 0.028, 0.022, INSIDE, up=Vector((1, 0, 0)))
    if stowed:
        s.bar([(a, 0, b - 0.022) for a, b in zip(x[2:-2], keel[2:-2])], 0.045, 0.06, BOTTOM)
    if not decked:
        for q in (-0.30, -0.02, 0.24):
            at = q * long
            w = width_at(at)
            z = float(np.interp(at, x, sheer)) - 0.17
            s.bar([(at, -w, z), (at, w, z)], 0.24, 0.03, WOOD, up=Vector((0, 0, 1)))
        for side in () if stowed else (1, -1):
            y = side * 0.13 * wide
            a, b = Vector((-0.30 * long, y, rail - 0.10)), Vector((0.24 * long, y * 1.5, rail + 0.10))
            s.rod(a, b, 0.024, 0.020, WOOD)
            s.bar([b, b + (b - a).normalized() * 0.55], 0.12, 0.014, WOOD)
        # Coiled rope and a basket's worth of net in the bow.
        for k in range(0 if stowed else 5):
            c, q = Vector((0.36 * long, 0.02, floor + 0.05 + 0.028 * k)), 0.13 - 0.006 * k
            for i in range(14):
                a, b = 2 * pi * i / 14, 2 * pi * (i + 1) / 14
                s.rod(c + Vector((q * cos(a), q * sin(a), 0)), c + Vector((q * cos(b), q * sin(b), 0.003)), 0.014, 0.014, ROPE, 5)
    else:
        # Decks fore and aft with an open hold between, a mast with its sail furled, and a tiller.
        for a, b in ((-0.47, -0.22), (0.14, 0.47)):
            i = (u / 2 >= a) & (u / 2 <= b)
            z = sheer[i] - 0.10
            s.grid(np.stack([np.stack([x[i], k * half[i] * 0.97, z + 0.05 * wide * (1 - k * k) * 0.5], -1) for k in np.linspace(-1, 1, 13)]), DECK)
        for side in (1, -1):
            z = rail - 0.02
            s.bar([(-0.22 * long, side * 0.30 * wide, z), (0.14 * long, side * 0.30 * wide, z)], 0.05, 0.22, WOOD)
            i = (u / 2 >= -0.24) & (u / 2 <= 0.16)
            s.grid(np.stack([np.stack([x[i], np.full(i.sum(), side * 0.30 * wide), np.full(i.sum(), rail - 0.02)], -1), np.stack([x[i], side * half[i] * 0.97, sheer[i] - 0.10], -1)]), INSIDE, flip=side > 0)
        rig(s, long, wide, rail, draft, sheer, width_at, slung=long > 9, r=r)
        s.rod((-0.505 * long, 0, sheer[0] + 0.06), (-0.33 * long, 0.10, sheer[0] + 0.16), 0.030, 0.022, WOOD)
        s.bar([(-0.12 * long, 0, rail + 0.02), (0.04 * long, 0, rail + 0.02)], 0.42 * wide, 0.05, WOOD)
    hull, trim, bottom, inside = coat
    mats = [worn(f"Boat {name} hull", hull, grime=0.75), worn(f"Boat {name} trim", trim), worn(f"Boat {name} bottom", bottom, 0.7), worn(f"Boat {name} inside", inside, 0.6, "6d5a43"),
            worn(f"Boat {name} timber", "85694a", 0.62, "a99a80"), M.paint(f"Boat {name} rope", "a89878", 0.95), life.canvas("Boat sail", "d3c8ad"), M.paint(f"Boat {name} dark", "2a2622", 0.6)]
    if decked:
        a, b = spar_of(long, rail, long > 9)
        mats += [pole("Boat mast", "a88d68", (-0.06, 0, 1)), pole("Boat yard slung" if long > 9 else "Boat sprit", "a88d68", b - a), planks(f"Boat {name} deck", inside)]
    return s.make(f"Boat {name}", mats)


def rope(a, b, slack, mat, group, name="Mooring line"):
    """A line that hangs between two points."""
    a, b, s = Vector(a), Vector(b), Shell()
    p = [a.lerp(b, k / 14) - Vector((0, 0, slack * 4 * (k / 14) * (1 - k / 14))) for k in range(15)]
    for u, v in zip(p, p[1:]):
        s.rod(u, v, 0.012, 0.012, 0, 6)
    o = bpy.data.objects.new(name, s.make(name, [mat]))
    group.objects.link(o)


def ring(at, towards, group):
    """An iron ring let into the coping, lying over towards the boat."""
    s, (x, y, z) = Shell(), at
    u = Vector((towards[0] - x, towards[1] - y, 0)).normalized()
    n = Vector((-u.y, u.x, 0))
    eye = Vector((x, y, z)) - u * 0.075
    loop = [eye + u * 0.075 + (u * cos(t) + n * sin(t)) * 0.075 + Vector((0, 0, 0.012 * (1 - cos(t)) - 0.018)) for t in (2 * pi * k / 24 for k in range(25))]
    for a, b in zip(loop, loop[1:]):
        s.rod(a, b, 0.0085, 0.0085, 0, 6)
    s.rod(eye - Vector((0, 0, 0.06)), eye + Vector((0, 0, 0.004)), 0.014, 0.014, 0, 8)
    s.rod(eye - Vector((0, 0, 0.030)), eye - Vector((0, 0, 0.022)), 0.045, 0.045, 0, 12)
    o = bpy.data.objects.new("Mooring ring", s.make("Mooring ring", [M.paint("Mooring iron", "3f342c", 0.75)]))
    group.objects.link(o)


SORTS = [("varka", 4.6, 1.72, 0, False), ("skiff", 3.9, 1.50, 1, False), ("blue", 5.2, 1.85, 2, False), ("caique", 7.8, 2.65, 3, True), ("sakoleva", 9.6, 3.10, 0, True), ("ochre", 4.4, 1.62, 4, False)]


def ashore(name, group, x, y, z, way, long, wide, coat, over=False, lean=0.0):
    """Lay a small boat up on land, upright on its keel or, with over, turned bottom up on its rail. z is the ground, way where the bow points.

    It settles as a heavy thing does: it rolls and tips until its middle can sink no lower. lean only says which side it goes down on."""
    o = bpy.data.objects.new(f"Boat ashore {name}", build(name, long, wide, COATS[coat], False, 7, True))
    group.objects.link(o)
    p = np.array([v.co for v in o.data.vertices])
    lie = lambda tip, roll: Matrix.Rotation(tip, 4, "Y") @ Matrix.Rotation((pi if over else 0) + roll, 4, "X")

    def height(tip, roll):
        up = p @ np.array(lie(tip, roll))[2, :3]
        return up.mean() - up.min()
    tip, roll, step = 0.0, lean or 0.02, 0.08
    low = height(tip, roll)
    while step > 1e-4:
        for a, b in ((step, 0), (-step, 0), (0, step), (0, -step), (step, step), (-step, step), (step, -step), (-step, -step)):
            h = height(tip + a, roll + b)
            if h < low - 1e-7:
                low, tip, roll = h, tip + a, roll + b
                break
        else:
            step /= 2
    turn = Matrix.Rotation(way, 4, "Z") @ lie(tip, roll)
    foot = min((turn @ v.co).z for v in o.data.vertices)
    o.matrix_world = Matrix.Translation((x, y, z - foot)) @ turn
    return o


def fleet(places, sea, group, seed=9):
    """Moor boats at (sort, x, y, heading, [tie], [lip], ["ring"]). heading is the way the bow points, in radians. tie is where the line is made fast
    ashore, lip the point where it bends over the edge of the quay, and "ring" asks for an iron ring there to make it fast to."""
    r, made = random.Random(seed), {}
    line = M.paint("Mooring rope", "9c8c6c", 0.95)
    for sort, x, y, way, *tie in places:
        n, long, wide, coat, deck = next(q for q in SORTS if q[0] == sort)
        if n not in made:
            made[n] = build(n, long, wide, COATS[coat], deck, len(made) + 1)
        o = bpy.data.objects.new(f"Boat {n}", made[n])
        group.objects.link(o)
        o.matrix_world = Matrix.Translation((x, y, sea + r.uniform(-0.02, 0.02))) @ Matrix.Rotation(way, 4, "Z") @ Matrix.Rotation(r.gauss(0, 0.022), 4, "X") @ Matrix.Rotation(r.gauss(0, 0.010), 4, "Y")
        if tie:
            bow = o.matrix_world @ Vector((long * 0.49, 0, 0.45 * wide))
            end = tie[1] if len(tie) > 1 else tie[0]
            rope(bow, end, 0.25 + 0.05 * (Vector(end) - bow).length, line, group)
            if len(tie) > 1:
                rope(end, tie[0], 0.0, line, group)
            if len(tie) > 2:
                ring(tie[0], end, group)
    return len(places)
