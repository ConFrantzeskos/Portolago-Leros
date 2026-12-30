"""The raid of Sunday 26 September 1943: its clock, its places, the paths of the aircraft and the shots. NumPy only, so that sound and picture share it.

T = 0 is the first bomb in the water: just after nine by the island's clock, shortly before ten by the Greek ship's, 9.0 by the sun.

On record: two destroyers at buoys near the middle of the bay, Intrepid some 200 to 370 m east of Vasilissa Olga. No alarm. Aircraft in from
the open sea over Cape Katsouni, along the bay, diving from about 1,500 m and letting go at 300 to 400 m. Intrepid hit abaft the funnels by one
bomb, with a scream of steam. In the third wave Vasilissa Olga hit behind the after funnel. A magazine went up, the stern came away, and some
thirteen minutes after the first bombs her bow stood up and sank. Sources: docs in film/site/review and the archive list.
Inferred: the exact berths, the headings (the bombing came from her port side, so she lay head to a north-west wind), the angle of the dive,
where each near miss fell, the number of columns, the shape of the smoke. No emblem, number or unit is shown, and no person.
"""

from functools import cache
from math import atan2, cos, exp, pi, radians, sin, sqrt

import numpy as np
import canon

DAY, HOUR, SEA = "1943-09-26", 9.0, canon.layer("land")["zero"]["above_mean_sea"]
OLGA, INTREPID = (2440.0, -4720.0), (2690.0, -4700.0)                # near the middle of the bay
HEAD = 135.0                                                         # both bows to the north-west, as an angle from the grid's x axis
WIND = -45.0                                                         # and the smoke goes the other way
COURSE = 30.0                                                        # the aircraft fly up the bay, bearing 060
THIRD = 420.0                                                        # the third wave
BOW = 780.0                                                          # when the bow goes
G = 9.81

# Where each stick of the first wave falls: seconds, metres ahead of the ship's middle and to port, which ship. None = the hit on Intrepid.
FIRST = [(0.0, 62, 34, "olga"), (1.9, -20, 58, "olga"), (4.4, -9, 0, "intrepid"), (6.0, 14, -46, "olga"), (8.3, 70, 52, "intrepid"), (10.1, -66, 26, "olga"), (12.6, 38, -72, "olga"), (14.9, -58, -44, "intrepid")]
LAST = [(-7.5, 58, 48, "olga"), (-4.9, 24, -52, "olga"), (-2.2, -6, 41, "olga"), (0.0, -26, 0, "olga"), (3.4, -64, 66, "olga")]


def spot(ship, ahead, port):
    """A place given in metres ahead of a ship's middle and to port of it, in the grid."""
    x, y = OLGA if ship == "olga" else INTREPID
    a = radians(HEAD)
    return np.array([x + ahead * cos(a) - port * sin(a), y + ahead * sin(a) + port * cos(a)])


@cache
def dive(angle=52.0, high=1500.0, release=350.0, turn=0.0, away=None):
    """One aircraft's path in its own plane: rows of time, metres along, height, climb angle, bank, heading. Time 0 and place 0 are where its bomb strikes.

    turn = degrees a second to the left once it is climbing. It pulls out at about five g, near the limit of machine and crew."""
    dt, v, s, y, z, g, h, bank = 1 / 120, 112.0, 0.0, 0.0, high, 0.0, 0.0, 0.0
    rows, t, phase, drop = [], 0.0, 0, None
    while t < 60:
        if phase == 0 and t > 14:
            phase = 1
        if phase == 1:                                                # over the top and down
            g = max(g - radians(11.5) * dt * min(1, (t - 14) / 0.8), -radians(angle))
        if phase == 1 and z < release and drop is None:
            drop, phase = (t, s, z, v * cos(g), v * sin(g)), 2
            pulled = t
        if phase == 2:
            rate = 5.0 * G / v * min(1, (t - pulled) / 0.5)
            g = min(g + rate * dt, radians(9))
            if g > radians(2):
                phase = 3
        if phase == 3:
            g = min(g + radians(4) * dt, radians(9))
            bank += (radians(38 if turn > 0 else -38 if turn < 0 else 0) - bank) * dt * 1.4
            h += radians(turn) * dt * min(1, abs(bank) / radians(38) if turn else 0)
        v += (-G * sin(g) * 0.55 - (v - 112) * 0.012) * dt
        s, y, z, t = s + v * cos(g) * cos(h) * dt, y + v * cos(g) * sin(h) * dt, z + v * sin(g) * dt, t + dt
        rows.append((t, s, y, z, g, bank, h))
    t0, s0, z0, vs, vz = drop
    fall = (vz + sqrt(vz * vz + 2 * G * z0)) / G                      # the bomb, without drag: it falls for two seconds or so
    a = np.array(rows)
    a[:, 0] -= t0 + fall
    a[:, 1] -= s0 + vs * fall
    bomb = np.array([(k - fall, s0 + vs * k - s0 - vs * fall, 0.0, z0 + vz * k - G * k * k / 2, atan2(vz - G * k, vs), 0.0, 0.0) for k in np.linspace(0, fall, 40)])
    return a, bomb


def path(row, target, course):
    """Place in the grid from one row of a dive."""
    c, s = cos(radians(course)), sin(radians(course))
    return np.array([target[0] + row[1] * c - row[2] * s, target[1] + row[1] * s + row[2] * c, SEA + row[3]])


