"""What stands on the hotel's reception desk in 1938, made to be looked at from arm's length.

A guest register, a counter bell, an inkstand with a dip pen, a rocker blotter, and the room keys on their hooks. No photograph of
the desk is known, so all of it is inferred from the ordinary goods of the time. Hotels had to keep a register of their guests; its
printed columns here are the usual ones. The entries are pen strokes and spell nothing, because no guest of the Albergo Roma is known to us.

Every piece stands on z = 0. A guest who reads the register stands on its -y side. Keys hang on the plane y = 0 and look towards -y.
"""

import random
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
import numpy as np

import materials as M
from arredi import hide, walnut
from life import Kit, canvas, dull, enamel, metal, pick

FONT = Path(__file__).parent / "fonts" / "book" / "Baskervville-Regular.ttf"
BRASS = lambda: metal("Desk brass", "b8924a", 0.16, 0.05)
WIDE, HIGH = 0.292, 0.384          # one page
PW, PH = 1536, 2020                # and its picture


def _picture(name, a):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0])
    im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], np.float32)]).ravel())
    im.pack()
    return im


def scrawl(d, x, y, long, size, rnd, ink):
    """A word in a sloping hand: loops, two or three tall strokes, and a line that thickens on the way down. It spells nothing."""
    n = max(2, int(long / (size * 0.62)))
    pts, tall = [], [rnd.random() for _ in range(n)]
    for k in range(n):
        up = 1.0 if k == 0 else (0.95 if tall[k] > 0.80 else 0.42)
        down = -0.42 if tall[k] < 0.12 and k else 0.0
        wide, turn = size * rnd.uniform(0.52, 0.72), rnd.uniform(0.75, 1.15)
        for t in np.linspace(0, 1, 14, endpoint=False):
            w = 2 * pi * t
            v = (up + down) / 2 - (up - down) / 2 * cos(w)
            u = (k + t) * wide + size * 0.16 * turn * sin(w) + size * 0.42 * v
            pts.append((x + u, y - size * v + size * 0.05 * sin(0.8 * k)))
    for a, b in zip(pts, pts[1:]):
        fall = max(0.0, (b[1] - a[1]) / (abs(b[0] - a[0]) + abs(b[1] - a[1]) + 1e-6))
        d.line([a, b], fill=ink, width=2 + round(2.2 * fall))


