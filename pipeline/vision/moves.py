"""Every camera move, for the short film and for the walk through each building.

python moves.py sites.json shots.json     writes one list that shoot.py and reel.py both read

Points are (seconds, position, target, lens) in metres on each building's own sheet. The market
has no sheet, so its points are measured from the middle of its ring. "grid" points are on the
map. Hours are local solar time. The film is one spring day, 21 April 1938.
"""

import json
import sys
from math import cos, hypot, radians, sin

DAY = "1938-04-21"
GRID = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]


def frame(x, y, z, turn):
    c, s = cos(radians(turn)), sin(radians(turn))
    return [[c, -s, 0, x], [s, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1]]


PLACES = dict(grid=GRID, market=frame(2733.4, -3842.8, 4.10, 17.1))
BAY = [(0, (2836.6, -3970.0, 3.1), (2891.1, -4053.9, -0.4), 35)]
TOWN = [(0, (2760, -4180, 1.0), (2735, -3900, 9.0), 85)]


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
    """Walk round the market ring, looking across it. Angles run from east towards north."""
    out = []
    for i in range(n):
        a = radians(start + (end - start) * i / (n - 1))
        b = a + radians(look)
        out.append((seconds * i / (n - 1), (radius * cos(a), radius * sin(a), z), (7.0 * cos(b), 7.0 * sin(b), up), lens))
    return out


# The film -------------------------------------------------------------------

