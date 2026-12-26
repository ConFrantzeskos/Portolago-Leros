"""Warships that belonged to Leros, drawn from their published dimensions.

submarine()   a boat of the Italian "600" type (Perla and Adua classes): 60.18 m long, 6.45 m in the beam. Boats of this kind worked
              from San Giorgio. No photograph used here shows a particular boat at that quay, so this one carries no name or letters.

Each stands with its waterline at z = 0, its bow towards +x and its middle at the origin.
"""

from math import cos, pi, radians, sin

import bpy
import numpy as np

import materials as M
from boats import Shell, times

# Where the lines of signal flags run when a boat is dressed overall: stem, tower, tower, stern.
DRESS = [(29.3, 0, 2.95), (1.95, 0, 6.05), (0.95, 0, 5.92), (-28.7, 0, 1.47)]

GREY, DECK, BLACK, WEED, DARK, STEEL, BRASS, GLASS, WIRE = range(9)


def plate(name, hexa, rough=0.52, rust=0.35, long=2.4, high=1.1, salt=0.12):
    """Painted steel plate after a season at sea: seams, salt runs, a little rust below them, paler where hands and ropes have been."""
    t = M.Tree(name)
    at = t.place()
    run = t.add("ShaderNodeMapping")
    run.inputs["Scale"].default_value = (1.0, 1.0, 0.10)
    t.link(at, run.inputs[0])
    broad, streak, fine = t.noise(at, 0.7, 5, 0.6), t.noise(run, 5.5, 6, 0.65), t.noise(at, 24, 5, 0.7)
    a = M.srgb(hexa)
    c = t.mix(M.shade(a, 0.86), M.shade(a, 1.10), t.ramp(broad.outputs[0], 0.32, 0.68))
    c = t.mix(c, M.shade(a, 0.62), times(t, t.ramp(streak.outputs[0], 0.55, 0.80), 0.55))
    c = t.mix(c, M.srgb("d9d6cc"), times(t, t.ramp(streak.outputs[0], 0.46, 0.30), salt))      # salt
    if rust:
        c = t.mix(c, M.srgb("7d4a2c"), times(t, t.ramp(streak.outputs[0], 0.66, 0.80), t.ramp(fine.outputs[0], 0.45, 0.62), rust))
    # Butt joints of the plates
    s = t.add("ShaderNodeSeparateXYZ")
    t.link(at, s.inputs[0])
    joint = None
    for axis, step in (("X", long), ("Z", high)):
        m = t.add("ShaderNodeMath", operation="PINGPONG")
        t.links.new(s.outputs[axis], m.inputs[0])
        m.inputs[1].default_value = step / 2
        q = t.ramp(m.outputs[0], 0.014, 0.004)
        joint = q if joint is None else (lambda n: (t.links.new(joint, n.inputs[0]), t.links.new(q, n.inputs[1]), n.outputs[0])[2])(t.add("ShaderNodeMath", operation="MAXIMUM"))
    c = t.mix(c, M.shade(a, 0.55), times(t, joint, 0.5))
    b = t.shader(None, rough)
    t.links.new(c, b.inputs["Base Color"])
    t.links.new(t.ramp(fine.outputs[0], 0.2, 0.8), b.inputs["Roughness"])
    r = t.add("ShaderNodeMapRange")
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = rough - 0.12, rough + 0.14
    t.links.new(fine.outputs[0], r.inputs[0])
    t.links.new(r.outputs[0], b.inputs["Roughness"])
    dish = t.noise(at, 1.6, 3, 0.5)            # steel between frames is never flat
    t.link(t.bump(joint, -0.5, 0.004, t.bump(dish.outputs[0], 0.35, 0.02)), b.inputs["Normal"])
    return t.mat


