"""A letter home, begun and left on the round table of a petty officer's flat, with its envelope, a dip pen and a bottle of ink.

All of it is inferred. The writing is made of real letters of a cursive hand, joined into words, and says nothing: it is there for the eye and not to be read.
The sheet has been folded in three before, as paper sold in a folder is, and does not lie quite flat.
"""
from math import cos, pi, radians, sin
import random

import numpy as np
from mathutils import Matrix

import life
import materials as M
from scuola import pen, spline

# Cursive letters: points of one stroke, the height of a small letter being 1. Each starts low on the left and runs on to the next.
HAND = {
    "e": [(0, .10), (.35, .45), (.62, .85), (.45, 1.0), (.25, .75), (.25, .30), (.50, .0), (.85, .20)],
    "l": [(0, .10), (.40, .90), (.62, 1.9), (.48, 2.2), (.34, 1.8), (.32, .50), (.50, .0), (.80, .20)],
    "i": [(0, .10), (.35, .70), (.42, 1.0), (.38, .50), (.45, .05), (.65, .0), (.90, .20)],
    "n": [(0, .10), (.25, .80), (.35, .95), (.35, .40), (.33, .0), (.38, .50), (.65, .95), (.85, .85), (.82, .35), (.92, .02), (1.2, .20)],
    "m": [(0, .10), (.25, .80), (.35, .95), (.34, .40), (.32, .0), (.38, .50), (.60, .95), (.78, .85), (.76, .0), (.82, .50), (1.05, .95), (1.25, .85), (1.22, .35), (1.32, .02), (1.6, .20)],
    "u": [(0, .10), (.28, .70), (.34, 1.0), (.32, .35), (.50, .0), (.80, .30), (.92, 1.0), (.90, .35), (1.0, .0), (1.25, .20)],
    "o": [(0, .10), (.30, .70), (.60, .98), (.30, .85), (.20, .40), (.42, .02), (.72, .35), (.66, .85), (.50, .98), (.75, .86), (1.0, .80)],
    "a": [(0, .10), (.30, .60), (.72, .95), (.40, .98), (.18, .50), (.32, .03), (.62, .35), (.78, .98), (.74, .40), (.86, .02), (1.15, .20)],
    "t": [(0, .10), (.35, .90), (.48, 1.7), (.42, .80), (.45, .10), (.60, .0), (.85, .20)],
    "d": [(0, .10), (.30, .60), (.72, .95), (.40, .98), (.18, .50), (.32, .03), (.62, .35), (.80, 1.2), (.86, 2.0), (.78, 1.0), (.76, .30), (.88, .02), (1.15, .20)],
    "r": [(0, .10), (.30, .85), (.38, 1.08), (.50, .92), (.75, .92), (.68, .40), (.78, .02), (1.05, .20)],
    "s": [(0, .10), (.35, .75), (.45, 1.08), (.60, .60), (.55, .10), (.30, .02), (.60, .02), (.95, .20)],
    "c": [(0, .10), (.30, .60), (.65, .92), (.50, 1.0), (.22, .70), (.20, .25), (.45, .0), (.85, .20)],
    "p": [(0, .10), (.30, .80), (.36, 1.0), (.30, .0), (.22, -1.1), (.34, .20), (.60, .95), (.85, .60), (.65, .05), (.45, .05), (1.05, .20)],
    "g": [(0, .10), (.30, .60), (.72, .95), (.40, .98), (.18, .50), (.32, .05), (.62, .40), (.78, .98), (.72, .0), (.60, -1.0), (.35, -1.05), (.40, -.60), (1.1, .20)],
    "v": [(0, .10), (.25, .90), (.40, .95), (.50, .10), (.60, .05), (.85, .70), (.90, 1.0), (1.1, .90)],
    "h": [(0, .10), (.35, 1.2), (.50, 2.1), (.36, 2.1), (.28, 1.0), (.28, .0), (.38, .60), (.65, .95), (.82, .80), (.80, .30), (.92, .0), (1.2, .20)],
}
WORDS = "che non una del sono mare casa sera tanto molto sole vento nave porto lettera ancora sempre tutti ieri domani poco con dalla nostra vostro strada marina isola lungo primavera ora poi mi ti ci di la le il lo per se come mandate salute".split()


