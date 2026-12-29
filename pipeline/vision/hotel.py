"""Albergo Roma, Portolago. Armando Bernabiti, designed 1935-37, opened 21 April 1938.

The hotel half of register 17. The cinema half is in cinema.py.

Coordinates. x runs from the cinema towards the west, y from the back street towards the sea, both in metres.
This is the first drawing's sheet. survey.hotel() takes every point of it to the measured place, and the town
builds only the corrected one: its place and turn are in canon/places.toml, and z = 0 is the floor of the rooms, 1.3 m
above the sea. The pavement lies 0.30 m lower at the tower and climbs to 0.14 m below that floor beside the cinema. The
arcade has no step up from it. Whatever is set out in measured metres from the start (plinths, arcade floor, steps, mouldings, portals,
stair) says so where it is built, and survey.refit() leaves it alone.

Party line. The hotel ends in a plain wall at x = PARTY. The cinema's side wall bends there to follow it, as the
restorers drew it in 1994. The cinema's own side portico starts at y = 4.94 and is not built here.

What governs each part
  Tower rooms      Pencil sheet in the General State Archives (Politecnico di Torino thesis 16504,
                   figs. 17-18): first and second floors of the tower, "salone", two round-fronted
                   balconies, corner door 1.10 x 2.70 up three steps of 15 cm under a flared hood,
                   4.65 m from the wing's floor to the roof, second floor 0.30 above that, niche in the
                   east wall, wooden spiral stair to the terrace under a tilting skylight, and the
                   stair of 25 x 20/28 in a round-backed turret. The sheet cuts the tower's north-east corner off
                   and sets the turret diagonally behind it, and so it was built: placed on the air photograph
                   of 1940, three views of the square, and two pictures of today, one of them from the north.
  Foot, arcade     Read on 28 December 2026 from five pictures unrolled on to the walls: the two finished views from the
  and portals      south-west, a postcard from the south-east with a parked car (Greek News Agenda), the sea front from the
                   jetty, and a sharp photograph of the restored front (2022). A plinth 0.27 m high runs round the pillars
                   and the tower. A round moulding 0.15 m thick frames every opening. Each portal steps back twice from a band
                   that stands 0.42 m out: opening 3.42 m, 5.28 m over all. The printed plan has 3.43 m.
  Ground plan      The plan in Martinoli and Perotti, p. 251, as traced for the island study: rooms
                   behind an L-shaped portico, a door across the corner under the tower, a rounded
                   north-west corner.
  Elevations       Nine pictures solved together with their cameras: two of the finished hotel from the
                   south-west (L'Italia a Rodi 1946, p. 93, and AIAL's exhibition panel 23), the square
                   from the sea front, the air photograph of 1940, which also shows the court and the
                   back, the sea front from the jetty (1944 to 1949), the market restorers' two air pictures of
                   2024 (KAAF), one from the water and the satellite's. Photographs of the rebuilt frame (2021)
                   give the mouldings, remade on the old lines. Where today differs from 1940, 1940 is built.
                   Lengths and heights are good to 0.1 m. Balcony doors 1.19 x 3.2 m in a frame of 0.20 m, and the
                   ochre frames of the upper floors, unrolled from eight pictures. The tower is 8.05 m square, not 8.5 as on the
                   pencil sheet. The sea wing stands 1.56 m behind it by the photographs, 1.5 on the printed plan.
  Colour           White render and ochre fields, the hue as restored. The fields are a deeper ochre than
                   today's because in the 1930s they print darker than the sandstone portals beside
                   them. The coping is oxide red, as on the cinema: it is red in the photograph
                   of 2002, and in the 1930s it prints as dark as the fields. The exact tones are inferred.
  Left out         Segmental arches, long wooden balconies and the flat white tower of 1954-55.
  Emblem           The panel over each tower door is empty in the photograph of the finished hotel, and so it is
                   here. A later one shows three pale bars mounted in it.

The sheet draws the salone one storey high (about 4 m clear), with bedrooms above it. The tall ochre field outside
runs across both floors. No source seen here shows a double-height room.

Inferred: the round light and the tall window in the tower's north wall (one picture of today shows them, none
of the time), the second light in the turret's aslant side (1940 alone), the lobby stair and all partitions on the ground floor, room divisions in the wings, the
back of the sea wing, the court's ground floor, door and window joinery, tile patterns (the thesis gives only cement tiles, 20 x 20 cm, of
several patterns and colours), and all furniture. The press of 1938 lists 19 rooms, 29 beds,
6 baths, restaurant, bar, billiards, reading room and reception rooms.
"""

import random
from math import atan2, cos, exp, hypot, pi, radians, sin

import bpy
from mathutils import Vector
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import transform, unary_union

import arredi
import materials as M
import survey
import rooms
from kit import Body, Path, bent, casement, disc, ledge, light, rect
import canon

COPING, FIELD = "7f3b2d", "947546"

# Tower corners, wing faces and levels.
E, W, N, S = 35.92, 44.42, -2.10, 6.40
SEA, WEST, PARTY = 4.75, 43.11, 0.93
COURT, BLOCK, STEP = 30.92, 26.26, -18.00               # the west wing's wall to the court, its north block's, and where the one gives way to the other: photograph of 1940
F0, F1, FS, F2 = 0.0, 5.10, 5.55, 10.05
LOW = -0.55                                           # the foot of every wall, below the lowest pavement
SILL, DOOR, LEAF = 0.85, 3.39, 2.75                               # head of the doors in the arcade and of their leaves: 2.86 and 2.42 m as measured, after the photograph of 2022 and the sea front of 1944-49
ROOF, WALL, CROWN = 9.75, 10.30, 13.96
# The tower's north-east corner is cut on the slant behind the stair turret, from CUT[0] on its east side to CUT[1] on its north side. In measured metres
# (35.09, -9.42) and (36.65, -10.69): the square's print, the air photograph of 1940, a postcard and two air pictures of today; the pencil sheet has its door there.
CUT = ((E, -0.76), (37.57, N))
# The turret in measured metres: the middle of its round nose, the nose's radius, how far the slant turns from west towards north, its length, the north wall
# and the west wall; and the coping's top and underside. Four prints solved together, each left out in turn: 0.1 m at the nose, 0.4 m along the slant.
TURRET = dict(at=(35.40, -10.05), r=0.70, turn=43.3, long=3.20, north=-13.32, west=38.20, top=12.73, under=12.53, lights=(0.52, 2.52))
STRING, HEAD = 4.78, 3.60
T, THICK = 0.45, 0.55                                 # wing walls (inferred), tower walls (sheet)

ROOMS = [32.91, 28.08, 23.04, 17.88, 12.70, 7.76]     # French windows to the sea
LAST = 2.86                                           # and the one beside the cinema, which has no balcony: the sea front from the jetty, 1944-49, and the air picture of 2024
EYES = [30.55, 25.50, 15.25, 10.15]                   # portholes, over the piers
PIERS = [30.55, 25.50, 20.50, 15.25, 10.15]
EYE = 7.02                                            # their middle
# The wings' balconies: half their length, how far they stand out, their straight sides, and their posts. The west ones are only half as deep (two prints of 1937-38).
BALCONY = {"sea": (1.51, 0.92, 0.276, (0.042, 0.295, 0.705, 0.958)), "west": (1.94, 0.487, 0.151, (0.012, 0.333, 0.667, 0.988))}
SLAB, RAIL = (4.965, 5.267), 0.664
ROUND = (36.29, -21.93, 2.15)                         # the north block's rounded corner, which starts right at the step: the photograph of 1940 and one of today agree to 0.1 m
CURVE = 2.37                                          # the court's inner corner is round: photograph of 1940
PAIRS = [-5.88, -11.67, -17.41]                       # paired French windows to the west

# In measured metres on the corrected sheet, from the unrolled photographs.
JAMB, BEAD, PLINTH = 0.55, 0.075, 0.27                # half a pillar, the radius of the mouldings, the height of the plinth
SPANS = [(33.87, 30.21), (29.11, 25.48), (24.38, 20.76), (19.66, 16.04), (14.94, 11.36), (10.26, 6.42)]     # openings to the sea, between the pillars at 29.66, 24.93 ... 10.81
WAYS = [(-26.98, -22.77), (-21.67, -17.50), (-16.40, -12.35)]                                                # and to the west
DOORS = [(32.00, 2.74), (27.29, 2.74), (22.60, 2.74), (17.65, 2.74), (13.20, 2.74), (8.97, 2.74)]            # doors behind them: four seen in 2022 or 1944-49, the one at 22.60 after their spacing
OPENING, BANDS, HEADS = 3.42, ((0.23, 0.06), (0.235, 0.22), (0.465, 0.42)), (3.78, 4.00, 4.25, 4.725)       # a portal: its opening, each band's width and how far it stands out, and their heights

SITES = {"hotel": dict(site="17", **canon.place("hotel"),
                       plot=[(4.6, -26.5), (47.5, -26.5), (47.5, 10.4), (4.6, 10.4)])}

PAVED = {}         # the pavement round the building, filled by build(): in the town the street lays it
TILED = {}         # floor in measured metres, with the fall that the street must meet



def measured(x, y):
    return survey.hotel(x, y, 0.0)[:2]


def sheet_x(e):
    return survey.back(e, survey.ALONG)


def sheet_z(z):
    return survey.back(z, survey.UP)


def ground(e, n):
    """The arcade's floor and the pavement before it, in measured metres: down the sea front from the cinema to the tower, up again along the square."""
    if e < 35.09 and n > -9.0:
        return -0.296 + 0.0048 * (35.09 - e)
    return -0.296 + 0.0031 * (-10.69 - n) if n < -10.69 else -0.296


def eye(to, c, table, z, r, n=48):
    """A round hole, r in measured metres, whose middle lies at c and z on the old sheet. Without this it would come out oval."""
    e, h = survey.along(c, table), survey.along(z, survey.UP)
    return Polygon([(to(survey.back(e + r * cos(2 * pi * k / n), table)), sheet_z(h + r * sin(2 * pi * k / n))) for k in range(n)]).buffer(0)


SUN = dict(day="1939-02-21", hour=14.5, sky="blue")
VIEWS = dict(
    hero=dict(at=(30.62, -1.5, 1.52), to=(28.75, -3.35, 1.36), lens=42, day="1939-04-21", hour=9.0, sky="blue", focus=(2.8, 1.3)),
    square=dict(at=(62.5, 22.0, 1.65), to=(38.0, 0.0, 7.0), lens=29, **SUN),
    sea=dict(at=(21.0, 32.0, 1.65), to=(25.5, 4.0, 5.6), lens=26, **SUN),
    west=dict(at=(68.0, -7.5, 1.65), to=(42.5, -7.5, 5.6), lens=28, day="1939-03-21", hour=15.5, sky="blue"),
    tower=dict(at=(53.0, 13.5, 1.6), to=(43.4, 4.6, 7.0), lens=32, **SUN),
    portal=dict(at=(45.4, 14.2, 1.6), to=(41.3, 6.4, 3.7), lens=55, **SUN),
    balcony=dict(at=(47.5, 14.0, 1.6), to=(40.6, 6.6, 6.9), lens=70, **SUN),
    eye=dict(at=(33.0, 14.5, 1.6), to=(30.4, 4.9, 6.2), lens=60, **SUN),
    portico=dict(at=(34.6, 2.7, 1.6), to=(8.0, 2.0, 2.0), lens=28, stops=0.6, **SUN),
    porch=dict(at=(42.9, 4.9, 1.6), to=(36.4, -1.2, 2.1), lens=26, stops=1.2, **SUN),
    lobby=dict(at=(35.9, -1.35, 1.6), to=(29.0, -5.4, 1.9), lens=22, stops=5.0, **SUN),
    desk=dict(at=(33.2, -0.9, 1.5), to=(29.0, -2.4, 1.3), lens=40, stops=5.0, **SUN),
    salone=dict(at=(37.2, 5.4, 7.2), to=(41.6, 0.6, 7.05), lens=22, stops=5.8, trim=3.6, **SUN),
    hearth=dict(at=(42.9, 3.4, 7.0), to=(36.3, 1.6, 6.7), lens=24, stops=5.4, **SUN),
    restaurant=dict(at=(27.7, -6.5, 1.65), to=(15.0, -2.6, 1.35), lens=22, stops=6.2, trim=1.2, **SUN),
    bedroom=dict(at=(36.95, -13.5, 6.75), to=(42.0, -10.9, 6.1), lens=21, stops=4.0, trim=3.5, day="1939-03-21", hour=15.5, sky="blue"),
    air=dict(at=(74.0, 36.0, 26.0), to=(31.0, -5.0, 3.0), lens=36, **SUN),
    back=dict(at=(12.0, -34.0, 11.0), to=(31.0, -11.0, 4.0), lens=28, day="1939-05-21", hour=17.25, sky="clear"),
)
SHOTS = [
    dict(shot="hotel-1-square", site="hotel", ease=0.4, light=SUN, keys=[
        # The palm stands before the tower at first and slides off it as the camera comes round, so that door, balcony and flag are uncovered.
        (0, (53.4, 32.0, 1.68), (39.5, -0.3, 6.4), 30), (4.5, (49.0, 30.9, 1.66), (39.2, -0.1, 6.8), 30), (10, (45.6, 29.6, 1.65), (38.9, 0.0, 7.5), 30)]),
    dict(shot="hotel-2-porch", site="hotel", ease=0.4, light=dict(SUN, exposure=0.5), keys=[
        (0, (42.6, 11.2, 1.66), (39.6, 4.4, 3.2), 28), (4.5, (40.9, 7.4, 1.65), (38.0, 0.6, 2.5), 28), (9, (39.9, 3.4, 1.65), (36.4, -1.3, 1.9), 28)]),
    dict(shot="hotel-3-portico", site="hotel", ease=0.4, light=dict(SUN, exposure=0.4), keys=[
        (0, (34.4, 3.1, 1.65), (20.0, 2.6, 2.2), 28), (8, (28.2, 3.1, 1.65), (8.0, 2.4, 2.1), 28)]),
    dict(shot="hotel-4-salone", site="hotel", light=dict(SUN, exposure=2.4), keys=[
        (0, (37.4, -0.2, 7.15), (41.5, 4.4, 6.8), 22), (4, (39.0, 1.2, 7.15), (42.4, 5.4, 6.8), 22), (8, (40.1, 3.3, 7.15), (40.4, 8.4, 6.9), 23)]),
    dict(shot="hotel-5-restaurant", site="hotel", light=dict(SUN, exposure=2.6), keys=[
        (0, (27.7, -3.95, 1.65), (15.0, -3.4, 1.4), 24), (10, (21.6, -3.95, 1.62), (12.6, -3.2, 1.35), 24)]),
]


# Materials -----------------------------------------------------------------

def sums(t, op, a, b=None, clamp=False):
    m = t.add("ShaderNodeMath", operation=op, use_clamp=clamp)
    for v, s in zip((a, b), m.inputs):
        if v is None:
            continue
        if hasattr(v, "is_output"):
            t.links.new(v, s)
        else:
            s.default_value = v
    return m.outputs[0]


