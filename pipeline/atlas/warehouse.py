"""Il Grande Magazino, Gonia, Lakki. Grade is model zero.

The July 2021 GNSS diagram, Greek Government Gazette D 433/25.05.2023,
pp. 4647–48, labels the whole envelope 1–4. It distinguishes the covered
south part from the exposed structure behind it.
https://ia37rg02wpsa01.blob.core.windows.net/fek/04/2023/20230400433.pdf#page=5

The Ministry gives 1939 and a single storey. The two views reproduced by
Proto Thema show the old high gate and the present infill, the shape of the
parapet, three upper lights in the covered east flank and open trusses.
https://www.culture.gov.gr/el/Information/SitePages/view.aspx?nID=4675
https://www.protothema.gr/culture/article/1400778/uppo-kiruhtikan-mnimeia-o-nautikos-stratonas-i-megali-apothiki-oi-egatastaseis-tou-aerofonou-sti-lero/

Only the four plan corners are surveyed. Height, metalwork, roof pitch,
bay spacing, finishes and precise extent of cover are estimates. The west
and rear openings are unrecorded. Blank panels leave those walls unresolved.
"""

from math import dist, hypot
import forms as f

# Gazette page 4648. Greek Grid (EPSG:2100), NW, NE, SE, SW.
GREEK_GRID = (
    (752886.9202, 4112924.6757),
    (752903.2291, 4112927.9556),
    (752917.6748, 4112854.2320),
    (752902.0835, 4112851.0965),
)
# PROJ inverse Greek Grid, GGRS87 to WGS 84 (1), UTM 35N, minus grid.O.
# Extra decimals preserve the transformation, whose accuracy is about 1 m.
CORNERS = (
    (2288.63754, -3963.93142),
    (2305.02902, -3961.17095),
    (2317.12714, -4035.25577),
    (2301.45690, -4037.89470),
)
NW, NE, SE, SW = CORNERS
LENGTH = (dist(SW, NW) + dist(SE, NE)) / 2
HALF = dist(SE, SW) / 2
COVER = 0.39 * LENGTH
EAVES = 7.18
RIDGE = 8.73


def _point(x, y, z):
    # Bilinear interpolation retains the measured 73 cm increase in width.
    u = (x / HALF + 1) / 2
    v = y / LENGTH
    return tuple(
        (1 - v) * (a + u * (b - a)) + v * (c + u * (d - c))
        for a, b, c, d in zip(SW, SE, NW, NE)
    ) + (z,)


def _prism(name, profile, start, end, material):
    """A counterclockwise XZ section swept north from the quay."""
    n = len(profile)
    verts = [_point(x, y, z) for y in (start, end) for x, z in profile]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i + n, j + n, j))
    f.emit(name, verts, faces, material)


def _box(name, x1, x2, y1, y2, z1, z2, material):
    assert x1 < x2 and y1 < y2 and z1 < z2
    _prism(name, [(x1, z1), (x2, z1), (x2, z2), (x1, z2)], y1, y2, material)


def _beam(name, a, b, y, section, material):
    x, z = a
    u, v = b
    r = 0.5 * section / hypot(u - x, v - z)
    dx, dz = (z - v) * r, (u - x) * r
    _prism(
        name,
        [(x - dx, z - dz), (u - dx, v - dz), (u + dx, v + dz), (x + dx, z + dz)],
        y - section * 0.5,
        y + section * 0.5,
        material,
    )


