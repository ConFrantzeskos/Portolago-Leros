"""The west waterfront and the old ice plant, in the local metre grid, Z=0 at grade.

MS34099, MS5617 and MS32897 approximate the outside limits of the roofs. See
data/island/microsoft/footprints.geojson, Microsoft Global ML Building
Footprints (CDLA Permissive 2.0). No heights or door positions in the data.
AIAL on reuse of the house next to the workshop as the postwar customs office:
https://www.aial.gr/ledilizia-militare-a-leros/
Street frontage of MS34099, September 2024:
https://www.google.com/maps/@?api=1&map_action=pano&pano=WKye4DfrT0cxZgdCFEPTKQ&heading=319
For MS5617 see the guesthouse photographs, especially the four-arch front:
https://atheatileros.com/ksenonas-axiomatikon-casa-rossa
https://www.aial.gr/wp-content/uploads/2022/11/9_base.navale.gonia_.1912.jpg
The models show later appearances. The sections, depths of projections,
rear panels and joinery details are interpretations. Heights are estimated.
"""

from contextlib import contextmanager
from math import cos, sin, radians
import forms as f


@contextmanager
def _place(x, y, angle):
    """Transform only the geometry added by this call, including shared keys."""
    before = {key: len(v) for key, (v, _) in f.parts.items()}
    yield
    a = radians(angle)
    c, s = cos(a), sin(a)
    for key, (verts, _) in f.parts.items():
        start = before.get(key, 0)
        verts[start:] = [
            (x + c * u - s * v, y + s * u + c * v, z) for u, v, z in verts[start:]
        ]


def _section(name, profile, y, depth, mat):
    n = len(profile)
    vs = [(x, v, z) for v in (y, y + depth) for x, z in profile]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i + n, j + n, j))
    f.emit(name, vs, faces, mat)


def _case(x, y, z, w, h, door=False):
    # Flat ochre architraves, with a slightly projecting stool.
    f.box("Deep reveals", x, y - 0.018, z, w + 0.07, 0.072, h, "shadow")
    for k in (-1, 1):
        f.box(
            "Ochre architraves",
            x + k * (w / 2 + 0.092),
            y - 0.084,
            z,
            0.184,
            0.18,
            h,
            "ochre",
        )
        f.box("Fillets", x + k * (w / 2 + 0.158), y - 0.185, z, 0.032, 0.04, h, "stone")
    f.box("Ochre lintels", x, y - 0.086, z + h, w + 0.372, 0.20, 0.18, "ochre")
    f.box("Hood moulds", x, y - 0.12, z + h + 0.18, w + 0.56, 0.27, 0.073, "stone")
    if not door:
        f.box("Stone stools", x, y - 0.135, z - 0.112, w + 0.54, 0.29, 0.112, "stone")
    for s in (-1, 1):
        mid = x + s * w / 4
        f.box(
            "Blue leaves",
            mid,
            y - 0.069,
            z + 0.02,
            w / 2 - 0.024,
            0.044,
            h - 0.04,
            "blue",
        )
        for d in (-1, 1):
            f.box(
                "Stiles",
                mid + d * (w / 4 - 0.05),
                y - 0.112,
                z + 0.02,
                0.069,
                0.046,
                h - 0.04,
                "blue",
            )
        for level in (0.035, h / 2, h - 0.095):
            f.box("Rails", mid, y - 0.115, z + level, w / 2 - 0.08, 0.05, 0.078, "blue")
        if door:
            for row in (0, 1):
                base = z + row * h / 2 + 0.15
                if z > 2:
                    f.box(
                        "French door lights",
                        mid,
                        y - 0.095,
                        base,
                        w / 2 - 0.184,
                        0.008,
                        h / 2 - 0.19,
                        "glass",
                    )
                    f.box(
                        "French door glazing bars",
                        mid,
                        y - 0.112,
                        base + h / 4 - 0.11,
                        w / 2 - 0.184,
                        0.03,
                        0.042,
                        "blue",
                    )
                else:
                    f.box(
                        "Panel rebates",
                        mid,
                        y - 0.097,
                        base,
                        w / 2 - 0.205,
                        0.02,
                        h / 2 - 0.228,
                        "metal",
                    )
                    f.box(
                        "Raised panels",
                        mid,
                        y - 0.12,
                        base + 0.039,
                        w / 2 - 0.28,
                        0.038,
                        h / 2 - 0.306,
                        "blue",
                    )
        else:
            for i in range(19):
                f.box(
                    "Shutter louvres",
                    mid,
                    y - 0.107,
                    z + 0.125 + i * (h - 0.31) / 18,
                    w / 2 - 0.171,
                    0.03,
                    0.042,
                    "blue",
                )


