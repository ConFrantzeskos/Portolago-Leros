"""What stands in a classroom of the elementary school: benches for two, copybooks, pens and ink, the blackboard, the abacus.

Sources
* The room itself, its windows and its use: the school's sheets (school.py).
* The bench for two with a sloping top, lids, a seat fixed to the frame and a white inkwell let into the flat strip is the ordinary school bench of Italy
  between the wars. So are the black copybook with red edges, and the page of "aste", the rows of slanting strokes with which every child began to write.
* No photograph of the inside of this school in the 1930s is known.
Inferred: every object here, its colour and its place. No portrait, slogan or emblem hangs on a wall.

Each function returns one object, standing on z = 0. They are set down with arredi.Room: a pupil sits at +y and looks towards -y.
"""
from math import cos, pi, radians, sin
import random

import numpy as np

import arredi
import kit
import life
import materials as M
from life import Kit, pick
from shapely.geometry import Point, box

WIDE, SLOPE = 1.16, radians(9.5)
EDGE = 0.655                                    # height of the top at the pupil's edge


def beech(upright=False, way="x"):
    return pick("School beech " + ("upright" if upright else way), lambda f: M.timber(f, "a87b4c", 0.40, 0.0, upright, None if upright else way))


def ebonised(name="School black top"):
    """Black varnish on beech, worn through to the wood where forearms lie, scratched by nibs and compasses."""
    def make(full):
        t = M.Tree(full)
        at = t.place()
        wide, fine, grain = t.noise(at, 5.5, 6, 0.68), t.noise(at, 90, 4, 0.7), t.add("ShaderNodeTexNoise")
        stretch = t.add("ShaderNodeMapping")
        stretch.inputs["Scale"].default_value = (6, 260, 260)
        t.link(at, stretch.inputs[0])
        t.link(stretch, grain.inputs["Vector"])
        grain.inputs["Detail"].default_value = 3
        thin = t.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        t.links.new(grain.outputs[0], thin.inputs[0])
        t.links.new(wide.outputs[0], thin.inputs[2])
        thin.inputs[1].default_value = 0.30
        # Wear belongs to the pupil's edge, where cuffs and forearms go to and fro, and thins out up the slope.
        away, edge, all_ = t.add("ShaderNodeSeparateXYZ"), t.add("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"), t.add("ShaderNodeMath", operation="ADD")
        t.link(at, away.inputs[0])
        t.links.new(away.outputs[1], edge.inputs[0])
        for i, v in enumerate((-0.115, 0.004, 0.0, 0.30)):
            edge.inputs[i + 1].default_value = v
        t.links.new(thin.outputs[0], all_.inputs[0])
        t.links.new(edge.outputs[0], all_.inputs[1])
        worn = t.ramp(all_.outputs[0], 0.86, 1.06)
        s = t.shader(None, 0.3)
        black = t.mix(M.srgb("191613"), M.srgb("26211c"), fine.outputs[0])
        wood = t.mix(M.srgb("4b3827"), M.srgb("7a5f43"), grain.outputs[0])
        t.links.new(t.mix(black, wood, worn), s.inputs["Base Color"])
        t.links.new(t.mix((0.285,) * 3 + (1,), (0.48,) * 3 + (1,), t.ramp(thin.outputs[0], 0.55, 0.80)), s.inputs["Roughness"])
        t.link(t.bump(thin.outputs[0], 0.16, 0.0006), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


def lie(y, x=0.0, up=0.0):
    """A point on the sloping top: y is the way up the slope from the pupil's edge, in metres."""
    return (x, -y * cos(SLOPE) - up * -sin(SLOPE), EDGE + y * sin(SLOPE) + up * cos(SLOPE))


def plank(k, x0, x1, y0, y1, thick, look, r=0.0035, up=0.0, holes=()):
    """A board lying in the slope, with softened edges: y0 to y1 up the slope, its face `up` above the top's plane. holes: (x, y, radius) bored right through."""
    n = 5
    a = np.linspace(0, pi / 2, n)
    sec = [(y0 + r - r * sin(q), up - r + r * cos(q)) for q in a] + [(y0, up - thick)] + [(y1, up - thick)] + [(y1 - r + r * cos(q), up - r + r * sin(q)) for q in a]
    left, right = [lie(y, x0, z) for y, z in sec], [lie(y, x1, z) for y, z in sec]
    m = len(sec)
    k.add(left + right, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m) if not holes or i not in (n, m - 1)] + [tuple(range(m))[::-1], tuple(range(m, 2 * m))], look)
    if holes:
        whole = box(x0, y0 + r, x1, y1 - r)
        for a, b, q in holes:
            whole = whole.difference(Point(a, b).buffer(q, 20))
        for z, turned in ((up, False), (up - thick, True)):
            tris = kit.triangles(whole if not turned else whole.union(box(x0, y0, x1, y0 + r)).union(box(x0, y1 - r, x1, y1)))
            for t in tris:                                       # x and the way up the slope make a left-handed pair on this top
                k.add([lie(b, a, z) for a, b in t], [(0, 1, 2) if turned else (0, 2, 1)], look)


