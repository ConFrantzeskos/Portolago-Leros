"""How the INCIS houses of Portolago were fitted: doors, shutter gear, lamps, wiring, floors, kitchen and bath, and the north flat of type A.

What each piece follows:
  doors            office of R. Petracco, Rhodes, June 1935, 1:10 and full size: three square panels, 46 mm leaf, barrel hinges, a two-pane light above
  shutter gear     the same sheets: a roller shutter outside the glass, its box projecting into the room; measured on houses of the same contract
  sizes, places    the type A sheet, Rhodes, August 1935, and site sheet 28
  finishes         Martinoli and Perotti, pp. 234-237: limewash, ground terrazzo for sills and steps, no wall tiles, no paper, no stucco
  floors           the key of the flat over the post office, Portolago, about 1935: a border along the walls, white and red squares in the rooms, white and yellow in the kitchen, yellow in the bath
  lamps            schedule for a Rhodes hotel by the same office, February 1937
Loose furniture, handles, taps and wiring are chosen from Italian makes of the same years. None is recorded for this house."""
from math import atan2, cos, hypot, pi, radians, sin
from math import floor as floor_

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import bedding
import kit
import materials as M
import rooms as bright
import tavola
from mathutils import Vector
from kit import Path, disc, rect


def put(*a, **k):
    import villas
    return villas.Put(*a, **k)


# Materials -------------------------------------------------------------------

def cement(name, one, two=None, size=0.20, rough=0.30, joint="8a8172"):
    """Pressed cement tiles: a dense coloured face, faintly mottled, trodden to a dull shine. With two colours they lie as a chequer."""
    t = M.Tree(name)
    at = t.place()
    whole, xy, chance = bright.cell(t, at, size)
    edge = bright.maths(t, "GREATER_THAN", bright.maths(t, "MAXIMUM", xy.outputs[0], xy.outputs[1]), 0.5 - 0.0009 / size)
    fleck, cloud = t.noise(at, 170, 3), t.noise(at, 16, 4, 0.6)

    def face(hexa):
        c = M.srgb(hexa)
        return t.mix(t.mix(M.shade(c, 0.90), M.shade(c, 1.07), fleck.outputs[0]), M.shade(c, 0.86), t.ramp(cloud.outputs[0], 0.50, 1.15))
    colour = face(one)
    if two:
        part = t.add("ShaderNodeSeparateXYZ")
        t.link(whole, part.inputs[0])
        odd = bright.maths(t, "MODULO", bright.maths(t, "ADD", part.outputs[0], part.outputs[1]), 2.0)
        colour = t.mix(colour, face(two), bright.maths(t, "GREATER_THAN", odd, 0.5))
    return bright.finish(t, at, colour, chance, edge, 0.20, rough, joint)


def palette():
    return dict(
        cem_room=cement("Red and white cement tile", "8f4c3a", "d8cbb1"), cem_red=cement("Red cement tile", "85432f"),
        cem_white=cement("White cement tile", "d8cbb1"), cem_kitchen=cement("Yellow and white cement tile", "c29a52", "dccfb4"), cem_yellow=cement("Yellow cement tile", "c39c55"),
        skirting=bright.terrazzo("Skirting terrazzo", ("8b8070", ("b9ad98", "6e6455", "a39782", "d4c9b4", "7d7262")), gap=0, chip=0.007),
        grit=bright.terrazzo("Fine terrazzo", ("dcd5c5", ("beb5a5", "ece6da", "c9bfac", "aaa08f", "e5decf")), gap=0, chip=0.0042, rough=0.18),
        counter=bright.terrazzo("Ground terrazzo", ("cfc6b4", ("8d8474", "efe8da", "a99c86", "6b6459", "ddd4c2")), gap=0, chip=0.008, rough=0.16),
        lining=M.paint("Architrave paint", "d9d2bf", 0.34), shell=M.paint("Bath outside, oil paint", "dcd8cb", 0.30),
        dado=M.paint("Bathroom wall, gloss oil paint", "c3ccb9", 0.24), dado_line=M.paint("Bathroom wall, painted line", "7f8f76", 0.30),
        flex=M.paint("Cloth flex", "4a3a2a", 0.85),
        alu=M.paint("Aluminium", "b9bab8", 0.34, 1.0), copper=M.paint("Copper pan", "a65a37", 0.28, 1.0), castiron=M.paint("Cast iron", "242526", 0.52, 0.65),
        blue_rim=M.paint("Blue enamel rim", "27406d", 0.16), straw=M.paint("Rush seat", "b89a5e", 0.8), soap=M.paint("Soap", "c9b07a", 0.45),
        strap=M.paint("Shutter strap", "a59a80", 0.9), dark=M.paint("Key hole", "0c0b0a", 0.9), bakelite=M.paint("Brown bakelite", "2a1710", 0.20),
        spread_a=bedding.cotton("Bedspread blue", "8d9ca6"), spread_b=bedding.cotton("Bedspread straw", "c9b078"), spread_c=bedding.cotton("Bedspread rose", "b98a78"),
        line=M.paint("Painted line", "8b6f58", 0.8), silver=M.paint("Mirror glass", "eef0ee", 0.0, 1.0), towel_w=M.paint("Towel", "e9e4d6", 0.95),
        brush_a=M.paint("Amber celluloid", "8f4a1c", 0.20), brush_b=M.paint("Ivory celluloid", "e3d6b8", 0.24), bristle=M.paint("Bristle", "e8dcc0", 0.7),
    )


# Small helpers ----------------------------------------------------------------

def other_side(path, t):
    """The same wall of thickness t, seen from its other face: distances run back from the far end."""
    a, b = path.frame(0.0), path.frame(path.length)
    far = lambda f: (f[0][0] - f[1][0] * t, f[0][1] - f[1][1] * t)
    return Path.poly([far(b), far(a)])


def ring(shape, wide):
    return shape.difference(shape.buffer(-wide, join_style=2))


def twist(b, a, c, mat="flex", r=0.0021, pitch=0.042):
    """Two cloth-covered wires twisted round each other, stretched from a to c."""
    d = [q - p for p, q in zip(a, c)]
    n = (d[0] ** 2 + d[1] ** 2 + d[2] ** 2) ** 0.5
    u = (d[0] / n, d[1] / n, d[2] / n)
    v = (0.0, 0.0, 1.0) if abs(u[2]) < 0.9 else (1.0, 0.0, 0.0)
    x = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    k = hypot(*x)
    x = tuple(q / k for q in x)
    y = (u[1] * x[2] - u[2] * x[1], u[2] * x[0] - u[0] * x[2], u[0] * x[1] - u[1] * x[0])
    m = max(6, int(n / pitch * 6))
    for turn in (0.0, pi):
        pts = []
        for i in range(m + 1):
            w = 2 * pi * n / pitch * i / m + turn
            pts.append(tuple(a[j] + d[j] * i / m + r * 1.05 * (cos(w) * x[j] + sin(w) * y[j]) for j in range(3)))
        b.tube(pts, r, mat, 5)


def wire(h, path, d, runs):
    """Flex on small porcelain insulators along a wall. runs is a list of (station, height) corners; d is the wall's face."""
    out = d + (0.016 if d >= 0 else 0.016)
    for (s0, z0), (s1, z1) in zip(runs, runs[1:]):
        twist(h.fine, tuple(path.map(s0, z0, out)), tuple(path.map(s1, z1, out)))
        n = max(1, round(hypot(s1 - s0, z1 - z0) / 0.75))
        for k in range(n + 1):
            s, z = s0 + (s1 - s0) * k / n, z0 + (z1 - z0) * k / n
            for r, e0, e1 in ((0.0085, 0.0, 0.008), (0.0055, 0.008, 0.013), (0.0085, 0.013, 0.021)):
                h.fine.panel(path, disc(s, z, r, 14), d + e1, d + e0, "glaze", "glaze", "glaze", "glaze")
            h.fine.panel(path, disc(s, z, 0.0028, 8), d + 0.0225, d + 0.020, "steel", "steel", "steel", "steel")


def switch(h, path, s, z, d=0.0, top=None, across=0.0):
    """A turn switch of white porcelain on the face of the wall, its flex going up to the ceiling."""
    f = h.fine
    for r, a, b, mat in ((0.036, 0.0, 0.007, "walnut"), (0.029, 0.007, 0.017, "glaze"), (0.0265, 0.017, 0.028, "glaze"), (0.021, 0.028, 0.032, "glaze")):
        f.panel(path, disc(s, z, r, 32), d + b, d + a, mat, mat, mat, mat)
    f.panel(path, rect(s, z - 0.0145, 0.0075, 0.029), d + 0.047, d + 0.031, "bakelite", "bakelite", "bakelite", "bakelite")
    if top:
        runs = [(s, z + 0.036), (s, top - 0.03)]
        wire(h, path, d, runs + ([(s + across, top - 0.03)] if across else []))


def socket(h, path, s, z, d=0.0):
    f = h.fine
    for r, a, b, mat in ((0.034, 0.0, 0.007, "walnut"), (0.027, 0.007, 0.022, "glaze")):
        f.panel(path, disc(s, z, r, 32), d + b, d + a, mat, mat, mat, mat)
    for k in (-1, 1):
        f.panel(path, disc(s + 0.0095 * k, z, 0.0026, 10), d + 0.0224, d + 0.0215, "dark", "dark", "dark", "dark")


# Doors ------------------------------------------------------------------------

def handle(h, path, s, z, d, way, side, key=True):
    """A lever on a tall plate with its keyhole. way is 1 for the face towards +d, -1 for the other; side is where the lever points."""
    f = h.fine
    lo, hi = sorted((d, d + way * 0.0035))
    plate = unary_union([box(s - 0.019, z - 0.150, s + 0.019, z + 0.050), Point(s, z + 0.050).buffer(0.019, 12), Point(s, z - 0.150).buffer(0.019, 12)])
    f.panel(path, plate, hi, lo, "steel", "steel", "steel", "steel")
    at = lambda e, up, out: tuple(path.map(s + side * e, z + up, d + way * out))
    f.tube([at(0, 0, 0.003), at(0, 0, 0.012)], 0.0125, "steel", 20)
    f.tube(bent([at(0, 0, 0.010), at(0, 0, 0.040), at(0.004, 0, 0.049), at(0.014, 0, 0.053), at(0.060, -0.001, 0.054), at(0.098, -0.003, 0.053), at(0.112, -0.004, 0.047)]), 0.0080, "steel", 16)
    for q in (0.054, -0.154):
        f.tube([at(0, q, 0.003), at(0, q, 0.0052)], 0.0042, "steel", 10)
    if key:
        lo, hi = sorted((d + way * 0.0034, d + way * 0.0042))
        hole = unary_union([Point(s, z - 0.082).buffer(0.0048, 10), Polygon([(s - 0.0022, z - 0.084), (s + 0.0022, z - 0.084), (s + 0.0034, z - 0.102), (s - 0.0034, z - 0.102)])])
        f.panel(path, hole, hi, lo, "dark", "dark", "dark", "dark")


def leaf(h, path, w, z0, high, d, side, mat="door", key=True, panels=3):
    """One leaf as the 1935 sheet draws it, along a path of its own from 0 to w. side is where its lock is: 1 at w, -1 at 0."""
    b, thick, stile, foot = h.fine, 0.046, 0.115, 0.20
    each = (high - foot - stile * panels) / panels
    cuts = [box(stile, z0 + foot + (each + stile) * k, w - stile, z0 + foot + (each + stile) * k + each) for k in range(panels)]
    b.panel(path, box(0, z0, w, z0 + high).difference(unary_union(cuts)), d + thick / 2, d - thick / 2, mat, mat, mat, mat)
    for q in cuts:
        for e, deep in ((0.0, 0.0170), (0.010, 0.0135), (0.019, 0.0105)):                    # the moulding steps down to the panel
            b.panel(path, ring(q.buffer(-e, join_style=2), 0.0105), d + deep, d - deep, mat, mat, mat, mat)
        b.panel(path, q.buffer(0.003, join_style=2), d + 0.0090, d - 0.0090, mat, mat, mat, mat)
    s = w - stile / 2 if side > 0 else stile / 2
    for way in (1, -1):
        handle(h, path, s, z0 + 1.04, d + way * thick / 2, way, -side, key)


