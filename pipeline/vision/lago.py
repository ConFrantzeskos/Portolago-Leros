"""The film "Portolago": its shots in order, what is in them, and what is written over them.

Each entry gives a camera move in the coordinates of one building ("grid" is the town map), the hour, who walks where,
and the words with the seconds at which they show. text is a list of (from, to, words, facts)."""

from math import cos, hypot, pi, radians, sin

NOT_CAMERA = ("gloss", "cast", "text", "note", "floor", "probe_at", "fill", "sun_tint", "fill_tint", "grade", "like", "scene", "sound", "join", "into", "under", "of", "skip")


def round_ring(radius, start, end, look, z, up, lens, seconds, n, ahead=None):
    """Follow the market ring at a steady pace. Angles in degrees from east towards north; look is how far ahead round the ring the eye rests."""
    out = []
    for i in range(n):
        a = radians(start + (end - start) * i / (n - 1)); b = a + radians(look); r = ahead or radius
        out.append((seconds * i / (n - 1), (radius * cos(a), radius * sin(a), z), (r * cos(b), r * sin(b), up), lens))
    return out


def file(who, take, a, b, n, gap, rank=0.75, speed=None, **more):
    """Men in two ranks, one pair behind the other, marching from a to b."""
    d = ((b[0] - a[0]), (b[1] - a[1])); L = (d[0] ** 2 + d[1] ** 2) ** .5; d = (d[0] / L, d[1] / L); out = []
    for i in range(n):
        back, side = (i // 2) * gap, (i % 2 - .5) * rank; o = (-d[0] * back - d[1] * side, -d[1] * back + d[0] * side); w = who[i % len(who)]
        out.append(dict(who=w, take=take[i % len(take)] if isinstance(take, (list, tuple)) else take, path=[(a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1])], start=(0.02 * ((i * 7) % 5)) % 1, **more))
    return out


# The sea wall's edge on the map, west to east, for anything that walks beside it.
QUAY = [(2640, -3949.5), (2660, -3945.5), (2680, -3942), (2700, -3940), (2720, -3939.6), (2740, -3941), (2760, -3944), (2780, -3949), (2800, -3954.3), (2820, -3960), (2840, -3966.5), (2860, -3975), (2880, -3987.5), (2900, -4001.5)]


