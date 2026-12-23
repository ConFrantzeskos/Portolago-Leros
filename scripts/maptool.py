#!/usr/bin/env python3
"""Rebuild the Lakki atlas and HTML fragment from the public island GeoJSON.

Run with Python 3.10+ from the repository root or place this file in scripts/.
For an alternate destination, python3 maptool.py path/to/repo path/to/mapfragment.html.
The study selection is explicit so it does not depend on a private catalogue.
The map uses WGS 84 UTM 35N grid metres. Axis positions and leader endpoints are
for cartographic legibility, not boundary or building survey control.
"""
from pathlib import Path
from html import escape
from math import sqrt, tan, sin, cos, radians
from xml.etree import ElementTree as ET
import csv, json, sys

HERE = Path(__file__).resolve().parent
ROOT = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else next(
        p
        for p in (HERE / "repo", HERE.parent, Path.cwd())
        if (p / "data/island").is_dir()
    )
)
DOC = ROOT / "docs"
DATA = ROOT / "data/island"
FRAGMENT = (
    Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "work" / "mapfragment.html"
)
# Source lines in Microsoft Greece quadkey 122100332, 2026-08-13.
LINES = [
    int(s)
    for s in """
18 19 248 253 495 501 751 1234 1491 1493 1494 1495 1761 1762 2252 2260
2493 2494 2495 2500 2715 2716 2717 2968 2976 3222 3223 3712 4229 4230 4231 4232
4459 4461 4708 4713 4933 4934 5386 5617 5618 5623 5872 6332 6782 6785 7264 7266
7730 8217 8462 8463 8467 8469 8728 8730 9004 9471 9472 9473 9712 9958 10456 10457
10459 10690 10691 10693 10927 11165 11171 11174 11648 11650 11918 12163 12164 12167 12170 12844
13079 13303 13513 13521 13774 13777 14238 14244 14251 14488 14490 14491 14497 14498 14716 14972
14974 14977 15212 15218 15440 15446 15690 15697 15699 16172 16437 16438 16671 16678 16679 16892
16898 17114 17116 17324 17325 17327 17591 17595 17857 17858 18105 18110 18366 18583 18809 19045
19048 19050 19051 19263 19266 19734 19736 19952 19959 20196 20197 20460 20464 20467 20673 20919
21140 21381 21383 21634 22100 22101 22106 22325 22329 22789 22792 23260 23261 23264 23496 23504
23754 23755 23756 23757 23758 23764 23997 24259 24260 24263 24264 24493 24494 24500 25000 25003
25005 25703 26181 26424 26688 26689 26690 26934 26935 26937 27179 27410 27411 27912 27919 28174
28176 28412 28414 28420 28653 28655 29355 29357 30046 30050 30265 30505 30507 30511 30775 30777
30780 30781 31022 31265 31266 31502 31728 31730 31984 31989 31990 31992 32235 32238 32457 32462
32694 32696 32897 33130 33140 33147 33391 33393 33858 33865 34099 34103 34113 34373 34377 34583
34594 34833 34836 35095 35097 35314 35548 36012 36013 36256 36258 36265 36514 36759 37000 37004
37210 37212 37217 37453 37701 37928 37936 37943 38369 38569 38572 38574 39009 39017 39238 39240
39245 39468 39470 39706 39919 39927 40157 40393 40850 41077 41078 41315 41316 41553 41793 42031
42291 42532 42540 43024 43263 43264 43265 43269 43512 43515 43748 43749 43976 44188 44425 44427
44674 44676 44678 44907 45142 45144 45148 45151 45154 45384 45608 45613 45855 45858 46599 46604
46820 46826 47077 47080 47288 47294 47298 47524 47535
""".split()
]
SITES = [
    23755,
    [38569, 41793],
    31265,
    31730,
    14498,
    16678,
    4933,
    28176,
    28174,
    14974,
    1761,
    32694,
    12163,
    6332,
    43265,
    3222,
    19266,
    42540,
    [3712, 38572, 32462],
    24493,
    25003,
    31266,
    36514,
    47294,
]
# Ordered by printed keys. Site 02 spans 2 current detections, site 19 spans 3.
SITES = [[v] if isinstance(v, int) else v for v in SITES]
KEY = {line: i for i, lines in enumerate(SITES, 1) for line in lines}
assert len(LINES) == len(set(LINES)) == 329 and KEY.keys() <= set(LINES)
NAMES = [
    "Officers · Type A.1",
    "Officers · Type B",
    "Officers · Type A",
    "Officers · Type B.1",
    "NCO · East 1",
    "NCO · East 2",
    "NCO · East 3",
    "NCO · East corner",
    "NCO · West corner",
    "NCO · West",
    "Workers · North-east",
    "Workers · North-west",
    "Workers · West",
    "Workers · South-west",
    "Workers · Seafront",
    "Municipal market",
    "Hotel and cinema",
    "Primary school",
    "Church",
    "Naval hospital",
    "Caserma Marinai",
    "Civic complex",
    "Customs",
    "Caserma Regina",
]
# Label offsets locate the callouts only. All building paths come directly from source geometry.
BADGES = [
    (596, 171),
    (667, 211),
    (554, 233),
    (686, 273),
    (930, 123),
    (930, 151),
    (930, 179),
    (925, 223),
    (805, 103),
    (793, 175),
    (461, 331),
    (387, 359),
    (377, 410),
    (405, 462),
    (502, 495),
    (708, 320),
    (695, 437),
    (933, 456),
    (757, 251),
    (101, 173),
    (313, 570),
    (612, 443),
    (812, 479),
    (576, 74),
]
COLOURS = {
    "officers": "#9a3926",
    "nco": "#96550a",
    "workers": "#614479",
    "civic": "#0e5056",
    "footprint": "#a9b1a6",
}


