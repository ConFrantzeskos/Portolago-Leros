"""X4. Villa Apostolidi, Circolo degli ufficiali della Marina, lost in the war.

Model decision and sources
--------------------------
The single ASD *Prospetto laterale*, in Martinoli and Perotti, Architettura
coloniale italiana nel Dodecaneso (1999), PDF p.278, printed p.252, governs
the silhouette. https://www.byterfly.eu/islandora/object/librib%3A405510/datastream/PDF/content/librib_405510.pdf#page=278
The accompanying text distinguishes a converted three-storey house and
a proposed single-storey enlargement after 1933, possibly a ballroom.
The wing is modelled as drawn. Its execution is unconfirmed.

A flat window grid would lose the contrasting loggias. The left bays
are open in front of a recessed wall. The study should show two low
moulded spans, a bracketed column gallery, then three small arches
beside a wider arch. The lower wing has five tall fanlit openings.
The lateral elevation faces local -Y. The x positions follow the
1043-pixel reproduction at 0.05 m per pixel, with baseline at row 488
and x=600 as origin. The floor levels follow rows 459, 387, and 321.
Although the original says 1:100, there is no conversion for the scan.
The overall scale, depth, roof returns, hidden faces, moulding profiles
and finishes are interpretive. This is a detached drawing-board study.
"""

from math import cos, sin, pi, hypot
from forms import box, cyl, emit, light


def _x(px):
    return (px - 600) * 0.05


def _section(name, pts, y, depth, mat):
    """Extrude a closed elevation profile through the facade, including soffits."""
    if sum(x * v - u * z for (x, z), (u, v) in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]
    n = len(pts)
    vs = [(x, yy, z) for yy in (y - depth / 2, y + depth / 2) for x, z in pts]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    faces += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    emit(name, vs, faces, mat)


def _line(name, x0, z0, x1, z1, y, w, d, mat):
    length = hypot(x1 - x0, z1 - z0)
    dx, dz = (z0 - z1) * w / (2 * length), (x1 - x0) * w / (2 * length)
    _section(
        name,
        [
            (x0 - dx, z0 - dz),
            (x1 - dx, z1 - dz),
            (x1 + dx, z1 + dz),
            (x0 + dx, z0 + dz),
        ],
        y,
        d,
        mat,
    )


def _bow(x, z, r, rise):
    return [(x - r * cos(pi * i / 28), z + rise * sin(pi * i / 28)) for i in range(29)]


def _arch_band(label, x, y, z, r, rise, w, d, mat):
    _section(label, _bow(x, z, r, rise) + _bow(x, z, r + w, rise + w)[::-1], y, d, mat)


def _shaft(name, x, y, z, h, r, mat, bulb=False):
    """Turned stone profiles for gallery rails and supports."""
    profile = (
        [
            (0, 1),
            (0.12, 1),
            (0.18, 0.64),
            (0.32, 0.9),
            (0.45, 0.87),
            (0.7, 0.46),
            (0.8, 0.48),
            (0.86, 0.79),
            (0.92, 0.79),
            (1, 1),
        ]
        if bulb
        else [
            (0, 1.27),
            (0.055, 1.27),
            (0.07, 1.09),
            (0.10, 1),
            (0.82, 0.82),
            (0.845, 1.05),
            (0.87, 0.86),
            (0.94, 1.33),
            (0.97, 1.33),
            (1, 1.54),
        ]
    )
    n = 12 if bulb else 24
    vs = [
        (
            x + r * rad * cos(2 * pi * i / n),
            y + r * rad * sin(2 * pi * i / n),
            z + h * t,
        )
        for t, rad in profile
        for i in range(n)
    ]
    fs = [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))]
    for j in range(len(profile) - 1):
        for i in range(n):
            a = j * n + i
            b = j * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    emit(name, vs, fs, mat)


def _rail(x0, x1, y, z, h=0.70):
    box("Gallery foot rail", (x0 + x1) / 2, y, z, x1 - x0, 0.22, 0.11, "stone")
    count = max(3, round((x1 - x0) / 0.235))
    for i in range(count):
        x = x0 + (x1 - x0) * (i + 0.5) / count
        _shaft("Turned balusters", x, y, z + 0.11, h - 0.21, 0.079, "trim", True)
    box("Balustrade cap", (x0 + x1) / 2, y, z + h - 0.10, x1 - x0, 0.237, 0.10, "trim")


