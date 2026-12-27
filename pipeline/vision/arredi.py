"""Italian furniture and lamps of the 1930s for the public rooms, and where they stand.

No photograph seen so far shows the inside of the customs house, the hospital, the airmen's barracks, the school or the foyer
of the cinema as they were first fitted out, so everything here is inferred. What is set out is what the best Italian public
rooms of the day had, and nothing in it is later than 1938. Pieces whose size is known are built to it:

  Lariana chair          Giuseppe Terragni for the Casa del Fascio at Como, made by Columbus, 1936. 92.7 high, 42.5 wide, 57.5 deep, tube of 20 mm
  Sant'Elia armchair     Terragni, 1936. 79 high, 55 wide, 68 deep, tube of 25 mm
  Luminator              Pietro Chiesa for FontanaArte, 1933. 187 high, 30 across
  Bilia                  Gio Ponti for FontanaArte, 1932. 43 high, 20 across
  0024                   Ponti for FontanaArte, 1930s. 53 across and 53 high
  M40                    Olivetti's office machine of 1930. 41 wide over the carriage, 36 deep, 25 high. It stands on every clerk's desk here
  Studio 42              Olivetti's smaller machine of 1935, for a private study. 32 wide, 43 deep, 14 high

The barracks and the customs house get the plainer sort: slatted benches, linoleum desks, iron lamps. The map on their walls is
drawn from the study's own survey (carte/carta.py). No portraits, party emblems or slogans hang here, and none are known.

Every piece stands on z = 0 and looks towards -y. A piece for a wall has the wall at y = 0.
"""

import random
from math import atan2, cos, degrees, exp, pi, radians, sin
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

import materials as M
import ordine
import rooms as R
from life import Kit, canvas, dull, enamel, iron, metal, pick, spline

HERE = Path(__file__).parent
CHROME = lambda: metal("Furniture tube", "cfccc4", 0.13, 0.03)
BRASS = lambda: metal("Furniture brass", "b08d4e", 0.22, 0.05)


# ---------------------------------------------------------------- finishes

def hide(name, hexa):
    """Dyed hide: a fine pebbled grain, darker in the folds and a little polished where people sit."""
    def make(full):
        t = M.Tree(full)
        at, c = t.place(), M.srgb(hexa)
        cloud, grain = t.noise(at, 5, 4, 0.55), t.add("ShaderNodeTexVoronoi", feature="F1")
        t.link(at, grain.inputs["Vector"])
        grain.inputs["Scale"].default_value = 420
        s = t.shader(None, 0.42)
        t.links.new(t.mix(M.shade(c, 0.78), M.shade(c, 1.18), cloud.outputs[0]), s.inputs["Base Color"])
        t.links.new(t.mix((0.34,) * 3 + (1,), (0.52,) * 3 + (1,), cloud.outputs[0]), s.inputs["Roughness"])
        t.link(t.bump(grain.outputs["Distance"], 0.30, 0.0006), s.inputs["Normal"])
        return t.mat
    return pick(name, make)


def leafy(name, hexa, dark):
    """A house plant's leaf: a waxy upper face, and some light coming through from behind."""
    def make(full):
        t = M.Tree(full)
        at = t.place()
        n = t.noise(at, 9, 4, 0.6)
        s = t.shader(None, 0.32)
        t.links.new(t.mix(M.srgb(dark), M.srgb(hexa), n.outputs[0]), s.inputs["Base Color"])
        for key in ("Transmission Weight",):
            s.inputs[key].default_value = 0.0
        back = t.add("ShaderNodeBsdfTranslucent")
        back.inputs["Color"].default_value = M.shade(M.srgb(hexa), 1.3)
        both = t.add("ShaderNodeMixShader")
        both.inputs[0].default_value = 0.22
        out = next(k for k in t.mat.node_tree.nodes if k.type == "OUTPUT_MATERIAL")
        t.links.new(s.outputs[0], both.inputs[1])
        t.links.new(back.outputs[0], both.inputs[2])
        t.links.new(both.outputs[0], out.inputs["Surface"])
        return t.mat
    return pick(name, make)


walnut = lambda: pick("Furniture walnut", lambda f: R.veneer(f, "7d5232", 0.24))
walnut_lying = lambda: pick("Furniture walnut lying", lambda f: R.veneer(f, "7d5232", 0.24, lying=True))
oak = lambda: pick("Furniture oak", lambda f: R.veneer(f, "a67c4c", 0.36, lying=True))
lino = lambda c="2f4a3c": dull("Linoleum " + c, c, 0.36, 0.05, scale=140)
milk = lambda: pick("Lamp opal, off by day", lambda f: R.opal(f, 0.03, "d8d3c7"))
white = lambda: enamel("White enamel", "e9e6da", 0.06, 0.0, 0.4, 0.24, 0.8)


# ---------------------------------------------------------------- tools

def pad(k, w, d, h, look, at=None, crown=0.35, corner=0.055, n=11):
    """A stuffed cushion lying on z = 0, piped along its two edges. at is a 4 x 4 matrix."""
    q = np.linspace(0, 2 * pi, 65)[:-1]
    e = 2.0 / 7.0
    rim = np.c_[np.sign(np.cos(q)) * np.abs(np.cos(q)) ** e * w / 2, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** e * d / 2]
    rows = []
    for t in np.linspace(-1, 1, n):              # up the side
        rows.append(np.c_[rim * (1 + 0.020 * (1 - t * t)), np.full(64, h * (0.5 + 0.5 * t * 0.86))])
    for s in np.linspace(1, 0.02, 9)[1:]:        # and over the top
        rows.append(np.c_[rim * s, np.full(64, h * 0.93 + crown * h * 0.42 * (1 - s ** 2.6))])
    rows = [np.c_[rim * 0.02, np.full(64, 0.0)], np.c_[rim * 0.97, np.full(64, 0.0)]] + rows
    m = np.eye(4) if at is None else np.array(at)
    p = np.array(rows)
    move = lambda v: (np.c_[v, np.ones(len(v))] @ m.T)[:, :3]
    k.grid(move(p.reshape(-1, 3)).reshape(p.shape), look, True)
    for z in (0.07 * h, 0.93 * h):
        k.tube(move(np.c_[rim * 1.006, np.full(64, z)]), 0.0042, look, 6, closed=True)


def ply(k, line, w, thick, look, bow=0.0):
    """A bent sheet of plywood, w wide, following a run of (y, z) points."""
    line = np.asarray(line, float)
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    out = np.c_[-d[:, 1], d[:, 0]]
    u = np.linspace(-1, 1, 13)
    ease = np.minimum(1, (1 - np.abs(np.linspace(-1, 1, len(line)))) / 0.12) ** 0.5
    half = w / 2 - 0.035 * (1 - np.clip(ease, 0, 1))
    top, low = [], []
    for i, (p, o) in enumerate(zip(line, out)):
        lift = bow * u ** 2
        for s, keep in ((0.5, top), (-0.5, low)):
            c = p + o * (s * thick) + o * lift[:, None]
            keep.append(np.c_[u * half[i], c[:, 0], c[:, 1]])
    top, low = np.array(top), np.array(low)
    k.grid(top, look)
    k.grid(low, look, flip=True)
    edge = np.concatenate([top[0], top[1:, -1], top[-1][::-1][1:], top[1:-1, 0][::-1]])
    under = np.concatenate([low[0], low[1:, -1], low[-1][::-1][1:], low[1:-1, 0][::-1]])
    k.grid(np.array([edge, under]), look, True, flip=True)


