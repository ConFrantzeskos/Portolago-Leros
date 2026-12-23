"""Two unplaced studies after photographs of an institutional interior.

The wall with windows on both sides is drawn in section, with the near wall
removed above the low plinth. The decorated pavements are separate specimens.
All working dimensions follow a nominal 250 mm square, not a scale bar.
"""

import random
import math
from forms import box, cyl, poly, emit

UNIT = 0.25


def gallery():
    # Long axis X. The transverse cut keeps both lines on both edges visible.
    box("Floor bed", 0, 0, 0, 7.5, 2.8, 0.10, "mortar")
    for i in range(30):
        for j in range(10):
            box(
                "Square field",
                (i - 14.5) * UNIT,
                (j - 4.5) * UNIT,
                0.10,
                0.247,
                0.247,
                0.018,
                "roof",
            )
    for side in (-1, 1):
        for y in (0.94, 1.055):
            box("Double inlay", 0, side * y, 0.118, 7.5, 0.045, 0.002, "ink")
        box("Skirting", 0, side * 1.313, 0.10, 7.5, 0.174, 0.175, "cement")
    box("Painted dado", 0, 1.325, 0.27, 7.5, 0.15, 0.84, "peach")
    box("Wall below sill", 0, 1.325, 1.11, 7.5, 0.15, 0.11, "peach")
    box("Above windows", 0, 1.325, 2.77, 7.5, 0.15, 0.74, "trim")
    for i in range(6):
        x = (i - 2.5) * 1.44
        box("Piers", x, 1.325, 1.64, 0.30, 0.15, 1.13, "trim")
        box("Lower wash", x, 1.325, 1.22, 0.30, 0.15, 0.42, "peach")
    for j in range(5):
        x = (j - 2) * 1.44
        box("Sill", x, 1.29, 1.19, 1.18, 0.24, 0.035, "cement")
        for i in (-1, 1):
            box("Casement jambs", x + i * 0.548, 1.33, 1.22, 0.044, 0.06, 1.55, "roof")
        for i in range(3):
            box("Fixed rails", x, 1.33, 1.22 + i * 0.75, 1.06, 0.06, 0.05, "roof")
        for i in range(2):
            # Tilt glazed sashes out about their top horizontal rails.
            t = math.radians(20 if j in (1, 4) else 0)
            yy, zz = math.sin(t), math.cos(t)
            top = 1.97 + i * 0.75

            def sash(name, x0, x1, a, b, width, mat):
                corners = [
                    (1.33 + yy * v + zz * u, top - zz * v + yy * u)
                    for v, u in [(a, -width), (b, -width), (b, width), (a, width)]
                ]
                emit(
                    name,
                    [(xs, y, z) for xs in (x0, x1) for y, z in corners],
                    [(3, 2, 1, 0), (4, 5, 6, 7)]
                    + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)],
                    mat,
                )

            sash("Glazing", x - 0.49, x + 0.49, 0.03, 0.67, 0.005, "glass")
            for s in (-1, 1):
                sash(
                    "Opening stiles",
                    x + s * 0.508 - 0.018,
                    x + s * 0.508 + 0.018,
                    0,
                    0.70,
                    0.016,
                    "trim",
                )
            for a in (0, 0.67):
                sash("Opening rails", x - 0.49, x + 0.49, a, a + 0.03, 0.016, "trim")
        if j in (1, 3):
            for k in range(23):
                box(
                    "Radiator blades",
                    x + (k - 11) * 0.037,
                    1.17,
                    0.32,
                    0.029,
                    0.115,
                    0.52,
                    "trim",
                )
            for z in (0.335, 0.81):
                box("Manifold", x, 1.19, z, 0.91, 0.087, 0.03, "roof")
    # Partial ceiling slab exposes pendant drops.
    box("Cut ceiling", 0, 0.61, 3.51, 7.5, 1.58, 0.135, "trim")
    for x in (-2.75, 0, 2.75):
        cyl("Light rose", x, 0, 3.46, 0.066, 0.05, "iron")
        cyl("Drop", x, 0, 3.055, 0.009, 0.405, "iron")
        cyl("Cap", x, 0, 3.02, 0.052, 0.07, "metal")
        vs = [(x, 0, 2.765)]
        for k in range(1, 16):
            a = math.pi * k / 16
            for j in range(32):
                b = math.tau * j / 32
                vs.append(
                    (
                        x + 0.14 * math.sin(a) * math.cos(b),
                        0.14 * math.sin(a) * math.sin(b),
                        2.905 - 0.14 * math.cos(a),
                    )
                )
        vs.append((x, 0, 3.045))
        fs = []
        for j in range(32):
            a, b = 1 + j, 1 + (j + 1) % 32
            fs.extend([(0, b, a), (481, a + 448, b + 448)])
            fs.extend((a + k, b + k, b + k + 32, a + k + 32) for k in range(0, 448, 32))
        emit("Opaline globes", vs, fs, "trim")