FILM = [
    shot("film-01", "grid", 12, BAY, 5.0, sky="dusk", trim=[-3.0, -0.2], sea=0.006, warmth=-0.5),
    shot("film-02", "grid", 9, [(0, (2805.0, -3941.5, 3.2), (2811.1, -3936.4, 2.9), 40), (9, (2805.0, -3941.5, 3.2), (2811.1, -3936.4, 9.6), 40)], 5.3, sky="dusk", trim=-0.5, warmth=-0.4, level=False, count=4),
    shot("film-03", "grid", 9, TOWN, 5.35, sky="dusk", trim=-0.6, sea=0.006, warmth=-0.3),
    shot("film-04", "grid", 10, [(0, (3040, -5120, 2.0), (3162, -5354, 12.0), 40), (10, (3045, -5122.5, 2.0), (3163, -5354, 12.0), 40)], 5.95, sky="first", trim=-0.2, sea=0.007),
    shot("film-05", "grid", 12, drift((2640.4, -3953.8, 2.7), (2613.2, -3900.3, 8.4), 35, (0.12, 0, 0), 12), 6.35, sky="clear low", trim=0.4),
    shot("film-06", "grid", 10, [(0, (2752, -4085, 92), (2716, -3850, 6), 35), (10, (2750.2, -4073, 92), (2715, -3840, 6), 35)], 6.7, sky="clear low"),
    shot("film-07", "customs", 9, [(0, (-13.7, -3.1, 1.65), (3.9, 3.35, 4.0), 32), (9, (-9.4, -1.6, 1.65), (3.8, 3.5, 3.9), 32)], 16.7, sky="clear"),
    shot("film-08", "villa-03", 5, drift((17.4, -8.6, 1.6), (14.8, 4.0, 2.3), 34, (0, 0.10, 0), 5), 7.5, sky="clear"),
    shot("film-09", "palazzina-06", 6, [(0, (26.5, -3.8, 2.05), (21.0, 5.6, 3.65), 32), (6, (26.3, -3.4, 2.7), (21.0, 5.6, 3.45), 32)], 16.1, sky="clear"),
    shot("film-10", "grid", 8, [(0, (2655, -3692, 23.5), (2682, -3730, 5), 35), (8, (2659.4, -3696, 23.5), (2686, -3734, 5), 35)], 8.3, sky="blue"),
    shot("film-11", "regina", 7, drift((1.5, -17.5, 1.1), (0.0, -3.0, 2.3), 34, (0, 0.10, 0), 7), 8.6, sky="blue"),
    shot("film-12", "market", 13, [(0, (-20.6, 22.6, 1.6), (-16.6, 16.6, 2.45), 32), (13, (-10.0, 21.2, 1.6), (-6.0, 15.2, 2.45), 32)], 17.0, sky="clear", trim=-0.4, times=[0, 4.333, 6.5, 8.667, 13]),
    shot("film-13", "market", 7, [(0, (-9.0, -34.0, 1.6), (-18.0, -8.0, 6.4), 30), (7, (-9.0, -33.7, 1.6), (-17.6, -6.0, 13.6), 32)], 10.2, sky="high"),
    shot("film-14", "market", 10, ring(8.7, 200, 246, 176), 11.3, sky="high", trim=0.2),
    shot("film-15", "hotel", 14, [(0, (34.4, 3.1, 1.6), (20.0, 2.6, 2.1), 30), (14, (27.2, 3.1, 1.6), (12.0, 2.5, 1.9), 30)], 11.8, sky="high"),
    shot("film-16", "cinema", 8, [(0, (-7.94, 26.6, 2.05), (-7.94, 7.7, 3.5), 28), (8, (-7.94, 24.6, 2.0), (-7.94, 7.7, 3.6), 28)], 12.5, sky="high", lamps=1.0, trim=-1.0),
    shot("film-17", "school", 9, [(0, (49.0, 26.4, 2.25), (56, 26.45, 2.9), 20), (4, (51.0, 26.45, 2.15), (59, 26.45, 3.6), 19), (9, (53.6, 26.45, 2.1), (60.2, 26.45, 9.5), 18)], 13.2, sky="high", level=False, trim=0.3),
    shot("film-18", "palazzina-06", 8, [(0, (15.55, 4.72, 5.35), (18.7, 1.9, 4.95), 20), (8, (16.6, 3.9, 5.35), (18.9, 1.7, 4.95), 20)], 13.5, sky="high", trim=0.8),
    shot("film-19", "workers-13", 12, [(0, (4.2, 4.35, 2.42), (1.2, 2.3, 1.9), 28), (12, (3.75, 4.05, 2.40), (1.0, 2.2, 1.9), 28)], 13.7, sky="high", trim=0.4),
    shot("film-20", "grid", 9, BAY, 13.9, sky="high", trim=0.35, colour=0.55, sea=0.006),
    shot("film-21", "market", 8, drift((-40.0, -9.0, 1.7), (-19.6, -4.1, 15.8), 110, (0.02, 0, 0)), 14.1, sky="high"),
    shot("film-22", "townhall", 12, [(0, (38.0, -6.4, 1.6), (19.0, 9.5, 4.6), 28), (12, (30.4, -5.6, 1.6), (15.0, 9.5, 5.0), 28)], 14.6, sky="blue", trim=1.0),
    shot("film-23", "workers-15", 8, [(0, (5.6, -8.8, 1.6), (6.4, 1.5, 2.9), 30), (8, (5.4, -4.4, 1.6), (6.2, 1.5, 2.8), 30)], 15.0, sky="blue"),
    shot("film-24", "church", 7, [(0, (-13.5, -36.5, 1.65), (2.6, 2.0, 8.6), 30), (7, (-16.6, -34.7, 1.65), (2.2, 2.0, 8.8), 30)], 15.3, sky="blue"),
    shot("film-25", "church", 11, drift((-5.2, -17.6, 1.65), (0.0, 1.45, 13.4), 70, (0.04, 0, 0), 11), 15.5, sky="blue"),
    shot("film-26", "barracks", 11, [(0, (39.0, -17.5, 1.7), (12.0, 0, 5.4), 32), (11, (30.6, -16.0, 1.7), (3.0, 0, 5.6), 32)], 14.6, sky="blue", trim=0.35),
    shot("film-27", "barracks", 9, drift((-2.8, 2.5, 13.05), (-10.4, 4.6, 12.6), 24, (-0.10, 0.0, 0), 9), 16.0, sky="blue"),
    shot("film-28", "warehouse-25", 10, drift((-22.0, 18.0, 1.7), (-8.4, 18.0, 4.0), 40, (0.05, 0, 0), 10), 16.6, sky="clear"),
    shot("film-29", "barracks", 11, [(0, (19.0, 7.4, 2.4), (-8.0, 7.6, 2.3), 24), (11, (14.0, 7.42, 2.4), (-12.0, 7.6, 2.3), 24)], 16.9, sky="clear"),
    shot("film-30", "ginnasio", 8, [(0, (42.9, -4.1, 1.6), (25.0, 5.4, 4.2), 28), (4, (41.0, -6.4, 1.6), (25.0, 5.4, 4.2), 28), (8, (38.6, -8.2, 1.6), (25.0, 5.4, 4.2), 28)], 17.2, sky="clear low"),
    shot("film-31", "airmen", 5, drift((21.95, -49.0, 1.95), (21.95, 0.0, 5.4), 38, (0, 0.12, 0), 5), 17.3, sky="clear low"),
    shot("film-32", "club", 8, [(0, (6.6, 24.8, 1.6), (-7.2, 3.6, 4.9), 32), (4, (4.4, 23.8, 1.6), (-8.0, 3.4, 4.9), 32), (8, (2.1, 22.7, 1.6), (-9.0, 3.2, 4.8), 32)], 17.5, sky="clear low"),
    shot("film-33", "school", 11, [(0, (72, -14, 4.0), (49, 14, 5.0), 28), (6, (80, -21, 9), (48, 15, 4.4), 28), (11, (90, -29, 17), (44, 16, 3.4), 29)], 17.9, sky="first", lamps=1.0),
    shot("film-34", "hotel", 8, drift((66.0, 19.0, 1.65), (39.0, -0.4, 6.6), 30, (-0.10, 0.03, 0)), 18.45, sky="dusk", lamps=1.0, trim=-0.2, warmth=-0.6),
    shot("film-35", "market", 9, [(0, (-30.0, -20.0, 1.6), (-20.0, -9.0, 2.6), 30), (9, (-30.0, -20.0, 1.6), (-19.0, -6.0, 9.8), 32)], 18.55, sky="dusk", lamps=1.0, trim=-0.6),
    shot("film-36", "cinema", 5, drift((-17.6, 58.6, 1.5), (-7.9, 37.0, 5.0), 29, (0.06, -0.08, 0), 5), 18.75, sky="dusk", lamps=1.0, trim=0.2),
    shot("film-37", "grid", 9, BAY, 19.1, sky="dusk", trim=-1.6, sea=0.006, lamps=1.0, warmth=-0.6),
    shot("film-38", "grid", 14, TOWN, 19.4, sky="dusk", trim=-1.9, sea=0.006, lamps=1.0, warmth=-0.7),
]

