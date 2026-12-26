"""What stood behind the glass: rooms, shelves and goods for the shops of the market and of Via Querini Stampalia.

The trades are those remembered in Via Querini Stampalia (Nikos Kafentzis, The Leros Way). No photograph used here shows
the inside of any of them, so their fittings and goods are inferred. The floors, dados, cream walls and opal globes follow
what still stands in the naval hospital and the school (rooms.py). The joinery follows Italian shopfitting of the 1930s:
flush fronts, rounded counters, bright metal strips, stone tops and plain capitals.
"""

import random
from contextlib import contextmanager
from math import cos, pi, sin

import bpy
import numpy as np
from mathutils import Matrix, Vector

import labels
import materials as M
import rooms as R

UP = Vector((0, 0, 1))
BOTTLE = [(0.001, 0), (0.035, 0), (0.037, 0.012), (0.037, 0.165), (0.031, 0.200), (0.0145, 0.232), (0.0130, 0.280), (0.0160, 0.283), (0.0155, 0.300), (0.001, 0.300)]
FLASK = [(0.001, 0), (0.045, 0.004), (0.063, 0.045), (0.066, 0.085), (0.054, 0.135)]
NECK = [(0.052, 0.135), (0.030, 0.170), (0.0135, 0.200), (0.0125, 0.275), (0.0155, 0.278), (0.0150, 0.290), (0.001, 0.290)]
JAR = [(0.001, 0), (0.050, 0), (0.054, 0.010), (0.054, 0.135), (0.044, 0.155), (0.044, 0.165)]
LID = [(0.048, 0.160), (0.048, 0.178), (0.010, 0.184), (0.012, 0.196), (0.001, 0.198)]
TIN = [(0.001, 0), (0.044, 0), (0.044, 0.108), (0.001, 0.108)]
LOAF = [(0.001, 0), (0.066, 0), (0.060, 0.050), (0.036, 0.170), (0.014, 0.265), (0.001, 0.285)]
CHEESE = [(0.001, 0), (0.125, 0), (0.137, 0.012), (0.137, 0.072), (0.125, 0.084), (0.001, 0.084)]
CHURN = [(0.001, 0), (0.150, 0), (0.156, 0.02), (0.156, 0.34), (0.120, 0.42), (0.085, 0.45), (0.085, 0.50), (0.105, 0.505), (0.105, 0.545), (0.03, 0.56), (0.03, 0.585), (0.001, 0.585)]
DEMIJOHN = [(0.001, 0), (0.16, 0.0), (0.195, 0.10), (0.200, 0.22), (0.165, 0.34), (0.080, 0.40)]
SPOUT = [(0.080, 0.40), (0.034, 0.43), (0.030, 0.50), (0.040, 0.505), (0.038, 0.52), (0.001, 0.52)]
JUG = [(0.001, 0), (0.075, 0.0), (0.130, 0.10), (0.142, 0.20), (0.115, 0.31), (0.050, 0.37), (0.045, 0.43), (0.062, 0.45), (0.055, 0.455), (0.040, 0.42)]
CASK = [(0.001, 0), (0.225, 0), (0.262, 0.16), (0.282, 0.40), (0.262, 0.64), (0.225, 0.80), (0.215, 0.80), (0.212, 0.77), (0.001, 0.77)]
SHADE = [(0.030, 0.16), (0.034, 0.10), (0.19, 0.0), (0.185, 0.0), (0.030, 0.095)]
BULB = [(0.001, -0.03), (0.026, -0.012), (0.030, 0.012), (0.020, 0.045), (0.012, 0.075)]


