"""Scuola elementare, Lakki. South elevation and nursery return only.

The 2.80 m rhythm is nominal, in the scale of Atlas 18. The field view
supplies the fenestration and mouldings. Reveal depths, hidden thresholds,
the ironwork pattern and the two cropped returns are interpretations.
"""

from math import asin, cos, degrees, radians, sin, sqrt

import forms as f
from door import relief


def windows(x):
    # The two sets of lights share a centre line but have different heads.
    y = 2.46
    r = 0.715
    spring = 6.86
    sill = 5.96
    for radius, front, colour in [(r, y, "shadow"), (r - 0.085, y - 0.02, "glass")]:
        outline = [(x - radius, sill), (x + radius, sill)]
        outline.extend(f.arc(x, spring, radius, 0, 180, 48))
        relief("Arched lights", outline, front, 0.055, colour)
    rim = f.arc(x, spring, r, 0, 180, 48) + f.arc(x, spring, r - 0.086, 180, 0, 48)
    relief("Blue arched frames", rim, y - 0.093, 0.1, "blue")
    for u in (-1, 1):
        f.box("Jambs", x + u * (r - 0.043), y - 0.043, sill, 0.086, 0.1, 0.90, "blue")
    for dz in (0, 0.45, 0.9, 1.23):
        width = 2 * sqrt((r - 0.05) ** 2 - max(0, dz - 0.9) ** 2)
        f.box("Glazing bars", x, y - 0.055, sill + dz, width, 0.068, 0.046, "blue")
    f.box("Centre stile", x, y - 0.068, sill, 0.067, 0.084, 1.57, "blue")
    f.box("Upper sills", x, y - 0.054, sill - 0.084, 1.62, 0.30, 0.084, "stone")

    base = 0.30
    f.box("Lower lights", x, y + 0.01, base, 1.44, 0.07, 2.69, "glass")
    for u in (-0.68, 0, 0.68):
        f.box("Paired leaves", x + u, y - 0.06, base, 0.085, 0.11, 2.69, "blue")
    for z in (0.31, 0.88, 1.42, 1.97, 2.52, 2.91):
        f.box("Lower rails", x, y - 0.045, z, 1.44, 0.09, 0.069, "blue")
    for u in (-0.34, 0.34):
        f.box("Kick panels", x + u, y - 0.036, 0.38, 0.61, 0.048, 0.50, "blue")
        f.box("Handles", x + 0.3 * u, y - 0.143, 1.29, 0.029, 0.063, 0.21, "metal")
    f.box("Thresholds", x, y - 0.14, 0.24, 1.55, 0.39, 0.06, "stone")


def arcade():
    h = 7.38
    f.box("Loggia plinth", -7.5, 1.66, 0, 14.94, 3.68, 0.24, "paving")
    f.box("Rear wall", -7.5, 3.00, 0.24, 14.94, 1.00, 8.96, "plaster")
    f.box("Roof edge", -7.5, 2.98, 9.20, 15.10, 1.18, 0.12, "trim")
    for i in range(6):
        x = -14.5 + i * 2.8
        f.box("Deep piers", x, 1.25, 0.24, 0.94, 2.50, h - 0.24, "plaster")
        f.box("Springing blocks", x, 0.04, h - 0.095, 0.27, 0.22, 0.16, "paving")
        if i == 5:
            break
        x += 1.40
        # Extrude the whole section. The barrel vault projects from the
        # taller wall and its thin outer edge can be seen in silhouette.
        for r, top, y, depth, colour in [
            (0.93, 1.40, 0, 2.50, "plaster"),
            (1.33, 1.40, -0.035, 0.08, "trim"),
            (1.40, 1.426, 0.046, 2.454, "stone"),
        ]:
            a = 11 if top > 1.40 else 0
            path = f.arc(x, h, top, a, 180 - a, 48) + f.arc(x, h, r, 180 - a, a, 48)
            relief("Vaults", path, y, depth, colour)
        windows(x)
    f.box("Raised range", -3.13, 3.36, 9.20, 6.20, 1.68, 1.14, "plaster")
    f.box("Raised coping", -3.13, 3.36, 10.34, 6.34, 1.81, 0.105, "paving")
    for r, z, dz, colour in [(1.865, 0, 8.19, "plaster"), (1.95, 8.19, 0.12, "trim")]:
        f.poly("West return", f.arc(-14.96, 3.50, r, 90, 270, 64), z, dz, colour)
    f.box("Upper return", 8.71, 4.10, 5.43, 17.48, 1.16, 3.76, "plaster")
    f.box("Return coping", 8.71, 4.10, 9.19, 17.62, 1.29, 0.13, "trim")
    # Only the left slit is clear above the curve. Stop at the photographed fabric.
    f.box("Side opening", 1.55, 3.49, 5.83, 0.88, 0.1, 1.12, "blue")
    f.box("Side sill", 1.55, 3.47, 5.76, 1.00, 0.28, 0.07, "stone")


