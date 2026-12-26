"""Gonià, test the photograph's sightlines without loading the scene.

Run as ordinary Python. Constants from gonia.py and town.matrix at 786f756.
Coordinates are on the project grid. Screen x, y start at the top left.
The long lens is the builder's detail camera. The other view keeps the
same eye and looks at the same point with a wider lens for registration.
Neither is a measurement of the scan. No vanishing point inferred here.
"""

from math import atan, atan2, cos, degrees, hypot, radians, sin


def world(site, x, y, z):
    # 'sunk' lowers the ground in town.py. It never lowers the camera.
    east, north, level, turn = {
        16: (2219.05, -4167.95, 11.40, 163.66),
        25: (2309.292, -4036.575, 1.95, 9.56),
        26: (2272.659, -4068.959, 1.592, 23.73),
    }[site]
    a = radians(turn)
    return east + x * cos(a) - y * sin(a), north + y * cos(a) + x * sin(a), level + z


EX, EY, EZ = world(16, -111.9, -285.2, -1.95)
TX, TY, TZ = world(16, 3.4, 0, 0.9)
D = hypot(TX - EX, TY - EY)
U, V = (TX - EX) / D, (TY - EY) / D


def project(p, lens, width=1600, height=900):
    """Match a level reel.camera. Positive horizontal angles are to the right."""
    x, y, z = p
    a, b = x - EX, y - EY
    right, depth = a * V - b * U, a * U + b * V
    if depth <= 0:
        raise ValueError("Behind lens")
    f = width * lens / 36
    return (width / 2 + f * right / depth,
            height / 2 + f * ((TZ - EZ) / D - (z - EZ) / depth),
            degrees(atan2(right, depth)), degrees(atan2(z - EZ, hypot(a, b))))


def wall(i):
    # East face of warehouse. Exclude the forward stepped parapet.
    return world(25, 8.0, 7.60 + (75.0 - 0.17 - 7.60) * i / 19, 7.10 + 0.135)


def clearance(p):
    """Minimum visible height at p over both completed walls, roof absent.

    Intersect the horizontal eye ray with each long face and the front
    gable in sheet coordinates. The stepped front gable includes coping.
    Only the front and side walls are needed for the three axes tested.
    """
    ox, oy, base = world(25, 0, 0, 0)
    a = radians(9.56)

    def sheet(x, y):
        return ((x - ox) * cos(a) + (y - oy) * sin(a),
                (y - oy) * cos(a) - (x - ox) * sin(a))
    x, y = sheet(EX, EY)
    q, r = sheet(*p[:2])
    cuts = []
    for edge in (-8, 8):
        t = (edge - x) / (q - x)
        u = y + t * (r - y)
        if 0 < t < 1 and 0 <= u <= 75:
            high = 8.07 if u <= 4.6 else 7.235
            cuts.append((EZ + (base + high - EZ) / t, edge, u))
    t = -y / (r - y)
    u = abs(x + t * (q - x))
    if 0 < t < 1 and u <= 8:
        high = 7.86 if u > 6.84 else (9.32 if u <= 4.25 else 8.12 + (6.84 - u) * 0.92 / 2.59)
        cuts.append((EZ + (base + high + 0.21 - EZ) / t, 0, u))
    return max(cuts)


def probe():
    print("Eye", EX, EY, EZ)
    corners = [world(26, x, y, 7.1) for x in (-6.147, 6.147) for y in (-6.402, 6.402)]
    # Include the ridge of the hip as it is modelled, before ridge tiles.
    ridge = [world(26, 0, y, 7.07 + (6.147 + 0.55) * 0.34) for y in (-0.255, 0.255)]
    for lens in (360, 100):
        print("Lens", lens, "half field", degrees(atan(18 / lens)))
        for k, p in ([("wall " + str(i), wall(i)) for i in (0, 1, 5, 8)]
                     + [("eaves", p) for p in corners] + [("ridge", p) for p in ridge]
                     + [("trial", world(26, 0, 0, 9.9))]):
            print(k, *(round(v, 3) for v in project(p, lens)))
    for y in (2.35, 6.4, 10.45):
        for first in (3.86, 5.13):
            p = world(26, 6.147, y - 6.402, first + 0.76 + 1.72)
            lim, edge, station = clearance(p)
            print("first floor", first, "window at", y, "limit", round(lim, 3),
                  "head above ray", round(p[2] - lim, 3), "at", edge, round(station, 3))
    # The east wall sets a minimum vertical clearance on its ray.
    for i in (1, 5):
        x, y, z = wall(i)
        print("At 195 m behind bay", i, "ASL to clear wall",
              round(EZ + 195 * (z - EZ) / hypot(x - EX, y - EY), 3))


if __name__ == "__main__":
    probe()
