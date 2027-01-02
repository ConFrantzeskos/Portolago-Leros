"""The naval base at Gonià: store, customs office, Casa Rossa, ice works and the Mattantou house (register 25 to 29).

Sheet axes: x runs along the main front from its middle, y runs away from it into the building. z = 0 is the ground at the front.

warehouse-25, Il Grande Magazzino. The Ministry of Culture dates it to 1939. A photograph that the AIAL dates to 4 November 1935 shows its east side
in scaffolding, up to the eaves and without a roof. The plan corners come from the 2021 survey in Government Gazette D 433/2023. The south front follows
  the photograph in Martinoli and Perotti 1999, PDF 257: stepped gable, one lintel raised over the gate, two half-round corbels, tall
  windows, wedge-shaped buttresses under a deep eave. Restored: the full-height gate, since filled in, and the whole roof.
  (inferred) All heights. Its floor is set level with the yard before it, because goods came in from the quay by the gate. Gate leaves. High windows between the buttresses. Steel trusses, ribbed sheets, the cement floor and the crates.
gonia-26, quarters for unmarried officers (no. 3: "Alloggi Ufficiali scapoli"; a customs office after the war). Plan size from the mapped roof. Two photographs give its
  height: the parade photograph of 4 November 1935, which shows its east side over the unfinished store with three upper windows under a cornice and a plain darker parapet, and the
  postcard "Lero - Un saluto da Portolago" (early 1920s, file name of the AIAL "1912"), which shows its west side. Both cameras are solved: 9.7 m to the top of the parapet, 0.85 m of
  parapet, window heads 0.9 m under the cornice. No tiled roof in either. Three bays and the balcony over the door are in the perspective of the base drawn before 1934 (Martinoli and
  Perotti 1999, "Veduta prospettica"). Architraves, string courses, bracketed balcony with its curved rail and louvred shutters follow the house as it stands. On the postcard the back
  half is narrower on the west than today; today's outline is kept. (inferred) Colours, ground-floor heights, sides and back.
casarossa-27, the headquarters of the base (no. 1 on the perspective: "Comando Base Navale"), an older mansion taken over by the navy. Plan and heights are solved from two photographs at once,
  the postcard above and one of recent years taken from the water (atheatileros.com), with the mapped roof as a start: the front edge of the mapped roof is the porch, not the wall. Seen in them: flat roof
  behind a band over two white mouldings, the band darker than the wall, with eight short white stacks; square-headed windows with flat white frames, hoods and louvred shutters; on the
  south-west end three of them close together upstairs, one below, and no string course; one to a floor in each return; four openings on to the terrace; a porch of four arches with a sill under
  the arch at its end; balusters in groups between posts. A third photograph, with sailors on parade (same page, no date), shows the impost blocks, the stone balls on the piers of the garden
  wall and the moulding under the balustrade. The navy's own perspective puts a square lantern on the roof and rounds the window heads. Neither is in any photograph, before or since, so neither
  is here. A low shed with a flat roof stood before the south-west end on the postcard; left out, since nothing says that it was there in 1938. Walls as pale as the other houses on the
  postcard and in 1935. (inferred) The red of the band, from the name alone. Doors under the porch, the north-east end, the back, the garden wall's length.
iceworks-28, the ice works. A single storey when built: two floors were added in 1978 (atheatileros.com). Plan size and the 3.56 m bay come from
  the present building. (inferred) Everything else: a plain rendered plant with steel windows, a loading platform and a flat canopy.
mattantou-29. The parade photograph of 4 November 1935 seems to have been taken from an upper window at its back (barracks.py), so it stood by then.
Plan size from the mapped roof. Front, many-sided stair tower with three doorways, shuttered windows, ribbed corner strips and
  blue bands from the later photographs and study by G. Dellas (fig. 10). (inferred) Heights, sides, back wing and colours.
comandante-16, the house of the commander of the base (no. 16 on the perspective: "Alloggio Comandante la Base Navale"), an older villa on a terrace above
  the west quay. The parade photograph of 4 November 1935 shows its north side 300 m off, over the roofs of the boat yard. Read from it: one tall storey between
  white corner strips; window, tall middle door and window; a frieze under a flat cornice with no roof above it; a lower side wing set back, with a door and a window; a
  lower kitchen range with one chimney; a terrace on a rendered wall with a cellar door and small square openings; an iron rail between piers. The outline is
  today's mapped roof, and the photograph agrees with it to half a metre. The perspective shows the door and window of the east side, three small windows on the south,
  the rail and a palm. It also draws a hipped tile roof, which the photograph rules out for 1935. The rail's scrolls and pale green are from a colour slide of 1944.
  (inferred) Wall colour, the back, the steps down from the terrace, how far the terrace goes round.
No source shows any interior here, so each window has a plain room behind it.
"""

import random
from math import atan2, cos, degrees, hypot, pi, radians, sin

import bpy
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from hospital import Works, common
import binocolo
from kit import Body, Path, arch, casement, disc, ledge, rect, steps
import life
import materials as M
import canon

SITES = {
    "warehouse-25": dict(site="25", **canon.place("warehouse-25"),
                         plot=[(-12, -12), (12, -12), (12, 78), (-12, 78)], street=[(-12, -18), (12, -18), (12, -12), (-12, -12)]),
    "gonia-26": dict(site="26", **canon.place("gonia-26"),
                     plot=[(-9, -11), (9, -11), (9, 9), (-9, 9)]),
    # Keep the approach and both runs of the garden wall level. The hill can
    # rise past the west wing and the last pier. This is the limit of grading,
    # not a property boundary. See survey/readings-02/west.md, groups 12 and 15.
    "casarossa-27": dict(site="27", **canon.place("casarossa-27"),
                         plot=[(-10.5, -14), (-3, -14), (-3, -19), (18, -19), (18, 15), (-11.5, 15),
                               (-11.5, 6.5), (-14, 6.5), (-14, -5.5), (-10.5, -5.5)]),
    "iceworks-28": dict(site="28", **canon.place("iceworks-28"),
                        plot=[(-12, -19), (12, -19), (12, 18), (-12, 18)]),
    "mattantou-29": dict(site="29", **canon.place("mattantou-29"),
                         plot=[(-10, -12), (10, -12), (10, 12), (-10, 12)]),
    # Its floor is the terrace; the ground before the terrace wall is a storey lower.
    "comandante-16": dict(site="A16", **canon.place("comandante-16"), sunk=0.22, plot=[(-12.2, -1.6), (11.0, -1.6), (11.0, 1.0), (19.4, 1.0), (19.4, 12.2), (7.6, 12.2), (7.6, 16.4), (-2.0, 16.4), (-2.0, 18.6), (-12.2, 18.6)],
                          front=[(-17.0, -8.0, 11.0, -1.6, -3.30), (-17.0, -8.0, -10.4, 14.0, -3.30)],
                          # Beyond the terrace the hill comes up to the kitchen's door, and behind the yard to the level of the garden.
                          bank=[[(11.0, -8.0, -3.3), (20.0, -8.0, -2.4), (20.0, 1.4, -0.24), (11.0, 1.4, -0.24)], [(-17.0, 14.0, -3.3), (-12.2, 14.0, -3.3), (-12.2, 20.0, -0.24), (-17.0, 20.0, -0.4)]])}

# Dark bushes stand along the foot of the terrace wall in the photograph of 1935, thick at its west end, with one taller tree behind them. Their kinds are a guess.
SHRUBS = {"comandante-16": [("lentisk", -0.9, -4.7, 1.25), ("lentisk", 0.8, -4.9, 1.0), ("lentisk", 3.2, -4.8, 1.75), ("lentisk", 4.4, -5.3, 1.3), ("lentisk", 7.3, -4.9, 1.6), ("lentisk", 8.6, -5.4, 2.0),
                            ("lentisk", 10.2, -5.0, 2.3), ("lentisk", 12.3, -4.4, 2.4), ("lentisk", 13.8, -5.6, 1.9), ("olive", 15.6, -4.6, 3.9), ("lentisk", 12.6, -1.4, 1.5), ("lentisk", 17.4, -2.2, 1.8),
                            ("lentisk", 19.6, -4.6, 2.1), ("olive", 21.5, 3.6, 4.6), ("olive", -14.6, 17.4, 4.2), ("lentisk", -13.4, 15.6, 1.4)]}
AM = dict(day="1939-03-21", hour=8.5, sky="blue")
MID = dict(day="1939-03-21", hour=9.5, sky="high")
VIEWS = {
    "store": dict(site="warehouse-25", at=(13.5, -17.0, 1.65), to=(0.5, 2, 3.9), lens=28, **AM),
    "gate": dict(site="warehouse-25", at=(-1.0, -21.0, 1.65), to=(0, 0, 4.2), lens=33, **AM),
    "corbel": dict(site="warehouse-25", at=(-0.6, -7.0, 1.65), to=(3.6, 0, 5.4), lens=50, **AM),
    "flank": dict(site="warehouse-25", at=(14.6, -3.0, 1.65), to=(8.4, 16, 3.6), lens=32, **AM),
    "nave": dict(site="warehouse-25", at=(1.4, 3.2, 1.65), to=(-0.3, 40, 3.6), lens=24, stops=2.2, **AM),
    "customs": dict(site="gonia-26", at=(12.0, -23.4, 1.65), to=(0.3, -5, 5.0), lens=33, **AM),
    "balcony": dict(site="gonia-26", at=(4.8, -14.4, 1.65), to=(-0.2, -6.4, 5.3), lens=42, **AM),
    "shutter": dict(site="gonia-26", at=(5.4, -10.8, 1.65), to=(3.6, -6.4, 2.0), lens=55, **AM),
    "mansion": dict(site="casarossa-27", at=(18.0, -31.0, 1.65), to=(3.2, -7, 4.0), lens=30, **AM),
    "mansion-front": dict(site="casarossa-27", at=(1.0, -34.0, 1.65), to=(1.0, -7, 4.6), lens=32, day="1939-03-21", hour=11.9, sky="blue"),
    "porch": dict(site="casarossa-27", at=(12.2, -16.4, 1.65), to=(3.6, -8.0, 2.7), lens=36, **AM),
    "arcade": dict(site="casarossa-27", at=(6.5, -7.6, 1.85), to=(-6.0, -8.05, 1.85), lens=26, stops=0.2, **AM),
    # From the terrace, over the rail to the harbour, with somebody's glasses left standing on it.
    "glasses": dict(site="casarossa-27", at=(2.2, -8.0, 4.95), to=(2.65, -10.4, 4.36), lens=35, level=False, focus=(5.6, 1.25), **AM),
    "ice": dict(site="iceworks-28", at=(20.0, -27.0, 1.65), to=(1.0, -9, 2.0), lens=30, **MID),
    "ice-dock": dict(site="iceworks-28", at=(9.4, -21.6, 1.65), to=(1.6, -14.2, 1.9), lens=36, **MID),
    "house": dict(site="mattantou-29", at=(11.5, -21.0, 1.65), to=(0, -6, 4.1), lens=32, day="1939-05-21", hour=6.75, sky="clear"),
    "commander": dict(site="comandante-16", at=(-17.5, -16.5, -2.35), to=(-1.2, 0.0, 0.9), lens=30, day="1939-06-04", hour=6.9, sky="clear"),
    "commander-terrace": dict(site="comandante-16", at=(9.4, -1.5, 1.62), to=(-6.0, -1.9, 1.45), lens=28, day="1939-06-04", hour=6.9, sky="clear"),
    "commander-east": dict(site="comandante-16", at=(-27.0, -3.0, -2.3), to=(-9.0, 7.6, 0.7), lens=32, day="1939-06-04", hour=6.9, sky="clear"),
    "commander-1935": dict(site="comandante-16", at=(-111.9, -285.2, -1.95), to=(3.4, 0.0, 0.9), lens=360, day="1935-11-04", hour=9.3, sky="high"),
    "tower": dict(site="mattantou-29", at=(-4.8, -16.0, 1.65), to=(0, -7.6, 3.6), lens=36, day="1939-05-21", hour=6.75, sky="clear"),
}
SHOTS = [
    dict(shot="store-1-gate", site="warehouse-25", light=dict(AM), keys=[
        (0, (7.5, -19.0, 1.65), (0.6, 0, 3.6), 28), (4, (5.0, -16.2, 1.65), (0.3, 0, 3.8), 29), (8, (2.8, -13.6, 1.65), (0.0, 0, 4.3), 30)]),
    dict(shot="store-2-inside", site="warehouse-25", light=dict(AM, exposure=2.0), keys=[
        (0, (1.0, 3.0, 1.7), (0, 40, 3.4), 24), (8, (0.6, 9.0, 1.7), (0, 46, 3.9), 24)]),
    dict(shot="casarossa-1-front", site="casarossa-27", light=dict(AM), keys=[
        (0, (14.0, -29.0, -0.8), (1.0, -9, 4.0), 30), (4.5, (9.6, -26.6, -0.1), (1.0, -9, 4.2), 30), (9, (5.0, -24.6, 0.4), (1.0, -9, 4.4), 31)]),
    dict(shot="casarossa-2-porch", site="casarossa-27", light=dict(AM), keys=[
        (0, (6.5, -7.65, 1.85), (-6, -8.0, 1.95), 26), (7, (2.6, -7.7, 1.85), (-6, -8.0, 1.85), 26)]),
    dict(shot="gonia-1-customs", site="gonia-26", light=dict(AM), keys=[
        (0, (9.6, -19.6, 1.3), (0.4, -6, 4.7), 32), (7, (6.2, -16.4, 1.35), (0, -6, 4.8), 32)]),
    dict(shot="iceworks-1", site="iceworks-28", light=dict(MID), keys=[
        (0, (15.0, -24.5, 1.7), (1.0, -12, 2.0), 32), (7, (10.8, -20.8, 1.7), (1.4, -14, 1.9), 33)]),
    dict(shot="mattantou-1", site="mattantou-29", light=dict(day="1939-05-21", hour=6.75, sky="clear"), keys=[
        (0, (9.8, -19.0, 2.6), (0, -7, 4.2), 32), (7, (5.8, -17.2, 2.3), (0, -7, 4.0), 32)]),
]


