"""Casa del Balilla, Armando Bernabiti, 1933. Destroyed.

Martinoli & Perotti (1999), catalogue 59, p. 232 (PDF 258), AIAD
perspective and accompanying text. The west entrance faces local -Y.
The drawing has no scale. A nominal 1.02 m plinth anchors an estimated
8.6 m hall, 17.1 m across, and three 4.70 m bays. The inferred depth,
rear dimensions, roof detailing, inscription, joinery and palette are
interpretations. This is a study of the project before the 1939 changes.
"""

from math import cos, sin, radians, hypot
import forms as f


def _section(name, profile, front, depth, material, transverse=False):
    """Extrude an XZ profile into +Y, or a YZ section into -X."""
    n = len(profile)
    if (
        sum(a * d - b * c for (a, b), (c, d) in zip(profile, profile[1:] + profile[:1]))
        < 0
    ):
        profile = profile[::-1]
    verts = [
        (-v, u, z) if transverse else (u, v, z)
        for v in (front, front + depth)
        for u, z in profile
    ]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    faces.extend((i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n))
    f.emit(name, verts, faces, material)


def _grid(x, y, sill, width, height, cols, rows, side=False, rear=False):
    def strip(name, t, d, z, w, thick, h, mat):
        if side:
            f.box(name, x + d, y + t, z, thick, w, h, mat)
        else:
            f.box(name, x + t, y + d if rear else y - d, z, w, thick, h, mat)

    strip("Rebates", 0, 0.016, sill, width, 0.032, height, "shadow")
    strip(
        "Plate glass",
        0,
        0.038,
        sill + 0.03,
        width - 0.06,
        0.012,
        height - 0.06,
        "glass",
    )
    for i in range(cols + 1):
        strip(
            "Vertical lights",
            (width - 0.044) * (i / cols - 0.5),
            0.066,
            sill,
            0.044 if i in (0, cols, cols / 2) else 0.024,
            0.044,
            height,
            "stone",
        )
    for i in range(rows + 1):
        w = 0.042 if i % 3 == 0 else 0.024
        strip(
            "Steel lights",
            0,
            0.065,
            sill + (height - w) * i / rows,
            width,
            0.042,
            w,
            "stone",
        )


def _entrance():
    front, depth, spring, inner = -12.80, 1.80, 4.74, 1.735
    # The two right piers carry smaller cross arches above the side stair.
    for i, (left, right) in enumerate(
        [(-5.9, -5.285), (-1.815, -0.585), (2.885, 4.115), (7.585, 8.2)]
    ):
        if i < 2:
            f.box(
                "Arcade piers",
                (left + right) / 2,
                -11.9,
                1.02,
                right - left,
                depth,
                spring - 1.02,
                "plaster",
            )
        else:
            for y in (-12.62, -11.18):
                f.box(
                    "Passage jambs",
                    (left + right) / 2,
                    y,
                    1.02,
                    right - left,
                    0.36,
                    2.55,
                    "plaster",
                )
            arch = [
                (front, 3.57),
                *f.arc(-11.9, 3.57, 0.54, 180, 0, 24),
                (-11, 3.57),
                (-11, spring),
                (front, spring),
            ]
            _section("Cross arches", arch, -right, right - left, "plaster", True)
    for x in (-3.55, 1.15, 5.85):
        _section(
            "Barrel vaults",
            f.arc(x, spring, 2.35, 0, 180, 56) + f.arc(x, spring, inner, 180, 0, 56),
            front,
            depth,
            "plaster",
        )
    for x in (-1.2, 3.5):
        f.box("Imposts", x, front - 0.055, spring - 0.09, 0.6, 0.18, 0.17, "stone")
        f.box(
            "Impost edging", x, front - 0.07, spring + 0.08, 0.66, 0.19, 0.055, "trim"
        )
    # Left arch has a blind head and a large rectangular opening below it.
    _section(
        "Blind lunette",
        [(-5.285, 4.06), (-1.815, 4.06), *f.arc(-3.55, spring, inner, 0, 180, 56)],
        -12.38,
        1.38,
        "plaster",
    )
    f.box("Vestibule", -3.55, -11.65, 1.02, 3.47, 1.3, 3.04, "plaster")
    _grid(-3.55, -12.3, 1.02, 3.47, 3.04, 10, 8)
    f.box("Vestibule transom", -3.55, -12.39, 4.02, 3.47, 0.15, 0.09, "stone")
    for x in (1.15, 5.85):
        for h in (1.22, 1.48, 1.73):
            f.box("Entrance rails", x, -12.58, h, 3.47, 0.052, 0.055, "metal")
        for t in (-1.17, 0, 1.17):
            f.box("Balusters", x + t, -12.58, 1.02, 0.038, 0.04, 0.71, "metal")
    x = 0.34
    _grid(x, -11, 1.02, 1.55, 2.34, 4, 5)
    _section("Fanlight", f.arc(x, 3.36, 0.775, 0, 180, 32), -11.047, 0.047, "glass")
    _section(
        "Fanlight casing",
        f.arc(x, 3.36, 0.83, 0, 180, 32) + f.arc(x, 3.36, 0.762, 180, 0, 32),
        -11.09,
        0.09,
        "stone",
    )
    f.box("Door stile", x, -11.08, 1.02, 0.065, 0.06, 3.11, "wood")
    f.box("Entry plinth", 1.15, -11.9, 0, 14.1, 1.8, 1.02, "stone")
    for i in range(5):
        f.box(
            "Side treads",
            8.35 + i * 0.30,
            -11.77,
            0,
            0.30,
            1.54,
            0.17 * (5 - i),
            "stone",
        )
    for x, h in ((8.575, 1.02), (9.325, 0.51)):
        f.box("Stair cheek", x, -12.67, 0, 0.75, 0.26, h, "stone")
    for x in (8.44, 9.13):
        _section(
            "Stair scrolls",
            f.arc(x, 1.02 - (x > 9) * 0.51, 0.17, 0, 180, 24),
            -12.62,
            0.13,
            "metal",
        )


