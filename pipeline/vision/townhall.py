"""Municipio and Casa del Fascio of Portolago, Armando Bernabiti, 1935-38.

Sheet metres: x runs east along the piazza front, y runs north away from the sea. The outside of the building is no longer the sheet's: plan, openings and heights
were solved on 28 December 2026 from five old photographs, the air picture of 1940, two air pictures and two street photographs of today, all together
(canon/shells.toml). Walls inside stand where sheets A and B draw them. Heights are above the pavement before the piazza front.

Governing sheets (General State Archives of Greece, Leros; figs 33-36 of Politecnico di Torino thesis 16504,
PDF pp. 36-37):
  A  "Poste - Milizia - Farmacia ecc. Variante, pianoterra e 1o piano", plan at about 20 px to the metre;
  B  "Variante della pianta dell'ambulatorio e della farmacia", 1:20;
  C  elevations "Posta / Appartamenti" and "Fascio", with a section figured 9.60 overall, 4.00 + 0.20 + 4.00
     between floors and "+0.15 dal marciapiede" for the shop floor;
  D  elevations "Municipio / Posta" and "Fronte sul mare", lettered CASA LITTORIA.
Where the building left the sheets: the avenue's front leans 3.4 degrees out of square and is 0.4 m shorter; the parapet stands 9.30 m high and the drum 12.45 m, against 9.60 and
13.0; the drum's arched and round lights stand 40 degrees apart; the wide window to the piazza has three lights; two of the six windows to via dei Veneziani are small; the room
behind the drum is closed. The piazza front shows neither balconies nor the lettering and bundle that sheet C draws over the window, so these are left off (DRAWN_SIGN).

The lost seaward wing was not built as sheet D draws it. It leaned out of square like the avenue's front, and ran 18.2 m to the bay. Its front to the square had three plain bays,
with two portholes one over the other, a framed group of three tall lights, and a porthole over a low window above them. A balcony wrapped the corner towards the bay. The sea front
is on a postcard: a stone portal round two openings, the closed end of the portico, a loggia of three bays bordered with dentils, raised pale letters, and a banded pillar on the
corner that carries the flagpole. The air picture of 1940 gives its roofs: a hall raised 1.05 m above the rest, a pale terrace beside it, and parapets between. The depth of the
recesses, the deeper wash of the sea front, its walls to the yard and all rooms inside it are (inferred). So are the store and yard wall to the west, the chimney, the
downpipes, the lamps and the furniture other than the pharmacy's fixed fittings. Against the wing's blank west wall stands the older two-storey neoclassical house (later lost; date of loss not known), built as its own named part (`Lost • Older house`): south front setback, plinth, stringcourse, stepped classical cornice, parapet, east-bay barred ground window and segmental-arched shuttered upper window from the postcard (`casa-littoria.jpg`) and `O0615`; west end, west-bay ground doorway and upper shuttered window from `O0375`; flat roof footprint from `aerial.jpg` (1940); plain north and west walls, dark shutter colour and internal slabs are (inferred).
Colours: the render is white (thesis pp. 48 and 70). Oxide red for the lines that read dark in the photograph and
cream joinery are (inferred). Floor tiles follow the note on sheet A: a white band against the walls, a second band,
then white with rose or white with yellow, and all yellow in the washrooms; the 20 cm tile is (inferred).
"""

from math import asin, cos, degrees, pi, radians, sin, tan
import random

import bpy
from mathutils import Vector
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import kit
from kit import Body, Path, arch, disc, ledge, rect, roller
import arredi
import materials as M
from scuola import spline
import canon

# Heights are above the pavement before the main front, 1.25 m over the zero of the town's levels. Floors and slabs are sheet C's figures. String, parapets, drum and openings are the
# building's own, solved from ten pictures at once with its plan (canon/shells.toml): the parapet was built 0.3 m lower than the sheet, the drum half a metre.
FL, CEIL, UP, TOPC, ROOF, PAR = 0.15, 4.15, 4.35, 8.35, 8.65, 9.30
STR0, STR1 = 4.88, 5.06                           # string course, the head of the corner's parapet and the sill of the first floor
HEAD = 3.35                                       # portico openings
LOW = -0.55                                       # every wall goes down to here. The pavement falls 0.3 m towards the bay
CAP = 0.19                                        # depth of the dark coping, from the 1930s photograph
DRAWN_SIGN = False                                # sheet C letters the piazza front; the 1930s photograph shows that wall plain
C, R, TOWER = (33.30, 27.54), 4.21, 12.45         # the drum
S, NORTH, WEND = 19.68, 48.36, 11.83
EAST, YE, LEAN = 40.21, 44.80, 3.44               # the corner of the avenue and via dei Veneziani; the avenue's front leans 3.4 degrees out of the sheet's square
RC = 5.21                                         # the great turn of the portico
XT, RW, YT, RE = 33.95, 1.91, 26.88, 2.21         # the rounded ends of the two upper ranges, either side of the drum
XN, XE, RN, YC, YR = 14.40, 35.0, 2.40, 39.23, 29.75      # the back range: west end, east wall and its round corner; the court's north and south walls
EW = 28.3                                         # court face of the post office range
BAY = (18.25, 30.1, 2.45)                         # stair bay
avenue = lambda y: EAST + tan(radians(LEAN)) * (YE - y)      # where the avenue's front stands


def _turn(y, r):
    """The middle and the end of an arc that runs from a front on y - r into the avenue's front."""
    x = EAST + (-r - sin(radians(LEAN)) * (y - YE)) / cos(radians(LEAN))
    return x, (x + r * cos(radians(LEAN)), y + r * sin(radians(LEAN)))


(_cx, _a), (_ux, _u) = _turn(S + RC, RC), _turn(YT + RE, RE)
# The lost wing, on the same sheet: its outline from the store round by the bay to the square. Front, sea front and corner are measured on the square's photographs, the postcard, a view from
# the water and the air picture of 1940 together (0.1 to 0.2 m); its two walls to the yard on the air picture alone (0.4 m).
WX0, WX1 = 10.0, 21.96                            # where it meets the building that stands
SEA, SX = -0.07, (2.62, 17.45)                    # the sea front, lettered CASA LITTORIA
RIM = [(WX0, S - 0.003), (WX0, 10.1), (5.4, 10.1), (5.4, 5.75), (1.51, 5.75), (SX[0], SEA), (SX[1], SEA), (17.78, 1.82), (22.97, 1.40), (WX1, S - 0.003)]
WING = Polygon(RIM[1:-1] + [(WX1, S), (WX0, S)])
WHEAD, WPAR, SPAR, HPAR, YPAR = 3.35, 9.40, 9.53, 9.70, 9.35      # its openings, and its parapets: to the square, to the bay, round the raised hall, to the yard
BAYS = [(3.01, 7.12), (8.60, 12.75), (14.22, 18.24)]      # the openings of its front, from edge to edge
PILLAR = (17.27, -0.56, 0.53)                     # the banded pillar on the corner: middle and radius
WFL = 0.02                                        # the floor of its portico, on a level with the pavement

SITES = {"townhall": dict(site="22", **canon.place("townhall"),
                          plot=[(-10, -3), (45, -3), (45, 51), (-10, 51)], street=[(45, -3), (55, -3), (55, 62), (45, 62)])}
VIEWS = dict(
    piazza=dict(at=(53.5, 3.0, 1.72), to=(29.5, 25.0, 6.7), lens=27, day="1939-03-21", hour=7.6, sky="clear", stops=-0.8),
    front=dict(at=(33.5, -6.6, 1.72), to=(30.6, 20.0, 5.9), lens=26, day="1939-03-21", hour=8.3, stops=-0.6),
    sea=dict(at=(31.0, -6.6, 1.72), to=(20.4, 9.5, 4.5), lens=24, day="1939-03-21", hour=8.1, stops=-0.7),
    post=dict(at=(53.4, 46.6, 1.72), to=(38.0, 34.5, 5.0), lens=28, day="1939-03-21", hour=8.0, stops=-0.7),
    lane=dict(at=(38.0, 57.5, 1.72), to=(27.2, 47.0, 4.4), lens=28, day="1939-06-15", hour=7.4),
    tower=dict(at=(48.5, 8.0, 1.72), to=(33.4, 26.4, 8.6), lens=50, day="1939-03-21", hour=7.6, sky="clear", stops=-0.8),
    corner=dict(at=(41.2, 17.6, 1.75), to=(35.0, 25.0, 2.1), lens=35, day="1939-03-21", hour=8.4),
    window=dict(at=(30.8, 14.6, 1.72), to=(27.2, 20.0, 6.0), lens=50, day="1939-03-21", hour=9.0),
    portico=dict(at=(37.9, 43.4, 1.75), to=(37.4, 26.0, 1.95), lens=28, day="1939-03-21", hour=8.4, stops=0.9),
    # Seven in the morning in early March: the sun comes in low under the portico and reaches along the floor.
    letters=dict(at=(36.30, 42.45, 1.50), to=(35.88, 38.0, 1.38), lens=35, day="1939-03-05", hour=7.9, sky="clear low", focus=(2.8, 1.85), trim=0.15),
    bicycle=dict(at=(37.60, 43.25, 1.42), to=(36.05, 36.0, 1.45), lens=32, day="1939-03-05", hour=7.9, sky="clear low", focus=(4.0, 3.3), trim=0.15),
    door=dict(at=(39.2, 21.4, 1.75), to=(34.6, 25.3, 1.80), lens=40, day="1939-03-21", hour=8.4, stops=0.7),
    court=dict(at=(26.9, 37.3, 1.75), to=(18.4, 31.2, 3.9), lens=24, day="1939-04-30", hour=11.0, stops=0.3),
    hall=dict(at=(17.35, 25.35, 1.75), to=(17.75, 30.6, 2.35), lens=22, day="1939-03-21", hour=12.0, stops=4.3),
    stair=dict(at=(16.75, 27.25, 6.10), to=(18.75, 30.9, 3.5), lens=22, day="1939-03-21", hour=12.0, stops=3.2),
    council=dict(at=(19.85, 39.50, 1.75), to=(14.9, 40.9, 2.15), lens=25, day="1939-03-21", hour=16.1, stops=2.6, warmth=-0.8),
    pharmacy=dict(at=(34.3, 25.75, 1.80), to=(30.4, 28.6, 1.55), lens=24, day="1939-04-30", hour=6.6, stops=2.4),
    archive=dict(at=(73.1, -19.3, 1.5), to=(46.4, 22.6, 6.7), lens=55.6, day="1939-03-21", hour=11.3),     # the station of the 1930s photograph, by resection
    air=dict(at=(66, -18, 30), to=(26, 27, 3), lens=34, day="1939-03-21", hour=9.0),
)
MORNING = dict(day="1939-03-21", hour=7.7, sky="clear", exposure=-0.7)
# The quay edge lies about 11 m south of the wing (modern aerial photograph), so the walking cameras stay north of y = -7.
SHOTS = [
    dict(shot="townhall-1-piazza", site="townhall", light=MORNING,
         keys=[(0, (58.4, -6.6, 1.72), (31.0, 24.5, 6.45), 28), (4.5, (55.4, -3.2, 1.72), (31.8, 25.2, 6.9), 28), (9, (52.2, 0.6, 1.72), (32.8, 26.4, 7.4), 28)]),
    dict(shot="townhall-2-portico", site="townhall", light=dict(day="1939-03-21", hour=8.25, sky="blue", exposure=0.9),
         keys=[(0, (37.8, 43.2, 1.72), (37.7, 26.5, 1.9), 28), (4.5, (37.75, 39.2, 1.72), (37.5, 24.5, 1.95), 28), (9, (37.7, 35.0, 1.72), (36.3, 24.5, 2.0), 28)]),
    dict(shot="townhall-3-wing", site="townhall", light=dict(day="1939-03-21", hour=8.1, sky="blue", exposure=-0.7),
         keys=[(0, (38.0, -6.4, 1.72), (19.0, 9.5, 4.6), 26), (4, (34.9, -6.1, 1.72), (19.4, 9.5, 4.8), 26), (8, (31.8, -5.6, 1.72), (19.8, 9.5, 5.0), 26)]),
    dict(shot="townhall-4-stair", site="townhall", light=dict(day="1939-03-21", hour=12.0, sky="blue", exposure=4.2),
         keys=[(0, (17.3, 25.4, 1.72), (17.5, 30.5, 2.3), 24), (3.5, (17.15, 26.9, 1.72), (18.0, 31.2, 3.4), 24), (7, (17.05, 27.7, 1.75), (18.6, 31.4, 5.2), 24)]),
    dict(shot="townhall-5-court", site="townhall", light=dict(day="1939-04-30", hour=11.0, sky="high", exposure=0.3),
         keys=[(0, (27.0, 37.6, 1.72), (17.0, 33.0, 3.4), 26), (4, (24.4, 37.0, 1.72), (17.4, 32.2, 4.0), 26), (8, (22.3, 36.4, 1.72), (18.1, 31.6, 4.8), 26)]),
]


def linen(name, hexa):
    """Thin curtain cloth: light passes through and is scattered."""
    t = M.Tree(name)
    a, b, m = t.add("ShaderNodeBsdfDiffuse"), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeMixShader")
    a.inputs[0].default_value = b.inputs[0].default_value = M.srgb(hexa)
    m.inputs[0].default_value = 0.45
    t.link(a, m.inputs[1])
    t.link(b, m.inputs[2])
    t.link(m, t.out.inputs[0])
    return t.mat


def palette():
    white, rose, yellow = "e6e0d1", "c98d78", "d9b667"
    return dict(
        wall=M.plaster("Town hall white", "ebe5d8"),
        inside=M.paint("Room white", "f1ede3", 0.86),
        gallery=M.plaster("Portico cream", "ead9b2", grain=0.7, dust=0.3),
        dado=M.paint("Oil paint dado", "b9b594", 0.42),
        trim=M.plaster("Oxide red line", "7c3628", rough=0.75, dust=0),
        frame=M.plaster("Cast stone", "ddd2ba", rough=0.8, grain=0.5, dust=0.25),
        slabs=M.stone("Facing stone", "d5c8aa", "baa983", rough=0.62),
        plinth=M.stone("Plinth stone", "bfb196", "998b6e", rough=0.8),
        kerb=M.stone("Kerb stone", "cfc5af", "b1a48b", rough=0.75),
        joinery=M.paint("Cream joinery", "e9e2cd", 0.35),
        door=M.paint("Varnished doors", "6d4326", 0.28),
        oak=M.paint("Oak", "93663c", 0.42), walnut=M.boards("Town hall walnut", hexa="60401f", rough=0.33), rail=M.solid_walnut("Town hall rail", "60401f"),
        iron=M.paint("Dark iron", "23282a", 0.45, 0.5), bronze=M.paint("Bronze", "4c3b24", 0.38, 0.85), cast=bronze(), handled=bronze("Letter box bronze, handled", "7a5c38", "c79c63", 0.55),
        pitch=M.paint("Inside of the letter box", "0d0b09", 0.8),
        brass=M.paint("Lacquered brass", "a98a48", 0.28, 0.9), milk=M.paint("Opal glass", "f4f0e4", 0.16),
        blind=M.paint("Wood blind", "c9b68e", 0.5), zinc=M.paint("Zinc", "8f979a", 0.42, 0.7),
        glass=M.glass("Town hall glass"), cloth=linen("Linen curtain", "f1ead9"),
        seawash=M.plaster("Sea front wash", "b9966a", grain=1.1, dust=0.5), slats=M.paint("Slatted blinds", "d9c9a0", 0.5),
        pillar=M.stone("Banded pillar, pale", "a08d6a", "8a7756", rough=0.85), pillardark=M.stone("Banded pillar, dark", "85735a", "6f604a", rough=0.88),
        roof=M.roofing("Town hall roof"),
        terrace=M.tiles("Corner terrace", "b06b4c", "a66145", 0.20, 0.6, "8b7763"),
        gallerytile=M.tiles("Portico field", "d8ccb1", "cbb995", 0.20, 0.36),
        band=M.tiles("White band", white, white, 0.20, 0.3, plain=True),
        rose=M.tiles("Rose band", rose, rose, 0.20, 0.3, plain=True),
        whiterose=M.tiles("White and rose", white, rose, 0.20, 0.3),
        whiteyellow=M.tiles("White and yellow", white, yellow, 0.20, 0.3),
        yellow=M.tiles("All yellow", yellow, yellow, 0.20, 0.3, plain=True),
        terrazzo=M.terrazzo("Stair terrazzo", "cfc6b4", ["8d8475", "ece7dc", "a8674a", "5b5a55"]),
        pave=M.surface("Town hall pavement", "marble_01", "c9bda4", 0.7, 0.5, 0.004),
        courtpave=M.surface("Court paving", "precast_stone_paving", "bdb199", 0.75, 0.6, 0.004),
        marble=M.terrazzo("White marble", "eceae2", ["ffffff", "d9d7cf", "c6c5bf"], 0.12, 150),
        jar=M.paint("White majolica", "efece2", 0.12), amber=M.paint("Amber glass", "5a2f12", 0.08), green=M.paint("Green cloth", "3f5a43", 0.95),
        paper=M.paint("Paper", "ece5d2", 0.85), leather=M.paint("Leather", "4a2c1c", 0.45),
        oldplinth=M.stone("Older house dark plinth", "4a4946", "3b3a38", rough=0.84),
        shutter=M.paint("Older house shutters", "344139", 0.48))


# Small parts ----------------------------------------------------------------

def around(b, path, s, z, w, h, wide=0.24, out=0.05, mat="frame", foot=False, d=-0.03):
    """A flat raised frame. foot=True leaves it open below, as round a doorway."""
    e = 0.004
    outer = box(s - w / 2 - wide, z - (0 if foot else wide), s + w / 2 + wide, z + h + wide)
    b.panel(path, outer.difference(box(s - w / 2 + e, z - (1 if foot else -e), s + w / 2 - e, z + h - e)), out, d, mat, mat, mat, mat)


