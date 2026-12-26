"""A twin-engined bomber of the kind that attacked the bay on 26 September 1943: the Junkers Ju 88 A-4, 20.08 m in span and 14.36 m long.

junkers(brakes, loaded)   nose towards +x, port wing towards +y, the wing's front spar at the origin. With brakes the slatted dive brakes
                          stand open under the outer wings, as they did from the push-over to the pull-out.

The sources agree on the type, not on the unit. So it carries no code, number or party emblem, and its greens and blue are only the
standard finish. It is made to be seen from the ground, from 150 m or more.
"""

from math import cos, pi, sin

import bpy
import numpy as np

import materials as M
from boats import Shell, times

SKIN, GLAZE, FRAME, BLACK, DISC, STEEL, BOMB = range(7)

#         x      z     up    down  half width     sections of the fuselage from the nose back
BODY = [(4.60, -0.05, 0.03, 0.03, 0.03), (4.52, -0.05, 0.16, 0.20, 0.16), (4.30, -0.05, 0.30, 0.38, 0.32), (3.90, -0.04, 0.46, 0.56, 0.46), (3.30, 0.00, 0.60, 0.72, 0.56),
        (2.40, 0.02, 0.70, 0.82, 0.62), (0.80, 0.05, 0.76, 0.86, 0.64), (-1.20, 0.08, 0.72, 0.82, 0.62), (-3.20, 0.14, 0.58, 0.70, 0.52), (-5.40, 0.22, 0.42, 0.52, 0.38), (-7.40, 0.30, 0.30, 0.36, 0.25), (-8.90, 0.36, 0.20, 0.22, 0.13), (-9.70, 0.40, 0.07, 0.07, 0.04), (-9.76, 0.40, 0.01, 0.01, 0.01)]
#         y      nose of the chord, chord, height, thickness
WING = [(0.0, 1.55, 4.05, -0.42, 0.155), (2.85, 1.45, 3.75, -0.38, 0.150), (4.0, 1.36, 3.42, -0.28, 0.140), (6.6, 1.02, 2.62, -0.02, 0.120), (8.9, 0.70, 1.92, 0.20, 0.105), (9.7, 0.46, 1.42, 0.28, 0.095), (9.98, 0.20, 0.90, 0.31, 0.080), (10.04, -0.10, 0.35, 0.315, 0.05)]
TAIL = [(0.0, -7.35, 1.95, 0.42, 0.10), (2.6, -7.62, 1.55, 0.44, 0.09), (3.75, -7.86, 1.10, 0.45, 0.08), (3.98, -8.10, 0.60, 0.45, 0.06)]
ENGINE = 2.85


def finish():
    """Two dull greens in splinters above, pale blue below, the change at the side of the body and under the leading edge."""
    t = M.Tree("Bomber's finish")
    at = t.place()
    near = t.add("ShaderNodeTexVoronoi", feature="F1")
    near.inputs["Scale"].default_value = 0.42
    turn = t.add("ShaderNodeMapping")
    turn.inputs["Scale"].default_value, turn.inputs["Rotation"].default_value = (1.0, 0.62, 0.0), (0, 0, 0.7)
    t.link(at, turn.inputs[0])
    t.link(turn, near.inputs["Vector"])
    part = t.add("ShaderNodeSeparateColor")
    t.links.new(near.outputs["Color"], part.inputs[0])
    patch = t.ramp(part.outputs[0], 0.495, 0.505)
    fine, streak = t.noise(at, 16, 5, 0.7), t.add("ShaderNodeMapping")
    streak.inputs["Scale"].default_value = (0.12, 3.0, 3.0)
    t.link(at, streak.inputs[0])
    soot = t.noise(streak, 1.4, 5, 0.6)
    c = t.mix(M.srgb("363d30"), M.srgb("434a3a"), patch)
    c = t.mix(c, M.srgb("5b6050"), times(t, t.ramp(fine.outputs[0], 0.50, 0.80), 0.4))
    n, z = t.add("ShaderNodeTexCoord"), t.add("ShaderNodeSeparateXYZ")
    t.links.new(n.outputs["Normal"], z.inputs[0])
    under = t.ramp(z.outputs["Z"], -0.22, -0.32)
    c = t.mix(c, t.mix(M.srgb("7f959f"), M.srgb("6c7f87"), t.ramp(soot.outputs[0], 0.40, 0.75)), under)
    c = t.mix(c, M.srgb("23231f"), times(t, t.ramp(soot.outputs[0], 0.62, 0.86), 0.45))
    b = t.shader(None, 0.62)
    t.links.new(c, b.inputs["Base Color"])
    s = t.add("ShaderNodeSeparateXYZ")
    t.link(at, s.inputs[0])
    line = None
    for axis, step in (("X", 1.05), ("Y", 0.92)):
        m = t.add("ShaderNodeMath", operation="PINGPONG")
        t.links.new(s.outputs[axis], m.inputs[0])
        m.inputs[1].default_value = step / 2
        q = t.ramp(m.outputs[0], 0.010, 0.003)
        if line is None:
            line = q
        else:
            o = t.add("ShaderNodeMath", operation="MAXIMUM")
            t.links.new(line, o.inputs[0])
            t.links.new(q, o.inputs[1])
            line = o.outputs[0]
    t.link(t.bump(line, -0.6, 0.003), b.inputs["Normal"])
    return t.mat


