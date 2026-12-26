"""Battery PL 227 on Cape Cazzuni: four 102 mm guns in a row down the ridge, over the mouth of the bay of Portolago.

Local axes: y runs from the first gun to the fourth, roughly south-east along the crest, x to the right, towards the open sea.

* Four 102/35 guns, 66 m above the sea, against ships and aircraft: the navy's official history, Table I. The crest of the study's ground
  reaches 66 m a little to the north and falls away to the point.
* The pit and the gun: a photograph of 1942 of the crew at one of them, and one taken by the garrison that followed. No shield; a flat
  cement floor; a low lining with pale field stones heaped on it; the barrel built up in stepped tubes, two recoil cylinders side by side
  above the breech, a counterweight box beneath it; paths of beaten earth from pit to pit, and more pits lower down.

(inferred) The spacing of the pits, their width (no source gives it), the unseen parts of the mounting, the command post with its flag, and
the peacetime order of the place. The wartime pictures show helmets, netting and camouflage; this is the spring of 1938.
"""

from math import cos, pi, radians, sin

import numpy as np
from mathutils import Matrix
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import drystone
import stage
import materials as M
from gonia import begin, end
from kit import Body, Path

AT, TURN = (92.0, -5846.0), -145.0
ROW = [(0.0, 0.0), (2.0, 27.0), (-1.0, 54.0), (3.0, 82.0)]
R = 3.35                                                 # the cement floor
HIGH = 1.52                                              # from the floor to the gun's trunnions


def colours():
    return dict(gun=M.paint("Naval grey-green", "666c5f", 0.42, 0.0), dark=M.paint("Gun grey, in shade", "4b5047", 0.5), steel=M.paint("Bright steel", "a9a69d", 0.24, 1.0), brass=M.paint("Brass", "b08d45", 0.25, 1.0), leather=M.paint("Leather pad", "4a2f20", 0.5),
                cement=M.surface("Pit cement", "granular_concrete", "b0a48f", 0.5, 0.7, 0.004), lining=M.plaster("Pit lining", "a89b84", rough=0.93, grain=1.6, dust=0.5), deal=M.timber("Chest boards", "7d7b62", 0.8), rope=M.paint("Rope handle", "8f7d5c", 0.95), shell=M.paint("Shell grey", "7d8378", 0.4), band=M.paint("Shell band", "9c3a2a", 0.4),
                rubble=stage.rubble("Command post stone", ("a2977f", "8f8470", "b3a78e", "7f7563", "998d74", "8a7f69"), "b5a98f", 0.27), white=M.plaster("Whitewash", "ebe6da", rough=0.93, grain=1.1, dust=0.3), tar=M.paint("Tarred door", "3f4a3a", 0.45), black=M.paint("Black", "1d1c1a", 0.5))


def chest(o, cx, cy, z, t):
    """A chest for charges: each board its own, battens at the ends and across the lid, iron straps, and a rope to lift it by."""
    def place(u, v):
        return cx + u * cos(t) - v * sin(t), cy + u * sin(t) + v * cos(t)

    def bar(u0, v0, u1, v1, z0, z1, mat="deal", body=o.wood):
        body.slab(Polygon([place(u0, v0), place(u1, v0), place(u1, v1), place(u0, v1)]), z + z0, z + z1, mat, mat, under=mat)

    for v in (-0.40, 0.40):
        bar(-0.23, v - 0.035, 0.23, v + 0.035, 0.0, 0.035)                       # it stands on two battens
    for z0, z1 in ((0.035, 0.195), (0.198, 0.355)):
        for s in (-1, 1):
            bar(*((-0.24, -0.50, -0.219, 0.50) if s < 0 else (0.219, -0.50, 0.24, 0.50)), z0, z1)
            bar(-0.217, *((-0.498, -0.476) if s < 0 else (0.476, 0.498))[:1], 0.217, *((-0.498, -0.476) if s < 0 else (0.476, 0.498))[1:], z0, z1)
    for u0, u1 in ((-0.252, -0.086), (-0.083, 0.083), (0.086, 0.252)):
        bar(u0, -0.515, u1, 0.515, 0.357, 0.379)
    for v in (-0.36, 0.36):
        bar(-0.245, v - 0.03, 0.245, v + 0.03, 0.3785, 0.398)
        for s in (-1, 1):
            bar(*((-0.2435, v - 0.02, -0.239, v + 0.02) if s < 0 else (0.239, v - 0.02, 0.2435, v + 0.02)), 0.06, 0.352, "black", o.soft)
    for s in (-1, 1):
        ring = [(0.13 * cos(a), 0.27 + 0.085 * sin(a)) for a in np.linspace(pi, 2 * pi, 12)]
        o.soft.tube([(*place(u, s * (0.505 + 0.02 * sin(pi * i / 11))), z + h) for i, (u, h) in enumerate(ring)], 0.009, "rope", 8)
        for u in (-0.13, 0.13):
            o.soft.tube([(*place(u, s * 0.485), z + 0.27), (*place(u, s * 0.513), z + 0.27)], 0.016, "rope", 8)