class Store:
    """Everything in one shop, gathered into a single mesh. Points are along the window, back from the glass, and up."""

    def __init__(self, origin, along, back):
        self.o, self.a, self.b = origin, along, back
        self.v, self.f, self.m, self.s, self.slots, self.n = [], [], [], [], [], 0
        self.frames, self.lift = [], 0.0
        self.prints = []        # (first corner, places on the sheet of labels)

    @contextmanager
    def at(self, x, y, turn=0.0):
        """Draw what follows from a point of its own, turned by an angle."""
        self.frames.append((x, y, cos(turn), sin(turn)))
        yield self
        self.frames.pop()

    def add(self, v, f, mat, smooth):
        if mat not in self.slots:
            self.slots.append(mat)
        v = np.array(v, float)
        for x, y, c, s in reversed(self.frames):
            v[:, 0], v[:, 1] = x + v[:, 0] * c - v[:, 1] * s, y + v[:, 0] * s + v[:, 1] * c
        v[:, 2] += self.lift
        self.v.append(v)
        self.f += [tuple(i + self.n for i in q) for q in f]
        self.m += [self.slots.index(mat)] * len(f)
        self.s += [smooth] * len(f)
        self.n += len(v)

    def label(self, kind, x0, x1, y, z0, z1):
        """A printed label on a flat front."""
        a, b, c, d = labels.at(kind, self.pick(x0, z0))
        self.prints.append((self.n, [(a, b), (c, b), (c, d), (a, d)]))
        self.add([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], "print", False)

    def wrap(self, kind, x, y, z, profile, z0, z1, k=1.0, arc=2.3, steps=9):
        """A printed label round the front of something turned, following its profile between two heights."""
        a, b, c, d = labels.at(kind, self.pick(x, z))
        r = [k * float(np.interp(h, [q[1] for q in profile[1:-1]], [q[0] for q in profile[1:-1]])) + 0.0007 for h in (z0, z1)]
        turn = [arc * (i / steps - 0.5) for i in range(steps + 1)]
        self.prints.append((self.n, [(a + (c - a) * i / steps, v) for v in (b, d) for i in range(steps + 1)]))
        self.add([(x + s * sin(q), y - s * cos(q), z + h * k) for s, h in zip(r, (z0, z1)) for q in turn], [(i, i + 1, i + steps + 2, i + steps + 1) for i in range(steps)], "print", True)

    @staticmethod
    def pick(x, z):
        """Which label. It hangs on the place alone, so that nothing else in the shop moves when a label is added. Neighbours of a kind often match, as on a real shelf."""
        return int(abs(round(x / 0.31) * 5 + round(z / 0.09) * 3))

    def turned(self, x, y, z, profile, mat, k=1.0, sides=18, tall=1.0, flat=1.0):
        q = np.arange(sides) * 2 * pi / sides
        rows = [np.column_stack([x + r * k * np.cos(q), y + r * k * flat * np.sin(q), np.full(sides, z + h * k * tall)]) for r, h in profile]
        f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(len(rows) - 1) for j in range(sides)]
        self.add(np.concatenate(rows), f, mat, True)

    def box(self, x0, x1, y0, y1, z0, z1, mat):
        v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        self.add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, False)

    def soft(self, x0, x1, y0, y1, z0, z1, mat, r=0.010):
        """A box with its edges eased: folded cloth, upholstery, enamelled doors."""
        r = min(r, 0.45 * (x1 - x0), 0.45 * (y1 - y0), 0.45 * (z1 - z0))
        lo, hi = (x0, y0, z0), (x1, y1, z1)
        v, at = [], {}
        for c in range(8):
            for k in range(3):
                p = [(hi[i] if c >> i & 1 else lo[i]) + (0 if i == k else -r if c >> i & 1 else r) for i in range(3)]
                at[c, k] = len(v)
                v.append(p)
        f = []
        for k in range(3):
            i, j = [q for q in range(3) if q != k]
            for side in (0, 1):
                c = [side << k | a << i | b << j for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                f.append([at[q, k] for q in c])
            for a in (0, 1):
                for b in (0, 1):
                    c0, c1 = a << i | b << j, a << i | b << j | 1 << k
                    f.append([at[c0, i], at[c0, j], at[c1, j], at[c1, i]])
        f += [[at[c, k] for k in range(3)] for c in range(8)]
        p, mid = np.array(v), (np.array(lo) + np.array(hi)) / 2
        out = lambda q: np.cross(p[q[1]] - p[q[0]], p[q[2]] - p[q[0]]) @ (p[q].mean(0) - mid) > 0
        self.add(v, [q if out(q) else q[::-1] for q in f], mat, True)

    def slab(self, plan, z0, z1, mat):
        """Raise a plan outline between two levels."""
        n = len(plan)
        self.add([(x, y, z0) for x, y in plan] + [(x, y, z1) for x, y in plan], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], mat, False)
        self.add([(x, y, z0) for x, y in plan] + [(x, y, z1) for x, y in plan], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat, n > 8)

    def rod(self, points, r, mat, sides=8):
        """A round bar through a list of points, its bends eased. Give a radius to each point for a limb that tapers."""
        p = np.column_stack([np.array(points, float), np.full(len(points), r) if np.isscalar(r) else np.array(r, float)])
        if len(p) > 2:
            for _ in range(2):
                q = np.empty((2 * len(p) - 2, 4))
                q[0::2], q[1::2] = 0.8 * p[:-1] + 0.2 * p[1:], 0.2 * p[:-1] + 0.8 * p[1:]
                q[0], q[-1] = p[0], p[-1]
                p = q
        p, r = p[:, :3], p[:, 3]
        d = np.gradient(p, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        side = np.cross(d[0], (0, 0, 1.0) if abs(d[0][2]) < 0.9 else (0, 1.0, 0))
        w, rows = np.arange(sides) * 2 * pi / sides, []
        for a, t, r in zip(p, d, r):
            side = side - t * (side @ t)
            side = side / max(np.linalg.norm(side), 1e-9)
            up = np.cross(t, side)
            rows.append(a + r * (np.cos(w)[:, None] * side + np.sin(w)[:, None] * up))
        n = len(rows)
        f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
        self.add(np.concatenate(rows), f + [tuple(range(sides)), tuple(range(n * sides - 1, (n - 1) * sides - 1, -1))], mat, True)

    def coat(self, x, y, z, long, mat):
        """A coat on a hanger, seen from its side or its front."""
        # Thin flannel over wood, cut away below the buttons. The rail runs along y.
        phase = 79 * long
        with self.at(x, y, 0.025 * sin(phase)):
            self.rod([(0, 0, z - 0.095), (0, 0, z + 0.038), (0.021, 0, z + 0.042),
                      (0.026, 0, z + 0.013)], 0.0024, "chrome", 6)
            self.rod([(-0.17, 0, z - 0.125), (0, 0, z - 0.064), (0.17, 0, z - 0.125)], 0.009, "bent")
            top = z - 0.061
            def cloth(t, u, side):
                w = np.interp(t, (0, .055, .14, .48, .83, 1), (.052, .184, .186, .15, .174, .185))
                fold = .007 * sin(14*u + phase + 2*t) + .004 * sin(19*u + phase - 2*t)
                return (w*u + .017*t*sin(phase), side*(.027 + fold) + .004*t*sin(7*t+phase),
                        top - t*long + .013*t**4*sin(7*u+phase))
            ts = (0, .055, .087, .14, .24, .37, .48, .61, .74, .83, .945, 1)
            us = np.linspace(-1, 1, 19)
            n = len(us)*2
            rings = [cloth(t, u, side) for t in ts for side in (-1, 1) for u in us*(-side)]
            self.add(rings, [(j, j+n, j-i+(i+1)%n+n, j-i+(i+1)%n) for j in range(len(rings)-n)
                             for i in (j%n,)] + [tuple(range(n))], mat, True)
            for side in (-1, 1):
                # Sleeve seam, hanging cuff and narrow lapel.
                end = min(.82, long*.87)
                self.rod([(side*u, -.005, top-d) for u,d in ((.14,.068),(.193,.096),(.194,.23),
                          (.185,.36),(.202,end-.1),(.207,end))], (.019,.034,.036,.032,.031,.032), mat, 12)
                self.rod([(side*.207,-.005,top-end), (side*.207,-.005,top-end+.008)], .0325, mat, 12)
                for vs in [[(.018,.01),(.074,.012),(.106,.118),(.065,.109)],
                           [(.018,.018),(.12,.128),(.013,.382),(.004,.32)]]:
                    self.add([(side*u,-.038,top-d) for u,d in vs], [(0,1,2,3)], mat, False)
            for d in (.39,.473,.556):
                self.ball(.006, -.034, top-d, .007, "dark")

    def ball(self, x, y, z, r, mat, flat=1.0, long=1.0, turn=0.0):
        p = []
        for i in range(7):
            for j in range(10):
                a, b = pi * i / 6, 2 * pi * j / 10
                u, w = r * long * sin(a) * cos(b), r * sin(a) * sin(b)
                p.append((x + u * cos(turn) - w * sin(turn), y + u * sin(turn) + w * cos(turn), z + r * flat * cos(a)))
        self.add(p, [(i * 10 + j, i * 10 + (j + 1) % 10, i * 10 + 10 + (j + 1) % 10, i * 10 + 10 + j) for i in range(6) for j in range(10)], mat, True)

    def cloth(self, x0, x1, y, z0, z1, mat, waves=9, deep=0.022):
        """A gathered curtain on a rod."""
        n = max(24, int((x1 - x0) * 60))
        x = np.linspace(x0, x1, n)
        rows = []
        for i, z in enumerate(np.linspace(z1, z0, 7)):
            k = 0.45 + 0.55 * i / 6
            rows.append(np.column_stack([x, y + deep * k * np.sin(2 * pi * waves * (x - x0) + 0.6 * np.sin(3.1 * x + 0.3 * i)), np.full(n, z)]))
        self.add(np.concatenate(rows), [(i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j) for i in range(6) for j in range(n - 1)], mat, True)

    def make(self, name, mats, group):
        v = np.concatenate(self.v)
        w = np.array(self.o)[None] + v[:, :1] * np.array(self.a)[None] + v[:, 1:2] * np.array(self.b)[None] + v[:, 2:] * np.array([[0, 0, 1.0]])
        me = bpy.data.meshes.new(name)
        me.from_pydata(w.tolist(), [], self.f)
        for m in self.slots:
            me.materials.append(mats[m])
        me.polygons.foreach_set("material_index", np.array(self.m, np.int32))
        me.polygons.foreach_set("use_smooth", np.array(self.s, bool))
        if self.prints:
            uv = np.zeros((self.n, 2), np.float32)
            for first, places in self.prints:
                uv[first:first + len(places)] = places
            corner = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", corner)
            me.uv_layers.new(name="print").data.foreach_set("uv", uv[corner].ravel())
        me.update()
        o = bpy.data.objects.new(name, me)
        group.objects.link(o)
        return o


def basket(st, x, y, z, r, k, fruit):
    """A round basket heaped with fruit."""
    st.turned(x, y, z, [(0.001, 0), (0.15, 0), (0.185, 0.07), (0.20, 0.15), (0.206, 0.165), (0.19, 0.15), (0.17, 0.08)], "wicker", k, 24)
    for ring, count, up in ((0.142, 15, 0.12), (0.075, 9, 0.150), (0.10, 11, 0.165), (0.045, 6, 0.20), (0.0, 1, 0.225)):
        for i in range(count):
            a = 2 * pi * (i + r.random() * 0.4) / count
            st.ball(x + ring * k * cos(a), y + ring * k * sin(a), z + (up + r.uniform(-0.006, 0.006)) * k, 0.037 * k * r.uniform(0.9, 1.1), fruit if not isinstance(fruit, tuple) else r.choice(fruit), 0.95)


def loaf(st, x, y, z, turn, kind="round"):
    """Hand formed, flat where it met the oven floor. Three kinds that any Italian baker had: a round loaf of about a kilo slashed crosswise, a long one slashed
    on the slant, and a small one with a single cut. Each slash is an actual dip in the crust, and paler, as it is where the dough opened last."""
    r = random.Random(str((round(x, 3), round(y, 3), round(z, 3), kind)))
    rx, ry, high = {"round": (0.122, 0.116, 0.098), "long": (0.126, 0.050, 0.066), "small": (0.064, 0.044, 0.050)}[kind]
    rx, ry, high = rx * r.uniform(0.92, 1.06), ry * r.uniform(0.94, 1.08), high * r.uniform(0.88, 1.10)
    phase, tilt, bend = r.random() * 6, r.uniform(0.22, 0.38), r.uniform(-0.09, 0.09)
    n, m = 48, 71 if kind != "small" else 41
    t, a = np.meshgrid(np.linspace(-1.52, 1.52, m), np.arange(n) * 2 * pi / n, indexing="ij")
    u, v, h = np.sin(t), np.cos(t) * np.cos(a), np.cos(t) * np.sin(a)
    if kind == "round":
        k = r.uniform(-0.5, 0.5)
        lines = [np.abs((u * cos(k + q) + v * sin(k + q)) - c) for q in (0, pi / 2) for c in (r.uniform(-0.06, 0.06),)]
    elif kind == "long":
        lines = [np.abs(u - tilt * v - c) for c in np.linspace(-0.62, 0.62, r.choice((4, 5))) + r.uniform(-0.03, 0.03)]
    else:
        lines = [np.abs(v - r.uniform(-0.1, 0.1)) + np.maximum(0, np.abs(u) - 0.6)]
    broad = {"round": 0.050, "long": 0.055, "small": 0.12}[kind]
    cut = np.exp(-(np.min(lines, axis=0) / broad) ** 2) * np.clip(h * 2.2 - 0.5, 0, 1)
    lump = 0.020 * np.sin(5 * u + 3 * v + phase) + 0.012 * np.sin(11 * u - 7 * v + 2 * phase)
    p = np.stack((rx * u * (1 + lump), ry * v * (1 + 1.5 * lump) + bend * rx * (u * u - 0.4), high * np.maximum(0, 0.24 + 0.76 * h + lump * np.clip(h * 3, 0, 1) - 0.13 * cut)), -1).reshape(-1, 3)
    with st.at(x, y, turn):
        start = len(st.m)
        st.add(p + (0, 0, z), [(j, j - i + (i + 1) % n, j - i + (i + 1) % n + n, j + n) for j in range(len(p) - n)
               for i in (j % n,)] + [tuple(range(n))[::-1], tuple(range(len(p) - n, len(p)))], r.choice(("crust", "crust", "crust", "rye")), True)
        if "crumb" not in st.slots:
            st.slots.append("crumb")
        for j in np.flatnonzero((cut[1:] + cut[:-1]) * 0.5 > 0.55):
            st.m[start + j] = st.slots.index("crumb")


def row(st, r, x0, x1, y, z, kinds, gap=(0.012, 0.05)):
    """Stand goods side by side along a shelf."""
    x = x0
    while True:
        k = r.choice(kinds)
        if k == "bread":        # bread is baked by the trayful: a run of one kind close together, then a run of another, the long ones end to the front
            kind = r.choice(("round", "round", "long", "small"))
            half = {"round": 0.133, "long": 0.060, "small": 0.049}[kind]
            for _ in range({"round": r.randint(2, 4), "long": r.randint(3, 6), "small": r.randint(4, 8)}[kind]):
                if x + 2 * half > x1:
                    return
                for back in ((0.0,) if kind != "small" else (-0.055, 0.060)):
                    loaf(st, x + half, y + back + r.uniform(-0.010, 0.010), z, (pi / 2 if kind != "round" else 0) + r.gauss(0, 0.05 if kind != "round" else 1.5), kind)
                x += 2 * half + r.uniform(0.001, 0.010)
            x += r.uniform(0.03, 0.16)
            continue
        wide = {"bottle": 0.037, "flask": 0.066, "jar": 0.054, "tin": 0.045, "loaf": 0.066, "cheese": 0.137, "box": 0.075, "can": 0.085, **WIDE}[k]
        if x + 2 * wide > x1:
            return
        c, q = x + wide, y + r.uniform(-0.012, 0.012)
        if k == "bottle":
            tall = r.uniform(0.93, 1.05)
            st.turned(c, q, z, BOTTLE, r.choice(("green", "green", "brown", "clear")), tall, 14)
            st.wrap("bottle", c, q, z, BOTTLE, 0.050, 0.135, tall, 2.6)
        elif k == "flask":
            st.turned(c, q, z, FLASK, "straw", 1, 16)
            st.turned(c, q, z, NECK, "green", 1, 14)
        elif k == "jar":
            tall = r.uniform(0.9, 1.1)
            st.turned(c, q, z, JAR, r.choice(("clear", "olive", "amber")), tall, 16)
            st.wrap("jar", c, q, z, JAR, 0.050, 0.102, tall, 1.75)
            st.turned(c, q, z, LID, "tin", 1, 16)
        elif k == "tin":
            for i in range(r.randint(1, 3)):
                st.turned(c, q, z + 0.109 * i, TIN, r.choice(("red", "cream", "blue", "tin")), 1, 16)
                st.wrap("tin", c, q, z + 0.109 * i, TIN, 0.006, 0.102, 1.0, 2.75, 11)
        elif k == "loaf":
            st.turned(c, q, z, LOAF, "blue", r.uniform(0.9, 1.1), 16)
        elif k == "cheese":
            for i in range(r.randint(1, 3)):
                st.turned(c + r.uniform(-0.01, 0.01), q, z + 0.085 * i, CHEESE, r.choice(("rind", "cheese")), 1, 24)
        elif k == "box":
            tall = r.choice((0.10, 0.16, 0.2))
            st.box(c - 0.07, c + 0.07, q - 0.05, q + 0.05, z, z + tall, r.choice(("red", "cream", "card", "blue")))
            st.label("box", c - 0.068, c + 0.068, q - 0.0507, z + 0.002, z + tall - 0.002)
        elif k in WIDE:
            item(st, r, k, c, q, z)
        else:
            st.box(c - 0.08, c + 0.08, q - 0.055, q + 0.055, z, z + 0.29, r.choice(("cream", "olive", "tin")))
            st.label("can", c - 0.077, c + 0.077, q - 0.0557, z + 0.012, z + 0.278)
        x += 2 * wide + r.uniform(*gap)


# The rooms --------------------------------------------------------------------

# Each trade: the word painted over its shelves, how its walls are finished to shoulder height, what its joinery and its
# counter are faced with, what stands on the shelves, and what stands in the window.
TRADES = dict(
    mescita=("MESCITA", "green", "maple", "lacquer", ("bottle", "bottle", "flask", "bottle"), ("flask", "bottle", "bottle")),
    calzolaio=("CALZOLAIO", "ochre", "maple", "maple", ("box", "carton", "carton"), ("shoes",)),
    frutta=("FRUTTA E VERDURA", "tile", "cream", "white", ("jar", "bottle", "can"), ("fruit",)),
    salsamenteria=("SALSAMENTERIA", "tile", "cream", "white", ("cheese", "can", "jar", "cheese", "bottle"), ("cheese", "can", "jar", "flask")),
    merceria=("MERCERIA", "grey", "maple", "maple", ("carton", "reel", "reel", "fold"), ("reel", "fold", "reel")),
    emporio=("EMPORIO", "ochre", "maple", "lacquer", ("tin", "can", "pan", "carton", "jar"), ("pan", "tin", "jug", "can")),
    tabacchi=("SALI E TABACCHI", "green", "veneer", "veneer", ("packet", "packet", "carton"), ("packet", "carton", "packet")),
    panificio=("PANIFICIO", "tile", "maple", "white", ("bread", "bread"), ("bread", "bread", "bread")),
    abbigliamento=("ABBIGLIAMENTO", "grey", "maple", "maple", ("bolt", "fold", "fold"), ("torso",)),
    latteria=("LATTERIA", "tile", "white", "white", ("cheese", "bottle", "jar", "tin"), ("cheese", "jar", "pan")),
    drogheria=("DROGHERIA", "ochre", "cream", "maple", ("jar", "tin", "loaf", "jar", "can"), ("loaf", "tin", "jar", "can")),
    ghiaccio=("ACQUA E GHIACCIO", "tile", "white", "zinc", ("siphon", "bottle", "siphon"), ("siphon", "bottle")),
    barbiere=("BARBIERE", "tile", "white", "white", ("perfume", "bottle", "jar"), ("perfume", "jar")),
    modista=("MODISTA", "rose", "cream", "cream", ("carton", "reel", "hat"), ("hat",)),
    sartoria=("SARTORIA", "grey", "cream", "veneer", ("bolt", "bolt", "fold"), ("torso",)),
    profumi=("PROFUMI", "rose", "cream", "black", ("perfume", "perfume", "carton"), ("perfume",)))


def kind_of(text):
    """The trade a shop sign stands for."""
    words = text.lower().split()
    for w in words:
        if w in TRADES:
            return w
    known = dict(acqua="ghiaccio", sali="tabacchi", calzature="calzolaio", forno="panificio", pane="panificio", sovrano="profumi", vini="mescita", salumeria="salsamenteria")
    return next((known[w] for w in words if w in known), "emporio")


KEPT = {}


def paints():
    """The materials, made once and used by every shop."""
    if KEPT and all(n in bpy.data.materials for n in KEPT.values()):
        return {k: bpy.data.materials[n] for k, n in KEPT.items()}
    lit = lambda n, c, **k: M.paint("Shop " + n, c, **k)
    glass = lambda n, c: M.glass("Shop glass " + n, c)
    out = dict(
        # The room.
        wall=R.wall("Shop wall"), ceiling=R.wall("Shop ceiling", R.CEILING), floor=R.terrazzo("Shop floor", ("bdb39d", ("f3ecdb", "e8dec9", "f7f2e6", "d3c7ae", "9d9380", "ece3d0"))), border=R.terrazzo("Shop floor border", R.BLACKS, gap=0.0),
        tile=R.glazed("Shop wall tile"), line=lit("dado line", "5b3a2c", rough=0.4), opal=R.opal("Shop lit globe"), bulb=lit("opal glass", "f4ead2", rough=0.2),
        **{"dado " + k: R.oil("Shop dado " + k, c) for k, c in dict(green="a9bda0", ochre="dcb685", grey="b3bcbb", rose="ddb7a0").items()},
        # Joinery and counters.
        veneer=R.veneer("Shop walnut", "9a7048"), maple=R.veneer("Shop maple", "d6b386"), lacquer=lit("green lacquer", "6f9080", rough=0.12), black=lit("black glass", "17181b", rough=0.05),
        marble=R.marble("Shop marble"), zinc=lit("zinc top", "a9aca9", rough=0.28, metal=0.95), chrome=lit("chrome", "d3d5d4", rough=0.10, metal=1.0), gold=lit("gilt", "bf9343", rough=0.22, metal=1.0),
        brass=lit("brass", "b58a40", rough=0.26, metal=1.0), iron=lit("black iron", "202122", rough=0.45), glass=M.glass("Shop case glass"), mirror=lit("mirror", "d5dad8", rough=0.0, metal=1.0),
        bent=R.veneer("Shop bentwood", "755539", 0.34), deal=M.timber("Shop deal", "c3a87c"), oak=M.boards("Shop oak", hexa="8a6440"), wood=M.boards("Shop shelving", hexa="8a6440"),
        lettering=lit("lettering", "24443c", rough=0.3), enamel=lit("enamel", "eeebe1", rough=0.16),
        # Goods.
        green=lit("bottle green", "33704a", rough=0.05), brown=lit("bottle brown", "7a4a22", rough=0.05), clear=glass("pale", "dbe8e0"), blue2=glass("blue", "8fb7cf"), rose2=glass("rose", "e6b7a8"),
        olive=lit("jar olive", "7c7a3c", rough=0.12), amber=glass("amber", "e2ae5a"), straw=M.pebbles("Shop straw", "cfb173", "967a44", 60, 0.5), wicker=M.pebbles("Shop wicker", "b8935a", "775a34", 45, 0.5),
        tin=lit("tin", "b4b6b1", rough=0.30, metal=0.9), red=lit("label red", "a3352a", rough=0.40), cream=lit("cream lacquer", "ece2c8", rough=0.25), white=lit("white enamel", "f2efe6", rough=0.14),
        blue=lit("sugar paper", "4a6a92", rough=0.75), green2=lit("label green", "4f7a5c", rough=0.45), rose=lit("rose paper", "d9a596", rough=0.6), card=lit("card", "b89c74", rough=0.85),
        crust=M.crust("Shop crust", "a9794a", "7c5230"),
        rye=M.crust("Shop rye", "86643f", "68492f", 0.9),
        crumb=M.crust("Shop crust, opened", "c49a68", "b08150", 0.3),
        rind=lit("rind", "b58a45", rough=0.55), cheese=lit("cheese", "e3cd94", rough=0.5), bread=lit("bread", "bd8245", rough=0.75), salami=lit("salami skin", "8f4a3c", rough=0.6), ham=lit("ham", "b87f58", rough=0.55),
        **M.produce("Shop"), sack=lit("sack", "b8a279", rough=0.95), bean=M.pebbles("Shop beans", "ddcfa8", "b09967", 60, 0.5),
        jug=lit("water jug", "c07d55", rough=0.85), hoop=lit("hoop", "3b3a38", rough=0.5, metal=0.8), ice=lit("ice", "d9e8ea", rough=0.06), dark=lit("dark", "26231f", rough=0.6),
        print=labels.material(), cloth=lit("curtain", "eee7d6", rough=0.95), shirting=M.suiting("Shop blue shirting", "a7b5c2", 0.02), navy=M.suiting("Shop navy serge", "20262f"), coal=M.suiting("Shop charcoal flannel", "333333", 0.16), loden=M.suiting("Shop loden", "3e4132", 0.10), grey=M.suiting("Shop grey flannel", "72706b", 0.18), brown2=M.suiting("Shop brown tweed", "4c3e32", 0.26), silk=M.suiting("Shop tie silk", "4d2024", 0.05, sheen=0.6, rough=0.5), silk2=M.suiting("Shop tie silk, blue", "26303f", 0.05, sheen=0.6, rough=0.5), leather=lit("leather", "7a4a2c", rough=0.30))
    KEPT.clear()
    KEPT.update({k: m.name for k, m in out.items()})
    return out


def bays(objects, pane, centre, gap=0.75):
    """Group the outer glass faces of each shopfront: yields name, a point on the glass, the way along it, the way in, and its limits."""
    for o in objects:
        idx = {i for i, s in enumerate(o.material_slots) if s.material == pane}
        if not idx:
            continue
        m, r, rows = o.matrix_world, o.matrix_world.to_3x3(), []
        for f in o.data.polygons:
            if f.material_index in idx and f.area > 0.03:
                n, c = (r @ f.normal).normalized(), m @ f.center
                if abs(n.z) < 0.1 and n.dot((c - centre) * Vector((1, 1, 0))) > 0.3 * (c - centre).to_2d().length:
                    rows.append((n, [m @ o.data.vertices[v].co for v in f.vertices]))
        while rows:
            n0, p0 = rows[0]
            along = Vector((-n0.y, n0.x, 0)).normalized()
            same = [q for q in rows if q[0].dot(n0) > 0.985 and abs((q[1][0] - p0[0]).dot(n0)) < 0.35]
            rows = [q for q in rows if not any(q is s for s in same)]
            spans = sorted((min((v - p0[0]).dot(along) for v in p), max((v - p0[0]).dot(along) for v in p), p) for _, p in same)
            group = [spans[0]]
            for s in spans[1:] + [None]:
                if s and s[0] - max(g[1] for g in group) < gap:
                    group.append(s)
                    continue
                a, b = min(g[0] for g in group), max(g[1] for g in group)
                z = [v.z for g in group for v in g[2]]
                if b - a > 0.6 and max(z) - min(z) > 0.8:
                    yield o.name, p0[0] - UP * p0[0].z, along, -n0, a, b, min(z), max(z)
                group = [s]


def around(x0, x1, y0, y1, r, both=True):
    """The plan of a counter with its corners towards the shop rounded off."""
    q = [(x0, y1)] + [(x0 + r - r * cos(a), y0 + r - r * sin(a)) for a in np.linspace(0, pi / 2, 7)]
    q += [(x1 - r + r * sin(a), y0 + r - r * cos(a)) for a in np.linspace(0, pi / 2, 7)] if both else [(x1, y0)]
    return q + [(x1, y1)]


def words(st, text, x, y, z, size, mat, proud=0.006):
    """Sans-serif capitals, cut from thin sheet or painted, centred on x and facing the street."""
    from pathlib import Path
    c = bpy.data.curves.new("Word", "FONT")
    c.font = bpy.data.fonts.load(str(Path(__file__).resolve().parent / "fonts" / "JosefinSans-SemiBold.ttf"), check_existing=True)
    c.body, c.size, c.extrude, c.align_x, c.align_y, c.space_character, c.resolution_u = text, size, proud / 2, "CENTER", "CENTER", 1.15, 4
    o = bpy.data.objects.new("Word", c)
    me = bpy.data.meshes.new_from_object(o)
    if me.polygons:
        st.add([(x + v.co.x, y - proud / 2 - v.co.z, z + v.co.y) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], mat, False)
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(c)
    bpy.data.meshes.remove(me)


def chair(st, x, y, turn, mat="bent"):
    """A bentwood café chair, as still used in the school portico."""
    with st.at(x, y, turn):
        st.turned(0, 0, 0.445, [(0.001, 0), (0.195, 0), (0.205, 0.012), (0.200, 0.028), (0.17, 0.024), (0.001, 0.022)], mat, 1, 24)
        st.turned(0, 0, 0.23, [(0.178, 0), (0.190, 0.008), (0.178, 0.016), (0.168, 0.008), (0.178, 0)], mat, 1, 24)
        for k in (-1, 1):
            st.rod([(0.13 * k, -0.14, 0.45), (0.15 * k, -0.165, 0.22), (0.175 * k, -0.20, 0.0)], 0.013, mat)
            st.rod([(0.175 * k, 0.225, 0.0), (0.165 * k, 0.175, 0.30), (0.165 * k, 0.165, 0.47), (0.160 * k, 0.205, 0.72), (0.125 * k, 0.225, 0.85), (0.0, 0.232, 0.89)], 0.013, mat)
            st.rod([(0.075 * k, 0.17, 0.46), (0.080 * k, 0.20, 0.66), (0.045 * k, 0.212, 0.76), (0.0, 0.214, 0.785)], 0.009, mat)


def table(st, x, y, z=0.74, r=0.31):
    st.turned(x, y, z, [(0.001, 0), (r, 0), (r + 0.004, 0.012), (r, 0.024), (0.001, 0.024)], "marble", 1, 36)
    st.turned(x, y, 0, [(0.001, 0), (0.20, 0), (0.20, 0.014), (0.06, 0.05), (0.026, 0.09), (0.026, z - 0.05), (0.10, z - 0.004), (0.001, z - 0.004)], "iron", 1, 24)


def torso(st, x, y, z, coat, high=0.62):
    """A tailor's dummy in a jacket, shirt and tie, on a turned stand. Its front is towards the street."""
    st.turned(x, y, z, [(0.001, 0), (0.15, 0), (0.15, 0.02), (0.03, 0.05), (0.018, 0.08), (0.018, high)], "bent", 1, 20)
    levels = np.array([(-0.17, 0.202, 0.136), (-0.03, 0.194, 0.131), (0.11, 0.172, 0.118), (0.25, 0.184, 0.127), (0.39, 0.201, 0.134), (0.49, 0.206, 0.124), (0.545, 0.196, 0.106),
                       (0.580, 0.160, 0.088), (0.602, 0.108, 0.072), (0.616, 0.066, 0.060)])
    tall = np.concatenate([np.linspace(-0.17, 0.49, 24), np.linspace(0.505, 0.616, 9)])
    wide, deep = (np.interp(tall, levels[:, 0], levels[:, i]) for i in (1, 2))
    wide[1:-1], deep[1:-1] = (0.25 * q[:-2] + 0.5 * q[1:-1] + 0.25 * q[2:] for q in (wide, deep))
    fold = lambda a, h: 0.0022 * np.sin(5 * a + 9 * h) + 0.0030 * np.sin(26 * h + 2.1 * np.cos(a)) * np.exp(-((h - 0.12) / 0.12) ** 2) + 0.004 * np.sin(3 * a + 1.0) * max(0.0, -h) / 0.17
    with st.at(x, y):
        b, n = z + high, 40
        a = np.arange(n) * 2 * pi / n
        rows = [np.column_stack([(w + fold(a, h)) * np.cos(a), (d + fold(a, h)) * np.sin(a), np.full(n, b + h)]) for h, w, d in zip(tall, wide, deep)]
        faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(tall) - 1) for k in range(n)]
        st.add(np.concatenate(rows), faces + [tuple(range(n))[::-1]], coat, True)

        def front(u, h, off):
            w, d = np.interp(h, tall, wide), np.interp(h, tall, deep)
            t = -np.arccos(np.clip(u / w, -1, 1))
            f = fold(t, h)
            return (u, (d + f) * np.sin(t) - off, b + h)

        def patch(heights, inner, outer, off, mat, turned=True):
            """Cloth lying on the front between two edges, its rim turned down to the jacket."""
            across = (0, 0, 0.25, 0.5, 0.75, 1, 1) if turned else (0, 0.5, 1)
            lift = (0, off, off, off, off, off, 0) if turned else (off,) * 3
            v = [front(p + (q - p) * c, h, e) for h, p, q in zip(heights, inner, outer) for c, e in zip(across, lift)]
            m = len(across)
            f = [(i * m + k, i * m + k + 1, i * m + m + k + 1, i * m + m + k) for i in range(len(heights) - 1) for k in range(m - 1)]
            st.add(v, f if outer[len(outer) // 2] > inner[len(inner) // 2] else [q[::-1] for q in f], mat, True)

        up = np.linspace(0.27, 0.605, 14)
        gape = np.interp(up, (0.27, 0.605), (0.001, 0.047))
        patch(up, -gape - 0.01, gape + 0.01, 0.0015, "cloth", False)
        patch(up[4:], np.interp(up[4:], (0.36, 0.57, 0.605), (-0.024, -0.013, -0.017)), np.interp(up[4:], (0.36, 0.57, 0.605), (0.024, 0.013, 0.017)), 0.006, "silk2" if coat == "brown2" else "silk")
        for k in (-1, 1):
            low = np.array([0.255, 0.30, 0.35, 0.40, 0.44, 0.462, 0.468])
            patch(low, k * np.interp(low, up, gape), k * (np.interp(low, up, gape) + np.array([0.004, 0.028, 0.045, 0.058, 0.068, 0.073, 0.045])), 0.0075, coat)
            neck = np.array([0.462, 0.475, 0.50, 0.53, 0.56, 0.59, 0.607])
            patch(neck, k * np.interp(neck, up, gape), k * (np.interp(neck, up, gape) + np.array([0.036, 0.060, 0.058, 0.050, 0.044, 0.036, 0.026])), 0.0085, coat)
            patch(np.linspace(0.015, 0.062, 4), np.full(4, k * 0.068), np.full(4, k * 0.152), 0.006, coat)
            # Sleeves hang a little forward, full at the shoulder and creased at the elbow.
            st.rod([(0.158 * k, 0.004, b + 0.535), (0.200 * k, 0.004, b + 0.500), (0.228 * k, 0.004, b + 0.40), (0.238 * k, 0.0, b + 0.26), (0.238 * k, -0.012, b + 0.20), (0.234 * k, -0.030, b + 0.10),
                    (0.226 * k, -0.052, b - 0.045)], (0.050, 0.064, 0.062, 0.055, 0.056, 0.049, 0.041), coat, 16)
        patch(np.linspace(-0.17, 0.268, 12), np.full(12, 0.010), np.full(12, 0.0125), 0.0012, "dark", False)
        patch(np.linspace(0.365, 0.385, 3), np.full(3, 0.080), np.full(3, 0.138), 0.004, coat)
        patch(np.linspace(0.384, 0.402, 3), np.array([0.088, 0.090, 0.094]), np.array([0.132, 0.130, 0.108]), 0.005, "cloth", False)
        for h in (0.22, 0.115, 0.01):
            st.ball(-0.004, front(-0.004, h, 0.002)[1], b + h, 0.0085, "dark", 1.0, 1.0)
        st.turned(0, 0, b + 0.602, [(0.066, 0), (0.062, 0.042), (0.055, 0.046), (0.052, 0.03)], "cloth", 1, 24, 1, 0.92)
        st.turned(0, 0, b + 0.60, [(0.052, 0), (0.050, 0.085), (0.044, 0.095), (0.012, 0.10), (0.010, 0.115), (0.001, 0.118)], "bent", 1, 20, 1, 0.92)


def shoe(st, x, y, z, turn, mat):
    """One leather shoe, toe towards the street."""
    with st.at(x, y, turn):
        st.ball(0, -0.055, z + 0.028, 0.040, mat, 0.72, 1.0)
        st.ball(0, -0.105, z + 0.024, 0.037, mat, 0.62, 1.0)
        st.ball(0, 0.0, z + 0.036, 0.038, mat, 0.95, 0.92)
        st.turned(0, 0.055, z + 0.012, [(0.034, 0), (0.037, 0.03), (0.032, 0.062), (0.027, 0.064), (0.026, 0.05)], mat, 1, 14, 1, 1.35)
        st.box(-0.032, 0.032, -0.135, 0.02, z, z + 0.008, "dark")
        st.box(-0.028, 0.028, 0.03, 0.095, z, z + 0.024, "dark")


def item(st, r, k, c, q, z):
    """One thing on a shelf. Returns nothing; row() leaves the room it needs."""
    if k == "packet":
        for i in range(r.randint(2, 6)):
            st.box(c - 0.043 + r.uniform(-0.003, 0.003), c + 0.043, q - 0.03, q + 0.03, z + 0.024 * i, z + 0.024 * i + 0.0225, r.choice(("cream", "blue", "red", "green2", "white")))
    elif k == "carton":
        w, h = r.uniform(0.13, 0.155), r.uniform(0.095, 0.115)
        for i in range(r.randint(1, 3)):
            t = r.choice(("white", "cream", "card", "cream"))
            st.box(c - w, c + w, q - 0.085, q + 0.08, z + h * i, z + h * i + h * 0.97, t)
            st.box(c - 0.045, c + 0.045, q - 0.087, q - 0.084, z + h * (i + 0.28), z + h * (i + 0.72), "white" if t != "white" else "blue")
            st.rod([(c - 0.030, q - 0.0872, z + h * (i + 0.56)), (c + 0.030, q - 0.0872, z + h * (i + 0.56))], 0.0011, "dark", 4)      # a line of handwriting: size and number
            st.rod([(c - 0.030, q - 0.0872, z + h * (i + 0.42)), (c + 0.008, q - 0.0872, z + h * (i + 0.42))], 0.0011, "dark", 4)
    elif k == "reel":
        t = r.choice(("red", "blue", "green2", "rose", "cream", "gold", "white"))
        for i in range(r.randint(1, 3)):
            st.turned(c, q, z + 0.042 * i, [(0.001, 0), (0.056, 0), (0.056, 0.004), (0.050, 0.005), (0.050, 0.035), (0.056, 0.036), (0.056, 0.040), (0.001, 0.040)], t if i % 2 else r.choice(("red", "blue", "rose", "gold", "green2")), 1, 18)
    elif k == "fold":
        for i in range(r.randint(3, 6)):
            d = r.uniform(-0.004, 0.004)
            st.soft(c - 0.135 + d, c + 0.135 + d, q - 0.10, q + 0.10, z + 0.032 * i, z + 0.032 * i + 0.030, r.choice(("white", "cream", "shirting", "cloth", "grey", "white")))
    elif k == "bolt":
        for i in range(r.randint(1, 3)):
            t = r.choice(("navy", "grey", "brown2", "cream", "loden", "coal"))
            st.soft(c - 0.30, c + 0.30, q - 0.09, q + 0.09, z + 0.078 * i, z + 0.078 * i + 0.074, t, 0.03)
    elif k == "pan":
        t = r.choice(("white", "blue", "white", "cream"))
        for i in range(r.randint(1, 3)):
            s = 1 - 0.12 * i
            st.turned(c, q, z + 0.075 * i, [(0.001, 0), (0.085, 0), (0.105, 0.09), (0.112, 0.094), (0.110, 0.098), (0.098, 0.09), (0.080, 0.008), (0.001, 0.006)], t, s, 22)
    elif k == "jug":
        st.turned(c, q, z, [(0.001, 0), (0.062, 0), (0.080, 0.06), (0.072, 0.13), (0.050, 0.18), (0.058, 0.215), (0.052, 0.212), (0.044, 0.18)], "white", 1, 20)
        st.rod([(c + 0.05, q, z + 0.185), (c + 0.105, q, z + 0.16), (c + 0.10, q, z + 0.09), (c + 0.076, q, z + 0.055)], 0.007, "blue")
    elif k == "siphon":
        st.turned(c, q, z, [(0.001, 0), (0.046, 0), (0.049, 0.02), (0.049, 0.18), (0.036, 0.225), (0.020, 0.25)], r.choice(("clear", "blue2", "green")), 1, 16)
        st.turned(c, q, z + 0.25, [(0.022, 0), (0.024, 0.03), (0.012, 0.05), (0.001, 0.055)], "chrome", 1, 12)
        st.rod([(c, q, z + 0.285), (c, q - 0.05, z + 0.29), (c, q - 0.065, z + 0.255)], 0.007, "chrome")
    elif k == "perfume":
        h, w = r.uniform(0.07, 0.12), r.uniform(0.022, 0.034)
        t = r.choice(("amber", "clear", "amber", "rose2", "clear"))
        if r.random() < 0.5:
            st.box(c - w, c + w, q - w * 0.6, q + w * 0.6, z, z + h, t)
        else:
            st.turned(c, q, z, [(0.001, 0), (w, 0), (w * 1.1, h * 0.4), (w * 0.8, h * 0.85), (0.010, h)], t, 1, 14)
        st.turned(c, q, z + h, [(0.010, 0), (0.014, 0.006), (0.014, 0.024), (0.001, 0.028)], r.choice(("gold", "dark", "chrome")), 1, 12)
    elif k == "hat":
        t = r.choice(("cream", "navy", "rose", "brown2", "grey"))
        st.turned(c, q, z, [(0.001, 0), (0.05, 0), (0.05, 0.008), (0.010, 0.02), (0.008, 0.20)], "bent", 1, 14)
        st.turned(c, q, z + 0.17, [(0.165, 0.012), (0.160, 0.006), (0.095, 0.014), (0.092, 0.075), (0.070, 0.105), (0.001, 0.112)], t, 1, 26, 1, 0.9)
        st.turned(c, q, z + 0.187, [(0.0965, 0), (0.0955, 0.026)], r.choice(("dark", "red", "cream")), 1, 26, 1, 0.9)


WIDE = dict(packet=0.046, carton=0.158, reel=0.058, fold=0.14, bolt=0.31, pan=0.112, jug=0.085, siphon=0.05, perfume=0.037, hat=0.165)


def fitment(st, r, long, high, finish, goods, sign, trade, drawers=False):
    """Fitted shelves against a wall: flush cupboards on a set-back plinth, plain shelves between fins, and a fascia with
    the name of the trade. The wall is at y = 0, the shop in front of it at y < 0."""
    pull = "chrome"
    top = min(high - 0.55, 2.42)
    st.box(0.03, long - 0.03, -0.38, -0.002, 0.0, 0.09, "dark")
    st.box(0, long, -0.44, -0.002, 0.09, 0.84, finish)
    n = max(2, round(long / 0.52))
    if drawers:
        for i in range(n * 2):
            for j in range(4):
                a, b = long * i / (n * 2), long * (i + 1) / (n * 2)
                st.box(a + 0.006, b - 0.006, -0.456, -0.44, 0.10 + 0.185 * j, 0.10 + 0.185 * j + 0.177, finish)
                st.turned((a + b) / 2, -0.462, 0.185 + 0.185 * j, [(0.001, -0.013), (0.013, 0), (0.001, 0.013)], "white", 1, 10)
    else:
        for i in range(n):
            a, b = long * i / n, long * (i + 1) / n
            h = a + 0.05 if i % 2 else b - 0.05
            if finish in ("veneer", "black"):
                st.box(a + 0.004, b - 0.004, -0.458, -0.44, 0.10, 0.83, finish)
                st.rod([(h, -0.462, 0.62), (h, -0.485, 0.62), (h, -0.485, 0.76), (h, -0.462, 0.76)], 0.006, pull)
                continue
            # Painted doors are framed, with a panel set back in them and a turned knob. A flush white door with a bar on it is a kitchen of today.
            u, v, w = a + 0.004, b - 0.004, 0.058
            st.box(u + 0.01, v - 0.01, -0.4475, -0.44, 0.11, 0.82, finish)
            for q in ((u, u + w, 0.10, 0.83), (v - w, v, 0.10, 0.83), (u + w - 0.0005, v - w + 0.0005, 0.10, 0.10 + 1.35 * w), (u + w - 0.0005, v - w + 0.0005, 0.83 - w, 0.83)):
                st.box(q[0], q[1], -0.460, -0.441, q[2], q[3], finish)
            h = a + 0.034 if i % 2 else b - 0.034
            st.rod([(h, -0.460, 0.60), (h, -0.474, 0.60)], 0.005, "dark")
            st.rod([(h, -0.474, 0.60), (h, -0.480, 0.60), (h, -0.490, 0.60), (h, -0.494, 0.60)], 0.0135, "dark", 16)
    st.box(-0.01, long + 0.01, -0.47, -0.002, 0.84, 0.87, "marble" if finish in ("white", "cream") else "dark" if finish == "black" else finish)
    back = "mirror" if trade in ("mescita", "profumi", "barbiere") else "cream"
    st.box(0.0, long, -0.012, -0.002, 0.87, top, back)
    levels = np.linspace(0.87, top, 5 if trade not in ("abbigliamento", "sartoria", "panificio") else 5)
    fins = max(1, round(long / 1.1))
    for i in range(fins + 1):
        x = long * i / fins
        st.box(max(0, x - 0.014), min(long, x + 0.014), -0.30, -0.012, 0.87, top, finish)
    for z in levels[1:-1]:
        st.box(0.005, long - 0.005, -0.29, -0.012, z - 0.022, z, "glass" if back == "mirror" else finish)   # clear of the fins' outer faces
        if back == "mirror":
            st.box(0.005, long - 0.005, -0.294, -0.288, z - 0.024, z + 0.002, "chrome")
    for i in range(fins):
        a, b = long * i / fins + 0.03, long * (i + 1) / fins - 0.03
        for j, z in enumerate(levels[:-1]):
            row(st, r, a, b, -0.16, z + 0.001, goods, (0.004, 0.03 + 0.05 * r.random()))
    # The fascia, with a bright strip above and below the name.
    st.box(-0.01, long + 0.01, -0.36, -0.002, top, top + 0.34, finish)
    for z in (top + 0.028, top + 0.304):
        st.box(-0.012, long + 0.012, -0.366, -0.36, z, z + 0.010, "chrome")
    if sign:
        size = min(0.215, 1.50 * long / max(6, len(sign) + 1))
        words(st, sign, long / 2, -0.362, top + 0.162, size, "chrome" if finish in ("black", "veneer") else "red" if finish == "white" else "lettering")


def counter(st, r, x0, x1, y0, y1, finish, stone="marble", bands=3, both=True):
    """A counter with rounded corners, a set-back foot, bright metal bands and a stone top."""
    st.slab(around(x0 + 0.05, x1 - 0.05, y0 + 0.06, y1, 0.17, both), 0, 0.11, "dark")
    st.slab(around(x0, x1, y0, y1, 0.22, both), 0.11, 0.90, finish)
    for k in range(bands):
        z = 0.26 + 0.045 * k if finish != "zinc" else 0.3 + 0.2 * k
        st.slab(around(x0 - 0.005, x1 + 0.005, y0 - 0.005, y1, 0.225, both), z, z + 0.011, "chrome")
    st.slab(around(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.02, 0.24, both), 0.90, 0.937, stone)


def case(st, r, x0, x1, y0, y1, z, goods):
    """A low glass case on the counter, with bright edges."""
    h = 0.30
    for q in ((x0, x1, y0, y0 + 0.006), (x0, x0 + 0.006, y0, y1), (x1 - 0.006, x1, y0, y1)):
        st.box(q[0], q[1], q[2], q[3], z, z + h, "glass")
    st.box(x0, x1, y0, y1, z + h, z + h + 0.007, "glass")
    for x in (x0, x1):
        for y in (y0, y1):
            st.box(x - 0.006, x + 0.006, y - 0.006, y + 0.006, z, z + h + 0.008, "chrome")
    for y in (y0, y1):
        st.box(x0, x1, y - 0.006, y + 0.006, z + h, z + h + 0.010, "chrome")
    row(st, r, x0 + 0.03, x1 - 0.03, (y0 + y1) / 2, z + 0.004, goods, (0.03, 0.08))


def scale(st, x, y, z):
    """A shop scale: an enamelled housing with a fan-shaped dial, and a bright pan."""
    st.box(x - 0.16, x + 0.16, y - 0.10, y + 0.10, z + 0.02, z + 0.10, "white")
    st.turned(x - 0.10, y, z + 0.13, [(0.001, 0), (0.11, 0.0), (0.135, 0.018), (0.130, 0.020), (0.001, 0.006)], "chrome", 1, 24)
    st.box(x + 0.03, x + 0.15, y - 0.045, y + 0.045, z + 0.10, z + 0.28, "white")
    fan = [(x + 0.09 + 0.17 * sin(a), z + 0.27 + 0.17 * cos(a)) for a in np.linspace(-0.9, 0.9, 13)] + [(x + 0.12, z + 0.26), (x + 0.06, z + 0.26)]
    for d, m in ((0.045, "white"), (0.047, "cream")):
        n = len(fan)
        st.add([(p, y - d, q) for p, q in fan] + [(p, y + d, q) for p, q in fan], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, False)


def boiler(st, x, y, z):
    """An upright espresso machine: a bright drum with a dome, taps and a gallery."""
    st.turned(x, y, z, [(0.001, 0), (0.20, 0), (0.20, 0.05), (0.16, 0.06), (0.16, 0.10), (0.165, 0.11), (0.165, 0.50), (0.175, 0.505), (0.175, 0.525), (0.15, 0.54), (0.10, 0.62), (0.03, 0.665), (0.018, 0.70), (0.030, 0.72), (0.001, 0.75)], "chrome", 1, 32)
    for k in (-1, 1):
        st.rod([(x + 0.09 * k, y - 0.13, z + 0.32), (x + 0.10 * k, y - 0.24, z + 0.32), (x + 0.10 * k, y - 0.24, z + 0.26)], 0.018, "chrome", 10)
        st.rod([(x + 0.10 * k, y - 0.24, z + 0.28), (x + 0.10 * k, y - 0.36, z + 0.275)], 0.012, "dark", 10)
        st.turned(x + 0.10 * k, y - 0.24, z + 0.052, [(0.001, 0), (0.020, 0), (0.032, 0.045), (0.029, 0.045), (0.016, 0.006)], "white", 1, 14)
    for h in (0.20, 0.42):
        st.turned(x, y, z + h, [(0.165, 0), (0.170, 0.005), (0.165, 0.010)], "gold", 1, 32)


def barber(st, x, y, turn=0.0):
    """A barber's chair of white enamel, bright metal and leather."""
    with st.at(x, y, turn):
        st.turned(0, 0, 0, [(0.001, 0), (0.29, 0), (0.29, 0.03), (0.10, 0.075), (0.065, 0.11), (0.065, 0.40), (0.12, 0.42), (0.001, 0.42)], "white", 1, 28)
        # The trimming has to be carried by the frame, even in the mirror.
        st.soft(-0.245, 0.245, -0.244, 0.27, 0.404, 0.455, "white", 0.018)
        for side in (-1, 1):
            st.rod([(0.18*side, 0.19, 0.432), (0.18*side, 0.292, 0.46), (0.18*side, 0.292, 0.65)], 0.014, "chrome", 12)
            st.rod([(0.21*side, 0.20, 0.43), (0.29*side, 0.22, 0.45)], 0.014, "chrome", 12)
            st.rod([(0.21*side, -0.22, 0.43), (0.29*side, -0.23, 0.45)], 0.014, "chrome", 12)
        st.rod([(0, 0.28, 1.035), (0, 0.28, 1.163)], 0.016, "chrome", 16)
        st.soft(-0.25, 0.25, -0.25, 0.22, 0.43, 0.55, "leather", 0.045)
        with st.at(0, 0.24, 0.0):
            st.soft(-0.23, 0.23, -0.02, 0.09, 0.57, 1.08, "leather", 0.045)
            st.soft(-0.11, 0.11, 0.0, 0.08, 1.12, 1.25, "leather", 0.035)
        for k in (-1, 1):
            st.rod([(0.29 * k, 0.22, 0.45), (0.29 * k, 0.20, 0.76), (0.29 * k, -0.20, 0.76), (0.29 * k, -0.23, 0.45)], 0.014, "chrome", 10)
            st.soft(0.29 * k - 0.035, 0.29 * k + 0.035, -0.19, 0.17, 0.765, 0.80, "leather", 0.015)
            st.rod([(0.20 * k, -0.22, 0.42), (0.18 * k, -0.42, 0.22), (0.18 * k, -0.50, 0.17)], 0.013, "chrome", 8)
        st.box(-0.20, 0.20, -0.62, -0.46, 0.155, 0.175, "chrome")


def lump(st, x, y, z, size, look, r, long=1.0, tip=0.0, flat=1.0, eye="stalk"):
    """One fruit lying as it fell: slightly out of round, pointed at the ends if tip is given, with the scar where its stalk was."""
    m, n = 17, 20
    a, b = np.meshgrid(np.linspace(0, pi, m), np.arange(n) * 2 * pi / n, indexing="ij")
    out = np.sin(a) * (1 + 0.025 * np.sin(2 * b + r.uniform(0, 6)) + 0.015 * np.sin(3 * b + r.uniform(0, 6)))
    along = np.cos(a) * long
    along = along + tip * np.where(np.cos(a) > 0, 0.55, 1.25) * np.sign(np.cos(a)) * np.exp(-((np.sin(a) / np.where(np.cos(a) > 0, 0.20, 0.30)) ** 2))    # the neck, and the nipple at the other end
    if not tip:
        along = along - 0.10 * np.exp(-((a / 0.22) ** 2))
    p = np.stack([out * np.cos(b), out * np.sin(b) * flat, along], -1).reshape(-1, 3) * size
    q = Matrix.Rotation(r.uniform(0, 2 * pi), 3, "Z") @ Matrix.Rotation(r.uniform(0.2, 1.4) if long < 1.1 else r.uniform(1.2, 1.75), 3, "Y") @ Matrix.Rotation(r.uniform(0, 2 * pi), 3, "Z")
    q = np.array(q)
    st.add([tuple(v) for v in p @ q.T + (x, y, z)], [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(m - 1) for j in range(n)], look, True)
    if eye:
        c = np.array([(0.085 * size * np.cos(k), 0.085 * size * np.sin(k), h * size) for h in (long + 0.55 * tip - (0 if tip else 0.115), long + 0.55 * tip + 0.035 - (0 if tip else 0.10)) for k in np.arange(6) * pi / 3])
        st.add([tuple(v) for v in c @ q.T + (x, y, z)], [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)] + [(6, 7, 8, 9, 10, 11)], eye, False)


def head(st, r, x, y, z, size, looks):
    """A lettuce: whorls of cupped leaves with frilled edges, tight in the middle and open outside."""
    m, n = 10, 15
    u, w = np.meshgrid(np.linspace(0, 1, m), np.linspace(-1, 1, n), indexing="ij")
    lean, tilt = r.uniform(0, 2 * pi), r.uniform(0.0, 0.5)
    q = np.array(Matrix.Rotation(lean, 3, "Z") @ Matrix.Rotation(tilt, 3, "X"))
    for k in range(24):
        t = k / 23
        turn, open_ = k * 2.39996 + r.uniform(-0.2, 0.2), 0.10 + 1.15 * t + r.uniform(-0.08, 0.08)
        long, wide = size * (0.75 + 0.45 * t) * r.uniform(0.9, 1.1), size * (0.40 + 0.32 * t)
        a = open_ + (0.9 - 0.5 * t) * (0.5 - u)
        rise = np.cumsum(np.vstack([np.zeros((1, n)), np.cos(a[1:])]), 0) * long / (m - 1)
        away = np.cumsum(np.vstack([np.zeros((1, n)), np.sin(a[1:])]), 0) * long / (m - 1) + 0.03 * size
        half = wide * np.sin(np.pi * np.clip(0.12 + 0.80 * u, 0, 1)) ** 0.7
        frill = size * 0.085 * np.abs(w) ** 2.5 * np.sin(9 * u + 5 * w + r.uniform(0, 6)) * (0.3 + u) + size * 0.05 * u ** 4 * np.sin(8 * w + r.uniform(0, 6))
        cup = size * 0.22 * w ** 2 * (1 - 0.5 * t)
        v = np.stack([away - cup + frill * 0.6, half * w, rise + frill], -1).reshape(-1, 3)
        c, s = np.cos(turn), np.sin(turn)
        v = np.column_stack([v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2] - 0.25 * size]) @ q.T + (x, y, z)
        st.add([tuple(e) for e in v], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)], looks[0] if t > r.uniform(0.25, 0.6) else looks[1], True)


