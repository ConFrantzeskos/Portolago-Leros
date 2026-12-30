"""San Francesco and its priest's house, Portolago (register 19), complete by May 1939.

Sheet frame: x runs across the church and is 0 on its axis, to the right as you face
the front. y runs from the front of the tower towards the apse. z = 0 is the earth in
front; the paved platform stands 0.15 above it.

Sources, in the order they govern
  1  "Chiesa a Lero", undated sheets, General State Archives, Leros: elevations and
     sections, foundation plan at 1:100, and a detail sheet with ceiling, altar, communion
     rail and doors (X0002, figs 40, 41 and 43, and X0050, fig. 220). Exclude fig. 42.
  2  Period photograph of the finished front, about 1939 to 1940, with people on the
     platform (published by iloveleros.com). It governs the facing, plinth, platform,
     steps, bells, cross and front of the priest's house. The tower here is 0.45 m
     taller than on the section. The new camera checks the tower against the rest
     of the building. See film/site/review/survey/church-front-30.md for the limits.
  3  O0616 and the postcard X0016 share one exposure of the Canonica and its bend.
     Photographs of 1950 and 1957 (plain plastered inside, rectangular chancel opening,
     horizontal window bars) and the satellite outline (turn, length, rear of the house).
The front block with three openings and the present render are later and are left out.

Nave length: the section gives 16.00 m inside. The foundation sheet is about 3.5 m
shorter, but both photographs and the satellite outline agree with the section.

(inferred) stone courses below the porch lintel; window glass tone (the school sheets
name yellow "vetro cattedrale"); benches, floor finish, lamps, curtains, candlesticks
and sanctuary lamp; the use of the right-hand chamber; joinery colours; rooms of the
priest's house beyond the walls on the foundation plan; its side windows; bell sizes
behind the lip; the marble tones of altar and rail, whose notes are hard to read.
"""

from math import atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path as File
import random

import bpy
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import ashlar
import bedding
import materials as M
import rooms
import tovaglia
from kit import Body, Path, arch, rect, ring, triangles
import canon

PLAT, PLINTH, FLOOR, CHOIR = 0.15, 0.92, 0.90, 1.35
SOFFIT, NAVE, HEAD, TOWER, REAR = 4.22, 9.38, 15.75, 16.45, 8.61
IN, OUT, DEEP = 1.02, 1.74, 2.95          # tower: opening and outer half widths, depth
VY, VX = 1.47, 4.47                       # vestibule front and half width
NY, NX, NB = 3.70, 5.48, 20.70            # nave front, half width, back
PX, PB = 4.50, 22.90                      # presbytery half width and back
APSE, AR = (0.0, 23.40), 3.0
CEIL = FLOOR + 7.00
COURSES = [PLINTH, 1.38, 1.84, 2.24, 2.64, 3.03, 3.48, 3.86, 4.22, 4.57, 4.91, 5.30, 5.72, 6.13, 6.55, 6.94, 7.37, 7.70, 8.18, 8.61, 9.00, NAVE]
COURSES += [NAVE + (HEAD - NAVE) * k / 15 for k in range(1, 16)] + [16.10, TOWER]
HOUSE = [PLINTH, 1.38, 1.84, 2.24, 2.64, 3.03, 3.48, 3.90, 4.32, 4.73, 5.11]
WINDOWS = [10.45, 12.10, 13.75]           # nave windows, centres
WC, WR = (20.30, 17.80), 2.76             # round end of the priest's house

SITES = {"church": dict(site="19", **canon.place("church"),
                        plot=[(-9.0, -9.5), (24.0, -9.5), (24.5, 13.0), (29.0, 26.0), (12.5, 33.5), (-9.0, 29.0)])}

_am = dict(day="1939-04-07", hour=7.5, sky="clear")
_late = dict(day="1939-03-21", hour=8.75, sky="blue")
# Inside, the bright windows would lead the meter to a black room. trim and stops open the lens for the walls.
VIEWS = dict(
    # The church was finished in May 1939. For about an hour on a May afternoon the sun comes through the apse window and crosses the altar.
    hero=dict(at=(-0.52, 21.85, 3.06), to=(0.06, 24.25, 3.06), lens=30, level=False, day="1939-05-21", hour=17.1, sky="clear", focus=(4.0, 2.3), roof=True),
    apsis=dict(at=(2.05, 19.55, 2.32), to=(0.10, 23.9, 2.52), lens=38, day="1939-03-21", hour=15.0, sky="blue", focus=(2.8, 4.4), trim=0.3),
    quarter=dict(at=(-15.5, -29.5, 1.65), to=(3.4, 2.0, 9.0), lens=30, **_am),
    house=dict(at=(23.0, -20.0, 1.65), to=(5.6, 8.0, 9.2), lens=28, **_late),
    front=dict(at=(0.0, -34.0, 1.65), to=(0.0, 2, 9.1), lens=32, **_am),
    porch=dict(at=(-3.1, -6.2, 1.62), to=(0.3, 1.6, 2.35), lens=50, **_am),
    bells=dict(at=(-5.2, -17.5, 1.65), to=(0.0, 1.45, 12.9), lens=80, **_am),
    canonica=dict(at=(8.2, 8.6, 1.62), to=(11.4, 16.6, 2.35), lens=50, **_late),
    apse=dict(at=(-12.5, 36.0, 1.65), to=(0.5, 22.0, 4.7), lens=28, day="1939-04-21", hour=17.0, sky="blue"),
    nave=dict(at=(0.55, 4.7, 2.5), to=(-0.15, 22.0, 3.7), lens=20, day="1939-03-21", hour=8.5, sky="blue", stops=4.0, trim=3.5),
    altar=dict(at=(-1.1, 16.6, 2.5), to=(0.15, 24.0, 2.75), lens=40, day="1939-03-21", hour=8.5, sky="blue", stops=4.0, trim=3.5),
    entrance=dict(at=(-0.5, 18.9, 2.5), to=(0.35, 4.2, 3.7), lens=20, day="1939-03-21", hour=8.5, sky="blue", stops=4.0, trim=2.2),
    rail=dict(at=(-2.6, 17.6, 2.35), to=(-0.55, 20.8, 1.55), lens=50, day="1939-03-21", hour=8.5, sky="blue", stops=4.0),
)
SHOTS = [
    dict(shot="church-1-approach", site="church", light=dict(_am), keys=[
        (0, (-13.5, -36.5, 1.65), (2.6, 2.0, 8.6), 30), (4.5, (-11.6, -33.4, 1.65), (2.2, 2.0, 8.8), 30), (9, (-9.6, -30.2, 1.65), (1.6, 1.5, 9.0), 30)]),
    dict(shot="church-2-bells", site="church", light=dict(_am), keys=[
        (0, (-5.6, -18.5, 1.65), (0.0, 1.45, 9.6), 62), (3.5, (-5.2, -17.6, 1.65), (0.0, 1.45, 12.0), 66), (8, (-4.7, -16.4, 1.65), (0.0, 1.45, 14.3), 72)]),
    dict(shot="church-3-house", site="church", light=dict(_late), keys=[
        (0, (17.0, 2.5, 1.65), (12.5, 16.2, 2.9), 30), (4, (14.6, 4.6, 1.65), (11.2, 16.4, 2.7), 31), (8, (12.0, 6.6, 1.65), (10.2, 16.8, 2.3), 34)]),
    dict(shot="church-4-door", site="church", light=dict(_am, exposure=1.4), keys=[
        (0, (-0.9, -6.4, 1.65), (0.1, 3.2, 2.7), 30), (4, (-0.5, -3.9, 1.68), (0.05, 6.0, 2.6), 30), (7.5, (-0.25, -1.7, 1.72), (0.0, 20.0, 2.7), 30)]),
    dict(shot="church-5-nave", site="church", stops=4.0, light=dict(day="1939-03-21", hour=8.5, sky="blue", exposure=4.0), keys=[
        (0, (0.30, 5.4, 2.5), (-0.1, 22.0, 3.9), 21), (4.5, (0.12, 9.2, 2.5), (0.0, 23.0, 3.5), 24), (9, (0.0, 13.0, 2.5), (0.0, 24.2, 3.0), 30)]),
]


# Materials ------------------------------------------------------------------