# Shared parts ----------------------------------------------------------------

def shutters(o, path, s, z, w, h, opened=(165, 165), mat="blue", d=0.03, gap=0.045):
    """A pair of louvred leaves on their hinges. opened gives each leaf's angle from closed."""
    each = w / 2 - 0.004
    for k, turn in zip((-1, 1), opened):
        a = path.map(s + k * w / 2, 0, d)
        along = path.map(s, 0, d) - a
        along.normalize()
        out = path.map(s + k * w / 2, 0, d + 1) - a
        t = radians(turn)
        u = along * cos(t) + out * sin(t)
        leaf = Path.poly([tuple(a)[:2], tuple(a + u * each)[:2]] if k < 0 else [tuple(a + u * each)[:2], tuple(a)[:2]])
        L, y0, y1 = leaf.length, z + 0.012, z + h - 0.012
        mid = y0 + (y1 - y0) * 0.46
        whole = box(0, y0, L, y1)
        holes = [box(0.07, y0 + 0.10, L - 0.07, mid - 0.035), box(0.07, mid + 0.035, L - 0.07, y1 - 0.075)]
        o.shut.panel(leaf, whole.difference(unary_union(holes)), 0.019, -0.019, mat, mat, mat, mat)
        for q in holes:
            x0, v0, x1, v1 = q.bounds
            n = int((v1 - v0) / gap)
            for i in range(n):
                v = v0 + (v1 - v0) * (i + 0.5) / n
                o.shut.profile(leaf, [(-0.017, v + 0.022), (-0.013, v + 0.026), (0.017, v - 0.018), (0.013, v - 0.022)][::-1], mat, x0 - 0.002, x1 + 0.002)
        for v in (y0 + 0.22, y1 - 0.2):
            c = leaf.map(0 if k < 0 else L, v, 0)
            o.iron.tube([(c.x, c.y, v - 0.05), (c.x, c.y, v + 0.05)], 0.012, "iron", 8)


def architrave(o, path, s, z, w, h, wide=0.17, out=0.06, mat="trim", hood=None, sill=True, head=None):
    """A raised frame with an outer fillet, a sill and a hood on a small frieze."""
    hole = arch(s, z, w, h) if head else rect(s, z, w, h)
    if head:
        ring = arch(s, z, w + 2 * wide, h, 28).difference(arch(s, z - 1, w - 0.008, h + 1, 28))
        lip = arch(s, z, w + 2 * wide + 0.05, h, 28).difference(arch(s, z - 1, w + 2 * wide - 0.06, h + 1, 28))
    else:
        ring = box(s - w / 2 - wide, z, s + w / 2 + wide, z + h + wide).difference(rect(s, z - 1, w - 0.008, h + 0.996))
        lip = box(s - w / 2 - wide - 0.025, z, s + w / 2 + wide + 0.025, z + h + wide + 0.025).difference(box(s - w / 2 - wide + 0.03, z - 1, s + w / 2 + wide - 0.03, z + h + wide - 0.03))
    o.trims.panel(path, ring, out, -0.01, mat, mat, mat, mat)
    o.trims.panel(path, lip, out + 0.022, 0.0, mat, mat, mat, mat)
    if sill:
        ledge(o.trims, path, s - w / 2 - wide - 0.07, s + w / 2 + wide + 0.07, z - 0.10, 0.17, 0.10, "stone", into=0.16)
    if hood:
        top = z + h + wide + 0.025
        o.trims.block(path, s - w / 2 - wide, s + w / 2 + wide, top, top + 0.08, out - 0.01, -0.01, mat)
        o.trims.profile(path, [(-0.01, top + 0.08), (0.09, top + 0.08), (0.12, top + 0.11), (0.19, top + 0.12), (0.20, top + 0.17), (-0.01, top + 0.20)], hood, s - w / 2 - wide - 0.10, s + w / 2 + wide + 0.10)
    return hole


def course(o, path, z, out, high, mat, s0=0.0, s1=None):
    """A moulded string course with a hollow under its lip."""
    o.trims.profile(path, [(-0.02, z), (out * 0.35, z), (out * 0.45, z + high * 0.3), (out * 0.8, z + high * 0.55), (out, z + high * 0.6), (out, z + high * 0.92), (-0.02, z + high)], mat, s0, s1)