def write(k, x0, x1, y, high, r, ink, size, stop=1.0):
    """One line of writing from x0 towards x1 on the level y."""
    x = x0 + r.uniform(0, 0.002)
    end = x0 + (x1 - x0) * stop
    while True:
        word = r.choice(WORDS)
        run, u = [], 0.0
        tilt, big = r.uniform(-0.05, 0.05), size * r.uniform(0.93, 1.07)
        marks = []
        for c in word:
            own = r.uniform(0.92, 1.10)
            for px, py in HAND[c][(1 if run else 0):]:
                run.append((u + px * own + r.uniform(-0.02, 0.02), py * (1 + r.uniform(-0.05, 0.05))))
            if c == "i":
                marks.append([(u + 0.62, 1.55 + r.uniform(0, 0.2)), (u + 0.72, 1.50)])
            if c == "t":
                marks.append([(u + 0.12, 1.25), (u + 0.45, 1.32), (u + 0.95, 1.38)])
            u += HAND[c][-1][0] * own * 0.98
        if x + u * big > end:
            return
        for line in [spline(run, 7)] + marks:
            p = np.asarray(line, float)
            if len(p) < 2:
                continue
            q = np.column_stack([x + (p[:, 0] + 0.42 * p[:, 1] + tilt * p[:, 1]) * big, y + p[:, 1] * big + tilt * 0.10 * p[:, 0] * big])
            d = np.gradient(q, axis=0)
            d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12
            wide = 0.00010 + 0.00021 * np.clip(-d[:, 1], 0, 1) ** 1.3                      # a pointed nib opens on the way down
            wide[0] = wide[-1] = 0.00007
            nx, ny = -d[:, 1] * wide, d[:, 0] * wide
            z = high(q[:, 0], q[:, 1]) + 0.00012
            k.grid(np.stack([np.column_stack([q[:, 0] - nx, q[:, 1] - ny, z]), np.column_stack([q[:, 0] + nx, q[:, 1] + ny, z])]), ink)
        x += (u + r.uniform(0.75, 1.15)) * big


def sheet(k, paper, wide, deep, high, thick=0.00016):
    n, m = 40, 121
    x, y = np.meshgrid(np.linspace(-wide / 2, wide / 2, n), np.linspace(-deep / 2, deep / 2, m), indexing="ij")
    z = high(x, y)
    k.grid(np.stack([x, y, z], 2), paper)
    k.grid(np.stack([x, y, z - thick], 2), paper, flip=True)


def envelope(k, wide=0.150, deep=0.112):
    """Lying on its face, the flap open: four pasted flaps, and the printed blue lining inside."""
    out, lined = life.pick("Envelope", lambda f: M.paper(f, "ece4d2")), life.pick("Envelope lining", lambda f: M.paper(f, "66758a"))
    a, b = wide / 2, deep / 2

    def ply(pts, z, look, back=None, lift=()):
        p = [(x, y, z + (lift[i] if lift else 0)) for i, (x, y) in enumerate(pts)]
        n = len(p)
        k.add(p + [(x, y, w - 0.00018) for x, y, w in p], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], [look, back or look] + [look] * n)
    ply([(-a, -b), (a, -b), (a, b), (-a, b)], 0.0004, out)
    ply([(-a + 0.002, -b), (a - 0.002, -b), (a - 0.002, b - 0.001), (-a + 0.002, b - 0.001)], 0.0007, lined)
    ply([(-a, -b), (-0.004, -0.006), (-0.004, 0.006), (-a, b)], 0.0011, out)
    ply([(a, b), (0.004, 0.006), (0.004, -0.006), (a, -b)], 0.0011, out)
    ply([(-a, -b), (a, -b), (0.010, 0.012), (-0.010, 0.012)], 0.0015, out)
    ply([(-a, b), (a, b), (0.016, b + 0.062), (-0.016, b + 0.062)], 0.0010, lined, out, (0.0, 0.0, 0.017, 0.016))