# The walks ------------------------------------------------------------------
# Each entry is a move of the film, a move that the building's own file describes, or one written here.

EXTRA = [
    shot("school-1-street", "school", 9, [(0, (70.0, -19.5, 1.65), (44.0, 9.0, 4.6), 28), (9, (63.5, -14.6, 1.65), (45.5, 9.0, 4.4), 28)], 15.6, "1939-03-21", sky="blue"),
    shot("school-2-portico", "school", 9, [(0, (50.9, -7.0, 1.65), (51.0, 10, 3.4), 27), (4.5, (51.0, -0.6, 1.75), (51.0, 14, 3.2), 26), (9, (51.05, 5.6, 2.2), (51.0, 18.5, 2.5), 25)], 15.6, "1939-03-21", sky="blue"),
    shot("school-3-fan", "school", 8, [(0, (60.8, 7.2, 1.65), (53.3, 17.2, 1.6), 28), (8, (57.4, 10.4, 1.65), (52.0, 17.6, 1.5), 28)], 15.6, "1939-03-21", sky="blue"),
    shot("school-4-ring", "school", 9, [(0, (56.0, 20.0, 2.25), (60.8, 22.6, 2.3), 22), (3, (59.2, 22.0, 2.25), (61.0, 28.0, 2.3), 22), (9, (60.6, 26.4, 2.25), (58.6, 32.0, 2.3), 22)], 15.6, "1939-03-21", sky="blue"),
    shot("school-5-row", "school", 9, [(0, (4.0, -8.6, 1.65), (28, 5, 3.6), 28), (9, (11.5, -7.6, 1.65), (34, 5, 3.9), 28)], 15.6, "1939-03-21", sky="blue"),
    shot("market-1-tower", "market", 9, [(0, (-33.0, -33.0, 1.65), (-16.0, -7.0, 8.6), 27), (9, (-28.4, -27.0, 1.65), (-16.0, -7.0, 8.0), 27)], 16.2, "1939-03-21", sky="blue"),
    shot("market-2-loggia", "market", 9, [(0, (-13.4, -11.2, 1.65), (-24.0, -10.6, 2.0), 26), (9, (-18.6, -11.0, 1.65), (-26.0, -9.0, 1.9), 26)], 16.2, "1939-03-21", sky="blue"),
    shot("market-3-ring", "market", 10, ring(9.0, 150, 196, 176), 12.6, "1939-05-21", sky="high"),
]


