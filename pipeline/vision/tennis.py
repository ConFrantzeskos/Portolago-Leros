"""The officers' tennis court, down to the strings: net, umpire's chair, bench, rackets, a press and white balls.

Sources
* Martinoli and Perotti 1999, p. 252: the garden of the Circolo Ufficiali with its geometric paths and beds, and the tennis court.
* The rules of the game for the court of 23.77 by 10.97 m, the net 0.914 m high in the middle and 1.07 m at the posts, and the ball of about 65 mm.
* Rackets of the 1930s were bent from strips of ash, strung with gut, gripped in leather, and kept from warping in a wooden press with four wing nuts. Balls were white.
Inferred: the surface (red clay), the furniture and everything lying on it.

Each function returns one object standing on z = 0, unless it says otherwise.
"""
from math import cos, pi, radians, sin
import random

import numpy as np
from mathutils import Matrix, Vector

import arredi
import life
import materials as M
from life import Kit, pick

WINGS = 6.40                                    # half the net's length, post to middle


def varnished(name, hexa, deep=0.62):
    """Varnished hardwood whose grain follows the piece, bend and all. It reads the place on the lath from the attribute "laid": metres along, metres across, which lath."""
    t = M.Tree(name)
    c, at = M.srgb(hexa), t.add("ShaderNodeAttribute", attribute_name="laid")

    def lay(along, across):
        m = t.add("ShaderNodeVectorMath", operation="MULTIPLY")
        m.inputs[1].default_value = (along, across, 37.0)
        t.link(at, m.inputs[0], "Vector")
        return m
    rings, pores, cloud = t.noise(lay(3.2, 420.0), 1.0, 3, 0.55), t.noise(lay(60.0, 3200.0), 1.0, 2, 0.6), t.noise(lay(9.0, 40.0), 1.0, 3, 0.5)
    dim = lambda k: tuple(v * k for v in c[:3]) + (1,)
    tone = t.mix(dim(deep), dim(1.16), t.ramp(rings.outputs[0], 0.34, 0.62))
    tone = t.mix(tone, dim(deep * 0.66), t.mix((0, 0, 0, 1), (0.7, 0.7, 0.7, 1), t.ramp(pores.outputs[0], 0.60, 0.72)))
    tone = t.mix(tone, t.mix((0.90, 0.88, 0.84, 1), (1.06, 1.05, 1.04, 1), cloud.outputs[0]), 1.0, "MULTIPLY")
    s = t.shader(None, 0.46)
    t.links.new(tone, s.inputs["Base Color"])
    s.inputs["Coat Weight"].default_value, s.inputs["Coat Roughness"].default_value, s.inputs["Coat Tint"].default_value = 0.55, 0.16, (1.0, 0.95, 0.86, 1)
    t.link(t.bump(pores.outputs[0], 0.10, 0.0002), s.inputs["Normal"])
    return t.mat


def ash():
    return pick("Racket ash", lambda f: varnished(f, "cdaa74"))


def dark():
    return pick("Racket walnut", lambda f: varnished(f, "74492c", 0.55))


def grain(k, start, way, seed):
    """Tell everything added to a kit since point number start how its grain runs: along way, a bearing in the plane z = 0."""
    p = np.concatenate(k.v)[start:]
    c, s = cos(way), sin(way)
    k.laid.append((start, np.stack([p[:, 0] * c + p[:, 1] * s, p[:, 1] * c - p[:, 0] * s + 0.7 * p[:, 2], np.full(len(p), seed)], 1)))


