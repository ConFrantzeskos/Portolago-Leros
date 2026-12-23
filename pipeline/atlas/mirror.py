"""Monte Patella, Leros. Surviving listening wall and sunken observer paths.

Alberghini Maltoni, 'La rete d’allarme antiaereo dell’isola di Leros',
section 'Il Muro d’Ascolto', gives three 120° sectors, about 18 m across
and 2.30 m above grade. Local profiles, access and depth are estimates.
The underside is a display cut through the site at the trench floors.
"""

from math import cos, radians, sin

import forms as f

GRADE = 1.36
OFFSET = 10.30
SECTORS = (("North", 0), ("South east", -120), ("South west", 120))


def sweep(label, centre, start, stop, profile, material, steps=96):
    """Sweep a counterclockwise (radius, height) section around a vertical axis."""
    x, y = centre
    count = len(profile)
    verts = [
        (x + r * cos(a), y + r * sin(a), z)
        for i in range(steps + 1)
        for a in (radians(start + (stop - start) * i / steps),)
        for r, z in profile
    ]
    faces = [tuple(range(count)), tuple(reversed(range(steps * count, len(verts))))]
    for i in range(steps):
        for j in range(count):
            a = i * count + j
            b = i * count + (j + 1) % count
            faces.append((a, a + count, b + count, b))
    f.emit(label, verts, faces, material)


def build():
    # Each scoop faces away from the hub and has its own centre of curvature.
    # Carry the deck from one back wall to the next across the open passages.
    deck = []
    for name, angle in SECTORS:
        centre = (-OFFSET * sin(radians(angle)), OFFSET * cos(radians(angle)))
        start, stop = angle - 150, angle - 30
        deck.extend(f.arc(*centre, 6.32, start, stop, 96))

        def section(part, profile, colour):
            sweep(name + " • " + part, centre, start, stop, profile, colour)

        # In section the foot and head project in front of the reflecting face.
        # The curve is a visual fit. No assumption about optical performance.
        heights = [2.30 * i / 32 for i in range(33)]
        face = [(6.34 - 0.15 * (h - 0.93) ** 2, GRADE + h) for h in heights]
        section(
            "Reflector",
            [face[0], (6.69, GRADE), (6.69, GRADE + 2.30)] + face[:0:-1],
            "stone",
        )
        section(
            "Walk and bevel",
            [(4.62, 0), (6.32, 0), (6.32, GRADE), (5.06, GRADE), (4.62, GRADE - 0.32)],
            "roof",
        )
        section(
            "Trench floor",
            [(3.72, 0), (4.62, 0), (4.62, 0.11), (3.72, 0.11)],
            "stone",
        )
        section(
            "Outer retaining wall",
            [
                (3.47, 0),
                (3.72, 0),
                (3.72, GRADE - 0.06),
                (3.69, GRADE),
                (3.62, GRADE + 0.035),
                (3.53, GRADE + 0.035),
                (3.47, GRADE - 0.025),
            ],
            "stone",
        )
    f.poly("Passages behind the walls", deck, 0, GRADE, "paving")

    # Six risers lead through the break in the central parapet. The surviving
    # recess is left empty. Its former equipment is outside this study.
    top = GRADE + 1.08
    floor = f.arc(0, 0, 2.20, -74, 254, 192)
    f.poly("Raised circular floor", floor, GRADE, top - GRADE, "stone")
    sweep(
        "Central parapet",
        (0, 0),
        -74,
        254,
        [(1.88, top), (2.20, top), (2.20, top + 0.86), (1.88, top + 0.86)],
        "paving",
        192,
    )
    for i in range(6):
        f.box(
            "Access stair",
            0,
            floor[0][1] - (5.5 - i) * 0.29,
            GRADE,
            1.00,
            0.29,
            (i + 1) * 0.18,
            "roof",
        )

    # The extent of the low bench and the lengths of the partitions are
    # inferred from oblique views. Keep the routes behind the mirrors open.
    sweep(
        "Bench beside the stair",
        (0, 0),
        -142,
        -106,
        [(2.20, GRADE), (2.68, GRADE), (2.68, GRADE + 0.49), (2.20, GRADE + 0.49)],
        "roof",
        24,
    )
    for _, angle in SECTORS:
        a = radians(angle)
        offset = -0.86 if angle == 0 else 0
        ends = [
            (r * sin(a) + offset * cos(a), -r * cos(a) + offset * sin(a))
            for r in (3.36, 7.94)
        ]
        f.wall("Passage partitions", *ends, GRADE, 0.35, 1.93, "paving")
