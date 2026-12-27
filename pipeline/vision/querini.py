"""The shop streets: Via Querini Stampalia and the blocks round it, as they stood in the late 1930s.

What governs each part
* Plan and heights: a camera solution of the full 1930s aerial print reproduced by the Royal College of Art study of
  2018 and 2024 (17 building corners, residuals up to 1.1 px), checked against present-day footprints, the 1934
  street plan and two ground photographs: a ceremony on the sea front and the street view published by The Leros Way.
* The curved sea front, its shutters, ribbon windows and canopy: the ceremony photograph, solved to about 0.1 m along
  the wall and in height.
* The east end of the sea front, the corner house and the south end of the east range: the postcard "Una via. Nel fondo il
  Castello di Lero" (series 37674, about 1936), its camera solved on the castle and five corners of these houses to about
  0.5 m. It gives the two panels of zigzag relief, the balcony along the canopy with its low tube rail, the band of six
  windows between pale piers, the box balconies, the awnings, the cafe on the pavement and the tones of the walls.
* The two low rows with sweeping canopies, the piers, the name plates, the CASTORI blade sign, the dark-based house
  with its balcony: the street view.
* Trades and their order: Nikos Kafentzis's recollection in "The commercial housing area of Portolago" (The Leros
  Way). He names eight shops on one side and seven on the other. The street view shows ten openings and seven bays.

Inferred: the words on the cafe's sign, which the postcard shows as a pale board too small to read; every front the photographs do not show (the west and north sides), colours, joinery, and all interiors.

Coordinates in the tables are metres on the town grid. z = 0 is the footpath, 1.80 m above the survey datum.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path as File
import random

import bpy
from mathutils import Matrix, Vector
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

import kit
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

SW_CURVE = [(2776.0, -3907.0), (2777.2, -3910.6), (2778.9, -3914.6), (2780.3, -3919.3), (2782.6, -3925.1), (2786.0, -3929.6), (2790.0, -3932.0), (2793.7, -3932.7)]
SE_CURVE = [(2819.9, -3934.8), (2825.8, -3935.2), (2830.0, -3934.6), (2833.0, -3933.6), (2835.8, -3932.4), (2838.0, -3931.0), (2840.0, -3929.2), (2842.0, -3927.0), (2843.7, -3924.5), (2845.0, -3922.2), (2845.9, -3920.1), (2846.5, -3917.3)]
INNER = [(2839.2, -3917.2), (2838.2, -3919.6), (2836.4, -3922.2), (2834.0, -3924.4), (2831.0, -3926.0), (2827.0, -3927.0), (2820.0, -3927.4)]
NE_CURVE = [(2858.2, -3868.8), (2858.2, -3866.3), (2857.8, -3864.0), (2856.9, -3861.8), (2855.9, -3860.2), (2854.3, -3858.6), (2852.3, -3857.5), (2849.8, -3857.0)]
N_SHOP = [(2785.6, -3890.7), (2791.1, -3889.1), (2797.0, -3887.7), (2802.7, -3886.5), (2808.6, -3885.8), (2814.3, -3885.5), (2820.0, -3885.45), (2826.0, -3885.6), (2832.0, -3886.1), (2837.9, -3886.9)]
N_EDGE = [(2785.4, -3892.3), (2786.3, -3892.0), (2794.0, -3890.9), (2802.7, -3889.8), (2814.3, -3888.7), (2826.0, -3888.8), (2833.0, -3889.4), (2838.4, -3890.2)]
N_REAR = [(2838.4, -3883.2), (2830.1, -3882.4), (2822.0, -3881.5), (2813.0, -3881.5), (2802.7, -3882.4), (2792.4, -3884.4), (2784.6, -3886.6)]
S_SHOP = [(2829.9, -3899.8), (2824.8, -3899.6), (2819.7, -3899.6), (2812.0, -3899.8), (2805.0, -3900.1), (2795.0, -3901.4)]
S_EDGE = [(2831.6, -3896.9), (2825.5, -3896.3), (2820.0, -3895.9), (2810.0, -3896.1), (2800.3, -3896.9), (2794.5, -3898.3)]
S_REAR = [(2796.0, -3907.4), (2803.0, -3906.4), (2812.0, -3905.6), (2820.0, -3905.2), (2830.4, -3905.3)]

OUTLINE = {
    # south block: the whole two-storey range round its court, then the taller house at its north-east corner
    "sea": [(2785.5, -3903.5), (2776.9, -3905.2), (2776.2, -3905.9), *bend(SW_CURVE), *bend(SE_CURVE), *bend(INNER), (2801.5, -3926.0), (2801.5, -3916.9), (2796.6, -3916.9), (2796.3, -3924.6), (2793.0, -3924.2), (2790.6, -3922.6), (2789.5, -3920.4), (2787.4, -3912.2)],
    "corner": [(2838.4, -3915.6), (2846.6, -3917.2), (2849.5, -3903.1), (2837.4, -3900.4)],
    "row-south": [*bend(S_REAR, 2.5), *bend(S_SHOP, 0.9)],
    # centre block
    "row-north": [*bend(N_SHOP, 0.9), *bend(N_REAR, 2.5)],
    "west": [(2773.5, -3895.3), (2782.4, -3893.5), (2777.9, -3870.3), (2788.5, -3868.4), (2787.9, -3862.9), (2775.6, -3864.2), *bend([(2773.0, -3864.3), (2769.6, -3865.0), (2768.0, -3866.6), (2767.7, -3868.8)])],
    "wing": [(2780.0, -3876.6), (2788.6, -3874.9), (2788.45, -3868.45), (2777.95, -3870.35), (2779.15, -3876.7)],
    "terrace": [(2788.5, -3868.4), (2803.0, -3870.0), (2803.0, -3866.9), (2817.5, -3866.0), (2817.5, -3867.3), (2833.0, -3865.9), (2833.0, -3859.05), (2817.5, -3860.2), (2803.0, -3861.4), (2787.9, -3862.9)],
    "east": [(2842.4, -3889.1), (2851.8, -3891.8), *bend(NE_CURVE), (2833.05, -3859.05), (2833.05, -3864.9), (2847.6, -3863.4), *bend([(2849.4, -3863.8), (2850.5, -3865.0), (2850.7, -3866.8)]), (2844.8, -3880.4)],
    "stair-house": [(2838.6, -3885.6), (2843.6, -3885.0), (2844.75, -3880.5), (2839.2, -3879.0)],
    # island block
    "island-west": [(2781.2, -3852.2), (2784.5, -3852.4), (2789.6, -3851.2), (2789.4, -3843.9), *bend([(2787.0, -3842.6), (2785.4, -3841.2), (2784.7, -3839.8)]), (2784.0, -3834.6), (2773.0, -3835.9), (2776.6, -3849.8), *bend([(2778.0, -3851.4), (2779.6, -3852.1)])],
    "island-link": [(2789.6, -3851.2), (2802.6, -3849.7), (2801.8, -3842.6), (2789.4, -3843.9)],
    "island-east": [(2802.6, -3849.7), (2820.3, -3848.8), (2818.9, -3837.4), (2814.3, -3837.0), (2814.1, -3833.4), (2801.2, -3834.9)],
    "island-turret": [(2833.3, -3847.1), (2844.6, -3846.1), (2850.6, -3838.3), (2843.7, -3826.0), (2837.4, -3830.9), (2839.8, -3834.2), (2831.8, -3839.4)],
}

SITES = {"querini": dict(site="S", **canon.place("querini"),
                         plot=g((2768, -3937), (2851, -3937), (2858, -3893), (2859, -3856), (2851, -3825), (2772, -3835), (2766, -3897)),
                         street=g((2760, -3940), (2860, -3940), (2866, -3860), (2856, -3820), (2760, -3830)))}

DAY = dict(day="1938-04-21", sky="clear")
EASTLY, WESTLY = dict(hour=9.6, **DAY), dict(hour=15.6, **DAY)


def eye(x, y, z=1.6):
    return (x - X, y - Y, z)


VIEWS = dict(
    street=dict(at=eye(2866.9, -3896.05, 1.62), to=eye(2829.0, -3896.0, 1.95), lens=55, hour=10.6, **DAY),      # the place of the period street view
    canopy=dict(at=eye(2839.0, -3891.8), to=eye(2806.0, -3888.4, 2.0), lens=28, hour=10.6, **DAY),
    row=dict(at=eye(2797.0, -3894.8), to=eye(2822.0, -3886.6, 2.0), lens=28, hour=15.6, **DAY),
    sea=dict(at=eye(2857.0, -3950.0, 1.7), to=eye(2830.0, -3930.0, 3.6), lens=30, hour=9.8, **DAY),
    front=dict(at=eye(2806.0, -3953.0, 1.7), to=eye(2809.0, -3933.0, 4.2), lens=28, hour=10.4, **DAY),
    corner=dict(at=eye(2866.0, -3914.0, 1.7), to=eye(2848.0, -3908.0, 4.0), lens=28, hour=9.2, **DAY),
    east=dict(at=eye(2873.0, -3874.0, 1.7), to=eye(2855.6, -3876.0, 4.0), lens=26, hour=9.2, **DAY),
    round=dict(at=eye(2870.0, -3853.0, 1.7), to=eye(2855.6, -3862.5, 4.0), lens=30, hour=9.0, **DAY),
    turret=dict(at=eye(2862.0, -3853.0, 1.7), to=eye(2845.0, -3841.0, 4.4), lens=28, hour=9.6, **DAY),
    lane=dict(at=eye(2862.0, -3851.6, 1.7), to=eye(2800.0, -3856.5, 3.2), lens=32, hour=9.4, **DAY),
    west=dict(at=eye(2769.0, -3934.0, 1.7), to=eye(2779.0, -3917.0, 4.0), lens=28, hour=15.6, **DAY),
    via=dict(at=(2850.52 - X, -3963.15 - Y, 1.46), to=(2851.5 - X, -3903.0 - Y, 0.94), lens=55.5, day="1938-06-12", hour=8.6, sky="clear"),   # the postcard's own place
    cafe=dict(at=eye(2857.4, -3921.5, 1.6), to=eye(2847.6, -3909.5, 2.9), lens=28, hour=10.6, **DAY),
    zigzag=dict(at=eye(2852.0, -3936.5, 1.6), to=eye(2842.2, -3925.0, 4.6), lens=32, hour=10.2, **DAY),
    air=dict(at=eye(2892.0, -3960.0, 46.0), to=eye(2816.0, -3890.0, 2.0), lens=35, hour=10.2, **DAY),
    # Behind the counter of the mescita, the first shop of the north row: the machine, the cups on their rims, and the shops across the street through the door.
    hero=dict(at=(19.76, 11.26, 1.56), to=(18.27, 10.56, 1.26), lens=28, level=False, focus=(5.6, 1.3), day="1938-04-21", hour=9.6, sky="blue"),
)
for _v in VIEWS.values():
    _v["site"] = "querini"

SHOTS = [
    dict(shot="querini-1-street", site="querini", light=dict(hour=10.6, **DAY), keys=[(0, eye(2858.5, -3895.6), eye(2826, -3892.6, 2.2), 30), (10, eye(2846.0, -3894.4), eye(2812, -3890.2, 2.1), 30)]),
    dict(shot="querini-2-under-the-canopy", site="querini", light=dict(hour=15.4, **DAY), keys=[(0, eye(2833.0, -3888.4), eye(2816.0, -3887.0, 1.9), 26), (10, eye(2821.5, -3887.5), eye(2801.0, -3888.0, 1.9), 26)]),
    dict(shot="querini-3-sea-front", site="querini", light=dict(hour=9.8, **DAY), keys=[(0, eye(2856.0, -3946.0), eye(2836.0, -3929.5, 3.4), 28), (10, eye(2843.0, -3947.6), eye(2822.0, -3933.0, 3.6), 28)]),
    dict(shot="querini-4-round-corner", site="querini", light=dict(hour=9.2, **DAY), keys=[(0, eye(2871.0, -3866.0), eye(2856.0, -3868.0, 3.8), 28), (9, eye(2866.5, -3855.0), eye(2855.0, -3862.5, 3.8), 28)]),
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

def loft(b, path, s0, s1, section, mat, step=2.5, each=0.6):
    """Sweep a (d, z) outline that changes along the path. section(s) lists it anticlockwise."""
    cuts = path.cuts(s0, s1, step)
    fine = [cuts[0]]
    for c in cuts[1:]:
        n = max(1, round((c - fine[-1]) / each))
        fine += [fine[-1] + (c - fine[-1]) * k / n for k in range(1, n + 1)]
    p = [[path.map(s, z, d) for d, z in section(s)] for s in fine]
    n = len(p[0])
    pick = mat if callable(mat) else lambda i: mat
    for a, c in zip(p, p[1:]):
        for i in range(n):
            j = (i + 1) % n
            b.face([a[i], c[i], c[j], a[j]], pick(i))
    for q, s, turn in ((p[0], fine[0], False), (p[-1], fine[-1], True)):
        sec = section(s)
        for tri in triangles(Polygon(sec)):
            pts = [path.map(s, z, d) for d, z in tri]
            b.face(pts[::-1] if turn else pts, pick(0))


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


def tubes(b, path, s0, s1, z, d, high=0.45, bars=(0.5, 1.0), post=2.1, mat="enamel", ends=(True, True)):
    """A ship's rail: level tubes on thin posts, as the postcard shows on the canopy and on the balconies."""
    for t in bars:
        pts = [path.map(s, z + high * t, d) for s in path.cuts(s0, s1, 0.8)]
        b.tube(([path.map(s0, z + high * t, 0.02)] if ends[0] else []) + pts + ([path.map(s1, z + high * t, 0.02)] if ends[1] else []), 0.017 if t == 1 else 0.013, mat, sides=8)
    n = max(1, round((s1 - s0) / post))
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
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