def doorset(h, path, t, s, w, z0, high, angle=0.0, mat="door", out=False, key=True, hinge=-1, gap=0.0):
    """A room door with its lining, architraves, hinges and, where the opening is tall enough, the light over it.

    s and w are the middle and the clear width of the opening in a wall of thickness t. The leaf turns towards the wall's back, or its front if out.
    hinge is -1 for hinges at the near end, 1 for the far end. In a thick wall the frame stands at the face the door opens to, as drawn."""
    if out:
        s, hinge, path = path.length - s, -hinge, other_side(path, t)
    b, j = h.fine, 0.034
    a, c, deep = s - w / 2, s + w / 2, t if t < 0.2 else 0.155
    d0, d1 = -t, -t + deep
    b.panel(path, box(a - 0.002, z0, c + 0.002, z0 + high + 0.002).difference(box(a + j, z0 - 1, c - j, z0 + high - j)), d1 + 0.001, d0 - 0.001, mat, mat, mat, mat)
    faces = [(d0, -1)] + ([(d1, 1)] if t < 0.2 else [])
    for d, way in faces:                                                                     # a flat architrave with a half-round along its outer edge
        inner = box(a + 0.012, z0 - 1, c - 0.012, z0 + high - 0.012)
        whole, low, mid = (box(a - e, z0, c + e, z0 + high + e) for e in (0.0740, 0.0730, 0.0735))      # no two edges in one plane, or shadows break up along them
        for shape, up in ((low.difference(inner), 0.015), (mid.difference(box(a - 0.052, z0 - 1, c + 0.052, z0 + high + 0.052)), 0.026), (whole.difference(box(a - 0.067, z0 - 1, c + 0.067, z0 + high + 0.067)), 0.020)):
            lo, hi = sorted((d, d + way * up))
            b.panel(path, shape, hi, lo, "lining", "lining", "lining", "lining")
    tall = min(high - j, 2.10)
    if high > 2.3:
        top = z0 + tall
        b.panel(path, box(a + j - 0.002, top, c - j + 0.002, z0 + high - j - 0.30), d1 + 0.001, d0 - 0.001, mat, mat, mat, mat)
        h.leaf(path, a + j, c - j, z0 + high - j - 0.30, z0 + high - j, d0 + 0.03, 1, 2, mat, latch=0, stile=0.034)
    # The leaf hangs flush with the face it opens to
    wide, d = w - 2 * j - 0.005, d0 + 0.0235
    near = a + j + 0.0025 if hinge < 0 else c - j - 0.0025
    p, m = path.frame(near)
    r = radians(angle)
    x, y = p[0] + m[0] * (d0 - 0.009), p[1] + m[1] * (d0 - 0.009)                             # the pin of the hinge
    tx, ty = -m[1] * -hinge, m[0] * -hinge                                                   # from the hinge along the shut door
    ux, uy = tx * cos(r) - m[0] * sin(r), ty * cos(r) - m[1] * sin(r)
    nx, ny = m[0] * cos(r) + tx * sin(r), m[1] * cos(r) + ty * sin(r)                         # the shut door's front normal, turned with it
    q0 = (x + nx * 0.0325, y + ny * 0.0325)
    q1 = (q0[0] + ux * wide, q0[1] + uy * wide)
    if hinge < 0:
        leaf(h, Path.poly([q0, q1]), wide, z0 + 0.007 + gap, tall - 0.011, 0.0, 1, mat, key)
    else:
        leaf(h, Path.poly([q1, q0]), wide, z0 + 0.007 + gap, tall - 0.011, 0.0, -1, mat, key)
    for z in (z0 + 0.24, z0 + tall - 0.27) + ((z0 + 1.08,) if tall > 2.05 else ()):
        b.turned(x, y, [(0, z - 0.052), (0.005, z - 0.050), (0.0105, z - 0.044), (0.0105, z - 0.001), (0.0092, z), (0.0105, z + 0.001), (0.0105, z + 0.044), (0.005, z + 0.050), (0, z + 0.052)], "steel", 16)
    h.floors.block(path, a, c, z0 - 0.045, z0 + 0.0065, 0.0, -t, "counter")


# Windows ----------------------------------------------------------------------

def bolt(h, path, s, z, high, d):
    """A cremone bolt: two rods up and down the meeting stiles, worked by a small lever."""
    f = h.fine
    at = lambda e, up, out: tuple(path.map(s + e, z + up, d - out))
    f.tube([at(0, 0.035, 0.007), at(0, high - 0.035, 0.007)], 0.0046, "steel", 10)
    for up in (0.07, high * 0.27, high * 0.75, high - 0.07):
        f.panel(path, rect(s, z + up - 0.007, 0.030, 0.014), d, d - 0.0135, "steel", "steel", "steel", "steel")
    mid = high * 0.5
    f.panel(path, unary_union([rect(s, z + mid - 0.032, 0.030, 0.064), Point(s, z + mid + 0.032).buffer(0.015, 10), Point(s, z + mid - 0.032).buffer(0.015, 10)]), d, d - 0.019, "steel", "steel", "steel", "steel")
    f.tube(bent([at(0, mid, 0.018), at(0, mid, 0.036), at(0.006, mid - 0.010, 0.043), at(0.008, mid - 0.085, 0.046)]), 0.0062, "steel", 12)


def gear(h, run, s, z, w, high, bolts=(), curtain="pair", strap=1, box_=True, hang=0.17, mat="linen", folds=7, share=0.21, glass=-0.17, drop=0.10, over=0.20, ends=(0.13, 0.13)):
    """What a window has on the room's side: a ground terrazzo board, the box of the roller shutter with its strap, the bolts, and curtains on a brass rod."""
    path, f, face = run.path, h.fine, -run.t
    # Shorten the board and shutter box on the side facing a door.
    f.block(path, s - w / 2 - min(0.055, ends[0]), s + w / 2 + min(0.055, ends[1]), z - 0.036, z + 0.003, glass - 0.024, face - 0.042, "counter")
    top = z + high
    if box_:
        a, c = s - w / 2 - ends[0], s + w / 2 + ends[1]
        f.block(path, a, c, top - 0.012, top + 0.262, face, face - 0.155, "door")
        f.block(path, a - 0.014, c + 0.014, top + 0.2619, top + 0.284, face, face - 0.172, "door")
        f.panel(path, ring(box(a + 0.03, top + 0.018, c - 0.03, top + 0.232), 0.024), face - 0.1545, face - 0.166, "door", "door", "door", "door")
        e = s + strap * (w / 2 + 0.085)                                                        # the strap leaves the box and winds into a plate at the height of the hand
        low = z + 0.05 if z < 1.80 else 1.62                                                    # a metre above the floor: behind the curtain, at an ordinary window
        f.block(path, e - 0.0105, e + 0.0105, low + 0.10, top - 0.011, face - 0.0145, face - 0.0165, "strap")
        plate = unary_union([rect(e, low - 0.055, 0.046, 0.17), Point(e, low + 0.115).buffer(0.023, 10), Point(e, low - 0.055).buffer(0.023, 10)])
        f.panel(path, plate, face, face - 0.0035, "brass", "brass", "brass", "brass")          # brass, like the rod and the bolts: it catches the light and explains itself
        f.panel(path, rect(e, low + 0.055, 0.028, 0.050), face - 0.0034, face - 0.0150, "brass", "brass", "brass", "brass")
        for q in (-0.062, 0.122):
            f.panel(path, disc(e, low + q, 0.0042, 10), face - 0.0034, face - 0.0050, "steel", "steel", "steel", "steel")
    for q in bolts:
        bolt(h, path, q, z + 0.05, high - 0.10, glass - 0.0215)
    if curtain == "none":
        return
    rod, d = top + (0.225 if box_ else 0.11), face - (hang + (0.05 if box_ else -0.07))
    a, c = s - w / 2 - over, s + w / 2 + over
    h.fine.tube([tuple(path.map(q, rod, d)) for q in path.cuts(a, c, 12)], 0.0095, "brass", 14)
    for q, k in ((a, -1), (c, 1)):
        p = path.map(q, rod, d)
        e = path.map(q + 0.02 * k, rod, d) - p
        h.fine.tube([tuple(p), tuple(p + e)], 0.0165, "brass", 14)
        h.fine.tube([tuple(path.map(q - 0.05 * k, rod, d)), tuple(path.map(q - 0.05 * k, rod, face - (0.15 if box_ else 0.0)))], 0.006, "brass", 10)
    each = (c - a) * share
    if curtain in ("pair", "left"):
        h.portiere(path, a + 0.03, a + 0.03 + each, z - drop, rod, d, folds, 0.034, mat, rod_radius=0.0095)
    if curtain in ("pair", "right"):
        h.portiere(path, c - 0.03 - each * 0.93, c - 0.03, z - drop - 0.004, rod, d, folds, 0.034, mat, rod_radius=0.0095)


# Rooms ------------------------------------------------------------------------

def cove(h, shape, top, r=0.25, mat="inside", line=True):
    """The hollow curve from wall to ceiling that the 1935 sections of the officers' houses draw, with a thin painted line under it."""
    pts = kit.ring(shape.exterior)
    path = Path.poly(pts, closed=True)
    prof = [(0.002, top - r)] + [(0.002, top + 0.002), (-r, top + 0.002)] + [(-r + r * sin(radians(w)), top - r + r * cos(radians(w))) for w in range(6, 90, 6)]
    h.inner.profile(path, prof, mat)
    if line:
        h.inner.block(path, 0.0, path.length, top - r - 0.045, top - r - 0.033, 0.0004, -0.0012, "line")


def whole_tiles(shape, least, size=0.20):
    """The part of a room that can be laid in whole tiles, at least so far from every wall. What is left over is cut to fit, as a tiler does."""
    core = shape.buffer(-least, join_style=2)
    x0, y0, x1, y1 = core.bounds
    n = lambda v: int(floor_(v / size))
    return unary_union([q for q in (box(i * size, j * size, (i + 1) * size, (j + 1) * size) for i in range(n(x0) - 1, n(x1) + 2) for j in range(n(y0) - 1, n(y1) + 2)) if core.buffer(1e-6).contains(q)])


def floor(h, shape, z, field, one="cem_red", two=None, skirt="skirting", high=0.13, top=None):
    """Cement tiles inside a plain border (two, in bedrooms and the kitchen), and a skirting that stops at the doorways."""
    # One bed with a patterned top. Extruding each colour independently
    # leaves two internal walls along every change of tile.
    core = whole_tiles(shape, 0.12).simplify(0)
    inner = whole_tiles(core, 0.19).simplify(0) if two else core
    bottom, surface = z - 0.03, z + 0.004
    for q, mat in ((shape.difference(core), one), (core.difference(inner), two), (inner, field)):
        for p in kit.pieces(q) if not q.is_empty else ():
            for tri in kit.triangles(p):
                h.floors.face([(x, y, surface) for x, y in tri], mat)
    for p in kit.pieces(shape):
        for tri in kit.triangles(p):
            h.floors.face([(x, y, bottom) for x, y in reversed(tri)], one)
        for i, ring in enumerate([p.exterior, *p.interiors]):
            pts = kit.ring(ring)
            if ring.is_ccw != (i == 0):
                pts.reverse()
            for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
                h.floors.face([(a, b, bottom), (c, d, bottom), (c, d, surface), (a, b, surface)], one)
    edge = shape.buffer(-0.0005, join_style=2)
    h.inner.slab(edge.difference(unary_union([edge.buffer(-0.014, join_style=2)] + h.gaps)), z, z + high, skirt)


def globe(h, x, y, top, drop=0.72, r=0.115, plate=0.055):
    """Opal globe on a plain rod, type 1 of the schedule; with a short stem type 5; with none, type 4, close under its plate."""
    f = h.fine
    f.turned(x, y, [(0, top), (plate, top), (plate, top - 0.010), (plate * 0.82, top - 0.020), (0.012, top - 0.026), (0, top - 0.026)], "steel", 36)
    low = top - max(drop, 0.030)
    if drop > 0.03:
        f.tube([(x, y, top - 0.020), (x, y, low)], 0.0058, "steel", 14)
    neck = min(0.040, r * 0.36)
    f.turned(x, y, [(0, low + 0.022), (neck * 0.6, low + 0.020), (neck + 0.004, low + 0.006), (neck + 0.004, low - 0.020), (0, low - 0.020)], "steel", 32)
    c, a0 = low - 0.012 - (r * r - neck * neck) ** 0.5, atan2(neck, (r * r - neck * neck) ** 0.5)
    h.pads.turned(x, y, [(r * sin(a), c + r * cos(a)) for a in (a0 + (pi - a0) * k / 20 for k in range(20))] + [(0, c - r)], "milk", 48)


