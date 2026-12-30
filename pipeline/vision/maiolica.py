"""The maiolica over the doors of the two customs houses: twelve tiles of 20 cm with the arms of Savoy and the words REGIA DOGANA.

Drawn again by hand, line by line, in millimetres, over the photograph of Portolago's own panel in Martinoli and Perotti 1999, p. 253, squared up
by its tile joints. Agia Marina's panel (p. 254) came from the same stencil and settles what the first leaves unclear. That one still hangs, and
gives the colours: white ground, yellow edge, cobalt ribbon, iron red, ochre gold, black letters. Both panels also carry a pair of fasces behind
the shield; they are left out, as everywhere in this work, and the crown's ribbons run on where they stood.

    python maiolica.py stone/dogana.png          (needs pycairo, numpy and Pillow; the picture is kept, Blender only reads it)
"""
from math import cos, pi, radians, sin
import sys

WIDE, HIGH, TILE = 600.0, 800.0, 200.0
K = float(sys.argv[2]) if __name__ == "__main__" and len(sys.argv) > 2 else 5.0          # dots to a millimetre, when the picture is drawn
GROUND, INK, YELLOW, GOLD, BROWN, BLUE, RED = "ebe9df", "20222c", "d2a03a", "c39238", "5f3c1a", "24327e", "8a2d28"

FLIP = lambda pts: [(WIDE - p[0], *p[1:]) for p in pts]


def curve(pts, closed=False, n=14):
    """A smooth line through its points (Catmull-Rom). A point given as (x, y, w) carries the brush's breadth."""
    import numpy as np
    p = np.array(pts, float)
    p = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    if p.shape[1] == 3:
        p[:, 2] = np.maximum(p[:, 2], 0.2)
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    return np.vstack(out + ([] if closed else [p[-2:-1]]))


class Paint:
    def __init__(self, seed=5):
        import cairo
        import numpy as np
        self.np, self.cairo = np, cairo
        self.w, self.h = int(WIDE * K), int(HIGH * K)
        self.r = np.random.default_rng(seed)
        self.rgb = np.ones((self.h, self.w, 3), np.float32) * self.lin(GROUND)
        self.grain = self.clouds((45, 14, 4, 1.6), (0.35, 0.3, 0.2, 0.15))          # how thick the colour lay on the brush
        self.streak = self.clouds((26, 9), (0.6, 0.4), stretch=6)

    def lin(self, h):
        c = self.np.array([int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)], self.np.float32)
        return self.np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

    def clouds(self, sizes, parts, stretch=1):
        from PIL import Image
        np, out = self.np, 0
        for size, part in zip(sizes, parts):
            n = self.r.normal(0, 1, (int(HIGH / size) + 3, int(WIDE / size / stretch) + 3)).astype(np.float32)
            out = out + part * np.asarray(Image.fromarray(n).resize((self.w, self.h), Image.BICUBIC))
        return out / out.std()

    def soft(self, a, mm):
        """Blur by about so many millimetres."""
        from PIL import Image, ImageFilter
        return self.np.asarray(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(mm * K)), self.np.float32) / 255

    def mask(self, draw):
        s = self.cairo.ImageSurface(self.cairo.FORMAT_A8, self.w, self.h)
        c = self.cairo.Context(s)
        c.scale(K, K)
        draw(c)
        s.flush()
        return self.np.ndarray((self.h, s.get_stride()), "uint8", s.get_data())[:, :self.w].astype(self.np.float32) / 255

    def lay(self, m, colour, thick=1.0, pool=0.35, uneven=0.10, streaks=0.0):
        """One colour through a mask. It is uneven, as the brush left it, and gathers in a darker rim where it dried last."""
        np = self.np
        rows, cols = np.flatnonzero(m.max(1)), np.flatnonzero(m.max(0))
        if not len(rows):
            return
        y0, y1, x0, x1 = max(rows[0] - 20, 0), rows[-1] + 21, max(cols[0] - 20, 0), cols[-1] + 21
        at = (slice(y0, y1), slice(x0, x1))
        m, was = m[at], self.rgb[at]
        d = thick * (1 + uneven * self.grain[at] + streaks * self.streak[at])
        if pool:
            d = d + pool * np.clip(1 - self.soft(m, 1.1), 0, 1) * 1.6
        # Glaze colours are clear: a coat twice as thick lets half as much of the white ground through again.
        ground = self.lin(GROUND)
        tone = ground * np.clip(self.lin(colour) / ground, 0.012, 1) ** np.clip(d, 0, 2.2)[..., None]
        self.rgb[at] = was * (1 - m[..., None]) + tone * m[..., None]

    # The brush
    def shape(self, c, pts, closed=True):
        for k, (x, y) in enumerate(pts):
            (c.line_to if k else c.move_to)(x, y)
        if closed:
            c.close_path()

    def fills(self, shapes, smooth=True):
        def go(c):
            for pts in shapes:
                self.shape(c, curve(pts, True)[:, :2] if smooth else pts)
                c.fill()
        return self.mask(go)

    def strokes(self, lines, wide=None, shake=0.06):
        """Lines of a pointed brush. Its breadth follows the points, and the hand shakes a little."""
        def go(c):
            c.set_line_cap(self.cairo.LINE_CAP_ROUND)
            for pts in lines:
                q = curve([(*p[:2], p[2] if len(p) > 2 else wide) for p in pts], n=22)
                phase = self.r.uniform(0, 6.3, 2)
                for i, (a, b) in enumerate(zip(q, q[1:])):
                    c.set_line_width(max(0.35, (a[2] + b[2]) / 2 * (1 + shake * sin(i * 0.31 + phase[0]) + shake * sin(i * 0.083 + phase[1]))))
                    c.move_to(a[0], a[1])
                    c.line_to(b[0], b[1])
                    c.stroke()
        return self.mask(go)

    def outline(self, shapes, wide=1.3, colour=INK, thick=0.95):
        self.lay(self.strokes([list(map(tuple, curve(s, True, 6)[:, :2])) + [tuple(s[0][:2])] for s in shapes], wide, 0.14), colour, thick, 0, 0.12)