def barrel(mats, group):
    """All that rises and falls: tube, jacket, breech, cylinders and sight. Its own z runs along the bore, y above it."""
    b = Body("Gun, elevating part", group, 0.003)
    # Tube and jacket in their steps, the slight swell of the muzzle, and the wooden tampion that closes it
    b.turned(0, 0, [(0.0, -1.33), (0.12, -1.33), (0.165, -1.30), (0.185, -1.24), (0.185, -0.98), (0.172, -0.96), (0.172, 0.30), (0.166, 0.32), (0.150, 0.98), (0.156, 0.985), (0.156, 1.03), (0.140, 1.04), (0.126, 1.72), (0.131, 1.725), (0.131, 1.76), (0.118, 1.77), (0.096, 2.36), (0.098, 2.42), (0.110, 2.48), (0.110, 2.54), (0.104, 2.555), (0.054, 2.555), (0.0, 2.555)], "gun", 48)
    b.turned(0, 0, [(0.050, 2.553), (0.066, 2.556), (0.066, 2.585), (0.050, 2.597), (0.012, 2.60), (0.012, 2.625), (0.0, 2.625)], "brass", 32)
    # Breech: the squared ring, the block hinged to the right with its lever
    b.cube(-0.215, -0.205, -1.36, 0.215, 0.205, -1.02, "gun")
    b.cube(-0.15, -0.14, -1.43, 0.15, 0.14, -1.355, "steel")
    b.turned(0.0, 0.0, [(0.0, -1.47), (0.05, -1.47), (0.055, -1.43), (0.0, -1.42)], "steel", 24)
    b.tube([(0.10, 0.0, -1.44), (0.24, 0.02, -1.45), (0.27, 0.10, -1.42), (0.27, 0.22, -1.40)], 0.014, "steel", 10)
    b.tube([(0.27, 0.21, -1.40), (0.27, 0.31, -1.395)], 0.021, "brass", 12)
    for y in (-0.15, 0.15):
        b.tube([(0.215, y, -1.36), (0.215, y, -1.44)], 0.024, "steel", 12)
    # Two cylinders above the jacket, their glands and end nuts, and the straps that hold them
    for x in (-0.095, 0.095):
        b.tube([(x, 0.275, -1.16), (x, 0.275, 0.62)], 0.078, "gun", 24)
        for z0, z1, r in ((-1.20, -1.10, 0.088), (0.55, 0.64, 0.088), (0.64, 0.685, 0.045), (-1.25, -1.20, 0.040)):
            b.tube([(x, 0.275, z0), (x, 0.275, z1)], r, "gun" if r > 0.05 else "steel", 24 if r > 0.05 else 6)
        b.tube([(x, 0.275, 0.68), (x, 0.275, 0.76)], 0.020, "steel", 12)
    for z in (-0.85, -0.25, 0.28):
        b.cube(-0.195, 0.10, z - 0.045, 0.195, 0.36, z + 0.045, "gun")
        for x in (-0.18, 0.18):
            b.tube([(x, 0.355, z), (x, 0.380, z)], 0.017, "steel", 6)
    # Cradle beneath, with its trunnions and the toothed arc
    b.cube(-0.165, -0.32, -0.92, 0.165, -0.12, 0.72, "gun")
    b.cube(-0.20, -0.20, -0.16, 0.20, 0.17, 0.16, "gun")
    b.tube([(-0.47, 0, 0), (0.47, 0, 0)], 0.082, "steel", 28)
    arc = [(-0.63 * cos(radians(a)), 0.63 * sin(radians(a))) for a in np.linspace(-12, 78, 28)]
    for (y0, z0), (y1, z1) in zip(arc, arc[1:]):         # a plate standing on edge, left of the cradle
        i0, i1 = (y0 * 0.86, z0 * 0.86), (y1 * 0.86, z1 * 0.86)
        for x, flip in ((-0.245, False), (-0.205, True)):
            f = [(x, y0, -z0), (x, y1, -z1), (x, i1[0], -i1[1]), (x, i0[0], -i0[1])]
            b.face(f if flip else f[::-1], "steel")
        b.face([(-0.245, y0, -z0), (-0.205, y0, -z0), (-0.205, y1, -z1), (-0.245, y1, -z1)], "steel")
        b.face([(-0.245, i1[0], -i1[1]), (-0.205, i1[0], -i1[1]), (-0.205, i0[0], -i0[1]), (-0.245, i0[0], -i0[1])], "steel")
    # The counterweight box under the breech
    b.cube(-0.20, -0.66, -1.31, 0.20, -0.33, -0.95, "gun")
    b.cube(-0.215, -0.345, -1.325, 0.215, -0.315, -0.935, "gun")
    for x in (-0.17, 0.17):
        b.cube(x - 0.02, -0.335, -1.28, x + 0.02, -0.20, -0.98, "gun")
    # Sight: a bar across, a telescope at either side, rubber eyecups
    b.tube([(-0.62, 0.30, 0.02), (0.62, 0.30, 0.02)], 0.022, "steel", 14)
    for x in (-0.60, 0.60):
        b.tube([(x, 0.36, -0.42), (x, 0.36, 0.30)], 0.030, "dark", 18)
        b.tube([(x, 0.36, 0.30), (x, 0.36, 0.42)], 0.041, "dark", 18)
        b.tube([(x, 0.36, -0.50), (x, 0.36, -0.42)], 0.038, "black", 18)
        b.cube(x - 0.035, 0.275, -0.03, x + 0.035, 0.345, 0.07, "steel")
    return b.make(mats)


