"""Architectural studies in metres. The local front is at negative Y.

Sources and modelling decisions made before building

R. Petracco's 1934 Regina proposal in Martinoli and Perotti, Architettura
coloniale italiana nel Dodecaneso, 1999, PDF 268, 270 (print 242, 244).
https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=268
https://atheatileros.com/stratonas-caserma-regina
https://lerosisland.gr/en/listings/κτήριο-caserma-di-regina/
The mapped principal block MS47294 is a plain 67.56 x 13.98 m detection.
The front elevation and the photo identify overlapping rounded projections,
strip glazing, dark three-part portal and low wings. Use ratios of the
elevation for the tiers and portal, broad steps from the photo and a
symmetrical elevation. Expect clear terrace setbacks and three tall doors.
The full expansion scheme, secondary block and freestanding monuments are
outside this principal-block study. The rear and wing details, height,
openings and depth are inferred. Local +X is 101.8408204 degrees from east.

Ospedale della Marina, Gonià, 1935–36. Same book PDF 288 (print 262),
https://lerosisland.gr/en/listings/κτήριο-ναυτικού-νοσοκομείου/
The map point and four-range plan support MS24493. The source polygon
omits its court. Use its uneven outer extents, and the earlier project
hypothesis of a 34 x 28 m court. The west photograph shows interlocking
volumes and corner glazing. Two 2010 views of a probable hospital (entrance
among trees and pine court) suggest a glazed upper entry above a recessed
portico, strip windows, a projecting stair bay and narrow railings.
The hospital was rebuilt after wartime damage. Entrance placement,
individual heights, fenestration and projections are reconstructions.
Expect a clear court, lower outer ranges and offset clerestories, with a
projecting entrance gallery. No detached chapel. Local +X is 28.4 degrees.

The Microsoft Global ML footprint register (quadkey 122100332) provides
the scale and approximate position in each case. No measured survey.
"""

import math
from forms import box, cyl, poly


def _wall_piece(name, x, y, face, z, width, depth, height, offset, mat):
    # Face normal and horizontal tangent in the building's local frame.
    dx, dy = {"S": (0, -1), "N": (0, 1), "E": (1, 0), "W": (-1, 0)}[face]
    box(
        name,
        x + dx * offset,
        y + dy * offset,
        z,
        depth if dx else width,
        width if dx else depth,
        height,
        mat,
    )


def _lights(name, x, y, face, z, width, height, panes, rows=2, edge="trim"):
    # Shallow applied metal casement relief, no interior beyond the glass.
    def strip(label, h0, w, d, h, pos, mat):
        _wall_piece(name + " | " + label, x, y, face, h0, w, d, h, pos, mat)

    strip("reveal", z, width, 0.055, height, 0.024, "shadow")
    strip("glazing", z + 0.048, width - 0.095, 0.024, height - 0.096, 0.061, "glass")
    for i in range(panes + 1):
        shift = (width - 0.09) * (i / panes - 0.5)
        xx, yy = (x + shift, y) if face in "SN" else (x, y + shift)
        _wall_piece(
            name + " | casements",
            xx,
            yy,
            face,
            z + 0.025,
            0.066 if i % 3 == 0 or i == panes else 0.038,
            0.075,
            height - 0.05,
            0.085,
            edge,
        )
    for i in range(1, rows):
        strip(
            "transoms",
            z + height * i / rows - 0.022,
            width - 0.05,
            0.068,
            0.044,
            0.079,
            edge,
        )
    strip("head", z + height - 0.045, width + 0.085, 0.16, 0.068, 0.077, edge)
    strip("sill", z - 0.049, width + 0.14, 0.215, 0.10, 0.106, "trim")


def _mass(name, left, right, front, rear, top, base=0, cope="trim"):
    x, y = (left + right) * 0.5, (front + rear) * 0.5
    w, d = right - left, rear - front
    box(name + " | volume", x, y, base, w, d, top - base - 0.13, "plaster")
    box(name + " | coping", x, y, top - 0.13, w + 0.14, d + 0.14, 0.13, cope)
    if base == 0:
        box(name + " | plinth", x, y, 0, w + 0.065, d + 0.065, 0.41, "stone")


def _treads(name, x, front, width, n, riser=0.15, tread=0.34, landing=0.58):
    for i in range(n):
        reach = landing + (n - i) * tread
        box(
            name,
            x,
            front - reach * 0.5,
            i * riser,
            width + 0.17 * (n - i),
            reach,
            riser,
            "stone",
        )