def _wing():
    # An actual curved opening follows the rounded corner in plan.
    def outline(r):
        return [
            *f.arc(-12.9, -9.10, r, 180, 270, 48),
            (-5.9, -9.10 - r),
            (-5.9, -11),
            (-0.5, -11),
            (-0.5, 1),
            (-12.9 - r, 1),
        ]

    for z, h, mat, r in [
        (0, 1.02, "stone", 3.7),
        (1.02, 0.77, "plaster", 3.7),
        (1.79, 0.09, "stone", 3.76),
        (1.88, 2.37, "plaster", 3.52),
        (4.25, 0.10, "stone", 3.76),
        (4.35, 1.35, "plaster", 3.7),
        (5.7, 0.11, "trim", 3.76),
    ]:
        f.poly("Rounded wing", outline(r), z, h, mat)
    # Close the unglazed lengths of wall at their full radius.
    f.poly(
        "Wing return",
        [
            (-16.6, 1),
            *f.arc(-12.9, -9.1, 3.7, 180, 195, 8),
            *f.arc(-12.9, -9.1, 3.52, 195, 180, 8),
            (-16.42, 1),
        ],
        1.88,
        2.37,
        "plaster",
    )
    f.box("Wing wall", -9.4, -12.71, 1.88, 7, 0.18, 2.37, "plaster")

    def sweep(r, t, z, h, mat):
        f.poly(
            "Curved lights",
            f.arc(-12.9, -9.1, r, 195, 270, 40)
            + f.arc(-12.9, -9.1, r - t, 270, 195, 40),
            z,
            h,
            mat,
        )

    sweep(3.59, 0.07, 1.88, 2.37, "glass")
    for i in range(8):
        sweep(3.634, 0.044, 1.88 + 2.33 * i / 7, 0.04, "stone")
    for i in range(15):
        a = radians(195 + i * 75 / 14)
        pts = [(-12.9 + r * cos(a), -9.1 + r * sin(a)) for r in (3.585, 3.65)]
        f.wall(
            "Curved window bars",
            *pts,
            1.88,
            0.07 if i % 7 == 0 else 0.031,
            2.37,
            "stone"
        )