def _opening(x, y, z, w, h, label="Villa", fan=False):
    # Low segmental heads on the original house, semicircular fanlights
    # on the proposed wing. The glazed and timber panels are reliefs.
    r = w / 2
    rise = r if fan else 0.20
    top = z + h - rise
    box(label + " reveal", x, y - 0.034, z, w + 0.14, 0.08, top - z, "shadow")
    box(label + " glass", x, y - 0.082, z + 0.07, w, 0.048, top - z - 0.07, "glass")
    _section(label + " transom glass", _bow(x, top, r, rise), y - 0.084, 0.064, "glass")
    _arch_band(label + " carved head", x, y - 0.119, top, r, rise, 0.122, 0.245, "trim")
    for side in (-1, 1):
        box(
            label + " jambs",
            x + side * (r + 0.06),
            y - 0.105,
            z,
            0.12,
            0.215,
            top - z,
            "trim",
        )
        box(
            label + " imposts",
            x + side * (r + 0.06),
            y - 0.125,
            top - 0.06,
            0.215,
            0.27,
            0.115,
            "stone",
        )
        box(
            label + " timber stiles",
            x + side * (r - 0.038),
            y - 0.132,
            z,
            0.076,
            0.088,
            top - z,
            "wood",
        )
    box(label + " centre stile", x, y - 0.129, z, 0.070, 0.08, top - z, "wood")
    box(label + " transom", x, y - 0.127, top - 0.055, w, 0.084, 0.075, "wood")
    box(label + " sill", x, y - 0.117, z - 0.074, w + 0.34, 0.257, 0.084, "stone")
    for i in (1, 2, 3):
        box(
            label + " sash rails",
            x,
            y - 0.134,
            z + i * (top - z) / 4,
            w,
            0.069,
            0.049,
            "trim" if fan else "wood",
        )
    if fan:
        for i in range(1, 6):
            a = i * pi / 6
            _line(
                "Hall fan spokes",
                x,
                top,
                x + r * cos(a),
                top + r * sin(a),
                y - 0.14,
                0.045,
                0.071,
                "trim",
            )
        for sign in (-1, 1):
            box(
                "Hall door panels",
                x + sign * (r / 2),
                y - 0.13,
                z + 0.02,
                r - 0.08,
                0.057,
                0.62,
                "trim",
            )
            box(
                "Hall panel fields",
                x + sign * (r / 2),
                y - 0.164,
                z + 0.113,
                r - 0.19,
                0.025,
                0.42,
                "stone",
            )
        # The square arch frame visible around the fanlight.
        for sign in (-1, 1):
            box(
                "Hall pilasters",
                x + sign * (r + 0.198),
                y - 0.054,
                z - 0.055,
                0.124,
                0.144,
                h + 0.269,
                "stone",
            )
        box(
            "Hall square hood",
            x,
            y - 0.092,
            z + h + 0.103,
            w + 0.57,
            0.238,
            0.126,
            "trim",
        )
    _section(
        label + " keystones",
        [
            (x - 0.073, z + h - 0.024),
            (x + 0.073, z + h - 0.024),
            (x + 0.114, z + h + 0.23),
            (x - 0.114, z + h + 0.23),
        ],
        y - 0.168,
        0.192,
        "stone",
    )


def _villa_stair(left, front):
    z = 1.45
    steps = 10
    going = 0.243
    mid = front + 1.09
    for i in range(steps):
        box(
            "West stair",
            left - (steps - i - 0.5) * going,
            mid,
            0,
            going,
            2.14,
            z * (i + 1) / steps,
            "stone",
        )
    for offset in (-0.99, 0.99):
        y = mid + offset
        for i in range(steps):
            x = left - (steps - i - 0.5) * going
            base = z * (i + 1) / steps
            _shaft("Stair balusters", x, y, base, 0.704, 0.082, "trim", True)
        for dz in (0.111, 0.707):
            _line(
                "Rising stair rails",
                left - 2.43,
                0.0725 + dz,
                left,
                z + 0.0725 + dz,
                y,
                0.094,
                0.18,
                "trim",
            )
        box("West newels", left - 2.36, y, 0, 0.20, 0.22, 0.98, "stone")
        box("West newel caps", left - 2.36, y, 0.98, 0.25, 0.26, 0.08, "trim")
    box("Approach stone", left - 2.69, mid, 0, 0.52, 2.23, 0.073, "paving")


