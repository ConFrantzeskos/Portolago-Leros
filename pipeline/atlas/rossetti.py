"""Palazzina Comando, G. Rossetti seaplane station, Lepida (1929–30).

The seaward elevation follows a modern, nearly axial photograph, with the
white render and ochre detailing described in AIAL, Alle origini del SAR,
p. 2. The oblique view in 80th of Leros Battle, p. 13, identifies the building
and shows the left return. This is the built headquarters, distinct from
the earlier proposal at Lepida. Grid units follow the photograph, with an
assumed 4.32 m storey. The depth, hidden stair runs, roof and mirrored
return are interpretative. No reconstruction of the rooms or rear elevation.
"""

from math import pi, sin, cos

import forms as f

S = 0.06


class Face:
    """Local horizontal, inward and vertical axes for a pierced wall."""

    def __init__(self, x, y, direction=0):
        self.x, self.y = x, y
        self.a, self.b = [(1, 0), (0, 1), (0, -1)][direction]

    def point(self, u, v):
        return self.x + self.a * u - self.b * v, self.y + self.b * u + self.a * v

    def box(self, label, u, v, z, w, d, h, mat):
        if self.b:
            w, d = d, w
        f.box(label, *self.point(u, v), z, w, d, h, mat)

    def relief(self, label, pts, v, d, mat):
        if sum(x * q - z * p for (x, z), (p, q) in zip(pts, pts[1:] + pts[:1])) < 0:
            pts = pts[::-1]
        vs = [(*self.point(x, y), z) for y in (v, v + d) for x, z in pts]
        n = len(pts)
        fs = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        for i in range(n):
            j = (i + 1) % n
            fs.append((i, i + n, j + n, j))
        f.emit(label, vs, fs, mat)

    def window(self, x, v, z, w, h, door=False):
        box = self.box
        box("Recessed lights", x, v, z, w, 1, h, "glass")
        for i in range(5):
            box(
                "Timber casements",
                x + w * (i / 4 - 0.5),
                v - 0.65,
                z,
                1 if i % 2 == 0 else 0.44,
                0.8,
                h,
                "wood",
            )
        for i in range(6):
            box(
                "Timber rails",
                x,
                v - 0.74,
                z + h * i / 5 - 0.37,
                w,
                0.8,
                1.15 if i == 4 else 0.62,
                "wood",
            )
        if door:
            for s in (-1, 1):
                box(
                    "Door panels",
                    x + s * w / 4,
                    v - 0.69,
                    z + 0.7,
                    w * 0.5 - 1.6,
                    0.54,
                    h / 5 - 1.5,
                    "wood",
                )
        for s in (-1, 1):
            box("Jambs", x + s * (w / 2 + 0.7), v - 1, z, 1.45, 2, h, "stone")
        box("Window heads", x, v - 1, z + h, w + 3.6, 2.2, 1.4, "stone")
        box("Window sills", x, v - 1.3, z - 1.35, w + 5, 3.7, 1.35, "stone")

    def rail(self, x, y, z, w, h):
        box = self.box
        for zz in (z, z + h - 1.7):
            box("Balustrade rails", x, y, zz, w, 3.2, 1.7, "stone")
        count = round(w / 4)
        for i in range(count):
            u = x + w * ((i + 0.5) / count - 0.5)
            cx, cy = self.point(u, y)
            profile = [
                (0.06, 1.18),
                (0.2, 1.18),
                (0.24, 0.75),
                (0.4, 1.04),
                (0.5, 1.05),
                (0.73, 0.54),
                (0.8, 0.65),
                (0.84, 1.14),
                (0.94, 1.14),
            ]
            n = 10
            pts = [
                (a, b, z + h * t)
                for t, r in profile
                for a, b in f.arc(cx, cy, r, 0, 360, n)[:-1]
            ]
            fs = [tuple(reversed(range(n))), tuple(range(len(pts) - n, len(pts)))]
            for level in range(len(profile) - 1):
                for k in range(n):
                    a, b = level * n + k, level * n + (k + 1) % n
                    fs.append((a, b, b + n, a + n))
            f.emit("Turned balusters", pts, fs, "stone")

    def panel(self, half, front, back, bottom, top, centres, r, spring, kind):
        """Cut each recess through to its own back wall, keeping the arch soffit."""
        box = self.box
        edge = -half
        for x in centres:
            left = x - r
            box(
                "Wall piers",
                (edge + left) / 2,
                (front + back) / 2,
                bottom,
                left - edge,
                back - front,
                top - bottom,
                "plaster",
            )
            edge = x + r
            curve = f.arc(x, spring, r, 180, 0, 36)
            self.relief(
                "Arch soffits",
                curve + [(x + r, top), (left, top)],
                front,
                back - front,
                "plaster",
            )
            self.relief(
                "Archivolts",
                curve + f.arc(x, spring, r + 1.2, 0, 180, 36),
                front - 0.74,
                1,
                "stone" if kind == "upper" else "trim",
            )
            if kind == "entry":
                box(
                    "Vestibule shadow",
                    x,
                    back - 0.34,
                    bottom,
                    2 * r,
                    0.6,
                    spring + r - bottom,
                    "shadow",
                )
                for sign in (-1, 1):
                    box(
                        "Entrance leaves",
                        x + sign * 7,
                        back - 1,
                        bottom,
                        13.6,
                        0.8,
                        36,
                        "metal",
                    )
                    for k in range(4):
                        box(
                            "Door boarding",
                            x + sign * (2 + 3.25 * k),
                            back - 1.5,
                            bottom,
                            0.32,
                            0.5,
                            36,
                            "glass",
                        )
                continue
            if kind == "upper":
                sill = bottom if x == 0 else bottom + 11
                if sill > bottom:
                    box(
                        "Window aprons",
                        x,
                        (front + back) / 2,
                        bottom,
                        2 * r,
                        back - front,
                        sill - bottom,
                        "plaster",
                    )
                for sign in (-1, 1):
                    box(
                        "Vertical mouldings",
                        x + sign * (r + 0.56),
                        front - 0.36,
                        sill,
                        1.15,
                        1,
                        spring - sill,
                        "stone",
                    )
                box(
                    "Recessed apron",
                    x,
                    front + 1,
                    sill - 1.8,
                    2 * r + 3,
                    back - front + 3,
                    1.8,
                    "stone",
                )
                self.relief(
                    "Blind lunettes", f.arc(x, spring, 9, 0, 180), back - 1, 1, "ochre"
                )
                self.window(x, back - 0.75, sill + 1, 17, spring - sill - 2, True)
            else:
                self.window(x, back - 0.75, bottom + 1, 17, 33, True)
                self.rail(x, front + 2, bottom, 2 * r, 12)
        box(
            "Wall piers",
            (half + edge) / 2,
            (front + back) / 2,
            bottom,
            half - edge,
            back - front,
            top - bottom,
            "plaster",
        )

    def wing(self, half, centres):
        self.panel(half, 0, 17, 68, 136, centres, 14, 103, "arcade")
        # A roundel above each pier, including the two ends.
        for a, b in zip(
            [-half, *[u + 14 for u in centres]], [*[u - 14 for u in centres], half]
        ):
            x = (a + b) / 2
            self.relief(
                "Roundels", f.arc(x, 125, 4.6, 0, 360, 28)[:-1], -1, 1.2, "ochre"
            )
            self.relief(
                "Bosses", f.arc(x, 125, 2.1, 0, 360, 28)[:-1], -1.45, 0.6, "ochre"
            )
            self.box("Pier panels", x, -0.35, 80, 8, 0.8, 23, "stone")
            self.box("Panel fields", x, -0.81, 81, 6.6, 0.3, 21, "roof")
        self.box("Arcade cornices", 0, -0.3, 134, half * 2 + 1, 4.1, 5, "ochre")
        self.box("Arcade caps", 0, -0.3, 139, half * 2 + 2, 5.2, 1.2, "trim")