def wheel(b, centre, r, axis, mat="steel"):
    """A hand wheel with four spokes and a turning handle."""
    c, a = np.array(centre, float), np.array(axis, float) / np.linalg.norm(axis)
    u = np.cross(a, (0, 0, 1.0) if abs(a[2]) < 0.9 else (1.0, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    at = lambda t, q=r: tuple(c + q * (cos(t) * u + sin(t) * v))
    b.tube([at(2 * pi * k / 28) for k in range(28)], 0.012, mat, 10, True)
    for k in range(4):
        b.tube([tuple(c), at(pi / 2 * k + 0.3)], 0.008, mat, 8)
    b.tube([tuple(c - 0.05 * a), tuple(c + 0.04 * a)], 0.024, mat, 14)
    p = np.array(at(0.9))
    b.tube([tuple(p), tuple(p + 0.10 * a)], 0.013, "brass", 10)


def carriage(mats, group):
    """All that turns: the two cheeks, the training gear, seats and foot plate. Its own y points along the barrel."""
    b = Body("Gun, turning part", group, 0.003)
    b.turned(0, 0, [(0.0, 0.70), (0.42, 0.70), (0.46, 0.73), (0.46, 0.84), (0.42, 0.87), (0.0, 0.87)], "gun", 48)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.30, sx * 0.355))
        side = [(-0.40, 0.86), (0.36, 0.86), (0.17, HIGH + 0.10), (0.09, HIGH + 0.155), (-0.09, HIGH + 0.155), (-0.17, HIGH + 0.10)]
        for x, flip in ((x0, True), (x1, False)):
            f = [(x, y, z) for y, z in side]
            b.face(f[::-1] if flip else f, "gun")
        for (y0, z0), (y1, z1) in zip(side, side[1:] + side[:1]):
            b.face([(x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0)], "gun")
        b.tube([(sx * 0.35, 0, HIGH), (sx * 0.43, 0, HIGH)], 0.135, "gun", 28)
        b.tube([(sx * 0.43, 0, HIGH), (sx * 0.455, 0, HIGH)], 0.10, "steel", 28)
        for k in range(8):
            t = pi / 4 * k
            b.tube([(sx * 0.425, 0.115 * cos(t), HIGH + 0.115 * sin(t)), (sx * 0.445, 0.115 * cos(t), HIGH + 0.115 * sin(t))], 0.011, "steel", 6)
        # A gear box and wheel for the layer on this side, his seat, and his foot plate
        b.cube(min(sx * 0.35, sx * 0.55), -0.36, 1.02, max(sx * 0.35, sx * 0.55), -0.12, 1.22, "gun")
        b.tube([(sx * 0.45, -0.36, 1.12), (sx * 0.45, -0.46, 1.12)], 0.016, "steel", 12)
        wheel(b, (sx * 0.45, -0.47, 1.12), 0.155, (0, -1, 0))
        b.tube([(sx * 0.40, -0.30, 0.79), (sx * 0.62, -0.62, 0.79), (sx * 0.62, -0.92, 0.80)], 0.026, "gun", 14)
        b.turned(sx * 0.62, -0.95, [(0.0, 0.80), (0.05, 0.80), (0.16, 0.825), (0.175, 0.85), (0.165, 0.87), (0.10, 0.862), (0.0, 0.855)], "leather", 28)
        b.cube(min(sx * 0.36, sx * 0.84), -0.62, 0.33, max(sx * 0.36, sx * 0.84), -0.24, 0.352, "steel")
        for y in (-0.58, -0.28):
            b.tube([(sx * 0.42, y, 0.75), (sx * 0.72, y, 0.34)], 0.015, "gun", 10)
    return b.make(mats)


