"""The Mattantou house after conversion to offices, local metres, grade Z=0.

G. Dellas, Το Λακκί και τα Λέπιδα της Λέρου, pp. 875–77, fig. 10
https://www.academia.edu/61910973/Το_Λακκι_και_τα_Λεπιδα_της_Λερου
Street frontage and later finishes, September 2024
https://www.google.com/maps/@?api=1&map_action=pano&pano=Y0gRcHhp6ujaoyKc2fD5Vw&heading=159.8
MS45855 in data/island/microsoft/footprints.geojson supplies the plan bounds.
Microsoft Global ML Building Footprints, CDLA Permissive 2.0.
The stair enclosure extends beyond the mapped roof. Its depth and setback,
heights, distribution of shutters, and position of the low wing are inferred.
"""

from math import atan2, degrees
import forms as f
from gonia import _place


def _window(x, z):
    """One shuttered opening. Local outward normal points towards -Y."""
    f.box("Window recess", x, -0.031, z, 1.36, 0.088, 1.93, "shadow")
    for side in (-1, 1):
        f.box(
            "Plaster surrounds", x + side * 0.747, -0.070, z, 0.154, 0.157, 1.93, "trim"
        )
        mid = x + side * 0.329
        f.box("Timber leaves", mid, -0.084, z + 0.03, 0.637, 0.05, 1.87, "wood")
        for offset in (-0.273, 0.273):
            f.box(
                "Shutter stiles",
                mid + offset,
                -0.121,
                z + 0.03,
                0.069,
                0.043,
                1.87,
                "wood",
            )
        for j in range(17):
            f.box(
                "Louvres",
                mid,
                -0.115,
                z + 0.118 + j * 0.103,
                0.48,
                0.031,
                0.049,
                "wood",
            )
    f.box("Stone stools", x, -0.105, z - 0.111, 1.86, 0.24, 0.111, "trim")
    f.box("Lintels", x, -0.063, z + 1.93, 1.65, 0.149, 0.165, "trim")
    f.box("Hood mouldings", x, -0.11, z + 2.095, 1.89, 0.249, 0.073, "trim")


def _side(length, north=False, rear=False):
    for side in (-1, 1):
        x = side * (length / 2 - 0.32)
        f.box("Corner pilasters", x, -0.054, 1.09, 0.64, 0.124, 6.57, "trim")
        f.box(
            "Blue corner margins",
            x + side * 0.267,
            -0.129,
            1.09,
            0.108,
            0.055,
            6.57,
            "blue",
        )
        for dx in (-0.157, -0.057, 0.043, 0.143):
            f.box("Pilaster fillets", x + dx, -0.120, 1.27, 0.045, 0.046, 6.17, "trim")
        for z in (1.08, 4.17, 7.43):
            f.box("Pilaster caps", x, -0.098, z, 0.80, 0.219, 0.165, "trim")
    for bay in (-1, 0, 1):
        x = bay * length * 0.312
        if north and bay == 0:
            continue
        if not rear or bay > 0:
            f.light(x, -0.055, 0.29, 1.03, 0.43, 3)
            _window(x, 1.84)
        _window(x, 5.11)


def _stair():
    """Five wall planes below, with three doorway heads and a reduced upper stage."""
    y = 5.674
    for upper, half, nose, depth, z, top in (
        (False, 2.63, 0.96, 2.54, 0, 4.56),
        (True, 1.85, 0.76, 1.85, 4.56, 8.08),
    ):
        profile = [
            (-half, y),
            (-half, y + depth * 0.45),
            (-nose, y + depth),
            (nose, y + depth),
            (half, y + depth * 0.45),
            (half, y),
        ]
        f.poly("Polygonal stair enclosure", profile, z, top - z, "plaster")
        f.band("Stair fascia", profile, top - 0.23, 0.135, 0.17, "trim")
        f.band("Stair cornice", profile, top - 0.06, 0.265, 0.061, "trim")
        for i in (1, 2, 3):
            a, b = profile[i], profile[i + 1]
            angle = degrees(atan2(a[1] - b[1], a[0] - b[0]))
            with _place((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, angle):
                if upper:
                    f.light(0, 0, 4.99, 0.61, 2.57, 1)
                    continue
                f.box("Entrance steps", 0, -0.221, 0, 1.51, 0.47, 0.12, "stone")
                f.box("Door reveals", 0, -0.018, 0.12, 1.39, 0.06, 2.43, "shadow")
                for sign in (-1, 1):
                    x = sign * 0.326
                    f.box(
                        "Timber door leaves",
                        x,
                        -0.066,
                        0.12,
                        0.635,
                        0.058,
                        2.37,
                        "wood",
                    )
                    f.box("Door glazing", x, -0.101, 0.72, 0.502, 0.019, 1.64, "glass")
                    f.box("Door crossbars", x, -0.123, 1.88, 0.56, 0.05, 0.052, "wood")
                f.box("Stair fanlights", 0, -0.031, 2.88, 1.567, 0.079, 0.99, "glass")
                for x in (-0.766, 0, 0.766):
                    f.box(
                        "Timber mullions", x, -0.091, 2.88, 0.053, 0.061, 0.99, "wood"
                    )
                for zz in (2.88, 3.337, 3.81):
                    f.box("Timber rails", 0, -0.098, zz, 1.57, 0.056, 0.06, "wood")


def build():
    """MS45855. Positive local Y points towards the road."""
    with _place(2410.583, -3928.769, -23.187):
        a, b = 7.332, 5.674
        f.box("Raised basement", 0, 0, 0, 2 * a + 0.11, 2 * b + 0.11, 1.08, "stone")
        f.box("Two-storey house", 0, 0, 1.08, 2 * a, 2 * b, 6.89, "plaster")
        for z, h, d, m in (
            (0.92, 0.16, 0.12, "trim"),
            (4.11, 0.105, 0.107, "trim"),
            (4.215, 0.162, 0.155, "blue"),
            (4.377, 0.079, 0.19, "trim"),
            (7.60, 0.123, 0.103, "trim"),
            (7.723, 0.122, 0.152, "blue"),
            (7.845, 0.145, 0.21, "trim"),
        ):
            f.box("String courses", 0, 0, z, 2 * (a + d), 2 * (b + d), h, m)
        ring = [(-a, -b), (a, -b), (a, b), (-a, b), (-a, -b)]
        f.box("Flat roof", 0, 0, 7.99, 2 * a, 2 * b, 0.039, "roof")
        f.band("Roof parapet", ring, 7.99, 0.21, 0.428, "plaster")
        f.band("Coping", ring, 8.418, 0.29, 0.082, "trim")
        with _place(0, b, 180):
            _side(2 * a, north=True)
        for sign in (-1, 1):
            with _place(a * sign, 0, 90 * sign):
                _side(2 * b)
        with _place(0, -b, 0):
            _side(2 * a, rear=True)
        _stair()
        # The L-shaped footprint permits a low extension at the southwest.
        f.box("Low rear wing", -2.32, -7.59, 0, 10.024, 4.02, 4.09, "plaster")
        f.box("Rear wing cornice", -2.32, -7.59, 4.09, 10.263, 4.23, 0.14, "trim")
        f.box("Lower roof", -2.32, -7.59, 4.23, 10.024, 4.02, 0.05, "roof")