def bench():
    """A bench for two: the sloping top with its two lids, inkwells and groove for pens, the seat and its back, all on two plank ends."""
    k = Kit()
    wood, up, black = beech(), beech(True), ebonised()
    china, ink = pick("School china", lambda f: M.paint(f, "f1eee4", 0.12)), pick("School ink dried", lambda f: M.paint(f, "0d1122", 0.55))
    wet = pick("School ink", lambda f: M.paint(f, "0d1226", 0.06))
    iron = life.iron("School iron", "26282a", 0.08)
    for x in (-WIDE / 2 + 0.035, WIDE / 2 - 0.035):
        k.box(x - 0.024, x + 0.024, -0.40, 0.47, 0.0, 0.055, beech(way="y"), 0.006)                                             # a runner on the floor
        k.slab([(-0.345, 0.05), (-0.055, 0.05), (-0.055, 0.20), (-0.020, 0.44), (-0.004, EDGE - 0.018), (-0.395, EDGE - 0.018 + 0.391 * sin(SLOPE)), (-0.395, 0.44), (-0.345, 0.24)], x - 0.013, x + 0.013, up, 0)
        k.slab([(0.175, 0.05), (0.355, 0.05), (0.345, 0.20), (0.395, 0.375), (0.115, 0.375), (0.185, 0.20)], x - 0.013, x + 0.013, up, 0)
        k.slab([(0.385, 0.05), (0.425, 0.05), (0.490, 0.775), (0.456, 0.780), (0.395, 0.38)], x - 0.014, x + 0.014, up, 0)
        for y, z in ((-0.36, 0.028), (0.43, 0.028)):
            k.turned([(0.0075, 0), (0.0068, 0.003), (0, 0.0045)], iron, (x + (0.024 if x > 0 else -0.024), y, z), (1 if x > 0 else -1, 0, 0), 14)
    # The top: a flat strip along the far edge, two lids below it, a thin lip where the pen is stopped.
    half, far = WIDE / 2 + 0.012, 0.400
    plank(k, -half, half, 0.292, 0.3125, 0.020, black)
    plank(k, -half, half, 0.3265, far, 0.020, black, holes=[(x, 0.363, 0.0185) for x in (-0.300, 0.300)])
    plank(k, -half, half, 0.3100, 0.3290, 0.0165, black, 0.0005, -0.0052)                                             # the floor of the groove
    for x0, x1 in ((-half, -0.0020), (0.0020, half)):
        plank(k, x0, x1, 0.0, 0.2895, 0.018, black, 0.0055)
        for h in (0.13, 0.42):
            x = x0 + h if x0 < -0.1 else x1 - h
            a, b = lie(0.2935, x - 0.030, 0.0022), lie(0.2935, x + 0.030, 0.0022)
            k.tube([a, b], 0.0032, iron, 12)
            plank(k, x - 0.024, x + 0.024, 0.268, 0.2915, 0.001, iron, 0.0004, 0.0009)
            for s in (-0.018, 0.018):
                k.turned([(0.0030, 0), (0.0026, 0.0009), (0, 0.0011)], iron, lie(0.2755, x + s, 0.0008), (0, -sin(-SLOPE), cos(SLOPE)), 12)
    for x in (-0.300, 0.300):                                                                                        # inkwells
        c, n = lie(0.363, x, 0.0), (0, sin(SLOPE), cos(SLOPE))
        k.turned([(0, -0.0310), (0.0130, -0.0300), (0.0146, -0.0270), (0.0150, 0.0002), (0.0160, 0.0024), (0.0185, 0.0036), (0.0215, 0.0034), (0.0236, 0.0021), (0.0240, 0.0002), (0.0184, -0.0002), (0.0178, -0.0300), (0.0150, -0.0335), (0, -0.0335)], china, c, n, 48)
        k.turned([(0, -0.0088), (0.0120, -0.0088), (0.0143, -0.0086), (0.01486, -0.0080), (0.01490, -0.0062)], wet, c, n, 48)      # blue-black ink, drawn up a little at the wall
        k.turned([(0.01488, -0.0064), (0.01494, -0.0030), (0.01494, -0.0028)], ink, c, n, 48)                         # and the ring it has left above itself
    # The box under the lids, open at the front of each place, and the rail that ties the ends together.
    k.box(-WIDE / 2 + 0.045, WIDE / 2 - 0.045, -0.385, -0.020, 0.520, 0.532, wood, 0.002)
    k.box(-WIDE / 2 + 0.045, WIDE / 2 - 0.045, -0.392, -0.378, 0.520, EDGE + 0.040, wood, 0.002)
    k.box(-0.008, 0.008, -0.385, -0.030, 0.532, EDGE - 0.020, wood, 0.002)
    k.box(-WIDE / 2 + 0.045, WIDE / 2 - 0.045, -0.026, -0.012, 0.520, 0.560, wood, 0.002)
    k.box(-WIDE / 2 + 0.045, WIDE / 2 - 0.045, -0.30, -0.235, 0.110, 0.130, wood, 0.005)
    # Seat and back.
    for y0, y1, z in ((0.110, 0.200, 0.392), (0.206, 0.296, 0.388), (0.302, 0.392, 0.390)):
        k.box(-WIDE / 2, WIDE / 2, y0, y1, z - 0.018, z, wood, 0.006)
    for z0, y in ((0.545, 0.450), (0.680, 0.4615)):
        k.box(-WIDE / 2, WIDE / 2, y - 0.011, y + 0.009, z0, z0 + 0.085, wood, 0.007)
    return k.object("Classroom • Bench", 32)


def on_top(k, x, y, turn, up=0.0):
    """Move a kit made flat, z up, on to the sloping top, its middle at x and y up the slope."""
    c, s = cos(turn), sin(turn)

    def move(v):
        a, b = v[:, 0] * c - v[:, 1] * s + x, v[:, 0] * s + v[:, 1] * c + y
        return np.stack([a, -b * cos(SLOPE) + (v[:, 2] + up) * sin(SLOPE), EDGE + b * sin(SLOPE) + (v[:, 2] + up) * cos(SLOPE)], 1) * [-1, 1, 1] + [0, 0, 0]
    return move