def lettering(word, path, s, z, size, mat, group, mats, d=0.02, font="JosefinSans-SemiBold.ttf", spread=1.10, upright=False):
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
        o.matrix_world = Matrix.Translation(Vector((*p, z - k * size * 1.18)) + Vector((*m, 0)) * d) @ turn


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
        self.cap, self.plain = cap, []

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

    def french(self, s, w=1.10, h=2.55, shutters=None, z=None, balcony=None, out=0.95, mat=None, thick=0.20, rails=True):
        z = self.floor if z is None else z
        self.window(s, z, w, h, 2, 4, shutters, mat, sill=False)
        if balcony:
            slab(self.b, self.path, s - balcony / 2, s + balcony / 2, z - 0.03, out, thick, 0.05)
            if rails:
                rail(self.b, self.path, s - balcony / 2 + 0.05, s + balcony / 2 - 0.05, z - 0.03, out - 0.07)

    def door(self, s, w=1.05, h=2.55, z=0.10, mat=None):
        m = mat or self.joinery
        self.hole(s, z, w, h)
        p, b = self.path, self.b
        b.block(p, s - w / 2 - 0.12, s + w / 2 + 0.12, -0.05, z, 0.24, -T, "step")
        lights = box(s - w / 2 + 0.09, z + h - 0.42, s + w / 2 - 0.09, z + h - 0.08)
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
        b, p = self.b, self.path
        b.wall(p, T, -0.35, self.top, self.holes, self.wall, "inside", self.trim, self.trim)
        cut = unary_union(self.holes)
        for shape, mat, d in self.tone:
            b.panel(p, shape.difference(cut), d, 0.0, mat, mat, mat, mat)
        coping(b, p, T, self.top, self.trim, 0.03, self.cap)
        inner = self.shape.buffer(-T + 0.01, join_style=2)
        b.slab(inner, -0.2, 0.06, "floor", "inside")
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


