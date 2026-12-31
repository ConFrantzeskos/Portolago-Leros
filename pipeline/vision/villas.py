"""The four officers' villas on viale del Re, from the INCIS sheets of 1935 (R. Petracco).

villa-01 is type A.1 on the corner of piazza Roma, villa-02 type B, villa-03 type A and villa-04 type B.1.
The 1:100 sheets give plans, elevations and sections. INCIS sheet 28 (1:200) gives fences, gates, paths, steps and
levels. Martinoli and Perotti 1999, pp. 234-237, quote the contract: concrete frame and stone infill in cement mortar,
"graniglia lavorata" (cast terrazzo) for steps, thresholds and sills, plain limewash indoors, and no wallpaper, stucco,
majolica or varnish. Their photograph of type A.1 shows the thin coping, the canopy and the window surrounds.

In each frame the street is towards -y. Types B and B.1 start at x = 0 on the left end, type A uses the plan's own
corner, and type A.1 starts at the centre of the 8.80 m arc. Values marked (inferred) fill gaps in those sheets.
Paint colours, furniture, fences, curtains and the layout of beds are inferred everywhere.

Type A has two flats side by side. The back rooms are 3.40 m high and the high rooms 3.80 m above the floor datum.
See film/site/review/survey/villa-03-height-30.md for the roof section and villa-03-porch-30.md for the porch.
The ground behind the house lies 1.20 m lower than the avenue. The doors have
three panels, after the sheet of June 1935. The fittings of the northern flat, one by one, with what each rests on,
are in film/site/review/inferred.md.

This module also holds the parts shared by palazzine.py and workers.py.
"""

import random
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin

import bpy
from mathutils import Matrix, Vector
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import transform, unary_union

import canon
import arredi
import bedding
import incis
import kit
import materials as M
import rooms as bright
import scans
import tovaglia
from kit import Body, Path, arch, disc, ledge, rect

Z = 0.60                                  # ground floor above the street side, on every villa sheet


# Materials ----------------------------------------------------------------

def cloth(name, hexa, through=0.35, clear=0.0, stripe=None, pitch=0.09):
    """Woven cotton or linen. Some daylight passes through it."""
    t = M.Tree(name)
    c, at = M.srgb(hexa), t.place()
    weave = t.noise(at, 420, 2)
    colour = t.mix(M.shade(c, 0.90), M.shade(c, 1.04), weave.outputs[0])
    if stripe:
        w = t.add("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
        w.inputs["Scale"].default_value = 1 / pitch / 3.1416 * 0.5
        t.link(at, w.inputs[0])
        colour = t.mix(colour, M.srgb(stripe), t.ramp(w.outputs[0], 0.70, 0.74))
    a, b, m = t.add("ShaderNodeBsdfDiffuse"), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    t.links.new(colour, a.inputs[0])
    t.links.new(colour, b.inputs[0])
    m.inputs[0].default_value = through
    t.link(a, m.inputs[1])
    t.link(b, m.inputs[2])
    t.link(t.bump(weave.outputs[0], 0.25, 0.0008), a.inputs["Normal"])
    if clear:
        k, n = t.add("ShaderNodeBsdfTransparent"), t.add("ShaderNodeMixShader")
        n.inputs[0].default_value = clear
        t.link(m, n.inputs[1])
        t.link(k, n.inputs[2])
        m = n
    t.link(m, t.out.inputs[0])
    return t.mat


def leaf_green(name, hexa, through=0.35):
    t = M.Tree(name)
    c, g = M.srgb(hexa), t.add("ShaderNodeNewGeometry")
    colour = t.mix(M.shade(c, 0.6), M.shade(c, 1.35), g.outputs["Random Per Island"])
    a, b, m = t.add("ShaderNodeBsdfPrincipled"), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    a.inputs["Roughness"].default_value, m.inputs[0].default_value = 0.5, through
    t.links.new(colour, a.inputs["Base Color"])
    t.links.new(colour, b.inputs[0])
    t.link(a, m.inputs[1])
    t.link(b, m.inputs[2])
    t.link(m, t.out.inputs[0])
    return t.mat


def palette(wall="efe9dc", joinery="55655b", blind="8c9a7f", rail="e8e4d8", coping="cfc6b4", plinth="b8ae9b", band="e2dac8"):
    """Colours are inferred. White walls and tubular metal rails are documented for all ten INCIS houses."""
    return dict(
        wall=M.plaster("House render", wall),
        # Cast in smooth moulds, and a shade darker than the house: a white pier before a white wall cannot be seen (inferred).
        fence=M.cast(M.surface("Precast fence", "plastered_wall_04", "d8cfbd", 0.55, 0.45, 0.0015, 2.2, dust="c6b796"), 0.05, 0.4),
        cap=M.surface("Precast cap", "plastered_wall_04", "c3b9a5", 0.55, 0.35, 0.002, 2.2),
        coping=M.plaster("Cement coping", coping, rough=0.85, dust=0),
        plinth=M.plaster("Cement plinth", plinth, rough=0.85, dust=0.6),
        chip=M.terrazzo("Graniglia", "cdc5b5", ["8b8375", "efe9dc", "a99a86", "6d675d"], 0.42, 210),
        band=M.plaster("Window surround", band, rough=0.8, dust=0),
        inside=bright.wall("Limewash white", bright.CEILING, 0.85),
        inside_a=bright.wall("Limewash cream", "efe5cf", 0.85),
        inside_b=bright.wall("Limewash green", "e5e8da", 0.85),
        inside_c=bright.wall("Limewash blue", "e4e7e4", 0.85),
        inside_d=bright.wall("Limewash rose", "f0e4d7", 0.85),
        joinery=M.paint("House joinery", joinery, 0.36),
        door=M.paint("Interior door", "ddd6c4", 0.36),
        blind=M.paint("Roller blind", blind, 0.45),
        rail=M.paint("Tubular rail", rail, 0.32, 0.0),
        iron=M.paint("Painted iron", "2e3833", 0.42, 0.3),
        steel=M.paint("Nickel handle", "b9b6ae", 0.25, 1.0),
        zinc=M.paint("Zinc", "9b9d9b", 0.5, 0.8),
        glass=M.glass(),
        roof=M.roofing("Roof screed"),
        tile=bright.terrazzo("Cement tile", bright.WARM, 0.20),
        tile_red=bright.terrazzo("Ochre cement tile", bright.OCHRES, 0.20),
        tile_grey=bright.terrazzo("Grey cement tile", bright.PALE, 0.20),
        pave=M.surface("Cement walk", "plastered_wall_04", "c1b7a3", 0.6, 0.5, 0.004),
        path=M.surface("Garden path", "sandy_gravel", "c8b797", 0.9, 0.8, 0.008),
        soil=M.surface("Garden soil", "sandy_gravel", "746552", 0.7, 0.8, 0.012),
        linen=cloth("White curtain", "f2ede0", 0.5, 0.12),
        sheet=cloth("Washing", "f1eee6", 0.35),
        check=cloth("Striped cotton", "e9e2d2", 0.3, 0, "7f95a8"),
        heavy=cloth("Heavy linen", "cdbd9c", 0.16),
        wool=cloth("Wool cover", "8a4a3a", 0.05),
        bed_linen=bedding.cotton("House linen", "f3efe5"),
        cover=bedding.cotton("Bedspread", "9fae9f"),
        uphol=cloth("Upholstery", "6f7d62", 0.0),
        rug=cloth("Rug field", "8c3f31", 0.0),
        rug_edge=cloth("Rug border", "d9c79c", 0.0),
        oak=bright.veneer("Oiled oak", "a88459", 0.40),
        oak_along=bright.veneer("Oiled oak along", "a88459", 0.40, True),
        walnut=bright.veneer("Walnut furniture", "84583a", 0.28),
        brass=M.paint("Brass", "a88746", 0.3, 0.9),
        milk=M.paint("Opal shade", "f4f0e4", 0.18),
        glaze=M.paint("White glaze", "efede6", 0.10),
        stove=M.paint("Black stove", "26282a", 0.4, 0.5), enamel=M.paint("Cream enamel", "ece4cf", 0.16),
        marble=M.marble("Sink marble", ("dedad1",), 0.32, keep=0.75, wear=0.5), cast=M.terrazzo("Kitchen terrazzo", "dcd8cf", ["c4c0b6", "efece5"], 0.2, 120),
        pot=M.plaster("Terracotta", "b5633f", rough=0.85, dust=0.2),
        leaf=leaf_green("Geranium leaf", "4f7238"),
        petal=leaf_green("Geranium flower", "c02b24"),
        paper=M.paint("Paper", "e9dfc6", 0.7),
        ink=M.paint("Print", "6b7f86", 0.7),
        cloth_radio=cloth("Radio cloth", "b39a68", 0.0),
        book_a=M.paint("Book red", "7b2e26", 0.6), book_b=M.paint("Book green", "3d5a48", 0.6), book_c=M.paint("Book tan", "a98a5c", 0.6),
        glazed_blue=M.paint("Blue glaze", "2f5b7c", 0.12), **incis.palette())


# Geometry helpers ---------------------------------------------------------

def outline(*items):
    """A closed path from corner points and ("arc", centre, radius, from, to) items, anticlockwise round a house."""
    parts, first, last = [], None, None
    for it in items:
        if it[0] == "arc":
            _, c, r, a0, a1 = it
            a, b = ((c[0] + r * cos(radians(w)), c[1] + r * sin(radians(w))) for w in (a0, a1))
        else:
            a = b = it
        if last:
            parts.append(("line", last, a))
        if it[0] == "arc":
            parts.append(it)
        first, last = first or a, b
    return Path(*parts, ("line", last, first), closed=True)


def area(path, step=3):
    return Polygon([path.frame(s)[0] for s in path.cuts(step=step)][:-1 if path.closed else None])


def at(path, x, y):
    """The station on the path nearest a plan point."""
    best = (1e9, 0)
    for (p, n), s in zip(path.parts, path.at):
        if p[0] == "line":
            (ax, ay), (bx, by) = p[1], p[2]
            t = min(max(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / n, 0), n)
            q = (ax + (bx - ax) * t / n, ay + (by - ay) * t / n)
        else:
            _, c, r, a0, a1 = p
            w = degrees(atan2(y - c[1], x - c[0]))
            lo, hi = min(a0, a1), max(a0, a1)
            w = min(((w + k) for k in (-720, -360, 0, 360, 720)), key=lambda v: max(lo - v, v - hi, 0))
            w = min(max(w, lo), hi)
            t = abs(radians(w - a0)) * r
            q = (c[0] + r * cos(radians(w)), c[1] + r * sin(radians(w)))
        d = hypot(q[0] - x, q[1] - y)
        if d < best[0]:
            best = (d, s + t)
    return best[1]


def curve(c, r, a0, a1, n=16):
    return kit.arc_points(c, r, a0, a1, n)


def soft(outline, n=5):
    """Round a potter's outline: a smooth line through its points."""
    p = [outline[0], *outline, outline[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - s) * t * t + (3 * q - o - 3 * r + s) * t ** 3) for o, q, r, s in zip(a, b, c, d)))
    return [(max(0.0, r), z) for r, z in out] + [outline[-1]]


class Put:
    """Build a loose piece about its own origin, then set it down in the house."""

    def __init__(self, target, x, y, z, turn=0.0, mirror=False):
        self.target, self.x, self.y, self.z, self.turn, self.mirror = target, x, y, z, radians(turn), mirror

    def __enter__(self):
        self.b = Body("piece", None)
        return self.b

    def __exit__(self, *_):
        c, s, t = cos(self.turn), sin(self.turn), self.target
        n = len(t.v)
        if self.mirror:
            self.b.v, self.b.f = [(-x, y, z) for x, y, z in self.b.v], [tuple(reversed(f)) for f in self.b.f]
        t.v += [(self.x + x * c - y * s, self.y + x * s + y * c, self.z + z) for x, y, z in self.b.v]
        t.f += [tuple(i + n for i in f) for f in self.b.f]
        t.m += [t.slot(self.b.slots[m]) for m in self.b.m]
        t.part += [p + t.parts if p >= 0 else -1 for p in self.b.part]
        t.parts += self.b.parts


def geranium(green, rnd, x, y, top, r):
    """A zonal geranium growing at (x, y) out of soil at the height top, as wide as a pot of radius r would carry it. green: a kit.Body."""
    # Round leaves of nine shallow lobes, notched where the stalk joins, and flowers of five petals in a ball on a long stalk
    foot = Vector((x, y, top))
    for _ in range(int(90 + 260 * r)):
        a, e, q = rnd.uniform(0, 2 * pi), rnd.uniform(0.05, 1.45), rnd.uniform(0.55, 1.0)
        reach, s = r * 1.65 * q, r * rnd.uniform(0.17, 0.31)
        c = Vector((x + reach * cos(a) * cos(e), y + reach * sin(a) * cos(e), top + 0.03 + reach * 1.15 * sin(e)))
        n = Vector((cos(a) * cos(e) + rnd.uniform(-0.4, 0.4), sin(a) * cos(e) + rnd.uniform(-0.4, 0.4), sin(e) + 0.5)).normalized()
        u = (c - foot) - n * (c - foot).dot(n)                    # from the stalk to the leaf's tip
        u = (u if u.length > 1e-4 else n.orthogonal()).normalized()
        v, wave, cup = n.cross(u), rnd.uniform(0, 2 * pi), rnd.uniform(0.10, 0.28)
        rows = []
        for part in (0.5, 1.0):
            rows.append([])
            for k in range(36):
                t = -pi + 2 * pi * (k + 0.5) / 36
                d = part * s * (1 + part * 0.055 * cos(9 * t)) * (1 - 0.72 * exp(-((pi - abs(t)) / 0.30) ** 2))
                up = s * (cup * part ** 2 + 0.045 * part ** 2 * cos(9 * t) + 0.07 * part ** 2 * sin(2 * t + wave))
                rows[-1].append(c + u * d * cos(t) + v * d * sin(t) + n * up)
        for k in range(35):                                       # open between the last and the first: the notch
            green.face([c, rows[0][k], rows[0][k + 1]], "leaf")
            green.face([rows[0][k], rows[1][k], rows[1][k + 1], rows[0][k + 1]], "leaf")
        low = foot + Vector((c.x - x, c.y - y, 0)) * 0.25
        green.tube([low, low.lerp(c, 0.55) + Vector((0, 0, -0.06 * reach)), c - n * 0.0008], 0.0011, "leaf", 4)
    for _ in range(rnd.randint(4, 9)):
        a, e = rnd.uniform(0, 2 * pi), rnd.uniform(0.4, 1.4)
        reach = r * 1.95
        c = Vector((x + reach * cos(a) * cos(e), y + reach * sin(a) * cos(e), top + 0.05 + reach * 1.25 * sin(e)))
        green.tube([(x + 0.3 * (c.x - x), y + 0.3 * (c.y - y), top + 0.02), tuple(foot.lerp(c, 0.6) + Vector((0, 0, 0.012))), tuple(c)], 0.0017, "leaf", 6)
        many, ball, turn = rnd.randint(16, 24), r * rnd.uniform(0.15, 0.20), rnd.uniform(0, 2 * pi)
        for i in range(many):                                     # spread evenly over the ball, but for its underside
            high = 1 - 1.62 * (i + 0.5) / many
            w = turn + i * 2.39996
            d = (Vector((cos(w) * (1 - high * high) ** 0.5, sin(w) * (1 - high * high) ** 0.5, high)) + Vector([rnd.uniform(-0.13, 0.13) for _ in range(3)])).normalized()
            if rnd.random() < 0.14:                               # some have dropped, or are not out yet
                continue
            m = c + d * ball * rnd.uniform(0.74, 1.14)
            green.tube([tuple(c), tuple(m)], 0.0005, "leaf", 3)
            u, size, spin = d.orthogonal().normalized(), r * rnd.uniform(0.070, 0.090), rnd.uniform(0, 2 * pi)
            v, back = d.cross(u), rnd.uniform(0.02, 0.35)
            for k in range(5):
                f = spin + 2 * pi * k / 5
                along, over = u * cos(f) + v * sin(f), v * cos(f) - u * sin(f)
                at = lambda g, o: m + (along * g + over * o + d * (0.30 * g - (0.30 + back) * g * g)) * size
                green.face([m, at(0.45, -0.26), at(0.80, -0.36), at(1.0, -0.17)], "petal")
                green.face([m, at(1.0, -0.17), at(1.05, 0), at(1.0, 0.17)], "petal")
                green.face([m, at(1.0, 0.17), at(0.80, 0.36), at(0.45, 0.26)], "petal")


def geraniums(n=5):
    """Plants for the garden beds, each about its own foot."""
    green = dict(leaf=leaf_green("Geranium leaf", "4f7238"), petal=leaf_green("Geranium flower", "c02b24"))
    out, nursery = [], bpy.data.collections.new("Nursery")
    for k in range(n):
        b = Body(f"Bed geranium {k}", nursery)
        geranium(b, random.Random(400 + k), 0, 0, 0, 0.19 + 0.012 * k)
        out.append(b.make(green))
    for o in out:
        nursery.objects.unlink(o)
    bpy.data.collections.remove(nursery)
    return out