def sack(st, r, x, y, z, fill, k=1.0):
    """A full sack, its mouth rolled down: slumped to one side, creased where it was gathered and where it stands on its own weight."""
    n, m = 72, 40
    a, h = np.meshgrid(np.arange(n) * 2 * pi / n, np.linspace(0, 1, m))
    p = [r.uniform(0, 2 * pi) for _ in range(8)]
    body = np.interp(h, [0, 0.03, 0.12, 0.35, 0.62, 0.86, 0.93, 0.965, 1], [0.150, 0.190, 0.222, 0.232, 0.222, 0.196, 0.204, 0.200, 0.176])
    up = np.interp(h, [0, 0.03, 0.12, 0.35, 0.62, 0.86, 0.93, 0.965, 1], [0.0, 0.004, 0.050, 0.180, 0.330, 0.445, 0.452, 0.478, 0.470])
    lump_ = 0.016 * np.sin(2 * a + p[0] + 2 * h) + 0.010 * np.sin(3 * a + p[1] - 4 * h)
    # Creases run down from the mouth and up from the foot, and die out where the sack is full
    fold = lambda many, q, w: np.abs(np.sin(many * a / 2 + q + w * np.sin(3 * a + q))) ** 0.6 - 0.6
    top, foot = np.clip((h - 0.55) / 0.35, 0, 1), np.clip((0.30 - h) / 0.25, 0, 1)
    crease = 0.011 * top * fold(17, p[2], 0.5) + 0.009 * foot * fold(13, p[3], 0.6) + 0.004 * np.sin(9 * a + 14 * h + p[4]) * np.sin(11 * h + p[5])
    rad = (body + lump_ * np.sin(pi * np.clip(h, 0, 0.9)) + crease) * k
    lean = 0.030 * h ** 1.5
    X, Y = x + rad * np.cos(a) + lean * np.cos(p[6]), y + rad * np.sin(a) + lean * np.sin(p[6])
    Z = z + (up + 0.010 * h * np.sin(2 * a + p[7])) * k
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    st.add(np.stack([X, Y, Z], -1).reshape(-1, 3), f, "sack", True)
    e, g = np.meshgrid(np.arange(n) * 2 * pi / n, np.linspace(1, 0.001, 12))
    q = 0.188 * k * g
    V = np.stack([x + q * np.cos(e) + 0.028 * np.cos(p[6]), y + q * np.sin(e) + 0.028 * np.sin(p[6]), z + (0.448 + 0.045 * (1 - g ** 2) + 0.004 * np.sin(5 * e + 9 * g)) * k], -1).reshape(-1, 3)
    st.add(V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(11) for j in range(n)], fill, True)