def ribbon(p, line, wide, colour=GOLD, rim=BROWN):
    """A flat gold ribbon: thin colour in the middle, a second lick along one side, two brown edges."""
    np = p.np
    q = curve([(*a[:2], a[2] if len(a) > 2 else wide) for a in line], n=10)
    t = np.gradient(q[:, :2], axis=0)
    n = np.stack([-t[:, 1], t[:, 0]], 1) / np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
    a, b = q[:, :2] + n * q[:, 2:] / 2, q[:, :2] - n * q[:, 2:] / 2
    m = p.mask(lambda c: (p.shape(c, np.vstack([a, b[::-1]])), c.fill()))
    p.lay(m, GROUND, 1, 0, 0)                                           # what lies behind is wiped away first
    p.lay(m, colour, 0.80, 0.30, 0.10, 0.08)
    side = [tuple(v) for v in (q[:, :2] + n * q[:, 2:] * 0.22)[::6]]
    if len(side) > 2:
        p.lay(p.strokes([[(*v, wide * 0.42) for v in side]]) * m, colour, 1.12, 0, 0.10)
    p.lay(p.strokes([[tuple(v) for v in e[::5]] + [tuple(e[-1])] for e in (a, b)], 0.85, 0.22), rim, 0.70, 0, 0.12)


def both(shapes):
    return shapes + [FLIP(s) for s in shapes]