def reflector(h, x, y, top, drop=1.15, r=0.145):
    """An enamelled iron shade on a rod with a bare lamp in it, type 6A of the schedule for service rooms."""
    f, z = h.fine, top - drop
    f.turned(x, y, [(0, top), (0.045, top), (0.040, top - 0.018), (0.010, top - 0.026), (0, top - 0.026)], "glaze", 32)
    twist(f, (x, y, top - 0.02), (x, y, z + 0.075))
    f.turned(x, y, [(0, z + 0.080), (0.019, z + 0.078), (0.023, z + 0.030), (0.030, z + 0.022)], "glaze", 28)
    f.turned(x, y, [(0.028, z + 0.024), (0.060, z + 0.010), (r * 0.80, z - 0.030), (r, z - 0.052), (r + 0.004, z - 0.056), (r + 0.002, z - 0.060)], "enamel", 56)
    f.turned(x, y, [(r + 0.002, z - 0.060), (r - 0.002, z - 0.056), (r * 0.78, z - 0.034), (0.058, z + 0.006), (0, z + 0.016)], "glaze", 56)
    h.pads.turned(x, y, [(0.012, z + 0.010), (0.014, z - 0.008), (0.028, z - 0.036), (0.030, z - 0.052), (0.022, z - 0.071), (0, z - 0.080)], "milk", 28)


# Kitchen -----------------------------------------------------------------------

def soft(*a, **k):
    import villas
    return villas.soft(*a, **k)


def bent(points, n=6):
    """A pipe as a bender leaves it: a smooth line through the points, straight where they are."""
    from mathutils import Vector
    p = [Vector(q) for q in points]
    p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    out = []
    for o, q, r, s in zip(p, p[1:], p[2:], p[3:]):
        u, v, w = ((b - a).length ** 0.5 for a, b in ((o, q), (q, r), (r, s)))                   # by the root of the distance, so that it never loops or overshoots
        go, stop = (q - o) / u - (r - o) / (u + v) + (r - q) / v, (r - q) / v - (s - q) / (v + w) + (s - r) / w
        go, stop = go * v, stop * v
        for k in range(n):
            t = k / n
            out.append(tuple(q * (2 * t ** 3 - 3 * t * t + 1) + go * (t ** 3 - 2 * t * t + t) + r * (3 * t * t - 2 * t ** 3) + stop * (t ** 3 - t * t)))
    return out + [tuple(p[-2])]


def range_(h, x, y, z, turn=0.0, w=1.15, deep=0.80, ceiling=3.40, mirror=False):
    """The cooking bench the plan draws in the corner: brick and render, a terrazzo edge, an iron plate with one large ring and two small ones, and a hood.

    Its back is at y = 0 and it faces +y; the wall beside it is at -x."""
    with put(h.trim, x, y, z, turn, mirror) as b:
        front, high = Path.poly([(w / 2, deep), (-w / 2, deep)]), 0.80
        body = box(0, 0.0, w, high)
        fire, ash, oven = box(0.12, 0.44, 0.40, 0.66), box(0.12, 0.20, 0.40, 0.36), box(0.52, 0.26, 0.96, 0.62)
        store = box(9, 9, 9.1, 9.1)
        b.panel(front, body.difference(unary_union([fire, ash, oven, store])), 0.0, -0.14, "inside", "inside", "stove", "inside")
        b.slab(box(-w / 2 + 0.001, 0.0, w / 2 - 0.001, deep - 0.14), 0.0, high, "inside")
        b.slab(unary_union([box(-w / 2, 0.0, w / 2, deep)]).difference(unary_union([box(-0.44, 0.17, 0.42, 0.67)])).union(box(-w / 2, deep - 0.05, w / 2 + 0.03, deep + 0.03)).union(box(w / 2 - 0.05, 0, w / 2 + 0.03, deep + 0.03)), high, high + 0.045, "counter")
    with put(h.fine, x, y, z, turn, mirror) as b:
        front = Path.poly([(w / 2, deep), (-w / 2, deep)])
        plate, t = box(-0.445, 0.165, 0.425, 0.675), high + 0.0455
        rings = [(-0.20, 0.42, 0.150), (0.20, 0.54, 0.088), (0.20, 0.29, 0.088)]
        b.slab(plate.difference(unary_union([Point(u, v).buffer(r, 40) for u, v, r in rings])), high + 0.02, t, "castiron")
        for u, v, r in rings:
            last = r - 0.0016
            for k in range(3 if r > 0.1 else 2):
                inner = last - 0.036
                b.turned(u, v, [(last, t - 0.010), (last, t - 0.001), (last - 0.003, t + 0.0005), (inner + 0.002, t + 0.0005), (inner, t - 0.0012), (inner, t - 0.010)], "castiron", 48)
                last = inner - 0.0016
            b.turned(u, v, [(last, t - 0.010), (last, t - 0.0005), (0.008, t - 0.0005), (0, t - 0.004)], "castiron", 40)
            b.slab(Point(u, v).buffer(r + 0.004, 40), high + 0.006, t - 0.012, "stove")
        b.tube([(-0.50, deep + 0.060, high - 0.035), (0.52, deep + 0.060, high - 0.035)], 0.0085, "brass", 16)
        for u in (-0.50, 0.01, 0.52):
            b.tube([(u, deep, high - 0.035), (u, deep + 0.060, high - 0.035)], 0.0060, "brass", 12)
        for s0, z0, s1, z1, grip in ((0.105, 0.425, 0.415, 0.675, 1), (0.105, 0.185, 0.415, 0.375, 1), (0.505, 0.245, 0.975, 0.635, 1)):
            b.panel(front, box(s0, z0, s1, z1).difference(box(s0 + 0.022, z0 + 0.022, s1 - 0.022, z1 - 0.022)), 0.010, -0.02, "castiron", "castiron", "castiron", "castiron")
            b.panel(front, box(s0 + 0.024, z0 + 0.024, s1 - 0.024, z1 - 0.024), 0.016, 0.0, "castiron", "castiron", "castiron", "castiron")
            b.panel(front, ring(box(s0 + 0.045, z0 + 0.045, s1 - 0.045, z1 - 0.045), 0.012), 0.0195, 0.015, "castiron", "castiron", "castiron", "castiron")
            m, e = (z0 + z1) / 2, s1 - 0.045
            b.tube(bent([tuple(front.map(e, m, 0.016)), tuple(front.map(e, m, 0.036)), tuple(front.map(e, m - 0.012, 0.044)), tuple(front.map(e, m - 0.062, 0.046))]), 0.0060, "brass", 12)
            for q in (z0 + 0.05, z1 - 0.05):
                b.tube([tuple(front.map(s0 + 0.012, q - 0.018, 0.018)), tuple(front.map(s0 + 0.012, q + 0.018, 0.018))], 0.0060, "castiron", 10)
        for k in range(5):
            b.panel(front, disc(0.18 + 0.04 * k, 0.225, 0.0065, 12), 0.0205, 0.014, "dark", "dark", "dark", "dark")
    # The hood: a rendered funnel on a terrazzo shelf, drawn in to a flue that goes up through the roof
    with put(h.inner, x, y, z, turn, mirror) as b:
        low, neck, u0, u1, v1 = 1.62, 2.55, -w / 2, w / 2 + 0.06, deep - 0.07
        # Keep the slab at its old edge. Leave 120 mm of shelf in front of the plaster.
        b.slab(box(u0, 0.0, u1 + 0.02, v1 + 0.12).difference(box(u0 + 0.10, 0.10, u1 - 0.10, v1 - 0.10)), low, low + 0.055, "counter")
        a = [(u0, 0.0), (u1, 0.0), (u1, v1), (u0, v1)]
        c = [(u0, 0.0), (u0 + 0.52, 0.0), (u0 + 0.52, 0.36), (u0, 0.36)]
        for i in range(4):
            j = (i + 1) % 4
            # Bed the render in the shelf, and the liner just inside its lip.
            # Neither should weld to the bevel on the edge of the terrazzo.
            b.face([(*a[i], low + 0.053), (*a[j], low + 0.053), (*c[j], neck), (*c[i], neck)], "inside")
            shrink = lambda q, e: (max(u0 + e, min(q[0], u1 - e)), max(e, min(q[1], v1 - e)))
            b.face([(*shrink(a[j], 0.095), low + 0.003), (*shrink(a[i], 0.095), low + 0.003), (*c[i], neck - 0.12), (*c[j], neck - 0.12)], "stove")
        b.slab(box(u0, 0.0, u0 + 0.52, 0.36), neck - 0.001, ceiling + 0.01, "inside")
    # On the shelf of the hood, and on the range
    with put(h.fine, x, y, z, turn, mirror) as b:
        s = low + 0.055
        for u, (r, tall), look in ((-0.40, (0.048, 0.165), "enamel"), (-0.27, (0.043, 0.140), "enamel"), (-0.15, (0.038, 0.115), "enamel")):
            jar(b, u, v1 + 0.060, s, r, tall, look)
        coffee(b, 0.20, 0.54, t)
        saucepan(b, -0.20, 0.42, t, 0.125, 0.135, "enamel", lid=True, ears=True)


def jar(b, x, y, z, r, tall, look="enamel"):
    b.turned(x, y, [(0, z), (r, z), (r, z + tall), (r + 0.003, z + tall), (r + 0.003, z + tall + 0.018), (0.010, z + tall + 0.024), (0.012, z + tall + 0.036), (0, z + tall + 0.040)], look, 44)
    b.turned(x, y, [(r + 0.0006, z + tall * 0.42), (r + 0.0012, z + tall * 0.42), (r + 0.0012, z + tall * 0.58), (r + 0.0006, z + tall * 0.58)], "blue_rim", 44)


def saucepan(b, x, y, z, r, tall, look="alu", lid=False, ears=False, handle_=0.0):
    b.turned(x, y, [(0, z), (r * 0.94, z), (r, z + 0.012), (r, z + tall), (r + 0.004, z + tall + 0.003), (r - 0.002, z + tall + 0.004), (r - 0.004, z + 0.012), (0, z + 0.006)], look, 56)
    b.turned(x, y, [(r + 0.0005, z + tall - 0.006), (r + 0.005, z + tall + 0.001), (r - 0.002, z + tall + 0.0055)], "blue_rim" if look == "enamel" else look, 56)
    if lid:
        q = z + tall + 0.005
        b.turned(x, y, [(r + 0.006, q), (r + 0.005, q + 0.005), (r * 0.72, q + 0.018), (0.018, q + 0.025), (0.008, q + 0.028), (0.008, q + 0.034), (0.017, q + 0.040), (0.015, q + 0.050), (0, q + 0.053)], look, 56)
    if ears:
        for k in (-1, 1):
            b.tube([(x + k * r, y - 0.035, z + tall * 0.72), (x + k * (r + 0.026), y - 0.024, z + tall * 0.76), (x + k * (r + 0.026), y + 0.024, z + tall * 0.76), (x + k * r, y + 0.035, z + tall * 0.72)], 0.0052, look, 12)
    if handle_:
        b.tube([(x + r, y, z + tall * 0.8), (x + r + 0.05, y, z + tall * 0.92), (x + r + handle_, y, z + tall * 1.02)], 0.0062, look, 12)


def coffee(b, x, y, z):
    """The Neapolitan flip pot: two aluminium drums, one upside down on the other, with a spout and two handles."""
    b.turned(x, y, [(0, z), (0.043, z), (0.045, z + 0.004), (0.045, z + 0.082), (0.0475, z + 0.084), (0.0475, z + 0.092), (0.045, z + 0.094), (0.045, z + 0.166), (0.040, z + 0.172), (0.012, z + 0.176), (0.007, z + 0.186), (0, z + 0.190)], "alu", 48)
    b.tube([(x - 0.044, y, z + 0.135), (x - 0.066, y, z + 0.150), (x - 0.080, y, z + 0.162)], 0.0068, "alu", 12)
    for q in (0.020, 0.108):
        b.tube([(x + 0.044, y, z + q + 0.050), (x + 0.074, y, z + q + 0.050), (x + 0.080, y, z + q + 0.040), (x + 0.080, y, z + q + 0.012), (x + 0.074, y, z + q + 0.002), (x + 0.044, y, z + q + 0.002)], 0.0055, "bakelite", 12)