def quay(x, back=1.6):
    """A place on the promenade, back metres in from the water."""
    for (x0, y0), (x1, y1) in zip(QUAY, QUAY[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0); d = ((x1 - x0), (y1 - y0)); L = (d[0] ** 2 + d[1] ** 2) ** .5
            return (x - d[1] / L * back, y0 + (y1 - y0) * t + d[0] / L * back)


def stroll(x0, x1, back=1.6, n=6):
    return [quay(x0 + (x1 - x0) * i / (n - 1), back) for i in range(n)]


def procession():
    """The evening walk of shot 22: who crosses the middle of the picture, when, how far from the water, and which way.

    The camera goes west along the promenade a little faster than people stroll. Those who come towards it pass quickly;
    those who go its way stay with it a long time, as in a procession seen from a slow carriage."""
    seconds = 18.0

    def middle(t, back):
        """Where the camera's line of sight meets the strip that lies back metres from the water."""
        k = t / seconds; ex, ey, lx, ly = 2783 - 26 * k, -3933 + 4 * k, 2777 - 27 * k, -3951 + 4 * k; x = lx
        for _ in range(4): y = quay(x, back)[1]; x = ex + (lx - ex) * (y - ey) / (ly - ey)
        return x

    def group(when, back, speed, *people):
        """speed is towards the east; people are (who, take, metres behind, metres nearer the camera, more)."""
        out = []
        for i, (who, take, behind, near, *more) in enumerate(people):
            more = more[0] if more else {}; sign = 1 if speed > 0 else -1; b = back + near; x = middle(when, back) - sign * behind; x0, x1 = x - speed * when, x + speed * (seconds - when)
            x0, x1 = (min(max(v, 2641.0), 2899.0) for v in (x0, x1)); out.append(dict(who=who, take=take, path=stroll(x0, x1, b, 9), start=(0.37 * i + 0.13 * when) % 1, **more))
        return out

    stand = lambda x, back, who, take, face: dict(who=who, take=take, hold=True, face=face, path=[quay(x, back)])
    return (
        group(1.2, 3.0, 1.5, ("sailor_navy", "07_01", 0, 0), ("sailor_navy_tall", "07_02", 0.3, 0.75))
        + group(9.0, 2.0, -1.10, ("she", "16_31", 0, 0))
        + group(13.5, 2.9, -1.03, ("officer_dark", "12_01", 0, 0), ("wife_blue", "12_03", 0.05, 0.62))
        + group(3.6, 4.6, 1.15, ("carabiniere", "07_03", 0, 0), ("carabiniere", "07_04", 0.05, 0.8))
        + group(5.9, 1.7, 1.12, ("priest", "07_05", 0, 0))
        + group(7.8, 4.0, 3.2, ("boy", "09_01", 0, 0, dict(rate=0.85)), ("girl", "09_02", 1.3, 0.5, dict(rate=0.85)))
        + group(9.9, 3.6, 1.5, ("airman", "07_01", 0, 0), ("airman_officer", "07_02", 0.2, 0.75), ("airman", "08_02", 2.3, 0.3, dict(rate=0.86)))
        + group(12.0, 4.4, 1.12, ("evening", "07_05", 0, 0), ("wife_print", "16_32", 0.1, 0.62))
        + group(14.6, 3.2, 1.26, ("worker", "16_15", 0, 0, dict(push="bicycle")))
        + group(16.6, 4.7, 1.12, ("man_linen", "07_04", 0, 0), ("officer_navy", "07_03", 0.05, 0.75))
        + group(17.6, 2.6, 1.0, ("wife_white", "12_01", 0, 0), ("girl", "12_03", 0.1, 0.6))
        + [stand(2771.0, 1.0, "sailor_navy", "40_10", 205), stand(2770.1, 1.15, "sailor_blue", "40_11", 150), stand(2758.2, 0.95, "widow", "40_12", 190), stand(2752.0, 1.0, "man_dark", "40_10", 170), stand(2751.1, 1.2, "man_grey", "40_11", 110)]
        + [dict(driver=True, prop="balilla black", path=[(2728, -3930.2), (2760, -3932.6), (2806, -3944.6)], times=[7.0, 12.0, 19.0])]
    )


def round_dance(n=14, radius=4.2, centre=(56.0, 26.45)):
    """Hand in hand round the school court, one behind the other."""
    who = ["dancer_a", "dancer_c", "dancer_b", "dancer_d"]
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        out.append(dict(who=who[i % 4], take="16_31", pace=0.9, turn=40, start=(i * 0.29) % 1, path=[(centre[0] + radius * cos(a + j * 0.16), centre[1] + radius * sin(a + j * 0.16)) for j in range(26)], ring=dict(centre=centre, radius=radius, n=n, beat=0.0)))
    return out


POSTER = "lago-13"
LAST_WORDS = "The town was rebuilt on a computer from the original plans and photographs."
CREDITS = ("Most of the town was designed by Rodolfo Petracco and Armando Bernabiti.",)

COOL = dict(warmth=-1.1, colour=0.62)
W1, W2, W3, W4 = "16_15", "07_01", "08_01", "12_01"

# The market's fixed frame: inside the ring, looking along it to the south gate. People cross from the garden and go out into the light.
RING = [(0, (-7.41, -7.83, 1.45), (1.06, -12.06, 2.05), 27)]


def through(*people, start=0.0):
    """People leaving by the south gate: (who, take, seconds ahead of the first, metres to the right of the path's middle)."""
    out = []
    for i, (who, take, ahead, side) in enumerate(people):
        y0 = -4.2 - 1.35 * (start + ahead)
        out.append(dict(who=who, take=take, start=(0.31 * i) % 1, path=[(-1.0 - side + 0.4 * k / 8, y0 - 14.0 * k / 8) for k in range(9)]))
    return out


FILM = [
    # Before ------------------------------------------------------------------------------------------------------------
    dict(shot="lago-01", site="grid", seconds=12, keys=[(0, (2839.4, -3962.2, 3.1), (2893.9, -4046.1, -0.4), 35)], hour=5.0, sky="dusk", trim=[-3.0, -0.2], sea=0.006, warmth=-0.5, count=1,
         text=[(3.5, 11, "Lakki is a town on the Greek island of Leros. Its bay is so nearly closed to the sea that it looks like a lake.", "F01")]),
    dict(shot="lago-02", join=1.5, site="grid", seconds=11, keys=[(0, (2960, -4330, 2.2), (2990, -4338, 3.0), 28)], hour=6.3, sky="clear low", warmth=0.7, trim=0.2, scene="marsh", count=1,
         text=[(1.5, 8.5, "Before the town was built, the land behind the bay was marshy. In winter much of it lay under water.", "F02")]),
    dict(shot="lago-03", join=1.0, site="grid", seconds=8, keys=[(0, (2906.6, -3924.6, 4.2), (2905.39, -3919.75, 12.86), 20), (4, (2906.6, -3924.6, 4.2), (2903.32, -3916.88, 9.65), 20), (8, (2906.6, -3924.6, 4.2), (2901.37, -3916.22, 5.76), 20)], hour=8.6, sky="clear", trim=0.45, level=False, count=4,
         text=[(1, 7.5, "Italy took Leros in 1912 and later built a naval base here. Eucalyptus trees were planted to dry the ground.", "F03 F05")]),
    dict(shot="lago-04", join=1.5, site="grid", seconds=9, keys=[(0, (2760, -4180, 1.0), (2735, -3900, 9.0), 85)], hour=5.35, sky="dusk", trim=-0.6, sea=0.006, warmth=-0.3, count=1, text=[(2, 8, "PORTOLAGO", "title")]),
    # Ambition ----------------------------------------------------------------------------------------------------------
    dict(shot="lago-05", join="dip", site="grid", seconds=10, keys=[(0, (3042, -5121, 2.0), (3162.4, -5354, 15.0), 40), (10, (3042.3, -5121.1, 2.0), (3162.6, -5354, 15.0), 40)], hour=6.7, sky="clear low", trim=0.45, sea=0.007, count=2,
         cast=[dict(prop="gabbiano", air=True, path=[(3190, -5262), (3140, -5215), (3083, -5168), (3030, -5140)], times=[0, 3.4, 7.2, 10], z=[21, 17, 14.5, 14], roll=[-9, -7, -3, 0], pitch=[1, 1, 0, -1])],
         text=[(1.5, 8.5, "In 1923 Italy started building a base for seaplanes at Lepida, on the other side of the bay.", "F06")]),
    dict(shot="lago-06", site="grid", seconds=15, keys=[(0, (2786, -4085, 2.2), (2748, -3930, 6.0), 24), (4, (2775, -4040, 2.0), (2742, -3925, 7.0), 24), (8, (2759, -3992, 3.4), (2734, -3905, 8.0), 24), (11.5, (2742, -3958, 9.0), (2726, -3885, 9.0), 24), (15, (2729, -3932, 19.0), (2720, -3860, 9.0), 24)], hour=8.8, sky="blue", sea=0.012, count=11, level=False,
         cast=[dict(who="sailor_navy", take=W1, path=stroll(2768, 2752)), dict(who="sailor_navy_tall", take=W2, path=stroll(2768.8, 2752.8, 2.4), start=.3), dict(who="officer_dark", take=W3, path=stroll(2716, 2734), start=.2), dict(who="wife_blue", take=W4, path=stroll(2715.2, 2733.2, 2.5), start=.6),
               dict(who="man_linen", take=W1, path=[(2738, -3921), (2716, -3914)], start=.5), dict(who="sailor_navy", take=W2, path=[(2705, -3912), (2722, -3922)], start=.1), dict(who="worker", take=W3, path=[(2742, -3933), (2727, -3926)], start=.7), dict(prop="millecento cream", path=[(2790, -3943), (2700, -3931)])],
         text=[(1.3, 7.3, "In 1932 the Italian governor, Mario Lago, asked Mussolini for 15 million lire to build a town here.", "F10"), (8, 14.3, "Lago promised “a small town, military in character, but pleasant and smiling.”", "F11")]),
    # The ground they were given. It stands where the ring of the market will be, and the next picture looks straight down on that ring.
    dict(shot="lago-43", site="grid", scene="cement", seconds=8, keys=[(0, (2745, -3870.0, 2.1), (2738, -3893.0, 1.9), 50)], hour=7.7, sky="clear", count=1,
         text=[(0.4, 7.7, "Local people remember farmers being paid to carry cement across fields that had once been their own.", "F112")]),
    dict(shot="lago-07", site="grid", seconds=11, keys=[(0, (2740.0, -3846.4, 58), (2740.06, -3846.0, 0), 35), (11, (2740.0, -3846.4, 66), (2739.99, -3846.0, 0), 35)], hour=7.7, sky="clear", count=3, level=False,
         cast=file(["sailor_navy", "sailor_navy_tall"], ["07_01", "07_02", "16_15", "08_01"], (2755.0, -3862.5), (2752.6, -3846.0), 12, 1.45, rate=1.0) + [dict(who="she", take="16_31", path=[(2727.5, -3863.6), (2742.5, -3861.6)]), dict(who="priest", take=W3, path=[(2748, -3829.5), (2736, -3825.8)], start=.4), dict(who="worker", take="16_15", push="bicycle", path=[(2752, -3866.5), (2734, -3867.0)])],
         text=[(1.5, 9.5, "Two architects, Rodolfo Petracco and Armando Bernabiti, designed most of the town. Its first buildings opened in November 1933.", "F14 F77")]),
    # The town ----------------------------------------------------------------------------------------------------------
    dict(shot="lago-08", join=1.0, site="hotel", seconds=10, keys=[(0, (34.4, 2.9, 1.30), (20.0, 2.4, 1.75), 26), (10, (22.4, 2.9, 1.30), (8.0, 2.4, 1.75), 26)], hour=9.4, sky="high", count=6, floor=1.75,
         cast=[dict(who="she", take="16_31", rate=0.86, path=[(30.0, 2.45), (16.0, 2.45)])],
         text=[(1.5, 9.5, "The hotel opened on 21 April 1938, the day when Fascist Italy celebrated the founding of Rome. It had nineteen rooms and a billiard room.", "F26")]),
    dict(shot="lago-09", site="grid", seconds=7, keys=[(0, (2689, -3931.5, 2.35), (2735, -3893, 5.6), 27)], hour=9.7, sky="high", count=1,
         cast=[dict(who="officer_dark", take=W3, path=[(2706, -3919), (2714.5, -3915.5)]), dict(who="officer_navy", take=W1, path=[(2706.4, -3919.8), (2714.9, -3916.3)], start=.5), dict(who="sailor_navy", take=W2, path=[(2722, -3912), (2713, -3907.5)]), dict(who="sailor_blue", take=W4, path=[(2723, -3911.4), (2714, -3906.9)], start=.3), dict(who="wife_print", take=W3, path=[(2716, -3904.9), (2724.5, -3903.0)], start=.2), dict(who="carabiniere", take="40_10", hold=True, face=215, path=[(2712.5, -3905.4)]), dict(prop="balilla black", path=[(2752, -3931), (2697, -3927)])],
         text=[(0.6, 6.6, "This film shows the town when it was new, along with buildings that were planned but never built.", "F28 F58")]),
    dict(shot="lago-10", site="grid", seconds=13, keys=[(0, (2836.0, -3893.3, 3.20), (2825.0, -3888.4, 3.6), 30), (6.5, (2827.2, -3892.0, 3.20), (2816.2, -3887.3, 3.6), 30), (13, (2818.4, -3891.3, 3.20), (2807.4, -3888.0, 3.6), 30)], hour=10.1, sky="clear", trim=0.3, count=8, floor=1.77,
         cast=[dict(who="she", take="16_31", path=[(2829.0, -3889.6), (2820, -3888.5), (2811.5, -3888.0)]), dict(who="sailor_navy", take=W1, path=[(2806.5, -3888.6), (2816, -3889.2), (2823, -3890.0)], start=.4), dict(who="sailor_navy_tall", take=W2, path=[(2806.0, -3889.4), (2816, -3890.0), (2823, -3890.8)], start=.1), dict(who="officer_dark", take=W3, path=[(2800, -3889.0), (2815, -3888.2)], start=.6), dict(who="wife_blue", take=W4, path=[(2799.4, -3888.2), (2814.4, -3887.4)], start=.2), dict(who="man_grey", take=W3, path=[(2822, -3893.0), (2806, -3892.6)], start=.3), dict(who="worker", take="40_12", hold=True, face=170, path=[(2809.0, -3886.6)])],
         text=[(1.5, 9.5, "This was the main shopping street. Greeks owned all of its seven buildings except one, which housed the Fascist club.", "F21")]),
    dict(shot="lago-11", site="grid", seconds=6, keys=[(0, (2829.5, -3890.4, 3.1), (2806.0, -3897.0, 3.35), 75), (6, (2829.0, -3890.5, 3.1), (2806.0, -3897.0, 3.35), 75)], hour=16.4, sky="clear", count=2, cast=[dict(who="she", take="40_11", hold=True, face=200, path=[(2811.0, -3896.0)])]),
    dict(shot="lago-12", site="market", seconds=8, keys=[(0, (-8.5, -34.0, 0.55), (-17.2, -8.0, 9.6), 24), (8, (-8.9, -33.0, 0.55), (-17.2, -8.0, 9.6), 24)], hour=10.3, sky="high", count=2,
         cast=[dict(who="soldier", take=W1, path=[(-4, -25), (-16, -23)]), dict(who="soldier2", take=W2, path=[(-3.4, -24.2), (-15.4, -22.2)], start=.5), dict(who="wife_white", take=W4, path=[(-22, -24.5), (-11, -25.5)]), dict(who="girl", take=W3, path=[(-22.8, -25.2), (-11.8, -26.2)], start=.3)],
         text=[(1, 6.5, "The market was finished in 1936. Its clock tower also holds a water tank.", "F22")]),
    dict(shot="lago-13", site="market", seconds=12, keys=round_ring(10.79, 196, 262, 30, 1.32, 1.5, 22, 12, 8), hour=10.9, sky="high", trim=-0.1, count=8, floor=2.12, gloss=0.6,
         cast=[dict(who="she", take="16_31", path=[(10.79 * cos(radians(a)), 10.79 * sin(radians(a))) for a in range(218, 290, 4)])],
         text=[(1.5, 8.5, "Inside the market, sixteen columns stand in a ring around a garden that is open to the sky.", "F25")]),
    dict(shot="lago-14", site="market", seconds=7, keys=RING, hour=11.6, sky="high", trim=0.4, count=1, floor=2.12, gloss=0.6,
         cast=through(("sailor_navy", W1, 1.6, 0.0), ("sailor_navy_tall", W2, 1.3, 0.75), ("airman", W3, -1.6, 0.2), start=0.6)
         + [dict(who="officer_dark", take=W3, path=[(-1.9, -20.0), (-1.5, -13.0), (1.6, -10.6), (6.4, -8.0)]), dict(who="wife_blue", take=W4, path=[(-1.2, -20.6), (-0.8, -13.4), (2.0, -11.3), (6.9, -8.8)], start=.5),
            dict(who="wife_print", take="40_11", hold=True, face=300, path=[(7.6, -9.6)]), dict(who="widow", take="40_12", hold=True, face=240, path=[(9.2, -7.6)])],
         text=[(0.8, 6.3, "1938", "date")]),
    dict(shot="lago-15", site="school", seconds=11, keys=[(0, (47.6, 26.4, 1.20), (58.0, 26.45, 2.1), 20), (5, (50.4, 26.45, 1.24), (60, 26.45, 3.0), 19), (11, (53.4, 26.45, 1.34), (60.2, 26.45, 9.2), 18)], hour=9.4, sky="high", level=False, trim=0.2, count=7, floor=2.0,
         cast=[dict(who="girl", take="09_01", path=[(56.0 + 3.1 * cos(radians(a)), 26.45 + 3.1 * sin(radians(a))) for a in range(200, 720, 10)]), dict(who="boy", take="09_02", path=[(56.0 + 3.0 * cos(radians(a)), 26.45 + 3.0 * sin(radians(a))) for a in range(170, 690, 10)], start=.4), dict(who="boy", take="09_03", path=[(56.0 + 3.3 * cos(radians(a)), 26.45 + 3.3 * sin(radians(a))) for a in range(130, 650, 10)], start=.7), dict(who="girl", take="40_12", hold=True, face=270, path=[(60.0, 28.4)])],
         text=[(1.5, 9, "The school was built where an older Greek church, Our Lady of the Lake, had stood.", "F30")]),
    dict(shot="lago-16", site="townhall", seconds=8, keys=[(0, (38.0, -6.4, 1.1), (19.0, 9.5, 5.2), 26), (8, (36.0, -6.1, 1.1), (18.0, 9.5, 5.2), 26)], hour=14.6, sky="blue", trim=1.0, count=4,
         cast=[dict(who="carabiniere", take=W3, path=[(27.0, -1.5), (33.5, -2.4)]), dict(who="carabiniere", take=W1, path=[(27.0, -0.7), (33.5, -1.6)], start=.5), dict(who="man_dark", take=W2, path=[(35, 4.0), (29.0, 6.0)], start=.2), dict(who="officer_navy", take=W4, path=[(35.4, 4.8), (29.4, 6.8)], start=.6)],
         text=[(1, 6, "The town hall and the local offices of the Fascist Party were in the same building.", "F114")]),
    dict(shot="lago-17", site="villa-03", seconds=7, keys=[(0, (17.4, -8.6, 1.3), (14.8, 4.0, 2.3), 32), (7, (18.6, -8.2, 1.3), (15.4, 4.0, 2.3), 32)], hour=8.4, sky="clear", count=5, cast=[dict(who="wife_white", take=W4, path=[(20.5, -5.3), (12.6, -5.9)]), dict(who="girl", take=W3, path=[(20.8, -4.6), (12.9, -5.2)], start=.4)],
         text=[(0.8, 6.4, "Officers lived in villas with two flats each, and petty officers in blocks of four flats.", "F16")]),
    dict(shot="lago-18", join=1.0, site="grid", seconds=7, keys=[(0, (2648, -3686, 16.0), (2684, -3732, 2.3), 26), (7, (2656.9, -3695.3, 19.7), (2693.3, -3741.3, 2.3), 26)], hour=8.3, sky="blue", trim=[1.0, 0.0], count=5, cast=[dict(prop="balilla cream", path=[(2700, -3770), (2676, -3712)])],
         text=[(1, 6.2, "Military rules required the houses to be spread out, so that trees could hide them.", "F17")]),
    dict(shot="lago-19", site="workers-13", seconds=6, keys=[(0, (1.25, 2.1, 2.45), (3.7, 4.5, 1.70), 20), (6, (1.40, 2.22, 2.43), (3.72, 4.5, 1.72), 20)], hour=15.5, sky="high", trim=1.15, warmth=-0.6, colour=0.82, count=2),
    # The evening walk --------------------------------------------------------------------------------------------------
    dict(shot="lago-20", site="barracks", seconds=6, keys=[(0, (39.0, -17.5, 0.75), (12.0, 0, 5.4), 28), (6, (37.1, -17.2, 0.75), (10.4, 0, 5.4), 28)], hour=14.6, sky="blue", trim=0.35, count=4, cast=file(["sailor_navy", "sailor_navy_tall", "sailor_navy", "sailor_blue"][:3], ["07_01", "16_15", "08_01", "07_02", "12_01"], (17.0, -9.6), (31.5, -11.6), 14, 1.6, rank=0.9)),
    dict(shot="lago-21", site="barracks", seconds=5, keys=[(0, (-2.75, 2.35, 13.0), (-10.2, 5.2, 12.55), 22), (5, (-3.35, 2.40, 13.0), (-10.8, 5.2, 12.55), 22)], hour=9.6, sky="clear", trim=0.5, warmth=-1.0, count=3),
    dict(shot="lago-22", join=1.0, site="grid", seconds=18, keys=[(0, (2783, -3933.0, 3.0), (2777, -3951, 3.0), 62), (18, (2757, -3929.0, 3.0), (2750, -3947, 3.0), 62)], hour=17.6, sky="clear low", trim=0.1, sea=0.010, count=10, cast=procession(),
         text=[(2, 10, "Before the Italians came, there was only a small village here and no road along the shore. This promenade was part of the new town.", "F97")]),
    dict(shot="lago-23", site="grid", seconds=6, keys=[(0, (2797.5, -3947.6, 2.75), (2782, -3946.4, 2.65), 85), (6, (2796.9, -3947.6, 2.75), (2781.4, -3946.4, 2.65), 85)], hour=17.7, sky="clear low", trim=0.55, sea=0.010, count=2, cast=[dict(who="she", take="40_12", hold=True, face=210, path=[quay(2783.5, 1.2)])]),
    dict(shot="lago-24", site="cinema", seconds=9, keys=[(0, (-17.6, 58.6, 1.2), (-7.4, 37.0, 5.2), 25), (9, (-16.6, 57.0, 1.2), (-7.4, 37.0, 5.2), 25)], hour=18.75, sky="dusk", lamps=2.2, wet=1.0, trim=0.7, count=5, cast=[],
         text=[(1, 7.5, "The cinema opened in October 1938, with a speech by the governor from the balcony of the hotel.", "F29")]),
    dict(shot="lago-25", join=1.0, site="market", seconds=7, keys=[(0, (-30.0, -20.0, 1.6), (-20.0, -9.0, 3.6), 30), (7, (-29.6, -20.0, 1.6), (-19.6, -9.0, 3.6), 30)], hour=18.55, sky="dusk", lamps=2.2, wet=1.0, trim=-0.1, count=3, cast=[dict(who="evening", take=W3, path=[(-21, -15.5), (-26.0, -12.0)]), dict(who="she", take="16_31", path=[(-20.6, -14.8), (-25.6, -11.3)], start=.5)]),
    # War ---------------------------------------------------------------------------------------------------------------
    dict(shot="lago-26", join="dip", site="church", seconds=9, day="1940-10-20", keys=[(0, (-10.0, -21.6, 1.35), (2.4, 2.0, 9.0), 20), (9, (-10.9, -20.7, 1.35), (2.3, 2.0, 9.0), 20)], hour=15.3, sky="high", count=4, **COOL,
         text=[(1, 8.3, "Italy was now at war with Britain. In October 1940 British bombs hit the church. An Italian report gave 34 dead in the raid.", "F80")]),
    dict(shot="lago-27", join=1.0, site="villa-03", seconds=9, day="1943-09-08", keys=[(0, (25.12, 1.54, 1.52), (24.09, 4.06, 1.62), 48), (9, (25.02, 1.78, 1.52), (24.06, 4.06, 1.62), 48)], hour=18.35, sky="dusk", lamps=1.0, trim=-0.8, count=4, sea=0.0, wind=0.0, focus=(4.0, 2.55), smoke=(24.598, 2.684, 1.402),
         text=[(1, 8.3, "On 8 September 1943 the radio announced that Italy had stopped fighting the Allies. The church bells rang until late.", "F81")]),
    dict(shot="lago-28", site="market", like="lago-14", seconds=8, day="1943-09-20", keys=RING, hour=10.2, sky="high", trim=0.65, count=1, floor=2.12, gloss=0.6, **COOL,
         cast=through(("british", W1, 1.8, 0.0), ("british2", W2, 1.5, 0.8), ("sailor_blue", W3, -0.6, -0.1), ("soldier2", W4, -0.9, 0.7), start=0.6)
         + [dict(who="british", take="40_10", hold=True, face=250, path=[(5.6, -10.4)]), dict(who="soldier", take="40_12", hold=True, face=100, path=[(6.3, -11.2)])],
         text=[(0.8, 7.4, "September 1943. British troops arrived a week later. For two months they and the Italians held the island together.", "F31 F82")]),
    dict(shot="lago-29", site="grid", scene="basil", seconds=187 / 24, day="1943-09-26", keys=[(0, (2745, -3942.0, 2.6), (2752, -3960.0, 2.2), 50)], hour=8.4, sky="blue", count=1,
         text=[(0.8, 7.5, "The Greek destroyer Vasilissa Olga was in the bay. A boy of nine was sent out to her with basil for her flag.", "F83")]),
    # No warning: the basil is cut off by the raid. Both pictures are parts of longer shots in raidplan.py, made by raid.py on the same clock.
    dict(shot="lago-44", site="grid", scene="raid", of="raid-04", skip=4.0, seconds=9, day="1943-09-26", keys=[(0, (2806.0, -3951.5, 3.2), (2566.0, -4720.0, 40.0), 50)], hour=9.0, sky="blue", count=1,
         text=[(1.0, 5.5, "Sunday, 26 September 1943. German bombers attacked the bay.", "F33")]),
    dict(shot="lago-45", site="grid", scene="raid", of="raid-07", skip=1.0, seconds=11, day="1943-09-26", keys=[(0, (2412.0, -4290.0, 3.4), (2448.0, -4712.0, 14.0), 100)], hour=9.2, sky="blue", count=1,
         text=[(1.2, 8.2, "The Vasilissa Olga sank within fifteen minutes. About seventy of her crew were killed.", "F116 F122")]),
    # The first moments of the empty bay are silent. The hour is ours, not a witness's.
    dict(shot="lago-30", site="grid", seconds=10, day="1943-09-26", keys=[(0, (2839.4, -3962.2, 3.1), (2893.9, -4046.1, -0.4), 35)], hour=10.5, sky="high", trim=0.35, colour=0.55, warmth=-1.0, sea=0.006, count=1,
         text=[(2.6, 7.6, "The boy was on board when the bombs fell. He swam ashore with a burnt hand.", "F83")]),
    dict(shot="lago-31", site="hospital", seconds=9, day="1943-11-10", keys=[(0, (18.75, -12.6, 5.55), (18.68, 14.0, 5.5), 24), (9, (18.75, -7.6, 5.55), (18.68, 16.0, 5.5), 24)], hour=14.8, sky="high", trim=0.6, count=5, **{**COOL, "warmth": -2.8}, cast=[dict(who="nurse", take="16_31", path=[(18.9, -7.0), (18.5, 6.0)], ground=16.95)],
         text=[(1, 7.5, "That autumn the naval hospital was bombed as well, and the wounded were moved into a tunnel.", "F84")]),
    dict(shot="lago-32", join=1.0, site="grid", seconds=9, day="1943-11-12", keys=[(0, (2708.5, -3846.0, 17.5), (2672, -3700, 25.0), 35), (9, (2707.0, -3845.6, 17.9), (2670.5, -3700, 25.6), 35)], hour=7.5, sky="first", trim=-0.3, count=2, cast=[], **COOL,
         text=[(1, 7.5, "On 12 November 1943 German troops landed on Leros at dawn. Parachutists followed later that day.", "F85")]),
    dict(shot="lago-34", site="market", like="lago-14", seconds=8, day="1943-11-16", keys=RING, hour=15.6, sky="high", trim=0.2, count=1, floor=2.12, gloss=0.6, warmth=-1.8, colour=0.45,
         cast=through(("german", W1, 1.7, 0.0), ("german2", W2, 1.35, 0.8), ("german3", W3, -1.4, 0.3), start=0.6)
         + [dict(who="german2", take="40_11", hold=True, face=215, path=[(0.9, -11.9)])],
         text=[(0.8, 6, "16 November 1943. The British and Italian troops on Leros surrendered.", "F85")]),
    dict(shot="lago-33", join=1.0, site="barracks", seconds=9, keys=[(0, (10.5, -30.0, 1.5), (1.0, 2.0, 18.0), 60)], day="1943-11-17", hour=7.7, sky="first", trim=-0.3, count=1, level=False, **COOL, cast=[dict(thing="flag", pole=False, path=[(0.0, 2.35)], ground=19.73, mast=5.75, skin=0.036, wide=3.4, high=2.27, bearing=245, wind=0.55, lower=[[0, 1], [2.2, 1], [9.4, 0.38]], frames=218)],
         text=[(1, 8, "At dawn the next day, sailors climbed on to the roof of a barracks to take down the Italian flag.", "F86")]),
    dict(shot="lago-35", join=1.0, site="grid", scene="loaf", seconds=9, day="1943-11-20", keys=[(0, (2745, -3942.0, 2.6), (2752, -3960.0, 2.2), 50)], hour=15.2, sky="clear", count=1,
         text=[(1, 8, "Italian prisoners remembered going about five days without rations. People on the island brought them food.", "F88")]),
    dict(shot="lago-36", join=1.0, into=("lago-36b", 4.0, 7.0), site="grid", seconds=9, keys=[(0, (2700.5, -3934.5, 2.6), (2664, -3903, 7.4), 26)], hour=10.8, sky="high", trim=-0.15, count=1, **COOL,
         text=[(1, 6.5, "The wing of the town hall nearest the sea was destroyed in the war and never rebuilt.", "F36")]),
    dict(shot="lago-36b", under=True, site="grid", seconds=9, keys=[(0, (2700.5, -3934.5, 2.6), (2664, -3903, 7.4), 26)], hour=10.8, sky="high", trim=-0.15, count=1, **COOL),
    # After -------------------------------------------------------------------------------------------------------------
    dict(shot="lago-37", join="dip", site="market", like="lago-14", seconds=8, keys=RING, hour=11.9, sky="high", trim=0.85, count=1, floor=2.12, gloss=0.6,
         cast=[dict(who="boy", take="09_01", path=[(-1.6, -23.0), (-1.4, -13.0), (-1.0, -8.6), (0.6, -4.0), (3.5, -1.5)], rate=0.9), dict(who="girl", take="09_03", path=[(-1.0, -24.6), (-0.8, -13.2), (-0.4, -8.9), (1.2, -4.6), (4.0, -2.4)], start=.4, rate=0.9),
          dict(who="man_grey", take=W3, path=[(6.8, -7.9), (2.2, -10.6), (-1.0, -13.0), (-1.2, -18.0)]), dict(who="wife_print", take=W4, path=[(-1.5, -21.5), (-1.2, -13.0), (1.5, -10.4), (6.0, -8.2)], start=.3), dict(who="widow", take="40_12", hold=True, face=240, path=[(9.2, -7.6)])],
         text=[(0.6, 7.4, "On 7 March 1948 Leros and the other Dodecanese islands celebrated joining Greece. Portolago is now called Lakki.", "F41 F42")]),
    dict(shot="lago-38", join=1.0, site="regina", seconds=11, keys=[(0, (26.6, 1.95, 1.75), (4.0, 1.95, 1.95), 26), (11, (15.2, 1.95, 1.75), (-8.0, 1.95, 1.95), 26)], hour=8.3, sky="clear", trim=0.6, warmth=-1.4, colour=0.80, count=7,
         text=[(1, 8, "The Caserma Regina was built as a barracks and finished in 1936. People have lived in it ever since.", "F119")]),
    dict(shot="lago-39", join=1.2, into=("lago-39b", 3.2, 6.2), site="ginnasio", seconds=9, keys=[(0, (42.9, -4.1, 1.3), (25.0, 5.4, 4.2), 26), (9, (40.2, -7.0, 1.3), (25.0, 5.4, 4.2), 26)], hour=17.2, sky="clear low", count=5,
         text=[(1, 7.5, "A secondary school was designed but never built. Its classes were held above the market instead.", "F58")]),
    dict(shot="lago-39b", under=True, site="ginnasio", seconds=9, keys=[(0, (42.9, -4.1, 1.3), (25.0, 5.4, 4.2), 26), (9, (40.2, -7.0, 1.3), (25.0, 5.4, 4.2), 26)], hour=17.2, sky="clear low", count=4),
    dict(shot="lago-40", join=1.0, site="hotel", seconds=9, keys=[(0, (66.0, 19.0, 1.4), (39.0, -0.4, 6.6), 28), (9, (64.4, 18.0, 1.4), (39.0, -0.4, 6.6), 28)], hour=18.45, sky="dusk", lamps=2.2, wet=1.0, trim=-0.2, warmth=-0.6, count=5,
         text=[(1, 8.3, "The cinema has been restored. In 2026 local newspapers reported that the hotel had been handed over to the municipality.", "F63 F67")]),
    dict(shot="lago-41", join="dip", site="school", seconds=17, keys=[(0, (56.0, 26.75, 9.0), (56.0, 26.45, 1.0), 20), (6, (56.0, 27.7, 14.0), (56.0, 26.45, 1.0), 20), (12, (57.5, 44.0, 25.0), (52.0, 14.0, 2.0), 22), (17, (59.0, 62.0, 34.0), (30.0, -80.0, 2.0), 26)], hour=13.3, sky="high", trim=0.0, colour=0.86, count=11, level=False, floor=2.0, cast=round_dance(),
         text=[(1.5, 8, "The school is still in use. Children learn Greek music and dancing in its courtyard.", "F62")]),
    dict(shot="lago-42", join=1.5, site="grid", seconds=11, keys=[(0, (2839.4, -3962.2, 3.1), (2893.9, -4046.1, -0.4), 35)], hour=19.1, sky="dusk", trim=[-0.9, -2.2], sea=0.006, lamps=3.0, warmth=-0.6, count=1),
]

# Nobody is seen in the film for now. The marks above stay, with the cameras and distances, for figures added later by other
# means. What runs, sails, flies or is parked stays in, except a car
# that would pass near enough to show an empty seat.
PEOPLE = False
for s_ in FILM:          # the ring was built wider than it was drawn, and the paths inside it were set out on the drawing
    for c_ in s_.get("cast", []) if s_.get("site") == "market" and s_["shot"] != "lago-13" else []:
        if "path" in c_ and not c_.get("ring"):
            c_.update(ring=True, path=[(x * 1.058, y * 1.058) if hypot(x, y) < 14.8 else (x, y) for x, y in c_["path"]])
CAST = {s["shot"]: list(s.get("cast", [])) for s in FILM}   # kept for plates.py, so that somebody else can put the people in
if not PEOPLE:
    for s in FILM:
        if "cast" in s:
            s["cast"] = [c for c in s["cast"] if "who" not in c and not c.get("driver")]

# Objects left out of a shot, by the start of their names: the wing once it is lost, the school before it is drawn, and the sailors'
# coats once the sailors have gone.
WITHOUT = {"lago-38": ("Wardrobe",), "lago-36b": ("Lost • Seaward wing",), "lago-39": ("@ginnasio",)}   # 39 is the empty plot, and 39b the school that comes up on it


def shots(shot):
    """The camera moves, in the form moves.py uses."""
    return [shot(s["shot"], **{k: v for k, v in s.items() if k not in NOT_CAMERA and k != "shot"}) for s in FILM] + [
        shot("map-1", "grid", 1, [(0, (2790, -3930.5, 330), (2790, -3930, 0), 36)], 12.0, sky="high", level=False),
        shot("map-2", "grid", 1, [(0, (2740, -3870.3, 170), (2740, -3870, 0), 36)], 12.0, sky="high", level=False),
        shot("map-3", "grid", 1, [(0, (2880, -3930.3, 170), (2880, -3930, 0), 36)], 12.0, sky="high", level=False)]