# Rooms need more than the meter gives, because it holds back for the bright windows.
TRIM = {"hotel-4-salone": 3.4, "hotel-5-restaurant": 1.2, "villa-03-living": 2.0, "workers-13-kitchen": 2.6}


def own_moves(sites):
    """The moves that each building's own file describes, in the same form as those above."""
    out = {}
    for site, note in sites.items():
        for s in note["shots"]:
            light = s.get("light", {})
            keys = [tuple(k) for k in s["keys"]]
            out[s["shot"]] = shot(s["shot"], site, keys[-1][0] or 8, keys, light.get("hour", 16.0), light.get("day", "1939-03-28"), sky=light.get("sky") or "blue", trim=TRIM.get(s["shot"], 0.0), **{k: s[k] for k in ("stops",) if k in s}, **({"lamps": 1.0} if s.get("lamps") else {}))
    return out


WALKS = dict(
    school=["school-1-street", "school-2-portico", "school-3-fan", "school-4-ring", "school-5-row"],
    market=["market-1-tower", "market-2-loggia", "market-3-ring"],
    cinema=["cinema-1-approach", "cinema-2-steps", "cinema-3-portico", "cinema-5-hall"],
    hotel=["hotel-1-square", "hotel-3-portico", "hotel-4-salone", "hotel-5-restaurant"],
    townhall=["townhall-1-piazza", "townhall-2-portico", "townhall-3-wing", "townhall-5-court"],
    church=["church-1-approach", "church-2-bells", "church-4-door", "church-5-nave"],
    customs=["customs-1-approach", "customs-3-entrance", "customs-2-sea-front", "customs-5-hall"],
    barracks=["barracks-1-quay", "barracks-2-door", "barracks-4-corridor", "barracks-5-dormitory"],
    hospital=["hospital-1-approach", "hospital-2-doors", "hospital-3-stair", "hospital-4-court"],
    regina=["regina-1-approach", "regina-2-portal", "regina-3-curve"],
    gonia=["store-1-gate", "casarossa-1-front", "casarossa-2-porch", "gonia-1-customs"],
    villas=["villa-03-street", "villa-03-living", "villa-01-corner", "villa-02-street"],
    palazzine=["palazzina-05-walk", "palazzina-06-bay", "palazzina-09-curve"],
    workers=["workers-15-sea", "workers-13-walk", "workers-13-kitchen"],
    club=["club-1-landing", "club-2-doors"],
    ginnasio=["ginnasio-1-prow", "ginnasio-2-long-side"],
    balilla=["balilla-1-arches"],
)


def table(sites):
    """All shots by name, with grid matrices, ready for shoot.py and reel.py."""
    own = own_moves(sites)
    out = {}
    for s in [*own.values(), *EXTRA, *FILM]:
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
    """Every move written in this file, in map coordinates. town.py keeps trees and scrub out of them."""
    for s in FILM + EXTRA:
        m = PLACES.get(s["site"]) or (sites.get(s["site"]) or {}).get("matrix")
        if m and s["shot"] != "film-02":
            put = lambda p: tuple(sum(m[i][j] * p[j] for j in range(3)) + m[i][3] for i in range(3))
            for k in s["keys"]:
                yield put(k[1]), put(k[2])


if __name__ == "__main__":
    json.dump(table(json.load(open(sys.argv[1]))), open(sys.argv[2], "w"))