def foot(mats, group):
    b = Body("Gun, pedestal", group, 0.003)
    b.turned(0, 0, [(0.0, 0.0), (0.86, 0.0), (0.86, 0.055), (0.80, 0.07), (0.66, 0.075), (0.52, 0.16), (0.43, 0.40), (0.40, 0.66), (0.44, 0.70), (0.0, 0.70)], "gun", 56)
    for k in range(16):
        t = 2 * pi * k / 16
        b.turned(0.75 * cos(t), 0.75 * sin(t), [(0.036, 0.06), (0.036, 0.098), (0.022, 0.10), (0.022, 0.13), (0.0, 0.132)], "steel", 6)
    for k in range(8):                                   # ribs on the cone
        t = 2 * pi * (k + 0.5) / 8
        c, s = cos(t), sin(t)
        for g in (-0.014, 0.014):
            f = [(0.42 * c - g * s, 0.42 * s + g * c, 0.62), (0.40 * c - g * s, 0.40 * s + g * c, 0.07), (0.69 * c - g * s, 0.69 * s + g * c, 0.07), (0.69 * c - g * s, 0.69 * s + g * c, 0.11)]
            b.face(f if g < 0 else f[::-1], "gun")
        b.face([(0.42 * c + 0.014 * s, 0.42 * s - 0.014 * c, 0.62), (0.69 * c + 0.014 * s, 0.69 * s - 0.014 * c, 0.11), (0.69 * c - 0.014 * s, 0.69 * s + 0.014 * c, 0.11), (0.42 * c - 0.014 * s, 0.42 * s + 0.014 * c, 0.62)], "gun")
    return b.make(mats)


def shells(b, x, y, z, turn, count=4):
    """Rounds lying ready in a deal cradle, brass cases outward."""
    c, s = cos(radians(turn)), sin(radians(turn))
    at = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    wide = 0.15 * count
    for v in (0.12, 0.62):
        q = Polygon([at(-0.05, v), at(wide + 0.02, v), at(wide + 0.02, v + 0.05), at(-0.05, v + 0.05)])
        b.slab(q, z, z + 0.17, "deal")
    for k in range(count):
        for row in range(2 if k < count - 1 else 1):
            u, h = 0.075 + 0.15 * k + 0.075 * row, z + 0.235 + 0.128 * row
            run = [(0.0, 0.064), (0.015, 0.064), (0.60, 0.055), (0.66, 0.0515)]
            for (v0, r0), (v1, r1) in zip(run, run[1:]):
                ring(b, at, u, h, v0, r0, v1, r1, "brass")
            face = [(*at(u + 0.064 * cos(t), 0.0), h + 0.064 * sin(t)) for t in np.linspace(0, 2 * pi, 25)[:-1]]
            b.face(face, "brass")
            nose = [(0.66, 0.050), (0.78, 0.050), (0.88, 0.042), (0.96, 0.024), (1.0, 0.010)]
            for i, ((v0, r0), (v1, r1)) in enumerate(zip(nose, nose[1:])):
                ring(b, at, u, h, v0, r0, v1, r1, "brass" if i == 3 else "shell")


