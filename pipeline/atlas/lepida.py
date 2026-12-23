"""Two unbuilt Lepida proposals, not the subsequent air base buildings.

Martinoli & Perotti (1999), pp. 228–229. Plate on p. 229, ALL, photo ASAIA,
captions [F. di Fausto 1923]. Coordinates follow the two printed elevations
at their reproduction size (1378 px page). The plans are about half that
scale. The conversion to metres, profiles, rear finishes and colours are
interpretative. A plain deck closes the buildings behind the cornice.
"""

from math import asin, sin, cos, hypot

import forms as f

S = 0.05


class Study:
    def __init__(self, width, depth, height, recess, upper):
        self.w, self.d, self.h = width, depth, height
        self.recess, self.upper = recess, upper

    def box(self, label, x, y, z, w, d, h, material):
        f.box(label, x * S, (y - self.d / 2) * S, z * S, w * S, d * S, h * S, material)

    def relief(self, label, outline, y, depth, material):
        """Solid extrusion from an XZ outline towards the back."""
        if (
            sum(
                x * v - u * z
                for (x, z), (u, v) in zip(outline, outline[1:] + outline[:1])
            )
            < 0
        ):
            outline = outline[::-1]
        n = len(outline)
        pts = [
            (S * x, S * (j - self.d / 2), S * z)
            for j in (y, y + depth)
            for x, z in outline
        ]
        faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        faces += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        f.emit(label, pts, faces, material)

    def bar(self, label, x, z, u, v, y, t, mat):
        r = t / (2 * hypot(u - x, v - z))
        a, b = (z - v) * r, (u - x) * r
        self.relief(
            label,
            [(x + a, z + b), (u + a, v + b), (u - a, v - b), (x - a, z - b)],
            y,
            t,
            mat,
        )

    def shell(self, hall=False):
        box = self.box
        w, d, h, R, U = self.w, self.d, self.h, self.recess, self.upper
        # Set back the structural core by the full loggia depth.
        if hall:
            # The stair starts in the recessed hall. Keep the front gallery clear.
            for sign in (-1, 1):
                box(
                    "Lower rooms",
                    sign * (w + 40) / 4,
                    (R + d) / 2,
                    0,
                    (w - 40) / 2,
                    d - R,
                    U,
                    "plaster",
                )
            box("Back of hall", 0, (R + d + 74) / 2, 0, 40, d - R - 74, U, "plaster")
            box("Hall soffit", 0, R + 37, 68, 40, 74, U - 68, "plaster")
            box("Hall paving", 0, R + 37, 0, 40, 74, 0.48, "paving")
        else:
            box("Lower rooms", 0, (R + d) / 2, 0, w, d - R, U, "plaster")
        box("Loggia paving", 0, R / 2, 0, w, R, 0.48, "paving")
        box("Upper rooms", 0, (d + 5) / 2, U, w, d - 5, h - U - 7, "plaster")
        for s in (-1, 1):
            box(
                "Loggia side lintels",
                s * (w / 2 - 4),
                (R + 7) / 2,
                U - 15,
                8,
                R - 17,
                15,
                "plaster",
            )
        # Flaring cornice profiles taken from the horizontal silhouette.
        for z, over, t, m in [
            (7, 1, 2, "stone"),
            (5, 2.4, 2, "trim"),
            (3, 3, 1, "wood"),
            (2, 4, 2, "trim"),
        ]:
            box("Eaves", 0, d / 2, h - z, w + 2 * over, d + 2 * over, t, m)
        box("Roof surface", 0, d / 2, h, w - 3, d - 3, 0.28, "roof")
        for s in (-1, 1):
            for i in range(int(w / 22)):
                box(
                    "Cornice blocks",
                    w / 2 - 9 - i * 22,
                    d / 2 + s * (d / 2 + 1.05),
                    h - 8.3,
                    2.7,
                    2.2,
                    1.5,
                    "stone",
                )
            for i in range(int(d / 22)):
                box(
                    "Cornice blocks",
                    s * (w / 2 + 1.05),
                    9 + i * 22,
                    h - 8.3,
                    2.2,
                    2.7,
                    1.5,
                    "stone",
                )
        # Irregular corner bonding is a drawn motif, not full string courses.
        for s in (-1, 1):
            for k in range(8, int(h - U - 10), 6):
                i = k // 6
                if (i + s) % 6 in (0, 2):
                    continue
                L = (8, 14, 10, 22, 11, 7, 17)[(i + 2 * s) % 7]
                box(
                    "Corner stones",
                    s * (w - L) / 2,
                    -0.52,
                    U + k,
                    L,
                    1.25,
                    5.65,
                    "stone",
                )
                box(
                    "Corner returns",
                    s * (w / 2 + 0.46),
                    L / 2,
                    U + k,
                    1,
                    L,
                    5.65,
                    "stone",
                )

    def arch(self, x, r, z, rise, y, depth, top, rim, ground=False):
        """Extrude the circular segment up to the lintel line and add a roll."""
        rho = (r * r + rise * rise) / (2 * rise)
        half = asin(min(1, r / rho))
        count = 48 if ground else 28

        def contour(offset):
            return [
                (x + (rho + offset) * sin(a), z + rise - rho + (rho + offset) * cos(a))
                for a in (half * (2 * i / count - 1) for i in range(count + 1))
            ]

        inner = contour(0)
        self.relief(
            "Arcade soffits" if ground else "Round heads",
            inner + [(x + r, top), (x - r, top)],
            y,
            depth,
            "plaster",
        )
        self.relief(
            "Stone archivolts", contour(rim) + inner[::-1], y - 1.6, 1.8, "stone"
        )
        self.relief(
            "Outer moulding",
            contour(rim) + contour(0.77 * rim)[::-1],
            y - 2.1,
            1,
            "trim",
        )
        if ground:
            # Short radial joints in the projecting fascia.
            a, b = contour(0.05), contour(0.75 * rim)
            for i in range(4, count, 4):
                self.bar("Arch joints", *a[i], *b[i], y - 1.76, 0.23, "roof")
        return inner

    def arcade(self, bays, spring, rise, round_columns):
        box = self.box
        edge = -self.w / 2
        for index, (x, r) in enumerate([*bays, (self.w / 2, 0)]):
            right = x - r
            mid, w = (edge + right) / 2, right - edge
            terminal = index in (0, len(bays))
            D = 12 if round_columns else 11
            if round_columns and not terminal:
                for z, rad, t, m in [
                    (0, 4.1, 3, "stone"),
                    (3, 3.65, 2, "trim"),
                    (5, 3.35, spring - 11, "stone"),
                    (spring - 6, 3.85, 2, "trim"),
                ]:
                    f.cyl(
                        "Loggia shafts",
                        S * mid,
                        S * (D - self.d) / 2,
                        S * z,
                        S * rad,
                        S * t,
                        m,
                    )
            else:
                box(
                    "Pier joints",
                    mid,
                    D / 2,
                    0.5,
                    w - 0.3,
                    D - 0.4,
                    spring - 4.5,
                    "roof",
                )
                for j in range(4 if round_columns else 3):
                    t = (spring - 4) / (4 if round_columns else 3)
                    for k in range(1 if round_columns or not j % 2 else 2):
                        n = 1 if round_columns or not j % 2 else 2
                        box(
                            "Block piers",
                            mid + (k - 0.5 * (n - 1)) * w / n,
                            D / 2,
                            j * t,
                            w / n - 0.18,
                            D,
                            t - 0.23,
                            "stone",
                        )
            box("Imposts", mid, D / 2, spring - 4, w + 2, D + 2, 2, "stone")
            box("Impost caps", mid, D / 2, spring - 2, w + 4, D + 4, 2, "trim")
            box(
                "Arcade spandrels",
                mid,
                D / 2,
                spring,
                w,
                D,
                self.upper - spring,
                "plaster",
            )
            if r:
                self.arch(x, r, spring, rise, 0, D, self.upper, 3, True)
            edge = x + r

    def front(self, lights, lower=False):
        """Continuous pierced wall. Each light has centre, width, sill and crown."""
        box = self.box
        y, base, cap = (
            (self.recess - 5, 0.48, self.upper)
            if lower
            else (0, self.upper, self.h - 7)
        )
        edge = -self.w / 2
        for x, w, z, head, shape in sorted(lights):
            left, right = x - w / 2, x + w / 2
            assert left >= edge and head < cap
            if left > edge:
                box(
                    "Front masonry",
                    (left + edge) / 2,
                    y + 2.5,
                    base,
                    left - edge,
                    5,
                    cap - base,
                    "plaster",
                )
            edge = right
            if z > base:
                box("Aprons", x, y + 2.5, base, w, 5, z - base, "plaster")
            if shape == "entry":
                box("Entrance shadow", x, y + 78.9, z, w, 0.5, head - z, "shadow")
                box("Hall doors", x, y + 78.1, 23.1, 30, 1.25, 44, "wood")
                for xx in (-15, 0, 15):
                    box("Door stiles", xx, y + 77.3, 23.1, 1.45, 1.1, 44, "stone")
                for zz in (24, 55, 66):
                    box("Door rails", 0, y + 77.2, zz, 30, 1.1, 1.5, "stone")
                box("Entrance lintel", x, y + 2.5, head, w, 5, cap - head, "plaster")
                continue
            curved = shape in ("round", "blind", "shutters", "segment")
            rise = 8 if shape == "segment" else w / 2
            spring = head - rise if curved else head
            if curved:
                arc = self.arch(
                    x, w / 2, spring, rise, y, 5, cap, 1.36 if shape == "blind" else 2
                )
                self.relief(
                    "Lunettes", arc, y + 3.1, 1, "roof" if shape == "blind" else "glass"
                )
                if shape == "blind":
                    box("Fanlight sill", x, y - 0.4, spring - 1, w + 4, 3, 1.5, "trim")
                elif shape == "segment":
                    for i in (3, 7, 10, 14, 18, 21, 25):
                        self.bar(
                            "Fanlight bars",
                            arc[i][0],
                            spring,
                            *arc[i],
                            y + 2.25,
                            0.88,
                            "wood",
                        )
                else:
                    for i in (4, 9, 14, 19, 24):
                        self.bar(
                            "Fanlight spokes",
                            x,
                            spring,
                            *arc[i],
                            y + 2.25,
                            0.62,
                            "wood",
                        )
            else:
                box("Window heads", x, y + 2.5, head, w, 5, cap - head, "plaster")
                box("Lintel moulding", x, y, head, w + 4, 3, 1.8, "trim")
            if not lower and shape != "round":
                box("Window key", x, y - 0.9, head - 0.8, 3.6, 2.5, 3.3, "stone")
                self.relief(
                    "Key finials",
                    [(x - 2, head + 2), (x, head + 4.6), (x + 2, head + 2)],
                    y - 2,
                    2.2,
                    "stone",
                )
            box("Recessed glass", x, y + 3.5, z, w, 1, spring - z, "glass")
            box("Window stools", x, y, z - 1.25, w + 4, 3.3, 1.25, "stone")
            for s in (-1, 1):
                box(
                    "Window surrounds",
                    x + s * (w / 2 + 0.72),
                    y,
                    z,
                    1.46,
                    3,
                    spring - z,
                    "stone",
                )
                if shape == "shutters":
                    X = x + s * (w / 2 + 4.4)
                    box("Open shutters", X, y - 2, z, 7.7, 1.1, spring - z + 4, "green")
                    for i in range(8):
                        box(
                            "Shutter blades",
                            X,
                            y - 2.6,
                            z + 1 + i * 2.35,
                            6.9,
                            0.5,
                            1.1,
                            "metal",
                        )
            n = max(2, round(w / 5.6)) if lower else (2 if shape != "round" else 3)
            rows = max(2, round((spring - z) / 8))
            for i in range(n + 1):
                box(
                    "Timber casements",
                    left + i * w / n,
                    y + 2.7,
                    z,
                    0.92,
                    1,
                    spring - z,
                    "wood",
                )
            for i in range(rows + 1):
                box(
                    "Glazing bars",
                    x,
                    y + 2.64,
                    z + i * (spring - z) / rows - 0.39,
                    w,
                    1,
                    0.78,
                    "wood",
                )
            if shape == "round":
                for i in range(rows):
                    for j in range(n):
                        xx = left + (j + 0.5) * w / n
                        zz = z + (i + 0.5) * (spring - z) / rows
                        self.relief(
                            "Glazing lozenges",
                            [
                                (xx - 1.05, zz),
                                (xx, zz + 1.5),
                                (xx + 1.05, zz),
                                (xx, zz - 1.5),
                            ],
                            y + 2.05,
                            0.4,
                            "roof",
                        )
        box(
            "Front masonry",
            (edge + self.w / 2) / 2,
            y + 2.5,
            base,
            self.w / 2 - edge,
            5,
            cap - base,
            "plaster",
        )

    def balcony(self, x, w, d, iron):
        box = self.box
        z = self.upper
        box("Balcony slabs", x, -d / 2, z - 3.2, w, d, 3.2, "stone")
        box("Slab lip", x, -d / 2, z - 1, w + 1, d + 1, 1, "trim")
        N = round((w - 6) / 21)
        for i in range(N + 1):
            X = x + (w - 6) * (i / N - 0.5)
            for j in range(3):
                reach = (0.41 + 0.22 * j) * d
                box(
                    "Stepped corbels",
                    X,
                    -reach / 2,
                    z - 9.2 + 2 * j,
                    3.4 + j * 0.6,
                    reach,
                    2,
                    "stone",
                )
        h = 16 if iron else 20
        Y = -d + 1
        for k in (1, h):
            box("Handrails", x, Y, z + k, w, 1.35, 1.2, "metal" if iron else "trim")
            for s in (-1, 1):
                box(
                    "Handrails",
                    x + s * (w / 2 - 1),
                    Y / 2,
                    z + k,
                    1.35,
                    -Y,
                    1.2,
                    "metal" if iron else "trim",
                )
        N = round((w - 2) / (3.35 if iron else 7.5))
        for i in range(N + 1):
            X = x + (w - 2) * (i / N - 0.5)
            t = 0.72 if iron else (2 if i % 3 == 0 else 0.8)
            box("Balustrade posts", X, Y, z, t, t, h, "trim" if t > 1 else "metal")
            if not iron and i < N:
                X2 = X + (w - 2) / N
                for j in (1, h):
                    self.bar(
                        "Crossed balusters",
                        X,
                        z + j,
                        X2,
                        z + h + 1 - j,
                        Y - 0.3,
                        0.65,
                        "metal",
                    )
        for s in (-1, 1):
            for i in range(1, round(d / 3.2)):
                box(
                    "Balcony returns",
                    x + s * (w / 2 - 1),
                    Y + i * 3.2,
                    z,
                    0.8,
                    0.8,
                    h,
                    "metal",
                )

    def returns(self, back, side):
        for x, z, w, t in back:
            f.light(x * S, self.d * S / 2, z * S, w * S, t * S, 3, 180)
        for s, y, z, w, t in side:
            f.light(
                s * self.w * S / 2,
                (y - self.d / 2) * S,
                z * S,
                w * S,
                t * S,
                2,
                s * 90,
                z < 3,
            )