def oak(name, hexa, dark, rough=0.42):
    """Waxed timber with its grain along the longest side it is given; tone changes from board to board."""
    t = M.Tree(name)
    at = t.place()
    g = t.add("ShaderNodeNewGeometry")
    own = t.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    own.inputs[1].default_value = (3.0, 5.0, 7.0)
    pick = t.add("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    t.links.new(g.outputs["Random Per Island"], pick.inputs["W"])
    t.link(pick, own.inputs[0], "Color")
    t.link(at, own.inputs[2])
    m = t.add("ShaderNodeMapping")
    m.inputs["Scale"].default_value = (3.0, 26.0, 26.0)
    t.link(own, m.inputs[0])
    n, f = t.noise(m, 1.0, 6, 0.6), t.noise(m, 7.0, 3, 0.6)
    tone = t.mix(M.srgb(dark), M.srgb(hexa), t.ramp(n.outputs[0], 0.30, 0.66))
    tone = t.mix(tone, t.mix((0.80, 0.80, 0.80, 1), (1.14, 1.12, 1.10, 1), g.outputs["Random Per Island"]), 1.0, "MULTIPLY")
    s = t.shader(None, rough)
    t.links.new(tone, s.inputs["Base Color"])
    t.link(t.bump(f.outputs[0], 0.22, 0.0010), s.inputs["Normal"])
    return t.mat


def bronze(name, hexa, green, rough=0.42):
    t = M.Tree(name)
    at = t.place()
    n = t.noise(at, 6, 6, 0.65)
    s = t.shader(None, rough, Metallic=0.6)
    t.links.new(t.mix(M.srgb(hexa), M.srgb(green), t.ramp(n.outputs[0], 0.50, 0.85)), s.inputs["Base Color"])
    t.links.new(t.mix((0.34,) * 3 + (1,), (0.62,) * 3 + (1,), n.outputs[0]), s.inputs["Roughness"])
    return t.mat


def cloth(name, hexa, clear=0.25):
    """Thin cotton that lets some light through."""
    t = M.Tree(name)
    c = M.srgb(hexa)
    a, b, see = t.add("ShaderNodeBsdfDiffuse"), t.add("ShaderNodeBsdfTranslucent"), t.add("ShaderNodeBsdfTransparent")
    a.inputs[0].default_value = b.inputs[0].default_value = c
    m, k = t.add("ShaderNodeMixShader"), t.add("ShaderNodeMixShader")
    m.inputs[0].default_value, k.inputs[0].default_value = 0.42, clear
    t.link(a, m.inputs[1]), t.link(b, m.inputs[2]), t.link(m, k.inputs[1]), t.link(see, k.inputs[2])
    t.link(k, t.out.inputs[0])
    return t.mat


def flame(name, hexa, power):
    t = M.Tree(name)
    e = t.add("ShaderNodeEmission")
    e.inputs[0].default_value, e.inputs[1].default_value = M.srgb(hexa), power
    t.link(e, t.out.inputs[0])
    return t.mat


def palette():
    return dict(
        poros=ashlar.poros("Rhodian poros"),
        base=ashlar.poros("Poros plinth", "a8936f", "86714f", "938668", "c4b593", 0.055, 0.12, smear=0.35),
        joint=M.surface("Lime joint", "white_stucco_02", "cfc1a2", 0.3, 0.3, 0.002, dust=None, rough=0.95),
        cross=M.plaster("Cast stone", "c4ab81", 0.85, 0.6, 0),
        cap=M.stone("Pale coping stone", "ddd2b8", "c6b796", 0.8),
        step=M.marble("White step marble", ("dedad1",), 0.40, keep=0.7),
        kerb=M.stone("Platform kerb", "d6cbb3", "bdb094", 0.85),
        walk=M.surface("Platform cement", "stadium_limestone_gravel_floor", "c0b49b", 0.35, 0.3, 0.002),
        inside=M.plaster("Church plaster", "f0eadc", 0.92, 0.18, 0),
        ceiling=M.plaster("Ceiling plaster", "f1ecdf", 0.92, 0.25, 0),
        rose=M.marble("Rose marble", ("85584c", "b18573", "c69c8b", "d6b5a5", "efe0d3"), 0.17, "dark"),
        cream=M.marble("Cream marble", ("dccfb8",), 0.20, keep=0.8, wear=0.2),
        graniglia=rooms.terrazzo("Altar graniglia", ("d8ccb5", ("eee6d5", "cbbb9d", "e4d9c0", "b7a685", "f4efe2")), chip=0.0042, rough=0.24, wear=0.03, gap=0),
        dark=M.marble("Dark marble", ("5a5250",), 0.14, "dark"),
        tile=M.tiles("Nave tile", "cfc4ae", "b9ab93", 0.25, 0.24, "a59a86"),
        border=M.tiles("Nave border tile", "8a6a58", "8a6a58", 0.25, 0.26, "9a8f7e", plain=True),
        choir=M.tiles("Presbytery tile", "ddd6c6", "8f7a6c", 0.25, 0.22, "a59a86"),
        oak=oak("Waxed oak", "8a5c34", "5a3719"),
        pew=oak("Bench oak", "7d5230", "4f3018", 0.4),
        door=oak("Church door", "6b4526", "41270f", 0.45),
        joinery=M.paint("Pale joinery", "d9d2bf", 0.4),
        leaf=M.paint("House door", "b3a487", 0.42),
        groove=M.paint("House door groove", "5d5341", 0.6),
        blind=M.paint("Blind box", "c8bda2", 0.55),
        iron=M.paint("Wrought iron", "1f2122", 0.48, 0.35),
        strap=M.paint("Iron strap", "45413c", 0.5, 0.35),
        zinc=M.paint("Zinc", "8d8f8b", 0.42, 0.8),
        bronze=bronze("Bell bronze", "85704e", "5f6b58"),
        yoke=M.paint("Yoke", "6e6250", 0.65),
        brass=M.paint("Altar brass", "b8914a", 0.24, 0.95), silver=M.paint("Altar silver", "cfccc4", 0.26, 0.95),
        opal=M.paint("Opal glass", "f3eee0", 0.18),
        wax=M.paint("Candle wax", "f2ead2", 0.5),
        gilt=gilt("Tabernacle door"),
        red=M.cathedral("Ruby glass", "a81912"),
        glow=flame("Sanctuary flame", "ffb060", 14),
        glass=M.glass(),
        yellow=M.cathedral("Pale yellow church glass", "f5ead0"),
        curtain=cloth("House curtain", "f1ece0"),
        roof=M.roofing("Roof screed"),
        floor=M.tiles("House tile", "b8a588", "8c5c48", 0.20, 0.3),
        rope=M.paint("Bell rope", "a08a62", 0.9),
        water=M.water("Holy water"),
    )


def gilt(name):
    """Gilt brass, rubbed bright where a cloth reaches and brown in the hollows."""
    t = M.Tree(name)
    s = t.shader(None, 0.26)
    hollow = t.add("ShaderNodeAmbientOcclusion", samples=8)
    hollow.inputs["Distance"].default_value = 0.012
    old = t.noise(t.place(), 60, 4, 0.6)
    c = t.mix(M.srgb("5d3f1c"), M.srgb("d0a04c"), t.ramp(hollow.outputs["AO"], 0.45, 0.95))
    t.links.new(t.mix(c, M.srgb("b98a3e"), t.ramp(old.outputs[0], 0.45, 0.75)), s.inputs["Base Color"])
    s.inputs["Metallic"].default_value = 1.0
    t.link(t.bump(old.outputs[0], 0.15, 0.0004), s.inputs["Normal"])
    return t.mat


# Stonework ------------------------------------------------------------------

def outward(path):
    """Corner stations of a path and whether each one turns outward."""
    out = {}
    for i in range(1, len(path.parts)):
        a, b = path._local(i - 1, path.parts[i - 1][1])[1], path._local(i, 0.0)[1]
        k = a[0] * b[1] - a[1] * b[0]
        if abs(k) > 0.05:
            out[path.at[i]] = k > 0
    return out


def dress(b, path, courses, mat, seed=1, holes=(), top=0.0, long=(0.42, 0.86), joint=0.006, proud=0.0, quoin=(0.30, 0.62), split=0.05, low=None):
    """Lay regular courses of sawn stone on a wall: quoins turn the outside corners, vertical
    joints break over the course below, and blocks beside an opening return into it.

    holes are (s0, s1, z0, z1, reveal). top is the depth of the last course when it caps
    the wall. low, if given, is (s0, s1, z): no stone below z between those stations."""
    rnd, hand = random.Random(seed), random.Random(seed + 1000)
    turn = outward(path)
    marks = [0.0] + sorted(turn) + [path.length]
    below = []
    for k, (z0, z1) in enumerate(zip(courses, courses[1:])):
        cuts = {0.0, path.length} | {c for c, out in turn.items() if not out}
        here = [h for h in holes if h[2] < z1 - 0.02 and h[3] > z0 + 0.02]
        for h in here:
            cuts |= {h[0], h[1]}
        if low and z1 <= low[2] + 0.02:
            cuts |= {low[0], low[1]}
        fixed = set(cuts)
        for a, c in zip(marks, marks[1:]):
            run = c - a
            lead = quoin[k % 2] * rnd.uniform(0.92, 1.12) if turn.get(a) else 0.0
            tail = quoin[(k + 1) % 2] * rnd.uniform(0.92, 1.12) if turn.get(c) else 0.0
            if top and k == len(courses) - 2:      # a coping quoin is longer than the wall is thick
                lead, tail = (max(q, top + 0.08) if q else q for q in (lead, tail))
            if run - lead - tail < 0.36:
                if (lead or a in cuts) and (tail or c in cuts) and run > 1.0:
                    split_at = run * (0.38 if k % 2 else 0.62)
                    # Leave room for the back of a coping stone to turn the corner.
                    if top and k == len(courses) - 2:
                        split_at = min(max(split_at, lead), run - tail)
                    if 0.20 < split_at < run - 0.20:
                        cuts.add(a + split_at)
                continue
            inner = [x for x in sorted(fixed) if a + 0.01 < x < c - 0.01]
            cuts |= {x for x in (a + lead, c - tail) if not any(abs(x - y) < 0.20 for y in inner)}
            stops = sorted(x for x in cuts if a + lead - 0.01 <= x <= c - tail + 0.01)
            for p, q in zip(stops, stops[1:]):
                x = p
                while q - x > long[1]:
                    for _ in range(14):
                        w = rnd.uniform(*long)
                        if q - x - w > long[0] * 0.8 and all(abs(x + w - y) > 0.11 for y in below):
                            break
                    x += min(w, q - x - 0.28)
                    cuts.add(x)
        line = sorted(cuts)
        below = line
        for s0, s1 in zip(line, line[1:]):
            if s1 - s0 < 0.02 or any(h[0] - 1e-6 <= s0 and s1 <= h[1] + 1e-6 for h in here):
                continue
            if low and z1 <= low[2] + 0.02 and s0 >= low[0] - 1e-6 and s1 <= low[1] + 1e-6:
                continue
            deep = {}
            for h in holes:
                if h in here:
                    if abs(s0 - h[1]) < 1e-6:
                        deep["l"] = h[4]
                    if abs(s1 - h[0]) < 1e-6:
                        deep["r"] = h[4]
                elif s0 < h[1] and s1 > h[0]:
                    if abs(z0 - h[3]) < 0.02:
                        deep["b"] = h[4]
                    if abs(z1 - h[2]) < 0.02:
                        deep["t"] = h[4]
            g = joint / 2
            a = s0 + (0 if "l" in deep else g if s0 > 1e-6 else 0.0018)
            c = s1 - (0 if "r" in deep else g if s1 < path.length - 1e-6 else 0.0018)
            lo, hi = z0 + (g if k and "b" not in deep else 0), z1 - (0 if "t" in deep or (top and k == len(courses) - 2) else g)
            if top and k == len(courses) - 2:
                deep["t"] = top
            jut = proud + rnd.uniform(-0.0014, 0.0014)
            if split and not deep and s1 - s0 < 0.75 and z1 - z0 > 0.36 and rnd.random() < split:
                m = z0 + (z1 - z0) * rnd.choice((0.42, 0.5, 0.58))
                ashlar.block(b, path, a, c, lo, m - g, mat, jut, turn=turn, rnd=hand)
                ashlar.block(b, path, a, c, m + g, hi, mat, jut + 0.0008, turn=turn, rnd=hand)
            else:
                ashlar.block(b, path, a, c, lo, hi, mat, jut, deep=deep, turn=turn, rnd=hand)


def footing(b, path, z0, z1, mat, seed=2, out=0.04, gaps=(), abuts=(False, False)):
    """The plinth: upright slabs that stand a little proud of the wall."""
    rnd, hand = random.Random(seed), random.Random(seed + 1000)
    turn = outward(path)
    cuts = {0.0, path.length} | {c for c, out in turn.items() if not out} | {x for g in gaps for x in g}
    marks = sorted(cuts | set(turn))
    for p, q in zip(marks, marks[1:]):
        # A slab turns each outside corner, so its joints stand away from the arris.
        lo, hi = (p + rnd.uniform(0.28, 0.5) if turn.get(p) else p), (q - rnd.uniform(0.28, 0.5) if turn.get(q) else q)
        if hi - lo < 0.3:
            continue
        cuts |= {lo, hi}
        w = [rnd.uniform(0.7, 1.3) for _ in range(max(1, round((hi - lo) / rnd.uniform(0.55, 0.72))))]
        x = lo
        for k in w[:-1]:
            x += (hi - lo) * k / sum(w)
            cuts.add(x)
    # A projecting plinth meets itself short of the wall's inside corner.
    # Cut at the intersection of the offset faces, leaving the joint behind.
    stop = {}
    for s, outside in turn.items():
        if not outside:
            _, (u, v) = path.frame(s)
            stop[s] = out * max(0, u * u + v * v - 1) ** 0.5 + 0.003
    for end, meets in zip((0.0, path.length), abuts):
        if meets:
            stop[end] = out + 0.003
    line = sorted(cuts)
    for s0, s1 in zip(line, line[1:]):
        if any(g[0] - 1e-6 <= s0 and s1 <= g[1] + 1e-6 for g in gaps):
            continue
        a = s0 + stop.get(s0, 0.0 if s0 == 0 else 0.003)
        c = s1 - stop.get(s1, 0.0 if s1 == path.length else 0.003)
        side = {"t": 0.0, "l": 0.0, "r": 0.0}
        ashlar.block(b, path, a, c, z0, z1, mat, out + rnd.uniform(-0.0012, 0.0012), 0.004, 0.0, deep=side, turn=turn, rnd=hand)
    for g0, g1 in zip([0.0] + [g[1] for g in gaps], [g[0] for g in gaps] + [path.length]):
        b.block(path, g0 + 0.002, g1 - 0.002, z0 + 0.001, z1 - 0.004, out - 0.004, 0.001, "joint")


def backing(b, path, whole, cut, t, face="joint"):
    """The wall itself, a hair behind its facing, plastered on the room side and in the openings."""
    b.panel(path, whole.difference(cut), 0.0 if face != "joint" else -0.003, -t, face, "inside", "inside", "joint", outer=whole)


def twin(s, a, c, y0, y1):
    """A plan box between a and c from the axis, on the side s."""
    x0, x1 = sorted((s * a, s * c))
    return box(x0, y0, x1, y1)


def flat(b, path, shape, d0, d1, mat, edge=None):
    b.panel(path, shape, d0, d1, mat, mat, edge or mat, edge or mat)


# Building parts --------------------------------------------------------------

def church_path():
    """The outer face from the right of the tower round the back to its left."""
    half = [(OUT, VY), (VX, VY), (VX, NY), (NX, NY), (NX, NB), (PX, NB)]
    return Path.poly(half + [(-x, y) for x, y in reversed(half)])


def rear_path():
    return Path(("line", (PX, NB), (PX, PB)), ("line", (PX, PB), (AR, PB)), ("line", (AR, PB), (AR, APSE[1])),
                ("arc", APSE, AR, 0, 180), ("line", (-AR, APSE[1]), (-AR, PB)), ("line", (-AR, PB), (-PX, PB)), ("line", (-PX, PB), (-PX, NB)))


def house_path():
    a0 = degrees(atan2(16.2 - WC[1], -((WR ** 2 - (16.2 - WC[1]) ** 2) ** 0.5))) + 360
    start = (WC[0] + WR * cos(radians(a0)), 16.2)
    end = (WC[0] + WR * cos(radians(337.6)), WC[1] + WR * sin(radians(337.6)))
    return Path(("line", (NX, 16.8), (10.9, 16.8)), ("line", (10.9, 16.8), (10.9, 16.2)), ("line", (10.9, 16.2), start),
                ("arc", WC, WR, a0, 337.6), ("line", end, (26.37, 25.3)), ("line", (26.37, 25.3), (13.24, 30.71)),
                ("line", (13.24, 30.71), (10.03, 22.9)), ("line", (10.03, 22.9), (PX, 22.9)))


def ladder(iron, panes, path, s, z, w, h, d=-0.20, bars=10, open_=None):
    """A tall iron window with horizontal bars. One light may stand open as a hopper."""
    edge = rect(s, z, w + 0.010, h + 0.010).difference(rect(s, z + 0.035, w - 0.07, h - 0.07))
    flat(iron, path, affinity.translate(edge, 0, -0.005), d + 0.022, d - 0.022, "iron")
    pitch = (h - 0.07) / bars
    for k in range(1, bars):
        y = z + 0.035 + pitch * k
        iron.block(path, s - w / 2 + 0.03, s + w / 2 - 0.03, y - 0.011, y + 0.011, d + 0.016, d - 0.016, "iron")
    for k in range(bars):
        y0, y1 = z + 0.035 + pitch * k + (0.004 if k else -0.012), z + 0.035 + pitch * (k + 1) - 0.004
        a, c = s - w / 2 + 0.036, s + w / 2 - 0.036
        lean = 0.17 if k == open_ else 0.0
        if lean:
            for x in (a, c):
                iron.tube([path.map(x, y0, d), path.map(x, y1 - 0.01, d - lean)], 0.008, "iron", 6)
            iron.tube([path.map(a, y1 - 0.01, d - lean), path.map(c, y1 - 0.01, d - lean)], 0.008, "iron", 6)
        panes.face([path.map(a, y0, d), path.map(c, y0, d), path.map(c, y1, d - lean), path.map(a, y1, d - lean)], "yellow")


def bell(b, iron, x, y, lip, radius, crown, beam0, beam1, top, lever):
    """A bronze bell on its counterweighted yoke, with bearings, ringing lever and rope."""
    h = crown - lip
    shape = [(0.90, 0.0), (1.0, 0.0), (0.985, 0.045), (0.90, 0.13), (0.89, 0.15), (0.86, 0.16), (0.755, 0.30), (0.68, 0.46), (0.635, 0.62), (0.625, 0.64),
             (0.625, 0.665), (0.61, 0.68), (0.59, 0.80), (0.575, 0.82), (0.575, 0.845), (0.545, 0.86), (0.50, 0.92), (0.40, 0.965), (0.22, 0.99), (0.0, 1.0)]
    b.turned(x, y, [(r * radius, lip + z * h) for r, z in shape], "bronze", 56)
    inner = [(0.90, 0.0), (0.84, 0.10), (0.70, 0.28), (0.60, 0.50), (0.55, 0.78), (0.40, 0.90), (0.0, 0.93)]
    b.turned(x, y, [(r * radius, lip + z * h) for r, z in reversed(inner)], "bronze", 56)
    b.tube([(x, y, lip + 0.9 * h), (x, y, lip + 0.06 * h)], 0.018, "strap", 8)
    b.turned(x, y, [(0.018, lip + 0.16), (0.05, lip + 0.10), (0.062, lip + 0.045), (0.045, lip - 0.015), (0.022, lip - 0.045), (0.018, lip - 0.09), (0, lip - 0.09)], "strap", 20)
    for k in range(4):
        w = pi / 4 + k * pi / 2
        b.tube([(x + 0.10 * cos(w), y + 0.10 * sin(w), crown - 0.01), (x + 0.115 * cos(w), y + 0.115 * sin(w), (crown + beam0) / 2), (x + 0.07 * cos(w), y + 0.07 * sin(w), beam0 + 0.01)], 0.022, "bronze", 8)
    face = Path.poly([(-0.62, y), (0.62, y)])
    m, rise = 0.62, top - beam1
    hump = Polygon([(m - 0.60, beam0 + 0.03), (m - 0.38, beam0 + 0.03), (m - 0.33, beam0), (m + 0.33, beam0), (m + 0.38, beam0 + 0.03), (m + 0.60, beam0 + 0.03),
                    (m + 0.60, beam1 - 0.03), (m + 0.44, beam1 - 0.03), (m + 0.42, beam1), (m + 0.33, beam1 + 0.02), (m + 0.27, beam1 + rise * 0.45),
                    (m + 0.20, beam1 + rise * 0.50), (m + 0.15, top - 0.03), (m + 0.11, top), (m - 0.11, top), (m - 0.15, top - 0.03), (m - 0.20, beam1 + rise * 0.50),
                    (m - 0.27, beam1 + rise * 0.45), (m - 0.33, beam1 + 0.02), (m - 0.42, beam1), (m - 0.44, beam1 - 0.03), (m - 0.60, beam1 - 0.03)])
    iron.panel(face, hump, 0.085, -0.085, "yoke", "yoke", "yoke", "yoke")
    for q in (-0.17, -0.06, 0.06, 0.17):
        reach = beam1 + rise * (0.92 if abs(q) < 0.1 else 0.48)
        for d in (0.089, -0.089):
            iron.tube([face.map(m + q, beam0 - 0.03, d), face.map(m + q * 0.7, reach, d)], 0.009, "strap", 6)
        iron.tube([face.map(m + q, beam0 - 0.03, 0.089), face.map(m + q, beam0 - 0.03, -0.089)], 0.009, "strap", 6)
    for q in (-0.47, 0.47):
        iron.block(face, m + q - 0.025, m + q + 0.025, beam0 + 0.022, beam1 - 0.022, 0.092, -0.092, "strap")
    axle = (beam0 + beam1) / 2 - 0.02
    for q in (-0.12, -0.04, 0.04, 0.12):
        iron.tube([(x + q, y, top - 0.05), (x + q, y, top + 0.035)], 0.010, "strap", 8)
    for side in (-1, 1):
        # The axle turns in a bearing on an iron bracket that stands out from the pier.
        iron.tube([(side * 0.55, y, axle), (side * 0.75, y, axle)], 0.026, "strap", 12)
        iron.slab(twin(side, 0.655, 0.735, y - 0.055, y + 0.055), axle - 0.05, axle + 0.045, "strap")
        for q in (-0.06, 0.06):
            iron.tube([(side * 0.64, y + q, axle - 0.066), (side * (IN + 0.02), y + q, axle - 0.066)], 0.018, "strap", 6)
            iron.tube([(side * 0.68, y + q, axle - 0.08), (side * (IN + 0.02), y + q, axle - 0.40)], 0.016, "strap", 6)
        iron.slab(twin(side, IN - 0.012, IN + 0.002, y - 0.10, y + 0.10), axle - 0.47, axle + 0.01, "strap")
    x1 = lever * 0.50
    arm = [(x1, y - 0.13, beam0 + 0.05), (x1, y - 0.135, beam0 - 0.30), (x1 + lever * 0.05, y - 0.15, beam0 - 0.50), (x1 + lever * 0.13, y - 0.15, beam0 - 0.60)]
    iron.tube(arm[:3], 0.030, "strap", 8)
    iron.tube(arm[2:], 0.022, "strap", 8)
    iron.cube(x1 - 0.04, y - 0.15, beam0 + 0.04, x1 + 0.04, y - 0.086, beam0 + 0.14, "strap")
    drop = arm[-1]
    iron.tube([drop, (drop[0] + lever * 0.03, y - 0.10, (drop[2] + NAVE) / 2), (drop[0] + lever * 0.02, y - 0.05, NAVE + 0.55), (drop[0] - lever * 0.05, y + 0.16, NAVE + 0.02)], 0.011, "rope", 6)


def tower(stones, core, trim, iron, bells):
    c = 0.003
    for side in (-1, 1):
        a, b = sorted((side * IN, side * OUT))
        core.slab(box(a + c, c, b - c, DEEP - c), PLAT - 0.05, HEAD, "joint")
        # Start at a back corner, so that the only straight joint faces the roof.
        pts = [(a, DEEP), (a, 0), (b, 0), (b, DEEP)] if side < 0 else [(b, DEEP), (a, DEEP), (a, 0), (b, 0)]
        path = Path.poly(pts + [pts[0]])
        dress(stones, path, [z for z in COURSES if z <= HEAD + 0.001], "poros", 10 + side, quoin=(0.30, 0.66), split=0.02, joint=0.005)
        foot = Path.poly([(a, DEEP), (a, 0), (b, 0), (b, VY)] if side > 0 else [(a, VY), (a, 0), (b, 0), (b, DEEP)])
        footing(stones, foot, -0.10, PLINTH, "base", 20 + side)
    ringed = Path.poly([(0, DEEP), (-OUT, DEEP), (-OUT, 0), (OUT, 0), (OUT, DEEP), (0, DEEP)])
    core.slab(box(-OUT + c, c, OUT - c, DEEP - c), HEAD + c, TOWER - 0.006, "joint")
    dress(stones, ringed, [HEAD, 16.10, TOWER], "poros", 31, top=0.30, split=0, joint=0.005)
    # Soffit stones and the roof of the tower.
    for k in range(5):
        y0, y1 = 0.25 + (DEEP - 0.5) * k / 5, 0.25 + (DEEP - 0.5) * (k + 1) / 5
        stones.slab(box(-IN + 0.004, y0 + 0.003, IN - 0.004, y1 - 0.003), HEAD - 0.004, HEAD + 0.05, "poros")
    stones.slab(box(-IN + 0.004, 0.004, IN - 0.004, 0.247), HEAD - 0.002, HEAD + 0.05, "poros")
    stones.slab(box(-IN + 0.004, DEEP - 0.247, IN - 0.004, DEEP - 0.004), HEAD - 0.002, HEAD + 0.05, "poros")
    trim.slab(box(-OUT + 0.29, 0.29, OUT - 0.29, DEEP - 0.29), TOWER - 0.02, TOWER - 0.002, "roof")
    # The cross stands close to the front edge. Its two visible shoulders are
    # read on the front print. The bells hang further back in the opening.
    cross_y = 0.44
    for half, z0, z1 in ((0.22, TOWER - 0.01, 16.57), (0.16, 16.569, 16.74)):
        trim.cube(-half, cross_y - half, z0, half, cross_y + half, z1, "cross")
    trim.slab(box(-0.06, cross_y - 0.06, 0.06, cross_y + 0.06), 16.739, 19.15, "cross")
    for s in (-1, 1):
        trim.slab(twin(s, 0.059, 0.74, cross_y - 0.0585, cross_y + 0.0585), 18.52, 18.64, "cross")
    y = 1.45
    bell(bells, iron, 0, y, 14.23, 0.46, 14.85, 15.02, 15.27, 15.55, -1)
    bell(bells, iron, 0, y, 12.08, 0.40, 12.77, 12.90, 13.10, 13.35, 1)
    bell(bells, iron, 0, y, 10.20, 0.36, 10.83, 10.92, 11.08, 11.34, -1)
    # Recess wall between the piers, over the porch.
    wall = Path.poly([(-IN, VY), (IN, VY)])
    core.panel(wall, box(0, SOFFIT + 0.004, 2 * IN, NAVE - 0.006), -c, -0.45, "joint", "inside", "joint", "joint")
    dress(stones, wall, [z for z in COURSES if SOFFIT - 0.001 <= z <= NAVE + 0.001], "poros", 33, top=0.47, long=(0.38, 0.86), holes=[(-1, 9, 0, SOFFIT, 0.10)])
    for k in range(3):
        y0, y1 = VY + 0.105 + 0.458 * k, VY + 0.10 + 0.458 * (k + 1)
        stones.slab(box(-IN + 0.003, y0, IN - 0.003, y1), SOFFIT + 0.001, SOFFIT + 0.06, "poros")


def shell(stones, core, iron, panes, trim, floors):
    """Walls, facing, windows and roofs of the church."""
    main = church_path()
    back0, back1 = main.at[5], main.at[6]
    side = main.at[3]
    c = 0.003
    right = [side + y - NY for y in WINDOWS]
    left = [main.length - (side + y - NY) for y in WINDOWS]
    w, sill, head = 0.80, 3.03, 6.55
    holes = [(s - w / 2, s + w / 2, sill, head, 0.20) for s in right + left]
    sacristy = arch(side + 18.60 - NY, FLOOR - 0.01, 0.90, 1.75)
    body = box(0, -0.05, main.length, NAVE - 0.006).difference(box(back0 + 0.001, -1, back1 - 0.001, REAR - 0.30))
    cut = unary_union([box(h[0] - 0.006, h[2] - 0.006, h[1] + 0.006, h[3] + 0.006) for h in holes] + [sacristy])
    backing(core, main, body, cut, 0.48)
    dress(stones, main, [z for z in COURSES if z <= NAVE + 0.001], "poros", 41, holes=holes, top=0.49, low=(back0, back1, REAR))
    footing(stones, main, -0.10, PLINTH, "base", 42, gaps=[(back0, back1)], abuts=(True, True))
    for q in (-1, 1):                    # coping stones in the two re-entrant corners
        stones.slab(twin(q, VX - 0.487, VX - 0.003, NY + 0.003, NY + 0.487), NAVE - 0.02, NAVE, "poros")
    for i, s in enumerate(right + left):
        ladder(iron, panes, main, s, sill, w, head - sill, open_={0: 7, 4: 7, 5: 7}.get(i))
        trim.profile(main, [(-0.225, sill - 0.004), (-0.475, sill - 0.004), (-0.475, sill + 0.004), (-0.225, sill + 0.05)][::-1], "inside", s - w / 2 - 0.004, s + w / 2 + 0.004)
    rear = rear_path()
    mid = rear.length / 2
    off = AR * radians(41)
    slits = [(mid + k * off - 0.375, mid + k * off + 0.375, sill, head, 0.20) for k in (-1, 1)]
    side_door = arch(1.22, CHOIR - 0.01, 1.20, 2.00)
    cut = unary_union([box(h[0] - 0.006, h[2] - 0.006, h[1] + 0.006, h[3] + 0.006) for h in slits] + [side_door])
    backing(core, rear, box(0, -0.05, rear.length, REAR - 0.006), cut, 0.48)
    dress(stones, rear, [z for z in COURSES if z <= REAR + 0.001], "poros", 43, holes=slits, top=0.49, long=(0.40, 0.78))
    footing(stones, rear, -0.10, PLINTH, "base", 44, abuts=(True, True))
    for h in slits:                       # flat ironwork set in the round wall
        chord = Path.poly([rear.map(h[0], 0).to_2d(), rear.map(h[1], 0).to_2d()])
        ladder(iron, panes, chord, chord.length / 2, sill, chord.length, head - sill, -0.185)
    # Roof decks behind the parapets.
    nave = box(-NX + 0.485, NY + 0.485, NX - 0.485, NB - 0.485)
    fore = box(-VX + 0.485, DEEP + 0.004, VX - 0.485, NY + 0.4849)
    sides = unary_union([box(OUT + 0.005, VY + 0.485, VX - 0.485, DEEP + 0.0039), box(-VX + 0.485, VY + 0.485, -OUT - 0.005, DEEP + 0.0039)])
    floors.slab(unary_union([nave, fore, sides]), 8.72, 8.95, "roof")
    floors.slab(box(-IN, VY + 0.4501, IN, DEEP + 0.0039), 8.72, 8.95, "roof")
    choir = unary_union([box(-PX + 0.485, NB + 0.002, PX - 0.485, PB - 0.485), box(-AR + 0.485, PB - 0.4851, AR - 0.485, APSE[1] + 0.001), Point(APSE).buffer(AR - 0.485, 48).intersection(box(-9, APSE[1], 9, 99))])
    floors.slab(choir, 7.95, 8.22, "roof")
    # No downpipes: the foundation sheet draws the drains inside the walls, and the photograph shows none.


def platform(stones, floors):
    """The paved platform, its long kerbstones and the five marble steps."""
    top = [(-6.7, -2.2), (5.2, -2.2), (5.2, NY + 0.05), (-6.7, NY + 0.05)]
    whole = unary_union([Polygon(top), box(-6.7, NY, -NX + 0.05, PB + 1.2), box(-6.7, NB, -PX + 0.05, PB + 1.2)])
    solid = unary_union([box(-VX - 0.04, VY - 0.04, VX + 0.04, 30), box(-NX - 0.04, NY - 0.04, NX + 0.04, NB + 0.04), box(-OUT - 0.04, -0.04, -IN + 0.04, 3), box(IN - 0.04, -0.04, OUT + 0.04, 3)])
    kerb = Polygon([(-6.7, PB + 1.2), (-6.7, -2.2), (5.2, -2.2), (5.2, NY), (4.88, NY), (4.88, -1.88), (-6.38, -1.88), (-6.38, PB + 1.2)])
    field = whole.difference(kerb).difference(solid)
    floors.slab(field, -0.05, PLAT, "walk")
    rnd = random.Random(5)
    for a, b in (((-6.7, 24.1), (-6.7, -1.88)), ((-6.7, -2.2), (4.88, -2.2)), ((5.2, -2.2), (5.2, NY - 0.045))):
        run, s = hypot(b[0] - a[0], b[1] - a[1]), 0.0
        u = ((b[0] - a[0]) / run, (b[1] - a[1]) / run)
        while s < run - 0.01:
            n = rnd.uniform(1.0, 1.7)
            if run - s - n < 0.7:
                n = run - s
            p, q = s + 0.0025, s + n - 0.0025
            left = (-u[1], u[0])
            quad = [(a[0] + u[0] * p, a[1] + u[1] * p), (a[0] + u[0] * q, a[1] + u[1] * q)]
            quad += [(x + left[0] * 0.32, y + left[1] * 0.32) for x, y in reversed(quad)]
            stones.slab(Polygon(quad), -0.10, PLAT + 0.006 + rnd.uniform(-0.001, 0.001), "kerb")
            s += n
    flight = [(-0.35, 0.20, -1.25, 1.17, 0.30), (0.20, 0.56, -IN + 0.002, IN - 0.002, 0.45), (0.56, 0.92, -IN + 0.002, IN - 0.002, 0.60), (0.92, DEEP - 0.30, -IN + 0.002, IN - 0.002, 0.75)]
    for y0, y1, x0, x1, z in flight:
        stones.slab(box(x0, y0, x1, y1 + 0.03), z - 0.15 + 0.0005, z, "step")
    stones.slab(box(-IN + 0.002, DEEP - 0.27, IN - 0.002, DEEP + 0.001), 0.7505, FLOOR - 0.002, "step")


def porch(stones, core, wood, iron, brass):
    """The door wall and the two oak leaves, which stand open as in the period photograph."""
    wall = Path.poly([(-IN, DEEP), (IN, DEEP)])
    w, h = 1.47, 3.00
    hole = (IN - w / 2, IN + w / 2, 0, FLOOR + h, 0.16)
    backing(core, wall, box(0, 0.3, 2 * IN, SOFFIT + 0.06), box(hole[0] - 0.006, 0, hole[1] + 0.006, hole[3] + 0.006), NY + 0.46 - DEEP)
    dress(stones, wall, [FLOOR - 0.004, 1.38, 1.84, 2.24, 2.64, 3.03, 3.48, FLOOR + h, SOFFIT], "poros", 51, holes=[hole], long=(0.3, 1.1), split=0)
    # Oak lining and frame behind the stone reveal.
    y = DEEP + 0.16
    frame = Path.poly([(-w / 2 - 0.004, y), (w / 2 + 0.004, y)])
    ring_ = box(0, FLOOR + 0.002, w + 0.008, FLOOR + h + 0.004).difference(box(0.055, 0, w - 0.047, FLOOR + h - 0.055))
    flat(wood, frame, ring_, 0.0, -0.10, "door")
    for side in (-1, 1):
        x = side * (w / 2 - 0.055)
        hinge, reach = (x, y + 0.105), w / 2 - 0.058
        turn = radians(90 + side * -4)
        tip = (hinge[0] + cos(turn) * reach, hinge[1] + sin(turn) * reach)
        p = Path.poly([tip, hinge] if side > 0 else [hinge, tip])
        leaf(wood, p, reach, FLOOR + 0.008, h - 0.07)
        for z in (1.25, 2.4, 3.55):
            iron.tube([(hinge[0], hinge[1], z - 0.07), (hinge[0], hinge[1], z + 0.07)], 0.012, "iron", 8)
        s = 0.07 if side > 0 else reach - 0.07
        for d in (0.028, -0.072):
            brass.tube([p.map(s, 1.90, d), p.map(s, 1.92, d * 1.6 + (0.03 if d > 0 else -0.01)), p.map(s, 2.18, d * 1.6 + (0.03 if d > 0 else -0.01)), p.map(s, 2.20, d)], 0.010, "brass", 8)


def leaf(b, path, w, z, h, rows=8, mat="door"):
    """A framed leaf: a kick panel 0.60 high under a ladder of long panels, as on the section."""
    stile, rail, kick = 0.10, 0.065, 0.60
    pane = [box(stile, z + 0.12, w - stile, z + kick - 0.02)]
    pitch = (h - kick - 0.06) / rows
    pane += [box(stile, z + kick + 0.03 + pitch * k, w - stile, z + kick + 0.03 + pitch * (k + 1) - rail) for k in range(rows)]
    holes = unary_union(pane)
    flat(b, path, box(0.002, z, w - 0.002, z + h).difference(holes), 0.0, -0.048, mat)
    for q in pane:
        x0, z0, x1, z1 = q.bounds
        flat(b, path, box(x0 + 0.001, z0 + 0.001, x1 - 0.001, z1 - 0.001), -0.016, -0.032, mat)
        flat(b, path, box(x0 + 0.03, z0 + 0.03, x1 - 0.03, z1 - 0.03), -0.006, -0.042, mat)


def bossed(b, path, s, z, w, h, d):
    """The priest's door: rows of hanging loops cut into each leaf, read from the photograph."""
    flat(b, path, rect(s, z, w, h), d, d - 0.045, "leaf")
    n = 4
    foot, step = z + 0.34, (h - 0.42) / n
    for k in range(n):
        y1 = foot + step * (k + 1) - 0.06
        y0 = y1 - 0.30
        for side in (-1, 1):
            for q in (-1, 1):
                x = s + side * w * 0.25 + q * 0.088
                loop = [(x - 0.062, y1), (x - 0.050, y1 - 0.02), (x - 0.045, y0 + 0.06)] + [(x + 0.045 * -cos(pi * t / 8), y0 + 0.05 - 0.05 * sin(pi * t / 8)) for t in range(1, 8)] + [(x + 0.045, y0 + 0.06), (x + 0.050, y1 - 0.02), (x + 0.062, y1)]
                b.tube([path.map(u, v, d + 0.004) for u, v in loop], 0.013, "groove", 8)
            b.block(path, s + side * w * 0.25 - 0.165, s + side * w * 0.25 + 0.165, y1 + 0.005, y1 + 0.028, d + 0.016, d - 0.01, "leaf")
    for side in (-1, 1):
        b.block(path, s + side * w * 0.25 - w * 0.235, s + side * w * 0.25 + w * 0.235, z + 0.02, z + 0.20, d + 0.012, d - 0.01, "leaf")
    b.block(path, s - 0.022, s + 0.022, z, z + h, d + 0.018, d - 0.01, "leaf")


def sash(wood, panes, path, s, z, w, h, d=-0.17, rows=3, ajar=0, face="joinery"):
    """A two-leaf casement in its frame, each leaf with one row of bars. ajar opens one leaf inwards."""
    f, st = 0.05, 0.048
    flat(wood, path, rect(s, z, w + 0.008, h + 0.004).difference(rect(s, z + f, w - 2 * f, h - 2 * f)), d + 0.03, d - 0.035, face)
    each = (w - 2 * f) / 2
    for k in (0, 1):
        a = s - w / 2 + f + k * each
        if ajar and k == (ajar > 0):
            hinge = path.map(a if k == 0 else a + each, 0, d - 0.01)
            free = path.map(a + each if k == 0 else a, 0, d - 0.01)
            base = atan2(free.y - hinge.y, free.x - hinge.x)
            t = base + radians(62 if k == 0 else -62)
            tip = (hinge.x + each * cos(t), hinge.y + each * sin(t))
            p = Path.poly([hinge.to_2d(), tip] if k == 0 else [tip, hinge.to_2d()])
            q, x0 = p, 0.0
            dd = 0.0
        else:
            q, x0, dd = path, a, d
        outer = box(x0 + 0.0025, z + f + 0.003, x0 + each - 0.0025, z + h - f - 0.003)
        light = outer.buffer(-st, join_style=2)
        bars = [box(x0, z + f + st + (h - 2 * f - 2 * st) * i / rows - 0.012, x0 + each, z + f + st + (h - 2 * f - 2 * st) * i / rows + 0.012) for i in range(1, rows)]
        flat(wood, q, outer.difference(light.difference(unary_union(bars))), dd + 0.018, dd - 0.024, face)
        x, y, x1, y1 = light.bounds
        panes.face([q.map(x - 0.004, y - 0.004, dd), q.map(x1 + 0.004, y - 0.004, dd), q.map(x1 + 0.004, y1 + 0.004, dd), q.map(x - 0.004, y1 + 0.004, dd)], "glass")


def curtain(b, path, s0, s1, z0, z1, d, seed=1, folds=9):
    rnd = random.Random(seed)
    n = folds * 8
    wave = [(s0 + (s1 - s0) * k / n, d + 0.022 * sin(2 * pi * folds * k / n + rnd.uniform(-0.3, 0.3)) + rnd.uniform(-0.002, 0.002)) for k in range(n + 1)]
    rows = 4
    for (a, da), (c, dc) in zip(wave, wave[1:]):
        for j in range(rows):
            lo, hi = z0 + (z1 - z0) * j / rows, z0 + (z1 - z0) * (j + 1) / rows
            k0, k1 = 1.15 - 0.5 * j / rows, 1.15 - 0.5 * (j + 1) / rows
            b.face([path.map(a, lo, d + (da - d) * k0), path.map(c, lo, d + (dc - d) * k0), path.map(c, hi, d + (dc - d) * k1), path.map(a, hi, d + (da - d) * k1)], "curtain")
    b.tube([path.map(s0 - 0.03, z1 + 0.01, d), path.map(s1 + 0.03, z1 + 0.01, d)], 0.008, "brass", 8)


def house(stones, core, wood, panes, iron, trim, floors, inner):
    """The priest's house: link with the door, block with two windows, round wing and the long rear."""
    path = house_path()
    at = path.at
    sill, head, floor = 1.84, 3.48, 0.81
    front = lambda x: at[2] + x - 10.9
    # Right jamb and transom centre on the front print. Left jamb behind the nave.
    door = (9.52 - NX, 10.72 - NX, floor, 3.48, 0.24)
    side, back, link = at[4], at[5], at[7]
    openings = [(front(13.355), 0.98, 0.28, 0), (front(16.40), 0.98, 0.40, 0)]
    # Two dark openings on the bend in O0616. Distances along the arc are tentative.
    openings += [(at[3] + 0.90, 0.95, 0.30, 0), (at[3] + 2.43, 0.95, 0.0, 1)]
    openings += [(side + q, 1.0, r, 0) for q, r in ((3.2, 0.0), (6.4, 0.5))]
    openings += [(back + q, 1.05, r, j) for q, r, j in ((3.55, 0.3, 0), (6.35, 0.0, -1), (7.80, 0.7, 0), (10.75, 0.3, 0))]
    openings += [(link + 0.95, 0.95, 0.0, 0)]
    # High light beside the door on the same exposure. The sill follows a bed
    # joint. Its two leaves are inferred. The front photograph cannot see it.
    high = (6.50 - NX, 8.35 - NX, 2.64, head, 0.16)
    holes = [(s - w / 2, s + w / 2, sill, head, 0.16) for s, w, _, _ in openings] + [door, high]
    cut = unary_union([box(h[0] - 0.006, h[2] - 0.006, h[1] + 0.006, h[3] + 0.006) for h in holes])
    backing(core, path, box(0, -0.05, path.length, 5.11 - 0.006), cut, 0.40)
    dress(stones, path, HOUSE, "poros", 61, holes=holes, long=(0.45, 0.95), split=0.03)
    footing(stones, path, -0.10, PLINTH, "base", 62, gaps=[(door[0], door[1])], abuts=(True, True))
    trim.profile(path, [(-0.42, 5.112), (0.055, 5.112), (0.055, 5.32), (0.045, 5.33), (-0.42, 5.345)], "cap")
    trim.profile(path, [(0.030, 5.100), (0.050, 5.100), (0.050, 5.1115), (0.030, 5.1115)], "cap")
    sash(wood, panes, path, (high[0] + high[1]) / 2, high[2], high[1] - high[0], head - high[2], rows=1)
    trim.block(path, high[0] - 0.03, high[1] + 0.03, high[2] - 0.05, high[2] - 0.002, 0.035, -0.405, "cap")
    for i, (s, w, drop, ajar) in enumerate(openings):
        sash(wood, panes, path, s, sill, w, head - sill - 0.10, ajar=ajar)
        wood.block(path, s - w / 2 + 0.003, s + w / 2 - 0.003, head - 0.10, head - 0.002, -0.125, -0.20, "blind")
        for k in range(int(drop / 0.04)):
            top = head - 0.10 - 0.04 * k
            wood.block(path, s - w / 2 + 0.006, s + w / 2 - 0.006, top - 0.037, top - 0.001, -0.108, -0.120, "blind")
        trim.profile(path, [(-0.21, sill - 0.05), (0.035, sill - 0.05), (0.035, sill - 0.015), (-0.21, sill + 0.012)], "cap", s - w / 2 - 0.03, s + w / 2 + 0.03)
        trim.block(path, s - w / 2 - 0.02, s + w / 2 + 0.02, sill - 0.03, sill - 0.002, -0.405, -0.46, "oak")
        gap = 0.20 if ajar else 0.02
        # Keep the other curtains as drawn before the third opening on the bend went.
        seed = 7 * (i if i < 4 else i + 1)
        for k, (a, c) in enumerate(((s - w / 2 + 0.02, s - gap), (s + gap, s + w / 2 - 0.02))):
            curtain(inner, path, a, c, sill + 0.06, head - 0.14, -0.46 if ajar else -0.245, seed + k, 6)
    # The door in the link, under a transom of two lights, with marble steps.
    s, w = (door[0] + door[1]) / 2, door[1] - door[0]
    flat(wood, path, rect(s, floor, w + 0.008, head - floor + 0.004).difference(rect(s, floor - 1, w - 0.09, 1 + 2.32)).difference(rect(s - w / 4, floor + 2.39, w / 2 - 0.09, 0.235)).difference(rect(s + w / 4, floor + 2.39, w / 2 - 0.09, 0.235)), -0.19, -0.26, "leaf")
    bossed(wood, path, s, floor + 0.008, w - 0.094, 2.308, -0.205)
    for q in (-1, 1):
        x = s + q * w / 4
        panes.face([path.map(x - w / 4 + 0.04, floor + 2.385, -0.225), path.map(x + w / 4 - 0.04, floor + 2.385, -0.225), path.map(x + w / 4 - 0.04, floor + 2.63, -0.225), path.map(x - w / 4 + 0.04, floor + 2.63, -0.225)], "glass")
    iron.turned(*path.map(s + 0.10, 0, -0.175).to_2d(), [(0, 1.835), (0.024, 1.84), (0.030, 1.86), (0.024, 1.88), (0, 1.885)], "brass", 16)
    iron.tube([path.map(s + 0.10, 1.86, -0.205), path.map(s + 0.10, 1.86, -0.17)], 0.010, "brass", 8)
    iron.block(path, s + 0.075, s + 0.125, 1.62, 1.72, -0.198, -0.206, "brass")
    x0, x1 = NX + door[0], NX + door[1]
    # Bond each tread back to the wall. The bottom two rises differ by 20 mm.
    levels = (floor, 0.64, 0.47, 0.32, PLAT)
    for k, (z, bottom) in enumerate(zip(levels, levels[1:])):
        stones.slab(box(x0 - 0.02 - 0.32 * k, 16.75 - 0.32 * (k + 1), 10.855, 16.75), bottom, z, "step")
    stones.slab(box(x0 + 0.002, 16.8 - 0.052, x1 - 0.002, 17.202), floor - 0.1, floor - 0.002, "step")
    # The short bracket beside the door shows in the photograph. What it carried is not known.
    trim.cube(10.55, 16.215, 4.07, 10.905, 16.285, 4.13, "cap")
    # Narrow pavement along the foot of the front.
    strip = Polygon([(10.9, 15.45), (17.2, 15.45), (17.6, 16.3), (10.9, 16.3)]).union(box(x0 - 1.3, 15.40, 10.92, 16.8)).difference(box(10.86, 16.155, 40, 40))
    floors.slab(strip, -0.05, PLAT, "walk")
    # Floor, ceiling and the inner walls of the foundation plan.
    outline = Polygon([path.map(x, 0, -0.395).to_2d() for x in path.cuts(step=6)]).buffer(0).difference(unary_union([box(-9, 0, NX - 0.002, NB - 0.002), box(-9, 20, PX - 0.002, 30)]))
    floors.slab(outline, 0.35, floor, "floor")
    floors.slab(outline, 4.62, 4.95, "roof", under="ceiling")
    n, r = (0.381, 0.9245), (0.9245, -0.381)
    corner = (13.24, 30.71)
    spot = lambda a, d: (corner[0] + r[0] * a - n[0] * d, corner[1] + r[1] * a - n[1] * d)
    for a, c in ((spot(0.45, 4.35), spot(13.8, 4.35)), (spot(0.45, 5.75), spot(13.8, 5.75)), (spot(4.7, 0.42), spot(4.7, 4.28)), (spot(9.1, 0.42), spot(9.1, 4.28)), (spot(9.1, 5.82), spot(9.1, 9.0))):
        q = Path.poly([a, c])
        m = q.length / 2
        inner.panel(q, box(0, floor, q.length, 4.62).difference(rect(m * (0.6 if q.length > 6 else 1), floor - 1, 0.9, 3.1)), 0.05, -0.05, "inside", "inside", "inside", "inside")
    for a, d in ((2.4, 2.3), (6.9, 2.3), (11.4, 2.3), (11.4, 9.0)):
        x, y = spot(a, d)
        pendant(inner, x, y, 4.62, 0.9, 0.15)
    pendant(inner, 14.2, 18.6, 4.62, 0.9, 0.15)


def pendant(b, x, y, z, drop, r=0.17):
    b.turned(x, y, [(0, z), (0.055, z - 0.005), (0.05, z - 0.03), (0.012, z - 0.05), (0.010, z - drop + 0.05), (0.05, z - drop + 0.04), (0.062, z - drop - 0.01), (0, z - drop - 0.01)][::-1], "brass", 20)
    b.turned(x, y, [(0.058, z - drop - 0.012)] + [(r * sin(pi * k / 14), z - drop - r * 0.9 + r * 0.92 * cos(pi * k / 14)) for k in range(2, 15)], "opal", 32)


# Interior -------------------------------------------------------------------

def nave(core, trim, inner, floors, wood, iron, stones):
    """Plain plastered nave, coffered ceiling, chancel opening, gallery and the wall with the door."""
    x, y0, y1 = NX - 0.48, NY + 0.48, NB - 0.48
    # Entrance wall: door with its panel, two side openings 1.70 by 3.00, gallery opening 7.40 by 2.00.
    wall = Path.poly([(VX - 0.48, y0), (-VX + 0.48, y0)])
    m = wall.length / 2
    holes = [rect(m, FLOOR - 1, 1.62, 4.02)] + [rect(m + k * 2.925, FLOOR - 1, 1.70, 4.0) for k in (-1, 1)]
    gallery = rect(m, FLOOR + 4.62, 7.40, 2.0)
    core.panel(wall, box(0, 0.3, wall.length, 8.72).difference(unary_union(holes + [gallery])), 0.0, -0.48, "inside", "inside", "inside", "inside")
    band = rect(m, FLOOR, 3.70, 3.38).difference(rect(m, FLOOR - 1, 1.62, 4.02))
    flat(inner, wall, band.difference(rect(m, FLOOR - 1, 3.46, 4.26)), 0.030, 0.001, "rose")
    flat(inner, wall, band.intersection(rect(m, FLOOR - 1, 3.455, 4.255)), 0.014, 0.001, "cream")
    trim.block(wall, m - 3.70, m + 3.70, FLOOR + 4.57, FLOOR + 4.62 - 0.001, 0.05, -0.50, "cream")
    # Vestibule rooms: baptistery on the left, a second chamber on the right, gallery above.
    for s in (-1, 1):
        a, c = sorted((s * (OUT + 0.06), s * (VX - 0.47)))
        inner.slab(twin(s, OUT + 0.004, OUT + 0.06, VY + 0.47, NY + 0.02), 0.4, SOFFIT + 0.4, "inside")
        floors.slab(box(a, VY + 0.47, c, NY + 0.48), 0.4, FLOOR - 0.003, "tile")
        inner.slab(box(a, VY + 0.47, c, NY + 0.02), 4.60, 4.75, "ceiling")
    inner.slab(box(-VX + 0.48, VY + 0.47, VX - 0.48, NY + 0.02).difference(box(-OUT - 0.07, 0, OUT + 0.07, DEEP + 0.01)), FLOOR + 4.40, FLOOR + 4.60, "oak")
    inner.slab(box(-OUT - 0.055, VY + 0.47, OUT + 0.055, DEEP + 0.06).difference(box(-OUT, 0, OUT, DEEP + 0.004)), FLOOR + 3.6, 8.72, "inside")
    # Floor: square cement tiles inside a darker border.
    room = box(-x, y0, x, y1)
    inlay = box(-x + 0.5, y0 + 0.5, x - 0.5, y1 - 0.75)
    steps = box(-2.55, 19.95, 2.55, 21)
    # One slab with two finishes. A wall down the inlay seam would be internal.
    slab = room.difference(steps)
    for patch, finish in ((slab.difference(inlay), "border"), (inlay, "tile")):
        for tri in triangles(patch):
            floors.face([(a, b, FLOOR) for a, b in tri], finish)
    for tri in triangles(slab):
        floors.face([(a, b, 0.4) for a, b in reversed(tri)], "border")
    edge = ring(slab.exterior)
    if not slab.exterior.is_ccw:
        edge.reverse()
    for a, b in zip(edge, edge[1:] + edge[:1]):
        floors.face([(*a, 0.4), (*b, 0.4), (*b, FLOOR), (*a, FLOOR)], "border")
    floors.slab(box(-0.81, DEEP + 0.001, 0.81, y0), 0.4, FLOOR - 0.001, "cream")
    skirt = lambda p, a, c: inner.block(p, a, c, FLOOR - 0.002, FLOOR + 0.14, 0.018, 0.001, "rose")
    left, right = Path.poly([(-x, y0), (-x, y1)]), Path.poly([(x, y1), (x, y0)])
    skirt(left, 0, left.length)
    skirt(right, 0, y1 - 18.60 - 0.47)
    skirt(right, y1 - 18.60 + 0.47, right.length)
    for a, c in ((0, m - 3.79), (m - 2.06, m - 1.86), (m + 1.86, m + 2.06), (m + 3.79, wall.length)):
        skirt(wall, a, c)
    # Ceiling: three by four coffers with two steps, from the detail sheet.
    beam, cw, cl = 0.56, (2 * x - 4 * 0.56) / 3, (y1 - y0 - 5 * 0.56) / 4
    cells = [box(-x + beam + i * (cw + beam), y0 + beam + j * (cl + beam), -x + beam + i * (cw + beam) + cw, y0 + beam + j * (cl + beam) + cl) for i in range(3) for j in range(4)]
    inner.slab(room.difference(unary_union(cells)), CEIL, CEIL + 0.42, "ceiling")
    for q in cells:
        inner.slab(q.buffer(0.001, join_style=2).difference(q.buffer(-0.13, join_style=2)), CEIL + 0.13, CEIL + 0.41, "ceiling")
        inner.slab(q.buffer(-0.129, join_style=2).difference(q.buffer(-0.24, join_style=2)), CEIL + 0.24, CEIL + 0.41, "ceiling")
        inner.slab(q.buffer(-0.23, join_style=2), CEIL + 0.34, CEIL + 0.40, "ceiling")
    # Chancel wall with its rectangular opening, 7.50 wide and 6.00 high.
    front = Path.poly([(-PX, y1), (PX, y1)])
    core.panel(front, box(0, 0.3, 2 * PX, REAR - 0.31).difference(rect(PX, 0, 7.5, FLOOR + 6.0)), 0.0, -0.478, "inside", "inside", "inside", "inside")
    for s in (-1, 1):
        inner.block(front, *sorted((PX + s * 3.76, PX + s * (PX - 0.001))), FLOOR - 0.002, FLOOR + 0.14, 0.018, 0.001, "rose")
    # Presbytery: raised floor, ceiling, and three marble steps.
    px, ar = PX - 0.48, AR - 0.48
    choir = unary_union([box(-px, NB - 0.01, px, PB - 0.48), box(-ar, PB - 0.49, ar, APSE[1]), Point(APSE).buffer(ar, 60).intersection(box(-9, APSE[1] - 0.001, 9, 99))])
    lip = unary_union([box(-3.75, y1 + 0.004, -2.55, NB + 0.01), box(2.55, y1 + 0.004, 3.75, NB + 0.01)])
    raised = unary_union([choir, lip]).difference(box(-2.55, 0, 2.55, 20.65))
    floors.slab(raised, 0.4, CHOIR, "choir", side="cream")
    inner.slab(choir, CEIL - 0.55, CEIL - 0.35, "ceiling")
    for k, y in enumerate((19.95, 20.30, 20.65)):
        lead = 0.14 if k == 0 else 0.0
        tread = box(-2.55 - lead, y, 2.55 + lead, y + 0.40)
        if k == 0:
            tread = tread.buffer(-0.14).buffer(0.14, 16).union(box(-2.55 - lead, y + 0.14, 2.55 + lead, y1 - 0.004)).union(box(-2.548, y + 0.2, 2.548, y + 0.4))
            tread = tread.intersection(box(-2.55 - lead, 0, 2.55 + lead, y1 - 0.004)).union(box(-2.548, y + 0.2, 2.548, y + 0.4))
        z = FLOOR + 0.15 * (k + 1) + (0.002 if k == 2 else 0)
        inner.slab(tread, z - 0.15 - (0.002 if k == 0 else 0), z - 0.032, "cream")
        inner.slab(affinity.translate(tread, 0, -0.018) if k else tread.buffer(0.018), z - 0.0319, z, "cream")
    # Timber doors with iron crosses: to the sacristy and beside the altar.
    strapped(wood, iron, Path.poly([(x + 0.12, y1), (x + 0.12, 15)]), y1 - 18.60, FLOOR, 0.90, 1.75, 0)
    strapped(wood, iron, Path.poly([(px + 0.12, PB), (px + 0.12, NB)]), PB - NB - 1.22, CHOIR, 1.20, 2.00, 3)
    # Lamps on long rods, under the beams between the coffers.
    for i in (-1, 1):
        for j in (1, 2, 3):
            pendant(inner, i * (cw + beam) / 2, y0 + beam / 2 + j * (cl + beam), CEIL, 2.5, 0.20)


def strapped(wood, iron, path, s, z, w, spring, bars):
    """A round-headed boarded door. An iron strap runs up it with cross bars, as on the detail sheet."""
    hole = arch(s, z, w, spring)
    lining = hole.difference(hole.buffer(-0.055, join_style=1)).difference(box(s - w / 2 + 0.055, z - 1, s + w / 2 - 0.055, z + 0.2))
    flat(wood, path, lining, 0.025, -0.10, "oak")
    face = hole.buffer(-0.058, join_style=1).union(box(s - w / 2 + 0.058, z + 0.006, s + w / 2 - 0.058, z + 0.3)).difference(box(-99, -9, 99, z + 0.006))
    n = 5 if w < 1 else 7
    for k in range(n):
        a = s - w / 2 + (w * k) / n
        flat(wood, path, face.intersection(box(a + 0.002, -9, a + w / n - 0.002, 99)), 0.0, -0.045, "oak")
    high = spring + w / 2
    iron.block(path, s - 0.028, s + 0.028, z + high * (0.18 if bars else 0.52), z + high * 0.93, 0.010, -0.002, "strap")
    rows = [0.32, 0.50, 0.65, 0.80] if bars else [0.78]
    for q in rows:
        r = w * 0.26
        iron.block(path, s - r, s + r, z + high * q - 0.020, z + high * q + 0.020, 0.0125, -0.002, "strap")
        for e in (-1, 1):
            iron.block(path, s + e * r - 0.014, s + e * r + 0.014, z + high * q - 0.055, z + high * q + 0.055, 0.0145, -0.002, "strap")
    iron.tube([path.map(s + w * 0.36, z + 1.02, 0.0), path.map(s + w * 0.36, z + 1.02, 0.05), path.map(s + w * 0.24, z + 1.02, 0.055)], 0.009, "strap", 8)


def fittings(b, iron, brass):
    """Altar, communion rail, font and stoups, from the detail sheet and the sections."""
    z, y0 = CHOIR, 22.95
    # Altar on its step: 2.60 by 1.65, timber footpace, mensa 1.00 high, tabernacle 0.65 high.
    b.slab(box(-1.30, y0, 1.30, y0 + 1.65), z - 0.01, z + 0.15, "cream")
    b.slab(box(-1.00, y0 + 0.10, 1.00, y0 + 0.795), z + 0.1505, z + 0.175, "oak")
    t = z + 0.15
    for s in (-1, 1):
        b.slab(twin(s, 0.55, 0.85, y0 + 0.95, y0 + 1.645), t, t + 0.68, "rose")
        b.slab(twin(s, 0.55, 0.85, y0 + 0.952, y0 + 1.643), t + 0.6805, t + 0.90, "dark")
        b.slab(twin(s, 0.51, 0.548, y0 + 0.93, y0 + 1.60), t, t + 0.90, "cream")
    hollow = Polygon([(-0.505, y0 + 1.42)] + [(0.505 * -cos(pi * k / 24), y0 + 1.14 + 0.16 * sin(pi * k / 24)) for k in range(25)] + [(0.505, y0 + 1.42)])
    b.slab(hollow, t, t + 0.90, "rose")
    # The sheet names the material of the table and of the ledge behind it: graniglia, marble chips in white cement, ground and polished.
    b.slab(box(-1.00, y0 + 0.85, 1.00, y0 + 1.65), t + 0.9005, t + 1.00, "graniglia")
    b.slab(box(-1.30, y0 + 1.25, 1.30, y0 + 1.66), t + 1.0005, t + 1.13, "graniglia")
    b.slab(box(-1.30, y0 + 1.40, 1.30, y0 + 1.66), t + 1.1305, t + 1.20, "dark")
    front = Path.poly([(-0.21, y0 + 1.29), (0.21, y0 + 1.29)])      # it stands wholly on the ledge, before the candle shelf, as the elevation draws it
    flat(b, front, box(0, t + 1.131, 0.42, t + 1.60).difference(box(0.05, t + 1.18, 0.37, t + 1.565)), 0.0, -0.36, "cream")
    flat(b, front, box(0.05, t + 1.18, 0.37, t + 1.565).difference(box(0.075, t + 1.205, 0.345, t + 1.54)), -0.012, -0.30, "rose")
    flat(brass, front, box(0.075, t + 1.205, 0.345, t + 1.54), -0.024, -0.05, "brass")
    b.slab(box(-0.235, y0 + 1.265, 0.235, y0 + 1.675), t + 1.6005, t + 1.65, "cream")
    # Cross over the tabernacle, and six candlesticks (inferred).
    cross = lambda x, y, z0, h, w, r, mat: (brass.tube([(x, y, z0), (x, y, z0 + h)], r, mat, 10), brass.tube([(x - w / 2, y, z0 + h * 0.72), (x + w / 2, y, z0 + h * 0.72)], r, mat, 10))
    brass.turned(0, y0 + 1.47, [(0.075, t + 1.65), (0.07, t + 1.665), (0.03, t + 1.68), (0.014, t + 1.72), (0, t + 1.72)], "brass", 24)
    cross(0, y0 + 1.47, t + 1.70, 0.50, 0.27, 0.010, "brass")
    for i, x in enumerate((-1.10, -0.78, -0.46, 0.46, 0.78, 1.10)):
        k = t + 1.20
        # Turned brass: a stepped foot, a collar, a slim baluster with a knop, a drip pan and a socket. Every ring casts its own line of light.
        stick = [(0.0755, 0), (0.0765, 0.003), (0.0765, 0.009), (0.0745, 0.0115), (0.0690, 0.0125), (0.0680, 0.0150), (0.0640, 0.0170), (0.0520, 0.0215), (0.0400, 0.0290), (0.0300, 0.0390),
                 (0.0228, 0.0520), (0.0190, 0.0660), (0.0186, 0.0700), (0.0222, 0.0716), (0.0232, 0.0745), (0.0222, 0.0774), (0.0168, 0.0790), (0.0146, 0.0850), (0.0152, 0.0980),
                 (0.0190, 0.1080), (0.0200, 0.1100), (0.0262, 0.1160), (0.0288, 0.1240), (0.0262, 0.1320), (0.0200, 0.1380), (0.0186, 0.1400), (0.0148, 0.1480), (0.0128, 0.1650),
                 (0.0116, 0.2000), (0.0112, 0.2500), (0.0120, 0.2980), (0.0142, 0.3180), (0.0146, 0.3210), (0.0190, 0.3222), (0.0200, 0.3245), (0.0190, 0.3268), (0.0160, 0.3280),
                 (0.0200, 0.3340), (0.0330, 0.3430), (0.0460, 0.3520), (0.0515, 0.3580), (0.0530, 0.3610), (0.0530, 0.3630), (0.0515, 0.3640), (0.0480, 0.3610), (0.0300, 0.3560),
                 (0.0175, 0.3560), (0.0165, 0.3580), (0.0165, 0.3930), (0.0176, 0.3942), (0.0176, 0.3985), (0.0165, 0.4000), (0.0128, 0.4000), (0.0128, 0.3950), (0, 0.3950)]
        brass.turned(x, y0 + 1.53, [(r, k + h) for r, h in stick], "brass", 56)
        tall = 0.42 - 0.02 * (i % 3)
        brass.turned(x, y0 + 1.53, [(0.012, k + 0.38), (0.012, k + 0.38 + tall), (0.004, k + 0.385 + tall), (0, k + 0.385 + tall)], "wax", 12)
        brass.tube([(x, y0 + 1.53, k + 0.38 + tall), (x + 0.002, y0 + 1.53, k + 0.40 + tall)], 0.001, "iron", 5)
    # Communion rail: rose posts and top, cream panels, and two iron gates with a cross in each.
    y1 = NB - 0.48
    rail0, high = CHOIR, 0.80
    for s in (-1, 1):
        pts = [(s * 0.50, 20.78), (s * 2.42, 20.78), (s * 2.42, y1 + 0.10), (s * 3.75, y1 + 0.10)]
        path = Path.poly(pts if s > 0 else [(-x, y) for x, y in reversed([(abs(x), y) for x, y in pts])])
        n = path.length
        b.profile(path, [(-0.085, rail0 + 0.005), (0.085, rail0 + 0.005), (0.085, rail0 + 0.04), (0.065, rail0 + 0.06), (-0.065, rail0 + 0.06), (-0.085, rail0 + 0.04)], "rose")
        b.profile(path, [(-0.10, rail0 + high - 0.08), (0.10, rail0 + high - 0.08), (0.11, rail0 + high - 0.06), (0.11, rail0 + high - 0.012), (0.098, rail0 + high), (-0.098, rail0 + high), (-0.11, rail0 + high - 0.012), (-0.11, rail0 + high - 0.06)], "rose")
        bend = path.at[2] if s > 0 else n - path.at[1]
        posts = [(0.0, 0.18), (0.80, 1.10), (1.72, 1.92), (bend, bend + 0.18), (n - 0.18, n)]
        if s < 0:
            posts = sorted((n - c, n - a) for a, c in posts)
        for a, c in posts:
            b.block(path, a + 0.001, c - 0.001, rail0 + 0.058, rail0 + high - 0.078, 0.068, -0.068, "rose")
        for (_, a), (c, _) in zip(posts, posts[1:]):
            if c - a > 0.05:
                b.block(path, a - 0.004, c + 0.004, rail0 + 0.056, rail0 + high - 0.076, 0.030, -0.030, "cream")
                for e in (0.034, -0.034):
                    if c - a > 0.3:
                        flat(b, path, box(a + 0.05, rail0 + 0.11, c - 0.05, rail0 + high - 0.13).difference(box(a + 0.07, rail0 + 0.13, c - 0.07, rail0 + high - 0.15)), e + 0.004, e - 0.008, "cream")
        hinge, wide = s * 0.485, 0.47
        ang = radians(90 - s * 8)                       # the gates stand open towards the altar
        tip = (hinge + cos(ang) * wide, 20.78 + sin(ang) * wide)
        g = Path.poly([(hinge, 20.78), tip])
        zz = [rail0 + 0.06, rail0 + high - 0.01]
        iron.tube([g.map(0.01, zz[0], 0), g.map(wide - 0.01, zz[0], 0), g.map(wide - 0.01, zz[1], 0), g.map(0.01, zz[1], 0), g.map(0.01, zz[0], 0)], 0.012, "iron", 8)
        for q in (0.10, 0.17, 0.24, 0.76, 0.83, 0.90):
            u = zz[0] + (zz[1] - zz[0]) * q
            iron.tube([g.map(0.01, u, 0), g.map(wide - 0.01, u, 0)], 0.007, "iron", 8)
        m = (zz[0] + zz[1]) / 2
        iron.block(g, wide / 2 - 0.013, wide / 2 + 0.013, m - 0.135, m + 0.135, 0.008, -0.008, "iron")
        iron.block(g, wide / 2 - 0.105, wide / 2 + 0.105, m + 0.012, m + 0.038, 0.0075, -0.0075, "iron")
    # Font in the baptistery and two stoups beside the door.
    fx, fy = -3.02, 2.90
    b.turned(fx, fy, [(0.32, FLOOR - 0.002), (0.32, FLOOR + 0.10), (0.27, FLOOR + 0.12), (0.17, FLOOR + 0.20), (0.15, FLOOR + 0.62), (0.20, FLOOR + 0.68), (0.36, FLOOR + 0.80), (0.42, FLOOR + 0.92), (0.42, FLOOR + 0.98), (0.37, FLOOR + 0.98), (0.31, FLOOR + 0.88), (0.0, FLOOR + 0.84)], "rose", 48)
    b.turned(fx, fy, [(0.35, FLOOR + 0.94), (0.0, FLOOR + 0.941)], "water", 48)
    for s in (-1, 1):
        x, y = s * 1.38, NY + 0.48 + 0.20
        b.turned(x, y, [(0.13, FLOOR - 0.002), (0.13, FLOOR + 0.07), (0.075, FLOOR + 0.11), (0.06, FLOOR + 0.70), (0.09, FLOOR + 0.75), (0.17, FLOOR + 0.84), (0.19, FLOOR + 0.90), (0.165, FLOOR + 0.90), (0.13, FLOOR + 0.85), (0, FLOOR + 0.83)], "rose", 36)
        b.turned(x, y, [(0.155, FLOOR + 0.88), (0, FLOOR + 0.881)], "water", 36)
    # Sanctuary lamp (inferred).
    x, y, top, zc = -1.95, 21.7, CEIL - 0.55, 3.55
    ringz = zc + 0.55
    brass.tube([(x, y, top), (x, y, ringz)], 0.004, "brass", 6)
    for k in range(3):
        w = 2 * pi * k / 3
        brass.tube([(x, y, ringz), (x + 0.085 * cos(w), y + 0.085 * sin(w), zc + 0.05)], 0.003, "brass", 6)
    brass.turned(x, y, [(0, zc - 0.10), (0.02, zc - 0.09), (0.05, zc - 0.05), (0.085, zc), (0.092, zc + 0.05), (0.086, zc + 0.05), (0.07, zc)], "brass", 28)
    brass.turned(x, y, [(0.045, zc), (0.055, zc + 0.05), (0.052, zc + 0.15)], "red", 24)
    brass.turned(x, y, [(0, zc + 0.05), (0.012, zc + 0.065), (0.009, zc + 0.09), (0, zc + 0.11)], "glow", 12)


def dressing(b):
    """What the rubrics of the day ask of an altar: white linen that covers the table and falls almost to the floor at both ends, and a figure on the
    cross. The linen fell in Blender's cloth; the figure is a small bronze of the plain kind that church furnishers cast. Both are inferred."""
    kept = np.load(File(__file__).with_name("altar.npz"))
    y, t = 22.95 + 0.85, CHOIR + 0.15
    bedding._add(b, kept["corpus"] / 1e5 + (0, y + 0.6015, t + 1.907), kept["faces"], "brass")
    front = Path.poly([(-0.024, y + 0.609), (0.024, y + 0.609)])
    flat(b, front, box(0, t + 2.115, 0.048, t + 2.137), 0.003, -0.002, "silver")          # the small scroll over the head
    door(b, (0.0, 22.95 + 1.29 + 0.024, t + 1.205))


def altar_cloth(group):
    """The linen as its own object: it needs the place of every thread, for its weave and its hem."""
    a = np.load(File(__file__).with_name("altar.npz"))["linen"] / 1e4
    nu, nv = a.shape[:2]
    p, f = a.reshape(-1, 3) + (0, 22.95 + 0.85, CHOIR + 0.15 + 1.0005), bedding._quads(nu, nv)
    flat_ = np.stack(np.meshgrid((np.arange(nu) - (nu - 1) / 2) * 0.010, np.arange(nv) * 0.0101, indexing="ij"), -1)                 # as altarcloth cut it: 1 cm between threads kept
    me = bpy.data.meshes.new("Altar linen")
    me.from_pydata(p.tolist(), [], f.tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", flat_.reshape(-1, 2)[f.ravel()].astype(np.float32).ravel())
    edge = np.minimum((nu - 1) / 2 * 0.010 - np.abs(flat_[..., 0]), flat_[..., 1])
    me.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", edge.astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.materials.append(tovaglia.woven("Altar linen, hemmed", "f4f1e9", hem=0.038, pressed=0.0008))
    o = bpy.data.objects.new("Lost • Altar linen", me)
    m = o.modifiers.new("Soft", "SUBSURF")
    m.levels, m.render_levels = 1, 1
    group.objects.link(o)
    return o


def door(b, at, wide=0.27, high=0.335, step=0.00125):
    """The tabernacle's door: gilt brass beaten up from behind, with the chalice and host that the architect drew on it. at: the middle of its lower edge."""
    x, z = np.meshgrid(np.linspace(-wide / 2, wide / 2, round(wide / step) + 1), np.linspace(0, high, round(high / step) + 1), indexing="ij")
    side = np.minimum(np.minimum(x + wide / 2, wide / 2 - x), np.minimum(z, high - z))
    dome = lambda q: np.sqrt(np.clip(1 - q * q, 0, 1))
    r = np.random.default_rng(38)
    cell = 0.0046                                                            # the hammer's marks on the ground
    i, j = np.floor(x / cell).astype(int) + 60, np.floor(z / cell).astype(int) + 2
    off = r.uniform(0.15, 0.85, (130, 90, 2))
    near = np.min([np.hypot(x - ((i + a - 60) + off[i + a, j + c, 0]) * cell, z - ((j + c - 2) + off[i + a, j + c, 1]) * cell) for a in (-1, 0, 1) for c in (-1, 0, 1)], 0)
    h = -0.00030 * np.clip(1 - (near / 0.0032) ** 2, 0, 1)
    v = z - 0.025                                                            # the chalice stands 25 mm above the lower edge
    half = np.array([(0.0, 0.050), (0.004, 0.052), (0.008, 0.049), (0.016, 0.030), (0.030, 0.0125), (0.050, 0.009), (0.058, 0.014), (0.064, 0.0175), (0.070, 0.014), (0.078, 0.009), (0.092, 0.010),
                     (0.104, 0.030), (0.122, 0.045), (0.146, 0.052), (0.168, 0.054), (0.172, 0.0535)])
    w = np.interp(v, half[:, 0], half[:, 1], left=0, right=0)
    w = np.where(w > 0, np.maximum(w, 1e-4), 1e-9)
    cup = np.where((np.abs(x) < w) & (v > 0) & (v < 0.172), 0.0016 + np.minimum(0.0085, 0.42 * w) * dome(x / w), 0)
    cup += np.where((cup > 0) & (np.abs(v - 0.1655) < 0.0035), 0.0012, 0) + np.where((cup > 0) & (np.abs(v - 0.008) < 0.002), 0.0008, 0)
    d = np.hypot(x, v - 0.222)
    host = np.where(d < 0.036, 0.0022 + 0.0022 * dome(d / 0.037) + 0.0009 * np.exp(-((d - 0.0325) / 0.0013) ** 2), 0)
    cross = ((np.abs(x) < 0.0017) & (np.abs(v - 0.222) < 0.020)) | ((np.abs(v - 0.226) < 0.0017) & (np.abs(x) < 0.014))
    host -= np.where(cross, 0.0012, 0)
    a = np.arctan2(v - 0.222, x)
    turn = 2 * pi / 24
    k = np.round(a / turn)
    long = np.where(k % 2 == 0, 0.082, 0.062)
    t = np.clip((d - 0.040) / (long - 0.040), 0, 1)
    broad = 0.0030 * (1 - t) + 1e-6
    ray = np.where((d > 0.040) & (d < long), 0.0024 * np.clip(1 - np.abs(np.sin(a - k * turn)) * d / broad, 0, 1), 0)
    frame = 0.0030 * dome((side - 0.009) / 0.0045) + 0.0012 * dome((side - 0.017) / 0.0014)
    h = np.where(side < 0.019, frame, h) + np.maximum(np.maximum(cup, host), ray)
    lock = np.hypot((x - 0.112) / 0.0055, (z - high / 2) / 0.0085)          # a small plate for the key
    slot = (np.hypot(x - 0.112, z - high / 2 - 0.0024) < 0.0016) | ((np.abs(x - 0.112) < 0.0009) & (np.abs(z - high / 2 + 0.0012) < 0.0036))
    h = np.where(lock < 1, 0.0013 - np.where(slot, 0.0060, 0), h)
    p = np.stack([at[0] + x, at[1] - 0.0004 - h, at[2] + z], -1)
    bedding._add(b, p.reshape(-1, 3), bedding._quads(*x.shape), "gilt")


def benches(b):
    """Oak benches in two ranks. Their number and form are inferred."""
    z = FLOOR
    rnd = random.Random(8)
    for i in range(9):
        y = 8.0 + i * 1.02
        for s in (-1, 1):
            x0, x1 = sorted((s * 0.85, s * 4.05))
            nudge = rnd.uniform(-0.012, 0.012)
            q = Path.poly([(x0, y + nudge), (x1, y + nudge + rnd.uniform(-0.008, 0.008))])
            n = q.length
            # Section along d: -d is towards the altar.
            for e in (0.02, n - 0.02, n / 2):
                p = q.map(e, 0, 0)
                end = Polygon([(-0.52, 0), (-0.44, 0), (-0.40, 0.06), (-0.10, 0.06), (-0.06, 0), (0.02, 0), (0.085, 0.86), (0.075, 0.90), (0.03, 0.90), (0.005, 0.86), (-0.02, 0.50), (-0.06, 0.475), (-0.44, 0.475), (-0.49, 0.45), (-0.51, 0.40)])
                w = 0.022
                for tri in triangles(end):
                    b.face([(p.x + w, p.y - u, z + v) for u, v in reversed(tri)], "pew")
                    b.face([(p.x - w, p.y - u, z + v) for u, v in tri], "pew")
                r = ring(end.exterior)
                if not end.exterior.is_ccw:
                    r.reverse()
                for (u0, v0), (u1, v1) in zip(r, r[1:] + r[:1]):
                    b.face([(p.x - w, p.y - u0, z + v0), (p.x + w, p.y - u0, z + v0), (p.x + w, p.y - u1, z + v1), (p.x - w, p.y - u1, z + v1)], "pew")
            b.profile(q, [(-0.50, z + 0.440), (-0.03, z + 0.425), (-0.03, z + 0.452), (-0.49, z + 0.468), (-0.505, z + 0.455)], "pew", 0.043, n - 0.043)
            for lo, hi in ((0.53, 0.66), (0.70, 0.83)):
                lean = lambda v: 0.012 + 0.083 * (v - 0.45) / 0.41
                b.profile(q, [(lean(lo) - 0.030, z + lo), (lean(lo) - 0.008, z + lo), (lean(hi) - 0.008, z + hi), (lean(hi) - 0.030, z + hi)], "pew", 0.043, n - 0.043)
            b.profile(q, [(0.035, z + 0.885), (0.150, z + 0.865), (0.155, z + 0.885), (0.150, z + 0.890), (0.030, z + 0.912)], "pew", -0.01, n + 0.01)
            b.profile(q, [(0.24, z + 0.15), (0.38, z + 0.15), (0.38, z + 0.175), (0.24, z + 0.185)], "pew", 0.06, n - 0.06)
            for e in (0.12, n / 2, n - 0.12):
                b.block(q, e - 0.02, e + 0.02, z, z + 0.150, 0.33, 0.29, "pew")


def ground(mats, M, Body, group, key):
    """Check setting: stony earth, the kerb and the asphalt road of the period photograph."""
    mats.setdefault("earth", M.surface("Stony earth", "stadium_limestone_gravel_floor", "a89570", 1.0, 1.0, 0.012, dust="8d7a58"))
    mats.setdefault("asphalt", M.surface("Rolled asphalt", "tarred_gravel", "77726a", 0.8, 0.8, 0.004, dust="9c9179"))
    mats.setdefault("line", M.stone("Road kerb", "cfc6b1", "b4a98f", 0.85))
    mats.setdefault("pebble", M.stone("Field stones", "a8997c", "7f7159", 0.95))
    rnd = random.Random(3)
    b = Body("Check ground", group)
    p, u = (1.75, -16.1), (0.945, 0.328)
    n = (-u[1], u[0])
    lane = lambda a, c, x0=-70, x1=70: Polygon([(p[0] + u[0] * s + n[0] * d, p[1] + u[1] * s + n[1] * d) for s, d in ((x0, a), (x1, a), (x1, c), (x0, c))])
    road = lane(-4.6, 0)
    b.slab(box(-300, -300, 300, 300).difference(lane(-4.72, 0.30)), -0.5, -0.02, "earth")
    b.slab(road, -0.5, -0.12, "asphalt")
    s = -70.0
    while s < 70:
        w = rnd.uniform(0.9, 1.3)
        b.slab(lane(0.0, 0.30, s + 0.004, s + w - 0.004), -0.3, 0.0, "line")
        b.slab(lane(-4.72, -4.60, s + 0.004, s + w - 0.004), -0.3, -0.10, "line")
        s += w
    for _ in range(9000):
        x, y = rnd.gauss(0, 14), rnd.gauss(-9, 9)
        at = Point(x, y)
        if lane(-4.8, 0.35).contains(at) or (-6.8 < x < 5.3 and y > -2.3) or (y > 15.2 and x > 3) or (abs(x) < 7 and y > 0):
            continue
        r = min(0.055, 0.006 + rnd.expovariate(150))
        k, w = 6, rnd.uniform(0, 6.28)
        low = [(x + r * rnd.uniform(0.8, 1.2) * cos(w + 2 * pi * i / k), y + r * rnd.uniform(0.7, 1.1) * sin(w + 2 * pi * i / k), -0.028) for i in range(k)]
        mid = [(x + (q[0] - x) * 0.8, y + (q[1] - y) * 0.8, -0.02 + r * rnd.uniform(0.35, 0.75)) for q in low]
        for i in range(k):
            j = (i + 1) % k
            b.face([low[i], low[j], mid[j], mid[i]], "pebble" if r > 0.012 else "earth")
        b.face(mid, "pebble" if r > 0.012 else "earth")
    b.make(mats)


def build(key="church"):
    scene = bpy.context.scene
    group = bpy.data.collections.new("San Francesco")
    scene.collection.children.link(group)
    mats = palette()
    stones = ashlar.Stones("Poros facing, platform and steps", group)
    core = Body("Walls", group)
    trim = Body("Copings, cross and sills", group, 0.006)
    iron = Body("Ironwork", group)
    bells = Body("Bells", group)
    panes = Body("Glazing", group)
    wood = Body("Joinery", group, 0.002)
    floors = Body("Floors and roofs", group)
    inner = Body("Interior", group, 0.004)
    pews = Body("Benches", group, 0.003)
    altar = Body("Lost • Altar, communion rail and font", group, 0.003)
    plate = Body("Lost • Altar metalwork", group)
    gates = Body("Lost • Communion gates", group)
    cover = Body("Lost • Altar linen and the figure on its cross", group)
    tower(stones, core, trim, iron, bells)
    shell(stones, core, iron, panes, trim, floors)
    platform(stones, floors)
    porch(stones, core, wood, iron, iron)
    house(stones, core, wood, panes, iron, trim, floors, inner)
    nave(core, trim, inner, floors, wood, iron, stones)
    fittings(altar, gates, plate)
    dressing(cover)
    linen = altar_cloth(group)
    benches(pews)
    objects = [b.make(mats) for b in (stones, core, trim, iron, bells, panes, wood, floors, inner, pews, altar, plate, gates)] + [cover.make(mats, 70), linen]
    return group, mats, objects


if __name__ == "__main__":
    build()
