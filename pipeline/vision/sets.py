"""What stands in the market ring in the four years the film looks along it: 1938, September 1943, November 1943, 1948.

The camera does not move and nobody is seen. The things left lying about say whose town it is. All of it is chosen here;
no photograph of the ring in those years is known. Coordinates are those of the market drawings, in metres.
"""

import random
from math import cos, pi, radians, sin

import bpy
import numpy as np
from mathutils import Matrix, Vector

import life
import materials as M
import shops

FLOOR, TOP = 0.32, 1.215   # the terrazzo, and the counter and bench tops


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
    return dict(deal=M.boards("Ring deal", "wood_table_001", "b89a6c", 0.75), orange=lit("orange", "dd7f24", 0.45), lemon=lit("lemon", "e3c243", 0.45), leaf=lit("greens", "64833f"), leaf2=lit("artichoke", "56704a"),
                onion=lit("onion", "bd8f58", 0.4), potato=lit("potato", "9c7a4e", 0.8), tomato=lit("tomato", "b03422", 0.3), sack=burlap, olive=M.boards("Ring army boards", "wood_table_001", "5b5a3c", 0.7),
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
    lay(c, "1938", kinds(life.bicycle(False, "1b1c1d")), home @ at(x, y, FLOOR, t, 12))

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
    lay(c, "1948", kinds(life.bicycle(True, "4d5b4a")), home @ at(x, y, FLOOR, t + 180, -12))
    print("SETS", [len(q.objects) for q in bpy.data.collections if q.name.startswith("Set • ")], flush=True)