def sweep(h, s0, s1, edge, z=3.85, tip=(2.4, 0.6)):
    """The Via Querini canopy: a flat top, a thin edge and an underside that curves down into the wall."""
    line, p = g(*bend(edge, 0.8)), h.path
    line = [tuple(Vector(line[0]) + (Vector(line[0]) - Vector(line[1])).normalized() * 4), *line, tuple(Vector(line[-1]) + (Vector(line[-1]) - Vector(line[-2])).normalized() * 4)]

    def section(s):
        d = reach(p, s, line) or 3.2
        for near, r in ((s - s0, tip[0]), (s1 - s, tip[1])):
            if near < r:
                d *= max(0.22, sqrt(max(0.0, 1 - (1 - near / r) ** 2)))
        cove = min(0.62, d * 0.45)
        soffit = [(cove - cove * sin(radians(w)), z - 0.40 - 0.42 * (1 - cos(radians(w)))) for w in range(0, 91, 15)]
        return [(d, z), (-0.05, z), (-0.05, z - 0.82), *soffit[::-1], (d * 0.55, z - 0.30), (d - 0.05, z - 0.13), (d, z - 0.10)]

    n = len(section((s0 + s1) / 2))
    loft(h.b, p, s0, s1, section, lambda i: "screed" if i == 0 else "trim", each=0.45)
    return n


# The street ---------------------------------------------------------------------------

class Street:
    def __init__(self):
        self.group = bpy.data.collections.new("S  Via Querini Stampalia")
        bpy.context.scene.collection.children.link(self.group)
        self.mats, self.rooms, self.made = palette(), [], []
        self.rnd = random.Random(1937)

    def house(self, *a, **k):
        return House(self, *a, **k)


def seafront(st):
    """South block: the long two-storey range that curves round to the sea."""
    h = st.house("sea", "ivory", 8.95, 4.55, joinery="brown", roof=8.42, seed=3)
    a = h.s(2793.7, -3932.7)
    curve = h.s(2821.0, -3934.9) - 27.3 + 0.0          # stations read from the photograph count from the same party wall
    up = lambda s0, s1: (a + (s0 + s1) / 2, s1 - s0)
    sill, head = 5.12, 6.40
    # Ribbon windows and the balcony door of the first section
    for s0, s1, n in ((3.6, 8.25, 6), (9.5, 12.8, 4), (14.1, 17.2, 4), (17.85, 24.0, 8)):
        s, w = up(s0, s1)
        h.window(s, sill, w, head - sill, n, 1, sill=False, dress=False)
        curtain(h.b, h.path, s, sill, w, head - sill, h.rnd, part=0.16)
    h.b.block(h.path, a + 3.2, a + 24.1, sill - 0.10, sill, 0.07, -0.05, "trim")
    h.b.block(h.path, a + 3.2, a + 24.1, head, head + 0.09, 0.07, -0.05, "trim")
    s, w = up(24.3, 25.7)
    h.french(s, w, 7.45 - 4.6, z=4.60, balcony=1.95, out=0.85)
    # Shops under it
    open_ = dict(depth=4.6)
    for s0, s1, kind in ((3.4, 8.3, dict(trade="emporio", blind=0.3, **open_)), (9.3, 10.9, dict(trade="modista", **open_)), (11.5, 12.9, None), (13.7, 15.2, dict(trade="sartoria", **open_)), (15.9, 17.2, None), (18.15, 19.95, dict(trade="latteria", **open_)), (20.5, 21.8, None), (22.7, 24.2, dict(trade="barbiere", **open_))):
        s, w = up(s0, s1)
        if kind:
            h.shop(s, w, 3.05, **kind)
        else:
            h.window(s, 1.0, w, 2.1, 2, 2, mat="brown")
    h.door(up(25.0, 26.05)[0], 1.05, 3.05)
    # The curved section: windows, balcony doors, a toned upright and wide shop openings, all placed from the photograph
    for s0, s1 in ((28.2, 29.4), (38.6, 39.85), (42.75, 44.05), (46.85, 48.20), (57.45, 58.40)):
        s, w = up(s0, s1)
        h.window(s, 5.45, w, 1.75, 2, 3)
    for s0, s1 in ((33.27, 34.52), (52.55, 53.65)):
        s, w = up(s0, s1)
        h.french(s, w, 2.65, z=4.55)
    # The two panels of zigzag relief beside the last balcony door, under one long moulding
    for s0, s1 in ((48.38, 52.40), (53.80, 57.32)):
        s, w = up(s0, s1)
        h.hole(s, 5.42, w, 1.78)
        zigzag(h.b, h.path, s - w / 2, s + w / 2, 5.42, 7.20, round(w / 0.445))
    h.b.block(h.path, a + 46.7, a + 58.55, 7.20, 7.27, 0.05, -0.05, "trim")
    h.b.block(h.path, a + 48.2, a + 52.5, 5.34, 5.42, 0.05, -0.05, "trim")
    h.b.block(h.path, a + 53.7, a + 57.4, 5.34, 5.42, 0.05, -0.05, "trim")
    for s0, s1, kind in ((27.5, 30.75, dict(down=1.0)), (32.5, 35.9, dict(trade="drogheria", down=0.12, depth=5)), (37.6, 41.35, dict(down=1.0)), (45.3, 49.45, dict(trade="salsamenteria", blind=0.25, depth=5)), (51.55, 54.65, dict(trade="frutta", down=0.36, depth=5)), (56.55, 60.10, dict(trade="mescita", depth=5, door=1))):
        s, w = up(s0, s1)
        h.shop(s, w, 3.25, **kind)
    h.door(a + 43.55, 1.1, 3.1)
    h.paint(box(a + 41.9, 4.6, a + 44.8, 8.95), "ochre")
    for s0, s1 in ((30.9, 32.35), (36.05, 37.45), (41.5, 42.95), (44.2, 45.05)):
        h.paint(box(a + s0, 0.0, a + s1, 3.62), "ochre")
    for s0, s1 in ((49.80, 51.20), (55.05, 56.40)):
        h.paint(box(a + s0, 0.62, a + s1, 3.86), "ochre")
    h.paint(box(a + 46.0, 4.40, a + 58.5, 5.34), "ochre")
    h.b.block(h.path, a + 26.35, a + 26.75, 0, 8.95, 0.05, -0.02, "trim")
    edge = lambda s: 1.25 + 0.65 * min(1, max(0, (s - a - 26.5) / 18))
    loft(h.b, h.path, a + 26.75, h.s(2846.5, -3917.3) - 0.05, lambda s: [(-0.05, 3.86), (edge(s) - 0.03, 3.95), (edge(s), 3.97), (edge(s), 4.40), (edge(s) - 0.11, 4.40), (edge(s) - 0.11, 4.16), (-0.05, 4.20)], lambda i: "screed" if i == 5 else "trim")
    h.b.block(h.path, a + 26.75, h.s(2846.5, -3917.3) - 0.05, 7.62, 7.68, 0.02, -0.02, "trim")
    # The canopy is a balcony too: a low rail of two tubes runs along its edge
    fine = h.path.cuts(a + 27.2, h.s(2846.5, -3917.3) - 0.12, 0.8)
    for y, r in ((4.60, 0.013), (4.82, 0.017)):
        h.b.tube([h.path.map(fine[0], y, 0.02), *[h.path.map(q, y, edge(q) - 0.06) for q in fine], h.path.map(fine[-1], y, 0.02)], r, "enamel", sides=8)
    for q in fine[::3]:
        h.b.tube([h.path.map(q, 4.38, edge(q) - 0.06), h.path.map(q, 4.82, edge(q) - 0.06)], 0.015, "enamel", sides=8)
    # The cafe's awning, in broad stripes
    awning(h.b, h.path, a + 58.75, 5.2, 3.50, 2.55, 1.15, h.rnd, second="straw")
    slab(h.b, h.path, a + 0.2, a + 26.3, 4.42, 0.55, 0.22, 0.03)
    # West side, seen by no photograph: the same measures carried round
    w0, w1 = h.s(2776.2, -3905.9), a
    n = 9
    for k in range(n):
        s = w0 + 1.4 + (w1 - w0 - 2.6) * k / (n - 1)
        if k in (2, 6):
            h.french(s, 1.15, 2.65, z=4.55, balcony=2.3, out=0.8)
        else:
            h.window(s, 5.45, 1.15, 1.75, 2, 3, "open" if k % 3 else "half")
    trades = [("abbigliamento", 2.6), None, ("profumi", 2.8), ("tabacchi", 2.4), None, ("mescita", 2.8), ("calzolaio", 2.4)]
    for k, t in enumerate(trades):
        s = w0 + 2.0 + (w1 - w0 - 4.4) * k / (len(trades) - 1)
        # The perfumer's name is read off a photograph of the street; which door was theirs is not recorded.
        h.shop(s, t[1], 3.05, t[0], depth=4.4, sign="AL SOVRANO DEI PROFUMI" if t[0] == "profumi" else None) if t else h.door(s, 1.15, 3.0)
    slab(h.b, h.path, w0 + 0.2, w1 - 0.3, 4.36, 0.85, 0.20, 0.03)
    # North end and the court
    for x, y, w, z, tall in ((2783.4, -3903.9, 1.05, 5.45, 1.7), (2779.4, -3904.7, 1.05, 5.45, 1.7), (2786.0, -3905.9, .9, 5.45, 1.6), (2787.0, -3910.6, .9, 5.45, 1.6), (2787.9, -3914.2, .9, 5.45, 1.6), (2788.9, -3918.2, .55, 5.9, .7), (2801.5, -3918.6, .8, 5.45, 1.6), (2801.5, -3920.6, .8, 5.45, 1.6), (2801.5, -3922.7, .8, 5.45, 1.6), (2801.5, -3924.6, .8, 5.45, 1.6),
                              (2807.0, -3926.4, .9, 5.45, 1.6), (2812.0, -3926.8, .9, 5.45, 1.6), (2817.0, -3927.2, .9, 5.45, 1.6), (2824.0, -3927.3, .9, 5.45, 1.6), (2830.2, -3926.2, .9, 5.45, 1.6), (2835.2, -3923.5, .9, 5.45, 1.6),
                              (2807.0, -3926.4, .9, 1.0, 1.5), (2812.0, -3926.8, .9, 1.0, 1.5), (2824.0, -3927.3, .9, 1.0, 1.5), (2787.0, -3910.6, .9, 1.0, 1.5)):
        h.window(h.s(x, y), z, w, tall, 2, 3, h.rnd.choice(("open", "open", "half", "closed")), mat="green")
    h.shop(h.s(2781.4, -3904.3), 2.6, 3.0, "merceria", depth=4.0)
    for x, y in ((2817.0, -3927.2), (2788.4, -3916.3)):
        h.door(h.s(x, y), 0.95, 2.4)
    h.pipe(a + 26.55)
    h.pipe(a + 41.75, foot=4.42)
    h.plain += g((2799.0, -3921.0), (2783.0, -3909.0), (2788.6, -3926.4), (2812.0, -3930.0), (2829.0, -3930.0))
    parts = [((2780.0, -3914.6), (2788.0, -3912.2), "wall"), ((2782.4, -3925.1), (2790.6, -3920.4), "wall"), ((2793.6, -3933.4), (2796.4, -3916.0), "wall"), ((2819.9, -3935.4), (2819.2, -3926.6), "wall"), ((2836.0, -3932.8), (2832.6, -3924.2), "wall")]
    parts += [((x, -3935.6), (x - 0.5, -3926.0)) for x in (2802.4, 2808.0, 2812.2, 2825.2, 2830.6)] + [((2842.8, -3927.4), (2836.2, -3920.9)), ((2776.2, -3908.4), (2787.0, -3907.6)), ((2779.6, -3919.8), (2789.6, -3917.4)), ((2786.4, -3931.0), (2792.2, -3923.0))]
    h.finish(parts)