def group(k):
    if not k:
        return "footprint"
    return (
        "officers"
        if k <= 4
        else "nco" if k <= 10 else "workers" if k <= 15 else "civic"
    )


def key(k):
    return f"{k:02d}" if k else ""


def name(k):
    return NAMES[k - 1] if k else "Footprint"


def features(p):
    return json.loads((DATA / p).read_text(encoding="utf-8"))["features"]


# USGS transverse Mercator series at the WGS 84 central meridian 27°E.
O = [484248.95010324265 + 2048, 4113389.371344496 - 3518]


def utm(lon, lat):
    f = 1 / 298.257223563
    e = f * (2 - f)
    ep = e / (1 - e)
    r = 6378137
    t = radians(lat)
    l = radians(lon - 27)
    k = 0.9996
    n = r / sqrt(1 - e * sin(t) ** 2)
    a = cos(t) * l
    b = tan(t) ** 2
    c = ep * cos(t) ** 2
    m = r * (
        (1 - e / 4 - 3 * e**2 / 64 - 5 * e**3 / 256) * t
        - (3 * e / 8 + 3 * e**2 / 32 + 45 * e**3 / 1024) * sin(2 * t)
        + (15 * e**2 / 256 + 45 * e**3 / 1024) * sin(4 * t)
        - (35 * e**3 / 3072) * sin(6 * t)
    )
    return [
        500000
        + k
        * n
        * (
            a
            + (1 - b + c) * a**3 / 6
            + (5 - 18 * b + b * b + 72 * c - 58 * ep) * a**5 / 120
        )
        - O[0],
        k
        * (
            m
            + n
            * tan(t)
            * (
                a * a / 2
                + (5 - b + 9 * c + 4 * c * c) * a**4 / 24
                + (61 - 58 * b + b * b + 600 * c - 330 * ep) * a**6 / 720
            )
        )
        - O[1],
    ]


def project(p):
    x, y = utm(*p)
    return round(x, 1), round(-y, 1)


def pts(raw):
    return list(map(project, raw))


def path(P, closed=False):
    # Use short local coordinates even for roads extending beyond the sheet.
    return "M" + " ".join(f"{x:g},{y:g}" for x, y in P) + ("Z" if closed else "")


def nearby(P):
    return (
        min(p[0] for p in P) < 1110
        and max(p[0] for p in P) > -30
        and min(p[1] for p in P) < 750
        and max(p[1] for p in P) > -30
    )


foot = {
    f["properties"]["source_line"]: f["geometry"]["coordinates"][0]
    for f in features("microsoft/footprints.geojson")
}
shapes = {i: pts(foot[i][:-1]) for i in LINES}
assert all(0 < x < 1080 and 0 < y < 720 for P in shapes.values() for x, y in P)


def centre(k):
    P = [p for i in SITES[k - 1] for p in shapes[i]]
    return tuple((max(v) + min(v)) / 2 for v in zip(*P))


with (DOC / "sites.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "source_line",
            "map_key",
            "group",
            "site_label",
            "source",
            "licence",
            "licence_text",
        ]
    )
    for i in LINES:
        k = KEY.get(i)
        w.writerow(
            [
                i,
                key(k),
                group(k),
                name(k),
                "Microsoft Global ML Building Footprints · Greece 122100332 · 2026-08-13",
                "CDLA-Permissive-2.0",
                "CDLA-Permissive-2.0.txt",
            ]
        )