def leaf(w, g, path, hole, d, rows, bars, mat, thick=0.044, stile=0.05, muntin=0.022, foot=0.0):
    """One sash or door leaf drawn as a shape on its own path."""
    x0, z0, x1, z1 = hole.bounds
    light = hole.buffer(-stile, join_style=2)
    if foot:
        light = light.difference(box(x0, z0, x1, z0 + foot))
    a0, b0, a1, b1 = light.bounds
    cut = [box(a0 - 1, b0 + (b1 - b0) * i / rows - muntin / 2, a1 + 1, b0 + (b1 - b0) * i / rows + muntin / 2) for i in range(1, rows)]
    cut += [box(a0 + (a1 - a0) * i / bars - muntin / 2, -99, a0 + (a1 - a0) * i / bars + muntin / 2, 99) for i in range(1, bars)]
    glass = light.difference(unary_union(cut)) if cut else light
    w.panel(path, hole.difference(glass), d + thick / 2, d - thick / 2, mat, mat, mat, mat)
    g.panel(path, light.buffer(0.004, join_style=2), d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")


def swung(path, s, d, hinge, wide, angle):
    """The line of a leaf that has been opened inwards. hinge is -1 or 1, the side it hangs on."""
    p = path.map(s, 0, d)
    q = path.map(s + 0.01, 0, d) - path.map(s - 0.01, 0, d)
    q.normalize()
    n = Vector((q.y, -q.x, 0))
    a = radians(angle)
    e = p + (-hinge * q * cos(a) - n * sin(a)) * wide
    ends = [(p.x, p.y), (e.x, e.y)]
    return Path.poly(ends if hinge < 0 else ends[::-1])


def window(o, path, s, z, w, h, leaves=2, rows=5, d=-0.17, opened=None, head=None, bars=1, blind=0.0, curtain=None, mat="joinery", frame=0.05, knob=True):
    """A timber window. opened gives the angle of any leaf that stands ajar, by number."""
    wood, g, opened = o["wood"], o["panes"], opened or {}
    r = w / 2 if head == "arch" else 0
    outer = arch(s, z, w, h) if r else rect(s, z, w, h)
    inner = arch(s, z + frame, w - 2 * frame, h - frame) if r else rect(s, z + frame, w - 2 * frame, h - 2 * frame)
    wood.panel(path, outer.difference(inner), d + 0.035, d - 0.035, mat, mat, mat, mat)
    each = (w - 2 * frame) / leaves
    for k in range(leaves):
        a = s - w / 2 + frame + k * each
        hole = inner.intersection(box(a + 0.003, -99, a + each - 0.003, 99))
        if k in opened:
            side = -1 if k % 2 == 0 else 1
            line = swung(path, a if side < 0 else a + each, d, side, each - 0.006, opened[k])
            leaf(wood, g, line, affinity.translate(hole, -(a + 0.003), 0), 0, rows, bars, mat)
        else:
            leaf(wood, g, path, hole, d, rows, bars, mat)
        if knob and k % 2 == 0 and leaves > 1 and h > 0.9:
            c = path.map(a + each, z + h * 0.45, d - 0.04)
            wood.tube([c - Vector((0, 0, 0.06)), c + Vector((0, 0, 0.06))], 0.008, "brass", 6)
    if blind:
        roller(wood, path, s, z, w, h, blind, d=d + 0.075)
    if curtain:
        drapes(o["inner"], path, s, z, w, h + r, *curtain)


def drapes(b, path, s, z, w, h, left, right, d=-0.36, seed=None):
    """Two linen curtains on a brass rod, drawn back by uneven amounts (shares of the width)."""
    rnd = random.Random(seed or round(s * 97 + z * 31))
    top, low = z + h + 0.10, z - 0.10 - rnd.uniform(0, 0.05)
    b.tube([path.map(s - w / 2 - 0.12, top + 0.03, d), path.map(s + w / 2 + 0.12, top + 0.03, d)], 0.010, "brass", 8)
    for share, edge, way in ((left, s - w / 2 - 0.08, 1), (right, s + w / 2 + 0.08, -1)):
        if share <= 0:
            continue
        wide = w * share
        n, folds, phase = max(24, int(wide * 60)), max(3, int(wide * 9 + 3)), rnd.uniform(0, 6)
        rows = []
        for z_, spread, deep in ((top, 1.0, 0.018), (z + h * 0.45, 0.94, 0.030), (low, 1.03, 0.038)):
            rows.append([path.map(edge + way * wide * spread * i / n, z_, d + deep * sin(2 * pi * folds * i / n + phase + 0.35 * sin(5 * i / n))) for i in range(n + 1)])
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(n):
                b.face([r0[i], r0[i + 1], r1[i + 1], r1[i]], "cloth")


def handle(b, path, s, z, d, long=0.30, mat="brass"):
    p = [path.map(s, z - long / 2, d), path.map(s, z - long / 2, d + 0.05), path.map(s, z + long / 2, d + 0.05), path.map(s, z + long / 2, d)]
    b.tube(p, 0.010, mat, 8)
    for q in (z - long / 2, z + long / 2):
        b.panel(path, disc(s, q, 0.022, 14), d + 0.004, d - 0.002, mat, mat, mat, mat)


def doors(o, path, s, z, w, h, leaves=2, leafh=2.25, d=-0.20, kind="glass", mat="door", opened=None, plate=True):
    """Street doors: glazed with a brass kick plate, or boarded in five panels as they survive to via dei Veneziani."""
    wood, g, opened, f = o["wood"], o["panes"], opened or {}, 0.06
    outer = box(s - w / 2, z, s + w / 2, z + h)
    clear = box(s - w / 2 + f, z - 1, s + w / 2 - f, z + leafh)
    over = box(s - w / 2 + f, z + leafh + 0.07, s + w / 2 - f, z + h - f)
    high = h - leafh > 0.3
    wood.panel(path, outer.difference(unary_union([clear] + ([over] if high else []))), d + 0.045, d - 0.045, mat, mat, mat, mat)
    if high:
        for k in range(leaves):
            q = (w - 2 * f) / leaves
            leaf(wood, g, path, box(s - w / 2 + f + q * k + 0.002, z + leafh + 0.072, s - w / 2 + f + q * (k + 1) - 0.002, z + h - f - 0.002), d, 1, 1, mat, stile=0.035)
    each = (w - 2 * f) / leaves
    for k in range(leaves):
        a = s - w / 2 + f + k * each
        side = -1 if k == 0 else 1
        p, x0, dd = path, a + 0.003, d
        if k in opened:
            p, x0, dd = swung(path, a if side < 0 else a + each, d, side, each - 0.006, opened[k]), 0.0, 0.0
        x1 = x0 + each - 0.006
        whole = box(x0, z + 0.012, x1, z + leafh - 0.004)
        if kind == "glass":
            leaf(wood, g, p, whole, dd, 3, 1, mat, 0.048, 0.10, 0.028, foot=0.42)
            mid = box(x0 + 0.10, z + 0.12, x1 - 0.10, z + 0.40)
            wood.panel(p, mid.difference(mid.buffer(-0.025, join_style=2)), dd + 0.032, dd + 0.02, mat, mat, mat, mat)
            if plate:
                wood.panel(p, box(x0 + 0.03, z + 0.03, x1 - 0.03, z + 0.095), dd + 0.028, dd + 0.02, "brass", "brass", "brass", "brass")
        else:
            five = [box(x0 + 0.09, z + 0.14 + (leafh - 0.22) * i / 5, x1 - 0.09, z + 0.06 + (leafh - 0.22) * (i + 1) / 5) for i in range(5)]
            wood.panel(p, whole.difference(unary_union(five)), dd + 0.024, dd - 0.024, mat, mat, mat, mat)
            wood.panel(p, whole.buffer(-0.02, join_style=2), dd + 0.008, dd - 0.008, mat, mat, mat, mat)
            for q in five:
                wood.panel(p, q.buffer(-0.045, join_style=2), dd + 0.018, dd, mat, mat, mat, mat)
        grip = x1 - 0.05 if side < 0 else x0 + 0.05
        handle(wood, p, grip, z + 1.08, dd + 0.024, 0.26)
        if plate and k == leaves - 1:
            wood.panel(p, box(x0 + 0.16, z + (0.98 if kind != "glass" else 0.44), x0 + 0.42, z + (1.05 if kind != "glass" else 0.505)), dd + 0.034, dd + 0.015, "brass", "brass", "brass", "brass")
        for q in (0.25, leafh / 2, leafh - 0.25):
            c = p.map(x0 if side < 0 else x1, z + q, dd + 0.028)
            wood.tube([c - Vector((0, 0, 0.05)), c + Vector((0, 0, 0.05))], 0.009, "brass", 8)


def inside_door(o, path, s, z, w, leaves):
    """A panelled room door in a walnut architrave, shut, on the face of a wall."""
    doors(o, path, s, z + 0.005, w, 2.20, leaves, 2.13, 0.0, "panel", "door", plate=False)
    around(o["inner"], path, s, z, w, 2.20, 0.09, 0.052, "walnut", foot=True, d=-0.005)


def globe(b, x, y, top, drop, r=0.16):
    """An opal globe on a brass stem."""
    z = top - drop
    b.turned(x, y, [(0, top), (0.055, top), (0.05, top - 0.02), (0.012, top - 0.045), (0.012, z + r + 0.05), (0.06, z + r + 0.02), (0.062, z + r - 0.02), (0, z + r - 0.02)][::-1], "brass", 20)
    b.turned(x, y, [(r * sin(pi * k / 16), z - r * cos(pi * k / 16)) for k in range(16)] + [(0.05, z + r * 0.97)], "milk", 32)


def downpipe(b, path, s, z0, z1, hopper=True):
    p = lambda z, d=0.075: path.map(s, z, d)
    b.tube([p(z1), p(z0 + 0.18), path.map(s, z0 + 0.06, 0.17)], 0.045, "zinc", 14)
    for z in [z0 + 0.5 + (z1 - z0 - 0.9) * k / 3 for k in range(4)]:
        b.block(path, s - 0.056, s + 0.056, z, z + 0.035, 0.126, -0.01, "zinc")
    if hopper:
        b.profile(path, [(0.0, z1 - 0.05), (0.12, z1 - 0.05), (0.19, z1 + 0.10), (0.19, z1 + 0.24), (0.0, z1 + 0.24)], "zinc", s - 0.15, s + 0.15)


def porthole(o, b, path, s, z, r=0.50, ring=0.20, d=-0.16):
    """A round light with a raised ring and four glazing bars, as drawn."""
    wood, g = o["wood"], o["panes"]
    b.panel(path, disc(s, z, r + ring, 56).difference(disc(s, z, r - 0.004, 48)), 0.05, -0.03, "frame", "frame", "frame", "frame")
    inner = disc(s, z, r - 0.045, 48)
    cut = [box(s - r, z + q - 0.011, s + r, z + q + 0.011) for q in (-r * 0.45, 0, r * 0.45)] + [box(s - 0.014, z - r, s + 0.014, z + r)]
    wood.panel(path, disc(s, z, r + 0.01, 48).difference(inner.difference(unary_union(cut))), d + 0.022, d - 0.022, "joinery", "joinery", "joinery", "joinery")
    g.panel(path, inner.buffer(0.004), d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")


def arcline(c, rx, ry, a0, a1, n=20):
    return [(c[0] + rx * cos(radians(a0 + (a1 - a0) * k / n)), c[1] + ry * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


GLYPHS = {
    "A": (0.78, [[(0, 0), (0.39, 1), (0.78, 0)], [(0.13, 0.30), (0.65, 0.30)]]),
    "C": (0.80, [arcline((0.48, 0.5), 0.44, 0.44, 48, 312)]),
    "D": (0.76, [[(0.06, 0.06), (0.30, 0.06)] + arcline((0.30, 0.5), 0.40, 0.44, -90, 90)[1:] + [(0.06, 0.94), (0.06, 0.0)]]),
    "E": (0.52, [[(0.52, 0.06), (0.06, 0.06), (0.06, 0.94), (0.52, 0.94)], [(0.06, 0.5), (0.46, 0.5)]]),
    "F": (0.50, [[(0.06, 0.0), (0.06, 0.94), (0.52, 0.94)], [(0.06, 0.5), (0.46, 0.5)]]),
    "I": (0.12, [[(0.06, 0), (0.06, 1)]]), "L": (0.50, [[(0.06, 1), (0.06, 0.06), (0.50, 0.06)]]),
    "O": (0.96, [arcline((0.48, 0.5), 0.44, 0.44, 0, 360, 40)]),
    "M": (0.86, [[(0.06, 0), (0.06, 1)], [(0.06, 0.94), (0.43, 0.30), (0.80, 0.94)], [(0.80, 1), (0.80, 0)]]),
    "P": (0.58, [[(0.06, 0), (0.06, 0.94), (0.30, 0.94)] + arcline((0.30, 0.70), 0.24, 0.24, 90, -90)[1:] + [(0.06, 0.46)]]),
    "R": (0.62, [[(0.06, 0), (0.06, 0.94), (0.32, 0.94)] + arcline((0.32, 0.70), 0.24, 0.24, 90, -90)[1:] + [(0.06, 0.46)], [(0.30, 0.46), (0.60, 0.0)]]),
    "s": (0.68, [[(0.0, 0.12), (0.12, 0.17), (0.22, 0.25), (0.29, 0.38), (0.42, 0.74), (0.48, 0.85), (0.56, 0.91), (0.68, 0.94)]]),          # the slanting S of CASA LITTORIA
    "S": (0.56, [arcline((0.28, 0.715), 0.22, 0.225, 30, 270, 16) + arcline((0.28, 0.275), 0.22, 0.215, 90, -150, 16)[1:]]),
    "T": (0.64, [[(0.32, 0), (0.32, 0.94)], [(0, 0.94), (0.64, 0.94)]]),
}


def bronze(name="Letter box bronze", hexa="5f4a31", rubbed="b18a56", hands=0.0):
    """Cast bronze under years of wax and cloths: an even brown that hardly varies across the plate, darker where a cloth cannot reach, bright along the
    edges that wear. hands is how far fingers have polished the whole of the piece."""
    t = M.Tree(name)
    at = t.place()
    cloud, grain = t.noise(at, 5.0, 3, 0.5), t.noise(at, 420.0, 3, 0.55)

    def round_about(reach, inside):
        o = t.add("ShaderNodeAmbientOcclusion", samples=6, inside=inside, only_local=True)
        o.inputs["Distance"].default_value = reach
        return o.outputs["AO"]
    worn, deep = t.ramp(round_about(0.004, True), 0.78, 0.45), t.ramp(round_about(0.016, False), 0.92, 0.40)
    plain = t.mix(M.srgb(hexa), M.srgb(rubbed), hands)
    c = t.mix(plain, t.mix((0.90, 0.91, 0.92, 1), (1.07, 1.05, 1.02, 1), t.ramp(cloud.outputs[0], 0.35, 0.65)), 1.0, "MULTIPLY")
    c = t.mix(c, M.srgb(rubbed), t.mix((0, 0, 0, 1), (0.75, 0.75, 0.75, 1), worn))
    c = t.mix(c, M.srgb("2f2a20"), t.mix((0, 0, 0, 1), (0.70, 0.70, 0.70, 1), deep))
    s = t.shader(None, 0.35, Metallic=1.0)
    t.links.new(c, s.inputs["Base Color"])
    dull = t.mix((0.40 - 0.10 * hands,) * 3 + (1,), (0.47 - 0.10 * hands,) * 3 + (1,), t.ramp(cloud.outputs[0], 0.35, 0.65))
    t.links.new(t.mix(dull, (0.62, 0.62, 0.62, 1), deep), s.inputs["Roughness"])
    t.link(t.bump(grain.outputs[0], 0.22, 0.00025), s.inputs["Normal"])
    return t.mat


def letterbox(b, path, c):
    """Two slots under their flaps and two doors to empty them, on one cast plate, 0.78 by 0.62 m. The plan gives the place
    and the two halves. The rest is inferred: the plate, the words, the hinges, the locks, and the letter that somebody has not pushed right in."""
    def ring(shape, by):
        return shape.difference(shape.buffer(-by, join_style=2))
    plate, mouths = rect(c, 1.02, 0.78, 0.62), [rect(c + q, 1.440, 0.262, 0.030) for q in (-0.18, 0.18)]
    b.panel(path, plate.difference(unary_union(mouths)), 0.014, -0.01, *["cast"] * 4)
    b.panel(path, unary_union(mouths).buffer(0.01), 0.0015, -0.01, *["pitch"] * 4)
    b.panel(path, ring(plate, 0.030), 0.032, 0.010, *["cast"] * 4)
    b.panel(path, ring(plate.buffer(-0.030, join_style=2), 0.009), 0.022, 0.010, *["cast"] * 4)
    b.panel(path, rect(c, 1.05, 0.016, 0.56), 0.022, 0.010, *["cast"] * 4)
    for k, q in enumerate((-0.18, 0.18)):
        s = c + q
        # The lip round the slot, a rod for a hinge, and the flap: thick at the hinge, thin and turned out at the edge that fingers lift.
        b.panel(path, rect(s, 1.428, 0.306, 0.058).difference(rect(s, 1.440, 0.262, 0.030)), 0.020, 0.012, *["cast"] * 4)
        b.tube([path.map(s - 0.150, 1.488, 0.026), path.map(s + 0.150, 1.488, 0.026)], 0.0048, "handled", 14)
        for e in (-0.146, 0.146):
            b.panel(path, rect(s + e, 1.480, 0.012, 0.018), 0.031, 0.012, *["cast"] * 4)
        shut = [(0.024, 1.484), (0.0270, 1.462), (0.0300, 1.440), (0.0350, 1.430), (0.0425, 1.4245), (0.0440, 1.4262), (0.0375, 1.4325), (0.0335, 1.442), (0.0305, 1.463), (0.0290, 1.484)]

        def swung_up(a):
            """The flap turned out about its rod by an angle a."""
            return [(0.026 + (d - 0.026) * cos(a) + (1.488 - z) * sin(a), 1.488 - (1.488 - z) * cos(a) + (d - 0.026) * sin(a)) for d, z in shut]
        lift = 0.0
        while k and min(z - (1.4425 + 0.30 * (0.045 - d)) for d, z in swung_up(lift) if d > 0.031) < 0.0024:
            lift += 0.004                                        # until its lip lies on the letter
        hang = swung_up(lift)
        b.profile(path, hang, "handled", s - 0.138, s + 0.138)
        word, wide = ("LETTERE", 0.150) if not k else ("STAMPE", 0.140)
        lettering(b, path, word, s - wide / 2, s + wide / 2, 1.528, 0.026, "handled", 0.0185, 0.16, 0.006)
        # The door below, on two hinges at its outer edge, with a lock towards the middle.
        door = rect(s, 1.085, 0.300, 0.300)
        b.panel(path, door, 0.0215, 0.012, *["cast"] * 4)
        b.panel(path, ring(door.buffer(-0.022, join_style=2), 0.006), 0.0245, 0.020, *["cast"] * 4)
        edge = s + (0.156 if k else -0.156)
        for z in (1.130, 1.300):
            b.tube([path.map(edge, z, 0.022), path.map(edge, z + 0.045, 0.022)], 0.0055, "cast", 14)
            for y in (-0.0012, 0.0452):
                b.tube([path.map(edge, z + y - 0.0015, 0.022), path.map(edge, z + y + 0.0025, 0.022)], 0.0068, "cast", 14)
        lock = s + (-0.112 if k else 0.112)
        b.panel(path, disc(lock, 1.236, 0.0150, 30).difference(unary_union([disc(lock, 1.2385, 0.0028, 12), rect(lock, 1.2290, 0.0026, 0.009)])), 0.0262, 0.020, *["handled"] * 4)
        b.panel(path, disc(lock, 1.236, 0.0060, 12), 0.0222, 0.020, *["pitch"] * 4)
        for x in (-0.375, -0.005) if not k else (0.005, 0.375):
            for z in (1.036, 1.330, 1.624):
                if abs(x) > 0.1:
                    b.panel(path, disc(c + x, z, 0.0065, 16).difference(rect(c + x, z - 0.0007, 0.013, 0.0014)), 0.0345, 0.030, *["handled"] * 4)
    # A letter left half way in: an envelope of cream paper, back uppermost, resting on the lip and lifting the flap.
    s, w = c + 0.205, 0.150
    m = lambda u, v, up=0.0: path.map(s + u, 1.4425 + 0.30 * (0.045 - v) + up + 0.0010 * cos(u * 21), v + u * 0.05)
    U, V = [w * (k / 10 - 0.5) for k in range(11)], [0.004 + 0.0125 * k for k in range(6)]
    for i in range(10):
        for j in range(5):
            top = [m(U[i], V[j]), m(U[i + 1], V[j]), m(U[i + 1], V[j + 1]), m(U[i], V[j + 1])]
            b.face(top, "paper")
            b.face([m(*q, -0.0011) for q in ((U[i], V[j]), (U[i], V[j + 1]), (U[i + 1], V[j + 1]), (U[i + 1], V[j]))], "paper")
    for i in range(10):
        b.face([m(U[i], V[5]), m(U[i + 1], V[5]), m(U[i + 1], V[5], -0.0011), m(U[i], V[5], -0.0011)], "paper")
    for u in (U[0], U[-1]):
        for j in range(5):
            b.face([m(u, V[j]), m(u, V[j + 1]), m(u, V[j + 1], -0.0011), m(u, V[j], -0.0011)], "paper")


def lettering(b, path, text, s0, s1, z, high, mat="bronze", out=0.055, stroke=0.12, thick=0.030):
    """Cut-out capitals standing just off the wall, spaced to fill s0 to s1. Small ones, cast in one piece with their plate, have no pins."""
    wide = [GLYPHS[c][0] * high if c != " " else 0.45 * high for c in text]
    gap = (s1 - s0 - sum(wide)) / (len(text) - 1)
    s = s0
    for c, w in zip(text, wide):
        if c != " ":
            shape = unary_union([LineString(q).buffer(stroke / 2, cap_style=2, join_style=2, mitre_limit=3) for q in GLYPHS[c][1]]).intersection(box(-1, 0, 2, 1))
            shape = affinity.translate(affinity.scale(shape, high, high, origin=(0, 0)), s, z)
            b.panel(path, shape, out, out - thick, mat, mat, mat, mat)
            x0, y0, x1, y1 = shape.bounds
            for q in (y0 + high * 0.2, y1 - high * 0.2) if high > 0.1 else ():
                hit = [p for p in kit.pieces(shape.intersection(box(x0 - 1, q - 0.01, x1 + 1, q + 0.01)))]
                for p in hit[:2]:
                    b.tube([path.map(p.centroid.x, q, out - 0.02), path.map(p.centroid.x, q, -0.02)], 0.006, mat, 6)
        s += w + gap


# The letters of the sea front, each between the edges read on the postcard
SEALETTERS = [("C", 4.46, 5.29), ("A", 5.52, 6.27), ("s", 6.46, 7.41), ("A", 7.28, 8.07), ("L", 9.11, 9.81), ("I", 10.03, 10.18), ("T", 10.28, 11.01), ("T", 11.14, 11.85),
              ("O", 11.78, 12.95), ("R", 13.13, 13.92), ("I", 14.04, 14.20), ("A", 14.32, 15.22)]


def signboard(b, path, letters, z, high, mat, out, stroke):
    """Plaster capitals built on to the wall, each drawn as wide as its own two edges ask."""
    for c, s0, s1 in letters:
        lines = GLYPHS[c][1]
        us = [u for q in lines for u, _ in q]
        lo, wide = min(us), max(us) - min(us)
        fit = lambda u: s0 + stroke / 2 + (u - lo) / wide * (s1 - s0 - stroke) if wide > 0.01 else (s0 + s1) / 2
        shape = unary_union([LineString([(fit(u), z + v * high) for u, v in q]).buffer(stroke / 2, cap_style=2, join_style=2, mitre_limit=3) for q in lines])
        b.panel(path, shape.intersection(box(s0 - 0.2, z, s1 + 0.2, z + high)), out, -0.01, mat, mat, mat, mat)


def rods(b, path, s, z0, z1, w=0.52, mat="bronze"):
    """The bundle drawn over the lettering, kept to its plain rods and bands (no axe is drawn)."""
    n = 7
    for k in range(n):
        u = s - w / 2 + w * (k + 0.5) / n
        d = 0.03 + 0.11 * cos(pi * (k + 0.5 - n / 2) / n * 0.9)
        b.tube([path.map(u, z0, d), path.map(u, z1 - 0.06, d)], w / n * 0.52, mat, 12)
    for q, e in ((z0 - 0.02, 0.05), (z0 + (z1 - z0) * 0.36, 0.02), (z0 + (z1 - z0) * 0.70, 0.02), (z1 - 0.09, 0.09)):
        b.block(path, s - w / 2 - e, s + w / 2 + e, q, q + (0.09 if e > 0.03 else 0.05), 0.20, -0.01, mat)


# Rooms -------------------------------------------------------------------------

def floor(b, shape, field, band="band", counter="rose", top=FL, raise_=0.004):
    """White band against the walls, a coloured counter-band, then the field, as the note on sheet A asks."""
    a, c = shape.buffer(-0.40, join_style=2), shape.buffer(-0.60, join_style=2)
    b.slab(shape.difference(a), top - 0.03, top + raise_, band)
    b.slab(a.difference(c), top - 0.03, top + raise_, counter)
    b.slab(c, top - 0.03, top + raise_, field)


def room(b, x0, y0, x1, y1, z0, z1, mat="inside", dado=None, skirt=True, gaps=()):
    """A skirting, a dado and the coved ceiling of the section round one rectangular room."""
    p = Path.poly([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], closed=True)       # walked with the room on the right
    cuts = sorted(gaps)
    runs, s = [], 0.0
    for a, c in cuts:
        runs.append((s, a))
        s = c
    runs.append((s, p.length))
    for a, c in runs:
        if c - a > 0.05:
            if skirt:
                b.block(p, a, c, z0, z0 + 0.12, 0.018, -0.01, "marble" if dado else "oak")
            if dado:
                b.block(p, a, c, z0 + 0.12, z0 + 1.30, 0.004, -0.004, dado)
                b.block(p, a, c, z0 + 1.30, z0 + 1.325, 0.008, -0.004, "trim")
    k = 0.16
    b.profile(p, [(-0.01, z1 + 0.01), (-0.01, z1 - k)] + [(k - k * cos(pi / 2 * i / 8), z1 - k + k * sin(pi / 2 * i / 8)) for i in range(9)][0:] + [(k, z1 + 0.01)], mat)
    return p


def chair(b, x, y, a, z=FL, seat="leather", wood="walnut"):
    """A plain office chair, about 45 cm wide."""
    t, u = (cos(a), sin(a)), (-sin(a), cos(a))
    at = lambda p, q, h: (x + p * t[0] + q * u[0], y + p * t[1] + q * u[1], z + h)
    for p in (-0.19, 0.19):
        b.tube([at(p, -0.19, 0), at(p, -0.19, 0.44)], 0.017, wood, 8)
        b.tube([at(p, 0.20, 0), at(p, 0.20, 0.44), at(p * 0.97, 0.27, 0.90)], 0.017, wood, 8)
        b.tube([at(p, -0.19, 0.16), at(p, 0.20, 0.16)], 0.010, wood, 6)
    pad = [at(-0.22, -0.22, 0), at(0.22, -0.22, 0), at(0.21, 0.21, 0), at(-0.21, 0.21, 0)]
    b.slab(Polygon([(p[0], p[1]) for p in pad]), z + 0.43, z + 0.475, seat)
    for h0, h1 in ((0.58, 0.64), (0.80, 0.90)):
        q0 = 0.20 + 0.07 * (h0 - 0.44) / 0.46
        c = [at(-0.19, q0, h0), at(0.19, q0, h0), at(0.19, q0 + 0.018, h0), at(-0.19, q0 + 0.018, h0)]
        dd = 0.07 * (h1 - h0) / 0.46
        e = [at(-0.19, q0 + dd, h1), at(0.19, q0 + dd, h1), at(0.19, q0 + dd + 0.018, h1), at(-0.19, q0 + dd + 0.018, h1)]
        b.face(c[::-1], wood)
        b.face(e, wood)
        for i in range(4):
            j = (i + 1) % 4
            b.face([c[i], c[j], e[j], e[i]], wood)


def table(b, x0, y0, x1, y1, z=FL, high=0.76, mat="walnut", cloth=None):
    b.cube(x0, y0, z + high - 0.035, x1, y1, z + high, mat)
    b.cube(x0 + 0.08, y0 + 0.08, z + high - 0.13, x1 - 0.08, y1 - 0.08, z + high - 0.034, mat)
    for x in (x0 + 0.09, x1 - 0.17):
        for y in (y0 + 0.09, y1 - 0.17):
            b.cube(x, y, z, x + 0.08, y + 0.08, z + high - 0.12, mat)
    if cloth:
        b.cube(x0 + 0.05, y0 + 0.05, z + high, x1 - 0.05, y1 - 0.05, z + high + 0.004, cloth)


def council(b, o):
    """The sala riunione on via dei Veneziani, 6.0 by 5.0 m on sheet A and a hand smaller as built, floored in white and rose. Furniture is inferred."""
    x0, y0, x1, y1 = XN + 0.47, YC + 0.47, 20.1, 44.3
    floor(o["floors"], box(x0, y0, x1, y1), "whiterose")
    west, north = lambda y: y - y0, lambda x: (y1 - y0) + x - x0
    east = lambda y: (y1 - y0) + (x1 - x0) + y1 - y
    room(b, x0, y0, x1, y1, FL, CEIL, gaps=[(west(41.05), west(42.35)), (north(17.75), north(18.65)), (east(43.55), east(42.45))])
    table(b, 15.7, 41.05, 19.0, 42.30, cloth="green")
    for i, (x, y, a) in enumerate(((16.3, 41.42, 0.1), (17.05, 41.95, -0.08), (17.9, 41.4, 0.02), (18.45, 41.98, 0.2))):
        q = affinity.rotate(box(x - 0.105, y - 0.148, x + 0.105, y + 0.148), degrees(a))
        b.slab(q, FL + 0.764, FL + 0.768 + 0.004 * i, "paper")
    b.turned(17.45, 41.68, [(0, FL + 0.764), (0.06, FL + 0.764), (0.05, FL + 0.80), (0.028, FL + 0.81), (0.03, FL + 0.85), (0, FL + 0.85)], "bronze", 20)
    # A sideboard with a clock on it. The clock's face, the chairs, the lamps and the map come from arredi.py.
    b.cube(20.09 - 0.46, 39.75, FL + 0.10, 20.09, 41.65, FL + 0.95, "walnut")
    b.cube(20.09 - 0.49, 39.72, FL + 0.95, 20.085, 41.68, FL + 0.985, "walnut")
    for k in range(3):
        y = 39.79 + 0.62 * k
        b.cube(20.09 - 0.475, y, FL + 0.16, 20.09 - 0.455, y + 0.58, FL + 0.90, "walnut")
        b.turned(20.09 - 0.485, y + 0.52, [(0, FL + 0.55), (0.013, FL + 0.557), (0.013, FL + 0.573), (0, FL + 0.58)], "brass", 10)
    b.cube(20.09 - 0.30, 40.52, FL + 0.985, 20.09 - 0.14, 40.88, FL + 1.24, "walnut")


def pharmacy(b, o):
    """Shelves, counter and chair as laid out on the 1:20 sheet B."""
    x0, y0, x1, y1 = 28.92, 25.02, 34.98, 29.56
    shape = Polygon([(x0, y0), (x1 - 1.0, y0), (x1, y0 + 1.0), (x1, y1), (x0, y1)])
    floor(o["floors"], shape, "whiterose")
    rnd = random.Random(5)

    def shelves(xa, ya, xb, yb, face, bays):
        """A glazed-height drug cabinet: drawers below, jars above."""
        along = xb - xa if face in "SN" else yb - ya
        b.cube(xa, ya, FL, xb, yb, FL + 0.08, "walnut")
        b.cube(xa, ya, FL + 0.08, xb, yb, FL + 0.90, "walnut")
        for z in (0.90, 1.24, 1.58, 1.92, 2.26):
            b.cube(xa - 0.01, ya - 0.01, FL + z, xb + 0.01, yb + 0.01, FL + z + 0.025, "walnut")
        b.cube(xa - 0.03, ya - 0.03, FL + 2.60, xb + 0.03, yb + 0.03, FL + 2.70, "walnut")
        for i in range(bays + 1):
            u = along * i / bays
            if face == "S":
                b.cube(xa + min(u, along - 0.025), ya, FL + 0.9, xa + min(u, along - 0.025) + 0.025, yb, FL + 2.6, "walnut")
            else:
                b.cube(xa, ya + min(u, along - 0.025), FL + 0.9, xb, ya + min(u, along - 0.025) + 0.025, FL + 2.6, "walnut")
        if face == "S":
            b.cube(xa + 0.004, yb - 0.012, FL + 0.9, xb - 0.004, yb - 0.002, FL + 2.6, "walnut")
        else:
            b.cube(xa + 0.002, ya + 0.004, FL + 0.9, xa + 0.012, yb - 0.004, FL + 2.6, "walnut")
        for i in range(bays):
            for j in range(3):
                u, w = along * i / bays + 0.02, along / bays - 0.04
                z = FL + 0.13 + 0.255 * j
                if face == "S":
                    b.cube(xa + u, ya - 0.012, z, xa + u + w, ya + 0.002, z + 0.235, "walnut")
                    c = (xa + u + w / 2, ya - 0.022)
                else:
                    b.cube(xb - 0.002, ya + u, z, xb + 0.012, ya + u + w, z + 0.235, "walnut")
                    c = (xb + 0.022, ya + u + w / 2)
                b.turned(*c, [(0, z + 0.105), (0.014, z + 0.112), (0.014, z + 0.128), (0, z + 0.135)], "brass", 10)
            for z in (0.925, 1.265, 1.605, 1.945, 2.285):
                u = 0.05
                kind = rnd.random()
                while u < along / bays - 0.06:
                    r = rnd.uniform(0.032, 0.052) if kind < 0.5 else rnd.uniform(0.026, 0.036)
                    h = rnd.uniform(0.17, 0.25)
                    c = (xa + along * i / bays + u + r, (ya + yb) / 2 - 0.04) if face == "S" else ((xa + xb) / 2 + 0.04, ya + along * i / bays + u + r)
                    q = FL + z
                    if kind < 0.5:
                        b.turned(*c, [(0, q), (r * 0.8, q), (r, q + h * 0.2), (r * 0.9, q + h * 0.65), (r, q + h * 0.72), (r * 0.6, q + h * 0.82), (r * 0.75, q + h * 0.85), (r * 0.3, q + h), (0, q + h)], "jar", 14)
                    else:
                        b.turned(*c, [(0, q), (r, q), (r, q + h * 0.62), (r * 0.4, q + h * 0.75), (r * 0.4, q + h * 0.88), (r * 0.55, q + h * 0.9), (r * 0.55, q + h), (0, q + h)], "amber", 14)
                    u += 2 * r + rnd.uniform(0.008, 0.03)

    shelves(30.32, y1 - 0.34, 34.13, y1, "S", 5)
    shelves(x0, 25.10, x0 + 0.32, 28.45, "E", 5)
    # Counter: 3.85 m long, with a marble top.
    b.cube(30.35, 27.62, FL, 34.15, 28.14, FL + 0.08, "plinth")
    b.cube(30.32, 27.60, FL + 0.08, 34.18, 28.16, FL + 0.98, "walnut")
    b.cube(30.26, 27.53, FL + 0.98, 34.24, 28.22, FL + 1.02, "marble")
    for i in range(5):
        a = 30.42 + 0.755 * i
        b.cube(a, 27.578, FL + 0.18, a + 0.64, 27.602, FL + 0.88, "walnut")
        b.cube(a + 0.06, 27.568, FL + 0.24, a + 0.58, 27.580, FL + 0.82, "walnut")
    # Scales, a jar and an order book.
    b.cube(31.2, 27.74, FL + 1.02, 31.55, 27.98, FL + 1.06, "walnut")
    b.tube([(31.375, 27.86, FL + 1.06), (31.375, 27.86, FL + 1.38)], 0.009, "brass", 10)
    b.tube([(31.20, 27.86, FL + 1.35), (31.55, 27.86, FL + 1.35)], 0.006, "brass", 8)
    for x in (31.20, 31.55):
        for a in (0, 2 * pi / 3, 4 * pi / 3):
            b.tube([(x, 27.86, FL + 1.35), (x + 0.055 * cos(a), 27.86 + 0.055 * sin(a), FL + 1.14)], 0.0012, "brass", 4)
        b.turned(x, 27.86, [(0, FL + 1.122), (0.05, FL + 1.128), (0.062, FL + 1.14), (0.058, FL + 1.14), (0, FL + 1.128)], "brass", 24)
    b.slab(affinity.rotate(box(32.6, 27.72, 32.85, 28.06), 8), FL + 1.02, FL + 1.04, "leather")
    b.turned(33.6, 27.9, [(0, FL + 1.02), (0.07, FL + 1.02), (0.085, FL + 1.08), (0.075, FL + 1.24), (0.085, FL + 1.27), (0.05, FL + 1.31), (0.06, FL + 1.32), (0.02, FL + 1.37), (0, FL + 1.37)], "jar", 24)
    chair(b, 30.2, 25.75, 2.6)
    globe(b, 32.2, 27.0, CEIL, 1.05, 0.18)


def stairs(b, o, iron):
    """Sheet A: eight straight risers, ten winders round the bay and eight more, about an open well with a solid guard."""
    rise = (UP - FL) / 26
    cx, cy, _ = BAY
    r1, r0, w0, w1 = 2.05, 0.62, cx - 2.05, cx + 2.05
    go, z = 0.285, FL

    def tread(shape, nose):
        nonlocal z
        z += rise
        whole = unary_union([shape, nose]) if nose is not None else shape
        b.slab(whole, z - 0.04, z, "terrazzo")
        # The riser stands back under its own nosing and nowhere else: at the wall and at the guard it runs in, so that no slit is left.
        b.slab(shape.buffer(0.003, join_style=2).difference(nose.buffer(0.004, join_style=2)), max(FL - 0.1, z - rise - 0.17), z - 0.04, "inside")

    y = cy - 8 * go + go
    for k in range(7):
        a = y + go * k
        tread(box(w0, a, cx - r0, a + go), box(w0, a - 0.022, cx - r0, a + 0.01))
    for k in range(10):
        a0, a1 = 180 - 18 * k, 180 - 18 * (k + 1)
        shape = Polygon(arcline((cx, cy), r0, r0, a0, a1, 4) + arcline((cx, cy), r1, r1, a1, a0, 6))
        nose = Polygon(arcline((cx, cy), r0, r0, a0 + 0.8, a0 - 0.5, 2) + arcline((cx, cy), r1, r1, a0 - 0.5, a0 + 0.62, 2)).buffer(0)
        tread(shape, nose)
    for k in range(8):
        a = cy - go * k
        tread(box(cx + r0, a - go, w1, a), box(cx + r0, a - 0.01, w1, a + 0.022))
    # A smooth plastered soffit follows the flights and the winders.
    under = [((w0, cy - 6.6 * go), (cx - r0, cy - 6.6 * go), FL - 0.60 * rise - 0.17), ((w0, cy), (cx - r0, cy), FL + 6 * rise - 0.17)]
    for k in range(1, 31):
        a = radians(180 - 6 * k)
        under.append(((cx + 2.04 * cos(a), cy + 2.04 * sin(a)), (cx + r0 * cos(a), cy + r0 * sin(a)), FL + (6 + k / 3) * rise - 0.17))
    under.append(((w1, cy - 8 * go), (cx + r0, cy - 8 * go), FL + 24 * rise - 0.17))
    for (p, q, h), (r, t, i) in zip(under, under[1:]):
        b.face([(*p, h), (*r, i), (*t, i), (*q, h)], "inside")
    # Solid guard, 10 cm thick, with a wooden rail.
    lo = cy - 7 * go
    pts = [(cx - r0, lo - 0.02, FL + rise * 0.6), (cx - r0, cy, FL + 7.5 * rise)]
    pts += [(cx + r0 * cos(radians(180 - 9 * k)), cy + r0 * sin(radians(180 - 9 * k)), FL + (7.5 + 10 * k / 20) * rise) for k in range(1, 20)]
    pts += [(cx + r0, cy, FL + 17.5 * rise), (cx + r0, cy - 8 * go, UP + 0.02)]
    side = []
    for i, p in enumerate(pts):
        a, c = Vector(pts[max(i - 1, 0)][:2]), Vector(pts[min(i + 1, len(pts) - 1)][:2])
        t = (c - a).normalized()
        nrm = Vector((t.y, -t.x))                               # towards the well
        side.append([Vector((p[0] + nrm.x * e, p[1] + nrm.y * e, 0)) for e in (0.0, 0.10)])
    for i in range(len(pts) - 1):
        lo0, lo1 = pts[i][2] - 0.54, pts[i + 1][2] - 0.54
        hi0, hi1 = pts[i][2] + 0.82, pts[i + 1][2] + 0.82
        (a, c), (d, e) = side[i], side[i + 1]
        q = lambda v, h: (v.x, v.y, max(h, FL))
        b.face([q(a, lo0), q(a, hi0), q(d, hi1), q(d, lo1)], "inside")
        b.face([q(c, lo0), q(e, lo1), q(e, hi1), q(c, hi0)], "inside")
        b.face([q(a, hi0), q(c, hi0), q(e, hi1), q(d, hi1)], "inside")
        b.face([q(a, lo0), q(d, lo1), q(e, lo1), q(c, lo0)], "inside")
    for i in (0, len(pts) - 1):
        (a, c), h = side[i], pts[i][2]
        f = [(a.x, a.y, max(h - 0.54, FL)), (c.x, c.y, max(h - 0.54, FL)), (c.x, c.y, h + 0.82), (a.x, a.y, h + 0.82)]
        b.face(f if i == 0 else f[::-1], "inside")
    rail = [Vector(((s[0].x + s[1].x) / 2, (s[0].y + s[1].y) / 2, p[2] + 0.865)) for s, p in zip(side, pts)]
    rail += [Vector((cx + r0 - 0.05, cy - 8 * go - 0.02, UP + 0.885)), Vector((cx + r0 - 0.35, cy - 8 * go - 0.05, UP + 0.90)), Vector((w0 + 0.02, cy - 8 * go - 0.05, UP + 0.90))]
    b.tube([tuple(q) for q in spline([tuple(q) for q in rail], 5)], 0.027, "rail", 20, grain=True)
    b.cube(w0, cy - 8 * go - 0.10, UP - 0.2, cx + r0 - 0.10, cy - 8 * go, UP + 0.855, "inside")
    for k in range(0, len(rail), 4):
        b.tube([rail[k], rail[k] - Vector((0, 0, 0.06))], 0.008, "brass", 6)
    return Polygon(arcline((cx, cy), r1, r1, 0, 180, 24) + [(w0, cy - 8 * go), (w1, cy - 8 * go)])


# The building ----------------------------------------------------------------------

LOWER = Path(("line", (WEND, S), (_cx, S)), ("arc", (_cx, S + RC), RC, -90, LEAN), ("line", _a, (EAST, YE)), ("line", (EAST, YE), (XE, YE)))
_L = LOWER.at
lowS, lowA, lowE, lowN = (lambda x: x - WEND), (lambda a: _L[1] + radians(a + 90) * RC), (lambda y: _L[2] + (y - _a[1]) / cos(radians(LEAN))), (lambda x: _L[3] + EAST - x)
WEST_BLOCK = Path(("line", (WEND, S), (XT - RW, S)), ("arc", (XT - RW, S + RW), RW, -90, 0), ("line", (XT, S + RW), (XT, 23.65)))
EAST_BLOCK = Path(("line", (37.2, YT), (_ux, YT)), ("arc", (_ux, YT + RE), RE, -90, LEAN), ("line", _u, (EAST, YE)), ("line", (EAST, YE), (XE, YE)))
upE, upN = (lambda y: EAST_BLOCK.at[2] + (y - _u[1]) / cos(radians(LEAN))), (lambda x: EAST_BLOCK.at[3] + EAST - x)
DRUM = Path(("arc", C, R, -180, 180), closed=True)
drum = lambda a: radians(a + 180) * R
STAFF = -45.3                                    # where the flagstaff stands on the drum's rim, degrees from east
# A stove pipe inside the drum's rim and a post by the bay, each placed by crossing three photographs of about 1938 to 1940:
# the view from the water and the one in the Battle 80 booklet for both, the square with a parked car for the pipe, the postcard CASA LITTORIA for the post.
COWL, POST = (36.7, 29.6, 13.15), (17.78, 2.04, 12.02)
ARCHED, ROUND = (-83, -4.5, 90), (-44.5, -141, 54, 137)          # its lights by direction, from east anticlockwise. The three to the north are (inferred)
BACK = Path(("line", (XE, YE), (XE, NORTH - RN)), ("arc", (XE - RN, NORTH - RN), RN, 0, 90), ("line", (XE - RN, NORTH), (XN, NORTH)), ("line", (XN, NORTH), (XN, YC)),
            ("line", (XN, YC), (EW, YC)), ("line", (EW, YC), (EW, YR)), ("line", (EW, YR), (BAY[0] + BAY[2], YR)), ("line", (BAY[0] + BAY[2], YR), (BAY[0] + BAY[2], BAY[1])),
            ("arc", BAY[:2], BAY[2], 0, 180), ("line", (BAY[0] - BAY[2], BAY[1]), (BAY[0] - BAY[2], YR)), ("line", (BAY[0] - BAY[2], YR), (WEND, YR)), ("line", (WEND, YR), (WEND, S)))
_B = BACK.at
bkA, bkN, bkW = (lambda a: _B[1] + radians(a) * RN), (lambda x: _B[2] + XE - RN - x), (lambda y: _B[3] + NORTH - y)
ctN, ctE, ctS = (lambda x: _B[4] + x - XN), (lambda y: _B[5] + YC - y), (lambda x: _B[6] + EW - x)
ctB, ctS2 = (lambda a: _B[8] + radians(a) * BAY[2]), (lambda x: _B[10] + BAY[0] - BAY[2] - x)
INNER = Path.poly([(15.8, 24.5), (34.3, 24.5), (35.5, 25.7), (35.5, 44.35)])          # the portico's back wall and all rooms stand where sheet A has them: no picture reaches them
inS, inC, inE = (lambda x: x - 15.8), INNER.at[1] + 0.85, (lambda y: INNER.at[2] + y - 25.7)
# Portico openings, from edge to edge, measured along the wall from the west end of the sheet: straight front, great turn, avenue. The last one, on the short north end, is (inferred).
OPEN = [((a + c) / 2 - WEND, c - a) for a, c in ((23.24, 26.68), (27.98, 31.42), (32.78, 36.21), (38.60, 41.94), (44.45, 48.04), (49.44, 52.97), (54.34, 57.89), (59.25, 62.82))] + [(lowN(37.2), 3.6)]
WAY = (18.55, 3.6)                                # from the wing's portico into this one (inferred)
# Windows of the first floor to via dei Veneziani, from the round corner westwards: middle, width, sill, height. Two are small, and nothing shows that they were ever larger.
NWIN = [(29.40, 0.98, 5.08, 1.80), (26.52, 0.98, 5.08, 1.80), (23.78, 0.75, 5.79, 0.94), (22.19, 0.94, 5.08, 1.80), (18.82, 0.60, 5.90, 0.95), (16.52, 0.80, 5.08, 1.80)]
NSHOP = [(26.55, 1.05), (23.91, 0.96), (19.55, 1.05)]      # its shop windows. Where the third stood is a wide door today; the sheet has the window


def outline(path, a, b, *rest):
    """The plan of a path between two of its parts, closed through the points that follow."""
    return Polygon([tuple(path.map(s, 0).to_2d()) for s in path.cuts(path.at[a], path.at[b])] + list(rest)).buffer(0)


def footprints():
    west = outline(WEST_BLOCK, 0, 3, (XT, YR), (WEND, YR))
    east = outline(EAST_BLOCK, 0, 4, (XE, NORTH - RN), (XE - RN, NORTH), (XN, NORTH), (XN, YC), (EW, YC), (EW, YT)).union(Point(XE - RN, NORTH - RN).buffer(RN, 32))
    upper = unary_union([west, east, Point(C).buffer(R, 48), Point(BAY[:2]).buffer(BAY[2], 32)])
    lower = upper.union(outline(LOWER, 0, 4, (30, YE), (30, 25), (WEND, 25)))
    return lower, upper


def main(o, mats):
    walls, trims, wood, panes, iron, floors, inner = (o[k] for k in ("walls", "trims", "wood", "panes", "iron", "floors", "inner"))
    lower, upper = footprints()

    # Portico wall, 0.6 m thick. Its openings are cut plain into the plaster, as the photographs show, over a low stone base that returns 8 cm into each reveal.
    cut = [rect(s, FL, w, HEAD - FL) for s, w in OPEN] + [rect(lowS(WAY[0]), 0.0, WAY[1], HEAD)]
    trims.block(LOWER, lowS(WAY[0]) - WAY[1] / 2 + 0.002, lowS(WAY[0]) + WAY[1] / 2 - 0.002, -0.05, FL + 0.005, -0.02, -0.61, "kerb")
    walls.wall(LOWER, 0.60, LOW, STR0 + 0.02, cut, back="gallery", reveal="wall")
    for s, w in OPEN:
        trims.block(LOWER, s - w / 2 + 0.002, s + w / 2 - 0.002, LOW, FL + 0.005, 0.035, -0.61, "kerb")
    edges = sorted((s - w / 2, s + w / 2) for s, w in OPEN)
    piers = [(lowS(WX1 + 0.32), edges[0][0])] + [(a[1], b[0]) for a, b in zip(edges, edges[1:])] + [(edges[-1][1], LOWER.length)]
    for a, b in piers:
        trims.block(LOWER, a - (0.08 if a > 9 else 0), min(b + 0.08, LOWER.length), LOW, FL + 0.19, 0.04, -0.62, "plinth")
    # The string caps the corner parapet and runs on as a line below the windows.
    line = [(-0.02, STR0), (0.075, STR0), (0.075, STR0 + 0.035), (0.10, STR0 + 0.05), (0.10, STR1 - 0.03), (0.085, STR1 - 0.005), (-0.02, STR1 + 0.004)]
    a0, a1 = lowS(XT - RW - 0.1), lowE(_u[1] - 0.1)
    trims.profile(LOWER, line, "trim", lowS(WX1), a0)
    trims.profile(LOWER, line, "trim", a1, LOWER.length)
    trims.profile(LOWER, [(-0.68, STR0)] + line[1:6] + [(-0.68, STR1 - 0.03)], "trim", a0, a1)

    # Upper walls.
    sx = lambda x: x - WEND
    fascio = (sx(27.32), 4.92, 1.34)
    west = [rect(fascio[0], STR1, fascio[1], fascio[2])]
    arched, (sz, sw, sh) = WEST_BLOCK.at[2] + 0.26, (5.65, 0.76, 1.16)
    west += [arch(arched, sz, sw, sh)]
    walls.wall(WEST_BLOCK, 0.50, STR0 + 0.02, PAR - CAP, west, back="inside")
    window(o, WEST_BLOCK, fascio[0], STR1, fascio[1], fascio[2], 3, 4, curtain=(0.16, 0.10))
    around(trims, WEST_BLOCK, fascio[0], STR1, fascio[1], fascio[2], 0.26, 0.045, foot=True)
    around(trims, WEST_BLOCK, fascio[0], STR1, fascio[1] + 0.528, fascio[2] + 0.264, 0.06, 0.055, "trim", foot=True)      # dark outer fillet in the photograph
    window(o, WEST_BLOCK, arched, sz, sw, sh, 2, 5, head="arch")
    ledge(trims, WEST_BLOCK, arched - 0.44, arched + 0.44, sz - 0.08, 0.07, 0.08, "frame", into=0.10)
    # East block: the three groups of the post office strip, the small arched light and the round light on the north end.
    groups = [(32.78, 2.14, 2), (36.65, 4.10, 3), (40.52, 2.20, 2)]
    sill, eye = EAST_BLOCK.at[1] + 0.11, (upN(36.68), 7.05)
    holes = [rect(upE(y), STR1, w, 1.86) for y, w, _ in groups] + [arch(sill, sz, sw, sh), disc(*eye, 0.55)]
    walls.wall(EAST_BLOCK, 0.50, STR0 + 0.02, PAR - CAP, holes, back="inside")
    for k, (y, w, n) in enumerate(groups):
        window(o, EAST_BLOCK, upE(y), STR1, w, 1.86, n, 5, opened={0: 18} if k == 1 else ({1: 35} if k == 2 else None), blind=(0.0, 0.41, 0.72)[k], curtain=((0.22, 0.16), (0.12, 0.18), (0.15, 0.25))[k])
    whole = box(upE(groups[0][0]) - groups[0][1] / 2, STR1, upE(groups[2][0]) + groups[2][1] / 2, STR1 + 1.86)
    trims.panel(EAST_BLOCK, whole.buffer(0.20, join_style=2).difference(whole.buffer(-0.004, join_style=2)).intersection(box(0, STR1, 99, 9)), 0.05, -0.03, "frame", "frame", "frame", "frame")
    window(o, EAST_BLOCK, sill, sz, sw, sh, 2, 5, head="arch")
    ledge(trims, EAST_BLOCK, sill - 0.44, sill + 0.44, sz - 0.08, 0.07, 0.08, "frame", into=0.10)
    porthole(o, trims, EAST_BLOCK, *eye, 0.55, 0.18)

    # The drum: three lights on the diagonal at first floor; arched and round lights by turns in the belvedere.
    az, ae, disc_ = 10.05, 0.80, (11.22, 0.43)
    holes = [arch(drum(a), az, ae, 1.20) for a in ARCHED] + [disc(drum(a), *disc_) for a in ROUND]
    lights, lz, lw, lh = [drum(-44.5) + k * 1.465 for k in (-1, 0, 1)], 5.30, 1.18, 1.75
    holes += [rect(s, lz, lw, lh) for s in lights]
    walls.wall(DRUM, 0.35, UP, TOWER - CAP, holes, back="inside", step=2.5)
    for k, s in enumerate(lights):
        window(o, DRUM, s, lz, lw, lh, 2, 5, opened={1: 30} if k == 0 else None, blind=(0.30, 0.55, 0.30)[k], curtain=((0.2, 0.2), (0.25, 0.12), (0.2, 0.2))[k], d=-0.14)
    trio = box(lights[0] - lw / 2, lz, lights[2] + lw / 2, lz + lh)
    trims.panel(DRUM, trio.buffer(0.18, join_style=2).difference(unary_union([rect(s, lz + 0.004, lw - 0.008, lh - 0.008) for s in lights])), 0.045, -0.03, "frame", "frame", "frame", "frame")
    for a in ARCHED:
        window(o, DRUM, drum(a), az, ae, 1.20, 2, 5, head="arch", d=-0.14)
        trims.panel(DRUM, arch(drum(a), az, ae + 0.22, 1.20).difference(arch(drum(a), az - 0.12, ae - 0.008, 1.32)), 0.035, -0.03, "frame", "frame", "frame", "frame")
        ledge(trims, DRUM, drum(a) - 0.57, drum(a) + 0.57, az - 0.10, 0.09, 0.10, "frame", into=0.10)
    for a in ROUND:
        porthole(o, trims, DRUM, drum(a), *disc_, 0.12, -0.12)
    cap = [(-0.42, TOWER - CAP), (0.06, TOWER - CAP), (0.06, TOWER - CAP + 0.04), (0.12, TOWER - CAP + 0.08), (0.12, TOWER - 0.01), (0.10, TOWER), (-0.42, TOWER)]
    trims.profile(DRUM, cap, "trim")

    # Rear walls: the stair window at the round corner, via dei Veneziani, the west end and the court.
    n_open = [("door", 29.50, FL, 1.52, 2.88), ("door", 16.49, FL, 1.10, 2.88), ("glazed", 22.19, FL, 0.96, 2.86)]
    holes = [rect(bkA(44), STR1, 1.25, 4.05)]
    holes += [rect(bkN(x), z, w, h) for x, w, z, h in NWIN]
    holes += [rect(bkN(x), z - 0.02, w, h) for _, x, z, w, h in n_open] + [rect(bkN(x), 1.10, w, 1.90) for x, w in NSHOP]
    court = [(ctN(24.13), 1.20, 2.55, 1.70, 4), (ctN(17.10), 1.20, 2.55, 1.70, 4), (ctS(22.37), 1.90, 2.00, 1.10, 3), (ctS(26.90), 1.90, 1.90, 1.10, 3), (ctE(32.0), 1.20, 1.10, 1.50, 2), (ctE(34.6), 1.20, 1.10, 1.50, 2)]
    court += [(ctN(x), 5.0, 1.05, 1.60, 2) for x in (16.0, 18.7, 21.6, 25.0)] + [(ctS(x), 5.0, 1.30, 1.60, 2) for x in (22.6, 26.4)] + [(ctE(y), 5.0, 1.30, 1.60, 2) for y in (32.2, 34.9, 37.3)]
    holes += [rect(s, z, w, h) for s, z, w, h, _ in court]
    rays = (26, 58, 90, 122, 154)
    holes += [rect(ctB(a), 2.30, 0.86, 5.70) for a in rays]
    holes += [rect(ctE(36.7), FL - 0.02, 1.15, 2.60), rect(bkW(41.70), FL - 0.02, 1.20, 2.62), rect(ctS2(14.2), FL - 0.02, 1.2, 2.6)]
    walls.wall(BACK, 0.45, LOW, PAR - CAP, holes, back="inside", ends=(0, 0.62))
    window(o, BACK, bkA(44), STR1, 1.25, 4.05, 2, 9, d=-0.22)
    around(trims, BACK, bkA(44), STR1, 1.25, 4.05, 0.14, 0.10, foot=True)
    ledge(trims, BACK, bkA(44) - 0.84, bkA(44) + 0.84, STR1 - 0.13, 0.20, 0.13, "frame", into=0.20)
    trims.profile(BACK, [(-0.02, STR1 - 0.42), (0.03, STR1 - 0.42), (0.15, STR1 - 0.20), (0.15, STR1 - 0.13), (-0.02, STR1 - 0.13)], "frame", bkA(44) - 0.62, bkA(44) + 0.62)
    drops = (0.32, 0.86, 0.32, 1.35, 0.0, 0.5)
    for k, (x, w, z, h) in enumerate(NWIN):
        window(o, BACK, bkN(x), z, w, h, 2 if h > 1.2 else 1, 5 if h > 1.2 else 3, blind=drops[k], opened={0: 62, 1: 48} if k == 3 else None, curtain=(0.24, 0.2) if k in (0, 1, 5) else None)
        if h < 1.2:
            ledge(trims, BACK, bkN(x) - w / 2 - 0.08, bkN(x) + w / 2 + 0.08, z - 0.09, 0.09, 0.10, "frame", into=0.10)
    # Ground storey to via dei Veneziani stands 10 cm proud below the string.
    face = box(bkN(31.6), 0.32, bkN(XN + 0.02), STR0).difference(unary_union([rect(bkN(x), z - 1, w + (0.10 if k == "door" else -0.008), h + (1.05 if k == "door" else 0.996)) for k, x, z, w, h in n_open] + [rect(bkN(x), 1.104, w - 0.008, 1.892) for x, w in NSHOP]))
    walls.panel(BACK, face, 0.10, -0.01, "wall", "wall", "wall", "wall")
    foot = box(bkN(31.62), LOW, bkN(XN), 0.32).difference(unary_union([rect(bkN(x), -1, w + 0.5, 3) for k, x, z, w, h in n_open if k == "door"] + [rect(bkN(n_open[2][1]), -1, 0.95, 3)]))
    trims.panel(BACK, foot, 0.13, -0.02, "plinth", "plinth", "plinth", "plinth")
    trims.panel(BACK, box(0.02, LOW, bkN(31.62), 0.32), 0.03, -0.02, "plinth", "plinth", "plinth", "plinth")
    n_line = [(d + 0.10 if d > 0 else d, z) for d, z in line]
    trims.profile(BACK, n_line, "trim", bkN(31.72), bkN(XN + 0.02))
    trims.profile(BACK, [(-0.02, 6.93), (0.10, 6.93), (0.10, 6.945), (0.115, 6.945), (0.115, 6.93), (0.16, 6.93), (0.16, 7.05), (-0.02, 7.11)], "frame", bkN(30.10), bkN(15.80))
    ledge(trims, BACK, bkN(27.30), bkN(23.22), 0.98, 0.22, 0.12, "frame", into=0.10)
    ledge(trims, BACK, bkN(20.28), bkN(18.82), 0.98, 0.22, 0.12, "frame", into=0.10)
    for k, (x, w) in enumerate(NSHOP):
        window(o, BACK, bkN(x), 1.10, w, 1.90, 2, 4, blind=(0.27, 0.6, 0.27)[k], curtain=(0.3, 0.3))
    for k, x, z, w, h in n_open:
        if k == "door":
            around(trims, BACK, bkN(x), z, w, h, 0.22, 0.16, foot=True, d=0.02)
            trims.panel(BACK, unary_union([box(bkN(x) + q * (w / 2 + 0.11) - 0.12, LOW, bkN(x) + q * (w / 2 + 0.11) + 0.12, 0.34) for q in (-1, 1)]), 0.18, 0.02, "plinth", "plinth", "plinth", "plinth")
            doors(o, BACK, bkN(x), z, w, h, 2, 2.20, -0.16, "panel", "joinery" if x > 20 else "door")
            trims.block(BACK, bkN(x) - w / 2 + 0.002, bkN(x) + w / 2 - 0.002, LOW, FL + 0.004, 0.28, -0.44, "kerb")
        else:
            doors(o, BACK, bkN(x), z, w, h, 2, 2.62, -0.16, "glass", "joinery")
            trims.block(BACK, bkN(x) - w / 2 + 0.002, bkN(x) + w / 2 - 0.002, LOW, FL + 0.004, 0.20, -0.44, "kerb")
    for i, (s, z, w, h, n) in enumerate(court):
        window(o, BACK, s, z, w, h, n, 4 if h > 1.3 else 2, opened={0: 55} if i in (0, 7, 12) else None, blind=(0.0, 0.0, 0, 0, 0.3, 0, 0.4, 0.4, 0.9, 0.4, 0, 0.5, 0.4, 0.4, 0.7, 0.4)[i], curtain=(0.18, 0.2) if h > 1.3 else None)
        ledge(trims, BACK, s - w / 2 - 0.10, s + w / 2 + 0.10, z - 0.10, 0.11, 0.11, "frame", into=0.12)
    for a in rays:
        window(o, BACK, ctB(a), 2.30, 0.86, 5.70, 1, 9, d=-0.16)
        ledge(trims, BACK, ctB(a) - 0.50, ctB(a) + 0.50, 2.20, 0.09, 0.11, "frame", into=0.12)
    doors(o, BACK, ctE(36.7), FL, 1.15, 2.58, 2, 2.15, -0.16, "glass")
    doors(o, BACK, bkW(41.70), FL, 1.20, 2.60, 2, 2.15, -0.16, "panel", opened={0: 84, 1: 76})
    doors(o, BACK, ctS2(14.2), FL, 1.20, 2.58, 2, 2.15, -0.16, "panel")
    for s, w in ((ctE(36.7), 1.15), (bkW(41.70), 1.2), (ctS2(14.2), 1.2)):
        trims.block(BACK, s - w / 2 - 0.1, s + w / 2 + 0.1, -0.05, FL + 0.004, 0.30, -0.02, "kerb")
        trims.block(BACK, s - w / 2 + 0.002, s + w / 2 - 0.002, -0.05, FL + 0.003, -0.02, -0.44, "kerb")
    walls_face = [(ctN(26.6), "a"), (ctS(24.6), "b"), (bkW(47.2), "c"), (ctS2(13.0), "d")]
    for s, _ in walls_face:
        downpipe(iron, BACK, s, 0.0, 8.55)

    # Red coping round every roof edge.
    def crown(path, t, s0=0.0, s1=None):
        z = PAR
        trims.profile(path, [(-t - 0.04, z - CAP), (0.05, z - CAP), (0.05, z - CAP + 0.035), (0.10, z - CAP + 0.07), (0.10, z - 0.01), (0.08, z), (-t - 0.04, z)], "trim", s0, s1)
    crown(WEST_BLOCK, 0.50)
    crown(EAST_BLOCK, 0.50)
    crown(BACK, 0.45, 0.0, BACK.length - 0.55)

    # Floors and roofs.
    well = Polygon(arcline(BAY[:2], 2.05, 2.05, 0, 180, 24) + [(BAY[0] - 2.05, BAY[1] - 8 * 0.285), (BAY[0] + 2.05, BAY[1] - 8 * 0.285)])
    well = well.union(box(BAY[0] - 2.08, BAY[1] - 8 * 0.285, BAY[0] + 2.08, BAY[1]))             # slab edges end inside the walls
    floors.slab(lower.buffer(-0.30), -0.3, FL - 0.004, "terrazzo", side="kerb")
    floors.slab(lower.buffer(-0.30).difference(well.union(Point(BAY[:2]).buffer(2.3, 32).intersection(box(0, BAY[1], 60, 60)))), CEIL, UP, "band", under="inside")
    floors.slab(upper.buffer(-0.30), TOPC, ROOF, "roof", under="inside")
    drumin = Point(C).buffer(R - 0.30, 48)
    floors.slab(drumin, ROOF, ROOF + 0.03, "terrace")
    floors.slab(drumin, TOWER - 0.55, TOWER - 0.30, "roof", under="inside")
    corner = lower.buffer(-0.55, join_style=1).difference(upper.buffer(-0.05)).intersection(box(30.5, 19, 42.5, 30.0))
    floors.slab(corner, UP, UP + 0.10, "terrace")
    globe(inner, *C, TOWER - 0.55, 0.7, 0.2)

    # Portico paving, shopfronts and lamps.
    gallery = lower.difference(unary_union([Polygon([(WEND - 1, 24.5), (34.3, 24.5), (35.5, 25.7), (35.5, 46), (WEND - 1, 60)]), box(0, 0, 15.8, 60), box(0, YE, 60, 60)])).buffer(-0.02, join_style=2)
    walk = LineString([(p.x, p.y) for p in [LOWER.map(s, 0, -0.60) for s in LOWER.cuts()]])
    belt = gallery.intersection(Polygon(list(walk.coords) + [(35.5, YE - 0.3), (35.5, 25.7), (34.3, 24.5), (12.2, 24.5)]).buffer(0))
    floors.slab(belt.difference(belt.buffer(-0.40, join_style=2)), 0.0, FL + 0.004, "band")
    floors.slab(belt.buffer(-0.40, join_style=2).difference(belt.buffer(-0.60, join_style=2)), 0.0, FL + 0.004, "rose")
    floors.slab(belt.buffer(-0.60, join_style=2), 0.0, FL + 0.004, "gallerytile")
    shopfronts(o)
    for x, y in ((23.75, 22.55), (28.6, 22.55), (33.0, 22.75), (37.2, 23.55), (38.1, 27.2), (37.95, 31.75), (37.8, 36.85), (37.65, 42.0)):
        globe(inner, x, y, CEIL, 0.62, 0.17)

    rooms(o, mats, lower, upper)
    roofs(o)
    outside(o, lower)


def shopfronts(o):
    """The inner wall of the portico, from sheets A and B: pharmacy windows, clinic, stair, post office."""
    walls, trims, wood, panes, inner = (o[k] for k in ("walls", "trims", "wood", "panes", "inner"))
    sill, h = 0.75, 2.55
    show = [(inS(32.09), 3.00), (inE(28.15), 2.95)]
    small = [(inS(22.95), 1.0), (inS(24.60), 1.0), (inS(27.87), 0.92), (inE(31.3), 1.0), (inE(35.7), 1.0), (inE(37.4), 1.0)]
    entries = [(inS(16.95), 1.50, "door"), (inS(19.40), 1.25, "door"), (inC, 1.10, "door"), (inE(33.6), 1.40, "door"), (inE(42.5), 1.60, "door")]
    holes = [rect(s, sill, w, h) for s, w in show + small] + [rect(s, FL - 0.02, w, 3.17) for s, w, _ in entries]
    walls.wall(INNER, 0.50, -0.2, CEIL + 0.01, holes, face="gallery", back="inside", reveal="gallery")
    for s, w in show:
        # Shop windows: stone stall, one deep pane in a bronze-brown frame, and a shelf to dress.
        window(o, INNER, s, sill, w, h, 3, 1, d=-0.10, mat="door", knob=False)
        around(trims, INNER, s, sill, w, h, 0.14, 0.03, "frame")
        trims.block(INNER, s - w / 2 - 0.14, s + w / 2 + 0.14, FL + 0.12, sill - 0.14, 0.02, -0.01, "slabs")
        inner.block(INNER, s - w / 2 + 0.02, s + w / 2 - 0.02, sill - 0.03, sill + 0.01, -0.16, -0.86, "marble")
        for k in range(11):
            u = s - w / 2 + 0.22 + (w - 0.44) * k / 10
            p = INNER.map(u, 0, -0.42 - 0.12 * (k % 2))
            r, q = (0.055, 0.30) if k % 3 else (0.075, 0.42)
            inner.turned(p.x, p.y, [(0, sill + 0.01), (r * 0.85, sill + 0.01), (r, sill + 0.05), (r * 0.92, sill + q * 0.6), (r * 0.5, sill + q * 0.78), (r * 0.62, sill + q * 0.82), (r * 0.2, sill + q), (0, sill + q)], "jar" if k % 3 else "amber", 20)
    for k, (s, w) in enumerate(small):
        window(o, INNER, s, sill, w, h, 2, 5, d=-0.14, curtain=(0.45, 0.45) if k < 3 else (0.25, 0.3), blind=0.0, opened={0: 40} if k == 1 else None)
        around(trims, INNER, s, sill, w, h, 0.12, 0.03, "frame")
        ledge(trims, INNER, s - w / 2 - 0.16, s + w / 2 + 0.16, sill - 0.10, 0.11, 0.10, "frame", into=0.12)
    for k, (s, w, _) in enumerate(entries):
        doors(o, INNER, s, FL, w, 3.15, 2 if w > 1.12 else 1, 2.25, -0.16, "glass", "door", opened={0: 78} if k in (0, 4) else None)
        around(trims, INNER, s, FL, w, 3.15, 0.16, 0.035, "frame", foot=True)
        trims.block(INNER, s - w / 2 + 0.002, s + w / 2 - 0.002, 0.0, FL + 0.012, 0.02, -0.49, "marble")
    # Sheet A hatches a box in two halves, about a metre long, in the wall beside the post office door. It has no label: we read it as the letter box.
    c = inE(40.75)
    letterbox(o["post"], INNER, c)
    around(trims, INNER, c, 1.02, 0.78, 0.62, 0.08, 0.03, "slabs")
    # Skirting of the portico between the doors.
    gaps = sorted((s - w / 2 - 0.16, s + w / 2 + 0.16) for s, w, _ in entries)
    a = 0.0
    for g0, g1 in gaps + [(INNER.length, INNER.length)]:
        if g0 - a > 0.05:
            trims.block(INNER, a, g0, FL, FL + 0.14, 0.022, -0.01, "plinth")
        a = g1
    # The short return beside the stair door and the header where the wing joins.
    turn = Path.poly([(15.8, S + 0.6), (15.8, 24.5)])
    walls.wall(turn, 0.45, 0.0, CEIL + 0.01, face="gallery", back="inside", ends=(0, -0.01))
    trims.block(turn, 0, turn.length, FL, FL + 0.14, 0.022, -0.01, "plinth")


def rooms(o, mats, lower, upper):
    b, floors, wood, iron = o["inner"], o["floors"], o["wood"], o["iron"]
    t = "inside"

    def cross(x0, y0, x1, y1, z0, z1):
        b.cube(x0, y0, z0 - 0.02, x1, y1, z1 + 0.02, t)
    # Ground floor of the piazza range (sheet B), then the post office and the north range (sheet A).
    cross(15.8, 25.0, 16.2, BAY[1] + 0.005, FL, TOPC)                                             # up to the round bay, which begins ten centimetres beyond the rear wall
    cross(16.19, 29.27, 16.252, 29.34, FL, TOPC)                                                  # plaster over the end of the bay's wall, which stands 5 cm proud of the hall's
    cross(18.0, 25.0, 18.12, 27.75, FL, CEIL)
    cross(20.1, 25.0, 20.6, 27.80, FL, CEIL)
    cross(20.101, 27.79, 20.599, 29.65, FL, 2.70)
    b.cube(20.301, 27.785, 2.6, 20.598, 29.65, UP, t)                                             # set back beside the upper flight
    cross(25.42, 25.0, 25.52, 29.65, FL, CEIL)
    cross(28.42, 25.0, 28.92, 29.6, FL, CEIL)
    cross(28.75, 29.58, 35.0, 30.0, FL, CEIL)
    cross(28.75, 33.0, 35.0, 33.12, FL, CEIL)
    cross(28.75, 34.4, 35.0, 34.5, FL, CEIL)
    cross(28.75, 39.4, 34.1, 39.85, FL, CEIL)
    cross(26.85, YC + 0.4, 27.3, NORTH - 0.4, FL, CEIL)
    cross(20.1, YC + 0.4, 20.55, NORTH - 0.4, FL, CEIL)
    cross(20.55, 44.3, 26.85, 44.42, FL, CEIL)
    cross(14.55, 44.3, 17.75, 44.42, FL, CEIL)
    cross(18.65, 44.3, 20.1, 44.42, FL, CEIL)
    b.cube(17.75, 44.3, FL + 2.2, 18.65, 44.42, CEIL + 0.02, t)
    cross(17.1, 44.42, 17.4, NORTH - 0.4, FL, CEIL)
    for shape, field, counter in ((box(20.62, 25.02, 25.40, 29.62), "band", "band"), (box(25.54, 25.02, 28.40, 29.62), "band", "band"), (box(27.32, 39.87, 34.4, 45.0).union(box(27.32, 44.9, 32.4, NORTH - 0.47)), "whiterose", "rose"),
                                 (box(20.57, YC + 0.47, 26.83, 44.28), "whiteyellow", "band"), (box(20.57, 44.44, 26.83, NORTH - 0.47), "whiteyellow", "band"), (box(17.42, 44.44, 20.08, NORTH - 0.47), "whiterose", "rose"),
                                 (box(28.8, 30.02, 34.98, 32.98), "rose", "rose"), (box(28.8, 34.52, 34.98, 39.38), "whiteyellow", "band"), (box(28.8, 33.14, 34.98, 34.38), "whiterose", "rose"), (box(18.14, 25.02, 20.08, 27.75), "band", "band")):
        floor(floors, shape, field, counter=counter)
    council(b, o)
    for wall, s, w, n in ((Path.poly([(20.1, 44.3), (20.1, YC + 0.5)]), 1.3, 1.10, 2), (Path.poly([(14.6, 44.3), (20.1, 44.3)]), 3.6, 0.90, 1)):
        inside_door(o, wall, s, FL, w, n)
    pharmacy(b, o)

    # Entrance hall and stair.
    floor(floors, box(16.2, 25.02, 18.0, 28.0), "whiterose")
    stairs(b, o, iron)
    cross(18.95, 27.75, 19.05, 30.0, FL, 2.4)
    cross(18.05, 27.70, 20.1, 27.80, FL, CEIL)
    # Dado and red line on the hall walls, stopped at the partitions.
    rise, foot = (UP - FL) / 26, BAY[1] - 7 * 0.285
    flight = Path.poly([(16.2, foot), (16.2, BAY[1] - 0.02)])
    slope = lambda up: Polygon([(0, FL), (flight.length, FL + 6 * rise), (flight.length, FL + up + 7 * rise), (0, FL + up)])
    b.panel(flight, slope(1.35), 0.005, -0.004, "dado", "dado", "dado", "dado")
    b.panel(flight, slope(1.375).difference(slope(1.35)), 0.009, -0.004, "trim", "trim", "trim", "trim")
    for pts in ([(16.2, 25.02), (16.2, foot)], [(18.0, 27.72), (18.0, 25.02)]):
        p = Path.poly(pts)
        b.block(p, 0, p.length, FL + 0.12, FL + 1.35, 0.005, -0.004, "dado")
        b.block(p, 0, p.length, FL + 1.35, FL + 1.375, 0.009, -0.004, "trim")
        b.block(p, 0, p.length, FL, FL + 0.12, 0.018, -0.01, "marble")
    globe(b, 17.1, 26.4, CEIL, 0.80, 0.18)
    globe(b, 18.25, 31.2, TOPC, 2.6, 0.24)
    globe(b, 18.25, 26.4, TOPC, 1.0, 0.20)
    # Post office counter in the round-ended hall: oak, with a glazed screen.
    b.cube(29.6, 40.3, FL, 30.25, 46.6, FL + 1.02, "oak")
    b.cube(29.5, 40.25, FL + 1.02, 30.40, 46.65, FL + 1.06, "marble")
    screen = Path.poly([(29.95, 40.3), (29.95, 46.6)])
    bays = [box(0.12 + 1.02 * i, FL + 1.38, 0.12 + 1.02 * i + 0.94, FL + 2.02) for i in range(6)]
    wood.panel(screen, box(0, FL + 1.32, 6.3, FL + 2.10).difference(unary_union(bays)), 0.022, -0.022, "oak", "oak", "oak", "oak")
    for q in bays:
        o["panes"].panel(screen, q, 0.002, -0.002, "glass", "glass", "glass", "glass")
    for k in range(4):
        b.cube(29.92, 40.32 + 2.08 * k, FL + 1.06, 29.98, 40.38 + 2.08 * k, FL + 1.33, "oak")
    for y in (41.6, 44.2):
        globe(b, 31.8, y, CEIL, 0.95, 0.2)
        globe(b, 28.4, y, CEIL, 0.95, 0.2)

    # First floor: spine walls, cross walls, floors, a lamp in every room and enough furniture to be seen from below.
    cross(12.6, 24.6, 16.2, 24.95, UP, TOPC)
    cross(16.2, 24.6, 28.6, 24.95, UP, TOPC)
    cross(35.05, 31.3, 35.4, YE - 0.4, UP, TOPC)
    for x in (20.4, 29.9):
        cross(x, S + 0.45, x + 0.12, 24.6, UP, TOPC)
    for y in (31.0, 34.1, 38.75, 41.6):
        cross(35.4, y, avenue(y + 0.12) - 0.42, y + 0.12, UP, TOPC)
    cross(20.3, 25.0, 20.6, 29.65, UP, TOPC)
    cross(28.4, 25.0, 28.75, 30.0, UP, TOPC)
    cross(28.75, 38.6, 34.1, 38.9, UP, TOPC)
    cross(28.6, 44.0, 31.8, 44.12, UP, TOPC)
    for x in (17.2, 20.9, 23.6, 28.5):
        cross(x, YC + 0.4, x + 0.12, NORTH - 0.4, UP, TOPC)
    cross(14.55, 43.3, 28.5, 43.42, UP, TOPC)
    floor(floors, box(20.54, S + 0.52, 29.88, 24.58), "whiterose", top=UP)
    floor(floors, box(16.2, 25.0, 20.28, 27.8), "whiterose", top=UP)
    # Landing: sheet A gives one 0.90 m door in each side wall, close to the spine wall, and one in the spine wall.
    for pts, s in (([(16.2, 24.95), (16.2, 27.72)], 0.95), ([(20.3, 27.72), (20.3, 24.95)], 1.82), ([(20.3, 24.95), (16.2, 24.95)], 2.05)):
        p = Path.poly(pts)
        inside_door(o, p, s, UP, 0.90, 1)
        for a, c in ((0, s - 0.545), (s + 0.545, p.length)):
            b.block(p, a, c, UP, UP + 0.12, 0.018, -0.01, "marble")
    for y0, y1 in ((31.14, 34.08), (34.24, 38.73), (38.89, 41.58)):
        floor(floors, Polygon([(35.42, y0), (avenue(y0) - 0.52, y0), (avenue(y1) - 0.52, y1), (35.42, y1)]), "whiteyellow", counter="band", top=UP)
    for x, y in ((25.1, 22.6), (37.4, 32.6), (37.4, 36.4), (37.4, 40.2), (15.9, 45.5), (19.1, 45.5), (22.3, 45.5), (26.2, 45.5), (32.8, 26.6), (31.6, 43.0)):
        globe(b, x, y, TOPC, 1.05, 0.18)
    for y in (32.2, 36.0, 40.0):
        b.cube(35.45, y, UP, 35.85, y + 1.6, UP + 2.0, "oak")
        table(b, 37.0, y + 0.1, 38.3, y + 0.9, UP, mat="oak")


def roofs(o):
    """The room behind the drum, a kitchen chimney and the flagstaff of the old photograph."""
    walls, trims, iron, floors = (o[k] for k in ("walls", "trims", "iron", "floors"))
    # Sheet D draws a canopy north of the drum, open to the east. The air picture of 1940 shows a closed white room there, with a slit under its roof on the east side; today's two show the same
    # room from the other sides, round at one corner, with two small windows. Its door to the terrace is (inferred).
    back = Path(("line", (33.1, 31.55), (33.1, 36.35)), ("line", (33.1, 36.35), (30.9, 36.35)), ("arc", (30.9, 34.65), 1.7, 90, 180), ("line", (29.2, 34.65), (29.2, 28.55)))
    top, eyes = 11.70, [back.at[3] + 34.65 - y for y in (34.55, 31.40)]
    slit, door = 33.7 - 31.55, back.at[1] + 1.15
    walls.wall(back, 0.30, ROOF - 0.05, top - 0.15, [rect(slit, 10.30, 1.45, 0.28), rect(door, ROOF + 0.03, 0.85, 2.05)] + [rect(s, 9.50, 0.75, 1.05) for s in eyes], back="wall")
    window(o, back, slit, 10.30, 1.45, 0.28, 2, 1, d=-0.14, bars=0)
    for s in eyes:
        window(o, back, s, 9.50, 0.75, 1.05, 2, 3, d=-0.14)
    doors(o, back, door, ROOF + 0.03, 0.85, 2.03, 1, 1.98, -0.12, "panel", plate=False)
    slab = unary_union([box(29.2, 28.6, 33.1, 34.65), box(30.9, 34.6, 33.1, 36.35), Point(30.9, 34.65).buffer(1.7, 32)]).difference(Point(C).buffer(R - 0.05, 48))
    floors.slab(slab.buffer(-0.02), top - 0.16, top - 0.02, "roof", under="inside")
    edge = slab.buffer(0.08, join_style=1).difference(slab.buffer(-0.12)).difference(Point(C).buffer(R + 0.002, 48))
    trims.slab(edge, top - 0.14, top, "trim")
    # Kitchen flue over the flat (inferred) and the lightning rod.
    walls.cube(22.1, 42.9, ROOF, 22.7, 43.75, 10.35, "wall")
    trims.cube(22.03, 42.83, 10.35, 22.77, 43.82, 10.44, "trim")
    for y in (43.02, 43.38):
        trims.cube(22.25, y, 10.44, 22.55, y + 0.24, 10.62, "plinth")
    # The flagstaff stands on the rim above the round light that faces the piazza, and its cord hangs down the wall.
    p = lambda z, d: DRUM.map(drum(STAFF), z, d)
    foot, head = p(TOWER - 0.02, -0.10), TOWER + 2.90
    iron.tube([foot, p(head, -0.10)], 0.034, "joinery", 14)
    iron.turned(foot.x, foot.y, [(0.0, TOWER - 0.03), (0.085, TOWER - 0.03), (0.085, TOWER + 0.02), (0.05, TOWER + 0.05), (0.05, TOWER + 0.16), (0.034, TOWER + 0.17)], "iron", 20)
    iron.turned(foot.x, foot.y, [(0, head - 0.02), (0.05, head), (0.075, head + 0.07), (0.05, head + 0.14), (0, head + 0.16)], "brass", 20)
    q = p(TOWER + 0.05, 0.10)
    iron.tube([(foot.x + 0.05, foot.y - 0.05, head - 0.1), (q.x, q.y, q.z), tuple(p(TOWER - 0.62, 0.05))], 0.004, "paper", 5)
    iron.turned(*p(0, 0.02).to_2d(), [(0.0, TOWER - 0.66), (0.03, TOWER - 0.66), (0.03, TOWER - 0.62), (0.0, TOWER - 0.62)], "iron", 10)
    # The stove pipe with its cowl that looks over the rim on the far side.
    iron.tube([(*COWL[:2], ROOF - 0.1), (*COWL[:2], COWL[2] - 0.15)], 0.055, "zinc", 14)
    iron.turned(*COWL[:2], [(0.0, COWL[2] - 0.20), (0.13, COWL[2] - 0.20), (0.15, COWL[2] - 0.17), (0.15, COWL[2] - 0.10), (0.0, COWL[2])], "zinc", 20)


def outside(o, lower):
    """Pavement, court paving and the walls that close the yard. Widths, wall heights and the store are inferred from sheet A."""
    floors, walls, trims, paving = o["floors"], o["walls"], o["trims"], o["paving"]
    plan = lower.union(WING)
    ring = plan.buffer(2.6, join_style=1).difference(plan.buffer(-0.1)).difference(box(-20, S + 0.02, XN - 0.1, NORTH + 0.2)).difference(box(-20, -0.05, -5, 0.1))
    ring = ring.difference(box(-20, S - 0.1, 28.2, NORTH - 0.1)).difference(box(-20, SEA + 0.02, WX0 - 0.02, S + 0.1))
    ring = ring.union(box(-3.8, NORTH + 0.13, XN + 0.1, NORTH + 2.4))
    edge = ring.difference(ring.union(plan).union(box(-4.5, SEA, XN + 0.1, NORTH + 0.2)).buffer(-0.16, join_style=2))
    paving.slab(ring.difference(edge), -0.4, 0.0, "pave")
    paving.slab(edge, -0.4, 0.004, "kerb")
    yard = Polygon([(1.2, 29.7), (30, 29.7), (30, 40), (XN, 40), (XN, 47.8), (-3.8, 47.8)]).difference(lower.buffer(-0.02))
    floors.slab(yard, -0.3, 0.02, "courtpave")
    # Store behind the wing, one storey, on two square piers.
    store = Path.poly([(WEND + 0.025, 30.0), (1.3, 30.0), (3.0, S), (WX0 + 0.30, S)])      # into the two walls it meets, or daylight shows between
    walls.wall(store, 0.40, LOW, 4.45, [rect(2.4, FL - 0.02, 2.4, 2.8), rect(6.2, 1.3, 1.6, 1.4), rect(9.3, 1.3, 1.6, 1.4)], back="inside", ends=(0.02, 0.02))
    doors(o, store, 2.4, FL, 2.4, 2.78, 2, 2.70, -0.15, "panel", plate=False)
    for s in (6.2, 9.3):
        window(o, store, s, 1.3, 1.6, 1.4, 2, 3)
        ledge(trims, store, s - 0.95, s + 0.95, 1.2, 0.10, 0.11, "frame", into=0.12)
    trims.profile(store, [(-0.44, 4.45), (0.04, 4.45), (0.08, 4.50), (0.08, 4.58), (-0.44, 4.60)], "trim")
    floors.slab(Polygon([(1.6, 29.8), (WEND + 0.02, 29.8), (WEND + 0.02, S + 0.2), (3.2, S + 0.2)]), 3.95, 4.20, "roof", under="inside")
    floors.slab(Polygon([(1.6, 29.8), (WEND + 0.02, 29.8), (WEND + 0.02, S + 0.2), (3.2, S + 0.2)]), -0.3, FL, "terrazzo")
    # Yard wall with its gate to via dei Veneziani.
    fence = Path.poly([(XN, NORTH - 0.1), (-3.9, NORTH - 0.1), (1.355, 29.56)])      # into the corner of the store, or a slit shows the street
    walls.wall(fence, 0.35, LOW, 2.55, [rect(2.65, 0.0, 2.0, 2.6)], back="wall", ends=(0.05, 0.05))
    for a, c in ((0.05, 1.65), (3.65, fence.length - 0.05)):
        trims.profile(fence, [(-0.40, 2.55), (0.05, 2.55), (0.05, 2.62), (-0.175, 2.70), (-0.40, 2.62)], "trim", a, c)
    doors(o, fence, 2.65, 0.03, 2.0, 2.30, 2, 2.24, -0.17, "panel", "door", plate=False)


def blinds(b, path, s, z, w, h, d, mat="slats"):
    """A slatted wooden blind let down in its guides, slats tilted to shed the sun."""
    n = max(1, round(h / 0.075))
    for k in range(n):
        q = z + h * k / n
        b.profile(path, [(d, q + 0.030), (d + 0.040, q - 0.034), (d + 0.046, q - 0.030), (d + 0.006, q + 0.034)], mat, s - w / 2, s + w / 2)
    b.block(path, s - w / 2 - 0.02, s + w / 2 + 0.02, z - 0.05, z, d, d + 0.03, mat)


def beads(b, path, s0, s1, z, mat="frame", pitch=0.21, size=0.085, out=0.12):
    """The row of small square dentils that borders the loggia and runs beneath the coping."""
    n = max(1, int((s1 - s0) / pitch))
    step = (s1 - s0) / n
    for k in range(n):
        c = s0 + step * (k + 0.5)
        b.block(path, c - size / 2, c + size / 2, z, z + size, -0.01, out, mat, step=9)


def balcony(w):
    """The balcony at the corner of the wing. Outline, floor and the three rails are the postcard's, the square's and the bay's together; the uprights between them are (inferred)."""
    top, (px, py, pr) = 4.27, PILLAR
    front = lambda y: WX1 + (RIM[8][0] - WX1) * (S - y) / (S - RIM[8][1])                      # the wing's front, which the balcony follows
    ex, r, south, north = 0.74, 0.60, lambda x: 0.05 - 0.0597 * (x - 17.6), 3.02
    cx = front(0) + ex - r
    corner = arcline((cx, south(cx) + r), r, r, -90, 0)
    rim = [(17.5, south(17.5))] + corner + [(front(north) + ex, north)]
    plan = Polygon(rim + [(front(north) - 0.02, north), (22.95, 1.42), (17.79, 1.84), (17.5, 1.0)]).difference(Point(px, py).buffer(pr - 0.01, 32))
    w.slab(plan, top - 0.18, top - 0.012, "wall", under="wall")
    w.slab(plan.buffer(0.045, join_style=1).difference(Polygon(RIM).buffer(0.001)).difference(Point(px, py).buffer(pr + 0.002, 32)), top - 0.075, top - 0.004, "trim", under="trim")
    foot = LineString([p for p in rim if Point(p).distance(Point(px, py)) > pr]).offset_curve(0.06)
    a = LineString([(px + pr - 0.02, foot.coords[0][1])] + list(foot.coords) + [(front(north - 0.06) + 0.01, north - 0.06)])
    run = lambda z: [(x, y, z) for x, y in a.segmentize(0.12).coords]
    for z, q in ((top + 0.91, 0.019), (top + 0.58, 0.012), (top + 0.28, 0.012)):
        w.tube(run(z), q, "iron", 10)
    n = round(a.length / 0.92)
    for k in range(1, n + 1):
        p = a.interpolate(min(k / n, 0.985), normalized=True)
        w.tube([(p.x, p.y, top - 0.02), (p.x, p.y, top + 0.91)], 0.013, "iron", 8)
        w.turned(p.x, p.y, [(0.034, top - 0.005), (0.034, top + 0.008), (0.013, top + 0.014)], "iron", 12)


def wing(o):
    """The lost seaward wing as it stood until 1943: the postcard CASA LITTORIA for the sea front, two views of the square and one from the water for the rest, and the air picture of 1940 for its roofs."""
    w, wood, g = o["wing"], o["wing wood"], o["wing glass"]
    q = dict(o, walls=w, trims=w, wood=wood, panes=g, inner=w, floors=w, iron=w)
    front = Path.poly(RIM)
    f = front.at
    slope, turn = (front.length - f[8]) / (S - 0.003 - RIM[8][1]), (f[8] - f[7]) / (RIM[8][0] - RIM[7][0])
    west, sea, short, east = (lambda y: S - 0.003 - y), (lambda x: f[5] + x - SX[0]), (lambda x: f[7] + (x - RIM[7][0]) * turn), (lambda y: f[8] + (y - RIM[8][1]) * slope)
    # Sea front: a stone portal round two openings, the closed end of the portico, and the loggia over all.
    portal, low_sill, head = (SX[0], 12.25), 0.33, 3.35
    seaside = [(5.21, 3.80), (9.57, 3.78), (14.63, 2.30)]
    loggia, posts = (3.57, 15.75, 5.18, 7.43), ((7.42, 0.64), (11.88, 0.60))
    ground_west = [(y, 1.3) for y in (13.0, 16.8)]             # (inferred). Against the wall by the bay stood an older house
    side, under = short(20.45), short(20.53)      # on the short front beside the pillar: the door to the balcony, and the end of the portico beneath it
    slots, eyes = [9.00, 10.72, 12.44], [(4.98, 7.83, 0.47), (4.98, 6.36, 0.47), (16.23, 7.80, 0.47)]
    bays = [(east(a), east(c)) for a, c in BAYS]
    low = [box(a, WFL, c, WHEAD) for a, c in bays] + [rect(sea(x), 0.0, a, head) for x, a in seaside] + [rect(west(y), 1.30, a, 1.5) for y, a in ground_west]
    low += [rect(under, WFL, 2.95, WHEAD - WFL)]
    high = [rect(east(y), 5.20, 1.00, 2.72) for y in slots] + [disc(east(y), z, r) for y, z, r in eyes] + [rect(east(16.235), 5.22, 2.40, 1.18), rect(side, UP + 0.01, 1.12, 2.79)]
    high += [box(sea(loggia[0]), loggia[2], sea(loggia[1]), loggia[3])] + [rect(west(y), STR1, 1.3, 1.6) for y, _ in ground_west]
    rise = [(0.0, f[1], HPAR), (f[1], f[3], YPAR), (f[3], f[6], SPAR), (f[6], front.length, WPAR)]      # the height of the parapet, part by part
    w.wall(front, 0.60, LOW, [p for a, c, z in rise for p in ((a, z - CAP), (c, z - CAP))], low + high, back="inside")
    for a, c, z in rise:
        if z == SPAR:          # the block by the bay carries a dark coping on its sea front alone; its other walls end plain
            w.profile(front, [(-0.61, z - CAP), (0.0, z - CAP), (0.0, z - 0.01), (-0.61, z)], "wall", a, f[5])
            w.profile(front, [(-0.64, z - CAP), (0.05, z - CAP), (0.05, z - CAP + 0.03), (0.12, z - CAP + 0.06), (0.12, z - 0.01), (0.10, z), (-0.64, z)], "trim", f[5] + 0.002, c)
            continue
        w.profile(front, [(-0.64, z - CAP), (0.05, z - CAP), (0.05, z - CAP + 0.035), (0.10, z - CAP + 0.07), (0.10, z - 0.01), (0.08, z), (-0.64, z)], "trim", a, c - (0.005 if c == front.length else 0))
    # The sea front was washed a deeper colour than its stone, its letters and the white fronts to the square.
    sheet = box(f[5] + 0.002, -0.02, f[6] - 0.002, SPAR - CAP)
    sheet = sheet.difference(unary_union([rect(sea(x), -1, a, head + 1) for x, a in seaside] + [box(sea(loggia[0]), loggia[2], sea(loggia[1]), loggia[3])]))
    w.panel(front, sheet, 0.006, -0.005, "seawash", "seawash", "seawash", "seawash")
    # Front to the square: plain openings on low plinths, a string at the first-floor sills, and the windows of the photographs.
    ends = sorted(bays + [(under - 1.475, under + 1.475)])
    for a, c in ends:
        w.block(front, a + 0.002, c - 0.002, LOW, WFL + 0.005, 0.035, -0.61, "kerb")
    marks = [f[7] + 0.05] + [v for e in ends for v in e] + [front.length]
    for a, c in zip(marks[::2], marks[1::2]):
        w.block(front, a - 0.02, c + (0.02 if c < front.length else 0), LOW, FL + 0.10, 0.06, -0.62, "plinth")
    line = [(-0.02, STR0), (0.075, STR0), (0.075, STR0 + 0.035), (0.10, STR0 + 0.05), (0.10, STR1 - 0.03), (0.085, STR1 - 0.005), (-0.02, STR1 + 0.004)]
    w.profile(front, line, "trim", 0.0, f[1] - 0.002)
    w.profile(front, line, "trim", east(3.30), front.length - 0.005)          # begins at the end of the balcony
    for k, y in enumerate(slots):
        window(q, front, east(y), 5.20, 1.00, 2.72, 1, 6, blind=(0.0, 0.0, 0.28)[k], opened={0: 38} if k == 0 else None, curtain=(0.22, 0.18))
    trio = box(east(slots[0]) - 0.75, 4.95, east(slots[2]) + 0.75, 8.21)
    w.panel(front, trio.difference(trio.buffer(-0.13, join_style=2)), 0.055, -0.03, "frame", "frame", "frame", "frame")
    w.panel(front, trio.buffer(0.07, join_style=2).difference(trio.buffer(-0.002, join_style=2)).intersection(box(0, STR1, 99, 9)), 0.075, -0.03, "trim", "trim", "trim", "trim")
    for y, z, r in eyes:
        porthole(q, w, front, east(y), z, r, 0.12)
    window(q, front, east(16.235), 5.22, 2.40, 1.18, 3, 3, opened={2: 30}, curtain=(0.2, 0.2))
    around(w, front, east(16.235), 5.22, 2.40, 1.18, 0.10, 0.05)
    w.block(front, east(18.25) - 0.05, east(18.25) + 0.05, 8.88, 8.98, 0.34, -0.02, "zinc")          # the spout that throws the roof's rain clear of the wall
    doors(q, front, side, UP + 0.01, 1.12, 2.78, 2, 2.20, -0.16, "glass", "door", opened={0: 62})
    lintel = box(side - 0.56, UP, side + 0.56, UP + 2.80)
    w.panel(front, lintel.buffer(0.31, join_style=2).difference(lintel).intersection(box(0, UP - 0.04, 99, 9)), 0.055, -0.03, "frame", "frame", "frame", "frame")
    w.panel(front, lintel.buffer(0.38, join_style=2).difference(lintel.buffer(0.308, join_style=2)).intersection(box(0, UP - 0.04, 99, 9)), 0.075, -0.03, "trim", "trim", "trim", "trim")
    balcony(w)
    # Sea front, ground storey: smooth stone, each opening closed below by a low wall, and a pale slab over the end of the portico.
    gaps = unary_union([rect(sea(x), -1, a, head + 1) for x, a in seaside[:2]])
    out, top = 0.08, 4.19
    shape = box(sea(portal[0]), 0.0, sea(portal[1]), top).difference(gaps)
    w.panel(front, shape, out - 0.024, -0.012, "slabs", "slabs", "slabs", "slabs")
    edges = [portal[0]] + [v for x, a in seaside[:2] for v in (x - a / 2, x + a / 2)] + [portal[1]]
    courses, joints = [low_sill, 1.10, 1.87, 2.63, head], [portal[0] + (portal[1] - portal[0]) * k / 9 for k in range(10)]
    grid = [box(sea(a), lo, sea(c), hi) for a, c in zip(edges[::2], edges[1::2]) for lo, hi in zip([0.0] + courses, courses)]
    grid += [box(sea(a), head, sea(c), top) for a, c in zip(joints, joints[1:])]
    for i, shape in enumerate(grid):
        w.panel(front, shape.buffer(-0.0015, join_style=2), out + 0.001 * ((i * 7) % 3), out - 0.026, "slabs", "slabs", "slabs", "slabs", step=9)
    x, a = seaside[2]
    w.panel(front, box(sea(x - a / 2), head, sea(x + a / 2), 4.67), 0.030, -0.012, "frame", "frame", "frame", "frame")
    for x, a in seaside:
        w.block(front, sea(x - a / 2) + 0.002, sea(x + a / 2) - 0.002, -0.02, low_sill - 0.06, -0.06, -0.44, "frame")
        w.profile(front, [(-0.48, low_sill - 0.06), (-0.02, low_sill - 0.06), (-0.01, low_sill - 0.01), (-0.48, low_sill)], "slabs", sea(x - a / 2) + 0.002, sea(x + a / 2) - 0.002)
    w.block(front, f[5], sea(16.7), LOW, 0.0, out + 0.06, -0.02, "plinth")
    # The loggia: three bays behind two square posts, in a pale fillet bordered with dentils.
    x0, x1, z0, z1 = loggia
    for x, a in posts:
        w.block(front, sea(x) - a / 2, sea(x) + a / 2, z0, z1, 0.0, -0.40, "frame")
    hole = box(sea(x0), z0, sea(x1), z1)
    w.panel(front, hole.buffer(0.09, join_style=2).difference(hole.buffer(-0.004, join_style=2)), 0.09, -0.03, "frame", "frame", "frame", "frame")
    beads(w, front, sea(x0) - 0.2, sea(x1) + 0.2, z0 - 0.27)
    beads(w, front, sea(x0) - 0.2, sea(x1) + 0.2, z1 + 0.10)
    for s in (sea(x0) - 0.16, sea(x1) + 0.16):
        for k in range(12):
            c = z0 - 0.05 + (z1 - z0 + 0.1) * (k + 0.5) / 12
            w.block(front, s - 0.0425, s + 0.0425, c - 0.0425, c + 0.0425, -0.01, 0.12, "frame")
    beads(w, front, sea(SX[0]) + 0.1, sea(16.8), SPAR - 0.095, size=0.06, out=0.135)          # small light blocks along the dark coping
    signboard(w, front, [(c, sea(a), sea(e)) for c, a, e in SEALETTERS], 7.80, 1.24, "frame", 0.11, 0.13)
    for a, c in ((3.32, 3.98), (15.32, 16.00)):
        for k in range(3):
            s = sea(a + (c - a) * (k + 0.5) / 3)
            w.tube([front.map(s, 7.70, 0.09), front.map(s, 9.02, 0.09)], 0.062, "frame", 14)
            w.block(front, sea(a), sea(c), 8.27, 8.40, 0.15, 0.03, "frame") if k == 0 else None          # one band holds the three
            for z in (7.95, 8.80):
                w.tube([front.map(s, z, 0.08), front.map(s, z, -0.02)], 0.02, "frame", 8)
    # The banded pillar on the corner and the flagpole held against it.
    px, py, pr = PILLAR
    rnd, n, z = random.Random(7), 21, LOW
    for k in range(n):
        h, m = (SPAR - 0.17 - z) / (n - k), 6
        deep = rnd.random() < 0.45
        for i in range(m):
            a0, a1 = 2 * pi * (i + 0.5 * (k % 2)) / m, 2 * pi * (i + 1 + 0.5 * (k % 2)) / m
            r = pr - rnd.random() * 0.010
            tone = "pillardark" if rnd.random() < (0.8 if deep else 0.2) else "pillar"
            arc = [(px + r * cos(a), py + r * sin(a)) for a in (a0 + 0.007 + (a1 - a0 - 0.014) * q_ / 10 for q_ in range(11))]
            for a, c in zip(arc, arc[1:]):
                w.face([(*a, z + 0.004), (*c, z + 0.004), (*c, z + h - 0.004), (*a, z + h - 0.004)], tone)
        z += h
    w.turned(px, py, [(pr - 0.014, LOW), (pr - 0.014, SPAR - 0.17)], "pillardark", 48)
    w.turned(px, py, [(pr - 0.03, SPAR - 0.17), (pr + 0.05, SPAR - 0.17), (pr + 0.05, SPAR - 0.02), (pr + 0.03, SPAR), (0.0, SPAR + 0.02)], "trim", 48)
    w.turned(px, py, [(pr + 0.08, LOW), (pr + 0.08, 0.02), (pr + 0.04, 0.05), (pr - 0.02, 0.05)], "plinth", 48)
    w.cube(px + 0.18, py - pr - 0.13, 8.00, px + 0.46, py - pr + 0.10, 9.25, "frame")
    pole = (px + 0.26, py - pr - 0.11)
    w.turned(*pole, [(0.0, 7.95), (0.05, 7.95), (0.05, 9.4), (0.043, 11.8), (0.028, 14.5), (0.0, 14.52)], "joinery", 14)
    w.turned(*pole, [(0.0, 14.50), (0.05, 14.53), (0.075, 14.60), (0.05, 14.67), (0.0, 14.70)], "brass", 14)
    # A thin post inside the corner of the parapet, placed by crossing three photographs. What it carried is not known.
    w.tube([(*POST[:2], SPAR - 1.2), (*POST[:2], POST[2])], 0.024, "joinery", 10)
    # The wall to the yard, inferred.
    for k, (y, a) in enumerate(ground_west):
        window(q, front, west(y), 1.30, a, 1.5, 2, 4, curtain=(0.2, 0.2))
        window(q, front, west(y), STR1, a, 1.6, 2, 4, blind=(0.4, 0.0, 0.7, 0.4)[k], curtain=(0.2, 0.2))
        ledge(w, front, west(y) - a / 2 - 0.1, west(y) + a / 2 + 0.1, 1.2, 0.11, 0.11, "frame", into=0.12)
    downpipe(w, front, west(15.0), 0.0, 8.55)
    # The roofs, on the air picture of 1940. A hall stands 1.05 m above the rest, against the wall that remains, with a strip of glass to the square; south of it lies a pale terrace towards the yard;
    # an upstand and a parapet divide the terrace from the roofs over the portico and over the bay.
    hall = Path.poly([(WX0 + 0.55, 10.1), (15.1, 10.1), (15.1, S - 0.30)])
    strip = hall.at[1] + 16.3 - 10.1
    w.wall(hall, 0.30, TOPC, HPAR - CAP, [rect(strip, 8.96, 2.0, 0.46)], back="inside")
    window(q, hall, strip, 8.96, 2.0, 0.46, 4, 1, d=-0.14, bars=0)
    end = Path.poly([(15.1, S - 0.003), (WX0, S - 0.003)])
    w.wall(end, 0.30, 4.0, HPAR - CAP, back="inside", ends=(0, 0.60))
    for path, t, a, c in ((hall, 0.30, 0.0, hall.length), (end, 0.30, 0.0, end.length - 0.64)):
        w.profile(path, [(-t - 0.04, HPAR - CAP), (0.05, HPAR - CAP), (0.05, HPAR - CAP + 0.035), (0.10, HPAR - CAP + 0.07), (0.10, HPAR - 0.01), (0.08, HPAR), (-t - 0.04, HPAR)], "trim", a, c)
    w.slab(Polygon([(WX0 + 0.3, 10.3), (14.9, 10.3), (14.9, S - 0.2), (WX0 + 0.3, S - 0.2)]), HPAR - 0.27, HPAR - 0.15, "roof", under="inside")      # its underside clears the glass
    for path, t, z in ((Path.poly([(15.1, 10.1), (16.0, 10.1), (16.0, SEA + 0.55)]), 0.30, YPAR - 0.05), (Path.poly([(16.0, 5.75), (5.6, 5.75)]), 0.30, YPAR)):
        w.wall(path, t, ROOF - 0.05, z - 0.10, back="wall")
        w.profile(path, [(-t - 0.04, z - 0.10), (0.04, z - 0.10), (0.04, z), (-t - 0.04, z)], "trim")
    # Portico of the wing, and shallow recesses behind the seaward openings (depth inferred).
    back = SEA + 1.75
    inn = Path.poly([(SX[0] + 0.5, back), (12.9, back), (12.9, 3.6), (15.8, 3.6), (15.8, S + 0.62)])
    sx, sy = (lambda x: x - SX[0] - 0.5), (lambda y: inn.at[3] + y - 3.6)
    mid = [(a + c) / 2 for a, c in BAYS]
    glazed = [(sy(mid[1]), 1.8)]
    panes = [(sx(5.25), 3.30, 0.40, 2.95), (sx(9.6), 3.40, 0.40, 2.95), (sy(mid[0]) + 0.4, 2.4, 0.75, 2.4), (sy(mid[2]), 2.4, 0.75, 2.4)]
    w.wall(inn, 0.45, -0.2, CEIL + 0.01, [rect(s, FL - 0.02, a, 3.0) for s, a in glazed] + [rect(s, z, a, h) for s, a, z, h in panes], face="gallery", back="inside", reveal="gallery", ends=(0, 0.02))
    for s, a in glazed:
        doors(q, inn, s, FL, a, 2.98, 2, 2.30, -0.16, "glass", "door", opened={0: 74})
        around(w, inn, s, FL, a, 2.98, 0.14, 0.03, "frame", foot=True)
        w.block(inn, s - a / 2 - 0.1, s + a / 2 + 0.1, -0.05, FL + 0.012, 0.30, -0.44, "marble")
    for k, (s, a, z, h) in enumerate(panes):
        window(q, inn, s, z, a, h, 4 if k < 2 else 3, 5, d=-0.14, curtain=(0.18, 0.18))
        around(w, inn, s, z, a, h, 0.12, 0.03, "frame")
        if k < 2:
            blinds(wood, inn, s, z + 0.05, a - 0.06, 1.62, 0.04)
    a = 0.0
    for g0, g1 in sorted((s - a_ / 2 - 0.14, s + a_ / 2 + 0.14) for s, a_ in glazed) + [(inn.length - 0.02, 0)]:
        w.block(inn, a, g0, -0.02, FL + 0.10, 0.022, -0.01, "plinth")
        a = g1
    inside = WING.buffer(-0.3, join_style=2).union(box(WX0 + 0.3, S - 1, WX1 - 0.3, S - 0.01))
    walkway = WING.buffer(-0.6, join_style=2).union(box(15.8, S - 1, WX1 - 0.6, S)).difference(unary_union([box(-9, back, 12.9, 99), box(12.8, 3.6, 15.8, 99)])).buffer(-0.004, join_style=2)
    w.slab(inside, -0.4, WFL - 0.03, "terrazzo")
    w.slab(walkway.difference(walkway.buffer(-0.40, join_style=2)), WFL - 0.032, WFL + 0.004, "band")
    w.slab(walkway.buffer(-0.40, join_style=2).difference(walkway.buffer(-0.60, join_style=2)), WFL - 0.032, WFL + 0.004, "rose")
    w.slab(walkway.buffer(-0.60, join_style=2), WFL - 0.032, WFL + 0.004, "gallerytile")
    for x, y in ((18.9, mid[2]), (18.9, mid[1]), (18.9, mid[0]), (5.2, back - 0.6), (9.6, back - 0.6), (14.6, 2.0)):
        globe(w, x, y, CEIL, 0.62, 0.17)
    # The loggia's back wall and its windows, blinds down on either side of the open middle bay as in the postcard.
    deep = Path.poly([(SX[0] + 0.5, SEA + 2.0), (SX[1] - 0.2, SEA + 2.0)])
    dx = lambda x: x - SX[0] - 0.5
    lights = [(5.00, 3.2), (9.62, 3.5), (13.90, 3.2)]
    w.wall(deep, 0.30, UP, TOPC + 0.02, [rect(dx(x), UP + (0.02 if k == 1 else 0.75), a, 3.10 if k == 1 else 2.55) for k, (x, a) in enumerate(lights)], face="wall", back="inside")
    for k, (x, a) in enumerate(lights):
        z, h = (UP + 0.02, 3.10) if k == 1 else (UP + 0.75, 2.55)
        window(q, deep, dx(x), z, a, h, 4, 5, d=-0.10, opened={3: 70} if k == 1 else None, curtain=(0.15, 0.15))
        around(w, deep, dx(x), z, a, h, 0.10, 0.03, "frame")
        if k != 1:
            blinds(wood, deep, dx(x), UP + 0.80, a - 0.06, (1.45, 0, 1.05)[k], 0.04)
    for x in (5.2, 9.6, 14.0):
        globe(w, x, SEA + 1.25, TOPC, 0.45, 0.15)
    # Rooms: one hall on each floor (inferred), so that no window looks into a void.
    within = WING.buffer(-0.62, join_style=2)
    ground = within.union(box(WX0 + 0.62, S - 1, 15.3, S - 0.12)).difference(unary_union([box(-9, -9, 13.38, back + 0.47), box(12.4, -9, 99, 4.07), box(15.33, -9, 99, 99)]))
    w.slab(ground, -0.02, FL - 0.028, "terrazzo")
    floor(w, ground, "whiterose")
    upstairs = within.union(box(WX0 + 0.62, S - 1, WX1 - 0.62, S - 0.35)).difference(box(-9, -9, 17.3, SEA + 2.32))
    w.slab(inside, CEIL, UP, "band", under="inside")
    floor(w, upstairs, "whiterose", top=UP)
    w.slab(inside.difference(box(WX0 + 0.55, 10.4, 14.8, S - 0.3)), TOPC, ROOF, "roof", under="inside")
    w.slab(box(5.9, 5.95, 15.98, 10.08), ROOF - 0.01, ROOF + 0.02, "terrace")
    w.cube(WX0 + 0.55, S - 0.12, FL, 15.35, S - 0.022, CEIL + 0.02, "inside")
    w.cube(15.0, S - 0.22, UP - 0.02, WX1 - 0.55, S - 0.125, TOPC + 0.02, "inside")
    for x, y, z in ((8.3, 8.0, TOPC), (13.2, 8.0, TOPC), (18.6, 7.2, TOPC), (18.6, 12.0, TOPC), (18.6, 16.6, TOPC), (12.7, 12.8, HPAR - 0.35), (12.7, 16.8, HPAR - 0.35)):
        globe(w, x, y, z, 1.1, 0.2)
    for x, y in ((9.0, 6.8), (13.0, 11.0), (13.0, 15.5)):
        globe(w, x, y, CEIL, 1.0, 0.18)
    table(w, 12.0, 10.6, 13.5, 16.6)
    for k in range(7):
        chair(w, 11.6, 11.05 + 0.78 * k, pi / 2 + 0.04 * (k % 3 - 1))
        chair(w, 13.9, 11.05 + 0.78 * k, -pi / 2 + 0.05 * (k % 2))
    table(w, 11.5, 7.4, 15.0, 8.8, UP, cloth="green")
    for k in range(4):
        chair(w, 11.95 + 0.85 * k, 6.9, pi, UP)
        chair(w, 11.95 + 0.85 * k, 9.3, 0.0, UP)


def _seg_arch(s, z0, w, z_spring, z_crown, n=12):
    """Segmental-arched opening polygon in (s, z) wall coordinates."""
    hw = w / 2
    rise = z_crown - z_spring
    # Circle through (-hw, z_spring), (0, z_crown), (+hw, z_spring)
    r = (hw * hw + rise * rise) / (2 * rise)
    zc = z_crown - r
    theta = asin(hw / r)
    arc_pts = [(s - r * sin(theta - 2 * theta * k / n), zc + r * cos(theta - 2 * theta * k / n)) for k in range(n + 1)]
    return Polygon([(s - hw, z0), (s + hw, z0), (s + hw, z_spring)] + list(reversed(arc_pts)) + [(s - hw, z_spring)])


def _shutter_leaf(wood, path, s0, z0, wide, z_spring, z_crown, side, angle_deg, d=0.025):
    """External louvred wooden shutter leaf (persiana) hinged at outer jamb.
    side = -1 for left jamb (swings outward-left), +1 for right jamb (swings outward-right).
    angle_deg = 0 closed (spanning across opening), 150 folded nearly flat open against wall."""
    hinge_s = s0
    p = path.map(hinge_s, 0, d)
    t = path.map(hinge_s + 0.01, 0, d) - path.map(hinge_s - 0.01, 0, d)
    t.normalize()
    n = Vector((t.y, -t.x, 0))  # outward normal (same as Path.map +d direction)
    a = radians(angle_deg)
    u = (-side * cos(a)) * t + sin(a) * n
    e = p + u * wide
    # Build leaf on its own 2-point Path (always oriented so outward normal is consistent)
    leaf_path = Path.poly([(p.x, p.y), (e.x, e.y)] if side < 0 else [(e.x, e.y), (p.x, p.y)])
    # Top edge follows half-arch profile ordered strictly left-to-right (ls = 0 -> wide)
    nseg = 6
    rise = max(0.02, z_crown - z_spring)
    top_pts = []
    for k in range(nseg + 1):
        ls = wide * k / nseg
        # frac = 0 at hinge, 1 at centre meeting stile
        frac = (k / nseg) if side < 0 else (1.0 - k / nseg)
        zt = z_spring + rise * (1.0 - (1.0 - frac) ** 2)
        top_pts.append((ls, zt))
    outer = Polygon([(0.0, z0), (wide, z0)] + list(reversed(top_pts)))
    # Frame stiles/rails + mid rail + horizontal louvre slats (solid panels, zero thin sheets)
    stile = 0.065
    inner = outer.buffer(-stile, join_style=2)
    mid_z = z0 + (z_spring - z0) * 0.46
    mid_rail = box(0, mid_z - 0.04, wide, mid_z + 0.04)
    wood.panel(leaf_path, outer.difference(inner).union(mid_rail.intersection(outer)), 0.018, -0.018, "shutter", "shutter", "shutter", "shutter")
    # Louvred infill panel recessed slightly inside stiles with raised horizontal slat ribs
    wood.panel(leaf_path, inner, 0.008, -0.008, "shutter", "shutter", "shutter", "shutter")
    z = z0 + stile + 0.055
    while z < z_spring - 0.04:
        if abs(z - mid_z) > 0.055:
            wood.block(leaf_path, stile, wide - stile, z - 0.014, z + 0.014, 0.014, -0.014, "shutter")
        z += 0.065


def older_house(o):
    """The older two-storey neoclassical house abutting the lost wing's blank west wall (later lost; date not known).

    Measured from four photographs together:
      - South setback (y = 2.50 m), dark plinth (z = 0.00), stringcourse (3.91-4.05), stepped cornice (7.74-8.12),
        parapet coping (8.64), east-bay barred ground window (x = -0.28, w = 0.98, z = 0.62-2.30, surround 1.76 m) and
        segmental-arched shuttered upper window (x = -0.08, w = 1.30, z = 4.98-6.89/7.16, sill 1.94 m, surround 1.90 m,
        bi-folding persiane) from 4x readings of casa-littoria.jpg and O0615.
      - West wall (x = -7.50 m), west-bay ground doorway (x = -4.95, w = 1.06) and west-bay upper shuttered window
        (x = -4.95, w = 1.30) from O0375 (Livadiotti & Rocco 1996 fig. 213).
      - Flat roof footprint north to y = 9.50 m from aerial.jpg (1940).
    Plain north and west walls, dark shutter colour, upper arched fanlight glazing division (2-pane central mullion),
    and internal slabs are (inferred).
    """
    w, wood, g = o["older"], o["older wood"], o["older glass"]
    q = dict(o, walls=w, trims=w, wood=wood, panes=g, inner=w, floors=w, iron=w)

    ys, yn, xw = 2.50, 9.50, -7.50
    xe_s = SX[0] + (ys - SEA) / (5.75 - SEA) * (1.51 - SX[0])  # 2.130, flush on lost wing's west face
    par = 8.64
    # Walk anticlockwise so outward normal faces outside on every side:
    # 0: west wall (-7.50, 9.50 -> 2.50), 1: south wall (y=2.50, -7.50 -> 2.13),
    # 2: east abutment against lost wing (2.13, 2.50 -> 1.51, 5.75), 3: east yard wall (1.51, 5.75 -> 9.50), 4: north wall (y=9.50)
    rim = [(xw, yn), (xw, ys), (xe_s, ys), (1.51, 5.75), (1.51, yn)]
    front = Path.poly(rim, closed=True)
    f = front.at
    south = lambda x: f[1] + (x - xw)

    # Openings on south front (2 bays: west x = -4.95 from O0375, east x = -0.28 ground / -0.08 upper from 4x postcard)
    door_w = rect(south(-4.95), -0.22, 1.06, 2.52)                       # west ground doorway (z = -0.22..2.30, O0375)
    win_ge = rect(south(-0.28), 0.62, 0.98, 1.68)                        # east ground barred window (z = 0.62..2.30, 4x postcard)
    win_uw = _seg_arch(south(-4.95), 4.98, 1.30, 6.89, 7.16)             # west upper shuttered window (O0375)
    win_ue = _seg_arch(south(-0.08), 4.98, 1.30, 6.89, 7.16)             # east upper shuttered window (4x postcard & O0615)

    w.wall(front, 0.45, LOW, par - 0.14, [door_w, win_ge, win_uw, win_ue], back="inside")

    # Parapet coping around all four sides (z = 8.50..8.64), stopping cleanly at the lost wing seam on the south
    w.profile(front, [(-0.48, par - 0.14), (0.04, par - 0.14), (0.04, par - 0.10), (0.11, par - 0.08), (0.11, par - 0.01), (0.09, par), (-0.48, par)], "frame", 0.002, f[2] - 0.005)
    w.profile(front, [(-0.48, par - 0.14), (0.05, par - 0.14), (0.05, par), (-0.48, par)], "frame", f[2] + 0.002, front.length - 0.002)

    # Classical stepped roof cornice wrapping west and south fronts (z = 7.74..8.12, projects 0.29 m)
    cornice = [
        (-0.02, 7.74), (0.09, 7.74), (0.09, 7.82), (0.13, 7.85), (0.13, 7.93),
        (0.29, 7.98), (0.29, 8.10), (0.26, 8.12), (-0.02, 8.12),
    ]
    w.profile(front, cornice, "frame", 0.002, f[2] - 0.005)

    # Projecting horizontal stringcourse wrapping west and south fronts (z = 3.91..4.05, projects 0.13 m)
    string = [(-0.02, 3.91), (0.09, 3.91), (0.13, 3.96), (0.13, 4.03), (0.11, 4.05), (-0.02, 4.05)]
    w.profile(front, string, "frame", 0.002, f[2] - 0.005)

    # Dark plastered plinth along west, south (split round west doorway), and north fronts (LOW..0.00)
    w.block(front, 0.002, south(-4.95 - 0.54), LOW, 0.00, 0.032, -0.02, "oldplinth")
    w.block(front, south(-4.95 + 0.54), f[2] - 0.004, LOW, 0.00, 0.032, -0.02, "oldplinth")
    w.block(front, f[3] + 0.002, front.length - 0.002, LOW, 0.00, 0.032, -0.02, "oldplinth")

    # Ground-floor east barred window: projecting sill, wide eared flat lintel with raised keystone (1.76 m overall), casement & iron bars
    se = south(-0.28)
    ledge(w, front, se - 0.62, se + 0.62, 0.50, 0.12, 0.12, "frame", into=0.06)
    ear_ge = unary_union([
        box(se - 0.87, 2.28, se + 0.89, 2.62),
        box(se - 0.87, 2.03, se - 0.49, 2.30),
        box(se + 0.49, 2.03, se + 0.89, 2.30),
        box(se - 0.16, 2.28, se + 0.14, 2.73),
    ]).difference(win_ge)
    w.panel(front, ear_ge, 0.055, -0.02, "frame", "frame", "frame", "frame")
    window(q, front, se, 0.62, 0.98, 1.68, 2, 3, d=-0.20, mat="door", knob=False)
    for k in range(3):
        sb = se - 0.30 + 0.30 * k
        w.tube([front.map(sb, 0.60, -0.08), front.map(sb, 2.32, -0.08)], 0.011, "iron", 8)
    for zb in (1.04, 1.46, 1.88):
        w.tube([front.map(se - 0.51, zb, -0.08), front.map(se + 0.51, zb, -0.08)], 0.011, "iron", 8)

    # Ground-floor west entrance doorway: threshold, eared keystone lintel, recessed double timber door
    sw = south(-4.95)
    w.block(front, sw - 0.58, sw + 0.58, LOW, -0.20, 0.10, -0.46, "kerb")
    ear_dw = unary_union([
        box(sw - 0.88, 2.28, sw + 0.88, 2.62),
        box(sw - 0.88, 2.03, sw - 0.53, 2.30),
        box(sw + 0.53, 2.03, sw + 0.88, 2.30),
        box(sw - 0.15, 2.28, sw + 0.15, 2.73),
    ]).difference(door_w)
    w.panel(front, ear_dw, 0.055, -0.02, "frame", "frame", "frame", "frame")
    doors(q, front, sw, -0.20, 1.06, 2.48, 2, 2.02, -0.20, "door", "door")

    # Upper-floor segmental-arched shuttered windows (west & east bays; wide 1.94 m sills, 1.90 m eared arch surrounds, bi-folding persiane)
    for bx, win_poly, open_l, open_r in (
        (-4.95, win_uw, 175, 175),   # west bay: both bi-fold leaves folded open flat inside sill span (O0375)
        (-0.08, win_ue, 0, 175),     # east bay: left shutter closed, right bi-fold folded flat on right ear/sill (4x casa-littoria.jpg)
    ):
        su = south(bx)
        ledge(w, front, su - 0.97, su + 0.97, 4.86, 0.10, 0.12, "frame", into=0.06)
        # Segmental-arched moulded lintel with eared ends and raised central keystone
        arch_outer = _seg_arch(su, 6.80, 1.90, 7.00, 7.29)
        ear_u = unary_union([
            arch_outer,
            box(su - 0.95, 6.55, su - 0.65, 7.00),
            box(su + 0.65, 6.55, su + 0.95, 7.00),
            box(su - 0.18, 7.00, su + 0.18, 7.36),
        ]).difference(win_poly)
        w.panel(front, ear_u, 0.055, -0.02, "frame", "frame", "frame", "frame")
        # Recessed timber casement + glazing up to arch spring (z = 4.98..6.89)
        window(q, front, su, 4.98, 1.30, 1.91, 2, 4, d=-0.22, mat="joinery", knob=False)
        # Segmental-arched glazed fanlight closing the head above the casement (z = 6.85..7.17; 2-pane central mullion inferred)
        fan_outer = _seg_arch(su, 6.85, 1.32, 6.89, 7.17)
        fan_light = _seg_arch(su, 6.91, 1.18, 6.91, 7.10)
        fan_frame = fan_outer.difference(fan_light).union(box(su - 0.02, 6.85, su + 0.02, 7.13).intersection(fan_outer))
        wood.panel(front, fan_frame, -0.195, -0.245, "joinery", "joinery", "joinery", "joinery")
        g.panel(front, _seg_arch(su, 6.89, 1.24, 6.90, 7.13), -0.216, -0.224, "glass", "glass", "glass", "glass")
        # External dark louvred wooden shutters (persiane a libro: 0.64 m closed, 0.35 m folded double leaf resting cleanly outside 0.055 m ear)
        wl = 0.64 if open_l < 90 else 0.35
        wr = 0.64 if open_r < 90 else 0.35
        _shutter_leaf(wood, front, su - 0.65, 4.99, wl, 6.89, 7.14 if open_l < 90 else 7.02, -1, open_l, d=0.025 if open_l < 90 else 0.075)
        _shutter_leaf(wood, front, su + 0.65, 4.99, wr, 6.89, 7.14 if open_r < 90 else 7.02, +1, open_r, d=0.025 if open_r < 90 else 0.075)

    # Interior floor slabs and dark flat roof slab (so no opening sees into void and 1940 sees dark flat roof)
    inner = Polygon(rim).buffer(-0.42, join_style=2)
    w.slab(inner, LOW, 0.02, "terrazzo")
    w.slab(inner, 3.85, 4.10, "inside", under="inside")
    w.slab(inner, 7.85, 8.08, "roof", under="inside")


def build(key="townhall"):
    scene = bpy.context.scene
    group = bpy.data.collections.new("Municipio")
    scene.collection.children.link(group)
    mats = palette()
    names = dict(walls=("Walls", 0.010), trims=("Frames, strings and copings", 0.005), wood=("Joinery", 0.0025), panes=("Glazing", 0), iron=("Metalwork", 0),
                 floors=("Floors and roofs", 0.004), inner=("Interior", 0.003), post=("Post office letter box", 0.0008))
    o = {k: Body(n, group, b) for k, (n, b) in names.items()}
    o.update({
        "wing": Body("Lost • Seaward wing", group, 0.005),
        "wing wood": Body("Lost • Seaward wing, joinery", group, 0.0025),
        "wing glass": Body("Lost • Seaward wing, glazing", group),
        "older": Body("Lost • Older house", group, 0.005),
        "older wood": Body("Lost • Older house, joinery", group, 0.0025),
        "older glass": Body("Lost • Older house, glazing", group),
        "paving": Body("Pavement", group, 0.004),
    })
    main(o, mats)
    if DRAWN_SIGN:
        sign = o["sign"] = Body("Unbuilt • Casa del Fascio lettering", group)
        lettering(sign, WEST_BLOCK, "CASA DEL", 23.48 - WEND, 26.00 - WEND, 6.52, 0.40)
        lettering(sign, WEST_BLOCK, "FASCIO", 27.12 - WEND, 29.38 - WEND, 6.52, 0.40)
        rods(sign, WEST_BLOCK, 26.56 - WEND, 6.52, 8.18, 0.58)
    wing(o)
    older_house(o)
    made = [b.make(mats) for b in o.values()]
    arredi.council(group, FL)
    import ruin
    ruin.wing(group)
    return group, mats, made


if __name__ == "__main__":
    build()