def artichoke(st, r, x, y, z, size):
    """A head of thick pointed scales, each standing a little off the one above, on a cut length of stalk; lying as it was thrown in."""
    n, m = 7, 8
    u, w = np.meshgrid(np.linspace(0, 1, m), np.linspace(-1, 1, n), indexing="ij")
    q = np.array(Matrix.Rotation(r.uniform(0, 2 * pi), 3, "Z") @ Matrix.Rotation(r.uniform(0.2, 1.35), 3, "X"))
    put = lambda v: [tuple(e) for e in v @ q.T + (x, y, z)]
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]
    body = lambda h: np.interp(h, [0, 0.06, 0.18, 0.36, 0.55, 0.74, 0.90, 1.0], [0.24, 0.62, 0.90, 1.0, 0.93, 0.70, 0.34, 0.02])     # half its thickness on the way up
    rise = np.linspace(0.02, 1.0, 12)                                       # the heart, seen between the scales
    v = np.concatenate([np.column_stack([size * 0.95 * body(h) * np.cos(np.arange(16) * pi / 8), size * 0.95 * body(h) * np.sin(np.arange(16) * pi / 8), np.full(16, size * (2.42 * h - 1.10))]) for h in rise])
    st.add(put(v), [(16 * i + j, 16 * i + (j + 1) % 16, 16 * i + 16 + (j + 1) % 16, 16 * i + 16 + j) for i in range(11) for j in range(16)], "choke2", True)
    for k in range(58):
        t = k / 57
        turn = k * 2.39996 + r.uniform(-0.10, 0.10)
        low, long = 0.02 + 0.65 * t ** 0.9, 0.34 + 0.09 * sin(pi * t)       # where a scale springs from, and how far up it reaches
        h = np.clip(low + long * u, 0, 1.02)
        off = (0.040 + 0.115 * u ** 2.4 * (1.15 - t)) * r.uniform(0.75, 1.3)      # its tip stands clear of the head
        wide = 0.53 * (1 - 0.30 * t) * np.interp(u, [0, 0.35, 0.62, 0.84, 0.95, 1], [0.74, 1.0, 0.90, 0.52, 0.22, 0.03])
        away = np.maximum(body(h) + off - 0.10 * w ** 2 * (0.35 + 0.65 * u) + 0.020 * (1 - np.abs(w)) ** 2, 0.02)
        side = turn + w * wide / np.maximum(away, 0.42)
        v = np.stack([away * np.cos(side), away * np.sin(side), 2.42 * h - 1.10], -1).reshape(-1, 3) * size
        st.add(put(v), f, "choke" if r.random() < 0.80 else "choke2", True)
    ring = np.arange(12) * pi / 6
    stem = [(0.25, 1.02), (0.185, 1.25), (0.165, 1.75), (0.175, 2.20 + r.uniform(0, 0.5))]
    v = np.concatenate([np.column_stack([size * g * (1 + 0.07 * np.cos(6 * ring)) * np.cos(ring) + size * 0.05 * (h - 1) ** 2, size * g * (1 + 0.07 * np.cos(6 * ring)) * np.sin(ring), np.full(12, -size * h)]) for g, h in stem])
    st.add(put(v), [(12 * i + j, 12 * i + 12 + j, 12 * i + 12 + (j + 1) % 12, 12 * i + (j + 1) % 12) for i in range(3) for j in range(12)] + [tuple(range(36, 48))[::-1]], "stalk", True)


