"""Primitives in metres, collected by named architectural element."""

from math import cos, sin, radians, hypot
from collections import defaultdict

parts = defaultdict(lambda: ([], []))


def emit(name, vs, fs, mat):
    pts, faces = parts[name, mat]
    n = len(pts)
    pts.extend(vs)
    faces.extend(tuple(n + i for i in f) for f in fs)


def poly(name, pts, z, h, mat):
    n = len(pts)
    if sum(x * v - y * u for (x, y), (u, v) in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]
    assert n > 2 and h > 0
    emit(
        name,
        [(x, y, k) for k in (z, z + h) for x, y in pts],
        [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        mat,
    )


def box(name, x, y, z, w, d, h, mat):
    assert min(w, d, h) > 0
    poly(
        name,
        [
            (x + dx * w / 2, y + dy * d / 2)
            for dx, dy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ],
        z,
        h,
        mat,
    )


def arc(x, y, r, a, b, n=20):
    return [
        (
            x + r * cos(radians(a + (b - a) * i / n)),
            y + r * sin(radians(a + (b - a) * i / n)),
        )
        for i in range(n + 1)
    ]


def cyl(name, x, y, z, r, h, mat):
    poly(name, arc(x, y, r, 0, 360, 64)[:-1], z, h, mat)


def wall(name, a, b, z, d, h, mat):
    x, y = a
    u, v = b
    length = hypot(u - x, v - y)
    if length < 0.0001:
        return
    nx = (y - v) * d / (2 * length)
    ny = (u - x) * d / (2 * length)
    poly(
        name,
        [(x - nx, y - ny), (u - nx, v - ny), (u + nx, v + ny), (x + nx, y + ny)],
        z,
        h,
        mat,
    )


def band(name, pts, z, d, h, mat):
    for a, b in zip(pts, pts[1:]):
        wall(name, a, b, z, d, h, mat)


def grille(pts, z):
    for h in (0.24, 0.57, 0.90):
        band("Tubular rails", pts, z + h, 0.045, 0.042, "metal")
    for x, y in pts:
        cyl("Stanchions", x, y, z, 0.028, 0.94, "metal")


def light(x, y, z, w=1.5, h=1.48, n=3, angle=0, door=False):
    # Negative Y is outwards on a zero-degree frontage.
    a = radians(angle)

    def strip(label, dx, dep, zz, ww, dd, hh, m):
        xx = x + dx * cos(a) + dep * sin(a)
        yy = y + dx * sin(a) - dep * cos(a)
        wall(
            label,
            (xx - ww * cos(a) / 2, yy - ww * sin(a) / 2),
            (xx + ww * cos(a) / 2, yy + ww * sin(a) / 2),
            zz,
            dd,
            hh,
            m,
        )

    strip("Deep reveals", 0, 0.01, z, w + 0.10, 0.065, h + 0.10, "shadow")
    strip(
        "Doors" if door else "Glass",
        0,
        0.045,
        z,
        w,
        0.034,
        h,
        "wood" if door else "glass",
    )
    strip("Sills", 0, 0.072, max(0, z - 0.075), w + 0.23, 0.20, min(z, 0.075), "stone")
    strip("Lintels", 0, 0.045, z + h, w + 0.15, 0.14, 0.075, "trim")
    for i in range(n + 1):
        strip("Mullions", w * (i / n - 0.5), 0.073, z, 0.046, 0.052, h, "trim")
    strip("Transoms", 0, 0.076, z + h * 0.70, w, 0.054, 0.045, "trim")


def port(x, y, z, r=0.36, angle=0):
    # Disk and reveal projected along the wall normal.
    a = radians(angle)
    for radius, d, m in [
        (r + 0.085, 0.06, "trim"),
        (r, 0.079, "shadow"),
        (0.83 * r, 0.094, "glass"),
    ]:
        pts = [
            (x + t * cos(a) + d * sin(a), y + t * sin(a) - d * cos(a), zz)
            for t, zz in arc(0, z, radius, 0, 360, 32)[:-1]
        ]
        emit("Circular lights", pts, [tuple(range(len(pts)))], m)


def outline(pts, h=5, mat="plaster", base=0):
    poly("Exterior", pts, base, h - base, mat)
    poly("Roof deck", pts, h, 0.06, "roof")
    band("Parapet", pts + pts[:1], h, 0.16, 0.27, mat)
    band("Coping", pts + pts[:1], h + 0.27, 0.23, 0.055, "trim")
    band("Skirting", pts + pts[:1], base, 0.1, 0.31, "stone")


def stairs(x, y, width, s=1):
    for n in range(3):
        box(
            "Entry flight",
            x,
            y - s * (0.775 - 0.31 * n),
            0,
            width,
            0.31,
            (n + 1) * 0.14,
            "stone",
        )
    light(x, y, 0.42, 1.15, 2.38, 2, 0 if s > 0 else 180, True)
    box("Overdoor", x, y - 0.62 * s, 2.95, width + 0.34, 1.33, 0.15, "trim")


def villa(kind):
    # Sheet 28. Distinguish the concave piazza return, shoulders and end bays.
    if kind == "A.1":
        p = [
            *arc(-8.5, 9, 2.5, 180, 0),
            (-1, 9),
            (-1, -2),
            (9, -2),
            *arc(9, -9.5, 2.5, 90, -90),
            (1, -12),
            (1, -11),
            *arc(-11, -11, 8, 0, 90),
        ]
        # The outer face bows inward between the two stepped corners.
        outline(p, 4.68)
        for i in (14, 27, 40, 53, 66, 79):
            a = radians(i)
            light(-11 + 7.98 * cos(a), -11 + 7.98 * sin(a), 1.03, 1.72, 1.90, 2, i - 90)
        for y in (1, 4, 7):
            light(-11, y, 1.22, 2.10, 1.64, 3, -90)
        for x in (2.6, 6.2):
            light(x, -12, 1.16, 2.33, 1.80)
        for x in (1.6, 6.8):
            light(x, -2, 1.20, 1.8, 1.62, 3, 180)
        for y in (1, 6.7):
            light(-1, y, 1.1, 2.2, 1.7, 3, 90)
        stairs(4.2, -2, 2.4, -1)
        light(-1, 3.8, 0.42, 1.25, 2.38, 2, 90, True)
        for i in range(3):
            box(
                "East steps", -0.25 - 0.3 * i, 3.8, 0, 0.3, 2.4, 0.14 * (i + 1), "stone"
            )
        port(-5, 9, 2, angle=180)
    elif kind == "B":
        p = [
            (-16.5, 5.5),
            (-8, 5.5),
            (-8, 2.5),
            (8, 2.5),
            (8, 5.5),
            (16.5, 5.5),
            (16.5, 0.6),
            *arc(11.5, 0.6, 5, 0, -90)[1:],
            (7, -4.4),
            (7, -5.7),
            (-7, -5.7),
            (-7, -4.4),
            *arc(-11.5, 0.6, 5, -90, -180),
        ]
        outline(p, 4.24)
        for s in (-1, 1):
            stairs(s * 5.66, 2.5, 2.48, -1)
            light(s * 2.65, 2.5, 1.4, 2.45, 1.5, 3, 180)
            light(s * 3.44, -5.7, 1.05, 4.4, 1.80, 5)
            light(s * 12.1, 5.5, 1.2, 3.75, 1.56, 4, 180)
            light(s * 16.5, 3, 1.2, 2.5, 1.7, 3, s * 90)
            for t in (-65, -45, -25):
                a = t if s == 1 else -180 - t
                light(
                    s * 11.5 + 5 * cos(radians(a)),
                    0.6 + 5 * sin(radians(a)),
                    1.08,
                    1.67,
                    1.8,
                    2,
                    a + 90,
                )
            port(s * 1.03, -5.7, 2.16)
    else:
        p = [
            (-8, -4.9),
            (8, -4.9),
            (8, -3.3),
            (13, -3.3),
            *arc(13, -0.65, 2.65, -90, 90)[1:],
            (13, 4.05),
            (8, 4.05),
            (8, 4.92),
            (-8, 4.92),
            (-8, 4.05),
            (-13, 4.05),
            *arc(-13, -0.65, 2.65, 90, 270),
            (-8, -3.3),
        ]
        outline(p, 4.42)
        for s in (-1, 1):
            stairs(s * 10.25, -3.3, 2.04)
            light(s * 4.5, -4.9, 1.1, 4.84, 1.8, 6)
            light(s * 4.6, 4.92, 1.4, 3.36, 1.45, 4, 180)
            light(s * 10.55, 4.05, 1.4, 2.12, 1.45, 3, 180)
            port(s * 1.4, 4.92, 2, angle=180)
            for t in (-45, 0, 45):
                a = t if s > 0 else 180 + t
                light(
                    s * 13 + 2.65 * cos(radians(a)),
                    -0.65 + 2.65 * sin(radians(a)),
                    1.1,
                    1.8,
                    1.75,
                    2,
                    a + 90,
                )


def flight(x, y, sign, workers=False):
    # External straight stair climbs towards the front gallery.
    for i in range(22):
        box(
            "External stair", x, y - i * 0.255, 0, 1.22, 0.255, (i + 1) * 0.165, "stone"
        )
    z = 22 * 0.165
    box("Top landing", x, y - 6.02, z - 0.175, 1.35, 1.15, 0.169, "stone")
    X = x + sign * 0.62
    if workers:
        q = [(y + 0.13, 0), (y - 5.55, z - 0.31), (y - 5.55, z + 0.88), (y + 0.13, 1)]
        vs = [(X + dd, Y, Z) for dd in (-0.092, 0.092) for Y, Z in q]
        emit(
            "Masonry stair guard",
            vs,
            [
                (0, 1, 2, 3),
                (7, 6, 5, 4),
                (0, 4, 5, 1),
                (3, 2, 6, 7),
                (1, 5, 6, 2),
                (0, 3, 7, 4),
            ],
            "terracotta",
        )
        box("Landing guard", X, y - 6.02, z, 0.18, 1.15, 0.9, "terracotta")
    else:
        for i in (0, 7, 14, 21):
            cyl("Stair posts", X, y - 0.255 * i, 0.165 * (i + 1), 0.028, 0.95, "metal")
        for h in (0.30, 0.66, 1.08):
            vs = [
                (X + dx, y - 5.355 * t, h + 3.465 * t + dz)
                for dx in (-0.024, 0.024)
                for t, dz in [(0, 0), (1, 0), (1, 0.046), (0, 0.046)]
            ]
            emit(
                "Stair rails",
                vs,
                [
                    (0, 1, 2, 3),
                    (7, 6, 5, 4),
                    (0, 4, 5, 1),
                    (3, 2, 6, 7),
                    (1, 5, 6, 2),
                    (0, 3, 7, 4),
                ],
                "metal",
            )
        grille([(X, y - 5.35), (X, y - 6.58), (x - sign * 0.6, y - 6.58)], z)


def apartments(kind):
    # The front projects at the centre for the ribbon-window type.
    curved = kind == "3"
    a = 10.4 if curved else 8.55
    b = 4.15 if curved else 4.96
    c = 4.45
    h = 7.28
    if curved:
        p = [
            (-a, b),
            (-2.6, b),
            (-2.6, b - 0.88),
            (2.6, b - 0.88),
            (2.6, b),
            (a, b),
            (a, 0.2),
            (a - 1.45, 0.2),
            *arc(a - 4.55, 0.2, 3.10, 0, -90)[1:],
            (c, -2.9),
            (c, -b),
            (-c, -b),
            (-c, -2.9),
            *arc(-a + 4.55, 0.2, 3.1, -90, -180),
            (-a, 0.2),
        ]
    else:
        p = [
            (-a, b),
            (-c, b),
            (-c, b - 1.95),
            (c, b - 1.95),
            (c, b),
            (a, b),
            (a, -b + 1.95),
            (c, -b + 1.95),
            (c, -b),
            (-c, -b),
            (-c, -b + 1.95),
            (-a, -b + 1.95),
        ]
    outline(p, h)
    for i in (0, 1):
        z = i * 3.63
        if curved:
            for s in (-1, 1):
                light(s * 2.12, -b, z + 1.0, 2.3, 1.68, 3)
                for angle in (-72, -43, -14):
                    t = angle if s == 1 else 180 - angle
                    light(
                        s * (a - 4.55) + 3.10 * cos(radians(t)),
                        0.2 + 3.10 * sin(radians(t)),
                        z + 0.99,
                        1.52,
                        1.62,
                        2,
                        t + 90,
                    )
                port(s * 3.55, b, z + 2.05, 0.405, 180)
                light(s * 6.38, b, z + 0.94, 3.3, 1.67, 4, 180)
            light(0, b - 0.88, z + 0.99, 4.37, 1.73, 6, 180)
        else:
            light(0, -b, z + 1.03, 7.45, 1.49, 12)
            light(0, b - 1.95, z + 1.18, 5.5, 1.25, 6, 180)
            for s in (-1, 1):
                light(s * 5.32, -b + 1.95, z + 0.02, 1.03, 2.5, 2, door=True)
                light(s * 7.36, -b + 1.95, z + 0.98, 1.68, 1.54, 2)
                light(s * 6.57, b, z + 1.1, 2.21, 1.61, 3, 180)
                port(s * a, -1.16, z + 2, 0.36, s * 90)
                light(s * a, 2.48, z + 1.2, 1.5, 1.5, 2, s * 90)
    for s in (-1, 1):
        if curved:
            # Roll the balcony round the bay, leaving access from the end flight.
            path = [
                (c, -4.43),
                (a - 4.55, -4.43),
                *arc(a - 4.55, 0.2, 4.63, -90, 0)[1:],
                (a + 0.06, 0.2),
            ]
            poly(
                "Curved terraces",
                [(s * x, y) for x, y in path + [(a - 1.5, 1.2), (c, 1.2)]],
                3.47,
                0.16,
                "trim",
            )
            grille([(s * x, y) for x, y in [*path[:17:4], (a + 0.02, -0.90)]], 3.63)
            light(s * (a - 0.69), 0.2, 3.66, 1.05, 2.38, 2, door=True)
            light(s * (a - 0.69), 0.2, 0.04, 1.05, 2.4, 2, door=True)
            flight(s * (a + 0.62), 5.68, s)
        else:
            y = -b + 1.96
            pts = [
                (c, -b - 0.12),
                (a - 0.44, -b - 0.12),
                *arc(a - 0.44, -b + 0.82, 0.94, -90, 0)[1:],
                (a + 0.50, y),
            ]
            poly(
                "Balconies", [(s * x, t) for x, t in pts + [(c, y)]], 3.46, 0.17, "trim"
            )
            grille([(s * x, t) for x, t in [pts[0], *pts[1::5]]], 3.63)
            flight(s * (a + 0.62), y + 5.44, s)


def worker(v):
    a, b = ((9.48, 4.35), (7.8, 5.28), (9.9, 4.9))[v]
    m = "terracotta"
    p = [
        (-a, b),
        (-a * 0.62, b),
        (-a * 0.62, b + 0.88),
        (a * 0.62, b + 0.88),
        (a * 0.62, b),
        (a, b),
        (a, -b),
        (0.61 * a, -b),
        (0.61 * a, -b + 1.28),
        (-0.61 * a, -b + 1.28),
        (-0.61 * a, -b),
        (-a, -b),
    ]
    outline(p, 7.22, m)
    for s in (-1, 1):
        for story in (0, 3.63):
            light(s * a * 0.8, -b, story + 0.99, 1.32, 1.9, 2)
            light(s * a * 0.81, b, story + 1.04, 1.2, 1.78, 2, 180)
            light(s * 3.5, b + 0.88, story + 1.08, 1.46, 1.66, 2, 180)
            port(s * a, 0.5, story + 2.05, 0.33, s * 90)
            light(s * 1.44, -b + 1.28, story + 0.05, 1.07, 2.52, 2, door=True)
            light(s * 3.64, -b + 1.28, story + 1, 1.23, 1.46, 2)
        flight(s * (a + 0.62), -b + 5.47, s, True)
    edge = a + 0.675
    ret = 0.61 * a
    poly(
        "Gallery",
        [
            (x, y - b)
            for x, y in [
                (-edge, -1.24),
                (edge, -1.24),
                (edge, 0),
                (ret, 0),
                (ret, 1.28),
                (-ret, 1.28),
                (-ret, 0),
                (-edge, 0),
            ]
        ],
        3.44,
        0.19,
        "stone",
    )
    box("Heavy parapet", 0, -b - 1.14, 3.63, 2 * a + 2.48, 0.18, 0.88, m)
    box("Gallery coping", 0, -b - 1.14, 4.51, 2 * a + 2.53, 0.205, 0.08, "trim")
    for s in (-1, 1):
        box("Gallery supports", s * 4.53, -b - 1.06, 0, 0.38, 0.38, 3.44, m)


def shops(name):
    a = 7 if name == "Lulludi" else 12.45
    outline([(-a, 0), (a, 0), (a, 6.2), (-a, 6.2)], 7.86)
    box("Canopy", 0, -0.6, 3.9, a * 2, 1.31, 0.21, "trim")
    if name == "Lulludi":
        for x in [-2.58, 1.02, 4.76]:
            light(x, 0, 4.13, 1.46, 2.00, 2)
            light(x, 0, 0.13, 3.04, 3.13, 4)
        port(-5.65, 0, 5.55, 0.64)
        light(-5.78, 0, 0.05, 1.45, 3.15, 2, door=True)
        grille([(-6.95, 0), *[(i * 1.39, -1.2) for i in range(-5, 6)], (6.95, 0)], 4.11)
    else:
        for i in range(6):
            x = -10.43 + i * 4.17
            light(x, 0, 0.07, 1.47 if i == 1 else 3.46, 2.82, 4, door=i == 1)
            light(x, 0, 4.65, 2.3 if i % 3 == 1 else 1.15, 1.72, 3)
        box("Upper string", 0, -0.14, 6.42, 21.2, 0.34, 0.13, "stone")


def proposal():
    outline([(-10, 1), (-10, -4), (10, -4), (10, 8), (4, 8), (4, 3), (2, 1)], 4.3)
    cyl("Curved west room", -10, -1.5, 0, 2.5, 4.44, "plaster")
    cyl("Eastern drum", 7, -1.5, 0, 3.95, 5.3, "plaster")
    cyl("Drum rim", 7, -1.5, 5.3, 4.06, 0.15, "trim")
    for a in range(-160, 1, 20):
        light(
            7 + 3.95 * cos(radians(a)),
            -1.5 + 3.95 * sin(radians(a)),
            0.93,
            1.31,
            2.18,
            2,
            a + 90,
        )
    for x in (-7, -3):
        light(x, -4, 1.19, 2.5, 1.63, 3)
    port(1, -4, 2.41, 0.69)
    stairs(5.72, 8, 2.6, -1)
    light(10, 5.86, 1.1, 2, 1.7, 3, 90)


def customs():
    # A developed elevation records facade lengths. The corner folds twice.
    outline([(-11, -1.8), (-4.2, -8.4), (11, -8.4), (11, 8.4), (-11, 8.4)], 7.68)
    for s in (1.02, 5.06):
        for x in (-2.9, -0.4, 2.9, 5.45):
            light(x, -8.4, s, 1.92, 1.56, 5)
        for y in (-0.18, 2.45, 5.2, 7.3):
            light(-11, y, s, 1.73, 1.56, 4, -90)
        for x in (-7, -1, 5, 8):
            light(x, 8.4, s + 1.12, 1.9, 0.59, 3, 180)
        for y in (-6, -2, 2, 6):
            light(11, y, s + 1.12, 1.5, 0.6, 3, 90)
    x, y = -7.60, -5.10

    def pt(t, d):
        return (x + t * 0.7176 - d * 0.6965, y - t * 0.6965 - d * 0.7176)

    for z in (0.95, 3, 4.82, 6.55, 7.77):
        runs = [[(11, -8.4)]]
        if z < 4:
            runs[-1].append((10.1, -8.4))
            runs.append([(6.7, -8.4)])
        runs[-1].append((-4.2, -8.4))
        if z < 2:
            runs[-1].append(pt(2.02, 0))
            runs.append([pt(-2.02, 0)])
        runs[-1].extend([(-11, -1.8), (-11, 8.4)])
        for run in runs:
            band("String courses", run, z, 0.33, 0.12, "stone")
    light(8.4, -8.4, 0.32, 3.2, 4.35, 6, door=True)
    light(x, y, 0.075, 3.88, 2.86, 5, -44.145, True)
    light(x, y, 4.90, 5.3, 1.72, 7, -44.145)

    def ring(w, d):
        return [pt(-w, 0), pt(-w, d), pt(w, d), pt(w, 0)]

    poly("Corner terrace", ring(4.24, 2.49), 3.56, 0.24, "stone")
    for sign in (-1, 1):
        cyl("Entrance columns", *pt(sign * 2.99, 1.85), 0, 0.34, 3.56, "stone")
        cyl("Terrace columns", *pt(sign * 2.99, 1.85), 3.80, 0.21, 3.12, "trim")
    grille(
        [
            pt(-4.13, 0.05),
            *[pt(i * 4.13 / 3, 2.4) for i in range(-3, 4)],
            pt(4.13, 0.05),
        ],
        3.8,
    )
    poly("Tile eaves", ring(5.17, 3.28), 6.92, 0.17, "wood")
    emit(
        "Hipped tile roof",
        [(a, b, 7.09) for a, b in ring(5.17, 3.28)]
        + [(*pt(t, 0.10), 8.11) for t in (-1.9, 1.9)],
        [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (0, 4, 5, 3)],
        "tile",
    )