def boxed(h, s0, s1, first=0.66, last=0.88, z=4.22, out=1.05):
    """A box balcony: a plastered parapet with one slot of upright bars, on a slab of two steps. first and last bound the slot."""
    b, p, wide = h.b, h.path, s1 - s0
    slab(b, p, s0, s1, z, out, 0.30, 0.12, "ochre", "screed")
    x0, x1 = s0 + wide * first, s0 + wide * last
    for q0, q1 in ((s0, x0), (x1, s1)):
        b.block(p, q0, q1, z - 0.02, z + 0.92, out - 0.05, out - 0.19, "ochre")
        b.block(p, q0 - 0.03 * (q0 == s0), q1 + 0.03 * (q1 == s1), z + 0.92, z + 1.00, out - 0.02, out - 0.22, "trim")
    for q in (s0, s1 - 0.14):
        b.block(p, q, q + 0.14, z - 0.02, z + 0.92, out - 0.19, 0.0, "ochre")
        b.block(p, q - 0.03, q + 0.17, z + 0.92, z + 1.00, out - 0.22, 0.0, "trim")
    rail(b, p, x0, x1, z, out - 0.12, 0.90, ends=False, gap=0.10)


def corner(st):
    """The house at the east end, seen on the postcard from the sea and on the street view from Via Querini."""
    h = st.house("corner", "ivory", 9.20, 4.25, joinery="brown", roof=8.75, seed=5)
    a, n = h.s(2846.6, -3917.2), h.s(2849.5, -3903.1)
    p, end = h.path, h.s(2837.4, -3900.4)
    north = lambda x: h.s(x, -3900.4 - (x - 2837.4) * 0.223)
    # East front, from the postcard: six windows between pale piers, two box balconies and a cafe below
    base = 5.22
    for k in range(6):
        c = a + 0.86 + 2.24 * k
        if k in (1, 4):
            h.window(c, 4.25, 1.02, 7.02 - 4.25, 2, 4, sill=False)
            boxed(h, c - 1.05, c + 1.05)
        else:
            h.window(c, base, 1.02, 7.02 - base, 2, 3, sill=False)
    h.paint(box(a + 0.10, base, n, 7.16), "trim", 0.03)
    h.b.block(p, a + 0.06, n, base - 0.10, base, 0.09, -0.02, "trim")
    h.b.block(p, a + 0.06, n, 7.16, 7.24, 0.08, -0.02, "trim")
    for c, w in ((1.10, 0.95), (4.85, 1.28), (7.45, 1.34)):
        h.window(a + c, 1.0, w, 2.15, 2, 3, mat="brown")
    h.door(a + 2.75, 1.05, 3.05)
    for c, side in ((9.45, 1), (11.95, -1)):
        h.shop(a + c, 1.75, 3.09, "mescita", mat="brown", depth=4.6, door=side)
    h.b.block(p, a + 6.45, a + 12.95, 3.20, 3.56, 0.06, -0.02, "plate")
    lettering("CAFFÈ", p, a + 9.7, 3.375, 0.23, "ink", st.group, st.mats, 0.064, spread=1.5)
    h.b.block(p, a + 3.8, a + 8.35, 0.90, 1.0, 0.10, -0.02, "trim")
    # North front, all from the street view
    h.door(north(2843.1), 1.25, 2.75)
    h.window(north(2845.35), 0.75, 1.0, 2.05, 2, 3)
    for x, z, w, tall in ((2841.25, 1.55, .72, .92), (2838.9, 1.5, .72, .95), (2841.4, 5.75, .72, .9), (2839.25, 5.55, .72, .95)):
        h.window(north(x), z, w, tall, 2, 2, "closed", mat="louvre", dress=False)
    h.window(north(2845.8), 5.22, 1.0, 1.80, 2, 3, sill=False)
    h.paint(box(n, 5.22, north(2842.75), 7.16), "trim", 0.03)
    h.b.block(p, n, north(2844.5), 5.12, 5.22, 0.09, -0.02, "trim")
    h.b.block(p, n, north(2842.75), 7.16, 7.24, 0.08, -0.02, "trim")
    s = north(2843.4)
    h.french(s, 1.05, 2.55)
    s0, s1 = north(2844.5), north(2841.7)
    boxed(h, s0, s1, 0.20, 0.66)
    # Colours: one strong tone all over, the same as the seafront's piers on the postcard, with white in the window band. The stair bay
    # beside the balcony is light from top to bottom, with a raised edge.
    b0, b1 = north(2841.95), end - 0.42
    h.paint(box(0.0, 0.62, a, 9.2), "ochre")
    band = [box(a, 3.72, n, base - 0.10), box(a, 7.24, n, 9.2), box(n, 0.62, b0, base - 0.10), box(n, 7.24, b0, 9.2), box(north(2842.75), base - 0.10, b0, 7.24), box(b1, 0.62, p.length, 9.2)]
    for q in band:
        h.paint(q, "ochre")
    h.paint(box(b0, 0.62, b1, 0.70), "ochre")
    h.b.block(p, b0 - 0.06, b0, 0.75, 9.2, 0.035, -0.02, "trim")
    h.b.block(p, b0, b1, 0.70, 0.80, 0.05, -0.02, "trim")
    # West and south sides
    for x, y in ((2837.65, -3904.0), (2838.0, -3909.0)):
        h.window(h.s(x, y), 5.1, 0.95, 1.7, 2, 3, "open")
        h.window(h.s(x, y), 1.0, 0.95, 1.6, 2, 3, "half")
    h.door(h.s(2838.2, -3912.6), 0.95, 2.4)
    h.pipe(a + 0.12)
    h.pipe(end - 0.2)
    h.plain += g((2841.0, -3909.0), (2845.0, -3913.0))
    h.finish([((2838.0, -3909.2), (2848.4, -3911.1)), ((2843.6, -3910.0), (2844.9, -3901.6)), ((2842.6, -3917.0), (2843.4, -3909.6))])