def text(k, words, look, size, at, face="x"):
    """Flat lettering on a sheet that faces -y, centred on at."""
    c = bpy.data.curves.new("Bill", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.resolution_u = words, size, "CENTER", "CENTER", 5
    font = HERE / "fonts/JosefinSans-SemiBold.ttf"
    c.font = bpy.data.fonts.load(str(font), check_existing=True)
    o = bpy.data.objects.new("Bill", c)
    m = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    v = np.array([p.co[:] for p in m.vertices])
    if len(v):
        k.add(np.c_[v[:, 0] + at[0], np.full(len(v), at[1]), v[:, 1] + at[2]], [tuple(p.vertices) for p in m.polygons], look)
    bpy.data.meshes.remove(m)
    bpy.data.curves.remove(c)


# ---------------------------------------------------------------- chairs and benches

def beside(line, bow, u, off):
    """The line a rod takes when it lies against the under side of a bent sheet, u of the way out from its middle, off from the sheet's own middle."""
    line = np.asarray(line, float)
    d = np.gradient(line, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    return line + np.c_[-d[:, 1], d[:, 0]] * (bow * u * u - off)


def lariana(colour="1d1b1a"):
    """Terragni's side chair: a spring of one tube on each side, with a bent seat and back in lacquered plywood. The tubes follow the sheets."""
    k = Kit()
    tube, wood = CHROME(), pick("Lacquered ply " + colour, lambda f: M.paint(f, colour, 0.16))
    at, wide, r = 0.188, 0.415, 0.010
    u = at / (wide / 2)
    seat = spline([(-0.265, 0.418), (-0.245, 0.442), (-0.19, 0.452), (0.0, 0.446), (0.12, 0.446), (0.175, 0.458)], 26)
    back = spline([(0.247, 0.715), (0.250, 0.76), (0.258, 0.84), (0.272, 0.922)], 16)
    low = beside(seat, 0.006, u, 0.0055 + r + 0.0004)
    high = beside(back, 0.014, u, 0.0050 + r + 0.0004)
    low = low[(low[:, 0] > -0.16) & (low[:, 0] < 0.11)][::3]
    high = high[1:-1:3]
    path = [(0.260, 0.010), (0.10, 0.010), (-0.16, 0.010), (-0.245, 0.020), (-0.285, 0.075), (-0.272, 0.24), (-0.243, 0.375), (-0.205, 0.422)] + low.tolist() + [
        (0.176, 0.434), (0.228, 0.474), (0.243, 0.58)] + high.tolist()
    for s in (-1, 1):
        k.tube(spline([(s * at, y, z) for y, z in path], 120), r, tube, 12)
        y, z = high[-1]
        k.turned([(0, 0), (r, 0), (r * 0.9, 0.003), (0, 0.004)], tube, (s * at, y, z), (0, *(high[-1] - high[-2])), 16)
        # Two screws hold the back to each upright, two more the seat.
        for i in (4, 12):
            d = np.gradient(back, axis=0)[i]
            d /= np.hypot(*d)
            y, z = back[i] + np.array([-d[1], d[0]]) * (0.014 * u * u + 0.005)
            k.turned([(0.0062, -0.0004), (0.0060, 0.0010), (0.0040, 0.0021), (0, 0.0025)], tube, (s * at, y, z), (0, -d[1], d[0]), 18)
    k.tube([(-at, 0.260, r), (at, 0.260, r)], r, tube, 12)
    for y in (-0.10, 0.105):                # two rails under the seat, against the sheet at its middle
        z = np.interp(y, seat[:, 0], seat[:, 1]) - 0.0055 - 0.007 - 0.0002
        k.tube([(-at, y, z), (at, y, z)], 0.007, tube, 10)
        for s in (-1, 1):
            k.turned([(0.0062, -0.0004), (0.0060, 0.0010), (0.0040, 0.0021), (0, 0.0025)], tube, (s * at, y, np.interp(y, seat[:, 0], seat[:, 1]) + 0.006 * u * u + 0.0055), n=18)
    ply(k, seat, wide, 0.011, wood, 0.006)
    ply(k, back, wide, 0.010, wood, 0.014)
    return k.object("Furniture and fittings • Lariana chair", 40)


def santelia(colour="5a221d"):
    """Terragni's armchair: the sprung tube carries the arms, and seat and back hang apart from one another. 550 mm is taken across the arms."""
    k = Kit()
    tube, skin, sling = CHROME(), hide("Hide " + colour, colour), dull("Seat webbing", "2b2621", 0.85, 0.08)
    slope = lambda y: 0.330 - np.tan(radians(4)) * (y + 0.035)               # the under side of the cushion
    for s in (-1, 1):
        x = s * 0.254
        k.tube(spline([(x, 0.300, 0.0125), (x, 0.0, 0.0125), (x, -0.24, 0.0125), (x, -0.315, 0.030), (x, -0.340, 0.10), (x, -0.330, 0.30), (x, -0.318, 0.50), (x, -0.290, 0.575),
                       (x, -0.220, 0.598), (x, 0.0, 0.592), (x, 0.200, 0.585), (x, 0.268, 0.600), (x, 0.300, 0.66), (x, 0.318, 0.735)], 90), 0.0125, tube, 12)
        run = [(x * 0.985, y, slope(y) - 0.0135) for y in (-0.22, -0.12, 0.0, 0.10, 0.19)]
        k.tube(spline([(x, -0.334, 0.27), (x * 0.99, -0.30, 0.312)] + run + [(x, 0.262, 0.330), (x, 0.284, 0.40), (x, 0.288, 0.60)], 60), 0.0095, tube, 10)
        k.box(x - 0.021, x + 0.021, -0.225, 0.185, 0.600, 0.622, walnut_lying(), 0.009)
    for y, z, r in ((0.300, 0.0125, 0.0125), (-0.20, slope(-0.20) - 0.0135, 0.009), (0.15, slope(0.15) - 0.0135, 0.009), (0.318, 0.735, 0.0125)):
        k.tube([(-0.254, y, z), (0.254, y, z)], r, tube, 12)
    # The cushion lies on a sheet of webbing, which is laced round both rails.
    rows = [[(x, y, slope(y) - d) for x in (-0.222, 0.222)] for y, d in [(-0.200 + 0.350 * i / 8, 0.0004) for i in range(9)] + [(0.1640, 0.012), (0.150, 0.0245), (0.136, 0.0165), (0.120, 0.0052)] +
            [(0.120 - 0.290 * i / 8, 0.0046) for i in range(1, 8)] + [(-0.186, 0.0165), (-0.200, 0.0245), (-0.2140, 0.012), (-0.200, 0.0004)]]
    k.grid(np.array(rows), sling)
    tilt = Matrix.Translation((0, -0.035, 0.330)) @ Matrix.Rotation(radians(-4), 4, "X")
    pad(k, 0.462, 0.520, 0.105, skin, tilt)
    lean = Matrix.Translation((0, 0.285, 0.600)) @ Matrix.Rotation(radians(78), 4, "X")
    pad(k, 0.462, 0.370, 0.080, skin, lean, 0.3)
    return k.object("Furniture and fittings • Sant'Elia armchair", 40)


def settee(places=3, colour="2f463a"):
    """A long seat for a foyer, on sledges of bright tube."""
    k = Kit()
    tube, skin, w = CHROME(), hide("Hide " + colour, colour), places * 0.60
    for x in np.linspace(-w / 2 + 0.16, w / 2 - 0.16, max(2, places - 1)):
        k.tube(spline([(x, 0.325, 0.60), (x, 0.312, 0.50), (x, 0.295, 0.36), (x, 0.25, 0.262), (x, 0.17, 0.245), (x, -0.20, 0.258), (x, -0.275, 0.235), (x, -0.300, 0.17), (x, -0.300, 0.075),
                       (x, -0.265, 0.022), (x, -0.19, 0.0125), (x, 0.16, 0.0125), (x, 0.30, 0.0125)], 80), 0.0125, tube, 10)
    for y, z in ((0.30, 0.0125), (-0.17, 0.247), (0.16, 0.234)):
        k.tube([(-w / 2 + 0.16, y, z), (w / 2 - 0.16, y, z)], 0.0115, tube, 10)
    for i in range(places):
        x = -w / 2 + 0.30 + i * 0.60
        pad(k, 0.594, 0.600, 0.150, skin, Matrix.Translation((x, -0.035, 0.262)) @ Matrix.Rotation(radians(-3), 4, "X"), 0.3)
        pad(k, 0.594, 0.400, 0.120, skin, Matrix.Translation((x, 0.318, 0.418)) @ Matrix.Rotation(radians(77), 4, "X"), 0.3)
    return k.object(f"Furniture and fittings • Settee {places}", 40)


def bench(long=1.80, back=True):
    """The slatted bench of a waiting room: varnished oak on painted iron."""
    k = Kit()
    wood, black = oak(), iron("Bench iron", "2a2c2b", 0.05)
    seat = [(-0.215 + 0.074 * i, 0.440 + 0.004 * (i - 2.5) ** 2 / 2 - (0.012 if i == 0 else 0)) for i in range(6)]
    for y, z in seat:
        k.box(-long / 2, long / 2, y - 0.031, y + 0.031, z - 0.011, z + 0.011, wood, 0.005)
    if back:
        for i in range(4):
            m = Matrix.Translation((0, 0.232 + 0.026 * i, 0.555 + 0.088 * i)) @ Matrix.Rotation(radians(-16), 4, "X")
            k.box(-long / 2, long / 2, -0.010, 0.010, -0.033, 0.033, wood, 0.005, m)
    for x in (-long / 2 + 0.17, long / 2 - 0.17) + ((0.0,) if long > 2.0 else ()):
        k.slab([(-0.235, 0.425), (0.215, 0.425), (0.215, 0.395), (-0.235, 0.395)], x - 0.018, x + 0.018, black, axis=0)
        for y0, y1 in ((-0.19, -0.235), (0.17, 0.245)):
            k.tube([(x, y0, 0.41), (x, (y0 + y1) / 2, 0.20), (x, y1, 0.012)], 0.016, black, 8)
            k.turned([(0, 0), (0.030, 0), (0.030, 0.010), (0.016, 0.022), (0, 0.022)], black, (x, y1, 0), n=16)
        if back:
            k.tube([(x, 0.205, 0.405), (x, 0.240, 0.52), (x, 0.325, 0.845)], 0.013, black, 8)
    return k.object(f"Furniture and fittings • Bench {long:.2f}{'' if back else ' plain'}", 35)


# ---------------------------------------------------------------- tables

def low_table():
    """Black glass on a frame of bright tube, with an ashtray and three magazines."""
    k = Kit()
    tube, top = CHROME(), pick("Black glass", lambda f: M.paint(f, "0c0d0d", 0.05))
    k.box(-0.36, 0.36, -0.24, 0.24, 0.440, 0.450, top, 0.003)
    for s in (-1, 1):
        x = s * 0.30
        k.tube(spline([(x, 0.20, 0.428), (x, -0.13, 0.428), (x, -0.190, 0.410), (x, -0.205, 0.35), (x, -0.205, 0.09), (x, -0.190, 0.030), (x, -0.13, 0.011), (x, 0.13, 0.011), (x, 0.190, 0.030),
                       (x, 0.205, 0.09), (x, 0.205, 0.35), (x, 0.200, 0.425)], 70), 0.010, tube, 10)
    for y in (-0.10, 0.10):
        k.tube([(-0.30, y, 0.428), (0.30, y, 0.428)], 0.009, tube, 8)
    for x, y in ((-0.30, -0.12), (0.30, -0.12), (-0.30, 0.12), (0.30, 0.12)):
        k.turned([(0, 0.436), (0.013, 0.436), (0.013, 0.4405), (0, 0.4405)], dull("Table rubber", "1a1a1a", 0.8), (x, y, 0), n=16)
    k.turned([(0, 0.450), (0.052, 0.450), (0.060, 0.456), (0.062, 0.476), (0.057, 0.480), (0.050, 0.474), (0.046, 0.462), (0, 0.460)], pick("Cut glass", lambda f: M.paint(f, "35524a", 0.06)), (0.20, 0.07, 0), n=40)
    rnd = random.Random(7)
    for i, c in enumerate(("c8b98f", "7c2f24", "d9d3c2")):
        m = Matrix.Translation((-0.10 + 0.02 * i, -0.02 - 0.012 * i, 0.4502 + 0.0045 * i)) @ Matrix.Rotation(rnd.uniform(-0.35, 0.25), 4, "Z")
        k.box(-0.12, 0.12, -0.16, 0.16, 0, 0.0044, pick("Magazine " + c, lambda f, c=c: M.paint(f, c, 0.35)), 0.0012, m)
    return k.object("Furniture and fittings • Low table", 35)


def desk(wide=1.50):
    """A clerk's desk: linoleum on oak, a bank of three drawers, legs of painted tube. The clerk sits on the far side, at +y."""
    k = Kit()
    wood, top, leg = walnut_lying(), lino(), CHROME()
    k.box(-wide / 2, wide / 2, -0.375, 0.375, 0.722, 0.752, wood, 0.006)
    k.box(-wide / 2 + 0.028, wide / 2 - 0.028, -0.347, 0.347, 0.750, 0.7545, top, 0.001)
    k.box(-wide / 2 + 0.05, wide / 2 - 0.05, -0.330, -0.312, 0.30, 0.722, wood, 0.003)           # modesty panel towards the visitor
    x0, x1 = wide / 2 - 0.47, wide / 2 - 0.05
    k.box(x0, x1, -0.31, 0.33, 0.24, 0.722, wood, 0.004)
    for i in range(3):
        z = 0.262 + i * 0.152
        k.box(x0 + 0.014, x1 - 0.014, 0.330, 0.346, z, z + 0.140, wood, 0.003)
        k.tube([(x0 + 0.13, 0.348, z + 0.085), (x0 + 0.13, 0.366, z + 0.085), (x1 - 0.13, 0.366, z + 0.085), (x1 - 0.13, 0.348, z + 0.085)], 0.0045, leg, 8)
    for x in (-wide / 2 + 0.09, wide / 2 - 0.09):
        for y in (-0.29, 0.29):
            k.tube([(x, y, 0.722), (x, y, 0.012)], 0.0145, leg, 10)
            k.turned([(0, 0), (0.021, 0), (0.021, 0.014), (0.015, 0.020), (0, 0.020)], dull("Table rubber", "1a1a1a", 0.8), (x, y, 0), n=16)
    return k.object("Furniture and fittings • Desk", 35)


def typewriter():
    """Olivetti's Studio 42, with a sheet in the roller. Its keys look towards +y, where the clerk sits."""
    k = Kit()
    shell, keys, rubber, bright = enamel("Typewriter black", "151515", 0.05, 0, 0.2, 0.16), dull("Typewriter keys", "1c1c1c", 0.35, 0.03), dull("Typewriter roller", "161616", 0.6, 0.05), CHROME()
    side = [(0.210, 0.012), (0.215, 0.040), (0.195, 0.052), (0.075, 0.086), (0.045, 0.118), (0.015, 0.128), (-0.10, 0.124), (-0.165, 0.100), (-0.175, 0.012)]
    k.slab(side, -0.150, 0.150, shell, axis=0)
    for s in (-1, 1):
        k.slab([(0.212, 0.010), (0.217, 0.044), (0.198, 0.060), (0.080, 0.094), (0.048, 0.126), (0.012, 0.134), (-0.105, 0.130), (-0.172, 0.104), (-0.182, 0.010)], *sorted((s * 0.150, s * 0.160)), shell, axis=0)
        for y in (-0.14, 0.18):
            k.turned([(0, 0), (0.014, 0), (0.012, 0.012), (0, 0.012)], rubber, (s * 0.135, y, 0), n=16)
    for r in range(4):
        y, z = 0.190 - 0.028 * r, 0.062 + 0.0105 * r
        for i in range(11 if r else 1):
            if r:
                x = -0.118 + 0.0236 * i - 0.004 * (r % 2)
                k.turned([(0, -0.006), (0.0075, -0.006), (0.0080, 0.001), (0.0070, 0.0025), (0, 0.0018)], keys, (x, y, z), n=14)
                k.tube([(x, y, z - 0.004), (x, y - 0.012, z - 0.016)], 0.0016, bright, 5)
            else:
                k.box(-0.075, 0.075, y - 0.005, y + 0.005, z - 0.003, z + 0.003, keys, 0.003)
    k.box(-0.165, 0.165, -0.125, -0.045, 0.118, 0.128, shell, 0.004)
    k.tube([(-0.150, -0.085, 0.146), (0.150, -0.085, 0.146)], 0.0165, rubber, 24)
    k.tube([(-0.186, -0.085, 0.146), (-0.150, -0.085, 0.146)], [0.012, 0.012], rubber, 18)
    k.tube([(0.150, -0.085, 0.146), (0.186, -0.085, 0.146)], [0.012, 0.012], rubber, 18)
    k.tube([(-0.165, -0.060, 0.140), (-0.196, -0.02, 0.150), (-0.205, 0.02, 0.152)], 0.0024, bright, 6)
    page = [(0.0, 0.0)] + [(-0.085 + 0.0172 * cos(a), 0.146 + 0.0172 * sin(a)) for a in np.linspace(-0.4, 1.9, 8)] + [(-0.105, 0.20), (-0.128, 0.27), (-0.160, 0.335)]
    k.grid([[(x, y, z) for x in np.linspace(-0.105, 0.105, 5)] for y, z in page[1:]], pick("Typing paper", lambda f: M.paint(f, "f1ecdf", 0.7)))
    return k.object("Furniture and fittings • Studio 42 typewriter", 35)


def office_typewriter(typed=False):
    """Olivetti's M40, the standing machine of offices, with a sheet in the roller. Its keys look towards +y, where the clerk sits.

    The three overall sizes are measured ones; the lines between them are read from pictures of the machine. typed: the sheet carries the garrison's day (ordine.py)."""
    k = Kit()
    shell, dark = enamel("Typewriter black", "151515", 0.05, 0, 0.2, 0.16), dull("Typewriter works", "0d0d0d", 0.5, 0.05)
    keys, rubber, bright = dull("Typewriter keys", "1c1c1c", 0.35, 0.03), dull("Typewriter roller", "161616", 0.6, 0.05), CHROME()
    # Two cheeks, which fall from the carriage to the keyboard in one curve, and the frame between them
    fall = spline([(0.188, 0.018), (0.198, 0.026), (0.196, 0.046), (0.150, 0.056), (0.090, 0.066), (0.064, 0.100), (0.054, 0.150), (0.034, 0.184), (-0.020, 0.186), (-0.060, 0.185)], 34).tolist()
    cheek = [(-0.150, 0.014), (0.180, 0.014)] + fall + spline([(-0.120, 0.185), (-0.146, 0.185), (-0.153, 0.178), (-0.153, 0.150)], 9).tolist()
    for s in (-1, 1):
        k.slab(cheek, *sorted((s * 0.150, s * 0.166)), shell, axis=0)
        k.slab([(y * 0.86 + 0.002, 0.030 + (z - 0.014) * 0.80) for y, z in cheek], *sorted((s * 0.166, s * 0.1685)), shell, axis=0)
        for y in (-0.115, 0.150):
            k.turned([(0, 0), (0.017, 0), (0.015, 0.016), (0, 0.016)], rubber, (s * 0.140, y, 0), n=20)
    k.box(-0.150, 0.150, -0.150, 0.186, 0.014, 0.024, dark)
    k.box(-0.151, 0.151, 0.176, 0.190, 0.016, 0.044, shell, 0.005)
    k.box(-0.150, 0.150, -0.150, -0.140, 0.020, 0.176, shell, 0.003)
    # The plate behind the keys and the lid over the ribbon, with the well of the type bars in it
    k.slab([(0.072, 0.085), (0.080, 0.092), (0.058, 0.128), (0.044, 0.158), (0.036, 0.152), (0.050, 0.120)], -0.150, 0.150, shell, axis=0)
    for s in (-1, 1):
        k.turned([(0, 0.150), (0.046, 0.150), (0.047, 0.184), (0.044, 0.190), (0.036, 0.193), (0, 0.194)], shell, (s * 0.098, -0.002, 0), n=44)
        k.turned([(0, 0.194), (0.006, 0.194), (0.006, 0.198), (0, 0.1985)], bright, (s * 0.098, -0.002, 0), n=20)
        k.box(*sorted((s * 0.056, s * 0.150)), -0.056, 0.046, 0.150, 0.180, shell, 0.006)
    k.box(-0.058, 0.058, -0.056, 0.044, 0.140, 0.146, dark)
    for i in range(23):
        a = radians(-62 + 124 * i / 22)
        k.tube([(0.052 * sin(a), -0.030 + 0.062 * cos(a), 0.152), (0.010 * sin(a), -0.036, 0.172)], 0.0011, bright, 5)
    k.tube([(-0.052, -0.047, 0.186), (0.052, -0.047, 0.186)], 0.0032, dull("Typewriter ribbon", "17151a", 0.9, 0), 6, flat=2.2)
    # Four rows of keys on their stems, and the bar for the spaces
    glass, tops = pick("Key glass", lambda f: M.paint(f, "101011", 0.09)), [[], [], [], []]
    for r in range(4):
        y, z = 0.154 - 0.0265 * r, 0.066 + 0.0150 * r
        n = (10, 11, 12, 12)[r]
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.0212 + (0.004, -0.004, 0.003, -0.003)[r]
            k.turned([(0, -0.003), (0.0066, -0.003), (0.0070, 0.0005), (0.0066, 0.0009), (0, 0.0010)], glass, (x, y, z), n=28)
            k.turned([(0.0066, -0.0034), (0.0080, -0.0034), (0.0080, 0.0014), (0.0077, 0.0020), (0.0070, 0.0021), (0.0066, 0.0012)], bright, (x, y, z), n=28)
            tops[r].append((x, y, z + 0.00112))
            k.tube([(x, y, z - 0.003), (x * 0.98, y - 0.010, z - 0.024), (x * 0.94, y - 0.040, z - 0.030)], 0.0013, dark, 5)
    ordine.legends(k, tops, pick("Key letters", lambda f: M.paint(f, "e4dfd0", 0.14)))
    k.box(-0.092, 0.092, 0.168, 0.180, 0.052, 0.058, keys, 0.004)
    for s in (-1, 1):
        k.tube([(s * 0.080, 0.172, 0.053), (s * 0.080, 0.150, 0.036)], 0.0016, dark, 5)
        k.box(*sorted((s * 0.1215, s * 0.1425)), 0.146, 0.162, 0.064, 0.070, keys, 0.004)
    # The carriage: rail, roller, knobs, paper rest, bail and the long lever at the left hand
    k.box(-0.168, 0.168, -0.128, -0.052, 0.184, 0.194, dark, 0.002)
    k.box(-0.182, 0.182, -0.142, -0.128, 0.186, 0.222, shell, 0.004)
    for s in (-1, 1):
        k.slab([(-0.136, 0.188), (-0.050, 0.188)] + spline([(-0.044, 0.194), (-0.044, 0.222), (-0.066, 0.243), (-0.108, 0.243), (-0.134, 0.236), (-0.137, 0.212)], 18).tolist(), *sorted((s * 0.170, s * 0.180)), shell, axis=0)
        k.turned([(0, 0), (0.0185, 0), (0.0195, 0.004), (0.0195, 0.016), (0.0175, 0.021), (0, 0.021)], rubber, (s * 0.184, -0.088, 0.216), (s, 0, 0), 32)
    k.tube([(-0.186, -0.088, 0.216), (0.186, -0.088, 0.216)], 0.0190, rubber, 40)
    # The bail and its two wheels press the sheet to the roller: 19.7 mm of roller and paper, 5.5 mm of wheel.
    y, z = -0.088 + 0.0252 * cos(0.695), 0.216 + 0.0252 * sin(0.695)
    k.tube([(-0.160, y, z), (0.160, y, z)], 0.0022, bright, 8)
    for x in (-0.055, 0.055):
        k.turned([(0, -0.007), (0.0055, -0.007), (0.0055, 0.007), (0, 0.007)], rubber, (x, y, z), (1, 0, 0), 24)
    for s in (-1, 1):
        k.tube(spline([(s * 0.160, y, z), (s * 0.1655, y + 0.003, z - 0.004), (s * 0.1680, y + 0.008, z - 0.014), (s * 0.1685, y + 0.010, z - 0.026)], 14), 0.0020, bright, 8)
        k.turned([(0, -0.002), (0.0050, -0.002), (0.0050, 0.002), (0, 0.003)], bright, (s * 0.1685, y + 0.010, z - 0.026), (-s, 0, 0), 16)
    k.tube([(-0.176, -0.060, 0.222), (-0.186, -0.030, 0.236), (-0.190, 0.012, 0.244), (-0.188, 0.044, 0.243)], [0.0032, 0.0032, 0.0036, 0.0046], bright, 8)
    page = [(-0.088 + 0.0197 * cos(a), 0.216 + 0.0197 * sin(a)) for a in np.linspace(-0.4, 1.9, 9)] 
    page += spline([(-0.1010, 0.2395), (-0.112, 0.268), (-0.127, 0.312), (-0.147, 0.352), (-0.176, 0.384)], 16).tolist()
    if typed:
        return [k.object("Furniture and fittings • Office typewriter", 35), ordine.sheet(page)]
    k.grid([[(x, y, z) for x in np.linspace(-0.105, 0.105, 5)] for y, z in page], pick("Typing paper", lambda f: M.paint(f, "f1ecdf", 0.7)))
    return k.object("Furniture and fittings • Office typewriter", 35)


def desk_things(seed=1):
    """Blotter, inkstand, rubber stamps, a bell and papers."""
    k, rnd = Kit(), random.Random(seed)
    paper = [pick("Desk paper " + c, lambda f, c=c: M.paint(f, c, 0.75)) for c in ("efe8d6", "e4d9bd", "dfe0d2")]
    k.box(-0.26, 0.26, -0.17, 0.17, 0, 0.004, hide("Hide 3a2a1e", "3a2a1e"), 0.0015)
    k.box(-0.225, 0.225, -0.155, 0.155, 0.004, 0.0052, pick("Blotting paper", lambda f: M.paint(f, "b9c3a7", 0.95)), 0)
    # What earlier letters have left on it: the ends of wet lines, back to front and at every angle.
    import lettera
    old, own, faint = Kit(), random.Random(seed + 90), pick("Blotted ink", lambda f: M.paint(f, "8f9c94", 0.95))
    for i in range(9):
        line, at = Kit(), (own.uniform(-0.15, 0.15), own.uniform(-0.10, 0.10))
        words = own.choice(("Distinti saluti", "Portolago, 6 aprile", "si trasmette per competenza", "in attesa di riscontro", "Con osservanza", "come da richiesta", "la presente"))
        lettera.write(line, words, 0.0, own.uniform(0.045, 0.11), 0.0, lambda x, y: 0.0 * x, own, faint, own.uniform(0.0026, 0.0036))
        turn = own.choice((0.0, 0.0, pi, 0.35, -0.28, 1.45)) + own.uniform(-0.12, 0.12)
        c, s = cos(turn), sin(turn)
        if line.v:
            old.join(line, lambda v: np.column_stack([at[0] - v[:, 0] * c - v[:, 1] * s, at[1] - v[:, 0] * s + v[:, 1] * c, np.full(len(v), 0.00526)]))
    k.join(old)
    for i in range(6):
        m = Matrix.Translation((0.44 + rnd.uniform(-0.01, 0.01), 0.02 + rnd.uniform(-0.01, 0.01), 0.0006 + i * 0.0022)) @ Matrix.Rotation(rnd.uniform(-0.12, 0.12), 4, "Z")
        k.box(-0.105, 0.105, -0.148, 0.148, 0, 0.0020, paper[i % 3], 0, m)
    glass, brass, black = pick("Ink glass", lambda f: M.paint(f, "1b2430", 0.05)), BRASS(), dull("Stamp black", "1b1a19", 0.4, 0.05)
    k.box(-0.42, -0.30, -0.10, 0.04, 0, 0.018, pick("Inkstand marble", lambda f: M.marble(f, ("2b2b28", "3a3935", "8a857a"), 0.12, "dark")), 0.004)
    for y in (-0.065, 0.005):
        k.turned([(0, 0.018), (0.021, 0.018), (0.023, 0.026), (0.023, 0.050), (0.014, 0.058), (0.014, 0.064), (0, 0.064)], glass, (-0.36, y, 0), n=28)
        k.turned([(0.015, 0.062), (0.017, 0.062), (0.016, 0.074), (0, 0.077)], brass, (-0.36, y, 0), n=28)
    for i, x in enumerate((-0.42, -0.375, -0.33)):
        k.turned([(0, 0), (0.017, 0), (0.017, 0.010), (0.007, 0.018), (0.006, 0.045), (0.011, 0.058), (0.010, 0.072), (0, 0.078)], (black, walnut(), black)[i], (x, 0.12, 0), n=20)
    k.turned([(0, 0), (0.042, 0), (0.042, 0.006), (0.036, 0.010)], black, (0.27, -0.24, 0), n=36)
    k.turned([(0.037, 0.012), (0.034, 0.028), (0.020, 0.038), (0.005, 0.041), (0.004, 0.050), (0, 0.051)], CHROME(), (0.27, -0.24, 0), n=36)
    return k.object("Furniture and fittings • Desk things", 35)


def telephone():
    """A desk set of black Bakelite for a manual exchange: no dial, a blank plate where it would go, and a crank at the side to ring the operator.

    It is not known what exchange Portolago had in 1938. A crank is the safer guess for an island base."""
    k = Kit()
    black = pick("Bakelite", lambda f: M.paint(f, "14110f", 0.16, 0.0))
    bright, cloth = CHROME(), dull("Telephone cord", "3a2f26", 0.9)
    q = np.linspace(0, 2 * pi, 73)[:-1]
    e = 2.0 / 4.6
    unit = np.c_[np.sign(np.cos(q)) * np.abs(np.cos(q)) ** e, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** e] / 2
    # width, depth, middle and height of the body, from the foot up: a skirt, a hollow sweep, a waist and the table of the cradle
    rows = [(0.0002, 0.0002, 0.0, 0.004), (0.206, 0.186, 0.0, 0.004), (0.214, 0.194, 0.0, 0.010), (0.212, 0.192, 0.0, 0.026)]
    for a in np.linspace(0, 1, 14)[1:]:
        s = 1 - (1 - a) ** 1.9
        rows.append((0.212 - 0.074 * s, 0.192 - 0.118 * s, 0.036 * s, 0.026 + 0.066 * a))
    rows += [(0.142, 0.076, 0.036, 0.097), (0.150, 0.080, 0.036, 0.102), (0.150, 0.080, 0.036, 0.108), (0.144, 0.074, 0.036, 0.111), (0.0002, 0.0002, 0.036, 0.1112)]
    k.grid(np.array([np.c_[unit[:, 0] * w, unit[:, 1] * d + y, np.full(len(q), z)] for w, d, y, z in rows]), black, True)
    slope = Vector((0, -0.62, 0.785)).normalized()
    k.turned([(0, 0), (0.040, 0), (0.041, 0.004), (0.037, 0.007), (0, 0.008)], black, Vector((0, -0.046, 0.050)), slope, 56)
    k.turned([(0.0335, 0.0072), (0.0350, 0.0086), (0.0365, 0.0072)], bright, Vector((0, -0.046, 0.050)), slope, 56)
    for x in (-1, 1):                                       # the fork
        for y in (0.012, 0.060):
            k.tube(spline([(x * 0.050, 0.036, 0.108), (x * 0.052, y, 0.118), (x * 0.053, y - (0.036 - y) * 0.15, 0.138)], 14), 0.0052, black, 12)
        k.tube([(x * 0.050, 0.014, 0.117), (x * 0.050, 0.058, 0.117)], 0.0050, black, 12)
    grip = spline([(-0.093, 0.036, 0.140), (-0.078, 0.036, 0.152), (-0.040, 0.036, 0.1585), (0, 0.036, 0.160), (0.040, 0.036, 0.1585), (0.078, 0.036, 0.152), (0.093, 0.036, 0.140)], 40)
    k.tube(grip, 0.0125, black, 20)
    for x, long in ((-0.095, 0.034), (0.095, 0.040)):       # the ear and the mouth
        lean = Vector((-0.20 if x > 0 else 0.20, 0, -1)).normalized()
        k.turned([(0, -0.016), (0.014, -0.014), (0.022, -0.004), (0.0285, 0.006), (0.0295, long - 0.008), (0.0270, long), (0.020, long - 0.002), (0, long - 0.004)], black, Vector((x, 0.036, 0.142)), lean, 40)
    k.tube([(0.070, 0.018, 0.050), (0.121, 0.018, 0.050)], 0.0035, bright, 10)
    k.tube([(0.120, 0.018, 0.048), (0.120, 0.004, 0.078)], 0.0042, bright, 10, flat=0.6)
    k.turned([(0, 0), (0.007, 0.001), (0.0085, 0.012), (0.006, 0.026), (0, 0.028)], black, Vector((0.121, 0.004, 0.078)), (1, 0, 0), 20)
    k.tube(spline([(-0.093, 0.052, 0.128), (-0.128, 0.075, 0.050), (-0.150, 0.095, 0.006), (-0.120, 0.128, 0.0035), (-0.060, 0.112, 0.006), (-0.040, 0.088, 0.014)], 70), 0.0030, cloth, 8)
    k.tube(spline([(0.030, 0.090, 0.012), (0.050, 0.125, 0.0035), (0.020, 0.180, 0.0035), (0.045, 0.250, 0.0035)], 50), 0.0030, cloth, 8)
    return k.object("Furniture and fittings • Telephone", 35)


# ---------------------------------------------------------------- lamps

def luminator():
    """Chiesa's uplight, thrown at the ceiling from a slender trumpet. One fair curve runs from the stem to a rolled lip."""
    k = Kit()
    body = metal("Matt nickelled brass", "bdb6a4", 0.30, 0.03)
    bell = spline([(0.0190, 0.95), (0.0208, 1.20), (0.0285, 1.42), (0.0445, 1.60), (0.0560, 1.675), (0.0730, 1.745), (0.0965, 1.805), (0.1240, 1.846), (0.1480, 1.868)], 72)
    d = np.gradient(bell, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    inner = bell + np.c_[-d[:, 1], d[:, 0]] * 0.0016
    lip = [(0.1480 + 0.0020 * cos(a), 1.8680 + 0.0020 * sin(a)) for a in np.linspace(-0.6, 2.4, 9)]
    k.turned([(0, 0), (0.140, 0), (0.150, 0.004), (0.150, 0.014), (0.142, 0.020), (0.040, 0.030), (0.022, 0.048), (0.019, 0.090)] + bell.tolist() + lip
             + inner[::-1][: int(np.sum(inner[:, 1] > 1.66))].tolist() + [(0, 1.66)], body, n=96)
    k.turned([(0, 1.66), (0.034, 1.67), (0.040, 1.70), (0.032, 1.740), (0, 1.750)], milk(), n=36)
    return k.object("Furniture and fittings • Luminator", 40)


def bilia():
    """Ponti's table lamp: a sphere of opal glass poised on a cone."""
    k = Kit()
    k.turned([(0, 0), (0.098, 0), (0.100, 0.003), (0.012, 0.262), (0, 0.264)], CHROME(), n=72)
    k.turned([(0.1 * sin(a), 0.330 - 0.1 * cos(a)) for a in np.linspace(0.10, pi, 40)], milk(), n=72)
    return k.object("Furniture and fittings • Bilia lamp", 40)


def ponti(drop=0.9):
    """Ponti's 0024: a frosted tube inside a stack of clear glass discs. It hangs from z = 0."""
    k = Kit()
    bright, clear = CHROME(), pick("Lamp glass", lambda f: M.glass(f, "eef5f0"))
    k.tube([(0, 0, 0), (0, 0, -drop)], 0.007, bright, 10)
    k.turned([(0, 0), (0.055, 0), (0.050, -0.030), (0.012, -0.040), (0, -0.040)], bright, n=40)
    top = -drop
    k.turned([(0, top + 0.010), (0.075, top + 0.004), (0.075, top - 0.030), (0, top - 0.030)], bright, n=48)
    k.turned([(0, top - 0.030), (0.060, top - 0.030), (0.060, top - 0.490), (0, top - 0.490)], pick("Table lamp opal", lambda f: R.opal(f, 0.06)), n=48)        # off by day
    k.turned([(0, top - 0.490), (0.072, top - 0.490), (0.072, top - 0.515), (0, top - 0.530)], bright, n=48)
    for i in range(9):          # wider in the middle, so that the stack draws a sphere
        z = top - 0.055 - i * 0.0513
        r = (0.262 ** 2 - (0.205 - i * 0.0513) ** 2) ** 0.5
        k.turned([(0.063, z), (r, z), (r + 0.001, z - 0.003), (r, z - 0.006), (0.063, z - 0.006), (0.063, z)], clear, n=72)
    return k.object("Lamps, chairs • Lamp of glass discs", 40)


def desk_lamp():
    """An enamelled shade on a bent stem, for offices of the service."""
    k = Kit()
    green, bright = enamel("Lamp green", "2c4a3b", 0.05, 0, 0.3, 0.2), CHROME()
    k.turned([(0, 0), (0.088, 0), (0.090, 0.010), (0.078, 0.020), (0.012, 0.028), (0, 0.028)], green, n=48)
    k.tube(spline([(0, 0, 0.022), (0, 0.010, 0.20), (0, 0.0, 0.33), (0, -0.045, 0.400), (0, -0.115, 0.415), (0, -0.165, 0.385)], 40), 0.006, bright, 10)
    axis = Vector((0, -0.42, -0.9)).normalized()
    at = Vector((0, -0.165, 0.390))
    k.turned([(0, -0.012), (0.024, -0.010), (0.028, 0.020), (0.052, 0.042), (0.100, 0.100), (0.103, 0.104), (0.099, 0.103), (0.050, 0.046), (0, 0.040)], green, at, axis, 48)
    k.turned([(0, 0.044), (0.022, 0.050), (0.028, 0.068), (0.020, 0.088), (0, 0.095)], milk(), at, axis, 28)
    return k.object("Furniture and fittings • Desk lamp", 40)


# ---------------------------------------------------------------- plants

def pot(k, r, h, look):
    k.turned([(0, 0), (r * 0.74, 0), (r * 0.78, 0.012), (r * 0.98, h * 0.80), (r, h * 0.84), (r, h), (r * 0.90, h), (r * 0.88, h * 0.90), (0, h * 0.90)], look, n=56)
    k.turned([(0, h * 0.905), (r * 0.885, h * 0.902)], dull("Potting soil", "3b2d20", 0.95, 0.1, bump=0.004), n=40)


def aspidistra(seed=1, colour="e3ddcb"):
    """The plant of every Italian waiting room, in a glazed pot."""
    k, rnd = Kit(), random.Random(seed)
    pot(k, 0.165, 0.27, enamel("Glazed pot " + colour, colour, 0.05, 0, 0.3, 0.16))
    looks = [leafy("Aspidistra " + c, c, d) for c, d in (("35562c", "223a1e"), ("2d4c2a", "1d331b"), ("426232", "2a4423"))]
    for i in range(27):
        a, r = rnd.uniform(0, 2 * pi), 0.095 * rnd.random() ** 0.5
        foot = np.array([r * cos(a * 1.7), r * sin(a * 1.7), 0.243])
        out, up, long, wide = np.array([cos(a), sin(a), 0]), np.array([0, 0, 1.0]), rnd.uniform(0.40, 0.62), rnd.uniform(0.036, 0.052)
        lean, droop = rnd.uniform(0.10, 0.55), rnd.uniform(0.15, 0.95)
        side = np.cross(out, up)
        twist = rnd.uniform(-0.5, 0.5)
        stalk = 0.27
        line, ang, p = [], lean, foot.copy()
        n = 22
        for j in range(n + 1):
            line.append((p.copy(), ang))
            t = j / n
            ang = lean + droop * max(0, t - 0.25) ** 1.6 * 2.1
            p = p + (out * sin(ang) + up * cos(ang)) * (long + 0.20) / n
        rows = []
        for j, (q, ang) in enumerate(line):
            t = j / n
            w = 0.0045 if t < stalk else 0.0045 + wide * sin(pi * ((t - stalk) / (1 - stalk)) ** 0.62) ** 0.85
            w = max(w, 0.0008)
            up_ = np.cross(side, out * sin(ang) + up * cos(ang))
            c, s = cos(twist * t), sin(twist * t)
            axis = side * c + up_ * s
            rise = -(side * -s + up_ * c)
            rows.append([q + axis * (u * w) + rise * (abs(u) ** 1.4 * w * 0.34 + 0.0012 * sin(9 * t * pi + 3 * u)) for u in np.linspace(-1, 1, 9)])
        k.grid(rows, looks[i % 3])
    return k.object(f"Furniture and fittings • Aspidistra {seed}", 60)


def kentia(seed=1, high=2.1, colour="8d4a30"):
    """A parlour palm in a tub, for halls with some height."""
    k, rnd = Kit(), random.Random(seed)
    pot(k, 0.215, 0.36, enamel("Glazed tub " + colour, colour, 0.05, 0, 0.3, 0.22))
    looks = [leafy("Kentia " + c, c, d) for c, d in (("3f6334", "2a4726"), ("4a6e39", "32512b"))]
    stem = leafy("Kentia stem", "5d7440", "44592f")
    for i in range(9):
        a = i * 2.399 + rnd.uniform(-0.25, 0.25)
        out, up = np.array([cos(a), sin(a), 0]), np.array([0, 0, 1.0])
        long = (high - 0.36) * rnd.uniform(0.86, 1.10) * (0.72 + 0.28 * min(1, i / 5))
        lean, bend = rnd.uniform(0.05, 0.16) + 0.02 * i, rnd.uniform(0.9, 1.45)
        p, ang, line, n = np.array([0.04 * cos(a), 0.04 * sin(a), 0.32]), lean, [], 40
        for j in range(n + 1):
            line.append((p.copy(), ang))
            t = j / n
            ang = lean + bend * t ** 2.1
            p = p + (out * sin(ang) + up * cos(ang)) * long / n
        k.tube([q for q, _ in line], np.linspace(0.0085, 0.0018, n + 1), stem, 7)
        side = np.cross(out, up)
        for j in range(15, n + 1):
            q, ang = line[j]
            t = (j - 15) / (n - 15)
            size = 0.46 * (0.42 + 1.05 * sin(pi * (0.16 + 0.80 * t)) * 0.75) * rnd.uniform(0.9, 1.06)
            along = out * sin(ang) + up * cos(ang)
            for s in (-1, 1):
                d = side * s * cos(0.62) + along * sin(0.62 + 0.25 * t)
                d /= np.linalg.norm(d)
                sag = rnd.uniform(0.55, 0.95)
                rows, b = [], q.copy()
                face = np.cross(d, along)
                face /= np.linalg.norm(face) + 1e-9
                wd = np.cross(face, d)
                for m in range(9):
                    v = m / 8
                    w = 0.0145 * sin(pi * min(1, 0.10 + 0.90 * v) ** 0.72) + 0.0006
                    rows.append([b + wd * (u * w) + face * (abs(u) * w * 0.45) for u in (-1, -0.5, 0, 0.5, 1)])
                    b = b + (d - up * sag * v ** 1.3) * size / 8
                k.grid(rows, looks[(i + j) % 2])
    return k.object(f"Furniture and fittings • Kentia {seed}", 60)


# ---------------------------------------------------------------- on the walls

def picture(path, wide, high, name, frame=0.028, look=None):
    """A framed sheet under glass, hanging with its middle at z = 0 on the wall behind it."""
    k = Kit()
    wood = look or walnut()
    for s in (-1, 1):
        k.box(*sorted((s * wide / 2, s * (wide / 2 + frame))), -0.026, -0.002, -high / 2 - frame, high / 2 + frame, wood, 0.004)
        k.box(-wide / 2, wide / 2, -0.026, -0.002, *sorted((s * high / 2, s * (high / 2 + frame))), wood, 0.004)
    o = k.object("Furniture and fittings • Frame " + name)
    def make(full):
        t = M.Tree(full)
        uv, im = t.add("ShaderNodeUVMap"), t.add("ShaderNodeTexImage", interpolation="Cubic")
        im.image = bpy.data.images.load(str(path), check_existing=True)
        t.links.new(uv.outputs[0], im.inputs[0])
        s = t.shader(None, 0.55, Coat_Weight=0.9, Coat_Roughness=0.03)
        t.links.new(im.outputs[0], s.inputs["Base Color"])
        return t.mat
    m = bpy.data.meshes.new("Sheet " + name)
    m.from_pydata([(-wide / 2, -0.012, -high / 2), (wide / 2, -0.012, -high / 2), (wide / 2, -0.012, high / 2), (-wide / 2, -0.012, high / 2)], [], [(0, 1, 2, 3)])
    m.uv_layers.new(name="UVMap").data.foreach_set("uv", (0, 0, 1, 0, 1, 1, 0, 1))
    m.materials.append(pick("Sheet " + name, make))
    sheet = bpy.data.objects.new("Furniture and fittings • Sheet " + name, m)
    return [o, sheet]


def chart():
    return picture(HERE / "carte/lero.jpg", 0.70, 0.797, "map of the island")


def clock(r=0.19):
    """A wall clock with strokes in place of figures. It says ten past ten, as every clock in these pictures does."""
    k = Kit()
    face, black, rim = white(), pick("Clock black", lambda f: M.paint(f, "161514", 0.4)), CHROME()
    out = (0, -1, 0)
    k.turned([(0, 0.0), (r, 0.0), (r, 0.038), (r - 0.010, 0.046), (r - 0.016, 0.044), (r - 0.017, 0.034)], rim, axis=out, n=72)
    k.turned([(0, 0.034), (r - 0.016, 0.034)], face, axis=out, n=72)
    for i in range(60):
        a, big = i * pi / 30, i % 5 == 0
        w, r0, r1 = (0.0050, r * 0.70, r * 0.86) if big else (0.0011, r * 0.82, r * 0.86)
        m = Matrix.Rotation(a, 4, "Y")
        k.box(-w, w, -0.0355, -0.0345, r0, r1, black, 0, m)
    for deg, long, w in ((305, 0.50, 0.0062), (60, 0.76, 0.0042)):
        m = Matrix.Rotation(radians(deg), 4, "Y")
        k.box(-w, w, -0.0395, -0.0380, -0.16 * r, long * r, black, 0.0005, m)
    k.turned([(0, 0.036), (0.009, 0.036), (0.009, 0.042), (0, 0.043)], rim, axis=out, n=24)
    return k.object("Furniture and fittings • Wall clock", 35)


def notices(wide=1.0, high=0.7, seed=4):
    """A framed board with pinned sheets, blank because none is recorded."""
    k, rnd = Kit(), random.Random(seed)
    wood, felt = walnut(), dull("Board baize", "3e5a48", 0.95, 0.05, scale=300)
    paper = [pick("Notice paper " + c, lambda f, c=c: M.paint(f, c, 0.8)) for c in ("efe8d6", "e8dfc6", "dcd3b8", "e9ddd0")]
    k.box(-wide / 2, wide / 2, -0.014, 0.0, -high / 2, high / 2, felt)
    for s in (-1, 1):
        k.box(*sorted((s * wide / 2, s * (wide / 2 + 0.035))), -0.028, 0, -high / 2 - 0.035, high / 2 + 0.035, wood, 0.004)
        k.box(-wide / 2, wide / 2, -0.028, 0, *sorted((s * high / 2, s * (high / 2 + 0.035))), wood, 0.004)
    ink = pick("Typing ink", lambda f: M.paint(f, "3a3733", 0.8))
    x = -wide / 2 + 0.05
    while x < wide / 2 - 0.22:
        w = rnd.choice((0.148, 0.21, 0.21))
        h = min(w * 1.41, high - 0.12)
        m = Matrix.Translation((x + w / 2, -0.0155, high / 2 - 0.05 - h / 2 - rnd.uniform(0, high - 0.10 - h))) @ Matrix.Rotation(rnd.uniform(-0.02, 0.02), 4, "Y")
        k.box(-w / 2, w / 2, -0.0008, 0, -h / 2, h / 2, rnd.choice(paper), 0, m)
        z = h / 2 - 0.045
        while z > -h / 2 + 0.05:            # lines of typing, too fine to read
            if rnd.random() < 0.86:
                k.box(-w / 2 + 0.018, w / 2 - 0.018 - rnd.choice((0, 0, 0.02, 0.07)), -0.0011, -0.0008, z, z + 0.0016, ink, 0, m)
            z -= 0.0068
        for s in (-1, 1):
            k.turned([(0, 0.0008), (0.0045, 0.0008), (0.0045, 0.003), (0, 0.0045)], BRASS(), m @ Vector((s * (w / 2 - 0.012), 0, h / 2 - 0.012)), (0, -1, 0), 12)
        x += w + rnd.uniform(0.025, 0.06)
    return k.object(f"Furniture and fittings • Notices {seed}", 30)


def pegs(n=8, pitch=0.22):
    """A rail of double hooks."""
    k = Kit()
    w = n * pitch
    k.box(-w / 2, w / 2, -0.022, 0, -0.055, 0.055, oak(), 0.004)
    bright = BRASS()
    for i in range(n):
        x = -w / 2 + pitch * (i + 0.5)
        k.box(x - 0.011, x + 0.011, -0.026, -0.022, -0.035, 0.035, bright, 0.002)
        k.tube(spline([(x, -0.026, 0.014), (x, -0.060, 0.020), (x, -0.085, 0.050), (x, -0.084, 0.082)], 20), 0.0042, bright, 8)
        k.tube(spline([(x, -0.026, -0.016), (x, -0.046, -0.030), (x, -0.056, -0.010)], 14), 0.0038, bright, 8)
        for y, z in ((-0.084, 0.084), (-0.056, -0.008)):
            k.turned([(0.0065 * sin(a), -0.0065 * cos(a)) for a in np.linspace(0, pi, 9)], bright, (x, y, z), n=14)
    return k.object(f"Furniture and fittings • Pegs {n}", 40)


def bill(words, seed=1, wide=0.70, high=1.00):
    """A framed bill for the foyer: plain lettering over cut shapes, in the manner of the printers of the day. No film is named, since none is known."""
    k = Kit()
    rim = CHROME()
    flat = lambda c: pick("Bill ink " + c, lambda f, c=c: M.paint(f, c, 0.62))
    ground, one, two, ink = [("e9dcc0", "b5402c", "1f3b57", "1c1b1a"), ("23405a", "e6c67a", "c4523a", "f2e8d0"), ("c8583a", "efe2c4", "26313a", "f4ead2")][seed % 3]
    k.box(-wide / 2, wide / 2, -0.012, 0, -high / 2, high / 2, flat(ground))
    for s in (-1, 1):
        k.box(*sorted((s * wide / 2, s * (wide / 2 + 0.018))), -0.024, 0, -high / 2 - 0.018, high / 2 + 0.018, rim, 0.003)
        k.box(-wide / 2, wide / 2, -0.024, 0, *sorted((s * high / 2, s * (high / 2 + 0.018))), rim, 0.003)
    y, arc = -0.0124, lambda cx, cz, r, a, b: [(cx + r * cos(t), cz + r * sin(t)) for t in np.linspace(a, b, 49)]
    sheet = lambda pts, d, c: k.add([(x, y - d, z) for x, z in pts], [tuple(range(len(pts)))], flat(c))
    if seed % 3 == 0:       # a beam from a projector
        sheet([(-wide / 2, -0.10), (wide / 2, 0.36), (wide / 2, -0.30)], 0.0002, one)
        sheet(arc(-0.16, 0.02, 0.135, 0, 2 * pi)[:-1], 0.0004, two)
        sheet(arc(-0.16, 0.02, 0.050, 0, 2 * pi)[:-1], 0.0006, ground)
    elif seed % 3 == 1:     # a moon over the bay
        sheet(arc(0.10, 0.14, 0.16, 0, 2 * pi)[:-1], 0.0002, one)
        sheet([(-wide / 2, -0.12)] + [(x, -0.12 + 0.10 * max(0, sin(pi * (x + 0.35) / 0.42)) if x < 0.07 else -0.12 + 0.05 * sin(pi * (x - 0.07) / 0.28)) for x in np.linspace(-wide / 2 + 0.01, wide / 2 - 0.01, 40)] + [(wide / 2, -0.12), (wide / 2, -0.20), (-wide / 2, -0.20)], 0.0004, two)
    else:                   # a curtain
        for i in range(7):
            x = -wide / 2 + wide * i / 7
            sheet([(x, 0.36), (x + wide / 14, 0.36), (x + wide / 14 + 0.02 * sin(i), -0.22), (x + 0.02 * sin(i), -0.22)], 0.0002, two if i % 2 else one)
    lines = words.split("/")
    text(k, lines[0], flat(ink), 0.105, (0, y - 0.0010, 0.425))
    for i, w in enumerate(lines[1:]):
        text(k, w, flat(ink), 0.090 if i == 0 else 0.050, (0, y - 0.0010, -0.300 - 0.085 * i))
    return k.object(f"Furniture and fittings • Bill {seed}", 30)


# ---------------------------------------------------------------- odds and ends

def ashtray():
    """A standing ashtray, for foyers."""
    k = Kit()
    bright, black = CHROME(), pick("Ashtray black", lambda f: M.paint(f, "121212", 0.18))
    k.turned([(0, 0), (0.120, 0), (0.124, 0.006), (0.118, 0.014), (0.020, 0.026), (0.010, 0.040), (0.010, 0.560), (0.030, 0.575), (0, 0.580)], bright, n=56)
    k.turned([(0, 0.575), (0.050, 0.578), (0.092, 0.598), (0.100, 0.622), (0.096, 0.624), (0.086, 0.604), (0.046, 0.588), (0, 0.586)], black, n=56)
    k.turned([(0.099, 0.619), (0.104, 0.621), (0.102, 0.628), (0.096, 0.626)], bright, n=56)
    return k.object("Furniture and fittings • Ashtray", 40)


def hatstand():
    """A stand for hats, coats and sticks, in bright tube."""
    k = Kit()
    bright, black = CHROME(), iron("Bench iron", "2a2c2b", 0.05)
    k.turned([(0, 0), (0.190, 0), (0.195, 0.012), (0.170, 0.024), (0.030, 0.034), (0.017, 0.055), (0.017, 1.70), (0, 1.735)], bright, n=48)
    k.turned([(0.175, 0.020), (0.186, 0.020), (0.186, 0.032), (0.175, 0.032)], black, n=48)
    ring = [(0.17 * cos(a), 0.17 * sin(a), 0.62) for a in np.linspace(0, 2 * pi, 49)[:-1]]
    k.tube(ring, 0.006, bright, 8, closed=True)
    for i in range(3):
        a = i * 2 * pi / 3
        k.tube([(0.017 * cos(a), 0.017 * sin(a), 0.62), (0.17 * cos(a), 0.17 * sin(a), 0.62)], 0.005, bright, 8)
    for i in range(6):
        a = i * pi / 3
        c, s = cos(a), sin(a)
        k.tube(spline([(0.015 * c, 0.015 * s, 1.60), (0.10 * c, 0.10 * s, 1.60), (0.17 * c, 0.17 * s, 1.645), (0.19 * c, 0.19 * s, 1.73)], 24), 0.0065, bright, 8)
        k.turned([(0.013 * sin(t), -0.013 * cos(t)) for t in np.linspace(0, pi, 11)], black, (0.19 * c, 0.19 * s, 1.735), n=16)
    return k.object("Furniture and fittings • Hat stand", 40)


def runner(long, wide=1.10, colour="7a2f28", edge="d8c49a"):
    """A strip of carpet along y, with two lines near each edge."""
    k = Kit()
    pile = lambda c: dull("Carpet " + c, c, 0.95, 0.12, scale=900, bump=0.0015)
    cuts = [-wide / 2, -wide / 2 + 0.07, -wide / 2 + 0.10, wide / 2 - 0.10, wide / 2 - 0.07, wide / 2]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        k.box(a, b, -long / 2, long / 2, 0.0012, 0.009, pile(edge if i % 2 else colour))
    return k.object(f"Furniture and fittings • Runner {long:.1f}", 30)


def carpet(wide=2.9, deep=2.0, ground="b9a27a", colours=("2f463a", "7a2f28", "2a2927")):
    """A hand-knotted carpet in flat fields of colour, the kind the Milan exhibitions of 1933 and 1936 set under steel furniture. The pattern is ours."""
    k = Kit()
    pile = lambda c: dull("Carpet " + c, c, 0.95, 0.12, scale=900, bump=0.0015)
    a, b, line = colours
    w, d = wide / 2, deep / 2
    xs = [-w, -w + 0.62, w - 0.95, w - 0.89, w]
    ys = [-d, -d + 0.44, -d + 0.50, d - 0.30, d]
    looks = {(0, 0): a, (0, 1): line, (0, 2): ground, (0, 3): ground, (1, 0): ground, (1, 1): line, (1, 2): ground, (1, 3): ground,
             (2, 0): line, (2, 1): line, (2, 2): line, (2, 3): line, (3, 0): ground, (3, 1): line, (3, 2): ground, (3, 3): b}
    for i in range(4):
        for j in range(4):
            k.box(xs[i], xs[i + 1], ys[j], ys[j + 1], 0.0012, 0.0115, pile(looks[i, j]))
    for s in (-1, 1):                 # the fringe at each end
        for i in range(int(deep / 0.012)):
            y = -d + 0.006 + 0.012 * i
            k.box(s * w if s > 0 else -w - 0.045, w + 0.045 if s > 0 else -w, y - 0.0022, y + 0.0022, 0.0012, 0.0042, pile("cfc3a4"))
    return k.object(f"Furniture and fittings • Carpet {wide:.1f} by {deep:.1f}", 30)


def mirror(r=0.36):
    """A round looking-glass with a ground edge, held off the wall by four studs. Its middle is at z = 0."""
    k = Kit()
    glass, edge, stud = metal("Looking-glass", "e6e9e6", 0.0, 0.0), pick("Mirror edge", lambda f: M.paint(f, "8fa39b", 0.08)), CHROME()
    out = (0, -1, 0)
    k.turned([(0, 0.020), (r - 0.016, 0.020), (r - 0.016, 0.0202)], glass, (0, 0, 0), out, 96)
    k.turned([(r - 0.016, 0.0201), (r, 0.0165), (r, 0.013), (0, 0.013)], edge, (0, 0, 0), out, 96)
    for a in (45, 135, 225, 315):
        x, z = 0.72 * r * cos(radians(a)), 0.72 * r * sin(radians(a))
        k.turned([(0.006, 0.0), (0.006, 0.014)], stud, (x, 0, z), out, 12)
        k.turned([(0.012, 0.0201), (0.012, 0.024), (0.008, 0.027), (0, 0.028)], stud, (x, 0, z), out, 20)
    return k.object("Furniture and fittings • Round mirror", 40)


def cap(seed=1, hung=False):
    """A sailor's round cap of dark cloth, with its ribbon. The ribbon has no name on it. hung: it hangs by its rim from a peg at the origin, its crown to the room."""
    k = Kit()
    cloth, band = dull("Cap cloth", "1f2530", 0.92, 0.1, scale=700, bump=0.0006), dull("Cap ribbon", "121316", 0.45, 0.05)
    k.turned([(0, 0.002), (0.088, 0.0), (0.091, 0.004), (0.092, 0.036), (0.096, 0.042), (0.128, 0.058), (0.134, 0.066), (0.130, 0.073), (0.085, 0.079), (0, 0.080)], cloth, n=64)
    k.turned([(0.0925, 0.005), (0.0935, 0.007), (0.0935, 0.033), (0.0925, 0.035)], band, n=64)
    for s in (-1, 1):
        k.box(-0.010 + 0.014 * s, 0.010 + 0.014 * s, 0.090, 0.170, 0.0012, 0.0024, band, 0)
    o = k.object("Furniture and fittings • Cap", 40)
    if hung:
        # Tipped forward until its crown looks into the room, with the inner band over the peg.
        o.data.transform(Matrix.Translation((0, 0.050, 0.004)) @ Matrix.Rotation(radians(74), 4, "X") @ Matrix.Translation((0, -0.086, 0)))
    return o


def kitbag(seed=1):
    """A sailor's long canvas bag hung by its cord from a peg at the origin, half full, so that it settles into folds."""
    k, rnd = Kit(), random.Random(seed)
    cloth, cord = canvas("Kit bag canvas", "cfc7b2"), canvas("Kit bag cord", "a79a7c")
    n, rows, p, q = 72, [], rnd.uniform(0, 6), rnd.uniform(0, 6)
    for t in np.linspace(0, 1, 44):
        fill = 1 - 0.80 * np.exp(-(t / 0.13) ** 1.5)                         # gathered at the neck
        end = 1.0 if t < 0.93 else np.sqrt(max(0.0, 1 - ((t - 0.93) / 0.07) ** 2 * 0.98))
        r = 0.152 * fill * end * (1 + 0.05 * sin(5.0 * t + p))
        pleat = 0.23 * np.exp(-t / 0.16)
        a = np.arange(n) * 2 * pi / n
        slack = 0.045 * np.sin(3 * a + 7 * t + p) * (1 - t) ** 0.7 + 0.030 * np.sin(2 * a - 11 * t + q) + 0.018 * np.sin(31 * t + 2 * a + p) * np.exp(-((t - 0.62) / 0.16) ** 2)
        rr = r * (1 + pleat * np.sin(11 * a + p) + slack)
        rows.append(np.stack([rr * np.cos(a), np.minimum(0.0, rr * np.sin(a) * 0.86 - 0.112) , np.full(n, -0.13 - 0.66 * t)], 1))
    k.grid(np.array(rows), cloth, True)
    k.add(rows[-1], [tuple(range(n))], cloth)
    y = float(rows[0][:, 1].mean())
    for s in (-1, 1):
        k.tube([(0.006 * s, 0.0, 0.008), (0.012 * s, y * 0.5, -0.05), (0.020 * s, y, -0.13), (0.026 * s, y - 0.02, -0.17)], 0.0035, cord, 7)
    k.tube([(0.034 * cos(a), y + 0.034 * sin(a), -0.158) for a in np.linspace(0, 2 * pi, 28)[:-1]], 0.0045, cord, 7, closed=True)
    return k.object("Furniture and fittings • Kit bag", 60)


def buckets(n=3, pitch=0.34):
    """Fire buckets, painted red, side by side on a rail of hooks."""
    k = Kit()
    red, white_, black = enamel("Fire bucket red", "8e2219", 0.10, 0, 0.35, 0.3), enamel("Fire bucket inside", "c9c2b2", 0.08, 0, 0.5, 0.2), iron("Bench iron", "2a2c2b", 0.05)
    k.box(-n * pitch / 2, n * pitch / 2, -0.020, 0, -0.045, 0.045, oak(), 0.003)
    for i in range(n):
        x, y = (i - (n - 1) / 2) * pitch, -0.165
        k.tube([(x, -0.02, 0.018), (x, -0.075, 0.012), (x, -0.130, -0.004), (x, -0.168, 0.004), (x, -0.182, 0.030)], 0.006, black, 10)
        lean = 0.035 * sin(3.1 * i + 1)                                      # no two hang quite level
        foot, top = np.array([x + lean, y + 0.012, -0.47]), np.array([x, y, -0.215])
        axis = top - foot
        k.turned([(0.0, 0.004), (0.098, 0.004), (0.101, 0.0), (0.103, 0.012), (0.142, 0.250), (0.147, 0.256), (0.146, 0.262)], red, foot, axis, 56)
        k.turned([(0.146, 0.262), (0.140, 0.258), (0.101, 0.014), (0.0, 0.012)], white_, foot, axis, 56)
        k.turned([(0.1205, 0.105), (0.1235, 0.108), (0.1240, 0.114), (0.1215, 0.117)], red, foot, axis, 56)
        d = axis / np.linalg.norm(axis)
        rim = foot + d * 0.245
        k.tube([rim + np.array([0.145 * cos(a), 0, 0]) + d * (0.232 * sin(a)) + np.array([0, -0.004 * sin(a), 0]) for a in np.linspace(0, pi, 30)], 0.0042, black, 9)
        for s in (-1, 1):
            k.turned([(0, -0.004), (0.012, -0.004), (0.012, 0.004), (0, 0.004)], black, rim + np.array([0.143 * s, 0, 0]), (1, 0, 0), 16)
    return k.object("Furniture and fittings • Fire buckets", 40)


def folded(wide=0.50, deep=0.34, high=0.10, colour="6f6a60", seed=1):
    """A wool blanket folded by hand: each fold a fat roll at the front that has slipped a little on the one below, open at the back, the top one sunk where a hand
    pressed it."""
    k, rnd = Kit(), random.Random(seed)
    wool = M.suiting("Wool blanket " + colour, colour, 0.13, 0.35, 0.98)
    z, n = 0.0, 46
    for i in range(4):
        h, w, d = high / 4 * rnd.uniform(0.92, 1.12), wide * rnd.uniform(0.95, 1.0), deep * rnd.uniform(0.94, 1.0)
        dx, dy, turn, ph = rnd.uniform(-0.010, 0.010), rnd.uniform(-0.010, 0.010), radians(rnd.uniform(-2.0, 2.0)), [rnd.uniform(0, 6) for _ in range(4)]
        r = h / 2
        # From the roll at the front to the open edge at the back: how thick the fold is there, and how far its two halves stand apart.
        run = np.concatenate([r * (1 - np.cos(np.linspace(0, pi / 2, 12))), np.linspace(r, d - r / 2, n - 20)[1:-1], d - r / 2 + r / 2 * np.sin(np.linspace(0, pi / 2, 10))])
        thick = np.where(run < r, np.sqrt(np.maximum(0, r * r - (r - run) ** 2)), r)
        tail = np.clip((run - (d - r / 2)) / (r / 2), 0, 1)
        lip = 0.5 * (1 - np.sqrt(np.maximum(0, 1 - tail ** 2)))
        gap = 0.0009 * np.clip((run - 0.55 * d) / (0.2 * d), 0, 1)
        ends = 1 - r * 1.1 / (w / 2) * (1 - np.sin(np.linspace(0, pi / 2, 7)))
        for side in (-1, 1):
            outer, inner = [], []
            for x in (*ends[::-1] * -1, *np.linspace(-ends[0], ends[0], 40)[1:-1], *ends):
                hem = 0.42 + 0.58 * np.sqrt(max(0.0, 1 - max(0.0, (abs(x) - ends[0]) / (1 - ends[0])) ** 2))      # the end is a turned edge, round and not cut
                wave = 0.0013 * sin(5 * x + ph[1]) * np.sin(9 * run + ph[2]) + 0.0009 * sin(13 * x + ph[3])
                sag = -0.0045 * (i / 3) * np.exp(-(x / 0.5) ** 2) * np.sin(pi * run / d) - 0.003 * (i / 3) * abs(x) ** 6
                mid = z + r + wave + sag
                px = x * (w / 2 - 0.012 * np.maximum(0, 1 - run / 0.03) ** 2) + 0.003 * np.sin(7 * run + ph[0]) + side * 0.0012
                py = run - d / 2 + 0.0022 * sin(4 * x + ph[3]) + (0.004 * tail if side > 0 else 0)
                at = lambda up: np.stack([dx + px * cos(turn) - py * sin(turn), dy + px * sin(turn) + py * cos(turn), up], -1)
                outer.append(at(mid + side * thick * hem * (1 - lip)))
                inner.append(at(mid + side * (gap + (thick - gap) * lip * hem)))
            outer, inner = np.array(outer), np.array(inner)
            k.grid(outer, wool, False, side < 0)
            k.grid(inner, wool, False, side > 0)
            k.grid(np.stack([outer[:, -1], inner[:, -1]], 1), wool, False, side < 0)
            for e in (0, -1):
                k.grid(np.stack([outer[e], inner[e]]), wool, False, (side > 0) == (e == 0))
        z += h * 0.985
    return k.object("Furniture and fittings • Folded blanket", 60)


def towel(colour="e8e3d4", seed=1):
    """A towel on a peg: gathered at the hook, which is at the origin, and falling in folds."""
    k, rnd = Kit(), random.Random(seed)
    linen, stripe = canvas("Towel " + colour, colour), canvas("Towel stripe", "44566b")
    p = rnd.uniform(0, 6)
    rows = []
    for t in np.linspace(0, 1, 26):
        half = 0.016 + 0.138 * min(1.0, t * 1.7) ** 0.6
        rows.append([(u * half, -0.018 - 0.020 * t ** 0.5 * (0.5 + 0.5 * cos(5.5 * u + p)) - 0.006 * cos(11 * u + p), 0.012 - 0.56 * t - 0.018 * abs(u) * (1 - t)) for u in np.linspace(-1, 1, 41)])
    k.grid(rows[:22], linen)
    k.grid(rows[21:24], stripe)
    k.grid(rows[23:], linen)
    o = k.object("Furniture and fittings • Towel", 60)
    m = o.modifiers.new("Cloth", "SOLIDIFY")
    m.thickness, m.offset = 0.0022, 0
    return o


def scales():
    """A platform scale for goods: cast iron, with a brass beam."""
    k = Kit()
    grey, brass, black = iron("Scale grey", "46524e", 0.12), BRASS(), iron("Bench iron", "2a2c2b", 0.05)
    k.box(-0.30, 0.30, -0.62, 0.10, 0.055, 0.125, grey, 0.012)
    k.box(-0.285, 0.285, -0.60, 0.05, 0.125, 0.150, black, 0.008)
    for i in range(9):
        k.box(-0.27, 0.27, -0.585 + i * 0.07, -0.555 + i * 0.07, 0.150, 0.153, grey, 0.001)
    for x in (-0.24, 0.24):
        for y in (-0.52, 0.03):
            k.turned([(0, -0.016), (0.050, -0.016), (0.052, 0), (0.050, 0.016), (0, 0.016)], black, (x, y, 0.052), (1, 0, 0), 28)
    k.box(-0.16, 0.16, 0.10, 0.20, 0.055, 1.00, grey, 0.016)
    k.box(-0.19, 0.19, 0.085, 0.215, 1.00, 1.05, grey, 0.010)
    for x in (-0.17, 0.17):
        k.box(x - 0.014, x + 0.014, 0.13, 0.17, 1.05, 1.21, grey, 0.005)
    k.box(-0.40, 0.33, 0.143, 0.157, 1.165, 1.200, brass, 0.003)
    k.box(0.05, 0.10, 0.128, 0.172, 1.152, 1.225, brass, 0.006)
    k.tube([(-0.38, 0.150, 1.165), (-0.38, 0.150, 0.90)], 0.005, brass, 8)
    for i in range(3):
        k.turned([(0, 0), (0.045, 0), (0.045, 0.018), (0, 0.018)], black, (-0.38, 0.150, 0.86 + i * 0.020), n=32)
    return k.object("Furniture and fittings • Platform scale", 35)


def trolley():
    """A stretcher on wheels, made up with a clean sheet."""
    k = Kit()
    tube, tyre, linen = white(), dull("Trolley tyre", "2b2a29", 0.75, 0.1), canvas("Sheet", "efece2")
    w, d = 1.00, 0.27
    k.tube(spline([(-w, -d, 0.80), (0, -d, 0.80), (w, -d, 0.80)], 6), 0.014, tube, 10)
    k.tube(spline([(-w, d, 0.80), (0, d, 0.80), (w, d, 0.80)], 6), 0.014, tube, 10)
    for x in (-w, w):
        k.tube(spline([(x, -d, 0.80), (x * 1.05, -d * 0.7, 0.86), (x * 1.05, d * 0.7, 0.86), (x, d, 0.80)], 24), 0.014, tube, 10)
    for x in (-0.78, 0.78):
        for y in (-d, d):
            k.tube([(x, y, 0.80), (x, y, 0.16)], 0.014, tube, 10)
            k.turned([(0.035, -0.012), (0.068, -0.013), (0.078, -0.009), (0.080, 0), (0.078, 0.009), (0.068, 0.013), (0.035, 0.012)], tyre, (x, y, 0.08), (0, 1, 0), 40)
            k.turned([(0, -0.016), (0.040, -0.009), (0.040, 0.009), (0, 0.016)], tube, (x, y, 0.08), (0, 1, 0), 28)
            for s in (-1, 1):
                k.tube([(x, y, 0.175), (x, y + s * 0.022, 0.160), (x, y + s * 0.022, 0.075)], 0.006, tube, 8)
        k.tube([(x, -d, 0.30), (x, d, 0.30)], 0.011, tube, 10)
    for y in (-d, d):
        k.tube([(-0.78, y, 0.30), (0.78, y, 0.30)], 0.011, tube, 10)
    pad(k, 1.94, 0.52, 0.085, linen, Matrix.Translation((0, 0, 0.812)), 0.15)
    pad(k, 0.34, 0.44, 0.080, linen, Matrix.Translation((-0.74, 0, 0.905)) @ Matrix.Rotation(radians(5), 4, "Y"), 0.9)
    q = []
    for y, z in ((-0.300, 0.60), (-0.302, 0.70), (-0.296, 0.84), (-0.268, 0.908), (-0.12, 0.917), (0.12, 0.917), (0.268, 0.908), (0.296, 0.84), (0.302, 0.70), (0.300, 0.62)):
        q.append([(x, y + 0.006 * sin(14 * x) * (z < 0.86), z + 0.0025 * sin(23 * x + 9 * y)) for x in np.linspace(-0.42, 0.93, 60)])
    k.grid(q, linen, flip=True)
    return k.object("Furniture and fittings • Stretcher trolley", 45)


# ---------------------------------------------------------------- setting out

class Room:
    """Sets pieces down in a building's own coordinates. Copies share one mesh."""

    def __init__(self, group, level):
        self.group, self.z, self.made = group, level, {}

    def __call__(self, make, x, y, turn=0.0, z=0.0, *a, scale=1.0, **b):
        key = (make.__name__, a, tuple(sorted(b.items())))
        if key not in self.made:
            got = make(*a, **b)
            self.made[key] = got if isinstance(got, list) else [got]
        m = Matrix.Translation((x, y, self.z + z)) @ Matrix.Rotation(radians(turn), 4, "Z")
        for first in self.made[key]:
            o = first if not first.users_collection else bpy.data.objects.new(first.name, first.data)
            self.group.objects.link(o)
            o.matrix_world = m @ Matrix.Scale(scale, 4)


def fold_back(objects, near=1.7, skin=0.035):
    """Every palm and aspidistra feels for the walls, glass and furniture round it. A frond that would pass through is bent short of them and a little upward."""
    from mathutils.bvhtree import BVHTree

    def corners(o):
        c = np.array([o.matrix_world @ Vector(v) for v in o.bound_box])
        return c.min(0), c.max(0)

    objects = [o for o in objects if o.type == "MESH" and len(o.data.polygons)]
    plants = [o for o in objects if any(k in o.name for k in ("• Kentia", "• Aspidistra"))]
    solid = [(o, *corners(o)) for o in objects if o not in plants] if plants else []
    for plant in plants:
        m = np.array(plant.matrix_world)
        x, y, z0 = m[:3, 3]
        V, F, n = [], [], 0
        for o, low, high in solid:
            if low[0] > x + near or high[0] < x - near or low[1] > y + near or high[1] < y - near or low[2] > z0 + 2.7 or high[2] < z0 + 0.1:
                continue
            me = o.data
            me.calc_loop_triangles()
            v, f = np.empty(3 * len(me.vertices), np.float32), np.empty(3 * len(me.loop_triangles), np.int32)
            me.vertices.foreach_get("co", v)
            me.loop_triangles.foreach_get("vertices", f)
            w, f = v.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3], f.reshape(-1, 3)
            t = w[f]
            f = f[((t.min(1) < (x + near, y + near, z0 + 2.7)) & (t.max(1) > (x - near, y - near, z0 + 0.1))).all(1)]
            V.append(w)
            F.append(f + n)
            n += len(w)
        if not n:
            continue
        V, F = np.concatenate(V), np.concatenate(F)
        used, F = np.unique(F, return_inverse=True)
        tree = BVHTree.FromPolygons(V[used].tolist(), F.reshape(-1, 3).tolist())
        tall = max(q[2] for q in plant.bound_box) * m[2, 2]
        turns, rises = 48, np.arange(0.42, max(0.6, tall + 0.1), 0.12)
        free = np.full((len(rises), turns), near)
        for i, h in enumerate(rises):
            for j in range(turns):
                a = 2 * pi * j / turns
                hit = tree.ray_cast(Vector((x, y, z0 + h)), Vector((cos(a), sin(a), 0)), near)
                free[i, j] = hit[3] if hit[0] else near
        # A frond is as broad as a hand's breadth or two, so each direction takes the least of its neighbours.
        free = np.minimum.reduce([np.roll(np.pad(free, ((1, 1), (0, 0)), "edge")[1 + k:len(rises) + 1 + k], s, 1) for k in (-1, 0, 1) for s in (-2, -1, 0, 1, 2)]) - skin
        v = np.empty(3 * len(plant.data.vertices), np.float32)
        plant.data.vertices.foreach_get("co", v)
        w = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        d = w[:, :2] - (x, y)
        r, h = np.hypot(*d.T), w[:, 2] - z0
        if free.min() < 0.23:
            print("PLANT", plant.name, "stands", round(float(free.min()), 2), "m from a wall or a chair at", round(float(x), 2), round(float(y), 2), flush=True)
        most = np.maximum(0.12, free[np.clip(np.rint((h - rises[0]) / 0.12).astype(int), 0, len(rises) - 1), np.rint(np.arctan2(d[:, 1], d[:, 0]) / (2 * pi) * turns).astype(int) % turns])
        soft = 0.55 * most
        bent = np.where((h > 0.40) & (r > soft), soft + (most - soft) * (1 - np.exp(-(r - soft) / np.maximum(most - soft, 1e-3))), r)
        moved = r - bent
        if moved.max() < 0.02:
            continue
        w[:, :2] = (x, y) + d * (bent / np.maximum(r, 1e-6))[:, None]
        w[:, 2] += 0.30 * moved
        plant.data = plant.data.copy()
        plant.data.vertices.foreach_set("co", ((w - m[:3, 3]) @ np.linalg.inv(m[:3, :3]).T).astype(np.float32).ravel())
        plant.data.update()


def worked(room, x, y, turn, machine=True, seat="1d1b1a", typed=False):
    """A desk in use: typewriter, lamp and papers on it, and a chair pushed back a little behind."""
    room(desk, x, y, turn)
    c, s = cos(radians(turn)), sin(radians(turn))
    at = lambda u, v: (x + c * u - s * v, y + s * u + c * v)
    room(desk_things, *at(-0.18, 0.06), turn + 180, 0.7545)
    room(desk_lamp, *at(-0.58, -0.16), turn + 200, 0.7545)
    if machine:
        room(office_typewriter, *at(0.46, 0.04), turn + 4, 0.7545, typed)
        room(telephone, *at(-0.62, 0.22), turn + 168, 0.7545)
    room(lariana, *at(0.05, 0.72), turn - 9, 0.0, seat)


def customs(group, uv, level):
    """A clerk's desk in the well of the stair, facing the visitor, and what a customs hall has on its walls."""
    room = Room(group, level)
    worked(room, *uv(0.0, 6.02), -45)
    room(chart, *uv(-2.745, 4.78), 45, 1.68)
    room(notices, *uv(0.0, 2.555), 135, 1.62, 1.0, 0.7, 4)
    room(bench, *uv(0.0, 2.87), 135, 0.0, 1.80, False)
    room(clock, *uv(-0.55, 8.395), -45, 3.45)
    room(aspidistra, *uv(-2.40, 5.18), 20, 0.0, 1, "e3ddcb")
    room(aspidistra, *uv(1.18, 6.95), 80, 0.0, 2, "3f5b4b")


def hospital(group, level, cx=0.0):
    """Benches along the walls of the stairs, palms by the glass, the porter's desk beside the doors and a stretcher ready. cx is the middle of the hall."""
    room = Room(group, level)
    room(bench, cx - 2.14, -20.4, 90, 0.0, 2.40)
    room(bench, cx + 2.14, -21.5, 270, 0.0, 1.80)
    room(trolley, cx + 2.16, -24.05, 90)
    worked(room, cx - 3.25, -24.20, 90, False, "e6dfcd")
    for x, seed, high in ((-2.40, 1, 2.20), (2.40, 5, 1.72)):
        room(kentia, cx + x, -25.85, 40 * seed, 0.0, seed, high, "3a4a3e")
    room(clock, cx - 2.495, -22.60, 90, 2.42)
    room(notices, cx + 2.495, -21.70, 270, 1.66, 0.90, 0.62, 5)
    for x, seed in ((-2.12, 3), (2.12, 4)):
        room(aspidistra, cx + x, -17.55, 70 * seed, 0.0, seed, "e3ddcb")


def hotel(group, ground, first, console, chairs=()):
    """The hotel of 1938: Fontana Arte's lamps in the hall and the salone, Terragni's chairs round the carpet, palms. The rest of its furniture is in hotel.py."""
    room = Room(group, ground)
    room(santelia, 32.30, -1.40, 82, 0.01, "5a221d")
    room(santelia, 34.22, -1.32, 278, 0.01, "5a221d")
    room(settee, 33.22, -2.66, 180, 0.01, 2, "2f463a")
    room(low_table, 33.25, -1.36, 0, 0.01)
    room(ashtray, 31.55, -2.40, 0)
    room(luminator, 28.80, -0.62, 0)
    room(ponti, 32.6, -1.95, 0, 4.46 - ground, 0.62)
    room(ponti, 35.2, -4.6, 0, 4.46 - ground, 0.62)
    room(bilia, 29.70, -3.20, 0, 1.081)
    # The desk: register, bell and inkstand towards the guest, the blotter by the clerk's hand, the keys on the rack behind. The rack's face
    # stands 0.20 from its wall, and its pigeonholes are 0.14 apart and 0.19 high, as hotel.py sets them out.
    import desk
    room(desk.register, 29.72, -2.30, 267, 1.081)
    room(desk.bell, 29.86, -2.76, 0, 1.081)
    room(desk.inkstand, 29.63, -1.74, 94, 1.081)
    room(desk.blotter, 29.60, -2.76, 70, 1.081)
    room(desk.keys, 28.62, -3.75, 90, 1.32, tuple((n + 1, round(0.075 + 0.14 * (n % 5), 3), round(0.018 + 0.19 * (3 - n // 5), 3)) for n in range(19)))
    room(kentia, 36.12, -6.72, 20, 0.0, 2, 2.3, "3a4a3e")
    # The dining room and the reading room: Terragni's chair in green lacquer, Ponti's lamps above the tables.
    for x, y, turn, z in chairs:
        room(lariana, x, y, turn, z - ground, "2c3b31")
    for x in (25.0, 19.9, 14.9):
        for y in (-1.95, -5.2):
            room(ponti, x, y, 0, 4.46 - ground, 0.56)
    room(aspidistra, 27.72, -3.62, 30, 0.0, 2, "e3ddcb")
    room = Room(group, first)
    room(settee, 40.2, 0.66, 180, 0.011, 3, "2f463a")
    room(ponti, 40.17, 2.15, 0, 9.55 - first, 0.72)
    room(luminator, 42.05, 5.62, 0)
    room(bilia, 40.62, console, 0, 0.831)
    room(aspidistra, 41.42, console, 70, 0.831, 2, "3f5b4b")


def villa(group, level, ceiling):
    """The sitting room and the dining table of an official's flat, type A. Whether such flats were let furnished is not known. This is what a
    tenant with a Milan catalogue would have sent for."""
    room = Room(group, level)
    # A settee against the west wall looks through the curtain to the dining table; two armchairs face it across the carpet
    room(carpet, 20.16, 3.02, 90, 0.004, 2.60, 1.95)
    room(settee, 19.30, 3.02, 90, 0.004, 2, "2f463a")
    room(santelia, 21.02, 2.36, -104, 0.014, "5a221d")
    room(santelia, 20.96, 3.66, -76, 0.014, "5a221d")
    room(low_table, 20.22, 3.00, 90, 0.0145)
    room(luminator, 19.06, 1.98, 0, 0.004)
    room(ponti, 24.25, 2.45, 0, ceiling - level, 1.60)
    room(mirror, 20.42, 5.385, 0, 1.52, 0.33)
    for x, y, turn in ((23.75, 1.70, 184), (24.75, 1.72, 177), (23.75, 3.20, 3), (24.75, 3.18, -4), (25.44, 2.45, 268)):
        room(lariana, x, y, turn, 0.004, "2c3b31")
    room(aspidistra, 21.50, 0.78, 40, 0.004, 1, "e3ddcb")
    # The front bedroom of the other flat: a cabinet and a lamp on each side of the bed, a rug to step on to
    for y in (2.22, 4.60):
        room(night_table, 7.07, y, 90, 0.004)
        room(bilia, 6.89, y, 0, 0.564)
    room(carpet, 4.35, 2.95, 90, 0.004, 1.90, 1.05, "a8946c", ("7a2f28", "2f463a", "2a2927"))
    room(mirror, 7.08, 3.42, -90, 1.72, 0.30)


def villa_b1(group, level, side, k, high, low):
    """The movable things in one flat of type B.1. side sets out the left flat or its mirror image, k is 0 or 1."""
    room = Room(group, level)
    put = lambda make, x, y, turn, z=0.004, *a, **b: room(make, *side.map(x, y), side.turn(turn), z, *a, **b)
    chairs, cloth = (("7a4a2c", "3a4a5a"), ("1d1b1a", "7a2f28"))[k]
    # Sitting room, 4.25 m by 4.45: a settee facing two armchairs across a carpet, away from the window's draught
    put(carpet, 9.62, 2.42, 90, 0.004, 2.75, 1.95, "b9a27a", (cloth, "2f463a", "2a2927"))
    put(settee, 11.14, 2.42, -90, 0.004, 2, ("2f463a", "5b4a36")[k])
    put(santelia, 8.42, 1.72, 106, 0.014, cloth if k else "5a221d")
    put(santelia, 8.40, 3.16, 72, 0.014, cloth if k else "5a221d")
    put(low_table, 9.74, 2.44, 90, 0.0145)
    put(luminator, 11.34, 4.42, 0)
    put(kentia, 7.86, 0.92, 25, 0.004, 2 + k, 1.75)
    put(aspidistra, 11.22, 0.84, 130, 0.004, 3 + k, "e3ddcb")
    # Dining room, in the round end
    for x, y, turn in ((2.22, 3.76, 183), (3.18, 3.78, 176), (2.24, 5.24, 2), (3.20, 5.22, -5), (1.48, 4.50, 90), (3.98, 4.48, 264)):
        put(lariana, x, y, turn, 0.004, chairs)
    put(ponti, 2.72, 4.50, 0, low - level, 0.95)
    # Hall
    put(runner, 5.92, 4.45, 0, 0.004, 2.60, 1.05)
    put(hatstand, 6.62, 5.02, 20)
    put(mirror, 6.99, 3.55, -90, 1.55, 0.33)
    # Main bedroom
    put(carpet, 14.05, 2.72, 90, 0.004, 2.60, 0.95, "a8946c", ("2f463a", cloth, "2a2927"))
    for y in (1.53, 3.91):
        put(night_table, 16.27, y, 90)
        put(bilia, 16.09, y, 0, 0.564)
    put(mirror, 15.05, 4.84, 0, 1.52, 0.36)
    put(lariana, 15.02, 4.02, 182, 0.004, chairs)
    # The two rooms at the back
    put(night_table, 9.42, 8.70, -90)
    put(bilia, 9.60, 8.70, 0, 0.564)
    put(night_table, 16.27, 7.48, 90)
    put(bilia, 16.09, 7.48, 0, 0.564)
    put(lariana, 13.95, 9.42, 180, 0.004, chairs)


def night_table():
    """A low walnut cabinet with round front corners, a drawer and an open shelf."""
    k = Kit()
    w, d, high, r = 0.23, 0.36, 0.56, 0.07
    wood, brass = walnut(), BRASS()
    rim = [(-w, 0.0), (w, 0.0)] + [(w - r + r * cos(t), d - r + r * sin(t)) for t in np.linspace(0, pi / 2, 9)] + [(-w + r - r * sin(t), d - r + r * cos(t)) for t in np.linspace(0, pi / 2, 9)]
    k.slab(rim, 0.0, 0.05, enamel("Cabinet plinth", "2a2522", 0.3, 0.0, 0.3, 0.2), 2)
    k.slab(rim, 0.05, 0.075, wood, 2)
    k.slab(rim, 0.34, high - 0.02, wood, 2)
    k.slab([(x * 1.03, y * 1.02) for x, y in rim], high - 0.0199, high, wood, 2)
    for x in (-w, w - 0.018):
        k.box(x, x + 0.018, 0.0, d - r, 0.075, 0.34, wood, 0.002)
    k.box(-w + 0.018, w - 0.018, 0.0, 0.012, 0.075, 0.34, wood, 0.001)
    k.box(-w + r, w - r, d, d + 0.012, 0.365, high - 0.045, wood, 0.003)
    k.turned([(0, 0), (0.007, 0), (0.007, 0.010), (0.013, 0.017), (0.013, 0.023), (0, 0.027)], brass, (0, d + 0.011, 0.44), (0, 1, 0), 20)
    return k.object("Furniture and fittings • Night table", 40)


def bedside(seed=1):
    """A white cabinet beside a bed: a drawer, a door, a slab of marble, and what a man in bed keeps by him."""
    k, rnd = Kit(), random.Random(seed)
    w, d = 0.17, 0.16
    look, brass, stone = white(), BRASS(), pick("Cabinet marble", lambda f: M.marble(f, ("d9d6cf",), 0.12, keep=0.8, wear=0.2))
    k.box(-w, w, -d, d, 0.13, 0.735, look, 0.004)
    for x in (-w + 0.016, w - 0.016):
        for y in (-d + 0.016, d - 0.016):
            k.turned([(0, 0), (0.011, 0), (0.015, 0.13), (0, 0.13)], look, (x, y, 0), n=16)
    k.box(-w - 0.010, w + 0.010, -d - 0.012, d + 0.004, 0.736, 0.754, stone, 0.004)
    k.box(-w + 0.014, w - 0.014, -d - 0.008, -d + 0.004, 0.590, 0.715, look, 0.003)
    k.box(-w + 0.014, w - 0.014, -d - 0.008, -d + 0.004, 0.150, 0.572, look, 0.003)
    knob = [(0, 0), (0.006, 0), (0.006, 0.010), (0.012, 0.016), (0.012, 0.022), (0, 0.026)]
    k.turned(knob, brass, (0, -d - 0.007, 0.652), (0, -1, 0), 20)
    k.turned(knob, brass, (w - 0.040, -d - 0.007, 0.400), (0, -1, 0), 20)
    # An enamelled mug with a blue rim, and for some of them a book.
    x, y = rnd.uniform(-0.09, 0.09), rnd.uniform(0.0, 0.06)
    blue = enamel("Enamel blue", "26406e", 0.05, 0, 0.3, 0.18)
    k.turned([(0, 0.755), (0.036, 0.755), (0.040, 0.762), (0.040, 0.835), (0.037, 0.835), (0.037, 0.765), (0, 0.762)], look, (x, y, 0), n=40)
    k.turned([(0.0405, 0.829), (0.0425, 0.834), (0.0405, 0.838), (0.0365, 0.837)], blue, (x, y, 0), n=40)
    a = rnd.uniform(-0.6, 0.6)
    k.tube(spline([(x + r * cos(a), y - r * sin(a), z) for r, z in ((0.040, 0.822), (0.062, 0.818), (0.066, 0.795), (0.056, 0.775), (0.040, 0.772))], 24), 0.0042, look, 8)
    if seed % 3 != 0:
        x, y, a = -x * 0.8, -0.075, rnd.uniform(-0.35, 0.35)
        turn = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, "Z")
        k.box(-0.060, 0.060, -0.085, 0.085, 0.7550, 0.7575, dull("Cloth book " + "ab"[seed % 2], ("6d2f28", "3a4a5a")[seed % 2], 0.7, 0.08), 0.001, turn)
        k.box(-0.057, 0.057, -0.082, 0.082, 0.7575, 0.7745, dull("Book pages", "d9cfb4", 0.9, 0.06), 0.001, turn)
        k.box(-0.060, 0.060, -0.085, 0.085, 0.7745, 0.7770, dull("Cloth book " + "ab"[seed % 2], ("6d2f28", "3a4a5a")[seed % 2], 0.7, 0.08), 0.001, turn)
    return k.object("Furniture and fittings • Bedside cabinet", 40)


def folding_screen(leaves=3, wide=0.62, high=1.72, open_=13.0, seed=1):
    """A ward screen: white cotton gathered on rods between enamelled tubes, its leaves a little folded so that it stands. Runs along x from the origin."""
    k, rnd = Kit(), random.Random(seed)
    tube, cotton_ = white(), canvas("Screen cotton", "f0ece1")
    p, at = np.zeros(2), [np.zeros(2)]
    for i in range(leaves):
        a = radians(open_) * (1 if i % 2 == 0 else -1)
        p = p + np.array((cos(a), sin(a))) * wide
        at.append(p)
    for i, (a, c) in enumerate(zip(at, at[1:])):
        e = (c - a) / wide
        n = np.array((-e[1], e[0]))
        q = lambda s, z, o=0.0: (*(a + e * s + n * o), z)
        g = 0.013
        k.tube(spline([q(g, 0.02), q(g, high - 0.09), q(g + 0.02, high - 0.02), q(g + 0.09, high), q(wide - g - 0.09, high), q(wide - g - 0.02, high - 0.02), q(wide - g, high - 0.09), q(wide - g, 0.02)], 60), 0.0095, tube, 10)
        for z in (0.17, high - 0.13):
            k.tube([q(g, z), q(wide - g, z)], 0.005, tube, 8)
        for s in (g, wide - g):
            k.turned([(0, 0), (0.014, 0), (0.016, 0.012), (0.011, 0.026), (0, 0.026)], tube, q(s, 0), n=18)
        f, h = rnd.uniform(0, 6), rnd.uniform(0, 6)
        rows = []
        for z in np.linspace(0.145, high - 0.105, 40):
            t = (z - 0.145) / (high - 0.25)
            amp = 0.0075 * (0.75 + 0.5 * sin(pi * t)) * (1 - 0.5 * exp(-((t - 0.985) / 0.02) ** 2))
            rows.append([q(s, z, amp * sin(2 * pi * s / 0.037 + f + 0.6 * sin(3.1 * t + h) + 0.9 * sin(9 * s + h)) + 0.004 * sin(5 * s + 4 * t)) for s in np.linspace(g + 0.014, wide - g - 0.014, 190)])
        k.grid(np.array(rows), cotton_)
    return k.object("Furniture and fittings • Ward screen", 50)


def fever_chart(seed=1, days=0):
    """The card at the foot of a bed: squared paper on a black board. Faces -y, hangs from the origin. days: how many readings are drawn on it;
    a bed made up for the next man has a clean sheet."""
    k, rnd = Kit(), random.Random(seed)
    board, sheet, ink, red = enamel("Chart board", "1b1c1c", 0.06, 0, 0.3, 0.3), dull("Chart paper", "efe9d8", 0.9, 0.04), dull("Chart ink", "20242e", 0.8, 0.0), dull("Chart red", "96302a", 0.8, 0.0)
    k.box(-0.105, 0.105, -0.004, 0.0, -0.275, 0.0, board, 0.0015)
    k.box(-0.095, 0.095, -0.0052, -0.004, -0.262, -0.020, sheet)
    k.box(-0.030, 0.030, -0.0085, -0.004, -0.026, -0.006, CHROME(), 0.002)
    k.tube(spline([(0.0, -0.002, -0.002), (0.0, -0.008, 0.018), (0.0, 0.006, 0.028), (0.0, 0.016, 0.012)], 16), 0.0022, CHROME(), 6)
    for i in range(12):
        k.box(-0.085, 0.085, -0.00555, -0.0052, -0.245 + 0.0145 * i, -0.2446 + 0.0145 * i, ink)
    for i in range(15):
        k.box(-0.085 + 0.0121 * i, -0.0846 + 0.0121 * i, -0.00555, -0.0052, -0.245, -0.085, ink)
    # The printed head: the name of the sheet, then two ruled lines with their labels, and the days along the top of the squares.
    text(k, "TEMPERATURA", ink, 0.0115, (0.0, -0.00556, -0.038))
    for i, (word, x, c) in enumerate((("Nome", -0.0735, -0.060), ("Letto n.", -0.0705, -0.073))):
        text(k, word, ink, 0.0072, (x, -0.00556, -0.0525 - 0.0135 * i))
        k.box(c, 0.085 if i == 0 else -0.020, -0.00555, -0.0052, -0.0560 - 0.0135 * i, -0.0557 - 0.0135 * i, ink)
    for i in range(7):
        text(k, str(1 + i), ink, 0.0055, (-0.0729 + 0.0242 * i, -0.00556, -0.0795))
    z, line = rnd.uniform(-0.20, -0.14), []
    for i in range(2 * days):
        line.append((-0.082 + 0.0121 * i, -0.0058, z))
        z = min(-0.10, max(-0.235, z + rnd.uniform(-0.028, 0.024)))
    if line:
        k.tube(line, 0.0007, red, 5)
    return k.object("Furniture and fittings • Fever chart", 35)


def washing_stand():
    """An enamelled basin in a ring on three legs, with a jug under it and a towel over the rail."""
    k = Kit()
    look, blue = white(), enamel("Enamel blue", "26406e", 0.05, 0, 0.3, 0.18)
    ring = [(0.185 * cos(t), 0.185 * sin(t), 0.80) for t in np.linspace(0, 2 * pi, 49)[:-1]]
    k.tube(ring, 0.007, look, 8, True)
    for i in range(3):
        t = radians(90 + 120 * i)
        c, s = cos(t), sin(t)
        k.tube(spline([(0.185 * c, 0.185 * s, 0.80), (0.180 * c, 0.180 * s, 0.55), (0.165 * c, 0.165 * s, 0.28), (0.215 * c, 0.215 * s, 0.01)], 30), 0.007, look, 8)
    k.tube([(0.168 * cos(t), 0.168 * sin(t), 0.285) for t in np.linspace(0, 2 * pi, 49)[:-1]], 0.005, look, 8, True)
    k.turned([(0, 0.288), (0.166, 0.288), (0.166, 0.293), (0, 0.293)], look, n=48)
    k.turned([(0, 0.715), (0.085, 0.715), (0.150, 0.760), (0.188, 0.812), (0.212, 0.818), (0.213, 0.822), (0.186, 0.819), (0.146, 0.766), (0.083, 0.721), (0, 0.721)], look, n=72)
    k.turned([(0.2115, 0.8165), (0.2145, 0.8195), (0.2115, 0.8230), (0.2085, 0.8220)], blue, n=72)
    k.turned([(0, 0.294), (0.074, 0.294), (0.088, 0.330), (0.092, 0.400), (0.076, 0.480), (0.056, 0.530), (0.060, 0.575), (0.057, 0.575), (0.053, 0.530), (0, 0.45)], look, (0.01, 0.0, 0), n=56)
    k.turned([(0.0585, 0.571), (0.0620, 0.5755), (0.0565, 0.5775)], blue, (0.01, 0.0, 0), n=56)
    k.tube(spline([(0.066, 0, 0.555), (0.115, 0, 0.560), (0.142, 0, 0.500), (0.126, 0, 0.420), (0.098, 0, 0.385)], 30), 0.0065, look, 8)
    return k.object("Furniture and fittings • Washing stand", 45)


def ward(group, level, beds, wall, front):
    """The sick bay of the barracks. beds are (x, y, turn) at their heads: six along the wall at y = wall, one alone behind a screen, three in the alcove. front is the window wall."""
    room = Room(group, level)
    row, alone, alcove = beds[:6], beds[6], beds[7:]
    pitch = row[1][0] - row[0][0]
    for k, (x, y, turn) in enumerate(row):
        room(bedside, x + pitch / 2 + 0.006 * (-1) ** k, wall - 0.185, 1.2 * (-1) ** k, 0.0, 1 + k % 4)
        room(fever_chart, x - 0.10 + 0.05 * (k % 3), y - 1.88 - 0.017, 0, 0.735, 1 + k)
        if k in (1, 4):
            room(towel, x + 0.27, y - 0.012, 0, 1.015, "e8e3d4", 1 + k % 3)
    room(bedside, alone[0] + 0.10, alone[1] + 0.60, 90, 0.0, 3)
    room(fever_chart, alone[0] + 1.88 + 0.017, alone[1], 90, 0.735, 8)
    for k, (x, y, turn) in enumerate(alcove):
        if k < 2:
            room(bedside, x - 0.10, y - 0.60, 270, 0.0, 2 + k)
        room(fever_chart, x - 1.88 - 0.017, y + 0.05, 270, 0.735, 9 + k)
    # The two screens of the drawing: one keeps the door from the row, one the single bed from the door.
    room(folding_screen, -10.05, wall - 0.06, 270, 0.0)
    room(folding_screen, -11.93, front + 1.60, 0, 0.0, 3, 0.62, 1.72, 11.0, 2)
    room(washing_stand, -8.42, front + 0.34, 20)
    room(bench, -5.36, front + 0.24, 0, 0.0, 1.40, False)


def barracks(group, level, south, north, seats, rooms):
    """The long corridor: caps and kit bags on the pegs over the benches, fire buckets, a board, a clock, a bench or two more, and clerks' desks in the rooms.
    south and north are its two walls, seats the middles of the benches, rooms the places of the desks."""
    room = Room(group, level)
    for n, x in enumerate(seats):
        hook = lambda i: x + 0.84 - 0.28 * i
        for i in ((0, 1, 4), (1, 5), (0, 3, 4), (2, 6))[n % 4]:
            room(cap, hook(i), south + 0.100, 180 + 7 * (-1) ** i, 1.792, 1, True)
        for i, seed in (((3, 1), (6, 2)), ((3, 2),), ((6, 3),), ((4, 1), (0, 3)))[n % 4]:
            room(kitbag, hook(i), south + 0.110, 180 + 9 * (-1) ** seed, 1.792, seed)
        if n % 2 == 0:
            room(folded, x - 0.62, south + 0.24, 176, 0.459, 0.40, 0.26, 0.13, "8f9598", 2)
    for x in (22.6, -22.6):
        room(buckets, x, north, 0, 1.62)
    room(notices, 15.55, north, 0, 1.92, 1.0, 0.7, 6)
    room(notices, -15.55, north, 0, 1.92, 1.0, 0.7, 7)
    room(clock, 0.0, north, 0, 2.62)
    room(chart, -1.35, north, 0, 1.95)
    for x in (22.6, -22.6):
        room(bench, x, south + 0.27, 180, 0.0, 1.80, False)
    for k, (x, y, turn) in enumerate(rooms):
        worked(room, x, y, turn, k % 2 == 0, "2c3b31")


def council(group, level):
    """The council chamber of the town hall: Terragni's chairs round the green table, Fontana Arte's lamps above it, the map of the island."""
    room = Room(group, level)
    for k, x in enumerate((16.15, 16.95, 17.75, 18.55)):
        room(lariana, x + 0.03 * (-1) ** k, 40.66 - 0.06 * (k == 2), 180 + 3 * (k - 1.5), 0.0, "2c3b31")
        room(lariana, x, 42.70 + 0.07 * (k == 1), 2.5 * (k - 1), 0.0, "2c3b31")
    room(santelia, 19.50, 41.72, -96, 0.0, "2c3b31")
    room(lariana, 14.98, 39.82, 90, 0.0, "2c3b31")               # the spare one, by the window
    for x in (16.45, 18.25):
        room(ponti, x, 41.68, 0, 4.0, 0.75)
    room(chart, 14.612, 43.36, 90, 1.98, scale=1.28)
    room(clock, 19.788, 40.70, 270, 1.12, scale=0.44)
    room(kentia, 19.45, 43.72, 30, 0.0, 4, 2.2, "3a4a3e")


def regina(group, level):
    """The hall of the infantry barracks: an orderly's desk where the doors can be watched, a bench under the map of the island, hooks, a board and a clock."""
    room = Room(group, level)
    room(runner, 0.0, -1.95, 0, 0.0, 4.4, 1.30, "3b4a5e", "cfc6ae")
    room(bench, -4.93, -1.95, 90, 0.0, 2.40)
    room(chart, -5.285, -1.95, 90, 1.78)
    worked(room, 3.75, -2.55, 270, typed=True)
    room(bench, 1.86, 0.22, 0, 0.0, 1.10)                          # a hand and a half clear of the door beside it
    room(pegs, 1.86, 0.585, 0, 1.62, 5)
    room(notices, -2.05, 0.585, 0, 1.62, 0.90, 0.70, 6)
    room(clock, 0.0, 0.585, 0, 3.98)
    room(kentia, -4.80, 0.02, 15, 0.0, 3, 2.1, "8d4a30")
    room(aspidistra, 2.18, -4.08, 0, 0.0, 1, "e3ddcb")
    room(aspidistra, -2.18, -4.08, 120, 0.0, 2, "e3ddcb")
    # In the rooms off the passage, on the walls that the open doors show: pegs, a bench under them, and orders on a board
    for i, x in enumerate((17.7, 10.6, -10.6, -17.7, -24.2)):
        room(pegs, x + 0.066, -0.95, 90, 1.66, 6)
        room(bench, x + 0.08, -0.95, 90, 0.0, 1.60)
        room(notices, x + 0.066, -2.65, 90, 1.60, 0.90, 0.70, 7 + i)


def cinema(group, level, cx, cy, cases=()):
    """The foyer: two long settees following the curve of the wall, Chiesa's lamps beside them, a carpet from the street to the hall, and bills."""
    room = Room(group, level)
    room(runner, cx, 33.57, 0, 0.0, 4.25, 1.70, "7a2f28", "d8c49a")
    for side, a in ((-1, 168.7), (1, 11.3)):
        c, s = cos(radians(a)), sin(radians(a))
        room(settee, cx + 5.13 * c, cy + 5.13 * s, a - 90, 0.0, 3, "6a231f")
        room(luminator, cx + side * 5.28, cy - 0.12, 0)
        room(ashtray, cx + side * 4.45, cy + 0.02, 0)
    room(bill, cx - 3.24, 29.765, 180, 1.72, "OGGI/CINEMA/ORE 20 E 30", 0)
    room(bill, cx + 3.24, 29.765, 180, 1.95, "PROSSIMAMENTE/VARIETÀ/ORE 21", 1)
    room(santelia, cx - 3.75, 30.75, 200, 0.0, "2f463a")
    room(santelia, cx - 2.70, 30.75, 160, 0.0, "2f463a")
    room(kentia, cx - 4.62, 30.75, 30, 0.0, 2, 2.3, "3a4a3e")
    for (path, z), words, seed in zip(cases, ("STASERA/CINEMA/ORE 20 E 30", "TEATRO/PROSA/ORE 21"), (0, 2)):      # the two cases in the porch
        (x, y, _), (x1, y1, _) = path.map(0.5, 0, 0.0305), path.map(0.5, 0, 1.0305)
        room(bill, x, y, degrees(atan2(x1 - x, y - y1)), z - level, words, seed, scale=0.90)


def school(group, level):
    """The atrium of the school, furnished for children: low pegs, benches, the map of the island and plants."""
    room = Room(group, level)
    room(bench, 44.55, 17.72, 0, 0.0, 1.60)
    room(pegs, 44.55, 18.09, 0, 1.34, 7)
    room(bench, 48.28, 13.48, 180, 0.0, 1.80)
    room(chart, 48.28, 13.115, 180, 1.74)
    room(clock, 46.46, 13.115, 180, 3.18)
    room(kentia, 39.05, 17.35, 10, 0.0, 1, 2.3, "8d4a30")
    room(aspidistra, 40.10, 13.30, 50, 0.0, 2, "3f5b4b")
    room(aspidistra, 44.35, 13.25, 110, 0.0, 3, "3f5b4b")