FRUIT = dict(orange=(0.036, 1.0, 0.0, 0.97), lemon=(0.0280, 1.24, 0.22, 1.0), tomato=(0.035, 0.80, 0.0, 1.0), onion=(0.033, 0.90, 0.12, 1.0), potato=(0.031, 1.35, 0.0, 0.86), artichoke=(0.044, 1.05, 0.06, 1.0))


def crate(st, r, x, y, z, fruit, wide=0.46, deep=0.32, lean=0.0):
    """A shallow crate: corner posts, two slats to a side with a gap between, nailed; heaped with fruit."""
    tall, t = 0.118, 0.008
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = x + sx * (wide / 2 - 0.020), y + sy * (deep / 2 - 0.020)
            st.box(px - 0.011, px + 0.011, py - 0.011, py + 0.011, z, z + tall + 0.022 + r.uniform(0, 0.004), "deal")
    for h in (0.004, 0.066):
        for s in (-1, 1):
            a, b = sorted((y + s * (deep / 2 - 0.0085), y + s * (deep / 2 - 0.0005)))
            lo, hi = z + h + r.uniform(-0.002, 0.003), z + h + 0.046 + r.uniform(-0.003, 0.003)
            st.box(x - wide / 2 + r.uniform(-0.002, 0.003), x + wide / 2 + r.uniform(-0.003, 0.002), a, b, lo, hi, "deal")
            for e in (-1, 1):   # the nails
                for q in (0.012, 0.033):
                    nx = x + e * (wide / 2 - 0.020) + r.uniform(-0.003, 0.003)
                    n0, n1 = sorted((y + s * (deep / 2 - 0.001), y + s * (deep / 2 + 0.0004)))
                    st.box(nx - 0.0016, nx + 0.0016, n0, n1, z + h + q - 0.0016, z + h + q + 0.0016, "nail")
            a, b = sorted((x + s * (wide / 2 - 0.0295), x + s * (wide / 2 - 0.0315 + 0.0305)))
            lo = z + h + r.uniform(-0.002, 0.003)
            st.box(x + s * (wide / 2 - 0.005) - 0.004, x + s * (wide / 2 - 0.005) + 0.004, y - deep / 2 + 0.009, y + deep / 2 - 0.009, lo, lo + 0.046, "deal")
    for i in range(4):   # the floor of the crate
        a = y - deep / 2 + 0.012 + i * (deep - 0.024) / 4
        st.box(x - wide / 2 + 0.012, x + wide / 2 - 0.012, a, a + (deep - 0.024) / 4 - 0.006, z + 0.001, z + 0.008, "deal")
    # Measure each rotated head, including stalks, in the frame of the crate.
    # A nominal radius misses the stem and the outer leaves. Translate the whole
    # head together, preserving the gaps, outline and rung of the wooden box.
    c, s = 1., 0.
    ox, oy = x, y
    for tx, ty, co, si in reversed(st.frames):
        ox, oy = tx + co*ox - si*oy, ty + si*ox + co*oy
        c, s = c*co - s*si, c*si + s*co
    turn = np.array([[c, -s], [s, c]])
    def settle(first, bottom=False):
        parts = st.v[first:]
        points = np.concatenate(parts)
        uv = (points[:,:2] - (ox, oy)) @ turn
        low, high = uv.min(axis=0), uv.max(axis=0)
        bound = np.array([wide, deep]) * .5
        limit = bound - (.032, .010)
        shift = np.clip(np.zeros(2), -limit-low, limit-high) @ turn.T
        dz = z + st.lift + .008 - points[:,2].min()
        for part in parts:
            part[:,:2] += shift
            part[:,2] += dz if bottom else max(0., dz)
    if not fruit:                                                       # an empty one
        return
    if fruit == "greens":
        size = 0.105
        n, m = max(2, round(wide / 0.165)), max(1, round(deep / 0.17))
        for i in range(n):
            for j in range(m):
                first = len(st.v)
                head(st, r, x + (i + 0.5) * wide / n - wide / 2 + r.uniform(-0.012, 0.012), y + (j + 0.5) * deep / m - deep / 2 + r.uniform(-0.012, 0.012), z + 0.075 + r.uniform(-0.01, 0.015), size * r.uniform(0.78, .89), ("leaf", "leaf2"))
                settle(first)
        return
    size, long, tip, flat = FRUIT[fruit]
    step = size * (1.93 if long < 1.1 else 2.12)
    for h in range(3):
        n, m = int((wide - 0.03) / step) - (h == 2), int((deep - 0.03) / step) - (h == 2)
        for j in range(m):
            for i in range(n):
                if h == 2 and r.random() < 0.35:
                    continue
                cx, cy = x + (i - (n - 1) / 2 + 0.25 * (-1) ** h * (h < 2)) * step + r.uniform(-0.005, 0.005), y + (j - (m - 1) / 2 + 0.2 * (-1) ** h * (h < 2)) * step + r.uniform(-0.005, 0.005)
                at = cx, cy, z + 0.010 + size + h * size * 1.38 + r.uniform(-0.004, 0.004), size * r.uniform(0.90, 1.08)
                first = len(st.v)
                if fruit == "artichoke":
                    artichoke(st, r, *at)
                else:
                    lump(st, *at, fruit, r, long, tip, flat, None if fruit == "potato" else "stalk")
                settle(first, h == 0)


