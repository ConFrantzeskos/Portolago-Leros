"""Printed labels for what stands on the shelves of the shops.

The words are what the thing is: coffee, rice, soap, vermouth. No maker is named and no real trade mark is copied. The drawing keeps to what a
printer of the 1930s could do in two or three inks: flat colour, a border, a band with the word, one simple figure.

sheet() draws all forty on one picture. material() gives the paint that carries it. at(kind, k) says where on the picture a label lies."""

from math import cos, pi, sin
from pathlib import Path

SIDE, ACROSS = 256, 8
KINDS = dict(tin=(0, 1.20), box=(1, 0.86), can=(2, 0.58), bottle=(3, 1.30), jar=(4, 1.85))      # row on the sheet, width over height

RED, GREEN, BLUE, GOLD, CREAM, BLACK, OCHRE, BROWN, WHITE, ROSE = ((158, 42, 34), (46, 92, 66), (38, 62, 104), (196, 152, 66), (238, 226, 198), (34, 31, 28), (206, 142, 52), (96, 60, 36), (246, 241, 230), (208, 128, 112))

# word, ground, band, ink, figure
LABELS = dict(
    tin=[("CAFFÈ", RED, CREAM, BLACK, "cup"), ("CACAO", BROWN, GOLD, CREAM, "bean"), ("TÈ", GREEN, GOLD, CREAM, "leaf"), ("TONNO", BLUE, CREAM, RED, "fish"), ("SARDINE", CREAM, BLUE, WHITE, "fish"),
         ("POMODORO", OCHRE, RED, CREAM, "sun"), ("CERA", GOLD, BLACK, GOLD, "rays"), ("BISCOTTI", BLUE, OCHRE, BLACK, "wheat")],
    box=[("AMIDO", BLUE, WHITE, BLUE, "star"), ("SAPONE", GREEN, CREAM, GREEN, "rays"), ("SODA", WHITE, BLUE, WHITE, "star"), ("SEMOLA", OCHRE, BLUE, CREAM, "wheat"), ("ORZO", CREAM, RED, CREAM, "wheat"),
         ("CICORIA", RED, GOLD, BLACK, "leaf"), ("CANDELE", BLACK, GOLD, BLACK, "rays"), ("LISCIVA", ROSE, BLUE, WHITE, "sun")],
    can=[("OLIO", GREEN, GOLD, BLACK, "leaf"), ("OLIO", GOLD, GREEN, CREAM, "leaf"), ("BISCOTTI", CREAM, RED, CREAM, "wheat"), ("CAFFÈ", BLACK, OCHRE, BLACK, "cup"), ("RISO", BLUE, CREAM, BLUE, "wheat"),
         ("PASTA", BLUE, OCHRE, BLUE, "sun"), ("STRUTTO", WHITE, RED, WHITE, "rays"), ("PETROLIO", RED, BLACK, CREAM, "rays")],
    bottle=[("VERMUT", CREAM, RED, CREAM, "star"), ("MARSALA", GOLD, BLACK, GOLD, "sun"), ("VINO", WHITE, GREEN, CREAM, "leaf"), ("ANICE", BLUE, CREAM, BLUE, "star"), ("ACETO", CREAM, BROWN, CREAM, "leaf"),
            ("GAZZOSA", WHITE, BLUE, WHITE, "rays"), ("CHINA", RED, GOLD, BLACK, "sun"), ("SCIROPPO", ROSE, RED, CREAM, "bean")],
    jar=[("PEPE", WHITE, BLACK, WHITE, ""), ("CANNELLA", WHITE, BROWN, WHITE, ""), ("MIELE", CREAM, OCHRE, BLACK, ""), ("CAMOMILLA", WHITE, GREEN, WHITE, ""), ("CAPPERI", CREAM, GREEN, CREAM, ""),
         ("OLIVE", CREAM, GREEN, WHITE, ""), ("CONSERVA", WHITE, RED, WHITE, ""), ("ZUCCHERO", WHITE, BLUE, WHITE, "")])