def regina():
    # Developed front elevation scaled by its full span. Centre/total width
    # ~442/886, parapet/width ~103/886, dark portal width ~108/886.
    _mass("Regina central barrack", -16.85, 16.85, -5.70, 6.99, 7.91)
    _mass("Regina roof landing", -5.62, 5.62, -4.8, 1.74, 8.50, 7.91)
    _mass("Regina flag base", -1.38, 1.38, -4.48, -1.80, 9.97, 8.5)
    cyl("Regina flagstaff", 0, -4.21, 9.97, 0.062, 3.42, "metal")
    _lights("Regina roof light", 0, -4.48, "S", 8.61, 2.11, 0.95, 4, 2, "metal")
    for side in (-1, 1):
        lo, hi = sorted((side * 16.85, side * 33.78))
        _mass("Regina low range", lo, hi, -5.31, 5.34, 3.30)
        # Re-entrant rear and taller end return, parapet above service range.
        a, b = sorted((side * 29.16, side * 33.78))
        _mass("Regina end stair", a, b, -4.55, 6.33, 4.02, 3.30)
        _mass("Regina end support", a, b, 5.34, 6.33, 3.30)
        for j in range(3):
            _lights(
                "Regina stair vent",
                side * (30.29 + 1.12 * j),
                -4.55,
                "S",
                3.44,
                0.42,
                0.37,
                1,
                1,
                "metal",
            )
        for x, w in [(20.3, 4.27), (28.06, 5.0), (32.0, 2.6)]:
            _lights(
                "Regina wing ribbon",
                side * x,
                -5.31,
                "S",
                1.52,
                w,
                0.93,
                round(w / 0.80),
                2,
                "metal",
            )
        _lights(
            "Regina wing door",
            side * 24.52,
            -5.31,
            "S",
            0.05,
            1.78,
            2.37,
            3,
            4,
            "metal",
        )
        for x in (19.36, 23.37, 27.38, 31.39):
            _lights(
                "Regina wing rear",
                side * x,
                5.34 if x < 29 else 6.33,
                "N",
                1.28,
                2.84,
                1.35,
                4,
            )
        for y in (-2.9, 0.38, 3.66):
            _lights(
                "Regina end lights",
                side * 33.78,
                y,
                "E" if side > 0 else "W",
                1.17,
                2.32,
                1.31,
                3,
            )
        # Intermediate block with a continuous quarter-circle return.
        # A stepped roof line leaves the upper ribbon visible above it.
        pts = [(5.50, -7.33), (12.65, -7.33)]
        pts.extend(
            (12.65 + 2.10 * math.cos(t), -5.23 + 2.10 * math.sin(t))
            for t in [(i / 24 - 1) * math.pi / 2 for i in range(1, 25)]
        )
        pts.extend([(14.75, -4.5), (5.50, -4.5)])
        pts = [(side * x, y) for x, y in pts]
        if side < 0:
            pts.reverse()
        poly("Regina curved projection", pts, 0.44, 4.17, "plaster")
        poly("Regina curved base", pts, 0, 0.44, "stone")
        # Slightly proud continuous coping with matching radius.
        cap = [(x * 1.005, y - 0.07) for x, y in pts]
        poly("Regina rounded coping", cap, 4.61, 0.14, "trim")
        _lights(
            "Regina low ribbon",
            9.17 * side,
            -7.33,
            "S",
            2.54,
            6.46,
            1.17,
            9,
            2,
            "metal",
        )
        _lights(
            "Regina stair slot",
            4.95 * side,
            -5.70,
            "S",
            2.05,
            1.02,
            2.28,
            2,
            3,
            "metal",
        )
        _lights(
            "Regina high ribbon",
            11.02 * side,
            -5.70,
            "S",
            5.76,
            11.58,
            1.06,
            17,
            2,
            "metal",
        )
        box("Regina fascia rail", 11.10 * side, -5.79, 6.87, 11.62, 0.25, 0.095, "trim")
        for j in range(2):
            _lights(
                "Regina side ribbon",
                side * 16.85,
                0.65 + 3.63 * j,
                "E" if side > 0 else "W",
                5.67,
                3.22,
                1.21,
                5,
            )
    # Portal piers sit proud of the recessed steel doors.
    _treads("Regina entrance steps", 0, -6.87, 9.25, 4, 0.15, 0.36, 0.51)
    box("Regina entrance landing", 0, -6.285, 0, 9.24, 1.17, 0.6, "stone")
    for x in (-3.93, -1.31, 1.31, 3.93):
        box("Regina dark door pier", x, -6.25, 0.6, 0.42, 1.1, 3.70, "metal")
        box("Regina door pier plinth", x, -6.25, 0.6, 0.51, 1.17, 0.24, "shadow")
    box("Regina portal lintel", 0, -6.29, 4.30, 8.38, 1.18, 0.46, "metal")
    for x in (-2.62, 0, 2.62):
        _lights("Regina bronze gates", x, -5.70, "S", 0.61, 2.17, 3.64, 4, 7, "metal")
        _lights("Regina tall transoms", x, -5.70, "S", 4.90, 2.14, 1.63, 4, 3, "metal")
        for hand in (-1, 1):
            box(
                "Regina gate handles",
                x + 0.14 * hand,
                -5.90,
                1.39,
                0.043,
                0.078,
                0.53,
                "ochre",
            )
            for z in (1.41, 1.85):
                box(
                    "Regina pull mounts",
                    x + 0.14 * hand,
                    -5.83,
                    z,
                    0.05,
                    0.154,
                    0.05,
                    "metal",
                )
    box("Regina raised parapet", 0, -5.84, 6.68, 10.83, 0.30, 1.01, "plaster")
    box("Regina parapet ledge", 0, -5.86, 6.62, 10.99, 0.39, 0.11, "trim")
    for z in (1.27, 5.27):
        for i in range(-4, 5):
            _lights("Regina rear dormitory", 3.64 * i, 6.99, "N", z, 2.86, 1.54, 4)


