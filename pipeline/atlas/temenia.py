"""Temenia cemetery. Martinoli & Perotti, pp. 248–249, ALL drawings.

Separate studies, looking along +Y from the approach. The gate origin is
the front face. The chapel origin is the head of the stair. Neither study
includes the sloping terrain, the avenue or the later Orthodox alterations.
"""

from math import hypot, pi, cos, sin
from random import Random

import forms as f


def _loft(name, rings, mat):
    """Sweep a closed profile in positive order about the direction of travel."""
    n = len(rings[0])
    end = n * (len(rings) - 1)
    faces = [tuple(reversed(range(n))), tuple(range(end, end + n))]
    for start in range(0, end, n):
        for k in range(n):
            i, j = start + k, start + (k + 1) % n
            faces.append((i, j, j + n, i + n))
    f.emit(name, [v for ring in rings for v in ring], faces, mat)


def _section(name, profile, y0, y1, mat):
    """Extrude a transverse section between two stations."""
    area = sum(
        x * v - z * u for (x, z), (u, v) in zip(profile, profile[1:] + profile[:1])
    )
    if area > 0:
        profile = profile[::-1]
    _loft(name, [[(x, y, z) for x, z in profile] for y in (y0, y1)], mat)


def _arch(name, profile, spring, foot=None, mat="plaster"):
    """Radius/depth profile round the head, optionally carried to the ground."""
    rings = []
    if foot is not None:
        rings.append([(r, y, foot) for r, y in profile])
    for i in range(97):
        a = pi * i / 96
        rings.append([(r * cos(a), y, spring + r * sin(a)) for r, y in profile])
    if foot is not None:
        rings.append([(-r, y, foot) for r, y in profile])
    _loft(name, rings, mat)


def _rim(name, r0, r1, y0, y1, spring, foot=None, mat="trim"):
    _arch(name, [(r0, y0), (r1, y0), (r1, y1), (r0, y1)], spring, foot, mat)


def _bar(name, a, b, y, w, d, mat="metal"):
    x, z = a
    u, v = b
    k = 0.5 * w / hypot(u - x, v - z)
    dx, dz = (z - v) * k, (u - x) * k
    _section(
        name,
        [(x + dx, z + dz), (u + dx, v + dz), (u - dx, v - dz), (x - dx, z - dz)],
        y - d / 2,
        y + d / 2,
        mat,
    )


def _finial(y, z, h):
    f.cyl("Cross socket", 0, y, z - 0.03, h * 0.065, h * 0.15, "metal")
    f.box("Crown cross", 0, y, z, h * 0.037, 0.048, h, "metal")
    f.box("Crown cross", 0, y, z + h * 0.77, h * 0.38, 0.055, h * 0.037, "metal")
    for side in (-1, 1):
        _bar(
            "Cross stays",
            (side * h * 0.18, z - 0.025),
            (0, z + 0.36 * h),
            y,
            0.024,
            0.025,
        )


def _screen(y, floor, half, count):
    # Paired iron leaves. Counts and ornament are readings of a small elevation.
    z = floor + 0.06
    for side in (-1, 1):
        h = 1.87
        for x in (0.041, half - 0.045):
            f.box("Gate stiles", side * x, y, z, 0.065, 0.085, h, "metal")
        span = half - 0.086
        for t in (0.07, 0.24, 1.43, 1.62):
            f.box(
                "Gate rails",
                side * (0.041 + span / 2),
                y,
                z + t,
                span,
                0.056,
                0.044,
                "metal",
            )
        for k in range(1, count):
            x = side * (0.041 + span * k / count)
            f.box("Wrought bars", x, y, z + 0.073, 0.03, 0.036, 1.79, "metal")
            for t in (0.24, 1.43):
                f.box("Iron collars", x, y, z + t - 0.012, 0.057, 0.071, 0.069, "metal")
            _section(
                "Picket tips",
                [
                    (x, z + h + 0.10),
                    (x + 0.038, z + h - 0.028),
                    (x, z + h - 0.095),
                    (x - 0.038, z + h - 0.028),
                ],
                y - 0.023,
                y + 0.023,
                "metal",
            )
        for t in (0.26, 1.49):
            f.cyl("Pintles", side * (half - 0.02), y, z + t, 0.05, 0.16, "metal")
        f.box(
            "Lock plates", side * 0.088, y - 0.04, z + 0.82, 0.14, 0.035, 0.19, "metal"
        )
    f.box("Grille cross", 0, y, z + 1.58, 0.059, 0.07, 1.02, "metal")
    f.box("Grille cross", 0, y, z + 2.28, 0.53, 0.074, 0.055, "metal")


