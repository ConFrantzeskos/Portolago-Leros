"""The shop streets: Via Querini Stampalia and the blocks round it, as they stood in the late 1930s.

What governs each part
* Plan: the air photograph of 1940 under one camera for the whole town, carried down to the plan at each house's own height and
  laid on today's roofs in the pictures of 2021 and 2024. The architects' setting-out plan, 1:200 (Italian Archive of Leros,
  exhibition panel 18), gives the divisions between the houses. Its outlines weren't built as drawn, so none is taken from it.
* Heights: four street photographs whose cameras are solved together on these houses, and the roofs of 1940 against today's.
  Copings 0.2 m, canopies 0.15 m either way.
* The two rows and the fronts beside them: the street view in film/site/archive/querini.jpg (about 1938) and the postcard "Una via"
  (about 1936). The north row's ten bays are spaced by the walls of the yards behind it, 1940.
* The curved sea front, the corner house and the south end of the east range: the postcard "Una via. Nel fondo il Castello di
  Lero" (series 37674, about 1936), the air photograph, and a photograph of today for the walls that stand as built. The long
  windows west of the curve: a photograph of a school parade.
* The west side of the south block: the side street about 1937, looking north from the cinema.
* Trades and their order: Nikos Kafentzis's recollection in "The commercial housing area of Portolago" (The Leros
  Way). He names eight shops on one side and seven on the other. The street view shows ten openings and seven bays.

Inferred: the words on the cafe's sign, which the postcard shows as a pale board too small to read; the north fronts and the long
west front of the centre block, which no photograph shows; the south row's third to seventh shops (the first two are read off both street photographs, 5.07 m apart); colours, joinery, and all interiors.

Coordinates in the tables are metres on the town grid. z = 0 is the footpath, 1.40 m above the survey datum.
"""

from math import cos, hypot, pi, sin, sqrt
from pathlib import Path as File
import random

import bpy
from mathutils import Matrix, Vector
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from kit import Body, Path, casement, coping, ledge, rect, triangles
import materials as M
import canon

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

NW_CORNER = [(2777.0, -3910.0), (2776.4, -3907.8), (2776.25, -3906.5), (2776.75, -3905.5), (2778.1, -3905.15)]
SW_CURVE = [(2778.4, -3915.1), (2779.0, -3917.3), (2779.62, -3919.5), (2780.25, -3921.5), (2781.0, -3923.35), (2781.85, -3925.15), (2783.1, -3927.3), (2784.75, -3929.1), (2787.0, -3930.65), (2789.7, -3931.95), (2792.9, -3932.7)]
SEA_FRONT = [(2792.9, -3932.7), (2798.09, -3933.55), (2803.06, -3934.09), (2808.05, -3934.47), (2813.03, -3934.84), (2818.01, -3935.3), (2820.5, -3935.49), (2823.0, -3935.60), (2825.5, -3935.58), (2827.99, -3935.38), (2830.46, -3934.97), (2832.87, -3934.31), (2835.19, -3933.39),
             (2837.38, -3932.19), (2839.4, -3930.71), (2841.21, -3928.99), (2842.79, -3927.06), (2844.15, -3924.96), (2845.27, -3922.73), (2846.12, -3920.38), (2846.65, -3918.09)]
INNER = [(2839.3, -3917.95), (2838.9, -3920.2), (2837.4, -3922.4), (2835.5, -3924.0), (2832.8, -3925.9), (2829.4, -3927.1), (2824.4, -3927.35), (2819.3, -3926.95)]
NE_CURVE = [(2858.35, -3872.08), (2858.55, -3870.0), (2858.13, -3867.3), (2857.0, -3864.95), (2855.2, -3862.85), (2853.17, -3861.4), (2851.4, -3860.7), (2849.0, -3860.47)]
N_SHOP = [(2786.45, -3892.07), (2791.2, -3891.03), (2796.3, -3890.08), (2801.5, -3889.30), (2806.6, -3888.67), (2811.8, -3888.26), (2816.9, -3888.09), (2822.1, -3888.18), (2827.2, -3888.6), (2832.4, -3889.4), (2835.2, -3890.05), (2836.65, -3890.45)]
N_EDGE = [(2784.5, -3894.62), (2790.0, -3893.62), (2795.5, -3892.66), (2801.0, -3891.80), (2806.5, -3891.10), (2812.0, -3890.62), (2817.5, -3890.42), (2823.0, -3890.56), (2828.5, -3891.09), (2834.0, -3891.95), (2836.65, -3892.40)]
N_STRIP = [(2786.6, -3891.15), (2791.4, -3890.15), (2796.5, -3889.20), (2801.7, -3888.42), (2806.7, -3887.78), (2811.9, -3887.37), (2816.9, -3887.20), (2822.0, -3887.28), (2827.1, -3887.70), (2832.2, -3888.50), (2836.7, -3889.60)]
N_REAR = [(2837.2, -3885.75), (2831.7, -3884.4), (2826.0, -3883.75), (2820.0, -3883.5), (2814.0, -3883.65), (2805.3, -3884.4), (2796.5, -3886.0), (2788.0, -3887.97), (2786.2, -3888.45)]
S_SHOP = [(2832.45, -3900.38), (2830.06, -3900.01), (2827.19, -3899.70), (2823.20, -3899.43), (2819.10, -3899.29), (2814.82, -3899.45), (2810.36, -3899.61), (2805.81, -3899.98), (2801.45, -3900.60), (2797.20, -3901.13)]
# The paler strip that the air photograph shows on the roof, along the fronts
S_STRIP = [(2832.4, -3900.95), (2827.35, -3900.55), (2823.3, -3900.4), (2819.1, -3900.3), (2814.75, -3900.45), (2810.25, -3900.65), (2805.6, -3901.05), (2801.2, -3901.65), (2797.3, -3902.2)]
S_EDGE = [(2832.45, -3898.50), (2830.3, -3898.15), (2827.35, -3897.83), (2823.3, -3897.55), (2819.1, -3897.41), (2814.75, -3897.57), (2810.25, -3897.73), (2805.6, -3898.11), (2801.2, -3898.74), (2797.2, -3899.23)]
S_REAR = [(2798.3, -3909.35), (2804.5, -3908.2), (2810.6, -3907.3), (2819.3, -3907.0), (2828.5, -3907.4), (2832.3, -3907.65)]

OUTLINE = {
    # south block: the house at its north-west corner, the long range that curves round to the sea, the taller house at the north-east corner, the low row
    "north-west": [(2787.74, -3912.47), (2786.97, -3908.95), (2786.15, -3905.62), (2786.28, -3903.88), (2783.79, -3904.25), *bend(NW_CORNER[::-1], 0.4), (2778.4, -3915.12)],
    "sea": [(2787.74, -3912.47), *bend(SW_CURVE), *bend(SEA_FRONT)[1:], (2839.5, -3915.9), *bend(INNER), (2818.3, -3928.2), (2804.7, -3927.3), (2800.9, -3926.45), (2802.8, -3916.8), (2798.22, -3916.92), (2796.9, -3923.9), (2792.3, -3922.8), (2791.36, -3920.23), (2789.88, -3916.66)],
    "corner": [(2839.5, -3915.9), (2847.0, -3918.09), (2849.88, -3904.97), (2836.25, -3901.47), (2837.4, -3906.0)],
    "row-south": [*bend(S_REAR, 2.5), *bend(S_SHOP, 0.9)],
    # centre block
    "row-north": [*bend(N_SHOP, 0.9), *bend(N_REAR, 2.5)],
    "west": [(2774.75, -3895.97), (2782.3, -3893.75), (2781.0, -3889.58), (2779.8, -3884.92), (2778.25, -3877.85), (2777.25, -3873.75), (2776.45, -3870.63), (2775.86, -3866.85), *bend([(2771.8, -3867.2), (2769.3, -3867.45), (2767.35, -3868.25), (2766.45, -3869.6), (2766.55, -3870.9)], 0.4), (2767.32, -3873.95), (2768.7, -3878.9), (2770.18, -3882.53), (2771.79, -3888.54), (2773.33, -3893.31)],
    "wing": [(2778.25, -3877.85), (2780.55, -3877.43), (2787.6, -3876.8), (2788.34, -3873.44), (2777.25, -3873.75)],
    "terrace": [(2777.25, -3873.75), (2792.31, -3873.30), (2803.71, -3872.74), (2804.18, -3869.49), (2811.02, -3869.28), (2817.87, -3868.83), (2819.29, -3870.65), (2826.27, -3869.97), (2833.15, -3869.36), (2834.18, -3867.50), (2834.65, -3861.65), (2817.34, -3862.90), (2803.21, -3863.66), (2789.98, -3864.36), (2775.62, -3865.27), (2775.86, -3866.85), (2776.45, -3870.63)],
    "east": [(2839.1, -3890.72), (2852.3, -3894.45), (2857.95, -3872.65), *bend(NE_CURVE), (2842.86, -3860.94), (2834.65, -3861.65), (2834.18, -3867.50), (2841.28, -3867.17), (2849.21, -3866.74), *bend([(2850.6, -3867.14), (2851.55, -3867.83), (2852.36, -3869.12), (2852.18, -3870.76)]), (2849.76, -3876.76), (2847.92, -3882.62), (2846.1, -3888.7), (2844.9, -3889.95), (2842.8, -3889.40), (2837.9, -3888.10)],
    "stair-house": [(2837.9, -3888.10), (2842.8, -3889.40), (2844.9, -3882.10), (2839.8, -3881.30)],
    # island block
    "island-west": [(2780.92, -3853.90), (2790.0, -3853.28), (2789.7, -3846.03), (2788.2, -3846.66), (2786.4, -3846.86), *bend([(2784.48, -3846.84), (2783.12, -3846.50), (2782.35, -3845.80), (2781.80, -3844.80), (2781.76, -3843.85), (2782.41, -3843.14)]), (2785.71, -3842.57), (2784.41, -3836.68), (2772.45, -3837.70), (2775.5, -3850.28), (2778.25, -3852.58)],
    "island-link": [(2790.0, -3853.30), (2803.15, -3852.96), (2802.95, -3845.05), (2789.8, -3846.03)],
    "island-east": [(2808.95, -3852.85), (2820.85, -3851.77), (2819.78, -3838.75), (2814.95, -3839.10), (2814.8, -3836.40), (2801.95, -3838.30), (2803.25, -3843.90), (2813.2, -3843.70), (2812.95, -3844.70), (2810.9, -3846.05), (2807.85, -3846.38)],
    "island-annexe": [(2828.6, -3851.23), (2830.6, -3851.08), (2831.0, -3845.6), (2829.0, -3845.75)],
    "island-turret": [(2833.95, -3850.62), (2845.55, -3849.78), (2851.3, -3841.75), (2844.45, -3829.98), (2838.1, -3834.40), (2840.4, -3839.70), (2836.4, -3841.20)],
}

SITES = {"querini": dict(site="S", **canon.place("querini"),
                         plot=g((2768, -3937), (2851, -3937), (2858, -3893), (2859, -3856), (2851, -3825), (2772, -3835), (2766, -3897)),
                         street=g((2760, -3940), (2860, -3940), (2866, -3860), (2856, -3820), (2760, -3830)))}

