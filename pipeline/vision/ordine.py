"""The sheet in the orderly's typewriter: the garrison's day, from reveille to lights out.

The heading, the calls and their order follow the army's own rules for barracks (Norme per la vita di caserma, 1935, arts. 15, 19, 20, 34 to 38 and 45): the
silence is sounded half an hour after the retreat, and leaves eight hours' sleep. The hours themselves were each commander's to set, and are inferred here.
No name, number or slogan is on the sheet. Sources: film/site/review/evidence/italian-texts.md.
"""
import random
from pathlib import Path

import bpy
import numpy as np

import materials as M

FONT = Path(__file__).parent / "fonts" / "typed" / "CutiveMono-Regular.ttf"
WIDE, HIGH, DOTS = 0.210, 0.170, 11000                       # what shows of the sheet above the roller, and dots to the metre
LINES = ["", "  CASERMA REGINA", "  Comando di caserma", "", "            ORARIO DI MASSIMA", "", "  Sveglia e caffè . . . . . . . ore  6,00", "  Rivista e adunata . . . . . .  \"   7,00", "  Istruzione del mattino  . . .  \"   7,30",
         "  Primo rancio  . . . . . . . .  \"  11,30", "  Istruzione del pomeriggio . .  \"  14,30", "  Secondo rancio  . . . . . . .  \"  17,30", "  Libera uscita . . . . . . . .  \"  18,00", "  Ritirata  . . . . . . . . . .  \"  21,30",
         "  Silenzio  . . . . . . . . . .  \"  22,00"]
STRUCK = str.maketrans("10", "lO")                            # the machine has no 1 and no 0: a typist struck a small l and a capital O

# The keyboard of an Olivetti M40 made for Italy, read from photographs of two of them (Milan, science museum, no. 10955; no. 199891 of 1937). Each pair is the
# shifted sign over the plain one. The first key of the top row and the last of the row below it can't be read for certain.
KEYS = ("W X C V B N ?, .; /: !ò", "A S D F G H J K L M %ù", "Q Z E R T Y U I O P =ì §", "£ 2é 3\" 4' 5( 6_ 7è 8^ 9ç &à °) +-")
_CUT = {}


def glyph(c, tall):
    """A letter as flat triangles about its own middle, tall metres high for a capital."""
    if c not in _CUT:
        d = bpy.data.curves.new("key", "FONT")
        d.font = bpy.data.fonts.load(str(FONT.parent.parent / "JosefinSans-SemiBold.ttf"), check_existing=True)
        d.body, d.resolution_u, d.fill_mode = c, 3, "FRONT"
        o = bpy.data.objects.new("key", d)
        me = o.to_mesh()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)[:, :2].astype(float)
        _CUT[c] = v - (v.min(0) + v.max(0)) / 2, [tuple(q.vertices) for q in me.polygons], np.ptp(v[:, 1])
        o.to_mesh_clear()
        bpy.data.objects.remove(o)
        bpy.data.curves.remove(d)
    v, f, high = _CUT[c]
    return v / 0.70 * tall, f


def legends(k, places, look):
    """White letters on the keys, read by somebody at +y. places: for each row, nearest first, the middles of its keys from the clerk's right to their left."""
    for row, at in zip(KEYS, places):
        signs = row.split()[::-1]
        assert len(signs) == len(at), (row, len(at))
        for word, (x, y, z) in zip(signs, at):
            parts = [(word, 0.0, 0.0045)] if len(word) == 1 else [(word[0], 0.0028, 0.0035), (word[1], -0.0031, 0.0030)]
            for c, up, tall in parts:
                v, f = glyph(c, tall)
                low = -0.0012 if c in ",._" else 0.0014 if c in "^\"'" else 0.0
                k.add([(x - a, y - b - up - low, z) for a, b in v], f, look)