def crown(p):
    inside = [(230, 115), (240, 109), (262, 103), (280, 100), (300, 99), (320, 100), (338, 103), (360, 109), (370, 115), (368, 135), (360, 152), (335, 156), (300, 156), (265, 156), (240, 152), (232, 135)]
    p.lay(p.fills([inside]), "7c2624", 1.0, 0.25, 0.10)
    gold = lambda m, t=0.85: p.lay(m, GOLD, t, 0.30, 0.10)
    # The arches behind, the two that turn away, and the one in front
    back = both([[(266, 81, 5), (278, 85, 6), (290, 90, 5)], [(273, 72, 4), (281, 80, 5), (287, 90, 5)]])
    gold(p.strokes(back))
    arch = [[(221, 134, 12), (216, 116, 14), (218, 100, 13), (227, 87, 12), (240, 79, 11), (256, 75, 10), (272, 71, 9), (288, 71, 9)],
            [(253, 126, 13), (251, 108, 13), (253, 92, 12), (260, 79, 11), (274, 72, 9), (290, 72, 8)]]
    for a in arch:
        for e in (a, FLIP(a)):
            p.lay(p.strokes([[(x, y, w + 2.2) for x, y, w in e]]), INK, 0.95, 0, 0.1)
            m = p.strokes([e], shake=0.03)
            p.lay(m, GROUND, 1, 0, 0)
            gold(m, 0.75)
    front = [(290, 84), (293, 100), (293, 122), (306, 122), (306, 100), (309, 84), (300, 78)]
    m = p.fills([front])
    p.lay(m, GROUND, 1, 0, 0)
    gold(m, 0.75)
    p.outline([front], 1.3)
    pearls = [(218, 130, 6.4), (215.5, 114, 6.6), (217, 100, 5.6), (226.5, 87, 5.0), (238, 79.5, 4.6), (252, 89, 5.4), (251, 103, 6.0), (252, 117.5, 7.6), (256, 77, 4.2), (270, 72.5, 3.8)]
    pearls += [(600 - x, y, r) for x, y, r in pearls] + [(299, 79, 7.4), (299, 94, 4.8), (299, 106, 4.6)]
    ring = lambda x, y, r: [(x + r * cos(2 * pi * k / 12), y + r * sin(2 * pi * k / 12)) for k in range(12)]
    # The circlet: leaves and pearls on a jewelled band
    band = [(238, 158), (262, 153), (300, 150), (338, 153), (362, 158), (357, 178), (350, 184), (338, 173), (300, 166), (262, 173), (250, 184), (243, 178)]
    m = p.fills([band])
    p.lay(m, GROUND, 1, 0, 0)
    gold(m, 0.80)
    p.outline([band], 1.5)
    p.lay(p.strokes([[(243, 163), (268, 157.5), (300, 154.5), (332, 157.5), (357, 163)], [(247, 172), (270, 166.5), (300, 162.5), (330, 166.5), (353, 172)]], 0.8), BROWN, 0.9, 0, 0.1)
    p.lay(p.fills([[(294, 158), (300, 154.5), (306, 158), (300, 162.5)]], False), RED, 1, 0.2)
    p.lay(p.fills(both([[(262, 160.5), (277, 157.5), (278, 162), (263, 165)], [(248, 165), (253, 163.5), (254, 168), (249, 169.5)]]), False), BLUE, 0.95, 0.2)
    p.lay(p.fills([ring(x, y, 1.7) for x, y in ((286, 159), (314, 159), (257, 165), (343, 165))]), GROUND, 1, 0)
    leaves = [[(300, 116), (305, 121), (304, 127), (311, 124), (316, 130), (313, 137), (306, 136), (304, 143), (308, 149), (292, 149), (296, 143), (294, 136), (287, 137), (284, 130), (289, 124), (296, 127), (295, 121)]]
    side = [(257, 126), (263, 131), (269, 130), (272, 138), (266, 142), (268, 151), (256, 153), (256, 145), (251, 141), (252, 133)]
    edge = [(243, 135), (249, 143), (250, 151), (243, 155), (238, 150), (239, 141)]
    for s in leaves + both([side, edge]):
        m = p.fills([s])
        p.lay(m, GROUND, 1, 0, 0)
        gold(m, 0.85)
        p.outline([s], 1.2)
    pearls += [(279, 138, 4.6), (321, 138, 4.6), (279, 146, 2.6), (321, 146, 2.6), (236, 153, 4.4), (364, 153, 4.4), (254.5, 150, 3.4), (345.5, 150, 3.4)]
    for x, y, r in pearls:
        m = p.fills([ring(x, y, r)])
        p.lay(m, GROUND, 1, 0, 0)
        p.outline([ring(x, y, r)], 1.1)
        p.lay(p.strokes([[(x + r * 0.50 * cos(w), y + r * 0.50 * sin(w)) for w in (0.1, 0.8, 1.5)]], r * 0.24), "8d8f96", 0.55, 0, 0.1)
    # The mouth of the crown, with the lining and the two ribs behind
    mouth = [(300 + 51.5 * cos(2 * pi * k / 24), 182.5 + 16.3 * sin(2 * pi * k / 24)) for k in range(24)]
    p.lay(p.fills([mouth]), "7c2624", 1.0, 0.45, 0.10)
    p.outline([mouth], 1.6)
    p.lay(p.strokes([[(286, 169, 3.4), (286.5, 183, 3.6), (287, 197, 3.4)], [(314, 169, 3.4), (313.5, 183, 3.6), (313, 197, 3.4)]]), GOLD, 0.95, 0.2)
    # The orb and its cross
    orb = ring(300, 58, 12.6)
    m = p.fills([orb])
    gold(m, 0.70)
    p.outline([orb], 1.3)
    p.lay(p.strokes([[(288, 57), (300, 60), (312, 57)], [(300, 45.5), (300, 52), (300, 59)]], 2.0), BROWN, 0.75, 0)
    p.lay(p.strokes([[(293, 63), (297, 67), (303, 67.5)]], 2.2), GOLD, 1.1, 0)
    cross = [(297, 45), (298.6, 38), (291, 40.5), (291, 31.5), (298.6, 34), (296, 26.5), (304, 26.5), (301.4, 34), (309, 31.5), (309, 40.5), (301.4, 38), (303, 45)]
    p.lay(p.fills([cross], False), GOLD, 0.95, 0.25)
    p.outline([[c for c in cross]], 0.8, BROWN, 0.85)