def blur():
    """The disc of a turning airscrew: mostly air."""
    t = M.Tree("Airscrew, turning")
    b = t.shader(M.srgb("1d1e1b"), 0.5)
    b.inputs["Alpha"].default_value = 0.13
    return t.mat


def looks():
    return [finish(), M.paint("Cockpit glass", "1c2426", 0.05), M.paint("Cockpit frames", "3a4034", 0.6), M.paint("Dark inside a radiator", "0e0f0e", 0.8), blur(), M.paint("Airscrew boss", "2b2f27", 0.5), M.paint("Bomb casing", "3e4440", 0.6)]


def foil(chord, thick, n=15):
    """One turn round a wing section: from the trailing edge over the top to the nose and back beneath, as (behind the nose, height)."""
    q = (1 - np.cos(np.linspace(0, pi, n))) / 2
    h = 5 * thick * (0.2969 * np.sqrt(q) - 0.1260 * q - 0.3516 * q ** 2 + 0.2843 * q ** 3 - 0.1036 * q ** 4)
    c = 0.022 * 4 * q * (1 - q)
    top, low = np.column_stack([q, c + h]), np.column_stack([q, c - h])
    return np.vstack([top[::-1], low[1:]]) * chord


def surface(s, rows, side, upright=False):
    r = []
    ys = [w[0] for w in rows]
    for y in np.unique(np.concatenate([np.linspace(0, ys[-1], 26), ys])):
        nose, chord, z, thick = (np.interp(y, ys, [w[k] for w in rows]) for k in (1, 2, 3, 4))
        r.append([((nose - u), side * h, z + y) if upright else (nose - u, side * y, z + h) for u, h in foil(chord, thick)])
    s.grid(np.array(r), SKIN, flip=(side > 0) != upright)


def body(s):
    xs = [b[0] for b in BODY]
    at = np.unique(np.concatenate([np.linspace(4.6, -9.76, 90), xs]))[::-1]
    r = []
    for x in at:
        z, up, low, w = (np.interp(-x, [-v for v in xs], [b[k] for b in BODY]) for k in (1, 2, 3, 4))
        a = np.linspace(0, 2 * pi, 37)
        r.append([(x, w * abs(sin(q)) ** 0.88 * (1 if sin(q) >= 0 else -1), z + (up if cos(q) > 0 else low) * abs(cos(q)) ** 0.88 * (1 if cos(q) >= 0 else -1)) for q in a])
    r = np.array(r)
    s.grid(r, lambda i, j: GLAZE if at[i] > 3.45 else SKIN)
    # The frames of the glazed nose
    ring_ = lambda x: r[int(np.argmin(abs(at - x)))]
    for x in (4.42, 4.05, 3.45):
        p = ring_(x)
        for u, v in zip(p, p[1:]):
            s.rod(tuple(u), tuple(v), 0.022, 0.022, FRAME, 6)
    k = [i for i, x in enumerate(at) if 3.45 <= x <= 4.55]
    for j in range(0, 36, 4):
        for a, b in zip(k, k[1:]):
            s.rod(tuple(r[a][j]), tuple(r[b][j]), 0.018, 0.018, FRAME, 6)
    # The canopy, a long glass hump behind it, and the gondola beneath, set to starboard
    for x0, x1, y, z, w, h, sign in ((3.35, 0.35, 0.0, 0.55, 0.50, 0.62, 1), (3.2, 0.1, -0.16, -0.62, 0.42, 0.55, -1)):
        g = []
        n = 16
        for i in range(n + 1):
            q = i / n
            f = (sin(pi * min(1, q * 1.35 + 0.02) / 1.0) if q < 0.37 else 1.0) if sign > 0 else 1.0
            f = min(1.0, (q / 0.30) ** 0.6 if q < 0.30 else 1.0) * (1.0 if q < 0.72 else (1 - ((q - 0.72) / 0.28) ** 2) ** 0.5)
            g.append([(x0 + (x1 - x0) * q, y + w * max(f, 0.02) * sin(a), z + sign * h * f * max(0, cos(a))) for a in np.linspace(-pi / 2, pi / 2, 15)])
        g = np.array(g)
        s.grid(g, (lambda i, j: GLAZE) if sign > 0 else (lambda i, j: GLAZE if i > 11 or i < 3 else SKIN), flip=sign > 0)
        if sign > 0:
            for i in range(1, n, 3):
                for u, v in zip(g[i], g[i][1:]):
                    s.rod(tuple(u), tuple(v), 0.020, 0.020, FRAME, 6)
            for j in (2, 5, 9, 12):
                for u, v in zip(g[:, j], g[1:, j]):
                    s.rod(tuple(u), tuple(v), 0.017, 0.017, FRAME, 6)
    s.rod((-0.4, 0, 0.78), (-0.55, 0, 1.75), 0.025, 0.012, STEEL, 8)                       # the wireless mast
    s.rod((0.62, 0.12, 0.85), (-0.35, 0.14, 1.10), 0.018, 0.014, BLACK, 8)