def looks():
    weed = plate("Weed at the waterline", "34362b", 0.62, 0.15)
    return [plate("Blue-black hull", "171a1d", 0.50, 0.16, salt=0.018), plate("Black deck", "1b1d1d", 0.66, 0.25, 1.2, 9, 0.03), plate("Black boot-topping", "121415", 0.42, 0.12, salt=0.02), weed,
            M.paint("Shadow in a slot", "0d0f10", 0.9), M.paint("Gun steel", "4c5153", 0.38, 0.75), M.paint("Naval brass", "a88a4a", 0.32, 1.0), M.paint("Thick glass", "20292b", 0.08), M.paint("Wire rope", "3b3b38", 0.6, 0.6)]


HALF, WIDE = 30.09, 6.45


def lines(x):
    """The shape of the hull at x: half width of the casing, height of the deck, half width of the tanks, depth of keel, and the stem's narrowing."""
    u = x / HALF
    fore, aft = np.clip(u, 0, 1), np.clip(-u, 0, 1)
    deck = 1.62 + 1.15 * fore ** 2.2 - 0.42 * aft ** 2.4
    case = 1.72 * np.clip(1 - fore ** 2.6, 0, 1) ** 0.9 * np.clip(1 - aft ** 2.2, 0, 1) ** 0.85 + 0.05
    tank = (WIDE / 2) * np.clip(1 - (fore / 0.99) ** 2.4, 0, 1) ** 0.95 * np.clip(1 - (aft / 0.97) ** 2.0, 0, 1) ** 0.9 + 0.04
    keel = -4.6 + 3.9 * fore ** 9 + 3.4 * aft ** 5
    return case, deck, tank, keel


def section(x, n=(12, 10, 9, 7)):
    """One side of the hull at x, from the middle of the deck down to the keel, as (y, z)."""
    case, deck, tank, keel = (float(v) for v in lines(x))
    sheet = []
    r = min(0.16, case * 0.5)
    crown = 0.05 * case / 1.7
    # Deck, nearly flat, then its rounded edge.
    for k in range(n[0]):
        y = (case - r) * k / (n[0] - 1)
        sheet.append((y, deck - crown * (y / max(case, 0.01)) ** 2))
    top = deck - crown
    for k in range(1, 5):
        a = pi / 2 * (1 - k / 5)
        sheet.append((case - r + r * cos(a), top - r + r * sin(a)))
    # The side of the casing falls to the shoulder of the tanks, near the water amidships and lower at the ends.
    shoulder = 0.62 - 0.35 * min(1, abs(x) / HALF) ** 2
    lean = case * 0.05 + max(0, case + 0.14 - 0.0) * 0.0
    for k in range(n[1]):
        q = k / (n[1] - 1)
        sheet.append((case + lean * q, top - r + (shoulder - top + r) * q))
    # The tanks swell out below it, then turn under to the keel.
    y0 = case + lean
    wide = max(tank, y0 * 1.02)
    for k in range(1, n[2] + 1):
        a = pi / 2 * (1 - k / n[2])
        sheet.append((y0 + (wide - y0) * cos(a), -1.1 + (shoulder + 1.1) * sin(a)))
    for k in range(1, n[3] + 1):
        a = pi / 2 * k / n[3]
        sheet.append((wide * cos(a), -1.1 + (keel + 1.1) * sin(a)))
    return np.array(sheet)


def hull(s):
    xs = np.unique(np.concatenate([np.linspace(-HALF, HALF, 141), HALF * np.array([0.985, 0.992, 0.997, -0.985, -0.992, -0.997])]))
    rows = [section(x) for x in xs]
    # The stem rakes forward and is cut back below the water; the stern runs out flat.
    grid = np.array([[(x + (0.32 * (p[1] - 1.0) if x > HALF * 0.90 else 0) * np.clip((x / HALF - 0.90) / 0.10, 0, 1) ** 1.5, p[0], p[1]) for p in r] for x, r in zip(xs, rows)])
    z = grid[:-1, :-1, 2]

    def paint(i, j):
        if j < 15:
            return DECK if j < 11 else GREY
        h = z[i, j]
        return GREY if h > 0.16 else BLACK if h > 0.03 else WEED
    s.grid(grid, paint, flip=True)
    s.grid(grid * (1, -1, 1), paint)