def _loggias(left, end, front):
    a, b, c = left + 0.167, _x(412), end
    y = front + 0.149
    # A recessed line of doors behind the gallery rail leaves the bays open.
    for floor in (1.45, 5.05):
        _opening((a + b) / 2, front + 2.27, floor + 0.08, 1.33, 2.49, "Gallery")
    _opening((b + c) / 2, front + 2.27, 1.54, 1.37, 2.46, "Gallery")
    light((b + c) / 2, front + 2.27, 5.78, 1.35, 1.93, 2)
    # The two lower arches are nearly flat, with radiused shoulders.
    for i, x in enumerate((a, b, c)):
        box("Lower pier", x, y, 1.45, 0.29, 0.35, 3.31, "trim")
        box("Lower pier base", x, y, 1.45, 0.36, 0.395, 0.30, "stone")
        box("Lower impost", x, y, 4.36, 0.385, 0.407, 0.125, "stone")
    for lo, hi in ((a, b), (b, c)):
        x = (lo + hi) / 2
        L, R = lo + 0.145, hi - 0.145
        q = 0.285
        profile = [
            (L + q - q * cos(pi * i / 24), 4.44 + q * sin(pi * i / 24))
            for i in range(13)
        ]
        profile += [(2 * x - u, h) for u, h in profile[::-1]]
        _section(
            "Coved ground spans", profile + [(R, 4.83), (L, 4.83)], y, 0.34, "plaster"
        )
        _rail(L, R, front - 0.019, 1.45)
        _rail(lo + 0.117, hi - 0.117, front - 0.019, 5.05, 0.645)
    # The middle gallery uses lighter turned columns and splayed brackets.
    for i, x in enumerate((a, b, c)):
        _shaft("Middle colonnade", x, y, 5.05, 2.76, 0.111, "trim")
        box("Middle capital", x, y, 7.81, 0.42, 0.44, 0.12, "stone")
        for d in (-1, 1):
            if i + d in (0, 1, 2):
                _line(
                    "Diagonal gallery braces",
                    x,
                    7.21,
                    x + d * 0.683,
                    7.89,
                    y,
                    0.115,
                    0.146,
                    "wood",
                )
    box("Middle gallery beam", (a + c) / 2, y, 7.93, c - a + 0.32, 0.46, 0.18, "trim")
    for i in range(13):
        box(
            "Bracket cornice",
            a + 0.07 + i * (c - a - 0.14) / 12,
            y - 0.16,
            7.843,
            0.115,
            0.41,
            0.127,
            "stone",
        )
    # The western stair stays open on the ground level. Return the rail
    # along the upper balcony, where there is no adjoining flight.
    box("West gallery base", a, front + 1.21, 5.05, 0.22, 2.12, 0.11, "stone")
    box("West gallery cap", a, front + 1.21, 5.595, 0.237, 2.12, 0.10, "trim")
    for i in range(8):
        _shaft(
            "Turned balusters",
            a,
            front + 0.29 + i * 0.245,
            5.16,
            0.435,
            0.079,
            "trim",
            True,
        )
    for level in (4.68, 7.93):
        box("Stair return lintel", a, front + 1.21, level, 0.335, 2.185, 0.15, "trim")
    # The top balcony has a solid panelled parapet under four open arches.
    P = [a, _x(364), _x(380), _x(396), _x(432)]
    box(
        "Top balcony parapet",
        (left + P[-1]) / 2,
        y,
        8.35,
        P[-1] - left,
        0.32,
        0.83,
        "plaster",
    )
    box(
        "Top parapet cap",
        (left + P[-1]) / 2,
        y,
        9.18,
        P[-1] - left + 0.11,
        0.405,
        0.092,
        "trim",
    )
    box("West parapet", a, front + 1.21, 8.35, 0.335, 2.185, 0.84, "plaster")
    box("West parapet cap", a, front + 1.21, 9.19, 0.40, 2.185, 0.082, "trim")
    box("Top return beam", a, front + 1.21, 10.68, 0.335, 2.185, 0.30, "plaster")
    for i, x in enumerate(P):
        _shaft("Belvedere shafts", x, y, 9.272, 0.848, 0.085, "trim")
        box("Belvedere capitals", x, y, 10.12, 0.236, 0.36, 0.085, "stone")
        if i == len(P) - 1:
            continue
        width = P[i + 1] - x
        mid = x + width / 2
        r = width / 2 - 0.087
        rise = min(0.59, r)
        arc = _bow(mid, 10.205, r, rise)
        _section(
            "Belvedere arch",
            [(x, 10.205)] + arc + [(P[i + 1], 10.205), (P[i + 1], 11.01), (x, 11.01)],
            y,
            0.33,
            "plaster",
        )
        _arch_band(
            "Belvedere archivolts",
            mid,
            front - 0.034,
            10.205,
            r,
            rise,
            0.071,
            0.137,
            "trim",
        )
        box(
            "Inset balcony panels",
            mid,
            front - 0.031,
            8.51,
            width - 0.151,
            0.063,
            0.487,
            "stone",
        )
        box(
            "Balcony panel field",
            mid,
            front - 0.067,
            8.555,
            width - 0.25,
            0.033,
            0.394,
            "plaster",
        )
    light((a + P[-1]) / 2, front + 2.27, 8.44, 1.33, 2.08, 2, 0, True)