def ring(b, at, u, h, v0, r0, v1, r1, mat, n=24):
    for k in range(n):
        a, c = 2 * pi * k / n, 2 * pi * (k + 1) / n
        b.face([(*at(u + r0 * cos(a), v0), h + r0 * sin(a)), (*at(u + r0 * cos(c), v0), h + r0 * sin(c)), (*at(u + r1 * cos(c), v1), h + r1 * sin(c)), (*at(u + r1 * cos(a), v1), h + r1 * sin(a))], mat)


def pit(o, x, y, z, door, seed):
    """Floor, lining, a way in, and two lockers for ready rounds let into the bank."""
    o.trims.slab(Point(x, y).buffer(R + 0.30, 48), z - 0.45, z, "cement", "cement")
    turns = np.radians(np.linspace(door + 13, door + 347, 90))
    lining = [(x + R * cos(t), y + R * sin(t)) for t in turns] + [(x + (R + 0.28) * cos(t), y + (R + 0.28) * sin(t)) for t in turns[::-1]]
    o.walls.slab(Polygon(lining), z - 0.4, z + 0.52, "lining", "lining")
    for k, d in enumerate((door + 78, door - 112)):
        t = radians(d)
        cx, cy = x + (R - 0.62) * cos(t), y + (R - 0.62) * sin(t)
        if (k + seed) % 2 == 0:
            # The cradle stands against the lining, the brass ends towards the gun
            shells(o.soft, x + (R - 1.10) * cos(t) + 0.30 * sin(t), y + (R - 1.10) * sin(t) - 0.30 * cos(t), z, d - 90 + 0.0, 4)
        else:
            chest(o, cx, cy, z, t)


def parapet(group, mat, seed=5):
    """Field stones laid dry on the lining, for one pit about its own middle; the way in lies towards -y."""
    turns = np.radians(np.linspace(-90 + 347, -90 + 13, 120))
    line = [((R + 0.05) * cos(t), (R + 0.05) * sin(t)) for t in turns]
    wide = [((R - 0.04) * cos(t), (R - 0.04) * sin(t)) for t in turns]
    walls = [drystone.build("Parapet", group, mat, line[::-1], base=0.50, courses=3, thick=0.62, seed=seed, tilt=0.45),
             drystone.build("Footing", group, mat, wide[::-1], base=0.36, courses=1, thick=0.86, high=0.24, seed=seed + 9, cope=False, long=(0.42, 0.78), tilt=0.4)]
    for n, side in enumerate((((0.78, -R - 1.55), (0.78, -R - 0.02)), ((-0.78, -R - 0.02), (-0.78, -R - 1.55)))):
        walls.append(drystone.build(f"Way in {n}", group, mat, side, base=-0.10, courses=6, thick=0.50, seed=seed + 1 + n))
    return walls


