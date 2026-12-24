"""Two modern Lakki corners beside the market, views 32–36.

Both partial ML detections omit much of the corners. Reconstruct the
street silhouettes in their gaps. Rear edges, party walls, nominal heights
and glazed returns are estimates. A name describes the photographed use
only. Coordinates in the atlas metre grid. Ground at z=0.
"""

from math import cos, sin, radians, degrees, atan2, hypot

import forms as f
from door import rim, relief

PIPERIS_IDS = (8469,)
SUPERMARKET_IDS = (39240,)
PIPERIS_ORIGIN = (2754.25, -3822.15)
SUPERMARKET_ORIGIN = (2761.60, -3853.82)
PIPERIS_ANGLE = -76.7
SUPERMARKET_ANGLE = 1.865


def _xy(origin, angle, x, y):
    c, s = cos(radians(angle)), sin(radians(angle))
    return origin[0] + c * x - s * y, origin[1] + s * x + c * y


PIPERIS_CENTRE = _xy(PIPERIS_ORIGIN, PIPERIS_ANGLE, 5.65, 7.9)
SUPERMARKET_CENTRE = _xy(SUPERMARKET_ORIGIN, SUPERMARKET_ANGLE, 7.6, 7.0)
PIPERIS_ENTRY = _xy(PIPERIS_ORIGIN, PIPERIS_ANGLE, 2.51, 2.51)
SUPERMARKET_ENTRY = _xy(SUPERMARKET_ORIGIN, SUPERMARKET_ANGLE, 1.70, 2.75)


def _place(origin, angle, draw, *args):
    sizes = {k: len(v) for k, (v, _) in f.parts.items()}
    draw(*args)
    for k, (v, _) in f.parts.items():
        i = sizes.get(k, 0)
        v[i:] = [(*_xy(origin, angle, x, y), z) for x, y, z in v[i:]]


def _edge(a, b, draw, *args):
    u, v = b[0] - a[0], b[1] - a[1]
    _place(a, degrees(atan2(v, u)), draw, hypot(u, v), *args)


# Short strings of keypad coordinates describe painted shop lettering.
_GLYPHS = {
    "S": ["974631"],
    "U": ["7139"],
    "P": ["17964"],
    "E": ["9713", "46"],
    "R": ["17964", "53"],
    "M": ["17593"],
    "A": ["183", "46"],
    "K": ["17", "943"],
    "T": ["79", "82"],
    "Π": ["1793"],
    "Υ": ["759", "52"],
    "Ρ": ["17964"],
    "Ο": ["17931"],
    "Β": ["179631", "46"],
    "Λ": ["183"],
    "Ι": ["28"],
    "Κ": ["17", "943"],
    "Σ": ["97513"],
    "Η": ["17", "39", "46"],
    "Ε": ["9713", "46"],
    "Θ": ["17931", "46"],
    "Ν": ["1739"],
}


def _letters(title, size, z, mat):
    for i, char in enumerate(title):
        x = (i - (len(title) - 1) / 2) * size * 0.91
        for path in _GLYPHS.get(char, []):
            points = [
                (
                    x + ((int(j) - 1) % 3 - 1) * size * 0.31,
                    z + (int(j) - 1) // 3 * size * 0.50,
                )
                for j in path
            ]
            for (u, v), (p, q) in zip(points, points[1:]):
                k = 0.081 * size / hypot(p - u, q - v)
                dx, dy = (q - v) * k, (u - p) * k
                relief(
                    title,
                    [
                        (u - dx, v - dy),
                        (p - dx, q - dy),
                        (p + dx, q + dy),
                        (u + dx, v + dy),
                    ],
                    -0.063,
                    0.065,
                    mat,
                )


def _side(length, lights, h, finish):
    """Solid piers, aprons and lintels around recessed shop windows."""
    start = 0
    for x, w, sill, top, m in lights:
        end = x - w / 2
        f.box("Piers", (start + end) / 2, 0.16, 0, end - start, 0.32, h, finish)
        f.box("Aprons", x, 0.16, 0, w, 0.32, sill, finish)
        f.box("Window heads", x, 0.16, top, w, 0.32, h - top, finish)
        f.box("Recessed lights", x, 0.20, sill, w, 0.05, top - sill, m)
        f.box("Stone sills", x, 0.09, sill - 0.06, w + 0.12, 0.38, 0.06, "stone")
        rim(
            "Timber surrounds",
            x,
            0.16,
            sill,
            w,
            top - sill,
            0.065,
            0.062,
            "wood" if m == "blue" else "trim",
        )
        rim(
            "Render surrounds",
            x,
            -0.014,
            sill - 0.04,
            w + 0.14,
            top - sill + 0.11,
            0.07,
            0.085,
            "trim",
        )
        start = x + w / 2
    f.box("Piers", (start + length) / 2, 0.16, 0, length - start, 0.32, h, finish)


