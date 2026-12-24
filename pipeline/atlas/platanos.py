"""Platanos, town hall and municipal library, views 15 and 18.

The square faces the short NE edge of Microsoft detection 44918. The
fronts follow its full 17.08 m length. The party line, heights, depths,
ironwork, colours and sections are estimates. Leave unseen returns plain.
The pavement is z=0. Both entry points emit in the atlas grid in metres.
"""

from math import cos, sin, radians, hypot

import forms as f
from door import relief, rim

SOURCE_LINE = 44918
FRONT = (3022.829, -1501.840)
ANGLE = 148.7474
WIDTH = 17.08
DEPTH = 13.50
HALL = 3.50
LIBRARY = -5.04


def _place(draw):
    # The local drawing faces -Y. Preserve anything already in forms.parts.
    offsets = {key: len(vs) for key, (vs, _) in f.parts.items()}
    draw()
    c, s = cos(radians(ANGLE)), sin(radians(ANGLE))
    for key, (vs, _) in f.parts.items():
        start = offsets.get(key, 0)
        vs[start:] = [
            (FRONT[0] + x * c - y * s, FRONT[1] + x * s + y * c, z)
            for x, y, z in vs[start:]
        ]


def _stroke(label, a, b, y, w, d, mat):
    x, z = a
    u, v = b
    scale = w / (2 * hypot(u - x, v - z))
    dx, dz = (v - z) * scale, (x - u) * scale
    relief(
        label,
        [(x + dx, z + dz), (u + dx, v + dz), (u - dx, v - dz), (x - dx, z - dz)],
        y,
        d,
        mat,
    )


def _pediment(x, z, half, rise, colour):
    points = [(x - half, z), (x, z + rise), (x + half, z)]
    relief("Pediments", points, -0.125, 0.20, "plaster")
    for a, b in zip(points, points[1:]):
        _stroke("Raking cornices", a, b, -0.20, 0.115, 0.21, colour)
    f.box("Pediment bases", x, -0.097, z - 0.10, 2 * half + 0.05, 0.28, 0.13, colour)


def _lettering():
    # Raised capitals on the shallow entrance pediment.
    # Endpoints use the positions of keys 1–9 on a numeric keypad.
    glyphs = {
        "Δ": ["1831"],
        "Η": ["17", "39", "46"],
        "Μ": ["17593"],
        "Α": ["183", "46"],
        "Ρ": ["17964"],
        "Χ": ["19", "37"],
        "Ε": ["9713", "46"],
        "Ι": ["28"],
        "Ο": ["17931"],
    }
    glyphs.update(
        {"Β": ["179631", "46"], "Λ": ["183"], "Θ": ["17931", "46"], "Κ": ["17", "943"]}
    )

    def letter(ch, label, x, z, y, size, mat):
        for line in glyphs[ch]:
            vertices = []
            for digit in line:
                row, col = divmod(int(digit) - 1, 3)
                vertices.append((x + (col - 1) * 0.071 * size, z + row * 0.108 * size))
            for a, b in zip(vertices, vertices[1:]):
                _stroke(label, a, b, y, 0.027 * size, 0.03 * size, mat)

    for i, ch in enumerate("ΔΗΜΑΡΧΕΙΟ"):
        x = HALL + (i - 4) * 0.201
        z = 4.57 - 0.013 * (i - 4) ** 2
        letter(ch, "ΔΗΜΑΡΧΕΙΟ", x, z, -0.15, 1.0, "stone")
    # A shortened inscription stands in for the small bilingual sign.
    for i, ch in enumerate("ΒΙΒΛΙΟΘΗΚΗ"):
        x = LIBRARY + (i - 4.5) * 0.184
        letter(ch, "ΒΙΒΛΙΟΘΗΚΗ", x, 3.972, -0.106, 0.82, "stone")


def _joinery(x, z, w, h, door=False):
    f.box("Recessed joinery", x, 0.235, z, w, 0.10, h, "shadow")
    rim("Painted frames", x, 0.165, z, w, h, 0.08, 0.11, "metal")
    f.box("Centre stiles", x, 0.133, z, 0.067, 0.11, h, "metal")
    for q in (0.32, 0.68):
        f.box("Rails", x, 0.133, z + h * q, w - 0.14, 0.09, 0.044, "metal")
    if door:
        for side in (-1, 1):
            f.box(
                "Door panels",
                x + side * w / 4,
                0.145,
                z + 0.08,
                w * 0.5 - 0.14,
                0.08,
                h * 0.32 - 0.08,
                "metal",
            )