def rows(st):
    """The two low rows under their canopies, facing each other across Via Querini."""
    n = st.house("row-north", "ivory", 3.95, 9.9, joinery="brown", roof=3.72, cap=0.08, seed=8, storeys=1)
    names = [("MESCITA", "mescita"), ("CALZOLAIO", "calzolaio"), ("FRUTTA E VERDURA", "frutta"), ("SALSAMENTERIA", "salsamenteria"), ("MERCERIA", "merceria"), ("EMPORIO", "emporio"), ("", "emporio"), ("TABACCHI E SALI", "tabacchi"), ("PANIFICIO", "panificio"), ("", "panificio")]
    end = n.s(2837.9, -3886.9)
    for k, (word, trade) in enumerate(names):
        n.shop(end - 3.9 - 4.95 * k, 3.1, 2.72, trade, sign=word or None, plate=(2.80, 0.27), depth=4.0, blind=(0.0, 0.55, 0.0, 0.0, 0.62, 0.0, 0.5, 0.0, 0.35, 0.6)[k], door=-1, mat=("brown", "green", "brown", "white", "brown", "green", "green", "brown", "white", "white")[k], deep=-0.30)
    sweep(n, 0.02, end + 0.0, N_EDGE)
    for x in (2832.6, 2828.0, 2823.0, 2818.0, 2812.6, 2807.0, 2801.4, 2795.6, 2789.0):
        s = n.s(x, -3881.0)
        n.door(s, 0.85, 2.15) if int(x) % 2 else n.window(s, 1.35, 0.7, 0.8, 2, 2, mat="green", dress=False)
    n.finish([((x, -3891.5), (x + 0.6, -3880.0)) for x in (2831.4, 2826.5, 2821.5, 2816.6, 2811.7, 2806.7, 2801.8, 2796.9, 2792.0)])

    s_ = st.house("row-south", "ivory", 3.95, 9.9, joinery="brown", roof=3.72, cap=0.08, seed=9, storeys=1)
    path = s_.path
    a, z = s_.s(2829.9, -3899.8), s_.s(2795.0, -3901.4)
    trades = [("SARTORIA", "sartoria"), ("MODISTA", "modista"), ("BARBIERE", "barbiere"), ("ACQUA E GHIACCIO", "ghiaccio"), ("DROGHERIA", "drogheria"), ("LATTERIA", "latteria"), ("ABBIGLIAMENTO", "abbigliamento")]
    pitch = (z - a) / 7
    for k, (word, trade) in enumerate(trades):
        s_.shop(a + pitch * (k + 0.5), 3.1, 2.72, trade, sign=word, plate=(2.80, 0.27), depth=4.8, blind=(0, 0, 0.0, 0.3, 0, 0.45, 0)[k], door=1, mat=("green", "white", "white", "brown", "brown", "green", "brown")[k], deep=-0.30)
    sweep(s_, a - 0.0, z, S_EDGE, tip=(2.9, 0.8))
    for x in (2799.0, 2804.0, 2809.0, 2814.0, 2819.0, 2824.0, 2828.0):
        s = s_.s(x, -3906.0)
        s_.door(s, 0.85, 2.15) if int(x) % 2 else s_.window(s, 1.35, 0.7, 0.8, 2, 2, mat="green", dress=False)
    s_.finish([((x, -3908.0), (x - 0.5, -3899.0)) for x in (2825.6, 2820.6, 2815.4, 2810.3, 2805.3, 2800.3)])