def leaf(k, x0, x1, half, rise, paper, sag=0.0):
    """One side of an open copybook: the leaves climb from the sewn middle and fall to the edge."""
    u = np.linspace(0, 1, 26)
    z = rise * (np.sin(np.minimum(u / 0.16, 1) * pi / 2)) * (1 - 0.45 * u) + 0.0012 + sag * u ** 3
    x = x0 + (x1 - x0) * u
    v = np.linspace(-half, half, 5)
    grid = [[(a, b, c + 0.0004 * sin(9 * b + 5 * a)) for b in v] for a, c in zip(x, z)]
    k.grid(grid, paper, flip=x1 > x0)
    k.grid([[(a, b, max(0.0006, c * t)) for a, c in zip(x, z)] for b, t in ((-half, 1), (-half, 0))], paper, flip=x1 < x0)
    k.grid([[(a, b, max(0.0006, c * t)) for a, c in zip(x, z)] for b, t in ((half, 0), (half, 1))], paper, flip=x1 < x0)
    k.grid([[(x1, b, z[-1] * t + 0.0006 * (1 - t)) for b in v] for t in (1, 0)], pick("Copybook red edge", lambda f: M.paint(f, "9c2f28", 0.6)), flip=x1 < x0)
    return lambda a: float(np.interp((a - x0) / (x1 - x0), u, z))


def strokes(k, x0, x1, top, bottom, high, ink, line, r, rows, begun=1.0, pitch=0.0072):
    """Ruled lines, and on them the rows of slanting strokes, each a little different, the last row stopped half way."""
    step = (top - bottom) / rows
    n = 24
    for i in range(rows + 1):
        y = top - step * i
        a = np.linspace(x0, x1, n)
        k.grid([[(x, y - 0.00009, high(x) + 0.00010 + 0.0004 * sin(9 * y + 5 * x)) for x in a], [(x, y + 0.00009, high(x) + 0.00010 + 0.0004 * sin(9 * y + 5 * x)) for x in a]], line)
    for i in range(rows):
        y = top - step * (i + 0.86)
        count = int((x1 - x0 - 0.012) / pitch)
        if i >= rows * begun:
            break
        if i + 1 >= rows * begun:
            count = int(count * 0.55)
        for j in range(count):
            x = min(x0, x1) + 0.007 + pitch * j + r.uniform(-0.0006, 0.0006)
            tall, lean = step * r.uniform(0.60, 0.72), step * r.uniform(0.26, 0.36)
            t = np.linspace(0, 1, 6)
            wide = np.interp(t, (0, 0.12, 0.6, 1), (0.00020, 0.00034, 0.00042, 0.00026)) * r.uniform(0.85, 1.2)
            bend = lean * t + 0.0004 * np.sin(pi * t) * r.uniform(-1, 1)
            hx, hy = x + bend, y + tall * t
            hz = np.array([high(a) + 0.00016 + 0.0004 * sin(9 * b + 5 * a) for a, b in zip(hx, hy)])
            k.grid(np.stack([np.stack([hx - wide, hy, hz], 1), np.stack([hx + wide, hy, hz], 1)]), ink)


def pen(k, tip, way, tilt=0.03, dark=True):
    """A dip pen: a turned holder, a tin ferrule and a steel nib with ink on it. tip is the nib's point, way its bearing towards the holder's end."""
    d = np.array((cos(way) * cos(tilt), sin(way) * cos(tilt), sin(tilt)))
    a = np.array(tip) + (0, 0, 0.0012)
    wood = pick("Pen holder red", lambda f: M.paint(f, "7d2a22", 0.28)) if dark else pick("Pen holder black", lambda f: M.paint(f, "1b1a19", 0.28))
    steel, tin = life.metal("Pen nib", "8f9094", 0.25, 0.2), life.metal("Pen ferrule", "c9c6bd", 0.22, 0.15)
    k.turned([(0.0036, 0.036), (0.0040, 0.060), (0.0043, 0.095), (0.0037, 0.150), (0.0026, 0.190), (0.0016, 0.199), (0, 0.200)], wood, a, d, 20)
    k.turned([(0.0030, 0.024), (0.0037, 0.026), (0.0039, 0.040), (0.0037, 0.0415)], tin, a, d, 20)
    k.turned([(0.0002, 0.0), (0.0009, 0.006), (0.0021, 0.013), (0.0027, 0.021), (0.0028, 0.027)], steel, a, d, 14)
    k.turned([(0.00028, -0.0002), (0.0011, 0.006), (0.0018, 0.0105)], pick("School ink", lambda f: M.paint(f, "0d1226", 0.06)), a, d, 12)


