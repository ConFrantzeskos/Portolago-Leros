"""The fittings of a gymnasium of the 1930s: the horse, the mat, medicine balls, clubs, ropes, rings and wall bars.

Sources
* The Casa del Balilla had a gymnasium as its largest room, in Portolago as elsewhere. The apparatus is that of every Italian school hall of the time:
  spalliere, cavallo con maniglie, funi, anelli, palle mediche, clave.
* No photograph of the inside of this hall is known.
Inferred: every object here, its make and its place. Nothing carries an emblem.

Each function returns one object, standing on z = 0, long side along x. They are set down with arredi.Room.
"""
from math import cos, pi, sin

import numpy as np

import arredi
import life
import materials as M
from life import Kit, pick

def oak(upright=False):
    return pick("Gym oak upright", lambda f: M.timber(f, "a67c4c", 0.40, 0.0, True)) if upright else arredi.oak()


def ash(upright=False):
    return pick("Gym ash upright" if upright else "Gym ash", lambda f: M.timber(f, "c39a63", 0.42, 0.0, upright, None if upright else "x"))


def floor(name="Gym floor", hexa="a8794a"):
    """Tongue-and-groove boards nine centimetres wide, laid along x, varnished, and dulled and scratched where children run."""
    t = M.Tree(name)
    at, c = t.place(), M.srgb(hexa)
    lay = t.add("ShaderNodeTexBrick", offset=0.37, offset_frequency=3, squash=1.0)
    t.link(at, lay.inputs["Vector"])
    for key, v in dict(Scale=1.0, Bias=0.0).items():
        lay.inputs[key].default_value = v
    lay.inputs["Color1"].default_value, lay.inputs["Color2"].default_value, lay.inputs["Mortar"].default_value = (0, 0, 0, 1), (1, 1, 1, 1), (0.5, 0.5, 0.5, 1)
    lay.inputs["Mortar Size"].default_value, lay.inputs["Mortar Smooth"].default_value = 0.0011, 0.6
    lay.inputs["Brick Width"].default_value, lay.inputs["Row Height"].default_value = 2.7, 0.088
    own = lay.outputs["Color"]
    # Grain: long along the board, and shifted from one board to the next.
    split, shift, join = t.add("ShaderNodeSeparateXYZ"), t.add("ShaderNodeMath", operation="MULTIPLY"), t.add("ShaderNodeCombineXYZ")
    t.link(at, split.inputs[0])
    t.links.new(own, shift.inputs[0])
    shift.inputs[1].default_value = 57.0
    for i, k in ((0, 1.3), (1, 46.0)):
        m = t.add("ShaderNodeMath", operation="MULTIPLY")
        t.links.new(split.outputs[i], m.inputs[0])
        m.inputs[1].default_value = k
        t.link(m, join.inputs[i])
    t.link(shift, join.inputs[2])
    rings, pores = t.noise(join, 1.0, 4, 0.6), t.noise(join, 7.5, 3, 0.65)
    colour = t.mix(M.shade(c, 0.80), M.shade(c, 1.10), t.ramp(rings.outputs[0], 0.30, 0.70))
    colour = t.mix(colour, M.shade(c, 0.62), t.ramp(pores.outputs[0], 0.60, 0.92))
    colour = t.mix(colour, t.mix((0.80, 0.77, 0.74, 1), (1.14, 1.12, 1.08, 1), own), 1.0, "MULTIPLY")
    wide, fine = t.noise(at, 0.45, 2, 0.5), t.noise(at, 14, 5, 0.7)
    worn = t.ramp(wide.outputs[0], 0.34, 0.72)
    colour = t.mix(colour, t.mix(colour, (0.42, 0.34, 0.25, 1), 0.14), worn)
    colour = t.mix(colour, (0.030, 0.020, 0.013, 1), lay.outputs["Fac"])
    s = t.shader(None, 0.3)
    t.links.new(colour, s.inputs["Base Color"])
    dull = t.mix(t.mix((0.285,) * 3 + (1,), (0.33,) * 3 + (1,), fine.outputs[0]), t.mix((0.34,) * 3 + (1,), (0.48,) * 3 + (1,), fine.outputs[0]), worn)     # never across 0.274: see standards/materials.md
    t.links.new(dull, s.inputs["Roughness"])
    low = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    t.links.new(lay.outputs["Fac"], low.inputs[0])
    t.links.new(rings.outputs[0], low.inputs[2])
    low.inputs[1].default_value = -3.0
    t.link(t.bump(low.outputs[0], 0.22, 0.0009), s.inputs["Normal"])
    return t.mat