def cementine(name, ground, star, corner, line="4f4a44", kind="star", size=0.20, rough=0.30, turn=0.0):
    """Pressed cement tiles, 20 cm square, each carrying the same inlaid figure."""
    t = M.Tree(name)
    at = t.place(1 / size)
    if turn:
        r = t.add("ShaderNodeVectorRotate")
        r.inputs["Angle"].default_value = turn
        t.link(at, r.inputs[0])
        at = r
    cell = t.add("ShaderNodeVectorMath", operation="FLOOR")
    t.link(at, cell.inputs[0])
    each = t.add("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    t.link(cell, each.inputs[0])
    part = t.add("ShaderNodeSeparateXYZ")
    t.link(at, part.inputs[0])
    x, y = (sums(t, "ABSOLUTE", sums(t, "SUBTRACT", sums(t, "FRACT", part.outputs[i]), 0.5)) for i in (0, 1))
    far = sums(t, "MAXIMUM", x, y)
    lozenge = sums(t, "ADD", x, y)
    cx, cy = sums(t, "SUBTRACT", 0.5, x), sums(t, "SUBTRACT", 0.5, y)
    round_ = sums(t, "SQRT", sums(t, "ADD", sums(t, "MULTIPLY", cx, cx), sums(t, "MULTIPLY", cy, cy)))
    soft = lambda v, edge: sums(t, "MULTIPLY", sums(t, "SUBTRACT", edge, v), 60, True)
    c = M.srgb(ground)
    if kind == "star":
        low = sums(t, "MINIMUM", x, y)
        ray = sums(t, "ADD", far, sums(t, "MULTIPLY", low, 2.1))
        c = t.mix(c, M.srgb(line), soft(round_, 0.265))
        c = t.mix(c, M.srgb(corner), soft(round_, 0.235))
        c = t.mix(c, M.srgb(line), soft(ray, 0.44))
        c = t.mix(c, M.srgb(star), soft(ray, 0.40))
    elif kind == "lozenge":
        c = t.mix(c, M.srgb(corner), sums(t, "SUBTRACT", 1, soft(lozenge, 0.5)))
        c = t.mix(c, M.srgb(line), sums(t, "MULTIPLY", soft(lozenge, 0.29), 1))
        c = t.mix(c, M.srgb(star), soft(lozenge, 0.255))
    fleck, cloud = t.noise(t.place(), 210, 3), t.noise(t.place(), 7, 4)
    c = t.mix(c, t.mix((0.90, 0.90, 0.90, 1), (1.06, 1.06, 1.06, 1), each.outputs[0]), 1.0, "MULTIPLY")
    c = t.mix(c, t.mix((0.90, 0.89, 0.87, 1), (1.06, 1.06, 1.06, 1), t.ramp(cloud.outputs[0], 0.3, 0.7)), 1.0, "MULTIPLY")
    c = t.mix(c, (0.82, 0.81, 0.79, 1), t.ramp(fleck.outputs[0], 0.60, 1.0), "MULTIPLY")
    joint = sums(t, "MULTIPLY", sums(t, "SUBTRACT", far, 0.4925), 300, True)
    s = t.shader(None, rough)
    t.links.new(t.mix(c, M.srgb("8c8579"), joint), s.inputs["Base Color"])
    t.links.new(t.mix((rough,) * 3 + (1,), (rough + 0.22,) * 3 + (1,), cloud.outputs[0]), s.inputs["Roughness"])
    t.link(t.bump(sums(t, "SUBTRACT", 1, joint), 0.5, 0.0014), s.inputs["Normal"])
    return t.mat


def poros(name, light, mid, dark):
    """The figured brown sandstone of the tower portals: swirling bands, a coarse grain, each block its own tone."""
    t = M.Tree(name)
    at = t.place()
    each = t.add("ShaderNodeNewGeometry")
    push = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    push.inputs[1].default_value = (7.0, 5.0, 9.0)
    t.links.new(each.outputs["Random Per Island"], push.inputs[0])
    t.link(at, push.inputs[2])
    swirl = t.noise(push, 1.3, 3, 0.5)
    bend = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    bend.inputs[1].default_value = (0.9,) * 3
    t.links.new(swirl.outputs["Color"], bend.inputs[0])
    t.link(push, bend.inputs[2])
    long = t.add("ShaderNodeMapping")
    long.inputs["Scale"].default_value = (1.6, 1.6, 11.0)
    t.link(bend, long.inputs[0])
    band, pit, sand = t.noise(long, 1.0, 5, 0.62), t.noise(at, 28, 5, 0.7), t.noise(at, 230, 3, 0.7)
    tone = t.mix(M.srgb(light), M.srgb(mid), t.ramp(each.outputs["Random Per Island"], -0.1, 1.05))
    c = t.mix(tone, M.srgb(dark), t.ramp(band.outputs[0], 0.50, 0.92))
    c = t.mix(c, (0.70, 0.66, 0.60, 1), t.ramp(pit.outputs[0], 0.60, 0.95), "MULTIPLY")
    c = t.mix(c, t.mix((0.86, 0.86, 0.86, 1), (1.1, 1.1, 1.1, 1), sand.outputs[0]), 1.0, "MULTIPLY")
    s = t.shader(None, 0.88)
    t.links.new(c, s.inputs["Base Color"])
    t.link(t.bump(sand.outputs[0], 0.4, 0.002, t.bump(pit.outputs[0], 0.55, 0.008, t.bump(band.outputs[0], 0.25, 0.012))), s.inputs["Normal"])
    return t.mat


def cloth(name, hexa, through=0.45, weave=700):
    """Thin cloth that glows a little when light stands behind it."""
    t = M.Tree(name)
    at = t.place()
    n = t.noise(at, weave, 2)
    c = t.mix(M.shade(M.srgb(hexa), 0.94), M.srgb(hexa), n.outputs[0])
    face, back, m = t.add("ShaderNodeBsdfDiffuse"), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    m.inputs[0].default_value = through
    for q in (face, back):
        t.links.new(c, q.inputs[0])
    t.link(face, m.inputs[1])
    t.link(back, m.inputs[2])
    t.link(m, t.out.inputs[0])
    return t.mat


def blockglass(name):
    t = M.Tree(name)
    clear, face, m = t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeBsdfGlossy"), t.add("ShaderNodeMixShader")
    clear.inputs[0].default_value = M.srgb("d9ebe4")
    face.inputs["Roughness"].default_value = 0.08
    m.inputs[0].default_value = 0.12
    t.link(clear, m.inputs[1])
    t.link(face, m.inputs[2])
    t.link(m, t.out.inputs[0])
    return t.mat


def palette():
    return dict(
        wall=M.plaster("Hotel white render", "ece6d8"),
        inside=rooms.wall("Room white"),
        warm=rooms.wall("Lobby cream", "efe5cd"),
        sage=rooms.wall("Salone pale green", "e6e9dc"),
        rose=rooms.wall("Bedroom wash", "eee1d0"),
        stucco=rooms.wall("Plaster cornice", rooms.CEILING),
        ochre=M.plaster("Ochre field", FIELD, grain=1.1, dust=0),
        frame=M.plaster("Ochre surround", "a68857", grain=0.8, dust=0.2),
        trim=M.plaster("Oxide red coping", COPING, rough=0.75, dust=0),
        string=M.plaster("Stone-coloured string", "9a7c5a", rough=0.8, dust=0),
        poros=poros("Portal sandstone", "b89d75", "9f825b", "80664a"),
        gap=M.ground("Portal joint", "7d6b50", "62523c", height=0.002),
        kerb=M.stone("Threshold stone", "d3c9b4", "b6aa92", rough=0.7),
        pave=M.tiles("Pavement cement", "b9ad97", "b2a690", 0.25, 0.75, "8f8672", plain=True),
        shutter=M.paint("Shutter brown", "5c3d28", 0.5),
        joinery=M.paint("Ivory joinery", "e4dcc6", 0.36),
        sash=M.paint("Brown sashes", "56392a", 0.38),
        door=rooms.veneer("Chestnut door", "8a5a34"),
        walnut=rooms.veneer("Walnut", "8c5f3a"),
        beech=M.paint("Bent beech", "6a3c20", 0.28),
        rail=M.paint("Pale tube", "dcd8cb", 0.34, 0.25),
        iron=M.paint("Black iron", "1f2122", 0.45, 0.4),
        chrome=M.paint("Nickelled tube", "c9c9c4", 0.16, 1.0),
        brass=M.paint("Brass", "a88746", 0.28, 0.9),
        milk=M.paint("Opal glass", "f4f0e4", 0.18),
        leather=arredi.hide("Oxblood leather", "5a2320"),
        green=arredi.hide("Green leather", "33473a"),
        webbing=cloth("Webbing", "a8926a", 0.0, 900),
        baize=M.paint("Billiard cloth", "1f5a3a", 0.95),
        ivory=M.paint("Ivory", "ece2c8", 0.14),
        marble=M.marble("White marble", ("e6e2d8",), 0.13, keep=0.75, wear=0.15),
        slate=M.paint("Dark marble", "2c2b2a", 0.14),
        soot=soot(),
        ash=M.plaster("Wood ash", "a39c91", 1.0, 0.8, 0),
        logbark=M.plaster("Olive log bark", "6a6052", 0.96, 2.4, 0),
        logend=M.paint("Sawn olive wood", "a98455", 0.85),
        linen=M.plaster("Table linen", "f4f1e8", 0.95, 0.2, 0),
        tulle=cloth("Tulle", "f6f2e6", 0.62),
        curtain=cloth("Heavy curtain", "dccfae", 0.22, 500),
        cover=cloth("Bed cover", "8f9f94", 0.02, 420),
        carpet=cloth("Carpet", "74443a", 0.0, 260),
        dado=rooms.oil("Oil-painted dado", "b9c0a4"),
        paper=M.paint("Paper", "efe7d2", 0.8),
        china=M.paint("White china", "f3f1ea", 0.12),
        bottle=M.paint("Green bottle", "20382a", 0.08),
        amber=M.paint("Amber bottle", "6a3a14", 0.08),
        mirror=M.paint("Mirror", "e8ebea", 0.0, 1.0),
        glass=M.glass(),
        blocks=blockglass("Glass block"),
        roof=M.roofing("Roof screed"),
        lead=M.paint("Zinc sheet", "8f918f", 0.45, 0.8),
        portico=M.tiles("Portico tile", "d3c8b2", "b7a688", 0.20, 0.36),
        band=rooms.terrazzo("Border tile", rooms.REDS, 0.20),
        hall=cementine("Lobby tile", "ddd2ba", "84463a", "56655a"),
        dining=cementine("Restaurant tile", "ded4be", "566c6c", "a98360", kind="lozenge"),
        saloon=cementine("Salone tile", "e4dcc8", "a8823f", "3f5a52"),
        sleep=cementine("Bedroom tile", "ded3bd", "ad7658", "98a18f", kind="lozenge"),
        plain=M.tiles("Corridor tile", "cfc4ab", "9a5b43", 0.20, 0.32),
        ink=M.paint("Ink", "221f1d", 0.5),
        leaf=M.paint("Bay leaf", "3d5230", 0.55),
        clay=M.paint("Glazed pot", "9a5a3a", 0.4),
    )


# Mouldings -----------------------------------------------------------------

def sphere(b, p, r, mat, steps=14):
    b.turned(p[0], p[1], [(r * sin(pi * k / steps), p[2] - r * cos(pi * k / steps)) for k in range(steps + 1)], mat, 18)


def firelog(b, a, c, r, seed, sides=18, steps=13):
    """A length of olive wood with its bark on, crooked and knotty, sawn at both ends."""
    from mathutils import noise
    d = (c - a).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    rings = []
    for i in range(steps):
        t = i / (steps - 1)
        p = a.lerp(c, t) + (u * noise.noise(Vector((t * 2.1, seed, 0))) + w * noise.noise(Vector((t * 2.1, seed, 7)))) * 0.030 * sin(pi * t)
        ring = []
        for k in range(sides):
            q = u * cos(2 * pi * k / sides) + w * sin(2 * pi * k / sides)
            ring.append(p + q * r * (1 + 0.20 * noise.noise(q * 1.1 + Vector((seed, t * 3.5, 0))) + 0.10 * noise.noise(q * 3.1 + Vector((0, t * 11, seed)))))
        rings.append(ring)
    for p, q in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            b.face([p[k], p[j], q[j], q[k]], "logbark")
    b.face(list(reversed(rings[0])), "logend")
    b.face(rings[-1], "logend")


def soot():
    """The back of an open fire: matt black, brushed brown in places, with a little grey ash dust low down."""
    t = M.Tree("Soot")
    at = t.place()
    patch, fine = t.noise(at, 3.4, 5, 0.6), t.noise(at, 90, 4, 0.7)
    c = t.mix(M.srgb("1b1816"), M.srgb("3b332b"), t.ramp(patch.outputs[0], 0.46, 0.74))
    c = t.mix(c, t.mix((0.75, 0.75, 0.75, 1), (1.3, 1.3, 1.3, 1), fine.outputs[0]), 1.0, "MULTIPLY")
    s = t.shader(None, 0.97)
    s.inputs["Specular IOR Level"].default_value = 0.15
    t.links.new(c, s.inputs["Base Color"])
    t.links.new(t.bump(fine.outputs[0], 0.5, 0.003).outputs[0], s.inputs["Normal"])
    return t.mat


def roll(b, path, points, r, d, mat, sides=14):
    """A half-buried round moulding along (s, z) points, with clean corners."""
    p = [path.map(s, z, d) for s, z in points]
    for q0, q1 in zip(p, p[1:]):
        b.tube([q0, q1], r, mat, sides)
    for q in p[1:-1]:
        sphere(b, q, r * 0.999, mat)


def half_round(r, z, k=10):
    return [(-0.02, z - r)] + [(r * sin(pi * i / k), z - r * cos(pi * i / k)) for i in range(k + 1)] + [(-0.02, z + r)]


def coping(b, path, t, z, high, mat, inner=0.03):
    """The heavy rounded coping of the photographs, over a small square fillet."""
    r = (high - 0.075) / 2
    top = [(0.05 + r * sin(pi * i / 10), z + 0.075 + r - r * cos(pi * i / 10)) for i in range(11)]
    b.profile(path, [(-t - inner, z), (0.022, z), (0.022, z + 0.045), (0.05, z + 0.045)] + top + [(-t - inner, z + high)], mat)


def surround(b, path, s, z, w, h, wide, out, mat, sill=False):
    """A flat raised band round an opening."""
    whole = box(s - w / 2 - wide, z - (wide if sill else 0), s + w / 2 + wide, z + h + wide)
    b.panel(path, whole.difference(rect(s, z, w, h).union(box(s - w / 2, z - 1, s + w / 2, z + 0.01) if not sill else rect(s, z, w, h))), out, 0.0, mat, mat, mat, mat)


def ring(b, path, s, z, r, wide, out, mat):
    b.panel(path, disc(s, z, r + wide, 48).difference(disc(s, z, r, 48)), out, 0.0, mat, mat, mat, mat, step=9)


def segment(c, half, deep, along, start=0.0, n=22):
    """Plan of a round-fronted slab: 'along' maps (offset, projection) to plan metres."""
    r = (half * half + (deep - start) ** 2) / (2 * (deep - start)) if deep > start else 1
    a = atan2(half, r - (deep - start))
    pts = [(r * sin(-a + 2 * a * k / n), start + r * cos(-a + 2 * a * k / n) - (r - (deep - start))) for k in range(n + 1)]
    return [along(c + u, max(v, 0.0)) for u, v in pts]


def cornice(b, path, z, mat, size=0.16):
    """A run plaster cornice: fillet, hollow and round. The path keeps the room on its right."""
    k = size
    hollow = [(0.30 * k + 0.55 * k * (1 - cos(pi / 2 * i / 6)), z - k + 0.12 * k + 0.62 * k * sin(pi / 2 * i / 6)) for i in range(7)]
    pts = [(-0.01, z - k), (0.18 * k, z - k), (0.18 * k, z - 0.90 * k), (0.30 * k, z - 0.90 * k)] + hollow + \
          [(1.0 * k, z - 0.26 * k), (1.0 * k, z - 0.14 * k), (1.16 * k, z - 0.14 * k), (1.16 * k, z + 0.01), (-0.01, z + 0.01)]
    b.profile(path, pts, mat)


def louvres(b, a, c, z, h, mat, out):
    """One louvred shutter leaf between two plan points. Its slats shed water towards out."""
    p = Path.poly([a, c])
    n = p.frame(0.01)[1]
    if n[0] * out[0] + n[1] * out[1] < 0:
        p = Path.poly([c, a])
    w = p.length
    st, mid = 0.055, z + h * 0.42
    cut = [box(st, z + 0.12, w - st, mid - 0.03), box(st, mid + 0.03, w - st, z + h - 0.07)]
    b.panel(p, box(0.002, z, w - 0.002, z + h).difference(unary_union(cut)), 0.017, -0.017, mat, mat, mat, mat)
    for q in cut:
        _, z0, _, z1 = q.bounds
        n = int((z1 - z0) / 0.044)
        for k in range(n):
            y = z0 + (k + 0.5) * (z1 - z0) / n
            b.profile(p, [(-0.010, y + 0.032), (-0.016, y + 0.030), (0.010, y - 0.032), (0.016, y - 0.030)], mat, st - 0.004, w - st + 0.004)


def french(wood, panes, path, s, z, w, h, d=-0.20, rows=4, swing=0.0, mat="joinery"):
    """A pair of glazed doors with a solid foot. swing opens one leaf inwards, in degrees."""
    f, st, foot = 0.05, 0.075, 0.42
    wood.panel(path, rect(s, z, w, h).difference(rect(s, z - 0.01, w - 2 * f, h - f + 0.01)), d + 0.035, d - 0.035, mat, mat, mat, mat)
    each = (w - 2 * f) / 2
    for k in (-1, 1):
        hinge = path.map(s + k * each, z, d)
        free = path.map(s, z, d)
        if swing and k > 0:
            _, m = path.frame(s)
            u = Vector((free.x - hinge.x, free.y - hinge.y, 0)).normalized()
            into = Vector((-m[0], -m[1], 0))
            a = radians(swing)
            free = hinge + (u * cos(a) + into * sin(a)) * each
        ends = [(hinge.x, hinge.y), (free.x, free.y)]
        leaf = Path.poly(ends if k > 0 else ends[::-1])
        shape = box(0.003, z + 0.008, each - 0.002, z + h - f - 0.004)
        light = box(st, z + foot, each - st, z + h - f - 0.09)
        bars = unary_union([box(0, light.bounds[1] + (light.bounds[3] - light.bounds[1]) * i / rows - 0.012, each,
                                light.bounds[1] + (light.bounds[3] - light.bounds[1]) * i / rows + 0.012) for i in range(1, rows)])
        low = box(st, z + 0.12, each - st, z + foot - 0.09)
        wood.panel(leaf, shape.difference(light.difference(bars)).difference(low), 0.021, -0.021, mat, mat, mat, mat)
        wood.panel(leaf, low.buffer(0.004), 0.009, -0.009, mat, mat, mat, mat)
        panes.panel(leaf, light.buffer(0.004, join_style=2), 0.002, -0.002, "glass", "glass", "glass", "glass")
        if k > 0:
            grip = each - 0.04
            for side in (0.03, -0.03):
                wood.tube([leaf.map(grip, z + 1.05, 0), leaf.map(grip, z + 1.05, side * 1.6), leaf.map(grip - 0.10, z + 1.05, side * 1.7)], 0.008, "brass", 8)


def drape(b, p0, p1, z0, z1, mat, rnd, folds=9.0, deep=0.045, pinch=0.0):
    """A curtain hanging in uneven folds between two plan points."""
    a, c = Vector((*p0, 0)), Vector((*p1, 0))
    n = c - a
    long = n.length
    u = n / long
    side = Vector((-u.y, u.x, 0))
    count = max(24, int(long * folds * 9))
    phase, wob = rnd.uniform(0, 6), [rnd.uniform(0.6, 1.3) for _ in range(40)]
    rows = 7
    grid = []
    for i in range(count + 1):
        q = i / count
        w = q * long * folds
        amp = deep * wob[int(w) % 40]
        col = []
        for j in range(rows + 1):
            t = j / rows
            z = z1 + (z0 - z1) * t
            gather = 1 - pinch * (1 - abs(2 * t - 1.1)) if pinch else 1
            along = q * long * gather
            out = amp * (0.35 + 0.65 * t ** 0.5) * sin(2 * pi * w / 1.0 * 0.5 + phase) + 0.012 * sin(5 * t + phase + q * 7)
            col.append(a + u * along + side * out + Vector((0, 0, z + (0.004 * sin(w * 3) if j == rows else 0))))
        grid.append(col)
    for g, h in zip(grid, grid[1:]):
        for j in range(rows):
            b.face([g[j], h[j], h[j + 1], g[j + 1]], mat)


def rails(b, line, z, high, rows, posts, mat="rail"):
    """Horizontal tubes on round posts. line is a list of plan points."""
    for k in range(rows):
        r = 0.021 if k == 0 else 0.013
        b.tube([(x, y, z + high * (1 - k / rows)) for x, y in line], r, mat, 10)
    n = len(line) - 1
    for u in posts:
        i = u * n
        k = min(int(i), n - 1)
        x, y = (line[k][j] + (line[k + 1][j] - line[k][j]) * (i - k) for j in (0, 1))
        b.tube([(x, y, z - 0.01), (x, y, z + high)], 0.017, mat, 10)
        b.turned(x, y, [(0, z), (0.036, z), (0.036, z + 0.008), (0.018, z + 0.014)], mat, 14)


# Furniture -----------------------------------------------------------------

def place(x, y, z, turn=0.0):
    c, s = cos(radians(turn)), sin(radians(turn))
    return lambda u, v, w=0.0: (x + u * c - v * s, y + u * s + v * c, z + w)


def board(b, at, u0, v0, w0, u1, v1, w1, mat):
    """A box in a turned frame."""
    p = [at(u, v, w) for w in (w0, w1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        b.face([p[i] for i in f], mat)


def cushion(b, at, u0, v0, u1, v1, w, high, mat, n=8, crown=0.35):
    """A padded shape: full in the middle, thin at the edges."""
    def top(i, j, side):
        a, c = 2 * i / n - 1, 2 * j / n - 1
        e = (1 - abs(a) ** 6) * (1 - abs(c) ** 6)
        return at(u0 + (u1 - u0) * (0.5 + a / 2 * (0.97 + 0.03 * e)), v0 + (v1 - v0) * (0.5 + c / 2 * (0.97 + 0.03 * e)),
                  w + high / 2 + side * high / 2 * (max(e, 0) ** 0.35) * (1 - crown + crown * (1 - (a * a + c * c) / 2)))
    for i in range(n):
        for j in range(n):
            b.face([top(i, j, 1), top(i + 1, j, 1), top(i + 1, j + 1, 1), top(i, j + 1, 1)], mat)
            b.face([top(i, j + 1, -1), top(i + 1, j + 1, -1), top(i + 1, j, -1), top(i, j, -1)], mat)


def squab(b, at, u0, v0, u1, v1, w, high, mat, r=0.026, seed=0):
    """A boxed leather pad: flat below, its top a little full and sat in, its edges sewn over a cord."""
    rnd = random.Random(seed)
    dent, tilt = [(rnd.uniform(-0.1, 0.1), rnd.uniform(-0.05, 0.12), rnd.uniform(0.004, 0.011)) for _ in range(2)], rnd.uniform(-0.002, 0.002)
    near = (0, 0.0015, 0.005, 0.011, 0.018, r)
    line = lambda a, c: sorted([a + d for d in near] + [c - d for d in near] + [a + r + (c - a - 2 * r) * k / 11 for k in range(1, 11)])
    us, vs = line(u0, u1), line(v0, v1)
    mu, mv = (u0 + u1) / 2, (v0 + v1) / 2

    def drop(u, v):
        x, y = max(0.0, r - min(u - u0, u1 - u)), max(0.0, r - min(v - v0, v1 - v))
        return r - max(0.0, r * r - min(r, hypot(x, y)) ** 2) ** 0.5

    def corner(u, v):
        """The plan's corners are round as well."""
        x, y = max(0.0, r - min(u - u0, u1 - u)), max(0.0, r - min(v - v0, v1 - v))
        d = hypot(x, y)
        if d <= r or not d:
            return u, v
        return u + (1 if u < mu else -1) * x * (1 - r / d), v + (1 if v < mv else -1) * y * (1 - r / d)

    def top(u, v):
        a, c = (u - mu) / (u1 - mu), (v - mv) / (v1 - mv)
        full = 0.020 * (1 - a ** 2) ** 0.7 * (1 - c ** 2) ** 0.7 - sum(d * exp(-((a - x) / 0.55) ** 2 - ((c - y) / 0.5) ** 2) for x, y, d in dent)
        return at(*corner(u, v), w + high - drop(u, v) + full + tilt * a + 0.0008 * sin(31 * u + 9 * v))
    under = lambda u, v: at(*corner(u, v), w + 0.6 * drop(u, v))
    n, m = len(us), len(vs)
    for i in range(n - 1):
        for j in range(m - 1):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            b.face([top(us[x], vs[y]) for x, y in q], mat)
            b.face([under(us[x], vs[y]) for x, y in q[::-1]], mat)
    rim = [(u, v0) for u in us] + [(u1, v) for v in vs[1:]] + [(u, v1) for u in us[-2::-1]] + [(u0, v) for v in vs[-2:0:-1]]
    for p, q in zip(rim, rim[1:] + rim[:1]):
        b.face([under(*p), under(*q), top(*q), top(*p)], mat)
    for h in (w + 0.6 * r, w + high - r):
        b.tube([at(*corner(u, v), h) for u, v in rim[::1]], 0.0034, mat, 8, closed=True)


def bentwood(b, x, y, z, turn):
    """The Viennese cafe chair, front towards +v."""
    at = place(x, y, z, turn)
    cx, cy, _ = at(0, 0)
    b.turned(cx, cy, [(0, z + 0.445), (0.185, z + 0.445), (0.205, z + 0.450), (0.208, z + 0.462), (0.195, z + 0.470), (0, z + 0.466)], "beech", 28)
    for k in (-1, 1):
        b.tube([at(k * 0.150, 0.150, 0.45), at(k * 0.165, 0.172, 0.22), at(k * 0.185, 0.195, 0)], 0.014, "beech", 8)
    hoop = [at(-0.205, -0.235, 0), at(-0.185, -0.200, 0.22), at(-0.175, -0.185, 0.45), at(-0.185, -0.215, 0.66)]
    hoop += [at(-0.185 * cos(pi * k / 12), -0.225 - 0.045 * sin(pi * k / 12), 0.72 + 0.18 * sin(pi * k / 12)) for k in range(13)]
    hoop += [at(0.185, -0.215, 0.66), at(0.175, -0.185, 0.45), at(0.185, -0.200, 0.22), at(0.205, -0.235, 0)]
    b.tube(hoop, 0.0145, "beech", 8)
    b.tube([at(-0.095, -0.175, 0.45), at(-0.105, -0.205, 0.62)] + [at(-0.105 * cos(pi * k / 10), -0.215 - 0.035 * sin(pi * k / 10), 0.68 + 0.13 * sin(pi * k / 10)) for k in range(11)] +
           [at(0.105, -0.205, 0.62), at(0.095, -0.175, 0.45)], 0.010, "beech", 7)
    b.tube([at(0.150 * cos(pi * k / 12), 0.150 * sin(pi * k / 12), 0.235) for k in range(24)], 0.009, "beech", 7, closed=True)


def easy(b, x, y, z, turn, mat="leather"):
    """A nickelled tube armchair with leather pads, front towards +v."""
    at = place(x, y, z, turn)
    for k in (-1, 1):
        u = k * 0.30
        b.tube(bent([at(u, v, w) for v, w in ((-0.34, 0.013), (0.375, 0.013), (0.375, 0.575), (-0.393, 0.575))], 0.075, 9), 0.0125, "chrome", 18)
        b.tube(bent([at(u * 0.86, v, w) for v, w in ((0.375, 0.390), (-0.315, 0.311), (-0.46, 0.80))], 0.05, 9), 0.0125, "chrome", 18)
        board(b, at, u - 0.022, -0.22, 0.586, u + 0.022, 0.24, 0.606, "beech")
    for v, w, e in ((-0.34, 0.013, 0.30), (0.375, 0.390, 0.30), (-0.393, 0.575, 0.30), (-0.46, 0.80, 0.258), (-0.290, 0.314, 0.258)):
        b.tube([at(-e, v, w), at(e, v, w)], 0.0125, "chrome", 18)
    # Bands of webbing go over the two rails and round under them. The pads lie on the bands.
    seat = lambda u, v, w: at(u, v, w + 0.311 + 0.1145 * (v + 0.315))
    back = lambda u, v, w: at(u, -0.341 - 0.2965 * v + w * 0.959, 0.40 + v + w * 0.284)
    round_ = [(-0.250, -0.0137), (-0.262, -0.0143), (-0.2715, -0.0065), (-0.2722, 0.0035), (-0.2665, 0.0118), (-0.258, 0.0146)]
    over = round_ + [(u, 0.0146 - 0.0060 * (1 - (u / 0.258) ** 2)) for u in (-0.17, -0.085, 0.0, 0.085, 0.17)] + [(-u, w) for u, w in round_[::-1]]
    for hold, starts in ((seat, (-0.250, -0.130, -0.010, 0.110, 0.230)), (back, (0.035, 0.145, 0.255, 0.345))):
        for v in starts:
            for (u, w), (p, q) in zip(over, over[1:]):
                for e, d in ((0.0, 1), (-0.0024, -1)):
                    b.face([hold(*s) for s in ((u, v, w + e), (p, v, q + e), (p, v + 0.050, q + e), (u, v + 0.050, w + e))][::d], "webbing")
    squab(b, seat, -0.253, -0.285, 0.253, 0.352, 0.0152, 0.105, mat, 0.026, round(abs(x) * 1000 + abs(y) * 37))
    squab(b, back, -0.250, 0.030, 0.250, 0.420, 0.0152, 0.085, mat, 0.024, round(abs(x) * 700 + abs(y) * 91))


def low_table(b, x, y, z, r=0.32, high=0.52, top="slate"):
    b.turned(x, y, [(0, z + high - 0.025), (r, z + high - 0.025), (r + 0.006, z + high - 0.012), (r, z + high), (0, z + high)], top, 48)
    for k in range(3):
        a = radians(90 + 120 * k)
        b.tube([(x + 0.9 * r * cos(a), y + 0.9 * r * sin(a), z + high - 0.03), (x + 0.9 * r * cos(a), y + 0.9 * r * sin(a), z + 0.05),
                (x + 0.8 * r * cos(a), y + 0.8 * r * sin(a), z + 0.012), (x, y, z + 0.012)], 0.0115, "chrome", 10)


def table(b, x, y, z, rnd, size=0.82):
    """A restaurant table laid for two under a white cloth."""
    h, half = 0.75, size / 2
    b.turned(x, y, [(0, z), (0.24, z), (0.25, z + 0.02), (0.06, z + 0.06), (0.045, z + 0.12), (0.045, z + 0.68), (0, z + 0.68)], "iron", 24)
    b.slab(box(x - half, y - half, x + half, y + half), z + h - 0.03, z + h, "linen")
    n = 40
    ringed = []
    outline = box(x - half - 0.004, y - half - 0.004, x + half + 0.004, y + half + 0.004).exterior
    for k in range(4 * n):
        q = outline.interpolate(k / (4 * n), normalized=True)
        a = atan2(q.y - y, q.x - x)
        corner = max(0.0, (hypot(q.x - x, q.y - y) - half) / (0.4142 * half))
        wave = 0.010 * sin(k * 0.62) + 0.050 * corner ** 3
        drop = 0.24 + 0.13 * corner ** 4
        ringed.append((q.x, q.y, a, wave, drop))
    m = len(ringed)
    for i in range(m):
        p, q = ringed[i], ringed[(i + 1) % m]
        rows = 4
        pt = lambda r, j: (r[0] + cos(r[2]) * (0.012 + r[3]) * (j / rows) ** 0.8, r[1] + sin(r[2]) * (0.012 + r[3]) * (j / rows) ** 0.8, z + h - 0.004 - r[4] * j / rows)
        for j in range(rows):
            b.face([pt(p, j + 1), pt(q, j + 1), pt(q, j), pt(p, j)], "linen")
    for k in (-1, 1):
        cy = y + k * 0.24
        b.turned(x, cy, [(0, z + h + 0.004), (0.075, z + h + 0.004), (0.125, z + h + 0.018), (0.126, z + h + 0.021), (0.078, z + h + 0.009), (0, z + h + 0.009)], "china", 32)
        for u, wide in ((-0.165, 0.011), (0.16, 0.008), (0.185, 0.011)):
            b.cube(x + u * k - wide, cy - 0.095, z + h + 0.002, x + u * k + wide, cy + 0.095, z + h + 0.005, "chrome")
        b.turned(x + 0.17 * k, cy - 0.19 * k, [(0.030, z + h + 0.002), (0.004, z + h + 0.006), (0.004, z + h + 0.075), (0.030, z + h + 0.10), (0.036, z + h + 0.14), (0.030, z + h + 0.17)], "glass", 20)
        # A folded napkin on the plate.
        a, c = rnd.uniform(0.05, 0.065), rnd.uniform(0.10, 0.13)
        b.face([(x - a, cy - a, z + h + 0.010), (x + a, cy - a, z + h + 0.010), (x, cy, z + h + c)], "linen")
        b.face([(x + a, cy - a, z + h + 0.010), (x + a * 0.4, cy + a, z + h + 0.010), (x, cy, z + h + c)], "linen")
        b.face([(x - a * 0.4, cy + a, z + h + 0.010), (x - a, cy - a, z + h + 0.010), (x, cy, z + h + c)], "linen")
    b.turned(x + 0.02, y, [(0.035, z + h + 0.002), (0.05, z + h + 0.03), (0.03, z + h + 0.09), (0.022, z + h + 0.13), (0.03, z + h + 0.15)], "glass", 20)


def globe(b, x, y, top, z, r=0.17, mat="milk"):
    b.tube([(x, y, top), (x, y, z + r)], 0.008, "brass", 8)
    b.turned(x, y, [(0, top - 0.03), (0.055, top - 0.03), (0.06, top - 0.012), (0.06, top + 0.002)], "brass", 24)
    b.turned(x, y, [(0.055, z + r * 0.93), (0.06, z + r * 0.98), (0.05, z + r * 1.12), (0.0, z + r * 1.14)], "brass", 24)
    b.turned(x, y, [(r * sin(pi * k / 18), z - r * cos(pi * k / 18)) for k in range(18)] + [(0.05, z + r * 0.96)], mat, 36)


def drum(b, x, y, top, r=0.24, high=0.12):
    """A flat opal ceiling light with a brass rim."""
    b.turned(x, y, [(0, top - high), (r * 0.85, top - high), (r, top - high + 0.03), (r, top - 0.02)], "milk", 40)
    b.turned(x, y, [(r + 0.012, top - 0.028), (r + 0.016, top - 0.02), (r + 0.012, top + 0.002)], "brass", 40)


def shutter_door(b, path, s, z, w, h, d, mat="door", panels=((0.16, 0.62), (0.88, 0.95)), out=0.018):
    """A plain panelled room door with a frame and a lever handle."""
    b.panel(path, rect(s, z, w + 0.16, h + 0.08).difference(rect(s, z - 0.02, w - 0.04, h)), out, -0.02, mat, mat, mat, mat)
    leaf = rect(s, z + 0.008, w - 0.05, h - 0.03)
    cut = [box(s - w / 2 + 0.14, z + a, s + w / 2 - 0.14, z + a + c * (h / 2.2)) for a, c in panels]
    b.panel(path, leaf.difference(unary_union(cut)), d + 0.021, d - 0.021, mat, mat, mat, mat)
    b.panel(path, leaf, d + 0.010, d - 0.010, mat, mat, mat, mat)
    for k in (0.021, -0.021):
        g = s + w / 2 - 0.09
        n = 1 if k > 0 else -1
        b.tube([path.map(g, z + 1.03, d + k), path.map(g, z + 1.03, d + k + n * 0.045), path.map(g - 0.11, z + 1.03, d + k + n * 0.05)], 0.009, "brass", 8)


# The building ----------------------------------------------------------------

# The end wall runs 6 cm inside the face of the cinema's, which bends there. Drawn straight it left a slot of 24 cm at the front and stood 20 cm inside the cinema further back.
END = [(sheet_x(e), y) for e, y in ((1.19, SEA), (1.62, survey.back(-8.50, survey.RUN)), (1.50, survey.back(-13.60, survey.RUN)), (1.50, -7.52))]


def outer():
    """The walls of both wings, from the tower round the party line, the court and the back street to the tower."""
    line = lambda *p: [("line", a, b) for a, b in zip(p, p[1:])]
    return Path(*line((E, SEA), *END, (COURT - CURVE, -7.52)), ("arc", (COURT - CURVE, -7.52 - CURVE), CURVE, 90, 0),
                *line((COURT, -7.52 - CURVE), (COURT, STEP), (BLOCK, STEP), (BLOCK, -24.08), (ROUND[0], -24.08)),
                ("arc", ROUND[:2], ROUND[2], -90, 0), *line((ROUND[0] + ROUND[2], ROUND[1]), (ROUND[0] + ROUND[2], -21.86), (WEST, -21.6), (WEST, N)))


def turret():
    """The stair turret's outer wall, from inside the tower's east wall round the nose, along the slant and round the back to the tower's north wall.
    Returns it on the old sheet, with the place of its slant."""
    c, r, a = TURRET["at"], TURRET["r"], radians(TURRET["turn"])
    along, out_ = (cos(a), -sin(a)), (-sin(a), -cos(a))
    round_ = []
    for k in range(41):
        v = radians(130 * (1 - k / 40))
        round_.append(tuple(c[i] + r * (out_[i] * cos(v) - along[i] * sin(v)) for i in (0, 1)))
    end = tuple(round_[-1][i] + TURRET["long"] * along[i] for i in (0, 1))
    pts = [q for q in round_ if q[0] < 35.27] + [end, (end[0], TURRET["north"]), (TURRET["west"], TURRET["north"]), (TURRET["west"], -10.40)]
    pts = [(sheet_x(x), survey.back(y, survey.RUN)) for x, y in pts]
    q = Path.poly(pts)
    return q, q.at[len(pts) - 5], (q.at[len(pts) - 4] - q.at[len(pts) - 5]) / TURRET["long"]


def plan():
    """The outline above as an area, and with the tower."""
    arc = [(ROUND[0] + ROUND[2] * cos(radians(a)), ROUND[1] + ROUND[2] * sin(radians(a))) for a in range(-90, 1, 6)]
    turn = [(COURT - CURVE * (1 - cos(radians(a))), -7.52 - CURVE * (1 - sin(radians(a)))) for a in range(90, -1, -6)]
    wings = Polygon([(E, SEA), *END] + turn + [(COURT, STEP), (BLOCK, STEP), (BLOCK, -24.08)] + arc +
                    [(ROUND[0] + ROUND[2], -21.86), (WEST, -21.6), (WEST, N), CUT[1], CUT[0]])
    return wings, Polygon([(W, S), (E, S), *CUT, (W, N)])


def runs(length, gaps):
    """The stretches of a wall left between gaps."""
    s, out = 0.0, []
    for a, b in sorted(gaps):
        if a > s + 0.02:
            out.append((s, a))
        s = max(s, b)
    return out + ([(s, length)] if length > s + 0.02 else [])


def build(key="hotel"):
    scene = bpy.context.scene
    group = bpy.data.collections.new("Albergo Roma")
    scene.collection.children.link(group)
    mats = palette()
    rnd = random.Random(1938)
    walls = Body("Walls", group, 0.010)
    trims = Body("Copings, bands and slabs", group, 0.006)
    stones = Body("Portal stone", group, 0.006)
    wood = Body("Joinery", group, 0.002)
    blinds = Body("Louvred shutters", group)
    panes = Body("Glazing", group)
    tubes = Body("Rails", group)
    floors, outside = Body("Floors and roofs", group), Body("Pavement", group)
    inner = Body("Rooms", group, 0.006)
    soft = Body("Curtains and cloth", group)
    fit = Body("Furniture", group, 0.004)
    small = Body("Lamps, chairs and tableware", group)
    # Set out in measured metres.
    beads, feet, laid = Body("Mouldings of the arcade", group), Body("Plinths", group, 0.012), Body("Arcade floor", group, 0.003)
    steps, flights, hands = Body("Steps and sills", group, 0.008), Body("Stair", group, 0.004), Body("Stair rails", group)

    wings(walls, trims, wood, blinds, panes, tubes, soft, rnd)
    tower(walls, trims, stones, wood, panes, tubes, small, soft, rnd)
    portico(walls, trims, floors, wood, panes, small, soft, rnd)
    foot(beads, feet, laid, steps, stones, outside)
    decks(walls, trims, floors, panes, wood)
    lobby(inner, fit, small, rnd)
    stair(flights, hands)
    salone(inner, wood, fit, small, soft, rnd)
    restaurant(inner, wood, fit, small, rnd)
    billiards(inner, fit, small)
    reading(inner, fit, small, rnd)
    bedrooms(inner, wood, fit, small, soft, rnd)
    objects = [b.make(mats, outward=True) for b in (walls, trims, wood, blinds, panes, tubes, floors, inner, soft, fit, small)]
    for b in (beads, stones, steps, flights, hands, feet, laid, outside):
        o = b.make(mats, outward=True)
        o["surveyed"] = True
        if b in (feet, laid, outside):
            # Drawn on the level, then let down on to the pavement, which falls towards the tower.
            for v in o.data.vertices:
                v.co.z += ground(v.co.x, v.co.y)
            light(o.data)
        objects.append(o)
    arredi.hotel(group, F0, FS, N + THICK + 0.22, SEATS)
    return group, mats, objects


def window(trims, wood, blinds, panes, soft, rnd, path, s, z, w, h, deep, state, out=0.045, wide=0.20):
    """One French window: raised ochre surround, louvred shutters, glazed doors and a curtain."""
    surround(trims, path, s, z, w, h, wide, out, "frame")
    french(wood, panes, path, s, z + 0.005, w, h - 0.005, -0.33, swing=state.get("in", 0), mat="sash")
    # Louvred shutters in four narrow leaves that fold back into the reveal.
    leaf, away = (w - 0.02) / 4, path.frame(s)[1]
    for k, fold in zip((-1, 1), state["shut"]):
        a = radians(fold)
        root, knee, free = (path.map(s + k * (w / 2 - 0.012 - u), 0, -0.035 - v) for u, v in ((0, 0), (leaf * cos(a), leaf * sin(a)), (2 * leaf * cos(a) + 0.038 * sin(a), 0.0)))
        louvres(blinds, root[:2], knee[:2], z + 0.02, h - 0.03, "shutter", away)
        louvres(blinds, knee[:2] if fold < 80 else path.map(s + k * (w / 2 - 0.050 - leaf * cos(a)), 0, -0.035 - leaf)[:2], free[:2], z + 0.02, h - 0.03, "shutter", away)
        for y in (0.3, h - 0.35):
            blinds.tube([(root.x, root.y, z + y - 0.05), (root.x, root.y, z + y + 0.05)], 0.010, "iron", 8)
    q = lambda t: tuple(path.map(s + t, 0, -deep - 0.12))[:2]
    open_ = state.get("tulle", 0.5)
    drape(soft, q(-w / 2 - 0.12), q(-0.02 - (1 - open_) * w * 0.38), z + 0.03, z + h + 0.12, "tulle", rnd, 11, 0.022)
    drape(soft, q(0.02 + (1 - open_) * w * 0.33), q(w / 2 + 0.12), z + 0.03, z + h + 0.12, "tulle", rnd, 11, 0.022)
    soft.tube([(*q(-w / 2 - 0.3), z + h + 0.14), (*q(w / 2 + 0.3), z + h + 0.14)], 0.013, "brass", 10)


def wings(walls, trims, wood, blinds, panes, tubes, soft, rnd):
    u = outer()
    a = u.at[len(END) - 2:]
    sea, west = lambda x: E - x, lambda y: a[-2] + (y + 21.6)
    holes = []
    w, h, high = 1.20, 2.25, 2.34                      # the doors to the sea stand 9 cm higher than those to the west
    # Portico openings under the windows. The last bay runs through to the cinema's own portico.
    holes += [box(sea(sheet_x(x1)), -1, sea(sheet_x(x0)), HEAD) for x1, x0 in SPANS]
    holes += [box(sea(4.16), -1, sea(PARTY + 0.12), 3.69)]
    holes += [box(west(survey.back(y0, survey.RUN)), -1, west(survey.back(y1, survey.RUN)), HEAD) for y0, y1 in WAYS]
    end = a[-3] + (WEST - ROUND[0] - ROUND[2]) / 2
    holes += [box(end - 1.7, -1, end + 1.7, HEAD)]
    # Upper windows.
    holes += [rect(sea(x), F1 - 0.03, w, high + 0.03) for x in ROOMS + [LAST]] + [eye(sea, x, survey.ALONG, EYE, 0.40) for x in EYES]
    lights = [y + k * 0.885 for y in PAIRS for k in (-1, 1)]
    holes += [rect(west(y), F1 - 0.03, 1.17, h + 0.03) for y in lights]
    # The long back of the sea wing and the street behind stand in no photograph: inferred.
    rear = []
    for x in (3.4, 7.0, 10.6, 14.2, 17.8, 21.4, 25.0):
        rear.append((a[2] + x - PARTY, 6.10, 0.95, 1.40))
        if x < 20:                                     # the kitchen stands against the others
            rear.append((a[2] + x - PARTY, 1.50, 1.10, 1.40))
    rear.append((a[2] + 29.10 - PARTY, 6.60, 1.20, 2.10))
    for x in (26.8, 28.9, 32.0, 34.5):
        rear += [(a[7] + x - BLOCK, 6.10, 0.95, 1.40)] + ([(a[7] + x - BLOCK, 1.50, 1.10, 1.40)] if x != 28.9 else [])
    # To the court they are read off the photograph of 1940: two glazed doors on to the kitchen's roof, small lights, a round one, and two windows in the block.
    yard, north = lambda y: a[4] + (-7.52 - CURVE - y), lambda y: a[6] + (STEP - y)
    rear += [(yard(-11.72), 6.34, 0.81, 1.01), (yard(-10.66), 6.76, 0.48, 0.68), (a[5] + COURT - 29.38, 7.81, 0.40, 0.45), (north(-21.07), 5.62, 0.90, 1.81), (north(-20.96), 2.28, 0.78, 2.56)]
    glazed = [(yard(-14.05), 0.90), (yard(-15.45), 0.86)]
    bull = lambda r: eye(yard, -17.39, survey.RUN, 6.93, r, 40)
    holes += [rect(*r) for r in rear] + [rect(a[7] + 28.9 - BLOCK, F0, 1.10, 2.60)] + [rect(s, F1 - 0.03, w_, 2.33) for s, w_ in glazed] + [bull(0.42)]
    walls.wall(u, T, LOW, WALL, holes, back="inside", reveal="wall")

    # The frames, bands and copings seen in the photographs.
    # No shutter shows on the wall in the 1930s photograph, so they fold into the reveals.
    states = [dict(shut=(86, 86), tulle=0.4), dict(shut=(6, 6)), dict(shut=(86, 86), tulle=0.8, **{"in": 70}), dict(shut=(86, 86), tulle=1.0),
              dict(shut=(8, 48)), dict(shut=(86, 86), tulle=0.6)]
    for x, state in zip(ROOMS + [LAST], states + [dict(shut=(86, 86), tulle=0.5)]):
        window(trims, wood, blinds, panes, soft, rnd, u, sea(x), F1, w, high, T, state)
    ledge(trims, u, sea(LAST) - w / 2 - 0.12, sea(LAST) + w / 2 + 0.12, F1 - 0.10, 0.10, 0.10, "wall", into=0.16)
    states = [dict(shut=(86, 86), tulle=0.7), dict(shut=(86, 86), tulle=0.3, **{"in": 60}), dict(shut=(86, 86), tulle=0.5, **{"in": 82}),
              dict(shut=(86, 86), tulle=0.6), dict(shut=(6, 6)), dict(shut=(7, 40))]
    for y, state in zip(sorted(lights, reverse=True), states):
        window(trims, wood, blinds, panes, soft, rnd, u, west(y), F1, 1.17, h, T, state, wide=0.21)
    for x in EYES:
        s, rim = sea(x), lambda r: eye(sea, x, survey.ALONG, EYE, r)
        trims.panel(u, rim(0.61).difference(rim(0.40)), 0.045, 0.0, "frame", "frame", "frame", "frame", step=9)
        wood.panel(u, rim(0.402).difference(rim(0.345)), -0.17, -0.23, "sash", "sash", "sash", "sash")
        cross = unary_union([box(s - 0.011, EYE - 0.5, s + 0.011, EYE + 0.5), box(s - 0.5, EYE - 0.011, s + 0.5, EYE + 0.011)]).intersection(rim(0.35))
        wood.panel(u, cross, -0.18, -0.21, "sash", "sash", "sash", "sash")
        panes.panel(u, rim(0.35), -0.194, -0.198, "glass", "glass", "glass", "glass")
    for s, z, wi, hi in rear:
        casement(wood, panes, u, s, z, wi, hi, 2, 3, -0.16, mat="sash")
        ledge(trims, u, s - wi / 2 - 0.08, s + wi / 2 + 0.08, z - 0.09, 0.07, 0.10, "wall", into=0.16)
    shutter_door(wood, u, a[7] + 28.9 - BLOCK, F0, 1.10, 2.60, -0.12)
    for s, w_ in glazed:
        french(wood, panes, u, s, F1 + 0.005, w_, 2.295, -0.20, rows=4, mat="sash")
    wood.panel(u, bull(0.422).difference(bull(0.365)), -0.16, -0.22, "sash", "sash", "sash", "sash")
    panes.panel(u, bull(0.37), -0.188, -0.192, "glass", "glass", "glass", "glass")

    # Rainwater heads and pipes on the walls no photograph shows (inferred). The court's sunlit wall has none in 1940.
    for s in (a[2] + 5.1, a[2] + 19.6, a[2] + 27.0, a[7] + 0.5, a[7] + 11.0):
        q = lambda t, z, d: u.map(s + t, z, d)
        trims.panel(u, Polygon([(s - 0.09, 9.35), (s + 0.09, 9.35), (s + 0.15, 9.70), (s - 0.15, 9.70)]), 0.22, -0.01, "lead", "lead", "lead", "lead")
        trims.tube([q(0, 9.40, 0.11), q(0, 0.16, 0.11), q(0, 0.02, 0.13), q(0, -0.06, 0.24)], 0.048, "lead", 14)
        for z in (1.6, 3.6, 5.6, 7.6):
            trims.tube([q(0, z, 0.11), q(0, z + 0.05, 0.11)], 0.055, "lead", 14)
            trims.tube([q(0, z + 0.025, -0.02), q(0, z + 0.025, 0.08)], 0.012, "lead", 8)

    # The ochre frames round the upper floor, in measured metres: outer and inner ends, underside and top. To the sea from four pictures of its corner by the tower
    # (34.17 to 34.30) and two of its far end; to the west from two prints, where the tower's corner hides all but the inner edge of the near upright.
    band = lambda a, b, c, d: box(a, 4.84, d, sheet_z(8.38)).difference(box(b, 4.5, c, sheet_z(8.07)))
    along_sea, along_west = (lambda x: sea(sheet_x(x))), (lambda y: west(survey.back(y, survey.RUN)))
    trims.panel(u, band(*(along_sea(x) for x in (34.22, 33.92, 6.64, 6.34))), 0.032, -0.03, "ochre", "ochre", "ochre", "ochre")
    trims.panel(u, band(*(along_west(y) for y in (-27.59, -27.16, -11.97, -11.54))), 0.032, -0.03, "ochre", "ochre", "ochre", "ochre")
    for p0, p1 in ((0.0, sea(PARTY)), (a[6], a[7]), (a[-3], a[-1])):
        trims.profile(u, half_round(0.068, STRING), "string", p0, p1)
    coping(trims, u, T, WALL, 0.26, "trim")

    # Round-fronted balcony slabs and their tubular rails.
    for side, places, wall in (("sea", ROOMS, lambda p, q: (p, SEA + q)), ("west", PAIRS, lambda p, q: (WEST + q, p))):
        half, deep, square, posts = BALCONY[side]
        for x in places:
            trims.slab(Polygon([wall(x + half, -0.05), wall(x - half, -0.05)] + segment(x, half, deep, wall, start=square)), *SLAB, "wall")
            line = [wall(x - half + 0.07, 0.03)] + segment(x, half - 0.07, deep - 0.08, wall, start=square) + [wall(x + half - 0.07, 0.03)]
            rails(tubes, line, SLAB[1], RAIL, 3, posts)


def course(rnd, z0, z1, low, high):
    """The joints of a run of stones between two ends, none of them thinner than half a stone."""
    out = [z0]
    while z1 - out[-1] > 1.5 * high:
        out.append(out[-1] + rnd.uniform(low, high))
    if z1 - out[-1] > high:
        out.append((out[-1] + z1) / 2)
    return out + [z1]


def portal(b, path, c):
    """The sandstone frame of a tower portal, in measured metres: three bands, the middle one 0.20 m behind the outer, the inner
    0.16 m behind that, laid in single stones of a third of a metre with a few cut in two. The joints are those of the photograph of 2022 in size, not one by one."""
    rnd = random.Random(int(c * 10))
    g, edges = 0.0015, [OPENING / 2]
    for wide, _ in BANDS:
        edges.append(edges[-1] + wide)
    for i, (wide, out) in enumerate(BANDS):
        back = -0.523 if i == 0 else -0.03                       # the innermost lines the whole depth of the opening, the others stand before the wall
        u0, u1 = edges[i], edges[i + 1]
        for k in (-1, 1):
            z = course(rnd, LOW, HEADS[i], 0.30, 0.37)
            for z0, z1 in zip(z, z[1:]):
                cuts = [u0, u0 + rnd.uniform(0.18, 0.28), u1] if i == 2 and rnd.random() < 0.4 else [u0, u1]
                for a, d in zip(cuts, cuts[1:]):
                    s0, s1 = sorted((c + k * (a + (g if a > u0 else 0)), c + k * (d - (g if d < u1 else 0))))
                    b.block(path, s0, s1, z0 + g, z1 - g, out, back, "poros")
            s0, s1 = sorted((c + k * (u0 + 0.012), c + k * (u1 - 0.012)))
            b.panel(path, box(s0, LOW, s1, HEADS[i] - 0.012), out - 0.012, back + 0.012, "gap", "gap", "gap", "gap")
        s, z0, z1 = course(rnd, c - u1, c + u1, 0.55, 0.90), HEADS[i], HEADS[i + 1]
        for p, q in zip(s, s[1:]):
            b.block(path, p + g, q - g, z0 + g, z1 - g, out, back, "poros")
        b.panel(path, box(s[0] + 0.012, z0 + 0.012, s[-1] - 0.012, z1 - 0.012), out - 0.012, back + 0.012, "gap", "gap", "gap", "gap")


def tower(walls, trims, stones, wood, panes, tubes, small, soft, rnd):
    p = Path.poly([(W, S), (E, S), *CUT, (W, N)], closed=True)
    sea, east, north, west = (lambda x: W - x), (lambda y: 8.5 + S - y), (lambda x: p.at[3] + x - CUT[1][0]), (lambda y: p.at[4] + y - N)
    cs, cw = sea(40.16), west(2.15)
    # The doors to the two balconies: 1.19 m wide and 3.2 m high in a flat frame of 0.20 m, whose head lies at 8.14; a postcard, the square's print and the wall
    # today agree to 5 cm. They have not been changed.
    sill, head, lintel, wide_ = 5.49, sheet_z(7.95), sheet_z(8.14), 1.255
    field = lambda c: box(c - 2.55, 5.40, c + 2.55, 12.20)
    half, over = (OPENING / 2 + BANDS[0][0] - 0.01) / 0.948, sheet_z(HEADS[1] - 0.01)        # behind the innermost band of the portal
    gate = lambda c: box(c - half, -1, c + half, over)
    holes = [field(c) for c in (cs, cw)] + [box(c - half, 4.0, c + half, over) for c in (cs, cw)]
    bull = lambda r: eye(east, 2.08, survey.RUN, 12.74, r)
    # Two windows to the east with a small round light between them: the square's photograph, a postcard and the air photograph of 1940. The north wall has a
    # window and a round light on the same levels: today's air picture from the north, and the window also on the pencil sheet of the second floor.
    up = [(east(4.28), 0.96), (east(0.70), 0.96), (north(42.36), 0.96)]
    back_ = lambda r: eye(north, 40.01, survey.ALONG, 12.74, r)
    holes += [rect(s, 11.12, w, 1.98) for s, w in up] + [bull(0.40), back_(0.40)]
    # The corner door of the first floor up three steps, and the way in from the turret on the second.
    skew = p.at[2] + 1.06
    holes += [rect(skew, FS, 1.10, 2.70), rect(skew, F2, 1.00, 2.10)]
    holes += [rect(east(3.12), FS - 0.03, 1.28, 1.19)]
    walls.wall(p, THICK, STRING, CROWN - 0.03, holes, back="inside", reveal="wall")
    # At ground level the porch opens into both porticoes, and the hotel's corner door faces the square through it.
    porch = Path.poly([(41.75, N), (W, N), (W, S), (E, S), (E, SEA - T)])
    walls.wall(porch, THICK, LOW, STRING, [gate(2.67 + 2.15 - N), gate(2.67 + 8.5 + W - 40.16)], back="inside", reveal="wall")
    for beam in (Path.poly([(E, SEA - T), (E, 0.10)]), Path.poly([(37.04, N), (41.75, N)])):
        walls.wall(beam, THICK, HEAD, STRING, back="inside", reveal="wall")
    walls.slab(Polygon([(35.70, -2.40), (35.70, 0.20), (36.02, 0.0), (37.02, -2.30)]), 4.462, 4.76, "inside")
    coping(trims, p, THICK, CROWN - 0.03, 0.30, "trim")
    for s, w in up:
        casement(wood, panes, p, s, 11.12, w, 1.98, 2, 3, -0.18, mat="sash")
        ledge(trims, p, s - w / 2 - 0.10, s + w / 2 + 0.10, 11.02, 0.08, 0.10, "wall", into=0.18)
        q = lambda t: tuple(p.map(s + t, 0, -THICK - 0.06))[:2]
        drape(soft, q(-w / 2 - 0.05), q(-0.02), 11.1, 13.15, "tulle", rnd, 11, 0.02)
        drape(soft, q(0.16), q(w / 2 + 0.05), 11.1, 13.15, "tulle", rnd, 11, 0.02)
    for light_ in (bull, back_):
        wood.panel(p, light_(0.402).difference(light_(0.345)), -0.16, -0.22, "sash", "sash", "sash", "sash")
        panes.panel(p, light_(0.35), -0.188, -0.192, "glass", "glass", "glass", "glass")

    corners = [measured(*q) for q in ((W, S), (E, S), (E, N), (W, N))]
    true = Path.poly(corners, closed=True)
    portal(stones, true, corners[0][0] - survey.along(40.16, survey.ALONG))
    portal(stones, true, true.at[3] + survey.along(2.15, survey.RUN) - corners[3][1])
    for c in (cs, cw):
        # The ochre field is sunk 12 cm, with the door and a small sunk panel cut into it.
        cut = [rect(c, sill, wide_, head - sill), rect(c, lintel + 0.01, 1.52, 10.67 - lintel - 0.01)]
        walls.panel(p, field(c).difference(unary_union(cut)), -0.12, -THICK, "ochre", "inside", "ochre", "ochre")
        walls.panel(p, rect(c, lintel, 1.54, 10.68 - lintel), -0.19, -THICK + 0.01, "ochre", "inside", "ochre", "ochre")
        edge = box(c - 2.55, 5.40, c + 2.55, 12.20).difference(box(c - 2.25, 5.0, c + 2.25, 11.90))
        trims.panel(p, edge, -0.045, -0.14, "ochre", "ochre", "ochre", "ochre")
        roll(trims, p, [(c - 2.51, 5.48), (c - 2.51, 12.16), (c + 2.51, 12.16), (c + 2.51, 5.48)], 0.085, -0.025, "ochre", 16)
        whole = rect(c, sill, wide_ + 0.42, lintel - sill).difference(rect(c, sill - 0.01, wide_, head - sill + 0.01))
        trims.panel(p, whole, 0.0, -0.12, "frame", "frame", "frame", "frame")
        state = 58 if c == cs else 0
        french(wood, panes, p, c, sill + 0.03, wide_, head - sill - 0.03, -0.30, rows=5, swing=state, mat="sash")
        # The panel over the door is empty, with a ledge at its foot, as in the photograph of the finished hotel.
        ledge(trims, p, c - 0.56, c + 0.56, lintel, -0.03, 0.27, "inside", into=0.20, lip=0.01)
        # Balcony: short straight returns, then a shallow curve.
        face = lambda u, v: tuple(p.map(c + u, 0, v))[:2]
        pts = segment(0, 2.885, 1.08, face, start=0.32)
        slab = Polygon([face(2.885, -0.10), face(-2.885, -0.10)] + pts).buffer(0)
        trims.slab(slab, 5.47, 5.55, "wall")
        trims.slab(slab.difference(slab.buffer(-0.16, join_style=2).union(Polygon([face(-2.725, -0.2), face(2.725, -0.2), face(2.725, 0.28), face(-2.725, 0.28)]))), 5.55, 5.80, "wall")     # its kerb
        line = [face(-2.81, 0.05), face(-2.81, 0.28)] + segment(0, 2.81, 1.00, face, start=0.30)[1:-1] + [face(2.81, 0.28), face(2.81, 0.05)]
        rails(tubes, line, 5.80, 0.64, 3, (0.042, 0.186, 0.402, 0.598, 0.814, 0.958))
    for pts in ([(37.24, S), (E, S), (E, SEA)], [(W, 5.08), (W, S), (43.10, S)], [(WEST, N), (W, N), (W, -0.78)]):
        q = Path.poly(pts)
        trims.profile(q, half_round(0.068, STRING), "string")

    # The stair turret stands on the slant across the tower's north-east corner, as the pencil sheet of the second floor draws it: a round nose out of the
    # tower's east wall, a wall to the north-east with two tall lights, and a flat roof that runs on over the cut corner of the tower.
    q, s0, k = turret()
    under, top = sheet_z(TURRET["under"]), sheet_z(TURRET["top"])
    sill_, head_ = sheet_z(9.50), sheet_z(12.38)
    tall = [(s0 + k * t, 0.56) for t in TURRET["lights"]]
    walls.wall(q, 0.22, 9.4, under, [rect(s, sill_, w, head_ - sill_) for s, w in tall], back="inside", reveal="wall")
    for s, w in tall:
        casement(wood, panes, q, s, sill_, w, head_ - sill_, 1, 5, -0.11, mat="sash")
    coping(trims, q, 0.22, under, top - under, "trim", inner=0.10)
    lid = unary_union([Polygon([q.map(s, 0, -0.10)[:2] for s in [q.length * i / 400 for i in range(401)]] + [CUT[1], CUT[0]]).buffer(0), Polygon([*CUT, (E, N)])])
    lid = lid.difference(plan()[1].buffer(-0.02, join_style=2))
    walls.slab(lid, under - 0.12, top - 0.05, "wall", under="inside")
    # Tilting skylight over the wooden stair, kept below the parapet.
    trims.slab(box(42.25, 4.25, 43.35, 5.35).difference(box(42.33, 4.33, 43.27, 5.27)), 13.25, 13.52, "wall")
    panes.slab(box(42.30, 4.30, 43.30, 5.30), 13.522, 13.530, "glass")

    # Porch ceiling light and the lamps on either side of the hotel door.
    globe(small, 40.10, 2.15, 4.75, 3.95, 0.22)


def floor_plan():
    """The arcade's floor on the old sheet, and the rooms behind it."""
    x0 = END[0][0]
    behind = Polygon([(x0, 0.10), (E, 0.10), (37.04, -2.40), (37.04, -30), (x0, -30)])
    walk = unary_union([box(x0, 0.0, E + 0.5, SEA), box(37.0, -21.6, WEST, N + 0.5), box(E, N, W, S)]).difference(behind)
    # Kept 15 mm behind the wall faces, so that no two faces share a plane.
    return walk.intersection(walk.union(behind).buffer(-0.015, join_style=2)), behind


def foot(beads, feet, laid, steps, stones, outside):
    """What meets the ground, in measured metres: the arcade's floor on a level with the pavement, the plinth, the steps to the doors and the round mouldings of the openings."""
    lie = lambda shape: transform(lambda x, y: measured(x, y), shape)
    u, (walk, _), (wings_, tower_) = outer(), floor_plan(), plan()
    walk = lie(walk)
    TILED["hotel"] = walk, ground
    # A stone edge, a red border and squares of cement tile. The floor changes its fall at the tower's sides, so it is laid in three parts.
    edge = walk.difference(walk.buffer(-0.32, join_style=2))
    line = walk.buffer(-0.32, join_style=2).difference(walk.buffer(-0.72, join_style=2))
    parts = [box(-5, -9.0, 35.09, 5), box(30, -40, 50, -10.69), box(35.09, -10.69, 50, 5)]
    for part in parts:
        laid.slab(edge.intersection(part), -0.25, 0.0, "kerb")
        laid.slab(line.intersection(part), -0.25, 0.0, "band")
        laid.slab(walk.buffer(-0.72, join_style=2).intersection(part), -0.25, 0.0, "portico")
    # Where the last opening runs through to the cinema's own arcade.
    # The sill between the two floors meets the cinema's tiles on their own line and at their own height, 18 mm up at the west end
    laid.slab(Polygon([(1.26, -4.215), (5.15, -4.215), (5.15, -3.776), (1.26, -4.179)]), -0.25, -0.02, "kerb")
    sill = [(1.26, -4.215, 0.0), (5.15, -4.215, 0.0), (5.15, -3.776, 0.0183), (1.26, -4.179, 0.0)]
    laid.face(sill, "kerb")
    for (x0, y0, z0), (x1, y1, z1) in zip(sill, sill[1:] + sill[:1]):
        laid.face([(x0, y0, -0.02), (x1, y1, -0.02), (x1, y1, z1), (x0, y0, z0)], "kerb")
    whole = unary_union([walk, lie(wings_), lie(tower_)]).buffer(0.02, join_style=2)
    apron = whole.buffer(2.6, join_style=2).difference(whole).difference(box(-9, -40, 5.2, 40)).difference(box(4, -23.5, 31.2, -15.8)).difference(box(4, -40, 25.6, -15.8))
    for part in parts:
        outside.slab(apron.intersection(part), -0.30, -0.004, "pave")
    PAVED["hotel"] = [transform(lambda x, y: survey.hotel_sheet(x, y), q) for q in getattr(apron, "geoms", [apron])]

    def ribbon(path, t, stops, gaps):
        """The plan of a wall between its openings."""
        out = []
        for s0, s1 in zip(stops, stops[1:]):
            for a, b in runs(s1 - s0, [(max(p, s0) - s0, min(q, s1) - s0) for p, q in gaps if q > s0 and p < s1]):
                n = 8 if b - a < 5 else 1                    # the rounded corner is one of the short ones
                s = [s0 + a + 0.0005 + (b - a - 0.001) * k / n for k in range(n + 1)]
                out.append(Polygon([tuple(path.map(q, 0, d))[:2] for q, d in [(q, 0) for q in s] + [(q, -t) for q in s[::-1]]]))
        return unary_union(out)

    a = u.at
    sea, west = lambda e: E - sheet_x(e), lambda n: a[-2] + survey.back(n, survey.RUN) + 21.6
    end = a[-3] + (WEST - ROUND[0] - ROUND[2]) / 2
    solid = [ribbon(u, T, [0.0, a[1]], [(sea(p), sea(q)) for p, q in SPANS] + [(sea(4.76), sea(1.62))]),
             ribbon(u, T, list(a[-6:]), [(west(p), west(q)) for p, q in WAYS] + [(end - 1.7, end + 1.7)])]
    porch = Path.poly([(41.75, N), (W, N), (W, S), (E, S), (E, SEA - T)])
    middle = [porch.at[1] + q for q in (2.15 - N, 8.5 + W - 40.16)]
    wide = OPENING / 2 + sum(w for w, _ in BANDS)
    solid.append(ribbon(porch, THICK, list(porch.at), [(c - (wide + 0.05) / 0.948, c + (wide + 0.05) / 0.948) for c in middle]))
    feet.slab(lie(unary_union(solid)).buffer(0.09, join_style=2), LOW, PLINTH, "kerb")
    # The portals stand on blocks of their own, as deep as the frame and reaching in to the opening.
    corners = [measured(*q) for q in ((W, S), (E, S), (E, N), (W, N))]
    true = Path.poly(corners, closed=True)
    for c in (corners[0][0] - survey.along(40.16, survey.ALONG), true.at[3] + survey.along(2.15, survey.RUN) - corners[3][1]):
        for k in (-1, 1):
            s0, s1 = sorted((c + k * (OPENING / 2 + 0.02), c + k * (wide + 0.06)))
            feet.block(true, s0, s1, LOW, PLINTH + 0.01, BANDS[2][1] + 0.07, -0.10, "kerb")

    # Steps: a sill level with the room, and one step below it where the floor lies more than 0.2 m lower. Sills show in the photographs of 1937-38 and 2002, the step is inferred. The corner
    # door has two: the pencil sheet writes three of 15 cm up to its threshold.
    y = survey.along(0.10, survey.RUN)
    for c, w in DOORS:
        steps.slab(box(c - w / 2 - 0.04, y - 0.28, c + w / 2 + 0.04, y + 0.07), LOW, 0.004, "kerb")
        if ground(c, y) < -0.2:
            steps.slab(box(c - w / 2 - 0.15, y + 0.03, c + w / 2 + 0.15, y + 0.40), LOW, ground(c, y) / 2, "kerb")
    for n in (-11.8, -17.5):
        steps.slab(lie(box(36.78, n - 1.14, 37.11, n + 1.14)), LOW, 0.004, "kerb")
        steps.slab(lie(box(37.07, n - 1.26, 37.45, n + 1.26)), LOW, -0.146, "kerb")
    skew = Path.poly([(37.04, -2.40), (E, 0.10)])
    c = skew.length / 2
    plate = lambda w, d0, d1: lie(Polygon([tuple(skew.map(c + s, 0, d))[:2] for s, d in ((-w, d0), (w, d0), (w, d1), (-w, d1))]))
    steps.slab(plate(0.90, -0.33, 0.09), LOW, 0.004, "kerb")
    steps.slab(plate(1.22, 0.04, 0.48), LOW, -0.146, "kerb")

    # The round moulding stands on the plinth and follows every opening but the wide one beside the cinema. It lies half in the wall, just outside the edge.
    sea_, west_ = (Path.poly([measured(*p), measured(*q)]) for p, q in (((E, SEA), (PARTY, SEA)), ((WEST, -21.6), (WEST, N))))
    head = survey.along(HEAD, survey.UP) + BEAD - 0.005
    far, slope = measured(WEST, -21.6)[1], west_.length / (measured(WEST, N)[1] - measured(WEST, -21.6)[1])
    for path, s0, s1 in [(sea_, 35.09 - p, 35.09 - q) for p, q in SPANS] + [(west_, (p - far) * slope, (q - far) * slope) for p, q in WAYS]:
        s0, s1 = s0 - BEAD + 0.005, s1 + BEAD - 0.005
        z0, z1 = (ground(*path.map(s, 0, 0)[:2]) + PLINTH - 0.04 for s in (s0, s1))
        roll(beads, path, [(s0, z0), (s0, head), (s1, head), (s1, z1)], BEAD, 0.0, "string", 20)


def portico(walls, trims, floors, wood, panes, small, soft, rnd):
    """Ground-floor rooms set back behind the arcade."""
    front = Path.poly([(E, 0.10), (END[0][0] + 0.4, 0.10)])
    side = Path.poly([(37.04, -21.6), (37.04, -2.40)])
    s_, w_ = lambda x: E - x, lambda y: y + 21.6
    t = 0.32
    bays = []
    for c, w in DOORS:
        a, b = s_(sheet_x(c + w / 2)), s_(sheet_x(c - w / 2))
        bays.append(((a + b) / 2, b - a))
    glazed = [(w_(-11.8), 2.20), (w_(-17.5), 2.20)]
    lights = [(front, s_(2.6), 1.5), (side, w_(-5.2), 2.30)]
    hole = lambda s, w: rect(s, F0 - 0.03, w, DOOR + 0.03)
    walls.wall(front, t, LOW, 4.46, [hole(*q) for q in bays] + [rect(s, SILL, w, DOOR - SILL) for p, s, w in lights if p is front], back="inside", reveal="wall")
    walls.wall(side, t, LOW, 4.46, [hole(*q) for q in glazed] + [rect(s, SILL, w, DOOR - SILL) for p, s, w in lights if p is side], back="inside", reveal="wall")

    def screen(path, s, w, swing):
        """Four glazed leaves with a fixed light above."""
        casement(wood, panes, path, s, LEAF + 0.06, w, DOOR - LEAF - 0.06, 4, 1, -0.18, mat="door", stile=0.045)
        wood.block(path, s - w / 2, s + w / 2, LEAF, LEAF + 0.07, -0.13, -0.23, "door")
        for k in (-1, 1):
            french(wood, panes, path, s + k * w / 4, F0, w / 2, LEAF, -0.18, rows=4, swing=swing if k < 0 else 0, mat="door")
        q = lambda u: tuple(path.map(s + u, 0, -t - 0.10))[:2]
        soft.tube([(*q(-w / 2 - 0.2), DOOR + 0.1), (*q(w / 2 + 0.2), DOOR + 0.1)], 0.015, "brass", 10)
        drape(soft, q(-w / 2 - 0.22), q(-w / 2 + 0.22), F0 + 0.02, DOOR + 0.09, "curtain", rnd, 13, 0.035)
        drape(soft, q(w / 2 - 0.26), q(w / 2 + 0.22), F0 + 0.02, DOOR + 0.09, "curtain", rnd, 13, 0.035)

    for (s, w), a in zip(bays, (0, 78, 0, 0, 84, 0)):
        screen(front, s, w, a)
    for (s, w), a in zip(glazed, (74, 0)):
        screen(side, s, w, a)
    for path, s, w in lights:
        casement(wood, panes, path, s, SILL, w, DOOR - SILL, 4 if w > 2 else 2, 3, -0.16, mat="door")
        ledge(trims, path, s - w / 2 - 0.08, s + w / 2 + 0.08, SILL - 0.09, 0.07, 0.10, "kerb", into=0.14)

    # The corner door, set across the angle on the line of the ground plan.
    skew = Path.poly([(37.04, -2.40), (E, 0.10)])
    c = skew.length / 2
    walls.wall(skew, 0.34, LOW, 4.75, [rect(c, F0 - 0.03, 1.70, DOOR + 0.03)], back="warm", reveal="wall", ends=(0.0, 0.0))
    french(wood, panes, skew, c, F0, 1.70, LEAF, -0.17, rows=5, swing=0, mat="door")
    casement(wood, panes, skew, c, LEAF + 0.03, 1.70, DOOR - LEAF - 0.03, 2, 1, -0.17, mat="door")
    trims.panel(skew, rect(c, F0, 2.14, DOOR + 0.22).difference(rect(c, -1, 1.70, DOOR + 1)), 0.05, 0.0, "string", "string", "string", "string")
    trims.profile(skew, [(-0.02, 3.62), (0.10, 3.62), (0.34, 3.74), (0.34, 3.79), (-0.02, 3.79)], "string", c - 1.22, c + 1.22)
    for k in (-1, 1):
        x, y, _ = skew.map(c + k * 1.20, 0, 0.16)
        small.tube([skew.map(c + k * 1.20, 2.62, -0.01), skew.map(c + k * 1.20, 2.62, 0.16), (x, y, 2.55)], 0.010, "brass", 8)
        small.turned(x, y, [(0.08 * sin(pi * i / 14), 2.44 - 0.11 * cos(pi * i / 14)) for i in range(15)], "milk", 24)

    walk, behind = floor_plan()
    soffit = walk.union(behind).buffer(-0.02, join_style=2).intersection(walk.buffer(0.06, join_style=2))      # runs 6 cm into the walls behind, or a black line shows along the top of them
    trims.slab(soffit.union(box(E - 0.3, N, 38, SEA - 0.05)).intersection(walk.buffer(0.06, join_style=2)).difference(box(E, N, W, S)), 4.45, 4.60, "wall")
    for x in (33.15, 23.0, 12.7):
        drum(small, x, 2.5, 4.45)
    for y in PAIRS:
        drum(small, 40.2, y, 4.45)


def decks(walls, trims, floors, panes, wood):
    """Upper floors, ceilings and roofs."""
    wings_, tower_ = plan()
    inside = wings_.union(tower_).buffer(-0.30, join_style=2).difference(tower_.buffer(-0.02, join_style=2))      # up to the tower's walls and 2 cm into them
    well = box(28.65, -7.2, 34.02, -3.92)
    behind = floor_plan()[1].buffer(-0.31, join_style=2)
    ground = wings_.buffer(-0.30, join_style=2).intersection(behind)
    low = Polygon([(23.67, -7.45), (23.67, -10.30), (BLOCK, -10.30), (BLOCK, STEP - 0.05), (COURT + 0.1, STEP - 0.05), (COURT + 0.1, -7.45)])
    floors.slab(ground.union(low.buffer(-0.10)), F0 - 0.30, F0 - 0.05, "inside")
    lobby_ = box(28.4, -7.3, 37.2, 0.0)
    dine = box(12.1, -7.3, 28.4, 0.0)
    rest = ground.difference(lobby_).difference(dine)
    floors.slab(ground.intersection(lobby_), F0 - 0.05, F0, "hall")
    floors.slab(ground.intersection(dine), F0 - 0.05, F0, "dining")
    floors.slab(rest, F0 - 0.05, F0, "plain")
    # First floor. The stair well stays open.
    first = inside.difference(well)
    floors.slab(first.intersection(behind), 4.46, 5.05, "inside")
    floors.slab(first.difference(behind), 4.60, 5.05, "inside")
    sleep = unary_union([box(4.9, -0.65, 35.0, SEA - 0.30), box(36.7, -21.5, WEST - 0.2, -2.65)])
    floors.slab(first.intersection(sleep), 5.05, F1, "sleep")
    floors.slab(first.difference(sleep), 5.05, F1, "plain")
    # The kitchen stands one storey high in the court, flush with the north block, and its roof is a terrace to the first floor (photograph of 1940).
    q = Path.poly([(23.67, -7.52), (23.67, -10.30), (BLOCK, -10.30), (BLOCK, STEP)])
    along_ = lambda y: q.at[2] + (-10.30 - y)
    bull = lambda r: eye(along_, -13.83, survey.RUN, 2.79, r, 40)
    walls.wall(q, 0.35, LOW, 5.05, [rect(1.5, 2.30, 0.50, 0.60), rect(along_(-16.80), 1.05, 1.25, 2.37), bull(0.40)], back="inside")
    casement(wood, panes, q, 1.5, 2.30, 0.50, 0.60, 1, 1, -0.14, mat="sash")
    casement(wood, panes, q, along_(-16.80), 1.05, 1.25, 2.37, 2, 3, -0.14, mat="sash")
    wood.panel(q, bull(0.402).difference(bull(0.35)), -0.12, -0.18, "sash", "sash", "sash", "sash")
    panes.panel(q, bull(0.355), -0.148, -0.152, "glass", "glass", "glass", "glass")
    coping(trims, q, 0.35, 5.05, 0.18, "trim")
    floors.slab(low.buffer(-0.02), 4.46, 5.02, "roof", under="inside")
    # Wing roof, with long lights of glass block over the corridors, where the photograph of 1940 has pale strips.
    lights = [(24.62, -2.53, 29.60, -1.33), (17.76, -2.53, 22.83, -1.27), (10.78, -2.49, 13.00, -1.43), (35.02, -17.85, 36.03, -14.14)]
    top = inside.difference(unary_union([box(*k) for k in lights]))
    floors.slab(top, 8.90, ROOF, "roof", under="inside")
    for x0, y0, x1, y1 in lights:
        whole = box(x0, y0, x1, y1)
        trims.slab(whole.buffer(0.16, join_style=2).difference(whole), ROOF - 0.05, ROOF + 0.18, "wall")
        ni, nj = max(1, round((x1 - x0) / 0.21)), max(1, round((y1 - y0) / 0.21))
        dx, dy = (x1 - x0) / ni, (y1 - y0) / nj
        cells = [(x0 + i * dx, y0 + j * dy) for i in range(ni) for j in range(nj)]
        for x, y in cells:
            panes.slab(box(x + 0.008, y + 0.008, x + dx - 0.008, y + dy - 0.008), ROOF - 0.02, ROOF + 0.10, "blocks")
        grid = whole.difference(unary_union([box(x + 0.007, y + 0.007, x + dx - 0.007, y + dy - 0.007) for x, y in cells]))
        trims.slab(grid, ROOF - 0.01, ROOF + 0.09, "wall")
    # Tower floors.
    core = tower_.buffer(-0.30, join_style=2)
    floors.slab(core, 4.75, FS - 0.05, "inside")
    room = core.buffer(-0.16, join_style=2)
    floors.slab(room, FS - 0.05, FS, "saloon")
    floors.slab(core.difference(room), FS - 0.05, FS, "band")
    floors.slab(core, 9.55, F2 - 0.05, "inside")
    floors.slab(core, F2 - 0.05, F2, "plain")
    floors.slab(core.difference(box(42.33, 4.33, 43.27, 5.27)), 13.10, 13.30, "roof", under="inside")      # open under the skylight
    # Rooms on the tower's second floor, enough to stand behind its windows.
    p = Path.poly([(39.5, 5.9), (39.5, -1.6)])
    walls.wall(p, 0.10, F2, 13.10, face="inside", back="inside")
    for y in (1.35, 2.75):
        walls.wall(Path.poly([(36.4, y), (39.4, y)]), 0.10, F2, 13.10, face="inside", back="inside")


def stair(b, tubes):
    """The lobby stair, inferred: two flights of fourteen equal risers along the back wall, in measured metres."""
    X, Y, top = (lambda x: survey.along(x, survey.ALONG)), (lambda y: survey.along(y, survey.RUN)), survey.along(F1, survey.UP)
    start, turn = X(34.0), X(30.36)
    rise, go, n = (top - F0) / 28, (start - turn) / 13, 13
    near, far = (Y(-5.42), Y(-3.92)), (Y(-7.06), Y(-5.60))

    def flight(x, dx, y0, y1, z):
        for k in range(n):
            a, c = x + dx * go * k, x + dx * go * (k + 1)
            h = z + rise * (k + 1)
            nose = a - dx * 0.022
            b.slab(box(min(nose, c), y0 - 0.02, max(nose, c), y1 + 0.02), h - 0.035, h, "marble")
            b.slab(box(min(a, c) + (0.002 if dx > 0 else 0), y0, max(a, c) - (0 if dx > 0 else 0.002), y1), h - rise - 0.10, h - 0.036, "warm")
        # The string stands 4 mm proud of the steps on both sides.
        lo, hi = y0 - 0.004, y1 + 0.004
        run = Path.poly([(x, lo), (x + dx * go * n, lo)])
        shape = Polygon([(0.0, z - 0.02), (go * n, z + rise * n - 0.16), (go * n, z + rise * n - 0.40), (0.35, z - 0.02)])
        b.panel(run, shape, 0.0, (lo - hi) if dx > 0 else (hi - lo), "warm", "warm", "warm", "warm")

    flight(start, -1, *near, F0)
    mid, back = F0 + rise * 14, X(28.80)
    b.slab(box(back, far[0], turn, near[1]), mid - 0.20, mid - 0.035, "warm")
    b.slab(box(back, far[0], turn + 0.02, near[1] + 0.02), mid - 0.035, mid, "marble")
    flight(turn, 1, *far, mid)
    # Nickelled handrail over two lower tubes, turning at the landing.
    a, d, e = (start + 0.05, near[1] - 0.06), far[1] - 0.06, near[1] + 0.05
    for h, r, m in ((0.92, 0.022, "beech"), (0.62, 0.011, "chrome"), (0.34, 0.011, "chrome")):
        tubes.tube([(a[0], a[1], F0 + rise + h - 0.05), (turn, a[1], mid + h), (back + 0.15, a[1], mid + h)], r, m, 12)
        tubes.tube([(turn - 0.05, d, mid + h), (turn, d, mid + rise * 0.6 + h), (start, d, top + h), (start + 0.28, d, top + h)], r, m, 12)
        tubes.tube([(start + 0.11, d, top + h), (start + 0.11, e, top + h), (back - 0.05, e, top + h)], r, m, 12)
    for k in range(6):
        x = start - 0.14 - go * 2.4 * k
        z = F0 + rise * (1 + int((start - x) / go))
        tubes.tube([(x, a[1], z - 0.02), (x, a[1], F0 + rise + 0.87 + (a[0] - x) / (a[0] - turn) * (mid - F0 - rise + 0.05))], 0.012, "chrome", 10)
        x = turn + 0.09 + go * 2.4 * k
        z = mid + rise * (1 + int((x - turn) / go))
        tubes.tube([(x, d, z - 0.02), (x, d, mid + rise * 0.6 + 0.92 + (x - turn) / (start - turn) * (top - mid - rise * 0.6))], 0.012, "chrome", 10)
    tubes.tube([(back + 0.20, a[1], mid), (back + 0.20, a[1], mid + 0.92)], 0.012, "chrome", 10)
    for x in (back, X(30.6), X(32.4), start + 0.11):
        tubes.tube([(x, e, top), (x, e, top + 0.92)], 0.012, "chrome", 10)
    # The same line as the opening in the floor above, which decks() cuts on the old sheet: carried over point by point, since the survey bends that sheet
    rim = Polygon([measured(x, y) for x, y in box(28.65, -7.2, 34.02, -3.92).segmentize(0.05).exterior.coords])
    well = rim.simplify(0.0005)
    b.slab(well.buffer(0.05, join_style=2).difference(well.buffer(-0.02, join_style=2)), survey.along(4.44, survey.UP), top + 0.006, "marble")
    b.turned(start + 0.10, a[1], [(0, F0), (0.045, F0), (0.045, F0 + 1.06), (0.06, F0 + 1.08), (0.06, F0 + 1.11), (0, F0 + 1.14)], "beech", 24)


def lobby(b, fit, small, rnd):
    """Entrance hall behind the corner door: desk, key rack, stair and easy chairs. Fittings inferred."""
    top = 4.46
    b.wall(Path.poly([(28.40, -7.3), (28.40, -0.2)]), 0.20, F0 - 0.02, top, [rect(5.35, F0, 1.5, 2.6)], face="warm", back="inside", reveal="walnut")
    b.wall(Path.poly([(36.9, -7.50), (COURT - 0.1, -7.50)]), -0.22, F0 - 0.02, top, [rect(1.15, F0, 1.3, 2.6)], face="warm", back="warm", reveal="walnut")
    # Colour of the walls that belong to the shell, as a thin inner coat.
    b.panel(Path.poly([(COURT, -7.05), (28.42, -7.05)][::-1]), box(0, F0 - 0.01, COURT - 28.42, 8.9).difference(rect(29.10 - 28.42, 6.60, 1.20, 2.10)), 0.0, -0.03, "warm", "warm", "warm", "warm")
    coat = Path.poly([(28.6, -0.23), (35.9, -0.23)])
    c, w = DOORS[0]
    hole = rect(sheet_x(c) - 28.6, F0 - 0.1, sheet_x(c + w / 2) - sheet_x(c - w / 2), DOOR + 0.1).union(box(-1, F0 - 0.1, sheet_x(DOORS[1][0] + DOORS[1][1] / 2) - 28.6, DOOR))
    b.panel(coat, box(0, F0 - 0.01, coat.length, top).difference(hole), 0.012, 0.0, "warm", "warm", "warm", "warm")
    side = Path.poly([(36.71, -2.6), (36.71, -7.3)])
    b.panel(side, box(0, F0 - 0.01, side.length, top).difference(rect(2.6, SILL, 2.30, DOOR - SILL)), 0.012, 0.0, "warm", "warm", "warm", "warm")
    line = Path.poly([(28.42, -3.85), (28.42, -0.25), (35.72, -0.25), (36.69, -2.47), (36.69, -7.26), (34.2, -7.26)])
    cornice(b, line, top, "stucco", 0.18)
    # Skirting of dark marble.
    for pts in ([(28.42, -3.85), (28.42, -2.85)], [(28.42, -1.15), (28.42, -0.25)], [(29.55, -0.25), (31.55, -0.25)], [(34.60, -0.25), (35.72, -0.25)], [(36.69, -2.6), (36.69, -7.26)]):
        fit.block(Path.poly(pts), 0, Path.poly(pts).length, F0, F0 + 0.14, 0.018, -0.005, "slate")

    # Reception desk against the east wall beside the restaurant door.
    y0, y1 = -3.55, -1.02
    desk = Polygon([(28.45, y1), (29.75, y1), (29.95, y1 - 0.08), (30.03, y1 - 0.28), (30.03, y0), (29.45, y0), (29.45, y1 - 0.58), (28.45, y1 - 0.58)])
    fit.slab(desk, F0 + 0.10, F0 + 1.04, "walnut")
    fit.slab(desk.buffer(-0.05), F0, F0 + 0.10, "slate")
    fit.slab(desk.buffer(0.035, join_style=1), F0 + 1.04, F0 + 1.08, "slate")
    for z in (0.34, 0.58, 0.82):
        fit.slab(desk.buffer(0.006).difference(desk.buffer(-0.02)), F0 + z, F0 + z + 0.014, "brass")
    # Key rack: nineteen numbered pigeonholes, one for each room. The numbers are not lettered.
    rack = Path.poly([(28.42, -3.75), (28.42, -2.95)])
    a, z0 = 0.04, F0 + 1.32
    wide, high = 0.72, 1.0
    cells = [box(a + 0.02 + 0.14 * i, z0 + 0.03 + 0.19 * j, a + 0.02 + 0.14 * i + 0.125, z0 + 0.03 + 0.19 * j + 0.165) for i in range(5) for j in range(5) if i + 5 * j < 25]
    fit.panel(rack, box(a, z0, a + wide, z0 + high).difference(unary_union(cells)), 0.20, 0.0, "walnut", "walnut", "walnut", "walnut")
    fit.panel(rack, box(a, z0, a + wide, z0 + high), 0.012, -0.0, "walnut", "walnut", "walnut", "walnut")
    # The keys, their hooks and numbers, and all that stands on the desk come from desk.py.
    for c in cells[:19]:
        if rnd.random() < 0.45:
            small.panel(rack, box(c.bounds[0] + 0.03, c.bounds[1] + 0.002, c.bounds[0] + 0.036, c.bounds[1] + 0.12), 0.17, 0.05, "paper", "paper", "paper", "paper")
    # Wall clock with plain bars for hours.
    clock = Path.poly([(28.42, -3.2), (28.42, -0.3)])
    small.panel(clock, disc(2.40, 3.42, 0.20), 0.05, 0.0, "ivory", "ivory", "chrome", "chrome")
    for k in range(12):
        w = 2 * pi * k / 12
        small.tube([clock.map(2.40 + r * sin(w), 3.42 + r * cos(w), 0.052) for r in (0.145, 0.18)], 0.004, "ink", 6)
    small.tube([clock.map(2.40, 3.42, 0.056), clock.map(2.40 + 0.10 * sin(radians(75)), 3.42 + 0.10 * cos(radians(75)), 0.056)], 0.005, "ink", 6)
    small.tube([clock.map(2.40, 3.42, 0.058), clock.map(2.40, 3.42 - 0.15, 0.058)], 0.0035, "ink", 6)

    # A carpet by the window. The chairs, lamps and palms that go with it come from arredi.py.
    fit.slab(box(31.85, -3.05, 34.65, -0.75), F0, F0 + 0.009, "carpet")
    fit.slab(box(31.85, -3.05, 34.65, -0.75).buffer(-0.12, join_style=2).difference(box(31.85, -3.05, 34.65, -0.75).buffer(-0.17, join_style=2)), F0 + 0.009, F0 + 0.0105, "curtain")


def plant(b, x, y, z, rnd, high=1.5):
    """A laurel in a glazed pot."""
    b.turned(x, y, [(0, z), (0.15, z), (0.20, z + 0.30), (0.215, z + 0.32), (0.215, z + 0.36), (0.19, z + 0.36), (0.18, z + 0.31), (0, z + 0.31)], "clay", 32)
    for k in range(13):
        a, lean = rnd.uniform(0, 6.28), rnd.uniform(0.05, 0.34)
        h = rnd.uniform(0.7, 1.0) * high
        pts = [(x + lean * (t ** 1.6) * cos(a), y + lean * (t ** 1.6) * sin(a), z + 0.3 + h * t) for t in (0, 0.25, 0.5, 0.75, 1)]
        b.tube(pts, 0.007, "beech", 6)
        for i in range(85):
            t = 0.16 + 0.86 * rnd.random() ** 0.7
            j = min(int(t * 4), 3)
            f = t * 4 - j
            p = Vector([pts[j][q] + (pts[j + 1][q] - pts[j][q]) * f for q in range(3)])
            w = rnd.uniform(0, 6.28)
            d = Vector((cos(w), sin(w), rnd.uniform(-0.1, 0.8))).normalized()
            side = d.cross(Vector((0, 0, 1))).normalized() * rnd.uniform(0.014, 0.022)
            size = rnd.uniform(0.07, 0.12)
            m = p + d * size * 0.5 + Vector((0, 0, 0.006))
            b.face([p, m - side, p + d * size], "leaf")
            b.face([p, p + d * size, m + side], "leaf")


def salone(b, wood, fit, small, soft, rnd):
    """The reception room on the tower's first floor."""
    x0, x1, y0, y1 = E + THICK, W - THICK, N + THICK, S - THICK
    top = 9.55
    cs, cw = 40.10, 2.15
    sill, head = FS, 8.55
    # Doors to the wing and to the straight stair stand where the sheet has them.
    coats = [(Path.poly([(x0, y1), (x1, y1)]), [rect(cs - x0, sill - 0.06, 1.15, head - sill + 0.06)]),
             (Path.poly([(x1, y1), (x1, y0)]), [rect(y1 - cw, sill - 0.06, 1.15, head - sill + 0.06)]),
             (Path.poly([(x1, y0), (37.75, y0)]), [rect(x1 - 38.98, FS - 0.06, 1.04, 2.48)]),
             (Path.poly([(x0, -0.27), (x0, y1)]), [rect(3.12 + 0.27, FS - 0.06, 1.28, 1.22), rect(0.62 + 0.27, FS - 0.06, 1.04, 2.48)])]
    for p, holes in coats:
        b.panel(p, box(0, FS - 0.01, p.length, top).difference(unary_union(holes) if holes else Polygon()), 0.015, 0.0, "sage", "sage", "sage", "sage")
        for s0, s1 in runs(p.length, [(h.bounds[0] - 0.14, h.bounds[2] + 0.14) for h in holes]):
            fit.block(p, s0, s1, FS, FS + 0.18, 0.034, 0.0, "slate")
    shutter_door(wood, coats[2][0], x1 - 38.98, FS, 0.96, 2.35, 0.012, out=0.045)
    shutter_door(wood, coats[3][0], 0.62 + 0.27, FS, 0.96, 2.35, 0.012, out=0.045)
    # The corner door up three steps from the wing, 1.10 x 2.70 on the sheet.
    skew = Path.poly([(37.75, y0 + 0.01), (x0 + 0.01, -0.27)])
    c = skew.length / 2
    b.wall(skew, 0.12, FS - 0.02, top, [rect(c, FS, 1.10, 2.70)], face="sage", back="inside", reveal="walnut")
    shutter_door(wood, skew, c, FS, 1.10, 2.70, -0.06)
    ring_ = Path.poly([(x0 + 0.015, -0.27), (x0 + 0.015, y1 - 0.015), (x1 - 0.015, y1 - 0.015), (x1 - 0.015, y0 + 0.015), (37.75, y0 + 0.015), (x0 + 0.015, -0.27)], closed=False)
    cornice(b, ring_, top, "stucco", 0.30)
    b.panel(ring_, box(0, top - 0.62, ring_.length, top - 0.585), 0.018, -0.005, "stucco", "stucco", "stucco", "stucco")
    # A raised plaster ring on the ceiling, round the lamp.
    for r, w in ((1.55, 0.09), (1.20, 0.05)):
        b.slab(Point(cs, cw).buffer(r, 48).difference(Point(cs, cw).buffer(r - w, 48)), top - 0.035, top + 0.01, "stucco")
    # The niche with canted corners drawn in the east wall, taken here as a fireplace.
    m = Path.poly([(x0 + 0.015, 1.95), (x0 + 0.015, 4.29)])
    k = 3.12 - 1.95
    mantle = box(k - 1.02, FS, k + 1.02, FS + 1.32).difference(rect(k, FS - 0.01, 1.14, 1.06))
    fit.panel(m, mantle, 0.13, -0.01, "marble", "marble", "marble", "marble")
    fit.block(m, k - 1.12, k + 1.12, FS + 1.32, FS + 1.375, 0.24, -0.01, "marble")
    fit.block(m, k - 0.98, k + 0.98, FS, FS + 0.035, 0.52, 0.0, "slate")
    hollow = Path.poly([(x0 + 0.01, 3.12 - 0.60), (x0 - 0.28, 3.12 - 0.60), (x0 - 0.42, 3.12 - 0.38), (x0 - 0.42, 3.12 + 0.38), (x0 - 0.28, 3.12 + 0.60), (x0 + 0.01, 3.12 + 0.60)])
    fit.panel(hollow, box(0, FS, hollow.length, FS + 1.15), 0.0, -0.03, "soot", "soot", "soot", "soot")
    fit.slab(box(x0 - 0.42, 2.5, x0 + 0.01, 3.74), FS + 1.10, FS + 1.14, "soot")
    ashes = Point(0, 0).buffer(1, 24)
    for wide, deep, z in ((0.44, 0.165, 0.012), (0.36, 0.13, 0.026), (0.24, 0.085, 0.038)):
        fit.slab(affinity.translate(affinity.scale(ashes, deep, wide), x0 - 0.20, 3.12), FS - 0.002, FS + z, "ash")
    for y in (2.84, 3.40):          # two firedogs carry the wood
        small.tube([(x0 - 0.34, y, FS), (x0 - 0.34, y, FS + 0.085), (x0 - 0.02, y, FS + 0.095)], 0.011, "iron", 8)
        small.tube([(x0 - 0.02, y - 0.07, FS), (x0 - 0.02, y, FS + 0.07), (x0 - 0.02, y + 0.07, FS)], 0.010, "iron", 8)
        small.turned(x0 - 0.02, y, [(0, FS + 0.06), (0.012, FS + 0.06), (0.012, FS + 0.25), (0.020, FS + 0.26), (0.030, FS + 0.285), (0.020, FS + 0.31), (0, FS + 0.318)], "iron", 14)
    for a, c, thick, seed in (((-0.27, 2.72, 0.150), (-0.24, 3.50, 0.155), 0.050, 1), ((-0.10, 2.76, 0.143), (-0.13, 3.52, 0.150), 0.044, 2), ((-0.21, 2.80, 0.232), (-0.15, 3.44, 0.226), 0.038, 3)):
        firelog(small, Vector((x0, 0, FS)) + Vector(a), Vector((x0, 0, FS)) + Vector(c), thick, seed)
    # Mirror and a pair of vases.
    fit.panel(m, rect(k, FS + 1.62, 1.50, 1.35).difference(rect(k, FS + 1.67, 1.40, 1.25)), 0.035, -0.0, "brass", "brass", "brass", "brass")
    fit.panel(m, rect(k, FS + 1.66, 1.42, 1.27), 0.018, 0.0, "mirror", "mirror", "mirror", "mirror")
    for t in (-0.78, 0.78):
        vx, vy, vz = m.map(k + t, FS + 1.376, 0.13)
        small.turned(vx, vy, [(0, vz), (0.05, vz), (0.055, vz + 0.01), (0.085, vz + 0.12), (0.075, vz + 0.22), (0.045, vz + 0.27), (0.055, vz + 0.30), (0.045, vz + 0.295), (0, vz + 0.24)], "china", 28)

    # Curtains at both balcony doors.
    for p, c in ((coats[0][0], cs - x0), (coats[1][0], y1 - cw)):
        q = lambda u, d=0.14: tuple(p.map(c + u, 0, d))[:2]
        z = 8.95
        soft.tube([(*q(-1.25), z), (*q(1.25), z)], 0.018, "brass", 12)
        for k_ in (-1.25, 1.25):
            sphere(soft, (*q(k_), z), 0.035, "brass")
        drape(soft, q(-1.20), q(-0.62), FS + 0.015, z - 0.02, "curtain", rnd, 11, 0.055)
        drape(soft, q(0.62), q(1.20), FS + 0.015, z - 0.02, "curtain", rnd, 11, 0.055)
        drape(soft, q(-0.72, 0.06), q(-0.30, 0.06), FS + 0.02, z - 0.03, "tulle", rnd, 12, 0.03)
        drape(soft, q(0.34, 0.06), q(0.72, 0.06), FS + 0.02, z - 0.03, "tulle", rnd, 12, 0.03)

    rug = box(38.6, 0.75, 41.9, 3.95)
    fit.slab(rug, FS, FS + 0.010, "carpet")
    fit.slab(rug.buffer(-0.16, join_style=2).difference(rug.buffer(-0.23, join_style=2)), FS + 0.010, FS + 0.0115, "curtain")
    z = FS + 0.011
    easy(small, 38.85, 2.0, z, -80, "leather")
    easy(small, 41.75, 2.15, z, 82, "leather")
    easy(small, 39.35, 3.55, z, -158, "leather")
    low_table(small, 40.25, 2.05, z, 0.42, 0.48)
    small.turned(40.35, 2.12, [(0, z + 0.482), (0.06, z + 0.482), (0.075, z + 0.505), (0.07, z + 0.506), (0.05, z + 0.488), (0, z + 0.488)], "china", 24)
    low_table(small, 38.05, 5.25, FS, 0.36, 0.72, "marble")
    bentwood(small, 37.45, 5.25, FS, -88)
    bentwood(small, 38.7, 5.30, FS, 95)
    low_table(small, 43.2, -0.9, FS, 0.30, 0.68, "walnut")
    plant(small, 43.35, 5.35, FS, rnd, 1.3)
    # Console between the corner door and the west wall.
    fit.cube(40.2, y0 + 0.02, FS + 0.78, 41.9, y0 + 0.42, FS + 0.83, "walnut")
    for x in (40.28, 41.78):
        fit.cube(x, y0 + 0.05, FS, x + 0.045, y0 + 0.38, FS + 0.78, "walnut")


SEATS = []          # places for the chairs of arredi.py: x, y, turn, floor


def restaurant(b, wood, fit, small, rnd):
    SEATS.clear()
    top = 4.46
    x0, x1, y0, y1 = 12.10, 28.20, -7.07, -0.22
    b.wall(Path.poly([(11.92, -7.3), (11.92, -0.2)]), 0.18, F0 - 0.02, top, [rect(2.0, F0, 1.6, 2.5)], face="warm", back="inside", reveal="walnut")
    bays = [27.98, 23.00, 17.88, 12.70]
    # Plaster cornice, and a plain painted dado: the thesis says cornices were the only ornament.
    loop = Path.poly([(x0 + 0.01, y0 + 0.01), (x0 + 0.01, y1 - 0.01), (x1 - 0.01, y1 - 0.01), (x1 - 0.01, y0 + 0.01)], closed=True)
    cornice(b, loop, top, "stucco", 0.22)
    a = loop.at
    gaps = [(a[0] + (-5.3 - y0) - 0.95, a[0] + (-5.3 - y0) + 0.95)]
    gaps += [(a[1] + x - x0 - 1.16, a[1] + x - x0 + 1.16) for x in bays if x0 < x - 1.2 and x + 1.2 < x1]
    gaps += [(a[1] - 0.01, a[1] + 12.70 + 1.16 - x0), (a[1] + 27.98 - 1.16 - x0, a[2] + 0.01)]
    gaps += [(a[2] + (y1 - (-1.95)) - 0.80, a[2] + (y1 - (-1.95)) + 0.80)]
    service = a[3] + x1 - 0.01 - 25.0
    gaps += [(service - 0.64, service + 0.64)]
    shutter_door(wood, loop, service, F0, 1.10, 2.25, 0.012, out=0.045)
    for s0, s1 in runs(loop.length, gaps):
        fit.block(loop, s0, s1, F0, F0 + 0.14, 0.022, -0.01, "slate")
        b.block(loop, s0, s1, F0 + 0.14, F0 + 1.10, 0.006, -0.01, "dado")
        b.block(loop, s0, s1, F0 + 1.10, F0 + 1.13, 0.012, -0.01, "stucco")
    # Two rows of tables with a gangway between.
    for i, x in enumerate((26.1, 23.6, 21.1, 18.6, 16.1)):
        for y in (-1.75, -5.55):
            if i == 4 and y > -3:
                x = 16.0
            jog = rnd.uniform(-0.05, 0.05)
            table(small, x + jog, y, F0, rnd)
            for k in (-1, 1):
                off = rnd.uniform(0.60, 0.74)
                SEATS.append((x + jog + rnd.uniform(-0.04, 0.04), y + k * off, (180 if k < 0 else 0) + rnd.uniform(-7, 7), F0))
    # The bar counter across the east end, with shelves of bottles behind it.
    bar = Polygon([(14.05, -6.95), (14.05, -3.35), (13.95, -3.13), (13.72, -3.02), (13.40, -3.02), (13.40, -6.95)])
    fit.slab(bar.buffer(-0.06), F0, F0 + 0.12, "slate")
    fit.slab(bar, F0 + 0.12, F0 + 1.04, "walnut")
    fit.slab(bar.buffer(0.05, join_style=1), F0 + 1.04, F0 + 1.09, "marble")
    for z in (0.30, 0.55, 0.80):
        fit.slab(bar.buffer(0.007).difference(bar.buffer(-0.02)), F0 + z, F0 + z + 0.016, "chrome")
    foot = [(14.19, -6.9), (14.19, -3.35), (14.07, -3.04), (13.78, -2.89), (13.4, -2.89)]
    small.tube([(x, y, F0 + 0.17) for x, y in foot], 0.02, "brass", 12)
    for x, y in foot[:2] + [(14.19, -5.1)]:
        small.tube([(x, y, F0 + 0.17), (x - 0.19, y, F0 + 0.17)], 0.011, "brass", 8)
    fit.cube(12.13, -6.95, F0, 12.55, -3.40, F0 + 0.92, "walnut")
    fit.cube(12.12, -6.97, F0 + 0.92, 12.58, -3.38, F0 + 0.96, "marble")
    for z in (1.28, 1.66, 2.04):
        fit.cube(12.13, -6.80, F0 + z, 12.40, -3.55, F0 + z + 0.022, "walnut")
    fit.cube(12.125, -6.80, F0 + 1.02, 12.135, -3.55, F0 + 2.45, "mirror")
    for y in (-6.84, -5.2, -3.55):
        fit.cube(12.13, y, F0 + 0.96, 12.41, y + 0.035, F0 + 2.50, "walnut")
    fit.cube(12.13, -6.86, F0 + 2.50, 12.44, -3.50, F0 + 2.56, "walnut")
    for z in (0.96, 1.302, 1.682, 2.062):
        y = -6.68
        while y < -3.68:
            h = rnd.uniform(0.24, 0.30)
            r = rnd.uniform(0.034, 0.042)
            zz = F0 + z
            if abs(y + 5.18) > 0.09 and rnd.random() < 0.86:
                small.turned(12.27 + rnd.uniform(-0.02, 0.03), y, [(0, zz), (r, zz), (r, zz + h * 0.55), (r * 0.8, zz + h * 0.66), (0.013, zz + h * 0.78), (0.013, zz + h * 0.97), (0.016, zz + h), (0, zz + h)],
                             rnd.choice(["bottle", "amber", "bottle", "glass", "amber"]), 16)
            y += rnd.uniform(0.10, 0.17)
    # The lamps and chairs of this room come from arredi.py. The nickelled coffee machine every Italian bar of 1938 had.
    cx, cy, z = 13.70, -6.05, F0 + 1.09
    small.turned(cx, cy, [(0, z), (0.20, z), (0.21, z + 0.03), (0.17, z + 0.07), (0.17, z + 0.52), (0.20, z + 0.55), (0.185, z + 0.60), (0.10, z + 0.70), (0.03, z + 0.74), (0.03, z + 0.78), (0, z + 0.80)], "chrome", 40)
    for k in (-1, 1):
        small.tube([(cx + 0.16, cy + k * 0.09, z + 0.30), (cx + 0.24, cy + k * 0.09, z + 0.30), (cx + 0.24, cy + k * 0.09, z + 0.20)], 0.013, "chrome", 10)
        small.tube([(cx + 0.24, cy + k * 0.09, z + 0.235), (cx + 0.36, cy + k * 0.13, z + 0.225)], 0.014, "ink", 10)
    for i in range(7):
        small.turned(13.62 + 0.02 * (i % 2), -5.45 + 0.095 * i, [(0.022, z), (0.034, z + 0.05), (0.036, z + 0.055)], "china", 18)


def billiards(b, fit, small):
    """The room behind the west portico: a full-size Italian table under two shaded lamps."""
    top = 4.46
    b.wall(Path.poly([(31.60, -21.0), (31.60, -7.6)][::-1]), 0.20, F0 - 0.02, top, face="inside", back="inside", reveal="walnut")
    b.wall(Path.poly([(30.8, -21.2), (36.9, -21.2)]), 0.20, F0 - 0.02, top, [rect(1.2, F0, 1.0, 2.4)], face="inside", back="inside", reveal="walnut")
    x, y = 33.95, -16.6
    bed = box(x - 0.80, y - 1.55, x + 0.80, y + 1.55)
    fit.slab(bed, F0 + 0.60, F0 + 0.80, "walnut")
    fit.slab(bed.buffer(-0.08, join_style=2), F0 + 0.80, F0 + 0.815, "baize")
    fit.slab(bed.buffer(0.03, join_style=1).difference(bed.buffer(-0.10, join_style=2)), F0 + 0.80, F0 + 0.855, "walnut")
    for i in (-1, 1):
        for j in (-1, 0, 1):
            fit.slab(box(x + i * 0.62 - 0.08, y + j * 1.30 - 0.08, x + i * 0.62 + 0.08, y + j * 1.30 + 0.08), F0, F0 + 0.60, "walnut")
    for dx, dy, m in ((0.2, 0.6, "ivory"), (-0.3, -0.4, "ivory"), (0.1, -0.9, "leather")):
        sphere(small, (x + dx, y + dy, F0 + 0.845), 0.030, m)
    small.tube([(x - 0.5, y - 1.2, F0 + 0.87), (x + 0.45, y - 0.05, F0 + 0.875)], 0.009, "beech", 8)
    for dy in (-0.75, 0.75):
        small.tube([(x, y + dy, top), (x, y + dy, F0 + 2.0)], 0.007, "brass", 8)
        small.turned(x, y + dy, [(0.03, F0 + 2.02), (0.22, F0 + 1.80), (0.23, F0 + 1.78), (0.21, F0 + 1.795), (0.028, F0 + 2.0)], "bottle", 32)
        sphere(small, (x, y + dy, F0 + 1.86), 0.05, "milk")
    for px, py, t in ((36.1, -9.2, 90), (36.1, -13.2, 90), (32.0, -9.4, -90)):
        easy(small, px, py, F0, t, "green")
    low_table(small, 34.3, -10.0, F0, 0.40, 0.72, "marble")
    for t in (15, 135, 255):
        bentwood(small, 34.3 + 0.62 * cos(radians(t)), -10.0 + 0.62 * sin(radians(t)), F0, t + 90)
    globe(small, 34.0, -10.2, top, 3.35, 0.19)


def reading(b, fit, small, rnd):
    """The room at the cinema end: a bookcase, a long table and easy chairs."""
    for x in (3.4, 5.6, 7.8):
        fit.cube(x - 0.98, -7.05, F0, x + 0.98, -6.72, F0 + 1.02, "walnut")
        fit.cube(x - 1.0, -7.05, F0 + 1.02, x + 1.0, -6.70, F0 + 1.05, "walnut")
    y = -3.6
    fit.cube(3.2, y - 0.5, F0 + 0.73, 6.4, y + 0.5, F0 + 0.77, "walnut")
    for x in (3.35, 6.25):
        for v in (y - 0.4, y + 0.4):
            small.tube([(x, v, F0), (x, v, F0 + 0.73)], 0.018, "chrome", 12)
    for k, x in enumerate((3.8, 4.8, 5.8)):
        for side in (-1, 1):
            SEATS.append((x + rnd.uniform(-0.05, 0.05), y + side * rnd.uniform(0.66, 0.78), (180 if side < 0 else 0) + rnd.uniform(-8, 8), F0))
        at = place(x + 0.1, y - 0.12 + 0.2 * (k % 2), F0 + 0.77, rnd.uniform(-20, 20))
        for n in range(3 - k % 2):
            board(small, at, -0.19 + 0.01 * n, -0.14 - 0.008 * n, 0.003 * n, 0.19 + 0.01 * n, 0.14 - 0.008 * n, 0.003 * n + 0.0025, "paper")
    easy(small, 8.9, -1.9, F0, 128, "green")
    easy(small, 8.7, -4.6, F0, 70, "green")
    low_table(small, 8.1, -3.1, F0, 0.32, 0.55, "walnut")
    for x in (4.8, 9.0):
        globe(small, x, -3.4, 4.46, 3.36, 0.19)
    cornice(b, Path.poly([(1.53, -7.06), (1.53, -0.23), (11.73, -0.23), (11.73, -7.06)], closed=True), 4.46, "stucco", 0.18)


def bedrooms(b, wood, fit, small, soft, rnd):
    """First-floor partitions and one double room fitted out."""
    top = 8.90
    # Sea wing: rooms towards the bay, a corridor, then the rooms and baths on the court.
    corridor = Path.poly([(35.0, -0.62), (4.9, -0.62)])
    doors = [rect(35.0 - x - 0.6, F1, 0.90, 2.20) for x in ROOMS]
    b.wall(corridor, -0.12, F1, top, doors, face="inside", back="inside", reveal="inside")
    for x in ROOMS:
        shutter_door(wood, corridor, 35.0 - x - 0.6, F1, 0.90, 2.20, 0.06, "joinery")
    b.wall(Path.poly([(28.5, -2.60), (1.3, -2.60)]), -0.12, F1, top, face="inside", back="inside")
    for x in (35.0, 31.35, 29.75, 26.35, 24.70, 20.40, 16.10, 14.40, 11.00, 9.30, 4.95):
        b.wall(Path.poly([(x, -0.5), (x, SEA - 0.42)]), 0.12, F1, top, face="inside", back="inside")
    for x in (5.2, 8.8, 12.4, 16.0, 19.6, 23.2, 28.6):              # between the windows
        b.wall(Path.poly([(x, -7.1), (x, -2.6)]), 0.12, F1, top, face="inside", back="inside")
    # West wing: three double rooms behind the paired windows.
    b.wall(Path.poly([(36.45, -21.2), (36.45, -2.65)]), 0.12, F1, top, [rect(21.2 - 13.1, F1, 0.90, 2.20), rect(21.2 - 6.6, F1, 0.90, 2.20), rect(21.2 - 18.6, F1, 0.90, 2.20)],
           face="inside", back="inside", reveal="inside")
    for y in (-2.90, -8.95, -14.67):
        b.wall(Path.poly([(36.45, y), (WEST - 0.4, y)]), 0.12, F1, top, face="inside", back="inside")
    b.wall(Path.poly([(33.1, -7.2), (33.1, -21.0)]), 0.12, F1, top, face="inside", back="inside")
    for x in ROOMS:
        drum(small, x, 1.9, top, 0.17)
    for y in PAIRS:
        drum(small, 39.6, y, top, 0.19)

    # The middle double room. Walls carry a thin colour wash up to a plaster line.
    x0, x1, y0, y1 = 36.45, WEST - T, -14.67, -9.07
    line = Path.poly([(x1, y0 + 0.001), (x0 + 0.001, y0 + 0.001), (x0 + 0.001, y1 - 0.001), (x1, y1 - 0.001)])
    n = line.length
    door = (x1 - x0) + (-13.1 - y0)
    b.panel(line, box(0, F1, n, 7.95).difference(rect(door, F1, 0.98, 2.24)), 0.006, 0.0, "rose", "rose", "rose", "rose")
    b.panel(line, box(0, 7.951, n, 8.01), 0.022, 0.0, "stucco", "stucco", "stucco", "stucco")
    cornice(b, line, top, "stucco", 0.14)
    for s0, s1 in ((0, door - 0.56), (door + 0.56, n)):
        fit.block(line, s0, s1, F1, F1 + 0.12, 0.022, 0.0, "walnut")
    shutter_door(wood, line, door, F1, 0.90, 2.20, -0.05, "joinery")
    # Heavy curtains inside the tulle.
    for y in (PAIRS[1] - 0.96, PAIRS[1] + 0.96):
        soft.tube([(x1 - 0.20, y - 0.92, 7.62), (x1 - 0.20, y + 0.92, 7.62)], 0.014, "brass", 10)
        drape(soft, (x1 - 0.20, y - 0.90), (x1 - 0.20, y - 0.60), F1 + 0.02, 7.61, "curtain", rnd, 13, 0.04)
        drape(soft, (x1 - 0.20, y + 0.60), (x1 - 0.20, y + 0.90), F1 + 0.02, 7.61, "curtain", rnd, 13, 0.04)
    bed(fit, small, soft, 38.75, y1 - 0.03, F1, rnd)
    # Wardrobe with a looking-glass, on the opposite wall.
    wx = 38.2
    fit.cube(wx, y0 + 0.02, F1 + 0.08, wx + 1.60, y0 + 0.58, F1 + 2.02, "walnut")
    fit.cube(wx + 0.04, y0 + 0.02, F1, wx + 1.56, y0 + 0.54, F1 + 0.08, "slate")
    fit.cube(wx - 0.03, y0 + 0.02, F1 + 2.02, wx + 1.63, y0 + 0.61, F1 + 2.06, "walnut")
    for k in range(3):
        a = wx + 0.02 + k * 0.523
        fit.cube(a, y0 + 0.58, F1 + 0.10, a + 0.513, y0 + 0.602, F1 + 2.0, "walnut")
        if k == 1:
            fit.cube(a + 0.05, y0 + 0.602, F1 + 0.18, a + 0.463, y0 + 0.606, F1 + 1.92, "mirror")
        small.tube([(a + (0.05 if k == 2 else 0.47), y0 + 0.602, F1 + 1.0), (a + (0.05 if k == 2 else 0.47), y0 + 0.635, F1 + 1.0), (a + (0.05 if k == 2 else 0.47), y0 + 0.635, F1 + 1.12), (a + (0.05 if k == 2 else 0.47), y0 + 0.602, F1 + 1.12)], 0.006, "chrome", 8)
    # Writing table between the windows, a chair, an easy chair and a washstand.
    tx, ty = x1 - 0.14, PAIRS[1]
    fit.cube(tx - 0.57, ty - 0.45, F1 + 0.72, tx, ty + 0.45, F1 + 0.75, "walnut")
    for x in (tx - 0.52, tx - 0.06):
        for y in (ty - 0.41, ty + 0.41):
            small.tube([(x, y, F1), (x, y, F1 + 0.72)], 0.0125, "chrome", 10)
    small.turned(tx - 0.17, ty + 0.25, [(0, F1 + 0.75), (0.07, F1 + 0.75), (0.07, F1 + 0.76), (0.01, F1 + 0.77), (0.01, F1 + 0.98), (0, F1 + 0.98)], "brass", 24)
    small.turned(tx - 0.17, ty + 0.25, [(0.05, F1 + 1.12), (0.105, F1 + 0.95), (0.10, F1 + 0.952), (0.045, F1 + 1.118)], "tulle", 28)
    small.cube(tx - 0.42, ty - 0.23, F1 + 0.751, tx - 0.20, ty + 0.07, F1 + 0.754, "paper")
    SEATS.append((tx - 0.90, ty - 0.05, 85, F1))
    easy(small, 41.45, -13.85, F1, 58, "green")
    basin(fit, small, 36.47, -10.5, F1)


def bed(fit, small, soft, x, y, z, rnd, wide=1.62):
    """A double bed with its head against the wall at y, reaching towards smaller y."""
    h = wide / 2
    fit.cube(x - h - 0.05, y - 0.05, z, x + h + 0.05, y, z + 1.02, "walnut")
    fit.cube(x - h - 0.03, y - 2.08, z, x + h + 0.03, y - 2.03, z + 0.58, "walnut")
    for k in (-1, 1):
        a, c = sorted((x + k * h, x + k * (h + 0.03)))
        fit.cube(a, y - 2.03, z + 0.22, c, y - 0.05, z + 0.38, "walnut")
        fit.cube(x + k * (h + 0.36) - 0.21, y - 0.36, z + 0.10, x + k * (h + 0.36) + 0.21, y - 0.02, z + 0.56, "walnut")
        fit.cube(x + k * (h + 0.36) - 0.23, y - 0.38, z + 0.56, x + k * (h + 0.36) + 0.23, y - 0.0, z + 0.585, "slate")
        lx, ly, lz = x + k * (h + 0.36), y - 0.20, z + 0.586
        small.turned(lx, ly, [(0, lz), (0.06, lz), (0.06, lz + 0.012), (0.012, lz + 0.02), (0.012, lz + 0.20), (0, lz + 0.20)], "chrome", 24)
        small.turned(lx, ly, [(0.075 * sin(pi * i / 14), lz + 0.265 - 0.075 * cos(pi * i / 14)) for i in range(15)], "milk", 26)
    at = place(x, y - 0.05, z)
    cushion(small, at, -h + 0.01, -1.96, h - 0.01, -0.01, 0.30, 0.26, "linen", 16, 0.06)
    for k in (-1, 1):
        t = place(x + k * 0.40, y - 0.30, z + 0.515, rnd.uniform(-3, 3))
        cushion(small, t, -0.34, -0.21, 0.34, 0.21, 0.0, 0.17, "linen", 12, 0.55)
    # Cover, turned back at the head and hanging over both sides.
    nx, ny = 34, 36
    def lay(i, j):
        u = -1 + 2 * i / nx
        reach = h + 0.30
        q = u * reach
        v = -0.52 - (1.96 - 0.50) * j / ny
        edge = h + 0.012
        if abs(q) <= edge:
            drop, px = 0.0, q
        else:
            drop, px = abs(q) - edge, (edge + 0.012 * sin(j * 0.55 + i)) * (1 if q > 0 else -1)
        wrinkle = 0.005 * sin(i * 0.9 + j * 0.35) + 0.004 * sin(j * 0.8 - i * 0.4)
        return (x + px, y - 0.05 + v, z + 0.572 + wrinkle - drop - (0.03 if j == ny else 0))
    for i in range(nx):
        for j in range(ny):
            soft.face([lay(i, j + 1), lay(i + 1, j + 1), lay(i + 1, j), lay(i, j)], "cover")
    # The sheet folded back over it.
    fold = lambda i, j: (lay(i, 0)[0], y - 0.57 + 0.24 * j / 6 - 0.10, lay(i, 0)[2] + 0.010 + 0.006 * sin(i * 1.3 + j))
    for i in range(nx):
        for j in range(6):
            soft.face([fold(i, j), fold(i + 1, j), fold(i + 1, j + 1), fold(i, j + 1)], "linen")


def basin(fit, small, x, y, z):
    """A wall basin with nickelled taps and a looking-glass."""
    p = Path.poly([(x, y - 0.6), (x, y + 0.6)])
    outline = [(x, y - 0.30), (x + 0.34, y - 0.30), (x + 0.42, y - 0.20), (x + 0.42, y + 0.20), (x + 0.34, y + 0.30), (x, y + 0.30)]
    body = Polygon(outline)
    bowl = Point(x + 0.23, y).buffer(0.155, 20)
    fit.slab(body.difference(bowl), z + 0.68, z + 0.82, "china")
    fit.slab(bowl.buffer(0.004), z + 0.66, z + 0.69, "china")
    fit.cube(x, y - 0.30, z + 0.82, x + 0.03, y + 0.30, z + 0.94, "china")
    for k in (-0.13, 0.13):
        small.tube([(x + 0.07, y + k, z + 0.82), (x + 0.07, y + k, z + 0.90), (x + 0.16, y + k * 0.8, z + 0.895), (x + 0.17, y + k * 0.8, z + 0.865)], 0.011, "chrome", 10)
        small.turned(x + 0.07, y + k, [(0.028, z + 0.905), (0.028, z + 0.92), (0, z + 0.925)], "chrome", 12)
    small.tube([(x + 0.23, y, z + 0.67), (x + 0.23, y, z + 0.45), (x + 0.12, y, z + 0.42), (x, y, z + 0.42)], 0.018, "chrome", 12)
    fit.panel(p, box(0.33, z + 1.22, 0.87, z + 1.88), 0.012, 0.0, "mirror", "mirror", "chrome", "chrome")
    small.tube([(x + 0.03, y - 0.52, z + 0.95), (x + 0.10, y - 0.52, z + 0.95), (x + 0.10, y - 0.36, z + 0.95), (x + 0.03, y - 0.36, z + 0.95)], 0.007, "chrome", 8)
    small.cube(x + 0.088, y - 0.505, z + 0.42, x + 0.112, y - 0.375, z + 0.955, "linen")


if __name__ == "__main__":
    build()