def _base(side, path):
    """Low exposed masonry bordering the approach. Joint positions conjectural."""
    rng = Random(1936)
    for (x, y), (u, v) in zip(path, path[1:]):
        length = hypot(u - x, v - y)
        dx, dy = (u - x) / length, (v - y) / length
        for course in range(2):
            a = 0
            while a < length - 0.01:
                b = a + rng.uniform(0.26, 0.55)
                if b > length - 0.17:
                    b = length
                d = rng.uniform(0.035, 0.075)
                corners = [
                    (side * (x + dx * t + dy * p), y + dy * t - dx * p)
                    for t, p in ((a, -0.01), (b, -0.01), (b - 0.01, d), (a + 0.01, d))
                ]
                f.poly(
                    "Exposed plinth",
                    corners,
                    course * 0.212,
                    rng.uniform(0.188, 0.21),
                    "stone",
                )
                a = b


def _cell(side):
    # 5.10 m bay. The leaf on the rear and light on the outer wall are
    # modelled in wall openings. No allocation of the two uses to a side.
    def block(x0, x1, y0, y1, z0, z1, name="Cell masonry", mat="plaster"):
        f.box(
            name,
            side * (x0 + x1) / 2,
            (y0 + y1) / 2,
            z0,
            x1 - x0,
            y1 - y0,
            z1 - z0,
            mat,
        )

    block(1.25, 1.65, 1, 4.6, 0, 2.57)
    block(1.65, 5.95, 1, 4.2, 0, 0.06, "Cell floors", "paving")
    block(1.65, 3.17, 4.2, 4.6, 0, 2.57)
    block(4.43, 5.95, 4.2, 4.6, 0, 2.57)
    block(3.17, 4.43, 4.2, 4.6, 2.20, 2.57)
    block(3.17, 4.43, 4.2, 4.6, 0, 0.06, "Thresholds", "stone")
    block(3.17, 4.43, 4.33, 4.41, 0.06, 2.2, "Cell doors", "wood")
    for x in (3.17, 3.77, 4.37):
        block(x, x + 0.06, 4.41, 4.46, 0.06, 2.2, "Door stiles", "trim")
    for z in (0.16, 1.01, 2.09):
        block(3.23, 4.37, 4.41, 4.435, z, z + 0.065, "Door rails", "trim")
    block(5.95, 6.35, 1, 1.46, 0, 2.57)
    block(5.95, 6.35, 2.69, 4.60, 0, 2.57)
    block(5.95, 6.35, 1.46, 2.69, 0, 1.01)
    block(5.95, 6.35, 1.46, 2.69, 2.17, 2.57)
    block(5.95, 6.44, 1.46, 2.69, 1.01, 1.075, "Sills", "stone")
    block(6.14, 6.17, 1.46, 2.69, 1.075, 2.17, "Cell windows", "glass")
    for y in (1.46, 2.05, 2.64):
        block(6.17, 6.23, y, y + 0.05, 1.075, 2.17, "Window joinery", "trim")
    block(6.17, 6.21, 1.46, 2.69, 1.83, 1.88, "Transoms", "trim")
    block(1.25, 6.35, 1, 4.60, 2.57, 2.68, "Slabs", "plaster")
    block(1.25, 6.35, 1, 4.60, 2.68, 2.75, "Cell roofs", "roof")

    # Curved shoulders of the recessed forecourt. At the outer end the
    # tangent turns square to meet the cemetery wall, as on the plan.
    edge = [(3.25, 0)] + f.arc(4.85, -1.50, 1.50, 90, 0, 20)
    # The outside return is solid to the outer face of the side wall.
    footprint = edge + [(6.35, 1), (3.25, 1)]
    f.poly(
        "Forecourt returns", [(side * x, y) for x, y in footprint], 0, 2.64, "plaster"
    )
    cap = [(3.25, -0.065)] + f.arc(4.85, -1.50, 1.435, 90, 0, 20)
    cap += [(6.35, -1.50), (6.35, 1), (3.25, 1)]
    f.poly("Coping returns", [(side * x, y) for x, y in cap], 2.64, 0.11, "trim")
    _base(side, edge)

    # Short excerpts only. The original elevation continues down the hill.
    levels = [(6.35, 9.15, 2.75), (9.15, 11.65, 2.10)]
    if side < 0:
        levels.append((11.65, 13.85, 1.49))
    else:
        levels[-1] = (9.15, 13.85, 2.10)
    for i, (a, b, h) in enumerate(levels):
        rounded = i < len(levels) - 1

        def end_curve(r):
            if rounded:
                return f.arc(b - 0.55, h - 0.55, r, 90, 0, 16)
            return [(b, h - 0.55 + r)]

        curve = [(a, h - 0.11)] + end_curve(0.44)
        if rounded:
            curve.append((b, h - 0.55))
        wall = [(a, 0)] + curve + [(b, 0)]
        top = (
            [(a, h)]
            + end_curve(0.55)
            + list(reversed(curve[:-1] if rounded else curve))
        )
        for name, p, mat, over in [
            ("Boundary", wall, "plaster", 0),
            ("Rolled coping", top, "trim", 0.062),
        ]:
            _section(name, [(side * x, z) for x, z in p], -1.5 - over, -1.1 + over, mat)
        _base(side, [(a, -1.5), (b, -1.5)])


