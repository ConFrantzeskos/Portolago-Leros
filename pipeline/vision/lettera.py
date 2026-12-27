"""A letter home, begun and left on the round table of a petty officer's flat, with its envelope, a dip pen and a bottle of ink.

All of it is inferred. The words are written for this sheet, as an ordinary man would have put them in 1939: no name, no ship, nothing about the regime, and no
sentence taken from a real letter (film/site/review/evidence/italian-texts.md). They can be read. The hand is in mano.py.
The sheet has been folded in three before, as paper sold in a folder is, and does not lie quite flat.
"""
from math import cos, pi, radians, sin
import random

import numpy as np
from mathutils import Matrix

import life
import mano
import materials as M
from scuola import pen, spline

DATE, GREETING = "Portolago, 14 aprile 1939", "Cara mamma,"
LINES = ["ti scrivo di sera, con la finestra aperta.", "Dopo il tramonto viene un poco di vento", "dal mare e fa muovere gli eucalipti", "giù lungo il viale. Qui si sta bene,",
         "la casa è nuova e ha i muri bianchi,", "solo che la sera sembra troppo grande.", "Stamattina sono passato al mercato", "rotondo a prendere le arance e il pane",
         "caldo; poi ho fatto due passi lungo", "la riva. Se tu vedessi quest'acqua", "ferma come un lago, non crederesti che"]                        # and there he was called away


def write(k, text, x0, x1, y, high, r, ink, size):
    """One line of writing from x0 on the level y; a line that would run past x1 is written a little closer."""
    lines, u = mano.strokes(text, r)
    size = min(size, (x1 - x0) / (u + 0.9))
    climb, bow = r.uniform(-0.004, 0.012), r.uniform(-0.0004, 0.0004)
    for line in lines:
        p = spline(line, 7) if len(line) > 2 else np.asarray(line, float)
        x = x0 + (p[:, 0] + 0.42 * p[:, 1]) * size
        t = (x - x0) / (x1 - x0)
        q = np.column_stack([x, y + p[:, 1] * size + climb * (x - x0) + bow * np.sin(pi * t)])
        wide, side = mano.nib(q)
        a, b = q - side * wide[:, None], q + side * wide[:, None]
        z = high(q[:, 0], q[:, 1]) + 0.00012
        k.grid(np.stack([np.column_stack([a, z]), np.column_stack([b, z])]), ink)


def sheet(k, paper, wide, deep, high, thick=0.00016):
    n, m = 40, 121
    x, y = np.meshgrid(np.linspace(-wide / 2, wide / 2, n), np.linspace(-deep / 2, deep / 2, m), indexing="ij")
    z = high(x, y)
    k.grid(np.stack([x, y, z], 2), paper)
    k.grid(np.stack([x, y, z - thick], 2), paper, flip=True)


def tint(name, paper, ink):
    """The inside of an envelope, printed with a close net of fine lines so that nobody reads through it."""
    t = M.Tree(name)
    at, z = t.add("ShaderNodeTexCoord"), t.add("ShaderNodeSeparateXYZ")
    t.link(at, z.inputs[0], "Object")

    def do(kind, a, b):
        n = t.add("ShaderNodeMath", operation=kind)
        for v, q in zip((a, b), n.inputs):
            if hasattr(v, "is_output"):
                t.links.new(v, q)
            else:
                q.default_value = v
        return n.outputs[0]
    x, y = z.outputs[0], z.outputs[1]
    lines = [t.ramp(do("SINE", do("MULTIPLY", do(way, x, do("MULTIPLY", y, 0.62)), 2 * pi / 0.00125), 0), -0.10, 0.25) for way in ("ADD", "SUBTRACT")]
    worn = t.noise(t.place(), 900.0, 3, 0.6)
    net = do("MULTIPLY", do("MAXIMUM", *lines), t.ramp(worn.outputs[0], 0.18, 0.42))
    s = t.shader(None, 0.86)
    t.links.new(t.mix(M.srgb(paper), M.srgb(ink), net), s.inputs["Base Color"])
    t.link(t.bump(t.noise(t.place(), 2600.0, 3, 0.6).outputs[0], 0.12, 0.00006), s.inputs["Normal"])
    return t.mat