def officers():
    """Casa per ufficiali. Unequal frontage with the stair/service end at right."""
    a = Study(376, 250, 158, 42, 72)
    a.shell()
    a.arcade([(-115, 46), (0, 46), (115, 46)], 31, 31, False)
    a.front(
        [
            (-116, 48, 24, 50, "segment"),
            (-2, 20, 24, 54, "square"),
            (84, 18, 24, 54, "square"),
            (147, 19, 24, 54, "square"),
        ],
        True,
    )
    lights = [(x, 19, 72, 124, "round") for x in (-86, -62, -24, 0, 24, 62, 86)]
    a.front(
        [
            *lights,
            (-139, 18, 95, 121, "shutters"),
            (111, 14, 104, 115, "square"),
            (146, 17, 105, 124, "square"),
        ]
    )
    # Second, smaller service light below the register of the first.
    for r, y, mat in ((8, -1.9, "stone"), (6, -2.2, "glass")):
        a.relief(
            "Service window",
            [(146 - r, 69), (146 + r, 69), *f.arc(146, 82, r, 0, 180)],
            y,
            2.3,
            mat,
        )
    a.box("Service sill", 146, -1.4, 68, 18, 3.4, 1.8, "trim")
    a.box("Service mullion", 146, -2.45, 69, 1, 0.7, 19, "wood")
    a.box("Service transom", 146, -2.45, 81, 12, 0.8, 1.2, "wood")
    a.box("Service key", 146, -1.4, 89, 3.8, 2.9, 2.6, "stone")
    a.balcony(0, 202, 20, True)
    a.returns(
        [(x, z, 16, 27) for z in (23, 94) for x in (-135, -92, -45, 17, 78, 135)],
        [
            (-1, 190, 24, 16, 28),
            (-1, 142, 2, 22, 46),
            (1, 142, 2, 22, 46),
            (1, 61, 26, 10, 18),
            (1, 69, 89, 15, 27),
            (1, 141, 95, 13, 19),
            (-1, 141, 95, 13, 19),
        ],
    )
    a.box("Attic tablet", 0, -0.9, 132, 29, 2, 15, "stone")
    a.box("Tablet field", 0, -2.05, 133.5, 26, 0.5, 12, "wood")


