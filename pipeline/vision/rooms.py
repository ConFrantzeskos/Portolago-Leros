"""Finishes shared by the rooms: cream walls, painted dados, polished terrazzo tiles and opal globes.

Taken from what still stands. The naval hospital keeps its 25 cm terrazzo tiles, ochre dado, coffered cream ceilings and
opal globes. The school portico keeps its white and ochre tiles, and one military room its octagon tiles with black
squares. Chip sizes, colours and wear were matched by eye to photographs of those floors. The pictures themselves are
not used.
"""

import numpy as np

import materials as M

CREAM, CEILING, OCHRE, LINE = "eee8da", "f3efe5", "d9b48a", "8d4a33"


def wall(name, hexa=CREAM, rough=0.72, dado=0.0):
    """Lime wash or oil paint on a floated coat: nearly flat, with the faint clouds and brush marks of handwork."""
    t = M.Tree(name)
    c, at = M.srgb(hexa), t.place()
    wide, brush = t.noise(at, 0.55, 4, 0.55), None
    s = t.add("ShaderNodeMapping")
    s.inputs["Scale"].default_value = (9, 9, 1.1)
    t.link(at, s.inputs[0])
    brush = t.noise(s, 1.0, 4, 0.6)
    colour = t.mix(M.shade(c, 0.955), M.shade(c, 1.03), t.ramp(wide.outputs[0], 0.3, 0.7))
    colour = t.mix(colour, t.mix((0.988, 0.985, 0.98, 1), (1.008, 1.008, 1.008, 1), t.ramp(brush.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    b = t.shader(None, rough)
    t.links.new(colour, b.inputs["Base Color"])
    r = t.ramp(t.noise(at, 2.3, 5, 0.6).outputs[0], 0.2, 0.8)
    t.links.new(t.mix((rough - 0.05,) * 3 + (1,), (rough + 0.07,) * 3 + (1,), r), b.inputs["Roughness"])
    # The wall is trowelled by eye, so a low sun finds a slow wave in it; paint fills most of the sand.
    wave, skin = t.noise(at, 1.1, 3, 0.5), t.noise(at, 210, 3, 0.6)
    a = t.bump(wave.outputs[0], 0.35, 0.014)
    a = t.bump(brush.outputs[0], 0.05 + dado, 0.0012, a)
    t.link(t.bump(skin.outputs[0], 0.12, 0.0008, a), b.inputs["Normal"])
    return t.mat


def oil(name, hexa, rough=0.34):
    """The hard-wearing painted band along the foot of a wall."""
    return wall(name, hexa, rough, 0.15)


def cell(t, at, size, turn=0.0):
    """Tile coordinates: position within the tile from -0.5 to 0.5, and the tile's own random colour."""
    if turn:
        r = t.add("ShaderNodeVectorRotate")
        r.inputs["Angle"].default_value = turn
        t.link(at, r.inputs[0])
        at = r
    k = t.add("ShaderNodeVectorMath", operation="SCALE")
    k.inputs["Scale"].default_value = 1 / size
    t.link(at, k.inputs[0])
    flat = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    flat.inputs[1].default_value, flat.inputs[2].default_value = (1, 1, 0), (1000.0001, 1000.0001, 0)
    t.link(k, flat.inputs[0])
    whole, part = t.add("ShaderNodeVectorMath", operation="FLOOR"), t.add("ShaderNodeVectorMath", operation="FRACTION")
    t.link(flat, whole.inputs[0])
    t.link(flat, part.inputs[0])
    away = t.add("ShaderNodeVectorMath", operation="SUBTRACT")
    away.inputs[1].default_value = (0.5, 0.5, 0)
    t.link(part, away.inputs[0])
    fold = t.add("ShaderNodeVectorMath", operation="ABSOLUTE")
    t.link(away, fold.inputs[0])
    xy = t.add("ShaderNodeSeparateXYZ")
    t.link(fold, xy.inputs[0])
    chance = t.add("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    t.link(whole, chance.inputs["Vector"])
    return whole, xy, chance


def maths(t, kind, a, b=None):
    m = t.add("ShaderNodeMath", operation=kind)
    for v, s in ((a, m.inputs[0]), (b, m.inputs[1])):
        if hasattr(v, "is_output"):
            t.links.new(v, s)
        elif v is not None:
            s.default_value = v
    return m.outputs[0]


def grains(t, at, base, chips, chip):
    """Marble chips of uneven size in a cement ground, cut and polished flat."""
    v = t.add("ShaderNodeTexVoronoi", feature="F1")
    v.inputs["Scale"].default_value, v.inputs["Randomness"].default_value = 1 / chip, 1.0
    bend = t.noise(at, 1.6 / chip, 2)
    k = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    k.inputs[1].default_value = (chip * 0.75,) * 3
    t.links.new(bend.outputs["Color"], k.inputs[0])
    t.link(at, k.inputs[2])
    t.link(k, v.inputs["Vector"])
    pick = t.add("ShaderNodeSeparateColor")
    t.link(v, pick.inputs[0], "Color")
    r = t.add("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    e = r.color_ramp.elements
    e[0].color = M.srgb(chips[0])
    e[1].position, e[1].color = 1 / len(chips), M.srgb(chips[1 % len(chips)])
    for i, c in enumerate(chips[2:], 2):
        e.new(i / len(chips)).color = M.srgb(c)
    t.links.new(pick.outputs[0], r.inputs[0])
    size = maths(t, "MULTIPLY_ADD", pick.outputs[1], 0.42)
    size.node.inputs[2].default_value = 0.16
    inside = maths(t, "LESS_THAN", v.outputs["Distance"], size)
    fine = t.noise(at, 3.2 / chip, 2)
    ground = t.mix(M.shade(M.srgb(base), 0.90), M.shade(M.srgb(base), 1.12), fine.outputs[0])
    # Chips smaller than a pixel reach the denoiser as noise and come out as false marbling, so far off they melt into their mean.
    tint = np.array([M.srgb(c)[:3] for c in chips]).mean(0) * 0.45 + np.array(M.srgb(base)[:3]) * 0.55
    far = t.add("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    far.inputs["From Min"].default_value, far.inputs["From Max"].default_value = 180 * chip, 800 * chip
    t.links.new(t.add("ShaderNodeCameraData").outputs["View Distance"], far.inputs["Value"])
    return t.mix(t.mix(ground, r.outputs[0], inside), (*tint, 1), far.outputs["Result"])


def finish(t, at, colour, chance, gap, wear, rough, joint):
    """Joints, the slight tilt of each tile, and a polish worn uneven by feet."""
    s = t.shader(None, rough)
    tone = t.mix((0.93, 0.925, 0.91, 1), (1.05, 1.05, 1.05, 1), chance.outputs[0])
    colour = t.mix(colour, tone, 1.0, "MULTIPLY")
    stain = t.noise(at, 0.8, 4, 0.5)
    colour = t.mix(colour, (0.86, 0.82, 0.75, 1), t.ramp(stain.outputs[0], 0.52, 1.0), "MULTIPLY")
    t.links.new(t.mix(colour, M.srgb(joint), gap), s.inputs["Base Color"])
    trod = t.ramp(t.noise(at, 0.9, 2, 0.35).outputs[0], 0.15, 0.85)      # broad and soft: a detailed noise here reads as marbling
    polish = t.mix((rough,) * 3 + (1,), (rough + wear,) * 3 + (1,), trod)
    t.links.new(t.mix(polish, (0.9,) * 3 + (1,), gap), s.inputs["Roughness"])
    tilt = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    tilt.inputs[1].default_value, tilt.inputs[2].default_value = (0.011, 0.011, 0), (-0.0055, -0.0055, 0)
    t.links.new(chance.outputs["Color"], tilt.inputs[0])
    g, add = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeVectorMath", operation="ADD")
    t.links.new(g.outputs["Normal"], add.inputs[0])
    t.link(tilt, add.inputs[1])
    unit = t.add("ShaderNodeVectorMath", operation="NORMALIZE")
    t.link(add, unit.inputs[0])
    slow = t.noise(at, 3.0, 3, 0.5)
    a = t.bump(slow.outputs[0], 0.10, 0.004)
    t.links.new(unit.outputs[0], a.inputs["Normal"])
    t.link(t.bump(maths(t, "SUBTRACT", 1.0, gap), 0.6, 0.0012, a), s.inputs["Normal"])
    return t.mat


PALE = ("a89c86", ("efe6d2", "e2d6bd", "f4eee0", "cfc1a6", "8f8674", "e8dcc4"))
WARM = ("bca684", ("efe5cf", "e2d3b4", "d3bd97", "f4ecdc", "9c8a6e"))
OCHRES = ("bd9f74", ("d8bf98", "ccb086", "e6d5b4", "a88b61", "dcc6a0"))
WHITES = ("dcd5c4", ("f3efe4", "e9e2d1", "f7f3ea", "c9c0ac", "ece6d8"))
BLACKS = ("242428", ("55555a", "18181b", "3a3a3f", "77766f", "202024"))
REDS = ("8d4934", ("b06a4c", "7a3c2b", "c48a68", "96513a"))
GREENS = ("6f8268", ("a5b397", "566a52", "c8ceb8", "7f9176"))


def terrazzo(name, mix=PALE, size=0.25, chip=0.0085, rough=0.20, wear=0.07, joint="6f6656", gap=0.0030, turn=0.0):
    """Ground and polished terrazzo tiles, as on the floors of the naval hospital."""
    t = M.Tree(name)
    at = t.place()
    if not gap:
        # Tiles laid one by one, or a single poured piece: each separate piece has its own tone.
        g, chance = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
        t.links.new(g.outputs["Random Per Island"], chance.inputs["W"])
        return finish(t, at, grains(t, at, *mix, chip), chance, 0.0, wear, rough, joint)
    whole, xy, chance = cell(t, at, size, turn)
    edge = maths(t, "GREATER_THAN", maths(t, "MAXIMUM", xy.outputs[0], xy.outputs[1]), 0.5 - 0.5 * gap / size)
    return finish(t, at, grains(t, at, *mix, chip), chance, edge, wear, rough, joint)


def octagon(name, light="ded5c1", dark="2b2b2d", size=0.20, dot=0.21, rough=0.24):
    """Pale eight-sided cement tiles with small black squares between their corners."""
    t = M.Tree(name)
    at = t.place()
    whole, xy, chance = cell(t, at, size)
    reach = maths(t, "ADD", xy.outputs[0], xy.outputs[1])
    square = maths(t, "GREATER_THAN", reach, 1 - dot)
    line = maths(t, "LESS_THAN", maths(t, "ABSOLUTE", maths(t, "SUBTRACT", reach, 1 - dot)), 0.007)
    edge = maths(t, "MULTIPLY", maths(t, "GREATER_THAN", maths(t, "MAXIMUM", xy.outputs[0], xy.outputs[1]), 0.5 - 0.0008 / size), maths(t, "SUBTRACT", 1.0, square))
    fleck = t.noise(at, 150, 3)
    pale = t.mix(M.shade(M.srgb(light), 0.95), M.shade(M.srgb(light), 1.05), fleck.outputs[0])
    return finish(t, at, t.mix(pale, M.srgb(dark), square), chance, maths(t, "MAXIMUM", edge, line), 0.18, rough, "7d7566")


def glazed(name, hexa="f1ecdd", size=0.15, rough=0.10):
    """White-glazed wall tiles, for dairies, bakers and barbers. The joints follow whichever way the wall faces."""
    t = M.Tree(name)
    at = t.place()
    part = t.add("ShaderNodeSeparateXYZ")
    t.link(at, part.inputs[0])
    g, side = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeSeparateXYZ")
    t.links.new(g.outputs["Normal"], side.inputs[0])
    facing = maths(t, "GREATER_THAN", maths(t, "ABSOLUTE", side.outputs[0]), maths(t, "ABSOLUTE", side.outputs[1]))
    along = t.add("ShaderNodeMix", data_type="FLOAT")
    t.links.new(facing, along.inputs[0])
    t.links.new(part.outputs[0], along.inputs[2])
    t.links.new(part.outputs[1], along.inputs[3])
    flat = t.add("ShaderNodeCombineXYZ")
    t.links.new(along.outputs[0], flat.inputs[0])
    t.links.new(part.outputs[2], flat.inputs[1])
    whole, xy, chance = cell(t, flat, size)
    edge = maths(t, "GREATER_THAN", maths(t, "MAXIMUM", xy.outputs[0], xy.outputs[1]), 0.5 - 0.001 / size)
    c = M.srgb(hexa)
    s = t.shader(None, rough)
    t.links.new(t.mix(t.mix(M.shade(c, 0.94), M.shade(c, 1.03), chance.outputs[0]), M.srgb("b9b09c"), edge), s.inputs["Base Color"])
    n = t.noise(at, 14, 3)
    t.link(t.bump(maths(t, "SUBTRACT", 1.0, edge), 0.5, 0.001, t.bump(n.outputs[0], 0.10, 0.003)), s.inputs["Normal"])
    return t.mat


def opal(name, day=1.1, hexa="fbf3e2"):
    """An opal glass globe with its lamp on. By day it only reads as lit; it adds almost nothing to the room."""
    t = M.Tree(name)
    s = t.shader(M.srgb(hexa), 0.12)
    # The lamp stands in the middle, so the glass is brighter where it is seen square on.
    f = t.add("ShaderNodeLayerWeight")
    f.inputs[0].default_value = 0.35
    k = maths(t, "MULTIPLY_ADD", f.outputs["Facing"], -0.45 * day)
    k.node.inputs[2].default_value = day
    s.inputs["Emission Color"].default_value = (1.0, 0.90, 0.72, 1)
    t.links.new(k, s.inputs["Emission Strength"])
    return t.mat


def veneer(name, hexa="a9825a", rough=0.22, lying=False):
    """French-polished joinery: straight figured grain under a thin gloss. lying turns the grain along the counter."""
    t = M.Tree(name)
    c, at = M.srgb(hexa), t.place()
    s = t.add("ShaderNodeMapping")
    s.inputs["Scale"].default_value = (1.0, 22, 22) if lying else (22, 22, 1.0)
    t.link(at, s.inputs[0])
    if not lying:
        # On a table top or a shelf the grain runs along the piece, not down through it.
        flat, face = t.add("ShaderNodeMapping"), t.add("ShaderNodeSeparateXYZ")
        flat.inputs["Scale"].default_value = (1.0, 22, 22)
        t.link(at, flat.inputs[0])
        t.links.new(t.add("ShaderNodeNewGeometry").outputs["True Normal"], face.inputs[0])
        pick = t.add("ShaderNodeMix", data_type="VECTOR")
        t.links.new(maths(t, "GREATER_THAN", maths(t, "ABSOLUTE", face.outputs[2]), 0.7), pick.inputs[0])
        t.links.new(s.outputs[0], pick.inputs[4])
        t.links.new(flat.outputs[0], pick.inputs[5])
        s = t.add("ShaderNodeVectorMath", operation="ADD")
        t.links.new(pick.outputs[1], s.inputs[0])
    # No tree grows quite straight: the figure wanders a centimetre or two over the length of a board.
    bent = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    bent.inputs[1].default_value = (0.55,) * 3
    t.links.new(t.noise(at, 1.7, 2).outputs["Color"], bent.inputs[0])
    t.link(s, bent.inputs[2])
    n, rings, pores = t.noise(bent, 1.6, 5, 0.6), t.noise(bent, 11.0, 3, 0.6), t.noise(bent, 96.0, 1, 0.5)
    colour = t.mix(M.shade(c, 0.80), M.shade(c, 1.12), t.ramp(n.outputs[0], 0.3, 0.7))
    colour = t.mix(colour, t.mix((0.80, 0.77, 0.73, 1), (1.10, 1.10, 1.10, 1), t.ramp(rings.outputs[0], 0.32, 0.66)), 1.0, "MULTIPLY")          # the year's growth, two to four millimetres
    dark = t.ramp(pores.outputs[0], 0.60, 0.74)
    colour = t.mix(colour, t.mix(colour, (0.42, 0.36, 0.30, 1), 1.0, "MULTIPLY"), dark)                                                       # open pores: dashes a centimetre long
    b = t.shader(None, rough)
    t.links.new(colour, b.inputs["Base Color"])
    t.link(t.bump(pores.outputs[0], -0.10, 0.0003, t.bump(t.noise(at, 6, 2).outputs[0], 0.05, 0.002)), b.inputs["Normal"])
    return t.mat


def marble(name, hexa="ece8df", vein="9b9a97", rough=0.12):
    """A polished slab with soft grey veins."""
    t = M.Tree(name)
    at = t.place()
    warp = t.noise(at, 1.8, 6, 0.6)
    k = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    k.inputs[1].default_value = (0.8,) * 3
    t.links.new(warp.outputs["Color"], k.inputs[0])
    t.link(at, k.inputs[2])
    n = t.noise(k, 2.6, 8, 0.6)
    thin = maths(t, "ABSOLUTE", maths(t, "SUBTRACT", n.outputs[0], 0.5))
    colour = t.mix(M.srgb(vein), M.srgb(hexa), t.ramp(thin, -0.03, 0.05))
    s = t.shader(None, rough)
    t.links.new(colour, s.inputs["Base Color"])
    return t.mat


def basket(slab, shape, z, white, ochre, size=0.25, axis="y", origin=(0.0, 0.0), thick=0.006):
    """The floor of the school portico: white bands a tile wide, and between them strips three tiles wide in which ochre
    tiles step to and fro. Read from a photograph of the floor as it stands. slab is a body's slab function."""
    from shapely.geometry import box
    from shapely.ops import unary_union
    x0, y0, x1, y1 = shape.bounds
    u0, v0, u1, v1 = (x0 - origin[0], y0 - origin[1], x1 - origin[0], y1 - origin[1]) if axis == "y" else (y0 - origin[1], x0 - origin[0], y1 - origin[1], x1 - origin[0])
    rows = ("..O", "OOO", "...", "OOO", "..O", "...", "O..", "OOO", "...", "OOO", "O..", "...")
    marks = []
    for i in range(int(u0 // size) - 1, int(u1 // size) + 2):
        strip, col = divmod(i, 4)
        if col == 0:
            continue
        for j in range(int(v0 // size) - 1, int(v1 // size) + 2):
            if rows[(j + 6 * (strip % 2)) % 12][col - 1] == "O":
                a, b = i * size, j * size
                q = (a, b, a + size, b + size) if axis == "y" else (b, a, b + size, a + size)
                marks.append(box(q[0] + origin[0], q[1] + origin[1], q[2] + origin[0], q[3] + origin[1]))
    dark = unary_union(marks).intersection(shape)
    slab(shape.difference(dark), z - thick, z, white)
    slab(dark, z - thick, z, ochre)