def envelope(k, wide=0.150, deep=0.112):
    """Lying on its face, the flap open: four pasted flaps, the printed blue lining, and the strip of gum left bare along the edge. Each flap is a sheet with its own spring."""
    out, lined = life.pick("Envelope", lambda f: M.paper(f, "ece4d2")), life.pick("Envelope lining", lambda f: tint(f, "c9cdd0", "56708f"))
    gum = life.pick("Envelope gum", lambda f: M.paint(f, "ddd0b2", 0.33))
    a, b = wide / 2, deep / 2

    def leaf(tall, foot, tip, r, z, place, look, back, off=0.0, start=0.0, n=33, m=49):
        """A flap that tapers from its fold (half as wide as foot) to a rounded tip (half as wide as tip). off: how far its edge keeps inside the paper's."""
        v = (start + (tall - off - start) * np.sin(np.linspace(0, pi / 2, m)))
        half = foot + (tip - foot) * (v / tall) - off * 1.25
        over = np.clip((v - (tall - off - r)) / r, 0, 1)
        half = np.maximum(half * np.sqrt(np.maximum(1 - over ** 2, 0)), 0)
        x = np.linspace(-1, 1, n)[:, None] * half[None]
        y = np.broadcast_to(v, x.shape)
        h = z(x, y)
        p = np.stack([*place(x, y), h], 2)
        k.grid(p, look)
        if back:
            k.grid(p - (0, 0, 0.00017), back, flip=True)
    swell = lambda x, y: np.maximum(1 - (x / a) ** 2, 0) ** 0.5 * np.maximum(1 - (y / b) ** 2, 0) ** 0.5    # it has held a folded letter's empty shape since the shop
    # The side that takes the address, face down, and its lining
    x, y = np.meshgrid(np.linspace(-a, a, 41), np.linspace(-b, b, 33), indexing="ij")
    k.grid(np.stack([x, y, 0.0003 + 0 * x], 2), out)
    k.grid(np.stack([x, y, 0.0001 + 0 * x], 2), out, flip=True)
    x, y = x * 0.985, np.clip(y, -b + 0.001, b)
    k.grid(np.stack([x, y, 0.0005 + 0.0002 * swell(x, y)], 2), lined)
    x, t = np.meshgrid(np.linspace(-a, a, 41), np.linspace(-pi / 2, pi / 2, 7), indexing="ij")
    k.grid(np.stack([x, b + 0.0005 * np.cos(t) - 0.0002, 0.00045 + 0.00045 * np.sin(t)], 2), out)              # the fold itself is round
    # The two side flaps, then the lower one pasted over them: its tip stands a little open
    for s in (-1, 1):
        leaf(a - 0.006, b - 0.0004, 0.010, 0.010, lambda x, y: 0.0009 + 0.0013 * swell(a - y, x) + 0.0010 * np.clip(x * s / b, 0, 1) ** 2 * np.clip(y / a, 0, 1), lambda x, y, s=s: (s * (a - y), x * s), out, out)
    leaf(b + 0.010, a - 0.0004, 0.012, 0.013, lambda x, y: 0.0013 + 0.0016 * swell(x, y - b) + 0.0022 * np.clip(y / (b + 0.010), 0, 1) ** 4, lambda x, y: (x, y - b), out, out)
    # The flap stands off its fold and bends back towards the table; one corner higher than the other
    rise = lambda x, y: 0.0006 + 0.0185 * np.sin(np.clip(y / 0.068, 0, 1) * 1.95) * (1 + 1.6 * x) + 0.0016 * np.cos(x / a * 1.4) * np.clip(y / 0.012, 0, 1)
    over = lambda x, y: (x, b + y * 0.955)
    leaf(0.066, a - 0.0004, 0.011, 0.013, rise, over, gum, out)
    leaf(0.066, a - 0.0004, 0.011, 0.012, lambda x, y: rise(x, y) + 0.00012, over, lined, None, 0.0075)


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
    write(k, DATE, 0.004, wide / 2 - 0.007, top, high, r, ink, 0.0025)
    write(k, GREETING, -wide / 2 + 0.013, 0.0, top - 2 * step, high, r, ink, 0.0026)
    for i, text in enumerate(LINES):
        write(k, text, -wide / 2 + (0.021 if i == 0 else 0.011) + r.uniform(-0.0008, 0.0008), wide / 2 - 0.006, top - (3.4 + i) * step, high, r, ink, 0.0026)
    foot = top - (3.4 + len(LINES)) * step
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