def customs():
    """Western customs office. Atlas 23 is a different building to the east."""
    with _place(2272.659, -4068.959, 23.73):
        w, d = 12.294, 12.804
        y = -d / 2
        f.box("Two-storey house", 0, 0, 0, w, d, 6.86, "trim")
        f.box("Masonry plinth", 0, 0, 0, w + 0.10, d + 0.10, 0.57, "stone")
        for z, depth, h, mat in [
            (0.57, 0.096, 0.092, "roof"),
            (3.27, 0.10, 0.086, "stone"),
            (3.356, 0.14, 0.146, "ochre"),
            (3.502, 0.195, 0.061, "trim"),
            (6.47, 0.07, 0.072, "ochre"),
            (6.542, 0.12, 0.086, "stone"),
            (6.628, 0.19, 0.152, "ochre"),
            (6.78, 0.244, 0.095, "trim"),
        ]:
            f.box(
                "String courses" if z < 6 else "Crowning cornice",
                0,
                0,
                z,
                w + depth * 2,
                d + depth * 2,
                h,
                mat,
            )
        f.box("Concealed roof", 0, 0, 6.875, w, d, 0.028, "roof")
        ring = [(-w / 2, y), (w / 2, y), (w / 2, -y), (-w / 2, -y), (-w / 2, y)]
        f.band("Solid parapet", ring, 6.875, 0.20, 0.40, "trim")
        f.band("Parapet coping", ring, 7.275, 0.274, 0.065, "stone")
        for sign in (-1, 1):
            for z in (1.00, 4.35):
                _case(sign * 3.78, y, z, 1.54, 1.76)
        _case(0, y, 0.19, 1.78, 2.56, True)
        _case(0, y, 3.575, 1.63, 2.552, True)
        f.box("Doorstep", 0, y - 0.235, 0, 2.45, 0.47, 0.19, "stone")
        f.box("Balcony slab", 0, y - 0.66, 3.385, 3.43, 1.36, 0.19, "stone")
        f.box("Slab edge", 0, y - 1.344, 3.465, 3.48, 0.042, 0.11, "trim")
        for sign in (-1, 1):
            x = sign * 1.24
            for i in range(5):
                length = 0.31 + 0.83 * (i / 4) ** 1.75
                f.box(
                    "Paired brackets",
                    x,
                    y - length / 2,
                    2.765 + i * 0.124,
                    0.233,
                    length,
                    0.124,
                    "ochre",
                )
        rails = [(-1.613, y), (-1.613, y - 1.262), (1.613, y - 1.262), (1.613, y)]
        for h in (3.655, 4.401, 4.516):
            f.band("Blue balcony rails", rails, h, 0.042, 0.041, "blue")
        for sign in (-1, 1):
            for i in range(5):
                f.box(
                    "Side uprights",
                    sign * 1.613,
                    y - 1.262 + i * 0.303,
                    3.575,
                    0.043,
                    0.043,
                    0.95,
                    "blue",
                )
            for i in range(3):
                f.box(
                    "Front uprights",
                    sign * (1.264 + 0.117 * i),
                    y - 1.262,
                    3.68,
                    0.033,
                    0.035,
                    0.724,
                    "blue",
                )
        arch = f.arc(0, 3.685, 1.19, 0, 180, 36) + f.arc(0, 3.685, 1.148, 180, 0, 36)
        _section(
            "Curved rail",
            [(x, 3.685 + (z - 3.685) * 0.59) for x, z in arch],
            y - 1.285,
            0.046,
            "blue",
        )