def ball(x, y, z):
    f.box("Finial bases", x, y, z, 13, 13, 3, "plaster")
    f.cyl("Finial collars", x, y, z + 3, 4, 2, "stone")
    n = 24
    pts = [(x, y, z + 4)]
    fs = []
    for i in range(1, 12):
        angle = pi * i / 12
        pts.extend(
            (u, v, z + 9 - 5 * cos(angle))
            for u, v in f.arc(x, y, 5 * sin(angle), 0, 360, n)[:-1]
        )
    pts.append((x, y, z + 14))
    for i in range(n):
        j = (i + 1) % n
        fs += [(0, 1 + j, 1 + i), (1 + 10 * n + i, 1 + 10 * n + j, len(pts) - 1)]
        for k in range(10):
            a = 1 + k * n + i
            b = 1 + k * n + j
            fs.append((a, b, b + n, a + n))
    f.emit("Ball finials", pts, fs, "trim")


def roof(x, y, width, depth, z):
    for t, d, h, mat in [
        (-17, 1.7, 5, "ochre"),
        (-12, 4.6, 2, "trim"),
        (-10, 2.3, 2, "stone"),
        (-8, 0, 6, "plaster"),
        (-2, 1.7, 2, "trim"),
    ]:
        f.box("Stepped cornices", x, y, z + t, width + d * 2, depth + d * 2, h, mat)
    f.box("Roof closure", x, y, z, width - 6, depth - 6, 0.28, "roof")