def shell(st, x0, x1, y0, y1, z, top, dado):
    """Cream walls with a painted or tiled band, a stepped cornice, a pale ceiling and a terrazzo floor with a dark border."""
    # A little inside the limits given, so that a wall already standing there does not share its face.
    x0, x1, y1, top = x0 + 0.005, x1 - 0.005, y1 - 0.005, top - 0.005
    W = lambda pts, mat: st.add(pts, [(0, 1, 2, 3)], mat, False)
    W([(x0, y1, z), (x1, y1, z), (x1, y1, top), (x0, y1, top)], "wall")
    W([(x0, y0, z), (x0, y1, z), (x0, y1, top), (x0, y0, top)], "wall")
    W([(x1, y1, z), (x1, y0, z), (x1, y0, top), (x1, y1, top)], "wall")
    W([(x0, y0, top), (x0, y1, top), (x1, y1, top), (x1, y0, top)], "ceiling")
    for d, h in ((0.16, 0.05), (0.08, 0.10)):
        st.box(x0, x0 + d, y0, y1, top - h, top - 0.001, "ceiling")
        st.box(x1 - d, x1, y0, y1, top - h, top - 0.001, "ceiling")
        st.box(x0, x1, y1 - d, y1, top - h, top - 0.001, "ceiling")
    e, w = 0.25, 0.07
    W([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], "floor")
    a, b, c, d = x0 + e, x1 - e, y0 + e, y1 - e
    for q in ((a, b, c, c + w), (a, b, d - w, d), (a, a + w, c + w, d - w), (b - w, b, c + w, d - w)):
        st.box(q[0], q[1], q[2], q[3], z - 0.002, z + 0.0006, "border")
    high = 1.50 if dado == "tile" else 1.35
    band = "tile" if dado == "tile" else "dado " + dado
    for q in ((x0, x1, y1 - 0.008, y1), (x0, x0 + 0.008, y0, y1), (x1 - 0.008, x1, y0, y1)):
        st.box(q[0], q[1], q[2], q[3], z + 0.10, z + high, band)
        st.box(q[0] - (0.002 if q[0] == x1 - 0.008 else 0), q[1] + (0.002 if q[1] == x0 + 0.008 else 0), q[2] - (0.002 if q[2] == y1 - 0.008 else 0), q[3], z + high, z + high + (0.05 if dado == "tile" else 0.018), "line")
        st.box(q[0] - (0.006 if q[0] == x1 - 0.008 else 0), q[1] + (0.006 if q[1] == x0 + 0.008 else 0), q[2] - (0.006 if q[2] == y1 - 0.008 else 0), q[3], z, z + 0.10, "border")


def globe(st, x, y, top, drop=0.55, r=0.145):
    st.turned(x, y, top - 0.045, [(0.001, 0), (0.016, 0), (0.055, 0.03), (0.055, 0.045)], "chrome", 1, 20)
    st.rod([(x, y, top - 0.04), (x, y, top - drop)], 0.007, "chrome")
    z = top - drop - r
    st.turned(x, y, z + r * 0.86, [(r * 0.52, 0), (r * 0.50, r * 0.10), (r * 0.2, r * 0.22), (0.001, r * 0.24)], "chrome", 1, 24)
    st.turned(x, y, z, [(0.0005 if k in (0, 14) else r * sin(pi * k / 14), -r * cos(pi * k / 14)) for k in range(15)], "opal", 1, 28)