def _light(x, y, z, w, h, glazed=False):
    f.box("White frames", x, y - 0.045, z - 0.09, w + 0.205, 0.128, h + 0.18, "trim")
    f.box(
        "Door glazing" if glazed else "Grey-blue shutters",
        x,
        y - 0.125,
        z,
        w,
        0.056,
        h,
        "glass" if glazed else "blue",
    )
    if glazed:
        for i in (0.27, 0.55, 0.83):
            f.box("Glazing bars", x, y - 0.17, z + i * h, w, 0.048, 0.044, "trim")
        f.box("Centre stile", x, y - 0.171, z, 0.056, 0.052, h, "trim")
    else:
        for i in range(15):
            f.box(
                "Louvre boards",
                x,
                y - 0.158,
                z + 0.062 + i * (h - 0.16) / 14,
                w - 0.05,
                0.031,
                0.051,
                "blue",
            )


def casa_rossa():
    """Guesthouse, late appearance. The seaward arcade faces south-east."""
    with _place(2218.985, -4105.149, 39.45):
        # The cross-shaped roof narrows to 14.68 m across the seaward stem.
        # Deduct the front loggia from the stem to leave a genuine void.
        front = -12.225
        back = front + 2.86
        plan = [
            (-9.83, 12.54),
            (-9.83, 4.68),
            (-12.57, 4.68),
            (-12.57, -5.05),
            (-6.315, -5.05),
            (-6.315, back),
            (8.365, back),
            (8.365, -4.92),
            (14.405, -4.92),
            (14.405, 4.98),
            (5.95, 4.98),
            (5.95, 12.54),
        ]
        contour = plan + plan[:1]
        f.poly("Guesthouse", plan, 0, 6.93, "stone")
        f.poly("Shallow roof", plan, 6.93, 0.07, "roof")
        for z, t, h, mat in [
            (0, 0.083, 0.39, "roof"),
            (3.39, 0.117, 0.087, "trim"),
            (6.75, 0.23, 0.114, "trim"),
            (6.864, 0.27, 0.084, "plaster"),
            (6.948, 0.19, 0.54, "blue"),
            (7.488, 0.26, 0.068, "trim"),
        ]:
            f.band("Guesthouse courses", contour, z, t, h, mat)
        mid, span = 1.025, 14.68
        for x in (-9.42, 10.14, 12.64):
            y = -5.05 if x < 0 else -4.92
            _light(x, y, 0.91, 1.12, 1.46, True)
            _light(x, y, 4.51, 1.075, 1.36)
        for i in range(4):
            x = mid + (i - 1.5) * 3.136
            _light(
                x, back, 3.81 if i < 2 else 4.51, 1.08, 2.06 if i < 2 else 1.36, i < 2
            )
            _light(x, back, 0.37, 1.42, 2.27, True)
        f.box(
            "Verandah pavement",
            mid,
            (front + back) / 2,
            0,
            span,
            back - front,
            0.26,
            "roof",
        )
        f.box(
            "Loggia deck",
            mid,
            (front + back) / 2,
            3.24,
            span + 0.118,
            back - front + 0.092,
            0.20,
            "trim",
        )
        # Segmental heads over four bays with one open return at either end.
        step = (span - 0.72) / 4
        for i in range(5):
            x = mid + (i - 2) * step
            f.box("Arcade piers", x, front + 0.34, 0.26, 0.72, 0.68, 1.88, "stone")
            f.box("Pier bases", x, front + 0.34, 0.26, 0.81, 0.77, 0.19, "plaster")
            f.box("Pier imposts", x, front + 0.34, 2.045, 0.83, 0.80, 0.095, "trim")

        def arch(x, half):
            top = [
                (u, 2.14 + z * 0.84 / half) for u, z in f.arc(x, 0, half, 180, 0, 28)
            ]
            return top + [(x + half, 3.24), (x - half, 3.24)]

        for i in range(4):
            x = mid + (i - 1.5) * step
            profile = arch(x, (step - 0.72) / 2)
            # Include the two half-pier widths above the spring line.
            _section("Four harbour arches", profile, front, 0.68, "stone")
        for i in range(5):
            x = mid + (i - 2) * step
            f.box("Spandrel piers", x, front + 0.34, 2.14, 0.72, 0.68, 1.10, "stone")
        # An arch in the left-hand return is visible in the early postcard.
        # Mirror it in the right return, where the views are inconclusive.
        for sign in (-1, 1):
            x = mid + sign * (span / 2 - 0.36)
            profile = arch((front + 0.68 + back) / 2, (back - front - 0.68) / 2)
            n = len(profile)
            verts = [(x - t, y, z) for t in (-0.36, 0.36) for y, z in profile]
            faces = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
            faces.extend((j, j + n, (j + 1) % n + n, (j + 1) % n) for j in range(n))
            f.emit("Arched returns", verts, faces, "stone")
        rail = [
            (-6.03, back),
            (-6.03, front + 0.25),
            (8.08, front + 0.25),
            (8.08, back),
        ]
        for z, h in [(3.44, 0.104), (4.13, 0.095)]:
            f.band("Balustrade", rail, z, 0.238, h, "trim")
        for a, b in zip(rail, rail[1:]):
            n = 48 if a[1] == b[1] else 9
            for i in range(n):
                u = i / n
                x, y = (v + u * (w - v) for v, w in zip(a, b))
                if i % 12 == 0:
                    f.box("Balustrade posts", x, y, 3.44, 0.224, 0.227, 0.79, "trim")
                else:
                    for z, r, h in [
                        (3.54, 0.058, 0.235),
                        (3.775, 0.039, 0.247),
                        (4.022, 0.065, 0.111),
                    ]:
                        f.poly(
                            "Balusters", f.arc(x, y, r, 0, 360, 10)[:-1], z, h, "trim"
                        )


