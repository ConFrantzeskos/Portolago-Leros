"""Malachieio kindergarten, Agia Marina. Front study from views 16 and 69
(the same exposure) and Exploring Greece 52923, photograph 42542.

Local metres, x along the street, y inward from the front edge of the
portico, z up from the paved court. The default width and depth follow
Microsoft 1765. The flight projects into the court. Heights, recesses,
column pitch, joinery and colours are estimates. Returns and roof are
plain masses. The fence and gate on the street are outside this study.
"""

import forms as f
from door import rim

FLOOR = 1.28
SOFFIT = 5.60


def _column(x, side):
    y = side / 2
    f.box("Square shafts", x, y, FLOOR, side, side, SOFFIT - FLOOR - 0.21, "trim")
    for z, h, extra, colour in (
        (-0.21, 0.042, 0.028, "plaster"),
        (-0.168, 0.060, 0.066, "trim"),
        (-0.108, 0.046, 0.130, "plaster"),
        (-0.062, 0.062, 0.190, "trim"),
    ):
        f.box(
            "Stepped capitals", x, y, SOFFIT + z, side + extra, side + extra, h, colour
        )


def _flight(width):
    # Eight risers. The top tread broadens into the portico landing.
    for i in range(8):
        front = -2.70 + i * 0.32
        run = 0.32 if i < 7 else -front
        z = (i + 1) * FLOOR / 8
        f.box("Stair risers", 0, front + run / 2, 0, width, run, z - 0.046, "stone")
        f.box(
            "Tread nosings",
            0,
            front + run / 2 - 0.018,
            z - 0.046,
            width + 0.054,
            run + 0.036,
            0.046,
            "paving",
        )


def _window(x, y, w):
    z, h = FLOOR + 0.90, 2.47
    f.box("Window glass", x, y + 0.215, z, w, 0.076, h, "glass")
    rim("Dark casements", x, y + 0.150, z, w, h, 0.076, 0.096, "shadow")
    f.box("Meeting stiles", x, y + 0.137, z, 0.062, 0.082, h, "shadow")
    for i in range(1, 6):
        f.box("Glazing bars", x, y + 0.138, z + i * h / 6, w, 0.078, 0.044, "shadow")
    rim(
        "White architraves",
        x,
        y - 0.031,
        z - 0.135,
        w + 0.316,
        h + 0.300,
        0.158,
        0.085,
        "trim",
    )
    f.box("Sills", x, y - 0.043, z - 0.082, w + 0.438, 0.254, 0.082, "trim")


def _entrance(y, w):
    # A recessed double door beneath a transom and a deep, stepped lintel.
    z, h = FLOOR, 3.18
    f.box("Red entrance", 0, y + 0.213, z, w, 0.085, h, "tile")
    rim("Door frame", 0, y + 0.146, z, w, h, 0.090, 0.116, "wood")
    f.box("Door stile", 0, y + 0.126, z, 0.062, 0.086, h, "wood")
    f.box("Transom", 0, y + 0.113, z + 2.47, w, 0.118, 0.106, "wood")
    for sign in (-1, 1):
        u = sign * w / 4
        f.box("Overlights", u, y + 0.151, z + 2.58, w / 2 - 0.121, 0.051, 0.51, "glass")
        for sill, height in ((0.17, 0.61), (0.89, 1.46)):
            rim(
                "Door panels",
                u,
                y + 0.130,
                z + sill,
                w / 2 - 0.255,
                height,
                0.043,
                0.091,
                "wood",
            )
        f.box(
            "Door pulls",
            sign * 0.110,
            y + 0.068,
            z + 1.04,
            0.035,
            0.081,
            0.204,
            "ochre",
        )
        for offset, breadth, projection in (
            (0.0, 0.095, 0.13),
            (0.095, 0.162, 0.095),
            (0.257, 0.062, 0.153),
        ):
            x = sign * (w / 2 + offset + breadth / 2)
            f.box(
                "Stone jambs", x, y - projection / 2, z, breadth, projection, h, "stone"
            )
        x = sign * (w / 2 + 0.158)
        f.box("Portal feet", x, y - 0.088, z, 0.394, 0.194, 0.31, "stone")
        f.box(
            "Portal capitals", x, y - 0.101, z + h - 0.15, 0.412, 0.236, 0.15, "stone"
        )
    for extra, projection, rise in (
        (0.71, 0.145, 0.13),
        (0.83, 0.216, 0.064),
        (0.67, 0.132, 0.248),
        (0.79, 0.185, 0.076),
        (0.91, 0.254, 0.075),
    ):
        f.box(
            "Carved lintel",
            0,
            y - projection / 2,
            z + h,
            w + extra,
            projection,
            rise,
            "stone",
        )
        h += rise


def _facade(width, y, pitch):
    # The front wall has deep openings. The red dado stops at the jambs.
    edge = -width / 2
    for i in (-4, -2, 0, 2, 4):
        x = i * pitch
        w = 1.64 if i == 0 else 1.36
        start = x - w / 2
        span = start - edge
        f.box(
            "Piers",
            edge + span / 2,
            y + 0.16,
            FLOOR,
            span,
            0.32,
            SOFFIT - FLOOR,
            "ochre",
        )
        head = FLOOR + (3.18 if i == 0 else 3.37)
        f.box("Spandrels", x, y + 0.16, head, w, 0.32, SOFFIT - head, "ochre")
        if i:
            f.box("Window aprons", x, y + 0.16, FLOOR, w, 0.32, 0.90, "ochre")
            _window(x, y, w)
        else:
            _entrance(y, w)
        edge = x + w / 2
    f.box(
        "Piers",
        (edge + width / 2) / 2,
        y + 0.16,
        FLOOR,
        width / 2 - edge,
        0.32,
        SOFFIT - FLOOR,
        "ochre",
    )
    for sign in (-1, 1):
        length = width / 2 - 1.15
        f.box(
            "Painted dado",
            sign * (1.15 + length / 2),
            y - 0.010,
            FLOOR,
            length,
            0.027,
            0.776,
            "terracotta",
        )


def build(width=25.72, depth=16.52):
    """Build the full footprint from the front of the square columns to the rear wall."""
    side = 0.56
    pitch = (width - side - 0.24) / 10
    recess = 2.82
    f.box("Raised plinth", 0, depth / 2, 0, width, depth, FLOOR - 0.076, "terracotta")
    f.box("Gallery floor", 0, depth / 2, FLOOR - 0.076, width, depth, 0.076, "paving")
    _flight(2 * pitch - side - 0.12)
    for i in range(1, 6):
        for sign in (-1, 1):
            _column(sign * i * pitch, side)
    _facade(width, recess, pitch)
    back = recess + 0.32
    f.box(
        "School block",
        0,
        (depth + back) / 2,
        FLOOR,
        width,
        depth - back,
        SOFFIT - FLOOR,
        "ochre",
    )
    # Continuous ochre beam, thin coral stripe and stepped pale cornice.
    z = SOFFIT
    for name, overhang, height, colour in (
        ("Architrave", 0.000, 0.584, "ochre"),
        ("Lower fillet", 0.035, 0.045, "trim"),
        ("Coral band", 0.021, 0.121, "terracotta"),
        ("Upper fillet", 0.049, 0.046, "trim"),
        ("Crown", 0.087, 0.068, "plaster"),
        ("Coping", 0.142, 0.092, "trim"),
        ("Roof deck", 0.000, 0.044, "roof"),
    ):
        f.box(
            name,
            0,
            depth / 2,
            z,
            width + 2 * overhang,
            depth + 2 * overhang,
            height,
            colour,
        )
        z += height