class Home:
    """One building: its objects, and the joinery, rails and furniture that fill it."""

    panels = 3                # R. Petracco's joinery sheet of June 1935: three square panels one over another, and a light of two panes above
    splash = "cast"           # behind the range and the sink: terrazzo cast on the spot. To save money the whole town went without glazed tiles indoors (Martinoli and Perotti)

    def __init__(self, title, mats, seed=1):
        self.gaps, self.group = [], bpy.data.collections.new(title)        # gaps: where a doorway interrupts the skirting
        bpy.context.scene.collection.children.link(self.group)
        self.mats, self.rnd, g = mats, random.Random(seed), self.group
        self.walls = Body("Walls", g, 0.010)
        self.trim = Body("Sills, copings and surrounds", g, 0.005)
        self.wood = Body("Joinery", g, 0.002)
        self.panes = Body("Glazing", g)
        self.iron = Body("Rails and ironwork", g)
        self.floors = Body("Floors, steps and roofs", g, 0.005)
        self.inner = Body("Rooms", g, 0.004)
        self.soft = Body("Curtains and linen", g)
        self.pads = Body("Upholstery", g, 0.022)
        self.fit = Body("Furniture and fittings", g, 0.003)
        self.fine = Body("Furniture and fittings • door and window gear", g, 0.0012)
        self.yard = Body("Garden walls, gates and paths • inferred", g, 0.006)
        self.green = Body("Potted geraniums • inferred", g)

    def finish(self):
        bodies = (self.walls, self.trim, self.wood, self.panes, self.iron, self.floors, self.inner, self.soft, self.pads, self.fit, self.fine, self.yard, self.green)
        return self.group, self.mats, [b.make(self.mats) for b in bodies if b.f]

    # Openings -------------------------------------------------------------
    def leaf(self, path, s0, s1, z0, z1, d, rows, bars, mat="joinery", kick=0.0, free=1, latch=1.05, stile=0.052, thick=0.042, panels=0, bead=0.02):
        """One hinged sash or door leaf. free is the side that opens: 1 at s1, -1 at s0."""
        b, whole = self.wood, box(s0, z0, s1, z1)
        if panels:
            each = (z1 - z0 - stile * (panels + 1)) / panels
            cuts = [box(s0 + stile * 1.3, z0 + stile + (each + stile) * i, s1 - stile * 1.3, z0 + (each + stile) * (i + 1)) for i in range(panels)]
            b.panel(path, whole.difference(unary_union(cuts)), d + thick / 2, d - thick / 2, mat, mat, mat, mat)
            for q in cuts:
                b.panel(path, q.buffer(0.004, join_style=2), d + 0.007, d - 0.007, mat, mat, mat, mat)
                b.panel(path, q.buffer(-0.035, join_style=2), d + 0.014, d - 0.014, mat, mat, mat, mat)
        else:
            low = z0 + stile * 1.25 + (kick + stile if kick else 0)
            light = box(s0 + stile, low, s1 - stile, z1 - stile)
            hold = [box(s0 - 1, low + (z1 - stile - low) * i / rows - bead / 2, s1 + 1, low + (z1 - stile - low) * i / rows + bead / 2) for i in range(1, rows)]
            hold += [box(s0 + stile + (s1 - s0 - 2 * stile) * i / bars - bead / 2, -99, s0 + stile + (s1 - s0 - 2 * stile) * i / bars + bead / 2, 99) for i in range(1, bars)]
            cut = [light.difference(unary_union(hold)) if hold else light]
            if kick:
                cut.append(box(s0 + stile, z0 + stile * 1.25, s1 - stile, z0 + stile * 1.25 + kick))
            b.panel(path, whole.difference(unary_union(cut)), d + thick / 2, d - thick / 2, mat, mat, mat, mat)
            if kick:
                b.panel(path, cut[1].buffer(0.004, join_style=2), d + 0.008, d - 0.008, mat, mat, mat, mat)
                b.panel(path, cut[1].buffer(-0.04, join_style=2), d + 0.015, d - 0.015, mat, mat, mat, mat)
            self.panes.panel(path, light, d + 0.0015, d - 0.0015, "glass", "glass", "glass", "glass")
        b.block(path, s0 + 0.004, s1 - 0.004, z0 + 0.012, z0 + 0.035, d + thick / 2 + 0.022, d + thick / 2 - 0.004, mat)
        s, z = (s1 - stile / 2 if free > 0 else s0 + stile / 2), z0 + latch
        if latch:
            for k in (1, -1):
                e = d + k * thick / 2
                self.iron.block(path, s - 0.013, s + 0.013, z - 0.07, z + 0.07, max(e, e + k * 0.004), min(e, e + k * 0.004), "steel")
                self.iron.tube([path.map(s, z, e), path.map(s, z, e + k * 0.045)], 0.008, "steel", 8)
                self.iron.tube([path.map(s, z, e + k * 0.045), path.map(s - free * 0.09, z, e + k * 0.048)], 0.008, "steel", 8)
        edge = s0 if free > 0 else s1
        for q in (z0 + 0.18, z1 - 0.18):
            self.iron.tube([path.map(edge, q - 0.035, d - thick / 2 - 0.004), path.map(edge, q + 0.035, d - thick / 2 - 0.004)], 0.007, "steel", 6)

    def swing(self, path, s, w, d, side, angle, z0, z1, **how):
        """A leaf standing open into the room. side is -1 for a leaf hinged at s, 1 for one hinged at s + w."""
        hinge = s if side < 0 else s + w
        p, m = path.frame(hinge)
        t, a = (-m[1], m[0]), radians(angle)
        h = (p[0] + m[0] * d, p[1] + m[1] * d)
        if side < 0:
            q = (h[0] + w * (cos(a) * t[0] - sin(a) * m[0]), h[1] + w * (cos(a) * t[1] - sin(a) * m[1]))
            run, free = Path.poly([h, q]), 1
        else:
            q = (h[0] - w * (cos(a) * t[0] + sin(a) * m[0]), h[1] - w * (cos(a) * t[1] + sin(a) * m[1]))
            run, free = Path.poly([q, h]), -1
        self.leaf(run, 0.0, w, z0, z1, 0.0, free=free, **how)

    def blind(self, path, s, z, w, h, share, d=-0.075):
        """An 'avvolgibile': a wooden roller shutter in side channels, let down by a share of the opening."""
        drop = max(0.10, share * h)
        kit.roller(self.wood, path, s, z, w - 0.02, h, drop, d)
        low = z + h - int(drop / 0.045) * 0.045
        self.wood.block(path, s - w / 2 + 0.012, s + w / 2 - 0.012, low - 0.04, low + 0.001, d + 0.012, d - 0.012, "blind")
        for k in (-1, 1):
            e = s + k * (w / 2 - 0.011)
            for a, c in ((d + 0.032, d + 0.018), (d - 0.018, d - 0.030)):
                self.wood.block(path, e - 0.011, e + 0.011, z + 0.002, z + h - 0.001, a, c, "blind")

    def drape(self, path, s0, s1, z0, z1, d, mat="linen", fold=0.055, deep=0.018):
        """A hanging curtain. Small even folds at the rod; below it they are wide and narrow, run together in places, and wander a little on their way to the hem."""
        ph = self.rnd.uniform(0, 6)
        rnd, folds, rows = random.Random(int(ph * 1e6)), max(3, round((s1 - s0) / fold)), 14
        wide = [rnd.uniform(0.55, 1.6) for _ in range(folds)]
        edge = [sum(wide[:k]) / sum(wide) for k in range(folds + 1)]
        size = [rnd.uniform(0.45, 1.2) * (w ** 0.5) for w in wide]
        fade = [rnd.choice((0.0, 0.0, 0.3, 0.9)) for _ in range(folds)]
        way = [(rnd.uniform(0.15, 0.35), rnd.uniform(0.6, 2.2), rnd.uniform(0, 6.28)) for _ in range(3)]
        n, each, grid = folds * 10, 10, []
        for j in range(rows + 1):
            v = j / rows
            loose = min(1.0, v / 0.30) ** 0.8
            row = []
            for i in range(n + 1):
                k = min(i // each, folds - 1)
                t = i / each - k
                even, own = (k + t) / folds, edge[k] + (edge[k + 1] - edge[k]) * t
                u = even + (own - even) * loose
                u += v * sum(a * sin(b * (k + t) + c + 1.1 * v) for a, b, c in way) / folds * min(1, 4 * min(u, 1 - u))
                big = min(1.15, size[k]) * (1 - fade[k] * v)
                rise = 0.5 - 0.5 * cos(2 * pi * t)
                out = deep * (-0.75 + (0.95 + (2.0 * big - 0.95) * loose) * rise ** 0.85) + 0.003 * sin(7 * v + 1.3 * k)
                s = s0 + (s1 - s0) * (0.5 + (u - 0.5) * (0.93 + 0.07 * v))
                row.append(path.map(max(0.0, min(path.length, s)), z1 + (z0 - z1) * v + 0.003 * sin(2.1 * (k + t)) * v ** 6, d + out))
            grid.append(row)
        for a, b in zip(grid, grid[1:]):
            for i in range(n):
                self.soft.face([a[i], b[i], b[i + 1], a[i + 1]], mat)

    def portiere(self, path, s0, s1, z0, rod, d, folds=8, deep=0.050, mat="heavy", rod_radius=0.014):
        """A heavy curtain on rings, close to the eye. Its folds start even at the rings, swell below them, and wander and run together
        towards the hem, which clears the floor by a finger."""
        rnd, n, rows, top = random.Random(int(s0 * 1000) + folds), folds * 20, 34, rod - 0.030
        pitch, big = (s1 - s0) / folds, [rnd.uniform(0.70, 1.25) for _ in range(2 * folds + 3)]
        way = [(rnd.uniform(0.10, 0.22), rnd.uniform(0.5, 2.4), rnd.uniform(0, 6.28)) for _ in range(4)]
        grid = []
        for j in range(rows + 1):
            v = j / rows
            swell = min(1.0, v / 0.14) ** 0.6
            row = []
            for i in range(n + 1):
                t = i / n * folds
                w = t + v ** 1.4 * sum(a * sin(b * t + c + 1.3 * v) for a, b, c in way) * min(1, 3 * min(t, folds - t) / folds)
                k = min(max(int(2 * w), 0), 2 * folds)
                size = big[k] + (big[k + 1] - big[k]) * (0.5 - 0.5 * cos(pi * min(max(2 * w - k, 0), 1)))
                a = 2 * pi * w
                s = s0 + pitch * (w + (0.10 + 0.13 * swell) * sin(2 * a) * (0.6 + 0.4 * size)) + 0.05 * (t / folds - 0.5) * v
                out = deep * (0.42 + 0.58 * swell) * (1 + (size - 1) * swell) * cos(a) + 0.006 * sin(9 * v + 1.7 * t)
                z = top + (z0 - top) * v - 0.016 * (0.5 + 0.5 * cos(a)) * (1 - v) ** 12 + 0.004 * sin(3 * t) * v ** 8
                row.append(path.map(min(max(s, 0.004), path.length - 0.004), z, d + out))
            grid.append(row)
        for a, b in zip(grid, grid[1:]):
            for i in range(n):
                self.soft.face([a[i], b[i], b[i + 1], a[i + 1]], mat)
        for k in range(folds + 1):                       # a brass ring behind the head of every fold
            c = path.map(min(max(s0 + pitch * (k + 0.5 if k < folds else k - 0.02), 0.01), path.length - 0.01), rod - (0.024 - 0.0024 - rod_radius), d)
            e = path.map(1.0, rod, d + 1.0) - path.map(1.0, rod, d)
            self.iron.tube([(c[0] + 0.024 * sin(q) * e[0], c[1] + 0.024 * sin(q) * e[1], c[2] + 0.024 * cos(q)) for q in (2 * pi * m / 20 for m in range(20))], 0.0024, "brass", 6, closed=True)
            edge = grid[0][min(n, 20 * k + 10)]          # its hook goes into the pleat itself, and into the deeper return at the end
            self.iron.tube([(c[0], c[1], c[2] - 0.024), tuple(edge)], 0.0018, "brass", 8)

    def window(self, run, s, z, w, h, leaves=2, rows=3, bars=1, blind=None, ajar=(), trim="sill", top=0.0, curtain=None, d=-0.17, mat="joinery", mark="chip", joint=None, shade=-0.075):
        """A timber window with roller blind, sill or surround, curtains and, if asked, sashes standing open.

        ajar lists (leaf number, angle). top is the height of a fixed light over the sashes. joint gives the joinery
        its own path and sash edges, as a corner window needs."""
        wall, b, f, into = run.path, self.wood, 0.045, run.t + 0.09
        run.holes.append(rect(s, z, w, h))
        if trim == "sill":
            ledge(self.trim, wall, s - w / 2 - 0.07, s + w / 2 + 0.07, z - 0.05, 0.075, 0.062, mark, into=0.14, lip=0.022)
        elif trim == "band":
            self.surround(wall, rect(s, z, w, h), 0.13, 0.045)
            ledge(self.trim, wall, s - w / 2 - 0.16, s + w / 2 + 0.16, z - 0.075, 0.095, 0.080, mark, into=0.14, lip=0.022)
        elif trim == "box":
            self.surround(wall, rect(s, z, w, h), 0.10, 0.13)
        elif trim == "stud":
            self.studs(wall, s, z, w, h, 0.24, 0.24)
        path, edges = wall, None
        if joint:
            path, edges = joint
            s, w, shade, into, d = path.length / 2, path.length, shade - d, into + d, 0.0
        b.panel(path, rect(s, z, w, h).difference(rect(s, z + f, w - 2 * f, h - 2 * f)), d + 0.035, d - 0.035, mat, mat, mat, mat)
        high = z + h - f
        if top:
            b.block(path, s - w / 2 + f, s + w / 2 - f, high - top - 0.055, high - top, d + 0.035, d - 0.035, mat)
            n = max(1, leaves)
            for k in range(n):
                a = s - w / 2 + f + (w - 2 * f) * k / n
                self.leaf(path, a + 0.002, a + (w - 2 * f) / n - 0.002, high - top + 0.002, high, d, 1, bars, mat, latch=0, stile=0.035)
            high -= top + 0.055
        turned = dict(ajar)
        edges = edges or [s - w / 2 + f + (w - 2 * f) * k / leaves for k in range(leaves + 1)]
        for k, (a, c) in enumerate(zip(edges, edges[1:])):
            free = 1 if k % 2 == 0 and leaves > 1 else -1
            if turned.get(k):
                self.swing(path, a, c - a - 0.004, d, -free, turned[k], z + f, high, rows=rows, bars=bars, mat=mat, latch=(high - z) * 0.42)
            else:
                self.leaf(path, a + 0.002, c - 0.002, z + f + 0.002, high - 0.002, d, rows, bars, mat, free=free, latch=(high - z) * 0.42 if (k % 2 == 0 or leaves == 1) else 0)
        if blind is None:
            blind = self.rnd.choice((0.0, 0.0, 0.08, 0.16, 0.3, 0.42))
        if blind is not False:
            self.blind(path, s, z, w, h, blind, shade)
        if curtain is None:
            curtain = self.rnd.choice(("pair", "pair", "pair", "left", "none"))
        if curtain != "none":
            rod, inside = z + h + 0.08, -into
            lo = z - 0.12 - self.rnd.uniform(0, 0.02)
            span = w * self.rnd.uniform(0.16, 0.30)
            stations = path.cuts(max(0, s - w / 2 - 0.14), min(path.length, s + w / 2 + 0.14), 12)
            self.iron.tube([path.map(q, rod, inside) for q in stations], 0.010, "brass", 8)
            if curtain in ("pair", "left", "drawn"):
                wide = w / 2 + 0.05 if curtain == "drawn" else span
                self.drape(path, s - w / 2 - 0.10, s - w / 2 - 0.10 + wide + 0.06, lo, rod - 0.02, inside)
            if curtain in ("pair", "drawn"):
                wide = w / 2 + 0.05 if curtain == "drawn" else span * self.rnd.uniform(0.8, 1.25)
                self.drape(path, s + w / 2 + 0.10 - wide - 0.06, s + w / 2 + 0.10, lo + 0.01, rod - 0.02, inside)

    def corner(self, run, sc, a, b, z, h, na=2, nb=2, inset=0.17, **how):
        """A window that turns an outside corner at station sc, a metres before it and b metres after it."""
        q = [run.path.map(sc + k, 0, -inset) for k in (-a, 0, b)]
        path, f = Path.poly([(p.x, p.y) for p in q]), 0.045
        c, n = path.at[1], path.length
        edges = [f + (c - f) * k / na for k in range(na)] + [c + (n - f - c) * k / nb for k in range(nb + 1)]
        self.window(run, sc + (b - a) / 2, z, a + b, h, leaves=na + nb, joint=(path, edges), d=-inset, **how)

    def sill(self, path, s, z, w, d=-0.17, ends=(0.13, 0.13)):
        """The terrazzo sill runs past each jamb unless it meets a door."""
        self.trim.block(path, s - w / 2 - ends[0], s + w / 2 + ends[1], z - 0.135, z + 0.004, 0.085, d + 0.03, "chip")

    def arched(self, run, s, z, w, spring, rows=5, bars=2, mat="joinery", d=-0.17, sill=True):
        """A tall fixed light with a round head."""
        run.holes.append(arch(s, z, w, spring))
        kit.casement(self.wood, self.panes, run.path, s, z, w, spring, 1, rows, d, mat, "arch", 0.020, 0.045, 0.035, bars)
        if not sill:
            return
        ledge(self.trim, run.path, s - w / 2 - 0.07, s + w / 2 + 0.07, z - 0.05, 0.075, 0.062, "chip", into=0.14, lip=0.022)

    def studs(self, path, s, z, w, h, side, head, foot=0.0):
        """A flat surround set with a row of small round studs, as drawn on type B. The studs' form is inferred."""
        hole, t = rect(s, z, w, h), self.trim
        frame = box(s - w / 2 - side, z - foot, s + w / 2 + side, z + h + head).difference(hole.buffer(0.001, join_style=2))
        t.panel(path, frame, 0.04, -0.015, "band", "band", "band", "band")
        t.panel(path, frame.difference(box(s - w / 2 - side + 0.045, z - 9, s + w / 2 + side - 0.045, z + h + head - 0.045)), 0.065, 0.0398, "band", "band", "band", "band")
        n = max(3, round(h / 0.36))
        marks = [(s + e * (w / 2 + side / 2 - 0.01), z + h * (k + 0.5) / n) for k in range(n) for e in (-1, 1)]
        if head > 0.3:
            m = max(2, round(w / 0.5))
            marks += [(s - w / 2 + w * (k + 0.5) / m, z + h + head / 2 - 0.01) for k in range(m)]
        for a, b in marks:
            t.panel(path, disc(a, b, 0.062, 20), 0.055, 0.035, "band", "band", "band", "band")
            t.panel(path, disc(a, b, 0.038, 16), 0.075, 0.05, "band", "band", "band", "band")
        ledge(t, path, s - w / 2 - side, s + w / 2 + side, z - 0.06, 0.09, 0.066, "chip", into=0.14, lip=0.022) if not foot else None

    def surround(self, path, hole, wide, out, mat="band"):
        self.trim.panel(path, hole.buffer(wide, join_style=2).difference(hole.buffer(0.001, join_style=2)), out, -0.015, mat, mat, mat, mat)

    def roll(self, path, s, z, w, h, wide=0.13, out=0.10, sides=(1, 1), sill=True, mat="band"):
        """A half-round frame round an opening, as on the block photographed for travel.gr. sides drops the left or right jamb."""
        n, b = 8, self.trim
        prof = [(wide / 2 * (1 - cos(pi * k / n)), out * sin(pi * k / n)) for k in range(n + 1)]
        s0, s1, z1 = s - w / 2, s + w / 2, z + h
        m = max(1, int(w / 0.25))
        for (o, d), (p, e) in zip(prof, prof[1:]):
            q = path.map
            if sides[0]:
                b.face([q(s0 - p, z, e), q(s0 - o, z, d), q(s0 - o, z1 + o, d), q(s0 - p, z1 + p, e)], mat)
            if sides[1]:
                b.face([q(s1 + o, z, d), q(s1 + p, z, e), q(s1 + p, z1 + p, e), q(s1 + o, z1 + o, d)], mat)
            l, r = (1, 1) if sides == (1, 1) else sides
            for k in range(m):
                u, v = k / m, (k + 1) / m
                at = lambda f, x: (s0 - x * l) + (s1 - s0 + x * (l + r)) * f
                b.face([q(at(u, o), z1 + o, d), q(at(v, o), z1 + o, d), q(at(v, p), z1 + p, e), q(at(u, p), z1 + p, e)], mat)
        if sill:
            b.block(path, s0 - wide - 0.05, s1 + wide + 0.05, z - 0.11, z + 0.004, out + 0.05, -0.13, mat, step=0.3)

    def bead(self, path, s, z, h, wide=0.12, out=0.10, mat="band"):
        """One upright half-round moulding."""
        n = 8
        prof = [(s - wide / 2 * cos(pi * k / n), out * sin(pi * k / n)) for k in range(n + 1)]
        for (a, d), (c, e) in zip(prof, prof[1:]):
            self.trim.face([path.map(a, z, d), path.map(c, z, e), path.map(c, z + h, e), path.map(a, z + h, d)], mat)

    def vent(self, run, s, z, w=0.26, h=0.24):
        """A small square air vent with three fixed slats."""
        run.holes.append(rect(s, z, w, h))
        self.trim.panel(run.path, rect(s, z - 0.01, w + 0.02, h + 0.02), -0.20, -0.22, "stove", "stove", "stove", "stove")
        for k in range(3):
            self.trim.block(run.path, s - w / 2 - 0.005, s + w / 2 + 0.005, z + h * (k + 0.5) / 3 - 0.02, z + h * (k + 0.5) / 3 + 0.02, -0.07, -0.10, "coping")

    def oculus(self, run, s, z, r, uprights=1, across=1, wide=0.07, mat="joinery", d=-0.15):
        """A round light with a moulded rim and crossed glazing bars."""
        path, b = run.path, self.wood
        run.holes.append(disc(s, z, r, 128))
        ring = disc(s, z, r, 128).difference(disc(s, z, r - 0.06, 128))
        inner = disc(s, z, r - 0.055, 128)
        off = lambda n: [r * 2 * ((i + 1) / (n + 1) - 0.5) for i in range(n)]
        hold = [box(s + o - 0.011, z - 9, s + o + 0.011, z + 9) for o in off(uprights)]
        hold += [box(s - 9, z + o - 0.011, s + 9, z + o + 0.011) for o in off(across)]
        b.panel(path, ring, d + 0.03, d - 0.03, mat, mat, mat, mat)
        b.panel(path, unary_union(hold).intersection(inner), d + 0.015, d - 0.015, mat, mat, mat, mat)
        self.panes.panel(path, inner, d + 0.0015, d - 0.0015, "glass", "glass", "glass", "glass")
        if wide:
            self.trim.panel(path, disc(s, z, r + wide, 128).difference(disc(s, z, r + 0.001, 128)), 0.04, -0.015, "band", "band", "band", "band")

    def door(self, run, s, z, w, h, leaves=2, rows=5, bars=2, kick=0.45, top=0.0, ajar=(), blind=False, trim=None, d=-0.17, mat="joinery", panels=0, curtain="none", light=1, stile=0.085):
        """A glazed or panelled outer door, with its fixed light above if there is one, on a terrazzo threshold."""
        path, b, f = run.path, self.wood, 0.05
        run.holes.append(rect(s, z, w, h))
        run.doors.append((s - w / 2, s + w / 2, z))
        self.gap(path, s, w, run.t)
        b.panel(path, rect(s, z, w, h).difference(box(s - w / 2 + f, z - 1, s + w / 2 - f, z + h - f)), d + 0.04, d - 0.04, mat, mat, mat, mat)
        high = z + h - f
        if top:
            b.block(path, s - w / 2 + f, s + w / 2 - f, high - top - 0.06, high - top, d + 0.045, d - 0.04, mat)
            for k in range(leaves):
                a = s - w / 2 + f + (w - 2 * f) * k / leaves
                self.leaf(path, a + 0.002, a + (w - 2 * f) / leaves - 0.002, high - top, high, d, 1, light, mat, latch=0, stile=0.035)
            high -= top + 0.06
        each, start, turned = (w - 2 * f) / leaves, s - w / 2 + f, dict(ajar)
        for k in range(leaves):
            a, free = start + k * each, (1 if k % 2 == 0 and leaves > 1 else -1)
            how = dict(rows=rows, bars=bars, kick=kick, mat=mat, panels=panels, stile=stile, thick=0.045, latch=1.02 if k == 0 else 0)
            if turned.get(k):
                self.swing(path, a, each - 0.004, d, -free, turned[k], z + 0.012, high, **how)
            else:
                self.leaf(path, a + 0.002, a + each - 0.002, z + 0.012, high - 0.002, d, free=free, **how)
        # Rebates: a strip over each joint, outside, or daylight shows between the leaves and beside them
        shut = [k for k in range(leaves) if not turned.get(k)]
        for k in shut:
            a = start + k * each
            for q, by in ((a, k > 0 and k - 1 in shut), (a + each, k < leaves - 1)):
                if by and q > a:
                    continue                                      # the next leaf lays the strip they share
                b.block(path, q - 0.012, q + 0.012, z + 0.012, high, d + 0.034, d + 0.0215, mat)
            b.block(path, a, a + each, high - 0.012, high + 0.012, d + 0.034, d + 0.0215, mat)
        self.floors.block(path, s - w / 2, s + w / 2, z - 0.05, z + 0.008, 0.035, -run.t - 0.01, "chip")
        if trim == "band":
            self.surround(path, box(s - w / 2, z - 0.02, s + w / 2, z + h), 0.13, 0.045)
        if blind is not False:
            self.blind(path, s, z + 0.01, w, h, blind)
        if curtain != "none":
            rod, inside = z + h + 0.06, -run.t - 0.09
            self.iron.tube([path.map(s - w / 2 - 0.12, rod, inside), path.map(s + w / 2 + 0.12, rod, inside)], 0.010, "brass", 8)
            self.drape(path, s - w / 2 - 0.10, s - w / 2 + 0.22, z + 0.03, rod - 0.02, inside)

    # Walls, roofs and floors ------------------------------------------------
    def gap(self, path, s, w, t):
        a, c = s - w / 2 + 0.001, s + w / 2 - 0.001
        self.gaps.append(Polygon([tuple(path.map(q, 0, d))[:2] for q, d in ((a, 0.06), (c, 0.06), (c, -t - 0.06), (a, -t - 0.06))]))

    def run(self, path, t, z0, top):
        return Run(self, path, t, z0, top)

    def cap(self, shape, z, over=None, t=0.32, out=0.05, high=0.07, mat="coping", inset=0.0):
        """The thin projecting coping along the outer edge of a roof. over is the part that rises higher."""
        whole = unary_union([shape, over]).buffer(0) if over is not None else shape
        own = lambda q, by: q.intersection(shape.buffer(by, join_style=2, mitre_limit=2)).difference(over.buffer(0.001)) if over is not None else q      # it stops where the higher wall begins
        ring = own(whole.buffer(out, join_style=2, mitre_limit=2).difference(whole.buffer(-t, join_style=2)), out)
        self.trim.slab(ring, z, z + high * 0.55, mat)
        step = own(whole.buffer(out + 0.022, join_style=2, mitre_limit=2).difference(whole.buffer(-t + inset, join_style=2)), out + 0.022)
        self.trim.slab(step, z + high * 0.55, z + high, mat)

    def roof(self, deck, ceiling, top, under="inside"):
        self.floors.slab(deck, ceiling, top - 0.24, "roof", under=under)

    def inside(self, a, b, z0, z1, t=0.10, doors=(), face="inside", back=None):
        """A partition from a to b, thickness t to its left. doors are (centre, width, height, angle)."""
        path = Path.poly([a, b])
        self.inner.wall(path, t, z0, z1, [rect(s, z0, w, h) for s, w, h, _ in doors], face=face, back=back or face, reveal="door")
        for s, w, h, angle in doors:
            self.gap(path, s, w, t)
            frame = box(s - w / 2, z0, s + w / 2, z0 + h).difference(box(s - w / 2 + 0.03, z0 - 1, s + w / 2 - 0.03, z0 + h - 0.03))
            self.wood.panel(path, frame, 0.012, -t - 0.012, "door", "door", "door", "door")
            high = z0 + min(h - 0.032, 2.10)
            how = dict(rows=1, bars=1, mat="door", panels=self.panels, stile=0.095, thick=0.040, latch=1.0)
            if h > 2.3:
                self.wood.block(path, s - w / 2 + 0.03, s + w / 2 - 0.03, high, high + 0.05, 0.012, -t - 0.012, "door")
                self.leaf(path, s - w / 2 + 0.03, s + w / 2 - 0.03, high + 0.05, z0 + h - 0.03, -t / 2, 1, 2, "door", latch=0, stile=0.03)
            if angle:
                self.swing(path, s - w / 2 + 0.032, w - 0.064, -0.02 if t < 0.2 else 0.02 - t, 1 if angle < 0 else -1, abs(angle), z0 + 0.008, high, **how)
            else:
                self.leaf(path, s - w / 2 + 0.032, s + w / 2 - 0.032, z0 + 0.008, high - 0.002, -0.02, **how)

    def screen(self, path, s0, s1, z0, high, t=0.10, ajar=(0, 0), mat="door"):
        """A glazed screen in an opening from s0 to s1: a fixed light on each side, a pair of doors between them, and a row of lights above.
        ajar is how far each of the two doors stands open, in degrees. They open to the left of the path."""
        post, rail, each = 0.055, 2.12, (s1 - s0) / 4
        bays = [(s0 + post, s0 + each - post / 2), (s0 + each + post / 2, s0 + 3 * each - post / 2), (s0 + 3 * each + post / 2, s1 - post)]
        cut = [box(a, z0 - 1, c, z0 + rail) for a, c in bays] + [box(a, z0 + rail + post, c, z0 + high - post) for a, c in bays]
        self.wood.panel(path, box(s0, z0, s1, z0 + high).difference(unary_union(cut)), 0.012, -t - 0.012, mat, mat, mat, mat)
        how, mid = dict(rows=4, bars=1, mat=mat, kick=0.34, stile=0.062, thick=0.038), (bays[1][0] + bays[1][1]) / 2
        for a, c in (bays[0], bays[2]):
            self.leaf(path, a + 0.001, c - 0.001, z0 + 0.004, z0 + rail - 0.001, -t / 2, latch=0, **how)
        for a, c, side, angle in ((bays[1][0], mid, -1, ajar[0]), (mid, bays[1][1], 1, ajar[1])):
            if angle:
                self.swing(path, a + 0.003, c - a - 0.006, 0.02 - t, side, angle, z0 + 0.008, z0 + rail - 0.004, latch=1.0 if side < 0 else 0, **how)
            else:
                self.leaf(path, a + 0.003, c - 0.003, z0 + 0.008, z0 + rail - 0.004, 0.02 - t, free=-side, latch=1.0 if side < 0 else 0, **how)
        for a, c in bays:
            self.leaf(path, a + 0.001, c - 0.001, z0 + rail + post + 0.001, z0 + high - post - 0.001, -t / 2, 1, 1 if c - a < 1 else 2, mat, latch=0, stile=0.03)

    def fitted(self, x, y, z, turn=0, w=1.38, d=0.22, high=2.44, mat="door"):
        """A wardrobe built into the wall, its front standing a hand and a half into the room with round corners. Back at y = 0."""
        r = 0.13
        plan = unary_union([box(-w / 2, 0, w / 2, d - r), box(-w / 2 + r, 0, w / 2 - r, d), Point(-w / 2 + r, d - r).buffer(r, 16), Point(w / 2 - r, d - r).buffer(r, 16)])
        with Put(self.wood, x, y, z, turn) as b:
            b.slab(plan.intersection(box(-9, 0, 9, d - 0.03)), 0, 0.09, "chip")
            b.slab(plan, 0.09, high - 0.04, mat)
            b.slab(plan.union(box(-w / 2 - 0.018, 0, w / 2 + 0.018, 0.012)).buffer(0.018, 16).intersection(box(-9, 0, 9, 9)), high - 0.0399, high, mat)
            front, half = Path.poly([(w / 2 - r, d), (-w / 2 + r, d)]), w / 2 - r
            for a, c in ((0.004, half - 0.0015), (half + 0.0015, 2 * half - 0.004)):
                for z0, z1 in ((0.12, 1.92), (1.93, high - 0.07)):
                    b.panel(front, box(a, z0, c, z1), 0.017, 0.0, mat, mat, mat, mat)
                    b.panel(front, box(a + 0.06, z0 + 0.06, c - 0.06, z1 - 0.06), 0.0215, 0.016, mat, mat, mat, mat)
        with Put(self.iron, x, y, z, turn) as b:
            for u in (-0.030, 0.030):
                b.tube([(u, d + 0.017, 0.98), (u, d + 0.045, 0.985), (u, d + 0.045, 1.115), (u, d + 0.017, 1.12)], 0.0055, "steel", 10)
                b.tube([(u, d + 0.017, 2.00), (u, d + 0.038, 2.00)], 0.0075, "steel", 12)

    def room(self, shape, z, high, mat="tile", skirt="chip", lamp=True, cord=0.75):
        """Floor finish, skirting and a pendant for one room."""
        self.floors.slab(shape, z - 0.03, z + 0.004, mat)
        ring = shape.buffer(-0.001).difference(unary_union([shape.buffer(-0.016, join_style=2)] + self.gaps))
        self.inner.slab(ring, z, z + 0.11, skirt)
        if lamp:
            p = shape.representative_point() if not shape.contains(shape.centroid) else shape.centroid
            self.pendant(p.x, p.y, high, cord)

    def pendant(self, x, y, z, cord=0.7):
        self.fit.turned(x, y, [(0, z), (0.05, z), (0.045, z - 0.03), (0, z - 0.035)], "brass", 20)
        self.fit.tube([(x, y, z), (x, y, z - cord)], 0.005, "brass", 6)
        low = z - cord
        self.fit.turned(x, y, [(0.03, low + 0.04), (0.035, low), (0.12, low - 0.035), (0.17, low - 0.10), (0.165, low - 0.105), (0.11, low - 0.045), (0.0, low - 0.012)], "milk", 28)
        self.fit.turned(x, y, [(0, low - 0.02), (0.028, low - 0.05), (0.03, low - 0.085), (0, low - 0.115)], "glaze", 14)

    def canopy(self, shape, z, high=0.16, mat="wall", edge="coping"):
        """A thin concrete canopy with a drip groove under its edge."""
        self.floors.slab(shape, z, z + high - 0.035, mat)
        self.trim.slab(shape.buffer(0.02, join_style=2), z + high - 0.035, z + high, edge)

    def lamp(self, path, s, z, d=0.0):
        """An outdoor bracket lamp with an opal globe. Its form is inferred."""
        p = path.map(s, z, d + 0.17)
        self.iron.tube([path.map(s, z, d), path.map(s, z, d + 0.02)], 0.05, "iron", 16)
        self.iron.tube([path.map(s, z, d), path.map(s, z + 0.03, d + 0.10), tuple(p)], 0.011, "iron", 8)
        self.fit.turned(p.x, p.y, [(0, p.z - 0.21)] + [(0.10 * sin(pi * k / 12), p.z - 0.11 - 0.10 * cos(pi * k / 12)) for k in range(1, 12)] + [(0.035, p.z - 0.012), (0.045, p.z), (0, p.z + 0.005)], "milk", 24)

    # Rails and steps --------------------------------------------------------
    def rail(self, pts, high=0.90, bars=4, every=1.35, r=0.021, mat="rail", feet=True, ends=True, low=0.16, seats=None):
        """Tubular rail along points (x, y, floor level): horizontal tubes on round posts. seats: beside a flight, the height of the tread under each post; None where
        the rail it joins already has one."""
        for k in range(bars):
            z = low + (high - low) * k / (bars - 1)
            self.iron.tube([(x, y, q + z) for x, y, q in pts], r if k == bars - 1 else r * 0.72, mat, 10)
        run = [0.0]
        for a, b in zip(pts, pts[1:]):
            run.append(run[-1] + hypot(b[0] - a[0], b[1] - a[1]))
        n = len(seats) - 1 if seats is not None else max(1, round(run[-1] / every))
        for k in range(n + 1):
            if not ends and k in (0, n):
                continue
            s = run[-1] * k / n
            i = min(next((j for j in range(len(pts) - 1) if s <= run[j + 1] + 1e-9), len(pts) - 2), len(pts) - 2)
            u = (s - run[i]) / max(run[i + 1] - run[i], 1e-9)
            x, y, q = (pts[i][c] + (pts[i + 1][c] - pts[i][c]) * u for c in range(3))
            seat = q if seats is None else seats[k]
            if seat is None:
                continue
            self.iron.tube([(x, y, seat - 0.01), (x, y, q + high)], r * 0.95, mat, 10)
            if feet:
                self.iron.turned(x, y, [(0, seat + 0.012), (0.042, seat + 0.012), (0.045, seat - 0.002)], mat, 14)

    def flight(self, x, y, turn, wide, count, top, tread=0.30, rise=None, mat="chip", side=None, foot=-0.05, solid=False):
        """Straight steps falling away from the edge at (x, y). turn is the compass angle of descent from +x, in degrees."""
        rise = rise or top / (count + 1)
        with Put(self.floors, x, y, 0, turn) as b:
            if solid:
                # One stepped core. Adjacent blocks share internal walls and
                # give every buried joint a four-face edge when bevelled.
                run = count * tread
                profile = [(i * tread, top - rise * (k + 1) - 0.045) for k in range(count) for i in (k, k + 1)]
                edge = Path.poly([(0, -wide / 2 + 0.006), (run, -wide / 2 + 0.006)])
                finish = side or mat
                b.panel(edge, Polygon(profile + [(run, foot), (0, foot)]), 0.0, -wide + 0.012, finish, finish, finish, finish, step=99)
            for k in range(count):
                z = top - rise * (k + 1)
                if not solid:
                    b.slab(box(k * tread, -wide / 2 + 0.006, (k + 1) * tread, wide / 2 - 0.006), foot, z - 0.045, side or mat)
                b.slab(box(k * tread - 0.02, -wide / 2, (k + 1) * tread + 0.025, wide / 2), z - 0.0449, z, mat)

    def stair(self, x, y, turn, wide, count, z0, rise, tread, side="wall", soffit=0.17, solid=False):
        """A concrete flight that climbs along turn from the middle of its first riser. solid closes it down to the ground."""
        n = count
        top = [(k * tread + e * tread, z0 + rise * (k + 1) - 0.045) for k in range(n) for e in (0, 1)]
        slope = rise / tread
        if solid:
            low = [(n * tread, -0.3), (0, -0.3)]
        else:
            low = [(n * tread, z0 + rise * n - 0.045 - soffit), (n * tread - 0.02, z0 + rise * n - soffit - 0.10), (max(0.25, 0.0), z0 + 0.25 * slope - 0.02), (0, z0 - 0.02 if z0 > 0.3 else -0.3)]
        with Put(self.floors, x, y, 0, turn) as b:
            line = Path.poly([(0, -wide / 2 + 0.004), (n * tread, -wide / 2 + 0.004)])
            b.panel(line, Polygon(top + low).buffer(0), 0.0, -wide + 0.008, side, side, side, side, step=99)
            for k in range(n):
                z = z0 + rise * (k + 1)
                b.slab(box(k * tread - 0.022, -wide / 2, (k + 1) * tread + (0.0 if k < n - 1 else -0.001), wide / 2), z - 0.0449, z - 0.001 * (k == n - 1), "chip")

    def parapet(self, pts, high=0.90, below=0.20, t=0.12, mat="band", cap="coping", lip=0.03, ribs=0.0, field="wall"):
        """A solid guard beside stairs and balconies. pts are (x, y, tread level) along its outer face. With ribs, its outer face is a row of
        sunk panels in the colour of the house, between pale posts about that far apart and over a pale border along the foot."""
        path = Path.poly([p[:2] for p in pts])
        run = [(s, p[2]) for s, p in zip(path.at, pts)]
        band = lambda a, b: Polygon([(s, z + a) for s, z in run] + [(s, z + b) for s, z in reversed(run)]).buffer(0)
        self.walls.panel(path, band(-below, high - 0.05), 0.0, -t, field if ribs else mat, mat, mat, mat, step=99)
        if ribs:
            self.trim.panel(path, band(-below + 0.0005, 0.06), 0.018, -0.01, mat, mat, mat, mat, step=99)
            posts = [path.at[0] + 0.05, path.at[-1] - 0.05]
            for a, b in zip(path.at, path.at[1:]):
                n = max(1, round((b - a) / ribs))
                posts += [a + (b - a) * k / n for k in range(n) if k or a > path.at[0]]
            for s in posts:
                self.trim.panel(path, band(0.0595, high - 0.0505).intersection(box(s - 0.055, -99, s + 0.055, 99)), 0.018, -0.01, mat, mat, mat, mat, step=99)
        self.trim.panel(path, band(high - 0.0499, high), lip, -t - lip, cap, cap, cap, cap, step=99)

    def bank(self, shape, z, mat="chip", body="plinth", lip=0.03, foot=-0.05):
        """A landing or terrace: a rendered body under a terrazzo edge."""
        self.floors.slab(shape.buffer(-0.02, join_style=2), foot, z - 0.055, body)
        self.floors.slab(shape.buffer(lip, join_style=2), z - 0.0549, z - 0.004, mat)

    def downpipe(self, x, y, top, out, foot=0.05):
        """A zinc rainwater pipe. out is the unit vector away from the wall."""
        px, py = x + out[0] * 0.07, y + out[1] * 0.07
        self.iron.tube([(px, py, foot + 0.12), (px, py, top - 0.35)], 0.042, "zinc", 12)
        self.iron.tube([(px, py, foot + 0.14), (px + out[0] * 0.05, py + out[1] * 0.05, foot + 0.06), (px + out[0] * 0.16, py + out[1] * 0.16, foot + 0.03)], 0.042, "zinc", 12)
        self.iron.turned(px, py, [(0.045, top - 0.40), (0.05, top - 0.34), (0.11, top - 0.20), (0.115, top - 0.10), (0.10, top - 0.10), (0, top - 0.16)], "zinc", 14)
        self.iron.tube([(px, py, top - 0.15), (x - out[0] * 0.25, y - out[1] * 0.25, top - 0.13)], 0.04, "zinc", 10)
        for z in (0.9, 0.5 * top + 0.3, top - 0.7):
            self.iron.tube([(px, py, foot + z - 0.012), (px, py, foot + z + 0.012)], 0.048, "zinc", 12)

    def chimney(self, x, y, z, w=0.75, d=0.45, high=0.75, turn=0):
        """The low stack with a pierced lantern that the workers' section draws."""
        with Put(self.walls, x, y, z, turn) as b:
            b.cube(-w / 2, -d / 2, 0, w / 2, d / 2, high * 0.55, "wall")
            b.cube(-w / 2 - 0.05, -d / 2 - 0.05, high * 0.55, w / 2 + 0.05, d / 2 + 0.05, high * 0.63, "coping")
            n = 4
            for k in range(n + 1):
                u = -w / 2 + 0.05 + (w - 0.1) * k / n
                for v in (-d / 2 + 0.05, d / 2 - 0.05):
                    b.cube(u - 0.045, v - 0.045, high * 0.63, u + 0.045, v + 0.045, high * 0.86, "wall")
            b.cube(-w / 2 + 0.10, -d / 2 + 0.10, high * 0.63, w / 2 - 0.10, d / 2 - 0.10, high * 0.86, "stove")
            b.cube(-w / 2 - 0.07, -d / 2 - 0.07, high * 0.86, w / 2 + 0.07, d / 2 + 0.07, high, "coping")

    # Furniture ----------------------------------------------------------------
    def table(self, x, y, z, w=1.3, d=0.85, turn=0, mat="oak", round_=False, high=0.76, spread=None):
        with Put(self.fit, x, y, z, turn) as b:
            if round_:
                b.turned(0, 0, [(0, high), (w / 2 - 0.01, high), (w / 2, high - 0.012), (w / 2 - 0.015, high - 0.032), (0, high - 0.032)], mat, 48)
                b.turned(0, 0, [(0.30, 0), (0.30, 0.03), (0.07, 0.07), (0.055, 0.35), (0.075, high - 0.10), (0.20, high - 0.032)], mat, 24)
            else:
                top = "oak_along" if mat == "oak" else mat                # the grain of the top and its rail runs along the table, on the edges too
                if spread:                                                # the cloth's fold is rounder than a square edge: the board under it is cut back a little, so that no wood comes through
                    b.slab(tovaglia.board(w, d), high - 0.03, high, top)
                else:
                    b.cube(-w / 2, -d / 2, high - 0.03, w / 2, d / 2, high, top)
                b.cube(-w / 2 + 0.05, -d / 2 + 0.05, high - 0.12, w / 2 - 0.05, d / 2 - 0.05, high - 0.0301, top)
                for i in (-1, 1):
                    for j in (-1, 1):
                        cx, cy = i * (w / 2 - 0.075), j * (d / 2 - 0.075)
                        b.turned(cx, cy, [(0.018, 0), (0.030, high - 0.12)], mat, 4)
        if spread:                                                      # what hangs has fallen as cloth falls (tovaglia.py)
            look = tovaglia.woven("Table cotton, striped", "ebe3d2", "5b7c9a") if spread == "check" else tovaglia.woven("Table cotton, white", "f1ede3")
            tovaglia.lay(self.group, x, y, z + high, w, d, turn, look)

    def chair(self, x, y, z, turn=0, mat="oak", seat="oak"):
        """A plain dining chair of the period. It faces +y."""
        with Put(self.fit, x, y, z, turn + self.rnd.uniform(-5, 5)) as b:
            for i in (-1, 1):
                b.tube([(i * 0.185, 0.185, 0), (i * 0.18, 0.18, 0.44)], 0.017, mat, 8)
                b.tube([(i * 0.18, -0.225, 0), (i * 0.18, -0.19, 0.44), (i * 0.175, -0.225, 0.70), (i * 0.165, -0.275, 0.88)], 0.016, mat, 8)
                b.tube([(i * 0.182, 0.18, 0.20), (i * 0.18, -0.20, 0.20)], 0.010, mat, 6)
            b.tube([(-0.182, 0.0, 0.20), (0.182, 0.0, 0.20)], 0.010, mat, 6)
            b.slab(Polygon([(-0.20, -0.20), (0.20, -0.20), (0.22, 0.215), (-0.22, 0.215)]), 0.432, 0.458, seat)
            for lo, hi in ((0.60, 0.65), (0.78, 0.875)):
                y0, y1 = -0.205 - (lo - 0.44) * 0.17, -0.205 - (hi - 0.44) * 0.17
                b.face([(-0.17, y0, lo), (0.17, y0, lo), (0.165, y1, hi), (-0.165, y1, hi)], mat)
                b.face([(0.17, y0 - 0.016, lo), (-0.17, y0 - 0.016, lo), (-0.165, y1 - 0.016, hi), (0.165, y1 - 0.016, hi)], mat)
                b.face([(-0.165, y1, hi), (0.165, y1, hi), (0.165, y1 - 0.016, hi), (-0.165, y1 - 0.016, hi)], mat)
                b.face([(0.17, y0, lo), (-0.17, y0, lo), (-0.17, y0 - 0.016, lo), (0.17, y0 - 0.016, lo)], mat)

    def armchair(self, x, y, z, turn=0, w=0.74, seats=1, mat="uphol"):
        """A low upholstered chair, or a settee for two, with bent wooden arms. It faces +y."""
        wide = w + 0.56 * (seats - 1)
        with Put(self.pads, x, y, z, turn) as b:
            for k in range(seats):
                a = -wide / 2 + 0.07 + (wide - 0.14) * k / seats
                c = a + (wide - 0.14) / seats
                b.slab(box(a + 0.004, -0.28, c - 0.004, 0.36), 0.25, 0.42, mat)
                q = Path.poly([(a + 0.004, -0.22), (c - 0.004, -0.22)])
                b.profile(q, [(0.0, 0.40), (0.0, 0.39), (0.17, 0.39), (0.30, 0.80), (0.27, 0.86), (0.18, 0.86), (0.13, 0.80)][1:], mat)
        with Put(self.fit, x, y, z, turn) as b:
            for i in (-1, 1):
                u = i * (wide / 2 - 0.03)
                b.tube([(u, 0.33, 0.0), (u, 0.36, 0.30), (u, 0.33, 0.52), (u, 0.22, 0.575), (u, -0.30, 0.545), (u, -0.42, 0.48), (u, -0.44, 0.0)], 0.022, "walnut", 10)
            b.cube(-wide / 2 + 0.05, -0.30, 0.19, wide / 2 - 0.05, 0.35, 0.25, "walnut")

    def sideboard(self, x, y, z, turn=0, w=1.6, d=0.46, high=0.95, mat="walnut", doors=3):
        """A credenza with rounded ends. Its back is at y = 0 and it faces +y."""
        r = 0.16
        plan = box(-w / 2, 0, w / 2, d).difference(unary_union([box(-w / 2, d - r, -w / 2 + r, d), box(w / 2 - r, d - r, w / 2, d)]))
        plan = unary_union([plan, Point(-w / 2 + r, d - r).buffer(r, 12), Point(w / 2 - r, d - r).buffer(r, 12)])
        with Put(self.fit, x, y, z, turn) as b:
            b.slab(plan.buffer(-0.03), 0, 0.09, "stove")
            b.slab(plan, 0.09, high - 0.035, mat)
            b.slab(plan.buffer(0.012), high - 0.0349, high, mat)
            for k in range(doors):
                a = -w / 2 + r + (w - 2 * r) * k / doors
                c = a + (w - 2 * r) / doors
                b.cube(a + 0.004, d, 0.12, c - 0.004, d + 0.014, high - 0.24, mat)
                b.cube(a + 0.004, d, high - 0.225, c - 0.004, d + 0.014, high - 0.06, mat)
                b.turned((a + c) / 2, d + 0.03, [(0, high - 0.155), (0.014, high - 0.15), (0.014, high - 0.13), (0, high - 0.125)], "brass", 12)
                b.turned(c - 0.05, d + 0.03, [(0, high * 0.5), (0.013, high * 0.5 + 0.005), (0.013, high * 0.5 + 0.06), (0, high * 0.5 + 0.065)], "brass", 12)

    def cupboard(self, x, y, z, turn=0, w=1.2, d=0.55, high=1.95, mat="walnut", doors=2):
        with Put(self.fit, x, y, z, turn) as b:
            b.cube(-w / 2 + 0.03, 0.02, 0, w / 2 - 0.03, d - 0.03, 0.08, mat)
            b.cube(-w / 2, 0, 0.08, w / 2, d, high - 0.05, mat)
            b.cube(-w / 2 - 0.02, 0, high - 0.0499, w / 2 + 0.02, d + 0.03, high, mat)
            for k in range(doors):
                a, c = -w / 2 + w * k / doors + 0.01, -w / 2 + w * (k + 1) / doors - 0.01
                b.cube(a, d, 0.11, c, d + 0.018, high - 0.08, mat)
                b.turned(c - 0.05 if k == 0 else a + 0.05, d + 0.035, [(0, high * 0.5), (0.014, high * 0.5 + 0.005), (0.014, high * 0.5 + 0.07), (0, high * 0.5 + 0.075)], "brass", 12)

    def bed(self, x, y, z, turn=0, w=0.95, long=2.0, cover="wool", mat="walnut"):
        """The head is at y = 0 and the bed runs along +y."""
        with Put(self.fit, x, y, z, turn) as b:
            for yy, hi in ((0.0, 1.02), (long, 0.62)):
                b.cube(-w / 2, yy - 0.02, 0.30, w / 2, yy + 0.015, hi, mat)
                for i in (-1, 1):
                    b.cube(i * w / 2 - 0.03, yy - 0.03, 0, i * w / 2 + 0.03, yy + 0.025, hi + 0.03, mat)
            for i in (-1, 1):
                b.cube(i * (w / 2 - 0.012) - 0.012, 0.015, 0.22, i * (w / 2 - 0.012) + 0.012, long - 0.02, 0.36, mat)
        with Put(self.pads, x, y, z, turn) as b:
            b.cube(-w / 2 + 0.03, 0.03, 0.33, w / 2 - 0.03, long - 0.05, 0.53, "sheet")
            n = 1 if w < 1.3 else 2
            for k in range(n):
                c = (k - (n - 1) / 2) * w / n
                b.cube(c - min(0.34, w / n / 2 - 0.05), 0.07, 0.535, c + min(0.34, w / n / 2 - 0.05), 0.46, 0.655, "sheet")
            b.cube(-w / 2 - 0.004, 0.62, 0.38, w / 2 + 0.004, long - 0.03, 0.556, cover)
            b.cube(-w / 2 - 0.008, 0.50, 0.40, w / 2 + 0.008, 0.70, 0.565, "sheet")

    def fine_bed(self, x, y, z, turn=0, w=1.60, long=2.02, cover="cover", mat="walnut", seed=1):
        """A double bed of the thirties in walnut: a wide headboard with round shoulders, a low foot, and bedding that has hung and settled."""
        c, s = cos(radians(turn)), sin(radians(turn))
        at = lambda u, v, up: (x + u * c - v * s, y + u * s + v * c, z + up)
        rounded = lambda x0, z0, x1, z1, r: unary_union([box(x0, z0, x1, z1 - r), box(x0 + r, z0, x1 - r, z1), Point(x0 + r, z1 - r).buffer(r, 16), Point(x1 - r, z1 - r).buffer(r, 16)])
        with Put(self.fit, x, y, z, turn) as b:
            for v, wide, high, r in ((0.0, w / 2 + 0.05, 0.96, 0.16), (long + 0.045, w / 2 + 0.03, 0.50, 0.10)):
                line = Path.poly([(-2, v), (2, v)])
                b.panel(line, rounded(2 - wide, 0.09, 2 + wide, high, r), 0.0, -0.045, mat, mat, mat, mat)
                b.cube(-wide + 0.05, v + 0.006, 0, wide - 0.05, v + 0.039, 0.0899, "stove")
            for i in (-1, 1):
                b.cube(i * (w / 2 + 0.006) - 0.014, 0.045, 0.20, i * (w / 2 + 0.006) + 0.014, long + 0.045, 0.36, mat)
        bedding.make(self.soft, lambda u, v, up: at(u, v + 0.045, up), w - 0.02, long, 0.50, seed, "bed_linen", cover, None)

    def picture(self, path, s, z, w, h, d):
        """A framed print of sea and hill, in flat tones."""
        f = self.fit
        f.panel(path, rect(s, z, w, h).difference(rect(s, z + 0.025, w - 0.05, h - 0.05)), d + 0.022, d, "walnut", "walnut", "walnut", "walnut")
        f.panel(path, rect(s, z + 0.024, w - 0.048, h - 0.048), d + 0.008, d + 0.001, "paper", "paper", "paper", "paper")
        a, c = s - w / 2 + 0.09, s + w / 2 - 0.09
        f.panel(path, box(a, z + 0.09, c, z + h * 0.42), d + 0.0095, d + 0.007, "ink", "ink", "ink", "ink")
        f.panel(path, Polygon([(a, z + h * 0.42), (c, z + h * 0.42), (c, z + h * 0.52), (a + (c - a) * 0.62, z + h * 0.66), (a + (c - a) * 0.3, z + h * 0.5)]), d + 0.0095, d + 0.007, "book_c", "book_c", "book_c", "book_c")

    def rugs(self, x, y, z, w, d, turn=0):
        with Put(self.soft, x, y, z, turn) as b:
            whole, field = box(-w / 2, -d / 2, w / 2, d / 2), box(-w / 2 + 0.16, -d / 2 + 0.16, w / 2 - 0.16, d / 2 - 0.16)
            b.slab(whole.difference(field), 0.004, 0.013, "rug_edge")
            line = field.buffer(-0.08, join_style=2).difference(field.buffer(-0.11, join_style=2))
            b.slab(field.difference(line), 0.004, 0.0135, "rug")
            b.slab(line, 0.004, 0.0135, "rug_edge")

    def radio(self, x, y, z, turn=0):
        with Put(self.fit, x, y, z, turn) as b:
            front = Path.poly([(0.24, 0.12), (-0.24, 0.12)])
            shape = unary_union([box(0, 0, 0.48, 0.24), Polygon([(0.24 + 0.24 * cos(pi * k / 24), 0.24 + 0.11 * sin(pi * k / 24)) for k in range(25)])]).buffer(0)
            b.panel(front, shape, 0, -0.24, "walnut", "walnut", "walnut", "walnut")
            b.panel(front, box(0.05, 0.12, 0.43, 0.28), 0.003, -0.01, "cloth_radio", "cloth_radio", "cloth_radio", "cloth_radio")
            b.panel(front, box(0.13, 0.055, 0.35, 0.10), 0.004, -0.01, "paper", "paper", "paper", "paper")
            for k in (0.07, 0.41):
                q = front.map(k, 0.075, 0.0)
                b.tube([tuple(q), (q.x, q.y + 0.02, q.z)], 0.016, "stove", 14)

    def dishes(self, x, y, z):
        """An enamelled jug, two glasses and a bowl of lemons."""
        from math import exp
        f = self.fit
        self.mats.setdefault("enamel_cream", M.paint("Cream enamel", "e9e2cf", 0.16))
        self.mats.setdefault("enamel_blue", M.paint("Blue enamel rim", "2b3f63", 0.18))

        # The jug: a tapered body drawn out at the lip, a strap handle opposite, a dark blue edge.
        steps, lip = 72, 2.5
        pull = lambda a, h: 0.021 * exp(-(((a - lip + pi) % (2 * pi) - pi) / 0.36) ** 2) * max(0, min(1, (h - 0.150) / 0.055)) ** 1.5
        at = lambda r, h, a: (x + (r + pull(a, h)) * cos(a), y + (r + pull(a, h)) * sin(a), z + h + 0.35 * pull(a, h))
        skin = soft([(0, 0), (0.056, 0), (0.063, 0.004), (0.068, 0.030), (0.066, 0.075), (0.056, 0.130), (0.049, 0.165), (0.051, 0.190), (0.055, 0.205)]) + soft([(0.053, 0.205), (0.048, 0.188), (0.046, 0.165), (0.053, 0.130), (0.063, 0.075), (0.064, 0.030), (0, 0.006)])
        turn = [2 * pi * k / steps for k in range(steps)]
        for (r0, h0), (r1, h1) in zip(skin, skin[1:]):
            for a, c in zip(turn, turn[1:] + [2 * pi]):
                quad = [at(r0, h0, a), at(r0, h0, c), at(r1, h1, c), at(r1, h1, a)]
                f.face(quad[1:] if r0 == 0 else quad[:3] if r1 == 0 else quad, "enamel_cream")
        f.tube([at(0.054, 0.205, a) for a in turn], 0.0028, "enamel_blue", 8, closed=True)
        u, v = cos(lip + pi), sin(lip + pi)
        grip = [(0.050, 0.186), (0.074, 0.192), (0.096, 0.176), (0.103, 0.142), (0.098, 0.105), (0.082, 0.074), (0.064, 0.060)]
        for w in (-0.0045, 0.0, 0.0045):
            f.tube([(x + r * u - w * v, y + r * v + w * u, z + h) for r, h in soft(grip)], 0.0036, "enamel_blue", 8)

        for a, b in ((0.16, 0.05), (0.20, -0.09)):
            self.panes.turned(x + a, y + b, [(0.026, z), (0.032, z + 0.10), (0.030, z + 0.10), (0.024, z + 0.004), (0, z + 0.004)], "glass", 48)
        f.turned(x - 0.24, y + 0.04, soft([(0, z), (0.05, z), (0.055, z + 0.012), (0.10, z + 0.032), (0.13, z + 0.06), (0.126, z + 0.062), (0.05, z + 0.02), (0, z + 0.018)]), "glaze", 64)
        # Lemons are photographic scans (scans.py). They lie on their sides, each its own way.
        lie = []
        for a, b, c, way, tip, big in ((-0.052, -0.016, 0.050, 0.5, 0.06, 1.0), (0.030, 0.048, 0.052, 2.4, -0.10, 0.94), (0.036, -0.040, 0.050, 4.0, 0.12, 1.03), (-0.004, 0.004, 0.092, 1.2, 0.20, 0.97)):
            along = Vector((cos(way) * cos(tip), sin(way) * cos(tip), sin(tip)))
            lie.append(Matrix.Translation((x - 0.24 + a, y + 0.04 + b, z + c)) @ along.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(3.1 * way, 4, "Z") @ Matrix.Scale(0.94 * big, 4))
        self.group.objects.link(bpy.data.objects.new("Lemons in a bowl", scans.heap("lemon", "Lemons in a bowl", lie, 1.0)))

    def books(self, x, y, z, turn=0, n=9):
        with Put(self.fit, x, y, z, turn) as b:
            u = 0
            for k in range(n):
                w, h = self.rnd.uniform(0.018, 0.04), self.rnd.uniform(0.17, 0.25)
                b.cube(u, 0, 0, u + w - 0.001, 0.15, h, self.rnd.choice(("book_a", "book_b", "book_c", "paper")))
                u += w

    def kitchen(self, x, y, z, turn=0, w=1.9, mirror=False, sill=None):
        """An enamelled cooking range and a stone sink. Back at y = 0. The fittings are inferred.
        sill: the sink stands under a window whose sill is that high. mirror: the range is on the other side."""
        with Put(self.fit, x, y, z, turn, mirror) as b:
            if sill:
                b.cube(-w / 2, 0.012, 0.80, -w / 2 + 1.12, 0.024, 1.34, self.splash)
                b.cube(-w / 2 + 1.12, 0.012, 0.80, w / 2 + 0.03, 0.024, sill - 0.035, self.splash)
            else:
                b.cube(-w / 2, 0.012, 0.80, w / 2 + 0.03, 0.020, 1.34, self.splash)
            b.cube(-w / 2 + 0.03, 0.0, 0, -w / 2 + 0.72, 0.52, 0.08, "stove")
            b.cube(-w / 2, 0.0, 0.08, -w / 2 + 0.75, 0.56, 0.80, "enamel")
            b.cube(-w / 2 - 0.02, 0.0, 0.8001, -w / 2 + 0.77, 0.58, 0.83, "stove")
            for k in (0.18, 0.55):
                b.turned(-w / 2 + k, 0.28, [(0, 0.836), (0.11, 0.836), (0.115, 0.83)], "steel", 24)
            for u0, u1, v0, v1 in ((0.04, 0.27, 0.46, 0.66), (0.04, 0.27, 0.13, 0.43), (0.30, 0.71, 0.30, 0.66), (0.30, 0.71, 0.13, 0.27)):
                b.cube(-w / 2 + u0 - 0.005, 0.5601, v0 - 0.005, -w / 2 + u1 + 0.005, 0.5615, v1 + 0.005, "stove")
                b.cube(-w / 2 + u0, 0.5601, v0, -w / 2 + u1, 0.580, v1, "enamel")
                b.tube([(-w / 2 + u0 + 0.04, 0.598, v1 - 0.04), (-w / 2 + u0 + 0.15, 0.598, v1 - 0.04)], 0.007, "steel", 8)
            b.tube([(-w / 2 + 0.1, 0.60, 0.70), (-w / 2 + 0.65, 0.60, 0.70)], 0.010, "steel", 8)
            b.tube([(-w / 2 + 0.36, 0.12, 0.83), (-w / 2 + 0.36, 0.12, 2.35), (-w / 2 + 0.36, -0.05, 2.45)], 0.055, "stove", 14)
            b.cube(-w / 2 + 0.80, 0.0, 0, -w / 2 + 0.92, 0.55, 0.78, "inside")
            b.cube(w / 2 - 0.12, 0.0, 0, w / 2, 0.55, 0.78, "inside")
            basin = box(-w / 2 + 0.80, 0, w / 2 + 0.03, 0.60)
            hollow = box(-w / 2 + 0.95, 0.09, w / 2 - 0.35, 0.50)
            b.slab(basin.difference(hollow), 0.78, 0.88, "marble")
            b.slab(hollow.buffer(0.01), 0.74, 0.79, "marble")
            b.tube([(-w / 2 + 1.2, -0.02, 1.10), (-w / 2 + 1.2, 0.14, 1.10), (-w / 2 + 1.2, 0.16, 1.03)], 0.011, "brass", 10)
            if sill:
                return
            b.cube(-w / 2 + 0.8, 0.0, 1.55, w / 2, 0.24, 1.575, "oak")
            for k in range(5):
                b.turned(-w / 2 + 0.95 + 0.19 * k, 0.12, [(0, 1.575), (0.05, 1.575), (0.055, 1.66 + 0.02 * (k % 3)), (0.03, 1.69 + 0.02 * (k % 3)), (0, 1.70 + 0.02 * (k % 3))], ("glaze", "glazed_blue", "glaze", "pot", "glaze")[k], 18)

    def shelf(self, x, y, z, turn=0, w=0.9):
        """Two oak boards on iron brackets, with cups on hooks, plates on edge and three tins."""
        with Put(self.fit, x, y, z, turn) as b:
            for up in (0.0, 0.34):
                b.cube(-w / 2, 0.002, up, w / 2, 0.21, up + 0.022, "oak")
                for u in (-w / 2 + 0.10, w / 2 - 0.10):
                    b.tube([(u, 0.012, up - 0.15), (u, 0.012, up - 0.004), (u, 0.19, up - 0.004)], 0.006, "stove", 8)
                    b.tube([(u, 0.012, up - 0.14), (u, 0.16, up - 0.006)], 0.005, "stove", 8)
            for k in range(5):
                u = -w / 2 + 0.14 + k * (w - 0.28) / 4
                b.tube([(u, 0.15, -0.002), (u, 0.15, -0.018), (u, 0.165, -0.026), (u, 0.178, -0.014)], 0.0022, "brass", 6)
                b.turned(u + 0.004, 0.170, soft([(0, -0.104), (0.022, -0.104), (0.024, -0.098), (0.037, -0.075), (0.040, -0.040), (0.0375, -0.040), (0.034, -0.074), (0.020, -0.094), (0, -0.095)]), "glaze", 32)
            for k in range(7):
                c, lean = -w / 2 + 0.12 + k * 0.032, 0.16
                ring = [(0.010, 0.0), (0.066, 0.004), (0.097, 0.015), (0.097, 0.018), (0.065, 0.008), (0.009, 0.004)]
                with Put(b, 0, 0, 0) as p:
                    p.turned(0, 0, [(0, 0)] + ring + [(0, 0.004)], "glaze", 40)
                    p.v = [(c + zz + yy * sin(lean), 0.106 + xx, 0.022 + 0.097 + yy * cos(lean)) for xx, yy, zz in p.v]
            for k, (r, high, look) in enumerate(((0.052, 0.17, "enamel"), (0.046, 0.14, "enamel"), (0.040, 0.115, "enamel"))):
                u = w / 2 - 0.40 + 0.135 * k
                b.turned(u, 0.105, [(0, 0.022), (r, 0.022), (r, 0.022 + high), (r + 0.003, 0.022 + high), (r + 0.003, 0.040 + high), (0.010, 0.046 + high), (0.012, 0.058 + high), (0, 0.062 + high)], look, 40)
            for k in range(3):
                u = -w / 2 + 0.16 + 0.17 * k
                b.turned(u, 0.105, soft([(0, 0.362), (0.040, 0.362), (0.046, 0.372), (0.075, 0.415), (0.079, 0.440), (0.076, 0.440), (0.070, 0.416), (0.040, 0.374), (0, 0.370)]), "glaze" if k != 1 else "glazed_blue", 40)
            b.turned(w / 2 - 0.16, 0.105, soft([(0, 0.362), (0.052, 0.362), (0.066, 0.40), (0.064, 0.45), (0.044, 0.50), (0.040, 0.53), (0.047, 0.55), (0.044, 0.55), (0.037, 0.53), (0, 0.52)]), "pot", 40)

    def bath(self, x, y, z, turn=0):
        """An enamelled tub with a wash basin beyond its foot. The tub runs along +x from its tap end."""
        out = Polygon([(0.35 + 0.35 * cos(radians(w)), 0.35 + 0.35 * sin(radians(w))) for w in range(90, 271, 15)] + [(1.6, 0.0), (1.6, 0.70)])
        with Put(self.fit, x, y, z, turn) as b:
            b.slab(out.difference(out.buffer(-0.05)), 0.0, 0.56, "glaze")
            b.slab(out.buffer(-0.04), 0.10, 0.14, "glaze")
            b.tube([(1.62, 0.30, 0.75), (1.50, 0.30, 0.75), (1.48, 0.30, 0.68)], 0.012, "steel", 10)

    def pot(self, x, y, z, r=0.15, plant=True):
        f, h = self.yard, r * 1.7
        f.turned(x, y, [(0, z), (r * 0.66, z), (r * 0.92, z + h * 0.82), (r * 1.06, z + h * 0.82), (r * 1.08, z + h), (r * 0.94, z + h), (r * 0.88, z + h * 0.86), (0, z + h * 0.86)], "pot", 28)
        if not plant:
            return
        geranium(self.green, self.rnd, x, y, z + h * 0.86, r)

    # Gardens --------------------------------------------------------------------
    def fence(self, pts, gates=(), base=0.45, high=1.28, comb=True, post=0.26, mat="fence", foot=-0.15, pitch=0.235):
        """A low rendered wall with a comb of precast slats between piers, as beside types 1, 1.3 and 3.

        gates are (distance along the line, width). Returns the centre of each gate and its direction."""
        line, y, found = LineString(pts), self.yard, []
        path, gates = Path.poly(pts), sorted(gates)
        stops = [0.0] + [s for g, w in gates for s in (g - w / 2 - post, g + w / 2 + post)] + [path.length]
        for a, c in zip(stops[::2], stops[1::2]):
            if c - a < 0.3:
                continue
            # A pier at every real corner. Curves are followed without one at each step.
            sharp = lambda s: sum(x * y for x, y in zip(path.frame(s - 0.05)[1], path.frame(s + 0.05)[1])) < 0.82
            marks = sorted({a, c} | {s for s in path.at if a + 0.4 < s < c - 0.4 and sharp(s)})
            for p, q in zip(marks, marks[1:]):
                n = max(1, round((q - p) / 2.9))
                for k in range(n):
                    u, v = p + (q - p) * k / n, p + (q - p) * (k + 1) / n
                    y.block(path, u + 0.001, v - 0.001, foot, base, 0.09, -0.09, mat)
                    y.block(path, u + 0.001, v - 0.001, base, base + 0.045, 0.115, -0.115, "cap")
                    if comb:
                        # As photographed: broad slats between two rails, the panel standing clear of the wall on small feet
                        up = base + 0.045
                        y.block(path, u + post / 2, v - post / 2, high - 0.09, high, 0.055, -0.055, mat)
                        y.block(path, u + post / 2, v - post / 2, up + 0.07, up + 0.14, 0.05, -0.05, mat)
                        m = max(2, round((v - u - post) / pitch))
                        for i in range(m):
                            s = u + post / 2 + (v - u - post) * (i + 0.5) / m
                            y.block(path, s - 0.052, s + 0.052, up + 0.1399, high - 0.0899, 0.035, -0.035, mat)
                            if i % 5 == 2:
                                y.block(path, s - 0.06, s + 0.06, up - 0.01, up + 0.0701, 0.045, -0.045, mat)
                    if k or p > a + 0.01:
                        self.pier(path, u, high + 0.10, post, mat, foot)
            for s in (a, c):
                # The pier fills the gap that was left for it, between the end of the wall and the opening.
                self.pier(path, s + (-post / 2 if s == a else post / 2) * (0 if s in (0.0, path.length) else 1), high + 0.16, post + 0.04, mat, foot)
        for g, w in gates:
            self.gate(path, g, w)
            p, m = path.frame(g)
            found.append((p, m))
        return found

    def pier(self, path, s, high, wide, mat="fence", foot=-0.15):
        p, m = path.frame(s)
        with Put(self.yard, p[0], p[1], 0, degrees(atan2(m[1], m[0]))) as b:
            b.cube(-wide / 2, -wide / 2, foot, wide / 2, wide / 2, high - 0.06, mat)
            b.cube(-wide / 2 - 0.03, -wide / 2 - 0.03, high - 0.0599, wide / 2 + 0.03, wide / 2 + 0.03, high, "cap")

    def gate(self, path, s, w, high=1.05, ajar=None):
        """A tubular iron gate of two leaves for wide openings, one for narrow."""
        p, m = path.frame(s)
        t, ajar = (-m[1], m[0]), self.rnd.choice((0, 0, 28, 62)) if ajar is None else ajar
        n = 2 if w > 1.3 else 1
        for k in range(n):
            wide, sign = (w - 0.14) / n - 0.012, (1 if k == 0 else -1)
            hinge = (p[0] - sign * t[0] * (w / 2 - 0.07), p[1] - sign * t[1] * (w / 2 - 0.07))
            a = radians(ajar if k == 0 else 0)
            u = (sign * t[0] * cos(a) - m[0] * sin(a), sign * t[1] * cos(a) - m[1] * sin(a))
            q = lambda e, z: (hinge[0] + u[0] * e, hinge[1] + u[1] * e, z)
            self.iron.tube([q(0.02, 0.10), q(0.02, high), q(wide, high), q(wide, 0.10), q(0.02, 0.10)], 0.017, "iron", 8)
            self.iron.tube([q(0.02, 0.30), q(wide, 0.30)], 0.011, "iron", 6)
            # It turns on two pins let into the pier, and closes on a latch in the middle or on the other pier.
            for z in (0.24, high - 0.14):
                self.iron.tube([(hinge[0] - sign * t[0] * 0.09, hinge[1] - sign * t[1] * 0.09, z), (hinge[0], hinge[1], z)], 0.010, "iron", 8)
                self.iron.turned(hinge[0], hinge[1], [(0, z - 0.03), (0.014, z - 0.03), (0.014, z + 0.045), (0, z + 0.045)], "iron", 10)
                self.iron.tube([q(-0.008, z + 0.015), q(0.11, z + 0.015)], 0.009, "iron", 6)
            if k == 0:
                self.iron.tube([q(wide - 0.10, 0.62), q(wide + 0.055, 0.62)], 0.008, "iron", 6)
                self.iron.turned(*q(wide - 0.06, 0)[:2], [(0, 0.60), (0.020, 0.60), (0.020, 0.64), (0, 0.64)], "iron", 12)
            bars = max(4, int(wide / 0.12))
            for i in range(1, bars):
                self.iron.tube([q(0.02 + (wide - 0.02) * i / bars, 0.10), q(0.02 + (wide - 0.02) * i / bars, high)], 0.007, "iron", 6)

    def beds(self, shapes, edge=0.06, mat="soil"):
        """Planting beds: soil behind a cement edging. Planting is added by others."""
        out = []
        for q in shapes:
            for p in kit.pieces(q):
                self.yard.slab(p.difference(p.buffer(-edge, join_style=2)), -0.10, 0.07, "coping")
                self.yard.slab(p.buffer(-edge, join_style=2), -0.10, 0.035, mat)
                out.append([(round(x, 2), round(y, 2)) for x, y in p.buffer(-edge - 0.04, join_style=2).simplify(0.03).exterior.coords[:-1]])
        return out

    def washing(self, a, b, items, high=1.95):
        """A line between two posts with sheets and towels on it. items are (start, width, drop, material)."""
        for x, y in (a, b):
            self.iron.tube([(x, y, -0.05), (x, y, high)], 0.028, "zinc", 12)
            ux, uy = (b[1] - a[1]), (a[0] - b[0])
            n = hypot(ux, uy)
            self.iron.tube([(x - ux / n * 0.35, y - uy / n * 0.35, high - 0.04), (x + ux / n * 0.35, y + uy / n * 0.35, high - 0.04)], 0.018, "zinc", 10)
        long = hypot(b[0] - a[0], b[1] - a[1])
        path = Path.poly([a, b])
        sag = lambda s: high - 0.05 - 0.16 * 4 * (s / long) * (1 - s / long)
        for o in (-0.30, 0.30):
            self.iron.tube([path.map(long * k / 12, sag(long * k / 12), o) for k in range(13)], 0.0022, "steel", 5)
        for k, (s, w, drop, mat) in enumerate(items):
            o, n, rows = (-0.30, 0.30)[k % 2], max(10, int(w / 0.045)), 9
            ph = self.rnd.uniform(0, 6)
            blow = self.rnd.uniform(0.03, 0.10)
            grid = [[path.map(s + w * i / n, sag(s + w * i / n) - drop * j / rows, o + (j / rows) * (blow * sin(2.2 * i / n * pi * (0.6 + w / 2) + ph) + blow * 0.9 * (j / rows))) for i in range(n + 1)] for j in range(rows + 1)]
            for p, q in zip(grid, grid[1:]):
                for i in range(n):
                    self.soft.face([p[i], q[i], q[i + 1], p[i + 1]], mat)
            for i in (0.04, 0.5, 0.96):
                c = path.map(s + w * i, sag(s + w * i), o)
                self.fit.cube(c.x - 0.006, c.y - 0.006, c.z - 0.045, c.x + 0.006, c.y + 0.006, c.z + 0.03, "oak")


def short_ends(path, t):
    """The same path with a break just past each corner, so the mitre of the inner face stays clear of the windows."""
    parts = []
    for p, n in path.parts:
        if p[0] == "line" and n > 2 * t + 0.6:
            (ax, ay), (bx, by) = p[1][:2], p[2][:2]
            u, v = [(q[0] + (r[0] - q[0]) * t / n, q[1] + (r[1] - q[1]) * t / n) for q, r in (((ax, ay), (bx, by)), ((bx, by), (ax, ay)))]
            parts += [("line", (ax, ay), u), ("line", u, v), ("line", v, (bx, by))]
        else:
            parts.append(p)
    return Path(*parts, closed=path.closed)


class Run:
    """An outside wall being set out: holes first, then the wall with its plinth."""

    def __init__(self, home, path, t, z0, top):
        self.home, self.path, self.t, self.z0, self.top = home, path, t, z0, top
        self.holes, self.doors = [], []

    def at(self, x, y):
        return at(self.path, x, y)

    def build(self, plinth=None, out=0.022, mat="plinth", face="wall", back="inside", step=2.5, ends=(0, 0)):
        top = self.top
        if isinstance(top, (list, tuple)):
            pts = []
            for s0, s1, z in top:
                pts += [(s0, z), (s1, z)]
            top = pts
        self.home.walls.wall(short_ends(self.path, self.t + 0.03), self.t, self.z0, top, self.holes, face=face, back=back, reveal=face, step=step, ends=ends)
        if plinth:
            cut = [box(a, -9, b, 9) for a, b, z in self.doors if z < plinth + 0.05] + self.holes
            strip = box(0, -0.10, self.path.length, plinth).difference(unary_union(cut) if cut else Polygon())
            self.home.trim.panel(self.path, strip, out, -0.01, mat, mat, mat, mat, step=step)
        return self


# Outlines -------------------------------------------------------------------

# The sheet's own figures, face to face. Along the front: 1.00 + 3.50 + 2.80 + 2.00 + 6.80 + 2.30 + 8.30 = 26.70
OUT_A = outline((7.5, 5.4), (16.10, 5.4), (16.10, 3.4), (18.40, 3.4), (18.40, 0), (26.7, 0), (26.7, 8.7), (22.2, 8.7), (22.2, 10.9),
                (13.2, 10.9), (13.2, 10.7), (9.4, 10.7), (9.4, 16.9), (5.5, 16.9), ("arc", (3.35, 18.25), 2.15, 0, 180), (1.2, 15.3),
                (1.8, 15.3), ("arc", (1.8, 11.5), 1.8, 90, 180), (0, 5.4), (1.0, 5.4), ("arc", (4.1, 4.1), 3.1, 180, 270), (4.65, 1.0),
                (4.65, 0), (7.5, 0))
TERRACE_A = unary_union([Polygon([(0, 5.4)] + curve((4.1, 4.1), 4.1, 180, 270, 24) + [(4.65, 0), (4.65, 1.0), (4.1, 1.0), (4.1, 4.1), (1.0, 5.4)]),
                         box(7.5, 0, 9.45, 5.4), box(9.44, 3.40, 16.1, 5.4), box(16.02, 0, 18.4, 3.4)])
LOW_A = -1.20                             # site sheet 28: the front garden lies at +3.70, the ground behind at +2.47, the floor at +4.29
UPPER_A = [(-9, -9), (28.05, -9), (28.05, 0.06), (0.9, 0.06), (0.9, 17.1), (-9, 17.1)]        # the front garden, in an L round the house


# INCIS sheet 28. The two short walls separate the street garden from the lower
# ground. Use their positions on the drawing, not the rounded grid marks as corners.
HIGH = {"villa-01": box(-8, -8, 14.5, 14.5), "villa-02": box(4.2, -6, 29.8, 0.55),
        "villa-03": Polygon(UPPER_A), "villa-04": box(-10, -6, 45, 9.0)}


def garden_levels(key, names):
    marks = {label: (e, n, z) for label, e, n, z, _, _ in canon.layer("land")["written"]["gardens"]}
    base = canon.place(key)["level"]
    return [(*canon.on_sheet(key, [marks[name][:2]])[0], marks[name][2] - base) for name in names]


BELOW = {
    "villa-01": garden_levels("villa-01", ("A1 plot NE corner", "A1 rear", "A1 N side",
                                          "A1 S garden", "A1 S end", "A1/B plot corner rear")),
    "villa-02": garden_levels("villa-02", ("B N side", "B rear N", "B rear S", "B plot rear SE corner", "B S side")),
    "villa-03": garden_levels("villa-03", ("A plot N corner, ground below street", "A rear", "A SW",
                                          "A plot W corner N", "A plot W corner S (2.27 or 2.37)")),
    "villa-04": garden_levels("villa-04", ("B1 plot rear N", "B1 rear N", "B1 rear S",
                                          "B1 plot rear S (1.50 or 1.80)")),
}
B1_CLIMB = 0.08             # inferred rise along the south approach after the two gate risers
A_N, A_S = (p[2] for p in garden_levels("villa-03", ("A front N", "A front S")))
B1_N, B1_S = (p[2] for p in garden_levels("villa-04", ("B1 N garden", "B1 S garden")))
FRONT_N, FRONT_S = (p[2] for p in garden_levels("villa-02", ("B front N", "B front S")))


def lower_garden(key, x, y):
    """Unmeasured stretches are inferred only from marks below the same wall."""
    total = weight = 0.0
    for u, v, z in BELOW[key]:
        w = 1 / ((x - u)**2 + (y - v)**2 + 0.0001)
        total, weight = total + z * w, weight + w
    return total / weight


def upper_garden(key, x, y):
    if key == "villa-01":
        return 0.0
    if key == "villa-03":
        # The 3.30 bed turns the corner into the side garden. The gate
        # approach climbs to the four porch risers only near the house.
        return A_S + (A_N - A_S) * min(1, max(0, x / 16))
    if key == "villa-04":
        a = min(1.0, max(0.0, (x - 4.1) / (28.9 - 4.1)))
        return B1_N + a * (B1_S - B1_N)
    # The drawing gives two levels but no cross-wall in the central strip.
    # Keep each entrance level and let the planted strip between them fall.
    a = min(1.0, max(0.0, (x - 9.95) / (24.05 - 9.95)))
    return FRONT_N + a * (FRONT_S - FRONT_N)


def fall(key, x, y):
    """Height of the garden relative to the drawing's zero."""
    if key not in HIGH:
        return 0.0
    return (upper_garden if HIGH[key].covers(Point(x, y)) else lower_garden)(key, x, y)


def gate_path(key, i):
    """Meet the street at the gate, regardless of the level behind its wall."""
    g = LAND[key]
    line = LineString(g["fence"])
    point = line.interpolate(line.project(Point(*g["gates"][i][:2])))
    e, n = canon.on_grid(key, [(point.x, point.y)])[0]
    z = float(canon.pavement(e, n))
    if key == "villa-01":
        # Leave a shallow sill above the soil where the ground falls south.
        return max(0.007, z - canon.place(key)["level"] + 0.008)
    if key == "villa-02" and i == 1:
        # The level changes by 60 mm across the opening. Take the high
        # jamb, with 16 mm for the rise of the cast pavement at the wall.
        x, y, w = g["gates"][i]
        z = float(canon.pavement(*canon.on_grid(key, [(x - w/2, y)])[0])) + 0.016
    return z - canon.place(key)["level"] + 0.008


def gate_steps(h, path, bottom, width, foot, climb=0.0):
    """Two inferred risers beyond the swing of the gate leaf, then the path to the house."""
    a, b, c, d = path.bounds
    cut = b + width
    for i, (lo, hi) in enumerate(((-99, cut), (cut, cut + 0.32), (cut + 0.32, 99))):
        strip = box(-99, lo, 99, hi)
        start = len(h.yard.v)
        h.yard.slab(path.intersection(strip), foot, bottom + 0.15 * i, "path", side="plinth")
        if i == 2 and climb:
            def grade(x, y):
                return min(1, (y - lo) / (1.70 - lo))
            h.yard.v[start:] = [(x, y, z + climb * grade(x, y)) for x, y, z in h.yard.v[start:]]


def back_flight(side, key, x, y, angle, width, top, tread):
    """Keep the landing and direction drawn. Infer equal risers to meet the lower walk."""
    u, v = side.map(x, y)
    d = side.heading(angle)
    target = lambda run: lower_garden(key, u + cos(radians(d)) * run, v + sin(radians(d)) * run) + 0.045
    n = 2
    while (top - target((n - 1) * tread)) / n > 0.17:
        n += 1
    run = (n - 1) * tread
    low = target(run)
    rise = (top - low) / n
    side.flight(x, y, angle, width, n - 1, top, tread, rise, foot=low - 0.35)
    # The flight may run past the narrow apron around the house. Give
    # its foot a level square, so the last riser ends on paving as well.
    with Put(side.h.yard, u, v, 0, d) as landing:
        landing.slab(box(run - 0.08, -width/2, run + 0.90, width/2), low - 0.30, low, "pave")
    return run, low + rise


def type_a(h):
    """Type A: two flats of 190 square metres on one floor, drawn 1:100 at Rhodes in August 1935. The flat to the north is fitted out in incis.py."""
    P, t, deep = OUT_A, 0.40, -1.75
    # INCIS, August 1935 (X0002 fig. 52). The strokes put the extra
    # 20 cm above the high rooms. Both overall heights include the coping.
    T, L = Z + 3.80, Z + 3.40
    cap, slab = 0.07, 0.30
    lo, hi = 4.50 - cap, 5.10 - cap
    whole = area(P)
    # The outside wall from the porch round the house to the pier of the hall. The hall's own front stands apart, below.
    parts = [p for p, _ in P.parts]
    first = next(i for i, p in enumerate(parts) if p[0] == "line" and hypot(p[1][0] - 18.40, p[1][1] - 3.4) < 0.01 and p[2][1] < 1)
    r = h.run(Path(*parts[first:], ("line", (7.5, 5.4), (16.33, 5.4))), t, deep, lo)
    A = r.at
    s1, s2, s3 = A(26.7, 5.80), A(1.8, 13.3), A(7.5, 5.4)
    r.top = [(0, s1, hi), (s1, s2, lo), (s2, s3, hi), (s3, r.path.length, lo)]
    plain = dict(trim=None, curtain="none")

    def light(s, z, w, high, d=-0.25, hood=False, ends=(0.13, 0.13), **how):
        """A window as the sheet draws it: a plain opening, a thick speckled sill that runs past the jambs, and a thin hood where no canopy covers it."""
        h.window(r, s, z, w, high, d=d, shade=min(-0.10, d + 0.085), **{**plain, **how})
        h.sill(r.path, s, z, w, d, ends)
        if hood:
            h.trim.block(r.path, s - w / 2 - ends[0], s + w / 2 + ends[1], z + high + 0.004, z + high + 0.055, 0.15, -0.05, "wall")

    # South flat: the front bedroom's ribbon light round the curve, ending in the door to the balcony
    c = (4.1, 4.1)
    w = lambda a: A(c[0] + 3.1 * cos(radians(a)), c[1] + 3.1 * sin(radians(a)))
    a, b, e = A(1.0, 4.80), w(252), A(4.28, 1.0)
    light((a + b) / 2, 1.60, b - a, 1.30, -0.17, True, ends=(0.13, 0), leaves=5, rows=2, bars=1, blind=0.0, curtain="pair", ajar=[(3, 48)])
    h.door(r, (b + 0.002 + e) / 2, Z, e - b - 0.004, 2.40, leaves=1, rows=2, bars=1, kick=0.62, ajar=[(0, 0)], blind=0.0)
    h.oculus(r, A(6.03, 0), T - 0.75, 0.75, 1, 3)
    # The smaller light is in the low flat over the porch. Fig. 52 shows
    # its full circle just clear of the canopy. Its diameter is inferred.
    h.oculus(r, A(8.36, 5.4), L - 0.30, 0.30, 1, 2, wide=0.05)
    h.door(r, A(7.5, 0.95), Z, 0.86, 2.50, leaves=1, rows=4, bars=2, kick=0.45, blind=0.35)
    # North flat. Under the canopy every opening reaches up to it
    light(A(11.98, 5.4), 1.80, 2.00, 1.30, leaves=2, rows=3, bars=2, blind=0.0)
    # One group in fig. 52. The two frames meet at x 15.10 (inferred).
    light(A(14.50, 5.4), 1.60, 1.20, 1.50, ends=(0.13, 0), leaves=2, rows=3, bars=1, blind=0.0, ajar=[(0, 38)])
    h.door(r, A(15.50, 5.4), Z, 0.80, 2.50, leaves=1, rows=3, bars=1, kick=0.80, blind=False, d=-0.25)
    # Sitting and dining room
    h.corner(r, A(18.40, 0), 1.99, 1.45, 1.60, 1.30, 2, 2, inset=0.33, rows=3, bars=1, blind=0.0, trim=None, curtain="none", shade=-0.235)
    h.sill(r.path, A(18.40, 0) - 0.27, 1.60, 3.44, -0.33)
    k = A(18.40, 0)
    h.trim.block(r.path, k - 1.99 - 0.13, k + 1.45 + 0.13, 2.904, 2.955, 0.15, -0.05, "wall")
    light(A(24.28, 0), 1.60, 3.00, 1.30, hood=True, leaves=2, rows=3, bars=2, blind=0.0)
    h.arched(r, A(26.7, 3.79), 1.85, 0.60, 1.90, 5, 2, d=-0.25, sill=False)
    h.sill(r.path, A(26.7, 3.79), 1.85, 0.60, -0.25)
    # Kitchen, bath and bedrooms, to the yard
    h.oculus(r, A(25.85, 8.7), 2.43, 0.25, 1, 2, wide=0, d=-0.25)
    light(A(23.76, 8.7), 1.60, 0.80, 1.30, hood=True, ends=(0.035, 0.13), leaves=2, rows=3, bars=1, blind=0.0, ajar=[(0, 82)])
    h.door(r, A(24.60, 8.7), Z, 0.80, 2.50, leaves=1, rows=3, bars=1, kick=0.80, blind=False, d=-0.25)
    light(A(19.62, 10.9), 1.60, 1.40, 1.30, hood=True, leaves=2, rows=3, bars=1, blind=0.24)
    light(A(16.27, 10.9), 1.60, 1.40, 1.30, hood=True, leaves=2, rows=3, bars=1, blind=0.0)
    h.oculus(r, A(14.34, 10.9), 2.34, 0.40, 1, 2, wide=0, d=-0.25)
    light(A(11.98, 10.7), 1.60, 2.00, 1.30, hood=True, leaves=2, rows=3, bars=2, blind=0.38)
    # South flat, round to the garden door
    h.door(r, A(9.4, 11.20), Z, 0.90, 2.60, leaves=1, rows=4, bars=2, kick=0.45, top=0.40)
    light(A(9.4, 14.3), 1.60, 2.00, 1.40, -0.17, True, leaves=3, rows=3, blind=0.08, ajar=[(2, 55)], curtain="pair")
    h.door(r, A(5.5, 17.40), Z, 0.86, 2.50, leaves=1, rows=4, bars=2, kick=0.45, top=0.40)
    light(A(1.2, 16.75), 1.60, 2.00, 1.30, -0.17, True, leaves=2, rows=3, bars=2, blind=0.0, curtain="pair")
    h.door(r, A(1.8, 14.3), Z, 1.60, 2.50, leaves=2, rows=5, bars=2, kick=0.0)
    light(A(1.8 - 1.8 * cos(radians(45)), 11.5 + 1.8 * sin(radians(45))), 1.60, 2.30, 1.30, -0.17, True, leaves=4, rows=3, blind=0.22, curtain="pair")
    light(A(0, 6.8), 1.90, 1.10, 1.30, -0.17, True, blind=0.0, curtain="pair")
    r.build()
    # The hall: its front in line with the edge of the canopy, a thin screen to the portico
    # Give the jamb 30 mm of bearing against the return at x 18.40.
    f = h.run(Path.poly([(16.10, 3.40), (18.43, 3.40)]), t, deep, lo)
    h.door(f, f.at(17.30, 3.40), Z, 1.80, 2.50, leaves=2, rows=5, bars=1, kick=0.16, stile=0.075, d=-0.25)
    f.build()
    h.walls.wall(Path.poly([(16.10, 5.42), (16.10, 3.78)]), 0.10, deep, lo, back="inside")

    # High and low roofs
    left = unary_union([box(-1, 5.4, 4.04, 13.3), box(-1, -1, 7.5, 5.8)]).intersection(whole)
    right = box(18.40, -1, 27, 5.80).intersection(whole)
    high, inner = unary_union([left, right]), whole.buffer(-0.2, join_style=2)
    # The partition below continues up to the high ceiling. Set the render
    # 3 mm beyond it. Run the back 10 mm into the slab at its 150 mm inset.
    inset = 0.15
    for pts in ([(7.49, 5.8), (4.04, 5.8), (4.04, 13.3), (1.81, 13.3)], [(26.31, 5.80), (18.40, 5.80), (18.40, 3.41)]):
        path = Path.poly(pts)
        h.walls.panel(path, box(0, 3.90, path.length, hi), 0.003, -inset - 0.01, "wall", "inside", "wall", "wall")
    h.floors.slab(inner.intersection(high.buffer(-inset)), T, T + slab, "roof", under="inside")
    h.floors.slab(inner.difference(high), L, L + slab, "roof", under="inside")
    # Step back the inner lip so the two 5 mm bevels have separate edges.
    h.cap(high, hi, high=cap, inset=0.015)
    h.cap(whole.difference(high), lo, over=high, high=cap, inset=0.015)
    h.floors.slab(inner, 0.30, Z - 0.031, "tile")

    # Balconies, loggia and canopies
    f = h.floors
    ring = TERRACE_A.intersection(box(-1, -1, 4.65, 5.41))
    f.slab(ring, Z - 0.16, Z - 0.004, "tile_red", side="coping", under="wall")
    f.slab(ring.difference(LineString(curve(c, 4.1, 176, 270, 24)).buffer(0.32)).buffer(0), deep, Z - 0.16, "wall")
    pier = box(9.40, 3.40, 9.70, 5.4).union(box(9.40, 3.40, 9.80, 3.90))
    f.slab(box(7.5, 0.0, 9.45, 5.4).union(box(9.44, 3.42, 16.12, 5.4)).difference(pier), deep, Z - 0.10, "wall")
    f.slab(box(7.5, -0.03, 9.48, 5.4).union(box(9.44, 3.38, 16.10, 5.4)).difference(pier.buffer(0.001, join_style=2)), Z - 0.0999, Z - 0.004, "tile_red", side="coping")
    rail = lambda pts, **k: h.rail([(*p, Z) for p in pts], **{**dict(high=0.77, bars=4, low=0.22, r=0.0235), **k})
    rail([(0.06, 5.36)] + curve(c, 4.04, 180, 270, 18) + [(4.60, 0.06)])
    rail([(7.54, 0.06), (9.40, 0.06), (9.40, 3.40)])
    rail([(9.82, 3.45), (16.08, 3.45)], every=2.08)
    h.walls.slab(pier, deep, 3.12, "wall")
    # Keep 20 mm over the door heads and 10 mm below the rim of the light.
    h.canopy(box(7.48, 3.33, 18.40, 5.42).difference(whole), 3.12, 0.22)
    h.lamp(P, at(P, 8.45, 5.4), 2.55)
    # The porch of the north flat: a floor in line with the hall, four risers of 15 cm, and on one side a low wall that turns the corner in a small round U
    f.slab(unary_union([box(16.10, 1.03, 18.41, 3.42), box(16.10, 0.10, 16.54, 1.04)]), deep, Z - 0.004, "chip", side="wall")
    h.flight(17.47, 1.05, -90, 1.86, 3, Z, 0.35, rise=0.15, foot=deep, solid=True)
    cheek = box(16.02, 0.0, 16.54, 3.40).difference(unary_union([box(16.17, 0.44, 17, 4), Point(16.355, 0.44).buffer(0.185, 24)]))
    h.walls.slab(cheek, deep, Z + 0.38, "wall")
    h.trim.slab(cheek.buffer(0.018, join_style=2), Z + 0.3799, Z + 0.42, "coping")
    # Steps to the south flat, and the canopy that fills the corner beside them
    f.slab(box(1.05, 13.3, 1.82, 15.30).difference(whole), deep, Z - 0.004, "chip", side="wall")
    h.flight(1.05, 14.30, 180, 1.98, 3, Z, 0.35, foot=deep, solid=True)
    f.slab(Polygon([(1.21, 15.72), (1.21, 15.3), (0.0, 15.3), (0.0, 15.52), (0.2, 15.72)]), deep, Z + 0.10, "chip", side="wall")
    h.canopy(box(-0.02, 11.5, 1.85, 15.32).difference(whole), 3.12, 0.33)
    # Behind the house the ground lies 1.80 m below the floor (site sheet), so the two sheets' back steps are long: ten risers of 18 cm
    down = lambda x, y, turn, wide: h.flight(x, y, turn, wide, 9, Z, 0.29, rise=0.18, side="wall", foot=deep, solid=True)
    yard = lambda pts, **k: rail(pts, **{**dict(high=0.68, low=0.20, bars=3), **k})

    def slope(x, y, dx, dy):
        """From the landing's own post, 40 mm before the flight, with the other two on treads five and nine."""
        h.rail([(x, y, Z), (x + 2.505 * dx, y + 2.505 * dy, Z - 1.62)], high=0.68, low=0.20, bars=3, seats=(None, Z - 0.90, Z - 1.62))
    h.bank(box(5.5, 16.9, 7.20, 18.0).difference(whole), Z, foot=deep, body="wall")
    down(7.20, 17.45, 0, 1.06)
    yard([(5.56, 17.94), (7.16, 17.94)])
    slope(7.16, 17.94, 1, 0)
    h.bank(box(9.4, 10.7, 10.65, 12.0), Z, foot=deep, body="wall")
    down(10.02, 12.0, 90, 1.22)
    yard([(10.59, 10.78), (10.59, 11.96)])
    slope(10.59, 11.96, 0, 1)
    # The kitchen yard of the north flat: a landing the width of the kitchen, and the stair along its outer edge
    h.bank(box(22.2, 8.7, 26.70, 10.18).union(box(22.2, 10.1, 23.40, 10.98)), Z, foot=deep, body="wall")
    down(23.40, 10.58, 0, 0.78)
    h.walls.slab(box(26.60, 8.7, 26.72, 10.20), deep, Z + 0.64, "wall")
    h.trim.slab(box(26.575, 8.70, 26.745, 10.225), Z + 0.6399, Z + 0.68, "coping")
    yard([(26.56, 10.12), (23.46, 10.12)])
    yard([(22.26, 10.92), (23.36, 10.92)])
    slope(23.36, 10.92, 1, 0)
    for x, y, out in ((13.02, 10.7, (0, 1)), (9.4, 16.55, (1, 0)), (22.40, 8.7, (0, 1))):
        h.downpipe(x, y, lo, out, foot=Z if x > 20 else LOW_A + 0.02)
    h.chimney(22.47, 8.12, lo - 0.28, 0.54, 0.42, 0.95)
    h.chimney(8.3, 8.9, lo - 0.28, 0.62, 0.42, 0.95)

    # Partitions of the south flat, from the plan
    door = lambda s, turn=0, wide=0.86, high=2.60: (s, wide, high, turn)
    h.inside((1.01, 5.4), (7.49, 5.4), Z, T, 0.40, [door(4.05, 74)], face="inside_a", back="inside")
    h.inside((4.04, 5.8), (4.04, 12.95), Z, T, 0.10, [door(0.55), door(4.27, -35)], face="inside", back="inside_c")
    h.inside((0.38, 9.30), (3.96, 9.30), Z, T, 0.10, face="inside_c", back="inside_d")
    h.inside((5.5, 5.8), (5.5, 16.50), Z, L, 0.40, [door(0.50), door(4.20, 60), door(6.90), door(10.05, 80)], face="inside_b", back="inside")
    h.inside((1.85, 12.90), (4.01, 12.90), Z, T, 0.40, face="inside_d", back="inside")
    h.inside((2.15, 15.30), (5.12, 15.30), Z, L, 0.10, [door(2.40, 70)], face="inside", back="inside_a")
    h.inside((5.48, 11.90), (9.02, 11.90), Z, L, 0.10, face="inside", back="inside_b")
    h.inside((5.48, 8.30), (9.02, 8.30), Z, L, 0.10, face="inside")
    h.inside((7.15, 6.98), (7.15, 8.32), Z, L, 0.10, face="inside")
    h.inside((5.48, 6.95), (7.17, 6.95), Z, L, 0.10, [door(0.85)], face="inside")
    q = whole.buffer(-0.40, join_style=2)
    room = lambda x0, y0, x1, y1, mat="tile", top=L, **k: h.room(q.intersection(box(x0, y0, x1, y1)), Z, top, mat, **k)
    room(1.0, 0.3, 7.2, 5.4, "tile_red", T)
    room(0.3, 5.8, 3.94, 9.30, "tile_grey", T)
    room(0.3, 9.40, 3.94, 12.90, "tile_grey", T)
    room(4.04, 5.8, 5.10, 15.3, lamp=False)
    room(1.5, 13.3, 4.04, 15.3)
    room(1.5, 15.4, 5.12, 20.1, "tile_red")
    room(5.5, 12.0, 9.02, 16.52, "tile_red")
    room(5.5, 8.4, 9.02, 11.90, "tile_grey")
    room(5.5, 5.8, 9.02, 8.30, "tile_grey", lamp=False)
    furnish_a(h, T)
    incis.north(h, r, T, L)


def furnish_a(h, T):
    """The south flat. The plans place beds, baths and kitchens. The living room furniture is inferred from period types."""
    h.fine_bed(7.05, 3.42, Z, 90, 1.64, seed=4)
    h.bed(3.85, 6.9, Z, 90)
    h.bed(3.35, 12.75, Z, 180)
    h.cupboard(4.6, 5.38, Z, 180, 1.3)
    h.kitchen(8.98, 9.4, Z, 90)
    h.bath(7.30, 7.55, Z)
    h.table(7.25, 14.3, Z, 1.3, 1.3, round_=True)
    for a in (20, 110, 200, 290):
        h.chair(7.25 + 0.95 * cos(radians(a)), 14.3 + 0.95 * sin(radians(a)), Z, a + 90)
    h.sideboard(7.2, 12.02, Z, 0, 1.5)
    h.rugs(3.3, 18.0, Z, 1.9, 2.4)
    h.armchair(3.35, 19.2, Z, 180, seats=2)
    h.armchair(2.25, 17.6, Z, -60)
    h.armchair(4.35, 17.9, Z, 75)
    h.table(3.3, 17.9, Z, 0.75, 0.75, round_=True, high=0.55, mat="walnut")
    for x, y, r in ((9.0, 0.35, 0.16), (8.55, 0.32, 0.13), (0.55, 4.95, 0.14)):
        h.pot(x, y, Z - 0.004, r)


@kit.one_part
def garden_slab_a(yard, shape, bottom, top, mat, high=True, bed=False):
    """One solid across the two changes of fall. A bed has a raised rim
    with a short inner face down to the soil, all on the same underside."""
    if bed:
        # The planting outline has sub-millimetre offsets where the
        # clearance arcs merge. Keep them out of the bevel of the rim.
        shape = shape.simplify(0.002)
    else:
        # Collinear vertices in the walk must agree on the two faces.
        shape = shape.simplify(1e-6)
    height = upper_garden if high else lower_garden

    def point(x, y, z):
        return x, y, z + height("villa-03", x, y)

    def cap(plan, level, surface, up=True):
        # Break the faces at the changes of slope without closing each
        # strip with a wall down to the bottom of the slab.
        pieces = [plan.intersection(box(a, -50, b, 50)) for a, b in ((-100, 0), (0, 16), (16, 100))] if high else [plan]
        for part in pieces:
            for q in kit.pieces(part):
                for tri in kit.triangles(q):
                    yard.face([point(x, y, level) for x, y in (tri if up else reversed(tri))], surface)

    def sides(plan, low, upper, surface, inward=False):
        for q in kit.pieces(plan):
            for n, ring in enumerate([q.exterior, *q.interiors]):
                pts = kit.ring(ring)
                if ring.is_ccw != ((n == 0) != inward):
                    pts.reverse()
                for (x, y), (u, v) in zip(pts, pts[1:] + pts[:1]):
                    cuts = [a for a in (0, 16) if high and min(x, u) < a < max(x, u)]
                    line = [(x, y)] + [(a, y + (a - x) * (v - y) / (u - x)) for a in sorted(cuts, reverse=u < x)] + [(u, v)]
                    for a, b in zip(line, line[1:]):
                        yard.face([point(*a, low), point(*b, low), point(*b, upper), point(*a, upper)], surface)

    start = len(yard.f)
    cap(shape, bottom, mat, False)
    sides(shape, bottom, top, "plinth" if high else mat)
    if bed:
        core = shape.buffer(-0.06, join_style=2)
        cap(shape.difference(core), top, mat)
        cap(core, 0.035, "soil")
        sides(core, 0.035, top, "plinth" if high else mat, inward=True)
    else:
        cap(shape, top, mat)
    if bed:
        # Preserve each triangular patch over the changing ground.
        # Dissolving across the arc can turn a slender strip inside out.
        yard.bowed.update(range(start, len(yard.f)))


def garden_a(h):
    """The garden of type A falls towards the south corner. Behind the house
    it is lower again, down the stair beside the north wall."""
    # The short arcs and narrow fence slots need a smaller bevel.
    h.yard.bevel = 0.003
    g, low = LAND["villa-03"], LOW_A
    plot, house = Polygon(g["plot"]), area(OUT_A)
    foot, upper = g["foot"](), plot.intersection(Polygon(UPPER_A))
    lower = plot.difference(upper)
    line = LineString(g["fence"])
    front, side_sill = (gate_path("villa-03", i) for i in (0, 1))
    bars = len(h.iron.v)
    h.fence(g["fence"], [(line.project(Point(x, y)), w) for x, y, w in g["gates"]], base=0.52, high=1.55, foot=low - 0.6, pitch=0.205)
    h.iron.v[bars:] = [(x, y, z + (front if y < 0 else side_sill)) for x, y, z in h.iron.v[bars:]]
    # Keep the four drawn risers. The north gate is higher than the +3.70
    # terrace of sheet 28, so its approach must fall into the garden.
    stairs = garden_stairs(h, "villa-03")
    path_n, path_s = g["paths"]
    path_n = box(path_n.bounds[0], -5.45, path_n.bounds[2], 0.02)
    path_s = path_s.intersection(upper)
    def slope(shape, bottom, top, mat):
        garden_slab_a(h.yard, shape, bottom, top, mat)

    slope(upper.difference(house.buffer(-0.2)).difference(path_s), low - 0.5, -0.004, "path")
    for w in g["walls"]:
        n = len(h.yard.v)
        h.fence(w, comb=False, base=0.42, high=0.40, post=0.24, foot=low - 0.5)
        h.yard.v[n:] = [(x, y, z + upper_garden("villa-03", x, y)) for x, y, z in h.yard.v[n:]]
    n = len(h.yard.v)
    for w in g["backs"]:
        h.fence(w, comb=False, base=1.05, high=0.98, post=0.24, foot=-0.6)
    incis.lift(h.yard, n, low)
    # Cement walks: along the front and round the porch as drawn, then round the house at the foot of its walls
    walk = unary_union([foot.intersection(box(-1, -1, 9.5, 18)).buffer(0.95, join_style=1), box(15.02, -1.12, 27.84, 0.05), box(15.02, -1.12, 16.05, 3.45), box(9.0, 2.45, 15.1, 3.45)])
    lead = box(26.72, -0.98, 27.82, 0.05)
    paving = walk.difference(foot.buffer(-0.02)).intersection(upper).difference(path_n.union(path_s))
    slope(paving.difference(stairs).difference(lead), -0.10, 0.035, "pave")
    # Build each approach in section. Two independent slabs at every
    # change of gradient would leave two buried walls sharing one edge.
    x0, y0, x1, y1 = path_n.bounds
    north = Path.poly([(x0, y0), (x0, y1)])
    section = Polygon([(0, low - 0.5), (-4.1 - y0, low - 0.5), (-4.1 - y0, -0.16),
                       (y1 - y0, -0.16), (y1 - y0, 0.01), (-4.1 - y0, front), (0, front)])
    h.yard.panel(north, section, x1 - x0, 0, "plinth", "plinth", "plinth", "path", step=99)
    # The two extra steps at the side and the fall are inferred. The
    # four written house risers and the sill on the street stay fixed.
    side = A_S + 0.035
    x0, y0, x1, y1 = path_s.bounds
    section = Polygon([(0, low - 0.5), (x1 - x0, low - 0.5), (x1 - x0, 0), (-0.62 - x0, 0),
                       (-0.62 - x0, (side + 0.015) / 2), (-0.96 - x0, (side + 0.015) / 2),
                       (-0.96 - x0, side + 0.015), (-3.40 - x0, side), (-5.0 - x0, side_sill), (0, side_sill)])
    n = len(h.yard.v)
    h.yard.panel(Path.poly([(x0, y0), (x1, y0)]), section, 0, y0 - y1, "plinth", "plinth", "plinth", "path", step=99)
    # The end at the gate follows the oblique enclosure.
    corner = {round(y, 5): x for x, y in path_s.exterior.coords if x < -5}
    h.yard.v[n:] = [(corner[round(y, 5)] if abs(x - x0) < 1e-6 else x, y, z) for x, y, z in h.yard.v[n:]]

    under = unary_union([house, box(22.2, 8.6, 26.7, 11.0), box(9.4, 10.6, 10.65, 14.7), box(5.5, 16.8, 9.9, 18.0)])
    apron = under.buffer(1.12, join_style=2).difference(under.buffer(-0.02)).intersection(lower).difference(unary_union(beds_of("villa-03")).buffer(-0.03))
    # The old last tread lay below the sloping soil. Hold the eight
    # risers, meeting a level square above it. Join the long lower walk
    # with a gentle fall to the corner at the back of the kitchen.
    landing = lower_garden("villa-03", 27.27, 2.15) + 0.045
    top = A_N + 0.035
    h.yard.slab(lead, low - 0.4, top, "pave", side="plinth")
    h.flight(27.27, 0.05, 90, 1.10, 7, top, 0.30, rise=(top - landing) / 8, mat="chip", side="wall", foot=low - 0.4, solid=True)
    edge = box(26.70, 0.05, 27.84, 8.7)
    h.yard.slab(apron.difference(stairs).difference(edge), low - 0.50, low + 0.045, "pave", side="plinth")
    # Let each return meet the apron 2 mm below its lip. Otherwise
    # their top edges weld together across two independently cast slabs.
    run = Path.poly([(26.70, 2.15), (26.70, 8.7)])
    section = Polygon([(0, low - 0.47), (run.length, low - 0.47), (run.length, low + 0.043), (1, landing), (0, landing)])
    h.yard.panel(run, section, 1.14, 0, "plinth", "plinth", "plinth", "pave", step=99)
    side = Path.poly([(27.84, 0.02), (27.84, 2.50)])
    h.trim.panel(side, Polygon([(0, low - 0.4), (2.48, low - 0.4), (2.48, low + 0.14), (0, 0.14)]), 0.0, -0.12, "coping", "coping", "coping", "coping", step=99)
    for q in beds_of("villa-03"):
        garden_slab_a(h.yard, q, -0.10, 0.07, "coping", high=upper.covers(q.representative_point()), bed=True)
    # Monday's line behind the kitchen
    marks = [(b, len(b.v)) for b in (h.iron, h.soft, h.fit)]
    h.washing((14.6, 14.4), (21.0, 14.9), [(0.4, 1.5, 1.35, "sheet"), (0.8, 0.6, 0.8, "check"), (2.1, 0.6, 0.75, "sheet"), (1.7, 1.45, 1.3, "sheet"), (2.9, 1.4, 1.3, "sheet"), (3.7, 0.5, 0.7, "check"), (4.7, 0.62, 0.8, "sheet")])
    for b, n in marks:
        incis.lift(b, n, low)


class Side:
    """Sets out one half of a house, or its mirror image. flip maps (x, y) to the other half."""

    def __init__(self, h, flip=None):
        self.h, self.flip, self.map = h, bool(flip), flip or (lambda x, y: (x, y))

    def turn(self, t):
        a, o, p = radians(t), self.map(0, 0), self.map(-sin(radians(t)), cos(radians(t)))
        return degrees(atan2(-(p[0] - o[0]), p[1] - o[1])) if self.flip else t

    def heading(self, t):
        """A direction measured from +x."""
        o, p = self.map(0, 0), self.map(cos(radians(t)), sin(radians(t)))
        return degrees(atan2(p[1] - o[1], p[0] - o[0]))

    def way(self, x, y):
        o, p = self.map(0, 0), self.map(x, y)
        return p[0] - o[0], p[1] - o[1]

    def wall(self, pts, t, z0, z1, **k):
        pts = [self.map(*p) for p in pts]
        self.h.walls.wall(Path.poly(pts[::-1] if self.flip else pts), t, z0, z1, **k)

    def shape(self, q):
        return transform(lambda x, y, z=None: tuple(zip(*(self.map(a, b) for a, b in zip(x, y)))), q)

    def box(self, x0, y0, x1, y1):
        return self.shape(box(x0, y0, x1, y1))

    def pts(self, pts):
        return [(*self.map(p[0], p[1]), *p[2:]) for p in pts]

    def inside(self, a, b, z0, z1, t=0.10, doors=(), face="inside", back=None):
        if self.flip:
            n = hypot(b[0] - a[0], b[1] - a[1])
            a, b, doors = self.map(*b), self.map(*a), [(n - s, w, high, -angle) for s, w, high, angle in doors]
        self.h.inside(a, b, z0, z1, t, doors, face, back)

    def screen(self, a, b, z0, z1, t, s, w, high, face="inside", back=None, ajar=(0, 0)):
        """A partition with a glazed screen in it. s is the middle of the opening."""
        if self.flip:
            a, b, s, ajar = self.map(*b), self.map(*a), hypot(b[0] - a[0], b[1] - a[1]) - s, ajar[::-1]
            face, back = back or face, face
        path = Path.poly([a, b])
        self.h.inner.wall(path, t, z0, z1, [rect(s, z0, w, high)], face=face, back=back or face, reveal="door")
        self.h.screen(path, s - w / 2, s + w / 2, z0, high, t, ajar)

    def room(self, shape, *a, **k):
        self.h.room(self.shape(shape), *a, **k)

    def flight(self, x, y, turn, *a, **k):
        self.h.flight(*self.map(x, y), self.heading(turn), *a, **k)

    def stair(self, x, y, turn, *a, **k):
        self.h.stair(*self.map(x, y), self.heading(turn), *a, **k)

    def parapet(self, pts, **k):
        pts = self.pts(pts)
        self.h.parapet(pts[::-1] if self.flip else pts, **k)

    def rail(self, pts, **k):
        self.h.rail(self.pts(pts), **k)

    def bank(self, shape, *a, **k):
        self.h.bank(self.shape(shape), *a, **k)

    def place(self, name, x, y, z, turn=0, *a, **k):
        if name == "bath" and self.flip:
            x, y = x - 0.7 * sin(radians(turn)), y + 0.7 * cos(radians(turn))
            return self.h.bath(*self.map(x, y), z, self.heading(turn))
        getattr(self.h, name)(*self.map(x, y), z, self.turn(turn), *a, **k)

    def curl(self, pts, z, high=0.22, t=0.20, mat="wall", r=0.18, way=1, foot=-0.3):
        """A low cheek wall that ends in a scroll, as the sheets draw beside every flight."""
        a, b = pts[-2], pts[-1]
        w = degrees(atan2(b[1] - a[1], b[0] - a[0]))
        n = (-sin(radians(w)) * way, cos(radians(w)) * way)
        c = (b[0] + n[0] * r, b[1] + n[1] * r)
        path = Path.poly(self.pts(list(pts) + curve(c, r, w - 90 * way, w + 95 * way, 10)[1:]))
        self.h.walls.block(path, 0, path.length, foot, z + high, t / 2, -t / 2, mat)
        self.h.trim.block(path, 0, path.length, z + high, z + high + 0.05, t / 2 + 0.025, -t / 2 - 0.025, "coping")


SWAP = lambda x, y: (y, x)
OUT_A1 = outline((14.5, 0.93), (14.5, -0.3), ("arc", (22.4, 2.2), 2.5, 270, 450), (22.4, 10.8), (10.8, 10.8), (10.8, 22.4),
                 ("arc", (2.2, 22.4), 2.5, 0, 180), (-0.3, 14.5), (0.93, 14.5), ("arc", (2.43, 11.9), 1.5, 180, 270),
                 ("arc", (0, 0), 8.80, degrees(atan2(8.4578, 2.43)), degrees(atan2(2.43, 8.4578))), ("arc", (11.9, 2.43), 1.5, 180, 270))


def type_a1(h):
    """Type A.1: two flats of 190 square metres, one the mirror of the other across the diagonal of the corner plot."""
    P, t, top, ceiling = OUT_A1, 0.40, 5.05, 4.40
    whole = area(P)
    r = h.run(P, t, -0.6, top)
    ring = lambda a, rr=8.80: (rr * cos(radians(a)), rr * sin(radians(a)))
    for k, side in enumerate((Side(h), Side(h, SWAP))):
        A = lambda x, y: r.at(*side.map(x, y))
        cut = lambda s, z, w, high, **o: h.window(r, s, z, w, high, **o)
        # The long window of the bedroom and dining room, and the rounded one of the living room
        cut(A(-0.3, 18.52), 1.45, 4.84, 1.45, leaves=5, rows=5, bars=2, trim="box", blind=(0.0, 0.22)[k], ajar=[((1, 60), (3, 35))[k]])
        a, b = A(0.93, 13.25), A(2.43 + 1.5 * cos(radians(247)), 11.9 + 1.5 * sin(radians(247)))
        cut((a + b) / 2, 1.45, abs(a - b), 1.45, leaves=4, rows=5, bars=2, trim="box", blind=(0.18, 0.0)[k], ajar=[((0, 0), (2, 58))[k]])
        cut(A(2.2, 24.9), 1.45, 1.55, 1.45, leaves=2, rows=5, bars=2, trim="box", blind=(0.0, 0.35)[k])
        cut(A(5.42, 22.4), 1.45, 0.90, 1.45, leaves=2, rows=5, blind=(0.5, 0.2)[k], curtain="none")
        h.door(r, A(7.0, 22.4), Z, 0.95, 2.40, leaves=1, rows=5, bars=2, kick=0.45, ajar=[((0, 0), (0, 72))[k]])
        cut(A(10.8, 13.25), 1.45, 1.50, 1.45, leaves=2, rows=5, bars=2, trim="band", blind=(0.30, 0.0)[k], ajar=[((0, 0), (0, 66))[k]])
        cut(A(10.8, 15.42), 1.45, 1.50, 1.45, leaves=2, rows=5, bars=2, trim="band", blind=(0.0, 0.6)[k])
        h.oculus(r, A(10.8, 18.5), 2.57, 0.40, 2, 2, wide=0.13)
        cut(A(10.8, 20.08), 1.45, 1.10, 1.45, leaves=2, rows=5, blind=(0.0, 0.12)[k], curtain="none", ajar=[((1, 80), (0, 0))[k]])
        # Glazed entrance: three narrow lights between four piers, the middle one the door
        piers = []
        for a, w, door in ((67.0, 0.60, 0), (58.95, 1.02, 1), (51.2, 0.60, 0)):
            s = A(*ring(a))
            if door:
                h.door(r, s, Z, w, 2.35, leaves=1, rows=7, bars=1, kick=0.22, stile=0.20, d=-0.24)
            else:
                cut(s, Z + 0.12, w, 2.23, leaves=1, rows=7, bars=1, trim=None, blind=False, curtain="none", d=-0.24)
            piers += [(s + e * (w / 2 + 0.17) - 0.13, s + e * (w / 2 + 0.17) + 0.13) for e in (-1, 1)]
        # Two lights share the pier between them: drawn twice, its faces lie in one another.
        for q in unary_union([box(u, 0, v, 1) for u, v in piers]).geoms:
            h.trim.block(P, q.bounds[0], q.bounds[2], 0.50, 2.95, 0.055, -0.02, "wall")
        # Steps with rounded ends in front of the door, and the kitchen step
        x, y = ring(58.95)
        n = side.heading(58.95 + 180)
        x, y = side.map(x, y)
        for j, (deep, wide) in enumerate(((1.45, 3.0), (1.12, 2.55), (0.78, 2.1))):
            with Put(h.floors, x, y, 0, n) as f:
                f.slab(box(-0.6, -wide / 2, deep, wide / 2).buffer(-0.28).buffer(0.28, 10), -0.1, 0.15 * (j + 1) - 0.001 * (j == 2), "chip")
        h.floors.slab(LineString([side.map(*ring(a, 8.62)) for a in range(46, 72, 2)]).buffer(0.30, cap_style=2).difference(whole.buffer(-0.39)), -0.1, Z - 0.004, "chip")
        side.bank(box(6.45, 22.4, 7.75, 23.3), 0.40, foot=-2.1)
        back_flight(side, "villa-01", 7.10, 23.3, 90, 1.30, 0.40, 0.30)
        h.downpipe(*side.map(10.8, 11.3), top, side.way(1, 0))
        h.lamp(P, A(*ring(47.4)), 2.55)
        h.chimney(*side.map(9.6, 21.2), top - 0.26, 0.62, 0.42, 0.95)

        # Partitions and rooms
        L = ceiling
        door = lambda s, turn=0, wide=0.86, high=2.44: (s, wide, high, turn)
        wall, other = ("inside_a", "inside_c") if k == 0 else ("inside_b", "inside_a")
        side.inside((4.40, 10.45), (4.40, 22.05), Z, L, 0.10, [door(1.00, 72), door(6.90), door(8.85, -40)], face="inside", back=wall)
        side.inside((-0.06, 18.47), (4.32, 18.47), Z, L, 0.10, [door(3.40)] if k else (), face=other, back=wall)
        side.inside((0.08, 14.86), (4.32, 14.86), Z, L, 0.10, face=wall, back=other)
        side.inside((6.30, 10.85), (6.30, 22.05), Z, L, 0.40, [door(1.00, -65), door(5.20), door(7.70)], face=other, back="inside")
        side.inside((6.28, 14.45), (10.42, 14.45), Z, L, 0.10, face=other, back="inside_d")
        side.inside((6.28, 18.10), (10.42, 18.10), Z, L, 0.10, face="inside_d", back="inside")
        side.inside((6.28, 19.32), (10.42, 19.32), Z, L, 0.10, [door(0.60, 50)], face="inside")
        side.inside((4.38, 19.75), (5.92, 19.75), Z, L, 0.10, [door(0.76, 30)], face="inside")
        side.inside((5.88, 10.42), (10.80, 10.42), Z, L, 0.40, face="inside", back=other)
        side.inside((2.80, 10.42), (4.42, 10.42), Z, L, 0.40, face="inside", back=wall)
        q = whole.buffer(-0.40, join_style=2)
        half = Polygon([(-9, -8.6), (40, 40.4), (-9, 40)])
        room = lambda x0, y0, x1, y1, mat="tile", **o: side.room(q.intersection(half).intersection(box(x0, y0, x1, y1)), Z, L, mat, **o)
        room(0, 10.82, 4.30, 14.86, "tile_red")
        room(0, 14.96, 4.30, 18.47, "tile_grey")
        room(0, 18.57, 4.30, 25, "tile_red")
        room(4.40, 10.42, 5.90, 19.75, lamp=False)
        room(4.40, 19.85, 5.90, 22, "tile_grey")
        room(6.30, 10.82, 10.4, 14.45, "tile_grey")
        room(6.30, 14.55, 10.4, 18.10, "tile_grey")
        room(6.30, 19.42, 10.4, 22.0, "tile_grey")
        room(2.8, 5, 9.6, 10.42)
        place = lambda name, *a, **o: side.place(name, *a, **o)
        place("bed", 6.35, 12.7, Z, -90, 1.60)
        place("bed", 6.35, 16.4, Z, -90, 0.95)
        place("bed", 4.25, 16.9, Z, 90)
        place("cupboard", 9.0, 14.40, Z, 180, 1.2)
        place("kitchen", 8.8, 21.98, Z, 180)
        place("bath", 5.18, 20.05, Z, 90)
        h.table(*side.map(2.15, 21.9), Z, 1.5, 0.95, side.turn(90), spread="sheet")
        for x, y, a in ((1.35, 21.5, -90), (1.35, 22.3, -90), (2.95, 21.5, 90), (2.95, 22.3, 90)):
            place("chair", x, y, Z, a)
        place("sideboard", 2.6, 18.58, Z, 0, 1.6)
        h.rugs(*side.map(2.7, 12.9), Z, 1.9, 1.9)
        place("armchair", 2.75, 14.35, Z, 180, 0.74, 2)
        place("armchair", 3.85, 12.95, Z, 90)
        place("armchair", 2.2, 11.75, Z, -35)
        h.table(*side.map(2.75, 13.0), Z, 0.72, 0.72, round_=True, high=0.55, mat="walnut")
        for x, y, rr in ((*ring(69.8, 8.50), 0.15), (*ring(47.8, 8.52), 0.13)):
            h.pot(*side.map(x, y), Z - 0.004, rr)
    r.build(plinth=0.52)
    # The party wall on the diagonal
    h.inner.wall(Path.poly([(6.505, 6.223), (10.75, 10.47)]), 0.40, Z - 0.3, ceiling, face="inside", back="inside")
    inner = whole.buffer(-0.2, join_style=2)
    h.roof(inner, ceiling, top)
    h.cap(whole, top, out=0.09, high=0.12)
    h.floors.slab(inner, 0.30, Z - 0.031, "tile")
    # One canopy follows the whole arc, over both entrances
    band = Polygon([ring(a) for a in range(74, 15, -2)] + [ring(a, 7.55) for a in range(17, 74, 2)])
    h.canopy(band.buffer(-0.12, join_style=2).buffer(0.12, 8).union(Polygon([ring(a, 8.85) for a in range(73, 16, -2)] + [ring(a, 8.0) for a in range(17, 74, 2)])).difference(whole), 3.82, 0.18)


def mirrored(half, c):
    """Close an outline whose left half runs from the rear axis round to the front axis x = c."""
    other = [("arc", (2 * c - q[1][0], q[1][1]), q[2], 180 - q[4], 180 - q[3]) if q[0] == "arc" else (2 * c - q[0], q[1]) for q in reversed(half)]
    same = lambda a, b: a[0] != "arc" and b[0] != "arc" and hypot(a[0] - b[0], a[1] - b[1]) < 1e-6
    out = []
    for q in list(half) + other:
        if not (out and same(out[-1], q)):
            out.append(q)
    return outline(*(out[:-1] if same(out[0], out[-1]) else out))


OUT_B = mirrored([(17, 8.95), (12.45, 8.95), (12.45, 7.5), (10.1, 7.5), (10.1, 11.15), (0, 11.15), (0, 5.9), (1.5, 5.9), ("arc", (5.9, 5.9), 4.4, 180, 270),
                  (9.62, 1.5), (9.62, 0), (17, 0)], 17.0)
ROOF_B = [(9.62, 0.12), (5.9, 0.12)] + curve((5.9, 5.9), 5.78, 270, 180, 24) + [(0, 5.9), (0, 11.15), (4.45, 11.15), (4.45, 7.75), (10.1, 7.75), (10.1, 7.5), (12.45, 7.5), (12.45, 8.95), (17.01, 8.95), (17.01, 0), (9.62, 0)]


def type_b(h):
    """Type B: two flats of 165 square metres side by side, with a roof that oversails the rounded terraces."""
    # Fig. 55. High room 4.00 in the clear, on a floor 0.60 up. The
    # last parapet digit reads 0.40 or 0.50. Adopt 5.25 ±0.05 overall.
    P, t, ceiling, low = OUT_B, 0.40, Z + 4.00, 4.05
    top, crown = ceiling + 0.20, 5.25
    whole = area(P)
    MIRROR = lambda x, y: (34.0 - x, y)
    tops, sides = [], (Side(h), Side(h, MIRROR))
    marks = sorted(at(P, *q) for q in ((10.1, 7.75), (4.45, 11.15), (29.55, 11.15), (23.9, 7.75)))
    # The path starts on the rear axis: main, low kitchen strip, main, low strip, main
    for a, b, z in zip([0] + marks, marks + [P.length], (ceiling, low, ceiling, low, ceiling)):
        tops.append((a, b, z))
    r = h.run(P, t, -0.6, tops)
    for k, side in enumerate(sides):
        A = lambda x, y: r.at(*side.map(x, y))
        pick = lambda a, b: (a, b)[k]
        h.window(r, A(0, 10.1), 1.45, 1.20, 1.45, rows=5, bars=2, trim="box", blind=pick(0.0, 0.5))
        h.window(r, A(1.65, 11.15), 1.45, 0.95, 1.45, rows=5, trim="band", blind=pick(0.24, 0.0), ajar=[pick((0, 0), (0, 70))])
        h.window(r, A(5.9 - 4.4 * cos(pi / 4), 5.9 - 4.4 * sin(pi / 4)), 1.45, 1.95, 1.45, leaves=3, rows=5, bars=2, trim="stud", blind=pick(0.12, 0.0), ajar=[pick((0, 0), (1, 65))])
        h.window(r, A(7.70, 1.5), 1.45, 2.10, 1.45, leaves=3, rows=5, bars=2, trim="stud", blind=pick(0.0, 0.36), ajar=[pick((0, 58), (0, 0))])
        h.window(r, A(14.72, 0), 1.45, 1.95, 1.45, leaves=2, rows=5, bars=3, trim="stud", blind=pick(0.0, 0.0), ajar=[pick((1, 62), (0, 0))])
        h.window(r, A(14.85, 8.95), 1.45, 2.00, 1.45, leaves=3, rows=5, trim="stud", blind=pick(0.4, 0.1))
        # The tall glazed screen of the hall inside its studded frame, and the door beside it
        s = A(11.25, 0)
        h.window(r, s, 0.76, 2.10, 3.44, leaves=2, rows=7, bars=2, top=1.10, trim=None, blind=False, curtain="none")
        h.studs(P, s, 0.76, 2.10, 3.44, 0.50, 0.52, foot=0.10)
        h.door(r, A(9.62, 0.93), Z, 0.86, 3.40, leaves=1, rows=5, bars=2, kick=0.40, top=0.92, light=2, ajar=[pick((0, 0), (0, 0))])
        h.door(r, A(10.72, 7.5), Z, 0.86, 2.45, leaves=1, rows=5, bars=2, kick=0.45, ajar=[pick((0, 78), (0, 0))])
        h.door(r, A(11.85, 7.5), Z, 0.80, 2.45, leaves=1, rows=5, bars=2, kick=0.45)
        h.door(r, A(7.25, 11.15), Z, 0.86, 2.45, leaves=1, rows=4, bars=2, kick=0.45)
        h.window(r, A(8.75, 11.15), 1.60, 0.90, 1.25, rows=4, blind=pick(0.0, 0.2), curtain="none", ajar=[pick((1, 82), (0, 0))])
        h.window(r, A(5.5, 11.15), 2.00, 0.50, 0.85, leaves=1, rows=3, bars=2, blind=False, curtain="none")
        h.lamp(P, A(8.95 if k else 9.05, 1.5), 2.75)
        # Terrace, rails and steps between scrolled cheeks
        deck = side.shape(Polygon([(0, 5.9)] + curve((5.9, 5.9), 5.9, 180, 270, 28) + [(9.62, 0), (9.62, 1.5), (5.9, 1.5)] + curve((5.9, 5.9), 4.4, 270, 180, 28)))
        h.floors.slab(deck, -2.0, Z - 0.075, "plinth")
        h.floors.slab(deck.buffer(0.03).difference(whole), Z - 0.0749, Z - 0.004, "tile_red", side="chip")
        side.rail([(0.07, 5.84, Z)] + [(*q, Z) for q in curve((5.9, 5.9), 5.83, 180, 270, 24)] + [(7.62, 0.07, Z)], high=0.78, bars=3, low=0.26)
        low_path = gate_path("villa-02", k)
        count = round((Z - low_path) / 0.16)
        # The path sets the risers. Bury the flight and both cheeks below
        # their own terrace on sheet 28, which falls south between the doors.
        foot = min(low_path, upper_garden("villa-02", *side.map(8.82, 0.0))) - 0.30
        side.flight(8.82, 0.0, -90, 1.62, count - 1, Z, 0.30, (Z - low_path) / count, foot=foot)
        side.curl([(7.90, 0.10), (7.90, -0.72)], 0.42, 0.20, 0.18, way=-1, r=0.16, foot=foot)
        side.curl([(9.76, 0.10), (9.76, -0.72)], 0.42, 0.20, 0.18, way=1, r=0.16, foot=foot)
        # Back landings
        side.bank(box(6.45, 11.15, 8.0, 12.1), Z, foot=-2.1)
        run, bottom = back_flight(side, "villa-02", 6.45, 11.62, 180, 0.94, Z, 0.28)
        side.rail([(7.94, 11.2, Z), (7.94, 12.04, Z), (6.45, 12.04, Z), (6.45 - run, 12.04, bottom)], bars=3)
        side.bank(box(10.1, 7.5, 12.45, 8.95), Z, foot=-2.1)
        run, bottom = back_flight(side, "villa-02", 10.68, 8.95, 90, 1.10, Z, 0.30)
        side.rail([(11.27, 8.95 + run, bottom), (11.27, 8.89, Z), (12.42, 8.89, Z)], bars=3)
        # Low kitchen wing with its own thin roof
        strip = side.box(4.45, 7.75, 10.1, 11.15)
        side.wall([(9.70, 7.75), (4.45, 7.75), (4.45, 10.75)], 0.40, 3.42, ceiling, face="wall", back="inside")
        h.floors.slab(strip.buffer(-0.2, join_style=2), 3.60, 3.75, "inside")
        h.trim.slab(strip.buffer(0.16, join_style=2).difference(side.box(-1, 6, 4.46, 12)).difference(side.box(4, 6, 10.2, 7.76)), low, low + 0.17, "roof", side="coping", under="wall")
        h.chimney(*side.map(9.2, 10.2), low + 0.17, 0.62, 0.42, 0.9)
        h.downpipe(*side.map(4.75, 11.15), low, (0, 1))
        h.downpipe(*side.map(12.75, 8.95), top, (0, 1))
        # Partitions and rooms
        L, l = ceiling, 3.60
        door = lambda s, turn=0, wide=0.86, high=2.44: (s, wide, high, turn)
        wall, other = ("inside_c", "inside_a") if k == 0 else ("inside_a", "inside_b")
        side.inside((1.51, 5.9), (4.47, 5.9), Z, L, 0.41, face=wall, back="inside_d")
        side.inside((4.45, 5.9), (9.64, 5.9), Z, L, 0.10, [door(0.70, 60)], face=wall, back="inside")
        side.inside((4.45, 5.98), (4.45, 10.80), Z, 3.42, 0.40, [door(0.72)], face="inside", back="inside_d")
        side.inside((4.45, 5.98), (4.45, 7.76), 3.41, L, 0.40, face="inside", back="inside_d")         # and on up to the ceiling of the high rooms
        side.inside((4.08, 7.35), (9.74, 7.35), Z, 3.42, 0.40, [door(1.83), door(4.98, 35)], face="inside")
        side.inside((6.55, 7.74), (6.55, 10.78), Z, l, 0.10, [door(2.55)], face="inside")
        side.inside((4.43, 9.80), (6.47, 9.80), Z, l, 0.10, face="inside")
        side.inside((6.13, 1.88), (6.13, 5.92), Z, L, 0.10, face=other, back=wall)
        side.inside((10.05, 1.5), (10.05, 7.14), Z, L, 0.40, [door(2.35, 75), door(5.10, 0, 1.00)], face="inside", back=other)
        side.inside((12.88, 0.38), (12.88, 8.57), Z, L, 0.40, [door(3.35, -80), door(4.85)], face="inside_a", back="inside")
        side.inside((12.86, 4.45), (16.82, 4.45), Z, L, 0.10, face="inside_a", back=other)
        q = whole.buffer(-0.40, join_style=2)
        room = lambda x0, y0, x1, y1, mat="tile", top=L, **o: side.room(q.intersection(box(x0, y0, x1, y1)), Z, top, mat, **o)
        room(0.3, 6.3, 4.05, 10.8, "tile_grey")
        room(1.8, 1.8, 6.03, 5.9, "tile_red")
        room(6.13, 1.8, 9.62, 5.9, "tile_red")
        room(4.45, 6.0, 9.62, 7.35, lamp=False)
        room(4.45, 7.75, 6.45, 9.8, "tile_grey", l)
        room(4.45, 9.9, 6.45, 10.8, "tile_grey", l, lamp=False)
        room(6.55, 7.75, 9.75, 10.8, "tile_grey", l)
        room(10.02, 0.3, 12.45, 7.2)
        room(12.85, 0.3, 16.8, 4.45, "tile_red")
        room(12.85, 4.55, 16.8, 8.6, "tile_grey")
        put = side.place
        put("bed", 5.98, 3.95, Z, 90, 1.60)
        put("bed", 0.45, 7.6, Z, -90)
        put("cupboard", 3.0, 6.32, Z, 0, 1.4)
        put("bed", 16.75, 6.7, Z, 90, 1.60)
        put("cupboard", 14.0, 4.57, Z, 0, 1.2)
        put("kitchen", 9.70, 9.0, Z, 90)
        put("bath", 5.20, 7.95, Z, 90)
        h.table(*side.map(7.9, 3.7), Z, 1.25, 1.25, round_=True)
        for a in (10, 100, 190, 280):
            put("chair", 7.9 + 0.95 * cos(radians(a)), 3.7 + 0.95 * sin(radians(a)), Z, a + 90)
        put("sideboard", 7.9, 5.86, Z, 180, 1.6)
        h.rugs(*side.map(14.8, 2.3), Z, 2.6, 1.9)
        put("armchair", 14.8, 3.95, Z, 180, 0.74, 2)
        put("armchair", 13.5, 2.3, Z, -75)
        put("armchair", 16.1, 2.2, Z, 80)
        h.table(*side.map(14.8, 2.35), Z, 0.75, 0.75, round_=True, high=0.55, mat="walnut")
        put("chair", 12.0, 5.4, Z, 90)
        h.pot(*side.map(10.45, 0.75), Z, 0.15)
        for x, y, rr in ((2.6, 1.62, 0.16), (3.1, 1.25, 0.13), (7.3, 1.15, 0.16)):
            h.pot(*side.map(x, y), Z - 0.004, rr)
    r.build(plinth=Z - 0.02)
    h.inner.wall(Path.poly([(17.2, 0.3), (17.2, 8.62)]), 0.40, Z - 0.3, ceiling, face="inside_a", back="inside_a")
    main = Polygon(ROOF_B)
    main = unary_union([main, affinity.scale(main, -1, 1, origin=(17.0, 0))])
    # In section the slab over the round terrace is one step above
    # the room roof. The 0.24 m width of the upstand is inferred.
    inner = whole.buffer(-0.2, join_style=2)
    room = main.intersection(whole)
    well = room.buffer(-0.24, join_style=2)
    h.floors.slab(room, ceiling, top, "roof", side="wall", under="inside")
    h.walls.slab(room.difference(well), top, crown - 0.20, "wall")
    h.trim.slab(main.buffer(0.125, join_style=2).difference(well), crown - 0.20, crown,
                "roof", side="coping", under="wall")
    h.floors.slab(inner, 0.30, Z - 0.031, "tile")
    h.chair(7.05, 0.80, Z, 20, "joinery", "joinery")
    h.chair(26.4, 0.85, Z, -30, "joinery", "joinery")


OUT_B1 = mirrored([(16.5, 10.9), (7.1, 10.9), (7.1, 10.1), (2.63, 10.1), (2.63, 6.7), ("arc", (2.2, 4.5), 2.2, 90, 270), (7.0, 2.3), (7.0, 0), (12.1, 0),
                   (12.1, 0.45), (16.5, 0.45)], 16.5)


def type_b1(h):
    """Type B.1: two flats of 165 square metres. A high centre with low wings that end in rounded dining rooms."""
    # Fig. 56 measures to the upper edge of the coping, from the floor.
    cap = 0.10
    P, t, hi, lo = OUT_B1, 0.40, Z + 4.90 - cap, 4.12
    whole = area(P)
    sides = (Side(h), Side(h, lambda x, y: (33.0 - x, y)))
    marks = sorted(at(P, *q) for q in ((7.1, 10.5), (7.0, 2.29), (26.0, 2.29), (25.9, 10.5)))
    r = h.run(P, t, -0.6, [(a, b, z) for a, b, z in zip([0] + marks, marks + [P.length], (hi, lo, hi, lo, hi))])
    for k, side in enumerate(sides):
        A = lambda x, y: r.at(*side.map(x, y))
        pick = lambda a, b: (a, b)[k]
        # The front window sits under a splayed head
        s, w, z, head = A(9.55, 0), 3.40, 1.56, 2.76
        h.window(r, s, z, w, head - z, leaves=7, rows=1, trim="sill", blind=pick(0.0, 0.28), ajar=[pick((2, 65), (0, 0))])
        r.holes.append(Polygon([(s - w / 2, head - 0.01), (s + w / 2, head - 0.01), (s + w / 2 + 0.16, 3.20), (s - w / 2 - 0.16, 3.20)]))
        h.trim.profile(P, [(-0.395, head), (-0.19, head), (-0.002, 3.215), (-0.395, 3.215)], "wall", s - w / 2 - 0.17, s + w / 2 + 0.17)
        # Loggia
        h.door(r, A(13.18, 0.45), Z, 0.84, 2.26, leaves=1, rows=4, bars=2, kick=0.40, ajar=[pick((0, 0), (0, 74))])
        h.window(r, A(14.75, 0.45), 1.90, 2.24, 0.96, leaves=4, rows=1, trim="sill", blind=pick(0.0, 0.0), curtain="pair")
        h.door(r, A(5.90, 2.3), Z, 1.66, 2.40, leaves=2, rows=4, bars=2, kick=0.35)
        h.window(r, A(0.0, 4.5), 1.80, 3.10, 1.08, leaves=4, rows=1, bars=2, trim="box", blind=pick(0.15, 0.0), ajar=[pick((1, 55), (0, 0))])
        h.door(r, A(2.63, 7.60), Z, 0.88, 2.42, leaves=1, rows=4, bars=2, kick=0.45)
        h.window(r, A(4.60, 10.1), 1.50, 1.40, 1.30, blind=pick(0.0, 0.3), curtain="none", ajar=[pick((0, 76), (0, 0))])
        h.window(r, A(6.60, 10.1), 1.95, 0.50, 0.85, leaves=1, rows=3, bars=2, blind=False, curtain="none")
        h.window(r, A(8.50, 10.9), 1.95, 0.80, 0.85, rows=2, blind=False, curtain="none")
        h.window(r, A(11.10, 10.9), 1.50, 2.60, 1.30, leaves=4, trim="band", blind=pick(0.35, 0.0))
        h.window(r, A(13.95, 10.9), 1.50, 1.30, 1.30, trim="band", blind=pick(0.0, 0.62), ajar=[pick((0, 60), (0, 0))])
        # Entrance landing, loggia edge and kitchen steps
        side.bank(box(4.95, 0.0, 7.0, 2.3), Z, foot=-0.75)
        path = gate_path("villa-04", k) + (0.30 + B1_CLIMB) * k
        risers = 3 if k else 2
        side.flight(4.95, 1.70, 180, 1.18, risers - 1, Z, 0.32, rise=(Z - path) / risers, foot=-0.65)
        side.rail([(6.96, 0.06, Z), (5.01, 0.06, Z), (5.01, 1.06, Z),
                   (4.95 - (risers - 1) * 0.32, 1.06, path + 0.10)], bars=4, high=0.84)
        side.bank(box(1.10, 6.78, 2.63, 10.0).difference(whole), Z, foot=-1.45)
        kitchen = B1_S if k else B1_N
        count = 7 if k else 4
        side.flight(1.10, 7.25, 180, 0.92, count - 1, Z, 0.30, rise=(Z - kitchen) / count, foot=kitchen - 0.35)
        side.rail([(1.10 - (count - 1)*0.30, 7.74, kitchen + 0.10), (1.16, 7.74, Z), (1.16, 9.94, Z), (2.60, 9.94, Z)], bars=3)
        h.lamp(P, A(4.62, 2.3), 2.60)
        # Partitions and rooms
        T, L = 4.40, 3.80
        door = lambda s, turn=0, wide=0.86, high=2.44: (s, wide, high, turn)
        wall, other = ("inside_b", "inside_d") if k == 0 else ("inside_a", "inside_c")
        side.wall([(7.0, 10.49), (7.0, 2.31)], 0.39, L - 0.05, hi, face="wall", back="inside")
        side.inside((7.40, 2.70), (7.40, 5.24), Z, L - 0.05, 0.40, face=wall, back="inside")
        side.inside((12.05, 0.42), (12.05, 5.24), Z, T, 0.40, face=other, back=wall)
        side.inside((16.32, 5.25), (7.02, 5.25), Z, T, 0.40, [door(3.75, 82), door(8.25, pick(-84, 80))], face="inside", back=wall)       # the doors open into the rooms
        side.inside((3.02, 6.52), (13.09, 6.52), Z, T, 0.10, [door(5.05), door(9.40)], face="inside", back=other)
        side.inside((13.12, 5.24), (13.12, 10.52), Z, T, 0.10, [door(0.68)], face=other, back=wall)
        side.inside((9.38, 6.60), (9.38, 10.52), Z, T, 0.10, [door(0.70)], face=wall, back="inside")
        side.inside((7.46, 7.83), (7.46, 10.52), Z, T, 0.10, face="inside")
        side.inside((6.18, 7.83), (6.18, 9.72), Z, L, 0.10, face="inside")
        side.inside((6.16, 7.80), (9.30, 7.80), Z, L, 0.10, [door(0.70, 0, 0.76), door(2.55)], face="inside")
        side.inside((7.02, 7.80), (9.40, 7.80), L - 0.01, T, 0.10, face="inside")                       # and on up to the ceiling of the high rooms
        side.inside((6.18, 6.60), (6.18, 7.84), Z, L, 0.10, [door(0.62, 0, 0.80)], face="inside")
        side.screen((4.85, 2.68), (4.85, 6.54), Z, L, 0.10, 1.93, 2.92, 2.60, "inside", other, pick((0, 0), (0, 86)))
        q = whole.buffer(-0.40, join_style=2)
        room = lambda x0, y0, x1, y1, mat="tile", top=T, **o: side.room(q.intersection(box(x0, y0, x1, y1)), Z, top, mat, **o)
        room(0.2, 2.5, 4.75, 6.52, "tile_red", L)
        room(4.85, 2.5, 7.0, 6.52, "tile", L)
        room(7.40, 0.3, 11.65, 4.85, "tile_red")
        room(12.05, 0.3, 16.3, 4.85, "tile_red")
        room(7.0, 5.25, 13.02, 6.52, lamp=False)
        room(3.0, 6.62, 6.08, 9.8, "tile_grey", L)
        room(6.18, 7.9, 7.36, 9.8, "tile_grey", L, lamp=False)
        room(6.08, 6.62, 9.28, 7.8, "tile", L, lamp=False)
        room(7.46, 7.9, 9.28, 10.6, "tile_grey")
        room(9.38, 6.62, 13.02, 10.6, "tile_grey")
        room(13.12, 5.25, 16.3, 10.6, "tile_grey")
        put = side.place
        furnish_b1(h, side, k, T, L)
        for x, y, rr in ((6.65, 0.36, 0.16), (6.3, 0.34, 0.13), (16.0, 0.05, 0.13)):
            h.pot(*side.map(x, y), Z - 0.004, rr)
        h.chimney(*side.map(6.7, 7.4), lo, 0.62, 0.42, 1.0)
        h.downpipe(*side.map(2.95, 10.1), lo, (0, 1))
        h.downpipe(*side.map(12.98, 10.9), hi, (0, 1))
        low = whole.intersection(side.box(-1, 2.0, 7.0, 10.5))
        h.floors.slab(low.intersection(whole.buffer(-0.2, join_style=2)), L, L + 0.14, "inside")
        h.trim.slab(low.buffer(0.15).difference(side.box(6.99, -1, 20, 12)), lo, lo + 0.15, "roof", side="coping", under="wall")
    r.build()
    # Loggia floor, party screen and lintel
    f = h.floors
    deck = box(12.1, -0.28, 20.9, 0.46)
    f.slab(deck, -0.3, Z - 0.09, "wall")
    f.slab(deck.buffer(0.03).difference(whole), Z - 0.0899, Z - 0.004, "tile_red", side="chip")
    h.canopy(box(12.1, -0.32, 20.9, 0.46), 2.94, 0.27)
    h.walls.cube(16.35, -0.27, Z - 0.01, 16.65, 0.46, 2.945, "wall")
    for a, b in ((12.13, 16.33), (16.67, 20.87)):
        h.rail([(a, -0.22, Z), (b, -0.22, Z)], bars=3, high=0.82, low=0.30, ends=True)
    h.inner.wall(Path.poly([(16.7, 0.83), (16.7, 10.52)]), 0.40, Z - 0.3, 4.40, face="inside_c", back="inside_d")
    inner = whole.buffer(-0.2, join_style=2)
    high = box(7.0, -1, 26.0, 11).intersection(whole)
    h.roof(inner.intersection(high.buffer(-0.15)), 4.40, 4.86)
    h.cap(high, hi, out=0.07, high=cap)
    f.slab(inner, 0.30, Z - 0.031, "tile")


def furnish_b1(h, side, k, T, L):
    """The sheet names no room of type B.1. It draws the range, the bath and two fitted wardrobes, so the two rooms with a wardrobe are bedrooms,
    the round end behind the glazed screen is the dining room, and the square front room beside the hall is the sitting room."""
    put, wood = side.place, "walnut"
    put("fitted", 12.05, 2.92, Z, -90)
    put("fitted", 15.38, 5.25, Z, 0)
    # Bedrooms
    put("fine_bed", 16.25, 2.72, Z, 90, 1.64, seed=4 + k)
    put("fine_bed", 9.40, 7.70, Z, -90, 0.92, seed=7 + k)
    put("fine_bed", 9.40, 9.70, Z, -90, 0.92, seed=11 + k)
    put("fine_bed", 16.25, 8.35, Z, 90, 0.92, seed=15 + k)
    put("cupboard", 13.00, 8.60, Z, 90, 1.30)
    h.table(*side.map(13.95, 10.10), Z, 1.10, 0.62, mat=wood)
    h.table(*side.map(15.05, 4.52), Z, 1.00, 0.44, mat=wood)
    # Sitting room: a wireless on a low cabinet
    put("sideboard", 10.62, 4.83, Z, 180, 1.30, 0.42, 0.72, doors=2)
    h.radio(*side.map(10.62, 4.62), Z + 0.72, 180)
    # Dining room
    h.table(*side.map(2.72, 4.50), Z, 1.80, 0.94, spread="sheet")
    put("sideboard", 3.42, 6.28, Z, 180, 1.55)
    # Kitchen: the range and the sink stand against the pantry, as drawn, and a table opposite
    put("kitchen", 6.07, 8.66, Z, 90, 1.9, bool(k))
    h.table(*side.map(3.46, 8.95), Z, 0.72, 1.06)
    put("chair", 4.02, 8.80, Z, 86)
    put("chair", 3.52, 8.12, Z, 4)
    h.dishes(*side.map(3.44, 9.05), Z + 0.76)
    put("shelf", 4.35, 6.63, Z + 1.52, 0, 0.90)
    put("bath", 8.58, 10.48, Z, -90)
    arredi.villa_b1(h.group, Z, side, k, T, L)


# Sites, gardens and views -----------------------------------------------------

FLIP_B, FLIP_B1 = (lambda q: affinity.scale(q, -1, 1, origin=(17.0, 0))), (lambda q: affinity.scale(q, -1, 1, origin=(16.5, 0)))
FLIP_A1 = lambda q: transform(lambda x, y, z=None: (y, x), q)
both = lambda flip, *shapes: [s for q in shapes for s in (q, flip(q))]
ARC_A1 = curve((-5.2, -5.1), 5.7, 90, 0, 14)
# Small flights beside the retaining walls, INCIS 28. Upper edge, direction
# of descent and clear width. The wall fixes the edge. Runs and landings are
# inferred from the adjacent terraces and the narrow cement walk.
RETURNS = {
    "villa-01": [(-0.90, 14.50, 90, 0.90), (14.50, -0.90, 0, 0.90)],
    "villa-02": [(4.20, -0.65, 180, 0.90), (29.80, -0.65, 0, 0.90)],
    "villa-03": [(-2.90, 17.10, 90, 1.00)],
    "villa-04": [(-2.90, 9.00, 90, 1.10), (35.90, 9.00, 90, 1.10)],
}


def garden_flights(key):
    for x, y, turn, width in RETURNS[key]:
        u, v = round(cos(radians(turn))), round(sin(radians(turn)))
        top = upper_garden(key, x, y) + (0.035 if key == "villa-03" else 0.045)
        for n in range(3, 16):
            run = (n - 1) * 0.30
            low = lower_garden(key, x + u * run, y + v * run) + 0.045
            if key == "villa-04" and x < 0:
                # 12 mm extra on the cement landing gives four equal
                # risers below 170 mm, instead of five very short ones.
                low += 0.012
            rise = (top - low) / n
            if rise <= 0.17:
                break
        assert 0.13 <= rise <= 0.17
        r = width / 2

        def strip(a, b, left=-r, right=r):
            q = box(a, left, b, right)
            return affinity.translate(affinity.rotate(q, turn, origin=(0, 0)), x, y)

        high = strip(-1.85 if key == "villa-03" else -1.0, 0)
        step = strip(0, run)
        foot = strip(run, run + 1.0)
        if key == "villa-01":
            high = strip(-1, 0, -1.50, r) if turn else strip(-1, 0, -r, 1.50)
        if key == "villa-02":
            foot = strip(run, run + 1.0, -2.4, r) if turn else strip(run, run + 1.0, -r, 2.4)
        if key in ("villa-03", "villa-04"):
            # Join the walk round the back, at right angles to the flight.
            foot = strip(run, run + 1.0, -3.65, r) if x < 0 else strip(run, run + 1.0, -r, 3.65)
            if key == "villa-04":
                high = strip(-1, 0, -3.05, r) if x < 0 else strip(-1, 0, -r, 3.05)
        yield (x, y, turn, width, n - 1, top, 0.30, rise), high, step, foot, low


def garden_stairs(h, key):
    clear = []
    for args, high, step, foot, low in garden_flights(key):
        x, y, turn, width, count, top, tread, rise = args
        h.flight(*args, side="wall", foot=low - 0.30, solid=(key == "villa-03"))
        h.yard.slab(high, low - 0.30, top, "pave", side="plinth")
        if key == "villa-03":
            # Keep the bottom landing level across the whole last tread.
            x0, y0, x1, y1 = foot.bounds
            end = LOW_A + 0.043
            section = Polygon([(0, low - 0.29), (x1 - x0, end - 0.29), (x1 - x0, end),
                               (x + width / 2 - x0, low), (0, low)])
            h.yard.panel(Path.poly([(x0, y0), (x1, y0)]), section, 0, y0 - y1,
                         "plinth", "plinth", "plinth", "pave", step=99)
        else:
            h.yard.slab(foot, low - 0.30, low, "pave", side="plinth")
        clear.extend((high, step, foot))
    return unary_union(clear)


# Two axes on the arc, 3 m apart along it. A short straight length inside
# each opening lets the leaf swing, then the path leads to its own porch.
def corner_entries():
    f = LineString(ARC_A1)
    for d, a in ((-1.50, 58.95), (1.50, 31.05)):
        s = f.length/2 + d
        p, b = f.interpolate(s), f.interpolate(s + 0.10)
        u, v = (p.y - b.y)*10, (b.x - p.x)*10
        axis = LineString([(p.x - 0.20*u, p.y - 0.20*v), (p.x + 1.1*u, p.y + 1.1*v),
                           (8.20*cos(radians(a)), 8.20*sin(radians(a)))])
        yield (p.x, p.y, 1.40), axis.buffer(0.85, cap_style=2)


GATES_A1, PATHS_A1 = map(list, zip(*corner_entries()))

# Fences, gates, paths and the low walls beside each house are scaled from INCIS sheet 28. Beds are inferred.
LAND = {
    "villa-01": dict(plot=[(-5.2, 28.2)] + ARC_A1 + [(28.7, -5.1), (28.7, 26.0), (1.15, 39.5)], fence=[(1.15, 39.5), (-5.2, 28.2)] + ARC_A1 + [(28.7, -5.1)],
                     foot=lambda: unary_union([area(OUT_A1), Point(0, 0).buffer(8.8, 64).difference(Point(0, 0).buffer(7.3, 64)).intersection(Polygon([(0, 0), (2.4, 9.5), (9.5, 9.5), (9.5, 2.4)]))]),
                     gates=GATES_A1, paths=PATHS_A1,
                     walls=[[(-5.0, 14.5), (-1.50, 14.5)], [(14.5, -1.50), (14.5, -5.0)]], backs=[[(28.7, -4.9), (28.7, 26.0), (1.15, 39.5)]],
                     planted=[Polygon([(-9, -9), (14.2, -9), (14.2, 14.2), (-9, 14.2)])], strips=[box(15, -6, 27.8, -1.4), box(-6, 15, -1.4, 28)]),
    "villa-02": dict(plot=[(-4.75, -4.9), (36.4, -4.9)] + curve((36.4, -2.3), 2.6, 270, 360, 6)[1:] + [(40.2, 26.5), (-4.75, 26.5)],
                     fence=[(-4.75, -4.9), (36.4, -4.9)] + curve((36.4, -2.3), 2.6, 270, 360, 6)[1:] + [(40.2, 26.5)],
                     foot=lambda: unary_union([area(OUT_B)] + both(FLIP_B, Point(5.9, 5.9).buffer(5.9, 32), box(5.9, 0, 9.7, 2), box(7.7, -1.0, 9.95, 0.1), box(5.5, 11, 8, 12.1), box(10, 7, 12.5, 10))),
                     gates=[(8.85, -4.9, 1.4), (25.15, -4.9, 1.4)], paths=both(FLIP_B, box(7.95, -5, 9.75, -0.9)),
                     walls=[[(4.2, -4.7), (4.2, -1.25)], [(29.8, -1.25), (29.8, -4.7)]], backs=[[(40.2, 26.5), (-4.75, 26.5)]],
                     planted=[box(-5, -5, 39, 5)], strips=[box(-4, 14, -1.6, 26), box(3, 23.6, 31, 26)]),
    "villa-03": dict(plot=[(-6.1, -2.5)] + curve((-3.5, -2.5), 2.5, 180, 270, 6)[1:] + [(38.2, -5.0), (37.6, 30.1), (-4.4, 32.8)],
                     fence=[(-4.4, 32.8), (-6.1, -2.5)] + curve((-3.5, -2.5), 2.5, 180, 270, 6)[1:] + [(38.2, -5.0)],
                     foot=lambda: unary_union([area(OUT_A), TERRACE_A, box(0, 13.2, 1.8, 15.7), box(5.5, 16.8, 9.9, 18.0), box(9.4, 10.5, 10.7, 14.7), box(22.2, 8.6, 26.72, 11.0), box(26.7, 0, 27.84, 2.5)]),
                     gates=[(17.52, -5.0, 1.75), (-5.45, 14.3, 1.5)], paths=[box(16.65, -5, 18.41, -1.0), box(-6.2, 13.35, 0.3, 15.25)],
                     walls=[[(28.05, -4.8), (28.05, 0.0)], [(-5.2, 17.1), (-3.6, 17.1)], [(-2.2, 17.1), (0.7, 17.1)]], backs=[[(38.1, -4.6), (37.5, 30.0), (-4.3, 32.7)]],
                     planted=[box(-7, -6, 27.8, 16.9)], strips=[box(29.4, -5, 39, 1.0), box(34.6, 1.2, 39, 30), box(10, 27.6, 34, 33), box(28.9, 4.0, 33.2, 24.0)]),
    "villa-04": dict(plot=[(-8.0, -2.4)] + curve((-5.4, -2.4), 2.6, 180, 270, 6)[1:] + curve((39.3, -2.4), 2.6, 270, 360, 6) + [(43.4, 26.6), (-6.7, 26.6)],
                     fence=[(-6.7, 26.6), (-8.0, -2.4)] + curve((-5.4, -2.4), 2.6, 180, 270, 6)[1:] + curve((39.3, -2.4), 2.6, 270, 360, 6) + [(43.4, 26.6)],
                     foot=lambda: unary_union([area(OUT_B1), box(12, -0.3, 21, 0.5)] + both(FLIP_B1, box(3.95, 0, 7, 2.3), box(0.2, 6.7, 2.7, 10.1))),
                     gates=[(3.2, -5.0, 1.4), (29.8, -5.0, 1.4)], paths=both(FLIP_B1, box(2.3, -5, 4.1, 2.3)),
                     walls=[[(-7.2, 9.0), (-3.6, 9.0)], [(-2.2, 9.0), (1.0, 9.0)], [(32.0, 9.0), (35.2, 9.0)], [(36.6, 9.0), (42.4, 9.0)]], backs=[[(43.4, 26.6), (-6.7, 26.6)]],
                     planted=[box(-9, -6, 43, 8.7)], strips=[box(-7, 11, -4, 26), box(6, 23.4, 27, 26.4)]),
}


def beds_of(key):
    """Planting beds in sheet coordinates: the front garden between fence, paths and house, and strips behind."""
    g = LAND[key]
    plot = Polygon(g["plot"])
    clear = unary_union([g["foot"]().buffer(1.0)] + [p.buffer(0.10) for p in g["paths"]] + [LineString(w).buffer(0.35) for w in g["walls"] + g["backs"]])
    if key in RETURNS:
        clear = clear.union(unary_union([q for _, h, s, f, _ in garden_flights(key)
                                         for q in (h, s, f)]).buffer(0.10))
    region = plot.buffer(-0.42).intersection(unary_union(g["planted"] + g["strips"])).difference(clear)
    return [q for q in kit.pieces(region.buffer(-0.35).buffer(0.35)) if q.area > 1.5]


def garden_shapes(key):
    """The soil of each bed as plain corner lists, for planting."""
    return [[(round(x, 2), round(y, 2)) for x, y in p.buffer(-0.10, join_style=2).simplify(0.03).exterior.coords[:-1]] for p in beds_of(key)]


def stepped_garden(h, key):
    """The raised frontage, lower apron and two retaining walls on sheet 28."""
    g = LAND[key]
    plot, foot = Polygon(g["plot"]), g["foot"]()
    upper = plot.intersection(HIGH[key])
    low = plot.difference(upper)
    house = area({"villa-01": OUT_A1, "villa-02": OUT_B, "villa-04": OUT_B1}[key])
    line = LineString(g["fence"])
    base = min(p[2] for p in BELOW[key]) - 0.5
    # Found the walls and the rounded terrace on the low side as well.
    # Each rear landing is founded separately. A solid under the entire
    # outline also fills the lower treads beyond the kitchen at B.
    support = house if key == "villa-02" else foot
    h.yard.slab(support.buffer(-0.04), base, -0.16, "plinth")

    def grade(start, height):
        h.yard.v[start:] = [(x, y, z + height(key, x, y)) for x, y, z in h.yard.v[start:]]

    def frontage(site, x, y):
        if site == "villa-01":
            t = min(1, max(0, (x - y + 0.8) / 1.40))
            return north * (1 - t) + south * t
        # Follow the two gate sills, with a level panel on either side of each.
        a = min(1, max(0, (x - 9.95) / (24.05 - 9.95)))
        return north * (1 - a) + south * a

    north, south = (gate_path(key, i) for i in (0, 1))
    start, bars = len(h.yard.v), len(h.iron.v)
    h.fence(g["fence"], [(line.project(Point(x, y)), w) for x, y, w in g["gates"]], foot=base)
    grade(start, frontage)
    h.iron.v[bars:] = [(x, y, z + frontage(key, x, y)) for x, y, z in h.iron.v[bars:]]
    for w in g["backs"]:
        start = len(h.yard.v)
        h.fence(w, comb=False, base=1.05, high=0.98, post=0.24, foot=-0.65)
        grade(start, lower_garden)
    for w in g["walls"]:
        start = len(h.yard.v)
        h.fence(w, comb=False, base=0.42, high=0.40, post=0.24, foot=base)
        grade(start, upper_garden)

    # The front stays up to the retaining line. Between the two gates at B
    # the slope starts and ends at the sides of the entrance steps.
    stairs = garden_stairs(h, key)
    walk = foot.buffer(0.95).difference(foot.buffer(-0.02)).difference(stairs)
    cuts = {"villa-01": (), "villa-02": (9.95, 24.05), "villa-04": (4.1, 28.9)}[key]
    strips = [upper.intersection(box(a, -9, b, 45)) for a, b in zip((-12, *cuts), (*cuts, 46))]
    for strip in strips:
        start = len(h.yard.v)
        h.yard.slab(strip.difference(house.buffer(-0.2)), base, 0.0, "soil", side="plinth")
        apron = strip.intersection(walk).difference(unary_union(g["paths"]))
        if key == "villa-04":
            apron = apron.difference(box(-1, 6.76, 1.10, 7.74))
        h.yard.slab(apron, -0.12, 0.045, "pave")
        grade(start, upper_garden)
    for i, path in enumerate(g["paths"]):
        z = gate_path(key, i)
        if key == "villa-04":
            a, b, c, d = path.bounds
            if i == 1:
                gate_steps(h, path.union(box(28.61, 1.10, a, d)), z, 1.0, base, climb=B1_CLIMB)
                continue
            path = box(a, b - 0.36, c, d).union(box(c, 1.1, 4.70, d))
        else:
            if key == "villa-01":
                # Keep the two thresholds distinct. The path falls to a
                # common 10 mm above soil at the foot of the porch stairs.
                start = len(h.yard.v)
                h.yard.slab(path.intersection(upper), base, z, "path", side="plinth")
                for j in range(start, len(h.yard.v)):
                    x, y, height = h.yard.v[j]
                    t = min(1, max(0, (x + y + 1) / 10))
                    h.yard.v[j] = (x, y, height + t * (0.010 - z))
                continue
            if key == "villa-02" and i == 1:
                # The straight approach rises gently across the street's
                # crossfall to meet the level gate sill.
                a, b, c, d = path.bounds
                start = len(h.yard.v)
                meet = upper.bounds[1]
                h.yard.slab(box(a, meet - 0.88, c, meet + 0.04), base, z, "path", side="plinth")
                for j in range(start, len(h.yard.v)):
                    x, y, height = h.yard.v[j]
                    if y < meet:
                        street = canon.pavement(*canon.on_grid(key, [(x, y)])[0])
                        h.yard.v[j] = (x, y, float(street) - canon.place(key)["level"] + 0.004 + height - z)
            path = path.intersection(upper)
        h.yard.slab(path, base, z, "path", side="plinth")
    start = len(h.yard.v)
    h.yard.slab(low.intersection(walk), -0.25, 0.045, "pave")
    grade(start, lower_garden)
    for bed in beds_of(key):
        for region, height in ((low, lower_garden), (upper, upper_garden)):
            start = len(h.yard.v)
            h.beds(list(kit.pieces(bed.intersection(region))))
            grade(start, height)


def garden(h, key):
    """Fences, gates, walks and beds. Positions from sheet 28, details inferred."""
    if key == "villa-03":
        return garden_a(h)
    if key in HIGH:
        return stepped_garden(h, key)
    # The flats and workers’ houses share this builder and retain their own levels.
    g = LAND[key]
    plot, foot = Polygon(g["plot"]), g["foot"]()
    pts = g["fence"]
    line = LineString(pts)
    h.fence(pts, [(line.project(Point(x, y)), w) for x, y, w in g["gates"]], mat=g.get("mat", "fence"), **g.get("style", {}))
    for w in g["walls"]:
        h.fence(w, comb=False, base=0.42, high=0.40, post=0.24, mat=g.get("mat", "fence"))
    for w in g["backs"]:
        h.fence(w, comb=False, base=1.05, high=0.98, post=0.24, mat=g.get("mat", "fence"))
    walk = foot.buffer(0.95, join_style=1).difference(foot.buffer(-0.02)).intersection(plot)
    h.yard.slab(walk, -0.10, 0.045, "pave")
    for p in g["paths"]:
        h.yard.slab(p.intersection(plot).difference(foot.buffer(0.94)), -0.10, 0.03, "path")
    h.beds(beds_of(key))


def approaches(key):
    """Cement to each gate. Extend into the walk and let the street clip both ends.
    Both corner gates at A1 face the open apron of the square."""
    if key == "villa-01":
        # One continuous apron from the fence to the rounded kerb, as on
        # sheet 28. Separate tongues leave three pockets of bare earth.
        yield box(-8.20, -8.10, 0.50, 0.60)
        return
    land = LAND[key]
    line = LineString(land["fence"])
    for x, y, width in land["gates"]:
        d = line.project(Point(x, y))
        c = line.interpolate(d)
        a, b = line.interpolate(d - 0.01), line.interpolate(d + 0.01)
        run = 1.2
        u, v = (b.y - a.y) / 0.02, (a.x - b.x) / 0.02
        yield LineString([(c.x - 0.25*u, c.y - 0.25*v), (c.x + run*u, c.y + run*v)]).buffer(width / 2, cap_style=2)


# Cement all the way to the wall, including where a line of today's map
# would leave a strip of earth. The two outside streets run more obliquely
# than in the drawing. Keep their kerbs a further 3 m from the face.
PAVED = {key: [*approaches(key), LineString(g["fence"]).buffer(1.9, cap_style=2)] for key, g in LAND.items()}
OUTER_WALKS = {k: [LineString(LAND[k]["fence"][part]).buffer(3.10)] for k, part in
               (("villa-01", slice(0, 3)), ("villa-04", slice(-2, None)))}


PLAN = {
    "villa-01": (type_a1, "Villa type A.1", 11, dict(joinery="5b6f62", blind="8f9b84")),
    "villa-02": (type_b, "Villa type B", 12, dict(wall="ede6d6", joinery="e4dccb", blind="6f8a78")),
    "villa-03": (type_a, "Villa type A", 13, dict(joinery="93a18d", blind="a3ae97", rail="b9bfb4")),       # pale greens that survive on sister houses
    "villa-04": (type_b1, "Villa type B.1", 14, dict(wall="eee8dc", joinery="dfd8c8", blind="9c8a68")),
}
STREET = 7.4                              # half of the 14.8 m between the facing fences of types B and A
site = lambda key, number, x0, x1, y: dict(site=number, **canon.place(key), plot=LAND[key]["plot"],
                                           street=[(x0, y - STREET), (x1, y - STREET), (x1, y), (x0, y)])
SITES = {
    "villa-01": site("villa-01", "01", 0.5, 28.7, -5.1),
    "villa-02": site("villa-02", "02", -4.75, 36.4, -4.9),
    "villa-03": site("villa-03", "03", -3.6, 38.4, -5.0),
    "villa-04": site("villa-04", "04", -5.4, 39.3, -5.0),
}
for key in HIGH:
    boundary = Polygon(LAND[key]["plot"]).buffer(-0.07, join_style=2)
    SITES[key].update(founded=True, terrace=[(list(boundary.exterior.coords)[:-1],
                                              lambda x, y, site=key: lower_garden(site, x, y))])
# The north edge of B faces the wall at A1. B has no second wall
# along this edge. Its earth meets the bank in the intervening strip.
SITES["villa-02"]["open_bank"] = [LAND["villa-02"]["plot"][i] for i in (-1, 0)]
GARDENS = {key: garden_shapes(key) for key in LAND}
AM = dict(day="1939-03-21", hour=8.25, sky="clear", stops=-0.7)       # lights the front of villa-03
PM = dict(day="1939-05-21", hour=17.6, sky="clear", stops=-0.7)       # lights the fronts of the other three
VIEWS = {
    # Type A, villa-03
    "a-corner": dict(site="villa-03", at=(-10.5, -11.0, 1.6), to=(8.5, 4.0, 2.4), lens=32, **AM),
    "a-front": dict(site="villa-03", at=(13.3, -17.5, 1.7), to=(13.3, 0, 2.6), lens=24, **AM),
    "a-loggia": dict(site="villa-03", at=(17.3, -4.2, 1.62), to=(11.2, 4.8, 2.0), lens=30, **AM),
    "a-oculus": dict(site="villa-03", at=(15.2, -6.6, 1.6), to=(5.6, 1.0, 2.9), lens=58, **AM),
    "a-window": dict(site="villa-03", at=(20.6, -6.4, 1.6), to=(24.2, 0.0, 2.15), lens=60, **AM),
    "a-living": dict(site="villa-03", at=(26.05, 0.85, 2.08), to=(19.6, 3.75, 1.52), lens=20, trim=3.0, **AM),
    "a-dining": dict(site="villa-03", at=(19.25, 1.05, 2.05), to=(25.4, 3.55, 1.50), lens=22, trim=3.0, **AM),
    "a-kitchen": dict(site="villa-03", at=(25.12, 5.02, 2.15), to=(22.75, 8.15, 1.62), lens=20, trim=3.0, **AM),
    "a-bedroom": dict(site="villa-03", at=(4.72, 4.86, 2.20), to=(4.30, 0.60, 1.62), lens=18, trim=3.0, **AM),
    # The north flat of type A, room by room: eight views and two more of each place
    # Coffee for two, twenty to eight on a March morning: the hour at which the sun lies over the whole laid end of the table.
    "coffee": dict(site="villa-03", at=(24.98, 3.10, 1.72), to=(24.56, 2.50, 1.39), lens=36, level=False, focus=(5.6, 0.80), day="1939-03-21", hour=7.7, sky="clear"),
    "an-front": dict(site="villa-03", at=(12.8, -12.5, 1.6), to=(20.5, 0.0, 2.4), lens=28, **AM),
    "an-front-2": dict(site="villa-03", at=(17.5, -7.8, 1.6), to=(18.3, 3.0, 2.0), lens=24, **AM),
    "an-front-3": dict(site="villa-03", at=(34.0, -10.5, 1.6), to=(22.0, 2.0, 2.2), lens=30, **AM),
    "an-porch": dict(site="villa-03", at=(18.6, -3.6, 1.65), to=(15.8, 4.5, 1.9), lens=26, **AM),
    "an-porch-2": dict(site="villa-03", at=(10.25, 3.95, 2.15), to=(18.2, 4.5, 1.85), lens=22, **AM),
    "an-porch-3": dict(site="villa-03", at=(16.0, -2.9, 1.6), to=(19.3, 0.4, 2.2), lens=40, **AM),
    "an-yard": dict(site="villa-03", at=(31.0, 19.0, 0.4), to=(23.0, 9.0, 1.6), lens=30, trim=-0.3, **PM),
    "an-yard-2": dict(site="villa-03", at=(22.62, 10.62, 2.15), to=(25.4, 8.5, 1.75), lens=24, **PM),
    "an-yard-3": dict(site="villa-03", at=(28.6, 9.6, 0.4), to=(27.0, 0.0, 1.0), lens=28, **PM),
    "an-hall": dict(site="villa-03", at=(16.62, 6.70, 2.12), to=(17.75, 3.4, 1.80), lens=18, trim=1.1, **AM),
    "an-hall-2": dict(site="villa-03", at=(18.95, 6.38, 2.1), to=(13.5, 6.18, 1.95), lens=20, trim=0.5, **AM),
    "an-hall-3": dict(site="villa-03", at=(14.33, 6.30, 2.1), to=(19.5, 6.2, 1.9), lens=22, trim=1.8, **AM),
    "an-living": dict(site="villa-03", at=(26.0, 0.80, 2.12), to=(19.6, 3.75, 1.65), lens=20, trim=1.3, **AM),
    "an-living-2": dict(site="villa-03", at=(19.62, 4.93, 2.15), to=(22.75, 0.75, 1.55), lens=20, trim=0.8, **AM),
    "an-living-3": dict(site="villa-03", at=(25.95, 4.1, 2.12), to=(20.4, 0.7, 1.65), lens=22, trim=1.5, **AM),
    "an-kitchen": dict(site="villa-03", at=(24.95, 5.05, 2.15), to=(22.75, 8.10, 1.60), lens=19, trim=1.3, **PM),
    "an-kitchen-2": dict(site="villa-03", at=(22.90, 5.45, 2.12), to=(24.9, 8.2, 1.65), lens=20, trim=1.3, **PM),
    "an-kitchen-3": dict(site="villa-03", at=(24.6, 7.95, 2.12), to=(22.9, 4.9, 1.70), lens=20, trim=1.5, **PM),
    "an-bedroom": dict(site="villa-03", at=(13.22, 6.52, 2.12), to=(9.9, 9.0, 1.35), lens=18, trim=1.3, **PM),
    "an-bedroom-2": dict(site="villa-03", at=(9.75, 10.0, 2.12), to=(13.2, 7.0, 1.60), lens=20, trim=1.3, **PM),
    "an-bedroom-3": dict(site="villa-03", at=(18.35, 7.30, 2.12), to=(15.9, 10.3, 1.50), lens=19, trim=1.1, **PM),
    "an-bath": dict(site="villa-03", at=(14.10, 8.55, 2.12), to=(14.75, 10.4, 1.30), lens=17, trim=0.3, **PM),
    "an-bath-2": dict(site="villa-03", at=(14.22, 10.30, 2.05), to=(14.55, 8.5, 1.25), lens=17, trim=1.5, **PM),
    "an-bath-3": dict(site="villa-03", at=(14.55, 8.53, 1.60), to=(14.18, 10.4, 1.42), lens=17, trim=1.7, **PM),
    # Type A.1, villa-01
    "a1-corner": dict(site="villa-01", at=(-12.5, -10.0, 1.6), to=(7, 6.5, 2.7), lens=30, **PM),
    "a1-front": dict(site="villa-01", at=(-13.0, -13.0, 1.65), to=(4, 4, 2.8), lens=30, **PM),
    "a1-door": dict(site="villa-01", at=(-1.6, -1.4, 1.6), to=(7.0, 6.6, 2.3), lens=45, **PM),
    "a1-threshold": dict(site="villa-01", at=(1.444, 2.399, 1.6), to=(4.539, 7.540, 1.68), lens=32, **PM),       # its pair is workers 2-threshold: six metres back, one eye height, one lens
    "a1-side": dict(site="villa-01", at=(-10.5, 6.0, 1.6), to=(3.5, 19.0, 2.4), lens=32, **PM),
    # Type B, villa-02
    "b-front": dict(site="villa-02", at=(-2.0, -14.5, 1.6), to=(14.0, 2.0, 2.4), lens=32, **PM),
    "b-square": dict(site="villa-02", at=(17.0, -17.5, 1.7), to=(17.0, 0, 2.6), lens=25, **PM),
    "b-door": dict(site="villa-02", at=(10.2, -5.4, 1.6), to=(10.2, 2.0, 2.05), lens=36, **PM),
    "b-curve": dict(site="villa-02", at=(3.2, -7.2, 1.6), to=(1.9, 1.6, 2.2), lens=50, **PM),
    # Type B.1, villa-04
    "b1-front": dict(site="villa-04", at=(-3.0, -14.5, 1.6), to=(13.5, 2.0, 2.4), lens=32, **PM),
    "b1-square": dict(site="villa-04", at=(16.5, -17.5, 1.7), to=(16.5, 0, 2.7), lens=25, **PM),
    "b1-door": dict(site="villa-04", at=(1.0, -6.6, 1.6), to=(5.4, 2.0, 2.3), lens=42, **PM),
    "b1-window": dict(site="villa-04", at=(11.5, -7.0, 1.6), to=(16.0, 0.3, 2.3), lens=50, **PM),
}
# Every path stays on the street, the pavement or a garden path, clear of the beds in GARDENS.
SHOTS = [
    dict(shot="villa-03-street", site="villa-03", light=AM, keys=[(0, (-9.5, -9.6, 1.6), (6.0, 3.0, 2.6), 30), (9, (-2.4, -8.6, 1.6), (7.0, 3.5, 2.6), 30)]),
    dict(shot="villa-03-gate", site="villa-03", light=AM, keys=[(0, (17.4, -11.0, 1.6), (15.4, 4.0, 2.2), 28), (9, (17.3, -4.3, 1.6), (13.6, 4.6, 2.1), 28)]),
    dict(shot="villa-03-oculus", site="villa-03", light=AM, keys=[(0, (12.6, -7.2, 1.6), (6.4, 0.6, 2.8), 50), (8, (8.6, -6.9, 1.6), (4.8, 1.0, 2.6), 50)]),
    dict(shot="villa-03-living", site="villa-03", light=AM, keys=[(0, (26.1, 0.95, 2.08), (20.8, 3.30, 1.55), 22), (8, (22.7, 0.95, 2.08), (18.9, 3.60, 1.55), 22)]),
    dict(shot="villa-01-corner", site="villa-01", light=PM, keys=[(0, (-15.5, -10.5, 1.6), (5.0, 5.0, 2.8), 30), (9, (-9.4, -8.6, 1.6), (5.6, 5.6, 2.8), 30)]),
    dict(shot="villa-01-door", site="villa-01", light=PM, keys=[(0, (-4.0, -3.9, 1.6), (6.4, 6.4, 2.4), 35), (8, (0.6, 0.6, 1.6), (6.6, 6.6, 2.4), 35)]),
    dict(shot="villa-02-street", site="villa-02", light=PM, keys=[(0, (-4.0, -9.8, 1.6), (11.0, 3.0, 2.5), 30), (9, (4.0, -9.4, 1.6), (15.0, 3.0, 2.5), 30)]),
    dict(shot="villa-02-gate", site="villa-02", light=PM, keys=[(0, (8.9, -9.5, 1.6), (7.6, 3.0, 2.3), 32), (8, (8.85, -3.6, 1.6), (7.8, 3.0, 2.2), 32)]),
    dict(shot="villa-04-street", site="villa-04", light=PM, keys=[(0, (-5.0, -10.2, 1.6), (10.0, 3.0, 2.6), 30), (9, (3.0, -9.6, 1.6), (14.0, 2.5, 2.6), 30)]),
    dict(shot="villa-04-gate", site="villa-04", light=PM, keys=[(0, (3.0, -9.5, 1.6), (4.6, 3.0, 2.3), 32), (8, (3.2, -3.6, 1.6), (4.8, 3.0, 2.3), 32)]),
]
LINES = {"villa-02": (13.2, 17.4), "villa-04": (12.6, 17.0)}            # washing lines behind the kitchens (inferred)


def build(key="villa-01"):
    make, title, seed, colours = PLAN[key]
    h = Home(title, palette(**colours), seed)
    make(h)
    garden(h, key)
    if key in LINES:
        x, y = LINES[key]
        marks = [(body, len(body.v)) for body in (h.iron, h.soft, h.fit)]
        h.washing((x, y), (x + 6.4, y + 0.5), [(0.4, 1.5, 1.35, "sheet"), (0.8, 0.6, 0.8, "check"), (2.1, 0.6, 0.75, "sheet"), (1.7, 1.45, 1.3, "sheet"), (2.9, 1.4, 1.3, "sheet"), (3.7, 0.5, 0.7, "check"), (4.7, 0.62, 0.8, "sheet")])
        if key in HIGH:
            for body, first in marks:
                incis.lift(body, first, lower_garden(key, x + 3.2, y))
    return h.finish()


def ground(mats, M, Body, group, key):
    check_ground(mats, M, Body, group, SITES[key])


def check_ground(mats, M, Body, group, site):
    """Check views only: the plot, a macadam street with a cement pavement, and open ground."""
    b = Body("Check ground", group)
    plot, lane = Polygon(site["plot"]), Polygon(site.get("street") or [(-30, -14), (50, -14), (50, -6), (-30, -6)])
    mats["check plot"] = M.surface("Check gravel", "stadium_limestone_gravel_floor", "c4b595", 0.9, 0.9, 0.010)
    mats["check road"] = M.surface("Check macadam", "tarred_gravel", "857c6c", 0.75, 0.8, 0.006, dust="a8997c")
    mats["check land"] = M.surface("Check ground", "sandy_gravel", "a8946c")
    b.slab(plot, -0.6, 0.0, "check plot")
    near = lane.difference(plot)
    x0, y0, x1, y1 = near.bounds
    wide = affinity.scale(near, 6, 1)
    b.slab(wide.intersection(box(-300, y0 - 9, 300, y1 - 1.6)).difference(plot.buffer(1.5)).union(box(-300, y0 - 6, 300, y0 + 0.1)), -0.6, -0.16, "check road")
    walk = plot.buffer(1.5, join_style=1).difference(plot).intersection(box(-300, -300, 300, y1 + 0.5))
    b.slab(walk, -0.6, -0.03, "pave")
    b.slab(box(-400, -400, 400, 400), -0.9, -0.30, "check land")
    b.make(mats)