def _balcony_rail(path, base):
    """Slender dark balusters under a continuous handrail."""
    for z in (0.093, 0.91):
        f.band("Balcony rails", path, base + z, 0.044, 0.047, "metal")
    for (a, b), (c, d) in zip(path, path[1:]):
        n = max(1, round((abs(a - c) + abs(b - d)) / 0.135))
        for i in range(n):
            t = i / n
            size = 0.046 if i % 12 == 0 else 0.022
            f.box(
                "Balcony bars",
                a + (c - a) * t,
                b + (d - b) * t,
                base,
                size,
                size,
                0.935,
                "metal",
            )
    f.box("End posts", *path[-1], base, 0.046, 0.046, 0.935, "metal")


def _room_window(x, y, z, w, h, west=False):
    """Two pale leaves. Windows on the narrow south end face the harbour."""

    def strip(name, t, offset, b, width, height, material):
        if west:
            f.box(name, x - offset, y - t, b, 0.048, width, height, material)
        else:
            f.box(name, x + t, y - offset, b, width, 0.048, height, material)

    strip("Window reveals", 0, 0.012, z, w + 0.075, h + 0.038, "shadow")
    strip("Balcony windows", 0, 0.046, z + 0.034, w, h - 0.034, "glass")
    for i in (-1, 0, 1):
        strip("Pale grey frames", i * (w - 0.062) / 2, 0.087, z, 0.062, h, "blue")
    for a in (0, h - 0.069):
        strip("Pale grey frames", 0, 0.092, z + a, w, 0.069, "blue")