def nacelle(s, side):
    y = side * ENGINE
    prof = [(3.98, 0.42), (4.02, 0.50), (3.95, 0.565), (3.55, 0.60), (2.6, 0.60), (1.4, 0.58), (0.2, 0.55), (-1.4, 0.50), (-2.8, 0.34), (-3.7, 0.12), (-3.85, 0.01)]
    z = lambda x: -0.36 - 0.05 * max(0.0, -x)
    s.grid(np.array([ring_yz(x, y, z(x), r) for x, r in prof]), lambda i, j: SKIN)
    s.grid(np.array([ring_yz(x, y, z(4), r) for x, r in ((3.98, 0.42), (3.75, 0.40), (3.75, 0.01))]), BLACK, flip=True)
    s.grid(np.array([ring_yz(x, y, z(4), r) for x, r in ((3.80, 0.30), (4.12, 0.30), (4.42, 0.24), (4.62, 0.13), (4.70, 0.01))]), STEEL, flip=True)
    s.grid(np.array([ring_yz(4.22, y, z(4), 1.80, 48), ring_yz(4.22, y, z(4), 0.28, 48)]), DISC)
    for k in range(3):                                                                    # the blades themselves, caught in one instant
        a = 2 * pi * k / 3 + side * 0.5
        s.bar([(4.22, y + 0.25 * sin(a), z(4) + 0.25 * cos(a)), (4.22, y + 1.75 * sin(a), z(4) + 1.75 * cos(a))], 0.16, 0.04, DISC, up=__import__("mathutils").Vector((1, 0, 0)))
    for u in (-0.42, 0.42):                                                               # exhaust stubs and the soot behind
        for k in range(6):
            s.rod((2.0 + k * 0.24, y + u * 1.36, z(2) + 0.20), (1.92 + k * 0.24, y + u * 1.52, z(2) + 0.20), 0.045, 0.045, BLACK, 8)


def ring_yz(x, y, z, r, n=28):
    return [(x, y + r * sin(2 * pi * k / n), z + r * cos(2 * pi * k / n)) for k in range(n + 1)]


def junkers(brakes=True, loaded=True, name="Bomber"):
    s = Shell()
    body(s)
    for side in (-1, 1):
        surface(s, WING, side)
        surface(s, TAIL, side)
        nacelle(s, side)
    fin = [(0.0, -7.05, 2.30, 0.45, 0.11), (1.0, -7.35, 2.05, 0.45, 0.10), (1.9, -7.80, 1.72, 0.45, 0.09), (2.35, -8.20, 1.30, 0.45, 0.07), (2.50, -8.60, 0.70, 0.45, 0.05)]
    for side in (-1, 1):
        surface(s, fin, side, True)
    for side in (-1, 1):
        if brakes:
            for k in range(4):                                                            # the slats hang square to the airflow, a gap between each
                z = -0.58 - k * 0.115
                s.bar([(0.88, side * 3.9, z), (0.72, side * 7.2, z + 0.24)], 0.02, 0.075, STEEL)
            for y in (4.1, 5.0, 6.0, 7.0):
                s.bar([(0.82, side * y, -0.30 + (y - 4) * 0.08), (0.82, side * y, -0.98 + (y - 4) * 0.08)], 0.05, 0.05, STEEL, up=__import__("mathutils").Vector((1, 0, 0)))
        if loaded:
            for y in (1.35, 1.95):
                q = [(1.15, 0.02), (1.05, 0.10), (0.85, 0.17), (0.5, 0.185), (-0.1, 0.185), (-0.5, 0.12), (-0.7, 0.05)]
                s.grid(np.array([ring_yz(x, side * y, -0.98, r, 16) for x, r in q]), BOMB)
                for a in (0, pi / 2):
                    s.bar([(-0.68, side * y - 0.18 * cos(a), -0.98 - 0.18 * sin(a)), (-0.68, side * y + 0.18 * cos(a), -0.98 + 0.18 * sin(a))], 0.30, 0.012, BOMB, up=__import__("mathutils").Vector((0, sin(a), cos(a) + 0.001)))
    o = bpy.data.objects.new(name, s.make(name, looks()))
    return [o]


def bomb(name="Falling bomb"):
    s = Shell()
    q = [(0.95, 0.02), (0.85, 0.10), (0.65, 0.17), (0.3, 0.185), (-0.3, 0.185), (-0.7, 0.12), (-0.9, 0.05)]
    s.grid(np.array([ring_yz(x, 0, 0, r, 16) for x, r in q]), 0)
    o = bpy.data.objects.new(name, s.make(name, [M.paint("Bomb casing", "3e4440", 0.6)]))
    return [o]