def display(st, r, a, b, sill, trade, goods, high):
    """The window: a low platform faced like the joinery, a step behind it, and the goods."""
    st.box(a, b, 0.09, 0.62, 0.0, sill - 0.025, "lacquer" if TRADES[trade][2] in ("veneer", "maple") else "white")
    st.box(a - 0.004, b + 0.004, 0.08, 0.63, sill - 0.025, sill, "marble" if TRADES[trade][1] == "tile" else "cloth" if goods[0] in ("shoes", "hat", "torso", "perfume") else "maple")
    if b - a < 0.35:
        return
    if goods[0] == "shoes":
        st.box(a + 0.04, b - 0.04, 0.36, 0.58, sill, sill + 0.13, "cloth")
        for y, z in ((0.24, sill), (0.46, sill + 0.13)):
            for x in np.arange(a + 0.14, b - 0.10, 0.27):
                m = r.choice(("leather", "dark", "brown2", "leather", "cream"))
                shoe(st, x - 0.045, y, z, r.uniform(-0.25, 0.05), m)
                shoe(st, x + 0.045, y + 0.01, z, r.uniform(-0.05, 0.25), m)
    elif goods[0] == "hat":
        for i, x in enumerate(np.arange(a + 0.20, b - 0.14, 0.37)):
            h = (0.10, 0.34, 0.2)[i % 3]
            st.turned(x, 0.34, sill, [(0.001, 0), (0.075, 0), (0.075, 0.012), (0.011, 0.03), (0.010, h), (0.05, h + 0.01), (0.001, h + 0.012)], "chrome", 1, 18)
            item(st, r, "hat", x, 0.34, sill + h - 0.10)
    elif goods[0] == "torso":
        n = max(1, int((b - a) / 0.55))
        for i in range(n):
            torso(st, a + (b - a) * (i + 0.5) / n, 0.36, sill, r.choice(("navy", "grey", "brown2")), 0.42)
            item(st, r, "fold", a + (b - a) * (i + 0.5) / n + 0.2, 0.18, sill) if b - a > 0.9 else None
    elif goods[0] == "fruit":
        k = ("orange", "lemon", "greens", "onion", "artichoke", "potato")
        n = max(1, int((b - a) / 0.48))
        for i in range(n):
            x = a + (b - a) * (i + 0.5) / n
            crate(st, r, x, 0.26, sill, k[(2 * i) % 6], (b - a) / n - 0.02)
            st.box(x - 0.22, x + 0.22, 0.44, 0.60, sill, sill + 0.13, "deal")
            crate(st, r, x, 0.60, sill + 0.13, k[(2 * i + 1) % 6], (b - a) / n - 0.02)
    elif goods[0] == "perfume":
        for y, z in ((0.20, 0.0), (0.36, 0.14), (0.52, 0.28)):
            st.box(a + 0.03, b - 0.03, y - 0.075, y + 0.075, sill + z, sill + z + 0.008, "glass")
            if z:
                for x in (a + 0.05, b - 0.05):
                    st.box(x - 0.008, x + 0.008, y - 0.06, y + 0.06, sill, sill + z, "chrome")
            row(st, r, a + 0.05, b - 0.05, y, sill + z + 0.009, ("perfume", "perfume", "packet"), (0.02, 0.09))
    else:
        st.box(a, b, 0.40, 0.62, sill, sill + 0.12, "white" if TRADES[trade][1] == "tile" else "maple")
        row(st, r, a + 0.05, b - 0.04, 0.23, sill + 0.001, goods, (0.02, 0.08))
        row(st, r, a + 0.05, b - 0.04, 0.51, sill + 0.121, goods, (0.02, 0.08))
    if trade in ("mescita", "barbiere"):
        z = min(high, sill + 0.95)
        st.rod([(a, 0.07, z), (b, 0.07, z)], 0.007, "brass")
        st.cloth(a + 0.02, b - 0.02, 0.075, sill + 0.35, z, "cloth", 12 if b - a > 1 else 7)


