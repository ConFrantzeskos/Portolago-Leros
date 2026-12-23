"""Agia Marina, former customs house. Study of the seaward entrance only.

Views 6 and 11–13, compared with Martinoli & Perotti, Lero 72, p. 254.
The 2.20 m transom is an assumed scale. The cut ends of the wall and the
depths are illustrative. The arms are a geometric shorthand for the tile.
"""

from math import cos, sin, radians
import forms as f


def relief(name, path, y, depth, mat):
    """Give a closed elevation polygon thickness away from the observer."""
    if sum(x * b - z * a for (x, z), (a, b) in zip(path, path[1:] + path[:1])) < 0:
        path = path[::-1]
    n = len(path)
    f.emit(
        name,
        [(x, v, z) for v in (y, y + depth) for x, z in path],
        [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        + [(j, i, i + n, j + n) for i in range(n) for j in [(i + 1) % n]],
        mat,
    )


def rim(name, x, y, z, w, h, t, d, mat):
    for side in (-1, 1):
        f.box(name, x + side * (w - t) / 2, y, z, t, d, h, mat)
        bottom = z if side == -1 else z + h - t
        f.box(name, x, y, bottom, w - 2 * t, d, t, mat)


def portal():
    z = 2.20
    # The deep reveal narrows at the plane of the fanlight.
    for r, y, depth in [(0.84, 0, 0.26), (0.61, 0.26, 0.22)]:
        for side in (-1, 1):
            if r < 0.84:
                f.box(
                    "Inner jambs",
                    side * (r + 0.115),
                    y + depth / 2,
                    0,
                    0.23,
                    depth,
                    z,
                    "trim",
                )
            quadrant = f.arc(0, z, r, 0, 90, 32)
            path = [(side * x, h) for x, h in quadrant]
            path += [(0, 3.24), (side * 0.84, 3.24)]
            relief("Arch soffit", path, y, depth, "trim")
    relief(
        "Blue archivolt",
        f.arc(0, z, 0.95, 0, 180, 64) + f.arc(0, z, 0.84, 180, 0, 64),
        -0.027,
        0.028,
        "blue",
    )
    relief("Fanlight", f.arc(0, z, 0.61, 0, 180, 64), 0.36, 0.032, "shadow")
    relief(
        "Fanlight rim",
        f.arc(0, z, 0.61, 0, 180, 64) + f.arc(0, z, 0.578, 180, 0, 64),
        0.32,
        0.04,
        "glass",
    )
    for angle in (45, 90, 135):
        u, v = cos(radians(angle)), sin(radians(angle))
        relief(
            "Radial muntins",
            [
                (r * u - t * v, z + r * v + t * u)
                for r, t in [(0, -0.017), (0.58, -0.017), (0.58, 0.017), (0, 0.017)]
            ],
            0.315,
            0.046,
            "blue",
        )
    f.box("Threshold", 0, 0.18, 0, 1.22, 0.51, 0.038, "stone")
    f.box("Transom", 0, 0.337, 2.13, 1.22, 0.125, 0.081, "blue")
    f.box("Drip lip", 0, 0.27, 2.162, 1.22, 0.045, 0.019, "blue")
    for side in (-1, 1):
        x = side * 0.306
        f.box("Paired leaves", x, 0.37, 0.038, 0.606, 0.06, 2.092, "blue")
        for base, height in [(0.115, 0.425), (0.62, 0.425), (1.13, 0.89)]:
            rim("Panel mouldings", x, 0.323, base, 0.426, height, 0.031, 0.036, "trim")
            rim(
                "Quirks",
                x,
                0.328,
                base + 0.031,
                0.364,
                height - 0.062,
                0.009,
                0.021,
                "glass",
            )
    f.box("Meeting stile", 0, 0.311, 0.041, 0.05, 0.06, 2.085, "blue")
    f.box("Lock plate", 0.034, 0.282, 0.82, 0.022, 0.016, 0.14, "metal")
    relief("Porch light", f.arc(0, 2.876, 0.053, 0, 360, 32)[:-1], 0.182, 0.08, "trim")


def window(x):
    f.box("Window apron", x, 0.24, 0, 1.04, 0.48, 0.31, "trim")
    f.box("Window head", x, 0.24, 2.36, 1.04, 0.48, 2.10, "trim")
    f.box("Window glass", x, 0.34, 0.31, 1.04, 0.04, 2.05, "glass")
    rim("Blue surrounds", x, 0.02, 0.23, 1.28, 2.27, 0.12, 0.09, "blue")
    relief("Cusp", [(x - 0.09, 2.5), (x, 2.63), (x + 0.09, 2.5)], -0.025, 0.065, "blue")
    for j in range(-3, 4):
        f.cyl("Iron bars", x + 0.14 * j, 0.116, 0.35, 0.013, 2.02, "shadow")
    for h in (0.54, 1.34, 2.16):
        f.box("Window rails", x, 0.127, h, 1.04, 0.033, 0.025, "shadow")
    f.box("Cross rail", x, 0.085, 1.32, 1.04, 0.04, 0.043, "blue")


def cartouche():
    rim("Deep plaque frame", 0, -0.072, 3.39, 0.70, 0.85, 0.068, 0.15, "blue")
    rim("Plaque lip", 0, -0.15, 3.39, 0.70, 0.85, 0.017, 0.014, "blue")
    rim("Majolica border", 0, -0.021, 3.484, 0.51, 0.66, 0.013, 0.018, "ochre")
    for i in range(-1, 2):
        for j in range(-1, 3):
            f.box(
                "Tile ground",
                i * 0.16,
                -0.01,
                3.656 + j * 0.158,
                0.157,
                0.024,
                0.155,
                "plaster",
            )
    for r, m, y in [(0.20, "ochre", -0.031), (0.142, "trim", -0.04)]:
        relief("Mantle", f.arc(0, 3.83, r, 0, 360, 40)[:-1], y, 0.01, m)
    relief(
        "Shield",
        [(-0.11, 3.94), (0.11, 3.94), (0.11, 3.79), (0, 3.72), (-0.11, 3.79)],
        -0.05,
        0.015,
        "tile",
    )
    f.box("Savoy cross", 0, -0.054, 3.736, 0.041, 0.009, 0.204, "trim")
    f.box("Savoy cross", 0, -0.055, 3.824, 0.22, 0.01, 0.045, "trim")
    for i in range(-1, 2):
        relief(
            "Crown",
            f.arc(0.052 * i, 3.995, 0.044, 0, 180, 18)
            + f.arc(0.052 * i, 3.995, 0.032, 180, 0, 18),
            -0.046,
            0.018,
            "ochre",
        )
    f.box("Crown band", 0, -0.044, 3.98, 0.167, 0.03, 0.028, "ochre")
    relief(
        "Ribbon",
        f.arc(0, 3.885, 0.28, 219, 321, 32) + f.arc(0, 3.885, 0.242, 321, 219, 32),
        -0.052,
        0.032,
        "glass",
    )


def build():
    for side in (-1, 1):
        f.box("Piers", side * 1.535, 0.24, 0, 1.39, 0.48, 4.46, "trim")
        f.box("Cut ends", side * 3.435, 0.24, 0, 0.33, 0.48, 4.46, "trim")
        window(2.75 * side)
        x = side * 1.43
        f.cyl("Round posts", x, 0.26, 4.50, 0.182, 1.34, "trim")
        for z, r, h, mat in [
            (5.83, 0.196, 0.035, "blue"),
            (5.865, 0.216, 0.07, "blue"),
            (5.935, 0.195, 0.037, "trim"),
            (5.972, 0.162, 0.026, "trim"),
        ]:
            f.cyl("Caps", x, 0.26, z, r, h, mat)
    f.box("Spandrel", 0, 0.24, 3.24, 1.68, 0.48, 1.22, "trim")
    f.box("Coping", 0, 0.24, 4.46, 7.24, 0.61, 0.065, "blue")
    portal()
    cartouche()