DAY = dict(day="1938-04-21", sky="clear")
EASTLY, WESTLY = dict(hour=9.6, **DAY), dict(hour=15.6, **DAY)


def eye(x, y, z=1.6):
    return (x - X, y - Y, z)


VIEWS = dict(
    street=dict(at=eye(2865.26, -3898.09, 1.45), to=eye(2828.0, -3897.65, 0.73), lens=64.4, hour=10.6, **DAY),      # the place of the period street view
    canopy=dict(at=eye(2836.0, -3894.2), to=eye(2806.0, -3890.1, 2.0), lens=28, hour=10.6, **DAY),
    row=dict(at=eye(2797.0, -3896.4), to=eye(2822.0, -3889.2, 2.0), lens=28, hour=15.6, **DAY),
    sea=dict(at=eye(2857.0, -3950.0, 1.7), to=eye(2832.0, -3931.0, 3.2), lens=30, hour=9.8, **DAY),
    front=dict(at=eye(2806.0, -3954.0, 1.7), to=eye(2809.0, -3934.5, 3.8), lens=28, hour=10.4, **DAY),
    corner=dict(at=eye(2866.0, -3916.0, 1.7), to=eye(2848.5, -3910.0, 3.7), lens=28, hour=9.2, **DAY),
    east=dict(at=eye(2873.0, -3877.0, 1.7), to=eye(2856.0, -3879.0, 3.7), lens=26, hour=9.2, **DAY),
    round=dict(at=eye(2871.0, -3856.0, 1.7), to=eye(2856.0, -3866.0, 3.7), lens=30, hour=9.0, **DAY),
    turret=dict(at=eye(2862.0, -3855.0, 1.7), to=eye(2845.0, -3843.0, 4.4), lens=28, hour=9.6, **DAY),
    lane=dict(at=eye(2862.0, -3854.4, 1.7), to=eye(2800.0, -3858.5, 3.2), lens=32, hour=9.4, **DAY),
    west=dict(at=eye(2769.0, -3936.0, 1.7), to=eye(2780.0, -3919.0, 3.7), lens=28, hour=15.6, **DAY),
    side=dict(at=eye(2785.21, -3944.60, 1.25), to=eye(2779.0, -3925.6, 0.5), lens=62, hour=15.6, **DAY),      # the side street about 1937
    via=dict(at=eye(2850.66, -3956.54, 2.07), to=eye(2852.3, -3896.6, 0.47), lens=50.7, day="1938-06-12", hour=8.6, sky="clear"),   # the postcard's own place
    cafe=dict(at=eye(2857.8, -3922.5, 1.6), to=eye(2848.2, -3911.0, 2.6), lens=28, hour=10.6, **DAY),
    zigzag=dict(at=eye(2853.0, -3937.5, 1.6), to=eye(2842.6, -3927.4, 4.0), lens=32, hour=10.2, **DAY),
    air=dict(at=eye(2892.0, -3960.0, 46.0), to=eye(2816.0, -3890.0, 2.0), lens=35, hour=10.2, **DAY),
    # Behind the counter of the mescita, the first shop of the north row: the machine, the cups on their rims, and the shops across the street through the door.
    hero=dict(at=(17.95, 9.05, 1.56), to=(16.46, 8.35, 1.26), lens=28, level=False, focus=(5.6, 1.3), day="1938-04-21", hour=9.6, sky="blue"),
)
for _v in VIEWS.values():
    _v["site"] = "querini"