def east(st):
    """Centre block, east range: ochre front with balconies and awnings, white upright, round corner."""
    h = st.house("east", "ochre", 8.80, 4.10, joinery="green", roof=8.32, seed=12)
    a = h.s(2851.8, -3891.8)
    up = lambda p, q: ((h.s(*p) + h.s(*q)) / 2, h.s(*q) - h.s(*p))
    s, w = up((2851.95, -3891.2), (2852.35, -3889.9))
    h.french(s, 1.25, 2.55, "closed")
    s, _ = up((2853.7, -3885.0), (2853.95, -3884.1))
    h.french(s, 1.05, 2.50, "closed")
    slab(h.b, h.path, a - 3.4, h.s(2854.1, -3883.4), 4.05, 1.15, 0.42, 0.12)
    tubes(h.b, h.path, a - 3.32, h.s(2854.1, -3883.4) - 0.08, 4.05, 1.06, 0.95, (0.30, 0.65, 1.0))
    s, _ = up((2854.5, -3882.0), (2854.75, -3881.1))
    h.window(s, 5.0, 0.95, 1.65, 2, 3, "closed")
    s, _ = up((2855.3, -3879.3), (2855.8, -3877.5))
    h.french(s, 1.55, 2.55, None)
    slab(h.b, h.path, h.s(2855.0, -3880.3), h.s(2855.95, -3876.9), 4.05, 1.10, 0.30, 0.10)
    tubes(h.b, h.path, h.s(2855.0, -3880.3) + .06, h.s(2855.95, -3876.9) - .06, 4.05, 1.02, 0.95, (0.30, 0.65, 1.0))
    s, _ = up((2856.2, -3876.0), (2856.55, -3874.8))
    h.window(s, 4.95, 1.1, 1.75, 2, 3, "open")
    s, _ = up((2857.0, -3873.1), (2857.4, -3871.8))
    h.french(s, 1.15, 2.55, "half")
    slab(h.b, h.path, h.s(2856.7, -3874.1), h.s(2857.6, -3871.0), 4.05, 1.10, 0.30, 0.10)
    tubes(h.b, h.path, h.s(2856.7, -3874.1) + .06, h.s(2857.6, -3871.0) - .06, 4.05, 1.02, 0.95, (0.30, 0.65, 1.0))
    # Ground floor: a door and a small window at one end, and the awnings as the air photograph of about 1939 shows them, measured back from that door: two
    # lengths over the first two shops, a gap, and three over the next two
    aw = dict(depth=5.0)
    at = h.s(2857.0, -3873.05)
    for p, q in ((-20.50, -15.42), (-15.34, -10.35), (-9.95, -8.25), (-8.20, -5.20), (-5.15, -3.45)):
        awning(h.b, h.path, at + (p + q) / 2, q - p, 3.52, 1.55, 1.15, h.rnd)
    for p, q, t, m in (((2852.1, -3890.7), (2853.1, -3887.1), "tabacchi", "green"), ((2853.3, -3886.4), (2854.3, -3882.8), "mescita", "brown"), ((2854.75, -3881.2), (2855.5, -3878.5), "profumi", "white"), ((2855.8, -3877.5), (2856.4, -3875.3), "modista", "brown")):
        s, w = up(p, q)
        h.shop(s, w, 3.0, t, mat=m, **aw)
    s, w = up((2856.8, -3873.8), (2857.2, -3872.3))
    h.door(s, 1.35, 2.85)
    s, w = up((2857.45, -3871.4), (2857.8, -3870.2))
    h.window(s, 0.95, 1.05, 1.9, 2, 3)
    # The round corner
    c0, c1 = h.s(2858.18, -3869.2), h.s(2849.8, -3857.0)
    h.paint(box(c0 - 0.5, 0, c0 + 0.75, 8.8), "trim", 0.05)
    h.paint(box(c0 + 0.75, 0, c1 + 0.4, 8.8), "sand")
    for x, y in ((2858.15, -3865.9),):
        h.window(h.s(x, y), 4.95, 1.05, 1.85, 2, 3)
    for x, y in ((2856.55, -3861.2), (2855.2, -3859.45), (2852.2, -3857.5)):
        h.french(h.s(x, y), 1.05, 2.6)
    for x0, y0, x1, y1, t in ((2858.2, -3868.0, 2857.9, -3864.6, "drogheria"), (2857.5, -3863.2, 2855.9, -3860.2, None), (2854.9, -3859.2, 2851.9, -3857.4, "salsamenteria")):
        s, w = up((x0, y0), (x1, y1))
        h.shop(s, w, 3.0, t, depth=5.0, mat="green") if t else h.shop(s, w, 3.0, "salsamenteria", depth=3.0, mat="green")
    out = lambda s: 0.30 + 0.95 * sqrt(max(0, 1 - max(0, 1 - (s - c0 - 0.75) / 1.6) ** 2)) * sqrt(max(0, 1 - max(0, 1 - (c1 + 0.4 - s) / 1.6) ** 2))
    loft(h.b, h.path, c0 + 0.76, c1 + 0.4, lambda s: [(-0.05, 3.60), (out(s) - 0.04, 3.66), (out(s), 3.70), (out(s), 4.02), (-0.05, 4.06)], lambda i: "screed" if i == 3 else "trim")
    rail(h.b, h.path, c0 + 2.2, c1 - 1.2, 4.03, 1.10, 0.90, gap=0.14, ends=False)
    # South end, beside the court gate, with the blade sign on its corner
    h.window(a - 1.42, 4.10, 1.25, 3.85, 2, 5, sill=False)
    h.window(a - 5.6, 5.0, 1.0, 1.7, 2, 3, "open")
    h.door(a - 1.45, 1.05, 3.0)
    h.b.tube([h.path.map(a - 2.55, 3.72, 0.0), h.path.map(a - 2.55, 3.72, 0.22), h.path.map(a - 2.55, 3.60, 0.24)], 0.012, "iron", sides=8)
    globe(h.b, h.path.map(a - 2.55, 3.45, 0.24), 0.15)
    h.paint(box(h.s(2842.4, -3889.1), 0, a, 8.8), "ivory")
    h.paint(box(0, 0, a, 0.95), "grey", 0.02)
    h.b.block(h.path, a + 0.02, a + 0.26, 2.05, 3.55, 0.10, -0.01, "blade")
    lettering("CASTORI", h.path, a + 0.14, 3.40, 0.165, "plate", st.group, st.mats, 0.108, upright=True)
    # North front and court side
    for x in (2835.2, 2838.4, 2841.6, 2844.8, 2848.0):
        s = h.s(x, -3858.0)
        h.window(s, 4.95, 1.05, 1.7, 2, 3, h.rnd.choice(("open", "half", "open"))) if x != 2841.6 else h.french(s, 1.1, 2.5, "open", balcony=2.2)
    for x, t in ((2835.6, "latteria"), (2839.6, None), (2843.2, "sartoria"), (2847.4, "barbiere")):
        s = h.s(x, -3858.0)
        h.shop(s, 2.5, 2.9, t, depth=4.6) if t else h.door(s, 1.15, 2.7)
    for x, y in ((2836.5, -3864.5), (2840.5, -3864.1), (2844.5, -3863.7), (2849.6, -3870.8), (2848.2, -3873.8), (2846.8, -3876.6)):
        h.window(h.s(x, y), 5.0, 0.95, 1.6, 2, 3, h.rnd.choice(("open", "closed", "half")))
        h.window(h.s(x, y), 1.0, 0.95, 1.5, 2, 3, h.rnd.choice(("open", "closed", "half")))
    h.paint(box(h.s(2833.05, -3859.05), 0, h.path.length, 8.8), "ivory")
    h.pipe(a + 0.45)
    h.pipe(c0 - 0.65, foot=0.05)
    h.plain += g((2847.5, -3884.0), (2852.4, -3873.0), (2842.0, -3861.4))
    h.finish([((2845.2, -3879.9), (2855.6, -3880.6), "wall"), ((2843.6, -3885.0), (2854.6, -3886.7)), ((2847.6, -3873.6), (2857.4, -3874.4)), ((2849.8, -3868.6), (2858.6, -3869.2), "wall"), ((2850.4, -3863.8), (2856.6, -3859.6)), ((2845.4, -3856.6), (2845.8, -3864.4)), ((2839.6, -3857.6), (2840.0, -3865.0))])

    q = st.house("stair-house", "ivory", 3.60, 9.9, roof=3.0, seed=13, storeys=1, cap=0.08)
    q.window(q.s(2841.0, -3885.3), 1.0, 1.0, 1.4, 2, 3)
    q.door(q.s(2838.8, -3883.0), 0.9, 2.2)
    q.finish()


def west(st):
    """Centre block, west range and the terrace on the north street."""
    h = st.house("west", "ivory", 9.55, 4.55, joinery="green", roof=9.0, seed=15)
    a, c = h.s(2773.5, -3895.3), h.s(2782.4, -3893.5)
    for t in (1.7, 4.2, 6.9):
        h.window(a + t, 5.35, 1.0, 1.95, 2, 3, "open" if t == 4.2 else None)
    for y in (8.05, 8.55, 9.05):
        h.b.block(h.path, a, c, y, y + 0.07, 0.035, -0.02, "trim")
    for t, trade in ((2.0, "tabacchi"), (4.55, "barbiere"), (7.0, "calzolaio")):
        h.shop(a + t, 1.65, 3.15, trade, mat="green", depth=4.0)
    slab(h.b, h.path, h.path.length - 3.0, h.path.length - 0.02, 4.30, 0.9, 0.18, 0.03)
    slab(h.b, h.path, a, a + 0.9, 4.30, 0.9, 0.18, 0.03)
    # Court side: windows counted on the aerial view
    ex = lambda t: c + t
    h.window(ex(2.6), 5.3, 1.0, 1.75, 2, 3, "open")
    for t in (9.5, 12.6, 14.2, 15.8, 18.4):
        h.window(ex(t), 5.3, 0.95 if t > 10 else 1.5, 1.65, 2, 3)
    for t in (12.6, 14.8):
        h.window(ex(t), 1.0, 1.05, 1.5, 2, 3)
    h.door(ex(17.4), 0.95, 2.4)
    # West front on the cross street, not photographed
    for k in range(8):
        y = -3891.6 + 3.05 * k
        s = h.s(2770.6 - (y + 3882) * 0.10, y)
        h.french(s, 1.1, 2.6, "open", z=4.55, balcony=2.2) if k in (2, 5) else h.window(s, 5.35, 1.05, 1.75, 2, 3, h.rnd.choice(("open", "open", "half", "closed")))
    for y, t in ((-3890.6, "merceria"), (-3886.4, None), (-3882.2, "ghiaccio"), (-3878.0, None), (-3873.8, "abbigliamento"), (-3869.9, "emporio")):
        s = h.s(2770.6 - (y + 3882) * 0.10, y)
        h.shop(s, 2.6, 3.05, t, depth=4.6) if t else h.door(s, 1.15, 2.75)
    for x in (2777.6, 2781.0, 2784.6):
        h.window(h.s(x, -3863.6), 5.35, 1.05, 1.75, 2, 3, "open")
    h.shop(h.s(2779.2, -3863.8), 2.8, 3.05, "drogheria", depth=4.6)
    h.door(h.s(2784.4, -3863.3), 1.15, 2.75)
    h.pipe(c - 0.15)
    h.plain += g((2774.6, -3888.0), (2772.8, -3876.0))
    h.finish([((2768.0, -3884.4), (2781.4, -3884.4)), ((2768.0, -3876.2), (2779.8, -3876.2), "wall"), ((2766.0, -3869.9), (2778.2, -3869.9)), ((2782.6, -3870.0), (2782.0, -3862.6))])

    w = st.house("wing", "ivory", 8.2, 4.5, joinery="green", roof=7.8, seed=16)
    w.window(w.s(2784.2, -3875.8), 5.2, 0.85, 1.4, 2, 3)
    w.door(w.s(2785.8, -3875.5), 0.9, 2.3)
    w.finish()

    t = st.house("terrace", "sand", 8.60, 4.45, joinery="green", roof=8.10, seed=17)
    fronts = [(2789.2, 2803.0, "cream"), (2803.0, 2811.0, "ivory"), (2811.0, 2817.5, "ochre"), (2817.5, 2833.0, "cream")]
    y = lambda x: -3862.9 + (x - 2787.9) * (3.85 / 45.1)
    for k, (x0, x1, tone) in enumerate(fronts):
        s1, s0 = t.s(x0, y(x0)), t.s(x1, y(x1))
        t.paint(box(s0, 0, s1, 8.6), tone)
        t.paint(box(s0, 0, s1, 0.75), "grey", 0.02)
        wide, n = x1 - x0, round((x1 - x0) / 3.2)
        for j in range(n):
            s = s0 + (s1 - s0) * (j + 0.5) / n
            if j == n // 2:
                t.french(s, 1.1, 2.5, "open", balcony=2.0, out=0.85)
            else:
                t.window(s, 5.2, 1.0, 1.7, 2, 3, t.rnd.choice(("open", "open", "half", "closed")))
            if j == (k % n):
                t.door(s, 1.15, 2.7)
            elif j == n - 1 and k in (0, 3):
                t.shop(s, 2.5, 2.8, ("panificio", "", "", "calzolaio")[k], depth=4.4)
            else:
                t.window(s, 1.15, 1.0, 1.65, 2, 3, t.rnd.choice(("open", "half", None)))
        t.pipe(s0 + 0.12)
    t.paint(box(0, 0, t.s(2833.0, -3859.05), 8.6), "ivory")
    for x, yy in ((2791.5, -3868.7), (2795.5, -3869.2), (2799.5, -3869.6), (2806.5, -3866.7), (2812.5, -3866.3), (2821.5, -3866.9), (2825.8, -3866.5), (2830.0, -3866.2)):
        t.window(t.s(x, yy), 5.2, 0.9, 1.5, 2, 3, t.rnd.choice(("open", "closed", "half")))
        t.window(t.s(x, yy), 1.1, 0.9, 1.4, 2, 3, t.rnd.choice(("open", "closed", "half")))
    t.plain += g((2795.0, -3865.6), (2807.0, -3864.0), (2814.4, -3863.4), (2825.0, -3863.4))
    t.finish([((x, -3871.0), (x, -3858.0), "wall") for x in (2803.05, 2811.0, 2817.55)] + [((2795.6, -3871), (2795.4, -3860)), ((2825.4, -3869), (2825.2, -3858))])


