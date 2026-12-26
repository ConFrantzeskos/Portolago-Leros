"""What stands in the market ring in the four years the film looks along it: 1938, September 1943, November 1943, 1948.
And the wireless in the officers' villa on the evening of the armistice.

The camera does not move and nobody is seen. The things left lying about say whose town it is. All of it is chosen here;
no photograph of the ring in those years is known. Coordinates are those of the market drawings, in metres.
"""

import random
from math import cos, pi, radians, sin
from pathlib import Path as File

import bpy
import numpy as np
from mathutils import Matrix, Vector

import life
import materials as M
import moves
import shops

WIDER = moves.RING
FLOOR, TOP = 0.32, 1.215   # the terrazzo, and the counter and bench tops
CEILING_A = 4.40           # the living room of the type A villas, from its sheet
TIP = [24.598, 2.684, 1.402]   # the lit end of the cigarette, in the villa's own metres


class Shelf:
    """Lets the shop's crates be built into a Kit, turned and moved to where they stand."""

    def __init__(self, kit, looks, place):
        self.k, self.looks, self.place = kit, looks, place

    def add(self, v, f, look, smooth=False):
        self.k.add([(self.place @ Vector(p))[:] for p in v], f, self.looks[look])

    def box(self, x0, x1, y0, y1, z0, z1, look):
        self.k.box(x0, x1, y0, y1, z0, z1, self.looks[look], 0.002, self.place)

    def ball(self, x, y, z, r, look, flat=1.0, long=1.0, turn=0.0):
        v, f = [], []
        n, m = 14, 8
        for j in range(m + 1):
            a = pi * j / m
            for i in range(n):
                b = 2 * pi * i / n
                p = Vector((r * sin(a) * cos(b) * long, r * sin(a) * sin(b), r * cos(a) * flat))
                p.rotate(Matrix.Rotation(turn, 3, "Z"))
                v.append((p.x + x, p.y + y, p.z + z))
        for j in range(m):
            for i in range(n):
                f.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
        self.add(v, f, look, True)


def looks():
    lit = lambda name, hexa, rough=0.6: M.paint("Ring " + name, hexa, rough)
    burlap = [sacking(f"Ring sacking {i}", c, i) for i, c in enumerate(("a08e69", "8f7f5e", "ab9b77", "87795d", "978565"))]
    return dict(deal=M.timber("Ring deal", "b89c70"), **M.produce("Ring"), sack=burlap, olive=M.timber("Ring army boards", "5f5d43", 0.8),
                khaki=lit("khaki paint", "57553a", 0.55), iron=life.iron("Ring iron", "3a3734", 0.6), rope=lit("rope", "a18a60", 0.95), canvas=lit("stretcher canvas", "8b8466", 0.95), cream=life.enamel("Ring ball band", "c9bd9d", 0.55, 0.05, 0.6, 0.62, 0.1), ball=life.enamel("Ring ball", "8e3a2e", 0.55, 0.05, 0.6, 0.45, 0.3),
                dry=lit("dry leaf", "7f6238", 0.8), dry2=lit("dry leaf, pale", "a08655", 0.8), dry3=lit("dry leaf, red", "6f4430", 0.8), paper=lit("paper", "cfc6ae", 0.9), stencil=lit("stencil", "cfc8ad", 0.7))