def on_side(x, z, side):
    """The point of the casing's side at x and height z."""
    q = section(x)[15:27]
    y = np.interp(-z, -q[:, 1], q[:, 0])
    return float(y) * side


def slots(s):
    """The free-flooding casing drains through one row of small half-round holes along its foot, as on the photographs of 1940."""
    n = 7
    for side in (-1, 1):
        for x in np.arange(-26.2, 26.3, 0.29):
            shoulder = 0.62 - 0.35 * min(1, abs(x) / HALF) ** 2
            z0, r = shoulder + 0.035, 0.092
            top = [(x + r * cos(pi * k / n), z0 + 0.13 * sin(pi * k / n)) for k in range(n + 1)]
            p = [[(u, on_side(u, v, side) + side * 0.005, v) for u, v in top], [(u, on_side(u, z0, side) + side * 0.005, z0) for u, _ in top]]
            s.grid(np.array(p), DARK, flip=side < 0, smooth=False)
    # Rubbing bar along the shoulder of the tanks
    for side in (-1, 1):
        s.bar([(x, side * (section(x)[27][0] + 0.02), section(x)[27][1]) for x in np.linspace(-27, 27, 60)], 0.05, 0.05, GREY)


def ring(x, y, z, a, b, n=40, power=2.0):
    """A rounded outline in plan, a long and b wide."""
    w = np.linspace(0, 2 * pi, n + 1)
    c, d = np.cos(w), np.sin(w)
    return np.stack([x + a * np.sign(c) * np.abs(c) ** (2 / power), y + b * np.sign(d) * np.abs(d) ** (2 / power), np.full(n + 1, z)], 1)