def sink(h, x, y, z, turn=0.0, w=0.74, deep=0.50, splash=0.30, mirror=False, down=0.0):
    """A cast terrazzo sink on two rendered legs, with a draining edge and a brass tap. Back at y = 0, facing +y."""
    with put(h.trim, x, y, z - down, turn, mirror) as b:
        whole, bowl = box(-w / 2, 0.0, w / 2, deep), box(-w / 2 + 0.06, 0.085, w / 2 - 0.06, deep - 0.065)
        b.slab(whole.difference(bowl.buffer(0.018).buffer(-0.018)), 0.70, 0.86, "counter")
        b.slab(whole.buffer(-0.004, join_style=2), 0.655, 0.70, "counter")
        b.slab(box(-w / 2, 0.0, w / 2, 0.020), 0.86, 0.86 + splash, "counter")
        for u in (-w / 2 + 0.06, w / 2 - 0.06):
            b.slab(box(u - 0.05, 0.02, u + 0.05, deep - 0.05), down, 0.656, "inside")
    with put(h.fine, x, y, z - down, turn, mirror) as b:
        c, up = 0.0, 0.86 + max(0.10, min(splash - 0.06, 0.22))
        b.tube([(c, 0.018, up), (c, 0.026, up)], 0.024, "brass", 28)
        b.tube([(c, 0.024, up), (c, 0.115, up)], 0.0105, "brass", 16)
        b.tube(bent([(c, 0.108, up + 0.002), (c, 0.132, up - 0.004), (c, 0.142, up - 0.022), (c, 0.142, up - 0.050)]), 0.0088, "brass", 16)
        b.turned(c, 0.080, [(0.013, up + 0.006), (0.013, up + 0.022), (0.007, up + 0.028), (0.007, up + 0.044), (0, up + 0.046)], "brass", 20)
        for a in (0.5, 0.5 + pi / 2):
            b.tube(bent([(c - 0.029 * cos(a), 0.080 - 0.029 * sin(a), up + 0.040), (c + 0.029 * cos(a), 0.080 + 0.029 * sin(a), up + 0.040)]), 0.0058, "brass", 12)
        b.turned(c, deep * 0.52, [(0.030, 0.7006), (0.028, 0.7030), (0.009, 0.7030), (0.008, 0.7006), (0, 0.7006)], "brass", 28)
        b.tube(bent([(c, deep * 0.52, 0.655), (c, deep * 0.52, 0.45), (c + 0.01, deep * 0.52 - 0.02, 0.40), (c + 0.04, 0.10, 0.36), (c + 0.04, 0.0, 0.36)]), 0.020, "zinc", 16)
        b.cube(-w / 2 + 0.012, 0.024, 0.8605, -w / 2 + 0.085, 0.074, 0.8825, "soap")
    with put(h.soft, x, y, z - down, turn, mirror) as b:                                             # a checked cloth on a wire hides the bucket under it
        line = Path.poly([(w / 2 - 0.11, deep - 0.055), (-w / 2 + 0.11, deep - 0.055)])
        n, rows, grid = 90, 8, []
        for j in range(rows + 1):
            v = j / rows
            grid.append([line.map(line.length * i / n, 0.640 - (0.60 - down) * v, (0.010 + 0.008 * v) * sin(i / n * 2 * pi * 11 + 0.7 * sin(9 * i / n)) + 0.004) for i in range(n + 1)])
        for a, c in zip(grid, grid[1:]):
            for i in range(n):
                b.face([a[i], c[i], c[i + 1], a[i + 1]], "check")


def dresser(h, x, y, z, turn=0.0, w=1.05, mat="kitchen"):
    """A painted kitchen dresser: cupboards below, drawers, and glazed doors above with the cups and plates behind them. It faces +y."""
    f = h.fine
    with put(f, x, y, z, turn) as b:
        d, front = 0.44, Path.poly([(w / 2, 0.44), (-w / 2, 0.44)])
        b.cube(-w / 2 + 0.03, 0.02, 0, w / 2 - 0.03, d - 0.04, 0.08, "stove")
        b.cube(-w / 2, 0.0, 0.08, w / 2, d, 0.84, "enamel")
        b.cube(-w / 2 - 0.015, 0.0, 0.8401, w / 2 + 0.015, d + 0.02, 0.870, "counter")
        for k in range(2):
            a, c = 0.012 + k * w / 2, (k + 1) * w / 2 - 0.012
            b.panel(front, box(a, 0.66, c, 0.82), 0.016, 0.0, "enamel", "enamel", "enamel", "enamel")
            b.panel(front, box(a, 0.10, c, 0.645).difference(box(a + 0.06, 0.16, c - 0.06, 0.585)), 0.016, 0.0, "enamel", "enamel", "enamel", "enamel")
            b.panel(front, box(a + 0.055, 0.155, c - 0.055, 0.59), 0.007, 0.0, "enamel", "enamel", "enamel", "enamel")
            m = (a + c) / 2
            b.tube([tuple(front.map(m, 0.74, 0.015)), tuple(front.map(m, 0.74, 0.034))], 0.012, "bakelite", 18)
            e = c - 0.03 if k == 0 else a + 0.03
            b.tube([tuple(front.map(e, 0.42, 0.015)), tuple(front.map(e, 0.42, 0.034))], 0.011, "bakelite", 18)
        # Upper part, set back, standing on two sides with an open space between
        q, top = 0.29, 1.98
        for u in (-w / 2, w / 2 - 0.022):
            b.cube(u, 0.0, 0.870, u + 0.022, q, top, "enamel")
        b.cube(-w / 2 + 0.022, 0.0, 0.870, w / 2 - 0.022, 0.012, top, "enamel")
        for up in (1.20, 1.475, 1.73):
            b.cube(-w / 2 + 0.022, 0.012, up, w / 2 - 0.022, q - (0.0 if up == 1.20 else 0.03), up + 0.018, "enamel")
        b.cube(-w / 2 - 0.02, 0.0, top, w / 2 + 0.02, q + 0.03, top + 0.030, "enamel")
        glazed = Path.poly([(w / 2, q), (-w / 2, q)])
        for k in range(2):
            a, c = 0.004 + k * w / 2, (k + 1) * w / 2 - 0.004
            hole = box(a + 0.045, 1.205 + 0.055, c - 0.045, top - 0.055)
            b.panel(glazed, box(a, 1.205, c, top - 0.004).difference(hole).union(box((a + c) / 2 - 0.008, 1.24, (a + c) / 2 + 0.008, top - 0.04)), 0.019, 0.001, "enamel", "enamel", "enamel", "enamel")
            b.panel(glazed, hole, 0.011, 0.009, "glass", "glass", "glass", "glass")
            e = c - 0.022 if k == 0 else a + 0.022
            b.tube([tuple(glazed.map(e, 1.50, 0.018)), tuple(glazed.map(e, 1.50, 0.036))], 0.010, "bakelite", 18)
        for k in range(6):                                                                    # cups on the first shelf
            u = -w / 2 + 0.11 + k * (w - 0.22) / 5
            b.turned(u, 0.13, soft([(0, 1.2185), (0.022, 1.2185), (0.024, 1.224), (0.036, 1.246), (0.040, 1.278), (0.0375, 1.278), (0.033, 1.247), (0.020, 1.226), (0, 1.225)]), "glaze", 36)
        for k in range(8):                                                                    # plates on edge behind them on the second
            u = -w / 2 + 0.13 + k * 0.055
            for r0, r1, e0, e1 in ((0.0, 0.075, 0.0, 0.003), (0.075, 0.112, 0.003, 0.014)):
                n = 36
                for i in range(n):
                    a, c = 2 * pi * i / n, 2 * pi * (i + 1) / n
                    pt = lambda r, w_, e: (u + e + 0.0, 0.055 + 0.112 + r * cos(w_), 1.4935 + 0.112 + r * sin(w_))
                    b.face([pt(r0, a, e0), pt(r1, a, e1), pt(r1, c, e1), pt(r0, c, e0)] if r0 else [pt(0, a, e0), pt(r1, a, e1), pt(r1, c, e1)], "glaze")
        for u, r, tall, look in ((0.12, 0.052, 0.10, "glazed_blue"), (0.27, 0.060, 0.07, "glaze"), (0.41, 0.045, 0.12, "pot")):
            b.turned(u, 0.13, soft([(0, 1.4935), (r * 0.7, 1.4935), (r, 1.4935 + tall * 0.45), (r * 0.82, 1.4935 + tall), (r * 0.76, 1.4935 + tall), (r * 0.9, 1.4935 + tall * 0.45), (0, 1.503)]), look, 40)
        for u, r, tall in ((-0.36, 0.055, 0.15), (-0.20, 0.050, 0.13), (-0.05, 0.045, 0.115), (0.09, 0.040, 0.10)):
            jar(b, u, 0.14, 1.7485, r, tall, "enamel")
        # On its board: a coffee mill, a bottle of oil and a tray
        b.cube(-0.40, 0.12, 0.8705, -0.27, 0.25, 0.985, "oak")
        b.cube(-0.41, 0.11, 0.985, -0.26, 0.26, 0.995, "oak")
        b.turned(-0.335, 0.185, soft([(0.050, 0.995), (0.052, 1.010), (0.036, 1.035), (0.014, 1.045), (0.012, 1.060), (0, 1.062)]), "brass", 36)
        b.tube(bent([(-0.335, 0.185, 1.055), (-0.335, 0.185, 1.072), (-0.320, 0.190, 1.077), (-0.215, 0.225, 1.077)]), 0.0048, "castiron", 10)
        b.turned(-0.215, 0.225, [(0, 1.075), (0.009, 1.078), (0.013, 1.095), (0.009, 1.110), (0, 1.113)], "walnut", 20)
    with put(h.panes, x, y, z, turn) as b:
        b.turned(0.10, 0.17, soft([(0, 0.8705), (0.034, 0.8705), (0.036, 0.885), (0.036, 1.03), (0.016, 1.09), (0.013, 1.14), (0.015, 1.145), (0.012, 1.146), (0.010, 1.09), (0.032, 1.028), (0.032, 0.890), (0, 0.878)]), "glass", 40)


# Bathroom ----------------------------------------------------------------------