def worn_hide(name, hexa, rubbed):
    """Saddle leather that has been slid over for years: rubbed pale on top, dark in its grain and seams."""
    def make(full):
        t = M.Tree(full)
        at, c, p = t.place(), M.srgb(hexa), M.srgb(rubbed)
        cloud, fine, grain = t.noise(at, 6, 6, 0.65), t.noise(at, 60, 5, 0.7), t.add("ShaderNodeTexVoronoi", feature="F1")
        t.link(at, grain.inputs["Vector"])
        grain.inputs["Scale"].default_value = 520
        g = t.add("ShaderNodeNewGeometry")
        z = t.add("ShaderNodeSeparateXYZ")
        t.link(g, z.inputs[0], "Normal")
        up = t.add("ShaderNodeMapRange")
        for k, v in enumerate((0.55, 1.05, 0.0, 0.75)):
            up.inputs[k + 1].default_value = v
        t.link(z, up.inputs[0], "Z")
        rub = t.add("ShaderNodeMath", operation="MULTIPLY")
        t.links.new(up.outputs[0], rub.inputs[0])
        t.links.new(t.ramp(fine.outputs[0], 0.35, 0.72), rub.inputs[1])
        s = t.shader(None, 0.42)
        base = t.mix(M.shade(c, 0.55), c, t.ramp(cloud.outputs[0], 0.30, 0.62))
        t.links.new(t.mix(base, p, rub.outputs[0]), s.inputs["Base Color"])
        t.links.new(t.mix((0.40,) * 3 + (1,), (0.66,) * 3 + (1,), fine.outputs[0]), s.inputs["Roughness"])
        s.inputs["Specular IOR Level"].default_value = 0.36
        t.link(t.bump(grain.outputs["Distance"], 0.28, 0.0005), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


def hides():
    return worn_hide("Gym hide", "5e3420", "a06c40"), worn_hide("Gym pale hide", "8a5a34", "b98a5a")


def nails(k, points, out, look, r=0.0052):
    """Domed upholstery nails along a run of points, each turned to face out from the leather."""
    dome = [(r, 0.0), (r * 0.94, r * 0.24), (r * 0.66, r * 0.48), (r * 0.30, r * 0.60), (0, r * 0.62)]
    for p, d in zip(points, out):
        k.turned(dome, look, p, d, 10)


def horse():
    """The horse: leather over a stuffed body 1.60 m long, two ash handles, and four ash legs that slide and pin."""
    k = Kit()
    skin, _ = hides()
    wood, up, iron, brass = ash(), ash(True), life.iron("Gym iron", "2b2c2a", 0.06), life.metal("Gym brass nails", "c9ac6c", 0.24, 0.18)
    half, wide, low, top = 0.80, 0.178, 0.845, 1.200
    mid, tall = (low + top) / 2, (top - low) / 2

    def body(s, a, d=0.0):
        """A point of the skin: s along the body from -1 to 1, a round it from the top."""
        end = (1 - abs(s) ** 7) ** (1 / 2.6)
        w, h = wide * (0.62 + 0.38 * end) * min(1, end * 1.25 + 0.0), tall * (0.70 + 0.30 * end) * min(1, end * 1.25)
        c, q = cos(a), sin(a)
        e = 0.62
        y = w * np.sign(q) * abs(q) ** e
        z = h * np.sign(c) * abs(c) ** e
        soft = 0.0030 * sin(5.0 * s * half * 2 + 1.2 * a) + 0.0016 * sin(23 * s + 4 * a)                  # stuffing settles unevenly
        n = np.array((0, y / max(w, 1e-6) ** 1, z / max(h, 1e-6)))
        n /= np.linalg.norm(n) + 1e-9
        return np.array((s * half, y, mid + z)) + n * (soft * end + d)
    ss = np.concatenate([[-1.0, -0.9995, -0.997, -0.99, -0.975, -0.95, -0.92], np.linspace(-0.88, 0.88, 45), [0.92, 0.95, 0.975, 0.99, 0.997, 0.9995, 1.0]])
    aa = np.arange(72) * 2 * pi / 72
    k.grid([[body(s, a) for a in aa] for s in ss], skin, True)
    # Welts over the two shoulders, from the one across this end to the one across the other, all stitched in the same leather.
    for a in (0.62, -0.62):
        k.tube([body(s, a, 0.0012) for s in np.linspace(-0.905, 0.905, 90)], 0.0042, skin, 8)
    for s in (-0.905, 0.905):
        k.tube([body(s, a, 0.0012) for a in np.linspace(-2.20, 2.20, 80)], 0.0042, skin, 8)
    # The skin is turned under and nailed to the frame, with a strip of leather below the nails: one level line right round the horse.
    line = body(0.5, 2.20)[2]

    def level(s, z):
        """Where the skin crosses the height z on the +y side, s of the way along, or None beyond its end."""
        lo, hi = pi / 2, pi
        if body(s, hi)[2] > z:
            return None
        for _ in range(40):
            a = (lo + hi) / 2
            lo, hi = (a, hi) if body(s, a)[2] > z else (lo, a)
        return body(s, lo, 0.0010)

    def hoop(z):
        """The closed line round the horse at height z, its points evenly set."""
        side = [q for q in (level(s, z) for s in np.concatenate([np.linspace(0, 0.9, 46), 1 - 0.1 * np.linspace(1, 0, 120)[1:] ** 2.5])) if q is not None]
        a = np.array(side)
        quarter = lambda x, y: a * (x, y, 1)
        ring = np.concatenate([quarter(1, 1), quarter(1, -1)[::-1], quarter(-1, -1), quarter(-1, 1)[::-1], a[:1]])
        ring[:, 2] = z
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
        return lambda n: np.stack([np.interp(np.arange(n) * far[-1] / n, far, ring[:, i]) for i in range(3)], 1)
    ring = hoop(line)(184)
    along = np.roll(ring, -1, 0) - np.roll(ring, 1, 0)
    out = np.cross(along, (0, 0, 1))
    out /= np.linalg.norm(out, axis=1)[:, None]
    if (out * ring * (0, 1, 0)).sum() < 0:
        out = -out
    nails(k, ring, out + (0, 0, -0.30), brass)
    k.tube(hoop(line - 0.012)(260), 0.0055, skin, 8, True, flat=0.5)
    k.box(-0.66, 0.66, -0.105, 0.105, low - 0.050, low + 0.030, wood, 0.006)
    # Two handles across the back, each an arch of ash on an iron plate that is bent to the leather, with a ring of leather at either foot.
    def across(x, y):
        """The skin over the point x, y of the back, and the way it faces there."""
        lo, hi = 0.0, pi / 2
        for _ in range(40):
            a = (lo + hi) / 2
            lo, hi = (a, hi) if body(x / half, a)[1] < abs(y) else (lo, a)
        q, t = body(x / half, lo), body(x / half, lo + 0.02) - body(x / half, max(lo - 0.02, 0.0))
        n = np.array((0, -t[2], t[1]))
        m = (1, 1 if y >= 0 else -1, 1)
        return q * m, n / np.linalg.norm(n) * m
    for x in (-0.225, 0.225):
        t = np.linspace(0, pi, 33)
        foot = across(x, 0.120)[0][2]
        arch = [(x, 0.120 * np.sign(cos(q)) * abs(cos(q)) ** 0.72, foot + (top + 0.112 - foot) * abs(sin(q)) ** 0.60) for q in t]
        k.tube(arch, np.interp(np.arange(33), (0, 5, 16, 27, 32), (0.0205, 0.0172, 0.0162, 0.0172, 0.0205)), wood, 20, up=(1, 0, 0))
        rows = []
        for y in np.concatenate([[-0.1525], np.linspace(-0.150, 0.150, 41), [0.1525]]):
            q, n = across(x, float(np.clip(y, -0.150, 0.150)))
            tip = 1.0 if abs(y) < 0.151 else 0.0
            rows.append([q + n * d + np.array((e, 0, 0)) for e, d in ((-0.040, -0.004), (-0.040, 0.0022 * tip - 0.002 * (1 - tip)), (-0.0375, 0.0042 * tip - 0.002 * (1 - tip)), (0.0375, 0.0042 * tip - 0.002 * (1 - tip)), (0.040, 0.0022 * tip - 0.002 * (1 - tip)), (0.040, -0.004))])
        k.grid(rows, iron, True)
        for y in (-0.120, 0.120):
            q, n = across(x, y)
            k.turned([(0.0205, 0.0), (0.0275, 0.001), (0.0285, 0.007), (0.0265, 0.013), (0.0195, 0.015)], skin, tuple(q + n * 0.003), tuple(n + (0, 0, 1.2)), 28)
        for y in (-0.143, 0.143):
            q, n = across(x, y)
            for d in (-0.027, 0.027):
                k.turned([(0.0062, 0), (0.0056, 0.0022), (0.0022, 0.0034), (0, 0.0035)], iron, tuple(q + n * 0.0040 + (d, 0, 0)), tuple(n), 14)
    # Legs, splayed both ways: a square case above, the sliding foot below with its row of holes, a pin and a rubber shoe.
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = np.array((sx * 0.56, sy * 0.082, low + 0.004)), np.array((sx * 0.70, sy * 0.285, 0.0))
            along = lambda f, x=0.0, y=0.0: a + (b - a) * f + np.array((x, y, 0))

            def post(f0, f1, w0, w1, look):
                q = [along(f0, i * w0, j * w0) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [along(f1, i * w1, j * w1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                k.add(q, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)], look)
            post(-0.02, 0.60, 0.0330, 0.0310, up)
            post(0.59, 0.965, 0.0225, 0.0215, up)
            post(0.555, 0.606, 0.0338, 0.0336, iron)
            post(0.03, 0.065, 0.0350, 0.0349, iron)
            post(0.962, 1.0, 0.0290, 0.0320, pick("Gym rubber", lambda f: M.paint(f, "1c1b19", 0.75)))
            for n in range(5):
                c = along(0.66 + 0.055 * n)
                k.turned([(0.0052, -0.0220), (0.0048, -0.0224), (0, -0.0224)][::1], iron, tuple(c), (0, -sy, 0), 12)
            c = along(0.58)
            k.tube([c + (0, sy * 0.034, 0), c + (0, sy * 0.062, 0)], 0.0062, iron, 12)
            k.turned([(0, 0), (0.0115, 0), (0.0125, 0.003), (0.0125, 0.009), (0.0100, 0.012), (0, 0.0125)], iron, tuple(c + (0, sy * 0.058, 0)), (0, sy, 0), 20)
    for sx in (-1, 1):                  # an iron stay between each pair of legs, and one along the middle
        f = 0.40
        p, q = (np.array((sx * (0.56 + 0.14 * f), sy * (0.082 + 0.203 * f), (low + 0.004) * (1 - f))) for sy in (-1, 1))
        k.tube([p, q], 0.0085, iron, 12)
    f = 0.40
    k.tube([(-(0.56 + 0.14 * f), 0, (low + 0.004) * (1 - f)), (0.56 + 0.14 * f, 0, (low + 0.004) * (1 - f))], 0.0085, iron, 12)
    return k.object("Gymnasium • Horse", 34)


def mattress(long=2.00, wide=1.20, thick=0.075):
    """A canvas mat stuffed with hair, tufted through, bound in leather at the corners, with rope handles."""
    k = Kit()
    cloth, tan = life.canvas("Gym canvas", "b9a888"), hides()[1]
    nx, ny = 97, 59
    x, y = np.linspace(-long / 2, long / 2, nx), np.linspace(-wide / 2, wide / 2, ny)
    X, Y = np.meshgrid(x, y, indexing="ij")
    edge = np.minimum(np.minimum(long / 2 - abs(X), wide / 2 - abs(Y)) / 0.045, 1.0)
    puff = np.sqrt(np.clip(1 - (1 - edge) ** 2, 0, 1))
    tufts = [(-long / 2 + long * (i + 0.5) / 7, -wide / 2 + wide * (j + 0.5) / 4) for i in range(7) for j in range(4)]
    dip = sum(np.exp(-((X - a) ** 2 + (Y - b) ** 2) / 0.0022) * 0.017 + np.exp(-((X - a) ** 2 + (Y - b) ** 2) / 0.018) * 0.009 for a, b in tufts)
    lie = 0.0035 * np.sin(5.1 * X + 2 * Y) + 0.0025 * np.sin(13 * Y + 4 * X)
    Z = thick * (0.52 + 0.48 * puff) + (lie - dip) * puff
    k.grid(np.stack([X, Y, Z], -1), cloth)
    for row, flip in ((0, True), (-1, False)):
        for axis in (0, 1):
            e = np.take(np.stack([X, Y, Z], -1), row, axis)
            b = e * [1, 1, 0]
            k.grid(np.stack([b, e]), cloth, flip=(flip if axis == 0 else not flip))
    k.tube([(x0, y0, thick * 0.52) for x0, y0 in ((-long / 2, -wide / 2), (long / 2, -wide / 2), (long / 2, wide / 2), (-long / 2, wide / 2))], 0.006, tan, 8, closed=True)
    for a, b in tufts:
        z = thick - 0.026 + 0.0035 * sin(5.1 * a + 2 * b) + 0.0025 * sin(13 * b + 4 * a)
        k.turned([(0.0125, 0), (0.0130, 0.0030), (0.0080, 0.0050), (0, 0.0052)], tan, (a, b, z), n=16)
    rope = life.dull("Gym hemp", "b39a6a", 0.85, 0.1, 0.0, 0.8)
    for q in (-1, 1):
        for a in (-0.55, 0.55):
            # A loop of rope through two eyelets. It has gone soft, and lies on the floor where it reaches it.
            slack = [(a + 0.092 * cos(t) * (1 + 0.05 * sin(3 * t + a)), q * (wide / 2 - 0.006 + 0.066 * sin(t) ** 0.8), max(0.0092, 0.042 - 0.050 * sin(t) ** 0.7)) for t in np.linspace(0.0, pi, 34)]
            k.tube(slack, [0.0085 + 0.0007 * sin(9.0 * i) for i in range(34)], rope, 14)
            for e in (-0.092, 0.092):
                k.turned([(0.0085, 0.0), (0.0150, 0.0), (0.0155, 0.0015), (0.0125, 0.0026), (0.0085, 0.0018)], pick("Gym eyelet", lambda f: M.paint(f, "8d8468", 0.35, 0.8)), (a + e, q * (wide / 2 + 0.0004), 0.041), (0, q, 0), 22)
    return k.object("Gymnasium • Mat", 50)


def ball(r=0.150, tone=0):
    """A medicine ball in eight leather gores, laced along one seam."""
    k = Kit()
    skin = hides()[tone]
    m, n = 41, 128
    a = np.linspace(0, pi, m)
    b = np.arange(n) * 2 * pi / n
    A, B = np.meshgrid(a, b, indexing="ij")
    near = np.abs((B * 8 / (2 * pi) + 0.5) % 1 - 0.5) * 2 * pi / 8 * np.sin(A) * r                       # metres to the nearest seam
    R = r * (1 - 0.018 * np.exp(-(near / 0.0045) ** 2) + 0.010 * np.sin(2 * A) * np.cos(3 * B)) * 1.0
    P = np.stack([R * np.sin(A) * np.cos(B), R * np.sin(A) * np.sin(B), R * np.cos(A) * 0.985], -1)
    tilt = lambda v: v @ np.array(((cos(0.9), 0, sin(0.9)), (0, 1, 0), (-sin(0.9), 0, cos(0.9)))) + (0, 0, r * 0.985)
    k.grid(tilt(P), skin, True)
    lace = life.dull("Gym lace", "d9c9a4", 0.8, 0.1)
    for i in range(9):
        t = pi / 2 + (i - 4) * 0.085
        run = [(r * 1.004 * sin(t + d * 0.25) * cos(q), r * 1.004 * sin(t + d * 0.25) * sin(q), r * 0.989 * cos(t + d * 0.25)) for d, q in ((-0.10, -0.060), (-0.03, -0.022), (0.03, 0.022), (0.10, 0.060))]
        k.tube(tilt(np.array(run)), 0.0021, lace, 6)
    for z in (-1, 1):
        c = tilt(np.array([(0, 0, z * r * 0.985)]))[0]
        d = c - (0, 0, r * 0.985)
        k.turned([(0.024, -0.0022), (0.0235, 0.0012), (0.018, 0.0020), (0, 0.0022)], skin, tuple(c), tuple(d), 28)
    return k.object("Gymnasium • Medicine ball", 40)


def clubs(n=8):
    """A pair of rails on the wall with turned clubs hung by their necks. The wall is at y = 0, the room towards -y."""
    k = Kit()
    wood, dark = ash(), oak()
    long = 0.13 * n + 0.10
    for z, d in ((1.500, 0.105), (1.190, 0.125)):
        k.box(-long / 2, long / 2, -d, -d + 0.022, z, z + 0.055, dark, 0.004)
    for x in (-long / 2 + 0.03, long / 2 - 0.03):
        k.box(x - 0.022, x + 0.022, -0.125, -0.002, 1.10, 1.62, dark, 0.004)
    club = [(0, 0), (0.026, 0.002), (0.034, 0.008), (0.040, 0.040), (0.0430, 0.095), (0.0410, 0.150), (0.0340, 0.210), (0.0240, 0.275), (0.0160, 0.330), (0.0118, 0.385), (0.0112, 0.425), (0.0150, 0.437), (0.0190, 0.450),
            (0.0185, 0.463), (0.0120, 0.472), (0, 0.474)]
    for i in range(n):
        x = -long / 2 + 0.115 + 0.13 * i
        k.turned(club, wood, (x, -0.158 + 0.002 * (i % 3), 1.105 + 0.003 * ((i * 5) % 4)), (0.012 * ((i * 7) % 3 - 1), 0.02, 1), 36)
        k.turned([(0.0405, 0), (0.0418, 0.002), (0.0420, 0.012), (0.0418, 0.014)], pick("Gym red band", lambda f: M.paint(f, "8c2f26", 0.45)), (x, -0.158 + 0.002 * (i % 3) + 0.0024, 1.105 + 0.003 * ((i * 5) % 4) + 0.118), (0, 0.02, 1), 36)
    return k.object("Gymnasium • Clubs", 40)


def strand(k, path, r, look, lay=0.075):
    """A rope of three strands along a run of points."""
    p = np.asarray(path, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(8, int(s[-1] / lay * 11))
    q = np.linspace(0, s[-1], n)
    c = np.stack([np.interp(q, s, p[:, i]) for i in range(3)], 1)
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.cross(d, (0.3, 0.9, 0.1))
    u /= np.linalg.norm(u, axis=1)[:, None]
    w = np.cross(d, u)
    for j in range(3):
        a = 2 * pi * (q / lay + j / 3)
        k.tube(c + 0.52 * r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w), 0.54 * r, look, 7)


def rope(high=7.6, tail=0.45):
    """A climbing rope hung from its hook, its end whipped with twine and grey from hands."""
    k = Kit()
    hemp, iron = life.dull("Gym rope", "ab9364", 0.9, 0.12, 0.0, 0.8), life.iron("Gym iron", "2b2c2a", 0.06)
    strand(k, [(0.006 * sin(2.1 * z), 0.005 * sin(1.7 * z + 1), z) for z in np.linspace(tail, high - 0.10, 24)], 0.0185, hemp)
    k.turned([(0, 0), (0.017, 0.001), (0.0212, 0.006), (0.0212, 0.095), (0.0195, 0.100)], life.dull("Gym twine", "8f7a4e", 0.85, 0.2), (0.006 * sin(2.1 * tail), 0.005 * sin(1.7 * tail + 1), tail - 0.012), n=22)
    k.turned([(0.030, 0), (0.032, 0.004), (0.026, 0.050), (0.012, 0.085), (0.012, 0.100)], iron, (0.006 * sin(2.1 * high), 0.005 * sin(1.7 * high + 1), high - 0.120), n=24)
    return k.object("Gymnasium • Rope", 45)


def rings(high=7.6, at=2.30, apart=0.50):
    """Two ash rings on leather straps and ropes."""
    k = Kit()
    hemp, wood, skin, iron = life.dull("Gym rope", "ab9364", 0.9, 0.12, 0.0, 0.8), ash(), hides()[0], life.iron("Gym iron", "2b2c2a", 0.06)
    for q in (-1, 1):
        x = q * apart / 2
        t = np.arange(64) * 2 * pi / 64
        turn = 0.22 * q
        k.tube([(x + 0.103 * cos(a) * cos(turn), 0.103 * cos(a) * sin(turn), at + 0.103 * sin(a)) for a in t], 0.0140, wood, 16, closed=True)
        z = at + 0.103
        k.box(x - 0.018, x + 0.018, -0.0185, -0.0150, z - 0.020, z + 0.42, skin, 0.0012)
        k.box(x - 0.018, x + 0.018, 0.0150, 0.0185, z - 0.020, z + 0.42, skin, 0.0012)
        k.tube([(x, 0.0168 * cos(a), z - 0.020 - 0.0168 * sin(a)) for a in np.linspace(0, pi, 13)], 0.018, skin, 8, flat=0.10, up=(1, 0, 0))
        k.box(x - 0.024, x + 0.024, -0.022, 0.022, z + 0.40, z + 0.445, iron, 0.004)
        strand(k, [(x, 0, h) for h in (z + 0.44, (z + high) / 2, high)], 0.0125, hemp, 0.055)
    return k.object("Gymnasium • Rings", 45)


def bars(high=2.55, wide=0.90):
    """One bay of wall bars: two shaped uprights and fifteen oval rungs, the topmost standing forward. The wall is at y = 0, the room towards -y."""
    k = Kit()
    wood, grown = ash(), oak(True)
    side = [(-0.012, 0.0), (-0.150, 0.0), (-0.150, 0.045), (-0.105, 0.075), (-0.105, high - 0.42), (-0.120, high - 0.34), (-0.190, high - 0.16), (-0.195, high - 0.06), (-0.165, high), (-0.012, high)]
    for x in (0.0, wide):
        k.slab([(y, z) for y, z in side], x - 0.021, x + 0.021, grown, 0)
    for i in range(14):
        z = 0.20 + (high - 0.62) * i / 13
        k.tube([(q, -0.075, z) for q in np.linspace(0.010, wide - 0.010, 9)], 0.0205, wood, 18, flat=0.74, up=(0, 1, 0))
    k.tube([(q, -0.155, high - 0.105) for q in np.linspace(0.010, wide - 0.010, 9)], 0.0215, wood, 18, flat=0.78, up=(0, 1, 0))
    for z in (0.45, high - 0.55):
        for x in (0.0, wide):
            k.turned([(0.008, 0), (0.0072, 0.003), (0, 0.0045)], life.iron("Gym iron", "2b2c2a", 0.06), (x, -0.105, z), (0, -1, 0), 14)
    return k.object("Gymnasium • Wall bars", 34)


def board():
    """A springboard: ash slats on two bent runners, the lip at +x."""
    k = Kit()
    wood, dark = ash(), oak()
    long, wide = 1.20, 0.60
    lift = lambda x: 0.035 + 0.115 * ((x + long / 2) / long) ** 1.25
    for i in range(16):
        x0 = -long / 2 + long * i / 16
        x1 = x0 + long / 16 - 0.005
        z0, z1 = lift(x0), lift(x1)
        p = [(x0, -wide / 2, z0), (x1, -wide / 2, z1), (x1, wide / 2, z1), (x0, wide / 2, z0)]
        k.add(p + [(x, y, z + 0.018) for x, y, z in p], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)], wood)
    for y in (-0.22, 0.22):
        run = [(x, lift(x) - 0.002) for x in np.linspace(-long / 2 + 0.02, long / 2 - 0.02, 14)]
        k.slab(run + [(x, max(0.0, z - 0.034 - 0.10 * max(0, (x - 0.35)) * 0)) for x, z in run[::-1]], y - 0.022, y + 0.022, dark)
    for x in (-0.42, 0.36):
        k.box(x - 0.03, x + 0.03, -wide / 2 + 0.03, wide / 2 - 0.03, 0.0, lift(x) - 0.030, dark, 0.004)
    return k.object("Gymnasium • Springboard", 34)