def inlays():
    # Both sections lie in a single plane. Small extra relief keeps the
    # coloured inlay visible in a solid viewport without a texture file.
    rng = random.Random(1936)
    h = 0.080
    for x, y, n, m in [(0, 0.25, 5, 5), (0, -0.68, 7, 2)]:
        box("Backing", x, y, 0, n * UNIT, m * UNIT, 0.055, "mortar")
        for i in range(n):
            for j in range(m):
                u = x + (i - (n - 1) / 2) * UNIT
                v = y + (j - (m - 1) / 2) * UNIT
                box("Terrazzo flags", u, v, 0.055, 0.248, 0.248, 0.025, "cement")
                for _ in range(195):
                    a, b = (
                        u + rng.uniform(-0.120, 0.120),
                        v + rng.uniform(-0.120, 0.120),
                    )
                    r = rng.uniform(0.001, 0.004)
                    emit(
                        "Aggregate",
                        [
                            (
                                a + r * math.cos(k * 1.57),
                                b + r * math.sin(k * 1.57),
                                h + 0.00016,
                            )
                            for k in range(4)
                        ],
                        [(0, 1, 2, 3)],
                        rng.choice(["chip", "chip", "mortar", "roof"]),
                    )
    for side in (-1, 1):
        for u, w, t in [(0.344, 0.062, 0.75), (0.208, 0.043, 0.44)]:
            box("Square vertical", side * u, 0.25, h, w, t, 0.001, "ink")
            box("Square horizontal", 0, 0.25 + side * u, h, t - w, w, 0.00085, "ink")
        for s in (-1, 1):
            y = 0.25 + s * 0.208
            x = side * 0.208
            for a, b in [(0.052, -0.016), (-0.016, 0.052)]:
                cyl("Corner lobes", x + side * a, y + s * b, h, 0.033, 0.0013, "ink")
            cyl("Junction", x, y, h, 0.026, 0.0017, "ink")
            box("Stop", side * 0.171, 0.25 + s * 0.171, h, 0.026, 0.026, 0.001, "ink")
            poly(
                "Fleuron",
                [
                    (side * (0.28 + a), 0.25 + s * (0.28 + b))
                    for a, b in [
                        (-0.022, -0.022),
                        (0.003, -0.013),
                        (0.021, -0.018),
                        (0.016, 0),
                        (0.021, 0.021),
                        (0, 0.016),
                        (-0.018, 0.021),
                        (-0.013, 0.003),
                    ]
                ],
                h,
                0.001,
                "ink",
            )
        box("Strip outer rules", 0, -0.68 + side * 0.111, h, 1.75, 0.028, 0.001, "ink")
    # Two opposed square turns to each repeat.
    for i in range(7):
        x = (i - 3) * 0.25
        for sign in (-1, 1):
            for a, b, w, d in [
                (0, 0.060, 0.204, 0.027),
                (-0.088, 0.021, 0.028, 0.072),
                (-0.055, -0.002, 0.044, 0.027),
            ]:
                box(
                    "Running key", x + sign * a, -0.68 + sign * b, h, w, d, 0.001, "ink"
                )
            box(
                "Cross link",
                x + sign * 0.01,
                -0.68 + sign * 0.028,
                h,
                0.028,
                0.077,
                0.0012,
                "ink",
            )