def _porthole(length):
    # Cut the aperture all the way through the short wall beside the porch.
    x, z, r = length / 2, 1.98, 0.39
    for a, b, y in [(0, 180, 3.52), (180, 360, 0.25)]:
        curve = f.arc(x, z, r, a, b, 32)
        outline = curve + [(curve[-1][0], y), (curve[0][0], y)]
        relief("Porthole reveals", outline, 0, 0.25, "ground")
        relief(
            "Circular mouldings",
            curve + f.arc(x, z, r + 0.088, b, a, 32),
            -0.055,
            0.1,
            "trim",
        )
    for s in (-1, 1):
        f.box(
            "Porthole jambs",
            x + s * (x + r) / 2,
            0.125,
            0.25,
            x - r,
            0.25,
            3.27,
            "ground",
        )
    relief("Timber discs", f.arc(x, z, r, 0, 360, 48)[:-1], 0.184, 0.05, "wood")
    f.box("Porthole crossbars", x, 0.172, z, 0.74, 0.023, 0.033, "shadow")


def _door(length):
    x = length / 2
    for s in (-1, 1):
        f.box(
            "Entrance piers",
            x + s * (x + 0.87) / 2,
            0.14,
            0.25,
            x - 0.87,
            0.28,
            3.27,
            "ground",
        )
    f.box("Entrance head", x, 0.14, 3.04, 1.74, 0.28, 0.48, "ground")
    f.box("Lobby shadow", x, 0.258, 0.25, 1.74, 0.045, 2.79, "shadow")
    rim("Deep door surround", x, 0.005, 0.25, 1.74, 2.79, 0.115, 0.23, "trim")
    for s in (-1, 1):
        u = x + s * 0.383
        rim("Door leaves", u, 0.152, 0.27, 0.76, 2, 0.084, 0.112, "wood")
        f.box("Kick panels", u, 0.152, 0.31, 0.64, 0.083, 0.29, "wood")
        f.box("Door pulls", x + s * 0.135, 0.061, 1.17, 0.026, 0.06, 0.24, "metal")
        rim("Two fanlights", u, 0.144, 2.34, 0.766, 0.59, 0.058, 0.1, "wood")
    f.box("Door transom", x, 0.08, 2.27, 1.60, 0.26, 0.105, "trim")
    _place((x, 0), 0, _letters, "ΠΙΠΕΡΗΣ", 0.173, 3.20, "wood")