def _pages():
    """The two open pages: a printed form, ruled, and filled in by several hands down to the middle of the right-hand one."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    rnd = random.Random(1938)
    paper, print_, rule, red = (232, 223, 200), (52, 48, 44), (146, 160, 172), (176, 92, 84)
    im = Image.new("RGB", (2 * PW, PH), paper)
    d = ImageDraw.Draw(im)
    head, small = ImageFont.truetype(str(FONT), 58), ImageFont.truetype(str(FONT), 33)
    m, top, row = 84, 292, 58
    cols = ([(0.0, "N."), (0.075, "Cognome e nome"), (0.52, "Paternità"), (0.78, "Professione")],
            [(0.0, "Provenienza"), (0.36, "Documento"), (0.62, "Arrivo"), (0.78, "Partenza"), (0.93, "Cam.")])
    for k, title in enumerate(("ALBERGO ROMA", "REGISTRO DEI VIAGGIATORI")):
        x0, x1 = k * PW + m, (k + 1) * PW - m
        w = d.textlength(title, font=head)
        d.text(((x0 + x1 - w) / 2, 96), title, fill=print_, font=head)
        for y in (top - 104, top - 98, top - 8):
            d.line([(x0, y), (x1, y)], fill=print_, width=2)
        for f, word in cols[k]:
            x = x0 + f * (x1 - x0)
            d.text((x + 14, top - 78), word, fill=print_, font=small)
            if f:
                d.line([(x, top - 98), (x, PH - 90)], fill=red, width=3)
        lines = (PH - 100 - top) // row
        for i in range(lines + 1):
            d.line([(x0, top + i * row), (x1, top + i * row)], fill=rule, width=2)
    inks = [(38, 44, 70), (30, 36, 58), (46, 40, 44), (52, 58, 88)]
    lines = (PH - 100 - top) // row
    hand, left = 0, 0
    for i in range(int(lines * 0.62)):
        if left == 0:
            hand, left, size = rnd.randrange(4), rnd.randint(1, 4), rnd.uniform(25, 34)
        left -= 1
        y = top + (i + 1) * row - 9
        for k in (0, 1):
            x0, x1 = k * PW + m, (k + 1) * PW - m
            for j, (f, _) in enumerate(cols[k]):
                end = cols[k][j + 1][0] if j + 1 < len(cols[k]) else 1.0
                room = (end - f) * (x1 - x0) - 36
                if rnd.random() < 0.06 and j > 1:
                    continue
                long = min(room * 0.84, size * (1.0 if room < 120 else 2.2 if room < 260 else rnd.uniform(8.5, 11.5) if k == 0 and j == 1 else rnd.uniform(4.4, 7.0)))
                x = x0 + f * (x1 - x0) + 18
                scrawl(d, x, y, long * (0.55 if k == 0 and j == 1 else 1), size, rnd, inks[hand])
                if k == 0 and j == 1:          # a surname, then a name
                    scrawl(d, x + long * 0.55 + size * 1.5, y, long * 0.42, size, rnd, inks[hand])
    return im.filter(ImageFilter.GaussianBlur(0.7))


def _numbers():
    """1 to 20, dark on white, four rows of five."""
    from PIL import Image, ImageDraw, ImageFont

    im = Image.new("RGB", (5 * 192, 4 * 192), (255, 255, 255))
    d, f = ImageDraw.Draw(im), ImageFont.truetype(str(FONT), 128)
    for n in range(20):
        b = d.textbbox((0, 0), str(n + 1), font=f)
        d.text(((n % 5) * 192 + 96 - (b[0] + b[2]) / 2, (n // 5) * 192 + 96 - (b[1] + b[3]) / 2), str(n + 1), fill=(24, 22, 20), font=f)
    return im


def _shown(name, image, ground=None):
    """A finish that carries a picture. With a ground it is metal, and the picture's dark parts are worked into it."""
    def make(full):
        t = M.Tree(full)
        uv, im = t.add("ShaderNodeUVMap", uv_map="print"), t.add("ShaderNodeTexImage", interpolation="Cubic")
        im.image = bpy.data.images.get(name) or _picture(name, np.asarray(image(), np.float32)[::-1] / 255)
        t.links.new(uv.outputs[0], im.inputs[0])
        s = t.shader(None, 0.72 if ground is None else 0.24)
        if ground is None:
            t.links.new(im.outputs[0], s.inputs["Base Color"])
        else:
            t.links.new(t.mix(M.shade(M.srgb(ground), 0.10), M.srgb(ground), im.outputs[0]), s.inputs["Base Color"])
            s.inputs["Metallic"].default_value = 1.0
        return t.mat
    return pick(name + (" in brass" if ground else ""), make)


def _sheet(name, points, uv, look):
    """A sheet of points (rows, columns, 3) that carries a picture."""
    r, c = points.shape[:2]
    m = bpy.data.meshes.new(name)
    f = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]
    m.from_pydata(points.reshape(-1, 3).tolist(), [], f)
    flat = uv.reshape(-1, 2)
    m.uv_layers.new(name="print").data.foreach_set("uv", flat[[i for q in f for i in q]].ravel())
    m.materials.append(look)
    m.polygons.foreach_set("use_smooth", [True] * len(f))
    return bpy.data.objects.new("Furniture and fittings • " + name, m)


def _block():
    """The edge of a stack of leaves: fine lines that run with the leaves."""
    def make(full):
        t = M.Tree(full)
        at, squash = t.place(), t.add("ShaderNodeMapping")
        squash.inputs["Scale"].default_value = (3, 3, 900)
        t.link(at, squash.inputs[0])
        n = t.noise(squash, 1.6, 3, 0.6)
        s = t.shader(None, 0.85)
        t.links.new(t.mix(M.srgb("a89a7c"), M.srgb("e6dcc4"), n.outputs[0]), s.inputs["Base Color"])
        t.link(t.bump(n.outputs[0], 0.35, 0.0004), s.inputs["Normal"])
        return t.mat
    return pick("Register leaves", make)