def scene(view=None):
    import life
    import town
    s = stage.Stage(AT, TURN, title="Cape Cazzuni")
    town.plants()
    crest = lambda x, y: float(np.asarray(s.natural(np.array([float(x)]), np.array([float(y)]))[0])[0])
    zs = [crest(*p) - 0.25 for p in ROW]
    door = 262                                           # the way in lies uphill, at the back
    eye, aim = (-3.9, -8.6), (0.35, 6.0)
    s.face(eye, aim, 62)
    for (x, y), z in zip(ROW, zs):
        s.level(Point(x, y).buffer(R + 2.3, 32), None, 0.9, "trod")           # nothing grows where the spoil was thrown and the crew walk
        s.level(Point(x, y).buffer(R + 1.1, 32), z + 0.66, 4.0, rough=0.06)   # the spoil from the pit lies banked against the stones
        s.level(Point(x, y).buffer(R + 0.14, 32), z - 0.35, 0.05, "built")
        a = radians(door)
        s.level(LineString([(x + (R + 0.45) * cos(a), y + (R + 0.45) * sin(a)), (x + (R + 2.4) * cos(a), y + (R + 2.4) * sin(a))]).buffer(0.75), z - 0.02, 0.5, "trod")
    line = [(-6.5, -16), (-5.6, -9), (-5.2, -3)]
    for (x, y) in ROW:
        line += [(x - 5.6, y + 2), (x - 5.0, y + 14)]
    ways = unary_union([LineString(line).buffer(0.75), LineString([(-5.4, -6), (-0.6, -6.6), (0, -4)]).buffer(0.55), LineString([(-4.0, 20), (1.6, 21.4), (2.0, 24)]).buffer(0.55), LineString([(-6, 47), (-1.4, 48.4), (-1, 51)]).buffer(0.55), LineString([(6, 9), (15, 22), (19, 41), (30, 60)]).buffer(0.45)])
    s.level(ways, None, 0.8, "trod")
    post = (-11.5, 40.0)
    zp = crest(*post) - 0.1
    s.level(Point(*post).buffer(4.2), zp, 4.0, "trod", 0.04)
    s.land(eye, mat=stage.ground(("bfae8e", "a8987b")))
    o = begin("Gun pits", **colours())
    for n, ((x, y), z) in enumerate(zip(ROW, zs)):
        pit(o, x, y, z, door, n)
    group, mats, _ = end(o)
    s.put(group)
    parts = [foot(mats, group), carriage(mats, group), barrel(mats, group)]
    heaps = parapet(group, drystone.fieldstone())
    train, rise = -62.0, 31.0                            # to the right of the row, and up
    for n, ((x, y), z) in enumerate(zip(ROW, zs)):
        at = Matrix.Translation((x, y, z))
        swing = Matrix.Rotation(radians(train + (0, 1.5, -1.0, 0.5)[n]), 4, "Z")
        tilt = Matrix.Translation((0, 0, HIGH)) @ Matrix.Rotation(radians(rise - 90), 4, "X")
        for part, m in zip(parts, (at, at @ swing, at @ swing @ tilt)):
            q = part if n == 0 else part.copy()
            if n:
                group.objects.link(q)
            q.matrix_world = m
        for heap in heaps:
            q = heap if n == 0 else heap.copy()
            if n:
                group.objects.link(q)
            q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(door + 90), 4, "Z")
    # The command post: a low room of field stone with a slit towards the sea, whitewashed at the door, and the flag beside it
    p = begin("Command post", **colours())
    room = Path.poly([(post[0] - 2.4, post[1] - 1.9), (post[0] + 2.4, post[1] - 1.9), (post[0] + 2.4, post[1] + 1.9), (post[0] - 2.4, post[1] + 1.9), (post[0] - 2.4, post[1] - 1.9)])
    way, slit = box(3.1, zp - 0.1, 3.95, zp + 1.95), [box(q, zp + 1.25, q + 1.3, zp + 1.62) for q in (6.0, 9.6, 14.4)]
    p.walls.wall(room, 0.5, zp - 0.9, zp + 2.35, [way, *slit], "rubble", "white", "white", "rubble")
    p.trims.slab(box(post[0] - 2.75, post[1] - 2.25, post[0] + 2.75, post[1] + 2.25), zp + 2.35, zp + 2.57, "cement", "cement")
    p.wood.block(room, 3.12, 3.93, zp + 0.02, zp + 1.93, -0.30, -0.25, "tar")
    p.trims.slab(box(post[0] + 0.5, post[1] - 2.75, post[0] + 1.75, post[1] - 1.9), zp - 0.4, zp + 0.05, "cement", "cement")
    s.put(end(p)[0])
    f = life.flag("state", 2.10, 1.40, 0.66, 31, 7.6, 0)
    for q in f:
        s.group.objects.link(q)
    s.put(f, post[0] + 3.6, post[1] - 2.8, zp - 0.05, turn=-24)
    clear = unary_union([Point(*p).buffer(R + 1.7) for p in ROW])
    s.keep(clear, ways.buffer(0.8), Point(*post).buffer(3.6))
    s.meadow(30, dense=0.35)
    s.scatter("stone", 26000, 1.5, 110, (0.05, 0.24), gather=0.35, name="Stones", seed=2)
    s.scatter("rock", 3600, 5, 420, (0.2, 0.7), gather=0.75, name="Rocks", seed=3)
    s.carpet(2.2, 650, 0.75, 170000, seed=4)
    s.scatter("lentisk", 1400, 7, 900, (0.5, 1.4), gather=0.95, name="Lentisk", seed=6)
    s.scatter("grass", 9000, 1.5, 90, (0.10, 0.30), gather=0.5, name="Grass", seed=7)
    s.sea()
    z = float(s.height(np.array([eye[0]]), np.array([eye[1]]))[0][0])
    return s, dict(main=dict(at=(*eye, z + 2.3), to=(*aim, zs[0] + 1.05), lens=28, day="1938-04-21", hour=16.4, fstop=9))
