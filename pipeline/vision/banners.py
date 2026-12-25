"""Feast-day cloth: the great tricolours hung from walls and balconies, and the shield of the airfield at Lepida.

The pattern is the one in the photograph of 11 November 1933 at Lepida: three upright bars, green, white and red, and on the white the
arms of Savoy (a white cross on red, a blue border) under a royal crown. That photograph also shows how they were hung: from the
coping, straight down, a little slack between the ties.

The shield over the stair door is that of the 5th Mixed Wing "Egeo", formed on 15 June 1932 and dissolved on 1 October 1937 (G. De Ponti,
Le unita da combattimento della Regia Aeronautica a Leros). The photograph shows its drawing: a white cross of eight points on the dark
half, the letters F.E.R.T. along the edge of the pale half, and three birds with spread wings below them, the smallest at the top. The
red comes from the badge printed on the wing's own postcard of 1935, where the pale half is blue and the wings are gold.

Which flag flew where follows the decree of 24 September 1923 and the law of 24 December 1925: the state's own buildings and the armed
forces flew the arms under a royal crown, town halls and other local bodies the arms alone.
"""

from math import cos, pi, sin

import bpy
import numpy as np
from PIL import Image, ImageDraw

import materials as M

GREEN, WHITE, RED, BLUE, GOLD, INK = "2c5f43", "e6dfce", "9c2f2a", "35538c", "bf953f", "33261a"


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def crown(d, x, y, w, tall=0.74):
    """A royal crown, its band centred on x with the foot at y, w wide: jewelled band, red cap, five arches with pearls, orb and cross."""
    u = w / 2
    at = lambda a, b: (x + a * u, y - b * u * tall)
    cap = [at(-0.72, 0.30), *[at(0.94 * cos(t) * (1 if abs(cos(t)) < 0.8 else 0.98), 0.62 + 0.50 * sin(t)) for t in np.linspace(pi, 0, 40)], at(0.72, 0.30)]
    d.polygon(cap, fill=rgb("7d2420"))
    line = max(2, int(u * 0.085))
    for k in (-1.0, -0.56, 0.0, 0.56, 1.0):              # arches rise from the band, swell outwards and fold in under the orb
        pts = [at(k * (0.72 + 0.62 * sin(pi * t) ** 1.2 * 0.42) * (1 - t ** 3.2), 0.30 + 0.86 * sin(pi / 2 * t) ** 0.9) for t in np.linspace(0, 1, 26)]
        d.line(pts, fill=rgb(INK), width=int(line * 1.7), joint="curve")
        d.line(pts, fill=rgb(GOLD), width=line, joint="curve")
        for p in pts[4:-3:4]:
            r = line * 0.62
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=rgb("eadfc2"))
    d.polygon([at(-0.70, 0), at(0.70, 0), at(0.78, 0.32), at(-0.78, 0.32)], fill=rgb(GOLD), outline=rgb(INK))
    d.line([at(-0.715, 0.06), at(0.715, 0.06)], fill=rgb(INK), width=max(1, line // 4))
    d.line([at(-0.765, 0.27), at(0.765, 0.27)], fill=rgb(INK), width=max(1, line // 4))
    for i, k in enumerate(np.linspace(-0.60, 0.60, 7)):
        a, b = at(k - 0.055, 0.215), at(k + 0.055, 0.115)
        d.ellipse([*a, *b], fill=rgb(("7a2020", "2c5a44", "35538c")[i % 3]), outline=rgb(INK))
    r = 0.115
    a, b = at(-r, 1.33 + r), at(r, 1.33 - r)
    d.ellipse([*a, *b], fill=rgb(GOLD), outline=rgb(INK), width=max(1, line // 4))
    d.rectangle([*at(-0.028, 1.76), *at(0.028, 1.44)], fill=rgb(GOLD))
    d.rectangle([*at(-0.10, 1.66), *at(0.10, 1.605)], fill=rgb(GOLD))


def scutcheon(x, y, w, h, foot=0.10, n=14):
    """The outline of a square-shouldered shield with rounded lower corners and a small point."""
    r = w * 0.24
    left = [(x - w / 2, y), (x - w / 2, y + h - r)]
    turn = [(x - w / 2 + r - r * cos(t), y + h - r + r * sin(t)) for t in np.linspace(0, pi / 2, n)]
    tip = [(x - w * 0.10, y + h), (x, y + h * (1 + foot * 0.5)), (x + w * 0.10, y + h)]
    side = left + turn
    return side + tip + [(2 * x - a, b) for a, b in side[::-1]]


def savoy(wide, high, px=1500, crowned=True):
    """The tricolour with the arms of Savoy, bars upright: crowned for the state and the forces, without the crown for a town hall."""
    k = px / max(wide, high)
    W, H = int(wide * k), int(high * k)
    s = 2
    im = Image.new("RGB", (W * s, H * s))
    d = ImageDraw.Draw(im)
    w, h = W * s, H * s
    for i, c in enumerate((GREEN, WHITE, RED)):
        d.rectangle([w * i / 3, 0, w * (i + 1) / 3, h], fill=rgb(c))
    bar = w / 3
    cw = min(bar * 0.66, h * 0.40)
    top = h * (0.315 if crowned else 0.225)
    if crowned:
        crown(d, w / 2, top - h * 0.045, cw)
    sw, sh = min(bar * 0.90, h * 0.62), min(h * 0.54, bar * 1.00)
    d.polygon(scutcheon(w / 2, top, sw, sh), fill=rgb(BLUE))
    rim = sw * 0.085
    inner = scutcheon(w / 2, top + rim, sw - 2 * rim, sh - 2 * rim, 0.04)
    d.polygon(inner, fill=rgb(RED))
    arm = sw * 0.135
    cy = top + sh * 0.47
    cross = Image.new("L", im.size, 0)
    c = ImageDraw.Draw(cross)
    c.rectangle([w / 2 - arm / 2, top + rim, w / 2 + arm / 2, top + sh * 2], fill=255)
    c.rectangle([w / 2 - sw, cy - arm / 2, w / 2 + sw, cy + arm / 2], fill=255)
    hold = Image.new("L", im.size, 0)
    ImageDraw.Draw(hold).polygon(inner, fill=255)
    im.paste(Image.new("RGB", im.size, rgb(WHITE)), mask=Image.fromarray(np.minimum(np.array(cross), np.array(hold))))
    return im.resize((W, H), Image.LANCZOS)


def relief(wide, high, px=900):
    """A plain white cloth with a square red cross in the middle, as over the naval infirmary in 1936: the cross takes four tenths of the hoist."""
    k = px / max(wide, high)
    w, h = int(wide * k), int(high * k)
    im = Image.new("RGB", (w, h), rgb(WHITE))
    d = ImageDraw.Draw(im)
    a, b = h * 0.20, h * 0.20 / 3
    d.rectangle([w / 2 - a, h / 2 - b, w / 2 + a, h / 2 + b], fill=rgb(RED))
    d.rectangle([w / 2 - b, h / 2 - a, w / 2 + b, h / 2 + a], fill=rgb(RED))
    return im


def airfield(wide, high, px=1300):
    """The drape with the shield of the 5th Mixed Wing."""
    k = px / max(wide, high)
    W, H, s = int(wide * k), int(high * k), 2
    w, h = W * s, H * s
    cloth, dark, pale = rgb("34466b"), rgb(RED), rgb(WHITE)
    im = Image.new("RGB", (w, h), cloth)
    x0, x1, y0, y1 = w * 0.055, w * 0.93, h * 0.10, h * 0.84
    r = (x1 - x0) * 0.5
    shape = [(x0, y0), (x1, y0), (x1, y1 - r * 1.25)] + [(x0 + r + r * cos(t), y1 - r * 1.25 + r * 1.25 * sin(t)) for t in np.linspace(0, pi, 60)] + [(x0, y1 - r * 1.25)]
    hold = Image.new("L", (w, h), 0)
    ImageDraw.Draw(hold).polygon(shape, fill=255)
    face = Image.new("RGB", (w, h), dark)
    d = ImageDraw.Draw(face)
    a, b = (x0 + 0.04 * w, y0), (x1 - 0.02 * w, y0 + (y1 - y0) * 0.60)
    d.polygon([a, b, (x1 + w, h * 2), (-w, h * 2), (-w, y0)], fill=pale)
    ux, uy = b[0] - a[0], b[1] - a[1]
    n = (ux * ux + uy * uy) ** 0.5
    ux, uy = ux / n, uy / n
    tall = w * 0.110                                       # the letters, in thin strokes, their heads towards the edge
    for t, strokes in ((0.20, (((0, 0), (0, 1)), ((0, 1), (0.55, 1)), ((0, 0.52), (0.42, 0.52)))), (0.40, (((0, 0), (0, 1)), ((0, 1), (0.55, 1)), ((0, 0.52), (0.44, 0.52)), ((0, 0), (0.55, 0)))),
                       (0.60, (((0, 0), (0, 1)), ((0, 1), (0.40, 1)), ((0.40, 1), (0.55, 0.86)), ((0.55, 0.86), (0.55, 0.66)), ((0.55, 0.66), (0.40, 0.52)), ((0.40, 0.52), (0, 0.52)), ((0.26, 0.52), (0.58, 0)))), (0.80, (((0, 1), (0.66, 1)), ((0.33, 1), (0.33, 0))))):
        for p, q in strokes:
            d.line([(a[0] + ux * (n * t + e * tall) - uy * (w * 0.040 + (1 - g) * tall), a[1] + uy * (n * t + e * tall) + ux * (w * 0.040 + (1 - g) * tall)) for e, g in (p, q)], fill=rgb(INK), width=int(w * 0.013))
    cx, cy, q = x0 + (x1 - x0) * 0.72, y0 + (y1 - y0) * 0.215, w * 0.175
    for t in range(4):                                     # the eight-pointed cross
        c, e = cos(t * pi / 2), sin(t * pi / 2)
        d.polygon([(cx + q * (u * c - v * e), cy + q * (u * e + v * c)) for u, v in ((0.05, 0.05), (1.0, 0.46), (0.74, 0.0), (1.0, -0.46), (0.05, -0.05))], fill=pale)
    wing = [(0, -0.05), (0.16, -0.13), (0.42, -0.20), (0.72, -0.21), (1.0, -0.15), (0.90, -0.09), (0.93, -0.05), (0.78, -0.02), (0.80, 0.03), (0.64, 0.045), (0.64, 0.095), (0.47, 0.095), (0.44, 0.145), (0.28, 0.125), (0.17, 0.17), (0.12, 0.26), (0.22, 0.42), (0.10, 0.40), (0.05, 0.46), (0, 0.41)]
    for px_, py_, z in ((0.205, 0.44, 0.115), (0.32, 0.605, 0.205), (0.41, 0.79, 0.225)):     # birds with spread wings, tails fanned
        x, y, z = x0 + (x1 - x0) * px_, y0 + (y1 - y0) * py_, z * w * 1.15
        d.polygon([(x + e * z, y + g * z) for e, g in wing] + [(x - e * z, y + g * z) for e, g in wing[::-1]], fill=rgb("2a3550"))
        d.polygon([(x - z * 0.05, y - z * 0.05), (x - z * 0.02, y - z * 0.17), (x + z * 0.05, y - z * 0.19), (x + z * 0.12, y - z * 0.13), (x + z * 0.05, y - z * 0.03)], fill=rgb("2a3550"))
    im.paste(face, mask=hold)
    return im.resize((W, H), Image.LANCZOS)


def bunting(name, picture):
    """Wool bunting: the picture dyed into a coarse weave that lets some of the sun through."""
    a = np.asarray(picture.transpose(Image.FLIP_TOP_BOTTOM), np.float32) / 255
    h, w = a.shape[:2]
    img = bpy.data.images.new(name, w, h)
    img.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], 2).ravel())
    img.pack()
    t = M.Tree(name)
    uv = t.add("ShaderNodeTexCoord")
    p = t.add("ShaderNodeTexImage")
    p.image = img
    t.links.new(uv.outputs["UV"], p.inputs[0])
    at = t.place()
    worn, slub = t.noise(at, 1.4, 5, 0.6), t.noise(at, 60, 4, 0.6)
    c = t.mix(p.outputs["Color"], t.mix((0.80, 0.80, 0.80, 1), (1.08, 1.06, 1.02, 1), t.ramp(worn.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    c = t.mix(c, t.mix((0.90, 0.90, 0.90, 1), (1.05, 1.05, 1.05, 1), t.ramp(slub.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    b = t.shader(None, 0.88)
    t.links.new(c, b.inputs["Base Color"])
    thread = t.add("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z")
    thread.inputs["Scale"].default_value = 260
    t.link(at, thread.inputs[0])
    n = t.bump(thread.outputs[0], 0.25, 0.0006, t.bump(slub.outputs[0], 0.3, 0.002))
    t.link(n, b.inputs["Normal"])
    thin = t.add("ShaderNodeBsdfTranslucent")
    t.links.new(c, thin.inputs[0])
    t.link(n, thin.inputs["Normal"])
    both = t.add("ShaderNodeMixShader")
    both.inputs[0].default_value = 0.30
    out = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL")
    t.links.new(b.outputs[0], both.inputs[1])
    t.links.new(thin.outputs[0], both.inputs[2])
    t.links.new(both.outputs[0], out.inputs[0])
    return t.mat


def hang(kind, wide, high, seed=1, slope=None, slack=1.0, ties=None, name=None, lead=None):
    """A banner hung from its upper edge, which runs from the origin along +x; the cloth falls down -z and stands off the wall towards -y.

    slope: (x, fall) lets the upper edge drop in a straight line beyond x, as where it follows a stair's coping.
    lead: (x, fall, swing) ties the near corner that much lower, up to x along the edge, so the cloth swings over to the right."""
    r = np.random.default_rng(seed)
    nu, nv = max(60, int(wide / 0.025)), max(40, int(high / 0.03))
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    n = ties or max(3, round(wide / 0.55))
    a = r.uniform(0, 6.28, 6)
    top = -0.020 * slack * np.abs(np.sin(pi * u * n)) ** 0.8           # the edge sags between the ties
    if slope:
        top = top - slope[1] * np.clip((u * wide - slope[0]) / (wide - slope[0]), 0, 1)
    if lead:
        top = top - lead[1] * np.clip(1 - u * wide / lead[0], 0, 1) ** 1.15
    k = slack * (0.25 + 0.75 * v ** 0.7)
    fold = 0.030 * np.sin(u * wide * 5.1 + a[0] + 0.7 * v) + 0.018 * np.sin(u * wide * 9.7 + a[1] - 1.3 * v) + 0.045 * np.sin(u * wide * 1.7 + a[2] + 0.5 * v)
    belly = 0.10 * slack * np.sin(pi * np.clip(v, 0, 1) ** 1.3 * 0.82) * (0.6 + 0.4 * np.sin(u * 3.0 + a[3]))
    wave = 0.012 * np.sin(v * high * 4.2 + u * 5 + a[4]) * v
    y = -(0.035 + np.abs(0.10 * k) + fold * k + belly + wave * slack)
    y = np.minimum(y, -0.012)
    x = u * wide + 0.018 * np.sin(v * 3 + a[5]) * v - 0.012 * v * (u - 0.5) * wide * 0.4
    z = top - v * high * (1 - 0.012 * slack * np.sin(u * wide * 1.7 + a[2]) ** 2)
    if lead:
        x = x + lead[2] * v * (0.25 + 0.75 * np.sin(pi * np.clip(u * 0.8 + 0.2, 0, 1)))
        z = z + v * lead[1] * 0.45 * np.clip(1 - u * wide / lead[0], 0, 1)
        y = y - 0.05 * v * np.abs(np.sin(u * wide * 3.3 + 2.2 * v)) * np.clip(1.6 - u * wide / lead[0], 0, 1)
    if slope:                                                          # cloth cut square, so its foot rides up less than its head falls
        z = z + 0.35 * v * slope[1] * np.clip((u * wide - slope[0]) / (wide - slope[0]), 0, 1)
    return cloth(name or f"Banner {kind}", np.stack([x, y, z], -1), u, v, f"Bunting {kind} {wide:.1f}x{high:.1f}", savoy(wide, high) if kind == "savoy" else airfield(wide, high))


def cloth(name, p, u, v, label, picture):
    """A piece of bunting through the points p, given in rows, with the picture spread over it by u (from the left) and v (from the top)."""
    nv, nu = p.shape[:2]
    m = bpy.data.meshes.new(name)
    i = np.arange(nu * nv).reshape(nv, nu)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    m.from_pydata(p.reshape(-1, 3).tolist(), [], f.tolist())
    uv = m.uv_layers.new(name="UVMap")
    loops = np.empty(len(m.loops), np.int32)
    m.loops.foreach_get("vertex_index", loops)
    uv.data.foreach_set("uv", np.stack([u, 1 - v], -1).reshape(-1, 2)[loops].astype(np.float32).ravel())
    m.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    m.materials.append(bpy.data.materials.get(label) or bunting(label, picture))
    o = bpy.data.objects.new(name, m)
    s = o.modifiers.new("Hem", "SOLIDIFY")
    s.thickness, s.offset = 0.0016, 0
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- signal flags

Y, K = "c9a23a", "26262a"


def signals(px=96):
    """Twenty-five flags of the International Code, five by five, with which a ship is dressed overall. The navy had a code of its own;
    these stand in for it (inferred)."""
    im = Image.new("RGB", (5 * px, 5 * px))
    d = ImageDraw.Draw(im)
    w, b, r, y, k = (rgb(c) for c in (WHITE, BLUE, RED, Y, K))

    def bars(c, x, z, upright):
        for i, q in enumerate(c):
            a, e = i / len(c), (i + 1) / len(c)
            d.rectangle([x + a * px, z, x + e * px, z + px] if upright else [x, z + a * px, x + px, z + e * px], fill=q)

    def nest(c, x, z):
        for i, q in enumerate(c):
            m = px * i / (2 * len(c)) * 1.15
            d.rectangle([x + m, z + m, x + px - m, z + px - m], fill=q)

    def cross(one, two, x, z, slant):
        d.rectangle([x, z, x + px, z + px], fill=one)
        t = px * 0.13
        if slant:
            for f in (1, -1):
                p = [(x, z if f > 0 else z + px), (x + px, z + px if f > 0 else z)]
                d.line(p, fill=two, width=int(2 * t))
        else:
            d.rectangle([x + px / 2 - t, z, x + px / 2 + t, z + px], fill=two)
            d.rectangle([x, z + px / 2 - t, x + px, z + px / 2 + t], fill=two)
    draw = [lambda x, z: bars([w, b], x, z, True), lambda x, z: bars([r], x, z, True), lambda x, z: bars([b, w, r, w, b], x, z, False), lambda x, z: bars([y, b, b, y], x, z, False),
            lambda x, z: bars([b, r], x, z, False), lambda x, z: (bars([w], x, z, True), d.polygon([(x + px / 2, z), (x + px, z + px / 2), (x + px / 2, z + px), (x, z + px / 2)], fill=r)),
            lambda x, z: bars([y, b, y, b, y, b], x, z, True), lambda x, z: bars([w, r], x, z, True), lambda x, z: (bars([y], x, z, True), d.ellipse([x + px * 0.27, z + px * 0.27, x + px * 0.73, z + px * 0.73], fill=k)),
            lambda x, z: bars([b, w, b], x, z, False), lambda x, z: bars([y, b], x, z, True), lambda x, z: (bars([y, k], x, z, True), d.rectangle([x, z + px / 2, x + px / 2, z + px], fill=k), d.rectangle([x + px / 2, z + px / 2, x + px, z + px], fill=y)),
            lambda x, z: cross(b, w, x, z, True), lambda x, z: [d.rectangle([x + i * px / 4, z + j * px / 4, x + (i + 1) * px / 4, z + (j + 1) * px / 4], fill=b if (i + j) % 2 == 0 else w) for i in range(4) for j in range(4)],
            lambda x, z: (bars([r], x, z, True), d.polygon([(x, z), (x, z + px), (x + px, z + px)], fill=y)), lambda x, z: nest([b, w], x, z), lambda x, z: bars([y], x, z, True), lambda x, z: cross(r, y, x, z, False),
            lambda x, z: nest([w, b], x, z), lambda x, z: bars([r, w, b], x, z, True), lambda x, z: (bars([r, w], x, z, True), d.rectangle([x, z + px / 2, x + px / 2, z + px], fill=w), d.rectangle([x + px / 2, z + px / 2, x + px, z + px], fill=r)),
            lambda x, z: cross(w, r, x, z, True), lambda x, z: nest([b, w, r], x, z), lambda x, z: cross(w, b, x, z, False),
            lambda x, z: (bars([b], x, z, True), d.polygon([(x, z), (x + px / 2, z + px / 2), (x, z + px)], fill=k), d.polygon([(x, z), (x + px, z), (x + px / 2, z + px / 2)], fill=y), d.polygon([(x, z + px), (x + px, z + px), (x + px / 2, z + px / 2)], fill=r))]
    sheet = Image.new("RGB", im.size)
    for i, f in enumerate(draw):                                   # each alone, so that no cross runs over its neighbour
        x, z = i % 5 * px, i // 5 * px
        f(x, z)
        sheet.paste(im.crop((x, z, x + px, z + px)), (x, z))
    return sheet


def overall(points, size=(0.62, 0.52), gap=0.10, wind=(1.0, 0.0), seed=1, name="Signal flags"):
    """Signal flags in a line from point to point, as on a ship dressed for a feast. Each hangs by its hoist along the line and streams with the wind."""
    r = np.random.default_rng(seed)
    pts = [np.array(p, float) for p in points]
    v, f, uvs = [], [], []
    wide, high = size
    nu, nv = 11, 7
    wind = np.array([*wind, 0.0]) / np.hypot(*wind)
    order = list(r.permutation(25))
    count = 0
    for a, b in zip(pts, pts[1:]):
        run = np.linalg.norm(b - a)
        way = (b - a) / run
        n = int(run / (high + gap))
        for i in range(n):
            s0 = (run - n * (high + gap)) / 2 + i * (high + gap) + gap / 2
            cell = order[count % 25]
            count += 1
            droop, lean, ph = r.uniform(0.25, 0.60), r.uniform(-0.25, 0.25), r.uniform(0, 6.28)
            go = np.array([wind[0] * cos(lean) - wind[1] * sin(lean), wind[0] * sin(lean) + wind[1] * cos(lean), 0.0])
            side = np.cross(go, (0, 0, 1.0))
            base = len(v)
            for j in range(nv):
                for k in range(nu):
                    u, t = k / (nu - 1), j / (nv - 1)
                    p = a + way * (s0 + high * t) + go * wide * u * (1 - 0.10 * droop) + side * (0.07 * np.sin(7.5 * u + ph + t) * u ** 0.7) + np.array([0, 0, -droop * wide * 0.55 * u ** 1.6])
                    v.append(p)
                    up = way[2] >= 0
                    uvs.append(((cell % 5 + 0.02 + 0.96 * u) / 5, 1 - (cell // 5 + 0.02 + 0.96 * (1 - t if up else t)) / 5))
            for j in range(nv - 1):
                for k in range(nu - 1):
                    q = base + j * nu + k
                    f.append((q, q + 1, q + nu + 1, q + nu))
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(p) for p in v], [], f)
    lay = m.uv_layers.new(name="UVMap")
    loops = np.empty(len(m.loops), np.int32)
    m.loops.foreach_get("vertex_index", loops)
    lay.data.foreach_set("uv", np.array(uvs, np.float32)[loops].ravel())
    m.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    m.materials.append(bpy.data.materials.get("Signal bunting") or bunting("Signal bunting", signals()))
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    return o


if __name__ == "__main__":
    import sys
    savoy(5.25, 3.0).save(sys.argv[1] + "/savoy.png")
    airfield(1.6, 2.6).save(sys.argv[1] + "/airfield.png")
    signals().save(sys.argv[1] + "/signals.png")