def copybook(seed=1, begun=0.62):
    """An open copybook on the slope, a page of strokes written and the next begun, the pen laid down on it. Made for the place on a pupil's right."""
    r = random.Random(seed)
    flat = Kit()
    paper, ink, line = pick("Copybook paper", lambda f: M.paper(f, "efe8d6")), pick("Copybook ink", lambda f: M.paint(f, "1c2140", 0.45)), pick("Copybook ruling", lambda f: M.paint(f, "9fb4c6", 0.7))
    cover = pick("Copybook cover", lambda f: life_cover(f))
    half, wide = 0.1025, 0.150
    flat.box(-wide - 0.002, wide + 0.002, -half - 0.0015, half + 0.0015, 0.0, 0.0011, cover, 0.0004)
    left, right = leaf(flat, 0.0, -wide, half, 0.0034, paper), leaf(flat, 0.0, wide, half, 0.0040, paper, 0.0022)
    if seed == 1:
        strokes(flat, -wide + 0.010, -0.012, half - 0.018, -half + 0.012, left, ink, line, r, 11)
        strokes(flat, 0.012, wide - 0.010, half - 0.018, -half + 0.012, right, ink, line, r, 11, begun)
    else:                                                        # those who have done with strokes write out words, one to a line, over and over
        import lettera
        words = (("la vela", "il mare", "la riva"), ("una rosa", "il pane", "la luna"))[seed % 2]
        step, bright = (2 * half - 0.030) / 11, pick("Copybook ink", lambda f: M.paint(f, "1c2140", 0.45))
        n = 0
        for x0, x1, high, share in ((-wide + 0.010, -0.012, left, 1.0), (0.012, wide - 0.010, right, begun)):
            strokes(flat, x0, x1, half - 0.018, -half + 0.012, high, ink, line, r, 11, 0.0)
            for i in range(int(11 * share)):
                y, x = half - 0.018 - step * (i + 0.80), x0 + 0.004
                over = lambda a, b, high=high: np.array([high(q) for q in a]) + 0.0004 * np.sin(9 * b + 5 * a)
                while x < x1 - 0.030:
                    lettera.write(flat, words[n // 4 % 3], x, x1, y, over, r, bright, 0.0052 * r.uniform(0.94, 1.06))
                    x += 0.037 + r.uniform(-0.002, 0.003)
                n += 1
    # The pen has rolled into the fold, the one place on a slope where it stays.
    pen(flat, (0.0006, 0.096, 0.0047), radians(-90.6), 0.0)
    k = Kit()
    k.join(flat, on_top(k, 0.0, 0.150, radians(7 * r.uniform(-1, 1))))
    return k.object("Classroom • Copybook open", 40)


def life_cover(name):
    """Black pebbled paper boards, grey at the corners."""
    t = M.Tree(name)
    at = t.place()
    cell, soft = t.add("ShaderNodeTexVoronoi", feature="F1"), t.noise(at, 14, 5, 0.65)
    t.link(at, cell.inputs["Vector"])
    cell.inputs["Scale"].default_value = 1500
    s = t.shader(None, 0.5)
    t.links.new(t.mix(M.srgb("151414"), M.srgb("2b2927"), t.ramp(soft.outputs[0], 0.4, 0.75)), s.inputs["Base Color"])
    t.link(t.bump(cell.outputs["Distance"], 0.35, 0.0003), s.inputs["Normal"])
    return t.mat


def closed(seed=1, books=2):
    """Closed copybooks, one on another, black with red edges and a white label with a blue border. Beside them a pencil."""
    r = random.Random(seed)
    k = Kit()
    cover, red = pick("Copybook cover", life_cover), pick("Copybook red edge", lambda f: M.paint(f, "9c2f28", 0.6))
    white, blue = pick("Copybook label", lambda f: M.plaster(f, "ece6d6", 0.8, 0.1, 0)), pick("Copybook label line", lambda f: M.paint(f, "3a4c7a", 0.6))
    for i in range(books):
        f = Kit()
        z = 0.0058 * i
        f.box(-0.0745, 0.0750, -0.1010, 0.1010, z + 0.0007, z + 0.0050, red, 0.0005)
        for a in (z, z + 0.0050):
            f.box(-0.0765, 0.0765, -0.1025, 0.1025, a, a + 0.0008, cover, 0.0003)
        f.box(-0.0775, -0.0745, -0.1025, 0.1025, z, z + 0.0058, cover, 0.0012)
        f.box(-0.036, 0.036, 0.018, 0.066, z + 0.0058, z + 0.0060, white)
        for a, b, c, d in ((-0.033, 0.033, 0.0625, 0.0631), (-0.033, 0.033, 0.0209, 0.0215), (-0.033, -0.0324, 0.021, 0.063), (0.0324, 0.033, 0.021, 0.063), (-0.025, 0.025, 0.046, 0.0463), (-0.025, 0.025, 0.036, 0.0363)):
            f.box(a, b, c, d, z + 0.0060, z + 0.00606, blue)
        k.join(f, on_top(k, r.uniform(-0.006, 0.006), 0.150 + r.uniform(-0.005, 0.005), r.uniform(-0.10, 0.10)))
    f = Kit()
    f.turned([(0, 0), (0.0009, 0.002), (0.0036, 0.018), (0.0037, 0.0185), (0.0037, 0.150), (0, 0.150)], pick("School pencil", lambda n: M.paint(n, "2f5a46", 0.3)), (0.092, 0.075, 0.0038), (0.06, 1, 0), 6)
    k.join(f, on_top(k, 0.0, 0.0, 0.0))
    return k.object("Classroom • Copybooks", 34)


def pens():
    """A pen lying in the groove of the bench."""
    f, k = Kit(), Kit()
    pen(f, (-0.09, 0.3195, -0.0010), 0.0, 0.0, False)
    k.join(f, on_top(k, 0.0, 0.0, 0.0))
    return k.object("Classroom • Pen in the groove", 40)


def slate(name):
    """A painted board wiped with a dry cloth: grey arcs of old chalk, thickest where the hand turned."""
    t = M.Tree(name)
    at = t.place()
    turn = t.add("ShaderNodeMapping")
    turn.inputs["Rotation"].default_value = (0.5, 0.2, 0)
    turn.inputs["Scale"].default_value = (1.0, 1.0, 2.3)
    warp, stir = t.noise(at, 1.1, 3, 0.5), t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    t.link(warp, stir.inputs[0], "Color")
    stir.inputs[1].default_value = (0.60, 0.60, 0.60)
    t.link(at, stir.inputs[2])
    t.link(stir, turn.inputs[0])
    long, cloud, fine = t.noise(turn, 1.5, 3, 0.45), t.noise(at, 1.3, 3, 0.5), t.noise(at, 240, 3, 0.6)
    s = t.shader(None, 0.72)
    base = t.mix(M.srgb("1f2826"), M.srgb("2a3431"), cloud.outputs[0])
    dust = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.links.new(t.ramp(long.outputs[0], 0.36, 0.80), dust.inputs[0])
    t.links.new(t.ramp(cloud.outputs[0], 0.25, 0.80), dust.inputs[1])
    t.links.new(t.mix(base, M.srgb("49534f"), dust.outputs[0]), s.inputs["Base Color"])
    t.link(t.bump(fine.outputs[0], 0.12, 0.0003), s.inputs["Normal"])
    return t.mat


VOWELS = {                                      # the five vowels as a teacher writes them, joined strokes of a hand that leans
    "a": [(0.62, 0.86), (0.40, 1.00), (0.14, 0.80), (0.05, 0.42), (0.20, 0.06), (0.44, 0.10), (0.64, 0.46), (0.74, 0.96), (0.66, 0.36), (0.70, 0.06), (0.86, 0.06), (1.06, 0.34)],
    "e": [(-0.05, 0.20), (0.20, 0.38), (0.52, 0.66), (0.54, 0.92), (0.36, 1.00), (0.16, 0.78), (0.10, 0.38), (0.24, 0.04), (0.50, 0.06), (0.78, 0.34)],
    "i": [(-0.02, 0.28), (0.20, 0.96), (0.12, 0.36), (0.16, 0.05), (0.32, 0.05), (0.50, 0.30)],
    "o": [(0.52, 0.92), (0.30, 1.00), (0.08, 0.66), (0.10, 0.22), (0.32, 0.00), (0.58, 0.24), (0.64, 0.66), (0.50, 0.94), (0.42, 0.80), (0.62, 0.72), (0.90, 0.84)],
    "u": [(-0.02, 0.30), (0.20, 0.96), (0.12, 0.40), (0.16, 0.06), (0.38, 0.06), (0.60, 0.46), (0.74, 0.98), (0.66, 0.36), (0.70, 0.06), (0.86, 0.06), (1.06, 0.34)],
}


def spline(points, n=10):
    p = np.array([points[0]] + list(points) + [points[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def chalk(name="School chalk line"):
    """Chalk drawn over a rough board: it catches only on the grain."""
    def make(full):
        t = M.Tree(full)
        fine = t.noise(t.place(), 420, 3, 0.7)
        s, clear, both = t.shader(M.srgb("dfe0d8"), 0.95), t.add("ShaderNodeBsdfTransparent"), t.add("ShaderNodeMixShader")
        t.links.new(t.ramp(fine.outputs[0], 0.40, 0.56), both.inputs[0])
        t.link(clear, both.inputs[1])
        t.link(s, both.inputs[2])
        t.links.new(both.outputs[0], t.out.inputs[0])
        return t.mat
    return pick(name, make)


def blackboard(wide=3.10, high=1.12, foot=0.80):
    """The board on its wall, at y = 0, with the class towards -y: a beech frame, a ledge with chalk and a cloth, rows of strokes and the five vowels."""
    k = Kit()
    wood = beech()
    k.box(-wide / 2, wide / 2, -0.030, -0.004, foot, foot + high, pick("School board", slate))
    for z0, z1 in ((foot - 0.058, foot + 0.004), (foot + high - 0.004, foot + high + 0.058)):
        k.box(-wide / 2 - 0.058, wide / 2 + 0.058, -0.044, -0.002, z0, z1, wood, 0.005)
    for x in (-wide / 2 - 0.027, wide / 2 + 0.027):
        k.box(x - 0.031, x + 0.031, -0.0435, -0.002, foot - 0.050, foot + high + 0.050, beech(True), 0.005)
    k.box(-wide / 2, wide / 2, -0.115, -0.040, foot - 0.062, foot - 0.046, wood, 0.004)
    k.box(-wide / 2, wide / 2, -0.120, -0.109, foot - 0.062, foot - 0.032, wood, 0.003)
    white = pick("School chalk", lambda f: M.plaster(f, "eeece4", 0.95, 0.2, 0))
    r = random.Random(4)
    for x, turn, long in ((-0.62, 0.3, 0.071), (-0.50, -0.2, 0.046), (0.66, 0.12, 0.030), (0.71, 1.0, 0.058)):
        k.turned([(0, 0), (0.0044, 0.0006), (0.0050, 0.003), (0.0046, long - 0.001), (0, long)], white, (x, -0.080 - 0.012 * turn, foot - 0.041), (cos(turn), 0.35 * sin(turn), 0), 18)
    cloth = Kit()
    u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 22), indexing="ij")
    cloth.grid(np.stack([0.17 * (u - 0.5) + 0.012 * np.sin(6 * v), 0.056 * (v - 0.5) + 0.004 * np.sin(8 * u), 0.012 + 0.010 * np.sin(9 * u + 3 * v) * np.sin(7 * v + 1) + 0.006 * np.sin(17 * u)], -1), pick("School cloth", lambda f: M.plaster(f, "a9a08d", 0.95, 0.6, 0)))
    k.join(cloth, lambda a: a + [0.24, -0.077, foot - 0.044])
    line = chalk()
    face = -0.0306
    size, x = 0.150, -wide / 2 + 0.30
    for c in "aeiou":
        p = spline(VOWELS[c], 8) * size
        k.tube(np.stack([x + p[:, 0] + 0.30 * p[:, 1], np.full(len(p), face), foot + 0.72 + p[:, 1]], 1), 0.0030, line, 6, flat=0.25, up=(0, 1, 0))
        if c == "i":
            q = np.array((x + 0.30 * size + 0.075, face, foot + 0.72 + size * 1.42))
            k.tube([q, q + (0.004, 0, -0.005)], 0.0040, line, 6)
        x += 0.265
    for z in (0.72, 0.72 + size, 0.40, 0.52, 0.20, 0.32):
        a = np.linspace(-wide / 2 + 0.22, wide / 2 - 0.60 if z > 0.6 else wide / 2 - 0.24, 30)
        k.tube(np.stack([a, np.full(30, face), foot + z + 0.0015 * np.sin(5 * a)], 1), 0.0011, line, 4, flat=0.3, up=(0, 1, 0))
    for z, count in ((0.40, 26), (0.20, 15)):
        for j in range(count):
            a = -wide / 2 + 0.30 + 0.092 * j + r.uniform(-0.006, 0.006)
            k.tube([(a, face, foot + z + 0.003), (a + 0.020 + r.uniform(-0.002, 0.002), face, foot + z + 0.06), (a + 0.040 + r.uniform(-0.004, 0.004), face, foot + z + 0.116 + r.uniform(-0.006, 0.006))], 0.0029, line, 6, flat=0.25, up=(0, 1, 0))
    return k.object("Classroom • Blackboard", 38)


def abacus():
    """The abacus on its stand: ten wires of ten wooden beads, some already moved across."""
    k = Kit()
    wood, up, wire = beech(), beech(True), life.metal("School wire", "9c9a94", 0.32, 0.2)
    wide, low, high = 0.84, 0.70, 1.42
    for x in (-wide / 2, wide / 2):
        k.box(x - 0.019, x + 0.019, -0.014, 0.014, 0.045, high + 0.03, up, 0.004)
        k.box(x - 0.024, x + 0.024, -0.21, 0.21, 0.0, 0.048, beech(way="y"), 0.008)
    for z in (low - 0.045, high):
        k.box(-wide / 2 + 0.018, wide / 2 - 0.018, -0.013, 0.013, z, z + 0.040, wood, 0.004)
    k.box(-wide / 2 + 0.018, wide / 2 - 0.018, -0.012, 0.012, 0.20, 0.245, wood, 0.004)
    tones = [pick("Bead " + n, lambda f, h=h: M.paint(f, h, 0.24)) for n, h in (("red", "a5332a"), ("yellow", "d6a63a"), ("green", "3f6b4d"), ("blue", "355a86"), ("white", "e6dfcd"))]
    bead = [(0.0046, -0.0205), (0.0115, -0.0200), (0.0200, -0.0140), (0.0236, -0.0050), (0.0236, 0.0050), (0.0200, 0.0140), (0.0115, 0.0200), (0.0046, 0.0205)]
    r = random.Random(7)
    for i in range(10):
        z = low + 0.032 + 0.068 * i
        k.tube([(-wide / 2, 0, z), (wide / 2, 0, z)], 0.0026, wire, 8)
        moved = (0, 0, 3, 0, 10, 0, 6, 0, 1, 0)[i]
        for j in range(10):
            x = -wide / 2 + 0.042 + 0.0416 * j + (0.0 if j < 10 - moved else wide - 0.084 - 0.0416 * 9) + (0.004 * r.random() if j == 9 - moved else 0)
            k.turned(bead, tones[i % 5], (x, 0, z), (1, 0, 0), 24)
    return k.object("Classroom • Abacus", 40)


def cross():
    """The small wooden cross that hung in every classroom."""
    k = Kit()
    wood = pick("School cross", lambda f: M.paint(f, "3a2618", 0.4))
    k.box(-0.011, 0.011, -0.017, -0.002, 0, 0.30, wood, 0.002)
    k.box(-0.083, 0.083, -0.018, -0.003, 0.188, 0.210, wood, 0.002)
    return k.object("Classroom • Cross", 34)


def flex(line):
    """The lamp's cable, two wires twisted in brown cotton, and the round socket on the wall it goes to."""
    k = Kit()
    p = spline([np.array(q) for q in line], 9)
    k.tube(p, 0.0030, life.dull("Cotton flex", "5b4632", 0.9, 0.3), 10)
    return k.object("Classroom • Flex", 40)


def dais(wide=2.20, deep=1.35, high=0.16):
    k = Kit()
    wood = pick("School platform", lambda f: M.timber(f, "8d6a45", 0.55, 0.3, way="x"))
    n = 9
    for i in range(n):
        a = -deep / 2 + deep * i / n
        k.box(-wide / 2 - 0.012, wide / 2 + 0.012, a + 0.0012, a + deep / n - 0.0012, high - 0.024, high, wood, 0.003)
    k.box(-wide / 2, wide / 2, -deep / 2 + 0.006, deep / 2 - 0.006, 0.0, high - 0.023, wood, 0.002)
    return k.object("Classroom • Platform", 34)


def classroom(group, level, board, seats, turn=-90, seed=0):
    """Fit out one room. board: the middle of the blackboard on its wall; seats: the middle of each bench. turn: the way the class looks."""
    room = arredi.Room(group, level)
    a = radians(turn)
    fore, side = np.array((sin(a), -cos(a))), np.array((cos(a), sin(a)))                    # towards the board, and to a pupil's left
    at = lambda f, s: tuple(np.array(board) - fore * f + side * s)
    room(blackboard, *board, turn + 180)
    room(cross, *board, turn + 180, 2.16)
    room(dais, *at(0.98, 0.35), turn)
    room(arredi.desk, *at(1.20, 0.45), turn + 180, 0.16, 1.30)
    room(arredi.desk_lamp, *at(1.10, 0.93), turn + 140, 0.16 + 0.7545)
    room(flex, 0, 0, 0, 0.0, tuple((*at(f, s), z) for f, s, z in ((1.06, 0.985, 0.9225), (1.02, 1.040, 0.9185), (0.99, 1.085, 0.9195), (0.98, 1.118, 0.905), (0.985, 1.128, 0.80), (0.965, 1.124, 0.55), (0.95, 1.135, 0.30), (0.93, 1.150, 0.185), (0.86, 1.165, 0.1645), (0.60, 1.145, 0.1645), (0.35, 1.175, 0.1645), (0.306, 1.18, 0.150), (0.300, 1.18, 0.02), (0.22, 1.19, 0.0045), (0.02, 1.18, 0.0045), (0.008, 1.18, 0.03), (0.007, 1.18, 0.24))))
    room(abacus, *at(0.72, -1.62), turn + 158)
    for n, (x, y) in enumerate(seats):
        room(bench, x, y, turn)
        for q in (-1, 1):
            s = 0.300 * q
            px, py = x + side[0] * s, y + side[1] * s
            if (n * 2 + (q > 0)) % 5 not in (1, 3):
                room(copybook, px, py, turn, 0.0, 1 + (n * 2 + q + seed) % 3, (0.62, 0.35, 0.85)[(n + q) % 3])
            else:
                room(closed, px, py, turn, 0.0, 1 + n % 2, 1 + n % 2)
                room(pens, px, py, turn)
    return room


# The refectory ------------------------------------------------------------------------

def ware(name, hexa, chipped=0.0):
    """Vitreous enamel on pressed steel: glassy, with a slight ripple, and dark steel where a knock has taken a chip off the rim."""
    def make(full):
        t = M.Tree(full)
        at = t.place()
        s = t.shader(None, 0.10)
        chip, near = t.noise(at, 62, 2, 0.4), t.noise(at, 9, 2, 0.5)
        hole = t.add("ShaderNodeMath", operation="MULTIPLY", use_clamp=True)
        t.link(t.ramp(chip.outputs[0], 0.665, 0.675), hole.inputs[0])
        hole.inputs[1].default_value = chipped
        t.links.new(t.mix(M.srgb(hexa), M.srgb("1d1b1a"), hole.outputs[0]), s.inputs["Base Color"])
        t.links.new(t.mix((0.10,) * 3 + (1,), (0.24,) * 3 + (1,), hole.outputs[0]), s.inputs["Roughness"])
        t.link(t.bump(near.outputs[0], 0.10, 0.0012), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


BOWL = [(0.0001, 0.0040), (0.030, 0.0040), (0.0335, 0.0), (0.0360, 0.0), (0.0365, 0.0050), (0.050, 0.0095), (0.066, 0.0230), (0.0765, 0.0420), (0.0815, 0.0560)]


def bowl(st, x, y, z):
    """A white enamelled soup bowl, 17 cm across, with a blue rim."""
    inside = [(r - 0.0014, h + 0.0009) for r, h in BOWL[::-1] if r > 0.037] + [(0.030, 0.0058), (0.0001, 0.0054)]
    st.turned(x, y, z, BOWL + inside, "enamel", 1, 56)
    st.turned(x, y, z, [(0.0812, 0.0552), (0.0850, 0.0566), (0.0866, 0.0578), (0.0866, 0.0592), (0.0852, 0.0598), (0.0820, 0.0586), (0.0798, 0.0568)], "rim", 1, 56)


def jug(st, x, y, z, turn):
    """An enamelled water jug of two litres, its lip drawn out by hand on one side."""
    prof = [(0.0001, 0.003), (0.058, 0.003), (0.0605, 0.0), (0.0635, 0.002), (0.070, 0.020), (0.0745, 0.050), (0.0725, 0.090), (0.0630, 0.130), (0.0515, 0.165), (0.0470, 0.185), (0.0490, 0.205), (0.0560, 0.226)]
    n = 64
    q = np.arange(n) * 2 * pi / n
    lip = np.exp(-(((q + pi) % (2 * pi) - pi) / 0.42) ** 2)
    fine = np.linspace(0, len(prof) - 1, 60)
    rr, hh = (np.interp(fine, range(len(prof)), [p[i] for p in prof]) for i in (0, 1))
    for _ in range(2):
        rr[6:-1], hh[6:-1] = (rr[5:-2] + 2 * rr[6:-1] + rr[7:]) / 4, (hh[5:-2] + 2 * hh[6:-1] + hh[7:]) / 4
    with st.at(x, y, turn):
        def skin(inset, mat, rows):
            v = []
            for r, h in rows:
                pull = max(0.0, (h - 0.190) / 0.036) ** 1.6
                rad = (r - inset) * (1 + 0.40 * pull * lip - 0.05 * pull * np.exp(-((np.abs((q + pi) % (2 * pi) - pi) - 0.95) / 0.35) ** 2))
                v.append(np.column_stack([rad * np.cos(q), rad * np.sin(q), z + h + 0.012 * pull * lip]))
            m = len(rows)
            st.add(np.concatenate(v), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], mat, True)
        rows = list(zip(rr, hh))
        skin(0.0, "enamel", rows)
        skin(0.0014, "enamel", [(max(r, 0.0016), h + (0.0014 if h < 0.01 else 0)) for r, h in rows[::-1]])
        skin(-0.0010, "rim", [(rows[-1][0], 0.2215), (rows[-1][0] + 0.0012, 0.2245), (rows[-1][0] + 0.0012, 0.2275), (rows[-1][0], 0.2285), (rows[-1][0] - 0.0030, 0.2262)])
        st.rod([(-0.0480, 0, z + 0.205), (-0.075, 0, z + 0.218), (-0.108, 0, z + 0.196), (-0.114, 0, z + 0.140), (-0.094, 0, z + 0.088), (-0.0725, 0, z + 0.066)], (0.0062, 0.0070, 0.0074, 0.0074, 0.0068, 0.0058), "rim", 14)


def refectory(group, level, a, b, seed=4):
    """A long table laid for soup, from a to b along x at one y, with a bench on either side: enamelled bowls, spoons, tumblers, a small loaf at each place, water."""
    import bar
    import shops
    st = shops.Store((0, 0, level), (1, 0, 0), (0, 1, 0))
    r = random.Random(seed)
    (x0, y), (x1, _) = a, b
    top, half = 0.740, 0.390
    # Table: five planks with a hair of daylight between them, legs of 7 cm, rails under the top and one low stretcher.
    each = 2 * half / 5
    for i in range(5):
        st.soft(x0, x1, y - half + each * i + 0.0010, y - half + each * (i + 1) - 0.0010, top - 0.032 - r.random() * 0.0008, top - r.random() * 0.0008, "beech", 0.0035)
    spans = np.linspace(x0 + 0.32, x1 - 0.32, 3)
    for x in spans:
        for q in (-1, 1):
            st.soft(x - 0.035, x + 0.035, y + q * 0.300 - 0.035, y + q * 0.300 + 0.035, 0.0, top - 0.033, "upright", 0.004)
        st.soft(x - 0.020, x + 0.020, y - 0.264, y + 0.264, 0.13, 0.19, "beech", 0.004)
        st.soft(x - 0.018, x + 0.018, y - 0.264, y + 0.264, top - 0.125, top - 0.034, "beech", 0.003)
    for q in (-1, 1):
        for u, w in zip(spans, spans[1:]):
            st.soft(u + 0.036, w - 0.036, y + q * 0.300 - 0.012, y + q * 0.300 + 0.012, top - 0.125, top - 0.034, "beech", 0.003)
    for u, w in zip(spans, spans[1:]):
        st.soft(u + 0.021, w - 0.021, y - 0.028, y + 0.028, 0.135, 0.185, "beech", 0.004)
    # Benches, one of them not quite pushed back.
    for q, off, lean in ((-1, 0.62, 0.0), (1, 0.66, 0.012)):
        with st.at((x0 + x1) / 2, y + q * off, lean):
            w = (x1 - x0) / 2 - 0.10
            for i in range(2):
                st.soft(-w, w, -0.140 + 0.142 * i, -0.002 + 0.142 * i, 0.425, 0.452, "beech", 0.005)
            for x in (-w + 0.30, 0.0, w - 0.30):
                for k in (-1, 1):
                    st.rod([(x, 0.085 * k, 0.424), (x, 0.130 * k, 0.0)], 0.020, "upright", 14)
                st.soft(x - 0.030, x + 0.030, -0.115, 0.115, 0.395, 0.4245, "beech", 0.003)
                st.rod([(x, -0.118, 0.13), (x, 0.118, 0.13)], 0.012, "upright", 10)
    # Six places to a side.
    n = int((x1 - x0 - 0.30) / 0.60)
    for i in range(n):
        for q in (-1, 1):
            cx, cy = x0 + 0.15 + (x1 - x0 - 0.30) * (i + 0.5) / n + r.uniform(-0.02, 0.02), y + q * 0.245 + r.uniform(-0.010, 0.010)
            bowl(st, cx, cy, top)
            hand = -q                                                       # the right hand of whoever sits there
            bar.spoon(st, cx + hand * 0.132, cy - q * 0.075, top + 0.0002, pi / 2 * q + r.uniform(-0.10, 0.10), 0.0, 0.108, 1.72, "tin")
            bar.tumbler(st, cx + hand * 0.115 + r.uniform(-0.01, 0.01), cy - q * 0.150, top)
            shops.loaf(st, cx - hand * 0.150 + r.uniform(-0.012, 0.012), cy - q * (0.040 + r.uniform(0, 0.03)), top, r.uniform(-0.6, 0.6), "small", bake="crust")
    for i, turn in ((1, 0.7), (3, 2.6), (5, 4.4)):
        if i < n:
            jug(st, x0 + 0.15 + (x1 - x0 - 0.30) * i / n, y + r.uniform(-0.03, 0.03), top, turn)
    mats = shops.paints()
    mats.update(beech=pick("Refectory beech", lambda f: M.timber(f, "c9ae86", 0.50, 0.0, way="x")), upright=pick("Refectory beech upright", lambda f: M.timber(f, "bf9f74", 0.50, 0.0, True)),
                enamel=ware("Refectory enamel", "f0ede4"), rim=ware("Refectory rim", "23407c", 1.0), crust=M.crust("Refectory rolls", "cbb087", "a98a5e"), tin=life.metal("Refectory tin", "c4c2bb", 0.26, 0.18), glass=M.glass("Refectory glass", "f9fbf9"))
    return st.make("Ginnasio • Refectory table", mats, group)