def _front_wall(x, width, base, top, openings, mat):
    # Leave real reveals around each light. Openings sorted from left to right.
    start = x - width / 2
    for u, w, sill, head in openings:
        edge = u - w / 2
        f.box(
            "Piers", (start + edge) / 2, 0.15, base, edge - start, 0.30, top - base, mat
        )
        if sill > base:
            f.box("Aprons", u, 0.15, base, w, 0.30, sill - base, mat)
        f.box("Spandrels", u, 0.15, head, w, 0.30, top - head, mat)
        start = u + w / 2
    end = x + width / 2
    f.box("Piers", (start + end) / 2, 0.15, base, end - start, 0.30, top - base, mat)


def _hall_ground():
    spring = 3.04
    bays = []
    for offset in (-3.0, 0, 3.0):
        x = HALL + offset
        door = offset == 0
        r, sill = (0.73, 0.45) if door else (0.58, 1.57)
        bays.append((x, 2 * r, sill, spring + r + 0.02))
        arc = f.arc(x, spring, r, 0, 180, 32)
        relief(
            "Arch soffits",
            arc + [(x - r, spring + r + 0.02), (x + r, spring + r + 0.02)],
            0,
            0.30,
            "plaster",
        )
        relief("Fanlights", arc, 0.184, 0.10, "shadow")
        relief(
            "Archivolts",
            arc + f.arc(x, spring, r + 0.13, 180, 0, 32),
            -0.095,
            0.10,
            "trim",
        )
        _joinery(x, sill, 2 * r, spring - sill, door)
        for side in (-1, 1):
            u = x + side * (r + 0.065)
            f.box("Arch reveals", u, -0.047, sill, 0.13, 0.10, spring - sill, "trim")
            f.box("Imposts", u, -0.064, spring - 0.12, 0.26, 0.17, 0.12, "trim")
        if door:
            for i in range(3):
                f.box(
                    "Entry steps",
                    x,
                    -0.155 - i * 0.31,
                    0,
                    2.47,
                    0.31,
                    (3 - i) * 0.15,
                    "paving",
                )
            for u, v in f.arc(x, spring, r - 0.03, 27, 153, 4):
                _stroke(
                    "Fanlight bars", (x, spring), (u, v), 0.126, 0.027, 0.062, "metal"
                )
        else:
            f.box(
                "Ground sills", x, -0.02, sill - 0.09, 2 * r + 0.38, 0.37, 0.09, "trim"
            )
            for i in range(-3, 4):
                h = spring - sill + (r**2 - (i * 0.148) ** 2) ** 0.5
                f.box(
                    "Window grilles",
                    x + i * 0.148,
                    0.042,
                    sill,
                    0.025,
                    0.03,
                    h,
                    "shadow",
                )
    _front_wall(HALL, 10.08, 0, 4.04, bays, "plaster")
    # Narrow joints on the plaster base stop at the arched surrounds.
    for row in range(1, 8):
        z = row * 0.49
        left = HALL - 5.04
        for u, w, sill, _ in bays:
            radius = w / 2 + 0.13
            if z < sill - 0.1:
                continue
            dx = (radius**2 - max(0, z - spring) ** 2) ** 0.5
            right = u - dx
            f.box(
                "Rustication joints",
                (left + right) / 2,
                -0.004,
                z,
                right - left,
                0.013,
                0.021,
                "paving",
            )
            left = u + dx
        right = HALL + 5.04
        f.box(
            "Rustication joints",
            (left + right) / 2,
            -0.004,
            z,
            right - left,
            0.013,
            0.021,
            "paving",
        )
    f.box("Hall string course", HALL, -0.056, 3.97, 10.20, 0.23, 0.13, "trim")
    _pediment(HALL, 4.12, 2.06, 1.03, "trim")
    _lettering()