def _front(historical):
    # Nearly frontal harbour view. The gate and windows once shared a head.
    head, sill = 6.04, 1.48
    for sign in (-1, 1):

        def face(name, a, b, y1, y2, z1, z2, mat):
            x1, x2 = sorted((sign * a, sign * b))
            _box(name, x1, x2, y1, y2, z1, z2, mat)

        for a, b in [(2.28, 4.15), (6.38, HALF)]:
            face("Entrance jambs", a, b, 0, 0.48, 0, head, "plaster")
            face("Dado", a, b, -0.045, 0, 0, 1.29, "stone")
        face("Window breast", 4.15, 6.38, 0, 0.48, 0, sill, "stone")
        face("Window stool", 3.86, 6.67, -0.23, 0.20, sill - 0.15, sill, "trim")
        face("Front lights", 4.15, 6.38, 0.204, 0.23, sill, head, "glass")
        for i in range(5):
            x = 4.15 + 2.23 * i / 4
            face(
                "Front mullions",
                x - 0.027,
                x + 0.027,
                0.129,
                0.206,
                sill,
                head,
                "metal",
            )
        for i in range(9):
            h = sill + (head - sill - 0.05) * i / 8
            face("Front transoms", 4.15, 6.38, 0.117, 0.184, h, h + 0.05, "metal")
        face("Corbels", 2.64, 3.40, -0.50, 0, 5.17, 6.03, "ochre")
        face("Corbel necks", 2.52, 3.52, -0.61, 0, 5.87, 6.04, "stone")
        face("Edge strips", HALF - 0.31, HALF - 0.02, -0.09, 0, 1.29, 7.86, "trim")

    gate = head if historical else 3.99
    if not historical:
        _box("Infill over later door", -2.28, 2.28, 0.083, 0.46, gate, head, "roof")
        _box("Infill lintel", -2.28, 2.28, 0.063, 0.48, gate, gate + 0.15, "stone")
    for a, b in [(-2.28, -0.021), (0.021, 2.28)]:
        _box("Loading doors", a, b, 0.235, 0.34, 0.085, gate, "metal")
        for i in range(11):
            x = a + 0.06 + i * (b - a - 0.12) / 10
            _box("Door ribs", x - 0.021, x + 0.021, 0.188, 0.235, 0.09, gate, "metal")
    _box("Continuous lintel", -HALF, HALF, -0.63, 0.02, head, 6.34, "ochre")
    _box("Lintel drip", -HALF - 0.07, HALF + 0.07, -0.71, 0.16, 6.34, 6.42, "trim")
    _box("Blank tablet", -2.6, 2.6, -0.135, 0, 6.42, 7.16, "stone")
    _box("Tablet cap", -2.74, 2.74, -0.23, 0.025, 7.16, 7.29, "trim")
    # The pitch behind the stepped pediment is appreciably shallower.
    crown = [
        (-HALF, 7.86),
        (-6.84, 7.86),
        (-6.84, 8.35),
        (-4.25, 9.04),
        (-4.25, 9.53),
        (4.25, 9.53),
        (4.25, 9.04),
        (6.84, 8.35),
        (6.84, 7.86),
        (HALF, 7.86),
    ]
    _prism(
        "Stepped pediment",
        [(-HALF, head), (HALF, head)] + crown[::-1],
        0,
        0.49,
        "plaster",
    )
    for (x, z), (u, v) in zip(crown, crown[1:]):
        if u > x:
            _prism(
                "Pediment coping",
                [(x, z), (u, v), (u, v + 0.16), (x, z + 0.16)],
                -0.17,
                0.64,
                "stone",
            )