# Angles measured from the front of the curved nursery wall.
CX, CY, R = 8.71, -0.58, 8.74
HOLE, AXIS = 0.635, 3.31


def band(label, a, b, inside, outside, z, h, mat):
    n = max(8, int(2 * (b - a)))
    path = f.arc(CX, CY, outside, a - 90, b - 90, n)
    path.extend(f.arc(CX, CY, inside, b - 90, a - 90, n))
    f.poly(label, path, z, h, mat)


def oculus(angle):
    """Cut an opening in a cylindrical shell. Set a flat grille behind it."""
    t = radians(angle)
    # Pair upper and lower halves of a circle with the top and bottom
    # edges of the wall. Varying the angle by asin keeps the front round.
    for upper in (False, True):
        verts = []
        for u, v in f.arc(0, 0, HOLE, 180, 0, 64):
            a = t + asin(u / R)
            z1, z2 = (AXIS + v, 5.23) if upper else (0.24, AXIS - v)
            for r, z in ((R, z1), (R, z2), (R - 0.42, z2), (R - 0.42, z1)):
                verts.append((CX + r * sin(a), CY - r * cos(a), z))
        faces = [(0, 1, 2, 3), (259, 258, 257, 256)]
        for i in range(64):
            for j in range(4):
                p, q = 4 * i + j, 4 * i + (j + 1) % 4
                faces.append((p, p + 4, q + 4, q))
        f.emit("Curved reveals", verts, faces, "plaster")

    def inset(name, path, d, depth, colour):
        n = len(path)
        verts = [
            (CX + r * sin(t) + u * cos(t), CY - r * cos(t) + u * sin(t), AXIS + v)
            for r in (R - d, R - d - depth)
            for u, v in path
        ]
        faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        faces.extend(((i + 1) % n, i, i + n, (i + 1) % n + n) for i in range(n))
        f.emit(name, verts, faces, colour)

    inset("Round glazing", f.arc(0, 0, HOLE, 0, 360, 64)[:-1], 0.34, 0.04, "glass")
    for r, w in ((0.62, 0.055), (0.33, 0.018), (0.10, 0.024)):
        for a in (0, 180):
            path = f.arc(0, 0, r, a, a + 180, 40) + f.arc(0, 0, r - w, a + 180, a, 40)
            inset("Grille rings", path, 0.225, 0.045, "paving")
    for i in range(12):
        a = radians(i * 30)
        path = [
            (r * cos(a) - v * sin(a), r * sin(a) + v * cos(a))
            for r, v in ((0.09, -0.011), (0.58, -0.011), (0.58, 0.011), (0.09, 0.011))
        ]
        inset("Grille spokes", path, 0.24, 0.042, "paving")


def build():
    arcade()
    # Cut the study at the rear of the front range. Leave the atrium open.
    edge = -90
    half = degrees(asin(HOLE / R))
    for angle in (-45, 0, 45):
        band("Nursery wall", edge, angle - half, R - 0.42, R, 0.24, 4.99, "plaster")
        oculus(angle)
        edge = angle + half
    band("Nursery wall", edge, 90, R - 0.42, R, 0.24, 4.99, "plaster")
    band("Nursery plinth", -90, 90, 4.24, R + 0.03, 0, 0.24, "stone")
    band("Nursery roof", -90, 90, 4.24, R, 5.23, 0.20, "roof")
    band("Outer edge", -90, 90, R - 0.21, R + 0.12, 5.43, 0.12, "trim")
    band("Court edge", -90, 90, 4.18, 4.36, 5.43, 0.12, "trim")
    f.box("Court return", CX, 4.47, 0, 8.48, 0.42, 5.43, "plaster")
    for side in (-1, 1):
        x = CX + side * (R - 0.21)
        f.box("Side wall", x, 2.05, 0, 0.42, 5.26, 5.23, "plaster")
        f.box("Side roof", CX + side * 6.49, 2.05, 5.23, 4.50, 5.26, 0.20, "roof")
