"""Every camera move, for the short film and for the walk through each building.

python moves.py sites.json shots.json     writes one list that shoot.py and reel.py both read

Points are (seconds, position, target, lens) in metres on each building's own sheet. The market
has no sheet, so its points are measured from the middle of its ring. "grid" points are on the
map. Hours are local solar time. The film is one spring day, 21 April 1938.
"""

import json
import sys
from math import cos, hypot, radians, sin

import canon
import survey
import lago

DAY = "1938-04-21"
GRID = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]


def frame(x, y, z, turn):
    c, s = cos(radians(turn)), sin(radians(turn))
    return [[c, -s, 0, x], [s, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]


# Where the building itself stands, from its own plan to the map: solved on two photographs of the 1930s, the survey and the roofs from the air. town.py
# checks the model against it. RING: how much wider the ring was built than drawn (asbuilt.py). The cameras inside it moved out with it.
_market = canon.settled("market")
MARKET = frame(*_market["grid"], _market["level"], _market["turn"])
RING = 1.058
# The sheet on which the market's cameras were set out by eye. It moves with the building; its zero is the pavement outside, 0.32 m below the floor.
PLACES = dict(grid=GRID, market=frame(MARKET[0][3] - 0.0265, MARKET[1][3] + 0.0369, MARKET[2][3] - 0.3163, 17.1))


def on_sheet(x, y, z):
    """A point of the market's plan, as built, on the sheet its cameras use."""
    p = [sum(MARKET[i][j] * q for j, q in enumerate((x, y, z, 1))) for i in range(3)]
    m = PLACES["market"]
    d = [p[i] - m[i][3] for i in range(3)]
    return tuple(round(sum(m[i][j] * d[i] for i in range(3)), 3) for j in range(3))


BAY = [(0, (2839.4, -3962.2, 2.3), (2893.9, -4046.1, 0.0), 35)]
TOWN = [(0, (2760, -4180, 1.4), (2735, -3900, 9.4), 85)]


def shot(name, site, seconds, keys, hour, day=DAY, **more):
    """One shot. Keys given for another length are stretched to fit."""
    last = keys[-1][0]
    if last:
        keys = [(k[0] * seconds / last, *k[1:]) for k in keys]
    return dict(shot=name, site=site, seconds=seconds, keys=keys, hour=hour, day=day, **more)


def drift(at, to, lens, by=(0.0, 0.0, 0.0), seconds=8.0):
    """A camera left on its tripod, or one that creeps a few centimetres."""
    return [(0, at, to, lens), (seconds, tuple(a + b for a, b in zip(at, by)), tuple(a + b for a, b in zip(to, by)), lens)]


def ring(radius, start, end, look, z=1.6, up=1.5, lens=24, seconds=10.0, n=5):
    """Walk round the market ring, looking across it. Angles run from east towards north. The radius is that of the plan."""
    out, radius = [], radius * RING
    for i in range(n):
        a = radians(start + (end - start) * i / (n - 1))
        b = a + radians(look)
        out.append((seconds * i / (n - 1), (radius * cos(a), radius * sin(a), z), (7.0 * cos(b), 7.0 * sin(b), up), lens))
    return out


# The film -------------------------------------------------------------------

FILM = [
    shot("film-01", "grid", 12, BAY, 5.0, sky="dusk", trim=[-3.0, -0.2], sea=0.006, warmth=-0.5),
    shot("film-02", "grid", 9, [(0, (2904.0, -3931.0, 3.21), (2910.1, -3925.9, 2.91), 40), (9, (2904.0, -3931.0, 3.21), (2910.1, -3925.9, 9.61), 40)], 5.3, sky="dusk", trim=-0.5, warmth=-0.4, level=False, count=4),
    shot("film-03", "grid", 9, TOWN, 5.35, sky="dusk", trim=-0.6, sea=0.006, warmth=-0.3),
    shot("film-04", "grid", 10, drift((3042, -5121, 2.4), (3162.4, -5354, 12.4), 40, (0.25, -0.12, 0), 10), 5.95, sky="first", trim=-0.2, sea=0.007),
    shot("film-05", "grid", 12, drift((2822.0, -3800.2, 3.74), (2716.0, -3851.0, 5.54), 35, (0.12, 0, 0), 12), 6.35, sky="clear low", trim=0.4),
    shot("film-06", "grid", 10, [(0, (2752, -4085, 92), (2716, -3850, 6), 35), (10, (2750.2, -4073, 92), (2715, -3840, 6), 35)], 6.7, sky="clear low"),
    shot("film-07", "customs", 9, [(0, (-13.7, -3.1, 1.65), (3.9, 3.35, 4.0), 32), (9, (-9.4, -1.6, 1.65), (3.8, 3.5, 3.9), 32)], 16.7, sky="clear"),
    shot("film-08", "villa-03", 5, drift((17.4, -8.6, 1.6), (14.8, 4.0, 2.3), 34, (0, 0.10, 0), 5), 7.5, sky="clear"),
    shot("film-09", "palazzina-06", 6, [(0, (26.5, -3.8, 2.05), (21.0, 5.6, 3.65), 32), (6, (26.3, -3.4, 2.7), (21.0, 5.6, 3.45), 32)], 16.1, sky="clear"),
    shot("film-10", "grid", 8, [(0, (2655, -3692, 23.48), (2682, -3730, 4.97), 35), (8, (2659.4, -3696, 23.47), (2686, -3734, 4.97), 35)], 8.3, sky="blue"),
    shot("film-11", "regina", 7, drift((1.5, -17.2, 1.35), (0.1, -5.4, 3.3), 34, (0, 0.10, 0), 7), 8.6, sky="blue"),
    shot("film-12", "grid", 13, [(0, (2836.0, -3893.3, 3.05), (2825.0, -3887.6, 3.65), 32), (6.5, (2827.2, -3892.2, 3.05), (2816.2, -3886.6, 3.65), 32), (13, (2818.4, -3891.8, 3.04), (2807.4, -3887.3, 3.64), 32)], 10.1, sky="clear", trim=0.3, count=7),
    shot("film-13", "market", 7, [(0, (-9.0, -34.0, 1.6), (-18.0, -8.0, 6.4), 30), (7, (-9.0, -33.7, 1.6), (-17.6, -6.0, 13.6), 32)], 10.2, sky="high"),
    shot("film-14", "market", 10, ring(8.3, 203, 231, 176, n=7), 11.3, sky="high", trim=0.2, count=7),
    shot("film-15", "hotel", 14, [(0, (34.4, 3.1, 1.6), (20.0, 2.6, 2.1), 30), (14, (30.8, 3.1, 1.6), (16.0, 2.55, 2.0), 30)], 11.8, sky="high"),
    shot("film-16", "cinema", 8, [(0, (-7.94, 21.3, 2.0), (-7.94, 9.5, 4.3), 20), (8, (-7.94, 17.6, 2.0), (-7.94, 9.5, 4.3), 20)], 15.2, sky="clear", trim=0.1, warmth=-2.0, count=5),
    shot("film-17", "school", 9, [(0, (49.0, 26.4, 2.25), (56, 26.45, 2.9), 20), (4, (51.0, 26.45, 2.15), (59, 26.45, 3.6), 19), (9, (53.6, 26.45, 2.1), (60.2, 26.45, 9.5), 18)], 9.4, sky="high", level=False, trim=0.2),
    shot("film-18", "palazzina-06", 8, [(0, (18.75, 2.15, 5.35), (15.3, 5.0, 4.85), 20), (8, (18.3, 2.5, 5.33), (15.2, 5.1, 4.9), 20)], 16.0, sky="high", trim=1.5, warmth=-1.0, count=3),
    shot("film-19", "workers-13", 12, [(0, (1.25, 2.1, 2.45), (3.7, 4.5, 1.70), 20), (12, (1.55, 2.35, 2.42), (3.75, 4.5, 1.75), 20)], 15.5, sky="high", trim=1.7, warmth=-1.0, count=3),
    shot("film-20", "grid", 9, BAY, 13.9, sky="high", trim=0.35, colour=0.55, sea=0.006),
    shot("film-21", "market", 8, drift((-40.0, -9.0, 1.7), (-19.6, -4.1, 15.8), 110, (0.02, 0, 0)), 14.1, sky="high"),
    shot("film-22", "townhall", 12, [(0, (38.0, -6.4, 1.6), (19.0, 9.5, 4.6), 28), (12, (30.4, -5.6, 1.6), (15.0, 9.5, 5.0), 28)], 14.6, sky="blue", trim=1.0),
    shot("film-23", "workers-15", 8, [(0, (5.6, -8.8, 1.6), (6.4, 1.5, 2.9), 30), (8, (5.4, -4.4, 1.6), (6.2, 1.5, 2.8), 30)], 15.0, sky="blue"),
    shot("film-24", "church", 7, [(0, (-13.5, -36.5, 1.65), (2.6, 2.0, 8.6), 30), (7, (-16.6, -34.7, 1.65), (2.2, 2.0, 8.8), 30)], 15.3, sky="blue"),
    shot("film-25", "church", 11, drift((-5.2, -17.6, 1.65), (0.0, 1.45, 13.4), 70, (0.04, 0, 0), 11), 15.5, sky="blue"),
    shot("film-26", "barracks", 11, [(0, (39.0, -17.5, 0.75), (12.0, 0, 5.4), 32), (11, (30.6, -16.0, 0.85), (3.0, 0, 5.6), 32)], 14.6, sky="blue", trim=0.35),
    shot("film-27", "barracks", 9, [(0, (-2.75, 2.35, 13.0), (-10.2, 5.2, 12.55), 22), (9, (-3.85, 2.45, 13.0), (-11.2, 5.2, 12.55), 22)], 9.6, sky="clear", trim=1.1, warmth=-1.0, count=4),
    shot("film-28", "warehouse-25", 10, drift((-22.0, 18.0, 2.65), (-8.4, 18.0, 3.7), 40, (0.05, 0, 0), 10), 16.6, sky="clear"),
    shot("film-29", "hospital", 11, [(0, (18.75, -12.6, 5.85), (18.68, 14.0, 5.65), 24), (11, (18.75, -8.6, 5.85), (18.68, 16.0, 5.65), 24)], 16.3, sky="high", trim=0.1, warmth=-2.5, count=6),
    shot("film-30", "ginnasio", 8, [(0, (42.9, -4.1, 1.6), (25.0, 5.4, 4.2), 28), (4, (41.0, -6.4, 1.6), (25.0, 5.4, 4.2), 28), (8, (38.6, -8.2, 1.6), (25.0, 5.4, 4.2), 28)], 17.2, sky="clear low"),
    shot("film-31", "airmen", 5, drift((-9.0, -16.0, 1.6), (12.0, 0.0, 5.8), 26, (0.10, 0.04, 0), 5), 17.3, sky="clear low"),
    shot("film-32", "club", 8, [(0, (6.6, 24.8, 1.6), (-7.2, 3.6, 4.9), 32), (4, (4.4, 23.8, 1.6), (-8.0, 3.4, 4.9), 32), (8, (2.1, 22.7, 1.6), (-9.0, 3.2, 4.8), 32)], 17.5, sky="clear low"),
    shot("film-33", "school", 11, [(0, (72, -14, 4.0), (49, 14, 5.0), 28), (6, (80, -21, 9), (48, 15, 4.4), 28), (11, (90, -29, 17), (44, 16, 3.4), 29)], 17.9, sky="first", lamps=1.0),
    shot("film-34", "hotel", 8, drift((66.0, 19.0, 1.65), (39.0, -0.4, 6.6), 30, (-0.10, 0.03, 0)), 18.45, sky="dusk", lamps=2.2, trim=-0.2, warmth=-0.6),
    shot("film-35", "market", 9, [(0, (-30.0, -20.0, 1.6), (-20.0, -9.0, 2.6), 30), (9, (-30.0, -20.0, 1.6), (-19.0, -6.0, 9.8), 32)], 18.55, sky="dusk", lamps=2.2, trim=-0.6),
    shot("film-36", "cinema", 5, drift((-17.6, 58.6, 1.5), (-7.9, 37.0, 5.0), 29, (0.06, -0.08, 0), 5), 18.75, sky="dusk", lamps=2.2, trim=0.2),
    shot("film-37", "grid", 9, BAY, 19.1, sky="dusk", trim=-1.6, sea=0.006, lamps=3.0, warmth=-0.6),
    shot("film-38", "grid", 14, TOWN, 19.25, sky="dusk", trim=-1.6, sea=0.006, lamps=6.0, warmth=-0.7),
]

# The walks ------------------------------------------------------------------
# Each entry is a move of the film, a move that the building's own file describes, or one written here.

EXTRA = [
    # Rooms: windows beside or behind the camera, so the cream walls read as bright as they were.
    shot("cinema-4-foyer", "cinema", 8, [(0, (-10.2, 33.4, 2.15), (-4.4, 35.4, 2.3), 21), (8, (-9.0, 33.8, 2.15), (-4.4, 35.4, 2.3), 21)], 11.0, sky="clear", trim=0.9, warmth=-2.0),
    shot("cinema-5-hall", "cinema", 9, [(0, (-7.94, 27.4, 2.08), (-7.94, 9.5, 4.0), 20), (9, (-7.94, 21.3, 2.0), (-7.94, 9.5, 4.3), 20)], 15.2, sky="clear", trim=0.3, warmth=-3.8),
    shot("hotel-4-salone", "hotel", 8, [(0, (42.3, 4.5, 7.15), (36.4, 0.4, 6.75), 21), (8, (41.0, 3.8, 7.15), (35.9, 0.2, 6.75), 21)], 14.8, sky="clear"),
    shot("hotel-5-restaurant", "hotel", 8, [(0, (21.6, -3.95, 1.62), (12.6, -3.2, 1.45), 24), (8, (19.9, -3.85, 1.62), (11.6, -3.2, 1.45), 24)], 15.0, sky="clear", trim=0.1),
    shot("hotel-6-lobby", "hotel", 8, [(0, (35.9, -1.35, 1.65), (29.0, -5.4, 1.9), 22), (8, (34.8, -1.9, 1.65), (28.6, -5.6, 1.9), 22)], 14.0, sky="clear", trim=0.4),
    shot("barracks-4-corridor", "barracks", 11, [(0, (18.6, 7.4, 2.4), (-8.0, 7.6, 2.3), 24), (11, (14.0, 7.42, 2.4), (-12.0, 7.6, 2.3), 24)], 16.9, sky="clear", trim=0.3, warmth=-1.5),
    shot("barracks-5-dormitory", "barracks", 9, [(0, (-2.75, 2.35, 13.0), (-10.2, 5.2, 12.55), 22), (9, (-3.85, 2.45, 13.0), (-11.2, 5.2, 12.55), 22)], 9.6, sky="clear", trim=1.1, warmth=-1.0),
    # Past the corner, so that the shaded end gives the sunlit fronts some depth.
    shot("airmen-1-front", "airmen", 8, [(0, (-11.0, -18.5, 1.6), (12.0, 0.0, 5.6), 27), (8, (-6.0, -16.5, 1.6), (15.0, 0.0, 5.6), 27)], 17.0, "1939-03-28", sky="blue"),
    shot("airmen-2-officers", "airmen", 8, [(0, (49.0, -15.0, 1.7), (33.0, 0.4, 4.2), 28), (8, (44.6, -13.6, 1.7), (30.5, 0.4, 4.2), 28)], 14.4, "1939-03-28", sky="blue"),
    shot("airmen-3-square", "airmen", 9, [(0, (26.5, -25.0, 1.9), (19.5, 0.0, 4.6), 24), (9, (22.5, -17.5, 1.9), (20.5, 0.0, 5.2), 24)], 17.0, "1939-04-21", sky="clear"),
    shot("balilla-2-porch", "balilla", 8, [(0, (15.2, -13.6, 1.6), (5.4, -2.0, 4.0), 28), (8, (11.2, -10.0, 1.6), (4.4, -2.0, 4.3), 28)], 15.6, "1939-03-21", sky="blue"),
    shot("balilla-3-words", "balilla", 7, [(0, (12.6, -10.4, 1.6), (16.6, -1.4, 5.6), 40), (7, (14.4, -10.0, 1.6), (18.2, -1.4, 6.0), 40)], 15.6, "1939-03-21", sky="blue"),
    shot("balilla-4-rear", "balilla", 7, [(0, (-10.0, 29.0, 1.6), (8.6, 9.0, 4.0), 28), (7, (-6.8, 27.6, 1.6), (9.6, 9.0, 4.0), 28)], 8.2, "1939-05-21", sky="blue soft"),
    shot("club-3-corner", "club", 8, [(0, (-27.0, -17.5, 1.65), (-8.0, -2.0, 5.4), 30), (8, (-22.6, -15.4, 1.65), (-7.4, -2.0, 5.2), 30)], 8.6, "1939-03-21", sky="clear"),
    shot("club-4-stair", "club", 7, [(0, (-19.2, -10.6, 1.6), (-11.4, -4.2, 3.6), 36), (7, (-17.2, -11.0, 1.6), (-10.8, -4.2, 3.8), 36)], 8.6, "1939-03-21", sky="clear"),
    shot("hospital-3-stair", "hospital", 8, [(0, (9.6, -26.0, 5.85), (15.9, -14.4, 4.5), 19), (8, (10.6, -25.6, 5.85), (16.5, -14.4, 4.5), 19)], 8.4, sky="high", trim=1.0),
    shot("villa-03-living", "villa-03", 8, [(0, (25.4, 0.95, 2.08), (20.8, 3.30, 1.55), 22), (8, (24.5, 1.35, 2.05), (20.4, 3.4, 1.6), 22)], 10.0, sky="clear", trim=0.1),
    shot("workers-13-kitchen", "workers-13", 12, [(0, (1.25, 2.1, 2.45), (3.7, 4.5, 1.70), 20), (12, (1.55, 2.35, 2.42), (3.75, 4.5, 1.75), 20)], 15.5, sky="high", trim=1.7, warmth=-1.0),
    shot("school-2-portico", "school", 8, [(0, (51.0, 5.6, 2.25), (51.0, 17.5, 2.3), 26), (8, (51.0, 8.6, 2.25), (51.0, 20.0, 2.35), 26)], 12.6, sky="clear", trim=0.3, warmth=-1.0),
    shot("school-4-ring", "school", 8, [(0, (48.3, 30.2, 2.25), (45.6, 20.5, 1.75), 26), (8, (47.9, 28.4, 2.25), (45.3, 19.0, 1.8), 26)], 17.2, sky="high", trim=0.5, warmth=-1.0),
    shot("school-6-hall", "school", 8, [(0, (48.9, 17.3, 2.35), (41.6, 11.0, 2.3), 20), (8, (47.6, 16.4, 2.35), (40.8, 10.6, 2.3), 20)], 15.5, sky="clear"),
    shot("school-1-street", "school", 9, [(0, (70.0, -19.5, 1.65), (44.0, 9.0, 5.0), 28), (9, (63.5, -14.6, 1.65), (45.5, 9.0, 6.3), 28)], 14.2, "1939-03-07", sky="blue"),
    shot("school-3-fan", "school", 8, [(0, (60.8, 7.2, 1.65), (53.3, 17.2, 1.6), 28), (8, (57.4, 10.4, 1.65), (52.0, 17.6, 1.5), 28)], 14.2, "1939-03-07", sky="blue"),
    shot("school-5-row", "school", 9, [(0, (4.0, -8.6, 1.65), (28, 5, 3.6), 28), (9, (11.5, -7.6, 1.65), (34, 5, 3.9), 28)], 15.6, "1939-03-21", sky="blue"),
    shot("market-1-tower", "market", 9, [(0, (-31.9, 27.6, 1.5), (-16.2, -3.6, 10.6), 24), (9, (-26.8, 25.6, 1.5), (-16.0, -4.7, 11.0), 24)], 16.2, "1939-03-21", sky="blue"),
    shot("market-2-loggia", "market", 9, [(0, (-15.04, -11.51, 1.65), (-25.04, -10.80, 2.0), 26), (9, (-19.24, -11.35, 1.65), (-26.64, -9.35, 1.9), 26)], 16.2, "1939-03-21", sky="blue"),
    shot("market-3-ring", "market", 10, ring(8.3, 150, 190, 176, n=7), 12.6, "1939-05-21", sky="high", count=7),
]


# Shots that need twice the key pictures: fine railings or leaves close to the lens, which tear when the pictures stand further apart.
DENSE = {"palazzina-06-bay": 2, "cinema-2-steps": 2, "lago-08": 2, "lago-13": 2, "querini-2-under-the-canopy": 2, "casarossa-2-porch": 2, "cinema-3-portico": 2, "villa-03-gate": 2,
         "lago-31": 2, "lago-41": 2}

# With the sun straight behind the lens a building looks flat. These hours bring it 20 to 60 degrees to one side.
RAKING = {
    "barracks-1-quay": (9.75, "1939-03-07"), "barracks-3-wing": (9.75, "1939-03-07"), "casarossa-1-front": (9.9, "1939-03-07"), "gonia-1-customs": (10.0, "1939-03-07"),
    "hospital-1-approach": (10.0, "1939-03-07"), "hospital-4-court": (14.3, "1938-04-21"), "hotel-1-square": (15.8, "1939-03-07"), "customs-1-approach": (14.5, "1939-03-21"), "club-1-landing": (15.2, "1939-03-21"),
    "palazzina-05-walk": (14.2, "1939-03-07"), "palazzina-07-walk": (14.2, "1939-03-07"), "palazzina-08-walk": (15.4, "1939-03-21"),
    "villa-03-street": (9.75, "1939-03-07"), "workers-13-walk": (16.2, "1939-03-21"), "querini-2-under-the-canopy": (10.4, "1938-04-21"), "querini-3-sea-front": (10.4, "1939-03-07"),
    "balilla-1-arches": (15.2, "1939-03-21"), "townhall-1-piazza": (11.2, "1939-03-07"),
}


# How far each picture is opened (+) or held back (-) in the print, in stops.
PRINT = {"store-2-inside": 1.4, "customs-5-hall": 0.9, "customs-3-entrance": 0.3, "hotel-4-salone": 0.9, "regina-5-passage": 0.6, "market-3-ring": 0.3, "hotel-1-square": -0.2, "villa-03-street": -0.2}


def own_moves(sites):
    """The moves that each building's own file describes, in the same form as those above."""
    out = {}
    for site, note in sites.items():
        for s in note["shots"]:
            light = s.get("light", {})
            keys = [tuple(k) for k in s["keys"]]
            out[s["shot"]] = shot(s["shot"], site, keys[-1][0] or 8, keys, *RAKING.get(s["shot"], (light.get("hour", 16.0), light.get("day", "1939-03-28"))), sky=light.get("sky") or "blue", trim=PRINT.get(s["shot"], 0.0), **{k: s[k] for k in ("stops",) if k in s}, **({"lamps": 1.0} if s.get("lamps") else {}))
    return out


WALKS = dict(
    school=["school-1-street", "school-2-portico", "school-3-fan", "school-6-hall", "school-4-ring", "school-5-row"],
    market=["market-1-tower", "market-2-loggia", "market-3-ring"],
    cinema=["cinema-1-approach", "cinema-2-steps", "cinema-3-portico", "cinema-4-foyer", "cinema-5-hall"],
    hotel=["hotel-1-square", "hotel-3-portico", "hotel-6-lobby", "hotel-4-salone", "hotel-5-restaurant", "hotel-2-porch"],
    townhall=["townhall-1-piazza", "townhall-2-portico", "townhall-3-wing", "townhall-5-court", "townhall-4-stair"],
    church=["church-1-approach", "church-2-bells", "church-4-door", "church-5-nave", "church-3-house"],
    customs=["customs-1-approach", "customs-3-entrance", "customs-2-sea-front", "customs-5-hall", "customs-4-arms"],
    barracks=["barracks-1-quay", "barracks-2-door", "barracks-4-corridor", "barracks-5-dormitory", "barracks-3-wing"],
    hospital=["hospital-1-approach", "hospital-2-doors", "hospital-3-stair", "hospital-4-court", "hospital-5-west"],
    regina=["regina-1-approach", "regina-2-portal", "regina-3-ribbon", "regina-4-corner", "regina-5-passage"],
    gonia=["store-1-gate", "casarossa-1-front", "casarossa-2-porch", "gonia-1-customs", "mattantou-1", "iceworks-1", "store-2-inside"],
    villas=["villa-03-street", "villa-03-living", "villa-01-corner", "villa-02-street", "villa-04-street", "villa-03-gate", "villa-03-oculus", "villa-01-door", "villa-02-gate", "villa-04-gate"],
    palazzine=["palazzina-05-walk", "palazzina-06-bay", "palazzina-09-curve", "palazzina-07-walk", "palazzina-08-walk", "palazzina-10-ribbon", "palazzina-06-gate"],
    workers=["workers-15-sea", "workers-13-walk", "workers-13-kitchen", "workers-11-walk", "workers-12-porch", "workers-15-door", "workers-13-steps"],
    club=["club-1-landing", "club-2-doors", "club-3-corner", "club-4-stair"],
    ginnasio=["ginnasio-1-prow", "ginnasio-2-long-side"],
    balilla=["balilla-1-arches", "balilla-2-porch", "balilla-3-words", "balilla-4-rear"],
    airmen=["airmen-1-front", "airmen-2-officers", "airmen-3-square"],
    querini=["querini-1-street", "querini-2-under-the-canopy", "querini-3-sea-front", "querini-4-round-corner"],
)


# Stills that no building's own file describes: the market, and a few of the lost and unbuilt ones. Then those whose first
# camera stood in the open on the building's own sheet and turned out to have a neighbour in the way once the town was up.
_SIDE, _HIGH = dict(hour=16.2, day="1939-03-21", sky="blue"), dict(hour=12.6, day="1939-05-21", sky="high")
STILLS = dict(
    market={
        "air": dict(at=(25.0, -44.0, 29.0), to=(-3.0, -1.5, 5.6), lens=28, hour=10.2, day=DAY, sky="high"),
        "oculus": dict(at=(7.94, 4.23, 1.55), to=(-10.05, -1.8, 11.0), lens=18, level=False, trim=0.5, hour=9.6, day=DAY, sky="high"),
        "stalls": dict(at=(11.85, 1.04, 1.62), to=(7.84, 9.35, 1.22), lens=26, level=False, hour=9.6, day="1938-04-21", sky="blue"),
        # What a stallholder saw (mercato.py): the scale, the fruit, and beyond the columns the garden with its two palms. At this hour the sun comes in over the
        # east side of the ring and falls on the western stalls.
        "hero": dict(at=(-12.51, 6.82, 1.70), to=(-9.03, 4.29, 1.06), lens=35, level=False, focus=(5.6, 0.95), hour=8.8, day="1938-04-21", sky="blue"),
        "gate": dict(at=(1.16, 7.19, 1.6), to=(1.69, 14.81, 1.7), lens=35, trim=0.3, **_HIGH),
        "stair": dict(at=(-6.0, -23.5, 1.5), to=(-10.8, -11.6, 4.2), lens=35, hour=10.2, day=DAY, sky="high"),
        # Where two photographers stood in the 1930s, solved from their pictures: place, direction, lens, and which part of the negative is left. The print of
        # 1936 is taller than our pictures, so here it is seen a little wider. "print-1936" lies over the print itself, for the page's comparison.
        "north-east": dict(at=on_sheet(67.817, 26.331, 2.04), to=on_sheet(22.41, 5.39, 5.02), lens=62.0, slide=0.143, level=True, hour=9.2, day=DAY, sky="high"),
        "print-1936": dict(at=on_sheet(67.817, 26.331, 2.04), to=on_sheet(22.41, 5.39, 5.02), lens=81.9, slide=0.189, shape=0.7502, level=True, hour=9.2, day=DAY, sky="high"),
        "south-east": dict(at=on_sheet(47.16, -25.72, 1.304), to=on_sheet(9.17, -6.58, 6.22), lens=47.0, level=True, hour=10.4, day=DAY, sky="high"),
    },
    balilla={
        "corner": dict(at=(33.5, -14.5, 1.6), to=(18.6, 0.6, 4.4), lens=30, **_SIDE),
        "back": dict(at=(-9.0, 28.0, 1.6), to=(9.0, 9.0, 4.0), lens=26, day="1939-05-21", hour=8.0, sky="blue soft"),
        "air": dict(at=(40.0, -31.0, 24.0), to=(8.0, 4.5, 3.0), lens=34, **_SIDE),
    },
    ginnasio={
        "gallery": dict(at=(26.9, 0.9, 6.5), to=(26.5, 9.0, 6.2), lens=22, trim=1.5, **_SIDE),
        "air": dict(at=(56.0, -30.0, 24.0), to=(16.0, 7.0, 3.0), lens=34, day="1939-04-21", hour=17.25, sky="clear"),
    },
    school={"hall": dict(trim=0.3), "ring": dict(trim=1.0), "stair": dict(trim=1.0), "chairs": dict(trim=1.0), "door": dict(trim=0.6)},
    townhall={"stair": dict(trim=1.2), "hall": dict(trim=1.7), "council": dict(trim=2.1), "pharmacy": dict(trim=0.5), "corner": dict(trim=0.3), "window": dict(to=(27.2, 20.0, 6.2), lens=42, level=False)},
    cinema={"foyer": dict(trim=1.0)},
    customs={"hall": dict(trim=0.9), "landing": dict(trim=1.3), "rear": dict(at=(31.0, 20.5, 1.7), to=(17.5, 6.5, 3.4), lens=26), "canopy": dict(to=(2.64, 3.48, 7.0), level=False)},
    regina={"hall": dict(trim=0.6), "passage": dict(trim=0.5)},
    hospital={"hall": dict(trim=1.8), "stair": dict(trim=1.1), "bay": dict(hour=14.3, day="1938-04-21")},
    barracks={"beds": dict(trim=0.1)},
    church={"altar": dict(trim=2.3)},
    **{"villa-03": {"a-dining": dict(trim=0.6)}, "iceworks-28": {"ice": dict(at=(9.5, -20.5, 1.65), to=(-1.0, -7.5, 2.2), lens=28)}},
    hotel={
        "salone": dict(trim=1.4),
        "west": dict(at=(51.0, -37.5, 1.6), to=(40.0, -13.5, 5.2), lens=28),
        "tower": dict(at=(46.8, 17.5, 1.6), to=(41.0, -5.0, 7.2), lens=30),
        "balcony": dict(at=(35.5, 11.0, 1.6), to=(41.2, -3.6, 6.9), lens=55),
        "back": dict(trim=0.4),
        "eye": dict(at=(31.7, 5.5, 1.6), to=(29.1, -4.1, 6.9), lens=46),
    },
    airmen={
        "balcony": dict(at=(25.5, -10.5, 1.7), to=(37.0, 0.2, 5.4), lens=32, day="1939-04-21", hour=17.25, sky="clear"),
        "stair": dict(at=(9.4, -7.8, 1.7), to=(9.4, 10.0, 3.2), lens=30, day="1939-04-21", hour=17.25, sky="clear"),
        "air": dict(at=(60.0, -44.0, 26.0), to=(21.0, 6.0, 3.0), lens=34, day="1939-04-21", hour=17.25, sky="clear"),
    },
)


def with_stills(sites):
    """The same sites with the views above added to each building's own, or put in their place."""
    for key, views in STILLS.items():
        if key in PLACES or key in sites:
            note = sites.setdefault(key, dict(matrix=PLACES.get(key), views={}, shots=[]))
            for k, v in views.items():
                note["views"][k] = {**note["views"].get(k, {}), **v}
    # A view camera can only be shifted half a frame. Anything higher is looked up at instead.
    for note in sites.values():
        for v in note["views"].values():
            (x, y, z), (x1, y1, z1) = v["at"], v["to"]
            if abs(z1 - z) / hypot(x1 - x, y1 - y) * v.get("lens", 35) / 36 > 0.5:
                v.setdefault("level", False)
    return sites


def surveyed(s):
    """The same shot with its points on the building as measured. town.py has already done this for each building's own moves."""
    return dict(s, keys=[(k[0], survey.eye(s["site"], k[1]), survey.true(s["site"], k[2]), k[3]) for k in s["keys"]])


def table(sites):
    """All shots by name, with grid matrices, ready for shoot.py and reel.py."""
    own = own_moves(sites)
    out = {}
    for s in [*own.values(), *map(surveyed, EXTRA + FILM + lago.shots(shot))]:
        place = PLACES.get(s["site"]) or (sites.get(s["site"]) or {}).get("matrix")
        if place is None:
            print("NO SITE", s["shot"], s["site"])
            continue
        way = sum(hypot(*(b - a for a, b in zip(p[1], q[1]))) + 0.12 * hypot(*(b - a for a, b in zip(p[2], q[2]))) for p, q in zip(s["keys"], s["keys"][1:]))
        rise = max(abs(k[2][2] - k[1][2]) / max(0.1, hypot(k[2][0] - k[1][0], k[2][1] - k[1][1])) for k in s["keys"])
        level = s.get("level", rise < 0.36)
        count = len(s["times"]) if s.get("times") else s.get("count") or (1 if way < 0.4 else max(3, min(6, round(way / 1.7) + 1)))
        out[s["shot"]] = dict({k: v for k, v in s.items() if k not in ("shot", "site")}, name=s["shot"], place=s["site"], matrix=place, level=level, count=count)
    return out


def eyes(sites):
    """Every move written here and in the film, in map coordinates, with its lens. town.py keeps trees and scrub out of them.

    The marsh and the first leaves are meant to have plants before the lens. A long view across the bay clears its first 35 m only."""
    film = [s for s in lago.shots(shot) if s["shot"] not in ("lago-02", "lago-03") and not s.get("scene") and not s["shot"].startswith("map-")]
    for s in map(surveyed, FILM + EXTRA + film):
        m = PLACES.get(s["site"]) or (sites.get(s["site"]) or {}).get("matrix")
        if m and s["shot"] != "film-02":
            put = lambda p: tuple(sum(m[i][j] * p[j] for j in range(3)) + m[i][3] for i in range(3))
            for k in s["keys"]:
                a, b = put(k[1]), put(k[2])
                far = hypot(b[0] - a[0], b[1] - a[1])
                if s["shot"].startswith("lago") and far > 35:
                    b = tuple(p + (q - p) * 35 / far for p, q in zip(a, b))
                yield a, b, k[3]
    # No lamp or tree of ours before the two old photographers' cameras: neither picture shows one there.
    m = PLACES["market"]
    for v in (STILLS["market"][k] for k in ("north-east", "south-east")):
        yield *(tuple(sum(m[i][j] * v[p][j] for j in range(3)) + m[i][3] for i in range(3)) for p in ("at", "to")), v["lens"]


def walks(sites):
    """The cameras of the buildings' own moves, in map coordinates."""
    for s in own_moves(sites).values():
        m = PLACES.get(s["site"]) or (sites.get(s["site"]) or {}).get("matrix")
        if m:
            put = lambda p: tuple(sum(m[i][j] * p[j] for j in range(3)) + m[i][3] for i in range(3))
            for k in s["keys"]:
                yield put(k[1]), put(k[2])


if __name__ == "__main__":
    json.dump(table(json.load(open(sys.argv[1]))), open(sys.argv[2], "w"))