def gate():
    """12.70 m paired lodge frontage, 2.50 m clear passage. Z zero at threshold."""
    # The opening narrows back into the wall. Sweep the reveal together
    # with the haunches so the mouldings continue uninterrupted up the jambs.
    reveal = [
        (2.25, 0),
        (3.25, 0),
        (3.25, 1),
        (1.25, 1),
        (1.25, 0.74),
        (1.34, 0.74),
        (1.34, 0.69),
    ]
    reveal += f.arc(2.11, 0.69, 0.61, 180, 270, 20)
    reveal += [(2.20, 0.08), (2.20, 0.035), (2.25, 0.035)]
    _arch("Portal and splayed reveal", reveal, 2.75, 0)
    _rim("Inner fillet", 2.25, 2.32, -0.085, 0, 2.75, 0)
    _rim("Outer fillet", 2.32, 2.39, -0.045, 0, 2.75, 0)
    _rim("Arch coping", 3.11, 3.25, -0.08, 0, 2.75)
    _finial(0.36, 6, 1.5)
    _screen(0.86, 0, 1.25, 7)
    f.box("Passage paving", 0, 2.8, 0, 2.50, 3.60, 0.035, "paving")
    for side in (-1, 1):
        _cell(side)


def _altar():
    # Stepped base, central panelled support and mensa. The drawing shows a
    # crucifix and candles. Only the cross and unlit candlesticks are indicated.
    for z, w, depth, h, mat in (
        (1, 2.12, 2.04, 0.13, "stone"),
        (1.13, 1.81, 0.91, 0.095, "trim"),
        (1.225, 1.57, 0.79, 0.71, "stone"),
        (1.935, 1.87, 0.94, 0.08, "trim"),
        (2.015, 2.08, 1.01, 0.13, "stone"),
        (2.145, 2.02, 0.97, 0.055, "trim"),
    ):
        y = 4 - depth / 2 if z == 1 else 2.81
        f.box("Altar", 0, y, z, w, depth, h, mat)
    for x in (-0.49, 0, 0.49):
        f.box("Recess borders", x, 2.396, 1.296, 0.43, 0.04, 0.56, "trim")
        f.box("Altar panels", x, 2.367, 1.35, 0.34, 0.02, 0.45, "stone")
    for x in (-0.87, -0.61, -0.36, 0.36, 0.61, 0.87):
        h = 1.19 - 0.64 * abs(x)
        for z, r, height, mat in [
            (2.20, 0.09, 0.045, "ochre"),
            (2.245, 0.027, 0.20, "ochre"),
            (2.445, 0.077, 0.055, "ochre"),
            (2.5, 0.035, h - 0.3, "trim"),
        ]:
            f.cyl("Altar lights", x, 2.79, z, r, height, mat)
    f.box("Sanctuary cross", 0, 3.88, 2.15, 0.18, 0.24, 3.45, "wood")
    f.box("Sanctuary cross", 0, 3.865, 4.96, 1.71, 0.27, 0.17, "wood")


def chapel():
    """Raised open chapel, with the barrel running back from the grille."""
    f.box("Podium", 0, 2, 0, 5, 4, 0.93, "plaster")
    f.box("Chapel pavement", 0, 2, 0.93, 5, 4, 0.07, "paving")
    for i in range(5):
        level = (i + 1) / 6
        y = -1.35 + 0.30 * i
        f.box("Stair risers", 0, y, 0, 5, 0.30, level - 0.038, "stone")
        f.box("Treads", 0, y - 0.013, level - 0.038, 5, 0.326, 0.038, "trim")
    f.box("Landing nosing", 0, -0.013, 0.962, 5, 0.026, 0.038, "trim")

    # Inclined outer faces and two reversed quadrant turns at the spring.
    profile = [(2.5, 0), (3.75, 0), (3.50, 2.80)]
    profile += f.arc(3.50, 3.05, 0.25, -90, -180, 12)[1:]
    profile += f.arc(3.00, 3.05, 0.25, 0, 90, 12)[1:]
    profile += [(3.00, 3.50), (2.50, 3.50)]
    for side in (-1, 1):
        _section(
            "Battered flanks", [(side * x, z) for x, z in profile], 0, 4.50, "plaster"
        )
        f.box("Stair cheeks", side * 2.75, -0.75, 0, 0.50, 1.50, 0.95, "plaster")
        f.box("Cheek caps", side * 2.75, -0.76, 0.95, 0.53, 1.52, 0.065, "stone")

    # The longitudinal section shows a thinner vault between raised ends.
    _rim("Barrel vault", 2.50, 2.75, 0.25, 4, 3.50, mat="roof")
    _rim("Front arch", 2.50, 3, 0, 0.25, 3.50, mat="plaster")
    _rim("Arch bead", 2.50, 2.59, -0.045, 0, 3.50, 1)
    end = [(-2.5, 0), (2.5, 0)] + f.arc(0, 3.5, 2.50, 0, 180, 96)
    _section("Sanctuary wall", end, 4, 4.50, "plaster")
    _rim("Rear arch", 2.5, 3, 4, 4.50, 3.50, mat="plaster")
    _finial(0.125, 6.50, 1.18)
    _screen(0.13, 1.0, 2.5, 15)
    _altar()