def _upper(storey):
    base, top, head = (4.04, 8.41, 7.38) if storey == 1 else (8.41, 13.03, 11.35)
    bays = []
    for offset in (-3, 0, 3):
        x = HALL + offset
        door = storey == 2 and not offset
        z = base if door else base + (1.21 if storey == 1 else 0.90)
        w = 1.36 if door else 1.26
        h = head - z
        bays.append((x, w, z, head))
        _joinery(x, z, w, h, door)
        rim(
            "White surrounds",
            x,
            -0.045,
            z - 0.09,
            w + 0.32,
            h + 0.24,
            0.10,
            0.102,
            "trim",
        )
        f.box("Upper lintels", x, -0.069, head + 0.11, w + 0.46, 0.17, 0.105, "trim")
        if not door:
            f.box("Upper sills", x, -0.102, z - 0.081, w + 0.41, 0.29, 0.096, "trim")
        for side in (-1, 1):
            u = x + side * (w * 0.75 + 0.046)
            f.box("Folded shutters", u, -0.133, z, w / 2, 0.075, h, "green")
            for q in (0.065, h * 0.56, h - 0.065):
                f.box(
                    "Shutter battens",
                    u,
                    -0.186,
                    z + q - 0.046,
                    w / 2,
                    0.052,
                    0.092,
                    "metal",
                )
            for i in range(1, 21):
                f.box(
                    "Louvres",
                    u,
                    -0.173,
                    z + i * h / 21,
                    w / 2 - 0.11,
                    0.032,
                    0.022,
                    "metal",
                )
    _front_wall(HALL, 10.08, base, top, bays, "ochre")


def _balcony():
    for side in (-1, 1):
        x = HALL + side * 1.14
        f.box("Corbels", x, -0.22, 7.78, 0.27, 0.47, 0.34, "trim")
        f.box("Corbel caps", x, -0.39, 8.01, 0.32, 0.82, 0.17, "trim")
    f.box("Balcony", HALL, -0.54, 8.18, 3.34, 1.15, 0.23, "trim")
    path = [
        (HALL - 1.56, 0),
        (HALL - 1.56, -1.02),
        (HALL + 1.56, -1.02),
        (HALL + 1.56, 0),
    ]
    for z in (8.49, 9.24, 9.36):
        f.band("Iron balcony", path, z, 0.055, 0.041, "shadow")
    for i in range(-6, 7):
        x = HALL + i * 0.26
        f.box("Balusters", x, -1.02, 8.41, 0.035, 0.04, 0.95, "shadow")
        if i < 6:
            for z in (8.72, 9.03):
                # An open seam in the section avoids a polygon with a hole.
                loop = f.arc(x + 0.13, z, 0.105, 2, 358, 20)
                relief(
                    "Iron scrolls",
                    loop + f.arc(x + 0.13, z, 0.085, 358, 2, 20),
                    -1.037,
                    0.036,
                    "shadow",
                )
    for side in (-1, 1):
        for i in range(4):
            f.box(
                "Balusters",
                HALL + side * 1.56,
                -0.255 * i,
                8.41,
                0.035,
                0.04,
                0.95,
                "shadow",
            )


def _library():
    x = LIBRARY
    f.box("Library mass", x, (DEPTH + 0.30) / 2, 0, 7.0, DEPTH - 0.30, 5.29, "trim")
    f.box("Library roof", x, DEPTH / 2, 5.29, 7.0, DEPTH, 0.09, "roof")
    openings = []
    for offset in (-2.15, 0, 2.15):
        u = x + offset
        door = offset == 0
        w, z, top = (1.65, 0.13, 2.96) if door else (1.20, 0.78, 2.70)
        openings.append((u, w, z, top))
        _joinery(u, z, w, top - z, door)
        rim(
            "Library stone surrounds",
            u,
            -0.05,
            z - 0.12,
            w + 0.38,
            top - z + 0.29,
            0.16,
            0.135,
            "stone",
        )
    _front_wall(x, 7, 0, 5.29, openings, "trim")
    f.box("Library threshold", x, -0.208, 0, 2.23, 0.49, 0.13, "paving")
    for z, width, h, d in ((3.1, 2.34, 0.33, 0.19), (3.43, 2.64, 0.105, 0.30)):
        f.box("Carved lintel", x, -d / 2, z, width, d, h, "stone")
    relief(
        "Library plaque",
        [
            (x - 1.25, 3.84),
            (x + 1.25, 3.84),
            (x + 1.25, 4.20),
            (x, 4.44),
            (x - 1.25, 4.20),
        ],
        -0.09,
        0.10,
        "wood",
    )
    f.box("Library cornice", x, -0.084, 5.26, 7.04, 0.23, 0.17, "plaster")
    _pediment(x, 5.49, 3.43, 0.80, "ochre")