def bottle(k, x, y, turn):
    """A square ink bottle of heavy glass, half empty, its cork beside it."""
    glass, ink = life.pick("Ink bottle glass", lambda f: M.glass(f, "e6efec")), life.pick("Ink in the bottle", lambda f: M.paint(f, "0a0f22", 0.05))
    c, s = cos(turn), sin(turn)

    def ring(half, z, r, n=6):
        pts = []
        for i in range(4):
            q = i * pi / 2 + pi / 4
            cx, cy = (half - r) * np.sign(cos(q)), (half - r) * np.sign(sin(q))
            for t in np.linspace(-pi / 4, pi / 4, n):
                px, py = cx + r * cos(q + t), cy + r * sin(q + t)
                pts.append((x + px * c - py * s, y + px * s + py * c, z))
        return pts
    outer = [ring(0.0215, 0, 0.004), ring(0.0230, 0.0015, 0.005), ring(0.0230, 0.0300, 0.005), ring(0.0205, 0.0350, 0.007), ring(0.0130, 0.0385, 0.0129), ring(0.0122, 0.0400, 0.0121), ring(0.0122, 0.0465, 0.0121),
             ring(0.0140, 0.0472, 0.0139), ring(0.0142, 0.0500, 0.0141), ring(0.0132, 0.0512, 0.0131), ring(0.0102, 0.0510, 0.0101), ring(0.0100, 0.0400, 0.0099), ring(0.0180, 0.0335, 0.0060), ring(0.0198, 0.0300, 0.0045),
             ring(0.0198, 0.0050, 0.0045), ring(0.0185, 0.0038, 0.0040)]
    k.grid(outer, glass, True)
    k.add(outer[0], [tuple(range(len(outer[0])))[::-1]], glass)
    k.add(outer[-1], [tuple(range(len(outer[-1])))], glass)
    pool = [ring(0.0184, 0.0037, 0.0040), ring(0.0199, 0.0050, 0.0045), ring(0.0199, 0.0195, 0.0045)]
    k.grid(pool, ink, True)
    k.add(pool[0], [tuple(range(len(pool[0])))[::-1]], ink)
    k.add(pool[-1], [tuple(range(len(pool[-1])))], ink)
    cork = life.pick("Table cork", lambda f: M.plaster(f, "b08a5e", 0.9, 1.4, 0.0))
    k.turned([(0, 0.0), (0.0088, 0.0), (0.0092, 0.0006), (0.0104, 0.0150), (0.0100, 0.0156), (0, 0.0156)], cork, (x + 0.030, y - 0.034, 0.0100), (0.84, 0.54, 0.07), 24)


def letter(group, x, y, z, turn, seed=5):
    """The sheet lies about (x, y) at the height z, its foot towards the writer, who sits at -y before the turn."""
    r = random.Random(seed)
    k = life.Kit()
    paper, ink = life.pick("Letter paper", lambda f: M.paper(f, "f0eadc")), life.pick("Letter ink", lambda f: M.paint(f, "1a2146", 0.42))
    wide, deep = 0.140, 0.210

    def high(a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        fold = sum(0.0034 * np.exp(-np.abs(b - q) / 0.020) for q in (-0.035, 0.035))
        curl = 0.0065 * np.clip((a / (wide / 2) + b / (deep / 2)) / 2, 0, 1) ** 5 + 0.0045 * np.clip((-a / (wide / 2) + b / (deep / 2)) / 2, 0, 1) ** 6
        return 0.0007 + fold + curl + 0.0004 * np.sin(38 * a + 3) * np.sin(21 * b)
    sheet(k, paper, wide, deep, high)
    step = 0.0088
    top = deep / 2 - 0.022
    write(k, 0.012, wide / 2 - 0.010, top, high, r, ink, 0.0025, 0.95)
    write(k, -wide / 2 + 0.014, 0.0, top - 2 * step, high, r, ink, 0.0027)
    for i in range(12):
        write(k, -wide / 2 + (0.022 if i in (0, 6) else 0.011) + r.uniform(-0.001, 0.001), wide / 2 - 0.007, top - (3.4 + i) * step, high, r, ink, 0.0025, 1.0 if i < 11 else 0.46)
    foot = top - 14.4 * step
    pen(k, (0.004, foot - 0.004, float(high(0.004, foot - 0.004))), radians(-38), 0.018, dark=False)
    e = life.Kit()
    envelope(e)
    c, s = cos(radians(17)), sin(radians(17))
    k.join(e, lambda v: np.column_stack([v[:, 0] * c - v[:, 1] * s - 0.150, v[:, 0] * s + v[:, 1] * c + 0.035, v[:, 2]]))
    bottle(k, 0.135, 0.090, radians(24))
    o = k.object("Palazzina • Letter home", 40)
    group.objects.link(o)
    o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z")
    return o