def tub(h, x, y, z, turn=0.0, long=1.53, w=0.64, mirror=False):
    """A loose bath of cast iron, enamelled inside and painted outside, on four feet: the ordinary Italian bath of the 1930s (Enciclopedia Italiana, "Bagno", 1930).
    The sheet draws it square at one end and round at the other. The taps come out of the wall near the square end.

    The wall is at v = 0; the bath runs along +u from the round end, where the back leans, to the square end."""
    r, top, off_wall = w / 2, 0.55, 0.028

    def ring_(off, down, lean=0.0):
        """One closed line of the bath, moved in by -off. Every part of the outline keeps its own number of points, so the rows never twist against one another."""
        R, c, e = r + off, min(0.090, r + off - 0.012), long + off
        run = lambda p, q, n: [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(n)]
        arc = lambda u, v, rad, a, z_, n: [(u + rad * cos(a + (z_ - a) * k / n), v + rad * sin(a + (z_ - a) * k / n)) for k in range(n)]
        pts = (run((e, r), (e, r + R - c), 8) + arc(e - c, r + R - c, c, 0, pi / 2, 14) + run((e - c, r + R), (r + lean, r + R), 34) + arc(r + lean, r, R, pi / 2, 3 * pi / 2, 56)
               + run((r + lean, r - R), (e - c, r - R), 34) + arc(e - c, r - R + c, c, -pi / 2, 0, 14) + run((e, r - R + c), (e, r), 8))
        return [(u, v + off_wall, top - down) for u, v in pts]

    def loft(b, rings, mat, out):
        for a, c in zip(rings, rings[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                b.face([a[i], a[j], c[j], c[i]] if out else [a[i], c[i], c[j], a[j]], mat)

    with put(h.pads, x, y, z, turn, mirror) as b:
        # Rolled rim and hollow
        rows = [(-0.040, 0.050, 0), (-0.018, 0.045, 0), (-0.004, 0.034, 0), (0.0, 0.020, 0), (-0.005, 0.007, 0), (-0.019, 0.0, 0), (-0.036, 0.002, 0), (-0.048, 0.012, 0), (-0.055, 0.032, 0.002), (-0.062, 0.10, 0.018),
                (-0.070, 0.18, 0.045), (-0.080, 0.26, 0.082), (-0.096, 0.33, 0.125), (-0.122, 0.375, 0.165), (-0.160, 0.397, 0.200), (-0.205, 0.405, 0.225), (-0.240, 0.4078, 0.235), (-0.275, 0.4090, 0.242), (-0.306, 0.4092, 0.248)]
        rings = [ring_(*q) for q in rows]
        loft(b, rings, "glaze", False)
        b.face(rings[-1], "glaze")
        # The shell outside, one centimetre of iron
        rows = [(-0.040, 0.0499, 0), (-0.046, 0.070, 0.002), (-0.051, 0.12, 0.016), (-0.058, 0.20, 0.042), (-0.068, 0.28, 0.076), (-0.085, 0.35, 0.118), (-0.113, 0.395, 0.158), (-0.155, 0.415, 0.195), (-0.205, 0.422, 0.222), (-0.240, 0.424, 0.235)]
        rings = [ring_(*q) for q in rows]
        loft(b, rings, "shell", True)
        b.face(list(reversed(rings[-1])), "shell")
        for u, v in ((0.52, 0.155), (0.52, w - 0.155), (long - 0.20, 0.155), (long - 0.20, w - 0.155)):
            b.turned(u, v + off_wall, soft([(0, 0), (0.027, 0.0), (0.038, 0.011), (0.038, 0.026), (0.027, 0.042), (0.023, 0.060), (0.029, 0.086), (0.044, 0.112), (0.060, 0.139)], 3), "shell", 28)
    with put(h.fine, x, y, z, turn, mirror) as b:
        c, up, m = long - 0.20, 0.79, r + off_wall                                                        # the taps stand by the waste, out of the bather's way
        # Waste, overflow and the chain of the plug; the trap below
        b.turned(long - 0.27, m, [(0.032, top - 0.4065), (0.028, top - 0.4035), (0.016, top - 0.4045), (0, top - 0.4045)], "steel", 32)
        b.turned(long - 0.27, m, [(0.019, top - 0.4040), (0.019, top - 0.3960), (0.006, top - 0.3940), (0, top - 0.3930)], "dark", 24)
        e = long - 0.0665
        b.tube([(e + 0.006, m, top - 0.105), (e - 0.004, m, top - 0.105)], 0.029, "steel", 32)
        for k in range(4):
            a = pi / 4 + k * pi / 2
            b.tube([(e - 0.0035, m + 0.013 * cos(a), top - 0.105 + 0.013 * sin(a)), (e - 0.0048, m + 0.013 * cos(a), top - 0.105 + 0.013 * sin(a))], 0.0052, "dark", 12)
        b.tube(bent([(e - 0.006, m, top - 0.128), (long - 0.086, m, top - 0.240), (long - 0.106, m, top - 0.325), (long - 0.131, m, top - 0.366), (long - 0.168, m, top - 0.389), (long - 0.212, m, top - 0.3995), (long - 0.245, m, top - 0.3985), (long - 0.262, m, top - 0.3925), (long - 0.27, m, top - 0.391)]), 0.0021, "steel", 8)
        b.tube(bent([(long - 0.27, m, top - 0.420), (long - 0.27, m, 0.060), (long - 0.25, m, 0.045), (long - 0.16, m, 0.045), (long - 0.14, m, 0.030), (long - 0.14, m, 0.0)]), 0.021, "steel", 20)
        # Hot and cold on one bar, with a spout that reaches over the rim
        for k in (-0.075, 0.075):
            b.tube([(c + k, 0.0, up), (c + k, 0.008, up)], 0.028, "steel", 32)
            b.tube([(c + k, 0.006, up), (c + k, 0.075, up)], 0.0120, "steel", 20)
            b.turned(c + k, 0.070, [(0.015, up + 0.002), (0.015, up + 0.026), (0.009, up + 0.032), (0.009, up + 0.048), (0.004, up + 0.051), (0, up + 0.051)], "steel", 24)
            for a in (0.3, 0.3 + pi / 2):
                b.tube(bent([(c + k - 0.031 * cos(a), 0.070 - 0.031 * sin(a), up + 0.043), (c + k + 0.031 * cos(a), 0.070 + 0.031 * sin(a), up + 0.043)]), 0.0064, "steel", 14)
        b.tube([(c - 0.075, 0.068, up), (c + 0.075, 0.068, up)], 0.0120, "steel", 20)
        b.tube(bent([(c, 0.068, up), (c, 0.120, up + 0.006), (c, 0.158, up + 0.002), (c, 0.176, up - 0.016), (c, 0.180, up - 0.046)]), 0.0110, "steel", 20)


def duckboard(h, x, y, z, turn=0.0, long=0.72, w=0.42):
    """A slatted board of beech to step out on to."""
    with put(h.wood, x, y, z, turn) as b:
        for u in (-long / 2 + 0.09, long / 2 - 0.09):
            b.cube(u - 0.016, -w / 2 + 0.01, 0.0, u + 0.016, w / 2 - 0.01, 0.020, "oak")
        n = 6
        for k in range(n):
            v = -w / 2 + (w - 0.052) * k / (n - 1)
            b.cube(-long / 2, v, 0.0199, long / 2, v + 0.052, 0.036, "oak")


def basin(h, x, y, z, turn=135.0, size=0.48):
    """The basin the plan sets in the corner, as the makers of the thirties sold it for corners: a flat deck against both walls with the two taps on it, a round
    front, a round bowl, two brackets and a trap below. x, y is the corner of the room. The basin faces +v, away from the corner."""
    top, bowl, r = 0.80, (0.0, 0.284), 0.158                                                          # the bowl's middle, and how wide it is
    wall = 0.003
    out = Polygon([(0, wall * 1.42)] + [(size * cos(a), size * sin(a)) for a in (pi / 4 + pi / 2 * k / 40 for k in range(41))]).intersection(Polygon([(0, wall * 1.42), (-1, 1 + wall * 1.42), (1, 1 + wall * 1.42)]))
    out = out.buffer(-0.022, 12).buffer(0.022, 12)
    n = 96

    def ring_(inset, z_):
        """The outline drawn in by so much, one point on each of n rays from the middle of the bowl."""
        edge, pts = out.buffer(-inset, 12).exterior if inset else out.exterior, []
        for k in range(n):
            a = 2 * pi * k / n
            hit = edge.intersection(LineString([bowl, (bowl[0] + cos(a), bowl[1] + sin(a))]))
            q = hit if hit.geom_type == "Point" else max(hit.geoms, key=lambda g: Point(bowl).distance(g))
            pts.append((q.x, q.y, z_))
        return pts

    circle = lambda rad, z_: [(bowl[0] + rad * cos(2 * pi * k / n), bowl[1] + rad * sin(2 * pi * k / n), z_) for k in range(n)]
    with put(h.pads, x, y, z, turn) as b:
        def loft(rings, outside):
            for a, c in zip(rings, rings[1:]):
                for i in range(n):
                    j = (i + 1) % n
                    b.face([a[i], a[j], c[j], c[i]] if outside else [a[i], c[i], c[j], a[j]], "glaze")
        # From the edge down and under, and from the edge over the deck into the bowl
        loft([ring_(0.007, top), ring_(0.002, top - 0.003), ring_(0, top - 0.009), ring_(0, top - 0.046), ring_(0.004, top - 0.056), ring_(0.016, top - 0.066), circle(0.186, top - 0.080), circle(0.176, top - 0.105), circle(0.146, top - 0.135), circle(0.090, top - 0.157), circle(0.034, top - 0.166)], True)
        bowl_ = [ring_(0.007, top), ring_(0.012, top - 0.0004), circle(r + 0.012, top - 0.0008), circle(r + 0.003, top - 0.003), circle(r - 0.004, top - 0.010), circle(r - 0.012, top - 0.034), circle(r - 0.030, top - 0.078), circle(r - 0.062, top - 0.114), circle(r - 0.105, top - 0.132), circle(0.027, top - 0.137)]
        loft(bowl_, False)
        b.face(bowl_[-1], "glaze")
        for side in (-1, 1):                                                                         # two brackets of painted iron, square to either wall
            along, into = (side * cos(pi / 4), sin(pi / 4)), (-side * cos(pi / 4), sin(pi / 4))
            at = lambda p, q, up: (along[0] * p + into[0] * q, along[1] * p + into[1] * q, up)
            b.tube(bent([at(0.33, 0.004, top - 0.235), at(0.33, 0.030, top - 0.205), at(0.33, 0.085, top - 0.120), at(0.33, 0.120, top - 0.074)]), 0.0085, "glaze", 14)
            b.tube([at(0.33, 0.006, top - 0.250), at(0.33, 0.006, top - 0.072)], 0.011, "glaze", 14)
    with put(h.fine, x, y, z, turn) as b:
        b.turned(*bowl, [(0.026, top - 0.1365), (0.024, top - 0.1340), (0.010, top - 0.1340), (0, top - 0.1355)], "steel", 28)
        # Waste and trap, bright, into the corner
        u, v = bowl
        b.tube([(u, v, top - 0.160), (u, v, top - 0.245)], 0.0175, "steel", 24)
        b.turned(u, v, [(0.0235, top - 0.205), (0.0235, top - 0.180)], "steel", 24)
        b.tube(bent([(u, v, top - 0.240), (u, v, top - 0.300), (u, v - 0.012, top - 0.325), (u, v - 0.040, top - 0.337), (u, v - 0.068, top - 0.325), (u, v - 0.080, top - 0.300), (u, v - 0.080, top - 0.262), (u, v - 0.092, top - 0.245), (u, v - 0.120, top - 0.238), (u, 0.02, top - 0.238)]), 0.0165, "steel", 24)
        for u in (-0.103, 0.103):
            v = 0.133
            b.turned(u, v, [(0.018, top), (0.018, top + 0.006), (0.011, top + 0.010), (0.011, top + 0.040), (0.014, top + 0.043), (0.014, top + 0.052), (0.006, top + 0.056), (0.006, top + 0.068), (0, top + 0.070)], "steel", 24)
            b.tube(bent([(u, v, top + 0.030), (u * 0.82, v + 0.042, top + 0.034), (u * 0.74, v + 0.062, top + 0.026), (u * 0.72, v + 0.066, top + 0.010)]), 0.0072, "steel", 14)
            for a in (0.4, 0.4 + pi / 2):
                b.tube(bent([(u - 0.026 * cos(a), v - 0.026 * sin(a), top + 0.061), (u + 0.026 * cos(a), v + 0.026 * sin(a), top + 0.061)]), 0.0054, "steel", 12)
            # Its supply: down from the tap, a little stopcock, and into the wall
            b.tube(bent([(u, v, top - 0.040), (u, v, top - 0.270), (u * 1.02, v - 0.006, top - 0.285), (u * 1.10, v - 0.026, top - 0.290)]), 0.0062, "steel", 14)
            b.turned(u, v, [(0.0105, top - 0.225), (0.0125, top - 0.215), (0.0125, top - 0.195), (0.0105, top - 0.185)], "steel", 18)


def toothbrush(body, foot, head, face, look):
    """A toothbrush of the 1930s, standing: a flat waisted handle and three rows of tufts of pale bristle, which look towards face."""
    a, b = Vector(foot), Vector(head)
    way = (b - a).normalized()
    front = Vector(face)
    front = (front - way * front.dot(way)).normalized()
    side, long = way.cross(front), (b - a).length
    shape = [(0.0, 0.0030, 0.0014), (0.012, 0.0052, 0.0021), (0.12, 0.0058, 0.0024), (0.42, 0.0050, 0.0023), (0.62, 0.0034, 0.0022), (0.735, 0.0030, 0.0022),
             (0.79, 0.0050, 0.0021), (0.86, 0.0058, 0.0021), (0.95, 0.0054, 0.0020), (0.985, 0.0040, 0.0017), (1.0, 0.0018, 0.0010)]
    shape = [tuple(p + (q - p) * k / 3 for p, q in zip(u, v)) for u, v in zip(shape, shape[1:]) for k in range(3)] + [shape[-1]]
    n = 16
    rings = [[a + way * (t * long) + side * (w * cos(2 * pi * k / n)) + front * (d * sin(2 * pi * k / n)) for k in range(n)] for t, w, d in shape]
    for p, q in zip(rings, rings[1:]):
        for k in range(n):
            body.face([p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]], look)
    body.face(rings[0][::-1], look)
    body.face(rings[-1], look)
    for i in range(11):
        for j in (-1, 0, 1):
            root = a + way * (long * (0.805 + 0.0165 * i)) + side * (0.0032 * j) + front * 0.0018
            tip = root + front * (0.0098 - 0.0006 * abs(j)) + side * (0.0005 * j + 0.0003 * sin(3.7 * i + j)) + way * (0.0005 * sin(2.3 * i + 1.7 * j))
            body.tube([root, tip], 0.00125, "bristle", 8)


def over_basin(h, path, s, z):
    """What hangs over the basin: a round mirror on two clips, a glass shelf with a tumbler and brushes, and a half-globe lamp on a wall plate."""
    f = h.fine
    f.panel(path, disc(s, z + 0.93 + 0.23, 0.21, 56), 0.010, 0.004, "silver", "silver", "silver", "silver")
    for up in (-0.215, 0.215):
        f.panel(path, rect(s, z + 1.16 + up - 0.012, 0.022, 0.024), 0.014, 0.0, "steel", "steel", "steel", "steel")
    h.panes.block(path, s - 0.22, s + 0.22, z + 0.885, z + 0.892, 0.115, 0.008, "glass")
    for e in (-0.17, 0.17):
        f.tube([tuple(path.map(s + e, z + 0.880, 0.0)), tuple(path.map(s + e, z + 0.880, 0.100)), tuple(path.map(s + e, z + 0.896, 0.112))], 0.0052, "steel", 12)
    p = path.map(s - 0.10, 0, 0.060)
    h.panes.turned(p.x, p.y, [(0, z + 0.893), (0.030, z + 0.893), (0.034, z + 0.985), (0.0315, z + 0.985), (0.028, z + 0.900), (0, z + 0.899)], "glass", 36)
    toothbrush(f, (p.x - 0.012, p.y + 0.008, z + 0.9025), (p.x + 0.031, p.y + 0.017, z + 1.052), (0.35, -0.94, 0), "brush_a")
    toothbrush(f, (p.x + 0.010, p.y - 0.010, z + 0.9025), (p.x - 0.036, p.y - 0.006, z + 1.049), (-0.55, -0.83, 0), "brush_b")
    q = path.map(s + 0.11, 0, 0.060)
    f.turned(q.x, q.y, soft([(0, z + 0.893), (0.034, z + 0.893), (0.043, z + 0.906), (0.040, z + 0.915), (0.034, z + 0.908), (0, z + 0.904)]), "glaze", 36)
    f.turned(q.x, q.y, soft([(0, z + 0.905), (0.026, z + 0.906), (0.029, z + 0.913), (0.022, z + 0.921), (0, z + 0.923)]), "soap", 28)
    # The lamp of a damp room: a holder of white porcelain on the wall and a small shade of milk glass
    c = z + 1.56
    f.panel(path, disc(s, c, 0.050, 40), 0.014, 0.0, "glaze", "glaze", "glaze", "glaze")
    f.panel(path, disc(s, c, 0.040, 40), 0.024, 0.0, "glaze", "glaze", "glaze", "glaze")
    f.tube(bent([tuple(path.map(s, c, 0.020)), tuple(path.map(s, c, 0.050)), tuple(path.map(s, c + 0.010, 0.074)), tuple(path.map(s, c + 0.034, 0.086))]), 0.0235, "glaze", 28)
    m = path.map(s, c + 0.034, 0.086)
    f.turned(m.x, m.y, [(0.0300, m.z - 0.012), (0.0315, m.z - 0.004), (0.0315, m.z + 0.010), (0.0290, m.z + 0.014)], "steel", 32)
    h.pads.turned(m.x, m.y, soft([(0.026, m.z + 0.006), (0.031, m.z + 0.018), (0.050, m.z + 0.040), (0.059, m.z + 0.070), (0.054, m.z + 0.102), (0.034, m.z + 0.124), (0, m.z + 0.131)], 4), "milk", 40)


def lift(body, start, dz):
    """Raise everything added to a body since start."""
    body.v[start:] = [(px, py, pz + dz) for px, py, pz in body.v[start:]]


def closet(h, x, y, z, turn=0.0, aside=0.302):
    """A water closet with a wooden seat, its lid shut, and an iron cistern high on the wall, set off to one side because there is a window behind it: a bent pipe
    comes down from it, and a chain with a porcelain pull hangs beside that. Wall at y = 0, facing +y; the cistern's middle is off to the side by aside."""
    oval = lambda w, a, c: [(w * cos(t), (a + c) / 2 + (c - a) / 2 * sin(t)) for t in (2 * pi * k / 48 for k in range(48))]
    with put(h.pads, x, y, z, turn) as b:
        rows = [(0.115, 0.20, 0.50, 0.0), (0.112, 0.20, 0.50, 0.03), (0.095, 0.21, 0.47, 0.09), (0.100, 0.20, 0.49, 0.19), (0.140, 0.17, 0.57, 0.29), (0.172, 0.155, 0.625, 0.365), (0.178, 0.150, 0.635, 0.385), (0.170, 0.158, 0.627, 0.394), (0.128, 0.205, 0.585, 0.392), (0.115, 0.215, 0.565, 0.33), (0.075, 0.25, 0.48, 0.22), (0.045, 0.28, 0.40, 0.18)]
        rings = [[(u, v, up) for u, v in oval(w, a, c)] for w, a, c, up in rows]
        for a, c in zip(rings, rings[1:]):
            for i in range(48):
                j = (i + 1) % 48
                b.face([a[i], a[j], c[j], c[i]], "glaze")
        b.face(list(reversed(rings[0])), "glaze")
        b.face(rings[-1], "glaze")
        # The cistern: cast iron in white enamel, narrower below, with a loose lid, on two brackets
        low, n = 1.93, 12
        def box_(w, d0, d1, up, c=0.034):
            q = [(aside + sx * (w / 2 - c), d + (c if d == d0 else -c), k0) for sx, d, k0 in ((1, d1, 0), (-1, d1, pi / 2), (-1, d0, pi), (1, d0, 3 * pi / 2))]
            return [(u + c * cos(k0 + pi / 2 * k / n), v + c * sin(k0 + pi / 2 * k / n), up) for u, v, k0 in q for k in range(n + 1)]
        rows = [box_(0.250, 0.022, 0.150, low), box_(0.290, 0.010, 0.172, low + 0.010), box_(0.312, 0.006, 0.182, low + 0.034), box_(0.350, 0.006, 0.200, low + 0.270), box_(0.362, 0.006, 0.206, low + 0.274), box_(0.362, 0.006, 0.206, low + 0.292),
                box_(0.374, 0.004, 0.212, low + 0.294), box_(0.374, 0.004, 0.212, low + 0.304), box_(0.356, 0.010, 0.202, low + 0.314), box_(0.200, 0.050, 0.160, low + 0.322)]
        for a, c in zip(rows, rows[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                b.face([a[i], a[j], c[j], c[i]], "glaze")
        b.face(list(reversed(rows[0])), "glaze")
        b.face(rows[-1], "glaze")
        for u in (aside - 0.105, aside + 0.105):
            b.tube(bent([(u, 0.006, low - 0.105), (u, 0.040, low - 0.075), (u, 0.120, low - 0.022), (u, 0.160, low - 0.004)]), 0.0075, "glaze", 14)
            b.tube([(u, 0.007, low - 0.118), (u, 0.007, low - 0.004)], 0.0095, "glaze", 14)
        # The flush pipe, painted with the wall's enamel: straight down, one long bend behind the pan
        b.tube(bent([(aside, 0.075, low + 0.004), (aside, 0.075, 1.02), (aside, 0.075, 0.86), (aside - 0.030, 0.076, 0.735), (aside - 0.105, 0.080, 0.640), (aside - 0.200, 0.092, 0.575), (0.040, 0.105, 0.520), (0.0, 0.120, 0.455), (0.0, 0.145, 0.375), (0.0, 0.185, 0.330)]), 0.0160, "glaze", 26)
    with put(h.fine, x, y, z, turn) as b:
        whole, hole = Polygon(oval(0.184, 0.150, 0.640)), Polygon(oval(0.112, 0.232, 0.560))
        b.slab(whole.difference(hole), 0.3955, 0.4155, "oak")
        for inset, a, c in ((0.0, 0.4175, 0.4290), (0.004, 0.4290, 0.4325), (0.010, 0.4325, 0.4345)):
            b.slab(whole.buffer(0.003 - inset, 16), a, c, "oak")
        for u in (-0.07, 0.07):
            b.tube([(u - 0.024, 0.146, 0.424), (u + 0.024, 0.146, 0.424)], 0.0095, "steel", 16)
        b.tube([(aside, 0.075, low - 0.036), (aside, 0.075, low + 0.006)], 0.024, "steel", 28)                             # the nut under the cistern
        for up in (1.42, 1.06):                                                                                             # two clips hold the pipe to the wall
            b.tube([(aside, 0.0, up), (aside, 0.060, up)], 0.0060, "steel", 12)
            b.tube([(aside, 0.075, up - 0.009), (aside, 0.075, up + 0.009)], 0.0190, "steel", 28)
        # The lever, its chain and the pull
        u, v = aside - 0.120, 0.236
        b.tube([(aside, 0.110, low + 0.322), (aside, 0.110, low + 0.345)], 0.0085, "steel", 14)
        b.tube([(aside + 0.020, 0.090, low + 0.342), (aside - 0.060, 0.165, low + 0.346), (u, v, low + 0.334)], 0.0058, "steel", 14)
        z0, z1 = 1.215, low + 0.330
        k = 0
        while z0 + 0.013 * k < z1:
            b.tube([(u, v, z0 + 0.013 * k), (u, v, z0 + 0.013 * k + 0.0085)], 0.0021, "brass", 8)
            k += 1
        b.tube([(u, v, z0), (u, v, z1)], 0.0009, "brass", 6)
        b.turned(u, v, soft([(0, 1.090), (0.010, 1.092), (0.0165, 1.104), (0.0150, 1.130), (0.0095, 1.165), (0.0075, 1.195), (0.0095, 1.208), (0.0055, 1.216), (0, 1.218)], 4), "glaze", 28)
        # Water for it out of the side wall, with a stopcock
        side = 0.518
        b.tube([(side, 0.105, low + 0.235), (aside + 0.170, 0.105, low + 0.235)], 0.0075, "steel", 14)
        b.turned(aside + 0.196, 0.105, [(0.0125, low + 0.222), (0.0125, low + 0.262), (0.006, low + 0.266), (0.006, low + 0.276), (0, low + 0.277)], "steel", 18)
        b.tube([(aside + 0.174, 0.105, low + 0.279), (aside + 0.218, 0.105, low + 0.279)], 0.0050, "steel", 12)


def towel_bar(h, path, s, z, w=0.52, seed=3):
    """A bright bar on two feet with a towel folded over it."""
    for e in (-w / 2, w / 2):
        h.fine.tube([tuple(path.map(s + e, z, 0.0)), tuple(path.map(s + e, z, 0.007))], 0.022, "steel", 28)
        h.fine.tube([tuple(path.map(s + e, z, 0.005)), tuple(path.map(s + e, z, 0.070))], 0.0085, "steel", 18)
        h.fine.tube([tuple(path.map(s + e, z, 0.060)), tuple(path.map(s + e, z, 0.080))], 0.0130, "steel", 20)
    h.fine.tube([tuple(path.map(s - w / 2 - 0.012, z, 0.070)), tuple(path.map(s + w / 2 + 0.012, z, 0.070))], 0.0080, "steel", 20)
    # The towel: one sheet over the bar, a little wavy, the front longer than the back
    n, m, wide = 44, 46, 0.36
    grid = []
    for i in range(m + 1):
        t = -0.34 + 0.86 * i / m                                                                    # along the cloth: back edge, over the bar, front edge
        row = []
        for k in range(n + 1):
            u = (k / n - 0.5) * wide
            f = min(1.0, abs(t) / 0.25)
            wave = f * (0.0052 * sin(u * 34 + seed) + 0.0034 * sin(u * 61 + 2.1 * seed)) + 0.004 * f * sin(6 * t + seed)
            if abs(t) < 0.018:
                a = t / 0.018 * pi / 2
                d, up = 0.070 + 0.0115 * sin(a), z + 0.0115 * cos(a)
            else:
                d, up = 0.070 + (0.0115 + 0.007 * f + wave if t > 0 else -0.0115 - 0.004 * f + 0.5 * wave), z - abs(t) + 0.018
            row.append(tuple(path.map(s - 0.03 + u * (1 - 0.03 * f), up, d)))
        grid.append(row)
    for a, c in zip(grid, grid[1:]):
        for k in range(n):
            h.soft.face([a[k], a[k + 1], c[k + 1], c[k]], "towel_w")


# Furniture made for this flat ----------------------------------------------------

def wardrobe(h, x, y, z, turn=0.0, w=1.50, d=0.56, high=1.92, doors=3, mat="walnut", glass=True):
    """A walnut wardrobe of the late thirties: rounded front corners, flush doors, the middle one a long mirror, a dark plinth. It faces +y."""
    r = 0.10
    plan = unary_union([box(-w / 2, 0, w / 2, d - r), box(-w / 2 + r, 0, w / 2 - r, d), Point(-w / 2 + r, d - r).buffer(r, 20), Point(w / 2 - r, d - r).buffer(r, 20)])
    with put(h.fine, x, y, z, turn) as b:
        b.slab(plan.buffer(-0.025), 0, 0.085, "stove")
        b.slab(plan, 0.085, high - 0.032, mat)
        b.slab(plan.union(box(-w / 2 - 0.016, 0, w / 2 + 0.016, 0.02)).buffer(0.016, 20).intersection(box(-9, 0, 9, 9)), high - 0.0319, high, mat)
        front, span = Path.poly([(w / 2 - r, d), (-w / 2 + r, d)]), w - 2 * r
        for k in range(doors):
            a, c = span * k / doors + 0.0018, span * (k + 1) / doors - 0.0018
            mid = glass and doors % 2 and k == doors // 2
            b.panel(front, box(a, 0.105, c, high - 0.055), 0.0165, 0.0, mat, mat, mat, mat)
            if mid:
                b.panel(front, box(a + 0.028, 0.16, c - 0.028, high - 0.11), 0.0185, 0.012, "silver", "silver", "silver", "silver")
                b.panel(front, ring(box(a + 0.018, 0.15, c - 0.018, high - 0.10), 0.011), 0.0205, 0.012, "steel", "steel", "steel", "steel")
            e = c - 0.035 if k < doors / 2 else a + 0.035
            b.tube(bent([tuple(front.map(e, 0.92, 0.016)), tuple(front.map(e, 0.925, 0.040)), tuple(front.map(e, 1.045, 0.040)), tuple(front.map(e, 1.05, 0.016))]), 0.0052, "brass", 12)


def commode(h, x, y, z, turn=0.0, w=1.01, d=0.45, high=0.82, mat="walnut", glass=True):
    """The low cupboard on the plan's east wall: three long drawers with rounded ends, a round mirror standing on it. It faces +y."""
    r = 0.12
    plan = unary_union([box(-w / 2, 0, w / 2, d - r), box(-w / 2 + r, 0, w / 2 - r, d), Point(-w / 2 + r, d - r).buffer(r, 20), Point(w / 2 - r, d - r).buffer(r, 20)])
    with put(h.fine, x, y, z, turn) as b:
        b.slab(plan.buffer(-0.030), 0, 0.09, "stove")
        b.slab(plan, 0.09, high - 0.028, mat)
        b.slab(plan.buffer(0.010).intersection(box(-9, 0, 9, 9)), high - 0.0279, high, mat)
        front, span = Path.poly([(w / 2 - r, d), (-w / 2 + r, d)]), w - 2 * r
        for k in range(3):
            z0, z1 = 0.112 + k * 0.222, 0.112 + k * 0.222 + 0.216
            b.panel(front, box(0.002, z0, span - 0.002, z1), 0.015, 0.0, mat, mat, mat, mat)
            for u in (0.17, span - 0.17):
                b.tube([tuple(front.map(u, (z0 + z1) / 2, 0.014)), tuple(front.map(u, (z0 + z1) / 2, 0.030))], 0.0065, "brass", 14)
                b.tube([tuple(front.map(u, (z0 + z1) / 2, 0.028)), tuple(front.map(u, (z0 + z1) / 2, 0.034))], 0.0150, "brass", 24)
        if glass:
            back, c = Path.poly([(1, 0.045), (-1, 0.045)]), high + 0.37
            b.panel(back, disc(1.0, c, 0.335, 64), 0.0, -0.012, mat, mat, mat, mat)
            b.panel(back, disc(1.0, c, 0.325, 64), 0.0045, -0.001, "silver", "silver", "silver", "silver")
            b.cube(-0.20, 0.030, high, 0.20, 0.085, high + 0.045, mat)


def toilet_things(h, x, y, z, turn=0.0):
    """On the drawers: a lace-edged cloth, a brush and comb, two bottles and a dish."""
    with put(h.soft, x, y, z, turn) as b:
        b.slab(Point(0, 0.22).buffer(0.17, 40), 0.0004, 0.0016, "linen")
    with put(h.fine, x, y, z, turn) as b:
        b.slab(unary_union([Point(0.05, 0.20).buffer(0.030, 20), box(0.05, 0.19, 0.17, 0.21)]).buffer(0.004), 0.0018, 0.016, "bakelite")
        b.cube(0.028, 0.176, 0.016, 0.074, 0.224, 0.030, "straw")
        b.cube(-0.06, 0.135, 0.0018, 0.09, 0.165, 0.0055, "bakelite")
        b.turned(-0.10, 0.27, soft([(0, 0.0018), (0.050, 0.0018), (0.062, 0.018), (0.060, 0.034), (0.057, 0.034), (0.055, 0.018), (0, 0.010)]), "glazed_blue", 40)
    with put(h.panes, x, y, z, turn) as b:
        for u, v, r, tall in ((-0.30, 0.17, 0.026, 0.085), (-0.24, 0.24, 0.021, 0.105)):
            b.turned(u, v, [(0, 0.0), (r, 0.0), (r, tall * 0.62), (r * 0.42, tall * 0.74), (r * 0.42, tall * 0.84), (r * 0.62, tall * 0.86), (r * 0.62, tall), (0, tall)], "glass", 24)


def writing_table(h, x, y, z, turn=0.0, w=1.10, d=0.58, mat="walnut"):
    """A small writing table with three drawers on one side. It faces +y (the sitter's side)."""
    with put(h.fine, x, y, z, turn) as b:
        b.cube(-w / 2, 0.0, 0.735, w / 2, d, 0.765, mat)
        b.cube(w / 2 - 0.36, 0.03, 0.13, w / 2 - 0.03, d - 0.05, 0.7349, mat)
        front = Path.poly([(w / 2 - 0.03, d - 0.05), (w / 2 - 0.36, d - 0.05)])
        for k in range(3):
            b.panel(front, box(0.006, 0.142 + k * 0.196, 0.324, 0.332 + k * 0.196), 0.014, 0.0, mat, mat, mat, mat)
            b.tube([tuple(front.map(0.165, 0.237 + k * 0.196, 0.013)), tuple(front.map(0.165, 0.237 + k * 0.196, 0.032))], 0.010, "brass", 20)
        for u, v in ((-w / 2 + 0.035, 0.05), (-w / 2 + 0.035, d - 0.05), (w / 2 - 0.33, 0.06), (w / 2 - 0.06, 0.06), (w / 2 - 0.33, d - 0.08), (w / 2 - 0.06, d - 0.08)):
            b.tube([(u, v, 0.0), (u, v, 0.735 if u < 0 else 0.131)], 0.016, mat, 16)
        b.cube(-w / 2 + 0.02, 0.03, 0.66, w / 2 - 0.36, 0.05, 0.735, mat)


# The north flat of type A ----------------------------------------------------------

def partition(h, a, b, z0, z1, t, doors=(), face="inside", back=None):
    """A partition from a to b, thickness t to its left. doors are (middle, width, height, dict of how it is hung)."""
    path = Path.poly([a, b])
    h.inner.wall(path, t, z0, z1, [rect(s, z0, w, high) for s, w, high, _ in doors], face=face, back=back or face, reveal="inside")
    for s, w, high, how in doors:
        h.gap(path, s, w, t)
        doorset(h, path, t, s, w, z0, high, **how)
    return path


def north(h, r, T, L):
    """The flat to the north, 'A North': hall, corridor, three bedrooms, bath, sitting and dining room, kitchen. Every figure is face to face, as written."""
    z, A = 0.60, r.at
    how = lambda angle=0.0, hinge=-1, out=False, **k: dict(angle=angle, hinge=hinge, out=out, **k)
    h.inner.slab(box(8.98, 5.78, 9.40, 10.32), z, L, "inside_c")                                   # the wall between the two flats
    partition(h, (13.50, 5.80), (13.50, 10.52), z, L, 0.10, [(0.66, 0.80, 2.60, how(84, -1)), (1.95, 0.70, 2.10, how(0, 1))], "inside", "inside_c")
    partition(h, (13.48, 6.90), (21.82, 6.90), z, L, 0.10, [(1.23, 0.70, 2.10, how(76, -1)), (4.47, 0.80, 2.60, how(0, -1)), (5.95, 0.80, 2.60, how(68, 1))], "inside", "inside_d")
    partition(h, (13.48, 8.30), (15.22, 8.30), z, L, 0.12, [(0.54, 0.70, 2.10, how(88, -1))], "inside", "inside")
    partition(h, (15.30, 6.98), (15.30, 10.52), z, L, 0.10, [(0.72, 0.70, 2.10, how(0, -1, True))], "inside_d", "inside")
    partition(h, (18.80, 6.98), (18.80, 10.52), z, L, 0.10, (), "inside_b", "inside_d")
    h.inner.slab(box(14.92, 6.98, 15.22, 7.15), z, L, "inside")                                    # the thickened corner of the lobby
    # Hall: an opening 1.94 m wide to the corridor, between two piers
    # Stop inside the 40 cm return. Its room face at x 18.80 carries the cream finish.
    path = Path.poly([(16.18, 5.398), (18.60, 5.398)])
    h.inner.wall(path, 0.404, z, L, [rect(16.334 + 0.968 - 16.18, z, 1.936, 2.60)], face="inside", back="inside", reveal="inside")
    partition(h, (18.80, 3.40), (18.80, 5.795), z, T, 0.40, [(1.21, 0.90, 2.60, how(86, -1, True))], "inside_a", "inside")
    partition(h, (18.78, 5.40), (21.82, 5.40), z, T, 0.40, [(2.36, 0.80, 2.60, how(0, -1, True))], "inside_a", "inside")
    # Its end stands 2 mm behind the face of the next wall, which laps over it; in one plane the two make a dark line
    partition(h, (22.20, 4.402), (22.20, 8.32), z, [(0, T), (1.398, T), (1.398, L), (3.918, L)], 0.40, [(1.968, 0.80, 2.60, how(72, 1, True))], "inside", "inside")
    h.inner.slab(box(21.7985, 6.95, 21.80, 10.5), z, L, "inside_b")
    h.inner.slab(box(21.797, 4.38, 21.80, 5.42), z, T, "inside_a")
    partition(h, (22.18, 4.40), (26.32, 4.40), z, T, 0.40, (), "inside_a", "inside")               # the sheet draws no door here
    h.inner.slab(box(22.18, 4.78, 26.32, 5.82), L, L + 0.05, "inside")                             # the kitchen's ceiling runs on under the high roof
    partition(h, (25.30, 4.78), (25.30, 8.32), z, L, 0.10, [(0.54, 0.70, 2.10, how(0, -1))], "inside", "inside")
    stubs = [box(21.80, 0.39, 21.90, 0.86), box(21.80, 3.80, 21.90, 4.41)]                         # two stubs of a thin wall, and between them the wavy line of a curtain
    for q in stubs:
        h.inner.slab(q, z, T, "inside_a")
    # Floors
    rooms = dict(one=box(9.40, 5.80, 13.40, 10.30), bath=box(13.50, 8.42, 15.20, 10.50), lobby=box(13.50, 7.00, 15.20, 8.30).difference(box(14.92, 6, 15.3, 7.15)),
                 two=box(15.30, 7.00, 18.70, 10.50), three=box(18.80, 7.00, 21.80, 10.50), hall=unary_union([box(13.50, 5.80, 21.80, 6.90), box(16.33, 5.39, 18.27, 5.81), box(16.20, 3.80, 18.40, 5.40)]),
                 living=unary_union([box(18.80, 0.40, 21.80, 5.40), box(21.79, 0.40, 26.30, 4.40)]).difference(unary_union(stubs)), kitchen=box(22.20, 4.80, 25.20, 8.30), closet=box(25.30, 4.80, 26.30, 8.30))
    for key in ("one", "two", "three"):
        floor(h, rooms[key], z, "cem_room", "cem_red", "cem_white", top=L)
    floor(h, rooms["hall"], z, "cem_room", "cem_red", top=L)
    floor(h, rooms["living"], z, "cem_room", "cem_red", top=T)
    floor(h, rooms["kitchen"], z, "cem_kitchen", "cem_red", "cem_yellow", top=L)
    for key in ("bath", "lobby", "closet"):
        floor(h, rooms[key], z, "cem_yellow", "cem_yellow", top=L)
    cove(h, unary_union([box(18.80, 0.40, 21.80, 5.40), box(21.79, 0.40, 26.30, 4.40)]), T, 0.25, "inside")
    cove(h, box(13.50, 5.80, 21.80, 6.90), L, 0.22, "inside")
    cove(h, box(16.20, 3.80, 18.40, 5.40), L, 0.22, "inside")
    # Window gear
    d = -0.25
    k = A(18.40, 0)
    gear(h, r, k - 0.27, 1.60, 3.44, 1.30, (), "pair", -1, True, 0.17, "linen", 9, 0.13, -0.33, 0.985)
    gear(h, r, A(24.28, 0), 1.60, 3.00, 1.30, (A(24.28, 0),), "pair", 1, True, 0.17, "linen", 9, 0.15, d, 0.985)
    gear(h, r, A(11.98, 5.4), 1.80, 2.00, 1.30, (A(11.98, 5.4),), "pair", 1, True, 0.17, "linen", 7, 0.20, d, 0.14)
    gear(h, r, A(14.50, 5.4), 1.60, 1.20, 1.50, (A(14.50, 5.4),), "none", -1, True, glass=d, ends=(0.13, 0))
    gear(h, r, A(23.76, 8.7), 1.60, 0.80, 1.30, (), "left", 1, True, 0.17, "check", 4, 0.24, d, 0.02, over=0.015, ends=(0.025, 0.13))  # 40 mm to the yard door, including the 14 mm lip
    gear(h, r, A(19.62, 10.9), 1.60, 1.40, 1.30, (A(19.62, 10.9),), "pair", 1, True, 0.17, "linen", 6, 0.22, d, 0.12)
    gear(h, r, A(16.27, 10.9), 1.60, 1.40, 1.30, (), "pair", -1, True, 0.17, "linen", 6, 0.22, d, 0.12)
    gear(h, r, A(11.98, 10.7), 1.60, 2.00, 1.30, (A(11.98, 10.7),), "pair", 1, True, 0.17, "linen", 7, 0.20, d, 0.14)
    s = A(26.7, 3.79)
    h.fine.block(r.path, s - 0.355, s + 0.355, 1.85 - 0.036, 1.853, d - 0.024, -0.442, "counter")
    lamps(h, z, T, L)
    furnish(h, z, T, L)


def lamps(h, z, T, L):
    """Globes on rods in the rooms, short ones in the passages, one close under the ceiling of the bath, iron shades for the kitchen and the closet."""
    globe(h, 20.30, 2.90, T, 1.10, 0.145, 0.062)
    globe(h, 11.40, 8.05, L, 0.86, 0.125)
    globe(h, 17.00, 8.75, L, 0.80, 0.115)
    globe(h, 20.30, 8.75, L, 0.80, 0.115)
    globe(h, 17.30, 4.60, L, 0.34, 0.125)
    for x in (14.90, 20.20):
        globe(h, x, 6.35, L, 0.26, 0.10)
    globe(h, 14.35, 7.65, L, 0.20, 0.09)
    globe(h, 14.35, 9.45, L, 0.0, 0.115, 0.075)
    reflector(h, 23.72, 6.55, L, 1.05, 0.165)
    reflector(h, 25.80, 6.55, L, 0.75, 0.115)
    up = z + 1.36
    face = lambda a, b: Path.poly([a, b])                                                           # the room lies to the right of a to b
    for a, b, s in (((18.80, 0.40), (18.80, 5.40), 3.55), ((18.80, 5.40), (21.80, 5.40), 1.62), ((13.50, 5.80), (13.50, 6.90), 0.03), ((13.50, 6.90), (21.80, 6.90), 5.02), ((13.50, 6.90), (21.80, 6.90), 6.78)):
        switch(h, face(a, b), s if s > 0.1 else 0.13, up)
    for a, b, s in (((13.40, 10.30), (13.40, 5.80), 3.24), ((18.70, 7.00), (15.30, 7.00), 0.19), ((18.80, 7.00), (18.80, 10.5), 9)):
        if s < 9:
            switch(h, face(a, b), s, up)
    switch(h, face((21.80, 7.00), (18.80, 7.00)), 1.78, up)
    switch(h, face((22.20, 4.80), (22.20, 8.30)), 1.02, up)
    switch(h, face((25.20, 8.30), (25.20, 4.80)), 2.42, up)
    for a, b, s in (((18.80, 0.40), (18.80, 5.40), 3.80), ((9.40, 5.80), (9.40, 10.30), 0.62), ((21.90, 4.40), (26.30, 4.40), 0.55)):
        socket(h, face(a, b), s, z + 0.32)


def furnish(h, z, T, L):
    """Beds, cupboard, bath fittings and range stand where the plan draws them. The rest is chosen."""
    import arredi
    room = arredi.Room(h.group, z)
    # Bedroom one: twin beds side by side, their boards a centimetre apart, a box each side, the low cupboard opposite
    for y, seed in ((7.585, 11), (8.675, 12)):
        h.fine_bed(9.43, y, z, -90, 0.98, long=1.96, cover="spread_a", seed=seed)
    for y in (6.82, 9.44):
        room(arredi.night_table, 9.41, y, -90, 0.004)
        room(arredi.bilia, 9.59, y, 0, 0.564)
    commode(h, 13.385, 8.82, z, 90)
    toilet_things(h, 13.385, 8.82, z + 0.82, 90)
    wardrobe(h, 13.385, 9.82, z, 90, 0.92, 0.50, 1.96, 2, "walnut", False)
    room(arredi.carpet, 12.20, 8.10, 90, 0.004, 2.30, 1.05, "a8946c", ("7a2f28", "2f463a", "2a2927"))
    room(arredi.lariana, 10.30, 6.12, 178, 0.004, "2c3b31")
    # Bedroom two
    h.fine_bed(18.20, 10.47, z, 180, 0.92, long=1.92, cover="spread_b", seed=13)
    room(arredi.night_table, 17.46, 10.49, 180, 0.004)
    room(arredi.bilia, 17.46, 10.31, 0, 0.564)
    wardrobe(h, 15.315, 9.05, z, -90, 1.30, 0.54, 1.96, 3)
    writing_table(h, 16.20, 10.485, z, 180, 1.06, 0.56)
    room(arredi.lariana, 16.15, 9.66, 180, 0.004, "5a3a22")
    room(arredi.desk_lamp, 15.86, 10.22, 0, 0.7655)
    room(arredi.carpet, 17.20, 9.55, 90, 0.004, 1.70, 0.80, "a8946c", ("2f463a", "7a2f28", "2a2927"))
    # Bedroom three
    h.fine_bed(21.30, 10.47, z, 180, 0.92, long=1.92, cover="spread_c", seed=14)
    room(arredi.night_table, 20.56, 10.49, 180, 0.004)
    room(arredi.bilia, 20.56, 10.31, 0, 0.564)
    wardrobe(h, 18.815, 9.55, z, -90, 1.20, 0.54, 1.96, 3)
    room(arredi.carpet, 20.30, 9.30, 90, 0.004, 1.70, 0.80, "a8946c", ("7a2f28", "2f463a", "2a2927"))
    room(arredi.lariana, 21.42, 7.42, 40, 0.004, "2c3b31")
    # Bath
    tub(h, 15.20, 8.44, z, 90, 1.52, 0.64)
    basin(h, 15.20, 10.50, z)
    over_basin(h, Path.poly([(15.20, 10.50), (15.20, 8.42)]), 0.255, z)
    closet(h, 14.02, 10.50, z, 180)
    duckboard(h, 14.33, 9.02, z + 0.001, 90)
    towel_bar(h, Path.poly([(13.50, 8.42), (13.50, 10.50)]), 1.10, z + 1.02)
    # The contract rules out tiles, so the walls are painted in gloss oil paint as high as the sill of the round window, with a line along the top
    for q in (box(15.1965, 8.42, 15.20, 10.50), box(14.47, 8.42, 15.197, 8.4235), box(13.50, 10.4965, 15.197, 10.50), box(13.50, 8.42, 13.5035, 10.497)):
        h.pads.slab(q, z + 0.02, z + 1.27, "dado")
    for q in (box(15.1960, 8.42, 15.20, 10.50), box(14.47, 8.42, 15.1965, 8.4240), box(13.50, 10.4960, 15.1965, 10.50), box(13.50, 8.42, 13.5040, 10.4965)):
        h.pads.slab(q, z + 1.27, z + 1.285, "dado_line")
    # Kitchen
    range_(h, 22.775, 8.30, z, 180, 1.15, 0.80, L - z, True)
    sink(h, 23.765, 8.30, z, 180, 0.72, 0.48, 0.115, down=0.03)
    dresser(h, 23.20, 4.80, z, 0, 1.05)
    h.table(23.95, 6.30, z, 1.05, 0.70, mat="oak")
    h.chair(23.95, 5.62, z, 4, seat="straw")
    h.chair(24.72, 6.36, z, 92, seat="straw")
    h.dishes(24.02, 6.36, z + 0.76)
    closet(h, 25.80, 8.30, z, 180)
    # Hall and corridor
    room(arredi.hatstand, 18.06, 4.10, 20)
    room(arredi.mirror, 16.205, 4.60, 90, 1.50, 0.33)
    # Sitting and dining room
    arredi.villa(h.group, z, T)
    h.table(24.25, 2.45, z, 1.65, 0.95, spread="sheet")
    h.fit.turned(24.05, 2.42, [(0, z + 0.764), (0.06, z + 0.764), (0.065, z + 0.775), (0.15, z + 0.83), (0.146, z + 0.832), (0.05, z + 0.785), (0, z + 0.782)], "glazed_blue", 48)
    # Coffee for two at the end of the table that the morning sun reaches (tavola.py).
    tavola.fill(h.group, 24.05, 2.42, z + 0.764)
    tavola.coffee(h.group, 24.62, 2.45, z + 0.7638)
    h.sideboard(24.35, 4.395, z, 180, 1.7)
    v = z + 0.95                                                                                    # the wireless beside it is modelled in sets.py
    h.fit.turned(24.85, 4.16, soft([(0, v), (0.044, v), (0.050, v + 0.006), (0.047, v + 0.014), (0.071, v + 0.055), (0.083, v + 0.105), (0.077, v + 0.155), (0.055, v + 0.195), (0.036, v + 0.218), (0.031, v + 0.236),
                                    (0.036, v + 0.252), (0.046, v + 0.260), (0.049, v + 0.265), (0.045, v + 0.270), (0.036, v + 0.266), (0.026, v + 0.240), (0, v + 0.225)]), "pot", 64)
    h.cupboard(19.62, 5.385, z, 180, 0.95, 0.34, 1.35)
    h.books(19.98, 5.35, z + 1.35, 180, 14)
    room(arredi.chart, 18.803, 3.12, 90, 1.72)
    h.picture(Path.poly([(21.90, 4.40), (26.30, 4.40)]), 2.44, z + 1.50, 0.86, 0.60, 0.004)
    h.pot(19.12, 0.72, z, 0.13)
    # The curtain between the two halves of the room, drawn back to its stubs
    h.iron.tube([(21.85, 0.84, 3.32), (21.85, 3.82, 3.32)], 0.014, "brass", 16)
    line = Path.poly([(21.85, 0.86), (21.85, 3.80)])
    h.portiere(line, 0.02, 0.62, z + 0.012, 3.32, 0.0, folds=7)
    h.portiere(line, 2.12, 2.92, z + 0.012, 3.32, 0.0, folds=9)
    # The portico and the porch
    h.table(12.3, 4.45, z, 0.7, 0.7, round_=True, mat="joinery", high=0.72)
    h.chair(11.65, 4.50, z, -80, "joinery", "joinery")
    h.chair(13.0, 4.40, z, 100, "joinery", "joinery")
    for x, y, q in ((15.74, 4.98, 0.15), (16.35, 0.41, 0.105), (18.14, 3.16, 0.17), (10.1, 5.08, 0.17)):
        h.pot(x, y, z - 0.004, q)
