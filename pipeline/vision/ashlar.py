"""Sawn poros laid in courses: the wall of San Francesco.

What a photograph of the church on its opening day shows (iloveleros.com, 1939, 1390 x 2085): blocks that differ a little in tone, some of them
clearly darker, with clouds of light and dark inside each block and across several; joints flush with the face and hardly paler than the stone; here
and there a pale smear where the lime of the joint was wiped over the edges. Seen close, the poros of Rhodes and Kos is a coarse, shelly limestone
with its beds lying level, small round pits, and saw marks that nobody dressed away.

Each face of a block carries, at its corners, how far it is to the block's four edges. The surface uses that to chip the arrises, to smear the lime
and to keep each block's bed inside its own joints. (inferred) The colour, from standing walls of the same stone, and the size of the pits.
"""

from math import radians
import random

import bmesh
import bpy

import materials as M
from kit import Body, finish

FAR = 9.0


class Stones(Body):
    """A body whose faces can remember where they lie on their block."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.edges = {}

    def stone(self, pts, mat, marks):
        self.edges[len(self.f)] = marks
        self.face(pts, mat)

    def make(self, mats, smooth=32):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v, [], self.f)
        for s in self.slots:
            mesh.materials.append(mats[s])
        mesh.polygons.foreach_set("material_index", self.m)
        layer, flat = mesh.attributes.new("edges", "FLOAT_COLOR", "CORNER"), []
        for i, f in enumerate(self.f):
            for m in self.edges.get(i) or [(FAR,) * 4] * len(f):
                flat.extend(m)
        layer.data.foreach_set("color", flat)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9) < radians(smooth)
        bm.to_mesh(mesh)
        bm.free()
        ob = bpy.data.objects.new(self.name, mesh)
        self.collection.objects.link(ob)
        if self.bevel:
            b = ob.modifiers.new("Edges", "BEVEL")
            b.width, b.segments, b.limit_method, b.angle_limit = self.bevel, 2, "ANGLE", radians(40)
            finish(ob, smooth)
        return ob


def poros(name, light="c7b594", dark="a48e6d", grey="b1a58d", lime="d6cab1", spread=0.042, odd=0.08, relief=1.0, smear=0.55):
    """The stone itself. light and dark are the ends of what one quarry sends; grey is a cooler bed that turns up in some blocks.
    On the photograph of the finished church one block differs from the next by about a tenth of a stop, print and all: keep it so."""
    t = M.Tree(name)
    math = lambda op, a, b=None, c=None: _math(t, op, a, b, c)
    at = t.place()
    geo, note = t.add("ShaderNodeNewGeometry"), t.add("ShaderNodeAttribute", attribute_name="edges")
    own_ = t.add("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    t.links.new(geo.outputs["Random Per Island"], own_.inputs["W"])
    dice = t.add("ShaderNodeSeparateColor")
    t.link(own_, dice.inputs[0], "Color")
    r, g, b = dice.outputs[0], dice.outputs[1], dice.outputs[2]

    # Some blocks are dense and pale with hardly a hole, others come from a shelly bed, yellower and full of them. Learnt from the reviewer's wall in the bake-off.
    shelly = math("FRACT", math("ADD", math("MULTIPLY", g, 5.7), math("MULTIPLY", b, 3.1)))
    shelly = math("POWER", shelly, 1.6)

    # Its own place in the bed, so that nothing runs on through a joint
    own = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    own.inputs[1].default_value = (17.0, 13.0, 11.0)
    t.link(own_, own.inputs[0], "Color")
    t.link(at, own.inputs[2])

    def stretched(x, y, z, where=own):
        m = t.add("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (x, y, z)
        t.link(where, m.inputs[0])
        return m

    # Colour of the block, then clouds and level beds inside it
    c, d = M.srgb(light), M.srgb(dark)
    tone = t.mix(M.shade(c, 1 - spread), M.shade(c, 1 + spread * 0.8), r)
    tone = t.mix(tone, M.srgb(grey), math("MULTIPLY", t.ramp(g, 0.55, 1.0), 0.45))
    tone = t.mix(tone, d, math("MULTIPLY", math("LESS_THAN", b, odd), 0.30))
    tone = t.mix(tone, t.mix((1.035, 1.035, 1.05, 1), (0.975, 0.955, 0.895, 1), shelly), 1.0, "MULTIPLY")
    beds, cloud = t.noise(stretched(1.6, 1.6, 15.0), 1.0, 6, 0.62), t.noise(stretched(2.3, 2.3, 3.1), 1.0, 5, 0.60)
    tone = t.mix(tone, t.mix((0.84, 0.82, 0.79, 1), (1.10, 1.10, 1.09, 1), t.ramp(beds.outputs[0], 0.32, 0.68)), 0.75, "MULTIPLY")
    tone = t.mix(tone, t.mix((0.83, 0.82, 0.80, 1), (1.12, 1.11, 1.10, 1), t.ramp(cloud.outputs[0], 0.30, 0.70)), 1.0, "MULTIPLY")
    # Shell sand: light and dark grains of a millimetre or three
    grain, fine = t.noise(own, 95, 5, 0.75), t.noise(own, 420, 3, 0.7)
    tone = t.mix(tone, t.mix((0.70, 0.67, 0.62, 1), (1.24, 1.24, 1.22, 1), t.ramp(grain.outputs[0], 0.28, 0.72)), 0.85, "MULTIPLY")
    tone = t.mix(tone, t.mix((0.86, 0.85, 0.83, 1), (1.11, 1.11, 1.11, 1), t.ramp(fine.outputs[0], 0.30, 0.70)), 1.0, "MULTIPLY")
    # Shells and pits, which keep to some of the beds
    crowd = math("MULTIPLY", t.ramp(beds.outputs[0], 0.60, 0.42), math("ADD", 0.10, math("MULTIPLY", shelly, 1.35)))
    holes = []
    for scale, size, share, flat in ((42, 0.26, 0.55, 1.5), (110, 0.30, 0.8, 1.5), (17, 0.13, 0.35, 1.5), (23, 0.24, 0.20, 2.6)):
        bend = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
        bend.inputs[1].default_value = (0.35 / scale,) * 3
        t.link(t.noise(own, scale * 2.2, 2, 0.5), bend.inputs[0], "Color")
        t.link(stretched(1, 1, flat), bend.inputs[2])
        v = t.add("ShaderNodeTexVoronoi", feature="F1")
        v.inputs["Scale"].default_value = scale
        t.link(bend, v.inputs["Vector"])
        some = t.add("ShaderNodeSeparateColor")
        t.links.new(v.outputs["Color"], some.inputs[0])
        there = math("MULTIPLY", t.ramp(v.outputs["Distance"], size, size * 0.45), math("LESS_THAN", some.outputs[0], math("MULTIPLY", crowd, share)))
        holes.append(there)
    pits = math("MAXIMUM", math("MAXIMUM", holes[0], holes[1]), math("MAXIMUM", holes[2], holes[3]))
    tone = t.mix(tone, M.shade(d, 0.42), math("MULTIPLY", pits, 0.80))
    shell = math("MULTIPLY", t.ramp(t.noise(stretched(60, 60, 150), 1.0, 2, 0.5).outputs[0], 0.68, 0.74), 0.5)
    tone = t.mix(tone, M.shade(M.srgb(lime), 1.12), shell)

    # How far to the nearest joint, ragged as a sawn arris is
    part = t.add("ShaderNodeSeparateColor")
    t.link(note, part.inputs[0], "Color")
    near = math("MINIMUM", math("MINIMUM", part.outputs[0], part.outputs[1]), math("MINIMUM", part.outputs[2], note.outputs["Alpha"]))
    rag, wide = t.noise(at, 60, 4, 0.65), t.noise(at, 7, 4, 0.6)
    lip = math("ADD", near, math("MULTIPLY", math("SUBTRACT", rag.outputs[0], 0.5), 0.062))
    chip = math("MULTIPLY", t.ramp(lip, 0.0015, -0.0015), t.ramp(near, 0.026, 0.010))
    reach = math("ADD", near, math("MULTIPLY", math("SUBTRACT", wide.outputs[0], 0.5), 0.42))
    wiped = math("MULTIPLY", t.ramp(reach, 0.030, -0.030), t.ramp(near, 0.075, 0.004))
    wiped = math("MULTIPLY", wiped, math("MULTIPLY", t.ramp(grain.outputs[0], 0.30, 0.62), smear))
    tone = t.mix(tone, M.srgb(lime), math("MAXIMUM", wiped, math("MULTIPLY", chip, 0.75)))

    # What rain and a few months have done to the wall as a whole
    veil, fall = t.noise(stretched(0.42, 0.42, 0.55, at), 1.0, 5, 0.55), t.noise(stretched(4.2, 4.2, 0.16, at), 1.0, 5, 0.6)
    tone = t.mix(tone, t.mix((0.86, 0.85, 0.83, 1), (1.09, 1.085, 1.07, 1), t.ramp(veil.outputs[0], 0.33, 0.67)), 1.0, "MULTIPLY")
    tone = t.mix(tone, (0.79, 0.77, 0.74, 1), math("MULTIPLY", t.ramp(fall.outputs[0], 0.52, 0.80), 0.45), "MULTIPLY")

    s = t.shader(None, 0.92)
    t.links.new(tone, s.inputs["Base Color"])
    s.inputs["Specular IOR Level"].default_value = 0.30
    # Relief: the block is not quite flat, its beds stand and fall, the saw left strokes, and the pits go in
    saw = t.add("ShaderNodeTexWave", wave_type="BANDS", bands_direction="DIAGONAL")
    saw.inputs["Scale"].default_value, saw.inputs["Distortion"].default_value, saw.inputs["Detail"].default_value = 26, 5.0, 3
    saw.inputs["Detail Scale"].default_value = 1.4
    t.link(own, saw.inputs["Vector"])
    n = t.bump(cloud.outputs[0], 0.55 * relief, 0.0060)
    n = t.bump(beds.outputs[0], 0.50 * relief, 0.0030, n)
    n = t.bump(saw.outputs[1], 0.28 * relief, 0.0009, n)
    n = t.bump(grain.outputs[0], 0.65 * relief, 0.0018, n)
    n = t.bump(math("SUBTRACT", 1.0, math("MAXIMUM", pits, chip)), 0.95 * relief, 0.0046, n)
    t.link(t.bump(fine.outputs[0], 0.40 * relief, 0.0005, n), s.inputs["Normal"])
    return t.mat


def _math(t, op, a, b=None, c=None):
    n = t.add("ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if hasattr(v, "is_output"):
            t.links.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs[0]


def block(b, path, s0, s1, z0, z1, mat, proud=0.0, arris=0.0022, back=0.014, deep=None, turn=None, rnd=random):
    """One sawn block with softened arrises. It may turn a corner. deep gives the depth of a side that shows, as {"l", "r", "b", "t"}: depth.
    turn is where the path's corners stand. The face leans by a millimetre or so, as a hand-laid block does."""
    deep, turn = deep or {}, turn or {}
    corners = [c for c in turn if s0 + 0.02 < c < s1 - 0.02]
    s = {(s0 + arris, 0), (s1 - arris, 0)}
    for c in path.cuts(s0, s1, 3.0):
        if s0 + 0.02 < c < s1 - 0.02:
            s |= {(c, -1), (c, 1)} if any(abs(c - q) < 1e-5 for q in turn) else {(c, 0)}
    s = [(s0, 0)] + sorted(s) + [(s1, 0)]
    z = [z0, z0 + arris, z1 - arris, z1]
    lean, tip = (0, 0) if corners else (rnd.uniform(-0.0009, 0.0009), rnd.uniform(-0.0008, 0.0008))
    proud += abs(lean) + abs(tip) - 0.0009          # however it leans, no corner sinks behind the mortar
    wide, high = max(s1 - s0, 0.01), max(z1 - z0, 0.01)

    def spot(i, height, d):
        """A point on the block. At a corner the arris is taken off the corner of the projecting face."""
        c, way = s[i]
        q = path.map(c, height, d)
        if way:
            u = path.map(c + way * 0.01, height) - path.map(c, height)
            q = q + u.normalized() * arris
        return q

    def mark(k, height, face):
        """How far a corner of a face is to the four edges of its own flat: a turned corner is an edge too."""
        c, middle = s[k][0], (s[face][0] + s[face + 1][0]) / 2
        return c - max([s0] + [q for q in corners if q < middle]), min([s1] + [q for q in corners if q > middle]) - c, height - z0, z1 - height

    n = len(s) - 1
    out = lambda i, j: proud + lean * (2 * (s[i][0] - s0) / wide - 1) + tip * (2 * (z[j] - z0) / high - 1) - (arris if i in (0, n) or j in (0, 3) else 0)
    p = [[spot(i, c, out(i, j)) for j, c in enumerate(z)] for i in range(n + 1)]
    for i in range(n):
        for j in range(3):
            b.stone([p[i][j], p[i + 1][j], p[i + 1][j + 1], p[i][j + 1]], mat, [mark(k, z[q], i) for k, q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
    at = lambda i, j, side: spot(i, z[j], -deep.get(side, back))
    far = lambda side: deep.get(side, back)
    for i in range(n):
        a, c = s[i][0] - s0, s[i + 1][0] - s0
        for side, j, flip in (("b", 0, True), ("t", 3, False)):
            q = far(side)
            pts, marks = [p[i][j], p[i + 1][j], at(i + 1, j, side), at(i, j, side)], [(a, wide - a, 0, q), (c, wide - c, 0, q), (c, wide - c, q, 0), (a, wide - a, q, 0)]
            if flip:
                pts, marks = [pts[1], pts[0], pts[3], pts[2]], [marks[1], marks[0], marks[3], marks[2]]
            b.stone(pts, mat, marks)
    for j in range(3):
        a, c = z[j] - z0, z[j + 1] - z0
        for side, i, flip in (("l", 0, False), ("r", n, True)):
            q = far(side)
            pts, marks = [p[i][j], p[i][j + 1], at(i, j + 1, side), at(i, j, side)], [(0, q, a, high - a), (0, q, c, high - c), (q, 0, c, high - c), (q, 0, a, high - a)]
            if flip:
                pts, marks = [pts[1], pts[0], pts[3], pts[2]], [marks[1], marks[0], marks[3], marks[2]]
            b.stone(pts, mat, marks)