def _ward(name, outline, height):
    # Positive orientation on each stepped prism keeps all roofs facing up.
    if (
        sum(a * d - b * c for (a, b), (c, d) in zip(outline, outline[1:] + outline[:1]))
        < 0
    ):
        outline = outline[::-1]
    poly(name + " | base", outline, 0, 0.40, "stone")
    poly(name + " | render", outline, 0.40, height - 0.54, "plaster")
    # Narrow red tile-edge strip below the pale horizontal roof surface.
    poly(name + " | tile edge", outline, height - 0.14, 0.09, "terracotta")
    poly(name + " | roof", outline, height - 0.05, 0.05, "trim")


def hospital():
    # Four wings divided at the corners of the open court. The jagged
    # north return follows the setbacks in the approximate mapped footprint.
    _ward(
        "Ospedale west ward",
        [
            (-30.51, -20.37),
            (-28.24, -27.43),
            (-28.24, -34.49),
            (-17.15, -34.49),
            (-17.15, -27.21),
            (-17, -27.21),
            (-17, 20.35),
            (-30.51, 20.35),
        ],
        5.54,
    )
    _ward(
        "Ospedale east ward",
        [
            (17, -26.15),
            (18.02, -26.15),
            (19.93, -32.21),
            (30.15, -32.24),
            (30.15, -15.49),
            (29.30, -12.83),
            (29.30, -5.61),
            (31.59, -4.89),
            (31.59, 18.29),
            (27.19, 18.29),
            (27.19, 21.22),
            (17, 21.22),
        ],
        5.84,
    )
    _ward(
        "Ospedale north range",
        [
            (-30.51, 20.35),
            (-17, 20.35),
            (-17, 14),
            (17, 14),
            (17, 21.22),
            (27.19, 21.22),
            (27.19, 32.8),
            (16.3, 32.8),
            (16.3, 23.02),
            (14.2, 29.7),
            (9.18, 29.7),
            (9.18, 22.91),
            (7.0, 29.84),
            (-11.74, 29.84),
            (-11.74, 19.53),
            (-14.31, 27.70),
            (-19.07, 27.70),
            (-19.07, 21.22),
            (-21.71, 29.6),
            (-30.51, 29.6),
        ],
        6.21,
    )
    # Entry flanks and recessed portico. First floor bridges a clear porch.
    _mass("Ospedale receiving", -17, -5.35, -27.21, -14, 6.66)
    _mass("Ospedale dispensary", 5.35, 17, -26.15, -14, 6.94)
    _mass("Ospedale entry hall", -5.35, 5.35, -24.30, -14, 3.97)
    _mass("Ospedale entry gallery", -5.35, 5.35, -26.70, -14, 8.06, 3.97, "trim")
    for x, y, w, h in (
        (-11.175, -27.21, 11.65, 6.66),
        (11.175, -26.15, 11.65, 6.94),
        (0, -26.7, 10.70, 8.06),
    ):
        box(
            "Ospedale entry edge",
            x,
            y - 0.067,
            h - 0.135,
            w + 0.15,
            0.04,
            0.096,
            "terracotta",
        )
    box("Ospedale entrance slab", 0, -25.76, 3.76, 10.70, 2.92, 0.21, "trim")
    box("Ospedale entrance landing", 0, -25.80, 0, 10.7, 3.0, 0.49, "stone")
    for x in (-4.92, -2.31, 2.31, 4.92):
        cyl("Ospedale round porch columns", x, -26.60, 0.49, 0.222, 3.27, "ochre")
        cyl("Ospedale column foot", x, -26.60, 0.49, 0.262, 0.12, "stone")
    _treads("Ospedale porch steps", 0, -27.30, 5.77, 3, 0.49 / 3, 0.36, 0.24)
    _lights("Ospedale double doors", 0, -24.30, "S", 0.49, 4.4, 2.77, 6, 4, "metal")
    for x in (-3.74, 3.74):
        _lights("Ospedale sidelights", x, -24.30, "S", 0.49, 2.10, 2.77, 3, 4, "metal")
    for i in range(4):
        x = (i - 1.5) * 2.36
        _lights("Ospedale entry gallery glazing", x, -26.7, "S", 5.07, 2.11, 2.45, 2, 3)
        if i < 3:
            box(
                "Ospedale gallery piers",
                x + 1.18,
                -26.79,
                4.99,
                0.24,
                0.20,
                2.63,
                "ochre",
            )
    # Continuous inner galleries are taller than the outer examination rooms.
    _mass("Ospedale inner west gallery", -23.35, -17, -18.05, 20.21, 8.13, 5.54)
    _mass("Ospedale inner east gallery", 17, 23.37, -18.23, 20.96, 7.98, 5.84)
    _mass("Ospedale inner north gallery", -16.99, 16.99, 14, 19.46, 8.22, 6.21)
    _mass("Ospedale south gallery L", -17, -5.35, -19.35, -14, 7.97, 6.66)
    _mass("Ospedale south gallery R", 5.35, 17, -19.35, -14, 8.01, 6.94)
    for x in (-23.68, 24.42):
        y = -34.49 if x < 0 else -32.23
        _lights("Ospedale end bay", x, y, "S", 1.30, 3.74, 3.03, 4, 4)
        _wall_piece(
            "Ospedale guard sill", x, y, "S", 1.17, 4, 0.42, 0.14, 0.19, "stone"
        )
        for i in (-1, 0, 1):
            _wall_piece(
                "Ospedale window guards",
                x,
                y,
                "S",
                1.76 + 0.20 * i,
                3.90,
                0.054,
                0.04,
                0.24,
                "metal",
            )
        for i in (-1, 1):
            _wall_piece(
                "Ospedale guard posts",
                x + 1.88 * i,
                y,
                "S",
                1.25,
                0.044,
                0.072,
                0.86,
                0.23,
                "metal",
            )
    for s in (-1, 1):
        y = -27.21 if s < 0 else -26.15
        _lights("Ospedale tall windows", 10.51 * s, y, "S", 1.02, 3.14, 4.28, 3, 5)
        _lights("Ospedale waiting room", 14.97 * s, y, "S", 2.28, 2.5, 1.93, 3, 3)
        for i in range(4):
            _wall_piece(
                "Ospedale balcony rails",
                s * 10.51,
                y,
                "S",
                1.19 + 0.20 * i,
                3.43,
                0.047,
                0.044,
                0.30,
                "metal",
            )
        for i in (-1, 1):
            _wall_piece(
                "Ospedale balcony uprights",
                s * 10.51 + 1.65 * i,
                y,
                "S",
                1.0,
                0.047,
                0.079,
                0.86,
                0.30,
                "metal",
            )
        _wall_piece(
            "Ospedale sill platform",
            s * 10.51,
            y,
            "S",
            0.85,
            3.68,
            0.49,
            0.15,
            0.21,
            "stone",
        )
        # Glazing to the high strip above the staggered outer roof.
        for j in range(6):
            _lights(
                "Ospedale clerestory",
                (-23.35 if s < 0 else 23.37),
                -14.44 + j * 5.84,
                "W" if s < 0 else "E",
                6.55,
                4.88,
                0.90,
                6,
                1,
            )
        for z in (1.17, 5.38):
            for j in (-10.4, -5.2, 0, 5.2, 10.4):
                _lights(
                    "Ospedale inner gallery",
                    s * 17,
                    j,
                    "E" if s < 0 else "W",
                    z,
                    4.23,
                    1.18,
                    4,
                )
            for j in (-14, -9.3, -4.65, 0, 4.65, 9.3, 14):
                if s > 0 and abs(j) < 4.66:
                    continue
                _lights(
                    "Ospedale inner ward",
                    j,
                    s * 14,
                    "S" if s > 0 else "N",
                    z,
                    3.99,
                    1.18,
                    4,
                )
    # Western projecting bay with steel frames turning the exposed corner.
    _mass("Ospedale west glass corner", -31.37, -30.51, -6.54, 2.72, 5.24)
    _lights("Ospedale west glass return", -31.37, -4.14, "W", 2.72, 4.34, 1.96, 6, 4)
    _lights("Ospedale west glass return", -30.94, -6.54, "S", 2.72, 0.73, 1.96, 1, 4)
    _lights("Ospedale west doorway", -31.37, 0.84, "W", 0.05, 2.37, 3.99, 3, 5, "metal")
    _lights("Ospedale west ribbon", -30.51, -12.9, "W", 2.16, 10.28, 1.96, 10, 3)
    for y in (5.34, 9.12, 12.9, 16.68, 23.47, 26.90):
        _lights("Ospedale west ward", -30.51, y, "W", 0.97, 2.37, 3.35, 3, 4)
    for x, y in [
        (30.15, -28.04),
        (30.15, -22.9),
        (30.15, -17.90),
        (29.3, -9.5),
        (31.59, -2.18),
        (31.59, 2.72),
        (31.59, 7.62),
        (31.59, 12.52),
        (31.59, 16.18),
        (27.19, 21.02),
        (27.19, 25.7),
        (27.19, 30.38),
    ]:
        _lights("Ospedale east ward", x, y, "E", 1.47, 3.08, 2.67, 4, 3)
    for x, y, w in [
        (-26.1, 29.60, 6.47),
        (-16.6, 27.7, 3.62),
        (-7.1, 29.84, 6.77),
        (2.12, 29.84, 6.80),
        (11.66, 29.70, 3.55),
        (21.75, 32.8, 8.11),
    ]:
        _lights("Ospedale north bays", x, y, "N", 1.65, w, 2.88, round(w / 0.85), 4)
    # Projecting stair with paired angled faces as seen in the pine court.
    _ward(
        "Ospedale court stair",
        [
            (-4.62, 14),
            (-4.62, 12.58),
            (-2.70, 10.89),
            (2.7, 10.89),
            (4.62, 12.58),
            (4.62, 14),
        ],
        8.41,
    )
    for side in (-1, 1):
        tangent = (1.92, side * 1.69)
        normal = (tangent[1] / math.hypot(*tangent), -tangent[0] / math.hypot(*tangent))

        def panel(name, t0, t1, z, h, d, mat):
            corners = [
                (
                    3.66 * side + t * tangent[0] + normal[0] * n,
                    11.735 + t * tangent[1] + normal[1] * n,
                )
                for t, n in ((t0, d), (t1, d), (t1, -0.01), (t0, -0.01))
            ]
            poly("Ospedale stair " + name, corners, z, h, mat)

        panel("side lights", -0.41, 0.41, 4.12, 3.36, 0.064, "glass")
        for t in (-0.405, 0, 0.405):
            panel("side frames", t - 0.013, t + 0.013, 4.12, 3.36, 0.096, "trim")
        for i in range(6):
            panel(
                "side transoms", -0.415, 0.415, 4.10 + 0.672 * i, 0.048, 0.098, "trim"
            )
        for i in range(4):
            panel("guard returns", -0.46, 0.46, 4.24 + i * 0.21, 0.043, 0.17, "metal")
    _lights("Ospedale stair lower glazing", 0, 10.89, "S", 1.26, 3.88, 1.35, 5)
    _lights("Ospedale stair upper glazing", 0, 10.89, "S", 4.12, 4.66, 3.36, 5, 5)
    for i in range(4):
        box(
            "Ospedale stair rail",
            0,
            10.58,
            4.24 + i * 0.21,
            4.92,
            0.056,
            0.044,
            "metal",
        )
    for x in (-2.38, 0, 2.38):
        box("Ospedale stair rail uprights", x, 10.58, 4.10, 0.05, 0.054, 0.78, "metal")
    box("Ospedale stair rail sill", 0, 10.71, 3.99, 5.02, 0.42, 0.13, "trim")