def tower(s):
    """The tower as photographed on a boat of the class in June 1940: about 9.6 m long at the casing, its bulwark 3 m above it and
    flared forward over the gun; a step down aft; two periscope standards, a box standard and the direction finder's loop."""
    base = 1.60
    s.grid(np.array([ring(x, 0, base + z, a, b, 64, 2.7) for z, a, b, x in ((-0.05, 4.85, 1.24, 0.0), (0.30, 4.74, 1.20, 0.0), (1.10, 4.55, 1.16, 0.02), (1.95, 4.40, 1.13, 0.04))]), GREY)
    # The bulwark on the forward two thirds, leaning out as it rises.
    screen = ((1.95, 3.05, 1.13, 1.38), (2.35, 3.08, 1.14, 1.42), (2.70, 3.24, 1.19, 1.56), (2.96, 3.40, 1.25, 1.70), (3.00, 3.42, 1.26, 1.71))
    s.grid(np.array([ring(x, 0, base + z, a, b, 64, 2.7) for z, a, b, x in screen]), GREY)
    s.grid(np.array([ring(x, 0, base + z, a - 0.07, b - 0.07, 64, 2.7) for z, a, b, x in screen[:0:-1]]), GREY)
    z, a, b, x = screen[-1]
    s.grid(np.array([ring(x, 0, base + z, a, b, 64, 2.7), ring(x, 0, base + z, a - 0.07, b - 0.07, 64, 2.7)]), GREY)
    s.rod((-1.2, 0, base + 1.96), (-1.2, 0, base + 1.97), 0.01, 0.01, GREY, 6)
    for z, a, b, x in ((2.05, 2.98, 1.06, 1.40), (1.95, 4.40, 1.13, 0.04)):
        edge = ring(x, 0, base + z, a, b, 64, 2.7)
        s.grid(np.array([edge, np.repeat([[x, 0, base + z]], len(edge), 0)]), DECK)
    # Small ports round the front of the helmsman's shelter, under the flare
    for w in (-58, -34, -12, 12, 34, 58):
        c, d = cos(radians(w)), sin(radians(w))
        x, y = 1.41 + 3.07 * abs(c) ** (2 / 2.7) * (1 if c > 0 else -1), 1.135 * abs(d) ** (2 / 2.7) * (1 if d > 0 else -1)
        nx, ny = c * 1.13, d * 3.05
        k = (nx * nx + ny * ny) ** 0.5
        nx, ny = nx / k, ny / k
        for r, look, out in ((0.135, GREY, 0.022), (0.095, GLASS, 0.030)):
            s.rod((x - nx * 0.05, y - ny * 0.05, base + 2.20), (x + nx * out, y + ny * out, base + 2.20), r, r, look, 24)
    # Two periscope standards with a brace between them, the box standard aft, the loop, the wireless pole
    for x, h in ((1.95, 4.35), (0.95, 4.20)):
        s.rod((x, 0, base + 2.0), (x, 0, base + h), 0.20, 0.165, GREY, 24)
        s.rod((x, 0, base + h), (x, 0, base + h + 0.05), 0.185, 0.185, STEEL, 24)
        s.rod((x, 0, base + h + 0.05), (x, 0, base + h + 0.34), 0.075, 0.055, STEEL, 16)
    s.bar([(0.95, 0, base + 3.80), (1.95, 0, base + 3.80)], 0.10, 0.10, GREY)
    s.bar([(0.05, 0, base + 2.0), (0.05, 0, base + 3.95)], 0.42, 0.55, GREY)
    s.rod((-0.62, 0, base + 2.0), (-0.62, 0, base + 3.55), 0.05, 0.045, STEEL, 12)
    for k in range(28):
        a, b = 2 * pi * k / 28, 2 * pi * (k + 1) / 28
        s.rod((-0.62, 0.43 * cos(a), base + 3.98 + 0.43 * sin(a)), (-0.62, 0.43 * cos(b), base + 3.98 + 0.43 * sin(b)), 0.022, 0.022, STEEL, 6)
    s.rod((3.9, 0.72, base + 2.0), (3.9, 0.72, base + 3.35), 0.05, 0.05, STEEL, 12)                    # the compass and the signal lamp
    s.rod((3.9, 0.72, base + 3.33), (3.9, 0.72, base + 3.47), 0.13, 0.11, BRASS, 20)
    s.rod((3.55, -0.70, base + 3.20), (3.85, -0.70, base + 3.24), 0.15, 0.15, STEEL, 20)
    # Rail round the after platform, and the machine guns on their standard
    line = ring(0.04, 0, base + 1.95, 4.32, 1.08, 64, 2.7)
    posts = [p for p in line if p[0] < -1.75]
    posts.sort(key=lambda p: np.arctan2(p[1], -(p[0] + 1.0)))
    for h in (0.45, 0.92):
        for p, q in zip(posts, posts[1:]):
            s.rod((p[0], p[1], p[2] + h), (q[0], q[1], q[2] + h), 0.014, 0.014, GREY, 6)
    for p in posts[::3]:
        s.rod(tuple(p), (p[0], p[1], p[2] + 0.94), 0.017, 0.017, GREY, 6)
    s.rod((-3.0, 0, base + 1.95), (-3.0, 0, base + 2.85), 0.11, 0.08, GREY, 16)
    for y in (-0.10, 0.10):
        s.rod((-2.6, y, base + 2.95), (-3.95, y, base + 3.30), 0.028, 0.020, STEEL, 10)
    s.bar([(-2.55, 0, base + 2.93), (-3.15, 0, base + 3.08)], 0.26, 0.16, STEEL)
    # Rungs and hand-rails up the side
    for side in (-1, 1):
        for k in range(8):
            z = base + 0.25 + 0.23 * k
            y = side * (1.215 - 0.045 * k / 8)
            s.rod((-1.95, y + side * 0.06, z), (-1.60, y + side * 0.06, z), 0.012, 0.012, STEEL, 6)
        s.rod((-3.2, side * 1.24, base + 1.05), (3.6, side * 1.12, base + 1.05), 0.016, 0.016, GREY, 6)
    # The bandstand that carries the gun, built out from the front of the tower
    s.grid(np.array([ring(5.9, 0, base + z, a, b, 56, 2.4) for z, a, b in ((-0.05, 2.75, 1.22), (0.55, 2.70, 1.18), (0.60, 2.66, 1.14))]), GREY)
    edge = ring(5.9, 0, base + 0.60, 2.66, 1.14, 56, 2.4)
    s.grid(np.array([edge, np.repeat([[5.9, 0, base + 0.60]], len(edge), 0)]), DECK)


