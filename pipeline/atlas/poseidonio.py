"""The sailors' barracks as photographed, separate from the earlier proposal.

Views 40–43. X follows the long sea front. Window groups and pointed hoods
follow the photograph, dimensions are nominal. The far end repeats the near
one. Depth, rooftop setbacks and the plain rear closure are diagrammatic.
"""

from math import cos, sin, pi
from rossetti import Face
import forms as f

WING = [(-4.1, 1), (0, 3), (4.1, 1)]
CENTRE = [(i * 2.48, 1 if i else 2) for i in range(-4, 5)]
LANTERN = [(-4.03, 3), (0, 1), (4.03, 3)]


def pointed(x, spring, r):
    """Symmetrical pointed hood, with the two arcs meeting at the point."""
    left = [
        (
            x - r * (-0.36 + 1.36 * cos(t * pi / 26)),
            spring + 1.42 * r * sin(t * pi / 26),
        )
        for t in range(11)
    ]
    return (
        left + [(x, spring + 1.385 * r)] + [(2 * x - u, z) for u, z in reversed(left)]
    )


def opening(face, x, sill, spring, r, door=False):
    box, relief = face.box, face.relief
    # The opening is recessed through the face skin to a set-back backing wall.
    crown = f.arc(x, spring, r, 0, 180, 32)
    outline = [(x + r, sill)] + crown + [(x - r, sill)]
    relief("Shadow at reveals", outline, 0.182, 0.065, "shadow")
    relief(
        "Windows" if not door else "Doors",
        [(x + r - 0.035, sill)]
        + f.arc(x, spring, r - 0.035, 0, 180, 28)
        + [(x - r + 0.035, sill)],
        0.155,
        0.03,
        "glass" if not door else "metal",
    )
    for side in (-1, 1):
        quad = f.arc(0, spring, r, 0, 90, 16)
        relief(
            "Arch haunches",
            [(x + side * u, v) for u, v in quad]
            + [(x, spring + r + 0.02), (x + side * r, spring + r + 0.02)],
            0,
            0.21,
            "trim",
        )
        box(
            "Reveals",
            x + side * (r + 0.043),
            -0.025,
            sill,
            0.086,
            0.069,
            spring - sill,
            "trim",
        )
        box(
            "Imposts",
            x + side * (r + 0.07),
            -0.055,
            spring - 0.05,
            0.148,
            0.11,
            0.07,
            "roof",
        )
    relief(
        "Round intrados",
        f.arc(x, spring, r, 0, 180, 36) + f.arc(x, spring, r + 0.086, 180, 0, 36),
        -0.073,
        0.084,
        "trim",
    )
    radius = r + (0.185 if r < 0.5 else 0.36)
    relief(
        "Ochre tympana",
        pointed(x, spring, radius) + f.arc(x, spring, r + 0.086, 0, 180, 36),
        -0.046,
        0.055,
        "ochre",
    )
    relief(
        "Pointed hood moulds",
        pointed(x, spring, radius + 0.035) + pointed(x, spring, radius)[::-1],
        -0.075,
        0.082,
        "plaster",
    )
    box("Transoms", x, 0.12, spring - 0.049, 2 * r, 0.056, 0.055, "shadow")
    box("Meeting rails", x, 0.113, sill, 0.035, 0.048, spring - sill, "shadow")
    if door:
        for side in (-1, 1):
            for row in range(4):
                h = (spring - sill) / 4
                box(
                    "Panel margins",
                    x + side * r / 2,
                    0.113,
                    sill + row * h + 0.06,
                    r - 0.13,
                    0.073,
                    h - 0.116,
                    "shadow",
                )
                box(
                    "Door panels",
                    x + side * r / 2,
                    0.076,
                    sill + row * h + 0.095,
                    r - 0.197,
                    0.019,
                    h - 0.19,
                    "metal",
                )
        for t in range(1, 8):
            a = t * pi / 8
            u, v = cos(a), sin(a)
            relief(
                "Fan bars",
                [
                    (x + q * u - p * v, spring + q * v + p * u)
                    for q, p in [(0, -0.015), (r, -0.015), (r, 0.015), (0, 0.015)]
                ],
                0.092,
                0.035,
                "shadow",
            )
    else:
        for i in (1, 2, 3):
            box(
                "Glazing bars",
                x,
                0.12,
                sill + i * (spring - sill) / 4,
                2 * r,
                0.05,
                0.029,
                "shadow",
            )