def register():
    """The guests' register, open at the current pages. Half bound: hide on the back and the corners, cloth between."""
    k, skin, cloth, edge = Kit(), hide("Register hide", "4a1c1a"), canvas("Register cloth", "2c3430"), _block()
    out, y1 = WIDE + 0.004, HIGH / 2 + 0.004
    for s in (-1, 1):
        k.box(*sorted((s * 0.016, s * out)), -y1, y1, 0.0004, 0.0036, cloth, 0.0012)
        k.box(*sorted((s * 0.013, s * 0.074)), -y1 - 0.0005, y1 + 0.0005, 0.0, 0.0040, skin, 0.0014)
        for v in (-1, 1):          # the corners
            p = [(s * (out + 0.0005), v * (y1 + 0.0005)), (s * (out + 0.0005), v * (y1 - 0.058)), (s * (out - 0.058), v * (y1 + 0.0005))]
            k.slab(p if s * v < 0 else p[::-1], 0.0001, 0.0040, skin, axis=2)
    k.box(-0.0145, 0.0145, -y1 + 0.001, y1 - 0.001, 0.0, 0.0026, skin, 0.001)
    out, sheets = [], _shown("Register pages", _pages)
    u, v = np.linspace(0, WIDE, 44), np.linspace(-HIGH / 2, HIGH / 2, 24)
    for s, thick in ((-1, 0.0165), (1, 0.0105)):
        z = 0.0041 + thick * (1 - 0.86 * np.exp(-u / 0.013)) + 0.0042 * np.exp(-((u - 0.046) / 0.036) ** 2) - 0.0012 * (u / WIDE) ** 3
        p = np.zeros((len(v), len(u), 3))
        p[..., 0], p[..., 1], p[..., 2] = s * u, v[:, None], z
        if s > 0:          # the leaf that is turned most often has lifted at the corner
            p[..., 2] += 0.0065 * np.clip((u / WIDE - 0.62) / 0.38, 0, 1) ** 2 * np.clip((-v[:, None] / HIGH * 2 - 0.35) / 0.65, 0, 1) ** 2
        a = np.zeros((len(v), len(u), 2))
        a[..., 0], a[..., 1] = 0.5 + s * u / WIDE / 2, (v[:, None] / HIGH + 0.5)
        if s < 0:
            p, a = p[:, ::-1], a[:, ::-1]
        out.append(_sheet("Register page", p, a, sheets))
        # The stack below it. Its long edge leans outwards, because the leaves lie fanned.
        base = lambda q, w: np.array([(x + s * w * max(0.0, abs(x) / WIDE), y, 0.0042) for x, y, _ in q])
        top = lambda q: q - (0, 0, 0.0002)
        for q, w in ((p[0], 0.003), (p[-1], 0.003), (p[:, 0 if s < 0 else -1], 0.003)):
            k.grid(np.array([top(q), base(q, w)]), edge)
    # A silk marker, out of the gutter and over the foot of the page
    k.tube([(0.010, 0.05, 0.0155), (0.016, -0.10, 0.0165), (0.020, -0.185, 0.0170), (0.021, -0.1945, 0.0130), (0.022, -0.200, 0.0060), (0.024, -0.215, 0.0012), (0.030, -0.262, 0.0012)],
           0.0034, dull("Register marker", "8c2f2a", 0.5, 0.0), 8, flat=0.12)
    return [k.object("Furniture and fittings • Guest register"), *out]


def bell():
    """The counter bell: a brass dome on a black foot. A press on the button strikes it."""
    k, brass, black = Kit(), BRASS(), enamel("Bell foot", "191817", 0.08, 0, 0.2, 0.2)
    k.turned([(0, 0), (0.0435, 0), (0.0455, 0.0015), (0.0450, 0.0040), (0.0400, 0.0072), (0.0250, 0.0098), (0.0100, 0.0105), (0, 0.0105)], black, n=96)
    k.turned([(0.0060, 0.0100), (0.0050, 0.0160), (0.0050, 0.0400)], brass, n=24)
    a = np.linspace(0, pi / 2, 26)
    dome = [(0.0405 * cos(t) ** 0.86, 0.0150 + 0.0265 * sin(t) ** 0.94) for t in a[:-1]] + [(0.0050, 0.0416)]
    k.turned([(0.0372, 0.0156), (0.0395, 0.0142), (0.0418, 0.0141), (0.0424, 0.0149), (0.0416, 0.0160)] + dome, brass, n=128)
    k.turned([(r - 0.0014, z - 0.0012) for r, z in dome[:-1]][::-1] + [(0.0372, 0.0156)], brass, n=96)
    k.turned([(0.0085, 0.0412), (0.0090, 0.0424), (0.0070, 0.0436), (0.0042, 0.0440)], brass, n=48)
    k.turned([(0.0034, 0.0438), (0.0034, 0.0515), (0.0062, 0.0522), (0.0086, 0.0540), (0.0090, 0.0560), (0.0078, 0.0582), (0.0046, 0.0596), (0, 0.0600)], brass, n=48)
    return k.object("Furniture and fittings • Counter bell", 42)


