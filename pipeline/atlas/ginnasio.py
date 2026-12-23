"""The 1938 school proposal. Read Martinoli & Perotti pp. 256–257 together.

X is the horizontal street dimension. Y increases away from the street.
The drawing measures 28.50 to the stair return, not the tip of the refectory.
"""

from math import cos, sin, radians, pi
import forms as f


def panes(x, y, z, width, height=1.55, cols=6, rows=4, a=0, door=False):
    c, s = cos(radians(a)), sin(radians(a))

    def slat(label, u, v, h, w, d, t, mat):
        u1, u2 = u - w / 2, u + w / 2
        f.wall(
            label,
            (x + u1 * c + v * s, y + u1 * s - v * c),
            (x + u2 * c + v * s, y + u2 * s - v * c),
            h,
            d,
            t,
            mat,
        )

    slat("Recess", 0, 0, z, width + 0.08, 0.08, height, "shadow")
    slat(
        "Doors" if door else "Glass",
        0,
        0.045,
        z,
        width,
        0.035,
        height,
        "wood" if door else "glass",
    )
    for i in range(cols + 1):
        slat(
            "Vertical bars",
            width * (i / cols - 0.5),
            0.08,
            z,
            0.043,
            0.046,
            height,
            "stone",
        )
    for j in range(rows + 1):
        slat(
            "Horizontal bars",
            0,
            0.083,
            z + height * j / rows - 0.018,
            width + 0.046,
            0.04,
            0.036,
            "stone",
        )
    for h in (z - 0.075, z + height):
        slat("Window trim", 0, 0.053, h, width + 0.27, 0.22, 0.075, "stone")


def curve_window(cx, cy):
    # A continuous corner light. Two levels of short straight panes turn through 90 degrees.
    for z in [1.66, 5.82]:
        for a, b in zip(range(-45, 45, 15), range(-30, 60, 15)):
            p, q = f.arc(cx, cy, 2.415, a, b, 1)
            x, y = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            panes(x, y, z, 0.62, 1.5, 2, 4, 90 + (a + b) / 2)


def arcade():
    # Arches at the upper landing, inferred in depth from the left elevation.
    for mid in (3.13, 5.47):
        ys = [
            (mid + 0.90 * cos(pi * i / 24), 6.82 + 0.90 * sin(pi * i / 24))
            for i in range(25)
        ]
        for (a, h), (b, k) in zip(ys, ys[1:]):
            xs = [
                (x, u, v)
                for x in (17.86, 18.19)
                for u, v in ((b, k), (a, h), (a, 8.72), (b, 8.72))
            ]
            f.emit(
                "Open gallery arches",
                xs,
                [
                    (0, 3, 2, 1),
                    (4, 5, 6, 7),
                    (0, 1, 5, 4),
                    (1, 2, 6, 5),
                    (2, 3, 7, 6),
                    (3, 0, 4, 7),
                ],
                "plaster",
            )
    for lo, hi in ((1.90, 2.23), (4.03, 4.57), (6.37, 6.72)):
        f.box(
            "Gallery piers", 18.025, (lo + hi) / 2, 5.49, 0.33, hi - lo, 3.23, "plaster"
        )
    f.box("Gallery slab", 20.20, 4.31, 8.72, 4.70, 4.96, 0.16, "trim")
    f.box("Gallery front", 20.395, 2.045, 5.49, 4.41, 0.29, 3.23, "plaster")
    f.port(19.83, 1.90, 7.17, 0.68)
    f.box("Gallery return", 20.395, 6.575, 5.49, 4.41, 0.29, 3.23, "plaster")
    f.cyl("Mast", 21.78, 1.97, 8.88, 0.044, 4.81, "metal")
    f.cyl("Finial", 21.78, 1.97, 13.69, 0.077, 0.12, "stone")


def block(label, outline, h):
    f.poly(label, outline, 0, h, "plaster")
    f.poly("Flat roof", outline, h, 0.056, "roof")
    closed = outline + [outline[0]]
    f.band("Plinth", closed, 0, 0.075, 0.82, "stone")
    f.band("Coping", closed, h - 0.045, 0.17, 0.13, "trim")