def base():
    sea = "#c3dada"
    shore = pts(features("osm/leros.geojson")[0]["geometry"]["coordinates"][0])
    # Clip the full island polygon to a rectangle outside the sheet.
    for dim, edge, sgn in ((0, -60, 1), (1, -60, 1), (0, 1140, -1), (1, 780, -1)):
        P = shore
        shore = []
        for a, b in zip(P[-1:] + P[:-1], P):
            inside = lambda p: sgn * (p[dim] - edge) >= 0
            if inside(a) != inside(b):
                t = (edge - a[dim]) / (b[dim] - a[dim])
                shore.append(tuple(round(u + t * (v - u), 1) for u, v in zip(a, b)))
            if inside(b):
                shore.append(b)
    coast = path(shore, True)
    yield f'<rect width="1080" height="720" fill="{sea}"/>'
    for width in (37, 22, 9):
        yield f'<path d="{coast}" fill="none" stroke="#dbe9e5" stroke-width="{width}" stroke-linejoin="round"/>'
        yield f'<path d="{coast}" fill="none" stroke="{sea}" stroke-width="{width-2}" stroke-linejoin="round"/>'
    yield f'<path d="{coast}" fill="#eeeae0" stroke="#789e9b" stroke-width="1.1"/>'
    roads = {1: [], 3: [], 6: [], 9: []}
    for f in features("osm/roads.geojson"):
        t = f["properties"]["highway"]
        width = (
            1
            if t in ("path", "steps", "footway", "track", "cycleway", "pedestrian")
            else (
                3
                if t == "service"
                else 9 if t in ("primary", "secondary", "tertiary") else 6
            )
        )
        P = pts(f["geometry"]["coordinates"])
        run = []
        for a, b in zip(P, P[1:]):
            if nearby([a, b]):
                if not run:
                    run.append(a)
                run.append(b)
            elif run:
                roads[width].append(path(run))
                run = []
        if run:
            roads[width].append(path(run))
    for casing in [True, False]:
        for width, paths in roads.items():
            if not paths:
                continue
            col = "#d3d1c6" if casing else "#fffdf7"
            thickness = width + (1 if casing else 0)
            yield f'<path d="{"".join(paths)}" fill="none" stroke="{col}" stroke-width="{thickness}" stroke-linejoin="round" stroke-linecap="round"/>'
    yield '<g stroke-linejoin="round">'
    for i in sorted(LINES, key=lambda n: KEY.get(n, 0)):
        k = KEY.get(i)
        col = COLOURS[group(k)]
        edge = "#657a72" if not k else "white"
        sw = 0.45 if not k else 0.9
        yield f'<path data-ms="{i}" data-key="{key(k)}" fill="{col}" stroke="{edge}" stroke-width="{sw}" d="{path(shapes[i],True)}"/>'
    yield "</g>"
    yield '<g font-family="Helvetica Neue,Arial,sans-serif" text-anchor="middle">'
    for k, (x, y) in enumerate(BADGES, 1):
        col = COLOURS[group(k)]
        a, b = centre(k)
        yield f'<g data-key="{key(k)}" data-group="{group(k)}" data-name="{escape(name(k))}">'
        # Short lines end inside the outline, with no extra fabricated geometry.
        for stroke, w in [("#fffdf5", 2.6), (col, 1.25)]:
            yield f'<path d="M{a:.1f},{b:.1f} L{x},{y}" stroke="{stroke}" stroke-width="{w}"/>'
        yield f'<circle cx="{x}" cy="{y}" r="11" fill="{col}" stroke="#fffdf5" stroke-width="1.8"/>'
        yield f'<text x="{x}" y="{y+4}" fill="white" font-size="11" font-weight="700">{key(k)}</text></g>'
    yield """<g fill="#193c3e" transform="translate(47 51)">
<text y="-18" font-weight="700" font-size="14">N</text>
<path d="M0,-11L-8,19L0,13L8,19Z" fill="none" stroke="#193c3e" stroke-width="1.4"/><path d="M0,-11L-8,19L0,13Z"/></g>
<text x="585" y="606" font-family="Georgia,serif" font-style="italic" font-size="26" letter-spacing="4" fill="#365f63">Lakki Bay</text>
<g fill="#173b3c" transform="translate(485,665)" font-size="13" font-weight="500">
<path d="M0,0h200v5H0Z" fill="#fffdf7" stroke="#173b3c"/>
<path d="M0,0h50v5H0ZM100,0h50v5h-50Z"/><text y="-7">0</text><text x="100" y="-7">100</text><text x="200" y="-7">200 m</text></g></g>"""


# A single drawing supplies both the embedded plan and the full printable SVG.
drawing = "\n".join(base())
names = ["Officers", "Non-commissioned officers", "Workers", "Civic and military"]
ranges = [(1, 4), (5, 10), (11, 15), (16, 24)]