def gun(s, x):
    """The 100 mm gun on its low mounting forward of the tower."""
    z = 2.20
    s.rod((x, 0, z), (x, 0, z + 0.16), 0.95, 0.92, GREY, 32)
    s.rod((x, 0, z + 0.16), (x, 0, z + 0.72), 0.42, 0.34, GREY, 28)
    up = z + 1.05
    for y in (-0.30, 0.30):
        s.bar([(x - 0.35, y, z + 0.66), (x + 0.10, y, up + 0.12)], 0.06, 0.44, GREY)
    s.bar([(x - 0.95, 0, up - 0.03), (x + 0.72, 0, up + 0.03)], 0.40, 0.36, STEEL)
    s.bar([(x - 1.25, 0, up), (x - 0.90, 0, up)], 0.30, 0.30, STEEL)
    s.rod((x + 0.70, 0, up + 0.03), (x + 2.2, 0, up + 0.09), 0.115, 0.098, STEEL, 24)
    s.rod((x + 2.2, 0, up + 0.09), (x + 3.72, 0, up + 0.15), 0.098, 0.076, STEEL, 24)
    s.rod((x + 3.72, 0, up + 0.15), (x + 3.80, 0, up + 0.153), 0.088, 0.088, BRASS, 24)
    s.rod((x + 0.20, 0, up + 0.27), (x + 1.35, 0, up + 0.31), 0.07, 0.07, STEEL, 16)
    for y in (-0.52, 0.52):
        s.rod((x - 0.35, y, up), (x - 0.35, y * 1.5, up), 0.02, 0.02, STEEL, 8)
        for k in range(16):
            a, b = 2 * pi * k / 16, 2 * pi * (k + 1) / 16
            s.rod((x - 0.35 + 0.16 * cos(a), y * 1.5, up + 0.16 * sin(a)), (x - 0.35 + 0.16 * cos(b), y * 1.5, up + 0.16 * sin(b)), 0.012, 0.012, BRASS, 6)


