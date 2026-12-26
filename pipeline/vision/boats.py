"""The small boats of the bay: rowing boats and double-ended caiques of the kind built across the Dodecanese.

They are drawn from the general type (full round ends, strong sheer, stem and stern posts that stand above the rail),
not from any one recorded boat. No photograph used here shows which boats lay at Portolago in 1938.

fleet() builds a few, afloat with the waterline at zero, and moors them where it is told.
"""

import random
from math import cos, pi, sin, sqrt

import bpy
import numpy as np
from mathutils import Matrix, Vector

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


HULL, TRIM, BOTTOM, INSIDE, WOOD, ROPE, CLOTH, DARK = range(8)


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
            s.grid(np.stack([np.stack([x[i], k * half[i] * 0.97, z + 0.05 * wide * (1 - k * k) * 0.5], -1) for k in np.linspace(-1, 1, 7)]), INSIDE)
        for side in (1, -1):
            z = rail - 0.02
            s.bar([(-0.22 * long, side * 0.30 * wide, z), (0.14 * long, side * 0.30 * wide, z)], 0.05, 0.22, WOOD)
            i = (u / 2 >= -0.24) & (u / 2 <= 0.16)
            s.grid(np.stack([np.stack([x[i], np.full(i.sum(), side * 0.30 * wide), np.full(i.sum(), rail - 0.02)], -1), np.stack([x[i], side * half[i] * 0.97, sheer[i] - 0.10], -1)]), INSIDE, flip=side > 0)
        foot = Vector((0.17 * long, 0, -draft * 0.5))
        head = foot + Vector((-0.03 * long, 0, 0.92 * long))
        s.rod(foot, head, 0.075, 0.045, WOOD, 12)
        a, b = Vector((-0.30 * long, 0.12, rail + 0.55)), Vector((0.40 * long, -0.05, rail + 1.55))
        s.rod(a, b, 0.045, 0.032, WOOD, 8)
        n = 26
        rolls = []
        for i in range(n + 1):
            p = a.lerp(b, 0.03 + 0.92 * i / n) - Vector((0, 0, 0.10))
            q = 0.085 * (1 + 0.28 * sin(i * 2.4) + 0.18 * r.uniform(-1, 1)) * sqrt(max(0.05, 1 - (2 * i / n - 1) ** 6))
            rolls.append([p + Vector((0, q * cos(2 * pi * k / 10), q * 1.15 * sin(2 * pi * k / 10))) for k in range(11)])
        s.grid(np.array(rolls), CLOTH)
        for side in (1, -1):
            s.rod(head - Vector((0, 0, 0.3)), (0.02 * long, side * width_at(0.02 * long), rail), 0.009, 0.009, ROPE, 5)
        s.rod(head - Vector((0, 0, 0.2)), (0.49 * long, 0, sheer[-1]), 0.009, 0.009, ROPE, 5)
        s.rod((-0.505 * long, 0, sheer[0] + 0.06), (-0.33 * long, 0.10, sheer[0] + 0.16), 0.030, 0.022, WOOD)
        s.bar([(-0.12 * long, 0, rail + 0.02), (0.04 * long, 0, rail + 0.02)], 0.42 * wide, 0.05, WOOD)
    hull, trim, bottom, inside = coat
    mats = [worn(f"Boat {name} hull", hull, grime=0.75), worn(f"Boat {name} trim", trim), worn(f"Boat {name} bottom", bottom, 0.7), worn(f"Boat {name} inside", inside, 0.6, "6d5a43"),
            worn(f"Boat {name} timber", "8a6440", 0.55, "a99a80"), M.paint(f"Boat {name} rope", "a89878", 0.95), M.paint(f"Boat {name} sail", "cfc3a6", 0.95), M.paint(f"Boat {name} dark", "2a2622", 0.6)]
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
