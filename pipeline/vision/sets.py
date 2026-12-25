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
import shops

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
    burlap = M.surface("Ring sacking", "plastered_wall_04", "9b8a66", 0.7, 0.9, 0.004, size=0.6)
    return dict(deal=M.timber("Ring deal", "b89c70"), **M.produce("Ring"), sack=burlap, olive=M.boards("Ring army boards", "wood_table_001", "5b5a3c", 0.7),
                khaki=lit("khaki paint", "57553a", 0.55), iron=life.iron("Ring iron", "3a3734", 0.6), rope=lit("rope", "a18a60", 0.95), canvas=lit("stretcher canvas", "8b8466", 0.95), ball=life.enamel("Ring ball", "a5382c", 0.35, 0.05, 0.5, 0.45, 0.3),
                dry=lit("dry leaf", "7f6238", 0.8), dry2=lit("dry leaf, pale", "a08655", 0.8), paper=lit("paper", "cfc6ae", 0.9), stencil=lit("stencil", "cfc8ad", 0.7))


def at(x, y, z, turn=0.0, tip=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z") @ Matrix.Rotation(radians(tip), 4, "X")


def round_wall(angle, r):
    """A place on the ring, by angle from its middle, and the turn that lies along the wall there."""
    a = radians(angle)
    return r * cos(a), r * sin(a), angle + 90


def sandbags(k, look, x, y, turn, long, high, r):
    """Filled bags, laid like bricks and slumped by their own weight."""
    wide, deep, thick = 0.50, 0.28, 0.135
    for row in range(high):
        n = max(1, int(long / wide) - (row % 2))
        for i in range(n):
            u = (i + 0.5 + 0.5 * (row % 2)) * wide - long / 2 + r.uniform(-0.015, 0.015)
            place = at(x, y, FLOOR, turn) @ Matrix.Translation((u, r.uniform(-0.02, 0.02), (row + 0.5) * thick)) @ Matrix.Rotation(radians(r.uniform(-5, 5)), 4, "Z") @ Matrix.Rotation(radians(r.uniform(-3, 3)), 4, "Y")
            nu, nv = 28, 16
            p = np.zeros((nv + 1, nu, 3))
            bump = [r.uniform(0, 6.28) for _ in range(6)]
            for j in range(nv + 1):
                b = -pi / 2 + pi * j / nv
                for q in range(nu):
                    a = 2 * pi * q / nu
                    f = lambda t, e: np.sign(t) * abs(t) ** e
                    w = 1 + 0.035 * sin(3 * a + bump[0]) + 0.03 * sin(5 * a + 2 * b + bump[1]) + 0.02 * sin(9 * a + bump[2])
                    v = Vector((wide / 2 * 1.03 * f(cos(b), 0.45) * f(cos(a), 0.55) * w, deep / 2 * 1.05 * f(cos(b), 0.45) * f(sin(a), 0.6) * w, thick / 2 * 1.10 * f(sin(b), 0.75)))
                    v.z -= 0.012 * (1 - (2 * v.x / wide) ** 2)
                    p[j, q] = place @ v
            k.grid(p, look, True, flip=True)
            # The gathered neck of the bag, tied.
            e = place @ Vector((wide / 2 + 0.01, 0, 0))
            t = place @ Vector((wide / 2 + 0.05, r.uniform(-0.02, 0.02), -0.01))
            k.tube([e, e.lerp(t, 0.5), t], [0.035, 0.018, 0.034], look, 10)


def ammunition(k, m, place, wide=0.58, deep=0.30, high=0.24):
    """A stencilled box with battens and rope handles."""
    k.box(-wide / 2, wide / 2, -deep / 2, deep / 2, 0, high, m["olive"], 0.003, place)
    for s in (-1, 1):
        x = s * (wide / 2 - 0.07)
        k.box(x - 0.03, x + 0.03, -deep / 2 - 0.012, deep / 2 + 0.012, -0.0, high + 0.014, m["olive"], 0.002, place)
        path = [place @ Vector((s * (wide / 2 + 0.004), -0.07 + 0.14 * i / 10, high * 0.62 - 0.05 * sin(pi * i / 10))) + (place.to_3x3() @ Vector((s * 0.03 * sin(pi * i / 10), 0, 0))) for i in range(11)]
        k.tube(path, 0.009, m["rope"], 8)
    for i, w in enumerate((0.16, 0.10, 0.13)):
        k.box(-0.15 + 0.0 * i, -0.15 + w, -deep / 2 - 0.0015, -deep / 2 + 0.001, 0.06 + 0.045 * i, 0.075 + 0.045 * i, m["stencil"], 0, place)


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
    lay(c, "1938", kinds(life.bicycle(False, "1b1c1d", -21, 12, None)), home @ at(x, y, FLOOR, t))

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
    coil(k, m["iron"], -3.0, -13.15, 0.25, -13.55, 0.42, 15)
    x, y, t = round_wall(279.5, 11.1)
    place = at(x, y, FLOOR + 0.31, 21) @ Matrix.Rotation(radians(97), 4, "X")
    for h in (0.0, 0.058, 0.116):   # a broken crate, empty
        for a, b, cc, d in ((-0.23, 0.23, -0.16, -0.148), (-0.23, 0.23 if h != 0.058 else -0.02, 0.148, 0.16), (-0.23, -0.218, -0.16, 0.16), (0.218, 0.23, -0.16, 0.16)):
            k.box(a, b, cc, d, h, h + 0.05, m["deal"], 0.002, place)
    for i in range(330):   # leaves blown in at the gate
        a, rr = r.gauss(268, 13), r.uniform(9.3, 13.5)
        x, y = rr * cos(radians(a)), rr * sin(radians(a))
        s, w = r.uniform(0.022, 0.05), r.uniform(0, 6.28)
        q = [(-1, 0, 0.0), (-0.3, 0.42, 0.10), (0.5, 0.33, 0.12), (1, 0, 0.02), (0.5, -0.33, 0.14), (-0.3, -0.42, 0.06), (0.1, 0, 0.0)]
        v = [(x + s * (px * cos(w) - py * sin(w)), y + s * (px * sin(w) + py * cos(w)), FLOOR + 0.004 + s * (pz * r.uniform(1, 4))) for px, py, pz in q]
        k.add(v, [(6, 0, 1), (6, 1, 2), (6, 2, 3), (6, 3, 4), (6, 4, 5), (6, 5, 0)], m[r.choice(("dry", "dry", "dry2"))])
    for a, rr, w in ((283, 9.9, 0.4), (277, 10.6, 1.9), (288.5, 10.9, 2.7)):
        x, y = rr * cos(radians(a)), rr * sin(radians(a))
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
    Shelf(k, m, Matrix.Identity(4)).ball(-0.55, -10.55, FLOOR + 0.11, 0.11, "ball")
    o = k.object("Set • 1948")
    c.objects.link(o)
    o.matrix_world = home
    x, y, t = round_wall(284.6, 11.35)
    lay(c, "1948", kinds(life.bicycle(True, "4d5b4a", 27, -12, None)), home @ at(x, y, FLOOR, t + 180))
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
    slack = 0.0035 * np.abs(np.sin(pi * (h - 0.0675) / 0.0725)) * np.sin(pi * (e + 0.250) / 0.325) ** 0.5 + 0.0012 * np.sin(e * 41 + 3 * np.sin(h * 23))
    k.grid(np.stack([x + e, f - 0.0045 + slack, z + h], -1), cloth)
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