def island(st):
    """The block to the north: two white houses joined by a low shop, and the angled corner building with a lantern on its roof."""
    h = st.house("island-west", "ivory", 9.0, 4.35, joinery="green", roof=8.5, seed=21)
    for x, y, z, w, tall, k in ((2779.0, -3851.9, 5.1, .8, 1.8, None), (2782.6, -3852.3, 5.1, .8, 1.8, None), (2787.0, -3851.8, 5.1, 1.0, 1.7, "open"), (2789.5, -3848.6, 5.1, 1.0, 1.7, "open"), (2778.9, -3851.9, 1.0, .8, 1.9, None), (2786.0, -3852.0, 1.0, 1.0, 1.7, "half"),
                                   (2784.6, -3839.0, 6.3, .5, .5, None), (2784.3, -3836.6, 5.1, 1.0, 1.7, None), (2784.3, -3836.4, 1.0, 1.0, 1.6, "open"), (2776.0, -3847.6, 5.1, 1.0, 1.7, "open"), (2775.0, -3843.7, 5.1, 1.0, 1.7, "open"), (2774.0, -3839.7, 5.1, 1.0, 1.7, "half"), (2776.0, -3847.6, 1.0, 1.0, 1.7, "open"), (2774.0, -3839.7, 1.0, 1.0, 1.7, "open"), (2776.6, -3835.5, 5.1, 1.0, 1.7, "open"), (2781.0, -3835.0, 5.1, 1.0, 1.7, "open"), (2776.6, -3835.5, 1.0, 1.0, 1.7, "half"), (2781.0, -3835.0, 1.0, 1.0, 1.7, "open")):
        h.window(h.s(x, y), z, w, tall, 2 if w > .6 else 1, 3 if w > .6 else 1, k)
    h.door(h.s(2775.0, -3843.7), 1.15, 2.6)
    h.door(h.s(2782.8, -3852.3), 1.1, 2.6)
    h.b.slab(Point(*g((2785.6, -3843.2))[0]).buffer(2.0, 24), 8.5, 9.75, "roof", "ivory")
    h.finish([((2776.0, -3845.0), (2790.0, -3845.0)), ((2781.6, -3853.0), (2781.0, -3834.0))])

    k = st.house("island-link", "ivory", 4.30, 9.9, joinery="brown", roof=3.85, seed=22, storeys=1)
    for x, t in ((2792.4, "calzolaio"), (2796.4, "frutta"), (2800.3, "mescita")):
        k.shop(k.s(x, -3850.6), 2.7, 2.75, t, depth=5.0, mat="green")
    k.finish([((2794.4, -3852), (2794.0, -3842)), ((2798.4, -3851.5), (2798.0, -3841.5))])

    e = st.house("island-east", "ivory", 9.9, 4.55, joinery="green", roof=9.4, seed=23)
    for x, z, w, tall, s in ((2804.6, 5.4, 1.0, 1.75, "open"), (2808.2, 5.4, 1.0, 1.75, "open"), (2815.4, 5.4, 1.0, 1.75, "half"), (2818.6, 5.4, 1.0, 1.75, "open")):
        e.window(e.s(x, -3849.3), z, w, tall, 2, 3, s)
    e.french(e.s(2811.8, -3849.2), 1.15, 2.6, "open", balcony=2.4)
    for x, t in ((2805.2, "latteria"), (2809.8, "abbigliamento"), (2817.8, "sartoria")):
        e.shop(e.s(x, -3849.3), 2.7, 3.0, t, depth=5.0)
    e.door(e.s(2813.8, -3849.1), 1.15, 2.75)
    for x, y in ((2804.0, -3834.6), (2808.0, -3834.1), (2811.8, -3833.7), (2801.4, -3837.0), (2817.0, -3837.2)):
        e.window(e.s(x, y), 5.4, 0.95, 1.6, 2, 3, "open")
        e.window(e.s(x, y), 1.0, 0.95, 1.5, 2, 3, "half")
    e.finish([((2807.4, -3850.4), (2807.0, -3833.6)), ((2812.6, -3850.0), (2812.2, -3833.4)), ((2801.6, -3841.8), (2820.0, -3840.6))])

    t = st.house("island-turret", "ivory", 8.75, 4.10, joinery="green", roof=8.25, seed=24)
    a, b, c = t.s(2833.3, -3847.1), t.s(2844.6, -3846.1), t.s(2850.6, -3838.3)
    d = t.s(2843.7, -3826.0)
    for s, w in ((a + 1.3, 1.05), (a + 4.1, 1.05), (a + 7.6, 1.5), (b + 2.9, 1.9), (b + 7.6, 1.5), (c + 3.5, 1.9), (c + 9.6, 1.9)):
        t.window(s, 5.00, w, 1.65, 2 if w < 1.4 else 3, 2, dress=True)
    out = 1.05
    lo, hi = a + 5.8, c + 1.5
    loft(t.b, t.path, lo, hi, lambda s: [(-0.05, 3.42), (out, 3.42), (out, 3.72), (-0.05, 3.76)], lambda i: "screed" if i == 2 else "trim")
    for s, w, trade in ((a + 1.7, 2.4, None), (a + 8.0, 2.6, "drogheria"), (b + 2.3, 2.7, "salsamenteria"), (b + 5.7, 2.4, "tabacchi"), (c + 3.6, 2.7, "emporio"), (c + 9.6, 2.7, "merceria")):
        t.shop(s, w, 2.95, trade, depth=4.6, mat="green") if trade else t.door(s, 1.15, 2.7)
    for x, y in ((2840.4, -3828.6), (2835.6, -3837.0), (2832.4, -3843.0)):
        t.window(t.s(x, y), 5.0, 1.0, 1.6, 2, 3, "open")
        t.window(t.s(x, y), 1.0, 1.0, 1.6, 2, 3, "half")
    lantern = Polygon(g((2839.6, -3840.0), (2842.7, -3839.6), (2843.4, -3836.4), (2841.6, -3834.2), (2838.8, -3836.4)))
    t.b.slab(lantern, 8.2, 10.35, "ivory")
    t.b.slab(lantern.buffer(0.18, join_style=2), 10.35, 10.50, "roof", "trim", "trim")
    t.finish([((2838.6, -3847.6), (2838.4, -3832.0)), ((2844.4, -3846.6), (2841.0, -3837.0)), ((2851.4, -3838.6), (2840.6, -3837.0)), ((2847.4, -3831.6), (2840.6, -3834.6))])