def balcony():
    face = Face(0, 12)
    box = face.box
    box("Balcony bed", 0, -11, 124, 45, 22, 3, "stone")
    box("Balcony lip", 0, -11, 127, 48, 24, 1.4, "trim")
    for sign in (-1, 1):
        x = sign * 20
        side = Face(x - 2, 12, 1)
        side.relief(
            "Scroll brackets",
            [
                (0, 108),
                (-3, 108),
                (-5, 110),
                (-5, 113),
                (-8, 116),
                (-15, 119),
                (-19, 119),
                (-21, 121),
                (-21, 124),
                (0, 124),
            ],
            -4,
            4,
            "ochre",
        )
        for y, z, r in [(-3, 111, 2.4), (-17, 121.4, 2.5)]:
            side.relief(
                "Scroll eyes", f.arc(y, z, r, 0, 360, 18)[:-1], -4.55, 5.1, "stone"
            )
        box("Balcony piers", x, -20, 128, 5, 5, 10, "trim")
        Face(x, 2, 1).rail(0, 0, 128, 19, 10)
    face.rail(0, -20, 128, 36, 10)
    box("Balcony coping", 0, -20, 138, 46, 5.4, 1.5, "trim")


def stairs():
    # A straight upper flight and two opposed lower runs on the steep site.
    f.box("Terrace base", 0, 64, 0, 444, 192, 66, "plaster")
    for height, width, depth in [
        (0, 449, 197),
        (7, 447, 195),
        (49, 447, 195),
        (63, 449, 197),
    ]:
        f.box("Plinth bands", 0, 64, height, width, depth, 2.5, "stone")
    f.box("Terrace paving", 0, 64, 66, 448, 195, 2, "paving")
    f.box("Upper landing", 0, -44, 0, 66, 24, 68, "stone")
    f.box("Lower landing", 0, -115, 0, 69, 36, 36, "stone")
    for i in range(12):
        y = -97 + (i + 0.5) * 41 / 12
        z = 36 + (i + 1) * 32 / 12
        f.box("Upper flight", 0, y, 0, 58, 41 / 12, z, "stone")
        f.box("Nosing", 0, y - 1.7, z - 0.72, 58, 0.9, 0.72, "trim")
    face = Face(0, -32)
    for sign in (-1, 1):
        for i in range(14):
            x = sign * (34.5 + 3.5 * (i + 0.5))
            z = 36 * (14 - i) / 14
            f.box("Opposed stair runs", x, -115, 0, 3.5, 36, z, "stone")
            f.box("Lower cheeks", x, -130, z, 3.5, 6, 9, "plaster")
        cheek = Face(sign * 30, -97, 1)
        cheek.relief(
            "Sloping cheeks", [(0, 0), (41, 0), (41, 78), (0, 46)], -3, 6, "plaster"
        )
        cheek.relief(
            "Cheek coping", [(0, 46), (41, 78), (41, 80), (0, 48)], -3.6, 7.2, "stone"
        )
        f.box("Stair parapets", sign * 30, -44, 68, 6, 24, 10, "plaster")
        f.box("Stair coping", sign * 30, -44, 78, 7.2, 24, 2, "stone")
        for x in (33, 96, 159, 219):
            f.box("Terrace piers", sign * x, -30, 68, 6, 6, 14, "plaster")
            f.box("Pier caps", sign * x, -30, 82, 8, 8, 2, "stone")
        for x, w in ((64.5, 57), (127.5, 57), (189, 54)):
            face.rail(sign * x, 2, 68, w, 14)
        for x in (33, 96, 159, 219):
            f.box("Retaining pilasters", sign * x, -33, 0, 8, 5, 66, "plaster")
        for y in (32, 94, 156):
            f.box("Side piers", sign * 219, y, 68, 6, 6, 14, "plaster")
            f.box("Pier caps", sign * 219, y, 82, 8, 8, 2, "stone")
            Face(sign * 219, y - 31, 1).rail(0, 0, 68, 56, 14)
    f.box("Landing breast wall", 0, -130, 36, 69, 6, 9, "plaster")
    f.box("Landing coping", 0, -130, 45, 71, 7, 2, "stone")