def picture(seed=6):
    """Struck letter by letter: some deeper than others, some a hair high, the loops of the e filled with ink."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    r = random.Random(seed)
    w, h = round(WIDE * DOTS), round(HIGH * DOTS)
    pitch, step = 0.00254 * DOTS, 0.00847 * DOTS
    font = ImageFont.truetype(str(FONT), round(pitch / 0.6))
    pitch = font.getlength("m") * 1.0
    ink = np.zeros((h, w), np.float32)
    deep = {c: r.uniform(0.74, 1.0) for c in set("".join(LINES).translate(STRUCK))}                                     # each type bar strikes in its own way
    high = {c: r.gauss(0, 0.00010) * DOTS for c in deep}
    y = h - 0.0145 * DOTS - step * (len(LINES) - 1)
    for line in LINES:
        x = 0.014 * DOTS
        for c in line.translate(STRUCK):
            if c != " ":
                im = Image.new("L", (round(pitch * 2), round(step * 1.6)), 0)
                ImageDraw.Draw(im).text((pitch / 2, step * 1.1), c, font=font, fill=255, anchor="ls", stroke_width=1)
                a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255 * deep[c] * r.uniform(0.88, 1.0)
                a = a * np.linspace(1 - r.uniform(0, 0.25), 1, a.shape[0])[:: r.choice((-1, 1)), None]
                i, j = round(y + high[c] - step * 1.1 + r.gauss(0, 0.4)), round(x - pitch / 2 + r.gauss(0, 0.5))
                ink[max(i, 0): i + a.shape[0], j: j + a.shape[1]] = np.maximum(ink[max(i, 0): i + a.shape[0], j: j + a.shape[1]], a[max(-i, 0):])
            x += pitch
        y += step
    cloth = np.random.default_rng(seed).random((h // 3 + 1, w // 3 + 1)).repeat(3, 0).repeat(3, 1)[:h, :w]      # the weave of the ribbon breaks the strokes up
    ink = np.clip(ink * (0.80 + 0.28 * cloth), 0, 1)[..., None]
    a = np.array([241, 236, 223], np.float32) / 255 * (1 - ink) + np.array([34, 32, 44], np.float32) / 255 * ink
    im = bpy.data.images.new("Orderly's sheet", w, h)
    im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(np.dstack([a[::-1], np.ones((h, w), np.float32)]).astype(np.float32).ravel())
    im.pack()
    return im


def look(name="Typed sheet"):
    """Paper with typing on the side that faces the clerk; the light comes through it a little."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    t = M.Tree(name)
    uv = t.add("ShaderNodeUVMap", uv_map="Sheet")
    im = t.add("ShaderNodeTexImage", image=picture(), extension="EXTEND", interpolation="Cubic")
    t.link(uv, im.inputs[0])
    front = t.add("ShaderNodeNewGeometry").outputs["Backfacing"]
    s, thin, both = t.shader(None, 0.86), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    colour = t.mix(im.outputs[0], M.srgb("efe9da"), front)
    fibre = t.noise(t.place(), 900, 3, 0.6)
    t.links.new(colour, s.inputs["Base Color"])
    t.links.new(colour, thin.inputs[0])
    t.link(t.bump(fibre.outputs[0], 0.12, 0.0002), s.inputs["Normal"])
    both.inputs[0].default_value = 0.22
    t.link(s, both.inputs[1])
    t.link(thin, both.inputs[2])
    t.link(both, t.out.inputs[0])
    return t.mat


def sheet(profile, wide=0.210, across=9):
    """The sheet as its own object. profile: (y, z) from under the roller up to its free edge, as the typewriter's drawing gives it."""
    p = np.array(profile, float)
    along = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    start = along[int(np.argmin(np.abs(p[:, 1] - 0.2405)))]                                          # the line being typed, on the roller's front
    xs = np.linspace(-wide / 2, wide / 2, across)
    v = [(x, y, z) for y, z in p for x in xs]
    f = [(k * across + i, (k + 1) * across + i, (k + 1) * across + i + 1, k * across + i + 1) for k in range(len(p) - 1) for i in range(across - 1)]
    me = bpy.data.meshes.new("Typed sheet")
    me.from_pydata(v, [], f)
    lay = me.uv_layers.new(name="Sheet")
    grid = np.array([(0.5 - x / wide, (a - start) / HIGH) for a in along for x in xs], np.float32)             # read from +y: left is +x
    lay.data.foreach_set("uv", grid[np.array(f).ravel()].ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.materials.append(look())
    return bpy.data.objects.new("Furniture and fittings • Typed sheet", me)