def pen(k, at, turn, lift=0.0):
    """A dip pen: a stained holder, a tin ferrule and a steel nib. It lies along +x from its nib."""
    c, s = cos(radians(turn)), sin(radians(turn))
    axis = (c, s, lift)
    wood, tin = enamel("Pen holder", "6b2018", 0.18, 0, 0.3, 0.12), metal("Pen tin", "b9b7b0", 0.24, 0.02)
    k.turned([(0.0030, 0.036), (0.0036, 0.050), (0.0042, 0.075), (0.0036, 0.120), (0.0028, 0.165), (0.0022, 0.186), (0, 0.188)], wood, at, axis, 20)
    k.turned([(0.0024, 0.020), (0.0030, 0.021), (0.0032, 0.0365), (0.0030, 0.0368)], tin, at, axis, 20)
    k.turned([(0.0001, 0.0), (0.0010, 0.007), (0.0020, 0.014), (0.0023, 0.022)], metal("Pen nib", "8c8a86", 0.30, 0.03), at, axis, 12)


def inkstand():
    """A slab of black glass with two square wells under brass lids, and a groove in front for the pen."""
    k, brass = Kit(), BRASS()
    black, clear = enamel("Inkstand slab", "101112", 0.03, 0, 0.1, 0.05), pick("Ink glass", lambda f: M.glass(f, "f2f6f4"))
    k.box(-0.130, 0.130, -0.034, 0.072, 0.0, 0.017, black, 0.004)
    k.box(-0.130, 0.130, -0.072, -0.052, 0.0, 0.017, black, 0.004)
    k.box(-0.130, 0.130, -0.053, -0.033, 0.0, 0.0125, black, 0.002)
    for x, ink in ((-0.066, "11152a"), (0.066, "3a0f12")):
        k.box(x - 0.026, x + 0.026, -0.006, 0.046, 0.0172, 0.0560, clear, 0.005)
        k.turned([(0, 0.0230), (0.0175, 0.0230), (0.0185, 0.0400), (0, 0.0400)], enamel("Ink " + ink, ink, 0.05), (x, 0.020, 0), n=40)
        k.turned([(0.0240, 0.0562), (0.0246, 0.0580), (0.0236, 0.0610), (0.0170, 0.0665), (0.0080, 0.0695), (0, 0.0700)], brass, (x, 0.020, 0), n=64)
        k.turned([(0.0030, 0.0695), (0.0024, 0.0730), (0.0044, 0.0752), (0.0050, 0.0775), (0.0036, 0.0800), (0, 0.0808)], brass, (x, 0.020, 0), n=32)
        k.tube([(x - 0.010, 0.0445, 0.0590), (x + 0.010, 0.0445, 0.0590)], 0.0024, brass, 14)
    pen(k, (-0.098, -0.0435, 0.0166), 1.5)
    return k.object("Furniture and fittings • Inkstand", 40)


def blotter():
    """The rocker that dries a line of ink: blotting paper round a curved foot, clamped under a wooden top."""
    k, wood = Kit(), walnut()
    sag = lambda x: 0.0165 * (x / 0.075) ** 2
    x = np.linspace(-0.075, 0.075, 28)
    under = np.array([[(a, y, sag(a) + z) for a in x] for y, z in ((-0.030, 0.0), (0.030, 0.0))])
    k.grid(under, dull("Blotting paper", "c98f8c", 0.95, 0.0), flip=True)
    for y in (-0.030, 0.030):
        side = np.array([[(a, y, sag(a)) for a in x], [(a, y, 0.0205) for a in x]])
        k.grid(side, wood, flip=y > 0)
    k.box(-0.077, 0.077, -0.0325, 0.0325, 0.0200, 0.0265, wood, 0.002)
    k.turned([(0.0100, 0.0262), (0.0065, 0.0300), (0.0060, 0.0350), (0.0110, 0.0420), (0.0135, 0.0490), (0.0115, 0.0560), (0.0060, 0.0600), (0, 0.0608)], wood, n=40)
    return k.object("Furniture and fittings • Rocker blotter")