def sheet():
    yield """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 1160" width="1140" height="1160" font-family="Arial, sans-serif" fill="#173334">
<title>Portolago · Lakki | The buildings</title>
<desc>Map of the north shore of Lakki Bay, Leros. Keys 01–15 identify residential sites, 16–24 civic and military sites. Other footprints appear in grey.</desc>
<rect width="1140" height="1160" fill="#f9f6ee"/>
<text x="30" y="51" font-size="37" font-family="Georgia,serif">Portolago · Lakki</text>
<text x="1110" y="46" text-anchor="end" font-size="15" letter-spacing="2">LEROS   /   329 FOOTPRINTS</text>
<svg x="30" y="70" viewBox="0 0 1080 720" width="1080" height="720" overflow="hidden">"""
    yield drawing
    yield "</svg>"
    for col, (lo, hi) in enumerate(ranges):
        x = 30 + col * 270
        colour = COLOURS[group(lo)]
        yield f'<g fill="{colour}"><rect x="{x}" y="810" width="252" height="2"/><text x="{x}" y="837" font-size="17" font-weight="bold">{names[col]}</text></g>'
        for j, k in enumerate(range(lo, hi + 1)):
            y = 862 + 20 * j
            yield f'<text x="{x}" y="{y}" font-size="15"><tspan fill="{colour}" font-weight="bold">{key(k)}</tspan><tspan x="{x+34}">{name(k).split(" · ")[-1]}</tspan></text>'
    yield """<g font-size="13.5">
<text x="30" y="1067">Grey shapes are unassigned footprints. The numbers identify approximate historical sites on a modern map.</text>
<text x="30" y="1089">An outline may show part of a building, a later addition or a replacement. The numbered locations do not establish what survives.</text>
<text x="30" y="1120">© OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright   /   Microsoft Global ML Building Footprints · CDLA Permissive 2.0</text>
<text x="30" y="1141">Portolago · Leros   /   ConFrantzeskos and contributors · CC BY-SA 4.0   /   conFrantzeskos.github.io/Portolago-Leros/buildings.html</text>
</g>"""
    yield "<metadata>" + escape(
        (DOC / "CDLA-Permissive-2.0.txt").read_text()
    ) + "</metadata></svg>"


single = "\n".join(sheet())
ET.fromstring(single)
(DOC / "atlas-map.svg").write_text(single, encoding="utf-8")
html = (
    f"""<section class="container atlas" id="atlas" aria-labelledby="atlas-heading">
<h2 id="atlas-heading">The town in plan</h2>
<p class="atlas-lead">Find 15 residential sites and nine civic and military sites among 329 modern footprints. Choose a number on the plan or search by name or Microsoft source line.</p>
<div class="atlas-layout">
<figure>
<svg id="atlas-plan" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 720" role="img" aria-label="Lakki Bay, north up. The villas lie inland from the market, NCO housing to the north-east and workers’ housing to the west. All entries are available in the list.">
{drawing}
<circle id="atlas-ring" cx="0" cy="0" r="0" fill="none" stroke="#162322" stroke-width="2.6" vector-effect="non-scaling-stroke" pointer-events="none"/>
</svg>
<figcaption class="atlas-legend">"""
    + "".join(
        f'<a href="#{group(lo)}"><span style="background:{COLOURS[group(lo)]}">{key(lo)}–{key(hi)}</span> {names[i]}</a>'
        for i, (lo, hi) in enumerate(ranges)
    )
    + """</figcaption>
</figure>
<div id="atlas-panel" hidden>
<label for="atlas-search">Search footprints</label>
<input type="search" id="atlas-search" placeholder="Type B, market, MS3222…" autocomplete="off">
<div class="atlas-row"><output id="atlas-total" for="atlas-search"></output><button type="button" id="atlas-reset">Reset</button></div>
<select id="atlas-list" size="8" aria-label="Matching footprints"></select>
<div id="atlas-info" aria-live="polite"></div>
<div class="atlas-row"><button type="button" id="atlas-zoom" disabled>Zoom in</button><button id="atlas-numbers" type="button" aria-pressed="true">Hide numbers</button></div>
</div>
</div>
<p class="note atlas-notes">Numbers mark approximate sites. Grey outlines carry no historical attribution. Two detections cover the Type B site and three cover the church. A match alone cannot establish how much of the original building survives.</p>
<p class="note atlas-notes">Coast and streets © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> (<a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>). Outlines from <a href="https://github.com/microsoft/GlobalMLBuildingFootprints">Microsoft Global ML Building Footprints</a> (<a href="CDLA-Permissive-2.0.txt">CDLA Permissive 2.0</a>).</p>
<div class="links"><a href="atlas-map.svg">Open the printable plan</a><a href="sites.csv" download>Download the footprint index (CSV)</a></div>
</section>
<script src="atlas-map.js" defer></script>"""
)
FRAGMENT.parent.mkdir(exist_ok=True, parents=True)
FRAGMENT.write_text(html, encoding="utf-8")
