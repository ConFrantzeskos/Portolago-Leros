"""The shop streets: Via Querini Stampalia and the blocks round it, as they stood in the late 1930s.

What governs each part
* Method: the ground first, then every wall on all its pictures at once, the proposal drawn on the prints before it is built. Sources, margins and what is
  inferred are on the card in canon/shells.toml.
* Plan: the restorers' two air photographs of 2024 for walls that still stand, the air photograph of 1940 hung on the hotel, the cinema, the Mercato and
  the sea wall for the rest, and the street photographs. The architects' setting-out plan, 1:200 (Italian Archive of Leros, exhibition panel 18), gives the
  divisions between the houses and their owners. Its outlines weren't built as drawn, so none is taken from it.
* Heights: the same cameras and seven street photographs, solved together, 0.10 to 0.15 m either way.
* The ground: canon.pavement. Via Querini climbs 1.25 m in a hundred to the north, and the north street falls towards the Mercato.
* The two rows and the fronts beside them: the street in 1938, looking west (film/site/archive/querini.jpg) and looking east, and the postcard "Una via"
  (about 1936). Ten openings to the north, seven to the south, whose party walls show on today's roof.
* The curved sea front, the corner house and the south end of the ochre range: the postcard "Una via. Nel fondo il Castello di Lero" (series 37674, about
  1936), sailors photographed before it, and the restorers' pictures. The bend is one true arc of 20.6 m. The long front west of it: a parade.
* The west front of the south block: a print of the 1940s from the square, and the side street about 1937. A taller house stands today where its southern
  half was, so nothing there is taken from today's photographs.
* The north street: two photographs of today, which agree with the elevations redrawn at Bari (Bernabiti, about 1935).
* The T.E.M.I. house, tobacco, opposite the Mercato, finished in 1935 and destroyed in 1943: two stamped elevations (panels 08 and 20), a photograph from
  the street (Patras 2016, fig. 104), one that has its corner balcony (Battle 80 booklet) and 1940. Its dark plinth hides the foot of its walls from the air.
* Trades and their order: the recollections in "The commercial housing area of Portolago" (The Leros Way), eight shops on one side and seven on the other.

Coordinates in the tables are metres on the town grid. z = 0 lies 1.40 m above the survey datum.
"""

from math import cos, hypot, pi, radians, sin, sqrt
from pathlib import Path as File
import random

import bpy
from mathutils import Matrix, Vector
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from kit import Body, Path, arch, casement, coping, ledge, one_part, pieces, rect, triangles
import materials as M
import canon

LEVEL = canon.settled("querini")["level"]                # its zero above the sea; the streets round it rise from there, and each door takes its own height from them
X, Y = canon.settled("querini")["drawn_on"]          # where its drawing was counted from, not where it stands: moving the place must not bend the drawing
HERE = File(__file__).resolve().parent
T = 0.38


def g(*points):
    return [(x - X, y - Y) for x, y in points]