def _tile_roll(a, b, r, name):
    """Ridge tiles and joints between rows of overlapping pans."""
    x, y, z = (v - u for u, v in zip(a, b))
    d = hypot(x, y)
    n = hypot(d, z)
    t = (-y / d, x / d, 0)
    k = (-x * z / (d * n), -y * z / (d * n), d / n)
    sides = 8
    vs = [
        tuple(
            c + r * (u * cos(2 * pi * i / sides) + v * sin(2 * pi * i / sides))
            for c, u, v in zip(p, t, k)
        )
        for p in (a, b)
        for i in range(sides)
    ]
    fs = [tuple(reversed(range(sides))), tuple(range(sides, 2 * sides))]
    fs += [
        (i, (i + 1) % sides, (i + 1) % sides + sides, i + sides) for i in range(sides)
    ]
    emit(name, vs, fs, "terracotta")


def _tiles(a, b, c, d, rows=8):
    def mix(u, v, t):
        return tuple(x + (y - x) * t for x, y in zip(u, v))

    for i in range(rows):
        t = i / rows
        _tile_roll(mix(a, c, t), mix(b, d, t), 0.028, "Tile courses")
    n = round(hypot(b[0] - a[0], b[1] - a[1]) / 0.40)
    for i in range(1, n):
        t = i / n
        _tile_roll(mix(a, b, t), mix(c, d, t), 0.024, "Pan tile rolls")