def felt(name="Tennis flannel"):
    """White flannel, brushed up by play and reddened where it has met the court."""
    def make(full):
        t = M.Tree(full)
        at, own = t.place(), t.add("ShaderNodeObjectInfo")
        fine, cloud = t.noise(at, 900, 4, 0.75), t.noise(at, 26, 5, 0.62)
        s = t.shader(None, 0.95)
        c = t.mix(M.srgb("e9e3d2"), M.srgb("f6f2e6"), fine.outputs[0])
        t.links.new(t.mix(c, M.srgb("b9785a"), t.mix((0, 0, 0, 1), (0.55, 0.55, 0.55, 1), t.ramp(cloud.outputs[0], 0.52, 0.78))), s.inputs["Base Color"])
        s.inputs["Sheen Weight"].default_value = 0.6
        s.inputs["Sheen Roughness"].default_value = 0.5
        t.link(t.bump(fine.outputs[0], 0.7, 0.0011), s.inputs["Normal"])
        t.nodes.remove(own)
        return t.mat
    return pick(name, make)


def clay(name="Tennis clay"):
    """Crushed brick, swept in long strokes along the court, with darker damp ground showing where the top has been scuffed away."""
    t = M.Tree(name)
    at = t.place()
    diff, _, disp = t.scan("sandy_gravel", 0.9)
    base = t.tinted("sandy_gravel", M.srgb("c07a56"), 0.55, diff)
    sweep = t.add("ShaderNodeMapping")
    sweep.inputs["Scale"].default_value = (0.35, 34, 1)
    bend, stir = t.noise(at, 0.22, 2, 0.5), t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    t.link(bend, stir.inputs[0], "Color")
    stir.inputs[1].default_value = (0, 0.9, 0)
    t.link(at, stir.inputs[2])
    t.link(stir, sweep.inputs[0])
    lines, wide, scuff = t.noise(sweep, 1.0, 5, 0.62), t.noise(at, 0.5, 5, 0.6), t.noise(at, 2.4, 6, 0.66)
    c = t.mix(base, t.mix((0.90, 0.89, 0.88, 1), (1.09, 1.08, 1.06, 1), lines.outputs[0]), 1.0, "MULTIPLY")
    c = t.mix(c, t.mix((0.90, 0.88, 0.87, 1), (1.08, 1.07, 1.05, 1), t.ramp(wide.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    c = t.mix(c, t.mix(c, M.srgb("8f5238"), 0.40), t.ramp(scuff.outputs[0], 0.62, 0.74))
    s = t.shader(None, 0.92)
    t.links.new(c, s.inputs["Base Color"])
    low = t.bump(lines.outputs[0], 0.30, 0.006)
    t.link(t.bump(disp, 0.45, 0.003, low), s.inputs["Normal"])
    return t.mat


def strip(k, path, wide, thick, look, inner=None, plies=0):
    """A bent lath along a run of points in the racket's plane: wide across the run, thick through the plane. plies: the thin strips it is glued up from,
    which show as fine dark lines on both flats."""
    start = k.n
    p = np.asarray(path, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    w, h, r = wide / 2, thick / 2, min(wide, thick) * 0.28
    sec = []
    for cx, cy, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
        sec += [(cx + r * cos(radians(a0 + a)), cy + r * sin(radians(a0 + a))) for a in (0, 30, 60, 90)]
    grid = np.stack([np.stack([p[:, 0] + n[:, 0] * a, p[:, 1] + n[:, 1] * a, np.full(len(p), b)], 1) for a, b in sec], 1)
    k.grid(grid, (lambda i, j: inner if 4 <= j <= 6 else look) if inner else look, True)
    for e in (0, -1):
        k.add(grid[e], [tuple(range(len(sec)))[::1 if e else -1]], look)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    lie = np.array([[a + 0.7 * b, 0.0] for a, b in sec])
    laid = np.concatenate([np.stack([np.full(len(sec), u), lie[:, 0], np.zeros(len(sec))], 1) for u in [*run, run[0], run[-1]]])
    k.laid.append((start, laid))
    glue = pick("Racket glue line", lambda f: M.paint(f, "5a3a20", 0.42)) if plies else None
    for q in range(1, plies):
        a = -w + wide * q / plies
        for z in (1, -1):
            k.grid(np.stack([np.stack([p[:, 0] + n[:, 0] * (a + e), p[:, 1] + n[:, 1] * (a + e), np.full(len(p), z * (h + 0.00003))], 1) for e in (-0.00016 * z, 0.00016 * z)], 1), glue)


def whip(k, at, way, wide, thick, turns, look):
    """Thread wound round a lath: at is the middle of the winding, way the bearing of the lath in the plane."""
    c, s = cos(way), sin(way)
    w, h = wide / 2 + 0.0006, thick / 2 + 0.0006
    for i in range(turns):
        d = (i - turns / 2 + 0.5) * 0.00125
        loop = [(q * w, z * h) for q, z in ((1, -0.6), (1, 0.6), (0.7, 1), (-0.7, 1), (-1, 0.6), (-1, -0.6), (-0.7, -1), (0.7, -1))]
        k.tube([(at[0] + c * d - s * q, at[1] + s * d + c * q, z) for q, z in loop], 0.00068, look, 5, closed=True)


def frame(pressed=False, thread="1f4a3a"):
    """A racket lying in the plane z = 0, its butt at the origin and its head up y, 0.685 m long. pressed: in its wooden press."""
    k = Kit()
    wood, core, gut = ash(), dark(), pick("Racket gut", lambda f: M.paint(f, "dcc590", 0.22))
    wound, hide = pick("Racket thread " + thread, lambda f: M.paint(f, thread, 0.5)), life.dull("Racket grip", "5b3a26", 0.62, 0.15, 0.0, 0.5, 0.2)
    cy, a, b = 0.545, 0.1085, 0.1415
    arm = [(0.0088, 0.150), (0.0088, 0.24), (0.0092, 0.325), (0.0165, 0.368), (0.0385, 0.402)]
    ring = [(a * cos(q), cy + b * sin(q)) for q in np.radians(np.linspace(-50, 230, 60))]
    path = np.array(arm + ring + [(-x, y) for x, y in arm[::-1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    fine = np.linspace(0, s[-1], 190)
    path = np.stack([np.interp(fine, s, path[:, 0]), np.interp(fine, s, path[:, 1])], 1)
    for _ in range(3):
        path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
    strip(k, path, 0.0125, 0.0180, wood, core, 4)
    start = k.n
    # The wedge that closes the head and runs down between the two arms.
    low = [((a - 0.006) * cos(q), cy + (b - 0.006) * sin(q)) for q in np.radians(np.linspace(-52, -128, 17))]
    k.slab(low + [(-0.030, 0.398), (-0.010, 0.366), (-0.0035, 0.330), (0.0035, 0.330), (0.010, 0.366), (0.030, 0.398)], -0.0082, 0.0082, core, 2)
    k.box(-0.004, 0.004, 0.150, 0.335, -0.0084, 0.0084, core)
    grain(k, start, pi / 2, 5.0)
    # Strings, woven over and under.
    ia, ib = a - 0.004, b - 0.004
    xs, ys = (np.arange(18) - 8.5) * 0.0108, cy + (np.arange(21) - 10) * 0.0124
    for i, x in enumerate(xs):
        h = ib * (1 - (x / ia) ** 2) ** 0.5
        run = [cy - h] + [y for y in ys if abs(y - cy) < h - 0.002] + [cy + h]
        k.tube([(x, y, 0.0 if q in (0, len(run) - 1) else 0.00055 * (1 if (i + round((y - ys[0]) / 0.0124)) % 2 else -1)) for q, y in enumerate(run)], 0.00068, gut, 6, up=(1, 0, 0))
    for j, y in enumerate(ys):
        if abs(y - cy) > ib - 0.006:
            continue
        w = ia * (1 - ((y - cy) / ib) ** 2) ** 0.5
        run = [-w] + [x for x in xs if abs(x) < w - 0.002] + [w]
        k.tube([(x, y, 0.0 if q in (0, len(run) - 1) else 0.00055 * (-1 if (round((x - xs[0]) / 0.0108) + j) % 2 else 1)) for q, x in enumerate(run)], 0.00068, gut, 6, up=(0, 1, 0))
    for q in (-1, 1):
        whip(k, (q * 0.0655, 0.4325), radians(90 - q * 47), 0.0125, 0.0180, 14, wound)
    whip(k, (0, 0.322), radians(90), 0.0312, 0.0180, 16, wound)
    whip(k, (0, 0.170), radians(90), 0.0312, 0.0190, 10, wound)
    # The grip: eight-sided, wound in one strip of leather, with a small butt.
    rows, n = 120, 48
    t = np.arange(n) * 2 * pi / n
    oct_ = lambda q: 1 / np.cos((q + pi / 8) % (pi / 4) - pi / 8)
    out = []
    for y in np.linspace(0.0, 0.163, rows):
        seam = ((y / 0.0225 - t / (2 * pi)) % 1.0)
        r = (0.0162 + 0.0022 * np.exp(-y / 0.010) - 0.0010 * (y / 0.163)) * oct_(t) * (1 - 0.055 * np.exp(-((seam - 0.5) / 0.05) ** 2) + 0.012 * (seam - 0.5))
        out.append(np.stack([r * np.cos(t) * 1.0, np.full(n, y), r * np.sin(t) * 0.86], 1))
    k.grid(out, hide, True)
    k.add(out[0], [tuple(range(n))], hide)
    k.turned([(0.0085, 0.0), (0.0070, 0.0012), (0, 0.0016)], life.metal("Racket tack", "b9a06a", 0.3, 0.2), (0, 0, 0), (0, -1, 0), 20)
    if pressed:
        iron = life.metal("Press bolts", "b9b7ae", 0.34, 0.25)
        y0, y1, w0, w1 = cy - 0.150, cy + 0.158, 0.130, 0.160
        for z in (0.0172, -0.0172):
            lo, hi = z - 0.0072, z + 0.0072
            for x in (-1, 1):
                start = k.n
                k.slab([(x * w0 - 0.0165, y0 - 0.02), (x * w0 + 0.0165, y0 - 0.02), (x * w1 + 0.0165, y1 + 0.02), (x * w1 - 0.0165, y1 + 0.02)], lo, hi, wood, 2)
                grain(k, start, pi / 2 - x * 0.095, 11.0 + x + 40 * z)
            for y, w in ((y0, w0), (y1, w1)):
                start = k.n
                k.box(-w + 0.0168, w - 0.0168, y - 0.0165, y + 0.0165, lo + 0.0006, hi - 0.0006, wood, 0.002)
                grain(k, start, 0.0, 21.0 + 13 * y + 40 * z)
        for x, y in ((w0, y0), (-w0, y0), (w1, y1), (-w1, y1)):
            k.tube([(x, y, -0.030), (x, y, 0.045)], 0.0028, iron, 12)
            k.turned([(0.0095, 0.0246), (0.0095, 0.0258), (0, 0.0259)], iron, (x, y, 0), n=20)
            k.turned([(0.0062, 0.0262), (0.0060, 0.0330), (0.0040, 0.0345), (0, 0.0345)], iron, (x, y, 0), n=16)
            k.turned([(0.0085, 0.0248), (0.0060, 0.0290), (0, 0.0300)], iron, (x, y, 0), (0, 0, -1), 16)
            w = 0.6 + 40 * x + 11 * y
            for q in (0, pi):
                c, s_ = cos(w + q), sin(w + q)
                k.tube([(x + 0.005 * c, y + 0.005 * s_, 0.0285), (x + 0.0125 * c, y + 0.0125 * s_, 0.0315), (x + 0.0165 * c, y + 0.0165 * s_, 0.0390), (x + 0.0125 * c, y + 0.0125 * s_, 0.0420)], (0.0026, 0.0030, 0.0032, 0.0022), iron, 8, flat=0.55)
    return k


def racket(pressed=False, thread="1f4a3a"):
    return frame(pressed, thread).object("Tennis • Racket" + (" in its press" if pressed else ""), 38)


def ball(seed=0):
    """A white ball: two pieces of flannel shaped like a figure of eight, sewn edge to edge."""
    r0 = 0.0328
    m, n = 72, 144
    th, ph = np.linspace(0.0, pi, m), np.arange(n) * 2 * pi / n
    T, P = np.meshgrid(th, ph, indexing="ij")
    U = np.stack([np.sin(T) * np.cos(P), np.sin(T) * np.sin(P), np.cos(T)], -1)
    q = np.linspace(0, 2 * pi, 480, endpoint=False)
    c = 0.44
    seam = np.stack([c * np.sin(q) * 0 + (1 - c) * np.cos(q) + c * np.cos(3 * q), (1 - c) * np.sin(q) - c * np.sin(3 * q), 2 * (c * (1 - c)) ** 0.5 * np.sin(2 * q)], 1)
    seam /= np.linalg.norm(seam, axis=1)[:, None]
    near = np.arccos(np.clip(np.max(U.reshape(-1, 3) @ seam.T, 1), -1, 1)).reshape(m, n)
    R = r0 * (1 - 0.050 * np.exp(-(near / 0.050) ** 2))
    k = Kit()
    k.grid(U * R[..., None], felt(), True)
    # The nap: short wool fibres standing off the cloth, which soften the outline and the edge of the shadow.
    g = np.random.default_rng(100 + seed)
    many = 16000
    d = g.normal(size=(many, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    d = d[np.max(d @ seam.T, 1) < cos(0.045)]
    side = np.cross(d, g.normal(size=d.shape))
    side /= np.linalg.norm(side, axis=1)[:, None]
    lean, long, broad = np.cross(side, d), g.uniform(0.0008, 0.0024, len(d))[:, None], 0.000035
    a, b, c_ = d * (r0 - 0.0002), d * (r0 + 0.38 * long) + lean * 0.25 * long, d * (r0 + 0.60 * long) + lean * 0.95 * long
    hair = np.stack([a - side * broad, a + side * broad, b - side * broad, b + side * broad, c_], 1).reshape(-1, 3)
    i = np.arange(len(d)) * 5
    k.add(hair, [tuple(q) for q in np.stack([i, i + 1, i + 3, i + 2], 1).tolist()] + [tuple(q) for q in np.stack([i + 2, i + 3, i + 4], 1).tolist()], felt())
    o = k.object("Tennis • Ball", 60)
    turn = Matrix.Rotation(0.9 + 1.7 * seed, 4, Vector((0.3, 0.8, 0.5 + 0.2 * seed)).normalized())
    o.data.transform(Matrix.Translation((0, 0, r0)) @ turn)
    return o


def height(y):
    """The top of the net, y metres from its middle."""
    return 0.914 + 0.156 * (abs(y) / WINGS) ** 1.6


def net():
    """The net along y, its middle at the origin: tarred cotton in square meshes, a canvas band along the top, a strap in the middle, posts and a winder."""
    k = Kit()
    cord, band, rope = life.dull("Net cord", "2b2a26", 0.85, 0.1, 0.0, 0.8), life.canvas("Net band", "e9e4d4"), life.metal("Net wire", "8d8a82", 0.45, 0.3)
    paint, iron = life.enamel("Net posts", "3d5a50", 0.25), life.iron("Net iron", "26282a", 0.15)
    pitch, half = 0.0445, WINGS - 0.06
    ny, nz = int(2 * half / pitch), 20
    ys = np.linspace(-half, half, ny + 1)
    tops = np.array([height(y) - 0.045 for y in ys])
    slack = lambda y, f: 0.010 * np.sin(2.1 * y + 0.6) * f + 0.006 * np.sin(5.3 * y) * f * f
    grid = np.zeros((ny + 1, nz + 1, 3))
    rng = np.random.default_rng(3)
    for i, y in enumerate(ys):
        f = np.linspace(0, 1, nz + 1)
        z = tops[i] - f * (tops[i] - 0.022 - 0.012 * abs(sin(3 * y)))
        grid[i] = np.stack([slack(y, f) + rng.normal(0, 0.0012, nz + 1) * f, np.full(nz + 1, y) + rng.normal(0, 0.0014, nz + 1) * f + 0.004 * np.sin(1.3 * y) * f, z], 1)

    def cords(p, r_):
        """Many cords at once: p is (cords, points, 3)."""
        d = np.gradient(p, axis=1)
        d /= np.linalg.norm(d, axis=2)[..., None]
        u = np.cross(d, np.array((1.0, 0.0, 0.0)))
        u /= np.linalg.norm(u, axis=2)[..., None]
        w = np.cross(d, u)
        c, n = p.shape[:2]
        ring = np.stack([p + r_ * (cos(t) * u + sin(t) * w) for t in (0.4, 0.4 + pi / 2, 0.4 + pi, 0.4 + 1.5 * pi)], 2)
        v = ring.reshape(-1, 3)
        f = []
        for i in range(c):
            for j in range(n - 1):
                a = (i * n + j) * 4
                f += [(a + e, a + (e + 1) % 4, a + 4 + (e + 1) % 4, a + 4 + e) for e in range(4)]
        k.add(v, f, cord)
    cords(grid, 0.0012)
    cords(grid.transpose(1, 0, 2)[1:], 0.0012)
    knots = grid[:, 1:].reshape(-1, 3)
    o = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float) * 0.0025
    k.add((knots[:, None] + o[None]).reshape(-1, 3), [tuple(6 * i + e for e in t) for i in range(len(knots)) for t in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5))], cord)
    # The band: canvas folded over the wire and sewn, a little puckered between the stitches.
    yy = np.linspace(-half, half, 420)
    sec = [(-0.0045, -0.052), (-0.0060, -0.036), (-0.0068, -0.016), (-0.0052, -0.003), (0, 0.0015), (0.0052, -0.003), (0.0068, -0.016), (0.0060, -0.036), (0.0045, -0.052)]
    k.grid([[(a * (1 + 0.16 * sin(41 * y + 3 * b * 60)) + 0.004 * sin(2.1 * y + 0.6) * 0.3, y, height(y) + b + 0.0012 * sin(23 * y) * (b < -0.03)) for a, b in sec] for y in yy], band)
    for q in (-1, 1):
        y = q * WINGS
        k.tube([(0, q * half, height(half) - 0.004), (0, y - 0.03 * q, 1.072)], 0.0030, rope, 8)
        k.turned([(0, 0), (0.052, 0), (0.052, 0.01), (0.044, 0.02), (0.043, 1.055), (0.052, 1.065), (0.054, 1.085), (0.040, 1.105), (0, 1.112)], paint, (0, y, 0), n=36)
        k.turned([(0.085, -0.002), (0.085, 0.010), (0.060, 0.018), (0.045, 0.020)], iron, (0, y, 0), n=28)
    y = WINGS + 0.045
    k.box(-0.030, 0.030, y, y + 0.045, 0.80, 0.90, iron, 0.006)                                              # the winder
    k.turned([(0.024, 0), (0.024, 0.006), (0.012, 0.008), (0.012, 0.022), (0, 0.022)], iron, (0.030, y + 0.022, 0.85), (1, 0, 0), 24)
    k.tube([(0.048, y + 0.022, 0.85), (0.050, y + 0.022, 0.98)], 0.0065, iron, 10)
    k.tube([(0.050, y + 0.022, 0.975), (0.110, y + 0.022, 0.975)], (0.010, 0.012), dark(), 14)
    # The strap down the middle, with its buckle.
    k.box(-0.0075, -0.0062, -0.025, 0.025, 0.03, 0.918, band, 0.0004)
    k.box(0.0062, 0.0075, -0.025, 0.025, 0.03, 0.918, band, 0.0004)
    k.box(-0.0075, 0.0075, -0.025, 0.025, 0.9165, 0.9185, band, 0.0005)
    k.tube([(-0.0095, -0.030, 0.30), (-0.0095, 0.030, 0.30), (-0.0095, 0.030, 0.335), (-0.0095, -0.030, 0.335)], 0.0020, rope, 8, closed=True)
    k.box(-0.03, 0.03, -0.03, 0.03, -0.01, 0.030, iron, 0.005)
    return k.object("Tennis • Net", 40)


def umpire():
    """The umpire's chair: a ladder with a seat on it, painted white. It looks towards -x."""
    k = Kit()
    white = life.enamel("Garden white", "ece7d9", 0.30)
    seat, back = 1.42, 2.10
    for q in (-1, 1):
        for a, b in (((-0.52, q * 0.34, 0.0), (-0.24, q * 0.25, seat + 0.27)), ((0.50, q * 0.34, 0.0), (0.26, q * 0.25, back))):
            a, b = np.array(a), np.array(b)
            w = 0.021
            s_ = [(-w, -w), (w, -w), (w, w), (-w, w)]
            k.add([a + (i, j, 0) for i, j in s_] + [b + (i, j, 0) for i, j in s_], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], white)
        k.box(-0.27, 0.29, q * 0.25 - 0.030, q * 0.25 + 0.030, seat + 0.262, seat + 0.286, white, 0.006)              # arms
        k.box(-0.27, 0.30, q * 0.262 - 0.012, q * 0.262 + 0.012, seat - 0.075, seat - 0.022, white, 0.003)
        for f, z in ((0.33, 0.48), (0.66, 0.95)):
            xa, xb = -0.52 + 0.28 * z / 1.69, 0.50 - 0.24 * z / 2.1
            yq = q * (0.34 - 0.09 * z / 1.69)
            k.box(xa, xb, yq - 0.010, yq + 0.010, z - 0.022, z + 0.022, white, 0.003)
    for i in range(4):
        z = 0.27 + 0.29 * i
        x, y = -0.52 + 0.28 * z / 1.69, 0.34 - 0.09 * z / 1.69
        k.box(x - 0.055, x + 0.030, -y - 0.012, y + 0.012, z, z + 0.022, white, 0.004)
    for i in range(6):
        x = -0.27 + 0.088 * i
        k.box(x, x + 0.078, -0.275, 0.275, seat - 0.020, seat, white, 0.005)
    for i in range(3):
        z = seat + 0.24 + 0.135 * i
        x = 0.50 - 0.24 * z / 2.1
        k.box(x - 0.034, x - 0.018, -0.25, 0.25, z, z + 0.090, white, 0.005)
    return k.object("Tennis • Umpire's chair", 34)


def bench(long=1.70):
    """A garden bench of painted slats, sitting towards -y."""
    k = Kit()
    white, iron = life.enamel("Garden white", "ece7d9", 0.30), life.iron("Net iron", "26282a", 0.15)
    for x in (-long / 2 + 0.12, 0.0, long / 2 - 0.12):
        k.slab([(-0.235, 0.0), (-0.185, 0.0), (-0.180, 0.385), (0.165, 0.365), (0.225, 0.0), (0.275, 0.0), (0.228, 0.400), (0.330, 0.860), (0.288, 0.866), (0.190, 0.418), (-0.225, 0.436)], x - 0.021, x + 0.021, white, 0)
    for i in range(6):
        y = -0.262 + 0.078 * i
        z = 0.438 - 0.0040 * i + (0.0 if i else -0.002)
        k.box(-long / 2, long / 2, y, y + 0.066, z, z + 0.022, white, 0.006)
        for x in (-long / 2 + 0.12, 0.0, long / 2 - 0.12):
            k.turned([(0.0062, 0), (0.0050, 0.0012), (0, 0.0016)], iron, (x, y + 0.033, z + 0.0215), n=12)
    for i in range(4):
        f = 0.12 + 0.235 * i
        m = Matrix.Translation((0, 0.193 + 0.100 * f - 0.013, 0.430 + 0.446 * f)) @ Matrix.Rotation(radians(-12.6), 4, "X")
        k.box(-long / 2, long / 2, -0.010, 0.010, -0.035, 0.035, white, 0.006, m)
    return k.object("Tennis • Bench", 34)


def towel():
    """A white towel folded in three and dropped, so that its layers have slid."""
    k = Kit()
    look = life.dull("Towel", "eee9dc", 0.95, 0.12, 0.0, 0.9, 0.5, 500)
    r = random.Random(2)
    for i in range(4):
        u, v = np.meshgrid(np.linspace(-1, 1, 44), np.linspace(-1, 1, 30), indexing="ij")
        dx, dy, a = r.uniform(-0.008, 0.008), r.uniform(-0.006, 0.006), r.uniform(-0.05, 0.05)
        x, y = 0.170 * u + dx, 0.115 * v + dy
        edge = np.maximum(np.abs(u), np.abs(v)) ** 8
        z = 0.0135 * (i + 1) - 0.0050 * edge + 0.0022 * np.sin(5 * u + 2 * i) * np.cos(3.1 * v + i) + 0.0010 * np.sin(13 * u + 3 * v + i)
        top = np.stack([x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z], -1)
        low = top - np.array((0, 0, 0.0115))
        k.grid(top, look)
        k.grid(low, look, flip=True)
        for e, axis, flip in ((0, 0, True), (-1, 0, False), (0, 1, False), (-1, 1, True)):
            k.grid(np.stack([np.take(low, e, axis), np.take(low, e, axis) * 0.5 + np.take(top, e, axis) * 0.5 + 0.0, np.take(top, e, axis)]), look, flip=flip)
    for q in (-0.088, -0.080, 0.080, 0.088):
        k.box(-0.155, 0.155, q - 0.0016, q + 0.0016, 0.0525, 0.0555, pick("Towel stripe", lambda f: M.paint(f, "2f4c7d", 0.9)), 0.0004)
    return k.object("Tennis • Towel", 60)


def set_out(group, middle, level, side):
    """Lay out the court for the next pair. middle: the foot of the net's middle; side: the y of the line on which the benches stand."""
    room = arredi.Room(group, level)
    x, y = middle
    room(net, x, y)
    room(umpire, x + 0.02, y + WINGS + 0.95, 90)
    for q in (-1, 1):
        room(bench, x + q * 3.2, side, 180)
    bx = x - 3.2                                # the bench where the players have left their things
    seat = 0.4585
    # One racket lies across the slats with a ball on its strings, one stands in its press against the back.
    for make, move in ((lambda: racket(False, "1f4a3a"), Matrix.Translation((bx + 0.30, side + 0.020, seat + 0.0100)) @ Matrix.Rotation(radians(76), 4, "Z") @ Matrix.Rotation(radians(0.6), 4, "X")),
                       (lambda: racket(True, "7a2b25"), Matrix.Translation((bx - 0.42, side - 0.128, seat + 0.0040)) @ Matrix.Rotation(radians(180), 4, "Z") @ Matrix.Rotation(radians(76), 4, "X"))):
        o = make()
        group.objects.link(o)
        o.matrix_world = Matrix.Translation((0, 0, level)) @ move
    room(towel, bx + 0.60, side - 0.05, 186, seat - 0.002)
    c, s = cos(radians(166)), sin(radians(166))
    room(ball, bx + 0.30 + 0.52 * c, side + 0.020 + 0.52 * s, 0, seat + 0.0118, 0)
    for n, (px, py, z) in enumerate(((bx + 0.02, side + 0.010, seat - 0.004), (bx - 0.05, side - 0.012, seat - 0.004), (bx + 0.95, side + 1.35, 0.0), (x - 0.75, y + 2.1, 0.0))):
        room(ball, px, py, 0, z, n + 1)
    return [o for o in group.objects if o.name.startswith("Tennis")]