def bend(points, step=0.7):
    """A smooth curve through surveyed points."""
    p = [points[0], *points, points[-1]]
    out = [points[0]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        n = max(1, round(hypot(c[0] - b[0], c[1] - b[1]) / step))
        for k in range(1, n + 1):
            t = k / n
            out.append(tuple(0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out


# Outlines, anticlockwise ----------------------------------------------------------

NW_CORNER = [(2778.95, -3906.75), (2778.55, -3906.88), (2778.3, -3907.12), (2778.32, -3907.5), (2779.0, -3909.6)]
SW_CURVE = [(2780.3, -3915.3), (2780.84, -3917.46), (2781.51, -3919.63), (2782.19, -3921.61), (2782.98, -3923.43), (2783.87, -3925.21), (2785.17, -3927.32), (2786.85, -3929.09), (2789.12, -3930.61), (2791.82, -3931.89), (2794.55, -3932.55)]
SEA_WEST = [(2794.55, -3932.55), (2800.27, -3933.23), (2805.2, -3933.66), (2810.14, -3934.0), (2815.08, -3934.34), (2820.02, -3934.86), (2822.3, -3934.98)]


def ring(c, r, a0, a1, step=0.4):
    """Points on a circle from one bearing to the other, in degrees."""
    n = max(2, round(abs(radians(a1 - a0)) * r / step))
    return [(round(c[0] + r * cos(radians(a0 + (a1 - a0) * k / n)), 3), round(c[1] + r * sin(radians(a0 + (a1 - a0) * k / n)), 3)) for k in range(n + 1)]


# The curved front is one arc of a circle. The air photograph of 1940 and the two of 2024 give its roof edge separately at 24 places, and all of them lie within
# nine centimetres of this circle
SEA_FRONT = [(2822.3, -3934.98), (2824.4, -3935.11), *ring((2827.89, -3914.69), 20.62, -94.0, -10.4), (2848.22, -3918.31)]
INNER = [(2841.02, -3918.12), (2840.65, -3920.35), (2839.18, -3922.52), (2837.31, -3924.1), (2834.65, -3925.97), (2831.29, -3927.15), (2826.33, -3927.4)]
NE_CURVE = [(2860.11, -3872.37), (2860.19, -3871.08), (2860.13, -3869.81), (2859.92, -3868.03), (2858.96, -3865.83), (2857.37, -3863.76), (2855.5, -3862.24), (2853.31, -3861.22), (2850.59, -3860.96)]
N_SHOP = [(2787.48, -3892.46), (2792.29, -3891.27), (2797.38, -3890.21), (2802.57, -3889.40), (2807.67, -3888.77), (2812.87, -3888.37), (2817.97, -3888.24), (2823.18, -3888.28), (2828.29, -3888.62), (2833.5, -3889.29), (2836.31, -3889.86), (2837.76, -3890.23)]
N_EDGE = [(2785.82, -3894.82), (2791.3, -3893.78), (2796.78, -3892.75), (2802.27, -3891.80), (2807.76, -3891.09), (2813.25, -3890.70), (2818.75, -3890.56), (2824.25, -3890.72), (2829.76, -3891.11), (2835.27, -3891.83), (2837.92, -3892.25)]
N_STRIP = [(2787.82, -3891.34), (2792.61, -3890.33), (2797.69, -3889.38), (2802.88, -3888.6), (2807.87, -3887.95), (2813.07, -3887.54), (2818.07, -3887.37), (2823.18, -3887.45), (2828.28, -3887.87), (2833.39, -3888.67), (2837.9, -3889.77)]
N_REAR = [(2838.25, -3885.89), (2832.73, -3884.54), (2827.02, -3883.88), (2821.01, -3883.63), (2815.01, -3883.79), (2806.31, -3884.54), (2797.52, -3886.15), (2789.04, -3888.13), (2787.25, -3888.61)]
S_SHOP = [(2833.68, -3900.78), (2831.29, -3900.40), (2828.41, -3900.07), (2824.42, -3899.73), (2820.32, -3899.56), (2816.04, -3899.68), (2811.58, -3899.82), (2807.04, -3900.19), (2802.69, -3900.81), (2798.45, -3901.34)]
# The paler strip that the air photograph shows on the roof, along the fronts
S_STRIP = [(2833.66, -3901.15), (2828.6, -3900.75), (2824.55, -3900.6), (2820.35, -3900.51), (2816.01, -3900.66), (2811.51, -3900.86), (2806.87, -3901.26), (2802.48, -3901.86), (2798.59, -3902.41)]
S_EDGE = [(2833.66, -3898.76), (2831.5, -3898.36), (2828.55, -3898.03), (2824.5, -3897.72), (2820.29, -3897.56), (2815.95, -3897.61), (2811.45, -3897.74), (2806.8, -3898.13), (2802.41, -3898.80), (2798.42, -3899.43)]
# The two western shops are shallower than the others, in 1940 as today
S_REAR = [(2799.3, -3906.1), (2804.3, -3906.0), (2809.1, -3906.0), (2809.25, -3907.75), (2812.0, -3907.7), (2816.0, -3907.35), (2821.0, -3907.3), (2826.0, -3907.5), (2832.0, -3907.9)]


def split(line, s):
    """A broken line cut in two, s metres along."""
    for k, (a, b) in enumerate(zip(line, line[1:])):
        d = hypot(b[0] - a[0], b[1] - a[1])
        if s < d:
            c = tuple(u + (v - u) * s / d for u, v in zip(a, b))
            return [*line[:k + 1], c], [c, *line[k + 1:]]
        s -= d


# The west front, metre by metre from the north-west house. The rainwater pipe that parts the two painted fronts of the 1940s print comes down 5.55 m along it;
# the party walls on the roof of 1940 stand at its beginning and 10.35 m along it
PIPE, PARTY = 5.55, 10.55
W_HEAD, _w = split(bend(SW_CURVE), PIPE)
W_MID, W_REST = split(_w, PARTY - PIPE)
del W_REST[1]          # the curve's own point lies 2 cm from the party wall: a front needs no stub as short as that

# On the roof of the ochre house: south-east, north-east, north-west and south-west corner
ROOF_HOUSE = [(2848.87, -3890.05), (2850.85, -3883.15), (2846.10, -3882.10), (2844.25, -3888.82)]

OUTLINE = {
    # south block: the house at its north-west corner, the one behind the cinema, the long range that curves round to the sea in two houses, the taller
    # house at the north-east corner, the low row
    "north-west": [(2789.6, -3912.67), (2787.5, -3904.3), *bend(NW_CORNER, 0.4), (2780.3, -3915.3)],
    "west-end": [*W_MID, (2793.29, -3920.37), (2791.74, -3916.84), (2789.6, -3912.67), *W_HEAD[:-1]],
    "sea-west": [*W_REST, *bend(SEA_WEST)[1:], (2821.5, -3927.03), (2820.2, -3928.24), (2806.68, -3927.35), (2802.89, -3926.51), (2804.59, -3916.99), (2800.04, -3917.11), (2798.87, -3924.0), (2794.28, -3922.91), (2793.29, -3920.37)],
    "sea": [*SEA_FRONT, (2841.11, -3916.52), *bend(INNER), (2821.5, -3927.03)],
    "corner": [(2841.11, -3916.52), (2848.22, -3918.31), (2851.70, -3905.22), (2838.20, -3901.82), (2839.05, -3906.3)],
    "row-south": [*S_REAR, *bend(S_SHOP, 0.9)],
    # centre block
    "row-north": [*bend(N_SHOP, 0.9), *bend(N_REAR, 2.5)],
    "west": [(2774.65, -3896.47), (2783.26, -3894.05), (2782.27, -3890.22), (2781.14, -3885.92), (2779.84, -3880.34), (2779.22, -3878.22), (2777.32, -3872.32), (2776.02, -3866.77), *bend([(2771.42, -3867.24), (2769.72, -3867.4), (2768.52, -3867.82), (2767.77, -3868.57), (2767.47, -3869.42), (2767.68, -3870.29)], 0.4), (2769.95, -3880.34), (2772.79, -3890.28), (2773.87, -3893.92)],
    # the four houses on the north street, from west to east; the first has a wing behind it under the same roof
    "terrace-1": [(2777.32, -3872.32), (2779.22, -3878.22), (2781.4, -3877.85), (2790.00, -3877.10), (2790.21, -3873.73), (2790.05, -3864.53), (2775.87, -3865.37), (2776.02, -3866.77)],
    "terrace-2": [(2790.21, -3873.73), (2805.58, -3872.71), (2804.97, -3863.66), (2790.05, -3864.53)],
    "terrace-3": [(2805.40, -3870.05), (2819.00, -3869.10), (2818.94, -3862.90), (2804.97, -3863.66)],
    "terrace-4": [(2819.00, -3869.10), (2820.03, -3870.94), (2835.30, -3870.00), (2835.20, -3867.95), (2834.85, -3861.81), (2818.94, -3862.90)],
    "east": [(2843.21, -3891.54), (2854.38, -3894.39), (2859.95, -3872.9), *bend(NE_CURVE), (2844.4, -3861.3), (2834.85, -3861.81), (2835.2, -3867.95), (2843.0, -3867.6), (2850.91, -3867.05), *bend([(2852.29, -3867.45), (2853.25, -3868.14), (2854.07, -3869.42), (2853.92, -3871.06)]), (2851.61, -3877.06), (2849.85, -3882.93), (2846.1, -3882.1), (2842.8, -3881.72), (2840.9, -3888.55), (2843.71, -3889.27)],
    # island block
    "island-west": [(2782.86, -3854.37), (2792.11, -3853.77), (2791.81, -3846.55), (2790.32, -3847.18), (2788.53, -3847.38), *bend([(2786.62, -3847.36), (2785.26, -3847.02), (2784.50, -3846.32), (2783.95, -3845.33), (2783.91, -3844.38), (2784.56, -3843.68)], 0.25), (2787.84, -3843.11), (2786.55, -3837.25), (2774.86, -3838.48), (2777.82, -3850.98)],
    "island-link": [(2792.10, -3853.77), (2804.68, -3852.97), (2804.40, -3845.44), (2791.80, -3846.40)],
    "island-east": [(2808.43, -3852.55), (2821.92, -3851.88), (2820.93, -3839.00), (2815.90, -3839.38), (2815.70, -3836.70), (2802.85, -3838.60), (2804.15, -3844.20), (2814.10, -3844.00), (2813.85, -3845.00), (2811.80, -3846.35), (2808.20, -3846.65)],
    "island-annexe": [(2829.45, -3851.50), (2831.45, -3851.35), (2831.79, -3846.67), (2829.79, -3846.82)],
    "island-turret": [(2835.25, -3851.05), (2846.46, -3850.25), *bend([(2852.18, -3842.05), (2851.48, -3840.46), (2850.72, -3838.91), (2849.90, -3837.39), (2849.03, -3835.90), (2848.11, -3834.45), (2847.13, -3833.03), (2846.09, -3831.65), (2845.15, -3830.50)], 0.25), (2838.40, -3834.55), (2840.30, -3839.60), (2836.05, -3840.95)],
}

SITES = {"querini": dict(site="S", **canon.place("querini"),
                         plot=g((2768, -3937), (2853, -3937), (2860, -3893), (2861, -3856), (2851, -3825), (2768, -3835), (2765, -3897)),
                         street=g((2760, -3940), (2862, -3940), (2868, -3860), (2856, -3820), (2760, -3830)))}

DAY = dict(day="1938-04-21", sky="clear")
EASTLY, WESTLY = dict(hour=9.6, **DAY), dict(hour=15.6, **DAY)


def eye(x, y, z=1.6):
    return (x - X, y - Y, z)


VIEWS = dict(
    street=dict(at=eye(2870.03, -3898.63, 1.71), to=eye(2833.0, -3898.07, 2.27), lens=67.5, hour=10.6, **DAY),      # the place of the period street view
    canopy=dict(at=eye(2837.1, -3894.4), to=eye(2807.1, -3890.3, 2.0), lens=28, hour=10.6, **DAY),
    row=dict(at=eye(2798.2, -3896.6), to=eye(2823.0, -3889.4, 2.0), lens=28, hour=15.6, **DAY),
    sea=dict(at=eye(2859.4, -3950.0, 1.7), to=eye(2834.4, -3930.8, 3.2), lens=30, hour=9.8, **DAY),
    front=dict(at=eye(2808.0, -3954.0, 1.7), to=eye(2811.0, -3934.2, 3.8), lens=28, hour=10.4, **DAY),
    corner=dict(at=eye(2868.2, -3916.0, 1.7), to=eye(2850.7, -3910.0, 3.7), lens=28, hour=9.2, **DAY),
    east=dict(at=eye(2875.0, -3877.0, 1.7), to=eye(2858.0, -3879.0, 3.7), lens=26, hour=9.2, **DAY),
    round=dict(at=eye(2873.0, -3856.0, 1.7), to=eye(2857.8, -3866.2, 3.7), lens=30, hour=9.0, **DAY),
    turret=dict(at=eye(2862.0, -3855.0, 1.7), to=eye(2845.0, -3843.0, 4.4), lens=28, hour=9.6, **DAY),
    lane=dict(at=eye(2862.0, -3854.4, 1.7), to=eye(2800.0, -3858.5, 3.2), lens=32, hour=9.4, **DAY),
    west=dict(at=eye(2769.5, -3936.0, 1.7), to=eye(2782.0, -3919.4, 3.7), lens=28, hour=15.6, **DAY),
    side=dict(at=eye(2787.14, -3945.58, 1.18), to=eye(2780.9, -3926.6, 0.38), lens=59, hour=15.6, **DAY),      # the side street about 1937
    square=dict(at=eye(2764.0, -3926.5, 1.5), to=eye(2782.0, -3914.2, 3.4), lens=30, hour=16.4, **DAY),
    via=dict(at=eye(2853.10, -3959.85, 1.59), to=eye(2854.3, -3899.9, 0.93), lens=52.6, day="1938-06-12", hour=8.6, sky="clear"),   # the postcard's own place
    cafe=dict(at=eye(2860.0, -3922.5, 1.6), to=eye(2850.4, -3911.2, 2.6), lens=28, hour=10.6, **DAY),
    zigzag=dict(at=eye(2855.4, -3937.5, 1.6), to=eye(2845.0, -3927.2, 4.0), lens=32, hour=10.2, **DAY),
    air=dict(at=eye(2894.0, -3960.0, 46.0), to=eye(2817.5, -3890.0, 2.0), lens=35, hour=10.2, **DAY),
    # Behind the counter of the mescita, the first shop of the north row: the machine, the cups on their rims, and the shops across the street through the door.
    hero=dict(at=(19.08, 8.90, 1.56), to=(17.59, 8.20, 1.26), lens=28, level=False, focus=(5.6, 1.3), day="1938-04-21", hour=9.6, sky="blue"),
)
for _v in VIEWS.values():
    _v["site"] = "querini"

SHOTS = [
    dict(shot="querini-1-street", site="querini", light=dict(hour=10.6, **DAY), keys=[(0, eye(2862.0, -3897.8), eye(2828, -3895.2, 2.2), 30), (10, eye(2848.0, -3896.8), eye(2813, -3892.2, 2.1), 30)]),
    dict(shot="querini-2-under-the-canopy", site="querini", light=dict(hour=15.4, **DAY), keys=[(0, eye(2833.2, -3891.1), eye(2817.1, -3889.8, 1.9), 26), (10, eye(2822.0, -3889.8), eye(2802.2, -3890.8, 1.9), 26)]),
    dict(shot="querini-3-sea-front", site="querini", light=dict(hour=9.8, **DAY), keys=[(0, eye(2859.4, -3947.0), eye(2840.4, -3930.8, 3.1), 28), (10, eye(2846.4, -3948.6), eye(2825.4, -3933.8, 3.3), 28)]),
    dict(shot="querini-4-round-corner", site="querini", light=dict(hour=9.2, **DAY), keys=[(0, eye(2874.0, -3869.2), eye(2857.8, -3871.2, 3.5), 28), (9, eye(2869.0, -3858.2), eye(2857.8, -3866.2, 3.5), 28)]),
]


def palette():
    return dict(
        ivory=M.plaster("Shops ivory", "e9dfc9"), cream=M.plaster("Shops cream", "e0d0a8"), ochre=M.plaster("Shops ochre", "d0ae78"), rose=M.plaster("Shops pompeian", "a86f58"), sand=M.plaster("Shops sand", "d8c6a0"),
        trim=M.plaster("Shops trim", "f0e8d6", dust=0.2), inside=M.plaster("Shops interior", "f1e8d3", grain=0.5, dust=0), dado=M.paint("Shops dado", "a4643f", 0.42), grey=M.plaster("Shops cement base", "b4ab9a"),
        roof=M.roofing("Shops roof"), screed=M.surface("Shops canopy screed", "sandy_gravel", "c9c0ac", 0.4, 0.4, 0.004),
        green=M.paint("Shops green joinery", "465a4b", 0.36), brown=M.paint("Shops brown joinery", "553a2a", 0.36), white=M.paint("Shops white joinery", "e6dfcd", 0.36), louvre=M.paint("Shops louvres", "5c7060", 0.45), lath=M.paint("Shops roller shutter", "9aa39b", 0.42, 0.2),
        iron=M.paint("Shops iron", "25282a", 0.45, 0.4), zinc=M.paint("Shops zinc", "85847c", 0.5, 0.4), glass=M.glass(), floor=M.tiles("Shops floor", "d8ccb2", "a5553c", 0.20, 0.28),
        stone=M.stone("Shops sills", "d8cfbc", "bdb19a", 0.7), step=M.terrazzo("Shops steps", "cfc6b4", ["8d8475", "ece7dc", "ad6643", "5b5a55"]), marble=M.terrazzo("Shops stall riser", "7d3a2a", ["b0765a", "e6d9c4", "3c2620"], 0.12),
        cloth=M.plaster("Shops cotton", "f0ead9", 0.95, 0.3, 0), awning=M.plaster("Shops awning canvas", "eee6d2", 0.95, 0.4, 0), plate=M.paint("Shops name plate", "ece4cf", 0.3), ink=M.paint("Shops lettering", "2a2522", 0.4), straw=M.plaster("Shops awning straw", "8e6a3c", 0.95, 0.4, 0), blade=M.paint("Shops blade sign", "26282a", 0.32), enamel=M.paint("Shops enamel", "eee9dc", 0.22),
        opal=M.paint("Shops opal glass", "f4f0e4", 0.2),
    )


# Parts ------------------------------------------------------------------------------

def loft(b, path, s0, s1, section, mat, step=2.5, each=0.6, square=(None, None)):
    """Sweep a (d, z) outline that changes along the path. section(s) lists it anticlockwise."""
    cuts = path.cuts(s0, s1, step)
    fine = [cuts[0]]
    for c in cuts[1:]:
        n = max(1, round((c - fine[-1]) / each))
        fine += [fine[-1] + (c - fine[-1]) * k / n for k in range(1, n + 1)]

    def at(s, z, d):
        """A point of the outline. Where square gives a direction, that end is cut along it and not at right angles to the path."""
        v, way = path.map(s, z, d), square[0] if s == fine[0] else square[1] if s == fine[-1] else None
        if way:
            m, o = path.frame(s)[1], path.map(s, z, 0)
            along, across = Vector((-m[1], m[0], 0)), Vector((way[1], -way[0], 0))
            v = v - along * ((v - o).dot(across) / along.dot(across))
        return v

    p = [[at(s, z, d) for d, z in section(s)] for s in fine]
    n = len(p[0])
    pick = mat if callable(mat) else lambda i: mat
    for a, c in zip(p, p[1:]):
        for i in range(n):
            j = (i + 1) % n
            b.face([a[i], c[i], c[j], a[j]], pick(i))
    for q, s, turn in ((p[0], fine[0], False), (p[-1], fine[-1], True)):
        sec = section(s)
        for tri in triangles(Polygon(sec)):
            pts = [at(s, z, d) for d, z in tri]
            b.face(pts[::-1] if turn else pts, pick(1) if any(square) else pick(0))


def louvre(b, path, s, z, w, h, mat="louvre", d=0.035, slats=True):
    """One leaf of a slatted shutter, standing on the wall face or in its opening."""
    f = 0.06
    outer = rect(s, z, w, h)
    inner = unary_union([box(s - w / 2 + f, z + f, s + w / 2 - f, z + h * 0.48), box(s - w / 2 + f, z + h * 0.48 + f, s + w / 2 - f, z + h - f)])
    b.panel(path, outer.difference(inner), d + 0.018, d - 0.018, mat, mat, mat, mat)
    if not slats:
        b.panel(path, inner, d, d - 0.01, mat, mat, mat, mat)
        return
    for q in inner.geoms:
        x0, z0, x1, z1 = q.bounds
        n = int((z1 - z0) / 0.052)
        for k in range(n):
            y = z0 + (z1 - z0) * (k + 0.5) / n
            b.profile(path, [(d - 0.014, y + 0.012), (d + 0.012, y - 0.022), (d + 0.014, y - 0.016), (d - 0.012, y + 0.018)], mat, x0, x1)


def rolled(b, path, s, z, w, h, down, mat="lath", d=-0.13):
    """A roller shutter: ribs, bottom bar and guides."""
    low = z + h - down
    n = max(1, round(down / 0.085))
    for k in range(n):
        y = low + down * k / n
        e = down / n
        b.profile(path, [(d - 0.012, y), (d + 0.006, y), (d + 0.016, y + e * 0.35), (d + 0.016, y + e * 0.65), (d + 0.006, y + e), (d - 0.012, y + e)], mat, s - w / 2 + 0.04, s + w / 2 - 0.04)
    b.block(path, s - w / 2 + 0.04, s + w / 2 - 0.04, low - 0.03, low + 0.03, d + 0.025, d - 0.02, "iron")
    for x in (s - w / 2, s + w / 2 - 0.05):
        b.block(path, x, x + 0.05, z, z + h, d + 0.04, d - 0.03, "iron")


def curtain(b, path, s, z, w, h, rnd, d=-0.36, mat="cloth", part=None):
    """Two cotton curtains, drawn back by different amounts."""
    part = part if part is not None else rnd.uniform(0.22, 0.42)
    for side in (-1, 1):
        n, wide = 14, w * part * rnd.uniform(0.85, 1.1)
        x0 = s + side * w / 2
        p = [(x0 - side * wide * k / n, d + 0.03 * sin(k * 2.1 + side)) for k in range(n + 1)]
        for (a, e), (c, f) in zip(p, p[1:]):
            q = [path.map(a, z, e), path.map(c, z, f), path.map(c, z + h, f), path.map(a, z + h, e)]
            b.face(q if side < 0 else q[::-1], mat)


def rail(b, path, s0, s1, z, d, high=0.95, mat="iron", gap=0.115, ends=True):
    """A plain balcony rail of round bars."""
    for y, r in ((z + high, 0.018), (z + 0.10, 0.011)):
        pts = [path.map(s, y, d) for s in path.cuts(s0, s1)]
        b.tube([path.map(s0, y, 0.02), *pts, path.map(s1, y, 0.02)] if ends else pts, r, mat, sides=6)
    n = max(1, round((s1 - s0) / gap))
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        b.tube([path.map(s, z, d), path.map(s, z + high, d)], 0.0075, mat, sides=5)
    if ends:
        m = max(1, round(d / gap))
        for s in (s0, s1):
            for k in range(1, m):
                b.tube([path.map(s, z, d * k / m), path.map(s, z + high, d * k / m)], 0.0075, mat, sides=5)


def tubes(b, path, s0, s1, z, d, high=0.45, bars=(0.5, 1.0), post=2.1, mat="enamel", ends=(True, True), first=None):
    """A ship's rail: level tubes on thin posts, as the postcard shows on the canopy and on the balconies."""
    reach_, d = d if callable(d) else (lambda s, out=d: out), None
    for t in bars:
        pts = [path.map(s, z + high * t, reach_(s)) for s in path.cuts(s0, s1, 0.8)]
        b.tube(([path.map(s0, z + high * t, 0.02)] if ends[0] else []) + pts + ([path.map(s1, z + high * t, 0.02)] if ends[1] else []), 0.017 if t == 1 else 0.013, mat, sides=8)
    n = max(1, round((s1 - s0) / post))
    for s in [s0 + (s1 - s0) * k / n for k in range(n + 1)] if first is None else [s0 + first + post * k for k in range(int((s1 - s0 - first) / post) + 1)] + [s1] * ends[1]:
        b.tube([path.map(s, z, reach_(s)), path.map(s, z + high, reach_(s))], 0.016, mat, sides=8)


def zigzag(b, path, s0, s1, z0, z1, lines, deep=-0.11, step=0.050):
    """A sunk panel of overlapping zigzag bands, each rising to a sharp left edge that throws the line of shadow on the postcard."""
    b.panel(path, box(s0, z0, s1, z1), deep, -T, "trim", "inside", "trim", "trim")
    pitch, turn = (s1 - s0) / lines, (z1 - z0) / 4.7
    lean = 0.80 * pitch
    # The edge starts at the head part way through a turn, as on the card.
    rows = [z1] + [z1 - turn * (0.85 + k) for k in range(4)] + [z0]
    wave = lambda z: lean * abs(((z1 - z) / turn + 0.15) % 2 - 1)
    frame = box(s0 + 0.002, z0 + 0.002, s1 - 0.002, z1 - 0.002)
    for k in range(-2, lines + 1):
        x = s0 + pitch * (k + 0.25)
        height = lambda s, z: deep + 0.004 + step * (1 - min(1.0, max(0.0, (s - x - wave(z)) / pitch)))
        for top, low in zip(rows, rows[1:]):
            a, c = x + wave(top), x + wave(low)
            q = Polygon([(a, top), (c, low), (c + pitch, low), (a + pitch, top)]).intersection(frame)
            if q.area > 1e-4:
                b.face([path.map(u, v, height(u, v)) for u, v in orient(q).exterior.coords[:-1]], "trim")
            e = LineString([(a, top), (c, low)]).intersection(frame)
            if e.length > 1e-3:
                (u0, v0), (u1, v1) = e.coords[0], e.coords[-1]
                b.face([path.map(u0, v0, deep), path.map(u1, v1, deep), path.map(u1, v1, deep + 0.004 + step), path.map(u0, v0, deep + 0.004 + step)], "trim")


def globe(b, at, r, mat="opal", n=20, m=12):
    """An opal glass globe."""
    at = Vector(at)
    ring = [[at + Vector((r * sin(pi * j / m) * cos(2 * pi * i / n), r * sin(pi * j / m) * sin(2 * pi * i / n), -r * cos(pi * j / m))) for i in range(n)] for j in range(m + 1)]
    for j in range(m):
        for i in range(n):
            q = [ring[j][i], ring[j][(i + 1) % n], ring[j + 1][(i + 1) % n], ring[j + 1][i]]
            b.face(q[1:] if j == 0 else q[:3] if j == m - 1 else q, mat)


def slab(b, path, s0, s1, z, out, thick=0.42, rake=0.16, mat="trim", top="screed", edge=None):
    """A balcony slab with a raked edge and a drip under it. With `edge`, one that is only that thick at its front and deepens towards the wall. Its reach may change along
    the wall."""
    if callable(out):
        loft(b, path, s0, s1, lambda s: [(-0.05, z - thick), (out(s) - rake, z - thick), (out(s) - rake + 0.02, z - thick + 0.03), (out(s), z - 0.05), (out(s), z), (-0.05, z)], lambda i: top if i == 4 else mat)
        return
    if edge:
        loft(b, path, s0, s1, lambda s: [(-0.05, z - thick), (0.0, z - thick), (out - 0.02, z - edge), (out, z - edge + 0.02), (out, z), (-0.05, z)], lambda i: top if i == 4 else mat)
        return
    loft(b, path, s0, s1, lambda s: [(-0.05, z - thick), (out - rake, z - thick), (out - rake + 0.02, z - thick + 0.03), (out, z - 0.05), (out, z), (-0.05, z)], lambda i: top if i == 4 else mat)


def awning(b, path, s, w, z, out, fall, rnd, mat="awning", d=0.06, second=None, band=0.65):
    """Canvas let down over a shop front, with a scalloped edge, a front bar and two arms."""
    nx, ny = max(6, round(w / (0.08 if second else 0.3))), 7      # fine enough for a narrow stripe
    grid = []
    for i in range(nx + 1):
        a = s - w / 2 + w * i / nx
        row = []
        for j in range(ny + 1):
            t = j / ny
            sag = 0.05 * sin(pi * t) * (1 + 0.35 * sin(5.7 * w * i / nx)) + 0.02 * sin(pi * i / nx * 3) * t
            row.append(path.map(a, z - fall * t - sag, d + out * t))
        edge = 0.20 + 0.05 * abs(sin(pi * i / nx * round(w / 0.36)))
        row.append(path.map(a, z - fall - edge, d + out + 0.015 + 0.012 * sin(7.7 * w * i / nx)))
        grid.append(row)
    for a, c in zip(grid, grid[1:]):
        at = grid.index(a) * w / nx
        for j in range(ny + 1):
            b.face([a[j], a[j + 1], c[j + 1], c[j]], second if second and 0.27 < at % band < 0.42 else mat)
    b.tube([path.map(s - w / 2, z - fall, d + out), path.map(s + w / 2, z - fall, d + out)], 0.016, "iron", sides=6)
    b.tube([path.map(s - w / 2, z + 0.02, d), path.map(s + w / 2, z + 0.02, d)], 0.035, mat, sides=8)
    for x in (s - w / 2 + 0.05, s + w / 2 - 0.05):
        b.tube([path.map(x, z - fall - 0.35, 0.02), path.map(x, z - fall, d + out)], 0.011, "iron", sides=6)


def shopfront(b, gl, path, s, z, w, h, rnd, mat="brown", riser="marble", d=-0.26, door=None, blind=0.0, room=True, transom=None):
    """A timber shop front: tiled riser, display window, a glazed door to one side and a transom light above."""
    side = door if door is not None else rnd.choice((-1, 1))
    f, head = 0.07, min(z + 2.35, z + h - 0.35)
    leaf = min(1.0, w * 0.42)
    if not side:                                            # a window alone
        head, frame = transom or head, box(s - w / 2, z, s + w / 2, z + h)
        n = max(1, round(w / 1.5))
        lights = [box(s - w / 2 + f, head + f, s + w / 2 - f, z + h - f), *[box(s - w / 2 + f + (w - f) * k / n, z + 0.62, s - w / 2 + (w - f) * (k + 1) / n, head) for k in range(n)]]
        below = box(s - w / 2, z, s + w / 2, z + 0.55)
        b.panel(path, frame.difference(unary_union(lights + [below])), d + 0.045, d - 0.045, mat, mat, mat, mat)
        b.panel(path, below, d + 0.03, d - 0.05, riser, "inside", riser, riser)
        for q in lights:
            gl.panel(path, q, d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")
        return d
    x0, x1 = s - w / 2, s + w / 2
    dx0, dx1 = (x0, x0 + leaf) if side < 0 else (x1 - leaf, x1)
    wx0, wx1 = (dx1, x1) if side < 0 else (x0, dx0)
    frame = box(x0, z, x1, z + h)
    lights = [box(dx0 + f, head + f, dx1 - f, z + h - f), box(wx0 + f, head + f, wx1 - f, z + h - f)]
    n = max(1, round((wx1 - wx0) / 1.5))
    for k in range(n):
        lights.append(box(wx0 + f * 0.6 + (wx1 - wx0 - f) * k / n, z + 0.55, wx0 + (wx1 - wx0 - f) * (k + 1) / n, head))
    doorway = box(dx0 + f, z, dx1 - f, head)
    below = box(wx0, z, wx1, z + 0.50)
    b.panel(path, frame.difference(unary_union(lights + [doorway, below])), d + 0.045, d - 0.045, mat, mat, mat, mat)
    b.panel(path, below, d + 0.03, d - 0.05, riser, "inside", riser, riser)
    b.block(path, wx0, wx1, z + 0.50, z + 0.55, d + 0.09, d - 0.30, mat)
    for q in lights:
        gl.panel(path, q, d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")
    # The door: one tall light over a panel, a brass-coloured pull and a stone step.
    hole = box(dx0 + f + 0.10, z + 0.75, dx1 - f - 0.10, head - 0.12)
    b.panel(path, box(dx0 + f + 0.004, z + 0.012, dx1 - f - 0.004, head - 0.004).difference(hole), d - 0.005, d - 0.045, mat, mat, mat, mat)
    gl.panel(path, hole, d - 0.022, d - 0.026, "glass", "glass", "glass", "glass")
    grip = dx1 - f - 0.05 if side < 0 else dx0 + f + 0.05
    b.tube([path.map(grip, z + 0.95, d + 0.03), path.map(grip, z + 1.25, d + 0.03)], 0.011, "zinc", sides=6)
    if blind:
        y = head - (head - z - 0.55) * blind
        b.panel(path, box(wx0 + f, y, wx1 - f, head), d - 0.10, d - 0.103, "cloth", "cloth", "cloth", "cloth")
        b.tube([path.map(wx0 + f, y, d - 0.10), path.map(wx1 - f, y, d - 0.10)], 0.012, mat, sides=6)
    return d


def lettering(word, path, s, z, size, mat, group, mats, d=0.02, font="JosefinSans-SemiBold.ttf", spread=1.10, upright=False, pitch=None, wide=1.0):
    f = bpy.data.fonts.load(str(HERE / "fonts" / font), check_existing=True)
    letters = list(word) if upright else [word]
    p, m = path.frame(s)
    along = Vector((-m[1], m[0], 0))
    turn = Matrix((along, Vector((0, 0, 1)), Vector((*m, 0)))).transposed().to_4x4()
    for k, t in enumerate(letters):
        c = bpy.data.curves.new("Sign " + word, "FONT")
        c.body, c.font, c.size, c.extrude, c.bevel_depth, c.align_x, c.align_y, c.space_character = t, f, size, 0.006, 0.0015, "CENTER", "CENTER", spread
        c.materials.append(mats[mat])
        o = bpy.data.objects.new("S • Lettering " + word, c)
        group.objects.link(o)
        o.matrix_world = Matrix.Translation(Vector((*p, z - k * (pitch or size * 1.18))) + Vector((*m, 0)) * d) @ turn @ Matrix.Diagonal((wide, 1, 1, 1))


class House:
    """One building: closed walls with openings, floors, a flat roof and a parapet."""

    def __init__(self, street, key, wall, top, floor, trim="trim", joinery="green", roof=None, cap=0.13, seed=1, storeys=2, lip=0.03):
        self.st, self.key, self.wall, self.top, self.floor, self.trim, self.joinery, self.storeys = street, key, wall, top, floor, trim, joinery, storeys
        self.line = g(*OUTLINE[key])
        self.shape = Polygon(self.line)
        assert self.shape.is_valid and self.shape.exterior.is_ccw, key
        self.path = Path.poly(self.line, closed=True)
        self.b, self.g = Body(f"S • {key}", street.group, 0.006), Body(f"S • {key} glass", street.group)
        self.rnd, self.holes, self.jobs, self.tone = random.Random(seed), [], [], []
        self.roof = roof if roof is not None else top - 0.45
        self.lip = lip                                          # how far the coping stands out over the wall
        self.cap, self.plain, self.low, self.well = cap, [], None, None        # low: a length of wall without its parapet, (from, to, height)
        self.level = min(self.lift(s) for s in self.path.cuts(0, self.path.length, 3.0))        # the lowest pavement round the house, which its own floor slab keeps under

    def lift(self, s):
        """How high the pavement lies in front of one place on the wall, above the drawing's zero. Every threshold is taken from it, none is typed in."""
        x, y = tuple(self.path.map(s % self.path.length, 0, 0.6))[:2]
        return canon.pavement(x + X, y + Y) - LEVEL

    def s(self, x, y):
        """Distance along the wall of the point nearest to a place on the town grid."""
        p, best = Point(x - X, y - Y), None
        for (part, n), a in zip(self.path.parts, self.path.at):
            q = LineString([part[1], part[2]])
            d = q.distance(p)
            if best is None or d < best[0] - 1e-9:
                best = d, a + q.project(p)
        return best[1]

    def hole(self, s, z, w, h):
        self.holes.append(rect(s, z, w, h))

    def behind(self, at, out, wide, wanted):
        """How far back a shop's room can run before it meets the block's own back wall. A wall that only cuts off its last hand's breadth at one side is let be."""
        inner = self.shape.buffer(-(T + 0.04), join_style=2)
        clear = []
        for k in (-0.42, -0.21, 0.0, 0.21, 0.42):
            x, y = at[0] - out[1] * wide * k - out[0] * (T + 0.06), at[1] + out[0] * wide * k - out[1] * (T + 0.06)
            run = LineString([(x, y), (x - out[0] * 9, y - out[1] * 9)]).intersection(inner)
            clear.append(max((q.length for q in getattr(run, "geoms", [run])), default=wanted) + 0.05)
        clear = sorted(clear)
        return min(wanted, round((clear[0] if clear[0] > 0.6 * clear[2] else clear[1]) - 0.02, 2))

    def window(self, s, z, w, h, leaves=2, rows=3, shutters=None, mat=None, sill=True, dress=True, d=-0.16):
        self.hole(s, z, w, h)
        casement(self.b, self.g, self.path, s, z, w, h, leaves, rows, d, mat or self.joinery)
        if sill:
            ledge(self.b, self.path, s - w / 2 - 0.05, s + w / 2 + 0.05, z - 0.06, 0.07, 0.06, "stone")
        if shutters == "open":
            for k in (-1, 1):
                louvre(self.b, self.path, s + k * (w * 0.75 + 0.02), z, w / 2, h)
        elif shutters == "closed":
            for k in (-1, 1):
                louvre(self.b, self.path, s + k * w / 4, z, w / 2 - 0.01, h, d=-0.05)
        elif shutters == "half":
            louvre(self.b, self.path, s - w / 4, z, w / 2 - 0.01, h, d=-0.05)
            louvre(self.b, self.path, s + w * 0.75 + 0.02, z, w / 2, h)
        elif shutters == "ajar":                            # each leaf swung out and held by its stay, 60 degrees off the wall
            for k in (-1, 1):
                x, far = w / 2 - 0.02, w / 2 - 0.03
                ends = [self.path.map(s + k * (x + far * 0.5 * e), 0, 0.02 + far * 0.866 * e)[:2] for e in (0, 1)]
                louvre(self.b, Path.poly(ends[::k]), far / 2, z, far, h, d=0.0)
        if dress and shutters != "closed":
            curtain(self.b, self.path, s, z + 0.02, w, h - 0.04, self.rnd)

    def round(self, s, z, r):
        """A round light in a raised rim."""
        b, p, m, disc = self.b, self.path, self.joinery, Point(s, z).buffer(r, 24)
        self.holes.append(disc)
        b.panel(p, disc.buffer(0.12, 24).difference(disc), 0.05, -0.02, "trim", "trim", "trim", "trim")
        b.panel(p, unary_union([disc.difference(disc.buffer(-0.06)), box(s - 0.018, z - r + 0.03, s + 0.018, z + r - 0.03)]), -0.12, -0.18, m, m, m, m)
        self.g.panel(p, disc.buffer(-0.05), -0.148, -0.152, "glass", "glass", "glass", "glass")

    def french(self, s, w=1.10, h=2.55, shutters=None, z=None, balcony=None, out=0.95, mat=None, thick=0.20, rails=True):
        z = self.floor if z is None else z
        self.window(s, z, w, h, 2, 4, shutters, mat, sill=False)
        if balcony:
            slab(self.b, self.path, s - balcony / 2, s + balcony / 2, z - 0.03, out, thick, 0.05)
            if rails:
                rail(self.b, self.path, s - balcony / 2 + 0.05, s + balcony / 2 - 0.05, z - 0.03, out - 0.07)

    def door(self, s, w=1.05, h=2.55, z=None, mat=None, over=0.42):
        """A panelled door of two leaves. over: how far its light over the leaves reaches down from the head."""
        if z is None:                                       # the threshold follows the pavement, the head stays where it is
            z, h = self.lift(s) + 0.10, h - self.lift(s)
        m = mat or self.joinery
        self.hole(s, z, w, h)
        p, b = self.path, self.b
        b.block(p, s - w / 2 - 0.12, s + w / 2 + 0.12, min(-0.05, z - 0.40), z + 0.006, 0.24, -T - 0.02, "step")          # a lip above the wall, so that no two faces share a height
        lights = box(s - w / 2 + 0.09, z + h - over, s + w / 2 - 0.09, z + h - 0.08)
        leaf = box(s - w / 2, z, s + w / 2, z + h)
        b.panel(p, leaf.difference(lights), -0.17, -0.22, m, m, m, m)
        self.g.panel(p, lights, -0.195, -0.199, "glass", "glass", "glass", "glass")
        for k in (-1, 1):
            for y0, y1 in ((0.18, 0.80), (0.92, 1.95)):
                b.panel(p, box(min(s + k * 0.06, s + k * (w / 2 - 0.09)), z + y0, max(s + k * 0.06, s + k * (w / 2 - 0.09)), z + y1), -0.155, -0.172, m, m, m, m)
        b.tube([p.map(s + 0.07, z + 1.02, -0.13), p.map(s + 0.07, z + 1.16, -0.13)], 0.012, "zinc", sides=6)

    def shop(self, s, w, h, trade=None, z=None, down=0.0, sign=None, plate=None, depth=4.2, awn=None, blind=0.0, door=None, mat=None, deep=-0.26, transom=None, span=None):
        """An open shop with its front and fittings, or one with the shutter down. span: from where to where its room runs, if it is wider than the front."""
        if z is None:
            z, h = self.lift(s) + 0.06, h - self.lift(s)
        self.hole(s, z, w, h)
        p, b = self.path, self.b
        b.block(p, s - w / 2, s + w / 2, min(-0.05, z - 0.36), z + 0.006, 0.02, -T - 0.02, "step")      # a lip above the floor and the wall, so that no two faces share a height
        if down < 0.99:
            door = door if door is not None else self.rnd.choice((-1, 1))
            shopfront(b, self.g, p, s, z, w, h, self.rnd, mat or self.joinery, d=deep, door=door, blind=blind, transom=transom)
            if trade:
                r0, r1 = span or (s - w / 2 - 0.45, s + w / 2 + 0.45)
                mid = s - (r0 + r1) / 2
                at, m = p.frame((r0 + r1) / 2)
                depth = self.behind(at, m, r1 - r0, depth)
                turn = Matrix((Vector((-m[1], m[0], 0)), Vector((-m[0], -m[1], 0)), Vector((0, 0, 1)))).transposed().to_4x4()
                self.st.rooms.append((trade, Matrix.Translation((at[0] - m[0] * (T + 0.01), at[1] - m[1] * (T + 0.01), z)) @ turn, r1 - r0, depth, self.floor - 0.35 - z if self.storeys > 1 else self.roof - 0.25 - z, door * (w - min(1.0, w * 0.42)) / 2, min(1.0, w * 0.42), w, mid))
        if down:
            rolled(b, p, s, z, w, h, h * down)
        if plate:
            y, ph = plate
            b.panel(p, rect(s, y, w, ph), 0.03, -0.01, "plate", "plate", "plate", "plate")
        if sign:
            size = min(0.15 if plate else 0.24, (w - 0.35) / max(1, len(sign)) / 0.62)
            lettering(sign, p, s, (plate[0] + plate[1] / 2) if plate else z + h + 0.28, size, "ink", self.st.group, self.st.mats, 0.036 if plate else 0.008)
        if awn:
            out, fall, up = awn
            awning(b, p, s, w + 0.35, z + h + up, out, fall, self.rnd)

    def paint(self, shape, mat, d=0.008):
        """A field of another colour on the wall. One that begins at the ground runs down behind the pavement."""
        x0, z0, x1, _ = shape.bounds
        if abs(z0) < 1e-9:
            shape = unary_union([shape, box(x0, -0.44, x1, 0.01)])
        self.tone.append((shape, mat, d))

    def finish(self, parts=(), ground=True):
        b, p, crown = self.b, self.path, self.path
        if self.low:
            s0, s1, z = self.low
            self.holes.append(box(s0, z, s1, self.top + 1))
            crown = Path.poly([tuple(p.map(s % p.length, 0, 0))[:2] for s in p.cuts(s1, p.length + s0 - 0.01, 9)])
        b.wall(p, T, -0.45, self.top, self.holes, self.wall, "inside", self.trim, self.trim)
        cut = unary_union(self.holes)
        for shape, mat, d in self.tone:
            b.panel(p, shape.difference(cut), d, 0.0, mat, mat, mat, mat)
        coping(b, crown, T, self.top, self.trim, self.lip, self.cap)
        inner = self.shape.buffer(-T + 0.01, join_style=2)
        b.slab(inner, -0.45, self.level + 0.045, "floor", "inside")      # the shops lay their own floors 0.015 higher
        if self.storeys > 1:
            b.slab(inner, self.floor - 0.30, self.floor, "floor", "inside", "inside")
        b.slab(inner.difference(self.well) if self.well else inner, self.roof - 0.28, self.roof, "roof", "inside", "inside")
        for a, c, *level in parts:
            (ax, ay), (cx, cy) = g(a, c)
            line = LineString([(ax, ay), (cx, cy)]).buffer(0.06, cap_style=2).intersection(inner)
            for z0, z1 in ([(self.level + 0.06, self.floor - 0.30)] if self.storeys > 1 and "up" not in level else []) + ([(self.floor, self.roof - 0.28)] if self.storeys > 1 else [(0.06, self.roof - 0.28)]):
                b.slab(line, z0, z1, "inside")
            if "wall" in level:                      # a party wall rising through the roof
                b.slab(LineString([(ax, ay), (cx, cy)]).buffer(0.13, cap_style=2).intersection(inner), self.roof, self.top + self.cap - 0.02, self.trim)
        for x, y in self.plain:
            b.slab(box(x - 0.28, y - 0.22, x + 0.28, y + 0.22), self.roof, self.roof + 0.95, self.wall)
            b.slab(box(x - 0.36, y - 0.30, x + 0.36, y + 0.30), self.roof + 0.95, self.roof + 1.05, "trim")
        return b.make(self.st.mats), self.g.make(self.st.mats)

    def pipe(self, s, z1=None, foot=None, hopper=True, mat="zinc"):
        """A rainwater pipe, zinc with a hopper unless the photographs say otherwise."""
        p, b, z1 = self.path, self.b, z1 or self.roof
        foot = self.lift(s) + 0.05 if foot is None else foot
        b.tube([p.map(s, z1 - 0.1, 0.07), p.map(s, foot + 0.07, 0.07), p.map(s, foot, 0.16)], 0.045, mat)
        if hopper:
            b.block(p, s - 0.13, s + 0.13, z1 - 0.12, z1 + 0.12, 0.18, 0.0, "zinc")
        for z in (1.2, 2.9, 4.8, 6.6):
            if foot < z < z1 - 0.4:
                b.block(p, s - 0.065, s + 0.065, z, z + 0.03, 0.125, 0.0, "iron")


def reach(path, s, line):
    """How far a canopy stands out: from the wall, along its normal, to the surveyed edge."""
    p, m = path.frame(s)
    hit = LineString([p, (p[0] + m[0] * 9, p[1] + m[1] * 9)]).intersection(LineString(line))
    return Point(p).distance(hit) if not hit.is_empty else None


def sweep(h, s0, s1, edge, z=3.85, tip=(2.4, 0.6), square=(None, None), deep=0.80):
    """The Via Querini canopy: a flat top, a thin edge, and an underside that deepens towards the wall and curves down into it. The section was read off
    the canopy's own flat end on two street photographs, solved apart; they agree to 2 cm, and the other row's canopy has the same one."""
    line, p = g(*bend(edge, 0.8)), h.path
    line = [tuple(Vector(line[0]) + (Vector(line[0]) - Vector(line[1])).normalized() * 4), *line, tuple(Vector(line[-1]) + (Vector(line[-1]) - Vector(line[-2])).normalized() * 4)]
    cove = [(x, y * deep / 0.80) for x, y in ((0.0, 0.77), (0.03, 0.70), (0.07, 0.64), (0.12, 0.595), (0.17, 0.56), (0.28, 0.51))]

    def section(s):
        d = reach(p, s, line) or 1.9
        for near, r in ((s - s0, tip[0]), (s1 - s, tip[1])):
            if 0 < r and near < r:
                d *= max(0.22, sqrt(max(0.0, 1 - (1 - near / r) ** 2)))
        k = min(1.0, d / 1.0)
        return [(d, z), (-0.05, z), (-0.05, z - deep), *[(x * k, z - y) for x, y in cove], (d - 0.03, z - 0.09), (d, z - 0.07)]

    loft(h.b, p, s0, s1, section, lambda i: "screed" if i == 0 else "trim", each=0.45, square=square)


# The street ---------------------------------------------------------------------------

class Street:
    def __init__(self):
        self.group = bpy.data.collections.new("S  Via Querini Stampalia")
        bpy.context.scene.collection.children.link(self.group)
        self.mats, self.rooms, self.made = palette(), [], []
        self.rnd = random.Random(1937)

    def house(self, *a, **k):
        return House(self, *a, **k)


def along(table):
    """A measure that changes along a front, read off a table of (station, measure)."""
    def at(s):
        for (a, u), (c, v) in zip(table, table[1:]):
            if s <= c:
                return u + (v - u) * min(1.0, max(0.0, (s - a) / (c - a)))
        return table[-1][1]
    return at


def dressed(h, s, z, w, tall, mat="trim", wide=0.22, foot=True, d=0.03):
    """A flat band of plaster round an opening."""
    outer = box(s - w / 2 - wide, z - (wide if foot else 0), s + w / 2 + wide, z + tall + wide)
    h.b.panel(h.path, outer.difference(rect(s, z, w, tall)), d, -0.01, mat, mat, mat, mat)


def crest(h, s0, s1, drop=0.14):
    """The dark band along the edge of a parapet."""
    h.b.block(h.path, s0, s1, h.top - drop, h.top + h.cap - 0.01, 0.036, -0.01, "brown")


def cornice(b, path, s0, s1, z, high, out, mat="trim"):
    """A moulded cornice: a fillet, a hollow and a square edge, as today's photographs show them under the crests and over the shops."""
    b.profile(path, [(-0.02, z), (out * 0.25, z), (out * 0.25, z + high * 0.16), (out * 0.45, z + high * 0.32), (out * 0.66, z + high * 0.60), (out, z + high * 0.70), (out, z + high), (-0.02, z + high)], mat, s0, s1)


def lattice(b, path, shape, at, mat, wide=0.44, d=0.020, gap=0.012, stud=0.0):
    """Cement render scored aslant into diamonds, each `wide` from corner to corner, with a small stud in the middle of each if one is asked for."""
    (s0, z0, s1, z1), r = shape.bounds, wide / 2
    for i in range(int((s0 - at[0]) / r) - 2, int((s1 - at[0]) / r) + 3):
        for k in range(int((z0 - at[1]) / r) - 2, int((z1 - at[1]) / r) + 3):
            if (i + k) % 2:
                continue
            x, z, q = at[0] + i * r, at[1] + k * r, r - gap
            for piece in pieces(Polygon([(x - q, z), (x, z - q), (x + q, z), (x, z + q)]).intersection(shape)):
                if piece.area > 0.0008:
                    b.panel(path, piece, d, 0.0, mat, mat, mat, mat)
            if stud and shape.contains(Point(x, z).buffer(stud * 1.5)):
                b.panel(path, Point(x, z).buffer(stud, 3), d + 0.030, d - 0.002, mat, mat, mat, mat)


def niche(h, s, z=2.42):
    """A shallow arched niche over a shop door: a dark ring round a pale spiral, like a shell."""
    outer, inner = arch(s, z, 1.36, 0.36), arch(s, z, 1.03, 0.36)
    h.b.panel(h.path, outer.difference(inner), 0.05, -0.01, "brown", "brown", "brown", "brown")
    turn = [(0.04 + 0.27 * k / 66, 2 * pi * k / 24) for k in range(67)]
    h.b.tube([h.path.map(s + r * cos(t), z + 0.45 + r * sin(t), 0.004) for r, t in turn], 0.022, "trim", sides=8)


def rough_arch(h, s, w=0.98, spring=1.93):
    """The arched house door, in a ring of rough stones set in the plaster with gaps between them."""
    b, p, m = h.b, h.path, h.joinery
    foot = h.lift(s) + 0.05
    shape = arch(s, foot, w, spring - foot)
    h.holes.append(shape)
    b.block(p, s - w / 2, s + w / 2, -0.44, foot + 0.006, 0.10, -T - 0.02, "step")
    light = arch(s, spring - 0.12, w - 0.18, 0.12)
    b.panel(p, shape.difference(light), -0.17, -0.22, m, m, m, m)
    h.g.panel(p, light, -0.195, -0.199, "glass", "glass", "glass", "glass")
    b.block(p, s - 0.012, s + 0.012, foot + 0.01, spring - 0.12, -0.155, -0.172, m)
    r0, n = w / 2 + 0.01, 9
    for k in range(n):
        t = pi * (k + 0.5) / n + h.rnd.uniform(-0.03, 0.03)
        half, r1 = pi / n * h.rnd.uniform(0.34, 0.43), r0 + h.rnd.uniform(0.20, 0.32)
        ring = [(r0, t - half), (r1, t - half * h.rnd.uniform(0.85, 1.1)), (r1 + h.rnd.uniform(0.01, 0.04), t), (r1, t + half * h.rnd.uniform(0.85, 1.1)), (r0, t + half)]
        b.panel(p, Polygon([(s + r * cos(a), spring + r * sin(a)) for r, a in ring]), 0.045, -0.01, "stone", "stone", "stone", "stone")


def seafront(st):
    """South block, east half of the long two-storey range: the curve. Stations are metres back from the corner house, as the air photograph of 1940, the
    postcard and today's photographs all give them."""
    h = st.house("sea", "ivory", 8.55, 3.85, joinery="brown", roof=7.60, seed=3)
    p, b, e = h.path, h.b, h.s(2848.22, -3918.31)
    back = lambda t0, t1: (e - (t0 + t1) / 2, abs(t1 - t0))
    # Windows, balcony doors, a toned upright and wide shop openings
    for t0, t1 in ((2.30, 3.45), (12.85, 14.00), (16.65, 17.80), (20.65, 21.75), (31.00, 32.10)):
        s, w = back(t0, t1)
        h.window(s, 4.68, w, 1.77, 2, 3)
    for t0, t1 in ((7.55, 8.80), (25.85, 27.00)):
        s, w = back(t0, t1)
        h.french(s, w, 2.55, z=3.90)
    # Four panels of zigzag relief stand between them, under long mouldings
    for t0, t1 in ((3.55, 7.45), (8.90, 12.75), (21.85, 25.75), (27.10, 30.90)):
        s, w = back(t0, t1)
        h.hole(s, 4.68, w, 1.77)
        zigzag(b, p, s - w / 2, s + w / 2, 4.68, 6.45, round(w / 0.41))
    for t0, t1, z in ((2.05, 14.15, 6.45), (20.55, 32.40, 6.45), (2.15, 7.45, 4.58), (8.90, 25.75, 4.58), (27.10, 32.10, 4.58)):
        b.block(p, e - t1, e - t0, z, z + (0.08 if z > 5 else 0.10), 0.05, -0.05, "trim")
    shops = ((29.25, 32.40, dict(down=1.0)), (24.45, 27.95, dict(trade="drogheria", down=0.12, depth=5)), (19.30, 22.95, dict(down=1.0)), (11.25, 14.85, dict(trade="salsamenteria", blind=0.25, depth=5)), (6.10, 9.75, dict(trade="frutta", down=0.36, depth=5)), (1.10, 4.55, dict(trade="mescita", depth=5, door=1)))
    for t0, t1, kind in shops:
        s, w = back(t0, t1)
        h.shop(s, w, 2.76, **kind)
    h.door(e - 17.13, 0.95, 2.45)
    # Over the party wall stands an upright of grey cement, scored aslant into diamonds 0.44 m wide with a stud in each. A photograph of today shows it square on;
    # its colour in 1938 is not known
    s, w = back(15.95, 18.60)
    field = box(s - w / 2, 4.65, s + w / 2, 8.33)
    h.paint(field, "grey", 0.004)
    lattice(b, p, field.difference(box(e - 17.80 - 0.02, 4.60, e - 16.65 + 0.02, 6.47)), (s - w / 2 + 0.21, 4.86), "grey", stud=0.026)
    for t0, t1 in ((4.55, 6.10), (9.75, 11.25), (14.85, 16.60), (17.65, 19.30), (22.95, 24.45), (27.95, 29.25)):
        h.paint(box(e - t1 + 0.18, 0.42, e - t0 - 0.18, 2.90), "ochre")
        h.paint(box(e - t1 + 0.18, 2.90, e - t0 - 0.18, 3.16), "brown")
    h.paint(box(e - 14.15, 3.80, e - 2.10, 4.58), "ochre")
    b.block(p, 0.0, 0.36, -0.44, h.top, 0.05, -0.02, "trim")
    # The canopy starts as the narrow ledge of the long front, is widest at the bend and draws in again to the corner house. It is a balcony too: a low
    # rail of two tubes runs along its edge
    out = along([(e - 34.5, 1.12), (e - 20.3, 1.12), (e - 17.1, 1.35), (e - 15.0, 1.50), (e - 10.7, 1.48), (e - 7.7, 1.25), (e - 4.8, 1.00), (e, 1.00)])
    s0, s1 = 0.05, e - 0.05
    loft(b, p, s0, s1, lambda s: [(-0.05, 3.29), (out(s) - 0.03, 3.29), (out(s), 3.32), (out(s), 3.87), (out(s) - 0.11, 3.87), (out(s) - 0.11, 3.73), (-0.05, 3.77)], lambda i: "screed" if i == 5 else "trim")
    fine = p.cuts(s0 + 0.45, s1 - 0.10, 0.8)
    for y, r in ((4.06, 0.013), (4.28, 0.017)):
        b.tube([p.map(fine[0], y, 0.02), *[p.map(q, y, out(q) - 0.06) for q in fine], p.map(fine[-1], y, 0.02)], r, "enamel", sides=8)
    for q in fine[::3]:
        b.tube([p.map(q, 3.82, out(q) - 0.06), p.map(q, 4.28, out(q) - 0.06)], 0.015, "enamel", sides=8)
    b.block(p, 0.36, e, 8.36, h.top, 0.035, -0.02, "trim")
    # The cafe's awning, in broad stripes
    awning(b, p, e - 2.85, 5.2, 3.18, 2.55, 0.95, h.rnd, second="straw")
    for x, y, z, tall in ((2829.6, -3927.3, 4.75, 1.5), (2836.0, -3925.0, 4.75, 1.5), (2824.2, -3927.2, 0.9, 1.45)):
        h.window(h.s(x, y), z, 0.9, tall, 2, 3, h.rnd.choice(("open", "open", "half", "closed")), mat="green")
    h.pipe(0.18)
    h.pipe(e - 15.8, foot=3.78)
    h.plain += g((2833.0, -3931.0))
    h.finish([((2840.2, -3932.5), (2835.9, -3924.6), "wall"), ((2827.6, -3936.2), (2827.2, -3927.0)), ((2832.2, -3936.0), (2831.2, -3927.0)), ((2845.6, -3927.2), (2839.0, -3921.6))])


def seawest(st):
    """South block, west half of the range: the long front to the sea, and the west front behind the cinema, which begins at the party wall."""
    h = st.house("sea-west", "ivory", 8.17, 3.75, joinery="brown", roof=7.30, seed=6)
    p, b, e = h.path, h.b, h.s(2822.3, -3934.98)
    # The long front as the photograph of the parade shows it, with its camera solved: metres from the bend at the south-west corner, 38.83 to the party wall. Windows and
    # doors fall on the print to a few centimetres. The first window and the first balcony's door lie outside the picture: they follow the other end, whose mirror the
    # rest of the front is
    w = lambda x: e - 38.83 + x
    sill, head = 4.61, 5.86
    for x0, x1, n in ((18.78, 22.90, 6), (24.05, 26.62, 4), (27.78, 30.37, 4), (31.63, 35.75, 6)):
        s, wide = w((x0 + x1) / 2), x1 - x0
        h.window(s, sill, wide, head - sill, n, 1, sill=False, dress=False, mat="brown")
        for k in range(n):                                  # shutters, shut
            louvre(b, p, w(x0) + wide * (k + 0.5) / n, sill, wide / n - 0.012, head - sill, "brown", d=-0.05)
    b.block(p, w(17.15), w(36.98), 4.47, sill, 0.07, -0.05, "brown")
    b.block(p, w(17.15), w(36.98), 6.12, 6.29, 0.12, -0.05, "brown")
    for x in (17.92, 37.745):
        h.window(w(x), 3.75, 1.35, 3.24, 2, 4, sill=False, dress=False, mat="brown")
        for k in (-1, 1):
            louvre(b, p, w(x) + k * 0.3375, 3.75, 0.66, 3.24, "brown", d=-0.05)
    slab(b, p, w(17.10), w(18.82), 3.88, 0.96, 0.30, 0.03)
    slab(b, p, w(36.95), e - 0.02, 3.72, 1.18, 0.33, 0.02)
    for x0, x1, z, out in ((17.10, 18.82, 3.88, 0.96), (36.95, 38.81, 3.72, 1.18)):
        tubes(b, p, w(x0) + 0.05, w(x1) - 0.05, z, out - 0.07, 0.90, (0.35, 0.68, 1.0), post=0.85, ends=(True, x0 < 30))
    # Under it a dark field with a stepped cornice, and in it ten narrow openings, all with their heads at 2.90. Two behind the crowd are inferred, and so is the colour:
    # the print gives its tone only
    h.paint(box(w(18.90), 0, w(36.91), 3.08), "rose", 0.03)
    b.profile(p, [(-0.02, 3.07), (0.05, 3.07), (0.05, 3.13), (0.10, 3.16), (0.10, 3.21), (0.16, 3.23), (0.16, 3.29), (-0.02, 3.29)], "brown", w(18.75), w(36.98))
    for x0, x1, kind in ((19.36, 20.68, "emporio"), (21.30, 22.00, None), (22.50, 23.40, None), (24.30, 25.60, "modista"), (26.20, 27.15, None), (28.00, 29.30, "sartoria"), (30.00, 31.20, "latteria"), (31.85, 32.85, None),
                         (33.50, 34.45, None), (35.20, 36.20, "barbiere")):
        s, wide = w((x0 + x1) / 2), x1 - x0
        if kind:
            h.shop(s, wide, 2.90, kind, depth=4.6, mat="brown", door=0, transom=2.42)
        else:
            h.door(s, wide, 2.90, mat="brown", over=0.50)
    h.door(w(17.96), 0.94, 2.90, mat="grey", over=0.50)
    h.pipe(w(16.95), z1=7.9, hopper=False, mat="grey")
    b.block(p, w(16.08), e, 7.87, h.top, 0.035, -0.02, "trim")
    # The west front goes on from the house behind the cinema: its dark band, its dark mouldings, its balcony. The windows and the shops stand as they do today,
    # and the first of each where the side street of about 1937 shows it. How the balcony and the mouldings end is inferred
    d = lambda t: t - PARTY
    end = d(24.4)
    h.window(d(12.70), 4.80, 1.05, 1.42, 2, 3, sill=False)
    dressed(h, d(12.70), 4.80, 1.05, 1.42, "brown", foot=False)
    for t in (15.80, 18.90, 21.90):
        h.window(d(t), 4.70, 1.05, 1.52, 2, 3, sill=False)
        dressed(h, d(t), 4.70, 1.05, 1.52, "brown")
    b.block(p, 0.0, end, 6.65, 6.77, 0.07, -0.05, "brown")
    b.block(p, 0.0, d(12.95), 4.66, 4.78, 0.07, -0.05, "brown")
    b.block(p, d(12.80), d(12.95), 4.17, 4.66, 0.07, -0.05, "brown")
    b.block(p, d(12.80), end, 4.05, 4.17, 0.07, -0.05, "brown")
    h.paint(box(0.0, 7.36, d(25.0), h.top), "brown", 0.02)
    crest(h, 0.0, d(25.0))
    slab(b, p, 0.0, end, 3.72, 0.92, 0.23, edge=0.10)
    tubes(b, p, 0.0, end - 0.05, 3.72, 0.86, 0.78, (0.23, 0.61, 1.0), post=1.73, ends=(False, True), first=0.35)
    # The perfumer's name is read off a photograph of the street; which door was theirs is not recorded
    for t, w, trade in ((12.22, 1.65, "profumi"), (15.45, 1.90, "calzolaio"), (18.35, 1.90, "tabacchi"), (21.25, 1.90, "merceria")):
        h.shop(d(t), w, 2.56, trade, depth=4.4, deep=-0.17, sign="AL SOVRANO DEI PROFUMI" if trade == "profumi" else None)
    h.door(d(23.75), 1.0, 2.55)
    b.block(p, d(10.77), d(11.40), -0.44, 3.47, 0.05, -0.02, "brown")
    b.block(p, d(11.40), d(11.42), -0.44, 3.47, 0.05, -0.02, "ivory")
    # A small lamp on an arm and a stay, on the dark pilaster
    arm = d(10.82)
    b.tube([p.map(arm, 3.32, 0.03), p.map(arm, 3.34, 0.36)], 0.011, "iron", sides=6)
    b.tube([p.map(arm, 3.12, 0.03), p.map(arm, 3.33, 0.28)], 0.008, "iron", sides=6)
    b.tube([p.map(arm, 3.35, 0.34), p.map(arm, 3.31, 0.46)], 0.055, "iron", sides=12)
    # The courts. The east wall of the wing between them is plain in 1940: two windows, a balcony door and the openings under them
    wing = h.s(2804.59, -3916.99)
    h.window(wing - 7.05, 4.45, 1.10, 1.75, 2, 3)
    h.window(wing - 4.12, 4.65, 1.05, 1.60, 2, 3)
    h.window(wing - 5.45, 5.33, 0.42, 0.38, 1, 1, dress=False)
    h.french(wing - 2.50, 1.00, 2.55, z=3.80)
    slab(b, p, wing - 4.10, wing - 1.20, 3.77, 0.85, 0.16, 0.04)
    rail(b, p, wing - 4.05, wing - 1.25, 3.77, 0.78)
    h.door(wing - 2.40, 0.90, 1.95)
    h.window(wing - 0.95, 1.25, 0.90, 1.15, 2, 2)
    for x, y, z, tall in ((2809.0, -3927.5, 4.65, 1.5), (2814.0, -3927.8, 4.65, 1.5), (2819.0, -3928.1, 4.65, 1.5), (2809.0, -3927.5, 0.9, 1.45), (2814.0, -3927.8, 0.9, 1.45)):
        h.window(h.s(x, y), z, 0.9, tall, 2, 3, h.rnd.choice(("open", "open", "half", "closed")), mat="green")
    h.door(h.s(2818.6, -3928.1), 0.95, 2.25)
    h.plain += g((2801.6, -3922.2), (2792.6, -3927.6), (2814.0, -3931.0))
    h.finish([((2795.9, -3933.2), (2798.6, -3923.6), "wall")] + [((x, -3936.2), (x - 0.3, -3926.8)) for x in (2807.2, 2810.9, 2814.95, 2820.1)] + [((2789.6, -3931.4), (2794.6, -3922.6))])


def westend(st):
    """The house behind the cinema, which a taller one has since replaced, and the house at the north-west corner, which still stands. A print of the 1940s, taken from
    the square, looks straight at both. One pale front with dark window bands and one balcony runs over the two as far as the rainwater pipe; there the second begins,
    with its round window, its arched door and its dark band."""
    h = st.house("west-end", "ivory", 8.42, 3.75, joinery="brown", roof=7.40, seed=4)
    p, b, full = h.path, h.b, h.path.length
    d = lambda t: t - PIPE if t >= PIPE else full - PIPE + t
    first = d(0.0)
    # North of the pipe: a balcony door and a window in dark bands
    h.window(d(0.80), 3.90, 0.94, 2.72, 2, 4, "closed", sill=False)
    dressed(h, d(0.80), 3.90, 0.94, 2.72, "brown", foot=False)
    h.window(d(3.50), 4.73, 1.17, 1.90, 2, 3, "closed", sill=False)
    dressed(h, d(3.50), 4.73, 1.17, 1.90, "brown")
    crest(h, first, full - 0.01)
    slab(b, p, first, full - 0.005, 3.87, 0.92, 0.21, edge=0.09)
    tubes(b, p, first, full - 0.08, 3.87, 0.86, 0.82, (0.31, 0.68, 1.0), post=1.62, ends=(False, True), first=0.15)
    niche(h, d(0.73))
    h.door(d(0.83), 1.14, 2.20)
    b.block(p, first, d(1.42), 2.31, 2.42, 0.05, -0.02, "brown")
    h.shop(d(3.535), 3.37, 2.82, "mescita", depth=4.4, deep=-0.20)
    b.block(p, d(1.85), d(5.22), 2.90, 3.42, 0.02, -0.02, "brown")
    for k in range(6):
        b.block(p, d(1.87), d(5.20), 2.93 + 0.08 * k, 2.98 + 0.08 * k, 0.045, 0.0, "louvre")
    b.block(p, d(1.40), full - 0.05, 3.43, 3.51, 0.05, -0.02, "brown")
    h.pipe(d(5.69), z1=8.15, hopper=False, mat="brown")
    # South of it, the parapet a hand lower
    h.low = (0.0, first, 8.22)
    coping(b, Path.poly([tuple(p.map(s, 0, 0))[:2] for s in p.cuts(0.0, first - 0.001, 9)]), T, 8.22, "trim", 0.03, 0.13)
    s1 = d(PARTY)
    b.block(p, 0.05, s1, 8.08, 8.34, 0.036, -0.01, "brown")
    h.paint(box(0.0, 7.36, s1, 8.20), "brown", 0.02)
    h.round(d(6.74), 5.97, 0.40)
    h.b.panel(p, Point(d(6.74), 5.97).buffer(0.52, 24).difference(Point(d(6.74), 5.97).buffer(0.40, 24)), 0.056, 0.0, "brown", "brown", "brown", "brown")
    rough_arch(h, d(6.77))
    h.french(d(9.27), 1.18, 2.98, z=3.77)
    b.block(p, d(7.73), s1, 6.65, 6.77, 0.07, -0.05, "brown")
    b.block(p, d(7.73), d(7.88), 4.66, 6.65, 0.07, -0.05, "brown")
    for t0, t1 in ((7.88, 8.68), (9.86, PARTY)):
        b.block(p, d(t0), d(t1), 4.66, 4.78, 0.07, -0.05, "brown")
    slab(b, p, d(7.75), s1, 3.72, 0.92, 0.23, edge=0.10)
    tubes(b, p, d(7.80), s1, 3.72, 0.86, 0.78, (0.23, 0.61, 1.0), post=1.73, ends=(True, False), first=1.37)
    b.block(p, d(5.86), d(7.69), 3.34, 3.42, 0.04, -0.02, "brown")
    b.block(p, d(7.72), d(8.00), -0.44, 3.49, 0.07, -0.02, "brown")
    b.block(p, d(8.00), d(8.02), -0.44, 3.49, 0.07, -0.02, "ivory")
    h.shop(d(9.31), 2.30, 2.66, "abbigliamento", depth=4.4, deep=-0.17)
    # Its side towards the court
    c0 = h.s(2789.6, -3912.67)
    h.window(c0 - 4.0, 4.65, 0.95, 1.75, 2, 3)
    h.window(c0 - 6.9, 5.45, 1.40, 1.45, 3, 2)
    h.door(c0 - 3.05, 0.95, 2.6)
    h.plain += g((2786.6, -3918.8))
    h.finish([((2782.3, -3920.7), (2793.2, -3918.9))])

    # The house at the north-west corner. Today's photographs give its north front; its west front stands, and the print of the 1940s shows its south end
    q = st.house("north-west", "ivory", 8.416, 3.90, joinery="brown", roof=7.40, seed=7)
    n0, w1, qb = q.s(2787.5, -3904.3), q.s(2780.3, -3915.3), q.b
    q.french(n0 + 3.45, 1.15, 2.70)
    q.round(n0 + 6.70, 5.95, 0.44)
    q.window(w1 - 6.85, 4.62, 1.10, 1.92, 2, 3, "closed", sill=False)
    dressed(q, w1 - 6.85, 4.62, 1.10, 1.92, "brown")
    for t in (4.35, 1.20):
        q.window(w1 - t, 3.90, 0.94, 2.72, 2, 4, "closed", sill=False)
        dressed(q, w1 - t, 3.90, 0.94, 2.72, "brown", foot=False)
    q.shop(n0 + 3.65, 2.9, 2.80, "merceria", depth=4.2)
    q.shop(n0 + 7.20, 1.5, 2.80, "ghiaccio", depth=4.2)
    q.shop(w1 - 4.05, 1.95, 2.82, "tabacchi", depth=4.2)
    q.window(w1 - 6.10, 0.80, 1.20, 1.60, 2, 2)
    niche(q, w1 - 1.05)
    q.door(w1 - 1.12, 1.14, 2.20)
    qb.block(q.path, w1 - 1.75, w1, 2.31, 2.42, 0.05, -0.02, "brown")
    slab(qb, q.path, n0 + 0.9, w1, 3.86, 0.92, 0.26, 0.04)
    tubes(qb, q.path, n0 + 0.95, w1, 3.86, 0.86, 0.92, (0.24, 0.62, 1.0), post=1.42, ends=(True, False), first=0.0)
    crest(q, n0, w1)
    # Its court side, 1940
    c0 = q.s(2789.6, -3912.67)
    for s, z, w, tall in ((0.92, 4.20, 0.85, 1.90), (3.75, 5.50, 0.48, 0.85), (6.17, 4.45, 1.05, 1.95), (1.65, 6.63, 0.30, 0.34)):
        q.window(c0 + s, z, w, tall, 2 if w > 0.6 else 1, 3 if w > 0.6 else 1, "open" if s > 6 else None, dress=w > 0.6)
    q.window(c0 + 3.9, 1.35, 1.45, 2.05, 2, 3)
    q.plain += g((2784.6, -3909.6))
    q.finish([((2777.6, -3909.8), (2789.6, -3908.8)), ((2783.6, -3909.4), (2784.6, -3914.6))])


def boxed(h, s0, s1, first=0.66, last=0.88, z=3.72, out=1.05, thick=0.24, past=0.06, high=0.80):
    """A box balcony: a plastered parapet with one slot of upright bars, on a slab of two steps. first and last bound the slot, past is how far the slab
    runs on beyond the parapet. The bars are stout, a hand and a half apart, with a collar: the street view shows five of them."""
    b, p, wide = h.b, h.path, s1 - s0
    slab(b, p, s0, s1 + past, z, out, thick, 0.10, "ochre", "screed")
    x0, x1 = s0 + wide * first, s0 + wide * last
    for q0, q1 in ((s0, x0), (x1, s1)):
        b.block(p, q0, q1, z - 0.02, z + high, out - 0.05, out - 0.19, "ochre")
        b.block(p, q0 - 0.03 * (q0 == s0), q1 + 0.03 * (q1 == s1), z + high, z + high + 0.08, out - 0.02, out - 0.22, "trim")
    for q in (s0, s1 - 0.14):
        b.block(p, q, q + 0.14, z - 0.02, z + high, out - 0.19, 0.0, "ochre")
        b.block(p, q - 0.03, q + 0.17, z + high, z + high + 0.08, out - 0.22, 0.0, "trim")
    d, m = out - 0.12, max(2, round((x1 - x0) / 0.2))
    for y, r in ((z + high - 0.02, 0.022), (z + 0.20, 0.014)):
        b.tube([p.map(x0, y, d), p.map(x1, y, d)], r, "iron", sides=8)
    for s in [x0 + (x1 - x0) * k / m for k in range(1, m)]:
        b.tube([p.map(s, z, d), p.map(s, z + high - 0.02, d)], 0.016, "iron", sides=8)
        b.tube([p.map(s, z + 0.585, d), p.map(s, z + 0.655, d)], 0.027, "iron", sides=8)


def corner(st):
    """The house at the east end, seen on the postcard from the sea and on the street view from Via Querini."""
    h = st.house("corner", "ivory", 8.91, 4.15, joinery="brown", roof=8.10, seed=5)
    a, n = h.s(2848.22, -3918.31), h.s(2851.70, -3905.22)
    p, top = h.path, h.top
    # East front: six windows between pale piers, two box balconies and a cafe below. Placed from three pictures at once: the postcard, which looks along the wall, the air photograph
    # of 1940, which looks square at it, and today's air picture. The wide cafe door shows on the postcard with one leaf standing open
    base, head = 5.02, 6.88
    for k, c in enumerate((1.40, 3.37, 5.41, 7.73, 9.82, 11.81)):        # a wider pier in the middle: three photographs show it
        c += a
        if k in (1, 4):
            h.window(c, 4.15, 1.05, head - 4.15, 2, 4, sill=False)
            boxed(h, *((a + 2.56, a + 4.46) if k == 1 else (a + 8.82, a + 10.84)), z=4.12, out=0.82, high=0.86)
        else:
            h.window(c, base, 1.05, head - base, 2, 3, sill=False)
    h.paint(box(a + 0.10, base, n, head + 0.15), "trim", 0.03)
    h.b.block(p, a + 0.06, n, base - 0.10, base, 0.09, -0.02, "trim")
    h.b.block(p, a + 0.06, n, head + 0.15, head + 0.23, 0.08, -0.02, "trim")
    for c, w in ((1.60, 1.18), (5.55, 1.20), (7.98, 1.22)):
        h.window(a + c, 1.02, w, 2.02, 2, 3, mat="brown")
    h.door(a + 3.50, 1.60, 2.96)
    for c, w, side in ((9.95, 1.55, 1), (11.92, 1.35, -1)):
        h.shop(a + c, w, 2.97, "mescita", mat="brown", depth=4.6, door=side)
    h.b.block(p, a + 7.00, a + 13.10, 3.08, 3.41, 0.06, -0.02, "plate")
    lettering("CAFFÈ", p, a + 9.95, 3.25, 0.23, "ink", st.group, st.mats, 0.064, spread=1.5)
    # North front, read off both street photographs, which agree to a hand's width. The tall window comes first, with its sill on the dado, then the door
    h.window(n + 5.93, 0.89, 1.17, 2.11, 2, 3)
    h.door(n + 8.16, 1.53, 3.01, over=0.62)
    for s, z, tall in ((10.10, 2.15, .91), (12.39, 2.15, .91), (10.09, 6.01, .94), (12.37, 6.01, .94)):
        h.window(n + s, z, 0.84, tall, 2, 2, "closed", mat="louvre", dress=False)
    h.window(n + 5.62, base, 1.05, head - base, 2, 3, sill=False)
    h.french(n + 7.90, 1.08, head - 4.15)
    h.paint(box(n, base, n + 9.28, head + 0.15), "trim", 0.03)
    h.b.block(p, n, n + 7.00, base - 0.10, base, 0.09, -0.02, "trim")
    h.b.block(p, n, n + 9.28, head + 0.15, head + 0.23, 0.08, -0.02, "trim")
    boxed(h, n + 7.08, n + 8.80, 0.09, 0.70, z=4.03, out=0.92, thick=0.18, past=0.18, high=0.84)
    # Colours: one strong tone all over, the same as the seafront's piers on the postcard, with white in the window band. The stair bay beside the
    # balcony is light from top to bottom, with a raised edge, and a dark upright ends the front
    b0, b1 = n + 9.37, n + 12.98
    plinth = 0.84
    h.paint(box(0.0, plinth, a, top), "ochre")
    band = [box(a, 3.40, n, base - 0.10), box(a, head + 0.23, n, top), box(n, plinth, b0, base - 0.10), box(n, head + 0.23, b0, top), box(n + 9.28, base - 0.10, b0, head + 0.23), box(b1, plinth, p.length, top)]
    for q in band:
        h.paint(q, "ochre")
    h.b.block(p, b0 - 0.06, b0, 0.90, top, 0.035, -0.02, "trim")
    h.b.block(p, b0, b1, 1.46, 1.54, 0.05, -0.02, "trim")
    h.b.block(p, b0, b1, 7.94, 8.02, 0.05, -0.02, "trim")
    # West and south sides
    for x, y in ((2838.9, -3904.1), (2840.2, -3910.4)):
        h.window(h.s(x, y), 5.05, 0.95, 1.6, 2, 3, "open")
        h.window(h.s(x, y), 1.05, 0.95, 1.6, 2, 3, "half")
    h.door(h.s(2840.8, -3913.0), 0.95, 2.4)
    h.pipe(a + 0.12)
    # The flat roof inside the parapet is clear at both former stack positions on air-1940 (see survey/roof-29.md).
    h.finish([((2839.0, -3909.4), (2851.2, -3911.8)), ((2845.3, -3910.6), (2846.6, -3902.8)), ((2844.0, -3918.0), (2845.0, -3910.2))])


def rows(st):
    """The two low rows under their canopies, facing each other across Via Querini."""
    n = st.house("row-north", "ivory", 4.05, 9.9, joinery="brown", roof=3.95, cap=0.08, seed=8, storeys=1)
    names = [("MESCITA", "mescita"), ("CALZOLAIO", "calzolaio"), ("FRUTTA E VERDURA", "frutta"), ("SALSAMENTERIA", "salsamenteria"), ("MERCERIA", "merceria"), ("EMPORIO", "emporio"), ("", "emporio"), ("TABACCHI E SALI", "tabacchi"), ("PANIFICIO", "panificio"), ("", "panificio")]
    for k, (word, trade) in enumerate(names):
        n.shop(n.s(2834.05 - 4.87 * k, -3891.6 if k == 9 else -3889.2), 3.25, 2.95, trade, z=0.17, sign=word or None, plate=(3.12, 0.32), depth=4.0, blind=(0.0, 0.55, 0.0, 0.0, 0.62, 0.0, 0.5, 0.0, 0.35, 0.6)[k], door=-1, mat=("brown", "green", "brown", "white", "brown", "green", "green", "brown", "white", "white")[k], deep=-0.26)
    sweep(n, 0.02, n.s(2837.76, -3890.23) - 0.02, N_EDGE, z=4.12, tip=(2.4, 0), square=(None, (0, 1)), deep=0.66)
    n.b.slab(orient(Polygon(g(*bend(N_SHOP, 0.9), *bend(N_STRIP[::-1], 0.9)))), 3.95, 4.11, "screed", "trim")
    for x in (2833.2, 2828.2, 2823.5, 2818.3, 2813.5, 2808.2, 2803.1, 2796.9, 2792.0):
        s = n.s(x, -3884.2)
        n.door(s, 0.85, 2.15) if int(x) % 2 else n.window(s, 1.35, 0.7, 0.8, 2, 2, mat="green", dress=False)
    n.finish([((x, -3893.7), (2818.6 + (x - 2818.6) * 1.11, -3880.2)) for x in (2831.6, 2826.75, 2821.9, 2817.0, 2812.1, 2807.3, 2802.4, 2797.5, 2792.7)])

    s_ = st.house("row-south", "ivory", 4.21, 9.9, joinery="brown", roof=4.04, cap=0.08, seed=9, storeys=1)
    a, z = s_.s(2833.68, -3900.78), s_.s(2798.45, -3901.34)
    trades = [("SARTORIA", "sartoria"), ("MODISTA", "modista"), ("BARBIERE", "barbiere"), ("ACQUA E GHIACCIO", "ghiaccio"), ("DROGHERIA", "drogheria"), ("LATTERIA", "latteria"), ("ABBIGLIAMENTO", "abbigliamento")]
    # Seven shops: the party walls show on today's roof, 5.06 m apart, and the first two shops stand on both street photographs
    pitch = 5.06
    for k, (word, trade) in enumerate(trades):
        s_.shop(a + 2.53 + pitch * k, 3.25, 2.95, trade, z=0.17, sign=word, plate=(3.12, 0.32), depth=4.8, blind=(0, 0, 0.0, 0.3, 0, 0.45, 0)[k], door=1, mat=("green", "white", "white", "brown", "brown", "green", "brown")[k], deep=-0.26)
    sweep(s_, a + 0.02, z - 0.02, S_EDGE, z=4.27, tip=(0, 0.8), square=((0, 1), None))
    # The flat end towards the taller house, under a dark cap that runs on to the tip of the canopy
    w = s_.s(2832.0, -3907.9)
    s_.b.block(s_.path, w + 0.02, s_.path.length if a < 1 else a, 4.10, 4.27, 0.05, -0.02, "brown")
    cap = Path.poly(g((2833.69, -3900.80), (2833.69, -3898.73)))
    s_.b.block(cap, 0, cap.length, 4.10, 4.275, 0.04, -0.02, "brown")
    s_.b.slab(orient(Polygon(g(*bend(S_SHOP, 0.9), *bend(S_STRIP[::-1], 0.9)))), 4.04, 4.265, "screed", "trim")
    for x, y in ((2801.8, -3906.05), (2806.4, -3906.0), (2811.0, -3907.7), (2816.0, -3907.35), (2821.0, -3907.3), (2826.7, -3907.55), (2831.0, -3907.8)):
        s = s_.s(x, y)
        s_.door(s, 0.85, 2.15) if int(x) % 2 else s_.window(s, 1.35, 0.7, 0.8, 2, 2, mat="green", dress=False)
    s_.finish([((x, -3909.8), (x, -3899.4)) for x in (2828.55, 2823.5, 2818.4, 2813.4, 2808.3, 2803.3)])


def east(st):
    """Centre block, east range: ochre front with balconies and awnings, white upright, round corner, and the wing behind it."""
    top, floor = 8.95, 4.50
    h = st.house("east", "ochre", top, floor, joinery="green", roof=8.60, seed=12)
    a, c0 = h.s(2854.38, -3894.43), h.s(2860.11, -3872.37)
    p, b = h.path, h.b
    bars, rail_ = (0.55, 1.0), 0.60
    # The front, station by station from the south corner: a tall blind panel, balcony doors and windows, three balconies. The first goes round the corner.
    # Every opening is read on four pictures of the wall laid flat: the air photograph of 1940, an earlier or later view from the hill in the north-east, and two of
    # the late 1940s from the hill in the east (canon/shells.toml). They agree to 0.1 m. Doors and windows take turns, 2.97 m apart. The first door is taller than the
    # rest, and shut in all four. The two dark openings that look wider in 1940 have the same width as their neighbours once the shutters are gone: the leaves stand ajar
    h.french(a + 1.20, 1.20, 3.45, "closed")
    h.french(a + 7.16, 1.20, 2.68)
    h.window(a + 10.12, 5.32, 0.98, 1.86, 2, 3, "closed")
    h.french(a + 13.10, 1.25, 2.68, "ajar")
    h.window(a + 16.15, 5.32, 0.98, 1.86, 2, 3, "ajar")
    h.french(a + 19.07, 1.20, 2.68, "closed")
    # Both street photographs show the first one from below: the underside 3.95 m up at the edge and 3.88 at the wall, the edge upright and 0.63 m high, the far end cut aslant. The older one
    # shows its rail too: posts 0.125 m in from the edge, two bars, 0.33 and 0.60 m over the floor. The postcard and both street photographs of the 1950s have the same two
    u, v = Vector(p.map(a - 1.0, 0, 0)) - Vector(p.map(a - 2.0, 0, 0)), Vector(p.map(a - 1.0, 0, 1.0)) - Vector(p.map(a - 1.0, 0, 0))
    far = tuple(-0.42 * u - 0.88 * v)[:2]
    for s0, s1, out in ((a - 2.40, a + 8.10, 1.00), (a + 11.68, a + 14.72, 0.97), (a + 17.70, a + 20.58, 0.97)):
        loft(b, p, s0, s1, lambda s, out=out: [(-0.05, 3.88), (out, 3.95), (out, 4.58), (out - 0.10, 4.58), (out - 0.10, 4.48), (-0.05, 4.48)], lambda i: "screed" if i == 4 else "trim", square=(far if s0 < a else None, None))
        first = s0 + 0.60 if s0 < a else s0 + 0.10
        tubes(b, p, first, s1 - 0.10, 4.48, out - 0.125, rail_, bars, ends=(s0 > a, True))
        for t in bars if s0 < a else ():
            b.tube([p.map(first, 4.48 + rail_ * t, out - 0.125), p.map(first - (out - 0.145) * 0.477, 4.48 + rail_ * t, 0.02)], 0.017 if t == 1 else 0.013, "enamel", sides=8)
    # Ground floor: the awnings as the air photograph shows them, two lengths over the first two shops, a gap, and three over the next two. Close under
    # the balconies, 3.72 m up, and 1.35 m out with the bar at 2.45: the card of about 1936 and the photograph of 1940 give the same to 4 cm. The openings behind reach 3.15 m
    for s0, s1 in ((0.75, 5.30), (5.44, 9.89), (10.35, 11.89), (12.10, 14.56), (14.72, 16.21)):
        awning(b, p, a + (s0 + s1) / 2, s1 - s0, 3.72, 1.35, 1.27, h.rnd)
    # The wall under them comes from the view from the north-east, which looks in below the awnings, and from the two of the late 1940s: four shops, each an opening of
    # about 2 m down to the pavement with a narrow window at one side or both, sills 1.33 m up, all heads on one line. Between the first two shops the wall is whole.
    # Two street photographs of the 1950s, found when this stood, have every opening within 0.1 m but for the third and fourth windows, 0.18 m further north, and the
    # heads: 3.14 m, on this front and round the corner alike. By then some of the windows had been cut down to doors
    # The first window, by the corner, is on the postcard along Via Querini
    for s, w, trade, m, room in ((3.56, 2.02, "tabacchi", "green", (0.45, 5.25)), (7.12, 1.96, "mescita", "brown", (5.50, 9.93)), (13.03, 1.95, "profumi", "white", (10.23, 16.00)), (19.07, 1.88, "modista", "brown", (16.25, 21.95))):
        h.shop(a + s, w, 3.14, trade, mat=m, depth=5.0, span=(a + room[0], a + room[1]))
    for s in (1.22, 9.23, 10.88, 15.20, 16.87, 21.18):
        h.window(a + s, 1.33, 0.90, 1.81, 2, 3, dress=False)
    # The round corner, from both copies of the air photograph of 1940: a white upright, a window, two balcony doors with two doors under them, and one long balcony before
    # them. Its slab is thinner than the three on the straight front and lies higher, 4.37 to 4.72 m. It begins beside the upright with a square end, 1 m deep, keeps that
    # depth for 6 m, swells to 1.3 m and ends in a rounded tip where the curve ends. A street photograph of the 1950s shows the square end from below, the air picture of 2024 from above,
    # and the picture of 1940 has the same edge to 0.1 m. The wall behind it stands 0.1 m back from the face of the upright. The ground floor is pale and scored level. The second window and the second
    # shop, out of the camera's sight, are the architects' own, who drew the corner alike on both sides of the doors
    tip, west_end = c0 + 16.80, h.s(2834.85, -3861.81)
    h.paint(box(c0 - 0.65, 0, c0 + 0.70, top), "trim", 0.05)
    h.paint(box(c0 + 0.70, 4.40, c0 + 17.45, top), "sand")
    b.block(p, c0 + 0.70, c0 + 17.45, 8.01, 8.10, 0.05, -0.02, "trim")
    b.block(p, c0 + 0.70, c0 + 17.45, 8.51, 8.59, 0.05, -0.02, "trim")
    b.block(p, c0 + 17.36, c0 + 17.45, 4.40, 8.59, 0.05, -0.02, "trim")
    h.paint(box(c0 + 17.45, 4.40, west_end, top), "ivory")
    foot_ = lambda s: h.lift(s) + 0.50
    joints = [0.0, 1.20, 1.90, 2.60, 3.30, 4.40]
    for s0, s1 in ((c0 + 0.70, c0 + 9.0), (c0 + 9.0, c0 + 17.45), (c0 + 17.45, c0 + 25.5), (c0 + 25.5, west_end)):
        for z0, z1 in zip(joints, joints[1:]):
            h.paint(box(s0, z0 + 0.012 * (z0 > 0), s1, z1), "trim", 0.022)
        h.paint(box(s0, 0, s1, foot_((s0 + s1) / 2)), "grey", 0.045)
    for s in (2.65, 14.90):
        h.window(c0 + s, 5.65, 0.95, 1.62, 2, 3)
    for s in (7.70, 9.76):
        h.french(c0 + s, 1.05, 2.32, z=4.74)
        h.door(c0 + s, 1.00, 3.25, mat="green")
    h.shop(c0 + 2.64, 3.68, 3.46, "drogheria", depth=5.0, mat="green")
    h.shop(c0 + 14.95, 3.60, 3.46, "salsamenteria", depth=4.0, mat="green")
    swell = along(bend([(c0 + s, d) for s, d in ((0.30, 0.98), (1.5, 1.01), (3.0, 1.00), (4.7, 0.94), (6.1, 1.01), (7.6, 1.15), (9.5, 1.20), (11.5, 1.20), (14.0, 1.25), (17.0, 1.31))], 0.25))
    out = lambda s: swell(s) * sqrt(max(0.02, 1 - max(0.0, 1 - (tip - s) / 0.85) ** 2))
    loft(b, p, c0 + 0.33, tip, lambda s: [(-0.05, 4.35), (out(s) - 0.02, 4.37), (out(s), 4.40), (out(s), 4.70), (-0.05, 4.72)], lambda i: "screed" if i == 3 else "trim", each=0.25)
    # Its rail, from the same street photograph: two bars, the upper one 0.70 m over the slab, and it runs round the square end to the wall
    line = [p.map(s, 4.72 + 0.70, out(s) - 0.05) for s in p.cuts(c0 + 0.40, tip - 0.35, 0.5)]
    for z, thick in ((0.38, 0.013), (0.70, 0.016)):
        b.tube([tuple(Vector(q) - Vector((0, 0, 0.70 - z))) for q in [p.map(c0 + 0.40, 5.42, 0.02), *line, p.map(tip - 0.35, 5.42, 0.02)]], thick, "enamel", sides=8)
    for q in line[::3]:
        b.tube([(q[0], q[1], 4.66), tuple(q)], 0.015, "enamel", sides=8)
    # From the end of the curve to the party wall the front is the architects' drawing, tried where photographs show the same strip: on the east front, on the west house and on
    # the terrace, where it holds to half a metre. A strip of stair, a window, two round lights with one tall window between them, three shops
    n = lambda x: c0 + x
    h.paint(box(n(18.75), 0, n(20.05), top), "sand", 0.03)
    h.window(n(19.40), 5.30, 1.15, 2.30, 2, 4, sill=False)
    h.door(n(19.40), 1.10, 3.75, mat="green", over=0.70)
    h.window(n(23.60), 5.55, 1.15, 1.95, 2, 3)
    for x in (25.96, 31.68):
        h.round(n(x), 7.15, 0.46)
    h.window(n(28.84), 5.35, 2.20, 2.90, 4, 5)
    cornice(b, p, n(17.50), west_end - 0.01, 4.40, 0.10, 0.09)
    for x0, x1, t in ((22.40, 24.85, "barbiere"), (25.90, 28.30, None), (29.30, 31.85, "latteria")):
        h.shop(n((x0 + x1) / 2), x1 - x0, 3.72, t, depth=4.4, down=0.0 if t else 1.0)
    # The street front, from the court gate to the corner. A photograph of 1938 looks along it from the west and shows it whole; today's drone still shows the same
    # openings, walled up. Three windows above, and below them a window, a shop's roller shutter, a door under a thin canopy, and under the balcony a window
    # again. A dark cornice stands 0.2 m out along the crest. The house ends at the court gate, which that picture shows beside it. By the 1950s it had grown 5 m
    # over the gate, with a balcony of its own, and so it stands today
    for s, z, w, high in ((1.27, 5.10, 0.95, 2.03), (5.71, 5.10, 1.05, 2.03), (1.17, 1.12, 0.92, 2.01)):          # pale shutters, shut, behind a deep reveal
        h.hole(s, z, w, high)
        b.panel(p, box(s - w / 2, z, s - 0.004, z + high).union(box(s + 0.004, z, s + w / 2, z + high)), -0.17, -0.21, "trim", "trim", "trim", "trim")
        ledge(b, p, s - w / 2 - 0.05, s + w / 2 + 0.05, z - 0.06, 0.09, 0.06, "stone")
    h.shop(3.05, 1.60, 3.14, down=1.0)
    h.door(5.75, 1.20, 3.13, mat="trim")
    front = Vector(p.map(1.0, 0, 0)) - Vector(p.map(0, 0, 0)), Vector(p.map(1.0, 0, 1.0)) - Vector(p.map(1.0, 0, 0))
    out = lambda s, d: tuple(Vector(p.map(0, 0, 0)) + front[0] * s + front[1] * d)[:2]
    b.slab(orient(Polygon([out(4.78, -0.02), out(6.68, -0.02), out(6.68, 0.52), out(4.78, 0.52)])), 3.44, 3.50, "trim", "trim", "trim")
    b.slab(orient(Polygon([out(-0.02, 0.0), out(a + 0.20, 0.0), out(a + 0.20, 0.20), out(-0.02, 0.20)])), 8.74, 9.045, "brown", "brown", "brown")
    b.panel(p, rect(6.58, 2.20, 0.09, 0.28), 0.035, -0.01, "iron", "iron", "iron", "iron")
    # Under the balcony the ground floor stands in one plane with the wall above: with the whole street solved together, both street photographs put its corner
    # under the upper one to 4 cm. The sign lies flat on the front at that corner
    foot = Path.poly([tuple(p.map(s, 0, 0))[:2] for s in (0.0, a - 0.0001)])
    door = unary_union([box(2.25, -1, 3.85, 3.0), box(5.15, -1, 6.35, 3.0)])
    # Its plinth stands 0.085 m further out: grey, 0.92 m high, with a pale margin 0.06 m deep along the top and 0.075 m wide down the corner
    for z0, z1, mat in ((-0.35, 0.86, "grey"), (0.86, 0.92, "trim")):
        b.panel(foot, box(0, z0, foot.length, z1).difference(door), 0.085, -0.02, mat, mat, mat, "trim")
        h.paint(box(a + 1.15, max(z0, 0), c0 - 0.65, z1), mat, 0.02)
    h.window(a - 1.17, 4.55, 1.27, 3.40, 2, 4, sill=False)
    h.window(a - 1.28, 1.10, 0.98, 2.03, 2, 4)
    h.paint(box(0, 0, a, top), "ivory")
    h.paint(box(0, 0, a, 0.92), "grey", 0.02)
    end, on = Vector(p.map(a + 0.001, 0, 0))[:2], Vector(p.map(a + 1.149, 0, 0))[:2]
    face = Path.poly([tuple(e - 0.40 * (o - e) for e, o in zip(end, on)), tuple(on)])                      # the line of the front, run on over the plinth's end
    at = face.length - hypot(on[0] - end[0], on[1] - end[1])
    b.panel(face, box(at - 0.01, 0, face.length, 0.86), 0.02, -0.01, "grey", "grey", "grey", "grey")
    b.panel(face, box(at - 0.085, -0.35, face.length, 0.92).difference(box(at - 0.01, -1, face.length + 1, 0.86)), 0.02, -0.01, "trim", "trim", "trim", "trim")
    b.block(face, at + 0.015, at + 0.26, 1.82, 3.23, 0.035, -0.01, "blade")
    lettering("CASTORI", face, at + 0.125, 3.05, 0.212, "plate", st.group, st.mats, 0.036, upright=True, pitch=0.1845, wide=1.52)
    # The court side. Behind the round corner lies a low wing with a terrace on it (see yards). Onto the terrace goes one tall narrow opening, dark on the photograph of 1940;
    # only a small light at its head is left of it today. The two windows beside it stand as the drones show them now. 1940 has nothing dark there: they were shut, or are younger
    h.window(h.s(2841.3, -3867.67), 3.45, 0.80, 3.40, 1, 5, sill=False)
    for x, y, z, w, tall in ((2845.35, -3867.45, 5.42, 0.90, 1.60), (2849.30, -3867.17, 5.58, 0.75, 1.52)):
        h.window(h.s(x, y), z, w, tall, 2, 3, "closed")
    h.pipe(h.s(2846.7, -3867.35), foot=3.45)
    h.window(h.s(2849.3, -3867.17), 1.05, 0.95, 1.55, 2, 3, "half")
    for x, y in ((2853.1, -3873.5), (2851.0, -3879.0), (2842.35, -3883.4), (2841.4, -3886.8)):
        h.window(h.s(x, y), 5.35, 0.95, 1.65, 2, 3, h.rnd.choice(("open", "closed", "half")))
        h.window(h.s(x, y), 1.05, 0.95, 1.55, 2, 3, h.rnd.choice(("open", "closed", "half")))
    h.paint(box(west_end, 0, h.path.length, top), "ivory")
    h.pipe(c0 - 0.80)
    h.plain += g((2855.4, -3876.2), (2843.2, -3864.4))
    h.finish([((2851.05, -3879.2), (2858.65, -3881.0), "wall"), ((2848.65, -3885.8), (2857.25, -3888.0)), ((2852.45, -3875.4), (2859.85, -3877.1)), ((2853.3, -3872.2), (2860.7, -3872.3), "wall"), ((2853.1, -3868.3), (2859.1, -3864.5)), ((2848.6, -3860.3), (2849.0, -3867.8)), ((2841.8, -3860.8), (2842.2, -3868.1)), ((2847.65, -3888.2), (2846.85, -3893.2)), ((2843.5, -3889.0), (2847.3, -3890.1)), ((2848.0, -3889.2), (2849.8, -3882.3))])

    # The house on the roof. Its cornice was once taken to be level with its neighbours, and one air photograph can't tell. With 1940, the drone from the south-east
    # and the drone from over the water together it stands 12.7 m above the sea datum, a third storey on the roof. Today it is 0.8 m shorter at the south
    q = Body("S • roof house", st.group, 0.008)
    p = Path.poly(g(*ROOF_HOUSE), closed=True)
    door = box(6.16, 8.72, 6.78, 10.87)
    q.wall(p, 0.26, 8.55, 11.17, [door], "ivory", "inside", "trim", "trim")
    coping(q, p, 0.26, 11.17, "trim", 0.03, 0.13)
    q.slab(orient(Polygon(g(*ROOF_HOUSE))).buffer(-0.25, join_style=2), 10.62, 10.82, "roof", "inside", "inside")
    q.panel(p, door, -0.14, -0.20, "green", "green", "green", "green")
    q.tube([p.map(3.07, 8.70, 0.07), p.map(3.07, 10.95, 0.07)], 0.05, "zinc", sides=10)
    # A pergola in front of it, as wide as the house and level with its cornice, runs out to the street wall: nine laths 0.59 m apart, read on both copies of the air
    # photograph, which shows their shadow on the terrace too. The beam and the posts that carry its street end are inferred
    sw, se = (Vector(g(ROOF_HOUSE[k])[0]) for k in (3, 0))
    u = (se - sw).normalized()
    v = Vector((u.y, -u.x))
    spot = lambda a, d: tuple(sw + u * a + v * d)
    beam = lambda a0, a1, d0, d1, z0, z1: q.slab(orient(Polygon([spot(a0, d0), spot(a1, d0), spot(a1, d1), spot(a0, d1)])), z0, z1, "trim", "trim", "trim")
    for k in range(9):
        a = 0.09 + 0.5875 * k
        beam(a - 0.035, a + 0.035, 0.0 - 0.01, 2.98, 11.04, 11.15)
    beam(0.02, 4.86, 2.72, 2.82, 10.92, 11.045)
    for a in (0.10, 2.44, 4.78):
        beam(a - 0.045, a + 0.045, 2.725, 2.815, 9.05, 10.93)
    # The flagpole behind the street parapet: the air photograph and the card with the castle give foot and top to a tenth of a pixel
    foot, end = Vector((*g((2845.76, -3891.41))[0], 8.55)), Vector((*g((2845.33, -3891.70))[0], 14.10))
    q.tube([foot, foot.lerp(end, 0.5)], 0.042, "enamel", sides=10)
    q.tube([foot.lerp(end, 0.49), end], 0.030, "enamel", sides=10)
    q.turned(end.x, end.y, [(0.0, end.z - 0.02), (0.050, end.z + 0.01), (0.062, end.z + 0.055), (0.050, end.z + 0.10), (0.0, end.z + 0.12)], "enamel", 12)
    q.make(st.mats)


def west(st):
    """Centre block, west range and the four houses on the north street."""
    h = st.house("west", "ivory", 8.74, 4.42, joinery="green", roof=7.90, seed=15)
    a, c, full = h.s(2774.65, -3896.47), h.s(2783.26, -3894.05), h.path.length
    p, b = h.path, h.b
    # South front, from two street photographs of the 1930s and two of today from the air, which agree to 0.2 m: dark lines under the coping, a balcony door and two windows, two shops with a toned pier between them, and a balcony
    # that goes round the corner
    h.french(a + 1.85, 1.15, 2.67, z=4.45)
    h.window(a + 4.45, 5.34, 0.70, 1.76, 2, 3)
    h.window(a + 7.08, 5.34, 1.42, 1.76, 3, 3)
    for y in (7.39, 8.05, 8.67):
        b.block(p, a, c, y, y + 0.07, 0.035, -0.02, "brown")
    for y in (4.18, 4.40):
        b.block(p, a + 3.0, c, y, y + 0.05, 0.035, -0.02, "brown")
    h.paint(box(a + 3.75, 0, a + 5.35, 4.12), "sand")
    for s, w, trade in ((2.32, 2.10, "tabacchi"), (7.28, 2.08, "calzolaio")):
        h.shop(a + s, w, 3.03, trade, mat="green", depth=4.0)
    f = lambda w: full - w                                  # metres from the street corner up the west front
    for s0, s1 in ((f(3.15), full - 0.02), (a, a + 3.0)):
        slab(b, p, s0, s1, 4.42, 0.9, 0.25, 0.05)
        tubes(b, p, s0 + 0.05 * (s0 > a), s1 - 0.05 * (s0 == a), 4.42, 0.83, 0.90, (0.35, 0.68, 1.0), mat="green", ends=(s0 > a, s0 == a))
    # Its side towards the row and the court
    h.door(c + 0.94, 0.74, 2.40)
    h.window(c + 7.87, 5.34, 1.05, 1.84, 2, 3)              # both street photographs show this wall over the row's roof: no shutters
    for s, z, w, tall in ((10.24, 5.25, 0.88, 1.74), (11.70, 5.25, 0.88, 1.74), (13.54, 5.25, 0.82, 1.74), (15.76, 5.25, 1.02, 1.74)):
        h.window(c + s, z, w, tall, 2, 3)
    for s, z, w, tall in ((4.70, 1.30, 1.10, 1.05), (11.78, 1.30, 1.00, 1.15), (13.38, 0.95, 1.25, 1.55), (15.50, 1.30, 1.00, 0.75)):
        h.window(c + s, z, w, tall, 2, 2)
    h.pipe(c + 9.46)                                        # 1940 and the drone of 2024 have it on the same line, to 5 cm
    # West front. Two later photographs of the cinema look past it at this wall, one from the 1990s and one of today: wide windows of three lights either side of
    # a round one, which stands over a narrow stair door. With both hung on the south front, today's gives the round window where the
    # air picture of 2024 has it, to 0.15 m. The last two shops are inferred
    # Its north front is the architects' drawing: two shops, two more of the wide windows, and the balcony, which goes on round the corner to the party wall. One photograph of
    # today shows the balcony there, 1.15 m deep. The shop and the window on the bend stand where the bend leaves room
    for w0, w1 in ((0.45, 4.15), (5.40, 9.15), (12.95, 16.70), (18.40, 22.10), (28.60, 31.40), (33.55, 36.85)):
        z, tall, pier = 5.25, 1.80, 0.30
        lo, hi = f(w1) + 0.20, f(w0) - 0.20
        light = (hi - lo - 2 * pier) / 3
        for k in range(3):
            h.window(lo + light / 2 + k * (light + pier), z, light, tall, 2, 2, sill=False)
        outer, inner = box(lo - 0.20, z - 0.02, hi + 0.20, z + tall + 0.20), box(lo, z - 0.02, hi, z + tall)
        b.panel(p, outer.difference(inner), 0.06, -0.01, "trim", "trim", "trim", "trim")
        ledge(b, p, lo - 0.28, hi + 0.28, z - 0.10, 0.12, 0.09, "trim")
    h.round(f(11.03), 6.63, 0.42)
    h.french(f(24.75), 1.80, 2.60, z=4.45)
    dressed(h, f(24.75), 4.45, 1.80, 2.60, wide=0.18, foot=False)
    deep = along([(f(37.45), 1.15), (f(29.0), 1.15), (f(25.5), 0.90), (f(20.6), 0.90)])
    slab(b, p, f(37.45), f(20.6), 4.42, deep, 0.25, 0.05)
    tubes(b, p, f(37.40), f(20.65), 4.42, lambda s: deep(s) - 0.07, 0.90, (0.35, 0.68, 1.0), mat="green", ends=(True, True))
    for y in (4.18, 4.40):
        b.block(p, f(20.6), f(3.15), y, y + 0.05, 0.035, -0.02, "brown")
    b.block(p, f(37.55), full, 8.67, 8.74, 0.035, -0.02, "brown")
    for w0, w1 in ((4.10, 5.40), (9.30, 10.30), (11.80, 13.00), (17.00, 18.40), (22.10, 23.20), (31.70, 33.40)):
        h.paint(box(f(w1), 0, f(w0), 4.12), "sand")
    for w0, w1, t in ((0.60, 3.85, "emporio"), (5.60, 9.00, "ghiaccio"), (13.20, 16.70, "merceria"), (18.60, 21.90, "abbigliamento"), (23.40, 26.00, "emporio"), (28.90, 31.50, None), (33.60, 36.70, "tabacchi")):
        h.shop(f((w0 + w1) / 2), w1 - w0, 2.90 if w0 < 28 else 3.45, t, depth=4.6 if w0 < 28 else 3.6, down=0.0 if t else 1.0)
    h.door(f(11.08), 0.96, 2.90)
    h.plain += g((2776.4, -3888.5), (2773.8, -3876.7))
    h.finish([((2770.8, -3887.1), (2781.8, -3883.4)), ((2768.4, -3880.2), (2780.4, -3877.9), "wall"), ((2767.6, -3874.7), (2778.8, -3871.9))])

    # The north street, metre by metre from the party wall with the ochre house. The architects' drawing of these fronts survives, and two photographs of today look along the
    # street: with their cameras solved on the market's tower the first house, which still stands as drawn, was measured, and the others fall within half a metre of the
    # drawing. The third and the fourth are one front, alike on both sides of the wall between them. Colours, joinery and the shops' trades are inferred
    houses = [("terrace-1", 44.88, (2775.87, -3865.37), (2790.05, -3864.53), "cream", 8.67, 4.40, (46.75, 52.0, 57.15), ((2784.6, -3869.0),)),
              ("terrace-2", 29.94, (2790.05, -3864.53), (2804.97, -3863.66), "ivory", 8.80, 4.42, (35.30, 39.00), ((2797.2, -3868.2),)),
              ("terrace-3", 15.95, (2804.97, -3863.66), (2818.94, -3862.90), "ivory", 8.945, 4.46, (18.50, 22.30, 26.20), ((2810.2, -3866.3), (2815.5, -3866.0))),
              ("terrace-4", 0.0, (2818.94, -3862.90), (2834.85, -3861.81), "ivory", 8.945, 4.48, (5.70, 9.50, 13.40), ((2826.8, -3866.0),))]
    for k, (key, v0, west_, east_, tone, top, floor, walls, plain) in enumerate(houses):
        t = st.house(key, "sand", top, floor, joinery="green", roof=top - 0.80, seed=17 + 20 * k)
        s0, s1 = t.s(*east_), t.s(*west_)
        s1 = s1 if s1 > s0 else t.path.length
        x, q, r = (lambda v, s0=s0, v0=v0: s0 + v - v0), t.b, t.path
        band = lambda a0, a1, z0, z1, d, mat: q.panel(r, box(a0, z0, a1, z1), d, -0.01, mat, mat, mat, mat)
        t.paint(box(s0, 0, s1, top), tone)
        part = []
        for v in walls:                                     # the walls between shops and stairs, square to the street
            (ax, ay), (nx, ny) = r.frame(x(v))
            part.append(((ax + nx + X, ay + ny + Y), (ax - 12 * nx + X, ay - 12 * ny + Y)))
        cornice(q, r, s0, s1 + (1.38 if key == "terrace-1" else 0.0), top - 0.12, 0.254, 0.16)
        for a0, a1 in ((s0, (s0 + s1) / 2), ((s0 + s1) / 2, s1)):
            t.paint(box(a0, 0, a1, t.lift((a0 + a1) / 2) + 0.42), "trim" if key == "terrace-1" else "grey", 0.05)
        if key == "terrace-1":
            m = x(51.95)
            cornice(q, r, s0, s1, 5.42, 0.26, 0.12)
            cornice(q, r, s0, s1, 4.05, 0.26, 0.12)
            for e in (-1, 1):
                for v in (1.13, 4.20, 5.99):
                    s = m + e * v
                    t.window(s, 5.68, 1.12, 1.87, 2, 3, None if v < 2 else t.rnd.choice(("closed", None)), sill=False, d=-0.24)
                    q.panel(r, box(s - 0.82, 5.68, s + 0.82, 7.70).difference(rect(s, 5.68, 1.12, 1.87)), 0.05, -0.01, "trim", "trim", "trim", "trim")
                t.shop(m + e * 3.22, 3.00, 3.60, "drogheria" if e < 0 else None, depth=4.6, down=0.0 if e < 0 else 1.0, door=-1)
                t.door(m + e * 5.95, 0.95, 3.60, over=0.60)
                for v0_, v1_ in ((1.32, 1.72), (4.72, 5.12)):
                    band(min(m + e * v0_, m + e * v1_), max(m + e * v0_, m + e * v1_), 0.3, 4.05, 0.04, "trim")
        elif key == "terrace-2":
            for v in (32.45, 37.20, 41.95):
                t.window(x(v), 5.71, 2.30, 1.53, 3, 3, sill=False)
            cornice(q, r, s0, s1, 5.50, 0.21, 0.12, "brown")
            q.block(r, s0 + 0.01, s0 + 0.19, 0.2, 5.52, 0.09, -0.01, "brown")               # the string course turns down at the party wall
            for a0, a1 in ((x(33.98), x(35.05)), (x(39.10), x(40.20))):                     # and the stairs show as two toned strips
                t.paint(box(a0 - 0.06, 0, a1 + 0.06, top), "sand", 0.02)
            for v, trade in ((32.25, "panificio"), (37.22, None), (42.12, "calzolaio")):
                t.shop(x(v), 3.30, 3.95, trade, depth=4.6, down=0.0 if trade else 1.0)
            for v in (34.52, 39.65):
                t.door(x(v), 0.95, 3.90, over=0.75)
            t.pipe(x(35.22), z1=5.46, hopper=False)
        else:
            e, axis = (1, s0) if key == "terrace-3" else (-1, s1)                          # from the axis outwards: west for the third house, east for the fourth
            span = lambda v0, v1: (min(axis + e * v0, axis + e * v1), max(axis + e * v0, axis + e * v1))
            for v in (4.40, 8.40, 12.15):
                s = axis + e * v
                t.window(s, 5.60, 1.95, 1.45, 3, 3, sill=False, d=-0.22)
                cornice(q, r, s - 1.12, s + 1.12, 5.24, 0.33, 0.14)
            a0, a1 = span(2.64, 14.0 if e > 0 else 14.6)
            cornice(q, r, a0, a1, 4.08, 0.34, 0.14)
            for v0_, v1_, trade in ((3.0, 5.8, "merceria"), (6.95, 9.8, None), (10.7, 13.6, "tabacchi")) if e > 0 else ((2.9, 5.85, "sartoria"), (6.9, 9.9, "frutta"), (10.6, 13.5, None)):
                a0, a1 = span(v0_, v1_)
                t.shop((a0 + a1) / 2, a1 - a0, 3.85, trade, depth=4.6, down=0.0 if trade else 1.0, door=-1)
            # The entrance bay over the party wall: two doors under one cornice, and above them a framed field scored in diamonds with two small lights set cornerwise
            a0, a1 = span(0.0, 2.64)
            t.paint(box(a0, 0, a1, top), "sand", 0.012)
            s = axis + e * 0.87
            t.door(s, 0.93, 3.42, over=0.60)
            b0, b1 = span(0.0, 1.62)
            cornice(q, r, b0, b1, 3.44, 0.26, 0.13)
            c0_, c1_ = span(2.50, 2.64)
            band(c0_, c1_, 3.72, 7.19, 0.06, "trim")
            c0_, c1_ = span(0.0, 2.50)
            band(c0_, c1_, 7.05, 7.19, 0.06, "trim")
            light = lambda m_, z_, r_: Polygon([(m_ - r_, z_), (m_, z_ - r_), (m_ + r_, z_), (m_, z_ + r_)])
            s = axis + e * 0.93
            t.holes.append(light(s, 6.33, 0.31))
            q.panel(r, light(s, 6.33, 0.31).difference(light(s, 6.33, 0.24)), -0.10, -0.16, "green", "green", "green", "green")
            t.g.panel(r, light(s, 6.33, 0.25), -0.128, -0.132, "glass", "glass", "glass", "glass")
            lattice(q, r, box(c0_, 3.72, c1_, 7.05).difference(light(s, 6.33, 0.33)), (axis + e * 0.93, 6.33), "sand", wide=0.62, d=0.032)
        # The court side, unrolled from today's drone picture: the sills of 1938 still show under later, smaller lights. The windows below them are from 1940
        for x_, y, z, w, tall in {"terrace-1": (), "terrace-2": ((2803.86, -3872.82, 5.60, 1.0, 1.45),), "terrace-3": ((2808.10, -3869.86, 5.52, 0.95, 1.45), (2812.19, -3869.58, 5.52, 0.95, 1.45), (2815.18, -3869.37, 5.52, 0.95, 1.45)),
                                 "terrace-4": ((2821.72, -3870.84, 4.98, 0.80, 1.90), (2825.51, -3870.60, 5.52, 1.0, 1.48), (2829.30, -3870.37, 5.52, 1.0, 1.48), (2832.99, -3870.14, 5.52, 1.0, 1.48))}[key]:
            t.window(t.s(x_, y), z, w, tall, 2, 3, t.rnd.choice(("open", "closed", "half")))
        for x_, y in {"terrace-1": (), "terrace-2": ((2794.09, -3873.47), (2799.38, -3873.12), (2804.46, -3872.78)), "terrace-3": ((2808.6, -3869.75), (2813.19, -3869.51)), "terrace-4": ((2823.2, -3870.75), (2826.6, -3870.5), (2831.8, -3870.2))}[key]:
            t.window(t.s(x_, y), t.lift(t.s(x_, y)) + 1.1, 0.9, 1.45, 2, 3, t.rnd.choice(("open", "closed", "half")))
        if key == "terrace-2":
            t.round(t.s(2794.79, -3873.43), 6.35, 0.20)
        if key == "terrace-1":                              # its back wing, 1940
            t.pipe(t.s(2781.98, -3877.80), z1=7.60, foot=0.62)  # dark from the crest down on the same photograph. It ends 0.7 m above the ground there
            t.window(t.s(2790.12, -3875.17), 5.02, 0.82, 1.34, 2, 3)
            t.door(t.s(2786.9, -3877.1), 0.9, 2.55)
        t.plain += g(*plain)
        t.finish(part)


def temi(st):
    """The house of T.E.M.I., designed from 1932, finished in 1935 and bombed in 1943. Its place, its heights and both sides that face the streets come from
    three photographs solved together: one along the north street, one past its corner to the market, and the air photograph of 1940. The company's own
    stamped elevations give the front on the avenue, which no photograph shows, and the width of the corner doors. The house stood on a dark plinth: from the
    air its white wall seems to begin where the plinth ends."""
    h = st.house("island-west", "ivory", 9.53, 4.72, joinery="green", roof=9.20, seed=21)
    a = h.s(2782.86, -3854.37)
    plinth, band = 0.82, 0.12
    h.window(a + 2.41, 5.72, 2.42, 2.08, 3, 3)
    h.round(a + 6.45, 7.66, 0.66)
    h.window(a + 2.41, 1.35, 2.42, 2.10, 3, 3)
    h.door(a + 6.44, 1.52, 3.52)
    for z in (2.62, 2.90):
        h.b.panel(h.path, box(a + 7.62, z, a + 8.80, z + 0.13), 0.025, -0.01, "brown", "brown", "brown", "brown")
    # The court side
    h.french(h.s(2792.11, -3853.77) + 6.07, 1.50, 2.95, z=4.75)                                                 # out on to the roof of the store
    c = h.s(2784.56, -3843.68)
    h.window(c - 0.48, 1.70, 0.70, 1.60, 1, 2, dress=False)
    h.door(c + 0.62, 1.05, 3.30)
    r = h.s(2783.90, -3844.55)
    h.window(r, 6.35, 0.62, 1.09, 1, 2, dress=False)
    slab(h.b, h.path, r - 0.45, r + 0.75, 7.54, 0.30, 0.08, 0.02, top="trim")
    c = h.s(2787.84, -3843.11)
    for z in (3.10, 7.25):
        h.round(c + 1.38, z, 0.36)
    h.door(c + 3.15, 1.10, 3.60)
    h.window(c + 4.58, 1.70, 1.15, 1.95, 2, 3)
    h.window(c + 4.55, 5.80, 1.20, 2.10, 2, 3)
    for x, y in ((2783.6, -3837.56), (2778.4, -3838.11)):                                                      # the north side, which nothing shows: inferred
        h.window(h.s(x, y), 5.72, 1.0, 1.60, 2, 3)
        h.window(h.s(x, y), 1.60, 1.0, 1.60, 2, 3)
    # The avenue side: two bands of three windows between piers, as the elevation "Lato Piazza" draws them, at the heights of the windows round the corner
    w = h.s(2774.86, -3838.48)
    for s0, s1 in ((2.00, 4.22), (4.65, 8.09), (8.66, 10.95)):
        for z, tall in ((1.35, 2.10), (5.72, 2.08)):
            h.window(w + (s0 + s1) / 2, z, s1 - s0, tall, round((s1 - s0) / 0.85), 3)
    # The corner is cut off. A door on each floor, a balcony and a slab over it, both half an ellipse, and two broad steps
    k = h.s(2780.34, -3852.675)
    way = Vector((cos(radians(-36.17)), sin(radians(-36.17))))
    out = Vector((way.y, -way.x))
    mid = Vector((2780.34 - X, -3852.675 - Y)) + way * 0.06

    def half(long, deep, back=-0.465, turns=48, only=None):
        """More than half an ellipse, whose middle lies inside the wall: it runs on until it meets the fronts to either side."""
        return [tuple(mid + way * long * cos(t) + out * (deep * sin(t) + back)) for t in (only or [pi * (n / turns * 1.16 - 0.08) for n in range(turns + 1)])]

    def plate(points, z0, z1, top, side, under):
        ring = [tuple(mid + way * points[0][2] - out * 1.4), *[q[:2] for q in points], tuple(mid - way * points[0][2] - out * 1.4)]
        h.b.slab(orient(Polygon(ring).difference(h.shape.buffer(-0.05, join_style=2))), z0, z1, top, side, under)

    h.door(k, 1.50, 2.42, z=0.57)
    h.b.profile(h.path, [(0.0, 2.98), (0.05, 2.98), (0.10, 3.04), (0.115, 3.12), (0.10, 3.21), (0.05, 3.27), (0.0, 3.27)], "brown", k - 1.0, k + 1.0)   # the case of a rolled sun-blind
    h.french(k, 1.50, 2.72, z=4.62)
    for long, deep, z0, z1, mats in ((3.38, 1.715, 4.42, 4.59, ("screed", "grey", "grey")), (3.35, 1.455, 7.66, 7.93, ("screed", "trim", "trim"))):
        plate([(*q, long) for q in half(long, deep)], z0, z1, *mats)
    for long, deep, z1 in ((2.86, 1.40, 0.30), (0.98, 0.845, 0.47)):
        plate([(*q, long) for q in half(long, deep)], -0.30, z1, "stone", "stone", "stone")
    line = half(3.276, 1.611, only=[radians(d) for d in (3.0, *range(6, 160, 3), 161.5)])
    for z, r_ in ((4.91, 0.014), (5.21, 0.014), (5.51, 0.019)):
        h.b.tube([(*q, z) for q in line], r_, "enamel", sides=8)
    for q in half(3.276, 1.611, only=[radians(d) for d in (13.0, 26.4, 37.0, 62.6, 76.0, 104.0, 122.4, 136.0, 149.0)]):
        h.b.tube([(*q, 4.58), (*q, 5.51)], 0.016, "enamel", sides=8)
    h.paint(box(0, 0, h.path.length, plinth), "grey", 0.02)
    h.b.block(h.path, 0, h.path.length, h.top - 0.11, h.top + h.cap - 0.012, band, -0.01, "brown")
    h.finish([((2778.9, -3847.0), (2792.5, -3847.4)), ((2782.6, -3843.6), (2781.0, -3837.6)), ((2786.6, -3847.4), (2786.6, -3854.2))])
    # On the roof: the head of the round stair, 4 m across with its south side cut straight, and the low wall between the two roofs.
    # Read on the air photograph of 1940; the outline meets it to about 5 cm. Its height, 0.65 m above the roof, is only right to 0.2
    way = radians(75.0)
    lid = Polygon(g(*[(2782.43 + 2.02 * cos(way + a), -3843.67 + 2.02 * sin(way + a)) for a in (2.219 * (k / 40 - 1) for k in range(81))])).intersection(h.shape.buffer(-T, join_style=2))
    extra = Body("S • island-west roof", st.group, 0.006)
    extra.slab(orient(lid), 8.9, 9.85, "trim", "ivory", "ivory")
    extra.slab(LineString(g((2782.9, -3841.6), (2781.75, -3837.6))).buffer(0.11, cap_style=2).intersection(h.shape.buffer(-T, join_style=2)), 9.1, 9.52, "trim", "ivory", "ivory")
    extra.make(st.mats)

    k = st.house("island-link", "ivory", 5.69, 9.9, joinery="green", roof=4.70, seed=22, storeys=1)              # the store, one tall storey under a terrace
    a = k.s(2792.10, -3853.77)
    k.door(a + 1.60, 3.05, 3.60, over=0.60)                                                                    # the gate for carts
    k.window(a + 7.59, 2.45, 6.18, 1.73, 6, 4, mat="brown", sill=False, dress=False)
    k.b.block(k.path, a + 4.32, a + 10.86, 2.24, 2.38, 0.14, 0.0, "grey")
    u, v = Vector((2804.68 - 2792.10, -3852.97 + 3853.77)).normalized(), Vector((-3852.97 + 3853.77, -(2804.68 - 2792.10))).normalized()
    at = lambda s, d: tuple(Vector((2792.10 - X, -3853.77 - Y)) + u * s + v * d)
    k.b.slab(orient(Polygon([at(-0.22, 0.05), at(3.18, 0.05), at(3.18, 1.35), at(-0.22, 1.35)])), 3.62, 3.70, "screed", "trim", "grey")          # the hood, a slab as thin as a hand
    lettering("T.E.M.I.", k.path, a + 1.78, 4.78, 1.02, "ink", st.group, st.mats, 0.012, font="typed/CutiveMono-Regular.ttf", spread=0.78)
    k.paint(box(0, 0, k.path.length, plinth), "grey", 0.02)
    k.b.block(k.path, a - 0.10, a + k.path.length - 7.65, k.top - 0.11, k.top + k.cap - 0.012, band, -0.01, "brown")
    k.finish([((2798.4, -3853.8), (2798.1, -3845.6))])

    # Between the store and the next house: a stretch of wall under a dark coping, then an iron gate into the court
    q = Path.poly(g((2804.70, -3852.97), (2808.41, -3852.55)))
    b, foot = Body("S • island-gate", st.group, 0.006), k.lift(a + 12.5) + 0.03
    b.wall(q, 0.24, -0.35, 3.12, [box(1.46, -0.35, q.length + 1, 3.2)], "ivory", cap="trim")
    b.block(q, 0.0, 1.46, 3.10, 3.32, 0.10, -0.34, "brown")
    b.block(q, 0.0, 1.46, -0.35, plinth, 0.02, -0.01, "grey")
    b.block(q, 1.46, q.length, -0.35, foot - 0.02, 0.10, -0.34, "step")
    wide = (q.length - 1.50) / 2
    for n in (0, 1):
        s0, s1 = 1.49 + n * wide, 1.49 + (n + 1) * wide - 0.02
        b.panel(q, box(s0, foot, s1, foot + 0.42), -0.10, -0.108, "iron", "iron", "iron", "iron")
        for z in (foot, foot + 0.40, 1.62, 2.66):
            b.block(q, s0, s1, z, z + 0.04, -0.085, -0.125, "iron")
        for m in range(8):
            s = s0 + 0.02 + (s1 - s0 - 0.04) * m / 7
            b.tube([q.map(s, foot, -0.105), q.map(s, 2.92, -0.105)], 0.018 if m in (0, 7) else 0.010, "iron", sides=6)
    b.make(st.mats)


def island(st):
    """The block to the north: the house of T.E.M.I., the tobacco company, at the corner towards the market, with its low store; a taller house whose back wing
    leaves a narrow court; and the angled corner building with a rounded stair-head on its roof."""
    temi(st)

    # The two houses that still stand are placed by the air photograph of 1940 and one of today together: each wall was unrolled from both, and roof, windows and
    # foot fall in the same places, to 0.2 m. The shops' heads and the sills are those of 1940
    e = st.house("island-east", "ivory", 9.60, 5.15, joinery="green", roof=9.15, seed=23)
    a = e.s(2808.43, -3852.55)
    for s, w in ((1.48, 1.50), (4.98, 1.40), (9.25, 1.40)):
        e.window(a + s, 6.15, w, 1.70, 2, 3)
    e.door(a + 1.35, 0.90, 3.50)
    e.shop(a + 4.90, 3.3, 3.60, "latteria", depth=5.0)
    e.shop(a + 9.50, 2.8, 3.60, "sartoria", depth=5.0)
    for z, tall in ((5.55, 3.20), (1.60, 2.30)):
        e.window(a + 12.42, z, 0.80, tall, 2, 4, dress=False)
    loft(e.b, e.path, a + 3.0, a + 10.5, lambda s: [(-0.05, 4.70), (1.05, 4.70), (1.05, 4.90), (-0.05, 4.95)], lambda i: "screed" if i == 2 else "trim")
    n = e.s(2804.15, -3844.20)
    for d, z in ((1.15, 8.00), (4.60, 8.22), (7.75, 8.22)):
        e.window(n + d, z, 1.10, 0.76, 2, 1, dress=False)
    for x, y in ((2806.2, -3838.10), (2812.3, -3837.20), (2803.4, -3841.00)):                               # inferred, like those of the house to the west
        e.window(e.s(x, y), 6.2, 0.95, 1.6, 2, 3)
        e.window(e.s(x, y), 1.5, 0.95, 1.5, 2, 3)
    q = Path.poly(g((2813.95, -3844.48), (2816.25, -3844.38), (2815.85, -3839.38)))                          # the back wing's parapet, above the roof of the front house
    e.b.wall(q, 0.26, 9.10, 9.60, [], "ivory", cap="trim")
    coping(e.b, q, 0.26, 9.60, "trim", 0.03, 0.124)
    e.finish([((2815.95, -3838.3), (2816.25, -3852.2)), ((2808.3, -3847.4), (2821.3, -3846.6)), ((2809.5, -3843.9), (2808.3, -3837.7))])

    x = st.house("island-annexe", "ivory", 8.50, 4.62, joinery="green", roof=8.02, seed=25)
    a = x.s(2831.45, -3851.35)
    x.window(a + 0.72, 5.32, 0.95, 1.65, 2, 3, dress=False)
    x.window(a + 0.78, 2.77, 0.72, 1.10, 1, 2, dress=False)
    x.finish()

    t = st.house("island-turret", "ivory", 8.76, 4.65, joinery="green", roof=8.15, cap=0.15, seed=24, lip=0.07)
    a, b, c = t.s(2835.25, -3851.05), t.s(2846.46, -3850.25), t.s(2852.18, -3842.05)
    for s, z, w, tall in ((a + 2.83, 5.60, 2.85, 1.72), (a + 8.70, 5.60, 2.90, 1.72), (b + 2.50, 5.40, 1.10, 1.75), (b + 7.22, 5.40, 1.20, 1.75), (c + 3.20, 5.60, 3.00, 1.75), (c + 9.10, 5.60, 3.10, 1.75)):
        t.window(s, z, w, tall, 2 if w < 1.6 else 4, 2)
    for s in (b + 1.47, b + 8.30):                                                                          # the doors beside the windows, out on to the canopy
        t.french(s, 0.88, 2.87, z=4.28)
    # The canopy, a slab that starts and ends in a curve round the two corners. Its edge was read on the photograph of 1940 and on one of today
    rim = bend([(2845.35, -3850.33), (2845.45, -3850.78), (2845.95, -3851.12), (2846.60, -3851.17), (2847.24, -3850.79)], 0.2) \
        + bend([(2852.96, -3842.59), (2853.08, -3841.90), (2852.82, -3841.10), (2852.20, -3840.55), (2851.40, -3840.45)], 0.2)
    t.b.slab(orient(Polygon(g(*rim, (2849.0, -3842.5), (2844.6, -3848.0))).difference(t.shape.buffer(-0.05, join_style=2))), 3.82, 4.18, "screed", "trim", "trim")
    for s, w, trade, room in ((a + 2.95, 2.8, "drogheria", 2.8), (a + 8.70, 2.9, None, 4.6), (b + 2.20, 2.2, "salsamenteria", 4.6), (b + 5.05, 2.2, "tabacchi", 4.6), (b + 7.87, 2.05, None, 4.6),
                              (c + 3.20, 3.0, "emporio", 4.6), (c + 9.25, 3.2, "merceria", 4.6)):
        t.shop(s, w, 3.65, trade, depth=room, mat="green")
    for x, y in ((2841.7, -3832.42), (2839.4, -3837.20), (2835.65, -3846.0)):                               # inferred
        t.window(t.s(x, y), 5.6, 1.0, 1.7, 2, 3)
        t.window(t.s(x, y), 1.5, 1.0, 1.6, 2, 3)
    # The stair-head as it stood in 1940: 4.85 by 2.95 m, straight sides and two half circles, under a lid that stood out nearly a metre at either end
    # and 0.4 m along the sides. Wall and lid were solved together on the air photograph of that year; the mean miss is under 1 px, or 0.1 m.
    # The one on the roof today is longer, 5.5 by 3.7 m, without the overhang, and lies 14 degrees off it: rebuilt or cased since
    u, r = Vector((cos(radians(73.0)), sin(radians(73.0)))), 1.47
    mid, top = Vector((2842.84 - X, -3841.41 - Y)), Vector((2843.06 - X, -3841.56 - Y))
    head = LineString([tuple(mid + u * k) for k in (-0.95, 0.95)]).buffer(r, 32)
    line = Path.poly(list(orient(head).exterior.coords)[:-1], closed=True)
    door = mid - u * 0.81 + Vector((u.y, -u.x)) * r
    d = min((k * 0.05 for k in range(int(line.length / 0.05))), key=lambda s: (Vector(tuple(line.map(s, 0, 0))[:2]) - door).length)
    t.b.wall(line, 0.2, 8.05, 10.23, [box(d - 0.42, 8.15, d + 0.42, 10.0)], "ivory", "inside", "trim", "trim")
    t.b.panel(line, box(d - 0.42, 8.15, d + 0.42, 10.0), -0.12, -0.17, "green", "green", "green", "green")
    t.b.slab(orient(LineString([tuple(top + u * k) for k in (-1.51, 1.51)]).buffer(1.87, 32)), 10.23, 10.35, "roof", "trim", "trim")
    t.finish([((2839.9, -3850.9), (2839.7, -3841.2)), ((2846.1, -3850.0), (2842.62, -3839.8)), ((2851.9, -3841.9), (2842.22, -3839.8)), ((2848.7, -3835.2), (2840.4, -3837.4))])


@one_part
def cement_path(b, points):
    """Follow the court down to the yard. Keep the inferred 2 cm lip along both sides."""
    shape = orient(Polygon(g(*points)))
    rim = list(shape.exterior.coords)
    top = {(x, y): (x, y, canon.pavement(x + X, y + Y) - LEVEL + 0.02) for x, y in rim[:-1]}
    # Triangulate the bend at the door without adding joints along the rim that is rounded later.
    for tri in constrained_delaunay_triangles(shape).geoms:
        pts = list(orient(tri).exterior.coords)[:-1]
        b.bowed.add(len(b.f))  # Preserve the gentle change of grade when Body joins nearly flat faces.
        b.face([top[p] for p in pts], "grey")
        b.face([(*p, -0.9) for p in reversed(pts)], "grey")
    for p, q in zip(rim, rim[1:]):
        b.face([(*p, -0.9), (*q, -0.9), top[q], top[p]], "ivory")


def yards(st):
    """Courts and back yards: walls, sheds, the gates of the two courts, and the gate beside the south row."""
    b = Body("S • yards", st.group, 0.008)

    def wall(points, high, mat="ivory", thick=0.22, cap=True, gaps=()):
        for path in [Path.poly(g(*points))] if not gaps else [Path.poly(g(p, q)) for p, q in zip(points, points[1:])]:
            holes = [box(path.length * t - w / 2, 0.02, path.length * t + w / 2, h) for t, w, h in gaps]
            b.wall(path, thick, -0.35, high, holes, mat)
            if cap:
                b.block(path, 0, path.length, high, high + 0.06, 0.03, -thick - 0.03, "trim")

    # Behind the north row: narrow yards, one to each shop, then the common court. All as the air photograph of 1940 shows them
    line = [(2836.52, -3879.85), (2834.32, -3879.52), (2831.92, -3879.25), (2829.72, -3879.08), (2827.42, -3878.90), (2824.92, -3878.70), (2822.52, -3878.53), (2820.12, -3878.40),
            (2817.72, -3878.32), (2814.02, -3878.42), (2809.92, -3878.72), (2806.92, -3879.08), (2802.92, -3879.55), (2797.72, -3880.06), (2790.22, -3881.74)]
    wall(line, 2.35)
    # The last yard runs behind the stair-house, where the photograph does not reach: the wall that closes it is inferred
    for x0, y0, x1, y1 in ((2838.06, -3885.87, 2836.42, -3880.00), (2827.23, -3883.93, 2827.52, -3879.00), (2822.04, -3883.69, 2822.12, -3878.60), (2816.77, -3883.74, 2816.52, -3878.50), (2812.11, -3884.01, 2811.32, -3878.70), (2806.37, -3884.56, 2806.12, -3879.30), (2800.33, -3885.61, 2800.52, -3880.00), (2795.38, -3886.66, 2794.92, -3880.90)):
        wall([(x0, y0), (x1, y1)], 2.1, cap=False)
    for q, high in (([(2790.22, -3881.74), (2789.6, -3877.0)], 2.2), ([(2787.2, -3888.5), (2781.65, -3889.1)], 2.2)):
        wall(q, high)
    # Paths of cement across the gardens of the court, from the yards to the back doors
    for q in ([(2796.4, -3873.3), (2797.8, -3873.2), (2797.4, -3879.8), (2795.8, -3880.0)], [(2805.5, -3872.7), (2807.0, -3869.95), (2808.2, -3869.9), (2807.2, -3878.8), (2805.8, -3879.0)], [(2819.3, -3869.8), (2819.95, -3870.95), (2820.6, -3870.95), (2820.4, -3878.2), (2818.8, -3878.2)]):
        cement_path(b, q)
    # The gate of the north court, between the last shop and the ochre house, from the photograph of 1938 that looks along the street from the west: a white pier
    # with a gabled head against the corner of the house, a wall whose end is rounded off at the top, and between them an iron gate of two leaves with sheet
    # panels, set back from the street. The wall runs out of the picture: its western half is inferred
    along, across = (0.96901, -0.24703), (-0.24703, -0.96901)
    at = lambda r, d: g((2841.2 + along[0] * r + across[0] * d, -3891.03 + along[1] * r + across[1] * d))[0]
    p = Path.poly([at(-3.72, -0.12), at(-0.42, -0.12)])
    end = p.length
    shape = box(0, -0.35, end, 3.20).difference(box(end - 0.45, 2.75, end + 1, 4)).union(Point(end - 0.45, 2.75).buffer(0.45, 24).intersection(box(end - 0.45, 2.75, end + 1, 4)))
    b.panel(p, shape, 0.0, -0.26, "ivory", "ivory", "ivory", "ivory")
    rim = shape.buffer(0.04, 24).difference(shape.buffer(-0.03, 24)).intersection(box(0, 2.4, end + 1, 4))
    b.panel(p, rim, 0.03, -0.29, "trim", "trim", "trim", "trim")
    r0, r1, d0, d1, low, high = 1.50, 1.985, 0.12, -0.45, 3.06, 3.24
    b.slab(orient(Polygon([at(r0, d0), at(r1, d0), at(r1, d1), at(r0, d1)])), -0.35, low, "trim")
    q = lambda r, d, z: (*at(r, d), z)
    mid = (d0 + d1) / 2
    b.face([q(r0, d0, low), q(r0, mid, high), q(r0, d1, low)], "trim")
    b.face([q(r0, d0, low), q(r1, d0, low), q(r1, mid, high), q(r0, mid, high)], "trim")
    b.face([q(r1, d1, low), q(r0, d1, low), q(r0, mid, high), q(r1, mid, high)], "trim")
    b.face([q(r1, d1, low), q(r1, mid, high), q(r1, d0, low)], "trim")
    p, w = Path.poly([at(-0.42, -0.26), at(r0, -0.26)]), 0.96
    ground = canon.pavement(2841.7, -3891.4) - LEVEL
    b.slab(orient(Polygon([at(-0.42, 0.16), at(r0, 0.16), at(r0, -0.44), at(-0.42, -0.44)])), -0.3, ground + 0.03, "stone")
    foot = ground + 0.06
    for k in (0, 1):
        s0, s1 = k * w + 0.015, (k + 1) * w - 0.012
        b.panel(p, box(s0, foot, s1, 2.33), -0.012, -0.020, "grey", "grey", "grey", "grey")
        for z in (foot, foot + 0.50, 2.29, 2.52):
            b.block(p, s0, s1, z, z + 0.04, 0.0, -0.035, "iron")
        for s in (s0, s1 - 0.04):
            b.block(p, s, s + 0.04, foot, 2.56, 0.004, -0.039, "iron")
        for s in (s0 + 0.02, (s0 + s1) / 2, s1 - 0.02):
            b.tube([p.map(s, 2.33, -0.018), p.map(s, 2.74 if s != (s0 + s1) / 2 else 2.52, -0.018)], 0.010, "iron", sides=6)
    b.panel(p, rect(0.70, 1.45, 0.10, 0.42), 0.0, -0.012, "enamel", "enamel", "enamel", "enamel")
    # The wall and gate between the south row and the corner house: a pale pier, an iron gate of two leaves with spikes, a wall 2.5 m high. Two street
    # photographs, solved apart, agree on it to a few centimetres.
    p = Path.poly(g((2838.20, -3901.82), (2833.70, -3900.80)))
    lo, hi, mid, tall, high = 0.73, 3.08, 1.70, 2.48, 2.56
    b.wall(p, 0.25, -0.35, high, [box(lo, 0.0, hi, high + 0.01)], "ivory", cap="trim")
    for s0, s1 in ((0.0, lo), (hi, p.length)):
        b.block(p, s0, s1, high, high + 0.06, 0.03, -0.28, "trim")
    b.block(p, 0.0, lo, -0.05, 2.90, 0.012, -0.25, "trim")
    b.panel(p, box(lo + 0.02, 0.08, hi - 0.02, 2.33), -0.027, -0.037, "iron", "iron", "iron", "iron")
    for z in (0.08, 0.60, 2.31, tall):
        b.block(p, lo + 0.02, hi - 0.02, z, z + 0.04, -0.012, -0.052, "iron")
    for s in (lo + 0.03, lo + 0.50, mid, mid + 0.67, hi - 0.03):
        spike = s in (mid, hi - 0.03, lo + 0.03)
        b.tube([p.map(s, 0.06, -0.032), p.map(s, tall + (0.26 if spike else 0.02), -0.032)], 0.022 if spike else 0.012, "iron", sides=6)
    b.panel(p, rect(2.33, 1.52, 0.18, 0.28), -0.010, -0.022, "enamel", "enamel", "enamel", "enamel")
    # The street view of about 1938 shows an enamelled lamp on the end wall over this gate; the postcard, some years older, does not have it yet.
    p = Path.poly(g((2833.30, -3902.24), (2833.68, -3900.78)))
    b.tube([p.map(1.16, 3.26, 0.0), p.map(1.16, 3.44, 0.20), p.map(1.16, 3.39, 0.40)], 0.012, "iron", sides=6)
    c = p.map(1.16, 0, 0.40)
    b.turned(c.x, c.y, [(0.03, 3.39), (0.05, 3.36), (0.255, 3.16), (0.26, 3.15), (0.245, 3.15), (0.045, 3.33)], "enamel", 28)
    b.turned(c.x, c.y, [(0.0, 3.10), (0.035, 3.12), (0.045, 3.18), (0.03, 3.26)], "opal", 16)
    # South court: two long outhouses, sheds and walls
    for c, high in ((((2806.88, -3917.3), (2807.08, -3909.08), (2800.78, -3909.78), (2799.25, -3916.9)), 2.5), (((2837.68, -3913.58), (2837.88, -3909.78), (2831.88, -3909.38), (2831.68, -3913.18)), 2.6)):
        q = orient(Polygon(g(*c)))
        b.slab(q, -0.2, high, "roof", "ivory")
        b.slab(q.buffer(0.06, join_style=2).difference(q.buffer(-0.14, join_style=2)), high - 0.02, high + 0.16, "trim")
    p = Path.poly(g((2806.88, -3917.3), (2807.08, -3909.08)))
    for s, tall in ((1.80, 1.72), (5.96, 1.95)):            # the photograph of 1940 shows both heads over the shadow; their feet are inferred
        b.panel(p, rect(s, 0.05, 0.79, tall), 0.02, -0.01, "green", "green", "green", "green")
    # The one behind the south row is long: a white half with a small yard open to the sky in it, then a grey roof that ends in a white front to the east with a door, a window
    # and a narrow light. All of it from the air photograph of 1940: the front's place from the foot of its door, good to half a metre
    white = orient(Polygon(g((2818.18, -3916.88), (2818.08, -3908.1), (2813.98, -3908.1), (2813.68, -3917.78))))
    open_yard = Polygon(g((2814.8, -3914.9), (2817.3, -3914.95), (2817.35, -3911.9), (2814.6, -3911.9)))
    grey = orient(Polygon(g((2826.82, -3919.1), (2826.82, -3914.2), (2825.9, -3914.2), (2825.9, -3912.99), (2818.13, -3913.37), (2818.2, -3916.88), (2818.9, -3918.8))))
    b.slab(white.difference(open_yard), -0.2, 2.5, "roof", "ivory")
    b.slab(open_yard.buffer(0.02), -0.2, 0.02, "grey", "ivory")
    b.slab(white.buffer(0.06, join_style=2).difference(white.buffer(-0.14, join_style=2)), 2.48, 2.66, "trim")
    front = Path.poly(g((2826.82, -3919.1), (2826.82, -3914.2)))
    panes = Body("S • yards glass", st.group)
    lights = [rect(0.55, 0.05, 0.30, 2.0), rect(2.00, 0.05, 0.86, 2.05), rect(3.85, 0.85, 1.35, 1.25)]
    room = Polygon(g((2826.66, -3918.9), (2826.66, -3914.4), (2824.2, -3914.4), (2824.2, -3918.9)))
    b.slab(grey.difference(room).difference(Polygon(g((2826.60, -3919.2), (2827.0, -3919.2), (2827.0, -3914.1), (2826.60, -3914.1)))), -0.2, 2.24, "roof", "ivory")
    b.wall(front, 0.22, -0.2, 2.24, lights, "ivory")
    b.slab(room, -0.2, 0.03, "grey", "grey")
    b.slab(grey, 2.24, 2.34, "screed", "trim")
    b.slab(grey.buffer(0.05, join_style=2).difference(grey.buffer(-0.14, join_style=2)), 2.32, 2.42, "trim")
    b.panel(front, lights[1], -0.10, -0.14, "green", "green", "green", "green")
    casement(b, panes, front, 3.85, 0.85, 1.35, 1.25, 2, 2, -0.12, "green")
    wall([(2825.9, -3912.98), (2840.7, -3912.56)], 2.2, gaps=((0.5, 0.9, 1.95),))
    court = lambda *q: g(*[(2815 + x, -3895 + y) for x, y in q])
    # Behind the sea front another long low outhouse stands against the white house, 14 m of flat grey roof 1.55 m up and a lower, narrow one along its south side. From the
    # photograph of 1940: its height from where the roof meets the house's wall, good to 0.3 m. The door lies in the shade there and is inferred
    for c, high in ((((-12.0, -30.95), (-3.0, -30.6), (2.35, -30.45), (2.45, -27.05), (-11.3, -26.2)), 1.55), (((-12.25, -31.45), (-3.45, -31.68), (-3.4, -30.62), (-12.0, -30.3)), 1.30)):
        c = orient(Polygon(court(*c)).buffer(0))
        b.slab(c, -0.95, high - 0.08, "screed", "ivory")
        b.slab(c.buffer(0.05, join_style=2), high - 0.08, high, "screed", "trim")
    b.panel(Path.poly(court((2.45, -27.05), (-11.3, -26.2))), box(6.0, -0.45, 6.85, 1.30), 0.02, -0.01, "green", "green", "green", "green")
    # A hut under a tin roof against the yards of the north row, with a small dark hatch at one corner of its white front: 1940
    b.wall(Path.poly(court((11.6, 16.3), (15.1, 16.25), (15.1, 19.05), (11.7, 19.2)), True), 0.14, -0.30, 1.74, [box(3.52, 0.0, 4.02, 1.10)], "ivory")
    b.profile(Path.poly(court((15.1, 16.2), (15.1, 19.15))), [(0.12, 1.72), (0.12, 1.75), (-3.60, 1.98), (-3.60, 1.95)], "zinc")
    # The low wing behind the round corner. Its terrace, 3.4 m up, and its parapet lie open on the photograph of 1940, and both drones of 2024 show the same wing still standing, with the
    # same bend in its wall. Its wall lies in the shade in 1940: the three windows are today's. The lean-to on the terrace is from 1940, its door inferred
    ends = ((20.3, 25.0), (20.3, 22.45), (22.5, 22.25), (24.8, 22.2), (26.65, 22.3), (27.15, 22.65), (28.9, 23.67), (30.05, 24.65), (33.45, 27.76))
    q = Path.poly(court(*ends))
    where = lambda x, y: LineString([q.map(s, 0, 0)[:2] for s in q.at] + [q.map(q.length, 0, 0)[:2]]).project(Point(court((x, y))[0]))
    at = [where(23.4, 22.23), where(27.6, 22.91), where(29.2, 23.84)]
    b.wall(q, 0.28, -0.35, 4.00, [rect(s, 1.75, 0.80, 1.30) for s in at], "ivory", "inside")
    coping(b, q, 0.28, 4.00, "trim", 0.03, 0.06)
    for s in at:
        casement(b, panes, q, s, 1.75, 0.80, 1.30, 2, 2, -0.12, "green")
    under = orient(Polygon(court(*ends, (28.0, 27.42), (20.25, 27.07))).buffer(-0.02, join_style=2))
    b.slab(under, 3.12, 3.40, "screed", "inside", "inside")
    b.slab(under, -0.35, 0.12, "grey", "inside")
    lean = [(20.32, 23.9), (22.0, 23.9), (22.0, 26.3), (20.32, 26.3)]
    for i, shape in ((0, [(0, 3.4), (1.68, 3.4), (1.68, 5.05), (0, 5.45)]), (2, [(0, 3.4), (1.68, 3.4), (1.68, 5.45), (0, 5.05)])):
        b.panel(Path.poly(court(lean[i], lean[i + 1])), Polygon(shape), 0.0, -0.10, "ivory", "ivory", "ivory", "ivory")
    b.panel(Path.poly(court((20.32, 25.05), (20.32, 23.9))), box(0, 3.4, 1.15, 5.45), 0.0, -0.10, "ivory", "ivory", "ivory", "ivory")
    q = Path.poly(court(lean[1], lean[2]))
    b.panel(q, box(0, 3.4, 2.4, 5.05).difference(box(0.75, 3.4, 1.60, 4.95)), 0.0, -0.10, "ivory", "ivory", "ivory", "ivory")
    b.panel(q, box(0.75, 3.42, 1.60, 4.95), -0.06, -0.09, "green", "green", "green", "green")
    b.profile(q, [(0.10, 5.03), (0.10, 5.09), (-1.68, 5.51), (-1.68, 5.45)], "zinc")
    # Behind the two shallow shops at the west end lies a small paved yard, pale on the photograph of 1940
    for p_, q in (((2825.75, -3907.5), (2825.9, -3912.95)), ((2809.2, -3907.7), (2807.1, -3909.2)), ((2800.8, -3909.7), (2799.35, -3906.1))):
        wall([p_, q], 2.1)
    b.slab(orient(Polygon(g((2799.4, -3906.0), (2809.1, -3905.9), (2809.1, -3907.7), (2807.0, -3909.1), (2800.8, -3909.7)))), -0.4, 0.02, "ivory", "ivory")
    # The north court's gate to the west, beside the first shop, is a twin of the one beside the ochre house: a white pier with a gabled head against the corner of
    # the house, two iron leaves with sheet panels, a wall. The street view of about 1938 and a photograph of today put its two jambs on the same line within a
    # hand's breadth. Between the south row and the house west of it 1940 shows an open garden with a palm: no wall, and the low house
    # that stands there today is younger.
    p = Path.poly(g((2783.22, -3893.79), (2787.52, -3892.46)))
    ground, lo, hi, tip = canon.pavement(2785.2, -3893.9) - LEVEL, 1.06, 3.19, 0.56
    b.wall(p, 0.24, -0.35, 2.56, [box(-1, -0.35, hi, 3)], "ivory", cap="trim")
    b.panel(p, Polygon([(0.0, -0.35), (lo, -0.35), (lo, 3.04), (tip, 3.24), (0.0, 3.04)]), 0.0, -0.46, "ivory", "ivory", "trim", "ivory")
    b.block(p, lo, hi, -0.35, ground + 0.03, 0.02, -0.40, "stone")
    foot, w = ground + 0.06, (hi - lo) / 2
    for n in (0, 1):
        s0, s1 = lo + n * w + 0.012, lo + (n + 1) * w - 0.012
        b.panel(p, box(s0, foot, s1, 2.28), -0.092, -0.100, "grey", "grey", "grey", "grey")
        for z in (foot, foot + 0.50, 2.27, 2.43):
            b.block(p, s0, s1, z, z + 0.04, -0.075, -0.115, "iron")
        for s in (s0, s1 - 0.04):
            b.block(p, s, s + 0.04, foot, 2.60 if (s > s0) != n else 2.47, -0.071, -0.119, "iron")
        s = (s0 + s1) / 2
        b.tube([p.map(s, 2.29, -0.095), p.map(s, 2.45, -0.095)], 0.010, "iron", sides=6)
    panes.make(st.mats)
    b.make(st.mats)


def build(key="querini"):
    st = Street()
    for make in (seafront, seawest, westend, corner, rows, east, west, island, yards):
        make(st)
    fit(st)
    return st.group, None, list(st.group.all_objects)


def fit(st):
    """Furnish the shops that stand open."""
    try:
        from shops import room
    except ImportError:
        return
    for k, (trade, place, w, d, h, door, leaf, front, mid) in enumerate(st.rooms):
        for o in room(trade, w, d, h, st.group, sill=0.55, door=door + mid, way=leaf + 0.12, seed=k):
            o.matrix_world = place @ o.matrix_world
            o.name = f"S • {trade} {k} • {o.name}"
            o["trade"], o["front"], o["door"], o["leaf"], o["wall"] = trade, front, door, leaf, T + 0.01
            o["mid"] = mid                                  # where the front's middle lies in the room
    # The lamps in the shops are lit. One soft panel under each ceiling stands for the globes, unseen itself.
    v, f = [], []
    for trade, place, w, d, h, *_ in st.rooms:
        n = len(v)
        v += [tuple(place @ Vector((x, y, h - 0.06))) for x, y in ((-w * 0.42, 0.5), (-w * 0.42, d * 0.92), (w * 0.42, d * 0.92), (w * 0.42, 0.5))]
        f.append((n, n + 1, n + 2, n + 3))
    glow = bpy.data.materials.new("Shop lamp light")
    glow.use_nodes = True
    t = glow.node_tree
    t.nodes.clear()
    e, back, dark, mix, end = (t.nodes.new(k) for k in ("ShaderNodeEmission", "ShaderNodeNewGeometry", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    e.inputs[0].default_value, e.inputs[1].default_value = (1.0, 0.86, 0.68, 1), 0.8
    t.links.new(back.outputs["Backfacing"], mix.inputs[0])
    t.links.new(e.outputs[0], mix.inputs[1])
    t.links.new(dark.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], end.inputs[0])
    me = bpy.data.meshes.new("S • Shop lamp light")
    me.from_pydata(v, [], f)
    me.materials.append(glow)
    o = bpy.data.objects.new("S • Shop lamp light", me)
    st.group.objects.link(o)
    o.visible_camera = o.visible_glossy = o.visible_transmission = o.visible_shadow = False