def _street():
    # The positions of the two lanterns and the empty staffs are approximate.
    def post(label, x, y, profile, mat):
        for z, r, h in profile:
            f.poly(label, f.arc(x, y, r, 0, 360, 12)[:-1], z, h, mat)

    for x in (1.28, 7.30):
        y = -1.17
        post(
            "Lamp standards",
            x,
            y,
            [
                (0, 0.17, 0.24),
                (0.24, 0.115, 0.73),
                (0.97, 0.075, 3.75),
                (4.72, 0.15, 0.12),
                (4.84, 0.20, 0.085),
            ],
            "shadow",
        )
        post("Lanterns", x, y, [(4.925, 0.181, 0.41)], "paving")
        for u, v in f.arc(x, y, 0.18, 0, 360, 6)[:-1]:
            f.box("Lantern bars", u, v, 4.925, 0.024, 0.024, 0.41, "shadow")
        post(
            "Lantern caps",
            x,
            y,
            [
                (5.335, 0.23, 0.07),
                (5.405, 0.175, 0.06),
                (5.465, 0.10, 0.07),
                (5.535, 0.04, 0.11),
            ],
            "shadow",
        )
    for x, h in ((-1.34, 7.52), (-0.48, 8.02), (0.38, 7.52)):
        post("Flagstaff feet", x, -0.94, [(0, 0.098, 0.24)], "stone")
        post(
            "Flagstaffs", x, -0.94, [(0.24, 0.031, h - 0.24), (h, 0.051, 0.072)], "trim"
        )


def _pair():
    _library()
    f.box(
        "Town hall mass",
        HALL,
        (DEPTH + 0.30) / 2,
        0,
        10.08,
        DEPTH - 0.30,
        13.03,
        "ochre",
    )
    _hall_ground()
    _upper(1)
    _upper(2)
    _balcony()
    _street()
    for side in (-1, 1):
        x = HALL + 4.79 * side
        f.box("Corner pilasters", x, -0.049, 4.10, 0.49, 0.112, 8.93, "trim")
        f.box("Capitals", x, -0.069, 12.06, 0.58, 0.19, 0.14, "trim")
    for z, h, extra in (
        (5.16, 0.11, 0.08),
        (12.02, 0.11, 0.12),
        (12.92, 0.14, 0.21),
        (13.06, 0.20, 0.36),
    ):
        f.box("Cornices", HALL, -extra / 3, z, 10.08 + extra, extra, h, "trim")
    f.box("Hall roof", HALL, DEPTH / 2, 13.03, 10.08, DEPTH, 0.07, "roof")
    rim_path = [
        (-1.45, 0),
        (-1.45, DEPTH - 0.1),
        (8.45, DEPTH - 0.1),
        (8.45, 0),
        (-1.45, 0),
    ]
    f.band("Coping", rim_path, 13.26, 0.36, 0.09, "trim")
    for x in (-1.42, 8.42):
        f.box("Parapet", x, DEPTH / 2, 13.10, 0.24, DEPTH, 0.16, "plaster")
    f.box("Parapet", HALL, DEPTH - 0.12, 13.10, 9.60, 0.24, 0.16, "plaster")


def build():
    """Paired frontages with simplified return volumes."""
    _place(_pair)


def remainder(height=6.0):
    """Plain context behind the pair. The split at 13.5 m is conjectural."""
    rear = [
        (-8.49, DEPTH),
        (8.596, DEPTH),
        (8.596, 15.017),
        (5.749, 15.017),
        (5.819, 33.281),
        (-10.449, 33.280),
        (-10.522, 13.597),
        (-8.489, 13.596),
    ]
    _place(lambda: f.poly("Rear block", rear, 0, height, "context"))