def _flanks():
    for side in (-1, 1):
        inner, outer = sorted((side * (HALF - 0.36), side * HALF))

        def panel(y1, y2, z1, z2, name="Long wall"):
            _box(name, inner, outer, y1, y2, z1, z2, "plaster")

        panel(0.48, 4.14, 0, 7.87, "Tall shoulder")
        x1, x2 = sorted((side * (HALF - 0.47), side * (HALF + 0.105)))
        _box("Shoulder cap", x1, x2, 0.49, 4.27, 7.87, 8.01, "stone")
        openings = [(4.79, 6.02, 0.09, 2.49)] if side == 1 else []
        if side == 1:
            openings += [(y - 1.13, y + 1.13, 3.86, 5.98) for y in (8.64, 15.51, 22.38)]
        cursor = 4.14
        for a, b, sill, head in openings:
            panel(cursor, a, 0, EAVES)
            panel(a, b, 0, sill)
            panel(a, b, head, EAVES)
            if sill < 1:
                _box("Side door", inner + 0.103, inner + 0.19, a, b, sill, head, "wood")
            else:
                _box(
                    "High lights", inner + 0.14, inner + 0.17, a, b, sill, head, "glass"
                )
                for i in range(5):
                    u = a + 0.022 + (b - a - 0.044) * i / 4
                    z = sill + 0.022 + (head - sill - 0.044) * i / 4
                    _box(
                        "High light frames",
                        inner + 0.162,
                        inner + 0.24,
                        u - 0.022,
                        u + 0.022,
                        sill,
                        head,
                        "metal",
                    )
                    _box(
                        "High light frames",
                        inner + 0.17,
                        inner + 0.23,
                        a,
                        b,
                        z - 0.022,
                        z + 0.022,
                        "metal",
                    )
            cursor = b
        panel(cursor, LENGTH - 0.38, 0, EAVES, "Unrecorded wall panels")
        for i in range(20):
            y = 6.92 + 3.435 * i
            _box("Wall piers", x1, x2, y - 0.18, y + 0.18, 0, EAVES, "stone")
    _prism(
        "Far gable",
        [(-HALF, 0), (HALF, 0), (HALF, EAVES), (0, RIDGE), (-HALF, EAVES)],
        LENGTH - 0.38,
        LENGTH,
        "plaster",
    )


def _roof(historical):
    end = LENGTH if historical else COVER

    def height(x):
        return RIDGE - abs(x / HALF) * (RIDGE - EAVES)

    # No truss schedule survives in these sources. The web is diagrammatic.
    for y in [0.73, 4.15] + [6.92 + 3.435 * i for i in range(20)] + [LENGTH - 0.62]:
        _box(
            "Tie bars",
            -HALF,
            HALF,
            y - 0.07,
            y + 0.07,
            EAVES - 0.26,
            EAVES - 0.10,
            "metal",
        )
        for s in (-1, 1):
            _beam(
                "Principal rafters",
                (0, RIDGE - 0.13),
                (s * HALF, EAVES - 0.13),
                y,
                0.135,
                "metal",
            )
            for j in range(1, 5):
                x = s * HALF * j / 5
                _beam(
                    "Web posts",
                    (x, EAVES - 0.16),
                    (x, height(x) - 0.13),
                    y,
                    0.074,
                    "metal",
                )
                _beam(
                    "Web braces",
                    (x, height(x) - 0.13),
                    (x - s * HALF / 5, EAVES - 0.16),
                    y,
                    0.069,
                    "metal",
                )
        _beam("King posts", (0, EAVES - 0.14), (0, RIDGE - 0.13), y, 0.102, "metal")
    for i in range(-5, 6):
        x = HALF * i / 5
        _box(
            "Purlins",
            x - 0.055,
            x + 0.055,
            0.49,
            LENGTH,
            height(x) - 0.09,
            height(x) + 0.009,
            "metal",
        )
    for a, b in [(-HALF, 0), (0, HALF)]:
        _prism(
            "Pitched roof",
            [
                (a, height(a)),
                (b, height(b)),
                (b, height(b) + 0.078),
                (a, height(a) + 0.078),
            ],
            0.49,
            end,
            "roof",
        )
    _box("Ridge flashing", -0.13, 0.13, 0.49, end, RIDGE + 0.047, RIDGE + 0.144, "trim")
    for s in (-1, 1):
        x = s * HALF
        _box(
            "Eaves channels",
            x - 0.095,
            x + 0.095,
            4.14,
            end,
            EAVES - 0.115,
            EAVES + 0.09,
            "metal",
        )


def build(historical=False):
    """Append to forms.parts in atlas metres. True tests an intact roof and high gate."""
    _box("Store floor", -HALF, HALF, 0, LENGTH, 0, 0.085, "stone")
    _front(historical)
    _flanks()
    _roof(historical)
