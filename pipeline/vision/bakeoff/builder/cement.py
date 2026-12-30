"""The builder's street: cement poured bay by bay, struck off with a board, broomed, and used for four years.

What wears a street is written into the mesh itself, a point every centimetre and a half: the lift of each bay, the arris of each joint with its chips,
the waves the board left, wheel tracks, tide lines of old puddles, dust along the kerb. The scans only give the grain below that.
Observed: pale roadway and paler kerb on the air photograph, cast in bays. Inferred: all the rest.
"""

import sys
from pathlib import Path as File

sys.path[:0] = [str(File(__file__).resolve().parents[2])]
import bpy
import numpy as np

import materials as M

X0, X1, STEP = -9.0, 9.0, 0.0150
GAP = 0.0055                      # half the width of a joint
CLOSE = (0.0, 0.0030, 0.0054, 0.0058, 0.0085, 0.0125, 0.020, 0.030)


# ---- numbers -----------------------------------------------------------------------------------------------------------------
def noise(x, y, size, seed, octaves=4, rough=0.55):
    """Smooth noise, about -1 to 1. size is the breadth of its largest lumps in metres."""
    out, amp, total = np.zeros(np.broadcast(x, y).shape), 1.0, 0.0
    for k in range(octaves):
        g = np.random.default_rng(seed * 97 + k).uniform(-1, 1, (256, 256))
        u, v = x / size * 2 ** k + 17.3 * k + seed, y / size * 2 ** k - 9.1 * k + 3 * seed
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        w = lambda p, q: g[(i + p) % 256, (j + q) % 256]
        out += amp * ((w(0, 0) * (1 - a) + w(1, 0) * a) * (1 - b) + (w(0, 1) * (1 - a) + w(1, 1) * a) * b)
        total += amp * amp
        amp *= rough
    return out / (total ** 0.5 * 0.55)


def ease(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def axis(lo, hi, marks):
    """Lines of the grid: even, and gathered close at each joint."""
    base = np.linspace(lo, hi, round((hi - lo) / STEP) + 1)
    near = [m + s * d for m in marks for d in CLOSE for s in (1, -1)]
    if len(marks):
        base = base[np.abs(base[:, None] - np.array(marks)[None]).min(1) > 0.036]
    return np.unique(np.round(np.concatenate([base, [p for p in near if lo <= p <= hi]]), 6))


def joints(x, y, across, along, seed, arris=0.009, chip=0.012):
    """Depth below the face of the bays, how much is joint, and how near, for joints at x in across and y in along."""
    deep, tar, near = np.zeros(x.shape), np.zeros(x.shape), np.full(x.shape, 9.0)
    for k, (line, s, t) in enumerate([(m, x, y) for m in across] + [(m, y, x) for m in along]):
        d = np.abs(s - line)
        close = d < 0.09
        dd, tt = d[close], t[close]
        side = np.where(s[close] > line, 1, 2)
        # The edge was run round with a tool. Since then stones and iron tyres have knocked pieces out of it.
        r = np.clip((dd - GAP) / arris, 0, 1)
        drop = arris * (1 - np.sqrt(np.clip(1 - (1 - r) ** 2, 0, 1))) * (dd > GAP)
        bite = np.maximum(noise(tt, side * 3.7 + k, 0.16, seed + 5, 4, 0.7) - 1.05, 0) * 0.055 + 0.0018 * np.abs(noise(tt, side * 1.3 + k, 0.02, seed + 6, 2))
        drop = np.maximum(drop, chip * np.clip(1 - (dd - GAP) / (bite + 1e-4), 0, 1) ** 0.6)
        fill = 0.0035 + 0.0045 * ease(noise(tt, np.full(tt.shape, k * 2.0), 0.7, seed + 7), -0.6, 1.0)
        inside = dd <= GAP
        drop = np.where(inside, np.maximum(fill, 0), drop)
        deep[close] = np.maximum(deep[close], drop)
        # The bitumen was poured from a can and ran over here and there.
        over = 0.0016 + 0.009 * np.maximum(noise(tt, side * 2.0 + k, 0.35, seed + 8, 3) - 0.6, 0)
        tar[close] = np.maximum(tar[close], np.where(inside, 1.0, np.clip(1.4 - (dd - GAP) / over, 0, 1)))
        near = np.minimum(near, d)
    return deep, tar, near


# ---- meshes ------------------------------------------------------------------------------------------------------------------
def sheet(name, x, y, z, mat, **values):
    """A grid of points as one smooth mesh. values are numbers for every point, which the material reads by name."""
    n, m = x.shape
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * m)
    me.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel())
    i = np.arange(n * m).reshape(n, m)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me.loops.add(q.size)
    me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
    me.polygons.add(len(q))
    me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
    for key, v in values.items():
        me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", np.broadcast_to(v, x.shape).astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.materials.append(mat)
    return bpy.data.objects.new(name, me)