def strikes():
    """Every bomb: when, where in the grid, and what it does."""
    out = []
    r = np.random.default_rng(1943)
    for base, wave in ((0.0, FIRST), (THIRD, LAST)):
        for n, (t, ahead, port, ship) in enumerate(wave):
            p = spot(ship, ahead, port)
            hit = port == 0
            side = np.array([cos(radians(COURSE + 90)), sin(radians(COURSE + 90))])
            course = COURSE + r.uniform(-7, 7)
            out.append(dict(t=base + t, at=(float(p[0]), float(p[1])), ship=ship, hit=hit, course=course, turn=r.choice([0, 0, 3.5, -4.0]), angle=r.uniform(48, 56), size=r.uniform(0.85, 1.2)))
            if not hit:                                               # the second bomb of the pair
                q = p + side * r.uniform(-14, 14) + np.array([cos(radians(course)), sin(radians(course))]) * r.uniform(16, 26)
                out.append(dict(t=base + t + 0.16, at=(float(q[0]), float(q[1])), ship=ship, hit=False, course=None, size=r.uniform(0.8, 1.1)))
    return out


def lying(T):
    """How the two parts of Vasilissa Olga lie after the magazine: (pitch, list, depth) of the fore part, then of the after part, in degrees and metres.

    On record: the stern went at once, the fore part listed to starboard, stood on its broken end and was gone about thirteen minutes after the
    first bombs. The curve between those moments is inferred."""
    k = T - THIRD
    ease = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(max((x - a) / (b - a), 0.0), 1.0))
    settle = 1 - exp(-max(k, 0) / 55.0)
    rock = 2.2 * exp(-max(k, 0) / 9.0) * sin(2 * pi * max(k, 0) / 6.5)
    late = T - BOW
    fore = (5.5 * settle + 52 * ease(-26, 4, late) + 24 * ease(4, 15, late), 13 * settle + rock + 9 * ease(-60, -8, late), 1.3 * settle + 3.0 * ease(-26, 4, late) + 62 * ease(3, 21, late) ** 1.35)
    aft = (24 * ease(0, 26, k) + rock * 0.5, 30 * ease(2, 24, k), 0.6 * ease(0, 3, k) + 30 * ease(5, 44, k))
    return fore, aft


# ---------------------------------------------------------------- the shots

# start = raid time at the first picture. Cameras stand in the grid. The town file is needed for all of them.
# One view for the quiet water, first strike and the empty Monday morning.
QUAY_EYE = (2805.46, -3950.65, 1.93)
QUAY_WIDE = (0, QUAY_EYE, (2566.0, -4720.0, 9.0), 40)

SHOTS = [
    dict(shot="raid-01", start=-900.0, seconds=11, keys=[QUAY_WIDE], text=[(1.2, 6.2, "Sunday, 26 September 1943.")]),
    dict(shot="raid-02", start=-840.0, seconds=11, keys=[(0, (2516.0, -4806.0, 1.3), (2452.0, -4727.0, 9.0), 48), (11, (2509.0, -4811.0, 1.3), (2450.0, -4727.0, 9.0), 48)], text=[(1.0, 10.0, "Two Allied destroyers had arrived in Lakki Bay early that morning: the Greek ship Vasilissa Olga and the British ship Intrepid.")]),
    dict(shot="raid-03", start=-14.0, seconds=9, keys=[(0, QUAY_EYE, (1542.1, -5109.7, 1033.3), 110), (4, QUAY_EYE, (1571.0, -5103.2, 1074.9), 110), (6, QUAY_EYE, (1580.9, -5142.9, 1042.2), 110), (9, QUAY_EYE, (1597.0, -5275.5, 889.3), 110)], text=[(3.5, 8.0, "German bombers reached the bay before any alarm was given.")]),
    dict(shot="raid-04", start=-4.0, seconds=14, keys=[QUAY_WIDE]),
    dict(shot="raid-05", start=6.4, seconds=8, keys=[(0, (2716.0, -4585.0, 2.4), (2686.0, -4700.0, 15.0), 35)], text=[(1.5, 7.5, "A bomb hit Intrepid’s boiler room. Men on the other ship remembered the noise of her steam.")]),
    dict(shot="raid-06", start=THIRD - 5.0, seconds=13, keys=[(0, QUAY_EYE, (2566.0, -4720.0, 40.0), 50)]),
    dict(shot="raid-07", start=BOW, seconds=12, keys=[(0, (2356.6, -4298.2, 2.95), (2445.0, -4719.0, 19.0), 100)], text=[(1.5, 10.5, "The Vasilissa Olga broke up and sank within fifteen minutes. Her bow was the last part to go under.")]),
]


def row(spec, t):
    """Camera place, aim and lens at a second of the shot. Between more than two keys it moves on a smooth curve."""
    k = spec["keys"]
    if len(k) == 1:
        return k[0][1], k[0][2], k[0][3]
    T = np.array([q[0] for q in k], float)
    V = np.array([(*q[1], *q[2], q[3]) for q in k], float)
    if len(k) == 2:
        v = V[0] + (V[1] - V[0]) * np.clip((t - T[0]) / (T[1] - T[0]), 0, 1)
    else:
        slope = np.gradient(V, T, axis=0)
        i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2))
        h = T[i + 1] - T[i]
        u = np.clip((t - T[i]) / h, 0, 1)
        v = (2 * u**3 - 3 * u**2 + 1) * V[i] + (u**3 - 2 * u**2 + u) * h * slope[i] + (3 * u**2 - 2 * u**3) * V[i + 1] + (u**3 - u**2) * h * slope[i + 1]
    return tuple(map(float, v[:3])), tuple(map(float, v[3:6])), float(v[6])