def shield(p):
    left = [(201, 228), (270, 228), (270, 302), (201, 302)]
    low = [(201, 355), (270, 355), (270, 448.5), (262, 446), (245, 440), (229, 433.5), (217, 426), (208, 415), (202, 402)]
    red = p.fills([left, FLIP(left), low, FLIP(low)], False)
    p.lay(red, RED, 0.96, 0.40, 0.10, 0.05)
    foot = [(202, 402), (208, 415), (217, 426), (229, 433.5), (245, 440), (262, 446), (276, 450.5), (288, 457), (295, 463.5), (300, 471)]
    straight = lambda a, b, n=5: [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
    lines = [straight((200, 226.8), (400, 226.8), 9), foot, FLIP(foot), straight((200.5, 227), (200.5, 400)), straight((399.5, 227), (399.5, 400))]
    for x in (270, 330):
        lines += [straight((x, 228), (x, 302)), straight((x, 355), (x, 449))]
    for y in (302, 355):
        lines += [straight((201, y), (270, y)), straight((330, y), (399, y))]
    p.lay(p.strokes(lines, 1.1, 0.16), INK, 0.92, 0, 0.12)


def collar(p):
    line = [(193, 233, 15), (186, 250, 19), (177, 275, 23), (170, 300, 27), (166, 330, 29), (165, 355, 30), (166, 380, 30), (169, 405, 30), (176, 430, 29), (188, 459, 28), (203, 482, 28), (221, 503, 28), (242, 522, 28),
            (264, 538, 29), (283, 548.5, 30), (300, 553, 30)]
    whole = line + FLIP(line)[::-1][1:]
    np = p.np
    q = curve(whole, n=12)
    t = np.gradient(q[:, :2], axis=0)
    n = np.stack([-t[:, 1], t[:, 0]], 1) / np.linalg.norm(t, axis=1)[:, None]
    e = lambda k: q[:, :2] + n * q[:, 2:] * k
    m = p.mask(lambda c: (p.shape(c, np.vstack([e(0.5), e(-0.5)[::-1]])), c.fill()))
    p.lay(m, GROUND, 1, 0, 0)
    p.lay(m, GOLD, 0.20, 0.10, 0.10)
    for k in (0.42, -0.42):
        p.lay(p.strokes([[tuple(v) for v in e(k)[::8]]], 3.8, 0.10), GOLD, 0.80, 0.2, 0.1)
    p.lay(p.strokes([[tuple(v) for v in e(k)[::8]] for k in (0.5, -0.5)], 1.5, 0.12), INK, 0.92, 0, 0.12)
    p.lay(p.strokes([[tuple(v) for v in e(k)[::8]] for k in (0.345, -0.345)], 0.9, 0.16), INK, 0.8, 0, 0.12)
    knots = [[(195, 243), (189, 253), (183, 263), (177, 272), (175.5, 281), (180, 287), (186, 282), (187.5, 273), (184, 263)],
             [(163, 321), (168, 331), (165, 344), (160, 355), (161, 364), (166, 368), (171, 363), (171, 354), (167, 345)],
             [(158, 400), (166, 404), (171, 413), (172, 426), (174, 438), (179, 444), (185, 440), (186, 430), (180, 421), (172, 414)],
             [(192, 474), (201, 479), (208, 488), (211, 499), (216, 508), (222, 510.5), (227, 505), (224, 497), (216, 492), (208, 488)],
             [(240, 532), (251, 531), (262, 540), (271, 552), (280, 557), (287, 553), (284, 545), (275, 541), (263, 541)]]
    p.lay(p.strokes(both(knots), 4.3, 0.12), INK, 0.95, 0, 0.12)
    p.lay(p.strokes(both(knots), 1.8, 0.12), GOLD, 1.0, 0, 0.1)
    for x, y in [(168, 308), (167, 386), (189, 461), (236, 518)] + [(432, 308), (433, 386), (411, 461), (364, 518), (300, 553)]:
        petals = [[(x + 4.6 * cos(a) + 3.5 * cos(b), y + 4.6 * sin(a) + 3.5 * sin(b)) for b in [2 * pi * k / 8 for k in range(8)]] for a in [2 * pi * k / 5 - pi / 2 for k in range(5)]]
        p.lay(p.fills(petals), INK, 0.95, 0.1)
        inner = [[(x + 4.4 * cos(a) + 2.2 * cos(b), y + 4.4 * sin(a) + 2.2 * sin(b)) for b in [2 * pi * k / 8 for k in range(8)]] for a in [2 * pi * k / 5 - pi / 2 for k in range(5)]]
        p.lay(p.fills(inner), RED, 1.0, 0.1)
        p.lay(p.fills([[(x + 1.7 * cos(b), y + 1.7 * sin(b)) for b in [2 * pi * k / 8 for k in range(8)]]]), GOLD, 1.0, 0)
    # The pendant: a chain link and a pierced medal of knots round a small Annunciation
    link = lambda y, r: [(300 + r * cos(2 * pi * k / 10), y + r * 1.2 * sin(2 * pi * k / 10)) for k in range(10)]
    p.lay(p.strokes([link(573, 3.6) + link(573, 3.6)[:2], link(582, 3.8) + link(582, 3.8)[:2]], 2.0), GOLD, 1.0, 0.2)
    lobes = [(300 + 15 * cos(a), 607 + 15 * sin(a)) for a in [2 * pi * k / 8 - pi / 2 for k in range(8)]]
    cord = [[(x + 7.4 * cos(b), y + 7.4 * sin(b)) for b in [2 * pi * k / 10 for k in range(12)]] for x, y in lobes]
    p.lay(p.fills([c[:10] for c in cord]), GOLD, 0.30, 0.1)
    p.lay(p.strokes(cord, 2.6, 0.2), GOLD, 0.95, 0.2)
    p.lay(p.strokes(cord, 0.7, 0.3), BROWN, 0.55, 0)
    p.lay(p.fills([[(300 + 13 * cos(b), 607 + 13 * sin(b)) for b in [2 * pi * k / 14 for k in range(14)]]]), GROUND, 1, 0)
    p.lay(p.strokes([[(300 + 13 * cos(b), 607 + 13 * sin(b)) for b in [2 * pi * k / 14 for k in range(16)]]], 1.2), BROWN, 0.85, 0)
    p.lay(p.strokes([[(294, 615, 4), (294.5, 607, 4), (295, 602, 3)], [(306, 616, 5), (305.5, 608, 4), (304.5, 603, 3)], [(290, 604, 1.5), (293, 606, 2.5), (298, 604, 1.2)]]), GOLD, 1.05, 0.2)
    p.lay(p.fills([link(y, r) for y, r in ()] + [[(x + 1.8 * cos(b), y + 1.8 * sin(b)) for b in [2 * pi * k / 8 for k in range(8)]] for x, y in ((295, 598.5), (304.5, 599.5))]), BROWN, 0.9, 0)


def scroll(p):
    """The cobalt ribbon with its three mottoes. Bare lines are scratched through the colour to the white, as on the tiles."""
    curl = [(66, 396), (66, 380), (73, 368), (85, 361), (99, 359.5), (113, 363), (125, 372), (131.5, 385), (131, 396), (124, 406), (112, 413), (98, 412), (82, 408)]
    body = [(66, 390), (63, 410), (57, 427), (58, 436), (65, 439), (78, 437), (91, 443), (101, 457), (110, 472), (124, 483), (138, 494), (150, 500), (161, 494), (168, 482), (170, 466), (165, 451), (152, 439), (134, 430), (114, 422), (96, 408)]
    fold = [(60, 440), (58, 470), (58, 500), (61, 520), (73, 536), (91, 551), (110, 566), (126, 576), (138, 584), (150, 578), (160, 568), (168, 563), (171, 553), (165, 539), (152, 525), (145, 514), (145, 501), (131, 499), (113, 487), (102, 470), (92, 450), (78, 440)]
    half = [(139, 580), (138, 598), (139, 612), (143, 623), (153, 632), (172, 638), (200, 647), (230, 661.5), (255, 677), (276, 687)]
    top = [(276, 627.5), (262, 619), (246, 608), (226, 597.5), (203, 589), (182, 583.5), (162, 578), (148, 572)]
    centre = half + [(300, 690.5)] + FLIP(half)[::-1] + FLIP(top)[::-1] + [(300, 630.5)] + top
    dark = "161d55"
    for shape in both([fold]) + [centre] + both([body, curl]):
        m = p.fills([shape])
        p.lay(m, GROUND, 1, 0, 0)
        p.lay(m, BLUE, 0.98, 0.35, 0.07, 0.05)
        p.outline([shape], 1.5)
    shade = [[(100, 412, 10), (115, 420, 8), (134, 428, 5)], [(140, 540, 16), (155, 545, 14), (164, 553, 9)], [(72, 455, 9), (84, 470, 12), (100, 484, 9), (118, 494, 5)], [(150, 588, 9), (178, 590, 8), (205, 595, 5)], [(150, 495, 7), (162, 482, 7), (165, 466, 5)],
             [(76, 392, 10), (84, 402, 9), (100, 408, 7)]]
    p.lay(p.soft(p.strokes(both(shade)), 2.0) * p.fills(both([fold, body, curl]) + [centre]), dark, 0.75, 0, 0.1)
    slit = [(112, 476), (122, 481.5), (133, 489.5), (141, 498), (129, 495.5), (118, 487.5)]
    gap = [(156, 577), (162, 570), (168, 565.5), (169, 578.5)]
    p.lay(p.fills(both([slit, gap])), GROUND, 1, 0, 0)
    p.outline(both([slit, gap]), 1.0)
    bare = [[(98, 493), (84, 481), (72, 466), (65, 452), (68, 444.5), (78, 443), (90, 450), (100, 464), (108, 476), (118, 488), (138, 499)],
            [(80, 365), (77, 377), (80, 392), (91, 405), (106, 414), (122, 421)], [(66, 482), (64, 500), (69, 519), (82, 535)],
            [(94, 392), (92, 381), (98, 374), (109, 375), (115, 383), (113, 393), (105, 397), (98, 392), (99, 385), (105, 383)],
            [(168, 540), (171, 553), (167, 566)], [(138, 553), (141, 561), (149, 567), (157, 566)]]
    p.lay(p.strokes(both(bare), 1.7, 0.2), "c9cbd6", 0.92, 0, 0.1)
    letters = [[(258, 636), (254, 648), (249, 661)], [(257, 637), (265, 639), (274, 643)], [(273, 643), (267, 651), (262, 663), (264, 667)], [(256, 649), (262, 650), (266, 649)],
               [(294, 644.5), (285, 644.5), (279, 651), (277, 660), (280, 669), (288, 673.5)], [(284, 659), (289, 657), (291, 651)], [(284, 659), (288, 664), (286, 668)],
               [(301, 645), (301.5, 660), (301, 676)], [(300, 645), (309, 642), (317, 646), (318, 653), (313, 658.5), (305, 661)], [(310, 663), (315, 672), (321, 679)],
               [(323, 641), (327.5, 651), (325, 663), (320, 671)], [(331, 638), (332, 653), (331, 673)], [(340, 634), (338, 648), (337.5, 661), (343.5, 664)], [(319, 641), (330, 639), (341, 634)]]
    west = [[(76 + (x - 261) * 0.80, 508 + (y - 652) * 0.98 + (x - 261) * 0.80 * 0.57) for x, y in s] for s in letters]
    east = [[(465 + (x - 261) * 0.88, 546 + (y - 652) * 0.95 - (x - 261) * 0.52) for x, y in s] for s in letters]
    p.lay(p.strokes([s for g in (letters, west, east) for s in g], 2.7, 0.10), "d9bb74", 0.95, 0.1, 0.08)


def words(p):
    """REGIA DOGANA in the round hand of the panel, letter by letter."""
    s = [[(146, 640, 6), (136, 656, 6.5), (126, 672, 7), (115, 688, 8)], [(146, 639, 4), (154.5, 650, 7), (156, 660, 8), (150, 668.5, 8), (140, 673.5, 6), (131, 672, 4)],
         [(130, 674, 4), (132, 685, 9), (129, 695, 10), (122.5, 703, 6), (120.5, 711, 5), (124, 715, 6)],
         # E
         [(196, 671, 3), (186, 668, 7), (176, 666.5, 6), (165, 671, 7), (156, 680, 10), (150, 692, 9), (147, 703, 7), (149, 714, 8), (155, 724, 7), (158, 734, 2)],
         [(194, 671, 3), (185, 677, 7), (175, 688, 7), (168, 697, 6), (163, 708, 4.5), (160, 720, 5), (158, 733, 2)], [(152, 690, 8), (163, 691, 6), (173, 688, 6)],
         # G
         [(225.5, 686.5, 2.5), (215, 683, 7), (206, 682, 7), (199, 685, 6), (192, 692, 9), (185, 702, 11), (180, 714, 9), (179, 724, 8), (184, 733.5, 8), (192, 737, 6), (197, 731, 5), (199, 722, 3), (197, 715, 2)],
         [(214, 685, 4), (209.5, 692, 5), (210.5, 699, 6)], [(192, 738, 5), (189.5, 745, 6), (191.5, 751, 7)], [(210, 716, 2.5), (203, 719, 4), (200, 725.5, 2.5)],
         # I
         [(238, 691, 9), (228, 706, 8), (219, 723, 8), (211, 739, 8), (209, 747, 7)],
         # A
         [(245, 698, 6), (255, 695.5, 7), (265, 698, 8), (273, 702, 4)], [(267, 703, 9), (261, 722, 8), (255, 740, 8), (251, 758, 7)],
         [(262, 702, 6), (252, 707, 9), (243, 716, 12), (236, 724, 12), (237, 733, 6), (236, 742, 5), (231, 752, 6), (224, 757, 7), (219, 753, 8)], [(241, 731, 5), (248, 732, 6), (254, 735, 5)],
         # D
         [(288, 703, 8), (287, 718, 7.5), (283, 738, 7.5), (279, 758, 7)], [(284, 702, 4), (296, 707, 7), (304, 716, 9), (307, 730, 9.5), (303, 746, 9), (296, 757, 8), (288, 763.5, 6), (275, 766, 2.5)],
         # G
         [(382, 681, 2.5), (373, 689, 7), (363, 695, 7), (357, 706, 8), (356, 720, 8), (360, 734, 8), (367, 746, 7), (376, 752, 6), (387, 755, 5)], [(377, 689, 4), (375, 698, 6), (377, 704, 6)],
         [(387.5, 720, 2), (383, 728, 8), (384, 738, 8), (387, 752, 6), (392, 762, 6), (398, 766, 3)],
         # A
         [(385, 684, 6), (392, 677, 7), (399, 673, 6), (405, 671, 3)], [(401, 678, 5), (393, 688, 8), (390, 700, 10), (392, 711, 10), (398, 716, 6), (402, 722, 4), (407, 733, 5), (406, 744, 6), (402, 749, 5), (398.5, 745, 6)],
         [(405, 672, 6), (410, 684, 7), (418, 702, 8), (426, 720, 8), (431, 732, 8)], [(400, 716, 4), (409, 712, 5), (417, 705, 6)],
         # N
         [(415, 665, 8), (423, 680, 8), (433, 698, 8), (442, 716, 8)], [(409, 666, 3), (421, 660, 7), (431, 663, 8), (441, 672, 11), (449, 684, 12), (451, 694, 8), (450, 700, 6), (454, 708, 6), (460, 714, 7), (467, 715, 7)],
         [(424, 659, 3), (430, 653.5, 6), (436, 653, 6)],
         # A
         [(463, 628, 3), (467, 638, 7), (474, 650, 7), (484, 666, 7), (494, 680, 8)], [(462, 630, 3), (452, 636, 6), (444, 642, 6), (443, 646, 6)],
         [(456, 638, 6), (451, 650, 9), (454, 662, 12), (461, 670, 10), (467, 675, 6), (472, 684, 6), (474.5, 694, 6), (471.5, 701, 6)], [(465, 667, 5), (472, 662, 5), (477, 656, 4)]]
    feet = [[(101, 690), (113, 684), (120, 688), (116.5, 700.5), (110, 693)], [(228, 690), (245.5, 686), (240, 695), (231, 700)], [(202, 742), (215, 735), (213.5, 748), (210, 755)],
            [(237, 769), (248, 757), (256, 757), (257, 768.5), (250, 763.5)], [(427, 741), (439, 730.5), (430, 722), (424, 731)], [(442, 730), (449.5, 718), (441, 710), (437, 719)], [(504, 681), (494, 675), (488, 680), (494, 690), (498, 683)]]
    balls = [(124.5, 714, 4.8), (212, 700, 4.6), (193, 751, 4.8), (219, 751.5, 5.6), (379, 704, 5.2), (399, 744.5, 4.6), (470, 712, 4.8), (437, 653, 3.8), (443, 646.5, 4.4), (471, 700.5, 4.6)]
    m = p.strokes(s, shake=0.02)
    m = p.np.maximum(m, p.fills(feet, False))
    m = p.np.maximum(m, p.fills([[(x + r * cos(2 * pi * k / 12), y + r * sin(2 * pi * k / 12)) for k in range(12)] for x, y, r in balls]))
    oval = lambda x, y, a, b, k=0.05: [(x + a * cos(t) + k * b * sin(t), y + b * sin(t)) for t in [2 * pi * i / 24 for i in range(24)]]
    o = p.np.clip(p.fills([oval(331.5, 732.5, 18, 34.5)]) - p.fills([oval(331.5, 732, 9.6, 28.5)]), 0, 1)
    p.lay(p.np.maximum(m, o), INK, 0.97, 0.15, 0.09, 0.04)


def panel():
    p = Paint()
    edge = p.mask(lambda c: (p.shape(c, [(0, 0), (WIDE, 0), (WIDE, HIGH), (0, HIGH)]), p.shape(c, [(20.5, 20.5), (20.5, HIGH - 20.5), (WIDE - 20.5, HIGH - 20.5), (WIDE - 20.5, 20.5)]), c.fill()))
    p.lay(edge, YELLOW, 0.93, 0.0, 0.07, 0.08)
    a, b = 20.5, WIDE - 20.5
    c, d = 20.5, HIGH - 20.5
    side = lambda u, v: [(u[0] + (v[0] - u[0]) * k / 14, u[1] + (v[1] - u[1]) * k / 14) for k in range(15)]
    p.lay(p.strokes([side((a, c), (b, c)), side((b, c), (b, d)), side((b, d), (a, d)), side((a, d), (a, c))], 1.7, 0.14), INK, 0.95, 0, 0.12)
    # The crown's gold ribbons, the farthest first
    fly = [([(222, 139), (212, 153), (203, 169), (194, 187), (183, 206), (178, 222), (181, 238)], 9), ([(246, 184), (238, 200), (230, 214), (226, 227)], 7), ([(276, 197), (270, 210), (263, 227)], 7),
           ([(120, 402), (134, 394), (147, 396), (152, 405), (145, 414), (130, 419), (118, 420)], 8),
           ([(144, 157), (128, 164), (115, 175), (106, 188), (95, 197), (84, 206), (81, 220), (86, 235, 8), (93, 246, 5), (100, 250, 2)], 12), ([(207, 119), (196, 113.5), (184, 121), (175, 137), (168, 160), (159, 183), (146, 204), (131, 217), (113, 227, 11), (100, 230, 8), (92, 229, 3)], 12.5),
           ([(210, 105), (200, 96.5), (188, 94), (175, 98), (163, 110), (155, 126), (149, 146), (142, 168), (134, 190), (125, 206), (114, 207, 8), (104, 199, 5), (99, 191, 2)], 12.5),
           ([(112, 208, 3), (108, 215, 7), (97, 222), (86, 226), (72, 240), (59, 262), (48, 290), (41, 318), (39, 342), (42, 360)], 11)]
    for line, wide in fly:
        ribbon(p, line, wide)
        ribbon(p, FLIP(line), wide)
    end = [(42, 356, 10), (54, 368, 9), (62, 380, 8), (60, 394, 7), (50, 399, 6), (44, 391, 5), (48, 384, 4)]
    whole = [(40, 352, 9), (37, 372, 10), (38, 392, 10), (47, 406, 9), (62, 409, 8)]
    for line in (whole, end):
        ribbon(p, line, 9)
        ribbon(p, FLIP(line), 9)
    collar(p)
    shield(p)
    scroll(p)
    crown(p)
    words(p)
    return p


def hang(place, name="Maiolica arms"):
    """The twelve tiles on a wall. place(u, v, d) gives a point u to the right of the panel's middle, v above it and d out from the wall, in metres.
    No two tiles lie quite in one plane, so each takes the sky a little differently. Returns the tiles and the bed they lie in."""
    from pathlib import Path
    from random import Random

    import bpy
    import materials as M

    r, v, f, uv, smooth = Random(1933), [], [], [], []
    size, joint = TILE / 1000, 0.0024
    rings = [(joint / 2, -0.010), (joint / 2, -0.0016), (joint / 2 + 0.0005, -0.0005), (joint / 2 + 0.0017, 0.0)]
    for i in range(3):
        for j in range(4):
            x0, y0 = -1.5 * size + i * size, -2 * size + j * size
            lift, tilt, lean, du, dv = 0.012 + r.uniform(-0.0004, 0.0004), r.gauss(0, 0.0022), r.gauss(0, 0.0022), r.uniform(-0.0005, 0.0005), r.uniform(-0.0005, 0.0005)
            n = len(v)
            for q, d in rings:
                for x, y in ((q, q), (size - q, q), (size - q, size - q), (q, size - q)):
                    u, w = x0 + x + du, y0 + y + dv
                    v.append(tuple(place(u, w, lift + d + (x - size / 2) * tilt + (y - size / 2) * lean)))
                    uv.append(((x0 + x) / (WIDE / 1000) + 0.5, (y0 + y) / (HIGH / 1000) + 0.5))
            for k in range(3):
                for m in range(4):
                    f.append((n + 4 * k + m, n + 4 * k + (m + 1) % 4, n + 4 * k + 4 + (m + 1) % 4, n + 4 * k + 4 + m))
                    smooth.append(True)
            f.append((n + 12, n + 13, n + 14, n + 15))
            smooth.append(False)
    t = M.Tree(name + " • glaze")
    im, at, g = t.add("ShaderNodeTexImage", interpolation="Cubic"), t.add("ShaderNodeUVMap", uv_map="print"), t.add("ShaderNodeNewGeometry")
    im.image = bpy.data.images.load(str(Path(__file__).resolve().parent / "stone" / "dogana.jpg"), check_existing=True)
    im.extension = "EXTEND"
    t.links.new(at.outputs[0], im.inputs[0])
    s = t.shader(None, 0.10)
    t.links.new(t.mix(im.outputs[0], t.mix((0.955, 0.955, 0.94, 1), (1.0, 1.0, 1.0, 1), g.outputs["Random Per Island"]), 1.0, "MULTIPLY"), s.inputs["Base Color"])
    size_ = t.add("ShaderNodeMapping")
    size_.inputs["Scale"].default_value = (WIDE / 1000, HIGH / 1000, 1)
    t.links.new(at.outputs[0], size_.inputs[0])
    t.link(t.bump(t.noise(size_, 17.0, 3, 0.45).outputs[0], 0.35, 0.0012), s.inputs["Normal"])           # poured glaze is never flat
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.uv_layers.new(name="print").data.foreach_set("uv", [c for q in f for i in q for c in uv[i]])
    me.polygons.foreach_set("use_smooth", smooth)
    me.materials.append(t.mat)
    bed = bpy.data.meshes.new(name + " • bed")
    x, y = WIDE / 2000, HIGH / 2000
    bed.from_pydata([tuple(place(a, b, 0.0088)) for a, b in ((-x, -y), (x, -y), (x, y), (-x, y))], [], [(0, 1, 2, 3)])
    bed.materials.append(M.plaster(name + " • mortar", "cfc8b8", 0.95, 0.4, 0))
    out = []
    for mesh in (me, bed):
        mesh.update()
        out.append(bpy.data.objects.new(mesh.name, mesh))
    return out


if __name__ == "__main__":
    import numpy as np
    from PIL import Image
    x = np.clip(panel().rgb, 0, 1)
    x = np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)
    im = Image.fromarray((x * 255 + 0.5).astype("uint8"))
    im.save(sys.argv[1], optimize=True)
    print("PANEL", im.size)