def yards(st):
    """Courts and back yards: walls, sheds, the gates of the two courts, and the gate beside the south row."""
    b = Body("S • yards", st.group, 0.008)

    def wall(points, high, mat="ivory", thick=0.22, cap=True, gaps=()):
        for p, q in zip(points, points[1:]):
            path = Path.poly(g(p, q))
            holes = [box(path.length * t - w / 2, 0.02, path.length * t + w / 2, h) for t, w, h in gaps]
            b.wall(path, thick, -0.35, high, holes, mat)
            if cap:
                b.block(path, 0, path.length, high, high + 0.06, 0.03, -thick - 0.03, "trim")

    # Behind the north row: narrow yards, one to each shop, then the common court
    rear = bend(N_REAR, 2.5)
    line = [(2833.6, -3878.0), (2825.0, -3876.8), (2816.0, -3876.6), (2807.3, -3877.0), (2797.0, -3878.6), (2788.2, -3880.4)]
    wall(line, 2.35)
    for x0, y0, x1, y1 in ((2830.1, -3882.2, 2830.4, -3877.8), (2825.6, -3881.7, 2825.6, -3877.1), (2821.0, -3881.3, 2821.0, -3876.9), (2816.2, -3881.3, 2816.2, -3876.9), (2811.6, -3881.5, 2811.4, -3877.0), (2806.8, -3881.8, 2806.5, -3877.3), (2802.0, -3882.3, 2801.5, -3878.1), (2797.2, -3883.2, 2796.6, -3878.9), (2792.0, -3884.3, 2791.0, -3880.0)):
        wall([(x0, y0), (x1, y1)], 2.1, cap=False)
    for p, q in (((2803.1, -3877.6), (2803.0, -3870.2)), ((2820.2, -3876.6), (2817.6, -3867.6)), ((2788.2, -3880.4), (2788.6, -3875.0)), ((2784.6, -3886.8), (2779.6, -3882.6))):
        wall([p, q], 2.2)
    b.slab(Polygon(g((2831.4, -3868.9), (2834.0, -3870.2), (2837.4, -3869.6), (2839.0, -3866.6), (2838.4, -3865.4), (2833.0, -3866.0))), 0, 0.5, "grey", "ivory")
    # The gate of the north court, between the last shop and the ochre house
    p = Path.poly(g((2837.7, -3886.95), (2842.5, -3889.05)))
    b.wall(p, 0.26, -0.35, 2.75, [box(p.length / 2 - 0.9, 0.0, p.length / 2 + 0.9, 2.76)], "ivory", cap="trim")
    for lo, hi in ((0.0, p.length / 2 - 0.9), (p.length / 2 + 0.9, p.length)):
        b.block(p, lo, hi, 2.75, 2.86, 0.05, -0.31, "trim")
    for k in range(17):
        q = p.length / 2 - 0.86 + 0.1075 * k
        b.tube([p.map(q, 0.06, -0.12), p.map(q, 2.15 + (0.12 if k in (0, 8, 16) else 0), -0.12)], 0.009, "iron", sides=5)
    for z in (0.10, 1.05, 2.05):
        b.block(p, p.length / 2 - 0.88, p.length / 2 + 0.88, z, z + 0.035, -0.105, -0.135, "iron")
    # The wall and gate between the south row and the corner house
    p = Path.poly(g((2837.5, -3900.35), (2830.2, -3899.75)))
    gate, tall = 1.45, 2.05
    b.wall(p, 0.3, -0.35, 3.80, [box(gate - 0.6, 0.0, gate + 0.6, 2.45)], "ivory", cap="trim")
    b.block(p, 0, p.length, 3.80, 3.93, 0.06, -0.36, "trim")
    b.block(p, 0.10, 0.45, 0, 2.6, 0.06, 0.0, "trim")
    for k in range(11):
        s = gate - 0.55 + 0.11 * k
        b.tube([p.map(s, 0.06, -0.15), p.map(s, tall + (0.10 if k in (0, 5, 10) else 0.0), -0.15)], 0.009, "iron", sides=5)
    for z in (0.10, 1.05, 1.80, tall):
        b.block(p, gate - 0.58, gate + 0.58, z, z + 0.035, -0.135, -0.165, "iron")
    b.panel(p, box(gate - 0.57, 0.08, gate + 0.57, 1.05), -0.146, -0.152, "iron", "iron", "iron", "iron")
    s = 3.1
    b.tube([p.map(s, 2.85, 0.0), p.map(s, 3.0, 0.25), p.map(s, 2.92, 0.42)], 0.012, "iron", sides=6)
    c = p.map(s, 2.70, 0.42)
    b.turned(c.x, c.y, [(0.03, 2.90), (0.05, 2.86), (0.25, 2.72), (0.255, 2.71), (0.24, 2.71), (0.045, 2.84)], "enamel", 28)
    b.turned(c.x, c.y, [(0.0, 2.60), (0.035, 2.62), (0.045, 2.68), (0.03, 2.76)], "opal", 16)
    # South court: the long outhouse, sheds and walls
    shed = Polygon(g((2804.5, -3921.2), (2824.3, -3919.4), (2824.6, -3922.9), (2804.8, -3924.7)))
    b.slab(shed, -0.2, 2.9, "roof", "ivory")
    b.slab(shed.buffer(0.10, join_style=2).difference(shed.buffer(-0.12, join_style=2)), 2.85, 3.08, "trim")
    for k in range(6):
        p = Path.poly(g((2824.3, -3919.4), (2804.5, -3921.2)))
        b.panel(p, rect(1.7 + 3.3 * k, 0.05, 0.85, 2.05), 0.02, -0.01, "green", "green", "green", "green")
        b.panel(p, rect(3.2 + 3.3 * k, 1.3, 0.6, 0.6), 0.02, -0.01, "green", "green", "green", "green")
    for c, high in ((((2806.0, -3909.6), (2815.2, -3909.2), (2815.4, -3912.6), (2806.2, -3913.0)), 2.7), (((2817.6, -3908.0), (2822.8, -3908.0), (2822.8, -3912.4), (2817.6, -3912.4)), 2.6), (((2830.4, -3908.6), (2836.6, -3909.0), (2836.4, -3913.0), (2830.2, -3912.6)), 2.8)):
        q = Polygon(g(*c))
        b.slab(q, -0.2, high, "roof", "ivory")
        b.slab(q.buffer(0.06, join_style=2).difference(q.buffer(-0.14, join_style=2)), high - 0.02, high + 0.16, "trim")
    wall([(2801.4, -3916.0), (2816.6, -3915.4), (2838.2, -3915.2)], 2.2, gaps=((0.5, 0.9, 1.95),))
    for p, q in (((2805.4, -3906.4), (2805.8, -3915.6)), ((2816.4, -3905.6), (2816.6, -3915.4)), ((2824.2, -3905.4), (2824.4, -3915.3)), ((2796.4, -3907.4), (2796.8, -3916.8))):
        wall([p, q], 2.1)
    wall([(2787.6, -3901.6), (2794.8, -3900.9)], 2.3, gaps=((0.45, 1.0, 2.0),))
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