def school():
    # 0.40 + 7 + 0.40 + 7 + 0.40 + 7 + 0.40, followed by the entrance hall.
    low = [
        (0, 1.9),
        (22.6, 1.9),
        (22.6, 9.5),
        (8.9, 9.5),
        (8.9, 12.9),
        (5.81, 12.9),
        *f.arc(2.9, 12.7, 2.9, 0, 180, 48),
    ]
    block("Classrooms", low, 5.44)
    tower = [
        (22.6, 0),
        (28.5, 0),
        (28.5, 9.5),
        *f.arc(29.5, 11.9, 2.4, -90, 90, 48),
        (17.9, 14.3),
        (17.9, 9.5),
        (22.6, 9.5),
    ]
    block("Hall and refectory", tower, 8.73)
    for x in (5.26, 11.27, 17.28):
        panes(x, 1.9, 1.62, 4.10, cols=8)
    panes(0, 5.83, 1.62, 4.11, cols=8, a=-90)
    panes(22.6, 1.0, 0.82, 1.45, 2.67, 2, 3, -90, True)
    for i in range(5):
        f.box(
            "Entrance steps",
            20.25 + i * 0.31,
            0.94,
            0,
            0.31,
            1.86,
            0.164 * (i + 1),
            "stone",
        )
    f.box("Entrance landing", 21.8125, 0.94, 0, 1.575, 1.86, 0.82, "stone")
    f.band(
        "Low stair wall",
        [(22.6, 0.04), (20.34, 0.04), *f.arc(20.34, 0.29, 0.25, -90, -175, 12)[1:]],
        0,
        0.16,
        1.30,
        "plaster",
    )
    for z in (1.63, 5.81):
        panes(23.87, 0, z, 2.13, cols=4)
        panes(
            28.5,
            5.93 if z < 3 else 5.36,
            z,
            1.91 if z < 3 else 4.0,
            cols=4 if z < 3 else 8,
            a=90,
        )
        for x, w, n in [
            (20.43, 1.08, 2),
            (23.30, 0.70, 1),
            (25.95, 1.08, 2),
            (29.26, 1.13, 2),
        ]:
            panes(x, 14.3, z, w, cols=n, a=180)
    curve_window(29.5, 11.9)
    panes(27.62, 0, 1.63, 1.5, 5.94, 3, 14)
    panes(28.5, 0.85, 1.63, 1.42, 5.94, 3, 14, 90)
    panes(17.9, 11.25, 5.81, 2.62, a=-90)
    panes(17.9, 11.17, 0.82, 1.45, 2.38, 2, 3, -90, True)
    panes(16.29, 9.5, 1.65, 2.16, a=180)
    panes(10.7, 9.5, 1.65, 2.96, a=180)
    panes(13.71, 9.5, 0.82, 1.48, 2.38, 2, 4, 180, True)
    f.port(7.36, 12.9, 2.43, 0.38, 180)
    f.box("Terrace", 13.4, 11.2, 0, 9.0, 3.40, 0.82, "paving")
    for i in range(5):
        f.box(
            "Garden steps",
            13.71,
            14.295 - i * 0.31,
            0,
            2.52,
            0.31,
            0.164 * (i + 1),
            "stone",
        )
    for y in [9.64, 12.72]:
        for x in [11.83, 14.81]:
            f.box("Pergola posts", x, y, 0.82, 0.21, 0.21, 2.91, "plaster")
        f.box("Pergola lintels", 13.4, y, 3.73, 9.0, 0.23, 0.26, "trim")
    for j in range(19):
        f.box(
            "Pergola rafters", 9.02 + 0.486 * j, 11.27, 3.99, 0.115, 3.85, 0.15, "trim"
        )
    arcade()
    for vs, _ in f.parts.values():
        vs[:] = [(x - 15.95, y - 7.8, z) for x, y, z in vs]


def balcony():
    """One photographed frontage. Stop at the short returns where the view runs out."""
    f.box("Elevation cut", 0, 1.28, 0, 11.8, 0.42, 8.4, "plaster")
    for sign in (-1, 1):

        def cheek(name, x0, r, z, h, mat):
            curve = f.arc(1.85, 1.01, r, 180, 270, 28)
            edge = 5.94 if name == "Sill skirt" else 5.90
            outline = [(x0, 1.07), *curve, (edge, 1.01 - r), (edge, 1.07)]
            f.poly(name, [(x * sign, y) for x, y in outline], z, h, mat)

        cheek("Return", 0.92, 0.93, 0, 6.55, "plaster")
        cheek("Rolled parapet", 0.8, 1.05, 6.55, 2.18, "plaster")
        cheek("Sill skirt", 0.84, 1.01, 3.96, 0.91, "trim")
        x = sign * 3.64
        panes(x, 0.08, 4.91, 1.70, 1.58, 3, 2)
        for edge in (-1, 1):
            u = x + edge * 1.14
            f.box("Shutters", u, -0.008, 4.90, 0.52, 0.10, 1.62, "green")
            for k in range(17):
                f.box(
                    "Louvres", u, -0.077, 4.975 + 0.089 * k, 0.44, 0.06, 0.027, "metal"
                )
    for z in (0.42, 3.96):
        panes(0, 1.07, z, 1.18, 2.28, 2, 2, 0, True)
    for n in range(3):
        f.box("Steps", 0, 0.26 + 0.315 * n, 0, 1.91, 0.315, (n + 1) * 0.14, "stone")
    f.box("Balcony", 0, 0.26, 3.72, 4.09, 1.78, 0.24, "trim")
    rail = [
        *f.arc(-1.65, -0.235, 0.33, 180, 270, 18),
        *f.arc(1.65, -0.235, 0.33, 270, 360, 18),
    ]
    for z in [4.18, 4.47, 4.76]:
        f.band(
            "Curved rails",
            [(-1.98, 0.08), *rail, (1.98, 0.08)],
            z,
            0.043,
            0.046,
            "metal",
        )
    for x in [-1.53, -0.57, 0.57, 1.53]:
        f.cyl("Balusters", x, -0.565, 3.96, 0.022, 0.84, "metal")