def figure(d, kind, x, y, r, ink):
    """One plain emblem, r pixels high and low of its middle."""
    if kind in ("sun", "rays", "star"):
        n = dict(sun=16, rays=24, star=5)[kind]
        inner = dict(sun=0.62, rays=0.25, star=0.42)[kind]
        d.polygon([(x + r * (1 if k % 2 == 0 else inner) * sin(pi * k / n), y - r * (1 if k % 2 == 0 else inner) * cos(pi * k / n)) for k in range(2 * n)], fill=ink)
    elif kind == "cup":
        d.pieslice([x - r * 0.8, y - r * 1.0, x + r * 0.6, y + r * 0.6], 0, 180, fill=ink)
        d.ellipse([x + r * 0.4, y - r * 0.2, x + r * 0.95, y + r * 0.35], outline=ink, width=max(2, int(r * 0.12)))
        d.rectangle([x - r * 0.95, y + r * 0.62, x + r * 0.75, y + r * 0.74], fill=ink)
        for k in (-0.4, 0.0, 0.3):
            d.line([(x + r * (k - 0.1 + 0.1 * sin(3 * i)), y - r * (0.35 + 0.15 * i)) for i in range(5)], fill=ink, width=max(2, int(r * 0.08)))
    elif kind == "fish":
        d.ellipse([x - r, y - r * 0.38, x + r * 0.55, y + r * 0.38], fill=ink)
        d.polygon([(x + r * 0.4, y), (x + r, y - r * 0.45), (x + r, y + r * 0.45)], fill=ink)
    elif kind == "leaf":
        d.line([(x, y + r), (x, y - r * 0.7)], fill=ink, width=max(2, int(r * 0.08)))
        for k in range(4):
            z = y + r * (0.65 - 0.4 * k)
            for s in (-1, 1):
                d.polygon([(x, z), (x + s * r * 0.35, z - r * 0.34), (x + s * r * 0.75, z - r * 0.36), (x + s * r * 0.45, z - r * 0.08)], fill=ink)
    elif kind == "wheat":
        d.line([(x, y + r), (x, y - r)], fill=ink, width=max(2, int(r * 0.07)))
        for k in range(6):
            z = y + r * (0.35 - 0.24 * k)
            for s in (-1, 1):
                d.polygon([(x, z), (x + s * r * 0.30, z - r * 0.16), (x + s * r * 0.24, z - r * 0.36), (x, z - r * 0.18)], fill=ink)
    elif kind == "bean":
        d.ellipse([x - r * 0.55, y - r * 0.9, x + r * 0.55, y + r * 0.9], fill=ink)


def sheet():
    from PIL import Image, ImageDraw, ImageFont

    font = str(next((Path(__file__).parent / "fonts").glob("*.ttf")))
    out = Image.new("RGB", (SIDE * ACROSS, SIDE * len(KINDS)), CREAM)
    for kind, (row, shape) in KINDS.items():
        for k, (word, ground, band, ink, mark) in enumerate(LABELS[kind]):
            h = 512
            w = int(h * shape)
            im = Image.new("RGB", (w, h), ground)
            d = ImageDraw.Draw(im)
            e = int(min(w, h) * 0.045)
            rim = band if ground in (CREAM, WHITE, GOLD, OCHRE, ROSE) else (CREAM if band != CREAM else GOLD)
            d.rectangle([e, e, w - e, h - e], outline=rim, width=max(3, e // 3))
            y0, y1 = (int(h * 0.60), int(h * 0.84)) if mark else (int(h * 0.30), int(h * 0.72))
            d.rectangle([0, y0, w, y1], fill=band)
            size = int((y1 - y0) * 0.86)
            while ImageFont.truetype(font, size).getlength(word) > w * 0.86:
                size -= 2
            face = ImageFont.truetype(font, size)
            box = d.textbbox((0, 0), word, font=face)
            d.text(((w - box[0] - box[2]) / 2, (y0 + y1 - box[1] - box[3]) / 2), word, fill=ink, font=face)
            if mark:
                figure(d, mark, w / 2, h * 0.33, min(w * 0.36, h * 0.21), rim)
            for i in range(3 if mark else 0):
                d.line([(w * 0.25, h * (0.875 + 0.022 * i)), (w * 0.75, h * (0.875 + 0.022 * i))], fill=rim, width=2)
            out.paste(im.resize((SIDE, SIDE), Image.LANCZOS), (k * SIDE, row * SIDE))
    return out


def at(kind, k):
    """The label's corners on the sheet: left, bottom, right, top, from 0 to 1 and a hair inside its edge."""
    row, k, e = KINDS[kind][0], k % ACROSS, 0.006
    return ((k + e) / ACROSS, 1 - (row + 1 - e) / len(KINDS), (k + 1 - e) / ACROSS, 1 - (row + e) / len(KINDS))


def material(name="Shop printed labels"):
    import bpy
    import numpy as np
    import materials as M

    a = np.asarray(sheet(), np.float32)[::-1] / 255
    im = bpy.data.images.new(name, a.shape[1], a.shape[0])
    im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], np.float32)]).ravel())
    im.pack()
    t = M.Tree(name)
    p = t.add("ShaderNodeTexImage", interpolation="Cubic")
    p.image = im
    t.link(t.add("ShaderNodeUVMap", uv_map="print"), p.inputs[0])
    t.link(p, t.shader(None, 0.42).inputs["Base Color"])
    return t.mat


if __name__ == "__main__":
    import sys
    sheet().save(sys.argv[-1])