SHOTS = [
    dict(shot="querini-1-street", site="querini", light=dict(hour=10.6, **DAY), keys=[(0, eye(2860.0, -3897.6), eye(2826, -3895.0, 2.2), 30), (10, eye(2846.5, -3896.6), eye(2812, -3892.0, 2.1), 30)]),
    dict(shot="querini-2-under-the-canopy", site="querini", light=dict(hour=15.4, **DAY), keys=[(0, eye(2832.0, -3890.9), eye(2816.0, -3889.6, 1.9), 26), (10, eye(2820.8, -3889.6), eye(2801.0, -3890.6, 1.9), 26)]),
    dict(shot="querini-3-sea-front", site="querini", light=dict(hour=9.8, **DAY), keys=[(0, eye(2857.0, -3947.0), eye(2838.0, -3931.0, 3.1), 28), (10, eye(2844.0, -3948.6), eye(2823.0, -3934.0, 3.3), 28)]),
    dict(shot="querini-4-round-corner", site="querini", light=dict(hour=9.2, **DAY), keys=[(0, eye(2872.0, -3869.0), eye(2856.0, -3871.0, 3.5), 28), (9, eye(2867.0, -3858.0), eye(2856.0, -3866.0, 3.5), 28)]),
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
    for t in bars:
        pts = [path.map(s, z + high * t, d) for s in path.cuts(s0, s1, 0.8)]
        b.tube(([path.map(s0, z + high * t, 0.02)] if ends[0] else []) + pts + ([path.map(s1, z + high * t, 0.02)] if ends[1] else []), 0.017 if t == 1 else 0.013, mat, sides=8)
    n = max(1, round((s1 - s0) / post))
    for s in [s0 + (s1 - s0) * k / n for k in range(n + 1)] if first is None else [s0 + first + post * k for k in range(int((s1 - s0 - first) / post) + 1)] + [s1] * ends[1]:
        b.tube([path.map(s, z, d), path.map(s, z + high, d)], 0.016, mat, sides=8)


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


def slab(b, path, s0, s1, z, out, thick=0.42, rake=0.16, mat="trim", top="screed"):
    """A balcony slab with a raked edge and a drip under it."""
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


def shopfront(b, gl, path, s, z, w, h, rnd, mat="brown", riser="marble", d=-0.26, door=None, blind=0.0, room=True):
    """A timber shop front: tiled riser, display window, a glazed door to one side and a transom light above."""
    side = door if door is not None else rnd.choice((-1, 1))
    f, head = 0.07, min(z + 2.35, z + h - 0.35)
    leaf = min(1.0, w * 0.42)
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

    def __init__(self, street, key, wall, top, floor, trim="trim", joinery="green", level=0.0, roof=None, cap=0.13, seed=1, storeys=2):
        self.st, self.key, self.wall, self.top, self.floor, self.trim, self.joinery, self.storeys = street, key, wall, top, floor, trim, joinery, storeys
        self.line = g(*OUTLINE[key])
        self.shape = Polygon(self.line)
        assert self.shape.is_valid and self.shape.exterior.is_ccw, key
        self.path = Path.poly(self.line, closed=True)
        self.b, self.g = Body(f"S • {key}", street.group, 0.006), Body(f"S • {key} glass", street.group)
        self.rnd, self.holes, self.jobs, self.tone = random.Random(seed), [], [], []
        self.roof = roof if roof is not None else top - 0.45
        self.cap, self.plain, self.low = cap, [], None        # low: a length of wall without its parapet, (from, to, height)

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

    def door(self, s, w=1.05, h=2.55, z=0.10, mat=None, over=0.42):
        """A panelled door of two leaves. over: how far its light over the leaves reaches down from the head."""
        m = mat or self.joinery
        self.hole(s, z, w, h)
        p, b = self.path, self.b
        b.block(p, s - w / 2 - 0.12, s + w / 2 + 0.12, -0.05, z + 0.006, 0.24, -T - 0.02, "step")          # a lip above the wall, so that no two faces share a height
        lights = box(s - w / 2 + 0.09, z + h - over, s + w / 2 - 0.09, z + h - 0.08)
        leaf = box(s - w / 2, z, s + w / 2, z + h)
        b.panel(p, leaf.difference(lights), -0.17, -0.22, m, m, m, m)
        self.g.panel(p, lights, -0.195, -0.199, "glass", "glass", "glass", "glass")
        for k in (-1, 1):
            for y0, y1 in ((0.18, 0.80), (0.92, 1.95)):
                b.panel(p, box(min(s + k * 0.06, s + k * (w / 2 - 0.09)), z + y0, max(s + k * 0.06, s + k * (w / 2 - 0.09)), z + y1), -0.155, -0.172, m, m, m, m)
        b.tube([p.map(s + 0.07, z + 1.02, -0.13), p.map(s + 0.07, z + 1.16, -0.13)], 0.012, "zinc", sides=6)

    def shop(self, s, w, h, trade=None, z=0.06, down=0.0, sign=None, plate=None, depth=4.2, awn=None, blind=0.0, door=None, mat=None, deep=-0.26):
        """An open shop with its front and fittings, or one with the shutter down."""
        self.hole(s, z, w, h)
        p, b = self.path, self.b
        b.block(p, s - w / 2, s + w / 2, -0.05, z + 0.006, 0.02, -T - 0.02, "step")      # a lip above the floor and the wall, so that no two faces share a height
        if down < 0.99:
            door = door if door is not None else self.rnd.choice((-1, 1))
            shopfront(b, self.g, p, s, z, w, h, self.rnd, mat or self.joinery, d=deep, door=door, blind=blind)
            if trade:
                at, m = p.frame(s)
                depth = self.behind(at, m, w + 0.9, depth)
                turn = Matrix((Vector((-m[1], m[0], 0)), Vector((-m[0], -m[1], 0)), Vector((0, 0, 1)))).transposed().to_4x4()
                self.st.rooms.append((trade, Matrix.Translation((at[0] - m[0] * (T + 0.01), at[1] - m[1] * (T + 0.01), z)) @ turn, w + 0.9, depth, self.floor - 0.35 - z if self.storeys > 1 else self.roof - 0.25 - z, door * (w - min(1.0, w * 0.42)) / 2, min(1.0, w * 0.42)))
        if down:
            rolled(b, p, s, z, w, h, h * down)
        if plate:
            y, ph = plate
            b.panel(p, rect(s, y, w - 0.1, ph), 0.03, -0.01, "plate", "plate", "plate", "plate")
        if sign:
            size = min(0.24, (w - 0.35) / max(1, len(sign)) / 0.62)
            lettering(sign, p, s, (plate[0] + plate[1] / 2) if plate else z + h + 0.28, size, "ink", self.st.group, self.st.mats, 0.036 if plate else 0.008)
        if awn:
            out, fall, up = awn
            awning(b, p, s, w + 0.35, z + h + up, out, fall, self.rnd)

    def paint(self, shape, mat, d=0.008):
        """A field of another colour on the wall."""
        self.tone.append((shape, mat, d))

    def finish(self, parts=(), ground=True):
        b, p, crown = self.b, self.path, self.path
        if self.low:
            s0, s1, z = self.low
            self.holes.append(box(s0, z, s1, self.top + 1))
            crown = Path.poly([tuple(p.map(s % p.length, 0, 0))[:2] for s in p.cuts(s1, p.length + s0 - 0.01, 9)])
        b.wall(p, T, -0.35, self.top, self.holes, self.wall, "inside", self.trim, self.trim)
        cut = unary_union(self.holes)
        for shape, mat, d in self.tone:
            b.panel(p, shape.difference(cut), d, 0.0, mat, mat, mat, mat)
        coping(b, crown, T, self.top, self.trim, 0.03, self.cap)
        inner = self.shape.buffer(-T + 0.01, join_style=2)
        b.slab(inner, -0.2, 0.045, "floor", "inside")                    # the shops lay their own floors at 0.06
        if self.storeys > 1:
            b.slab(inner, self.floor - 0.30, self.floor, "floor", "inside", "inside")
        b.slab(inner, self.roof - 0.28, self.roof, "roof", "inside", "inside")
        for a, c, *level in parts:
            (ax, ay), (cx, cy) = g(a, c)
            line = LineString([(ax, ay), (cx, cy)]).buffer(0.06, cap_style=2).intersection(inner)
            for z0, z1 in ([(0.06, self.floor - 0.30)] if self.storeys > 1 and "up" not in level else []) + ([(self.floor, self.roof - 0.28)] if self.storeys > 1 else [(0.06, self.roof - 0.28)]):
                b.slab(line, z0, z1, "inside")
            if "wall" in level:                      # a party wall rising through the roof
                b.slab(LineString([(ax, ay), (cx, cy)]).buffer(0.13, cap_style=2).intersection(inner), self.roof, self.top + self.cap - 0.02, self.trim)
        for x, y in self.plain:
            b.slab(box(x - 0.28, y - 0.22, x + 0.28, y + 0.22), self.roof, self.roof + 0.95, self.wall)
            b.slab(box(x - 0.36, y - 0.30, x + 0.36, y + 0.30), self.roof + 0.95, self.roof + 1.05, "trim")
        return b.make(self.st.mats), self.g.make(self.st.mats)

    def pipe(self, s, z1=None, foot=0.05):
        """A zinc rainwater pipe with a hopper."""
        p, b, z1 = self.path, self.b, z1 or self.roof
        b.tube([p.map(s, z1 - 0.1, 0.07), p.map(s, foot + 0.07, 0.07), p.map(s, foot, 0.16)], 0.045, "zinc")
        b.block(p, s - 0.13, s + 0.13, z1 - 0.12, z1 + 0.12, 0.18, 0.0, "zinc")
        for z in (1.2, 2.9, 4.8, 6.6):
            if foot < z < z1 - 0.4:
                b.block(p, s - 0.065, s + 0.065, z, z + 0.03, 0.125, 0.0, "iron")


def reach(path, s, line):
    """How far a canopy stands out: from the wall, along its normal, to the surveyed edge."""
    p, m = path.frame(s)
    hit = LineString([p, (p[0] + m[0] * 9, p[1] + m[1] * 9)]).intersection(LineString(line))
    return Point(p).distance(hit) if not hit.is_empty else None


def sweep(h, s0, s1, edge, z=3.85, tip=(2.4, 0.6), square=(None, None)):
    """The Via Querini canopy: a flat top, a thin edge, and an underside that deepens towards the wall and curves down into it. The section was read off
    the canopy's own flat end on two street photographs, solved apart; they agree to 2 cm, and the other row's canopy has the same one."""
    line, p = g(*bend(edge, 0.8)), h.path
    line = [tuple(Vector(line[0]) + (Vector(line[0]) - Vector(line[1])).normalized() * 4), *line, tuple(Vector(line[-1]) + (Vector(line[-1]) - Vector(line[-2])).normalized() * 4)]
    cove = ((0.0, 0.77), (0.03, 0.70), (0.07, 0.64), (0.12, 0.595), (0.17, 0.56), (0.28, 0.51))

    def section(s):
        d = reach(p, s, line) or 1.9
        for near, r in ((s - s0, tip[0]), (s1 - s, tip[1])):
            if 0 < r and near < r:
                d *= max(0.22, sqrt(max(0.0, 1 - (1 - near / r) ** 2)))
        k = min(1.0, d / 1.0)
        return [(d, z), (-0.05, z), (-0.05, z - 0.80), *[(x * k, z - y) for x, y in cove], (d - 0.03, z - 0.09), (d, z - 0.07)]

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


def seafront(st):
    """South block: the long two-storey range that curves round to the sea. Stations on the curve are metres back from the corner house, as the
    air photograph of 1940, the postcard and today's photograph all give them; those of the long front west of it start at a."""
    h = st.house("sea", "ivory", 8.00, 3.45, joinery="brown", roof=7.10, seed=3)
    p, b, e = h.path, h.b, h.s(2846.65, -3918.09)
    a = e - 58.7
    up = lambda s0, s1: (a + (s0 + s1) / 2, s1 - s0)
    back = lambda t0, t1: (e - (t0 + t1) / 2, abs(t1 - t0))
    # Ribbon windows and a balcony door at either end of the long front, from the photograph of the parade
    sill, head = 4.50, 5.75
    for s0, s1, n in ((3.6, 8.25, 6), (9.5, 12.8, 4), (14.1, 17.2, 4), (17.85, 24.0, 8)):
        s, w = up(s0, s1)
        h.window(s, sill, w, head - sill, n, 1, sill=False, dress=False)
        curtain(b, p, s, sill, w, head - sill, h.rnd, part=0.16)
    b.block(p, a + 3.2, a + 24.1, sill - 0.10, sill, 0.07, -0.05, "trim")
    b.block(p, a + 3.2, a + 24.1, head, head + 0.09, 0.07, -0.05, "trim")
    for s0, s1 in ((1.65, 3.05), (24.3, 25.7)):
        s, w = up(s0, s1)
        h.french(s, w, head - 3.45, z=3.45, balcony=1.95, out=0.85)
    # Shops under it
    open_ = dict(depth=4.6)
    for s0, s1, kind in ((3.4, 8.3, dict(trade="emporio", blind=0.3, **open_)), (9.3, 10.9, dict(trade="modista", **open_)), (11.5, 12.9, None), (13.7, 15.2, dict(trade="sartoria", **open_)), (15.9, 17.2, None), (18.15, 19.95, dict(trade="latteria", **open_)), (20.5, 21.8, None), (22.7, 24.2, dict(trade="barbiere", **open_))):
        s, w = up(s0, s1)
        if kind:
            h.shop(s, w, 2.62, **kind)
        else:
            h.window(s, 0.90, w, 1.78, 2, 2, mat="brown")
    for s0, s1 in ((1.75, 2.95), (25.0, 26.05)):
        h.door(up(s0, s1)[0], s1 - s0, 2.58)
    # The curved section: windows, balcony doors, a toned upright and wide shop openings
    for t0, t1 in ((1.75, 3.10), (12.25, 13.48), (16.10, 17.25), (20.10, 21.15), (29.30, 30.50)):
        s, w = back(t0, t1)
        h.window(s, 4.28, w, 1.77, 2, 3)
    for t0, t1 in ((7.10, 8.35), (24.98, 26.10)):
        s, w = back(t0, t1)
        h.french(s, w, 2.60, z=3.45)
    # Four panels of zigzag relief stand between them, under long mouldings
    for t0, t1 in ((3.25, 6.95), (8.50, 12.10), (21.30, 24.83), (26.25, 29.15)):
        s, w = back(t0, t1)
        h.hole(s, 4.28, w, 1.77)
        zigzag(b, p, s - w / 2, s + w / 2, 4.28, 6.05, round(w / 0.41))
    for t0, t1, z in ((1.60, 13.62, 6.05), (19.95, 30.65, 6.05), (1.60, 7.00, 4.18), (8.45, 24.88, 4.18), (26.20, 30.65, 4.18)):
        b.block(p, e - t1, e - t0, z, z + (0.08 if z > 5 else 0.10), 0.05, -0.05, "trim")
    for t0, t1, kind in ((28.15, 31.20, dict(down=1.0)), (23.85, 27.00, dict(trade="drogheria", down=0.12, depth=5)), (18.88, 22.08, dict(down=1.0)), (11.10, 14.42, dict(trade="salsamenteria", blind=0.25, depth=5)), (5.90, 9.43, dict(trade="frutta", down=0.36, depth=5)), (0.95, 4.38, dict(trade="mescita", depth=5, door=1))):
        s, w = back(t0, t1)
        h.shop(s, w, 2.62, **kind)
    h.door(e - 16.65, 1.0, 2.50)
    # The upright over the party wall is toned and studded
    s, w = back(15.35, 17.95)
    h.paint(box(s - w / 2, 4.28, s + w / 2, 7.72), "ochre")
    for i in range(7):
        for k in range(9):
            x, z = s - w / 2 + 0.19 + 0.37 * i, 4.47 + 0.38 * k
            if not (e - 17.33 < x < e - 16.02 and z < 6.13):
                b.block(p, x - 0.028, x + 0.028, z - 0.028, z + 0.028, 0.035, 0.0, "ochre")
    for t0, t1 in ((4.38, 5.90), (9.43, 11.10), (14.42, 16.15), (17.15, 18.88), (22.08, 23.85), (27.00, 28.15)):
        h.paint(box(e - t1 + 0.18, 0.42, e - t0 - 0.18, 2.62), "ochre")
        h.paint(box(e - t1 + 0.18, 2.62, e - t0 - 0.18, 2.86), "brown")
    h.paint(box(e - 13.6, 3.38, e - 1.6, 4.18), "ochre")
    b.block(p, e - 32.35, e - 31.95, 0, 8.0, 0.05, -0.02, "trim")
    # The canopy starts as the narrow ledge of the long front, is widest at the bend and draws in again to the corner house. It is a balcony too: a low
    # rail of two tubes runs along its edge
    out = along([(e - 32.0, 0.55), (e - 28.5, 0.83), (e - 25.5, 1.05), (e - 19.0, 1.10), (e - 16.0, 1.35), (e - 14.0, 1.50), (e - 10.0, 1.48), (e - 7.2, 1.25), (e - 4.5, 1.00), (e, 1.00)])
    s0, s1 = e - 31.95, e - 0.05
    loft(b, p, s0, s1, lambda s: [(-0.05, 2.86), (out(s) - 0.03, 2.86), (out(s), 2.89), (out(s), 3.48), (out(s) - 0.11, 3.48), (out(s) - 0.11, 3.34), (-0.05, 3.38)], lambda i: "screed" if i == 5 else "trim")
    fine = p.cuts(s0 + 0.45, s1 - 0.10, 0.8)
    for y, r in ((3.66, 0.013), (3.86, 0.017)):
        b.tube([p.map(fine[0], y, 0.02), *[p.map(q, y, out(q) - 0.06) for q in fine], p.map(fine[-1], y, 0.02)], r, "enamel", sides=8)
    for q in fine[::3]:
        b.tube([p.map(q, 3.46, out(q) - 0.06), p.map(q, 3.86, out(q) - 0.06)], 0.015, "enamel", sides=8)
    slab(b, p, a + 0.2, a + 26.3, 3.36, 0.55, 0.22, 0.03)
    b.block(p, a + 0.6, e, 7.70, 8.0, 0.035, -0.02, "trim")
    # The cafe's awning, in broad stripes
    awning(b, p, e - 2.70, 5.2, 2.82, 2.55, 0.95, h.rnd, second="straw")
    # West side, as the side street shows its first half: a dark band under the coping, a pale one, one long moulding over dark windows, a balcony with a
    # ship's rail and wide openings below. Beyond the bend the same measures are carried on.
    w0 = h.s(2778.4, -3915.1)
    end = a - 0.7
    h.round(w0 + 6.42, 5.80, 0.36)
    doors = (w0 + 9.29, 1.36), (w0 + 17.4, 1.36)
    for s, w in doors:
        h.french(s, w, 2.74, z=3.50)
    h.window(w0 + 13.3, 4.54, 2.4, 1.68, 4, 2, sill=False)
    b.block(p, w0 + 7.50, end, 6.24, 6.40, 0.07, -0.05, "brown")
    b.block(p, w0 + 7.50, w0 + 7.66, 4.42, 6.24, 0.07, -0.05, "brown")
    for s0, s1 in ((w0 + 7.50, doors[0][0] - 0.68), (doors[0][0] + 0.68, doors[1][0] - 0.68), (doors[1][0] + 0.68, end)):
        b.block(p, s0, s1, 4.42, 4.54, 0.07, -0.05, "brown")
    h.paint(box(w0, 6.88, a + 0.3, 8.0), "ochre")
    slab(b, p, w0 + 0.02, end, 3.50, 0.92, 0.26, 0.04)
    h.window(w0 + 2.6, 4.50, 1.2, 1.68, 2, 2)
    tubes(b, p, w0 + 0.02, end - 0.05, 3.50, 0.86, 0.655, (0.24, 0.62, 1.0), post=1.42, ends=(False, True), first=0.42)
    trades = ("abbigliamento", "tabacchi", "mescita", "profumi", "calzolaio", None)
    k = 0
    while w0 + 7.80 + 3.54 * k + 2.56 < end + 0.4:
        s = w0 + 7.80 + 3.54 * k + 1.28
        # The perfumer's name is read off a photograph of the street; which door was theirs is not recorded.
        h.shop(s, 2.56, 2.55, trades[k % 6], depth=4.4, deep=-0.17, sign="AL SOVRANO DEI PROFUMI" if trades[k % 6] == "profumi" else None)
        b.block(p, s + 1.50, s + 1.97, 0.0, 3.24, 0.05, -0.02, "brown")
        k += 1
    h.paint(box(w0 + 5.7, 0.0, w0 + 7.2, 3.20), "trim", 0.04)
    # A small lamp on an arm and a stay, on the first dark pilaster
    arm = w0 + 10.80
    b.tube([p.map(arm, 3.14, 0.03), p.map(arm, 3.16, 0.36)], 0.011, "iron", sides=6)
    b.tube([p.map(arm, 2.98, 0.03), p.map(arm, 3.15, 0.28)], 0.008, "iron", sides=6)
    b.tube([p.map(arm, 3.17, 0.34), p.map(arm, 3.13, 0.46)], 0.055, "iron", sides=12)
    h.shop(w0 + 3.6, 2.6, 2.57, "mescita", depth=4.4)
    # The courts. The east wall of the wing between them is plain in 1940: two windows, a balcony door and the openings under them
    wing = h.s(2802.8, -3916.8)
    h.window(wing - 7.28, 4.18, 1.15, 1.66, 2, 3)
    h.window(wing - 4.20, 4.35, 0.98, 1.55, 2, 3)
    h.window(wing - 5.60, 5.10, 0.42, 0.38, 1, 1, dress=False)
    h.french(wing - 2.54, 0.98, 2.40, z=3.45)
    slab(b, p, wing - 4.15, wing - 1.30, 3.42, 0.85, 0.16, 0.04)
    rail(b, p, wing - 4.10, wing - 1.35, 3.42, 0.78)
    h.door(wing - 2.56, 0.90, 1.95)
    h.window(wing - 1.05, 1.0, 0.70, 1.15, 2, 2)
    c0 = h.s(2787.74, -3912.47)
    h.window(c0 - 4.0, 4.55, 0.95, 1.75, 2, 3)
    h.window(c0 - 6.9, 5.35, 1.40, 1.45, 3, 2)
    h.door(c0 - 3.05, 0.95, 2.6)
    for x, y, w, z, tall in ((2807.0, -3927.5, .9, 4.35, 1.5), (2812.0, -3927.8, .9, 4.35, 1.5), (2817.0, -3928.1, .9, 4.35, 1.5), (2822.5, -3927.3, .9, 4.35, 1.5), (2828.0, -3927.3, .9, 4.35, 1.5), (2834.0, -3925.0, .9, 4.35, 1.5),
                              (2807.0, -3927.5, .9, 0.9, 1.45), (2812.0, -3927.8, .9, 0.9, 1.45), (2822.5, -3927.3, .9, 0.9, 1.45)):
        h.window(h.s(x, y), z, w, tall, 2, 3, h.rnd.choice(("open", "open", "half", "closed")), mat="green")
    h.door(h.s(2817.0, -3928.1), 0.95, 2.25)
    h.pipe(e - 32.15)
    h.pipe(a + 1.12)
    h.pipe(e - 15.22, foot=3.42)
    h.plain += g((2799.6, -3922.0), (2784.6, -3918.6), (2790.6, -3927.6), (2812.0, -3931.2), (2831.0, -3931.0))
    parts = [((2782.0, -3924.41), (2791.6, -3920.23), "wall"), ((2794.6, -3933.0), (2797.0, -3923.4), "wall"), ((2820.4, -3936.0), (2820.0, -3926.6), "wall"), ((2838.0, -3932.4), (2833.8, -3925.0), "wall")]
    parts += [((x, -3936.2), (x - 0.3, -3927.0)) for x in (2802.4, 2808.0, 2812.2, 2825.2, 2830.0)] + [((2843.6, -3927.2), (2837.0, -3921.6)), ((2779.6, -3919.6), (2791.0, -3918.4)), ((2787.6, -3931.4), (2792.6, -3923.0))]
    h.finish(parts)

    # The house at the north-west corner. Today's photographs give its north front, the side street the west
    q = st.house("north-west", "ivory", 7.97, 3.72, joinery="brown", roof=7.10, seed=4)
    n0, w1 = q.s(2786.28, -3903.88), q.s(2778.4, -3915.12)
    q.french(n0 + 3.3, 1.15, 2.60, z=3.60)
    q.round(n0 + 6.4, 5.62, 0.44)
    q.french(w1 - 6.2, 1.15, 2.60, z=3.60)
    q.french(w1 - 2.7, 1.15, 2.60, z=3.60)
    q.shop(n0 + 3.5, 2.9, 2.62, "merceria", depth=4.2)
    q.shop(n0 + 7.6, 1.7, 2.62, "ghiaccio", depth=4.2)
    q.shop(w1 - 3.2, 2.9, 2.62, "tabacchi", depth=4.2)
    slab(q.b, q.path, n0 + 0.9, w1 - 0.02, 3.50, 0.92, 0.26, 0.04)
    tubes(q.b, q.path, n0 + 0.95, w1 - 0.02, 3.50, 0.86, 0.655, (0.24, 0.62, 1.0), post=1.42, ends=(True, False), first=0.0)
    q.paint(box(n0, 6.88, w1, 7.97), "ochre")
    # Its court side, 1940
    c0 = q.s(2786.15, -3905.62)
    for s, z, w, tall in ((0.80, 4.10, 0.95, 1.85), (3.23, 5.00, 0.48, 0.92), (6.15, 4.10, 0.85, 1.48), (5.62, 6.13, 0.30, 0.36)):
        q.window(c0 - s, z, w, tall, 2 if w > 0.6 else 1, 3 if w > 0.6 else 1, "open" if s > 6 else None, dress=w > 0.6)
    q.window(c0 - 3.2, 1.35, 1.20, 1.75, 2, 3)
    q.plain += g((2782.4, -3909.4))
    q.finish([((2776.0, -3909.3), (2787.4, -3908.3)), ((2781.6, -3909.0), (2782.8, -3914.4))])


def boxed(h, s0, s1, first=0.66, last=0.88, z=3.72, out=1.05, thick=0.24, past=0.06):
    """A box balcony: a plastered parapet with one slot of upright bars, on a slab of two steps. first and last bound the slot, past is how far the slab
    runs on beyond the parapet. The bars are stout, a hand and a half apart, with a collar: the street view shows five of them."""
    b, p, wide = h.b, h.path, s1 - s0
    slab(b, p, s0, s1 + past, z, out, thick, 0.10, "ochre", "screed")
    x0, x1 = s0 + wide * first, s0 + wide * last
    for q0, q1 in ((s0, x0), (x1, s1)):
        b.block(p, q0, q1, z - 0.02, z + 0.80, out - 0.05, out - 0.19, "ochre")
        b.block(p, q0 - 0.03 * (q0 == s0), q1 + 0.03 * (q1 == s1), z + 0.80, z + 0.88, out - 0.02, out - 0.22, "trim")
    for q in (s0, s1 - 0.14):
        b.block(p, q, q + 0.14, z - 0.02, z + 0.80, out - 0.19, 0.0, "ochre")
        b.block(p, q - 0.03, q + 0.17, z + 0.80, z + 0.88, out - 0.22, 0.0, "trim")
    d, m = out - 0.12, max(2, round((x1 - x0) / 0.2))
    for y, r in ((z + 0.78, 0.022), (z + 0.20, 0.014)):
        b.tube([p.map(x0, y, d), p.map(x1, y, d)], r, "iron", sides=8)
    for s in [x0 + (x1 - x0) * k / m for k in range(1, m)]:
        b.tube([p.map(s, z, d), p.map(s, z + 0.78, d)], 0.016, "iron", sides=8)
        b.tube([p.map(s, z + 0.585, d), p.map(s, z + 0.655, d)], 0.027, "iron", sides=8)


def corner(st):
    """The house at the east end, seen on the postcard from the sea and on the street view from Via Querini."""
    h = st.house("corner", "ivory", 8.25, 3.80, joinery="brown", roof=7.40, seed=5)
    a, n = h.s(2847.0, -3918.09), h.s(2849.88, -3904.97)
    p = h.path
    # East front, from the postcard: six windows between pale piers, two box balconies and a cafe below
    base, head = 4.72, 6.45
    for k in range(6):
        c = a + 0.86 + 2.24 * k
        if k in (1, 4):
            h.window(c, 3.80, 1.02, head - 3.80, 2, 4, sill=False)
            boxed(h, c - 1.05, c + 1.05)
        else:
            h.window(c, base, 1.02, head - base, 2, 3, sill=False)
    h.paint(box(a + 0.10, base, n, head + 0.12), "trim", 0.03)
    h.b.block(p, a + 0.06, n, base - 0.10, base, 0.09, -0.02, "trim")
    h.b.block(p, a + 0.06, n, head + 0.12, head + 0.20, 0.08, -0.02, "trim")
    for c, w in ((1.15, 1.01), (4.85, 1.28), (7.46, 0.90)):
        h.window(a + c, 0.9, w, 1.72, 2, 3, mat="brown")
    h.door(a + 3.16, 1.15, 2.56)
    for c, w, side in ((9.57, 1.60, 1), (11.80, 1.50, -1)):
        h.shop(a + c, w, 2.56, "mescita", mat="brown", depth=4.6, door=side)
    h.b.block(p, a + 6.90, a + 12.75, 2.76, 3.08, 0.06, -0.02, "plate")
    lettering("CAFFÈ", p, a + 9.7, 2.92, 0.22, "ink", st.group, st.mats, 0.064, spread=1.5)
    # North front, read off both street photographs, which agree to a hand's width. The tall window comes first, with its sill on the dado, then the door
    h.window(n + 6.91, 0.79, 1.08, 2.01, 2, 3)
    h.door(n + 8.93, 1.45, 2.72, over=0.62)
    for s, z, w, tall in ((10.8, 1.99, .68, .85), (12.96, 1.99, .70, .85), (10.86, 5.70, .72, .85), (12.96, 5.69, .68, .85)):
        h.window(n + s, z, w, tall, 2, 2, "closed", mat="louvre", dress=False)
    h.window(n + 6.62, base, 1.02, head - base, 2, 3, sill=False)
    h.french(n + 8.70, 1.05, head - 3.80)
    h.paint(box(n, base, n + 10.05, head + 0.12), "trim", 0.03)
    h.b.block(p, n, n + 5.7, base - 0.10, base, 0.09, -0.02, "trim")
    h.b.block(p, n, n + 10.05, head + 0.12, head + 0.20, 0.08, -0.02, "trim")
    boxed(h, n + 7.87, n + 9.44, 0.09, 0.70, out=0.92, thick=0.18, past=0.18)
    # Colours: one strong tone all over, the same as the seafront's piers on the postcard, with white in the window band. The stair bay beside the
    # balcony is light from top to bottom, with a raised edge, and a dark upright ends the front
    b0, b1 = n + 10.17, n + 13.50
    plinth = 0.70
    h.paint(box(0.0, plinth, a, 8.25), "ochre")
    band = [box(a, 3.10, n, base - 0.10), box(a, head + 0.20, n, 8.25), box(n, plinth, b0, base - 0.10), box(n, head + 0.20, b0, 8.25), box(n + 10.05, base - 0.10, b0, head + 0.20), box(b1, plinth, p.length, 8.25)]
    for q in band:
        h.paint(q, "ochre")
    h.b.block(p, b0 - 0.06, b0, 0.75, 8.25, 0.035, -0.02, "trim")
    h.b.block(p, b0, b1, 1.28, 1.36, 0.05, -0.02, "trim")
    h.b.block(p, b0, b1, 7.62, 7.70, 0.05, -0.02, "trim")
    # West and south sides
    for x, y in ((2837.1, -3903.6), (2838.4, -3910.4)):
        h.window(h.s(x, y), 4.65, 0.95, 1.6, 2, 3, "open")
        h.window(h.s(x, y), 1.0, 0.95, 1.5, 2, 3, "half")
    h.door(h.s(2838.9, -3913.0), 0.95, 2.4)
    h.pipe(a + 0.12)
    h.plain += g((2841.0, -3909.0), (2845.0, -3913.0))
    h.finish([((2837.6, -3909.2), (2849.4, -3911.6)), ((2843.6, -3910.4), (2844.9, -3902.6)), ((2842.6, -3917.6), (2843.4, -3910.0))])


def rows(st):
    """The two low rows under their canopies, facing each other across Via Querini."""
    n = st.house("row-north", "ivory", 3.90, 9.9, joinery="brown", roof=3.67, cap=0.08, seed=8, storeys=1)
    names = [("MESCITA", "mescita"), ("CALZOLAIO", "calzolaio"), ("FRUTTA E VERDURA", "frutta"), ("SALSAMENTERIA", "salsamenteria"), ("MERCERIA", "merceria"), ("EMPORIO", "emporio"), ("", "emporio"), ("TABACCHI E SALI", "tabacchi"), ("PANIFICIO", "panificio"), ("", "panificio")]
    for k, (word, trade) in enumerate(names):
        n.shop(n.s(2832.85 - 4.87 * k, -3891.4 if k == 9 else -3889.0), 2.75, 2.80, trade, sign=word or None, plate=(2.90, 0.27), depth=4.0, blind=(0.0, 0.55, 0.0, 0.0, 0.62, 0.0, 0.5, 0.0, 0.35, 0.6)[k], door=-1, mat=("brown", "green", "brown", "white", "brown", "green", "green", "brown", "white", "white")[k], deep=-0.26)
    sweep(n, 0.02, n.s(2836.65, -3890.45) - 0.02, N_EDGE, z=3.83, tip=(2.4, 0), square=(None, (0, 1)))
    n.b.slab(orient(Polygon(g(*bend(N_SHOP, 0.9), *bend(N_STRIP[::-1], 0.9)))), 3.67, 3.82, "screed", "trim")
    for x in (2832.0, 2827.0, 2822.4, 2817.2, 2812.4, 2807.0, 2801.6, 2796.0, 2791.0):
        s = n.s(x, -3884.0)
        n.door(s, 0.85, 2.15) if int(x) % 2 else n.window(s, 1.35, 0.7, 0.8, 2, 2, mat="green", dress=False)
    n.finish([((x, -3893.5), (2817.5 + (x - 2817.5) * 1.11, -3880.0)) for x in (2830.4, 2825.5, 2820.7, 2815.8, 2810.9, 2806.1, 2801.2, 2796.3, 2791.5)])

    s_ = st.house("row-south", "ivory", 3.87, 9.9, joinery="brown", roof=3.80, cap=0.08, seed=9, storeys=1)
    a, z = s_.s(2832.45, -3900.38), s_.s(2797.20, -3901.13)
    trades = [("SARTORIA", "sartoria"), ("MODISTA", "modista"), ("BARBIERE", "barbiere"), ("ACQUA E GHIACCIO", "ghiaccio"), ("DROGHERIA", "drogheria"), ("LATTERIA", "latteria"), ("ABBIGLIAMENTO", "abbigliamento")]
    # The first two shops stand on both street photographs: 3.25 m wide, 5.07 m apart. Seven of them fill the front to the metre
    pitch = 5.07
    for k, (word, trade) in enumerate(trades):
        s_.shop(a + 2.455 + pitch * k, 3.25, 2.85, trade, sign=word, plate=(2.90, 0.27), depth=4.8, blind=(0, 0, 0.0, 0.3, 0, 0.45, 0)[k], door=1, mat=("green", "white", "white", "brown", "brown", "green", "brown")[k], deep=-0.26)
    sweep(s_, a + 0.02, z - 0.02, S_EDGE, z=3.96, tip=(0, 0.8), square=((0, 1), None))
    # The flat end towards the taller house, under a dark cap that runs on to the tip of the canopy
    w = s_.s(2832.3, -3907.65)
    s_.b.block(s_.path, w + 0.02, s_.path.length if a < 1 else a, 3.86, 3.96, 0.05, -0.02, "brown")
    cap = Path.poly(g((2832.46, -3900.40), (2832.46, -3898.47)))
    s_.b.block(cap, 0, cap.length, 3.86, 3.965, 0.04, -0.02, "brown")
    s_.b.slab(orient(Polygon(g(*bend(S_SHOP, 0.9), *bend(S_STRIP[::-1], 0.9)))), 3.80, 3.955, "screed", "trim")
    for x in (2799.8, 2804.4, 2809.0, 2814.0, 2819.0, 2824.0, 2829.0):
        s = s_.s(x, -3907.6)
        s_.door(s, 0.85, 2.15) if int(x) % 2 else s_.window(s, 1.35, 0.7, 0.8, 2, 2, mat="green", dress=False)
    s_.finish([((x, -3909.8), (x, -3899.6)) for x in (2826.5, 2821.6, 2816.6, 2811.7, 2806.8, 2801.9)])


def east(st):
    """Centre block, east range: ochre front with balconies and awnings, white upright, round corner, and the wing behind it."""
    h = st.house("east", "ochre", 8.07, 3.85, joinery="green", roof=6.80, seed=12)
    a, c0, w1 = h.s(2852.3, -3894.45), h.s(2858.35, -3872.08), h.s(2839.1, -3890.72)
    p, b = h.path, h.b
    bars = (0.37, 0.685, 1.0)
    # The front, station by station from the south corner: a tall blind panel, balcony doors and windows, three balconies. The first goes round the corner
    b.panel(p, box(a + 0.96, 3.86, a + 1.97, 7.10), 0.03, -0.01, "brown", "brown", "brown", "brown")
    h.french(a + 7.49, 1.08, 2.45, "closed")
    h.window(a + 10.46, 4.66, 0.93, 1.75, 2, 3, "closed")
    h.french(a + 13.46, 1.92, 2.50, None)
    h.window(a + 16.46, 4.27, 1.48, 2.08, 3, 3)
    h.french(a + 19.36, 1.23, 2.55, "half")
    # Both street photographs show the first one from below: underside 3.46 m up, the edge upright and 0.52 m high, the far end cut aslant. The older one
    # shows its rail too: posts 0.125 m in from the edge, bars 0.256 m apart. The third bar lies above the picture
    u, v = Vector(p.map(a - 1.0, 0, 0)) - Vector(p.map(a - 2.0, 0, 0)), Vector(p.map(a - 1.0, 0, 1.0)) - Vector(p.map(a - 1.0, 0, 0))
    far = tuple(-0.42 * u - 0.88 * v)[:2]
    for s0, s1, out in ((a - 2.535, a + 8.6, 1.085), (a + 12.1, a + 15.1, 0.95), (a + 18.2, a + 20.9, 0.95)):
        loft(b, p, s0, s1, lambda s, out=out: [(-0.05, 3.455), (out, 3.455), (out, 3.97), (out - 0.10, 3.97), (out - 0.10, 3.88), (-0.05, 3.88)], lambda i: "screed" if i == 4 else "trim", square=(far if s0 < a else None, None))
        first = s0 + 0.60 if s0 < a else s0 + 0.10
        tubes(b, p, first, s1 - 0.10, 3.88, out - 0.125, 0.81, bars, ends=(s0 > a, True))
        for t in bars if s0 < a else ():
            b.tube([p.map(first, 3.88 + 0.81 * t, out - 0.125), p.map(first - (out - 0.145) * 0.477, 3.88 + 0.81 * t, 0.02)], 0.017 if t == 1 else 0.013, "enamel", sides=8)
    # Ground floor: the awnings as the air photograph shows them, two lengths over the first two shops, a gap, and three over the next two
    for s0, s1 in ((0.90, 5.43), (5.61, 10.03), (10.66, 12.10), (12.37, 14.89), (15.24, 16.50)):
        awning(b, p, a + (s0 + s1) / 2, s1 - s0, 2.62, 1.50, 0.80, h.rnd)
    for s0, s1, t, m in ((1.15, 4.90, "tabacchi", "green"), (5.80, 9.50, "mescita", "brown"), (10.75, 13.40, "profumi", "white"), (14.10, 16.35, "modista", "brown")):
        h.shop(a + (s0 + s1) / 2, s1 - s0, 2.60, t, mat=m, depth=5.0)
    h.window(a + 17.42, 0.64, 0.53, 0.96, 1, 2, dress=False)
    h.door(a + 19.50, 1.70, 2.30)
    h.window(a + 21.58, 0.74, 0.89, 1.60, 2, 3)
    # The round corner: a white upright, a window, two tall doors, a balcony that grows out of the upright and ends in a rounded tip
    c1 = h.s(2849.0, -3860.47)
    tip = c0 + 14.2
    h.paint(box(c0 - 0.20, 0, c0 + 1.16, 8.07), "trim", 0.05)
    h.paint(box(c0 + 1.16, 0, c1 + 0.6, 8.07), "sand")
    b.block(p, c0 + 1.16, c1 + 0.6, 7.10, 7.19, 0.05, -0.02, "trim")
    b.block(p, c0 + 1.16, c1 + 0.6, 7.62, 7.70, 0.05, -0.02, "trim")
    h.window(c0 + 3.01, 4.72, 1.00, 1.76, 2, 3)
    for s in (8.22, 10.15):
        h.french(c0 + s, 0.95, 2.55)
    h.window(c0 + 5.7, 4.72, 1.00, 1.70, 2, 3)
    h.french(c0 + 13.0, 1.00, 2.55)
    h.shop(c0 + 3.02, 3.55, 2.65, "drogheria", depth=5.0, mat="green")
    h.shop(c0 + 6.70, 2.70, 2.65, "salsamenteria", depth=3.0, mat="green")
    h.shop(c0 + 9.70, 2.10, 2.65, "salsamenteria", depth=3.6, mat="green")
    awning(b, p, c0 + 6.70, 3.2, 2.66, 1.40, 0.90, h.rnd)
    out = lambda s: max(0.03, 0.93 * min(1.0, (s - c0 - 1.16) / 12.4)) * sqrt(max(0.05, 1 - max(0.0, 1 - (tip - s) / 0.75) ** 2))
    loft(b, p, c0 + 1.18, tip, lambda s: [(-0.05, 3.30), (out(s) - 0.02, 3.33), (out(s), 3.36), (out(s), 3.72), (-0.05, 3.76)], lambda i: "screed" if i == 3 else "trim", each=0.3)
    line = [p.map(s, 3.74 + 0.90, out(s) - 0.05) for s in p.cuts(c0 + 6.8, tip - 0.5, 0.5)]
    for z in bars:
        b.tube([tuple(Vector(q) - Vector((0, 0, 0.90 * (1 - z)))) for q in [p.map(c0 + 6.8, 4.64, 0.02), *line, p.map(tip - 0.5, 4.64, 0.02)]], 0.014, "enamel", sides=8)
    for q in line[::3]:
        b.tube([(q[0], q[1], 3.70), tuple(q)], 0.015, "enamel", sides=8)
    # South end, beside the court gate. Under the balcony the ground floor stands 0.20 m further out than the wall above: both street photographs give its corner
    # there to 2 cm, and the sign lies flat on the front at that corner. How far the thicker wall runs west is inferred
    base, foot = 0.20, Path.poly([tuple(p.map(s, 0, 0))[:2] for s in (a - 4.6, a - 0.0001)])
    door = box(4.6 - 1.605, -1, 4.6 - 0.655, 2.60)
    b.panel(foot, box(0, -0.35, foot.length, 3.455).difference(door), base, -0.02, "ivory", "ivory", "ivory", "ochre")
    # Its plinth stands 0.085 m further out: grey, 0.755 m high, with a pale margin 0.06 m deep along the top and 0.075 m wide down the corner
    for z0, z1, mat in ((-0.35, 0.695, "grey"), (0.695, 0.755, "trim")):
        b.panel(foot, box(0, z0, foot.length, z1).difference(door), base + 0.085, base - 0.004, mat, mat, mat, "trim")
        h.paint(box(a + 1.15, max(z0, 0), c0, z1), mat, 0.02)
    h.window(a - 1.09, 3.90, 1.27, 3.25, 2, 4, sill=False)
    h.door(a - 1.13, 0.95, 2.60)
    h.paint(box(w1, 0, a, 8.07), "ivory")
    h.paint(box(w1, 0, a, 0.755), "grey", 0.02)
    end, on = Vector(p.map(a + 0.001, 0, 0))[:2], Vector(p.map(a + 1.149, 0, 0))[:2]
    face = Path.poly([tuple(e - 0.40 * (o - e) for e, o in zip(end, on)), tuple(on)])                      # the line of the front, run on over the thicker ground floor
    at = face.length - hypot(on[0] - end[0], on[1] - end[1])
    b.panel(face, box(at - 0.21, 0, face.length, 0.695), 0.02, -0.01, "grey", "grey", "grey", "grey")
    b.panel(face, box(at - 0.285, -0.35, face.length, 0.755).difference(box(at - 0.21, -1, face.length + 1, 0.695)), 0.02, -0.01, "trim", "trim", "trim", "trim")
    b.block(face, at - 0.206, at - 0.002, 1.575, 2.825, 0.035, -0.01, "blade")
    lettering("CASTORI", face, at - 0.122, 2.660, 0.155, "plate", st.group, st.mats, 0.036, upright=True, pitch=0.1647, wide=1.7)
    # North front and court side
    for x in (2836.2, 2839.4, 2842.4, 2845.4):
        s = h.s(x, -3861.2)
        h.window(s, 4.72, 1.05, 1.7, 2, 3, h.rnd.choice(("open", "half", "open"))) if x != 2842.4 else h.french(s, 1.1, 2.5, "open", balcony=2.2)
    for x, t in ((2836.6, "latteria"), (2839.8, None), (2843.0, "sartoria"), (2846.6, "barbiere")):
        s = h.s(x, -3861.0)
        h.shop(s, 2.4, 2.65, t, depth=4.4) if t else h.door(s, 1.15, 2.6)
    for x, y in ((2836.9, -3867.4), (2840.4, -3867.2), (2844.4, -3867.0), (2851.2, -3873.4), (2849.2, -3878.5), (2847.0, -3885.6)):
        h.window(h.s(x, y), 4.72, 0.95, 1.6, 2, 3, h.rnd.choice(("open", "closed", "half")))
        h.window(h.s(x, y), 1.0, 0.95, 1.5, 2, 3, h.rnd.choice(("open", "closed", "half")))
    h.paint(box(c1 + 0.6, 0, h.path.length, 8.07), "ivory")
    h.paint(box(0, 0, w1, 8.07), "ivory")
    h.pipe(c0 - 0.35)
    h.plain += g((2848.4, -3888.0), (2853.4, -3876.0), (2842.0, -3864.2))
    # Nine steps in the roof itself, between the wing behind and the street wall, whose parapet stops for them
    low, n = 6.80, 9
    h.low = (0.02, h.s(2843.1, -3891.85), low)
    step = lambda u, v: (2839.1 + 0.9623 * u + 0.2720 * v, -3890.72 - 0.2720 * u + 0.9623 * v)
    space = Polygon(g((2839.12, -3890.71), (2846.0, -3892.65), (2846.0, -3890.22), (2837.92, -3888.13)))
    for k in range(n):
        u0, u1 = 3.25 - 0.32 * (k + 1) if k < n - 1 else -2.0, 3.25 - 0.32 * k
        b.slab(orient(Polygon(g(step(u0, -1), step(u1, -1), step(u1, 4), step(u0, 4))).intersection(space)), low - 0.05, low + 0.165 * (k + 1), "screed", "trim")
    h.finish([((2849.0, -3879.0), (2856.6, -3880.8), "wall"), ((2846.6, -3885.6), (2855.2, -3887.8)), ((2850.4, -3875.2), (2857.8, -3876.9)), ((2851.6, -3872.0), (2859.0, -3872.1), "wall"), ((2851.4, -3868.0), (2857.4, -3864.2)), ((2846.4, -3860.2), (2846.8, -3867.6)), ((2840.6, -3860.6), (2841.0, -3867.8)), ((2845.6, -3888.0), (2844.8, -3893.0))])

    q = st.house("stair-house", "ivory", 7.82, 3.85, joinery="green", roof=7.76, seed=13, cap=0.08)
    e0, w0 = q.s(2842.8, -3889.4), q.s(2839.8, -3881.3)
    q.window(e0 + 2.3, 4.55, 0.95, 1.5, 2, 3)
    q.door(e0 + 5.4, 0.9, 2.2)
    for s in (1.7, 5.2):
        q.window(w0 + s, 4.55, 0.95, 1.5, 2, 3, "open")
    q.window(w0 + 1.7, 1.0, 0.95, 1.4, 2, 3)
    q.door(w0 + 5.2, 0.95, 2.25)
    q.finish()


def west(st):
    """Centre block, west range and the terrace on the north street."""
    h = st.house("west", "ivory", 8.42, 4.15, joinery="green", roof=7.60, seed=15)
    a, c = h.s(2774.75, -3895.97), h.s(2782.3, -3893.75)
    p, b = h.path, h.b
    # South front, from the street view: three dark lines under the coping, three windows, two shops, and a balcony that goes round the corner
    for s, w in ((1.40, 0.95), (3.82, 0.75), (6.34, 1.40)):
        h.window(a + s, 5.0, w, 1.88, 3 if w > 1.2 else 2, 3)
    for y in (7.07, 7.72, 8.35):
        b.block(p, a, c, y, y + 0.07, 0.035, -0.02, "brown")
    for s, w, trade in ((1.56, 1.50, "tabacchi"), (6.26, 1.57, "calzolaio")):
        h.shop(a + s, w, 2.88, trade, mat="green", depth=4.0)
    slab(b, p, p.length - 3.0, p.length - 0.02, 4.40, 0.9, 0.22, 0.05)
    slab(b, p, a, a + 2.4, 4.40, 0.9, 0.22, 0.05)
    tubes(b, p, p.length - 2.95, p.length - 0.02, 4.40, 0.83, 0.90, (0.35, 0.68, 1.0), mat="green", ends=(True, False))
    tubes(b, p, a, a + 2.35, 4.40, 0.83, 0.90, (0.35, 0.68, 1.0), mat="green", ends=(False, True))
    # Its side towards the row and the court
    h.door(c + 0.94, 0.74, 2.40)
    h.window(c + 7.93, 4.95, 1.00, 1.60, 2, 3, "open")
    for s, z, w, tall in ((10.42, 5.65, 0.65, 1.10), (11.68, 5.00, 0.80, 1.62), (13.42, 4.85, 0.70, 1.80), (15.66, 5.00, 0.80, 1.70)):
        h.window(c + s, z, w, tall, 2, 3)
    for s, z, w, tall in ((11.68, 1.36, 0.80, 1.04), (13.19, 0.95, 0.90, 1.41), (15.32, 1.02, 0.80, 0.95)):
        h.window(c + s, z, w, tall, 2, 3)
    h.window(c + 4.75, 1.20, 1.10, 1.10, 2, 2)
    h.pipe(c + 9.40)
    # West front on the cross street, not photographed
    side = [(2766.55, -3870.9), (2767.32, -3873.95), (2768.7, -3878.9), (2770.18, -3882.53), (2771.79, -3888.54), (2773.33, -3893.31), (2774.75, -3895.97)]
    s0, s1 = h.s(*side[0]), h.s(*side[-1]) or p.length
    s1 = p.length if s1 < s0 else s1
    for k in range(8):
        s = s0 + 1.2 + (s1 - s0 - 4.9) * k / 7
        h.french(s, 1.1, 2.6, "open", z=4.15, balcony=2.2) if k in (2, 5) else h.window(s, 5.0, 1.05, 1.88, 2, 3, h.rnd.choice(("open", "open", "half", "closed")))
    h.french(s1 - 1.5, 1.1, 2.5, None, z=4.38)
    for k, t in enumerate(("emporio", None, "ghiaccio", "merceria", None, "abbigliamento")):
        s = s0 + 2.0 + (s1 - s0 - 4.2) * k / 5
        h.shop(s, 2.6, 2.88, t, depth=4.6) if t else h.door(s, 1.15, 2.7)
    h.window(h.s(2773.4, -3867.0), 5.0, 1.05, 1.88, 2, 3, "open")
    h.door(h.s(2773.4, -3867.0), 1.15, 2.7)
    h.plain += g((2775.6, -3888.0), (2772.8, -3876.0))
    h.finish([((2770.0, -3885.6), (2781.0, -3885.6)), ((2768.0, -3877.8), (2779.4, -3877.8), "wall"), ((2766.0, -3871.6), (2777.4, -3871.6))])

    w = st.house("wing", "ivory", 7.52, 4.10, joinery="green", roof=7.10, seed=16)
    w.window(w.s(2788.0, -3875.0), 4.20, 0.80, 1.36, 2, 3)
    w.door(w.s(2785.6, -3877.0), 0.9, 2.3)
    w.finish()

    t = st.house("terrace", "sand", 8.07, 3.95, joinery="green", roof=7.20, seed=17)
    fronts = [(2775.9, 2789.9, "cream"), (2789.9, 2803.2, "ivory"), (2803.2, 2817.9, "ochre"), (2817.9, 2834.6, "cream")]
    y = lambda x: -3865.27 + (x - 2775.62) * (3.62 / 59.03)
    for k, (x0, x1, tone) in enumerate(fronts):
        s1, s0 = t.s(x0, y(x0)), t.s(x1, y(x1))
        t.paint(box(s0, 0, s1, 8.07), tone)
        t.paint(box(s0, 0, s1, 0.75), "grey", 0.02)
        n = round((x1 - x0) / 3.2)
        for j in range(n):
            s = s0 + (s1 - s0) * (j + 0.5) / n
            if j == n // 2:
                t.french(s, 1.1, 2.5, "open", balcony=2.0, out=0.85)
            else:
                t.window(s, 4.72, 1.0, 1.7, 2, 3, t.rnd.choice(("open", "open", "half", "closed")))
            if j == (k % n):
                t.door(s, 1.15, 2.6)
            elif j == n - 1 and k in (0, 1, 3):
                t.shop(s, 2.5, 2.65, ("drogheria", "panificio", "", "calzolaio")[k], depth=4.4)
            else:
                t.window(s, 1.10, 1.0, 1.55, 2, 3, t.rnd.choice(("open", "half", None)))
        t.pipe(s0 + 0.12)
    for x, yy in ((2791.0, -3873.3), (2795.5, -3873.1), (2800.0, -3872.9), (2807.5, -3869.4), (2813.8, -3869.1), (2822.0, -3870.4), (2826.4, -3870.0), (2830.6, -3869.6)):
        t.window(t.s(x, yy), 4.72, 0.9, 1.5, 2, 3, t.rnd.choice(("open", "closed", "half")))
        t.window(t.s(x, yy), 1.1, 0.9, 1.4, 2, 3, t.rnd.choice(("open", "closed", "half")))
    t.plain += g((2783.0, -3868.6), (2796.0, -3868.0), (2809.0, -3866.0), (2814.4, -3865.8), (2826.0, -3865.8))
    t.finish([((x, -3874.6), (x, -3861.0), "wall") for x in (2789.9, 2803.4, 2818.3)] + [((2783.4, -3874), (2783.2, -3862)), ((2796.4, -3874), (2796.2, -3862)), ((2811.0, -3870), (2811.0, -3861)), ((2826.4, -3871), (2826.2, -3861))])


def island(st):
    """The block to the north, measured on the air photograph of 1940: a white house with a rounded recess in its court side, a low shop with a terrace on it,
    a taller house whose back wing leaves a narrow court, and the angled corner building with a rounded stair-head on its roof."""
    h = st.house("island-west", "ivory", 8.38, 4.05, joinery="green", roof=8.05, seed=21)
    a = h.s(2780.92, -3853.90)
    h.french(a + 1.95, 0.85, 2.40, z=4.08)
    h.window(a + 2.98, 5.20, 1.20, 1.28, 2, 2)
    h.window(a + 5.95, 5.95, 0.60, 0.80, 1, 1, dress=False)
    h.window(a + 2.60, 1.00, 1.50, 1.25, 2, 2)
    h.window(a + 6.20, 1.45, 0.65, 0.68, 1, 1, dress=False)
    h.french(h.s(2789.75, -3847.15), 1.48, 2.66, z=4.08)                                                     # out on to the terrace over the shops
    c = h.s(2785.70, -3842.60)
    for z in (1.92, 6.17):
        h.round(c + 1.27, z, 0.33)
    h.window(c + 4.60, 4.65, 1.10, 1.90, 2, 3)
    h.door(c + 3.15, 1.05, 2.40)
    h.window(c + 4.66, 0.50, 1.02, 2.00, 2, 3)
    r = h.s(2781.77, -3844.12)
    h.window(r, 5.24, 0.62, 1.10, 1, 2, dress=False)
    slab(h.b, h.path, r - 0.45, r + 0.75, 6.44, 0.30, 0.08, 0.02, top="trim")
    h.door(h.s(2783.05, -3843.03), 1.05, 2.05)
    for x, y in ((2775.0, -3837.43), (2780.0, -3837.03)):                                                   # the sides that no photograph shows: inferred
        h.window(h.s(x, y), 5.0, 1.0, 1.55, 2, 3)
        h.window(h.s(x, y), 1.0, 1.0, 1.55, 2, 3)
    for y in (-3841.0, -3846.0):
        w = h.s(2772.2 - 0.2408 * (y + 3837.65), y)
        h.window(w, 5.0, 1.0, 1.55, 2, 3)
        h.window(w, 1.0, 1.0, 1.55, 2, 3)
    h.finish([((2776.9, -3846.6), (2790.5, -3846.95)), ((2780.6, -3843.2), (2779.0, -3837.2)), ((2784.6, -3847.0), (2784.6, -3853.8))])

    k = st.house("island-link", "ivory", 4.95, 9.9, joinery="brown", roof=4.03, seed=22, storeys=1)
    a = k.s(2790.02, -3853.29)
    k.shop(a + 1.95, 2.5, 2.60, "calzolaio", depth=5.0, mat="green")
    k.shop(a + 8.80, 5.2, 3.20, "frutta", depth=5.0, mat="green")
    k.finish([((2796.1, -3853.5), (2795.8, -3845.4))])

    e = st.house("island-east", "ivory", 9.24, 4.70, joinery="green", roof=8.80, seed=23)
    a = e.s(2808.95, -3852.85)
    for s, w in ((0.98, 1.45), (4.80, 1.25), (8.65, 1.25)):
        e.window(a + s, 5.85, w, 1.68, 2, 3)
    e.door(a + 1.52, 0.90, 2.95)
    e.shop(a + 4.60, 3.5, 3.05, "latteria", depth=5.0)
    e.shop(a + 8.65, 2.7, 3.05, "sartoria", depth=5.0)
    for z, tall in ((5.06, 3.20), (1.10, 2.40)):
        e.window(a + 11.28, z, 0.42, tall, 1, 4, dress=False)
    loft(e.b, e.path, a + 1.0, a + 10.05, lambda s: [(-0.05, 4.02), (0.62, 4.02), (0.62, 4.16), (-0.05, 4.20)], lambda i: "screed" if i == 2 else "trim")
    n = e.s(2803.25, -3843.90)
    for d, z in ((1.15, 7.50), (4.60, 7.72), (7.75, 7.72)):
        e.window(n + d, z, 1.10, 0.76, 2, 1, dress=False)
    for x, y in ((2805.3, -3837.80), (2811.4, -3836.90), (2802.5, -3840.70)):                               # inferred, like those of the house to the west
        e.window(e.s(x, y), 5.7, 0.95, 1.6, 2, 3)
        e.window(e.s(x, y), 1.0, 0.95, 1.5, 2, 3)
    q = Path.poly(g((2813.05, -3844.2), (2815.35, -3844.1), (2814.95, -3839.10)))                          # the back wing's parapet, above the roof of the front house
    e.b.wall(q, 0.26, 8.75, 9.24, [], "ivory", cap="trim")
    coping(e.b, q, 0.26, 9.24, "trim", 0.03, 0.124)
    e.finish([((2815.05, -3838.0), (2815.35, -3851.9)), ((2808.2, -3847.2), (2820.4, -3846.3)), ((2808.6, -3843.6), (2807.4, -3837.4))])

    x = st.house("island-annexe", "ivory", 7.98, 4.10, joinery="green", roof=7.50, seed=25)
    a = x.s(2830.6, -3851.08)
    x.window(a + 0.72, 4.80, 0.95, 1.65, 2, 3, dress=False)
    x.window(a + 0.78, 2.25, 0.72, 1.10, 1, 2, dress=False)
    x.finish()

    t = st.house("island-turret", "ivory", 7.98, 4.10, joinery="green", roof=7.50, seed=24)
    a, b, c = t.s(2833.95, -3850.62), t.s(2845.55, -3849.78), t.s(2851.3, -3841.75)
    for s, z, w, tall in ((a + 2.55, 4.78, 2.10, 1.66), (a + 8.60, 4.70, 2.75, 1.74), (b + 2.30, 4.88, 1.15, 1.58), (b + 7.10, 4.88, 1.20, 1.58), (c + 3.70, 4.75, 3.25, 1.62), (c + 9.80, 4.45, 2.75, 1.62)):
        t.window(s, z, w, tall, 2 if w < 1.6 else 3 if w < 2.6 else 4, 2)
    for s in (b + 1.24, b + 8.17):                                                                          # the doors beside the windows, out on to the canopy
        t.french(s, 0.82, 2.33, z=4.13)
    # The canopy, a thin slab that starts and ends in a curve round the two corners. Its edge is read point by point on the photograph
    rim = bend([(2843.2, -3849.80), (2843.4, -3850.35), (2844.0, -3850.82), (2844.9, -3851.10), (2845.8, -3851.15), (2846.5, -3850.88), (2847.1, -3850.30), (2847.6, -3849.55)], 0.25) \
        + bend([(2851.05, -3844.50), (2851.65, -3843.60), (2852.15, -3842.80), (2852.5, -3842.15), (2852.62, -3841.50), (2852.4, -3840.80), (2851.9, -3840.35), (2850.9, -3840.30)], 0.25)
    t.b.slab(orient(Polygon(g(*rim, (2848.0, -3842.0), (2843.6, -3847.0))).difference(t.shape.buffer(-0.05, join_style=2))), 3.44, 3.60, "screed", "trim", "trim")
    for s, w, head, trade, room in ((a + 2.80, 2.5, 2.60, "drogheria", 2.8), (a + 9.0, 3.4, 2.75, None, 4.6), (b + 1.93, 2.1, 2.75, "salsamenteria", 4.6), (b + 4.75, 2.1, 2.75, "tabacchi", 4.6),
                                    (b + 7.72, 2.1, 2.75, None, 4.6), (c + 3.85, 3.3, 2.58, "emporio", 4.6), (c + 9.98, 2.9, 2.55, "merceria", 4.6)):
        t.shop(s, w, head, trade, depth=room, mat="green")
    for x, y in ((2841.4, -3832.05), (2839.0, -3836.78), (2835.0, -3846.6)):                                # inferred
        t.window(t.s(x, y), 4.8, 1.0, 1.6, 2, 3)
        t.window(t.s(x, y), 1.0, 1.0, 1.6, 2, 3)
    rear = [(2843.1, -3842.00), (2843.42, -3840.90), (2843.2, -3839.70), (2842.4, -3838.70)]
    head = Polygon(g((2836.4, -3842.95), (2840.9, -3843.55), *bend([(2841.85, -3843.42), (2842.6, -3842.90), *rear], 0.3), (2841.2, -3838.50), (2840.5, -3839.75), (2836.8, -3841.20)))
    lid = Polygon(g((2836.2, -3843.40), (2840.3, -3844.20), *bend([(2841.6, -3843.98), (2842.45, -3843.35), *rear], 0.3), (2841.2, -3838.50), (2840.5, -3839.75), (2836.8, -3841.20)))
    line = Path.poly(list(head.exterior.coords)[:-1], closed=True)
    d = min((k * 0.05 for k in range(int(line.length / 0.05))), key=lambda s: (Vector(tuple(line.map(s, 0, 0))[:2]) - Vector(g((2842.93, -3842.3))[0])).length)
    t.b.wall(line, 0.2, 7.40, 9.40, [box(d - 0.42, 7.5, d + 0.42, 9.25)], "ivory", "inside", "trim", "trim")
    t.b.panel(line, box(d - 0.42, 7.5, d + 0.42, 9.25), -0.12, -0.17, "green", "green", "green", "green")
    t.b.slab(orient(lid.buffer(0.06, join_style=2)), 9.40, 9.52, "roof", "trim", "trim")
    t.finish([((2839.17, -3850.3), (2838.9, -3841.0)), ((2845.2, -3849.4), (2841.72, -3839.39)), ((2851.0, -3841.4), (2841.32, -3839.38)), ((2847.6, -3835.6), (2841.35, -3836.98))])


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
    line = [(2835.6, -3879.75), (2833.4, -3879.42), (2831.0, -3879.15), (2828.8, -3878.98), (2826.5, -3878.80), (2824.0, -3878.60), (2821.6, -3878.43), (2819.2, -3878.30), (2816.8, -3878.22),
        (2813.1, -3878.32), (2809.0, -3878.62), (2806.0, -3878.98), (2802.0, -3879.45), (2796.8, -3879.96), (2789.3, -3881.64)]
    wall(line, 2.35)
    # The last yard runs behind the stair-house, where the photograph does not reach: the wall that closes it is inferred
    for x0, y0, x1, y1 in ((2837.1, -3885.7, 2835.5, -3879.9), (2826.3, -3883.5, 2826.6, -3878.9), (2821.1, -3883.2, 2821.2, -3878.5), (2815.8, -3883.2, 2815.6, -3878.4), (2811.1, -3883.5, 2810.4, -3878.6), (2805.4, -3884.0, 2805.2, -3879.2), (2799.4, -3885.0, 2799.6, -3879.9), (2794.4, -3886.2, 2794.0, -3880.8)):
        wall([(x0, y0), (x1, y1)], 2.1, cap=False)
    for q, high in (([(2789.3, -3881.64), (2788.0, -3877.0)], 2.2), ([(2786.0, -3888.2), (2781.2, -3889.0)], 2.2)):
        wall(q, high)
    # Paths of cement across the gardens of the court, from the yards to the back doors
    for q in ([(2795.6, -3873.2), (2797.0, -3873.1), (2796.6, -3879.7), (2795.0, -3879.9)], [(2804.6, -3872.6), (2806.2, -3869.6), (2807.4, -3869.6), (2806.4, -3878.7), (2805.0, -3878.9)], [(2818.4, -3870.4), (2820.0, -3870.6), (2819.6, -3878.1), (2818.0, -3878.1)]):
        b.slab(orient(Polygon(g(*q))), -0.9, 0.02, "grey", "ivory")
    # The gate of the north court, between the last shop and the ochre house
    p = Path.poly(g((2836.8, -3890.40), (2839.1, -3890.72)))
    b.wall(p, 0.26, -0.35, 2.75, [box(p.length / 2 - 0.8, 0.0, p.length / 2 + 0.8, 2.76)], "ivory", cap="trim")
    for lo, hi in ((0.0, p.length / 2 - 0.8), (p.length / 2 + 0.8, p.length)):
        b.block(p, lo, hi, 2.75, 2.86, 0.05, -0.31, "trim")
    for k in range(17):
        q = p.length / 2 - 0.76 + 0.095 * k
        b.tube([p.map(q, 0.06, -0.12), p.map(q, 2.15 + (0.12 if k in (0, 8, 16) else 0), -0.12)], 0.009, "iron", sides=5)
    for z in (0.10, 1.05, 2.05):
        b.block(p, p.length / 2 - 0.78, p.length / 2 + 0.78, z, z + 0.035, -0.105, -0.135, "iron")
    # The wall and gate between the south row and the corner house: a pale pier, an iron gate of two leaves with spikes, a wall 2.5 m high. Two street
    # photographs, solved apart, agree on it to a few centimetres.
    p = Path.poly(g((2836.25, -3901.49), (2832.50, -3900.40)))
    lo, hi, mid, tall = 0.84, 2.66, 1.72, 2.28
    b.wall(p, 0.25, -0.35, 2.46, [box(lo, 0.0, hi, 2.47)], "ivory", cap="trim")
    for s0, s1 in ((0.0, lo), (hi, p.length)):
        b.block(p, s0, s1, 2.46, 2.52, 0.03, -0.28, "trim")
    b.block(p, 0.22, lo, 0, 2.82, 0.08, -0.25, "trim")
    b.panel(p, box(lo + 0.02, 0.08, hi - 0.02, 2.12), -0.045, -0.055, "iron", "iron", "iron", "iron")
    for z in (0.08, 0.55, 2.10, tall):
        b.block(p, lo + 0.02, hi - 0.02, z, z + 0.04, -0.03, -0.07, "iron")
    for s in (lo + 0.03, lo + 0.31, lo + 0.58, mid, mid + 0.34, mid + 0.68, hi - 0.03):
        spike = s in (mid, hi - 0.03, lo + 0.03)
        b.tube([p.map(s, 0.06, -0.05), p.map(s, tall + (0.30 if spike else 0.02), -0.05)], 0.022 if spike else 0.012, "iron", sides=6)
    b.panel(p, rect(2.20, 1.46, 0.18, 0.28), -0.028, -0.04, "enamel", "enamel", "enamel", "enamel")
    # The street view of about 1938 shows an enamelled lamp on the end wall over this gate; the postcard, some years older, does not have it yet.
    p = Path.poly(g((2832.45, -3901.6), (2832.45, -3900.0)))
    b.tube([p.map(0.87, 3.00, 0.0), p.map(0.87, 3.18, 0.20), p.map(0.87, 3.13, 0.40)], 0.012, "iron", sides=6)
    c = p.map(0.87, 0, 0.40)
    b.turned(c.x, c.y, [(0.03, 3.13), (0.05, 3.10), (0.255, 2.90), (0.26, 2.89), (0.245, 2.89), (0.045, 3.07)], "enamel", 28)
    b.turned(c.x, c.y, [(0.0, 2.84), (0.035, 2.86), (0.045, 2.92), (0.03, 3.00)], "opal", 16)
    # South court: two long outhouses, sheds and walls
    for c, high in ((((2805.6, -3917.3), (2805.8, -3908.9), (2799.5, -3909.6), (2797.9, -3916.6)), 2.5), (((2816.9, -3916.7), (2816.8, -3907.9), (2812.7, -3907.9), (2812.4, -3917.6)), 2.5), (((2836.4, -3913.4), (2836.6, -3909.6), (2830.6, -3909.2), (2830.4, -3913.0)), 2.6)):
        q = orient(Polygon(g(*c)))
        b.slab(q, -0.2, high, "roof", "ivory")
        b.slab(q.buffer(0.06, join_style=2).difference(q.buffer(-0.14, join_style=2)), high - 0.02, high + 0.16, "trim")
    p = Path.poly(g((2805.6, -3917.3), (2805.8, -3908.9)))
    for k in range(2):
        b.panel(p, rect(2.2 + 3.9 * k, 0.05, 0.85, 2.0), 0.02, -0.01, "green", "green", "green", "green")
    wall([(2817.0, -3913.2), (2825.0, -3912.8), (2838.0, -3912.4)], 2.2, gaps=((0.5, 0.9, 1.95),))
    for p_, q in (((2824.6, -3907.6), (2824.8, -3912.6)), ((2806.0, -3907.9), (2806.0, -3908.8))):
        wall([p_, q], 2.1)
    # Between the north-west house and the end of the row: today's low front with two openings
    wall([(2786.35, -3904.0), (2797.0, -3902.4)], 2.9, gaps=((0.35, 1.0, 2.2), (0.6, 1.0, 2.2)))
    b.make(st.mats)


def build(key="querini"):
    st = Street()
    for make in (seafront, corner, rows, east, west, island, yards):
        make(st)
    fit(st)
    return st.group, None, list(st.group.all_objects)


def fit(st):
    """Furnish the shops that stand open."""
    try:
        from shops import room
    except ImportError:
        return
    for k, (trade, place, w, d, h, door, leaf) in enumerate(st.rooms):
        for o in room(trade, w, d, h, st.group, sill=0.55, door=door, way=leaf + 0.12, seed=k):
            o.matrix_world = place @ o.matrix_world
            o.name = f"S • {trade} {k} • {o.name}"
            o["trade"], o["front"], o["door"], o["leaf"], o["wall"] = trade, w - 0.9, door, leaf, T + 0.01
    # The lamps in the shops are lit. One soft panel under each ceiling stands for the globes, unseen itself.
    v, f = [], []
    for trade, place, w, d, h, door, leaf in st.rooms:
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