def command():
    """Palazzina del comando. Five bays with a stair behind the central arch."""
    a = Study(372, 324, 218, 47, 116)
    a.shell(hall=True)
    a.arcade([(x, 31) for x in (-140, -70, 0, 70, 140)], 42, 31, True)
    # Draw the stair into the entrance hall, behind the gallery.
    a.front(
        [
            (-140, 20, 41, 74, "square"),
            (-70, 20, 41, 74, "square"),
            (0, 40, 0.48, 68, "entry"),
            (70, 20, 41, 74, "square"),
            (140, 20, 41, 74, "square"),
        ],
        True,
    )
    for i in range(7):
        top = 3.3 * (i + 1)
        a.box("Entry stair", 0, 68 + i * 5, 0, 37 - i, 5, top, "stone")
        a.box("Tread noses", 0, 65.5 + i * 5, top - 0.65, 37.5 - i, 0.8, 0.65, "trim")
    a.box("Landing", 0, 110.7, 0, 40, 20.4, 23.1, "stone")
    a.front(
        [(x, 19, 116, 178, "blind") for x in (-140, -22, 0, 22, 140)]
        + [(x, 21, 146, 167, "square") for x in (-83, 81)]
    )
    for x, w, d in [(-140, 26, 16), (0, 70, 27), (140, 26, 16)]:
        a.balcony(x, w, d, False)
    for x, z, w, t in [(-70, 93, 25, 14), (0, 80, 24, 19), (104, 87, 12, 17)]:
        a.box("Wall tablets", x, -1, z, w, 2.1, t, "stone")
        a.box("Tablet fields", x, -2.2, z + 1.7, w - 3.4, 0.55, t - 3.4, "wood")
    a.returns(
        [(x, z, 19, 31) for z in (42, 136) for x in (-140, -70, 0, 70, 140)],
        [
            (-1, 101, 42, 18, 31),
            (-1, 185, 51, 11, 18),
            (-1, 204, 51, 11, 18),
            (1, 192, 2, 24, 58),
            (1, 192, 134, 21, 32),
            (-1, 192, 140, 15, 24),
        ],
    )