def hip(o, x0, y0, x1, y1, z, rise=0.36, over=0.45, seed=1, boards=True):
    """A hipped roof of round tiles laid over boards, with ridge and hip tiles."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = x0 - over, y0 - over, x1 + over, y1 + over
    a, b = x1 - x0, y1 - y0
    half = min(a, b) / 2
    top = z + half * rise
    if a >= b:
        r0, r1 = (x0 + half, y0 + half, top), (x1 - half, y0 + half, top)
    else:
        r0, r1 = (x0 + half, y0 + half, top), (x0 + half, y1 - half, top)
    c = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    faces = [[c[0], c[1], r1, r0], [c[1], c[2], r1], [c[2], c[3], r0, r1], [c[3], c[0], r0]] if a >= b else \
            [[c[0], c[1], r0], [c[1], c[2], r1, r0], [c[2], c[3], r1], [c[3], c[0], r0, r1]]
    t = o.tiles
    for f in faces:
        t.face(f, "clay1")
        t.face([(p[0], p[1], p[2] - 0.05) for p in reversed(f)], "eaves")
    rim = Path.poly([p[:2] for p in c], closed=True)
    t.block(rim, 0, rim.length, z - 0.05, z + 0.0, 0.0, -0.05, "eaves")
    k = (1 + rise ** 2) ** 0.5
    pitch, long = 0.215, 0.40
    for i in range(4):
        p, q = c[i], c[(i + 1) % 4]
        L = hypot(q[0] - p[0], q[1] - p[1])
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        nx, ny = -uy, ux
        n = int(L / pitch)
        for j in range(n):
            u = L * (j + 0.5) / n
            run = min(u, L - u, half)
            m = max(1, int(run * k / (long * 0.88)))
            for e in range(m):
                v0, v1 = run * e / m, run * min(e + 1.12, m) / m
                if e == 0:
                    v0 = -0.06
                w0, w1, up = 0.088, 0.070, 0.022
                sec = []
                for v, w, h in ((v0, w0, up), (v1, w1, 0.0)):
                    x, y, zz = p[0] + ux * u + nx * v, p[1] + uy * u + ny * v, z + rise * v + h
                    sec.append([(x + ux * w * cos(g), y + uy * w * cos(g), zz + w * 0.85 * sin(g)) for g in (0, 0.27 * pi, 0.5 * pi, 0.73 * pi, pi)])
                mat = ("clay1", "clay2", "clay3")[rnd.choice((0, 0, 1, 1, 2))]
                for g in range(4):
                    t.face([sec[0][g], sec[1][g], sec[1][g + 1], sec[0][g + 1]], mat)
                t.face([sec[0][0], sec[0][1], sec[0][2], sec[0][3], sec[0][4]], mat)
    lines = [(r0, r1)] + ([(c[0], r0), (c[3], r0), (c[1], r1), (c[2], r1)] if a >= b else [(c[0], r0), (c[1], r0), (c[2], r1), (c[3], r1)])
    for p, q in lines:
        L = hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2])
        if L < 0.1:
            continue
        m = max(1, int(L / 0.38))
        for e in range(m):
            f0, f1 = e / m, min(1, (e + 1.1) / m)
            at = lambda f, h: tuple(p[i] + (q[i] - p[i]) * f for i in range(2)) + (p[2] + (q[2] - p[2]) * f + h,)
            t.tube([at(f0, 0.075), at(f1, 0.055)], 0.105, rnd.choice(("clay1", "clay2")), 10)
    if boards:
        for i in range(4):
            p, q = c[i], c[(i + 1) % 4]
            L = hypot(q[0] - p[0], q[1] - p[1])
            ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            for j in range(int(L / 0.62)):
                u = 0.35 + (L - 0.7) * j / max(1, int(L / 0.62) - 1)
                x, y = p[0] + ux * u, p[1] + uy * u
                a0, a1 = (x - uy * 0.05, y + ux * 0.05), (x - uy * (over + 0.05), y + ux * (over + 0.05))
                g = Path.poly([a0, a1])
                t.block(g, 0, g.length, z - 0.15, z - 0.052, 0.035, -0.035, "eaves")
    return top


def flat(o, path, plan, z, top, face="band", thick=0.30):
    """A flat roof behind a parapet: z is the top of the cornice, top the top of the coping."""
    o.walls.wall(path, thick, z - 0.02, top - 0.06, [], face=face, back="wall")
    o.trims.profile(path, [(-thick - 0.03, top - 0.07), (0.035, top - 0.07), (0.045, top - 0.055), (0.045, top - 0.015), (0.03, top), (-thick - 0.03, top)], "trim")
    o.floors.slab(plan.buffer(-thick - 0.005, join_style=2), z - 0.24, z - 0.10, "roof")


def gutter(o, path, z, d=0.52, s0=0.0, s1=None):
    pts = [(d + 0.062 * cos(radians(w)), z + 0.062 * sin(radians(w))) for w in range(180, 361, 20)]
    inner = [(d + 0.054 * cos(radians(w)), z + 0.054 * sin(radians(w))) for w in range(360, 179, -20)]
    o.iron.profile(path, pts + inner, "zinc", s0, s1)


def begin(title, **more):
    mats = common()
    mats.update(clay1=M.plaster("Roof tile", "b9694a", 0.85, 0.8, 0.25), clay2=M.plaster("Pale roof tile", "c98663", 0.85, 0.8, 0.25), clay3=M.plaster("Dark roof tile", "9b5139", 0.85, 0.8, 0.2),
                eaves=M.paint("Eaves boards", "8a7a62", 0.6), blue=M.paint("Blue-green shutters", "5d7f86", 0.48), planks=M.boards("Floor boards", "wood_table_001", "8a6642", 0.45), **more)
    o = Works(title, mats)
    o.shut = Body("Shutters", o.group, 0.0015)
    o.tiles = Body("Tiled roof", o.group)
    return o


def end(o):
    return o.group, o.mats, o.make() + [b.make(o.mats) for b in (o.shut, o.tiles) if b.f]


def rooms(o, plan, levels, cross=(), ceiling="inside"):
    """Floors, ceilings and cross walls. levels lists (floor, ceiling) heights."""
    clear = plan.buffer(-0.05, join_style=2)
    for k, (a, b) in enumerate(levels):
        o.floors.slab(clear, a - 0.2, a + 0.003, "planks" if k else "hall", under=ceiling)
        o.floors.slab(clear, b, b + 0.07, ceiling)
        for p, q in cross:
            o.inner.wall(Path.poly([p, q]), 0.12, a, b, face="inside", back="inside")


# Western customs office ------------------------------------------------------

def customs():
    o = begin("Western customs office", )
    o.mats.update(wall=M.plaster("Pale cream render", "ead9b4"), trim=M.plaster("White dressings", "efe6d3", grain=0.6, dust=0.25), ochre=M.plaster("Ochre dressings", "cf9f5a", grain=0.7, dust=0.25), band=M.plaster("Ochre parapet", "c79a5f", grain=0.7, dust=0.4))
    a, b = 6.147, 6.402
    path = Path.poly([(-a, -b), (a, -b), (a, b), (-a, b)], closed=True)
    F, G, T, TOP = 0.45, 4.85, 8.85, 9.70
    fr = path.at[0] + a
    holes = []
    rnd = random.Random(26)
    windows = [(fr - 3.78, 0), (fr + 3.78, 0)] + [(path.at[1] + u, 1) for u in (2.35, 6.40, 10.45)] + [(path.at[2] + u, 2) for u in (2.35, 6.15, 9.95)] + [(path.at[3] + u, 3) for u in (2.35, 6.40, 10.45)]
    for n, (s, side) in enumerate(windows):
        for z, h in ((1.35, 2.20), (5.72, 2.20)):
            holes.append(rect(s, z, 1.18, h))
            o.window(path, s, z, 1.18, h, 2, 4, d=-0.20, sill=None, curtain=0.45 if rnd.random() < 0.6 else None)
            architrave(o, path, s, z, 1.18, h, 0.15, 0.05, "ochre", hood="trim")
            pair = rnd.choice(((172, 172), (172, 172), (150, 172), (0, 0), (172, 28)))
            shutters(o, path, s, z, 1.18, h, pair, "blue", 0.085)
    holes += [rect(fr, F, 1.46, 3.10), rect(fr, G, 1.36, 3.07)]
    o.door(path, fr, F, 1.46, 3.10, 2.42, d=-0.22, mat="blue", glazed=False, rows=2)
    architrave(o, path, fr, F, 1.46, 3.10, 0.17, 0.06, "ochre", sill=False)
    o.door(path, fr, G, 1.36, 3.07, 2.42, d=-0.20, mat="blue")
    architrave(o, path, fr, G, 1.36, 3.07, 0.15, 0.05, "ochre", hood="trim", sill=False)
    shutters(o, path, fr, G + 0.02, 1.36, 3.01, (172, 172), "blue", 0.085)
    o.walls.wall(path, 0.45, -0.2, T, holes, back="inside")
    o.foot(path, 0.55, "stone", 0.05, gaps=[(fr - 0.92, fr + 0.92)])
    course(o, path, 0.55, 0.07, 0.07, "trim", fr + 0.92, path.length)
    course(o, path, 0.55, 0.07, 0.07, "trim", 0, fr - 0.92)
    course(o, path, 4.44, 0.10, 0.12, "ochre")
    course(o, path, 4.56, 0.15, 0.09, "trim")
    course(o, path, 8.46, 0.10, 0.16, "ochre")
    course(o, path, 8.62, 0.24, 0.23, "trim")
    for c in range(4):
        for k in (-1, 1):
            s = path.at[c] + (0.21 if k > 0 else 0) if k > 0 else (path.at[c] if c else path.length) - 0.21
            o.trims.block(path, s - 0.21, s + 0.21, 0.63, 8.46, 0.035, -0.01, "trim")
    steps(o.plinth, -1.25, -b, 1.25, -b, "y0", F / 2, 0.34, 2, "stone")
    # Balcony on two pairs of scrolled brackets.
    out = 1.16
    o.trims.slab(box(-1.72, -b - out, 1.72, -b + 0.02), G - 0.15, G - 0.03, "stone")
    o.trims.slab(box(-1.66, -b - out + 0.06, 1.66, -b + 0.02), G - 0.21, G - 0.15, "trim")
    for x in (-1.22, 1.22):
        side = Path.poly([(x, -b + 0.02), (x, -b - 1.05)])
        curve = [(0, G - 0.21), (1.00, G - 0.21), (1.00, G - 0.33)] + [(0.10 + 0.90 * cos(radians(w)) ** 1.5, G - 0.33 - 0.62 * sin(radians(w))) for w in range(15, 90, 15)] + [(0.10, G - 0.97), (0.0, G - 1.05)]
        o.trims.panel(side, Polygon(curve).buffer(0), 0.10, -0.10, "ochre", "ochre", "ochre", "ochre")
    rail = [(-1.64, -b - 0.01), (-1.64, -b - 1.08), (1.64, -b - 1.08), (1.64, -b - 0.01)]
    for z, r in ((G + 0.06, 0.012), (G + 0.80, 0.010), (G + 0.93, 0.018)):
        o.iron.tube([(x, y, z) for x, y in rail], r, "blue", 8)
    q = Path.poly(rail)
    for i in range(int(q.length / 0.115) + 1):
        c = q.map(min(q.length, i * 0.115), 0, 0)
        if abs(c.x) < 1.17 and c.y < -b - 1.0:
            continue
        o.iron.tube([(c.x, c.y, G + 0.06), (c.x, c.y, G + 0.93)], 0.007, "blue", 6)
    for h in (0, 0.10):
        o.iron.tube([((1.16 - h) * cos(radians(w)), -b - 1.08, G + 0.07 + (0.70 - h * 0.7) * sin(radians(w))) for w in range(0, 181, 9)], 0.009, "blue", 6)
    for x in (-0.58, 0, 0.58):
        o.iron.tube([(x, -b - 1.08, G + 0.06), (x, -b - 1.08, G + 0.07 + 0.70 * (1 - (x / 1.16) ** 2) ** 0.5)], 0.007, "blue", 6)
    lamp(o, 0.0, -b - 0.42, G - 0.22)
    plan = box(-a, -b, a, b)
    rooms(o, plan.buffer(-0.02), [(F, 4.45), (G, 8.50)], [((-1.6, -b + 0.46), (-1.6, b - 0.46)), ((1.6, b - 0.46), (1.6, -b + 0.46)), ((-a + 0.46, 0.3), (-1.62, 0.3)), ((1.72, 0.3), (a - 0.46, 0.3))])
    flat(o, path, plan, T, TOP)
    for s in (path.at[1] + 0.35, path.at[3] - 0.35):
        o.pipe(path, s, 0, T - 0.45)
    chimney(o, 2.4, 1.6, T - 0.12, TOP + 0.55)
    return end(o)


def lamp(o, x, y, z):
    """A small enamelled lamp under a slab."""
    o.iron.tube([(x, y, z), (x, y, z - 0.22)], 0.009, "iron", 8)
    o.iron.turned(x, y, [(0, z - 0.20), (0.035, z - 0.20), (0.05, z - 0.26), (0.15, z - 0.31), (0.152, z - 0.318), (0, z - 0.29)], "iron", 24)
    o.soft.turned(x, y, [(0, z - 0.42)] + [(0.055 * sin(pi * k / 8), z - 0.355 - 0.062 * cos(pi * k / 8)) for k in range(1, 8)] + [(0, z - 0.29)], "milk", 16)


def chimney(o, x, y, z0, z1):
    o.trims.slab(box(x - 0.30, y - 0.24, x + 0.30, y + 0.24), z0, z1, "wall")
    o.trims.slab(box(x - 0.37, y - 0.31, x + 0.37, y + 0.31), z1, z1 + 0.07, "trim")
    for k in (-1, 1):
        o.trims.slab(box(x + k * 0.25 - 0.05, y - 0.22, x + k * 0.25 + 0.05, y + 0.22), z1 + 0.07, z1 + 0.29, "wall")
    o.trims.slab(box(x - 0.36, y - 0.30, x + 0.36, y + 0.30), z1 + 0.29, z1 + 0.36, "clay2")


# Casa Rossa ------------------------------------------------------------------

def casa_rossa():
    o = begin("Casa Rossa")
    o.mats.update(wall=M.plaster("Pale limewash", "e6d7bb", dust=0.35), trim=M.plaster("White dressings", "f1e9da", grain=0.6, dust=0.25), band=M.plaster("Faded red limewash", "c48a74", grain=0.7, dust=0.4),
                  green=M.paint("Dark green shutters", "3d4f41", 0.42))
    pts = [(-9.83, 12.54), (-9.83, 4.68), (-12.43, 4.68), (-12.43, -3.90), (-6.45, -3.90), (-6.45, -6.35), (8.38, -6.35), (8.38, -3.90), (14.35, -3.90), (14.35, 4.98), (5.95, 4.98), (5.95, 12.54)]
    path, plan = Path.poly(pts, closed=True), Polygon(pts)
    F, G, T, TOP, mid = 0.32, 3.60, 6.86, 7.62, 0.825
    rnd, holes = random.Random(27), []

    def light(e, u, floors=(0, 1), w=1.05, opened=None):
        s = path.at[e] + u
        for k in floors:
            z, h = ((0.92, 1.62), (4.12, 1.75))[k]
            holes.append(rect(s, z, w, h))
            o.window(path, s, z, w, h, 2, 4, d=-0.20, sill=None, curtain=0.5 if rnd.random() < 0.6 else None)
            architrave(o, path, s, z, w, h, 0.15, 0.045, "trim", hood="trim")
            shutters(o, path, s, z, w, h, opened or rnd.choice(((174, 174), (174, 174), (166, 174), (174, 60))), "green", 0.085)
    # The end wall on the postcard: three windows close together upstairs, the outer two half shut, and one in the middle below. The other end follows it.
    for e in (2, 8):
        for u, opened in ((-1.38, (174, 0)), (0.0, (174, 174)), (1.38, (0, 174))):
            light(e, 4.36 + u, (1,), 0.90, opened)
        light(e, 4.36, (0,), 0.96, (174, 174))
    for e, spots in ((3, (2.20, 4.75)), (7, (1.45, 4.10)), (0, (2.2, 5.6)), (10, (2.0, 5.4)), (11, (2.4, 6.4, 10.6, 13.6))):
        for u in spots:
            light(e, u)
    # One to a floor in each return, nearer the inner corner.
    for e, u, up in ((4, 1.00, (174, 0)), (6, 1.45, (0, 174))):
        light(e, u, (0,), 0.96, (174, 174))
        light(e, u, (1,), 0.96, up)
    # Four tall windows on to the terrace; under them two doors between two windows.
    c = path.at[5] + mid + 6.45
    for k, x in enumerate((-4.785, -1.565, 1.665, 4.855)):
        s = c + x
        holes.append(rect(s, G, 1.06, 2.35))
        o.door(path, s, G, 1.06, 2.35, 1.88, d=-0.20, mat="joinery")
        architrave(o, path, s, G, 1.06, 2.35, 0.15, 0.045, "trim", hood="trim", sill=False)
        shutters(o, path, s, G + 0.02, 1.06, 2.30, ((174, 174), (174, 174), (168, 174), (174, 174))[k], "green", 0.085)
        if k in (1, 2):
            holes.append(rect(s, F, 1.30, 2.36))
            o.door(path, s, F, 1.30, 2.36, 1.94, d=-0.20, mat="joinery")
            architrave(o, path, s, F, 1.30, 2.36, 0.15, 0.045, "trim", sill=False)
        else:
            holes.append(rect(s, 0.98, 1.05, 1.66))
            o.window(path, s, 0.98, 1.05, 1.66, 2, 4, d=-0.20, sill=None, curtain=0.5)
            architrave(o, path, s, 0.98, 1.05, 1.66, 0.15, 0.045, "trim")
    o.walls.wall(path, 0.45, -0.6, T, holes, back="inside")
    y0, y1, half = -9.365, -6.35, 6.525
    for s0, s1 in ((0.0, path.at[2]), (path.at[3], c - half - 0.001), (c + half + 0.001, path.length)):      # none on the end wall of the postcard
        o.trims.profile(path, [(-0.02, 3.30), (0.03, 3.30), (0.05, 3.35), (0.09, 3.37), (0.09, 3.43), (-0.02, 3.46)], "trim", s0, s1)
    course(o, path, 6.52, 0.09, 0.12, "trim")
    course(o, path, 6.69, 0.17, 0.17, "trim")
    flat(o, path, plan, T, TOP)
    # Porch of four arches. The arch at each end stands on a sill.
    porch = Path.poly([(mid - half, y1 + 0.02), (mid - half, y0), (mid + half, y0), (mid + half, y1 + 0.02)])
    bay, wide, spring = 3.0, 2.10, 1.99      # crowns at 3.04
    front = porch.at[1] + half
    cut = [arch(front + (k - 1.5) * bay, 0.20, wide, spring - 0.20, 40) for k in range(4)]
    ends = (1.50, porch.at[2] + 1.52)
    cut += [arch(s, 0.76, 1.72, 2.00 - 0.76, 32) for s in ends]
    o.walls.wall(porch, 0.46, -0.6, 3.36, cut, back="wall")
    for s in ends:
        o.plinth.block(porch, s - 0.92, s + 0.92, 0.70, 0.765, 0.05, -0.51, "stone")
    # Impost blocks: two thin mouldings with a plain strip between them.
    edges = [porch.at[1]] + [front + (k - 1.5) * bay + j * wide / 2 for k in range(4) for j in (-1, 1)] + [porch.at[2]]
    for i in range(0, len(edges), 2):
        lo, hi = edges[i], edges[i + 1]
        a, b = lo - (0.05 if i else -0.001), hi + (0.05 if i < 8 else -0.001)
        for z, h, d in ((1.83, 0.05, 0.045), (1.88, 0.07, 0.025), (1.95, 0.05, 0.06)):
            o.trims.block(porch, a, b, z, z + h, d, -0.02 if i in (0, 8) else -0.46 - d, "trim")
    for e, s in enumerate(ends):
        for lo, hi in ((porch.at[2 * e] + 0.03, s - 0.86), (s + 0.86, porch.at[2 * e + 1])):
            o.trims.block(porch, lo, hi, 1.94, 2.00, 0.05, -0.02, "trim")
    o.plinth.slab(box(mid - half - 0.05, y0 - 0.05, mid + half + 0.05, y1 + 0.02), -0.6, 0.285, "stone")
    for k in range(2):
        o.plinth.slab(box(mid - 2.9 + 0.3 * k, y0 - 0.72 + 0.33 * k, mid + 2.9 - 0.3 * k, y0 - 0.04), -0.6, 0.143 * (k + 1) - 0.003, "stone")
    o.paving(box(mid - half + 0.47, y0 + 0.47, mid + half - 0.47, y1 - 0.001), 0.297, 0.30, "cream")
    o.floors.slab(box(mid - half + 0.44, y0 + 0.44, mid + half - 0.44, y1 + 0.03), 3.20, 3.57, "hall", under="inside")
    o.trims.profile(porch, [(-0.02, 3.18), (0.03, 3.18), (0.05, 3.24), (0.13, 3.29), (0.13, 3.36), (0.17, 3.38), (0.17, 3.45), (-0.02, 3.47)], "trim")
    for x in (-3.0, 3.0):
        o.globe(mid + x, (y0 + y1) / 2 + 0.1, 3.20, 0.42, 0.12)
    # Balustrade round the terrace, in groups between posts that stand over the piers.
    base = Path.poly([(mid - half + 0.15, y1), (mid - half + 0.15, y0 + 0.15), (mid + half - 0.15, y0 + 0.15), (mid + half - 0.15, y1)])
    for z, h, d in ((3.46, 0.14, 0.14), (4.22, 0.10, 0.14)):
        o.trims.profile(base, [(-d, z), (d, z), (d, z + h * 0.6), (d - 0.025, z + h), (-d + 0.025, z + h), (-d, z + h * 0.6)], "trim")
    # A turned baluster: a square-edged foot and head, and between them one smooth belly.
    turned = [(0.052, 3.60), (0.052, 3.628), (0.046, 3.632)] + [tuple(q) for q in life.spline([(0.040, 3.634), (0.031, 3.650), (0.060, 3.72), (0.070, 3.81), (0.040, 3.92), (0.026, 4.02), (0.030, 4.10), (0.030, 4.128)], 26)] + [
        (0.040, 4.131), (0.044, 4.140), (0.040, 4.149), (0.050, 4.153), (0.050, 4.22)]
    middle = (base.at[1] + base.at[2]) / 2
    posts = [(base.at[1], 0.15), (base.at[2], 0.15), (0.12, 0.13), (base.length - 0.12, 0.13)] + [(middle + k * bay, 0.24) for k in (-1, 0, 1)]
    for s, r in posts:
        p = base.map(s, 0, 0)
        rx, ry = (r, 0.14) if abs(s - middle) < half - 1 else (0.15, r)
        o.trims.slab(box(p.x - rx, p.y - ry, p.x + rx, p.y + ry), 3.58, 4.30, "trim")
        o.trims.slab(box(p.x - rx - 0.035, p.y - ry - 0.035, p.x + rx + 0.035, p.y + ry + 0.035), 4.30, 4.36, "trim")
    ps = sorted(posts)
    for (a, ra), (b, rb) in zip(ps, ps[1:]):
        lo, hi = a + ra + 0.02, b - rb - 0.02
        n = round((hi - lo) / 0.21)
        for i in range(n):
            p = base.map(lo + (hi - lo) * (i + 0.5) / n, 0, 0)
            o.trims.turned(p.x, p.y, turned, "trim", 28)
    # Someone has left a pair of glasses standing on the front rail, over the harbour.
    binocolo.on_rail(o.group, (mid + 1.62, y0 + 0.15, 4.320), 168, 0.115, 0.14)
    rooms(o, plan, [(F, 3.24), (G, 6.45)], [((-6.1, -3.4), (-6.1, 4.6)), ((8.0, 4.6), (8.0, -3.4)), ((-6.0, -1.4), (7.9, -1.4)), ((-9.4, 4.8), (5.5, 4.8))])
    # Eight short white stacks in three rows, where the postcard shows them.
    for x, y in ((-7.2, 5.6), (-3.5, 6.0), (-0.1, 2.9), (5.9, 3.1), (12.0, 3.3), (-7.3, -2.3), (-3.7, -2.1), (1.5, -1.6)):
        o.walls.slab(box(x - 0.19, y - 0.19, x + 0.19, y + 0.19), T - 0.14, 7.82, "trim")
        o.trims.slab(box(x - 0.23, y - 0.23, x + 0.23, y + 0.23), 7.82, 7.89, "trim")
    for s in (path.at[3] + 0.42, path.at[8] - 0.42):
        o.pipe(path, s, 0, 6.45, 0.12)
    # Garden wall with stone balls on its piers, open before the middle of the porch.
    y = y0 - 2.75
    for k in (-1, 1):
        near, far = mid + k * 3.5, mid + k * 9.4
        run = Path.poly([(min(near, far), y - 0.16), (max(near, far), y - 0.16)])
        o.walls.wall(run, 0.32, -0.9, 0.60, [], back="wall")
        o.plinth.profile(run, [(-0.36, 0.59), (0.04, 0.59), (0.04, 0.655), (0.02, 0.68), (-0.34, 0.68), (-0.36, 0.655)], "stone")
        for x, r, z in ((near, 0.27, 1.02), (far, 0.27, 1.02)):
            o.walls.slab(box(x - r, y - r, x + r, y + r), -0.9, z, "wall")
            o.plinth.slab(box(x - r - 0.04, y - r - 0.04, x + r + 0.04, y + r + 0.04), z, z + 0.07, "stone")
            o.plinth.turned(x, y, [(0.0, z + 0.07), (0.10, z + 0.07), (0.10, z + 0.10)] + [(0.24 * sin(pi * i / 16), z + 0.335 - 0.24 * cos(pi * i / 16)) for i in range(3, 17)], "stone", 28)
    return end(o)


def door_arch(o, path, s, z, w, spring):
    """Two glazed leaves with a shared half-round light above."""
    m = "joinery"
    d, high = -0.20, spring
    whole = arch(s, z, w, spring, 28)
    o.wood.panel(path, whole.difference(arch(s, z - 1, w - 0.11, spring + 1, 28)), d + 0.045, d - 0.045, m, m, m, m)
    inner = arch(s, z, w - 0.11, spring, 28)
    r = (w - 0.11) / 2
    o.wood.block(path, s - r, s + r, z + high - 0.03, z + high + 0.03, d + 0.04, d - 0.04, m)
    fan = inner.intersection(box(s - r, z + high + 0.03, s + r, z + 9)).buffer(-0.035, join_style=2)
    bars = unary_union([Polygon([(s - 0.011, z + high), (s + 0.011, z + high), (s + r * cos(radians(w_)) + 0.011, z + high + r * sin(radians(w_))), (s + r * cos(radians(w_)) - 0.011, z + high + r * sin(radians(w_)))]).buffer(0.004) for w_ in (45, 90, 135)])
    o.wood.panel(path, inner.intersection(box(s - r, z + high + 0.03, s + r, z + 9)).difference(fan.difference(bars)), d + 0.02, d - 0.02, m, m, m, m)
    o.panes.panel(path, fan, d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")
    each = r
    o.wood.block(path, s - 0.013, s + 0.013, z + 0.012, z + high - 0.034, d + 0.031, d + 0.010, m)
    for k in (-1, 1):
        c = s + k * r / 2
        leaf = rect(c, z + 0.008, each - 0.008, high - 0.045)
        low = rect(c, z + 0.16, each - 0.17, 0.50)
        lights = [rect(c, z + 0.78 + (high - 0.92) * i / 3, each - 0.17, (high - 0.92) / 3 - 0.028) for i in range(3)]
        o.wood.panel(path, leaf.difference(unary_union([low] + lights)), d + 0.022, d - 0.022, m, m, m, m)
        o.wood.panel(path, low, d + 0.008, d - 0.008, m, m, m, m)
        for q in lights:
            o.panes.panel(path, q, d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")
        o.iron.tube([path.map(s + k * 0.05, z + 1.02, d + 0.022), path.map(s + k * 0.05, z + 1.02, d + 0.06), path.map(s + k * 0.15, z + 1.02, d + 0.06)], 0.008, "brass", 8)
        o.curtain(path, c, z + 0.15, each * 0.7, high - 0.25, d - 0.12)


# Great store -----------------------------------------------------------------

def warehouse():
    o = begin("Il Grande Magazzino", metal=M.paint("Grey steelwork", "5b6466", 0.5, 0.5), sheet=M.paint("Zinc roof sheet", "a3a59f", 0.5, 0.75), timber=M.boards("Gate boards", "wood_table_001", "5f6f66", 0.55),
              crate=M.boards("Crate boards", "wood_table_001", "a98a5e", 0.7), new=M.timber("Packing deal, new", "b3966a"), old=M.timber("Packing deal, weathered", "94836a", 0.85), cement=M.surface("Cement floor", "plastered_wall_04", "a9a292", 0.6, 0.3, 0.003))
    o.mats.update(wall=M.plaster("Store render", "e9e1cf"), trim=M.plaster("Store dressings", "ddd0b4", grain=0.6, dust=0.35), base=M.plaster("Store dado", "cdbd9b", dust=0.7), ochre=M.plaster("Ochre lintel", "d9bf8c", grain=0.6, dust=0.3))
    W, L, E, R = 8.0, 75.0, 7.10, 8.75
    front = Path.poly([(-W, 0), (W, 0)])
    at = lambda x: x + W
    crown = [(-W, 7.86), (-6.84, 7.86), (-6.84, 8.12), (-4.25, 9.04), (-4.25, 9.32), (4.25, 9.32), (4.25, 9.04), (6.84, 8.12), (6.84, 7.86), (W, 7.86)]
    head, sill = 6.04, 1.48
    gate = rect(at(0), -0.02, 4.56, head + 0.02)
    lights = [rect(at(x), sill, 2.23, head - sill) for x in (-5.265, 5.265)]
    o.walls.wall(front, 0.50, -0.2, [(at(x), z) for x, z in crown], [gate] + lights, back="inside")
    # Moulded coping stepping over the gable.
    for (x0, z0), (x1, z1) in zip(crown, crown[1:]):
        if x1 - x0 < 0.05:
            continue
        a, b = at(x0) - (0.10 if x0 <= -W + 0.01 else 0.10), at(x1) + 0.10
        slope = (z1 - z0) / (x1 - x0)
        for lo, hi, d in ((0.0, 0.07, 0.07), (0.07, 0.11, 0.12), (0.11, 0.21, 0.19)):
            q = Polygon([(a, z0 + lo - slope * 0.10), (b, z1 + lo + slope * 0.10), (b, z1 + hi + slope * 0.10), (a, z0 + hi - slope * 0.10)])
            long = Path.poly([(-W - 0.3, 0), (W + 0.3, 0)])
            q = Polygon([(s + 0.3, z) for s, z in q.exterior.coords])
            o.trims.panel(long, q, d, -0.55 - d * 0.6, "trim", "trim", "trim", "trim")
    # Corner strips, dado, lintel, long moulding and corbels.
    for x in (-W + 0.17, W - 0.17):
        o.trims.block(front, at(x) - 0.17, at(x) + 0.17, 1.30, 7.86, 0.05, -0.01, "trim")
    for a, b in ((-W, -2.28), (2.28, W)):
        o.plinth.profile(front, [(-0.01, -0.2), (0.045, -0.2), (0.045, 1.26), (0.02, 1.30), (-0.01, 1.30)], "base", at(a), at(b))
    for a, b, z in ((-W + 0.36, -3.46, head), (3.46, W - 0.36, head), (-3.46, 3.46, head + 0.13)):
        o.trims.profile(front, [(-0.02, z), (0.22, z), (0.22, z + 0.05), (0.30, z + 0.10), (0.30, z + 0.22), (0.36, z + 0.27), (0.36, z + 0.33), (-0.02, z + 0.39)], "ochre", at(a), at(b))
    o.trims.profile(front, [(-0.02, 7.02), (0.05, 7.02), (0.12, 7.08), (0.12, 7.13), (-0.02, 7.17)], "trim", at(-2.7), at(2.7))
    for x in (-2.99, 2.99):
        rows = [(0.02, 5.10), (0.05, 5.12), (0.09, 5.19), (0.10, 5.24), (0.20, 5.27), (0.22, 5.32), (0.27, 5.60), (0.31, 5.94), (0.35, 5.98), (0.37, 6.06), (0.37, 6.17)]
        for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
            for k in range(16):
                g0, g1 = pi + pi * k / 16, pi + pi * (k + 1) / 16
                o.trims.face([(x + r0 * cos(g0), r0 * sin(g0) * 0.95, z0), (x + r0 * cos(g1), r0 * sin(g1) * 0.95, z0), (x + r1 * cos(g1), r1 * sin(g1) * 0.95, z1), (x + r1 * cos(g0), r1 * sin(g0) * 0.95, z1)], "trim")
    for q in lights:
        s = (q.bounds[0] + q.bounds[2]) / 2
        steel(o, front, s, sill, 2.23, head - sill, 4, 8, -0.22)
        ledge(o.trims, front, s - 1.42, s + 1.42, sill - 0.13, 0.17, 0.13, "trim", into=0.18)
        band = rect(s, sill, 2.23, head - sill).buffer(0.13, join_style=2).intersection(box(0, sill, 99, head - 0.001)).difference(rect(s, sill - 1, 2.222, head - sill + 2))
        o.trims.panel(front, band, 0.035, -0.01, "trim", "trim", "trim", "trim")
    # Full-height gate: two boarded leaves in steel frames, one standing open.
    for k, turn in ((-1, 0), (1, 78)):
        hinge = (k * 2.24, 0.34)
        t = radians(turn)
        ux, uy = -k * cos(t), sin(t)
        L2 = 2.22
        leaf = Path.poly([hinge, (hinge[0] + ux * L2, hinge[1] + uy * L2)] if k < 0 else [(hinge[0] + ux * L2, hinge[1] + uy * L2), hinge])
        z1 = head - 0.03
        wicket = box(0.62, 0.16, 1.48, 2.12) if k < 0 else Polygon()
        n = 15
        for i in range(n):
            a, b = L2 * i / n, L2 * (i + 1) / n
            for q in getattr(box(a + 0.002, 0.06, b - 0.002, z1).difference(wicket), "geoms", [box(a + 0.002, 0.06, b - 0.002, z1).difference(wicket)]):
                if not q.is_empty:
                    o.wood.panel(leaf, q, 0.016, -0.016, "timber", "timber", "timber", "timber")
        if k < 0:
            for i in range(6):
                a = 0.625 + 0.85 * i / 6
                o.wood.panel(leaf, box(a, 0.17, a + 0.137, 2.11), 0.022, -0.016, "timber", "timber", "timber", "timber")
            o.iron.panel(leaf, box(0.60, 0.14, 1.50, 2.14).difference(box(0.64, 0.18, 1.46, 2.10)), 0.026, -0.022, "metal", "metal", "metal", "metal")
            o.iron.tube([leaf.map(1.38, 1.05, 0.02), leaf.map(1.38, 1.05, 0.07), leaf.map(1.38, 1.22, 0.07), leaf.map(1.38, 1.22, 0.02)], 0.009, "iron", 8)
        for z in (0.10, 1.9 + 0.35, 3.95, z1 - 0.09):
            for lo, hi in ((0, L2),):
                o.iron.block(leaf, lo, hi, z, z + 0.09, 0.032, 0.0165, "metal")
        for s in (0.045, L2 - 0.045):
            o.iron.block(leaf, s - 0.045, s + 0.045, 0.06, z1, 0.034, 0.0165, "metal")
        for z in (0.5, 3.0, 5.6):
            c = leaf.map(0 if k < 0 else L2, z, 0)
            o.iron.tube([(c.x, c.y, z - 0.09), (c.x, c.y, z + 0.09)], 0.028, "iron", 10)
    # Long sides with wedge-shaped buttresses and high lights in every second bay. Two photographs give the same measures: one of 4 November 1935,
    # in which this wall stands in scaffolding beyond the parade ground (its camera is solved from the barracks), and one of recent years taken from
    # above. Front block 4.6 m deep, a bay with the small door, then nineteen of about 3.55 m.
    first, bays = 7.60, 19
    bay = (L - 0.17 - first) / bays
    for side in (1, -1):
        path = Path.poly([(W, 0.0), (W, L)] if side > 0 else [(-W, L), (-W, 0.0)])
        u = (lambda y: y) if side > 0 else (lambda y: L - y)
        holes = [rect(u(first + bay * (i + 0.5)), 3.95, 2.05, 1.95) for i in range(0, bays, 2)]
        door = rect(u(6.10), 0.02, 1.25, 2.35)
        o.walls.wall(path, 0.40, -0.2, E, holes + ([door] if side > 0 else []), back="inside", ends=(0.5, 0.4) if side > 0 else (0.4, 0.5))
        a, b = sorted((u(4.6), u(L - 0.4)))
        o.walls.block(path, a, b, E, E + 0.135, 0.0, -0.40, "wall")
        o.walls.wall(Path.poly([(W, 0.5), (W, 4.6)] if side > 0 else [(-W, 4.6), (-W, 0.5)]), 0.40, E, 7.86, back="inside")
        cap = Path.poly([(W, 0.55), (W, 4.6)] if side > 0 else [(-W, 4.6), (-W, 0.55)])
        o.trims.profile(cap, [(-0.50, 7.86), (0.07, 7.86), (0.12, 7.93), (0.19, 7.97), (0.19, 8.07), (-0.50, 8.07)], "trim")
        o.foot(path, 1.30, "base", 0.03, gaps=[(u(6.10) - 0.63, u(6.10) + 0.63)] if side > 0 else ())
        for q in holes:
            s = (q.bounds[0] + q.bounds[2]) / 2
            steel(o, path, s, 3.95, 2.05, 1.95, 4, 4, -0.2)
            ledge(o.trims, path, s - 1.12, s + 1.12, 3.86, 0.08, 0.09, "trim", into=0.16)
        if side > 0:
            o.door(path, u(6.10), 0.02, 1.25, 2.35, 2.3, 1, d=-0.18, mat="timber", glazed=False, rows=2)
        for i in range(bays + 1):
            y = first + bay * i
            for lo, hi in ((y - 0.17, y + 0.17),):
                pts = [(W - 0.01, -0.2), (W + 0.86, -0.2), (W + 0.84, 0.0), (W + 0.12, 6.35), (W + 0.05, 6.55), (W - 0.01, 6.55)]
                v0, v1 = [(side * x, lo, z) for x, z in pts], [(side * x, hi, z) for x, z in pts]
                n = len(pts)
                order = (lambda f: f) if side > 0 else (lambda f: f[::-1])
                o.walls.face(order(v0), "wall")
                o.walls.face(order(v1[::-1]), "wall")
                for a in range(n):
                    b = (a + 1) % n
                    o.walls.face(order([v0[b], v0[a], v1[a], v1[b]]), "wall")
    rear = Path.poly([(W, L), (-W, L)])
    o.walls.wall(rear, 0.4, -0.2, [(0, E + 0.13), (W, R + 0.13), (2 * W, E + 0.13)], [rect(W, -0.02, 3.4, 3.6)], back="inside")
    # A sliding door in the rear gable, half open (inferred).
    o.wood.panel(rear, rect(W + 1.75, 0.02, 3.6, 3.70), 0.09, 0.03, "timber", "timber", "timber", "timber")
    o.iron.tube([rear.map(W - 1.8, 3.80, 0.06), rear.map(W + 3.6, 3.80, 0.06)], 0.03, "iron", 8)
    # Roof: ribbed zinc sheets on steel trusses and timber purlins, with a ventilating ridge.
    k = (R - E) / W
    over = 0.95
    z_at = lambda x: R + 0.16 - abs(x) * k
    for s in (-1, 1):
        n = int((L - 4.7) / 0.19)
        y0, step = 4.65, (L + 0.25 - 4.65) / n
        prof = [(0, 0), (0.28, 0.0), (0.42, 0.035), (0.86, 0.035)]
        ys = [(y0 + step * (i + f), h) for i in range(n) for f, h in prof]
        for (a, ha), (b, hb) in zip(ys, ys[1:]):
            q = [(s * 0.02, a, z_at(0) + ha), (s * (W + over), a, z_at(W + over) + ha), (s * (W + over), b, z_at(W + over) + hb), (s * 0.02, b, z_at(0) + hb)]
            o.tiles.face(q if s > 0 else q[::-1], "sheet")
        q = [(0.0, 0.45, z_at(0) - 0.04), (s * W, 0.45, z_at(W) - 0.04), (s * W, L, z_at(W) - 0.04), (0.0, L, z_at(0) - 0.04)]
        o.tiles.face(q[::-1] if s > 0 else q, "inside")
        q = [(s * (W - 0.05), 4.65, z_at(W) - 0.012), (s * (W + over), 4.65, z_at(W + over) - 0.012), (s * (W + over), L + 0.25, z_at(W + over) - 0.012), (s * (W - 0.05), L + 0.25, z_at(W) - 0.012)]
        o.tiles.face(q[::-1] if s > 0 else q, "eaves")
        for i in range(7):
            x = s * (0.35 + (W - 0.5) * i / 6)
            o.inner.slab(box(min(x - 0.05, x + 0.05), 0.5, max(x - 0.05, x + 0.05), L - 0.4), z_at(x) - 0.15, z_at(x) - 0.014, "crate")
        for i in range(bays + 1):
            y = first + bay * i
            g = Path.poly([(s * (W - 0.1), y), (s * (W + over - 0.05), y)])
            o.tiles.panel(g, Polygon([(0, z_at(W) - 0.20), (0, z_at(W) - 0.02), (g.length, z_at(W + over) - 0.02), (g.length, z_at(W + over) - 0.10)]), 0.035, -0.035, "eaves", "eaves", "eaves", "eaves")
        fl = Path.poly([(W + over, 4.65), (W + over, L + 0.25)] if s > 0 else [(-W - over, L + 0.25), (-W - over, 4.65)])
        gutter(o, fl, z_at(W + over) - 0.03, 0.05)
    o.tiles.slab(box(-0.30, 4.65, 0.30, L + 0.25), R + 0.16, R + 0.25, "sheet")
    for i in range(bays + 1):
        y = first + bay * i
        bar = lambda p, q, w=0.05: o.inner.tube([(p[0], y, p[1]), (q[0], y, q[1])], w, "metal", 4)
        bar((-W + 0.3, E - 0.35), (W - 0.3, E - 0.35), 0.055)
        for s in (-1, 1):
            bar((s * 0.02, R - 0.06), (s * (W - 0.3), E - 0.03), 0.06)
            for j in range(1, 6):
                x, xi = s * (W - 0.3) * j / 6, s * (W - 0.3) * (j - 1) / 6
                bar((x, E - 0.35), (x, z_at(x) - 0.22), 0.032)
                bar((x, E - 0.35), (xi, z_at(xi) - 0.22), 0.032)
        if i % 2 == 0:
            o.iron.tube([(0, y, E - 0.4), (0, y, E - 1.25)], 0.008, "iron", 6)
            o.iron.turned(0, y, [(0, E - 1.22), (0.05, E - 1.22), (0.06, E - 1.30), (0.24, E - 1.40), (0.243, E - 1.41), (0, E - 1.36)], "door", 24)
            o.soft.turned(0, y, [(0, E - 1.53)] + [(0.06 * sin(pi * q / 8), E - 1.46 - 0.07 * cos(pi * q / 8)) for q in range(1, 8)] + [(0, E - 1.38)], "milk", 14)
    o.floors.slab(box(-W + 0.02, 0.02, W - 0.02, L - 0.02), -0.2, 0.012, "cement")
    # Plain stored goods along both sides.
    rnd = random.Random(1939)
    for s in (-1, 1):
        y = 9.0
        while y < L - 5:
            w, d, h = rnd.uniform(1.0, 1.5), rnd.uniform(0.8, 1.2), rnd.uniform(0.6, 0.9)
            for t in range(rnd.choice((1, 2, 2, 3))):
                crate(o, s * (W - 1.6) + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.04, 0.04), 0.013 + t * (h + 0.001), w, d, h, rnd.choice(("new", "new", "old")))
            y += d + (rnd.uniform(0.15, 0.5) if rnd.random() < 0.7 else rnd.uniform(1.8, 3.5))
    # Paved apron towards the quay.
    o.plinth.slab(box(-W - 1.0, -2.2, W + 1.0, -0.05), -0.2, 0.0, "stone")
    return end(o)


def crate(o, x, y, z, w, d, h, wood):
    """A boarded crate with corner battens, on two runners."""
    b = o.inner
    b.cube(x - w / 2 + 0.02, y - d / 2 + 0.02, z + 0.03, x + w / 2 - 0.02, y + d / 2 - 0.02, z + h - 0.025, "eaves")
    n = max(3, int(h / 0.16))
    for i in range(n):
        a, c = z + 0.03 + (h - 0.055) * i / n + 0.005, z + 0.03 + (h - 0.055) * (i + 1) / n - 0.005
        b.cube(x - w / 2, y - d / 2, a, x + w / 2, y - d / 2 + 0.019, c, wood)
        b.cube(x - w / 2, y + d / 2 - 0.019, a, x + w / 2, y + d / 2, c, wood)
        b.cube(x - w / 2, y - d / 2 + 0.02, a, x - w / 2 + 0.019, y + d / 2 - 0.02, c, wood)
        b.cube(x + w / 2 - 0.019, y - d / 2 + 0.02, a, x + w / 2, y + d / 2 - 0.02, c, wood)
    m = max(4, int(d / 0.17))
    for i in range(m):
        b.cube(x - w / 2, y - d / 2 + d * i / m + 0.004, z + h - 0.024, x + w / 2, y - d / 2 + d * (i + 1) / m - 0.004, z + h, wood)
    for i in (-1, 1):
        for j in (-1, 1):
            cx, cy = x + i * (w / 2 - 0.05), y + j * (d / 2 + 0.011)
            b.cube(cx - 0.045, cy - 0.010, z, cx + 0.045, cy + 0.010, z + h - 0.03, wood)
    for i in (-1, 1):
        cx = x + i * (w / 2 - 0.16)
        b.cube(cx - 0.04, y - d / 2, z, cx + 0.04, y + d / 2, z + 0.034, wood)


def steel(o, path, s, z, w, h, cols, rows, d=-0.2, mat="steelbar"):
    """A fixed steel window of small panes with one pivoting row."""
    o.mats.setdefault("steelbar", M.paint("Steel window paint", "4b5a55", 0.45, 0.2))
    out = rect(s, z, w, h)
    o.wood.panel(path, out.difference(rect(s, z + 0.04, w - 0.08, h - 0.08)), d + 0.022, d - 0.022, mat, mat, mat, mat)
    x0, z0, x1, z1 = s - w / 2 + 0.04, z + 0.04, s + w / 2 - 0.04, z + h - 0.04
    for i in range(1, cols):
        x = x0 + (x1 - x0) * i / cols
        t = 0.020 if cols % 2 == 0 and i == cols // 2 else 0.011
        o.wood.block(path, x - t, x + t, z0, z1, d + 0.018, d - 0.018, mat)
    for j in range(1, rows):
        y = z0 + (z1 - z0) * j / rows
        o.wood.block(path, x0, x1, y - 0.011, y + 0.011, d + 0.016, d - 0.016, mat)
    o.panes.panel(path, rect(s, z + 0.03, w - 0.06, h - 0.06), d + 0.002, d - 0.002, "glass", "glass", "glass", "glass")


# Ice works -------------------------------------------------------------------

def ice_works():
    o = begin("Ice works")
    o.mats.update(wall=M.plaster("Ice works render", "e8e2d2"), trim=M.plaster("Ice works dressings", "d6ccb6", grain=0.6, dust=0.35), base=M.plaster("Ice works base", "a9a595", dust=0.6))
    x0, x1, y0, y1 = -7.68, 8.78, -13.96, 14.96
    path = Path.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], closed=True)
    F, T = 0.95, 5.05
    holes = []
    bay = (y1 - y0) / 8
    for e, edge in ((1, 1), (3, 3)):
        for i in range(8):
            s = path.at[e] + bay * (i + 0.5)
            holes.append(rect(s, 2.05, 2.30, 1.75))
            steel(o, path, s, 2.05, 2.30, 1.75, 4, 4, -0.18)
            ledge(o.trims, path, s - 1.24, s + 1.24, 1.96, 0.09, 0.09, "trim", into=0.15)
        for i in range(9):
            s = path.at[e] + bay * i
            a, b = max(path.at[e] + 0.001, s - 0.20), min(path.at[e + 1] - 0.001, s + 0.20)
            o.walls.block(path, a, b, 0.6, T - 0.30, 0.09, -0.01, "wall")
    f = path.at[0]
    # South front: a wide sliding door on the platform, a side door and two windows.
    holes += [rect(f + 5.4, F, 2.60, 2.70), rect(f + 9.5, F, 1.05, 2.70), rect(f + 13.2, 2.05, 2.30, 1.75), rect(f + 1.9, 2.05, 1.60, 1.75)]
    steel(o, path, f + 13.2, 2.05, 2.30, 1.75, 4, 4, -0.18)
    steel(o, path, f + 1.9, 2.05, 1.60, 1.75, 3, 4, -0.18)
    for s, w in ((f + 13.2, 2.3), (f + 1.9, 1.6)):
        ledge(o.trims, path, s - w / 2 - 0.09, s + w / 2 + 0.09, 1.96, 0.09, 0.09, "trim", into=0.15)
    o.door(path, f + 9.5, F, 1.05, 2.70, 2.12, 1, d=-0.18, mat="door")
    slide(o, path, f + 5.4, F, 2.60, 2.70)
    for u in (4.0, 8.4, 12.6):
        s = path.at[2] + u
        holes.append(rect(s, 2.05, 2.30, 1.75))
        steel(o, path, s, 2.05, 2.30, 1.75, 4, 4, -0.18)
    o.walls.wall(path, 0.38, -0.2, T, holes, back="inside")
    o.foot(path, 0.62, "base", 0.045)
    course(o, path, 4.36, 0.07, 0.10, "trim")
    o.trims.profile(path, [(-0.42, T), (0.07, T), (0.07, T + 0.012), (0.10, T), (0.10, T + 0.10), (-0.42, T + 0.13)], "trim")
    # Loading platform, steps and canopy.
    px0, px1 = x0 + 2.9, x0 + 11.3
    o.plinth.slab(box(px0, y0 - 1.75, px1, y0 + 0.02), -0.2, F - 0.10, "base")
    o.plinth.slab(box(px0 - 0.05, y0 - 1.80, px1 + 0.05, y0 + 0.02), F - 0.10, F, "stone")
    steps(o.plinth, px1 + 0.05, y0 - 1.50, px1 + 0.05, y0 - 0.25, "x1", F / 6, 0.30, 6, "stone")
    for i in range(3):
        x = px0 + 1.2 + 3.0 * i
        o.wood.cube(x - 0.09, y0 - 1.93, 0.42, x + 0.09, y0 - 1.752, F - 0.04, "eaves")
    o.trims.slab(box(px0 - 0.25, y0 - 2.25, px1 + 0.25, y0 + 0.02), 3.92, 4.06, "trim")
    o.trims.slab(box(px0 - 0.20, y0 - 2.20, px1 + 0.20, y0 + 0.02), 4.06, 4.10, "roof")
    for x in (px0 + 1.6, px1 - 1.6):
        side = Path.poly([(x, y0 + 0.02), (x, y0 - 1.5)])
        o.trims.panel(side, Polygon([(0, 3.93), (1.5, 3.93), (1.5, 3.85), (0.02, 3.35), (0, 3.35)]), 0.09, -0.09, "trim", "trim", "trim", "trim")
    for x in (px0 + 2.6, px1 - 2.6):
        lamp(o, x, y0 - 1.1, 3.92)
    o.iron.tube([(px1 + 0.05, y0 - 1.56, F + 0.92), (px1 + 1.85, y0 - 1.56, 0.92)], 0.020, "iron", 10)
    for k in range(3):
        o.iron.tube([(px1 + 0.08 + 0.86 * k, y0 - 1.56, F - (F / 1.8) * 0.86 * k * 0.98 - 0.05), (px1 + 0.08 + 0.86 * k, y0 - 1.56, F + 0.92 - (F / 1.8) * 0.86 * k)], 0.015, "iron", 8)
    # A raised strip of roof lights over the long middle of the hall.
    plan = box(x0, y0, x1, y1).buffer(-0.05)
    o.floors.slab(plan, F - 0.2, F - 0.004, "hall", under="inside")
    hall = box(x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4)
    cx = (x0 + x1) / 2
    well = box(cx - 2.2, y0 + 4.2, cx + 2.2, y1 - 4.2)
    o.floors.slab(plan.difference(well), 4.52, 4.72, "roof", under="inside")
    top = Path.poly([(cx - 2.2, y0 + 4.2), (cx + 2.2, y0 + 4.2), (cx + 2.2, y1 - 4.2), (cx - 2.2, y1 - 4.2)], closed=True)
    rows = [rect(top.at[e] + (top.at[e + 1] - top.at[e]) * (i + 0.5) / 6, 5.35, 2.6, 0.75) for e in (1, 3) for i in range(6)]
    o.walls.wall(top, 0.22, 4.52, 6.35, rows, back="inside")
    for q in rows:
        steel(o, top, (q.bounds[0] + q.bounds[2]) / 2, 5.35, 2.6, 0.75, 4, 1, -0.10)
    o.trims.slab(well.buffer(0.18, join_style=2), 6.35, 6.47, "trim")
    o.floors.slab(well.buffer(-0.02), 6.2, 6.34, "inside")
    o.floors.slab(well.buffer(0.10, join_style=2), 6.47, 6.50, "roof")
    for y in (-6.5, 0.5, 7.5):
        for x in (-4.6, 5.7):
            o.globe(x, y, 4.52, 0.7, 0.16)
    o.inner.wall(Path.poly([(x0 + 0.39, y0 + 5.2), (x1 - 0.39, y0 + 5.2)]), 0.14, F, 4.52, [rect(5.0, F, 2.0, 2.4)], face="inside", back="inside")
    for e, u in ((0, 0.45), (0, x1 - x0 - 0.45), (1, 14.46), (3, 14.46)):
        o.pipe(path, path.at[e] + u, 0, T - 0.15, 0.17 if e in (1, 3) else 0.075)
    return end(o)


def slide(o, path, s, z, w, h):
    """An insulated loading door hung on a rail and pushed partly aside."""
    shift = 1.55
    leaf = rect(s + shift - 0.05, z + 0.03, w + 0.16, h - 0.02)
    a, y0, b, y1 = leaf.bounds
    n = 11
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        o.wood.panel(path, box(p + 0.002, y0, q - 0.002, y1), 0.085, 0.03, "door", "door", "door", "door")
    for v in (y0 + 0.06, (y0 + y1) / 2, y1 - 0.18):
        o.iron.block(path, a + 0.03, b - 0.03, v, v + 0.10, 0.10, 0.0855, "iron")
    o.iron.block(path, s - w / 2 - 0.1, s + shift + w / 2 + 0.35, z + h + 0.10, z + h + 0.17, 0.10, 0.075, "iron")
    for u in (a + 0.35, b - 0.35):
        o.iron.block(path, u - 0.03, u + 0.03, y1 - 0.1, z + h + 0.17, 0.115, 0.1005, "iron")
        o.iron.panel(path, disc(u, z + h + 0.19, 0.06, 24), 0.112, 0.082, "iron", "iron", "iron", "iron")
    for k in range(4):
        u = s - w / 2 + (w + shift) * k / 3
        o.iron.block(path, u - 0.03, u + 0.03, z + h + 0.09, z + h + 0.20, 0.0745, -0.01, "iron")
    o.iron.tube([path.map(a + 0.14, z + 1.0, 0.085), path.map(a + 0.14, z + 1.0, 0.15), path.map(a + 0.14, z + 1.32, 0.15), path.map(a + 0.14, z + 1.32, 0.085)], 0.011, "iron", 8)


# Mattantou house -------------------------------------------------------------

def mattantou():
    o = begin("Mattantou house")
    o.mats.update(wall=M.plaster("Warm cream render", "ecdcb8"), trim=M.plaster("White dressings", "f0e8d8", grain=0.6, dust=0.25), band=M.plaster("Blue bands", "7f9fb4", grain=0.6, dust=0.15), wood=M.paint("Brown shutters", "6d4a30", 0.45))
    a, b = 7.332, 5.674
    path = Path.poly([(-a, -b), (a, -b), (a, b), (-a, b)], closed=True)
    F, G, T = 1.08, 4.42, 8.00
    rnd, holes = random.Random(29), []
    low = Path.poly([(-2.90, -b), (2.90, -b)])
    for e in range(4):
        n = path.at[e + 1] - path.at[e]
        for k in (-1, 0, 1):
            if e == 0 and k == 0:
                continue
            s = path.at[e] + n / 2 + k * n * 0.312
            wing_here = e == 2 and (s - path.at[2]) > a - 7.35 and (s - path.at[2]) < a + 2.7
            for z in (1.84, 5.11):
                if wing_here and z < 3:
                    continue
                holes.append(rect(s, z, 1.24, 1.90))
                o.window(path, s, z, 1.24, 1.90, 2, 3, d=-0.20, sill=None, curtain=0.45 if rnd.random() < 0.6 else None)
                architrave(o, path, s, z, 1.24, 1.90, 0.15, 0.055, "trim", hood="trim")
                shutters(o, path, s, z, 1.24, 1.90, rnd.choice(((172, 172), (172, 172), (172, 140), (0, 0), (30, 172))), "wood", 0.09)
            if not wing_here:
                holes.append(rect(s, 0.36, 0.95, 0.40))
                casement(o.wood, o.panes, path, s, 0.36, 0.95, 0.40, 3, 1, -0.16, "wood", muntin=0.02, frame=0.035, stile=0.03)
                for q in range(6):
                    o.iron.tube([path.map(s - 0.40 + 0.16 * q, 0.36, -0.06), path.map(s - 0.40 + 0.16 * q, 0.76, -0.06)], 0.008, "iron", 6)
    holes += [rect(path.at[0] + a, F, 2.6, 2.7), rect(path.at[0] + a, G, 1.8, 2.5)]
    o.walls.wall(path, 0.45, -0.2, T + 0.36, holes, back="inside")
    vents = unary_union([q for q in holes if q.bounds[1] < 0.5] + [box(path.at[0] + a - 2.5, -1, path.at[0] + a + 2.5, 2)])
    o.plinth.panel(path, box(0, -0.2, path.length, 1.02).difference(vents), 0.055, -0.01, "stone", "stone", "stone", "stone")
    for s, n in ((0, path.at[0] + a - 2.70), (path.at[0] + a + 2.70, path.length)):
        course(o, path, 1.02, 0.12, 0.13, "trim", s, n)
        course(o, path, 4.05, 0.10, 0.10, "trim", s, n)
        o.trims.block(path, s, n, 4.15, 4.30, 0.075, -0.01, "band")
        course(o, path, 4.30, 0.17, 0.09, "trim", s, n)
    course(o, path, 7.55, 0.10, 0.11, "trim")
    o.trims.block(path, 0, path.length, 7.66, 7.80, 0.075, -0.01, "band")
    course(o, path, 7.80, 0.26, 0.20, "trim")
    o.trims.profile(path, [(-0.50, T + 0.36), (0.05, T + 0.36), (0.08, T + 0.40), (0.08, T + 0.46), (-0.50, T + 0.48)], "trim")
    # Ribbed corner strips with a blue margin.
    for e in range(4):
        p, q = path.at[e], path.at[e + 1]
        for s0, k in ((p, 1), (q, -1)):
            c = s0 + k * 0.32
            for z0, z1 in ((1.15, 4.05), (4.39, 7.55)):
                o.trims.block(path, c - 0.319, c + 0.319, z0, z1, 0.045, -0.01, "trim")
                m = s0 + k * 0.075
                o.trims.block(path, m - 0.045, m + 0.045, z0 + 0.16, z1 - 0.16, 0.054, 0.04, "band")
                for i in range(4):
                    u = s0 + k * (0.20 + 0.10 * i)
                    o.trims.block(path, u - 0.027, u + 0.027, z0 + 0.16, z1 - 0.16, 0.075, 0.04, "trim")
                for z in (z0, z1 - 0.12):
                    o.trims.block(path, c - 0.36 if k < 0 else s0, c + 0.36 if k > 0 else s0, z, z + 0.12, 0.10, -0.01, "trim")
    stair(o, -b)
    # Low wing at the back.
    r = Path.poly([(-2.692, b), (7.332, b), (7.332, b + 4.02), (-2.692, b + 4.02)])
    r = Path.poly([(7.332, b), (7.332, b + 4.02), (-2.692, b + 4.02), (-2.692, b)])
    gaps = [rect(r.at[1] + 1.9 + 3.1 * k, 1.75, 1.1, 1.45) for k in range(3)]
    o.walls.wall(r, 0.35, -0.2, 4.02, gaps, back="inside")
    for q in gaps:
        s = (q.bounds[0] + q.bounds[2]) / 2
        o.window(r, s, 1.75, 1.1, 1.45, 2, 3, sill="trim")
    o.foot(r, 1.02, "stone", 0.055, z0=-0.2)
    course(o, r, 4.02, 0.10, 0.12, "trim")
    o.floors.slab(box(-2.65, b - 0.02, 7.29, b + 3.98), 3.75, 3.95, "roof", under="inside")
    o.floors.slab(box(-2.65, b - 0.02, 7.29, b + 3.98), F - 0.2, F, "hall", under="inside")
    plan = box(-a, -b, a, b)
    rooms(o, plan, [(F, 4.12), (G, 7.55)], [((-2.2, -b + 0.46), (-2.2, b - 0.46)), ((2.2, b - 0.46), (2.2, -b + 0.46)), ((-a + 0.46, 0.4), (-2.21, 0.4)), ((2.33, 0.4), (a - 0.46, 0.4))])
    o.floors.slab(plan.buffer(-0.43, join_style=2), T - 0.12, T + 0.02, "roof")
    for s in (path.at[1] + 0.95, path.at[3] + 0.95):
        o.pipe(path, s, 0, T - 0.45, 0.13)
    chimney(o, -4.4, 1.6, T, 9.2)
    chimney(o, 4.4, 1.6, T, 9.2)
    return end(o)


def stair(o, y):
    """The many-sided entrance and stair tower: three glazed doorways below, tall lights above."""
    for upper, half, nose, depth, z0, z1 in ((False, 2.63, 0.96, 2.54, -0.2, 4.56), (True, 1.85, 0.76, 1.85, 4.56, 8.30)):
        pts = [(-half, y + 0.02), (-half, y - depth * 0.45), (-nose, y - depth), (nose, y - depth), (half, y - depth * 0.45), (half, y + 0.02)]
        path = Path.poly(pts)
        holes = []
        for i in (1, 2, 3):
            s = (path.at[i] + path.at[i + 1]) / 2
            wide = min(1.30, path.at[i + 1] - path.at[i] - 0.42)
            if upper:
                w = 0.74
                holes.append(rect(s, 5.02, w, 2.50))
                o.window(path, s, 5.02, w, 2.50, 1, 6, d=-0.14, sill="trim", mat="wood")
                band = rect(s, 5.02, w, 2.50).buffer(0.10, join_style=2).difference(rect(s, 4.0, w - 0.008, 3.516)).intersection(box(-9, 5.02, 99, 9))
                o.trims.panel(path, band, 0.04, -0.01, "trim", "trim", "trim", "trim")
                continue
            holes.append(rect(s, 0.32, wide, 3.40))
            o.door(path, s, 0.32, wide, 3.40, 2.32, 2 if wide > 1.2 else 1, d=-0.18, mat="wood", rows=3)
            band = box(s - wide / 2 - 0.13, 0.32, s + wide / 2 + 0.13, 3.86).difference(rect(s, 0, wide - 0.008, 3.716))
            o.trims.panel(path, band, 0.045, -0.01, "trim", "trim", "trim", "trim")
        o.walls.wall(path, 0.28, z0, z1, holes, back="inside")
        plan = Polygon(pts)
        if not upper:
            for k in range(2):
                tread = []
                for i in (1, 2, 3):
                    s, half_step = (path.at[i] + path.at[i + 1]) / 2, min(1.30, path.at[i + 1] - path.at[i] - 0.42) / 2 + 0.30
                    tread.append(Polygon([tuple(path.map(s + u * half_step, 0, 0))[:2] if v < 0 else tuple(path.map(s + u * half_step, 0, 0.68 - 0.33 * k))[:2] for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))]).buffer(0))
                o.plinth.slab(unary_union(tread).difference(plan.buffer(-0.02)), 0.156 * k - 0.2 * (1 - k), 0.16 * (k + 1) - 0.004, "stone")
            o.floors.slab(plan.buffer(-0.02), 0.1, 0.32, "hall", under="inside")
            o.floors.slab(plan.buffer(-0.02), 4.30, 4.50, "roof", under="inside")
            cuts = [((path.at[i] + path.at[i + 1]) / 2 - min(1.30, path.at[i + 1] - path.at[i] - 0.42) / 2 - 0.13, (path.at[i] + path.at[i + 1]) / 2 + min(1.30, path.at[i + 1] - path.at[i] - 0.42) / 2 + 0.13) for i in (1, 2, 3)]
            o.foot(path, 0.92, "stone", 0.05, gaps=cuts, z0=-0.2)
            o.globe(0, y - 1.1, 4.30, 0.7, 0.15)
        else:
            o.floors.slab(plan.buffer(-0.02), 7.95, 8.15, "roof", under="inside")
        course(o, path, z1 - 0.34, 0.09, 0.14, "band" if upper else "trim")
        course(o, path, z1 - 0.16, 0.22, 0.20, "trim")
        o.trims.slab(plan.buffer(0.04, join_style=2).difference(box(-9, y, 9, y + 9)), z1 + 0.005, z1 + 0.05, "trim")


# Commander's house -------------------------------------------------------------

def scroll(o, p, q, z0, z1, mat="rail"):
    """A panel of iron rail from p to q: bars, and in every field one S with a curl at either end, turned the other way in the next."""
    long = hypot(q[0] - p[0], q[1] - p[1])
    ux, uy = (q[0] - p[0]) / long, (q[1] - p[1]) / long
    at = lambda s, z: (p[0] + ux * s, p[1] + uy * s, z)
    for z, r in ((z1, 0.016), (z1 - 0.13, 0.009), (z0, 0.012)):
        o.iron.tube([at(0, z), at(long, z)], r, mat, 8)
    n = max(1, round(long / 0.44))
    wide, high = long / n, z1 - 0.13 - z0
    big = min(0.36 * wide, 0.21 * high)
    curl = []
    for k in range(27):
        f = k / 26
        w = radians(410 - 450 * f)
        r = big * (0.22 + 0.78 * f)
        curl.append((r * cos(w), 0.25 * high + r * sin(w)))
    for i in range(n + 1):
        o.iron.tube([at(i * wide, z0), at(i * wide, z1)], 0.008, mat, 6)
    for i in range(n):
        side = 1 if i % 2 else -1
        o.iron.tube([at((i + 0.5) * wide + side * x, z0 + high / 2 + z) for x, z in curl + [(-x, -z) for x, z in reversed(curl)]], 0.007, mat, 6)
    for i in range(n * 3):
        s = (i + 0.5) * wide / 3
        o.iron.tube([at(s, z1 - 0.13), at(s, z1)], 0.005, mat, 6)


def comandante():
    o = begin("Commander's house")
    o.mats.update(wall=M.plaster("Straw limewash", "dcc9a0", dust=0.3), trim=M.plaster("White dressings", "f0e8d8", grain=0.6, dust=0.25), frieze=M.plaster("Pale frieze", "ede2ca", grain=0.7, dust=0.3),
                  green=M.paint("Dark green shutters", "3d4f41", 0.42), rail=M.paint("Pale green iron", "93a690", 0.5), wood=M.paint("Cellar door", "5a4a38", 0.6))
    T, FOOT, OUT = 5.70, -3.30, -3.60
    pts = [(-6.93, 0), (6.93, 0), (6.93, 9.62), (4.87, 9.62), (4.87, 13.78), (-8.99, 13.78), (-8.99, 4.79), (-6.93, 4.79)]
    path = Path.poly(pts, closed=True)
    holes, doors = [], []

    def light(way, s, w=1.15, z=0.92, h=2.26, leaves=(172, 172), wide=0.20, curtain=None, into=None):
        (holes if into is None else into).append(rect(s, z, w, h))
        o.window(way, s, z, w, h, 2, 4 if h > 2 else 2, d=-0.22, sill=None, curtain=curtain)
        architrave(o, way, s, z, w, h, wide, 0.05, "trim")
        if leaves:
            shutters(o, way, s, z, w, h, leaves, "green", 0.085)

    def french(way, s, w=1.30, h=3.0, wide=0.30, hood=None, into=None):
        (holes if into is None else into).append(rect(s, 0.0, w, h))
        o.door(way, s, 0.0, w, h, 2.42, d=-0.22, mat="joinery", rows=4)
        architrave(o, way, s, 0.0, w, h, wide, 0.06, "trim", sill=False, hood=hood)
        o.curtain(way, s - w * 0.28, 0.1, w * 0.36, h - 0.2, -0.46)
        o.curtain(way, s + w * 0.28, 0.1, w * 0.36, h - 0.2, -0.46)
        o.plinth.block(way, s - w / 2 - 0.12, s + w / 2 + 0.12, -0.06, 0.035, 0.16, -0.24, "stone")
        doors.append((way, s, w / 2 + wide + 0.03))
    # North: shutters closed at the window by the corner, open at the other, as on the day of the photograph.
    mid = path.at[0] + 6.93
    light(path, mid - 4.45, leaves=(0, 0))
    french(path, mid)
    light(path, mid + 4.42, leaves=(172, 168), curtain=0.5)
    o.trims.panel(path, disc(mid, 3.98, 0.17).difference(disc(mid, 3.98, 0.10)), 0.03, -0.01, "trim", "trim", "trim", "trim")
    o.iron.panel(path, disc(mid, 3.98, 0.11), 0.012, -0.01, "iron", "iron", "iron", "iron")
    # East, towards the harbour; south, three small ones; west, the room behind.
    light(path, path.at[7] + 2.45, leaves=(172, 172), curtain=0.5)
    french(path, path.at[5] + 3.60, hood="trim")
    light(path, path.at[5] + 6.95, leaves=(170, 172), curtain=0.5)
    for u in (3.0, 6.93, 10.86):
        light(path, path.at[4] + u, 0.92, 1.45, 1.45, leaves=(172, 172) if u != 6.93 else (0, 0), wide=0.16)
    light(path, path.at[3] + 2.1, 0.92, 1.45, 1.45, leaves=None, wide=0.16)
    o.walls.wall(path, 0.55, -0.5, T - 0.10, holes, back="inside")

    def crown(way, top, s0=0.0, s1=None):
        """Lower band, frieze with a row of blocks, cornice and coping."""
        s1 = way.length if s1 is None else s1
        course(o, way, top - 1.22, 0.09, 0.28, "trim", s0, s1)
        o.trims.block(way, s0, s1, top - 0.94, top - 0.42, 0.028, -0.01, "frieze")
        course(o, way, top - 0.42, 0.27, 0.32, "trim", s0, s1)
        o.trims.profile(way, [(-0.60, top - 0.104), (0.10, top - 0.104), (0.13, top - 0.07), (0.13, top - 0.02), (-0.60, top)], "trim", s0, s1)
        for a, b in zip(way.at, list(way.at[1:])):
            a, b = max(a, s0), min(b, s1)
            n = int((b - a - 0.1) / 0.31)
            for i in range(n if b - a > 1 else 0):
                s = a + (b - a) * (i + 0.5) / n
                o.trims.block(way, s - 0.055, s + 0.055, top - 0.58, top - 0.415, 0.12, 0.0, "trim")

    def strip(way, s, k, top):
        """A white corner strip with foot and head; k says on which side of the corner it lies."""
        for wide, z0, z1, d in ((0.72, 0.0, 0.42, 0.085), (0.62, 0.42, top - 1.44, 0.05), (0.72, top - 1.44, top - 1.22, 0.085)):
            o.trims.block(way, min(s, s + k * wide), max(s, s + k * wide), z0, z1, d, -0.01, "trim")
    crown(path, T)
    ends = list(path.at[:8]) + [path.length]
    for e, a, b in ((0, 1, 1), (1, 1, 0), (3, 0, 1), (4, 1, 1), (5, 1, 1), (6, 1, 0), (7, 0, 1)):
        if a:
            strip(path, ends[e], 1, T)
        if b:
            strip(path, ends[e + 1], -1, T)
    o.foot(path, 0.36, "stone", 0.045, gaps=sorted((s - w, s + w) for q, s, w in doors if q is path), z0=-0.3)
    # Side wing.
    low, T2 = [], T - 0.17
    side = Path.poly([(6.80, 1.58), (11.23, 1.58), (11.23, 9.62), (6.80, 9.62)])
    low.append(rect(0.82, 0.0, 0.90, 2.72))
    o.door(side, 0.82, 0.0, 0.90, 2.72, 2.12, leaves=1, d=-0.20, mat="green", glazed=False, rows=2)
    architrave(o, side, 0.82, 0.0, 0.90, 2.72, 0.10, 0.03, "wall", sill=False)
    light(side, 2.44, 1.10, 0.92, 2.20, leaves=(0, 0), wide=0.08, into=low)
    light(side, side.at[2] + 2.2, 0.92, 1.45, 1.45, leaves=(172, 172), wide=0.16, into=low)
    o.walls.wall(side, 0.50, -0.5, T2 - 0.10, low, back="inside")
    crown(side, T2, 0.14, side.length - 0.14)
    strip(side, side.at[1], -1, T2)
    strip(side, side.at[1], 1, T2)
    o.foot(side, 0.36, "stone", 0.045, gaps=[(0.0, 1.40)], z0=-0.3)
    # Kitchen range, with a chimney.
    small, T3 = [], 3.05
    rear = Path.poly([(11.10, 1.80), (18.07, 1.80), (18.07, 9.55), (11.10, 9.55)])
    small.append(rect(1.70, 0.0, 0.95, 2.10))
    o.door(rear, 1.70, 0.0, 0.95, 2.10, 2.06, leaves=1, d=-0.18, mat="green", glazed=False, rows=2)
    for s in (3.70, 5.50, rear.at[1] + 2.4, rear.at[1] + 5.4):
        small.append(rect(s, 1.05, 0.85, 1.0))
        o.window(rear, s, 1.05, 0.85, 1.0, 2, 2, d=-0.18, sill="stone")
    o.walls.wall(rear, 0.42, -1.4, T3 - 0.12, small, back="inside")
    o.trims.profile(rear, [(-0.46, T3 - 0.12), (0.05, T3 - 0.12), (0.07, T3 - 0.08), (0.07, T3 - 0.02), (-0.46, T3)], "trim")
    o.trims.slab(box(16.05, 3.0, 16.55, 3.55), T3 - 0.4, T3 + 1.12, "trim")
    o.trims.slab(box(15.97, 2.92, 16.63, 3.63), T3 + 1.12, T3 + 1.22, "trim")
    # Roofs and rooms.
    plan, wing, range_ = Polygon(pts), box(6.80, 1.58, 11.23, 9.62), box(11.10, 1.80, 18.07, 9.55)
    o.floors.slab(plan.buffer(-0.5, join_style=2), T - 0.62, T - 0.50, "roof")
    o.floors.slab(wing.buffer(-0.45, join_style=2), T2 - 0.62, T2 - 0.50, "roof")
    o.floors.slab(range_.buffer(-0.37, join_style=2), T3 - 0.42, T3 - 0.30, "roof", under="inside")
    rooms(o, plan, [(0.0, 4.25)], [((-2.2, 0.56), (-2.2, 9.0)), ((2.3, 9.0), (2.3, 0.56)), ((-6.3, 5.2), (-2.33, 5.2)), ((2.43, 5.2), (6.3, 5.2)), ((-8.4, 9.12), (4.3, 9.12))])
    rooms(o, wing, [(0.0, 4.1)])
    rooms(o, range_, [(0.0, 2.55)])
    # Terrace: a rendered wall with a cellar door and small square openings, paved behind a moulded edge.
    west, east = 11.05, -12.20
    ret = Path.poly([(east, 18.6), (east, OUT), (west, OUT), (west, 1.70)])
    on = lambda x: ret.at[1] + x - east
    gaps = [rect(on(-4.5), FOOT + 0.05, 1.10, 2.07)] + [rect(on(x), -1.58, 0.36, 0.36) for x in (-6.1, -2.9, 2.6, 8.9)]
    o.walls.wall(ret, 0.45, FOOT - 0.7, -0.13, gaps, back="inside")
    o.wood.panel(ret, gaps[0], -0.12, -0.17, "wood", "wood", "wood", "wood")
    for i in range(1, 8):
        o.wood.block(ret, on(-4.5) - 0.55 + 1.1 * i / 8 - 0.006, on(-4.5) - 0.55 + 1.1 * i / 8 + 0.006, FOOT + 0.05, FOOT + 2.12, -0.116, -0.125, "iron")
    for q in gaps[1:]:
        c = (q.bounds[0] + q.bounds[2]) / 2
        for i in range(3):
            o.iron.tube([ret.map(c - 0.10 + 0.10 * i, -1.58, -0.08), ret.map(c - 0.10 + 0.10 * i, -1.22, -0.08)], 0.008, "iron", 6)
        o.inner.panel(ret, q, -0.40, -0.42, "iron", "iron", "iron", "iron")
    # A battered buttress, as the pale leaning strip in the photograph.
    o.walls.profile(ret, [(-0.02, FOOT - 0.7), (0.92, FOOT - 0.7), (0.16, -0.95), (-0.02, -0.62)], "wall", on(5.7) - 0.45, on(5.7) + 0.45)
    course(o, ret, -0.17, 0.09, 0.17, "trim")
    flat = box(east + 0.02, OUT + 0.02, west - 0.02, 14.4).difference(unary_union([plan, wing.buffer(0.001), range_])).intersection(unary_union([box(east, OUT, west, 1.75), box(east, OUT, -6.9, 14.4)]))
    o.floors.slab(flat, -0.20, -0.034, "stone")
    o.paving(flat, -0.012, 0.25, "cream")
    # Steps down along the harbour side: one flight between the terrace and the yard.
    top, n = 9.35, 19
    flight = Path.poly([(east - 1.28, top + 1.35), (east - 1.28, top - 0.30 * n)])
    mass = unary_union([box(0, FOOT - 0.6, 1.35, -0.052)] + [box(0.5, FOOT - 0.6, 1.35 + 0.30 * (i + 1), -0.165 * (i + 1) - 0.045) for i in range(n)])
    o.walls.panel(flight, mass, 0.0, -1.285, "wall", "wall", "wall", "wall")
    for i in range(n):
        o.plinth.slab(box(east - 1.32, top - 0.30 * (i + 1) - 0.025, east + 0.003, top - 0.30 * i - 0.001 * (i % 2)), -0.165 * (i + 1) - 0.045, -0.165 * (i + 1), "stone")
    o.plinth.slab(box(east - 1.32, top - 0.025, east + 0.003, top + 1.35), -0.052, -0.012, "stone")
    # Piers and iron rail.
    e, f = east + 0.27, OUT + 0.27
    north = [(x, f) for x in (-8.35, -5.1, -1.9, 1.3, 4.5, 7.7, west - 0.27)]
    line = [[(e, 14.1), (e, top + 1.62)], [(e, top - 0.27), (e, 6.1), (e, 2.85), (e, -0.35), (e, f)] + north]
    for run in line:
        for x, y in run:
            o.trims.slab(box(x - 0.24, y - 0.24, x + 0.24, y + 0.24), -0.02, 1.00, "trim")
            o.trims.slab(box(x - 0.29, y - 0.29, x + 0.29, y + 0.29), 1.00, 1.05, "trim")
            o.trims.slab(box(x - 0.25, y - 0.25, x + 0.25, y + 0.25), 1.05, 1.09, "trim")
        for p, q in zip(run, run[1:]):
            d = hypot(q[0] - p[0], q[1] - p[1])
            u = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
            scroll(o, (p[0] + u[0] * 0.23, p[1] + u[1] * 0.23), (q[0] - u[0] * 0.23, q[1] - u[1] * 0.23), 0.10, 0.93)
    # The rail of the steps.
    x = east - 1.26
    rake = lambda y: -0.165 * (top - y) / 0.30
    o.iron.tube([(x, top + 1.3, 0.92), (x, top, 0.92)] + [(x, top - 6.0, rake(top - 6.0) + 0.92)], 0.017, "rail", 8)
    o.iron.tube([(east - 0.02, top + 1.3, 0.92), (x, top + 1.3, 0.92)], 0.017, "rail", 8)
    for y in [top + 1.3, top + 0.65] + [top - 0.30 * i - 0.15 for i in range(0, 19, 2)]:
        o.iron.tube([(x, y, min(0.0, rake(y)) - 0.05), (x, y, min(0.0, rake(y)) + 0.92)], 0.010, "rail", 6)
    for s in (path.at[1] + 0.85, path.at[6] + 1.6):
        o.pipe(path, s, 0, T - 1.25)
    return end(o)


BUILD = {"warehouse-25": warehouse, "gonia-26": customs, "casarossa-27": casa_rossa, "iceworks-28": ice_works, "mattantou-29": mattantou, "comandante-16": comandante}


def build(key="warehouse-25"):
    return BUILD[key]()