def _tile(n, points):
    """Where the number's square lies on the picture for points between -1 and 1."""
    p = np.asarray(points, float)
    return np.stack([((n - 1) % 5 + 0.5 + p[..., 0] * 0.5) / 5, 1 - ((n - 1) // 5 + 0.5 - p[..., 1] * 0.5) / 4], -1)


def _disc(name, n, at, r, look, long=1.0, turn=0.0, lean=0.0):
    """A numbered round or oval face that looks towards -y."""
    ring = np.linspace(0, 1, 5)[:, None]
    a = np.linspace(0, 2 * pi, 41)[None, :]
    p = np.stack([ring * np.cos(a), ring * np.sin(a)], -1)
    x, z = p[..., 0] * r, p[..., 1] * r * long
    c, s = cos(radians(turn)), sin(radians(turn))
    q = np.stack([at[0] + x * c, at[1] + x * s - z * lean, at[2] + z], -1)
    return _sheet(name, q, _tile(n, p * (1, long)), look)


def keys(places, taken=(3, 7, 8, 14)):
    """Room keys on their hooks: a warded key and a brass tag with its number. places are (number, x, z of the hook). Rooms that are taken have none."""
    k, out = Kit(), []
    brass, iron = BRASS(), metal("Key iron", "8f8a80", 0.30, 0.05)
    ivory, stamped = _shown("Key numbers", _numbers), _shown("Key numbers", _numbers, "b8924a")
    for n, x, z in places:
        rnd = random.Random(n * 7)
        k.turned([(0, -0.0005), (0.0095, -0.0005), (0.0100, 0.0006), (0.0092, 0.0014), (0, 0.0014)], enamel("Number plate", "e8e0cc", 0.08), (x + 0.036, 0, z), (0, -1, 0), 40)
        out.append(_disc("Number plate", n, (x + 0.036, -0.0016, z), 0.0084, ivory))
        k.turned([(0, 0), (0.0052, 0), (0.0050, 0.0012), (0.0020, 0.0018)], brass, (x, 0, z), (0, -1, 0), 24)
        k.tube([(x, -0.001, z), (x, -0.010, z - 0.0005), (x, -0.0165, z - 0.0040), (x, -0.0215, z - 0.0030), (x, -0.0235, z + 0.0045)], 0.0015, brass, 12)
        if n in taken:
            continue
        # The ring rides in the hollow of the hook; key and tag hang from the ring
        y, r = -0.0185, 0.0105
        low = z - 0.0056 - r
        k.tube([(x + r * cos(t), y, low + r * sin(t)) for t in np.linspace(0, 2 * pi, 32, endpoint=False)], 0.0008, iron, 8, closed=True)
        foot, w = low - r, radians(rnd.uniform(15, 65) * rnd.choice((-1, 1)))
        c, s = cos(w), sin(w)
        at = lambda u, h, v=0.0: (x + 0.0015 + u * c - v * s, y + 0.004 + u * s + v * c, foot + 0.0022 - h)
        k.tube([at(0.0088 * sin(t), 0.0115 - 0.0115 * cos(t)) for t in np.linspace(0, 2 * pi, 28, endpoint=False)], 0.0017, iron, 10, closed=True)
        k.turned([(0, 0), (0.0040, 0), (0.0044, 0.0014), (0.0034, 0.0030), (0.0026, 0.0040), (0.0026, 0.0500), (0.0020, 0.0510), (0, 0.0512)], iron, at(0, 0.0225), (0, 0, -1), 20)
        for a, b, wide in ((0.0590, 0.0628, 0.0095), (0.0628, 0.0660, 0.0060), (0.0660, 0.0705, 0.0095)):
            p = [at(u, h, v) for h in (a, b) for u, v in ((0.0015, -0.0011), (wide, -0.0011), (wide, 0.0011), (0.0015, 0.0011))]
            k.add(p, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], iron)
        turn, side = rnd.uniform(-22, 22), rnd.choice((-1, 1))
        tag = (x - 0.004 * side, y - 0.0065, foot - 0.0215)
        k.tube([(tag[0], y - 0.0040 + 0.0035 * sin(t), foot - 0.0015 + 0.0042 * cos(t)) for t in np.linspace(0, 2 * pi, 18, endpoint=False)], 0.0006, brass, 6, closed=True)
        c, s = cos(radians(turn)), sin(radians(turn))
        rim = [(0.0150 * cos(t), 0.0190 * sin(t)) for t in np.linspace(0, 2 * pi, 48, endpoint=False)]
        q = [(tag[0] + a * c + d * s, tag[1] + a * s - d * c, tag[2] + b) for d in (-0.0008, 0.0007) for a, b in rim]
        k.add(q, [tuple(range(48)), tuple(range(48, 96))[::-1]] + [(i + 48, (i + 1) % 48 + 48, (i + 1) % 48, i) for i in range(48)], brass)
        out.append(_disc("Key tag", n, (tag[0] + 0.0009 * s, tag[1] - 0.0009 * c, tag[2]), 0.0142, stamped, 0.0180 / 0.0142, turn))
    return [k.object("Furniture and fittings • Room keys", 40), *out]