def bays(face, width, groups, level, door_radius=None, end_sign=0):
    base, sill, spring, head = [
        (0, 1.18, 3.14, 4.89),
        (4.89, 5.76, 7.66, 10.1),
        (10.1, 10.14, 11.34, 12.33),
    ][level]
    box = face.box
    gaps = []
    pitch = 1.216
    for centre, count in groups:
        door = door_radius is not None and centre == 0
        r = door_radius if door else (0.34 if level == 2 else 0.385)
        bottom = 0.61 if door else sill
        rise = (2.80 if r > 0.85 else 3.19) if door else spring
        for j in range(count):
            x = centre + (j - (count - 1) / 2) * pitch
            gaps.append((x - r, x + r, bottom, rise + r + 0.02))
            opening(face, x, bottom, rise, r, door)
        if not door:
            box(
                "Continuous sills",
                centre,
                -0.067,
                bottom - 0.095,
                2 * r + 0.32 + (count - 1) * pitch,
                0.19,
                0.11,
                "ochre",
            )
        else:
            for i in range(4):
                box(
                    "Entrance steps",
                    0,
                    -0.16 - 0.31 * i,
                    0,
                    2 * r + 0.6 + 0.17 * i,
                    0.32,
                    (4 - i) * 0.1525,
                    "paving",
                )
    # Stop the end wall against the back edge of the 210 mm sea-front
    # skin. Two skins taken to the corner would overlap on both faces.
    cursor = -width / 2 + (0.21 if end_sign > 0 else 0)
    stop = width / 2 - (0.21 if end_sign < 0 else 0)
    for left, u, b, t in gaps + [(stop, stop, 0, 0)]:
        assert left > cursor
        box(
            "Walling",
            (left + cursor) / 2,
            0.105,
            base,
            left - cursor,
            0.21,
            head - base,
            "trim",
        )
        if u > left:
            box(
                "Under windows",
                (left + u) / 2,
                0.105,
                base,
                u - left,
                0.21,
                b - base,
                "trim",
            )
            box("Lintels", (left + u) / 2, 0.105, t, u - left, 0.21, head - t, "trim")
        cursor = u
    if level == 0:
        for i in range(1, 8):
            h = 0.87 + i * 0.49
            cursor = -width / 2
            for left, u, b, t in gaps + [(width / 2, width / 2, 0, 0)]:
                if left != u and not b <= h <= t + 0.46:
                    continue
                a = cursor + 0.06 if cursor != -width / 2 else cursor
                end = left - 0.06 if left != u else left
                if end > a:
                    box(
                        "Ashlar lines",
                        (end + a) / 2,
                        -0.006,
                        h,
                        end - a,
                        0.015,
                        0.021,
                        "ochre",
                    )
                cursor = u
        margin = door_radius + 0.23 if door_radius else 0
        for sign in [-1, 1]:
            for z, height, depth, mat in [
                (0, 0.82, 0.065, "stone"),
                (0.82, 0.101, 0.11, "ochre"),
            ]:
                box(
                    "Plinth",
                    sign * (width / 2 + margin) / 2,
                    -depth / 2,
                    z,
                    width / 2 - margin,
                    depth,
                    height,
                    mat,
                )
        box("Belt course", 0, -0.066, 4.82, width + 0.12, 0.18, 0.112, "ochre")


def cornice(face, width, n):
    pitch = width / n
    for j in range(n):
        x = -width / 2 + (j + 0.5) * pitch
        r = pitch * 0.432
        face.relief(
            "Lombard band",
            pointed(x, 9.61, r + 0.043) + pointed(x, 9.61, r)[::-1],
            -0.10,
            0.107,
            "ochre",
        )
        face.box("Corbels", x - r - 0.018, -0.057, 9.49, 0.108, 0.123, 0.157, "plaster")
        face.box(
            "Corbel feet", x - r - 0.018, -0.062, 9.476, 0.084, 0.114, 0.052, "ochre"
        )
    face.box("Upper courses", 0, -0.042, 9.996, width + 0.13, 0.13, 0.104, "ochre")


def build():
    for s in (-1, 1):
        front = Face(s * 18.75, -8.25)
        end = Face(s * 25, 0, 1 if s > 0 else 2)
        f.box("End blocks", s * 18.645, 0.105, 0, 12.29, 16.29, 10.1, "trim")
        for level in (0, 1):
            bays(front, 12.5, WING, level)
        bays(end, 16.5, [(-4.95, 1), (0, 1), (4.95, 1)], 0, 0.696, end_sign=s)
        bays(end, 16.5, [(0, 2)], 1, end_sign=s)
        cornice(front, 12.5, 23)
        cornice(end, 16.5, 30)
        f.box("End cornices", s * 18.75, 0, 10.1, 12.83, 16.84, 0.114, "ochre")
    face = Face(0, -7.48)
    f.box("Main block", 0, 0.105, 0, 25, 14.75, 10.1, "trim")
    bays(face, 25, [(x, 1) for x, _ in CENTRE], 0, 1.054)
    bays(face, 25, CENTRE, 1)
    face.box("Frieze", 0, -0.047, 9.62, 25, 0.109, 0.48, "roof")
    face.box("String", 0, -0.062, 9.57, 25, 0.137, 0.105, "ochre")
    f.box("Main cornice", 0, 0, 10.1, 25, 15.23, 0.114, "ochre")
    f.box("Raised centre", 0, 0.105, 10.1, 13.8, 6.19, 2.23, "trim")
    bays(Face(0, -3.20), 13.8, LANTERN, 2)
    f.box("High coping", 0, 0, 12.33, 14.06, 6.69, 0.119, "ochre")