def at(x, y, z, turn=0.0, tip=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z") @ Matrix.Rotation(radians(tip), 4, "X")


def round_wall(angle, r):
    """A place on the ring, by angle from its middle, and the turn that lies along the wall there. The radius is that of the plan of 1934; it was built wider."""
    a, r = radians(angle), r * WIDER
    return r * cos(a), r * sin(a), angle + 90


def sacking(name, hexa, k=0):
    """Jute cloth, from a scan of a real piece: its threads show from a step away. Dusty on top, damp and darker below, stained in patches."""
    t = M.Tree(name)
    cloth, _, high = t.scan("hessian_230", 0.27)
    for s in (cloth, high):                                     # the threads run along the bag and round it, not straight through
        s.node.projection = "FLAT"
        laid, size = t.add("ShaderNodeAttribute"), t.add("ShaderNodeVectorMath", operation="SCALE")
        laid.attribute_name, size.inputs["Scale"].default_value = "laid", 1 / 0.27
        t.link(laid, size.inputs[0], "Vector")
        t.link(size, s.node.inputs[0])
    colour = t.tinted("hessian_230", M.srgb(hexa), 1.15, cloth)
    at, up = t.place(), t.add("ShaderNodeSeparateXYZ")
    t.link(t.add("ShaderNodeNewGeometry"), up.inputs[0], "Normal")
    stain, fleck = t.noise(at, 5.5, 5, 0.65), t.noise(at, 45, 4, 0.7)
    colour = t.mix(colour, t.mix((0.66, 0.62, 0.55, 1), (1.05, 1.05, 1.03, 1), t.ramp(stain.outputs[0], 0.32, 0.60)), 1.0, "MULTIPLY")
    colour = t.mix(colour, t.mix((0.90, 0.89, 0.87, 1), (1.08, 1.08, 1.07, 1), t.ramp(fleck.outputs[0], 0.35, 0.65)), 1.0, "MULTIPLY")
    dust = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.links.new(t.ramp(up.outputs["Z"], 0.35, 0.95), dust.inputs[0])
    dust.inputs[1].default_value = 0.38
    colour = t.mix(colour, M.srgb("b9ab8d"), dust.outputs[0])
    b = t.shader(None, 0.95)
    b.inputs["Specular IOR Level"].default_value, b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value = 0.15, 0.25, 0.5
    t.links.new(colour, b.inputs["Base Color"])
    slack = t.noise(at, 17, 4, 0.55)                            # cloth never lies quite flat, even where it is full
    t.link(t.bump(high, 0.9, 0.0016, t.bump(slack.outputs[0], 0.55, 0.012)), b.inputs["Normal"])
    return t.mat


def sandbags(k, look, x, y, turn, long, high, r):
    """Filled bags, laid like bricks and slumped by their own weight. No two are filled alike, and the mouth of each is folded or tied."""
    wide, deep, thick = 0.50, 0.29, 0.128
    for row in range(high):
        n = max(1, int(long / wide) - (row % 2))
        for i in range(n):
            u = (i + 0.5 + 0.5 * (row % 2)) * wide - long / 2 + r.uniform(-0.02, 0.02)
            place = at(x, y, FLOOR, turn) @ Matrix.Translation((u, r.uniform(-0.03, 0.03), (row + 0.5) * thick)) @ Matrix.Rotation(radians(r.uniform(-7, 7)) + pi * (r.random() < 0.5), 4, "Z") @ Matrix.Rotation(radians(r.uniform(-3, 3)), 4, "Y")
            cloth = look[r.randrange(len(look))] if isinstance(look, list) else look
            full, tall = r.uniform(0.95, 1.05), thick * r.uniform(1.20, 1.38)
            nu, nv = 112, 44
            b, a = np.meshgrid(-pi / 2 + pi * np.arange(nv + 1) / nv, 2 * pi * np.arange(nu) / nu, indexing="ij")
            f = lambda q, e: np.sign(q) * np.abs(q) ** e
            g = [r.uniform(0, 6.28) for _ in range(14)]
            lump = 1 + 0.022 * np.sin(3 * a + g[0]) + 0.018 * np.sin(5 * a + 2 * b + g[1])
            # A flat pillow with full sides, not a sausage: it lies squashed under the row above.
            X = wide / 2 * full * f(np.cos(b), 0.26) * f(np.cos(a), 0.36) * lump
            Y = deep / 2 * 1.04 * f(np.cos(b), 0.26) * f(np.sin(a), 0.50) * lump
            Z = tall / 2 * f(np.sin(b), 0.50)
            side, u = np.sign(X), 2 * X / wide
            end = np.clip((np.abs(u) - 0.55) / 0.45, 0, 1)
            # The cloth is gathered at the ends: creases start there, sharp at the bottom, and die out towards the middle.
            fold = lambda q: 1 - np.abs(np.sin(q)) ** 0.55
            crease = 0.0095 * end ** 1.3 * fold(30 * Y + g[2] + side * 1.3 + 5 * u) + 0.0050 * np.clip(1.15 - np.abs(u), 0, 1) * fold(9 * u + 17 * Y + g[3]) * (0.5 + 0.5 * np.sin(4 * u + g[4]))
            crease = crease + 0.0042 * fold(13 * u - 21 * Y + g[5]) * (0.5 + 0.5 * np.sin(6 * u - 9 * Y + g[6]))
            Z = Z * (1 - 0.30 * end ** 1.7 - crease / (tall / 2) * 1.0)
            out = 1 - crease / (deep / 2) * 1.3
            Y = Y * out * (1 - 0.05 * end) + 0.010 * np.sin(2.2 * u + g[7])
            X = X * (1 - 0.05 * np.abs(np.sin(b)) ** 2)
            # The joints of the row below and the bags above press it out of true.
            Z = Z - 0.012 * np.cos(pi * u) + 0.006 * np.sin(4.4 * u + g[8]) * np.cos(11 * Y + g[9]) + 0.0025 * np.sin(24 * X + 13 * Y + g[10]) * np.sin(31 * Y - 9 * X + g[11])
            q, w = np.stack([X, Y, Z], -1), np.array(place)
            # A bag is two sheets of jute sewn at the edge. Each is measured outward from its middle, over the cloth.
            step = np.linalg.norm(np.diff(q, axis=0), axis=2)
            top = np.vstack([np.cumsum(step[::-1], 0)[::-1], np.zeros((1, nu))])
            far = np.where(np.arange(nv + 1)[:, None] >= nv // 2, top, np.vstack([np.zeros((1, nu)), np.cumsum(step, 0)]))
            way = np.stack([X, Y], -1) / np.maximum(np.hypot(X, Y), 1e-6)[..., None]
            way[[0, -1]] = 0
            shift = (r.uniform(0, 5), r.uniform(0, 5))
            k.laid.append((k.n, np.concatenate([way * far[..., None] + shift, np.zeros((nv + 1, nu, 1))], -1).reshape(-1, 3)))
            q = q.reshape(-1, 3)
            k.grid((q @ w[:3, :3].T + w[:3, 3]).reshape(nv + 1, nu, 3), cloth, True, flip=True)
            # The sewn end: a flat lip with its stitches.
            lip = [[place @ Vector((-(wide / 2 * full * (0.955 + 0.075 * v)), deep / 2 * 0.74 * (2 * c / 14 - 1), 0.0035 * sin(c * 1.7 + g[3]) - 0.012 * v)) for c in range(15)] for v in (0, 0.5, 1)]
            k.laid.append((k.n, [(0.03 * v + shift[0], 0.0152 * c + shift[1], 0) for v in range(3) for c in range(15)]))
            k.grid(np.array([[p[:] for p in line] for line in lip]), cloth)
            if r.random() < 0.55:
                e, s = place @ Vector((wide / 2 * full * 0.96, 0.01, 0)), place @ Vector((wide / 2 * full + 0.045, r.uniform(-0.03, 0.03), -0.016))
                k.laid.append((k.n, [(0.02 * i + shift[0], 0.009 * j + shift[1], 0) for i in range(4) for j in range(14)]))
                k.tube([e, e.lerp(s, 0.45), e.lerp(s, 0.6), s], [0.034, 0.013, 0.013, 0.030], cloth, 14, flat=0.7)


def ammunition(k, m, place, wide=0.58, deep=0.30, high=0.24):
    """A box for ammunition, each board its own, with battens, iron straps, a hasp and rope handles. Its paint is worn, and no lettering is invented for it."""
    box_ = lambda x0, x1, y0, y1, z0, z1, look, e=0.0015: k.box(x0, x1, y0, y1, z0, z1, m[look], e, place)
    w, d, t = wide / 2, deep / 2, 0.018
    mid = high * 0.52
    for z0, z1 in ((0.0, mid - 0.001), (mid + 0.001, high - 0.021)):
        for s in (-1, 1):
            box_(-w, w, *sorted((s * d, s * (d - t))), z0, z1, "olive")
            box_(*sorted((s * (w - 0.002), s * (w - t))), -d + t + 0.0005, d - t - 0.0005, z0, z1, "olive")
    for y0, y1 in ((-d - 0.004, -0.0015), (0.0015, d + 0.004)):
        box_(-w - 0.004, w + 0.004, y0, y1, high - 0.020, high, "olive")
    box_(-w + t, w - t, -d + t, d - t, 0.004, 0.016, "olive")
    for s in (-1, 1):
        x = s * (w - 0.085)
        box_(x - 0.032, x + 0.032, -d - 0.002, d + 0.002, high - 0.0005, high + 0.014, "olive", 0.002)
        for y in (-1, 1):
            box_(x - 0.013, x + 0.013, *sorted((y * (d - 0.001), y * (d + 0.0016))), 0.004, high - 0.022, "iron", 0)
            for z in (0.03, high * 0.45, high - 0.05):
                k.turned([(0, 0.0032), (0.0035, 0.0026), (0.005, 0.0)], m["iron"], (place @ Vector((x, y * (d + 0.0015), z)))[:], (place.to_3x3() @ Vector((0, y, 0)))[:], 10)
        path = [place @ Vector((s * (w + 0.003 + 0.034 * sin(pi * i / 12)), -0.075 + 0.15 * i / 12, high * 0.62 - 0.052 * sin(pi * i / 12))) for i in range(13)]
        k.tube(path, 0.0085, m["rope"], 9)
        for y in (-0.075, 0.075):
            c = place @ Vector((s * w, y, high * 0.62))
            k.tube([c, c + place.to_3x3() @ Vector((s * 0.006, 0, 0.002)), c + place.to_3x3() @ Vector((s * 0.014, 0, -0.002))], [0.013, 0.013, 0.006], m["rope"], 10)
    box_(-0.016, 0.016, -d - 0.006, -d - 0.0005, high - 0.075, high + 0.0015, "iron", 0.0008)
    box_(-0.016, 0.016, -d - 0.006, -d + 0.05, high - 0.0005, high + 0.0015, "iron", 0.0008)


def coil(k, look, x0, y0, x1, y1, r, turns):
    """Concertina wire stretched across an opening."""
    a, b = Vector((x0, y0, FLOOR + r * 0.96)), Vector((x1, y1, FLOOR + r * 0.96))
    d = b - a
    u = d.normalized()
    n = Vector((-u.y, u.x, 0))
    for phase in (0.0, 0.5):
        path = []
        for i in range(turns * 26 + 1):
            t = i / 26 + phase
            rr = r * (1 + 0.05 * sin(1.7 * t) + 0.03 * sin(4.1 * t + 1))
            path.append(a + d * (i / (turns * 26)) + n * rr * cos(2 * pi * t) + Vector((0, 0, rr * sin(2 * pi * t))) + u * 0.05 * sin(5 * t))
        k.tube(path, 0.0016, look, 5)
        for i in range(4, len(path) - 4, 5):
            c, w = path[i], (path[i + 1] - path[i - 1]).normalized()
            q = w.orthogonal().normalized()
            for e in (q, w.cross(q)):
                k.tube([c - e * 0.014, c, c + e * 0.014], 0.0011, look, 4)


def leaf(k, look, x, y, z, s, turn, r):
    """A fallen leaf, long like the gum's, broad like the mulberry's or five-pointed like the fig's, curled as it dried. It stands on its edges."""
    kind, n = r.choice(("gum", "gum", "broad", "broad", "fig")), 25
    if kind == "gum":
        s *= 1.35
    curl, twist, sweep = r.uniform(0.2, 2.2) * r.choice((1, 1, -1)), r.uniform(-0.5, 0.5), r.uniform(-0.35, 0.35)
    v = []
    for i in range(n):
        u = i / (n - 1)                                   # from stalk to tip
        if kind == "gum":
            half = 0.20 * sin(pi * u ** 0.8) ** 0.8 + 0.004
        elif kind == "broad":
            half = 0.62 * sin(pi * min(1, u * 0.97 + 0.03) ** 0.62) ** 0.85 * (1 + 0.05 * (i % 2)) + 0.004
        else:
            half = 0.72 * sin(pi * min(1, u * 0.95 + 0.05) ** 0.70) ** 0.7 * (0.62 + 0.38 * abs(cos(2.5 * pi * u))) + 0.004
        mid = sweep * sin(pi * u)
        for side in (-1, -0.5, 0, 0.5, 1):
            px, py = 2 * u - 1, mid + half * side
            lift = 0.10 * curl * (half * side) ** 2 * 3 + 0.16 * abs(curl) * (2 * u - 1) ** 2 * (0.4 + 0.6 * (u > 0.5)) + twist * px * half * side * 0.5 + 0.03 * sin(9 * u + 4 * side)
            v.append((px, py, lift))
    v = np.array(v) * s
    v[:, 2] -= v[:, 2].min()
    c, q = cos(turn), sin(turn)
    p = np.stack([x + c * v[:, 0] - q * v[:, 1], y + q * v[:, 0] + c * v[:, 1], z + v[:, 2]], -1)
    k.grid(p.reshape(n, 5, 3), look)
    a, b = Vector(p[2]), Vector(p[7])
    k.tube([a + (a - b) * (3.0 if kind == "gum" else 6.5), a, b], 0.0009, look, 5)


def lay(group, name, objects, place):
    for o in objects:
        c = o.copy()
        c.name = f"Set • {name} • {o.name}"
        group.objects.link(c)
        c.matrix_world = place @ o.matrix_world


def ring(scene, matrix):
    """Four collections, each shown in its own shot alone."""
    m, r, home = looks(), random.Random(1943), Matrix(matrix)
    kinds = lambda made: made if isinstance(made, (list, tuple)) else [made]

    def year(shot):
        c = bpy.data.collections.new("Set • " + shot)
        c["only"] = shot
        scene.collection.children.link(c)
        return c, life.Kit()

    def fruit(k, kind, x, y, z, turn):
        shops.crate(Shelf(k, m, at(x, y, z, turn)), r, 0, 0, 0, kind)

    # 1938: a market morning.
    c, k = year("lago-14")
    x, y, t = round_wall(251, 12.45)
    fruit(k, "lemon", x, y, TOP, t)
    x, y, t = round_wall(248.4, 12.40)
    fruit(k, "orange", x, y, TOP, t + 6)
    x, y, t = round_wall(279.0, 12.3)
    fruit(k, "greens", x, y, TOP - 0.05, t)
    x, y, t = round_wall(281.4, 12.3)
    fruit(k, "onion", x, y, TOP - 0.05, t - 4)
    o = k.object("Set • 1938")
    c.objects.link(o)
    o.matrix_world = home
    x, y, t = round_wall(284.6, 11.35)
    lay(c, "1938", kinds(life.bicycle(False, "1b1c1d", 37, 12, None)), home @ at(x, y, FLOOR, t))

    # September 1943: British and Italians hold the town together.
    c, k = year("lago-28")
    x, y, t = round_wall(273.5, 13.55)
    sandbags(k, m["sack"], x, y, t - 4, 2.0, 6, r)
    sandbags(k, m["sack"], x - 0.05, y + 0.31, t - 4, 1.5, 3, r)
    for i, (a, rr, z, turn) in enumerate(((285.4, 12.25, TOP - 0.05, 3), (282.4, 12.25, TOP - 0.05, -4), (284.0, 12.27, TOP + 0.21, 1), (283.4, 10.9, FLOOR, 9))):
        x, y, t = round_wall(a, rr)
        ammunition(k, m, at(x, y, z, t + turn))
    x, y, t = round_wall(278.6, 11.55)
    for s in (-0.28, 0.28):   # a stretcher stood against the wall
        a, b = at(x, y, FLOOR, t) @ Vector((s, 0.0, 0.0)), at(x, y, FLOOR, t) @ Vector((s, -0.95, 2.1))
        k.tube([a, a.lerp(b, 0.5), b], 0.019, m["deal"], 10)
    p = np.array([[(at(x, y, FLOOR, t) @ Vector((-0.28 + 0.56 * i / 12, -0.12 - 0.72 * j / 14 + 0.045 * sin(pi * i / 12), 0.24 + 1.62 * j / 14)))[:] for i in range(13)] for j in range(15)])
    k.grid(p, m["canvas"])
    x, y, t = round_wall(249.5, 12.42)
    ammunition(k, m, at(x, y, TOP, t + 5))
    o = k.object("Set • September 1943")
    c.objects.link(o)
    o.matrix_world = home

    # November 1943: the Germans have it.
    c, k = year("lago-34")
    coil(k, m["iron"], -3.17, -13.91, 0.26, -14.34, 0.42, 15)
    x, y, t = round_wall(279.5, 11.1)
    place = at(x, y, FLOOR + 0.31, 21) @ Matrix.Rotation(radians(97), 4, "X")
    for h in (0.0, 0.058, 0.116):   # a broken crate, empty
        for a, b, cc, d in ((-0.23, 0.23, -0.16, -0.148), (-0.23, 0.23 if h != 0.058 else -0.02, 0.148, 0.16), (-0.23, -0.218, -0.16, 0.16), (0.218, 0.23, -0.16, 0.16)):
            k.box(a, b, cc, d, h, h + 0.05, m["deal"], 0.002, place)
    for i in range(330):   # leaves blown in at the gate
        a, rr = r.gauss(268, 13), r.uniform(9.3, 13.5) * WIDER
        x, y = rr * cos(radians(a)), rr * sin(radians(a))
        s, w = r.uniform(0.022, 0.05), r.uniform(0, 6.28)
        leaf(k, m[r.choice(("dry", "dry", "dry2", "dry3"))], x, y, FLOOR + 0.004, s, w, r)
    for a, rr, w in ((283, 9.9, 0.4), (277, 10.6, 1.9), (288.5, 10.9, 2.7)):
        x, y = rr * WIDER * cos(radians(a)), rr * WIDER * sin(radians(a))
        p = np.array([[(x + 0.21 * (i / 10 - 0.5) * cos(w) - 0.297 * (j / 12 - 0.5) * sin(w), y + 0.21 * (i / 10 - 0.5) * sin(w) + 0.297 * (j / 12 - 0.5) * cos(w), FLOOR + 0.003 + 0.022 * (sin(i / 3 + j / 5 + a) + 1) * (j / 12)) for i in range(11)] for j in range(13)])
        k.grid(p, m["paper"])
    o = k.object("Set • November 1943")
    c.objects.link(o)
    o.matrix_world = home

    # 1948: oranges again, and a child's ball.
    c, k = year("lago-37")
    x, y, t = round_wall(251, 12.45)
    fruit(k, "orange", x, y, TOP, t)
    x, y, t = round_wall(248.3, 12.42)
    fruit(k, "potato", x, y, TOP, t - 5)
    x, y, t = round_wall(279.4, 12.3)
    fruit(k, "artichoke", x, y, TOP - 0.05, t)
    # A rubber ball with a painted band, a little soft, so that it sits on a small flat of its own.
    n, hub = 48, Vector((-0.58, -11.16, FLOOR + 0.1075))
    lean = Matrix.Rotation(radians(38), 3, "X") @ Matrix.Rotation(radians(21), 3, "Y")
    rows = []
    for i in range(n + 1):
        b = pi * i / n
        rad = 0.110 + (0.0011 if abs(i - n / 2) < 0.6 else 0)       # the seam of the mould
        rows.append([(hub + lean @ Vector((rad * sin(b) * cos(a), rad * sin(b) * sin(a), rad * cos(b))))[:] for a in np.arange(72) * 2 * pi / 72])
    p = np.array(rows)
    low = FLOOR + 0.0004
    p[..., 2] = np.where(p[..., 2] < low + 0.012, low + 0.012 * np.exp((p[..., 2] - low - 0.012) / 0.012), p[..., 2])
    k.grid(p, lambda i, j: m["cream"] if n * 0.42 < i < n * 0.57 else m["ball"], True)
    o = k.object("Set • 1948")
    c.objects.link(o)
    o.matrix_world = home
    x, y, t = round_wall(284.6, 11.35)
    lay(c, "1948", kinds(life.bicycle(True, "4d5b4a", -39, -12, None)), home @ at(x, y, FLOOR, t + 180))
    print("SETS", [len(q.objects) for q in bpy.data.collections if q.name.startswith("Set • ")], flush=True)



def speaker(name):
    """Loudspeaker cloth: a bronze thread over a brown one, a millimetre and a half apart, with a slub here and there."""
    t = M.Tree(name)
    at = t.place()
    part = t.add("ShaderNodeSeparateXYZ")
    t.link(at, part.inputs[0])
    n = t.noise(at, 9, 3, 0.6)
    def thread(axis, pitch):
        a = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        t.link(part, a.inputs[0], axis)
        a.inputs[1].default_value = 2 * pi / pitch
        b = t.add("ShaderNodeMath", operation="MULTIPLY")
        t.link(n, b.inputs[0])
        b.inputs[1].default_value = 5.0
        t.link(b, a.inputs[2])
        c = t.add("ShaderNodeMath", operation="SINE")
        t.link(a, c.inputs[0])
        return c
    warp, weft = thread("X", 0.0032), thread("Z", 0.0026)
    over = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.link(warp, over.inputs[0])
    t.link(weft, over.inputs[1])
    high = t.ramp(over.outputs[0], -0.55, 0.65)
    slub = t.ramp(t.noise(at, 260, 2, 0.5).outputs[0], 0.35, 0.75)
    c = t.mix(M.srgb("5b4326"), M.srgb("b99a5c"), high)
    c = t.mix(c, t.mix(c, M.srgb("d8bd84"), 0.5), slub)
    b = t.shader(None, 0.72)
    t.link(c, b.inputs["Base Color"])
    t.link(t.bump(high, 0.8, 0.0006), b.inputs["Normal"])
    return t.mat


def dial(path):
    """The lit scale of a wireless of the time: three wavebands with towns that broadcast. No maker's name is on it."""
    from PIL import Image, ImageDraw, ImageFont

    w, h = 1200, 480
    im = Image.new("RGB", (w, h), (244, 205, 128))
    d = ImageDraw.Draw(im)
    face = ImageFont.truetype(str(next((File(__file__).parent / "fonts").glob("*.ttf"))), 30)
    ink = (58, 30, 12)
    towns = (("MILANO", "ROMA", "BARI", "VIENNA", "PRAGA", "ZAGABRIA"), ("TRIPOLI", "ATENE", "TORINO", "LONDRA", "PARIGI", "SOFIA"), ("16", "19", "25", "31", "41", "49 m"))
    for i, row in enumerate(towns):
        y = 105 + 130 * i
        d.line([(60, y), (w - 60, y)], fill=ink, width=5)
        for k in range(61):
            x = 60 + k * (w - 120) / 60
            d.line([(x, y - (26 if k % 10 == 0 else 14)), (x, y)], fill=ink, width=3)
        for k, name in enumerate(row):
            d.text((90 + k * 180 + 14 * ((k + i) % 3), y + 12), name, fill=ink, font=face)
    d.rectangle([(438, 20), (446, h - 20)], fill=(150, 20, 10))   # the needle
    im.save(path)
    return path


def wireless(scene, matrix, watts=90.0):
    """8 September 1943 in the officers' villa: the wireless is on, the cup is full and nobody is in the room.

    The form of the set follows Italian table models of the late 1930s in general; it copies none. All of it is chosen here."""
    import tempfile

    home, k, c = Matrix(matrix), life.Kit(), bpy.data.collections.new("Set • wireless")
    scene.collection.children.link(c)
    found = lambda name, make: next((m for m in bpy.data.materials if m.name.split(".")[0] == name), None) or make()
    walnut = found("Walnut furniture", lambda: M.boards("Walnut furniture", "wood_table_001", "84583a", 0.28))
    cloth = found("Speaker cloth", lambda: speaker("Speaker cloth"))
    dark, brass, china, coffee = M.paint("Set bakelite", "24160f", 0.22), M.paint("Set brass", "b08a45", 0.3, 1.0), M.paint("Set china", "ece8dc", 0.12), M.paint("Set coffee", "2a1509", 0.08)
    ash, tobacco = M.paint("Set ash", "8d8a84", 0.95), M.paint("Set cigarette", "efeadf", 0.8)
    lit = M.paint("Set dial", "f4cd80", 0.25)
    n, l = lit.node_tree.nodes, lit.node_tree.links
    skin = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    pic, uv = n.new("ShaderNodeTexImage"), n.new("ShaderNodeUVMap")
    pic.image = bpy.data.images.load(str(dial(File(tempfile.mkdtemp()) / "dial.png")))
    pic.image.pack()
    uv.uv_map = "dial"
    l.new(uv.outputs[0], pic.inputs[0])
    l.new(pic.outputs[0], skin.inputs["Base Color"])
    l.new(pic.outputs[0], skin.inputs["Emission Color"])
    skin.inputs["Emission Strength"].default_value = 0.0
    lit["glow"] = 0.75

    # The cabinet, front towards -y, standing on the sideboard with its middle at x, y.
    x, y, z = 23.85, 4.185, 0.60 + 0.95
    wide, deep, high, r = 0.58, 0.29, 0.40, 0.11
    face = y - deep / 2
    edge = [(-wide / 2, 0.022), (wide / 2, 0.022)]
    edge += [(wide / 2 - r + r * cos(a), high - r + r * sin(a)) for a in np.linspace(0, pi / 2, 13)] + [(-wide / 2 + r - r * sin(a), high - r + r * cos(a)) for a in np.linspace(0, pi / 2, 13)]
    ring_ = np.array(edge)
    middle = np.array([0.0, high / 2])
    rows = []
    for back, small in ((0.0, 0.010), (0.003, 0.004), (0.010, 0.0), (deep - 0.004, 0.0), (deep, 0.004)):   # the front edge is rounded
        q = middle + (ring_ - middle) * (1 - small / 0.2)
        rows.append(np.stack([x + q[:, 0], np.full(len(q), face + back), z + q[:, 1]], 1))
    k.grid(np.array(rows), walnut, True, flip=True)
    front, m = rows[0], len(ring_)
    k.add([tuple(p) for p in front], [tuple(range(m))], walnut)
    k.box(x - wide / 2 + 0.012, x + wide / 2 - 0.012, face + 0.012, y + deep / 2 - 0.01, z, z + 0.024, dark, 0.003)
    # Loudspeaker cloth behind three bars, then the dial and the knobs.
    f = face - 0.0005
    # The cloth is stretched on a frame and slackens a little between the bars, which stand well off it and throw a shadow on it.
    k.box(x - 0.250, x + 0.075, f - 0.0012, f + 0.004, z + 0.075, z + 0.350, dark, 0.001)
    e, h = np.meshgrid(np.linspace(-0.250, 0.075, 40), np.linspace(0.075, 0.350, 60))
    slack = 0.0028 * np.abs(np.sin(pi * (h - 0.0675) / 0.0725)) * np.sin(pi * (e + 0.250) / 0.325) ** 0.5 + 0.0012 * np.sin(e * 41 + 3 * np.sin(h * 23))
    k.grid(np.stack([x + e, f - 0.0060 + slack, z + h], -1), cloth)
    for h in (0.140, 0.2125, 0.285):
        k.box(x - 0.258, x + 0.083, f - 0.021, f - 0.006, z + h - 0.0075, z + h + 0.0075, walnut, 0.003)
    for a, b, p, q in ((-0.260, 0.085, 0.062, 0.076), (-0.260, 0.085, 0.349, 0.363), (-0.262, -0.248, 0.062, 0.363), (0.073, 0.087, 0.062, 0.363)):
        k.box(x + a, x + b, f - 0.018, f, z + p, z + q, walnut, 0.003)
    k.box(x + 0.106, x + 0.262, f - 0.004, f, z + 0.202, z + 0.292, brass, 0.002)
    for i, h in ((0.135, 0.017), (0.184, 0.021), (0.233, 0.017)):
        k.turned([(0.0, 0.026), (h * 0.82, 0.026), (h, 0.021), (h, 0.004), (h * 1.12, 0.0)], dark, at=(x + i, f, z + 0.112), axis=(0, -1, 0), n=40)
        k.turned([(h * 1.12, 0.002), (h * 1.30, 0.002), (h * 1.30, 0.0)], brass, at=(x + i, f, z + 0.112), axis=(0, -1, 0), n=40)

    # A cloth over the table, with the lines it was folded along and corners that hang.
    linen, half, deep_, drop, step = found("Washing", lambda: M.paint("Set linen", "f1eee6", 0.9)), 0.829, 0.479, 0.27, 0.0125
    us = np.arange(-half - drop, half + drop + 1e-6, step)
    vs = np.arange(-deep_ - drop, deep_ + drop + 1e-6, step)
    u, v = np.meshgrid(us, vs)
    over_u, over_v = np.maximum(np.abs(u) - half, 0), np.maximum(np.abs(v) - deep_, 0)
    hang = np.hypot(over_u, over_v)
    way = np.arctan2(over_v, over_u)
    corner = np.sin(2 * way) * (hang > 0)
    along = np.where(over_v > 0, u, v)
    swing = 0.004 + hang * (0.13 + 0.05 * np.sin(along * 17 + 1.3 * np.sign(v)) + corner * (0.16 + 0.20 * np.cos(4 * (way - pi / 4))))
    p = np.stack([24.25 + np.clip(u, -half, half) + np.sign(u) * np.cos(way) * swing * (hang > 0), 2.45 + np.clip(v, -deep_, deep_) + np.sign(v) * np.sin(way) * swing * (hang > 0), 0.60 + 0.7645 - np.maximum(hang - 0.002, 0) * 0.985], -1)
    # Ironed folds: low ridges, one way up and then the other, and a faint sag between them.
    flat = np.exp(-(hang / 0.05) ** 2)
    for q, places in ((u, (-0.55, 0.0, 0.55)), (v, (-0.32, 0.0, 0.32))):
        for i, c0 in enumerate(places):
            p[..., 2] += flat * (0.0017 if i % 2 else -0.0009) * np.exp(-np.abs(q - c0) / 0.007) + flat * (0.0006 if i % 2 else 0.0) * np.exp(-((q - c0) / 0.05) ** 2)
    p[..., 2] += flat * 0.0004 * np.sin(u * 9 + 2 * np.sin(v * 7)) * np.sin(v * 11 + 1.0)
    k.grid(p, linen)

    # On the cloth: a cup nobody has drunk, and a cigarette left to burn. smoke.py draws its smoke, from TIP.
    t = 0.60 + 0.7655
    cx, cy = 24.37, 2.66
    k.turned([(0, t + 0.004), (0.042, t + 0.004), (0.072, t + 0.014), (0.074, t + 0.016), (0.044, t + 0.008), (0, t + 0.008)], china, at=(cx, cy, 0), n=72)
    k.turned([(0, t + 0.010), (0.021, t + 0.010), (0.024, t + 0.016), (0.034, t + 0.030), (0.0385, t + 0.045), (0.041, t + 0.064), (0.0400, t + 0.0650), (0.0390, t + 0.064), (0.036, t + 0.045), (0.030, t + 0.030), (0.020, t + 0.018), (0, t + 0.016)], china, at=(cx, cy, 0), n=72)
    k.turned([(0, t + 0.0555), (0.0382, t + 0.0555)], coffee, at=(cx, cy, 0), n=56)
    k.tube([(cx + (0.036 + 0.024 * sin(a)) * 0.96, cy + (0.036 + 0.024 * sin(a)) * 0.28, t + 0.038 + 0.017 * cos(a)) for a in np.linspace(0.0, pi, 17)], 0.0030, china, 12)
    k.tube([(cx - 0.050, cy - 0.032, t + 0.0165), (cx - 0.020, cy - 0.046, t + 0.0155), (cx + 0.012, cy - 0.054, t + 0.0165), (cx + 0.045, cy - 0.057, t + 0.0175)], 0.0016, M.paint("Set spoon", "c9c6bf", 0.18, 1.0), 10)
    ax, ay = 24.64, 2.70
    k.turned([(0, t + 0.004), (0.055, t + 0.004), (0.060, t + 0.008), (0.063, t + 0.027), (0.0615, t + 0.029), (0.0585, t + 0.028), (0.050, t + 0.010), (0, t + 0.009)], dark, at=(ax, ay, 0), n=64)
    way_ = Vector((-0.93, -0.36, 0.0)).normalized()
    lay_ = [Vector((ax, ay, t + 0.0325)) + way_ * d + Vector((0, 0, 0.0)) for d in (0.110, 0.045, 0.030)]
    lay_[0].z += 0.0165
    lay_[2].z -= 0.004
    k.tube([lay_[0], lay_[0].lerp(lay_[1], 0.5), lay_[1]], 0.0040, tobacco, 14)
    k.tube([lay_[1], lay_[1].lerp(lay_[2], 0.5), lay_[2]], [0.0040, 0.0039, 0.0030], ash, 14)
    TIP[:] = lay_[1] + Vector((0, 0, 0.004))
    o = k.object("Set • wireless")
    c.objects.link(o)
    o.matrix_world = home

    # The glass of the dial has its own small mesh, so that the picture lies square on it.
    a, b, p, q = x + 0.110, x + 0.258, z + 0.206, z + 0.288
    me = bpy.data.meshes.new("Dial")
    me.from_pydata([(a, f - 0.0050, p), (b, f - 0.0050, p), (b, f - 0.0050, q), (a, f - 0.0050, q)], [], [(0, 1, 2, 3)])
    layer = me.uv_layers.new(name="dial")
    for i, uvw in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        layer.data[i].uv = uvw
    me.materials.append(lit)
    g = bpy.data.objects.new("Set • dial", me)
    c.objects.link(g)
    g.matrix_world = home

    # The bulb of the lamp over the table, and the little light the dial gives. Both belong to that evening alone.
    e = bpy.data.collections.new("Set • wireless lamps")
    e["only"] = "lago-27"
    scene.collection.children.link(e)
    # The shade throws a pool on the table; a little light comes through its glass and finds the walls.
    for kind, w, size in (("SPOT", watts, 0.05), ("POINT", watts * 0.07, 0.16)):
        q = bpy.data.objects.new("Villa lamp", bpy.data.lights.new("Villa lamp", kind))
        q.data.color, q.data.energy, q.data.shadow_soft_size, q["glow"] = (1.0, 0.70, 0.40), 0.0, size, w
        if kind == "SPOT":
            q.data.spot_size, q.data.spot_blend = radians(136), 0.85
        e.objects.link(q)
        q.matrix_world = home @ Matrix.Translation((24.25, 2.45, CEILING_A - 1.30 - 0.14))
    print("WIRELESS", len(o.data.polygons), "faces", flush=True)
    return c