def furnish(st, r, kind, x0, x1, y1, z, top, windows, sign=True, y0=0.06):
    """Fit out one shop inside the given limits. windows are the stretches of glass, as (from, to, sill), that get a display.
    Returns the lamps. The arrangement and all the goods are inferred; the floor, dado, joinery and lamps follow what
    stands in the hospital and the school, and Italian shopfitting of the 1930s."""
    word, dado, finish, face, goods, front = TRADES[kind]
    shell(st, x0, x1, y0, y1, z, top, dado)
    base = st.lift
    st.lift = z
    wide, deep, high = x1 - x0, y1 - y0, top - z
    word = word if sign else ""
    stone = "zinc" if kind in ("ghiaccio",) else "dark" if kind == "profumi" else "marble" if TRADES[kind][1] == "tile" or kind == "mescita" else finish
    if kind == "barbiere":
        n = max(1, int((wide - 0.5) / 1.35))
        for i in range(n):
            x = x0 + wide * (i + 0.5) / n
            st.box(x - 0.48, x + 0.48, y1 - 0.03, y1 - 0.01, 1.02, 2.02, "mirror")
            st.box(x - 0.50, x + 0.50, y1 - 0.024, y1 - 0.008, 1.00, 2.04, "chrome")
            st.box(x - 0.60, x + 0.60, y1 - 0.40, y1 - 0.008, 0.84, 0.875, "marble")
            st.turned(x, y1 - 0.24, 0.80, [(0.001, -0.10), (0.10, -0.08), (0.20, 0.0), (0.215, 0.07), (0.205, 0.08), (0.19, 0.01), (0.09, -0.06), (0.001, -0.07)], "white", 1, 28)
            for k in (-1, 1):
                st.rod([(x + 0.09 * k, y1 - 0.06, 0.875), (x + 0.09 * k, y1 - 0.06, 0.96), (x + 0.06 * k, y1 - 0.15, 0.95)], 0.010, "chrome", 10)
                st.turned(x + 0.66 * k if n == 1 else x + 0.57 * k, y1 - 0.12, 1.72, [(0.0005 if j in (0, 10) else 0.07 * sin(pi * j / 10), -0.07 * cos(pi * j / 10)) for j in range(11)], "opal", 1, 18)
            row(st, r, x - 0.57, x - 0.24, y1 - 0.13, 0.876, goods, (0.01, 0.04))
            row(st, r, x + 0.24, x + 0.57, y1 - 0.13, 0.876, goods, (0.01, 0.04))
            barber(st, x, y1 - 1.15)
        if word:
            words(st, word, (x0 + x1) / 2, y1 - 0.012, min(high - 0.42, 2.42), 0.24, "red")
        for i in range(2 if deep > 3.2 else 1):
            chair(st, x0 + 0.32, y0 + 1.15 + 0.55 * i, -pi / 2)
    else:
        side = deep >= 3.6 and wide >= 3.0
        with st.at(x0 + 0.10, y1 - 0.01, 0):
            fitment(st, r, wide - 0.20, high, finish, goods, word, kind, kind in ("merceria", "drogheria"))
        if side:
            # A deep shop: shelves and counter run back along the left-hand wall, and customers keep the right.
            long = deep - 1.75
            with st.at(x0 + 0.01, y1 - 0.55 - long, pi / 2):
                fitment(st, r, long, high, finish, goods, "", kind, kind in ("merceria", "drogheria"))
                counter(st, r, -0.10, long - 0.55, -1.42, -0.90, face, stone)
            cx, cy, turn, run = x0 + 0.01, y1 - 0.55 - long, pi / 2, long - 0.55
        else:
            run = wide - (1.25 if wide > 2.6 else 0.9)
            counter(st, r, x0 + 0.28, x0 + 0.28 + run, y1 - 1.45, y1 - 0.93, face, stone)
            cx, cy, turn = x0 + 0.28, y1 - 0.01, 0
        with st.at(cx, cy, turn):
            on, mid = 0.938, -1.16 if side else -1.18
            if kind == "mescita":
                boiler(st, min(run - 0.25, 0.42), mid + 0.02, on)
                for i in range(10):
                    st.turned(0.85 + 0.075 * (i % 5), mid + 0.02 + 0.08 * (i // 5), on, [(0.022, 0), (0.030, 0.085), (0.028, 0.085), (0.020, 0.006), (0.001, 0.005)], "glass", 1, 14) if 0.85 + 0.075 * (i % 5) < run - 0.05 else None
            elif kind in ("salsamenteria", "latteria", "panificio"):
                if run > 1.0:
                    case(st, r, 0.62, run - 0.04, mid - 0.17, mid + 0.16, on, ("cheese",) if kind != "panificio" else ("bread",))
                scale(st, 0.28, mid + 0.03, on)
            elif kind in ("drogheria", "frutta", "emporio", "tabacchi", "ghiaccio"):
                scale(st, 0.30, mid + 0.03, on)
                if kind == "ghiaccio":
                    for i in range(2 if run > 1.3 else 1):
                        st.soft(0.60 + 0.36 * i, 0.90 + 0.36 * i, mid - 0.14, mid + 0.14, on, on + 0.23, "ice", 0.02)
                else:
                    row(st, r, 0.62, run - 0.05, mid + 0.06, on, ("jar", "jar", "packet") if kind != "frutta" else ("jar", "bottle"), (0.03, 0.12))
            elif kind in ("abbigliamento", "sartoria", "merceria"):
                item(st, r, "bolt", min(0.55, run / 2), mid, on)
                st.box(min(0.95, run - 0.35), min(0.95, run - 0.35) + 0.30, mid - 0.16, mid - 0.13, on, on + 0.006, "brass")
            elif kind == "profumi":
                row(st, r, 0.15, run - 0.15, mid, on, ("perfume",), (0.03, 0.14))
            elif kind == "calzolaio":
                for i in range(3):
                    shoe(st, 0.3 + 0.32 * i, mid, on, r.uniform(-0.6, 0.6), r.choice(("leather", "dark")))
        right = x1 - 0.02
        if kind == "mescita" and wide > 2.8:
            for i in range(2 if deep > 3.8 else 1):
                yy = y0 + 1.35 + 1.35 * i
                table(st, right - 0.52, yy)
                chair(st, right - 0.52 + 0.05, yy + 0.50, 0.15)
                chair(st, right - 0.56, yy - 0.50, pi - 0.2)
        elif kind in ("salsamenteria",):
            yy = y1 - 1.18 if not side else y1 - 0.60
            a, b = x0 + 0.3, x1 - 0.3
            st.rod([(a, yy, 2.32), (b, yy, 2.32)], 0.012, "chrome")
            for x in np.arange(a + 0.1, b - 0.05, 0.135):
                m, l = r.choice((("salami", 0.42), ("salami", 0.30), ("ham", 0.55), ("salami", 0.36)))
                w = 0.036 if m == "salami" else 0.095
                st.rod([(x, yy, 2.32), (x, yy, 2.24)], 0.003, "straw")
                st.turned(x, yy, 2.24 - l, [(0.001, 0), (w * 0.6, 0.02), (w, l * 0.25), (w * 0.92, l * 0.6), (w * 0.45, l * 0.93), (0.001, l)], m, 1, 14, 1, 1.0 if m == "salami" else 0.6)
        elif kind in ("drogheria", "emporio", "panificio"):
            for i in range(3 if deep > 3.2 else 2):
                yy = y0 + 1.15 + 0.50 * i
                if yy < y1 - (0.7 if side else 1.6):
                    sack(st, r, right - 0.28, yy, 0, ("bean", "cheese", "rind")[i % 3] if kind != "panificio" else "white", r.uniform(0.94, 1.02))
        elif kind == "latteria":
            for i in range(3):
                yy = y0 + 1.1 + 0.42 * i
                if yy < y1 - (0.6 if side else 1.55):
                    st.turned(right - 0.24, yy, 0, CHURN, "tin", r.uniform(0.95, 1.08), 26)
        elif kind == "ghiaccio":
            with st.at(right, y0 + 0.95, -pi / 2):
                # A zinc-lined ice chest of white enamel, with heavy bright hinges.
                a = -1.15
                st.soft(a, a + 1.10, -0.62, -0.03, 0.08, 1.32, "white", 0.03)
                st.box(a + 0.04, a + 1.06, -0.58, -0.05, 0.0, 0.08, "dark")
                for q in (a + 0.03, a + 0.56):
                    for h, t in ((0.12, 0.62), (0.77, 0.50)):
                        st.soft(q, q + 0.51, -0.655, -0.61, h, h + t, "white", 0.012)
                        st.box(q + 0.40, q + 0.49, -0.678, -0.65, h + t * 0.45, h + t * 0.45 + 0.045, "chrome")
        elif kind == "frutta":
            for i in range(2 if deep > 3.4 else 1):
                for j, h in enumerate((0.30, 0.62, 0.94)):
                    yy = y0 + 1.25 + 0.62 * i
                    n = round(h / 0.105)                       # the stand: planks nailed to a frame, with a hair of dark between them
                    for b in range(n):
                        st.box(right - 0.98 + 0.31 * j, right - 0.67 + 0.31 * j, yy - 0.30, yy + 0.30, h * b / n, h * (b + 1) / n - 0.003, "deal")
                    st.box(right - 0.976 + 0.31 * j, right - 0.674 + 0.31 * j, yy - 0.296, yy + 0.296, 0.0, h - 0.004, "dark")
                    with st.at(right - 0.825 + 0.31 * j, yy, pi / 2):
                        crate(st, r, 0, 0, h, ("greens", "orange", "potato", "artichoke", "lemon", "onion")[(j + 3 * i) % 6], 0.56, 0.30)
        elif kind in ("abbigliamento", "sartoria"):
            st.rod([(right - 0.05, y0 + 0.95, 1.72), (right - 0.42, y0 + 0.95, 1.72), (right - 0.42, y1 - (0.75 if side else 1.7), 1.72), (right - 0.05, y1 - (0.75 if side else 1.7), 1.72)], 0.012, "chrome", 10)
            for q in np.arange(y0 + 1.05, y1 - (0.85 if side else 1.8), 0.095):
                m, l = r.choice(("navy", "coal", "brown2", "cream", "navy", "grey", "loden")), r.uniform(0.78, 1.05)     # sober cloth; naval blue and summer white in a naval town
                if l < 0.94:
                    st.coat(right - 0.42, q, 1.70, l, m)
            if kind == "sartoria" and deep > 3.0:
                torso(st, (x0 + x1) / 2 + 0.35, y0 + 1.55, 0, "navy", 0.80)
        elif kind in ("calzolaio", "modista", "profumi", "merceria", "tabacchi"):
            for i in range(2 if kind == "calzolaio" and deep > 3.2 else 1):
                chair(st, right - 0.34, y0 + 1.25 + 0.62 * i, -pi / 2)
            if kind in ("modista", "calzolaio", "profumi") and wide > 2.6:
                st.box(right - 0.012, right, y0 + 1.0, y0 + 1.75, 0.35, 1.95, "mirror")
                st.box(right - 0.010, right + 0.002, y0 + 0.975, y0 + 1.775, 0.325, 1.975, "chrome")
    for a, b, sill in windows:
        if b - a > 0.25:
            display(st, r, a, b, max(0.12, sill - z), kind, front, high - 0.4)
    st.lift = base
    lamps, n = [], 2 if deep > 3.4 else 1
    for i in range(n):
        y = y0 + deep * ((0.34, 0.68)[i] if n == 2 else 0.45)
        for x in ((x0 + x1) / 2,) if wide < 4.4 else (x0 + wide * 0.28, x0 + wide * 0.72):
            drop = max(0.35, high - 3.10)          # clear of the name over the shelves, seen from the street
            globe(st, x, y, top, drop)
            lamps.append((x, y, top - drop - 0.15))
    return lamps


def room(kind, width, depth, height, group=None, sill=0.45, door=0.0, way=1.05, seed=0, sign=True):
    """A shop behind a front of its own: the front is the plane y = 0, the room runs back to y = depth, x is centred.

    Two window displays stand on either side of a clear way of the given width, centred on door. Pass way=0 for a
    front that is all window, or door=None for a room with no display. Returns the objects made; each carries the lamps in it as "lamps"."""
    mats, r = paints(), random.Random(kind + str(seed))
    st = Store((0, 0, 0), (1, 0, 0), (0, 1, 0))
    a, b = -width / 2, width / 2
    spans = [] if door is None else [(a + 0.05, b - 0.05, sill)] if not way else [(a + 0.05, door - way / 2, sill), (door + way / 2, b - 0.05, sill)]
    lamps = furnish(st, r, kind, a, b, depth, 0.0, height, spans, sign)
    o = st.make(f"Shop • {kind.title()}", mats, group or bpy.context.scene.collection)
    o["lamps"] = [c for p in lamps for c in p]
    return [o]


def fit_out(objects, pane, clear, centre, signs, floor, group, deep=2.5):
    """Give every street-level shopfront a room and its goods, and change its panes for clear glass.

    signs are (trade, point): each bay takes the trade of the nearest one, and a general store if none is near."""
    mats, r, made = paints(), random.Random(1936), []
    for name, origin, along, back, a, b, z0, z1 in list(bays(objects, pane, centre)):
        if z0 > floor + 2.2:
            continue
        middle = origin + along * (a + b) / 2
        near = min(((p - middle).to_2d().length, t) for t, p in signs) if signs else (99, "")
        trade = near[1].split()[0] if near[0] < 2.6 else "EMPORIO"
        kind = kind_of(near[1]) if near[0] < 2.6 else "emporio"
        st = Store(origin, along, back)
        top, sill = max(z1 + 0.10, floor + 2.9), max(z0 - 0.02, floor + 0.30)
        # Wide bays keep the end nearest the door clear.
        way = 0.95 if b - a > 1.8 and z0 < floor + 0.35 else 0.0
        lamps = furnish(st, r, kind, a - 0.22, b + 0.22, deep, floor, top, [(a, b - way, sill)])
        x, y, z = lamps[0]
        made.append((trade, st.make(f"Shop fittings • {trade.title()} {len(made)}", mats, group), origin + along * x + back * y + UP * (z - 0.05)))
        for o in objects:
            if o.name == name:
                for s in o.material_slots:
                    if s.material == pane:
                        s.material = clear
    return made


def outside(trade, wide, door, leaf, wall, ground, k=0):
    """What the shopkeeper carried out in the morning, as a mesh in the shop's own terms (see room): x along the front, the street at -y.

    wide is the width of the front, door the middle of its door, leaf the width of that, wall how far the street lies before y = 0.
    ground(x, y) gives the height of the pavement. All of it is inferred from the trade: no photograph shows these fronts in the morning."""
    r = random.Random(trade + "out" + str(k))
    st = Store((0, 0, 0), (1, 0, 0), (0, 1, 0))
    side = -1 if door > 0 else 1                          # the window's side
    a, b = sorted((door + side * (leaf / 2 + 0.10), side * (wide / 2 + 0.05)))
    mid, room = (a + b) / 2, b - a
    y = -wall - 0.36                                      # the middle of a row against the wall, clear of its plinth
    if trade == "frutta":
        # Trestles with two steps of crates, tipped towards the street. The kinds are those of April.
        half = min(room / 2, 1.05)
        z = max(ground(mid - half, y), ground(mid + half, y))
        for step, (dy, h) in enumerate(((-0.02, 0.34), (-0.34, 0.16))):
            for s in (-1, 1):
                x = mid + s * (half - 0.10)
                g = ground(x, y + dy)
                st.box(x - 0.022, x + 0.022, y + dy - 0.15, y + dy - 0.11, g, z + h, "deal")
                st.box(x - 0.022, x + 0.022, y + dy + 0.11, y + dy + 0.15, g, z + h, "deal")
            for q in (-0.13, 0.0, 0.13):
                st.box(mid - half, mid + half, y + dy + q - 0.055, y + dy + q + 0.055, z + h, z + h + 0.020, "deal")
            n = max(2, int(2 * half / 0.48))
            kinds = (("orange", "lemon", "artichoke", "orange"), ("greens", "onion", "potato", "greens"))[step]
            for i in range(n):
                crate(st, r, mid - half + (i + 0.5) * 2 * half / n + r.uniform(-0.008, 0.008), y + dy + r.uniform(-0.01, 0.01), z + h + 0.021, kinds[(i + k) % 4], 0.45, 0.31)
    elif trade == "drogheria":
        x = mid - 0.15 * side
        z = ground(x, y)
        for s in (-1, 1):                                  # a plank bench: two boards for a seat, two for legs, a rail between
            st.box(x + s * 0.42 - 0.014, x + s * 0.42 + 0.014, y - 0.145, y + 0.145, z, z + 0.292, "deal")
            st.soft(x - 0.54, x + 0.54, y + s * 0.083 - 0.079, y + s * 0.083 + 0.079, z + 0.292, z + 0.320, "deal", 0.003)
        st.box(x - 0.406, x + 0.406, y - 0.012, y + 0.012, z + 0.150, z + 0.215, "deal")
        basket(st, x - 0.25, y, z + 0.32, r, 0.98, "lemon")
        basket(st, x + 0.25, y + 0.01, z + 0.32, r, 0.92, "orange")
        x = door - side * (leaf / 2 + 0.36)
        if abs(x) < wide / 2 + 0.55:
            sack(st, r, x, y, ground(x, y), "bean")
    elif trade == "mescita":
        x = mid + 0.12 * side
        z = ground(x, y)
        st.turned(x, y, z, CASK, "oak", 1, 32)
        for h in (0.10, 0.24, 0.55, 0.69):
            fat = h in (0.24, 0.55)
            st.turned(x, y, z + h, [(0.262 if fat else 0.245, 0), (0.284 if fat else 0.265, 0.012), (0.282, 0.035), (0.25, 0.04)], "hoop", 0.99, 32)
        chair_at = x - side * 0.62
        if a - 0.05 < chair_at - 0.24 and chair_at + 0.24 < b + 0.3:
            with st.at(chair_at, y - 0.03, r.uniform(-0.25, 0.25)):
                lift = ground(chair_at, y)
                st.lift = lift
                chair(st, 0, 0, 0.0)
                st.lift = 0.0
    elif trade == "latteria":
        for x, kk in ((mid + 0.22 * side, 1.05), (mid - 0.14 * side, 0.95)):
            st.turned(x, y + 0.05, ground(x, y + 0.05), CHURN, "tin", kk, 28)
    elif trade == "ghiaccio":
        for dx, dy, kk in ((-0.34, 0.06, 1.1), (0.0, -0.03, 0.95), (0.33, 0.05, 1.0)):
            st.turned(mid + dx, y + dy, ground(mid + dx, y + dy), JUG, "jug", kk, 26)
    elif trade == "emporio":
        # Zinc pails one inside another, and two brooms in the top one, leaning on the wall.
        x = mid + 0.1 * side
        z = ground(x, y)
        for i in range(4):
            st.turned(x, y, z + 0.055 * i, [(0.001, 0), (0.098, 0), (0.135, 0.245), (0.143, 0.250), (0.143, 0.258), (0.134, 0.256), (0.095, 0.010), (0.001, 0.010)], "zinc", 1, 28)
        for dx, lean in ((-0.05, 0.10), (0.04, 0.17)):
            foot, head_ = Vector((x + dx, y - 0.03, z + 0.20)), Vector((x + dx + lean, y + 0.25, z + 1.36))
            st.rod([tuple(foot), tuple(head_)], 0.012, "deal")
            up = (head_ - foot).normalized()
            across = up.cross(Vector((0, 1, 0))).normalized()
            flat = up.cross(across)
            for row in range(3):                                      # the broom of sorghum, stood head up to save its straws
                for q in range(17):
                    f = (q - 8) / 8 + r.uniform(-0.05, 0.05)
                    a0, a1 = head_ - up * 0.05 + across * f * 0.022 + flat * (row - 1) * 0.008, head_ + up * r.uniform(0.27, 0.31) + across * f * 0.118 + flat * ((row - 1) * 0.020 + r.uniform(-0.006, 0.006))
                    mid_ = a0.lerp(a1, 0.45) + across * f * 0.020
                    st.rod([tuple(a0), tuple(mid_), tuple(a1)], 0.0028, "straw", 5)
            for h in (0.045, 0.085, 0.13):
                c = head_ + up * h
                k_ = 0.026 + 0.36 * h
                st.rod([tuple(c + across * k_ * cos(w) + flat * 0.018 * sin(w)) for w in np.linspace(0, 2 * pi, 21)], 0.0024, "red", 6)
        x2 = x - side * 0.52
        if a < x2 - 0.2 and x2 + 0.2 < b + 0.2:
            z = ground(x2, y)
            for i in range(5):                                       # a coil of rope
                st.turned(x2, y, z + 0.030 * i, [(0.135, 0.0), (0.185, 0.0), (0.200, 0.015), (0.185, 0.030), (0.135, 0.030), (0.120, 0.015), (0.135, 0.0)], "straw", 1, 30)
    elif trade in ("calzolaio", "barbiere"):
        x = mid
        with st.at(x, y - 0.02, r.uniform(-0.3, 0.3)):
            st.lift = ground(x, y)
            chair(st, 0, 0, 0.0)
            st.lift = 0.0
    elif trade == "tabacchi":
        # The enamelled plate of TEMI, the tobacco works on Rhodes. One stood at a tobacconist's here; its wording and pattern are inferred.
        x, z, y = -side * (wide / 2 + 0.29), ground(0, y), -wall
        for q in (-0.12, 0.12):
            for h in (1.86, 2.26):
                st.rod([(x + q, y + 0.004, z + h), (x + q, y - 0.030, z + h)], 0.006, "tin")
        st.soft(x - 0.170, x + 0.170, y - 0.046, y - 0.034, z + 1.82, z + 2.30, "lettering", 0.004)
        st.soft(x - 0.154, x + 0.154, y - 0.049, y - 0.044, z + 1.836, z + 2.284, "enamel", 0.002)
        for text, h, size in (("TEMI", 2.14, 0.112), ("SIGARETTE", 1.985, 0.043), ("RODI", 1.915, 0.043)):
            words(st, text, x, y - 0.049, z + h, size, "lettering", 0.0012)
        st.box(x - 0.11, x + 0.11, y - 0.0498, y - 0.0485, z + 2.042, z + 2.047, "lettering")
    if not st.v:
        return None
    return st.make(f"Before the shop • {trade}", paints(), bpy.context.scene.collection)