def _roof(left, right, front, back):
    x0, x1 = left - 0.77, right + 0.75
    y0, y1 = front - 0.63, back + 0.63
    z = 11.12
    a, b, c, d = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
    e, f = (-10.2, 0, 12.56), (-2.79, 0, 12.56)
    box(
        "Timber eaves",
        (x0 + x1) / 2,
        (y0 + y1) / 2,
        11.002,
        x1 - x0,
        y1 - y0,
        0.118,
        "wood",
    )
    emit(
        "Villa hipped roof",
        [a, b, c, d, e, f],
        [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)],
        "tile",
    )
    for p, q, u, v in [(a, b, e, f), (b, c, f, f), (c, d, f, e), (d, a, e, e)]:
        _tiles(p, q, u, v)
        _tile_roll(p, u, 0.064, "Hip tiles")
    _tile_roll(e, f, 0.077, "Ridge tiles")
    # The sheet also shows a short triangular roof over the middle bay.
    p, q, t = (-7.03, y0 - 0.16, z), (-1.83, y0 - 0.16, z), (-4.43, -3.14, 12.38)
    hand = [p, q, (-1.83, 0, z), (-7.03, 0, z), t]
    emit(
        "Projecting bay hip",
        hand,
        [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
        "tile",
    )
    _tiles(p, q, t, t, 7)
    for v in (p, q):
        _tile_roll(v, t, 0.058, "Bay hip tiles")
    box("Bay eave", -4.43, y0 + 0.08, 11.0, 5.20, 0.48, 0.12, "wood")
    box("Chimney", -2.85, -0.46, 12.31, 0.30, 0.37, 0.54, "stone")
    box("Chimney cap", -2.85, -0.46, 12.85, 0.405, 0.46, 0.10, "trim")


def _hall(right, end, front):
    # The extension was drawn, but its construction has not been established.
    w = end - right
    x = (end + right) / 2
    back = 4.66
    box("Proposed hall", x, (front + back) / 2, 0, w, back - front, 5.07, "plaster")
    box(
        "Hall cornice",
        x,
        (front + back) / 2,
        4.97,
        w + 0.14,
        back - front + 0.15,
        0.139,
        "stone",
    )
    box("Hall roof deck", x, (front + back) / 2, 5.109, w, back - front, 0.069, "roof")
    for y in (front + 0.09, back - 0.09):
        box("Hall low parapet", x, y, 5.178, w, 0.18, 0.48, "plaster")
        box("Hall coping", x, y, 5.658, w + 0.11, 0.282, 0.089, "trim")
    box(
        "Hall return parapet",
        end - 0.09,
        (front + back) / 2,
        5.178,
        0.18,
        back - front - 0.36,
        0.48,
        "plaster",
    )
    box(
        "Hall coping return",
        end - 0.09,
        (front + back) / 2,
        5.658,
        0.282,
        back - front - 0.462,
        0.089,
        "trim",
    )
    frames = [_x(n) for n in (670, 715, 761, 806, 851)]
    spans = [(right, frames[0] - 0.873)] + [
        (a + 0.873, b - 0.873) for a, b in zip(frames, frames[1:])
    ]
    spans.append((frames[-1] + 0.873, end))
    for lo, hi in spans:
        for i in range(10):
            box(
                "Hall ashlar courses",
                (lo + hi) / 2,
                front - 0.014,
                0.378 + 0.487 * i,
                hi - lo,
                0.076,
                0.044,
                "stone",
            )
    for x in frames:
        _opening(x, front, 0.081, 1.32, 3.81, "Hall", True)
        light(x, back, 1.17, 1.26, 2.29, 3, 180)
    for y in (-3.37, -0.39, 2.59):
        light(end, y, 1.17, 1.34, 2.35, 3, 90)
    for i in range(10):
        box(
            "Hall side courses",
            end + 0.014,
            (front + back) / 2,
            0.378 + 0.487 * i,
            0.074,
            back - front,
            0.044,
            "stone",
        )


def villa():
    left, end, right, far = (_x(p) for p in (347, 469, 596, 908))
    front, back = -5.65, 5.65
    x = (left + right) / 2
    # The long drawn plinth is interrupted by the five lower hall openings.
    box("Raised villa base", x, 0, 0, right - left, back - front, 1.45, "stone")
    for lo, hi in ((left, _x(651)), (_x(871), far)):
        for row in range(3):
            start = lo
            while start < hi - 0.005:
                stop = min(hi, start + (0.493 if row % 2 and start == lo else 0.986))
                if hi - stop < 0.105:
                    stop = hi
                box(
                    "Dressed foundation",
                    (start + stop) / 2,
                    front - 0.043,
                    0.02 + row * 0.441,
                    stop - start - 0.022,
                    0.112,
                    0.414,
                    "plaster",
                )
                start = stop
        box(
            "Plinth ledge",
            (lo + hi) / 2,
            front - 0.028,
            1.323,
            hi - lo,
            0.237,
            0.127,
            "stone",
        )
    box(
        "Villa rear volume",
        x,
        1.135,
        1.45,
        right - left,
        back - front - 2.27,
        9.552,
        "plaster",
    )
    box(
        "Villa principal bay",
        (end + right) / 2,
        front + 1.135,
        1.45,
        right - end,
        2.27,
        9.552,
        "plaster",
    )
    box(
        "Belvedere return",
        (_x(432) + end) / 2,
        front + 1.135,
        8.35,
        end - _x(432),
        2.27,
        2.652,
        "plaster",
    )
    for level, h in ((5.05, 0.22), (8.35, 0.24)):
        box(
            "Loggia floors",
            (left + end) / 2,
            front + 1.065,
            level - h,
            end - left + 0.165,
            2.41,
            h,
            "stone",
        )
        box(
            "Storey string",
            x,
            front - 0.055,
            level - 0.145,
            right - left + 0.36,
            0.294,
            0.126,
            "trim",
        )
        for wall in (left, right):
            box(
                "Storey return",
                wall,
                0,
                level - 0.143,
                0.194,
                back - front,
                0.123,
                "trim",
            )
        box(
            "Rear string",
            x,
            back,
            level - 0.145,
            right - left + 0.16,
            0.184,
            0.126,
            "trim",
        )
    # Small projecting window between rusticated pilasters.
    for x0 in (_x(475), _x(554)):
        for i in range(13):
            box(
                "Villa quoins",
                x0,
                front - 0.055,
                1.46 + i * 0.505,
                0.509,
                0.18,
                0.461,
                "stone",
            )
        box("Quoin capital", x0, front - 0.055, 7.97, 0.653, 0.31, 0.167, "trim")
    for i in range(6):
        box(
            "Villa channelled masonry",
            (right + end) / 2,
            front - 0.013,
            1.835 + i * 0.489,
            right - end,
            0.072,
            0.047,
            "stone",
        )
    _opening(_x(513), front, 2.32, 1.25, 1.61)
    _opening(_x(513), front, 5.29, 1.21, 2.13)
    box("Juliet balcony", _x(513), front - 0.305, 5.045, 2.02, 0.68, 0.177, "stone")
    _rail(_x(513) - 0.949, _x(513) + 0.949, front - 0.576, 5.222, 0.557)
    for side in (-1, 1):
        xx = _x(513) + side * 0.906
        box(
            "Juliet balcony return",
            xx,
            front - 0.294,
            5.686,
            0.105,
            0.60,
            0.093,
            "trim",
        )
        for i in range(3):
            _shaft(
                "Juliet side balusters",
                xx,
                front - 0.124 - 0.18 * i,
                5.222,
                0.464,
                0.068,
                "trim",
                True,
            )
    _villa_stair(left, front)
    _loggias(left, end, front)
    # Horizontal frieze and blind panels on the top storey.
    for lo, hi in ((434, 458), (478, 549), (569, 589)):
        mid = _x((lo + hi) / 2)
        width = (hi - lo) * 0.05
        box(
            "Belvedere panel frame",
            mid,
            front - 0.034,
            10.03,
            width,
            0.106,
            0.716,
            "stone",
        )
        box(
            "Belvedere panel centre",
            mid,
            front - 0.097,
            10.11,
            width - 0.165,
            0.058,
            0.547,
            "plaster",
        )
    for z in (9.175, 9.956, 10.90):
        X = _x(432)
        box(
            "Frieze", (X + right) / 2, front - 0.051, z, right - X, 0.197, 0.089, "trim"
        )
    for z in (2.29, 5.94, 9.12):
        for xx in (-10.86, -7.95, -5.04, -2.13):
            light(xx, back, z, 1.33, 1.73 if z < 9 else 1.41, 2, 180)
        for yy in (-2.066, 0.865, 3.804):
            light(left, yy, z, 1.28, 1.73 if z < 9 else 1.41, 2, -90)
        if z > 5:
            for yy in (-3.737, -1.24, 1.24, 3.737):
                light(right, yy, z, 1.34, 1.60 if z < 9 else 1.41, 2, 90)
    _hall(right, far, front)
    _roof(left, right, front, back)
    # The projecting flagstaff is drawn bare, with no flag or emblem.
    box("Flagstaff bracket", _x(397), front - 0.486, 9.18, 0.24, 1.13, 0.132, "metal")
    cyl("Flagstaff shoe", _x(397), front - 0.93, 9.312, 0.099, 0.478, "metal")
    cyl("Flagstaff", _x(397), front - 0.93, 9.79, 0.046, 7.56, "metal")
    cyl("Flagstaff finial", _x(397), front - 0.93, 17.35, 0.067, 0.116, "ochre")