def fit(group, hall, floor, ceiling):
    """Set the hall out for a morning's lesson. hall: (x0, y0, x1, y1), its tall windows at the corner x1, y0 and the wall bars along y1."""
    x0, y0, x1, y1 = hall
    room = arredi.Room(group, floor)
    for k in range(8):
        room(bars, x0 + 4.20 + 0.945 * k, y1 - 0.002)
    room(clubs, x0 + 2.4, y1 - 0.002)
    room(horse, x1 - 4.75, y0 + 3.55, -24)
    room(mattress, x1 - 4.10, y0 + 5.05, -21)
    room(board, x1 - 5.42, y0 + 2.06, 66)
    for x, y, turn, r, tone in ((x1 - 2.05, y1 - 0.62, 20, 0.150, 0), (x1 - 1.72, y1 - 0.40, 140, 0.135, 1), (x1 - 2.36, y1 - 0.36, 250, 0.150, 1), (x1 - 1.98, y1 - 0.98, 75, 0.118, 0)):
        room(ball, x, y, turn, 0.0, r, tone)
    top = ceiling - floor
    for x, y in ((x1 - 9.94, y0 + 3.0), (x1 - 9.94, y0 + 5.4)):
        room(rope, x, y, 30 * x, 0.0, top)
    room(rings, x1 - 9.94, y0 + 4.2, 90, 0.0, top)
    return [o for o in group.objects if o.name.startswith("Gymnasium")]