def _hardware():
    r = 4.1
    front = f.arc(r, r, r, 180, 270, 28)
    end = [(11.1, 0), (14.06, 14.98), (1.07, 17.65), (0, 16.8)]
    ring = front + end
    f.poly("Raised threshold", front + [(r, r)], 0, 0.25, "paving")
    f.poly("Step nosing", front + [(r, r)], 0.239, 0.036, "trim")
    a, b = (0, r), (r, 0)
    u, v = (1.46, 3.56), (3.56, 1.46)
    _edge(a, u, _porthole)
    _edge(u, v, _door)
    _edge(v, b, _porthole)
    for x, y in (a, b):
        f.cyl("Porch columns", x, y, 0.25, 0.148, 3.28, "trim")
        f.cyl("Porch bases", x, y, 0.24, 0.167, 0.104, "stone")
    # Curved soffit ends above a chamfered, recessed door.
    f.poly(
        "Porch beam",
        front + [(4.26, 0.60), (1.70, 4.13), (0.18, 4.45)],
        3.52,
        0.45,
        "ground",
    )
    _edge(
        b,
        end[0],
        _side,
        [(1.73, 2.11, 0.81, 2.98, "blue"), (4.29, 2.11, 0.81, 2.98, "blue")],
        3.97,
        "ground",
    )
    _edge(
        end[-1],
        a,
        _side,
        [
            (3.25, 2, 0.81, 2.98, "blue"),
            (6, 2, 0.81, 2.98, "blue"),
            (9.3, 2, 0.81, 2.98, "blue"),
        ],
        3.97,
        "ground",
    )
    f.band("Plain returns", end, 0, 0.23, 3.97, "ground")
    f.poly("Flat roof", ring, 3.97, 0.10, "roof")
    eaves = (
        [(-0.72, 16.9)]
        + f.arc(r, r, r + 0.72, 180, 270, 32)
        + [(11.13, -0.72), (11.13, 0.29)]
        + list(reversed(f.arc(r, r, r - 0.29, 180, 270, 32)))
        + [(0.29, 16.9)]
    )
    f.poly("Swept canopy", eaves, 3.965, 0.14, "trim")
    f.band("Parapet", ring + ring[:1], 4.06, 0.196, 0.49, "ground")
    f.band("Parapet caps", ring + ring[:1], 4.55, 0.244, 0.057, "trim")
    lamps = f.arc(r, r, r + 0.41, 180, 270, 7) + [
        (x, -0.41) for x in (5.3, 6.8, 8.3, 9.8)
    ]
    for x, y in lamps:
        f.cyl("Recessed soffit lights", x, y, 3.952, 0.052, 0.019, "stone")
    # The eastern part of the same detection is a different shop.
    east = [(1.07, 17.65), (14.06, 14.98), (15.23, 20.09), (2.12, 22.78)]
    f.outline(east, 3.78)
    _edge(east[-1], east[0], _display, False, True)


def _display(length, door, neighbour=False):
    x = length / 2
    if neighbour:
        f.box("Glazed frontage", x, -0.108, 0.14, length - 0.18, 0.074, 2.92, "glass")
        rim("Display casing", x, -0.16, 0.14, length - 0.18, 2.92, 0.095, 0.086, "wood")
        for i in (1, 2, 3):
            f.box(
                "Shop mullions", length * i / 4, -0.18, 0.16, 0.076, 0.092, 2.86, "wood"
            )
        f.box("Shop transoms", x, -0.177, 2.16, length - 0.22, 0.095, 0.155, "wood")
        return
    f.box("Fanlight glass", x, 0.048, 2.16, length, 0.065, 1.09, "shadow")
    f.box(
        "Recessed storefront",
        x,
        0.050,
        0.18,
        length,
        0.066,
        2.0,
        "glass" if door else "blue",
    )
    f.box("Timber transoms", x, -0.036, 2.13, length, 0.181, 0.205, "wood")
    f.box("Timber header", x, -0.036, 3.16, length, 0.18, 0.098, "wood")
    if door:
        for s in (-1, 1):
            rim(
                "Entrance leaves",
                x + s * length / 4,
                -0.071,
                0.18,
                length / 2,
                1.98,
                0.076,
                0.118,
                "wood",
            )
            f.box(
                "Brass handles",
                x + s * 0.104,
                -0.153,
                1.02,
                0.026,
                0.064,
                0.225,
                "ochre",
            )
            f.box(
                "Door bottoms",
                x + s * length / 4,
                -0.043,
                0.20,
                length * 0.49,
                0.11,
                0.14,
                "wood",
            )
    else:
        f.box("Timber kick strip", x, -0.018, 0.18, length, 0.135, 0.09, "wood")


