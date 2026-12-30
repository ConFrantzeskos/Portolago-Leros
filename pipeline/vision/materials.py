"""Surface materials for the buildings as designed: clean, new and physically plausible."""

from pathlib import Path

import bpy
import numpy as np

ASSETS = Path(__file__).resolve().parents[2] / "work" / "vision" / "assets"
SIZE = dict(broken_wall=3.0, white_stucco_02=1.8, stadium_limestone_gravel_floor=2.0, sandy_gravel=2.1, tarred_gravel=2.2, terrazzo_tiles=2.0,
            sandstone_blocks_08=3.0, white_sandstone_blocks_02=2.0, marble_01=1.5, granite_tile=2.25, wood_table_001=1.5,
            plastered_wall_04=3.2, clean_pebbles=2.0, coast_sand_rocks_02=15.0, aerial_grass_rock=15.0, rocky_gravel=1.81,
            precast_stone_paving=2.2, gravel_concrete=2.12, gravel_concrete_02=2.0, gravel_concrete_04=2.0, granular_concrete=2.4, brushed_concrete_2=2.5, hessian_230=0.27, brown_mud_dry=1.3)
MEAN = {}


def srgb(text):
    c = [int(text[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


class Tree:
    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nodes, self.links = self.mat.node_tree.nodes, self.mat.node_tree.links
        self.nodes.clear()
        self.out = self.add("ShaderNodeOutputMaterial")

    def add(self, kind, **values):
        n = self.nodes.new(kind)
        for k, v in values.items():
            if hasattr(n, k):
                setattr(n, k, v)
            else:
                n.inputs[k.replace("_", " ")].default_value = v
        return n

    def link(self, a, b, out=0):
        self.links.new(a.outputs[out] if hasattr(a, "outputs") else a, b)

    def shader(self, colour, rough=0.6, **values):
        b = self.add("ShaderNodeBsdfPrincipled", **values)
        b.inputs["Roughness"].default_value = rough
        if colour is not None:
            b.inputs["Base Color"].default_value = colour
        self.link(b, self.out.inputs[0])
        return b

    def place(self, scale=1.0):
        """Building metres: every building is modelled in the coordinates of its own sheets."""
        g = self.add("ShaderNodeTexCoord")
        m = self.add("ShaderNodeVectorMath", operation="SCALE")
        m.inputs["Scale"].default_value = scale
        self.link(g, m.inputs[0], "Object")
        return m

    def scan(self, name, size=None, turn=0.0, shift=(0, 0, 0), blend=0.18):
        """Lay a scanned surface on every face at its true size. Returns colour, roughness and height sockets."""
        size = size or SIZE[name]
        at = self.add("ShaderNodeTexCoord")
        m = self.add("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (1 / size,) * 3
        # Turned about the upright axis only. The picture is thrown on to each face straight along x, y or z, so a turn about
        # any other axis would not turn it but shear it, by half as much again or more.
        m.inputs["Rotation"].default_value = (0, 0, turn)
        m.inputs["Location"].default_value = shift
        self.link(at, m.inputs[0], "Object")
        out = []
        for key in ("diff", "rough", "disp"):
            f = next((ASSETS / name).glob(key + ".*"))
            im = bpy.data.images.load(str(f), check_existing=True)
            im.colorspace_settings.name = "sRGB" if key == "diff" else "Non-Color"
            t = self.add("ShaderNodeTexImage", projection="BOX", projection_blend=blend, interpolation="Cubic")
            t.image = im
            self.link(m, t.inputs[0])
            out.append(t.outputs[0])
        return out

    def tinted(self, name, colour, keep, socket):
        """Give a scan a new average colour, keeping its own variation to a set degree."""
        if name not in MEAN:
            im = bpy.data.images.load(str(next((ASSETS / name).glob("diff.*"))))
            im.scale(64, 64)
            c = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]
            MEAN[name] = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).mean(0)
            bpy.data.images.remove(im)
        d = self.add("ShaderNodeVectorMath", operation="DIVIDE")
        d.inputs[1].default_value = tuple(MEAN[name])
        self.links.new(socket, d.inputs[0])
        out = d.outputs[0]
        if MEAN[name][0] > 1.9 * MEAN[name][2]:
            # In a brown scan a grey stone holds more blue than the average does. Divided by that average it would come out
            # blue, so what is cooler than the average keeps its light and dark and gives up most of its difference in hue.
            part, over = self.add("ShaderNodeSeparateColor"), self.add("ShaderNodeMath", operation="SUBTRACT")
            self.links.new(out, part.inputs[0])
            self.links.new(part.outputs["Blue"], over.inputs[0])
            self.links.new(part.outputs["Red"], over.inputs[1])
            even = self.add("ShaderNodeRGBToBW")
            self.links.new(out, even.inputs[0])
            out = self.mix(out, self.mix(out, even.outputs[0], 0.75), self.ramp(over.outputs[0], 0.0, 0.6))
        if keep > 1:
            # Above 1 the scan's own light and dark are pushed further apart.
            grey, g = self.add("ShaderNodeRGBToBW"), self.add("ShaderNodeMath", operation="POWER")
            g.inputs[1].default_value, keep = keep, 0.85
            self.links.new(out, grey.inputs[0])
            self.link(grey, g.inputs[0])
            lift = self.add("ShaderNodeMath", operation="MINIMUM")
            lift.inputs[1].default_value = 1.7
            self.link(g, lift.inputs[0])
            out = lift.outputs[0]
        return self.mix(colour, self.mix((1, 1, 1, 1), out, keep), 1.0, "MULTIPLY")

    def noise(self, where, scale, detail=4, rough=0.55):
        n = self.add("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        n.inputs["Roughness"].default_value = rough
        self.link(where, n.inputs["Vector"])
        return n

    def mix(self, a, b, fac, blend="MIX"):
        """Mix two colours or sockets by a number or a socket."""
        m = self.add("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for value, socket in ((fac, m.inputs[0]), (a, m.inputs[6]), (b, m.inputs[7])):
            if hasattr(value, "is_output"):
                self.links.new(value, socket)
            else:
                socket.default_value = value
        return m.outputs[2]

    def ramp(self, socket, lo, hi):
        r = self.add("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = lo, hi
        self.links.new(socket, r.inputs[0])
        return r.outputs[0]

    def bump(self, height, strength, distance, base=None):
        b = self.add("ShaderNodeBump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, distance
        self.links.new(height, b.inputs["Height"])
        if base:
            self.link(base, b.inputs["Normal"], "Normal")
        return b


def shade(c, k):
    return (c[0] * k, c[1] * k, c[2] * k, 1.0)


STONE = {"pale": ("pale.jpg", 2.297, 0.244), "dark": ("dark.jpg", 2.109, 0.103)}   # sheets woven from photographed marble (stone/weave.py): width in metres, mean light


def marble(name, tones=("e4e1da",), rough=0.16, sheet="pale", keep=0.9, wear=0.4):
    """Polished marble from a photograph of real slabs. One tone keeps the stone's own light and dark round that colour; several tones, from the
    darkest seam to the palest vein, colour it afresh along its own drawing. keep is how much of the stone's contrast stays, wear how far the
    polish has gone dull in the softer parts. Every slab is cut from another part of the block."""
    t = Tree(name)
    file, wide, mean = STONE[sheet]
    at, g = t.add("ShaderNodeTexCoord"), t.add("ShaderNodeNewGeometry")
    pick, own = t.add("ShaderNodeTexWhiteNoise", noise_dimensions="1D"), t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    t.links.new(g.outputs["Random Per Island"], pick.inputs["W"])
    own.inputs[1].default_value = (wide,) * 3
    t.link(pick, own.inputs[0], "Color")
    t.link(at, own.inputs[2], "Object")
    m = t.add("ShaderNodeMapping")
    m.inputs["Scale"].default_value = (1 / wide,) * 3
    t.link(own, m.inputs[0])
    im = bpy.data.images.load(str(Path(__file__).resolve().parent / "stone" / file), check_existing=True)
    f = t.add("ShaderNodeTexImage", projection="BOX", projection_blend=0.02, interpolation="Cubic")
    f.image = im
    t.link(m, f.inputs[0])
    grey = t.add("ShaderNodeRGBToBW")
    t.link(f, grey.inputs[0])
    if len(tones) == 1:
        d = t.add("ShaderNodeVectorMath", operation="DIVIDE")
        d.inputs[1].default_value = (mean,) * 3
        t.links.new(t.mix(f.outputs[0], grey.outputs[0], 0.45), d.inputs[0])
        colour = t.mix(srgb(tones[0]), t.mix((1, 1, 1, 1), d.outputs[0], keep), 1.0, "MULTIPLY")
    else:
        r = t.add("ShaderNodeValToRGB")
        lo, hi = (0.030, 0.36) if sheet == "dark" else (0.13, 0.42)
        r.color_ramp.interpolation = "B_SPLINE"
        while len(r.color_ramp.elements) < len(tones):
            r.color_ramp.elements.new(0.5)
        for k, (e, c) in enumerate(zip(r.color_ramp.elements, tones)):
            e.position, e.color = (k / (len(tones) - 1)) ** 1.6, srgb(c)
        t.links.new(t.ramp(grey.outputs[0], lo, hi), r.inputs[0])
        colour = r.outputs[0]
    s = t.shader(None, rough)
    t.links.new(colour, s.inputs["Base Color"])
    dull = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    dull.inputs[1].default_value, dull.inputs[2].default_value = rough * wear * 2, rough * (1 - wear * 0.5)
    t.link(t.noise(own, 7.0, 5, 0.6), dull.inputs[0])
    t.link(dull, s.inputs["Roughness"])
    return t.mat


AGE = 0.35   # how far rain and dust have marked the walls: 0 on the day they were washed, 1 after some twenty winters


def plaster(name, hexa, rough=0.9, grain=1.0, dust=0.45):
    """Fresh lime render: scanned relief, a trowelled hand and a little dust near the ground."""
    t = Tree(name)
    c, at = srgb(hexa), t.place()
    diff, _, disp = t.scan("white_stucco_02")
    colour = t.tinted("white_stucco_02", c, 0.42, diff)
    wide, trowel = t.noise(at, 0.45, 5), t.noise(at, 5.5, 5, 0.6)
    colour = t.mix(colour, t.mix((0.90, 0.89, 0.87, 1), (1.05, 1.05, 1.045, 1), t.ramp(wide.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    if dust:
        part = t.add("ShaderNodeSeparateXYZ")
        t.link(at, part.inputs[0])
        k = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        k.inputs[1].default_value, k.inputs[2].default_value = 0.55, 0.0
        t.links.new(trowel.outputs[0], k.inputs[0])
        low = t.add("ShaderNodeMath", operation="ADD")
        t.link(part, low.inputs[0], "Z")
        t.link(k, low.inputs[1])
        near = t.ramp(low.outputs[0], 1.75, 0.75)
        m = t.add("ShaderNodeMath", operation="MULTIPLY")
        t.links.new(near, m.inputs[0])
        m.inputs[1].default_value = dust * (0.18 + 0.32 * AGE)
        colour = t.mix(colour, srgb("c2ad88"), m.outputs[0])
        # Faint runs where rain follows the wall.
        s = t.add("ShaderNodeMapping")
        s.inputs["Scale"].default_value = (5.0, 5.0, 0.16)
        t.link(at, s.inputs[0])
        run = t.noise(s, 1.0, 4, 0.6)
        colour = t.mix(colour, (0.72, 0.69, 0.63, 1), t.ramp(run.outputs[0], 0.58, 0.58 + 0.62 / AGE), "MULTIPLY")
        # Dust washed down by rain, in narrow streaks of different lengths.
        s = t.add("ShaderNodeMapping")
        s.inputs["Scale"].default_value = (17.0, 17.0, 0.35)
        t.link(at, s.inputs[0])
        thin = t.noise(s, 1.0, 5, 0.65)
        colour = t.mix(colour, (0.66, 0.63, 0.57, 1), t.ramp(thin.outputs[0], 0.57, 0.57 + 0.82 / AGE), "MULTIPLY")
        # Lime wash dries unevenly: each day's work ends in a faint tide line, and hands and rain mottle it.
        blot = t.noise(at, 1.9, 6, 0.68)
        colour = t.mix(colour, (0.86, 0.845, 0.81, 1), t.ramp(blot.outputs[0], 0.50, 0.50 + 0.28 / AGE ** 0.5), "MULTIPLY")
    s = t.shader(None, rough)
    t.links.new(colour, s.inputs["Base Color"])
    # No wall built by hand is flat: a slow wave, the float marks, then the sand itself.
    wave = t.noise(at, 0.9, 3, 0.5)
    a = t.bump(trowel.outputs[0], 0.28 * grain, 0.010, t.bump(wave.outputs[0], 0.55 * grain, 0.035))
    t.link(t.bump(disp, 0.55 * grain, 0.006, a), s.inputs["Normal"])
    return t.mat


def surface(name, scan, hexa=None, keep=0.8, relief=0.8, height=0.008, size=None, dust=None, rough=None, turn=0.0):
    """A scanned ground or paving surface. A second copy at another angle hides the repeat."""
    t = Tree(name)
    at = t.place()
    one, two = t.scan(scan, size, turn), t.scan(scan, (size or SIZE[scan]) * 1.37, turn + 0.35, (0.37, 0.61, 0.2))
    pick = t.ramp(t.noise(at, 0.35, 4, 0.6).outputs[0], 0.44, 0.56)
    if turn is None or scan in ("marble_01", "granite_tile", "sandstone_blocks_08", "precast_stone_paving", "wood_table_001"):
        diff, ro, disp = one
    else:
        diff, ro, disp = (t.mix(a, b, pick) for a, b in zip(one, two))
    colour = t.tinted(scan, srgb(hexa), keep, diff) if hexa else diff
    if dust:
        n = t.noise(at, 0.5, 6, 0.65)
        colour = t.mix(colour, srgb(dust), t.ramp(n.outputs[0], 0.45, 1.0))
    wide = t.noise(at, 0.12, 5, 0.6)
    colour = t.mix(colour, t.mix((0.86, 0.85, 0.83, 1), (1.08, 1.08, 1.08, 1), t.ramp(wide.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    s = t.shader(None, rough or 0.9)
    t.links.new(colour, s.inputs["Base Color"])
    if rough is None:
        t.links.new(ro, s.inputs["Roughness"])
    t.link(t.bump(disp, relief, height), s.inputs["Normal"])
    return t.mat


def cast(mat, spread=0.13, stains=0.5):
    """Cement laid bay by bay: each bay, being a piece of its own, gets its own tone, and water has left wide soft stains across them. mat is a surface()."""
    t = Tree.__new__(Tree)
    t.mat, t.nodes, t.links = mat, mat.node_tree.nodes, mat.node_tree.links
    s = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    was, g, at = s.links[0].from_socket, t.add("ShaderNodeNewGeometry"), t.place()
    lo, hi = 1 - spread, 1 + spread
    tone = t.mix(was, t.mix((lo, lo * 0.99, lo * 0.97, 1), (hi, hi, hi * 1.01, 1), g.outputs["Random Per Island"]), 1.0, "MULTIPLY")
    wet, spot = t.noise(at, 0.16, 6, 0.62), t.noise(at, 0.9, 6, 0.7)
    tone = t.mix(tone, t.mix((0.80, 0.78, 0.74, 1), (1.05, 1.05, 1.05, 1), t.ramp(wet.outputs[0], 0.36, 0.60)), stains, "MULTIPLY")
    t.links.new(t.mix(tone, t.mix((0.72, 0.69, 0.64, 1), (1, 1, 1, 1), t.ramp(spot.outputs[0], 0.27, 0.37)), stains, "MULTIPLY"), s)
    return mat


def roofing(name, hexa="877f70", scan="sandy_gravel", lift=4.2, wide=2.6):
    """A flat roof of cement screed after a few summers. The air photograph of 1940 shows the roofs of the town as dark as its streets, blotched, and no two alike.

    It was laid by the lift, so each strip has its own tone. Rain stood in the hollows and left rims. Leaks were stopped with bitumen, and now and then with lime."""
    m, t = surface(name, scan, hexa, 0.6, 0.5, 0.004), Tree.__new__(Tree)
    t.mat, t.nodes, t.links = m, m.node_tree.nodes, m.node_tree.links
    s = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    colour = s.inputs["Base Color"].links[0].from_socket
    who = t.add("ShaderNodeObjectInfo").outputs["Random"]
    at = t.place()
    op = lambda kind, x, y: (lambda n: ([t.links.new(v, n.inputs[i]) if hasattr(v, "is_output") else setattr(n.inputs[i], "default_value", v) for i, v in enumerate((x, y))], n.outputs[0])[1])(t.add("ShaderNodeMath", operation=kind))
    # Strips, staggered from row to row
    part = t.add("ShaderNodeSeparateXYZ")
    t.link(at, part.inputs[0])
    row = op("FLOOR", op("DIVIDE", part.outputs["Y"], wide), 0.0)
    cell = op("FLOOR", op("ADD", op("DIVIDE", part.outputs["X"], lift), op("MULTIPLY", row, 0.37)), 0.0)
    where = t.add("ShaderNodeCombineXYZ")
    for v, i in ((row, 0), (cell, 1), (op("MULTIPLY", who, 91.0), 2)):
        t.links.new(v, where.inputs[i])
    tone = t.add("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    t.link(where, tone.inputs["Vector"])
    colour = t.mix(colour, t.mix((0.86, 0.855, 0.85, 1), (1.09, 1.085, 1.07, 1), tone.outputs["Value"]), 1.0, "MULTIPLY")
    colour = t.mix(colour, t.mix((0.80, 0.80, 0.80, 1), (1.12, 1.11, 1.09, 1), who), 1.0, "MULTIPLY")
    # Hollows where water stood: dark silt inside, a pale rim of lime
    pond = t.noise(at, 0.42, 4, 0.55).outputs[0]
    colour = t.mix(colour, (0.70, 0.685, 0.66, 1), op("MULTIPLY", t.ramp(pond, 0.53, 0.68), 0.55), "MULTIPLY")
    rim = op("MULTIPLY", t.ramp(pond, 0.515, 0.535), t.ramp(pond, 0.560, 0.540))
    colour = t.mix(colour, (1.20, 1.18, 1.13, 1), op("MULTIPLY", rim, 0.25), "MULTIPLY")
    # Repairs
    patch = t.add("ShaderNodeTexVoronoi", feature="F1", distance="CHEBYCHEV")
    patch.inputs["Scale"].default_value = 0.55
    bent = t.add("ShaderNodeVectorMath", operation="ADD")
    t.link(at, bent.inputs[0])
    t.links.new(t.mix((0, 0, 0, 1), t.noise(at, 1.6, 4, 0.6).outputs[1], 0.35), bent.inputs[1])
    t.link(bent, patch.inputs["Vector"])
    lot = t.add("ShaderNodeSeparateColor")
    t.links.new(patch.outputs["Color"], lot.inputs[0])
    inside = t.ramp(patch.outputs["Distance"], 0.31, 0.29)
    bitumen = op("MULTIPLY", inside, t.ramp(lot.outputs["Red"], 0.955, 0.960))
    lime = op("MULTIPLY", inside, t.ramp(lot.outputs["Green"], 0.970, 0.975))
    colour = t.mix(colour, srgb("4a4640"), op("MULTIPLY", bitumen, 0.50))
    colour = t.mix(colour, srgb("bdb5a4"), op("MULTIPLY", lime, 0.35))
    t.links.new(colour, s.inputs["Base Color"])
    return m


def paint(name, hexa, rough=0.38, metal=0.0):
    t = Tree(name)
    c, at = srgb(hexa), t.place()
    s = t.shader(c, rough, Metallic=metal)
    n = t.noise(at, 45, 3)
    t.links.new(t.mix(shade(c, 0.93), shade(c, 1.05), n.outputs[0]), s.inputs["Base Color"])
    t.link(t.bump(n.outputs[0], 0.08, 0.001), s.inputs["Normal"])
    return t.mat


def stone(name, hexa, dark, rough=0.86, scale=1.0):
    """Limestone, with each separate block in a slightly different tone."""
    t = Tree(name)
    a, b, at = srgb(hexa), srgb(dark), t.place(scale)
    g = t.add("ShaderNodeNewGeometry")
    n, f = t.noise(at, 5, 8, 0.65), t.noise(at, 70, 6, 0.7)
    s = t.shader(None, rough)
    tone = t.mix(a, b, t.ramp(g.outputs["Random Per Island"], -0.2, 1.5))
    tone = t.mix(tone, shade(b, 0.75), t.ramp(n.outputs[0], 0.52, 0.86))
    t.links.new(tone, s.inputs["Base Color"])
    t.link(t.bump(f.outputs[0], 0.5, 0.004, t.bump(n.outputs[0], 0.6, 0.02)), s.inputs["Normal"])
    return t.mat


def rubble(name="Rubble wall", hexes=("a6977d", "8f8069", "b9ab90", "776a58", "9c8466", "665a4b"), mortar="cbbfa7", size=0.21, kind="wide_rubble"):
    """Real masonry: a scanned wall, widened by quilt.py so that it does not repeat, in the colours of this stone and this mortar. kind
    "wide_rubble" is field stone in mortar brought nearly flush, "wide_incerta" is split stone fitted together, with sunk joints. size is
    the breadth of a common stone in metres. The picture runs along each wall, whichever way the wall faces."""
    if not (ASSETS / kind).exists():
        raise SystemExit(f"{kind} is missing. Run fetch.py again: it now makes two wide sheets of masonry.")
    t = Tree(name)
    at = t.place()
    # Along the wall, and up. The way along is the level line in the face itself.
    geo, turn = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT")
    t.links.new(geo.outputs["True Normal"], turn.inputs[0])
    n = t.add("ShaderNodeSeparateXYZ")
    t.links.new(turn.outputs[0], n.inputs[0])
    level = t.add("ShaderNodeCombineXYZ")
    minus = t.add("ShaderNodeMath", operation="MULTIPLY")
    minus.inputs[1].default_value = -1.0
    t.links.new(n.outputs["Y"], minus.inputs[0])
    t.links.new(minus.outputs[0], level.inputs["X"])
    t.links.new(n.outputs["X"], level.inputs["Y"])
    unit, along = t.add("ShaderNodeVectorMath", operation="NORMALIZE"), t.add("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    t.links.new(level.outputs[0], unit.inputs[0])
    t.links.new(unit.outputs[0], along.inputs[0])
    t.link(at, along.inputs[1])
    xyz, wall = t.add("ShaderNodeSeparateXYZ"), t.add("ShaderNodeCombineXYZ")
    t.link(at, xyz.inputs[0])
    # On a curved wall that direction turns with every facet, so there kit.py writes down how far along the wall each corner lies.
    laid, part, curved = t.add("ShaderNodeAttribute", attribute_name="laid"), t.add("ShaderNodeSeparateXYZ"), t.add("ShaderNodeMix", data_type="FLOAT")
    t.links.new(laid.outputs["Vector"], part.inputs[0])
    t.links.new(part.outputs["Z"], curved.inputs[0])
    t.links.new(along.outputs["Value"], curved.inputs[2])
    t.links.new(part.outputs["X"], curved.inputs[3])
    t.links.new(curved.outputs[0], wall.inputs["X"])
    t.links.new(xyz.outputs["Z"], wall.inputs["Y"])
    steep, lying = t.add("ShaderNodeMath", operation="ABSOLUTE"), t.add("ShaderNodeMath", operation="GREATER_THAN")
    t.links.new(n.outputs["Z"], steep.inputs[0])
    t.links.new(steep.outputs[0], lying.inputs[0])
    lying.inputs[1].default_value = 0.75
    where = t.add("ShaderNodeMix", data_type="VECTOR")
    t.links.new(lying.outputs[0], where.inputs["Factor"])
    vectors = [s for s in where.inputs if s.type == "VECTOR"]
    t.links.new(wall.outputs[0], vectors[-2])
    t.link(at, vectors[-1])
    fit = t.add("ShaderNodeMapping")
    fit.inputs["Scale"].default_value = (0.24 / size / 4.0,) * 3
    t.links.new(next(s for s in where.outputs if s.type == "VECTOR"), fit.inputs[0])
    out = []
    for key in ("diff", "rough", "disp"):
        im = bpy.data.images.load(str(next((ASSETS / kind).glob(key + ".*"))), check_existing=True)
        im.colorspace_settings.name = "sRGB" if key == "diff" else "Non-Color"
        pic = t.add("ShaderNodeTexImage", interpolation="Cubic")
        pic.image = im
        t.links.new(fit.outputs[0], pic.inputs[0])
        out.append(pic.outputs[0])
    diff, ro, disp = out
    mean = np.mean([srgb(h)[:3] for h in hexes], axis=0) * 0.72 + np.array(srgb(mortar)[:3]) * 0.28
    colour = t.tinted(kind, (*mean, 1.0), 0.95 if kind == "wide_rubble" else 0.42, diff)
    # Damp and dust: darker and greener low down in patches, paler where the rain has washed.
    wide = t.noise(at, 0.45, 6, 0.62)
    colour = t.mix(colour, t.mix((0.80, 0.79, 0.75, 1), (1.10, 1.09, 1.07, 1), t.ramp(wide.outputs[0], 0.32, 0.68)), 1.0, "MULTIPLY")
    s = t.shader(None, 0.9)
    t.links.new(colour, s.inputs["Base Color"])
    t.links.new(ro, s.inputs["Roughness"])
    fine = t.noise(at, 90, 5, 0.7)
    t.link(t.bump(fine.outputs[0], 0.35, 0.002, t.bump(disp, 1.0, 0.035 * size / 0.24)), s.inputs["Normal"])
    return t.mat


def harbour(name, hexa, dark, sea=-0.4, rough=0.86):
    """Cement and stone that stand in the sea: run-off stains down the face, a dark damp band above the water and weed at the waterline."""
    t = Tree(name)
    a, b, at = srgb(hexa), srgb(dark), t.place()
    where, part = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeSeparateXYZ")
    t.link(where, part.inputs[0], "Position")
    broad, patch, fine = t.noise(at, 0.9, 5, 0.6), t.noise(at, 5, 8, 0.65), t.noise(at, 70, 6, 0.7)
    long = t.add("ShaderNodeMapping")
    long.inputs["Scale"].default_value = (3.2, 3.2, 0.22)
    t.link(at, long.inputs[0])
    runs = t.noise(long, 1.6, 6, 0.62)
    tone = t.mix(a, b, t.ramp(broad.outputs[0], 0.30, 0.72))
    tone = t.mix(tone, shade(b, 0.78), t.ramp(patch.outputs[0], 0.52, 0.86))
    tone = t.mix(tone, shade(b, 0.55), t.mix((0, 0, 0, 1), (0.6, 0.6, 0.6, 1), t.ramp(runs.outputs[0], 0.50, 0.74)))
    def band(top, soft):
        """1 below a wandering line `top` metres above the sea, 0 above it."""
        line = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        line.inputs[1].default_value = -0.45
        t.link(runs, line.inputs[0])
        t.link(part, line.inputs[2], "Z")
        return t.ramp(line.outputs[0], sea + top - 0.22 + soft, sea + top - 0.22 - soft)
    wet = band(0.42, 0.07)
    tone = t.mix(tone, t.mix(tone, (0.34, 0.31, 0.25, 1), 1.0, "MULTIPLY"), wet)
    tone = t.mix(tone, (0.030, 0.034, 0.014, 1), band(0.16, 0.05))
    s = t.shader(None, rough)
    t.links.new(tone, s.inputs["Base Color"])
    shine = t.add("ShaderNodeMapRange")
    shine.inputs["To Min"].default_value, shine.inputs["To Max"].default_value = rough, 0.38
    t.links.new(wet, shine.inputs[0])
    t.link(shine, s.inputs["Roughness"])
    t.link(t.bump(fine.outputs[0], 0.5, 0.004, t.bump(patch.outputs[0], 0.6, 0.015)), s.inputs["Normal"])
    return t.mat


def tiles(name, one, two, size=0.20, rough=0.32, grout="8d867a", plain=False, turn=0.0):
    """Square cement tiles, laid in two colours, with grout joints.

    Each was pressed and set down by hand, so each takes the light a little differently: it leans by up to a third of a degree, it is a shade
    more or less polished, and feet and the mop have worn the floor in patches. One gives itself away as drawn when all shine alike."""
    t = Tree(name)
    at = t.place()
    if turn:
        r = t.add("ShaderNodeVectorRotate")
        r.inputs["Angle"].default_value = turn
        t.link(at, r.inputs[0])
        at = r
    k = t.add("ShaderNodeTexChecker")
    k.inputs["Scale"].default_value = 1 / size
    k.inputs["Color1"].default_value, k.inputs["Color2"].default_value = srgb(one), srgb(one if plain else two)
    flat = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    flat.inputs[1].default_value, flat.inputs[2].default_value = (1, 1, 0), (0.0001, 0.0001, 0.05)
    t.link(at, flat.inputs[0])
    t.link(flat, k.inputs["Vector"])
    b = t.add("ShaderNodeTexBrick", offset=0.0, squash=1.0)
    for key, v in (("Scale", 1.0), ("Mortar Size", 0.0016), ("Mortar Smooth", 0.3), ("Brick Width", size), ("Row Height", size)):
        b.inputs[key].default_value = v
    b.inputs["Color1"].default_value = (0.86, 0.86, 0.86, 1)
    b.inputs["Color2"].default_value = (1.04, 1.04, 1.04, 1)
    b.inputs["Mortar"].default_value = (1, 1, 1, 1)
    t.link(at, b.inputs["Vector"])
    fleck = t.noise(at, 130, 2)
    s = t.shader(None, rough)

    def sums(op, *v):
        m = t.add("ShaderNodeMath", operation=op)
        for q, x in enumerate(v):
            if hasattr(x, "is_output"):
                t.links.new(x, m.inputs[q])
            else:
                m.inputs[q].default_value = x
        return m.outputs[0]

    def vector(op, a, b=None):
        m = t.add("ShaderNodeVectorMath", operation=op)
        t.link(a, m.inputs[0])
        if hasattr(b, "outputs"):
            t.link(b, m.inputs[1])
        elif b is not None:
            m.inputs[1].default_value = b
        return m

    grid = vector("MULTIPLY", at, (1 / size, 1 / size, 0))
    own = vector("FLOOR", vector("ADD", grid, (0.0005, 0.0005, 0.5)))
    inside = vector("SUBTRACT", vector("FRACTION", grid), (0.5, 0.5, 0))
    dice = t.add("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    t.link(own, dice.inputs["Vector"])
    lean = vector("SUBTRACT", dice, (0.5, 0.5, 0.5))
    t.links.new(dice.outputs["Color"], lean.inputs[0])
    slope = vector("DOT_PRODUCT", inside, lean)
    c = t.mix(k.outputs[0], b.outputs[0], 1.0, "MULTIPLY")
    c = t.mix(c, shade(srgb(one), 0.72), t.ramp(fleck.outputs[0], 0.62, 1.3))
    t.links.new(t.mix(c, srgb(grout), b.outputs["Fac"]), s.inputs["Base Color"])
    inv = t.add("ShaderNodeMath", operation="SUBTRACT")
    inv.inputs[0].default_value = 1
    t.links.new(b.outputs["Fac"], inv.inputs[1])
    # The lean of each tile, in metres over its own width, and then the joints.
    laid = t.bump(slope.outputs["Value"], 1.0, size * 0.011)
    t.link(t.bump(inv.outputs[0], 0.5, 0.0015, laid), s.inputs["Normal"])
    worn = t.ramp(t.noise(at, 1.1, 5, 0.62).outputs[0], 0.36, 0.66)
    film = t.ramp(t.noise(at, 7.5, 5, 0.7).outputs[0], 0.35, 0.75)
    gloss = sums("ADD", rough - 0.10, sums("ADD", sums("MULTIPLY", dice.outputs["Value"], 0.10), sums("ADD", sums("MULTIPLY", worn, 0.09), sums("MULTIPLY", film, 0.07))))
    t.links.new(sums("MAXIMUM", gloss, sums("MULTIPLY", b.outputs["Fac"], 0.85)), s.inputs["Roughness"])
    return t.mat


def terrazzo(name, base, chips, rough=0.16, scale=95):
    t = Tree(name)
    at = t.place()
    v = t.add("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = scale
    t.link(at, v.inputs["Vector"])
    r = t.add("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    r.color_ramp.elements[0].color = srgb(base)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = 0.99, srgb(base)
    for i, c in enumerate(chips):
        e = r.color_ramp.elements.new(0.45 + 0.5 * i / len(chips))
        e.color = srgb(c)
    t.link(v, r.inputs[0], "Color")
    s = t.shader(None, rough)
    t.links.new(t.mix(r.outputs[0], srgb(base), t.ramp(v.outputs["Distance"], 0.42, 0.5)), s.inputs["Base Color"])
    return t.mat


def pebbles(name, light, dark, scale=30, share=0.5):
    """Sea pebbles set on edge in mortar. Share is the proportion of dark stones."""
    t = Tree(name)
    at = t.place()
    wobble = t.noise(at, 22, 2)
    bend = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    bend.inputs[1].default_value = (0.012,) * 3
    t.links.new(wobble.outputs["Color"], bend.inputs[0])
    t.link(at, bend.inputs[2])
    flat = t.add("ShaderNodeVectorMath", operation="MULTIPLY")
    flat.inputs[1].default_value = (1, 1, 0)
    t.link(bend, flat.inputs[0])
    v = t.add("ShaderNodeTexVoronoi", feature="F1")
    e = t.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    for q in (v, e):
        q.inputs["Scale"].default_value = scale
        q.inputs["Randomness"].default_value = 0.82
        t.link(flat, q.inputs["Vector"])
    pick = t.add("ShaderNodeSeparateColor")
    t.link(v, pick.inputs[0], "Color")
    step = t.add("ShaderNodeMath", operation="LESS_THAN")
    step.inputs[1].default_value = share
    t.link(pick, step.inputs[0])
    tone = t.mix(srgb(light), srgb(dark), step.outputs[0])
    tone = t.mix(tone, t.mix((0.62, 0.6, 0.57, 1), (1.18, 1.16, 1.12, 1), pick.outputs[1]), 1.0, "MULTIPLY")
    vein = t.noise(at, 160, 4, 0.7)
    tone = t.mix(tone, t.mix((0.85, 0.85, 0.85, 1), (1.1, 1.1, 1.1, 1), vein.outputs[0]), 1.0, "MULTIPLY")
    gap = t.ramp(e.outputs["Distance"], 0.11, 0.035)
    s = t.shader(None, 0.5)
    t.links.new(t.mix(tone, srgb("7d7464"), gap), s.inputs["Base Color"])
    ro = t.mix((0.42,) * 3 + (1,), (0.95,) * 3 + (1,), gap)
    t.links.new(ro, s.inputs["Roughness"])
    dome = t.add("ShaderNodeMath", operation="POWER")
    dome.inputs[1].default_value = 0.45
    t.links.new(e.outputs["Distance"], dome.inputs[0])
    t.link(t.bump(vein.outputs[0], 0.1, 0.002, t.bump(dome.outputs[0], 1.0, 0.016)), s.inputs["Normal"])
    return t.mat


def ground(name, light, dark, scale=60, wide=0.35, height=0.006, rough=0.95):
    t = Tree(name)
    at = t.place()
    n, f = t.noise(at, wide, 7, 0.6), t.noise(at, scale, 6, 0.75)
    s = t.shader(None, rough)
    c = t.mix(srgb(light), srgb(dark), t.ramp(n.outputs[0], 0.35, 0.68))
    t.links.new(t.mix(c, shade(srgb(dark), 0.7), t.ramp(f.outputs[0], 0.5, 1.0)), s.inputs["Base Color"])
    t.link(t.bump(f.outputs[0], 0.8, height), s.inputs["Normal"])
    return t.mat


def pressed(name, tint="f3f8f4"):
    """Thick glass, for a tumbler or a jar: it bends what is seen through it. Light passes to what stands behind, so that its shadow is a pale one with a darker edge;
    after the sixth wall a ray goes straight on, so that a row of glasses does not turn black."""
    t = Tree(name)
    s, clear, both = t.add("ShaderNodeBsdfGlass"), t.add("ShaderNodeBsdfTransparent"), t.add("ShaderNodeMixShader")
    s.inputs["Color"].default_value, s.inputs["Roughness"].default_value, s.inputs["IOR"].default_value = srgb(tint), 0.0, 1.50
    path, late, either, face = t.add("ShaderNodeLightPath"), t.add("ShaderNodeMath", operation="GREATER_THAN"), t.add("ShaderNodeMath", operation="MAXIMUM"), t.add("ShaderNodeLayerWeight")
    late.inputs[1].default_value = 6.5
    face.inputs["Blend"].default_value = 0.30
    t.links.new(t.mix((0.94, 0.955, 0.945, 1), (0.42, 0.46, 0.44, 1), face.outputs["Facing"]), clear.inputs[0])
    t.links.new(path.outputs["Transmission Depth"], late.inputs[0])
    t.links.new(late.outputs[0], either.inputs[0])
    t.links.new(path.outputs["Is Shadow Ray"], either.inputs[1])
    t.links.new(either.outputs[0], both.inputs[0])
    t.link(s, both.inputs[1])
    t.link(clear, both.inputs[2])
    t.link(both, t.out.inputs[0])
    return t.mat


def glass(name="Glass", tint="f4f8f6"):
    """Thin window glass: clear when faced, reflective at an angle, and no slow caustics."""
    t = Tree(name)
    clear = t.add("ShaderNodeBsdfTransparent")
    clear.inputs[0].default_value = srgb(tint)
    mirror = t.add("ShaderNodeBsdfGlossy")
    mirror.inputs["Roughness"].default_value = 0.015
    f = t.add("ShaderNodeFresnel")
    f.inputs["IOR"].default_value = 1.5
    m = t.add("ShaderNodeMixShader")
    k = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    k.inputs[1].default_value, k.inputs[2].default_value = 1.6, 0.02
    t.link(f, k.inputs[0])
    # Only the face towards the eye reflects. Light passes this glass without bending, so the far face of the pane,
    # met from within, would count as a perfect mirror beyond 42 degrees and turn the window black.
    face, front = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeMath", operation="SUBTRACT")
    front.inputs[0].default_value = 1.0
    t.link(face.outputs["Backfacing"], front.inputs[1])
    only = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.link(k, only.inputs[0])
    t.link(front, only.inputs[1])
    t.link(only, m.inputs[0])
    t.link(clear, m.inputs[1])
    t.link(mirror, m.inputs[2])
    t.link(m, t.out.inputs[0])
    n = t.noise(t.place(), 0.9, 2)
    t.link(t.bump(n.outputs[0], 0.06, 0.02), mirror.inputs["Normal"])
    return t.mat


def cathedral(name, hexa):
    """Rough coloured church glass, which the 1934 sheet calls vetro cattedrale.

    Sunlight passes through it as coloured light."""
    t = Tree(name)
    clear = t.add("ShaderNodeBsdfTransparent")
    clear.inputs[0].default_value = srgb(hexa)
    soft = t.add("ShaderNodeBsdfTranslucent")
    soft.inputs[0].default_value = srgb(hexa)
    face = t.add("ShaderNodeBsdfGlossy")
    face.inputs["Roughness"].default_value = 0.12
    a, b = t.add("ShaderNodeMixShader"), t.add("ShaderNodeMixShader")
    a.inputs[0].default_value, b.inputs[0].default_value = 0.35, 0.06
    t.link(clear, a.inputs[1])
    t.link(soft, a.inputs[2])
    t.link(a, b.inputs[1])
    t.link(face, b.inputs[2])
    n = t.noise(t.place(), 60, 3)
    t.link(t.bump(n.outputs[0], 0.5, 0.004), face.inputs["Normal"])
    t.link(b, t.out.inputs[0])
    return t.mat


def boards(name, scan="wood_table_001", hexa="7a5232", rough=0.42):
    return surface(name, scan, hexa, 0.7, 0.3, 0.001, rough=rough)


def paper(name, hexa, rough=0.88):
    """Writing paper: one even tone, with the faint cloud and tooth of the pulp."""
    t = Tree(name)
    c, at = srgb(hexa), t.place()
    cloud, tooth = t.noise(at, 260, 3, 0.6), t.noise(at, 2600, 2, 0.5)
    s = t.shader(None, rough)
    t.links.new(t.mix(shade(c, 0.975), shade(c, 1.012), cloud.outputs[0]), s.inputs["Base Color"])
    t.link(t.bump(tooth.outputs[0], 0.18, 0.0001), s.inputs["Normal"])
    return t.mat


def solid_walnut(name, hexa="75502f"):
    """Walnut worked from the solid and polished: the grain goes with the rail, whichever way that bends."""
    t = Tree(name)
    c, a = srgb(hexa), t.add("ShaderNodeAttribute", attribute_name="laid")
    def lay(along, over):
        m = t.add("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (along, over, 1)
        t.link(a, m.inputs[0], "Vector")
        return m
    figure, pores, cloud = t.noise(lay(1.3, 34.0), 1.0, 5, 0.62), t.noise(lay(14.0, 620.0), 1.0, 3, 0.6), t.noise(lay(2.2, 6.0), 1.0, 3)
    tone = t.mix(shade(c, 0.58), shade(c, 1.22), t.ramp(figure.outputs[0], 0.30, 0.70))
    tone = t.mix(tone, shade(c, 0.45), t.ramp(pores.outputs[0], 0.60, 0.92))
    tone = t.mix(tone, t.mix((0.86, 0.86, 0.86, 1), (1.10, 1.08, 1.06, 1), cloud.outputs[0]), 1.0, "MULTIPLY")
    s = t.shader(None, 0.36)
    t.links.new(tone, s.inputs["Base Color"])
    s.inputs["Coat Weight"].default_value, s.inputs["Coat Roughness"].default_value = 0.12, 0.24
    t.link(t.bump(pores.outputs[0], 0.25, 0.0002), s.inputs["Normal"])
    return t.mat


def curtain(name, hexa, through=0.40):
    """Washed cotton at a window: part of the daylight comes through it, more where it hangs single, and the weave only just shows."""
    t = Tree(name)
    at, c = t.place(), srgb(hexa)
    weave, crease = t.noise(at, 520, 2), t.noise(at, 14, 4, 0.55)
    colour = t.mix(shade(c, 0.94), shade(c, 1.03), weave.outputs[0])
    s, b, m = t.shader(None, 0.9), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(colour, s.inputs["Base Color"])
    t.links.new(colour, b.inputs[0])
    s.inputs["Specular IOR Level"].default_value = 0.2
    t.link(t.bump(weave.outputs[0], 0.3, 0.0005, t.bump(crease.outputs[0], 0.4, 0.004)), s.inputs["Normal"])
    m.inputs[0].default_value = through
    t.link(s, m.inputs[1])
    t.link(b, m.inputs[2])
    t.link(m, t.out.inputs[0])
    return t.mat


def timber(name, hexa, rough=0.75, knots=1.0, upright=False, way=None):
    """Sawn boards for boxes, crates and battens. The grain runs level along each side, whichever way the thing is turned, or up a post, and every board is its own.
    A level top has no direction of its own and stays plain: give way, "x" or "y" of the object, for anything whose top is seen, and the grain runs that way on every face."""
    t, set_way = Tree(name), way
    c, g, p = srgb(hexa), t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeTexCoord")
    flat = t.add("ShaderNodeVectorMath", operation="CROSS_PRODUCT")
    flat.inputs[1].default_value = (0.001, 0, 1)
    t.link(g, flat.inputs[0], "True Normal")
    way = t.add("ShaderNodeVectorMath", operation="NORMALIZE")
    t.link(flat, way.inputs[0])
    u, z, own = t.add("ShaderNodeVectorMath", operation="DOT_PRODUCT"), t.add("ShaderNodeSeparateXYZ"), g.outputs["Random Per Island"]
    t.link(g, u.inputs[0], "Position")
    t.link(way, u.inputs[1])
    t.link(p, z.inputs[0], "Object")
    if set_way:                                                                                      # metres along the board, and round it: the other two coordinates together
        round_ = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        t.links.new(z.outputs[2], round_.inputs[0])
        round_.inputs[1].default_value = 0.73
        t.links.new(z.outputs["xy".index(set_way) ^ 1], round_.inputs[2])
        run, turn = z.outputs["xy".index(set_way)], round_.outputs[0]

    def lay(along, across):
        at = t.add("ShaderNodeCombineXYZ")
        for i, (socket, k) in enumerate(((run, along), (turn, across), (own, 71.0)) if set_way else ((z.outputs[2], along), (u.outputs["Value"], across), (own, 71.0)) if upright else ((u.outputs["Value"], along), (z.outputs[2], across), (own, 71.0))):
            m = t.add("ShaderNodeMath", operation="MULTIPLY")
            t.links.new(socket, m.inputs[0])
            m.inputs[1].default_value = k
            t.link(m, at.inputs[i])
        return at
    pores = t.noise(lay(9.0, 900.0), 1.0, 3, 0.6)
    knot = t.add("ShaderNodeTexVoronoi")
    knot.inputs["Scale"].default_value = 1.0
    t.link(lay(5.0, 14.0), knot.inputs["Vector"])
    # A knot in one place out of three, no two of a size
    chance, size, there = t.add("ShaderNodeSeparateXYZ"), t.add("ShaderNodeMath", operation="MULTIPLY_ADD"), t.add("ShaderNodeMath", operation="MULTIPLY")
    t.link(knot, chance.inputs[0], "Color")
    t.links.new(chance.outputs[1], size.inputs[0])
    size.inputs[1].default_value, size.inputs[2].default_value = 1.5, 0.75
    apart = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.link(knot, apart.inputs[0], "Distance")
    t.links.new(size.outputs[0], apart.inputs[1])
    here = t.ramp(chance.outputs[0], 0.64, 0.66)
    t.links.new(t.ramp(apart.outputs[0], 0.140 * knots, 0.126 * knots), there.inputs[0])
    t.links.new(here, there.inputs[1])

    def both(a, b, kind="MULTIPLY"):
        n = t.add("ShaderNodeMath", operation=kind)
        for v, q in zip((a, b), n.inputs):
            if hasattr(v, "is_output"):
                t.links.new(v, q)
            else:
                q.default_value = v
        return n.outputs[0]
    # The grain parts and runs round it.
    aside, bent = t.add("ShaderNodeCombineXYZ"), t.add("ShaderNodeVectorMath", operation="ADD")
    t.links.new(both(both(t.ramp(apart.outputs[0], 0.62 * knots, 0.05 * knots), here), 2.4), aside.inputs[1])
    t.link(lay(1.1, 62.0), bent.inputs[0])
    t.link(aside, bent.inputs[1])
    rings = t.noise(bent, 1.0, 3, 0.55)
    colour = t.mix(shade(c, 0.74), shade(c, 1.12), t.ramp(rings.outputs[0], 0.34, 0.66))
    colour = t.mix(colour, shade(c, 0.62), t.ramp(pores.outputs[0], 0.58, 0.90))
    # Red-brown inside with its own close rings, a dark line of bark where it meets the board, and a shade of resin about it.
    own_rings = both(both(both(apart.outputs[0], 330.0 / max(knots, 0.1)), both(rings.outputs[0], 7.0), "ADD"), 0.0, "SINE")
    heart = t.mix((c[0] * 0.52, c[1] * 0.38, c[2] * 0.27, 1), (c[0] * 0.70, c[1] * 0.54, c[2] * 0.40, 1), both(both(own_rings, 0.5), 0.5, "ADD"))
    colour = t.mix(colour, t.mix(colour, (0.80, 0.70, 0.58, 1), 1.0, "MULTIPLY"), both(t.ramp(apart.outputs[0], 0.30 * knots, 0.13 * knots), here))
    colour = t.mix(colour, heart, there.outputs[0])
    bark = both(t.ramp(apart.outputs[0], 0.146 * knots, 0.134 * knots), t.ramp(apart.outputs[0], 0.112 * knots, 0.128 * knots))
    colour = t.mix(colour, (c[0] * 0.20, c[1] * 0.14, c[2] * 0.10, 1), both(both(bark, here), 0.85))
    colour = t.mix(colour, t.mix((0.82, 0.80, 0.77, 1), (1.14, 1.12, 1.07, 1), own), 1.0, "MULTIPLY")
    s = t.shader(None, rough)
    t.links.new(colour, s.inputs["Base Color"])
    t.link(t.bump(pores.outputs[0], 0.35, 0.0006), s.inputs["Normal"])
    return t.mat


def fruit(name, one, two, rough=0.42, pits=0.0, spots=None):
    """Skin: no two alike, a little uneven, dimpled for oranges and lemons."""
    t = Tree(name)
    g, at = t.add("ShaderNodeNewGeometry"), t.place()
    own, broad, fine = g.outputs["Random Per Island"], t.noise(at, 38.0, 3), t.noise(at, 700.0, 2, 0.5)
    colour = t.mix(srgb(one), srgb(two), own)
    colour = t.mix(colour, t.mix((0.80, 0.80, 0.78, 1), (1.12, 1.10, 1.06, 1), t.ramp(broad.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    if spots:
        few = t.noise(at, 150.0, 4, 0.7)
        colour = t.mix(colour, srgb(spots), t.ramp(few.outputs[0], 0.62, 0.74))
    s = t.shader(None, rough)
    s.inputs["Subsurface Weight"].default_value, s.inputs["Subsurface Radius"].default_value, s.inputs["Subsurface Scale"].default_value = 0.12, (1.0, 0.5, 0.2), 0.004
    t.links.new(colour, s.inputs["Base Color"])
    if pits:
        t.link(t.bump(fine.outputs[0], pits, 0.0012), s.inputs["Normal"])
    return t.mat


def suiting(name, hexa, mottle=0.08, sheen=0.10, rough=0.95):
    """Woven wool for coats and suits: threads a hair lighter and darker than each other, a nap that pales at the edge of a fold, no shine. mottle is how far the
    threads differ: little in a navy serge, much in a tweed."""
    t = Tree(name)
    c, at, g = srgb(hexa), t.place(), t.add("ShaderNodeNewGeometry")
    along, across = t.add("ShaderNodeMapping"), t.add("ShaderNodeMapping")
    for n, scale in ((along, (900, 900, 60)), (across, (70, 70, 1100))):
        n.inputs["Scale"].default_value = scale
        t.link(at, n.inputs[0])
    warp, weft, wear = t.noise(along, 1.0, 2, 0.5), t.noise(across, 1.0, 2, 0.5), t.noise(at, 7.0, 4, 0.6)
    thread = t.mix(warp.outputs[0], weft.outputs[0], 0.5)
    colour = t.mix(shade(c, 1 - 1.6 * mottle), shade(c, 1 + 1.6 * mottle), t.ramp(thread, 0.36, 0.64))
    colour = t.mix(colour, t.mix((0.90, 0.90, 0.90, 1), (1.08, 1.07, 1.06, 1), t.ramp(wear.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    colour = t.mix(colour, t.mix((0.88, 0.88, 0.90, 1), (1.12, 1.11, 1.08, 1), g.outputs["Random Per Island"]), 1.0, "MULTIPLY")
    s = t.shader(None, rough)
    s.inputs["Sheen Weight"].default_value, s.inputs["Sheen Roughness"].default_value = sheen, 0.45
    t.links.new(colour, s.inputs["Base Color"])
    t.link(t.bump(warp.outputs[0], 0.3, 0.0006, t.bump(wear.outputs[0], 0.25, 0.004)), s.inputs["Normal"])
    return t.mat


def crust(name, one, two, flour=1.0):
    """Bread from a wood oven: matt, darkest on the crown, paler down its sides, blistered, with flour left on what faces up. No two of one shade."""
    t = Tree(name)
    g, at = t.add("ShaderNodeNewGeometry"), t.place()
    up = t.add("ShaderNodeSeparateXYZ")
    t.links.new(g.outputs["Normal"], up.inputs[0])
    broad, fine, dust = t.noise(at, 22.0, 4), t.noise(at, 260.0, 4, 0.6), t.noise(at, 48.0, 6, 0.72)
    colour = t.mix(srgb(one), srgb(two), g.outputs["Random Per Island"])
    colour = t.mix(t.mix(colour, (1.35, 1.30, 1.18, 1), 1.0, "MULTIPLY"), colour, t.ramp(up.outputs[2], 0.05, 0.75))
    colour = t.mix(colour, t.mix((0.62, 0.56, 0.50, 1), (1.10, 1.08, 1.04, 1), t.ramp(broad.outputs[0], 0.30, 0.66)), 1.0, "MULTIPLY")
    lies = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.links.new(t.ramp(dust.outputs[0], 0.47, 0.70), lies.inputs[0])
    t.links.new(t.ramp(up.outputs[2], 0.15, 0.85), lies.inputs[1])
    thin = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.links.new(lies.outputs[0], thin.inputs[0])
    thin.inputs[1].default_value = 0.62 * flour
    colour = t.mix(colour, srgb("e6dccb"), thin.outputs[0])
    s = t.shader(None, 0.80)
    t.links.new(colour, s.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.5, 0.0016, t.bump(broad.outputs[0], 0.35, 0.004)), s.inputs["Normal"])
    return t.mat


def artichoke(name, low, high):
    """The scales of an artichoke: a dull green bloom, flushed with violet in soft patches."""
    t = Tree(name)
    g, at = t.add("ShaderNodeNewGeometry"), t.place()
    own, flush, fine = g.outputs["Random Per Island"], t.noise(at, 26.0, 4, 0.55), t.noise(at, 260.0, 3, 0.6)
    colour = t.mix(t.mix(srgb("5b6d36"), srgb("76854a"), own), t.mix(srgb("524048"), srgb("66545a"), own), t.ramp(flush.outputs[0], low, high))
    colour = t.mix(colour, t.mix((0.86, 0.86, 0.84, 1), (1.10, 1.10, 1.08, 1), fine.outputs[0]), 1.0, "MULTIPLY")
    s = t.shader(None, 0.58)
    s.inputs["Subsurface Weight"].default_value, s.inputs["Subsurface Radius"].default_value, s.inputs["Subsurface Scale"].default_value = 0.08, (0.6, 0.8, 0.2), 0.003
    t.links.new(colour, s.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.25, 0.0008), s.inputs["Normal"])
    return t.mat


def produce(tag):
    """Fruit and vegetables, the scars of their stalks, and the nails of the crates they came in."""
    return dict(orange=fruit(tag + " orange", "d8781f", "e6952f", 0.40, 0.55), lemon=fruit(tag + " lemon", "e6d02e", "f0de5c", 0.40, 0.45), tomato=fruit(tag + " tomato", "a82a1c", "c4472a", 0.22),
                onion=fruit(tag + " onion", "a8713c", "cf9f62", 0.32, 0.12), potato=fruit(tag + " potato", "94784e", "ad9264", 0.85, 0.5, "6d5638"), leaf=fruit(tag + " greens", "6d8b34", "8aa650", 0.50, 0.7),
                leaf2=fruit(tag + " greens, pale", "a5b765", "c2cd86", 0.50, 0.7), choke=artichoke(tag + " artichoke", 0.52, 0.74), choke2=artichoke(tag + " artichoke, violet", 0.44, 0.68), stalk=paint(tag + " stalk", "5f6a35", 0.7), nail=paint(tag + " nail", "4a4541", 0.5, 0.8))


def water(name="Sea"):
    t = Tree(name)
    s = t.shader(srgb("0b2f3c"), 0.06, IOR=1.33)
    at = t.place()
    a, b = t.noise(at, 0.55, 6, 0.6), t.noise(at, 3.2, 5, 0.6)
    t.link(t.bump(b.outputs[0], 0.35, 0.03, t.bump(a.outputs[0], 0.5, 0.16)), s.inputs["Normal"])
    return t.mat