def fittings(s):
    height = lambda x: float(lines(x)[1])
    # Hatches with their wheels, capstan, bollards, fairleads, cleats
    for x in (19.0, 12.6, -8.6, -15.5, -21.5):
        z = height(x)
        s.rod((x, 0, z - 0.02), (x, 0, z + 0.14), 0.40, 0.38, DECK, 28)
        s.rod((x, 0, z + 0.14), (x, 0, z + 0.19), 0.36, 0.20, GREY, 28)
    x = 23.2
    z = height(x)
    s.rod((x, 0, z), (x, 0, z + 0.12), 0.26, 0.20, STEEL, 24)
    s.rod((x, 0, z + 0.12), (x, 0, z + 0.42), 0.13, 0.13, STEEL, 24)
    s.rod((x, 0, z + 0.42), (x, 0, z + 0.52), 0.21, 0.19, STEEL, 24)
    for x in (25.4, 16.0, 9.4, -5.9, -13.0, -23.2):
        for side in (-1, 1):
            z, y = height(x), side * (float(lines(x)[0]) - 0.24)
            for d in (-0.20, 0.20):
                s.rod((x + d, y, z - 0.05), (x + d, y, z + 0.26), 0.065, 0.065, STEEL, 16)
                s.rod((x + d, y, z + 0.26), (x + d, y, z + 0.30), 0.085, 0.080, STEEL, 16)
    # Planking of the deck: long strips with open seams between them.
    for y in np.arange(-1.26, 1.27, 0.14):
        run = [x for x in np.linspace(-26, 27, 90) if abs(y) < float(lines(x)[0]) - 0.22 and not -4.9 < x < 8.7]
        for part in ([x for x in run if x < 0], [x for x in run if x > 0]):
            if len(part) > 2:
                p = np.array([[(x, y - 0.011, height(x) + 0.002), (x, y + 0.011, height(x) + 0.002)] for x in part])
                s.grid(p, DARK, flip=True)
    # Jumping wires: from the stem over the tower to the stern, with their insulators, and stanchions with a single wire at the bow.
    a, b, c = (29.6, 0, height(29.6) + 0.25), (1.95, 0, 5.98), (-28.9, 0, height(-28.9) + 0.2)

    def wire(p, q, sag, n=26, r=0.012):
        pts = [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n, p[2] + (q[2] - p[2]) * k / n - sag * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
        for u, v in zip(pts, pts[1:]):
            s.rod(u, v, r, r, WIRE, 6)
        for k in (3, 4, n - 4, n - 3):
            s.rod(tuple(np.array(pts[k]) - (0.09, 0, 0)), tuple(np.array(pts[k]) + (0.09, 0, 0)), 0.035, 0.035, GLASS, 10)
    wire(a, b, 0.25)
    for side in (-1, 1):
        wire((0.95, 0.16 * side, 5.85), c, 0.3)
    s.rod((29.6, 0, height(29.6) - 0.1), a, 0.03, 0.02, GREY, 8)
    s.rod((-28.9, 0, height(-28.9) - 0.1), c, 0.03, 0.02, GREY, 8)
    for x in (20.6, -22.6):                                       # the wireless poles, lowered before a dive
        s.rod((x, 0, height(x)), (x, 0, height(x) + 2.2), 0.045, 0.03, GREY, 12)
        s.rod((x - 0.18, 0, height(x) + 2.12), (x + 0.18, 0, height(x) + 2.12), 0.02, 0.02, GREY, 8)
    # The strut over the stem that fends wires off the bow
    s.rod((29.75, 0, height(29.6) - 0.05), (26.4, 0, height(26.4) + 1.35), 0.06, 0.045, GREY, 12)
    s.rod((26.4, 0, height(26.4)), (26.4, 0, height(26.4) + 1.35), 0.035, 0.03, GREY, 10)
    for side in (-1, 1):
        last = None
        for x in np.linspace(9.5, 28.2, 11):
            p = (x, side * max(0.05, float(lines(x)[0]) - 0.10), height(x))
            s.rod(p, (p[0], p[1], p[2] + 0.78), 0.016, 0.013, GREY, 8)
            if last:
                for h in (0.42, 0.76):
                    s.rod((last[0], last[1], last[2] + h), (p[0], p[1], p[2] + h), 0.006, 0.006, WIRE, 6)
            last = p
    # Anchor in its pocket. The forward planes are folded away under the water.
    for side in (-1, 1):
        x = 24.8
        y = on_side(x, 1.2, side)
        s.rod((x, y - side * 0.02, 1.25), (x, y + side * 0.03, 1.25), 0.34, 0.34, DARK, 24)
        s.bar([(x - 0.05, y + side * 0.05, 1.42), (x - 0.05, y + side * 0.05, 1.02)], 0.10, 0.10, STEEL)
        s.bar([(x - 0.30, y + side * 0.06, 1.12), (x + 0.20, y + side * 0.06, 1.12)], 0.10, 0.12, STEEL)


def submarine():
    s = Shell()
    hull(s)
    slots(s)
    tower(s)
    gun(s, 6.6)
    fittings(s)
    o = bpy.data.objects.new("Submarine", s.make("Submarine", looks()))
    return [o]