def _grocery():
    r = 4.35
    arc = f.arc(r, r, r, 180, 270, 32)
    end = [
        (15.21, 0),
        (15.21, 16.36),
        (10.68, 16.36),
        (10.68, 13.28),
        (-0.03, 13.28),
        (-0.03, 5.93),
        (0, 5.93),
    ]
    ring = arc + end
    f.poly("Grocery slab", arc + [(r, r)], 0, 0.18, "paving")
    f.poly(
        "Outer step", f.arc(r, r, r + 0.54, 180, 270, 32) + [(r, r)], 0, 0.09, "stone"
    )
    f.poly(
        "Inner step",
        f.arc(r, r, r + 0.27, 180, 270, 32) + [(r, r)],
        0.09,
        0.085,
        "trim",
    )
    f.band("Plain walls", end[:4], 0, 0.22, 4.07, "plaster")
    f.wall("Rear wall", end[3], end[4], 0, 0.22, 4.07, "plaster")
    _edge(
        (0, 13.28),
        arc[0],
        _side,
        [
            (1.28, 1.06, 0.56, 2.43, "blue"),
            (2.61, 1.06, 0.56, 2.43, "blue"),
            (5.28, 1.19, 0.56, 2.43, "blue"),
            (7.47, 1.19, 0.56, 2.43, "blue"),
        ],
        4.07,
        "plaster",
    )
    _edge(
        arc[-1],
        end[0],
        _side,
        [(1.4 + 2.39 * i, 1.92, 0.56, 2.43, "blue") for i in range(4)],
        4.07,
        "plaster",
    )
    glazing = [f.arc(r, r, r - 1.12, a, a, 1)[0] for a in (180, 198, 225, 253, 270)]
    for x, y in glazing:
        f.box("Corner glazing posts", x, y, 0.18, 0.155, 0.155, 3.08, "wood")
    for i, (a, b) in enumerate(zip(glazing, glazing[1:])):
        _edge(a, b, _display, i == 1)
    for a, b in [(arc[0], glazing[0]), (arc[-1], glazing[-1])]:
        f.wall("Corner reveals", a, b, 0, 0.18, 3.26, "plaster")
    for x, y in f.arc(r, r, r - 0.10, 180, 270, 2):
        f.cyl("Red columns", x, y, 0.18, 0.183, 3.10, "tile")
        f.cyl("Column plinths", x, y, 0.17, 0.204, 0.084, "trim")
    f.poly("Curved lintel", arc + [(r, r)], 3.25, 0.82, "plaster")
    f.poly("Roof", ring, 4.07, 0.095, "roof")
    f.band("Red stringcourse", [(0, 13.28)] + arc + end[:1], 3.75, 0.167, 0.085, "tile")
    f.band("Roof edge", ring + ring[:1], 4.13, 0.165, 0.20, "plaster")
    for h in (4.136, 4.367):
        f.band(
            "Sign backing rails",
            f.arc(r, r, r + 0.049, 194, 256, 20),
            h,
            0.027,
            0.027,
            "metal",
        )
    for x, y in f.arc(r, r, r - 0.03, 191, 259, 4):
        f.cyl("Sign pins", x, y, 3.80, 0.023, 0.58, "metal")
    for a in (194, 256):
        x, y = f.arc(r, r, r + 0.138, a, a, 1)[0]
        f.cyl("Spotlight backs", x, y, 3.502, 0.078, 0.081, "metal")
        f.cyl("Spotlights", x, y, 3.472, 0.071, 0.031, "trim")
    for text, size, z, mat in [
        ("SUPER MARKET", 0.45, 4.073, "tile"),
        ("ΠΥΡΟΒΟΛΙΚΟΣ", 0.234, 3.389, "shadow"),
    ]:
        for j, ch in enumerate(text):
            a = 225 + degrees((j - (len(text) - 1) * 0.5) * size * 0.91 / r)
            origin = f.arc(r, r, r + 0.10, a, a, 1)[0]
            _place(origin, a + 90, _letters, ch, size, z, mat)
    bank = [
        (15.21, 0),
        (36.40, 0),
        (36.4, 13.65),
        (31.88, 13.65),
        (31.88, 16.36),
        (15.21, 16.36),
    ]
    f.band("Bank returns", bank[1:], 0, 0.24, 4.11, "trim")
    f.poly("Bank roof", bank, 4.11, 0.09, "roof")
    f.band("Bank parapet", bank + bank[:1], 4.18, 0.18, 0.30, "trim")
    lights = [
        (x, 2.37, 0.67, 2.88, "glass") for x in (1.61, 4.35, 11.40, 14.25, 17.25, 19.91)
    ]
    lights.insert(2, (7.86, 2.40, 0.09, 2.92, "shadow"))
    _edge(bank[0], bank[1], _side, lights, 4.12, "trim")
    f.box("Bank cornice", 25.80, -0.066, 3.18, 21.20, 0.205, 0.11, "stone")
    _place((23.07, -0.04), 0, _letters, "ΕΘΝΙΚΗ", 0.30, 3.45, "metal")


def piperis():
    _place(PIPERIS_ORIGIN, PIPERIS_ANGLE, _hardware)


def supermarket():
    _place(SUPERMARKET_ORIGIN, SUPERMARKET_ANGLE, _grocery)