def build():
    start = {key: len(v) for key, (v, _) in f.parts.items()}
    stairs()
    centre = Face(0, 12)
    f.box("Central block", 0, 90, 68, 158, 116, 135, "plaster")
    centre.panel(79, 0, 20, 68, 128, [0], 15.5, 97, "entry")
    centre.panel(79, 0, 10, 128, 203, [-46, 0, 46], 15.5, 170, "upper")
    f.box("Upper backing", 0, 27, 128, 158, 10, 75, "plaster")
    for s in (-1, 1):
        centre.window(s * 46, -0.7, 80, 17, 32)
        centre.box("Central pilasters", s * 27, -0.5, 68, 3, 1.35, 71, "trim")
    balcony()
    roof(0, 80, 158, 136, 220)
    for s in (-1, 1):
        # The lower wings stand proud of the central entrance.
        x = s * 140.5
        f.box("Lower wings", s * 132, 82.5, 68, 106, 131, 68, "plaster")
        f.box("Upper wings", x, 77, 136, 123, 142, 43, "plaster")
        wing = Face(x, 0)
        wing.wing(61.5, [-29, 23] if s == 1 else [-23, 29])
        for off in (111, 163):
            wing.window(s * (off - 140.5), 5.3, 140, 17, 28)
        side = Face(s * 202, 82.5, 1 if s == 1 else 2)
        side.wing(65.5, [-43, 0, 43])
        for off in (-43, 0, 43):
            side.window(off, -0.7, 140, 17, 28)
        roof(x, 77, 123, 142, 196)
        for y in (13, 141):
            ball(s * 194, y, 196)
        for y in (19, 141):
            ball(s * 70, y, 220)
    # Transform only the newly emitted drawing grid, leaving existing studies intact.
    for key, (points, _) in f.parts.items():
        for i in range(start.get(key, 0), len(points)):
            x, y, z = points[i]
            points[i] = (x * S, y * S, z * S)