def ice_factory():
    """MS32897, Isidoreio home, later appearance of the former ice works.

    Diocesan institutional history and the 1975, 1977 and 2010 photographs:
    https://im-leka.gr/nea-anakoinoseis/isidoreio-ekklisiastiko-girokomeio-lerou-1960-2010-peninta-xronia-prosforas/
    https://atheatileros.com/to-palio-italiko-pagopoieio
    https://www.google.com/maps/@?api=1&map_action=pano&pano=NeTIWu2qHoAiAVRRwgQzJg&heading=22
    Only the reconstructed ground floor incorporates the old works. The
    set-back upper storeys belong to the conversion completed in 1978.
    """
    with _place(2408.932, -3959.155, 8.11):
        span = 30.848
        y = -span / 2
        wall = -7.68
        south = y + 1.37
        step = -0.44
        rear = south + 2.65
        f.box("Rebuilt ice house", 0.55, 0.50, 0, 16.46, 28.92, 3.65, "trim")
        # Grey pier grid, coral horizontal panels and a recessed entrance.
        for i in range(9):
            u = south + 3.56 * i
            f.box("Ground piers", wall - 0.062, u, 0, 0.23, 0.32, 3.49, "blue")
            if i < 8:
                f.box(
                    "Lower panels",
                    wall - 0.025,
                    u + 1.78,
                    1.03,
                    0.086,
                    3.24,
                    1.13,
                    "terracotta",
                )
                _room_window(wall - 0.045, u + 1.78, 1.04, 1.26, 1.11, True)
        for x in (wall, step):
            f.box("Ground piers", x, south, 0, 0.33, 0.31, 3.49, "blue")
        f.box(
            "South panels", -4.06, south - 0.043, 1.03, 6.90, 0.12, 1.13, "terracotta"
        )
        _room_window(-1.67, south - 0.086, 0.11, 1.03, 2.18)
        f.box("Entrance bay", 3.94, south - 0.022, 0.06, 5.77, 0.12, 2.61, "stone")
        _room_window(3.97, south - 0.111, 0.12, 2.31, 2.37)
        f.box("Entrance hood", 4.54, south - 0.50, 2.72, 7.73, 1.09, 0.13, "roof")
        for i in range(3):
            f.box(
                "Entrance steps",
                3.97,
                south - (i + 0.5) * 0.275,
                0,
                3.37,
                0.275,
                (3 - i) * 0.04,
                "stone",
            )
        upper = [
            (wall, south),
            (step, south),
            (step, rear),
            (7.46, rear),
            (7.46, 14.96),
            (wall, 14.96),
        ]
        slab = [
            (-9.045, y),
            (step + 0.13, y),
            (step + 0.13, rear - 1.30),
            (8.78, rear - 1.30),
            (8.78, 15.38),
            (-9.045, 15.38),
        ]
        f.poly("Additional storeys", upper, 3.65, 5.97, "trim")
        f.box(
            "Corner strip",
            step - 0.13,
            south - 0.021,
            3.65,
            0.29,
            0.12,
            5.97,
            "terracotta",
        )
        for level, z in enumerate((3.65, 6.70, 9.78)):
            f.poly("Projecting balcony slabs", slab, z - 0.16, 0.16, "roof")
            f.band(
                "Coral fascia", slab + slab[:1], z - 0.238, 0.057, 0.24, "terracotta"
            )
            if level == 2:
                f.band("Roof lip", slab + slab[:1], z, 0.105, 0.115, "trim")
                continue
            _balcony_rail(
                [
                    (-8.98, 14.96),
                    (-8.98, y + 0.07),
                    (step + 0.048, y + 0.07),
                    (step + 0.048, south),
                ],
                z,
            )
            _balcony_rail(
                [(step + 0.048, rear - 1.20), (8.65, rear - 1.20), (8.65, 14.96)], z
            )
            for i in range(8):
                _room_window(wall, south + 1.76 + i * 3.56, z + 0.089, 1.03, 2.08, True)
            _room_window(
                -3.99,
                south,
                z + (0.11 if level else 1.01),
                1.15,
                2.06 if level else 1.16,
            )
            _room_window(2.01, rear, z + 0.14, 1.47, 2.08)
            _room_window(5.86, rear, z + 0.96, 1.06, 1.28)