def soup(name, verts, faces, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", np.full(len(faces), smooth))
    me.materials.append(mat)
    return bpy.data.objects.new(name, me)


# ---- looks -------------------------------------------------------------------------------------------------------------------
def look(name, fine, coarse, hexa, keep, rough, grain, broom=0.0):
    """One cement. Read from the mesh: tone (light and dark), sand (dust), lime (whitewash), tar, bare (skin worn off the stones), slick (polished)."""
    t = M.Tree(name)
    at = t.place()
    read = lambda key: t.add("ShaderNodeAttribute", attribute_name=key).outputs["Fac"]

    def sums(op, a, b):
        n = t.add("ShaderNodeMath", operation=op)
        for k, v in enumerate((a, b)):
            if hasattr(v, "is_output"):
                t.links.new(v, n.inputs[k])
            else:
                n.inputs[k].default_value = v
        return n.outputs[0]

    a, b = t.scan(fine), t.scan(coarse, turn=0.6)
    speck, mote = t.noise(at, 46.0, 3, 0.6), t.noise(at, 210.0, 2, 0.5)
    # Where the skin of fine cement is gone, the sand and small stones of the mix show.
    worn = t.ramp(sums("ADD", read("bare"), sums("MULTIPLY", sums("SUBTRACT", speck.outputs[0], 0.5), 0.9)), 0.35, 0.65)
    c = t.mix(t.tinted(fine, M.srgb(hexa), keep, a[0]), t.tinted(coarse, M.shade(M.srgb(hexa), 0.93), 1.15, b[0]), worn)
    c = t.mix(c, t.mix((0.93, 0.925, 0.91, 1), (1.06, 1.06, 1.055, 1), mote.outputs[0]), 1.0, "MULTIPLY")
    # Tone moves the colour as well: dark cement is greyer, pale cement warmer.
    tone = read("tone")
    c = t.mix(c, t.mix((0.45, 0.455, 0.46, 1), (1.55, 1.53, 1.48, 1), sums("DIVIDE", sums("SUBTRACT", tone, 0.45), 1.1)), 1.0, "MULTIPLY")
    grit = sums("MULTIPLY", sums("SUBTRACT", speck.outputs[0], 0.5), 1.1)
    c = t.mix(c, M.srgb("d9d3c5"), t.ramp(sums("ADD", read("lime"), grit), 0.42, 0.62))
    dust = t.ramp(sums("ADD", read("sand"), sums("MULTIPLY", grit, 0.8)), 0.30, 0.95)
    tar = t.ramp(sums("ADD", read("tar"), sums("MULTIPLY", grit, 0.5)), 0.45, 0.60)
    c = t.mix(c, t.mix((0.050, 0.047, 0.043, 1), (0.150, 0.139, 0.121, 1), speck.outputs[0]), sums("MULTIPLY", tar, 0.9))
    c = t.mix(c, t.mix(M.srgb("a8977a"), M.srgb("bbab8f"), mote.outputs[0]), sums("MULTIPLY", dust, 0.88))
    s = t.shader(None, rough)
    t.links.new(c, s.inputs["Base Color"])
    dull = t.mix((rough + 0.05,) * 3 + (1,), (rough - 0.24,) * 3 + (1,), read("slick"))
    dull = t.mix(dull, (0.62, 0.62, 0.62, 1), tar)
    t.links.new(t.mix(dull, (0.95, 0.95, 0.95, 1), dust), s.inputs["Roughness"])
    # The broom was drawn across the street, from kerb to crown, and left fine furrows. Tyres have rubbed them down.
    high = t.mix(a[2], b[2], worn)
    base = t.bump(high, 0.75, grain)
    if broom:
        m = t.add("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (150.0, 5.0, 5.0)
        bent = t.add("ShaderNodeVectorMath", operation="ADD")
        t.link(at, bent.inputs[0])
        t.links.new(t.mix((0, 0, 0, 1), t.noise(at, 1.3, 3).outputs[1], 0.10), bent.inputs[1])
        t.link(bent, m.inputs[0])
        base = t.bump(t.noise(m, 1.0, 3, 0.6).outputs[0], broom, 0.0016, base)
    t.link(base, s.inputs["Normal"])
    return t.mat


def tones(x, y, bay, seed, spread=0.10):
    """Light and dark that belong to the pour: each bay from another barrow, clouds of damp, tide lines, water that ran to the gutter."""
    of = np.random.default_rng(seed).uniform(-1, 1, 4096)
    t = 1 + spread * of[bay % 4096] + 0.035 * of[(bay * 7 + 11) % 4096] * np.sin(x * 2.1 + of[(bay * 3) % 4096] * 6)
    t *= 1 + 0.045 * noise(x, y, 1.7, seed + 1, 5, 0.62) + 0.020 * noise(x, y, 0.16, seed + 2, 4, 0.7)
    pool = noise(x, y, 1.25, seed + 3, 4, 0.5) + 0.25 * of[(bay * 5 + 3) % 4096]
    for edge, k in ((0.62, 0.085), (0.80, 0.05), (1.02, 0.06)):
        t *= 1 - k * np.exp(-((pool - edge) / 0.030) ** 2)
    return t * (1 - 0.035 * ease(pool, 0.62, 0.75))


# ---- the three parts ---------------------------------------------------------------------------------------------------------
def roadway(mat):
    rnd = np.random.default_rng(5)
    cuts, x = [], X0 + 1.7
    while x < X1 - 0.8:
        cuts.append(round(x, 3))
        x += rnd.uniform(3.4, 4.3)
    mid = -2.46
    xs, ys = axis(X0, X1, cuts), axis(-5.0, 0.0, [mid])
    x, y = np.meshgrid(xs, ys, indexing="ij")
    bay = np.searchsorted(cuts, x) + 40 * (y > mid)
    of = rnd.uniform(-1, 1, (3, 80))
    # Every other bay was poured first, and the ones between struck off against them a week later. They never meet quite level.
    z = 0.0016 * of[0][bay] + 0.0006 * of[1][bay] * (x - 0.5) + 0.0009 * of[2][bay] * (y + 2.5)
    z -= 0.010 * ease(y, -1.1, -0.05)                                    # it falls to the gutter
    z += 0.0016 * noise(x, y, 0.9, 11, 3)
    # The board was sawn from side to side as it was drawn along, and left low waves at uneven distances.
    s = x + 0.030 * noise(x * 0.3, y, 0.8, 12, 3) + 0.05 * ((y - mid * np.where(y > mid, 0.5, 1.5)) / 1.3) ** 2 * of[1][bay]
    strength = ease(noise(x, y, 1.1, 13, 3), -0.6, 1.0)
    waves = strength * (np.sin(s * 71 + 3 * of[2][bay]) + 0.7 * np.sin(s * 44 + 1.7) + 0.5 * noise(s, y * 0.12, 0.06, 14, 2))
    z += 0.00042 * waves
    deep, tar, near = joints(x, y, cuts, [mid], 21)
    z -= deep
    # Wheels keep to the same two lines, a little left of the middle.
    line = 0.10 * noise(x, x * 0, 4.0, 31, 2)
    track = sum(np.exp(-np.abs((y - m - line) / 0.17) ** 2.6) for m in (-3.18, -1.86))
    track *= 0.55 + 0.45 * ease(noise(x, y, 0.8, 32, 4), -0.8, 0.7)
    tone = tones(x, y, bay, 41) * (1 - 0.13 * track)
    tone *= 1 + 0.012 * waves * (1 - track)
    tone *= 1 - 0.20 * ease(noise(x, y, 0.045, 33, 2), 1.25, 1.9) * np.exp(-((y + 2.52) / 0.34) ** 2) * 1.6     # drips of oil between the wheels
    tone *= 1 - 0.09 * np.exp(-(np.maximum(near - GAP, 0) / 0.020))                                               # damp and dirt at the joints
    tone *= 1 - 0.06 * ease(y, -0.9, -0.1)
    # Sand blows across the street and stops at the kerb.
    gutter = np.exp(y / (0.16 + 0.05 * noise(x, x * 0, 0.7, 34, 3))) * (0.70 + 0.50 * noise(x, y, 0.30, 35, 4))
    low = 0.30 * ease(noise(x, y, 0.55, 36, 5, 0.65), 0.55, 1.6) + 0.55 * np.exp(-(near / 0.007)) * ease(noise(x, y, 0.4, 37), -0.3, 0.8)
    sand = np.clip(gutter + low - 0.35 * track, 0, 1.2)
    z += 0.0060 * np.clip(gutter, 0, 1) ** 1.6 * (0.6 + 0.4 * noise(x, y, 0.07, 38, 3))
    lime = 0.62 * np.exp((y + 0.02) / 0.05) * ease(noise(x, y, 0.09, 39, 3, 0.7), 0.7, 1.5)                        # splashes of whitewash
    bare = np.clip(0.26 + 0.17 * noise(x, y, 0.5, 40, 5, 0.65) + 0.16 * track + 0.35 * np.exp(-near / 0.02), 0, 1)
    x = x + 0.0035 * noise(y, y * 0, 0.6, 42, 3) * np.exp(-(np.abs(x[..., None] - np.array(cuts)).min(-1) / 0.15) ** 2)
    return sheet("Roadway", x, y, z, mat, tone=tone, sand=sand, lime=lime, tar=tar * 1.0, bare=bare, slick=track * 0.7), (xs, ys, z, cuts, mid)


def footpath(mat):
    rnd = np.random.default_rng(8)
    cuts, x = [], X0 + 0.55
    while x < X1 - 0.3:
        cuts.append(round(x, 3))
        x += rnd.uniform(1.13, 1.18)
    long = [1.46]
    xs, ys = axis(X0, X1, cuts), axis(0.302, 2.62, long)
    x, y = np.meshgrid(xs, ys, indexing="ij")
    bay = np.searchsorted(cuts, x) + 40 * (y > long[0])
    pour = np.searchsorted(cuts[1::3], x)                               # three squares to a pour
    of = rnd.uniform(-1, 1, (3, 90))
    z = 0.14 + 0.0012 * of[0][pour] + 0.0010 * noise(x, y, 0.8, 51, 3) + 0.006 * (y - 0.3)
    dx = np.abs(x[..., None] - np.array(cuts)).min(-1)
    near = np.minimum(dx, np.abs(y - long[0]))
    # Lines struck with a jointing iron: a round groove, and a smooth band on each side where its plate slid.
    groove = 0.0055 * np.sqrt(np.clip(1 - (near / 0.0062) ** 2, 0, 1)) - 0.0008 * np.exp(-((near - 0.010) / 0.004) ** 2)
    z -= groove
    band = 1 - ease(near, 0.034, 0.046)
    z -= 0.0005 * band
    swirl = noise(x + 0.25 * noise(x, y, 0.5, 52, 2), y * 2.2, 0.20, 53, 3)                                         # the sweep of the steel trowel
    z += 0.00022 * swirl * (1 - band)
    tone = tones(x, y, pour * 17 + 3, 61, 0.055) * (1 + 0.012 * of[1][bay]) * (1 + 0.018 * swirl * (1 - band)) * (1 - 0.045 * band)
    walk = np.exp(-((y - 1.25 - 0.12 * noise(x, x * 0, 3.0, 54, 2)) / 0.55) ** 2)
    tone *= 1 - 0.055 * walk * (0.7 + 0.3 * noise(x, y, 0.5, 55, 4))
    foot = np.exp(-(2.60 - y) / 0.07)
    sand = np.clip(foot * (0.75 + 0.45 * noise(x, y, 0.35, 56, 4)) + 0.75 * np.exp(-(near / 0.0050) ** 2) + 0.24 * ease(noise(x, y, 0.6, 57, 5, 0.65), 0.7, 1.7)
                   + 0.5 * np.exp(-(y - 0.302) / 0.012), 0, 1.2)
    z += 0.004 * np.clip(foot * (0.75 + 0.45 * noise(x, y, 0.35, 56, 4)), 0, 1)
    bare = np.clip(0.16 + 0.15 * noise(x, y, 0.4, 58, 5, 0.65) - 0.10 * band, 0, 1)
    return sheet("Footpath", x, y, z, mat, tone=tone, sand=sand, lime=0.0 * x, tar=0.0 * x, bare=bare, slick=0.35 * walk + 0.25 * band)


def kerb(mat):
    """Cast in lengths of a metre, limewashed each spring, and knocked about."""
    cuts = [X0 + 0.37 + k * 1.0 for k in range(18)]
    xs = axis(X0, X1, cuts)
    r = 0.016
    arc = [(r - r * np.cos(a) + 0.004, 0.14 - r + r * np.sin(a)) for a in np.linspace(0, np.pi / 2, 9)]
    side = [(0.004 * ease(z, -0.02, 0.12) * 1.0, z) for z in np.concatenate([[-0.045, -0.02, -0.008], np.linspace(0.0, 0.14 - r - 0.006, 11)])]
    top = [(y, 0.14) for y in np.concatenate([np.linspace(r + 0.012, 0.286, 20), [0.292, 0.297, 0.3005]])]
    line = np.array(side + arc + top)
    line[-1, 1], line[-2, 1] = 0.128, 0.137
    way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    n = np.gradient(line, way, axis=0)
    n = np.stack([-n[:, 1], n[:, 0]], 1)
    n /= np.hypot(*n.T)[:, None]
    x, s = np.meshgrid(xs, way, indexing="ij")
    bay = np.searchsorted(cuts, x)
    of = np.random.default_rng(9).uniform(-1, 1, (4, 40))
    deep, _, near = joints(x, s, cuts, [], 71, arris=0.006, chip=0.010)
    edge = way[len(side) + 4]                                           # the arris
    corner = np.exp(-((s - edge) / 0.012) ** 2)
    bite = np.maximum(noise(x, s * 0.4, 0.11, 72, 5, 0.7) - 0.95, 0)
    knocked = np.clip(bite * 3.0, 0, 1) * np.exp(-((s - edge) / 0.026) ** 2)
    out = -deep - 0.011 * knocked + 0.0011 * noise(x, s, 0.10, 73, 4, 0.6) - 0.0016 * corner * (0.6 + 0.4 * noise(x, s, 0.3, 74))
    y, z = line[:, 0][None] + n[:, 0][None] * out, line[:, 1][None] + n[:, 1][None] * out
    y = y + 0.0022 * of[0][bay] + 0.0016 * of[1][bay] * (x % 1.0 - 0.5)
    z = z + (0.0018 * of[2][bay] + 0.0014 * of[3][bay] * (x % 1.0 - 0.5)) * (s > way[4])
    # The wash wears off where boots step and where wheels rub, and comes away in flakes near the ground.
    worn = 0.80 * np.exp(-((s - edge - 0.010) / 0.022) ** 2) + 0.42 * np.exp(-((s - edge - 0.14) / 0.09) ** 2) + 0.62 * np.exp(-(s - way[3]) / 0.022)
    wash = 0.98 + 0.24 * noise(x, s, 0.23, 75, 5, 0.68) + 0.10 * of[1][bay] - worn - 1.2 * knocked - 1.0 * np.exp(-(near / 0.006))
    dirt = 0.75 * np.exp(-np.maximum(s - way[3], 0) / 0.020) * (0.8 + 0.4 * noise(x, s, 0.2, 76, 3)) + 0.7 * np.exp(-(near / 0.005)) + 0.8 * np.exp(-(way[-1] - s) / 0.006)
    runs = noise(x, s * 0.15, 0.05, 77, 4, 0.65)
    tone = tones(x, s, bay * 13, 78, 0.05) * (1 - 0.06 * ease(runs, 0.6, 1.4))
    return sheet("Kerb", x, y, z, mat, tone=tone, sand=np.clip(dirt, 0, 1.1), lime=np.clip(wash, 0, 1), tar=0.0 * x, bare=np.clip(0.30 + 0.5 * knocked + 0.3 * corner, 0, 1), slick=0.3 * corner)


def cracks(road, mat):
    """A few cracks that started at a corner of a bay and wandered across it."""
    xs, ys, z, cuts, mid = road
    rnd = np.random.default_rng(15)
    V, F = [], []

    def ground(x, y):
        return z[min(np.searchsorted(xs, x), len(xs) - 1), min(np.searchsorted(ys, y), len(ys) - 1)]

    def run(x, y, way, long, wide):
        pts, s = [], 0.0
        while s < long and -4.98 < y < -0.02 and X0 < x < X1:
            pts.append((x, y, wide * (0.35 + 0.65 * abs(np.sin(s * 9 + wide * 4000))) * min(1, (long - s) / 0.5 + 0.1)))
            way += rnd.normal(0, 0.20) - 0.04 * np.sin(s * 3)
            d = rnd.uniform(0.012, 0.035)
            x, y, s = x + d * np.cos(way), y + d * np.sin(way), s + d
            if rnd.random() < 0.006 and long > 0.8:
                run(x, y, way + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1), (long - s) * 0.5, wide * 0.6)
        if len(pts) < 5:
            return
        p = np.array(pts)
        t = np.gradient(p[:, :2], axis=0)
        t /= np.hypot(*t.T)[:, None] + 1e-9
        k = len(V)
        for (px, py, w), (tx, ty) in zip(p, t):
            for side in (-1, 1):
                a, b = px - side * ty * w / 2, py + side * tx * w / 2
                V.append((a, b, ground(a, b) + 0.0005))
        F.extend((k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(len(p) - 1))

    run(cuts[1], mid, 0.9, 2.6, 0.0022)
    run(cuts[2], mid - 0.1, -2.2, 1.9, 0.0017)
    run(cuts[0] + 1.6, -4.98, 1.5, 2.4, 0.0020)
    run(cuts[3] - 0.9, -0.05, -1.7, 2.2, 0.0024)
    return soup("Cracks", V, F, mat)


def litter(road, mats):
    """What the wind leaves along a kerb: grit, a few gum leaves, straw, and grass in two of the joints."""
    xs, ys, z, _, _ = road
    r = np.random.default_rng(23)
    ground = lambda x, y: z[np.clip(np.searchsorted(xs, x), 0, len(xs) - 1), np.clip(np.searchsorted(ys, y), 0, len(ys) - 1)]
    ico = np.array([(0, -0.526, 0.851), (0, 0.526, 0.851), (0, 0.526, -0.851), (0, -0.526, -0.851), (0.526, 0.851, 0), (-0.526, 0.851, 0), (-0.526, -0.851, 0), (0.526, -0.851, 0),
                    (0.851, 0, 0.526), (0.851, 0, -0.526), (-0.851, 0, -0.526), (-0.851, 0, 0.526)])
    tri = [(0, 8, 1), (0, 1, 11), (0, 11, 6), (0, 6, 7), (0, 7, 8), (1, 8, 4), (1, 4, 5), (1, 5, 11), (2, 3, 10), (2, 10, 5), (2, 5, 4), (2, 4, 9), (2, 9, 3), (3, 9, 7), (3, 7, 6), (3, 6, 10), (4, 8, 9),
           (5, 10, 11), (6, 11, 10), (7, 9, 8)]
    out = []
    n = 5200
    x = r.uniform(X0, X1, n)
    y = np.where(r.random(n) < 0.80, -r.exponential(0.085, n) - 0.006, -r.uniform(0, 5, n))
    keep = noise(x, y, 0.5, 24, 3) > r.uniform(-1.6, 0.9, n)
    x, y = x[keep], np.maximum(y[keep], -4.95)
    size = np.clip(r.lognormal(np.log(0.0022), 0.55, len(x)), 0.0010, 0.011)
    for k, mat in enumerate((mats["grit"], mats["grit dark"])):
        pick = np.arange(len(x)) % 5 // 4 == k
        a, b, s = x[pick], y[pick], size[pick]
        v = ico[None] * r.uniform(0.55, 1.25, (len(a), 12, 1)) * s[:, None, None] * r.uniform(0.6, 1.3, (len(a), 1, 3)) * (1, 1, 0.75)
        v = v + np.stack([a, b, ground(a, b) + 0.35 * s], -1)[:, None]
        out.append(soup("Grit", v.reshape(-1, 3), [tuple(12 * i + q for q in f) for i in range(len(a)) for f in tri], mat, False))
    V, F = [], []
    for _ in range(46):                                                  # gum leaves, narrow and curled, brown on one side
        cx, cy = r.uniform(X0, X1), -abs(r.normal(0.02, 0.10)) - 0.012
        if r.random() < 0.18:
            cy = -r.uniform(0.3, 4.6)
        long, wide, way, bend, curl = r.uniform(0.07, 0.15), r.uniform(0.009, 0.016), r.normal(0, 0.7) + (np.pi if r.random() < 0.5 else 0), r.uniform(-0.5, 0.5), r.uniform(0.3, 1.2)
        k, h = len(V), ground(np.array([cx]), np.array([cy]))[0]
        for i in range(9):
            u = i / 8
            w = wide * np.sin(np.pi * min(u * 1.25, 1) ** 0.8 if u < 0.8 else np.pi * 0.98) * (1 if u < 0.05 else 1) * (1 - u) ** 0.45 + 0.0006
            a = way + bend * u
            px, py = cx + long * (u - 0.5) * np.cos(a), cy + long * (u - 0.5) * np.sin(a)
            lift = 0.003 + 0.018 * curl * (u - 0.45) ** 2 * 2
            for side in (-1, 0, 1):
                V.append((px - side * w * np.sin(a), min(py + side * w * np.cos(a), -0.003), h + lift + abs(side) * 0.004 * curl))
        F += [(k + 3 * i + j, k + 3 * i + j + 1, k + 3 * i + j + 4, k + 3 * i + j + 3) for i in range(8) for j in range(2)]
    out.append(soup("Gum leaves", V, F, mats["leaf"]))
    V, F = [], []
    for cx, cy, cz, count in ((-4.05, 0.302, 0.135, 46), (0.86, -0.006, -0.004, 60), (1.02, -0.004, -0.004, 26), (5.6, 0.302, 0.135, 38), (-1.35, 2.59, 0.150, 70), (3.9, 2.59, 0.150, 52), (-6.6, -0.005, -0.004, 34)):
        for _ in range(count):
            a, tall, lean, w = r.uniform(0, 2 * np.pi), r.uniform(0.02, 0.085), r.uniform(0.1, 0.9), r.uniform(0.0009, 0.0018)
            px, py = cx + r.normal(0, 0.030), cy - abs(r.normal(0, 0.004))
            k = len(V)
            for i in range(5):
                u = i / 4
                d = tall * lean * u ** 1.7
                q = (px + np.cos(a) * d, py - abs(np.sin(a)) * d, cz + tall * u * (1 - 0.35 * lean * u))
                e = w * (1 - u) + 0.0001
                V += [(q[0] - np.sin(a) * e, q[1], q[2]), (q[0] + np.sin(a) * e, q[1] + np.cos(a) * e, q[2])]
            F += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(4)]
    out.append(soup("Grass in the joints", V, F, mats["grass"]))
    return out


def build():
    road = look("Road cement", "gravel_concrete_04", "gravel_concrete", "9d9587", 0.70, 0.86, 0.0035, broom=0.30)
    walk = look("Path cement", "granular_concrete", "gravel_concrete_04", "b0a899", 0.60, 0.80, 0.0020)
    edge = look("Edge cement", "gravel_concrete", "gravel_concrete_04", "aaa292", 0.60, 0.84, 0.0030)
    mats = {"grit": M.stone("Pale grit", "b9ab93", "8f8370"), "grit dark": M.stone("Dark grit", "7d766b", "57524a"), "leaf": M.paint("Dry gum leaf", "8a6e4e", 0.7), "grass": M.paint("Joint grass", "6f7a3c", 0.6),
            "crack": M.paint("Crack", "4a453d", 0.95)}
    o, ground = roadway(road)
    return [o, kerb(edge), footpath(walk), cracks(ground, mats["crack"]), *litter(ground, mats)]