def _hall():
    shape = [
        (-0.5, -11),
        (13.72, -11),
        (13.72, -10.75),
        (16.35, -10.75),
        (16.35, -6.94),
        (16.6, -6.94),
        (16.6, 4.75),
        (-0.5, 4.75),
    ]
    f.box("Hall plinth", 8.05, -3.125, 0, 17.1, 15.75, 1.02, "stone")
    f.poly("Tall hall", shape, 1.02, 7.39, "plaster")
    f.box("Hall roof", 8.05, -3.125, 8.41, 17.22, 15.87, 0.19, "trim")
    # The aerial (Aslanidi, fig. 6.6, dated 1938 or 1940) looks back towards the market.
    # The southern half of the low block projects towards the camera.
    back = [
        (16.6, 4.75),
        (16.6, 15.5),
        (1, 15.5),
        (1, 11.7),
        (-14.8, 11.7),
        (-14.8, 1),
        (-0.5, 1),
        (-0.5, 4.75),
    ]
    f.poly("Return plinth", back, 0, 0.56, "stone")
    f.poly("East range", back, 0.56, 3.85, "plaster")
    f.poly("East roof", back, 4.41, 0.15, "trim")
    for x in (-10.88, -3.08):
        _grid(x, 11.70, 0.62, 6.95, 3.01, 12, 6, rear=True)
    for x in (14.6, 12.66, 6.25, 4.42):
        _grid(x, 15.50, 2.04, 1.26, 1.18, 2, 2, rear=True)
    _grid(9.48, 15.50, 0.56, 1.39, 2.68, 2, 4, rear=True)
    for i in range(3):
        f.box(
            "East steps", 9.48, 15.69 + i * 0.31, 0, 1.84, 0.31, (3 - i) * 0.14, "stone"
        )
    _grid(1.52, 4.75, 4.63, 1.63, 3.11, 4, 7, rear=True)
    _grid(15.30, -10.75, 1.02, 1.23, 6.49, 6, 15)
    _grid(16.35, -9.265, 1.02, 1.79, 6.49, 6, 15, True)
    for x in (14.13, 16.14):
        f.box("West reveals", x, -10.82, 1.02, 0.20, 0.14, 6.87, "stone")
    for y in (-10.49, -7.61):
        f.box("South reveals", 16.42, y, 1.02, 0.14, 0.2, 6.87, "stone")
    f.box("West head", 15.135, -10.82, 7.89, 2.21, 0.14, 0.18, "stone")
    f.box("South head", 16.42, -9.05, 7.89, 0.14, 3.08, 0.18, "stone")
    # Two-tone graniglia bundle with collars at the top, as in the perspective.
    x, y = 16.394, -10.794
    f.cyl("Corner core", x, y, 1.02, 0.218, 7.46, "metal")
    for a in range(0, 360, 30):
        f.cyl(
            "Corner rods",
            x + 0.219 * cos(radians(a)),
            y + 0.219 * sin(radians(a)),
            1.02,
            0.061,
            7.42,
            "stone" if a % 60 else "terracotta",
        )
    for z in (2.06, 3.10, 4.14, 5.18, 6.22, 7.26, 7.56, 7.86, 8.16):
        f.cyl("Corner bindings", x, y, z, 0.308, 0.135 if z > 7 else 0.047, "metal")
    f.cyl("Corner staff", x, y, 8.28, 0.085, 2.12, "metal")


def _inscription():
    # Simplified strokes of the historical west inscription. Keep the three
    # top-to-bottom columns and the short horizontal date line distinct.
    glyphs = {
        "O": ["10 30 41 45 36 16 05 01 10"],
        "P": ["00 06 36 45 44 33 03"],
        "E": ["46 06 00 40", "03 33"],
        "R": ["00 06 36 45 44 33 03", "23 40"],
        "A": ["00 26 40", "12 32"],
        "N": ["00 06 40 46"],
        "Z": ["06 46 00 40"],
        "I": ["20 26"],
        "L": ["06 00 40"],
        "B": ["03 33 44 45 36 06 00 30 41 42 33"],
        "F": ["46 06 00", "03 33"],
        "X": ["06 40", "00 46"],
    }

    def letter(c, x, z, h):
        for path in glyphs[c]:
            pts = [
                (x + (int(p[0]) - 2) * 0.057, z + int(p[1]) * h / 6)
                for p in path.split()
            ]
            for (a, b), (u, v) in zip(pts, pts[1:]):
                dx, dy = u - a, v - b
                k = 0.021 / hypot(dx, dy)
                section = [
                    (a - k * dy, b + k * dx),
                    (u - k * dy, v + k * dx),
                    (u + k * dy, v - k * dx),
                    (a + k * dy, b - k * dx),
                ]
                _section("West lettering", section, -11.068, 0.068, "metal")

    for i, word in enumerate(("OPERA", "NAZIONALE", "BALILLA")):
        x = 12.14 + 0.54 * i
        pitch = 2.38 / len(word)
        for j, c in enumerate(word):
            letter(c, x, 7.85 - (j + 1) * pitch, pitch - 0.082)
        f.cyl("Sign rods", x + 0.249, -11.045, 5.43, 0.071, 2.43, "terracotta")
        for z in (5.53, 6.86, 7.70):
            f.cyl("Sign ties", x + 0.249, -11.045, z, 0.081, 0.04, "metal")
    for x, c in zip((12.14, 12.61, 13.12, 13.42), "EFXI"):
        letter(c, x, 5.07, 0.246)
    for x in (12.38, 12.86):
        f.box("Date points", x, -11.034, 5.07, 0.054, 0.068, 0.055, "metal")


def build():
    _hall()
    _wing()
    _entrance()
    _inscription()
