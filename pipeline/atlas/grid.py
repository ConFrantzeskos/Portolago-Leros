from math import sin, cos, tan, sqrt, radians

# USGS transverse Mercator series at the WGS 84 central meridian 27°E.
O = [484248.95010324265, 4113389.371344496]


def utm(lon, lat):
    f = 1 / 298.257223563
    e = f * (2 - f)
    ep = e / (1 - e)
    r = 6378137
    t = radians(lat)
    l = radians(lon - 27)
    k = 0.9996
    n = r / sqrt(1 - e * sin(t) ** 2)
    a = cos(t) * l
    b = tan(t) ** 2
    c = ep * cos(t) ** 2
    m = r * (
        (1 - e / 4 - 3 * e**2 / 64 - 5 * e**3 / 256) * t
        - (3 * e / 8 + 3 * e**2 / 32 + 45 * e**3 / 1024) * sin(2 * t)
        + (15 * e**2 / 256 + 45 * e**3 / 1024) * sin(4 * t)
        - (35 * e**3 / 3072) * sin(6 * t)
    )
    return [
        500000
        + k
        * n
        * (
            a
            + (1 - b + c) * a**3 / 6
            + (5 - 18 * b + b * b + 72 * c - 58 * ep) * a**5 / 120
        )
        - O[0],
        k
        * (
            m
            + n
            * tan(t)
            * (
                a * a / 2
                + (5 - b + 9 * c + 4 * c * c) * a**4 / 24
                + (61 - 58 * b + b * b + 600 * c - 330 * ep) * a**6 / 720
            )
        )
        - O[1],
    ]
