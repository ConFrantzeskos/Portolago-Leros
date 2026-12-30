"""Assemble Leros on the released Lakki_Town terrain. Blender 4.5 LTS.

blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
    blender/Lakki_Town.blend -P pipeline/atlas/island.py -- work/Leros.blend
"""

import csv, json, sys, hashlib
from pathlib import Path
from math import cos, sin, radians, atan2, degrees, dist, ceil
from statistics import median
from collections import defaultdict
import bpy, bmesh
from mathutils import Matrix, Vector, geometry
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from align import coordinates, sites, ROOT, DATA
from grid import utm
from terrain import fill
import forms as f
import door, rossetti, mirror, poseidonio, temenia, platanos, warehouse, gonia, shops, mansion, colonnade

D = bpy.data
s = bpy.context.scene
OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if OUT.exists():
    raise FileExistsError(OUT)
OUT.parent.mkdir(parents=True, exist_ok=True)
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest() == next(
    r.split()[0]
    for r in (ROOT / "SHA256SUMS").read_text().splitlines()
    if r.endswith("  Lakki_Town.blend")
)
assert len(s.timeline_markers) == 15 and len(s.objects) == 14324
s.name = "Leros | Buildings and landscape"
s["Grid"] = (
    "Metres east and north from EPSG:32635 E484248.950103 N4113389.371344. Z is model grade only."
)
s["Guide"] = (
    "Frames 1–12961 original route. From 13001 use Next Marker for individual sites. See docs/island.geojson."
)
s["Scope"] = (
    "Architectural studies from different years. Hidden groups for uncertain reconstructions and superseded context."
)
s["Credit"] = (
    "Portolago Leros CC BY-SA 4.0 • © OpenStreetMap contributors ODbL 1.0 • Microsoft Global ML Building Footprints CDLA Permissive 2.0"
)
s["Notice"] = (
    (ROOT / "data/island/README.md")
    .read_text()
    .split("> produced using ")[1]
    .replace("\n> ", " ")
    .strip()
)
s["Notice"] = "produced using " + s["Notice"]
s["Microsoft CDLA"] = (
    ROOT / "data/island/microsoft/CDLA-Permissive-2.0.txt"
).read_text()
s["Sources"] = "https://github.com/ConFrantzeskos/Portolago-Leros/tree/main/data/atlas"
s.unit_settings.system = "METRIC"
s.render.filepath = "//Frames/Leros_"
s.render.resolution_x = 1600
s.render.resolution_y = 900
s.render.resolution_percentage = 100
s.render.fps = 24
s.display.shading.color_type = "MATERIAL"
s.display.shading.light = "STUDIO"
s.display.shading.studio_light = "paint.sl"
s.display.shading.show_object_outline = False
s.display.shading.show_cavity = True
s.display.shading.cavity_type = "WORLD"
s.display.shading.show_specular_highlight = False
s.display.shading.show_shadows = False
s.display.shading.background_type = "WORLD"
tour = s.camera
s.timeline_markers[0].camera = tour


def group(name, parent=None):
    c = D.collections.new(name)
    (parent or s.collection).children.link(c)
    return c


def disable(c):
    c.hide_render = True
    s.view_layers[0].layer_collection.children[c.name].exclude = True


def library(name, keys, parent):
    with D.libraries.load(str(ROOT / "blender" / name), link=False) as (src, dst):
        dst.collections = [n for n in src.collections if n.split("  ")[0] in keys]
    result = {}
    # Appending directly leaves a weak reference to the build machine's
    # filesystem. Copy local datablocks including materials and purge donors.
    materials = {}
    for src in dst.collections:
        label = src.name
        src.name = "Donor"
        c = group(label, parent)
        for key in src.keys():
            c[key] = src[key]
        for obj in src.objects:
            assert obj.type == "MESH" and not obj.parent
            ob = obj.copy()
            ob.data = obj.data.copy()
            for i, m in enumerate(obj.data.materials):
                if m not in materials:
                    caption = m.name
                    m.name = "Donor"
                    local = m.copy()
                    local.name = caption
                    materials[m] = local
                ob.data.materials[i] = materials[m]
            c.objects.link(ob)
        result[label.split("  ")[0]] = c
    for _ in range(4):
        D.orphans_purge(do_recursive=True)
    print(
        "Local",
        name,
        list(D.libraries),
        len(bpy.utils.blend_paths(absolute=False, packed=True)),
        flush=True,
    )
    assert set(result) == set(keys), (name, result.keys())
    bpy.context.view_layer.update()
    return result


def material(m):
    if m not in colours:
        colour = D.materials.get("Portolago • " + m)
        if not colour:
            colour = D.materials.new("Island • " + m)
            colour.diffuse_color = tuple(
                (v / 255) ** 2.2
                for v in bytes.fromhex(
                    {
                        "green": "47624c",
                        "context": "cfbfa5",
                        "blue": "427997",
                        "ground": "e9ddc4",
                        "low": "94b5bb",
                        "iron": "413d38",
                        "cement": "c9c1b5",
                        "mortar": "a79886",
                    }[m]
                )
            ) + (1,)
        colours[m] = colour
    return colours[m]


def make(c, draw, transform=lambda x, y, z: (x, y, z)):
    assert not f.parts
    draw()
    for (name, m), (vs, fs) in f.parts.items():
        me = D.meshes.new(name)
        me.from_pydata([transform(*v) for v in vs], [], fs)
        me.update()
        assert not me.validate(), name
        me.materials.append(material(m))
        ob = D.objects.new(c.name.split()[0] + " • " + name, me)
        c.objects.link(ob)
    f.parts.clear()


def transform(x, y, angle, px=0, py=0):
    a = radians(angle)
    return lambda u, v, z: (
        x + (u - px) * cos(a) - (v - py) * sin(a),
        y + (u - px) * sin(a) + (v - py) * cos(a),
        z,
    )


def pts(c):
    return [
        o.matrix_world @ Vector(v)
        for o in c.objects
        if o.type == "MESH"
        for v in o.bound_box
    ]


def hull(c):
    # Project the low part of the building, omitting roof and balcony overhangs.
    points = []
    for ob in c.objects:
        if ob.type != "MESH":
            continue
        if min((ob.matrix_world @ Vector(p)).z for p in ob.bound_box) > 0.75:
            continue
        for v in ob.data.vertices:
            p = ob.matrix_world @ v.co
            if p.z <= 0.75:
                points.append((round(p.x, 3), round(p.y, 3)))
    points = sorted(set(points))
    assert len(points) >= 3, c.name
    return [points[i] for i in geometry.convex_hull_2d(points)]


terrain = D.objects["Terrain display 00001"]
# The town scene has no ground in a patch north of Gourna.
assert fill(terrain), "Expected the known gap in the released terrain"
base = BVHTree.FromObject(terrain, bpy.context.evaluated_depsgraph_get())


def height(x, y, tree=base):
    hit = tree.ray_cast((x, y, 600), (0, 0, -1), 700)[0]
    return hit.z if hit else None


def sample(polygon):
    edges = list(zip(polygon, polygon[1:] + polygon[:1]))
    for a, b in edges:
        steps = max(1, ceil(dist(a, b) / 2))
        for i in range(steps):
            yield tuple(x + (y - x) * i / steps for x, y in zip(a, b))


def altitude(x, y):
    z = height(x, y)
    if z is None:
        z = median(
            v
            for i in (-2, 0, 2)
            for j in (-2, 0, 2)
            if (v := height(x + i, y + j)) is not None
        )
    return z


# The survey edges taper. Preserve their four independent points.
BARRACKS = [
    (2331.9091, -4032.62404),
    (2392.77795, -4025.78792),
    (2394.47579, -4040.72989),
    (2333.61365, -4047.62560),
]


def mid(p):
    return tuple(sum(u) / len(u) for u in zip(*p))


def facade(x, y, z):
    nw, ne, se, sw = BARRACKS
    u, v = x / 50 + 0.5, y / 16.5 + 0.5
    return (
        *[
            (1 - u) * ((1 - v) * a + v * b) + u * ((1 - v) * c + v * d)
            for a, b, c, d in zip(sw, nw, se, ne)
        ],
        z,
    )


def record(k, name, xy, angle, ids, status, evidence, note, cam=None, c=None):
    x, y = xy
    r = dict(
        key=k,
        name=name,
        x=round(x, 4),
        y=round(y, 4),
        z=round(altitude(x, y), 4),
        angle=round(angle, 4) if angle is not None else None,
        sources=list(ids),
        status=status,
        evidence=evidence,
        note=note,
        frame=None,
    )
    entries[k] = r
    if c:
        c["Site key"] = k
        c["Status"] = status
        c["Evidence"] = evidence
        c["Source note"] = "data/atlas/" + note
        c["MS source_line"] = ", ".join(map(str, ids))
        c["Anchor XY"] = [float(x), float(y)]
        if angle is not None:
            c["Grid rotation"] = float(angle)
        if cam:
            models[k] = c
            views[k] = cam
    return r


def new(
    k,
    name,
    p,
    a,
    ids,
    status,
    ev,
    note,
    cam,
    fn,
    local=False,
    origin=(0, 0),
    custom=None,
):
    c = group(k + "  " + name, inferred if status == "estimated" else extra)
    if local:
        make(c, fn, transform(*p, a, *origin))
    elif custom:
        make(c, fn, custom)
    else:
        make(c, fn)
    return record(k, name, p, a, ids, status, ev, note, cam, c)


native = list(s.objects)
colours = {}
entries = {}
models = {}
views = {}
libraryroot = group("A | Lakki • architecture")
extra = group("B | Fieldwork • identified sites")
inferred = group("C | Estimated positions • historical studies")
context = group("D | Named context • volumes and markers")
past = group("E | Lost sites • hypotheses only")
old = group("F | Replaced context • comparison only")
cameras = group("G | Site cameras")
reg = defaultdict(list)
for row in csv.DictReader((ROOT / "docs/sites.csv").open()):
    if row["map_key"]:
        reg[row["map_key"]].append(int(row["source_line"]))
atlas = library("Portolago_Atlas.blend", set(reg) - {"21"}, libraryroot)
directions = [
    -34,
    31,
    -34,
    -34,
    34,
    -32,
    -145,
    143,
    -49,
    9,
    -44,
    30,
    143,
    -14,
    -130,
    -37,
    146,
    26,
    -29,
    -32,
    0,
    52,
    -29,
    -28,
]
for k in sorted(atlas):
    c = atlas[k]
    angle = c["Angle from east"]
    note = "README.md"
    status = "disputed" if k == "09" else "estimated" if int(k) <= 15 else "matched"
    ev = c["Evidence"]
    if k in ("11", "12", "15"):
        note = "flats.md"
    if k == "11":
        ev = "Possible 1940 apartment block on Navarchou Ioannidi. Attribution provisional."
    if k == "12":
        ev = "Pre-damage reconstruction. A likely match for the bombed block. Extent and orientation provisional."
    if k == "15":
        ev = "Seaward Type A position. The variant and later alterations remain approximate."
    if k == "09":
        ev = "The street corner is identifiable. The entrance direction remains disputed."
    if status == "estimated" or k == "09":
        libraryroot.children.unlink(c)
        inferred.children.link(c)
    record(
        k,
        c.name.split("  ", 1)[1],
        c["Origin"],
        angle,
        reg[k],
        status,
        ev,
        note,
        (angle + directions[int(k) - 1], 36 if k < "16" else 32),
        c,
    )
    del c["Position"]

# Current photographic roofline, on the government survey, in place of the earlier design.
new(
    "21",
    "Caserma Marinai • Poseidonio",
    mid(BARRACKS),
    degrees(atan2(6.89571, 60.86214)),
    [25003],
    "survey",
    "Survey points 5–8. Wings and central roof follow the harbour photographs. Height estimated.",
    "townnames.md",
    (-19, 21),
    poseidonio.build,
    custom=facade,
)
new(
    "25",
    "Grande Magazino",
    mid(warehouse.CORNERS),
    9.55,
    [30777],
    "survey",
    "Survey points 1–4. The roof covers only the seaward part. The truss spacing is estimated.",
    "townnames.md",
    (42, 24),
    warehouse.build,
)
new(
    "26",
    "Gonia • western customs office",
    (2272.659, -4068.959),
    23.73,
    [34099],
    "matched",
    "Three bays and a bracketed balcony. Probable earlier officers’ lodgings.",
    "townnames.md",
    (36, 22),
    gonia.customs,
)
new(
    "27",
    "Casa Rossa • officers’ guesthouse",
    (2218.985, -4105.149),
    39.45,
    [5617],
    "matched",
    "Four arches and a return loggia, with the rear inferred.",
    "townnames.md",
    (55, 24),
    gonia.casa_rossa,
)
new(
    "28",
    "Isidoreio • former ice works",
    (2408.932, -3959.155),
    8.11,
    [32897],
    "matched",
    "The later home incorporates the former ice works at ground level. Upper floors date from the conversion.",
    "townnames.md",
    (-38, 28),
    gonia.ice_factory,
)
new(
    "29",
    "Mattantou house • port authority",
    (2410.583, -3928.769),
    -23.187,
    [45855],
    "matched",
    "The stepped, five-sided stair marks the northern entrance. Height and rear wing inferred.",
    "flats.md",
    (143, 26),
    mansion.build,
)
new(
    "P",
    "Piperis • marine supplies",
    shops.PIPERIS_CENTRE,
    shops.PIPERIS_ANGLE,
    shops.PIPERIS_IDS,
    "matched",
    "Recessed corner with two portholes. Shop divisions and canopy radius inferred.",
    "shops.md",
    (-111, 32),
    shops.piperis,
)
new(
    "S",
    "Pyrovolikos • National Bank",
    shops.SUPERMARKET_CENTRE,
    shops.SUPERMARKET_ANGLE,
    shops.SUPERMARKET_IDS,
    "matched",
    "Three columns at the curved entrance. The two businesses share one detection.",
    "shops.md",
    (-38, 27),
    shops.supermarket,
)
new(
    "P1",
    "Platanos • town hall and library",
    platanos.FRONT,
    platanos.ANGLE,
    [44918],
    "matched",
    "Two fronts on one short edge of the square. Party wall and depth estimated.",
    "platanos.md",
    (161, 24),
    platanos.build,
)
new(
    "F1",
    "Agia Marina • Regia Dogana",
    (2701.3723, -1034.2274),
    239.9593,
    [32698],
    "matched",
    "Doorway only. About five metres from the stair side, with a plain backing volume.",
    "outliers.md",
    (228, 16),
    door.build,
    True,
    (0, 0.50),
)
new(
    "F2",
    "Lepida • Rossetti headquarters",
    (3162.446, -5356.955),
    166.167,
    [45866, 22338],
    "matched",
    "Photo elevation at the combined roof centre. Independent plan check within 1.23 m.",
    "outliers.md",
    (148, 22),
    rossetti.build,
    True,
    (0, 4.62),
)
new(
    "F4",
    "Monte Patella • acoustic mirror",
    (-264.071, -4513.553),
    0,
    [31967],
    "matched",
    "Three sectors, approximately 18 m across. Approximate image centre and nominal north.",
    "outliers.md",
    (154, 48),
    mirror.build,
    True,
)
# Midpoint of the northwest face of MS1765, from the two roof vertices.
new(
    "A3",
    "Agia Marina • Malachieio kindergarten",
    (2764.1041, -1307.8404),
    -147.16055,
    [1765],
    "matched",
    "Ten square columns face the street. The portico follows photographs. Heights and returns are inferred.",
    "colonnade.md",
    (-126, 24),
    colonnade.build,
    True,
)
new(
    "D6",
    "Temenia • cemetery gate",
    (3414.686, -3848.716),
    -19.086,
    [],
    "estimated",
    "Estimated on the centreline of the earlier enclosure. The approach is offset.",
    "temenia.md",
    (-39, 26),
    temenia.gate,
    True,
)
new(
    "D7",
    "Temenia • cemetery chapel",
    (3431.198, -3800.992),
    -19.086,
    [],
    "estimated",
    "Illustrative position along the same axis. The chapel has been altered.",
    "temenia.md",
    (-40, 27),
    temenia.chapel,
    True,
)
bpy.context.view_layer.update()
print("Attached", len(models), "sites", flush=True)

# Old proxies stay available in a disabled comparison layer. Names on the
# released town objects use negative Microsoft and positive OSM identifiers.
ids = {-i for r in entries.values() for i in r["sources"]} | {997196072, -41078, -8467}


def source_id(o):
    return int(o.name.split("| ID ")[-1]) if "| ID " in o.name else None


def move(o, c):
    for p in list(o.users_collection):
        p.objects.unlink(o)
    c.objects.link(o)


named = {
    "A1": (
        355367335,
        981,
        "Archaeological Museum • old school",
        "The museum and former school occupy the same building.",
        "platanos.md",
    ),
    "A2": (
        -34374,
        34374,
        "Agia Marina • primary school",
        "School grounds confirmed. The wing dates have not been established.",
        "platanos.md",
    ),
    "H": (
        -23757,
        23757,
        "Hotel Artemis",
        "The name on the balcony identifies this frontage in a recent view.",
        "field.md",
    ),
}
targets = {v[0]: group(k + "  " + v[2], context) for k, v in named.items()}
orig = defaultdict(list)
for ob in native:
    src = source_id(ob)
    col = ob.users_collection[0].name[:2]
    if src in targets:
        move(ob, targets[src])
    elif src in ids or col in ("06", "07", "14", "16", "17", "18"):
        orig[col].append(ob)
for k, obs in sorted(orig.items()):
    c = group("Previous " + obs[0].users_collection[0].name, old)
    for ob in obs:
        move(ob, c)
disable(old)
print("Retired", sum(map(len, orig.values())), flush=True)

ms = {
    r["properties"]["source_line"]: [
        utm(*p) for p in r["geometry"]["coordinates"][0][:-1]
    ]
    for r in json.loads(
        (ROOT / "data/island/microsoft/footprints.geojson").read_text()
    )["features"]
}
for k, (oid, did, name, note, link) in named.items():
    c = targets[oid]
    assert len(c.objects)
    p = tuple((max(t) + min(t)) / 2 for t in zip(*ms[did]))
    record(k, name, p, None, [did], "context", note, link, c=c)

# Plain blocks complete the portal and the adjoining rear lots. They are
# omitted from camera framing and labelled separately from observed detail.
back = group("D | Neighbours and backing volumes", context)
make(back, platanos.remainder)
for ob in back.objects:
    ob.location.z = altitude(*platanos.FRONT) - 1.4
front = group("D | F1 • plain outline behind portal", context)
make(
    front, lambda: f.poly("Agia Marina • outline only", ms[32698], -1, 5.43, "plaster")
)

# Sample the *unmodified* release, avoid reading rooftops or water as ground.
patches = {}
for k, c in models.items():
    r = entries[k]
    p = hull(c)
    if k == "F1":
        points = ms[32698]
        p = [points[i] for i in geometry.convex_hull_2d(points)]
    if k == "F4":
        p = f.arc(r["x"], r["y"], 9.13, 0, 360, 48)[:-1]
    if k == "21":
        p = BARRACKS
    if k == "25":
        p = warehouse.CORNERS
    ps = list(sample(p))
    heights = [h for pt in ps if (h := height(*pt)) is not None and h >= 0]
    assert heights, k
    z = median(heights)
    if k == "F2":
        z = altitude(*transform(r["x"], r["y"], r["angle"], 0, 4.62)(0, -7, 0)[:2])
    if k == "F4":
        z = altitude(r["x"], r["y"]) - mirror.GRADE
    if k == "P1":
        z = altitude(*platanos.FRONT)
    if k == "16":
        z += 0.18
    # Terrain should meet the underside of the market's thick paving.
    datum = z - (0.18 if k == "16" else 0)
    r.update(
        z=round(z, 4),
        grade=round(datum, 4),
        terrain_range=[round(min(heights), 3), round(max(heights), 3)],
    )
    patches[k] = (p, datum)
    c["Model zero"] = float(z)
    for o in c.objects:
        o.location.z += z
    if k == "F1":
        for o in front.objects:
            o.location.z = z
    print(k, "grade", round(datum, 2), "range", r["terrain_range"], len(p), flush=True)


# Local refinement gives a flat seat to masonry on sloping DSM cells. Retain
# shared edges, the unmodified coastline and the surrounding relief. Subdivide
# only long edges within the neighbourhood of a footprint, plus transition.
def box(p, d):
    return np.array([min(a) - d for a in zip(*p)]), np.array(
        [max(a) + d for a in zip(*p)]
    )


def refine(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    for step in range(6):
        bm.verts.index_update()
        v = np.array([v.co[:] for v in bm.verts])
        edges = list(bm.edges)
        idx = np.array([(e.verts[0].index, e.verts[1].index) for e in edges])
        a, b = v[idx[:, 0], :2], v[idx[:, 1], :2]
        length = np.linalg.norm(a - b, axis=1)
        near = np.zeros(len(edges), dtype=bool)
        low, hi = np.minimum(a, b), np.maximum(a, b)
        for k, (p, _) in patches.items():
            l, u = box(p, 5)
            near |= (
                (low[:, 0] < u[0])
                & (low[:, 1] < u[1])
                & (hi[:, 0] > l[0])
                & (hi[:, 1] > l[1])
                & (length > (1.25 if k in ("F4", "F2") else 1.8))
            )
        selected = [edges[i] for i in np.flatnonzero(near)]
        if not selected:
            break
        print("Refine", step, len(selected), flush=True)
        bmesh.ops.subdivide_edges(bm, edges=selected, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me)
    bm.free()
    me.update()


def seat(verts, patch, level, k, inner=False):
    # Convex support polygon. A signed distance controls the transition
    # across a short apron. No relocation of x or y, or of coastal vertices.
    p = np.asarray(patch)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)) < 0:
        p = p[::-1]
    fade = 5.0 if k in ("F2", "20", "24", "25") else 3.25
    pad = 1.6 if k in ("F4", "F2") else 2.2
    if inner:
        fade, pad = 0.5, 1.65
    l, u = box(p, fade + pad)
    ids = np.flatnonzero(
        (verts[:, 0] > l[0])
        & (verts[:, 0] < u[0])
        & (verts[:, 1] > l[1])
        & (verts[:, 1] < u[1])
        & (verts[:, 2] > 0.04)
    )
    if not ids.size:
        return
    xy = verts[ids, :2]
    a = p
    ab = np.roll(p, -1, axis=0) - a
    v = xy[:, None, :] - a
    edges = np.maximum(1e-8, np.linalg.norm(ab, axis=1))
    d = np.max((v[:, :, 0] * ab[:, 1] - v[:, :, 1] * ab[:, 0]) / edges, axis=1)
    t = np.clip((d - pad) / fade, 0, 1)
    t = t * t * (3 - 2 * t)
    verts[ids, 2] = verts[ids, 2] * t + (level - 0.012) * (1 - t)


refine(terrain.data)
vs = terrain.data.vertices
arr = np.empty(len(vs) * 3, dtype="f")
vs.foreach_get("co", arr)
arr = arr.reshape((-1, 3))
for k, (p, level) in patches.items():
    seat(arr, p, level, k)
# Settle adjacent pads a second time without overlapping transition aprons.
for k, (p, level) in patches.items():
    seat(arr, p, level, k, inner=True)
vs.foreach_set("co", arr.ravel())
terrain.data.update()
bpy.context.view_layer.update()
newbase = BVHTree.FromObject(terrain, bpy.context.evaluated_depsgraph_get())

# Preserve any original road offset after grading, never move bridges by
# snapping them to sea level. Nearby roads and pavements follow the grade.
for ob in native:
    if ob.users_collection[0].name[:2] not in ("13", "19"):
        continue
    if ob.matrix_world != Matrix.Identity(4):
        continue
    v = ob.data.vertices
    vv = np.empty(len(v) * 3, dtype="f")
    v.foreach_get("co", vv)
    vv = vv.reshape((-1, 3))
    if not len(vv) or vv[:, 1].min() > -900 or vv[:, 1].max() < -5600:
        continue
    selected = np.zeros(len(vv), dtype=bool)
    for p, level in patches.values():
        l, u = box(p, 10)
        selected |= (
            (vv[:, 0] > l[0])
            & (vv[:, 0] < u[0])
            & (vv[:, 1] > l[1])
            & (vv[:, 1] < u[1])
        )
    for i in np.flatnonzero(selected):
        x, y, z = vv[i]
        h, h2 = height(x, y), height(x, y, newbase)
        if h is not None and h2 is not None and h > 0:
            vv[i, 2] += h2 - h
    if selected.any():
        v.foreach_set("co", vv.ravel())
        ob.data.update()

# Report differences independently on the rim. Small site plinths mask residual
# seams in the coarse terrain model. They are excluded from the architectural count.
pads = group("D | Grade joints • illustrative", context)
for k, (p, level) in patches.items():
    delta = [z - level for pt in sample(p) if (z := height(*pt, newbase)) is not None]
    entries[k]["rim_delta"] = [round(min(delta), 3), round(max(delta), 3)]
    print("Rim", k, entries[k]["rim_delta"], flush=True)
    if k == "F4":
        continue
    make(
        pads,
        lambda: f.poly(
            k + " • joint",
            list(p),
            level + min(-0.16, min(delta) - 0.04),
            max(0.16, 0.04 - min(delta)),
            "paving",
        ),
    )


# The two points for Merikia are not a baseline for orienting the tunnel.
site = group("F3  Merikia • museum grounds only", context)
pin = D.objects.new("F3 • grounds, portal unlocated", None)
site.objects.link(pin)
pin.empty_display_type = "CIRCLE"
pin.empty_display_size = 10
xy = (1505.802, -4378.098)
pin.location = (*xy, altitude(*xy) + 0.1)
record(
    "F3",
    "Merikia • Tunnel War Museum",
    xy,
    None,
    [],
    "area",
    "Museum grounds only. The brick portal and nearby roofless pétanque court remain unplaced.",
    "outliers.md",
    c=site,
)

# Bring back the earlier lost-site hypotheses only on explicit request.
# These coincide with later fabric. The ring for T has no invented building.
lost = library(
    "Portolago_Lost_Sites.blend",
    {"X4", "22W", "D3", "T", "Ring • X4", "Ring • 22W", "Ring • D3"},
    past,
)
for item in sites():
    k = item["key"]
    name = item["title"]
    c = lost[k]
    r = record(
        k,
        name,
        item["xy"],
        item["angle"],
        [],
        "lost",
        item["evidence"],
        "drawings.md",
        c=c,
    )
    r["radius_m"] = item["radius_m"]
    for ob in c.objects:
        if k != "T":
            ob.location.z += r["z"]
    ring = c if k == "T" else lost["Ring • " + k]
    for ob in ring.objects:
        for v in ob.data.vertices:
            x, y, z = ob.matrix_world @ v.co
            ground = height(x, y, newbase)
            v.co.z += max(ground if ground is not None else -0.4, -0.4) + 0.09
        ob.data.update()
disable(past)
bpy.context.view_layer.update()


def view(label, centre, az, el, width, frame, depth=None):
    a, e = radians(az), radians(el)
    d = Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
    lens = D.cameras.new(label)
    lens.type = "ORTHO"
    lens.ortho_scale = width
    lens.clip_end = 20000
    camera = D.objects.new("Look • " + label, lens)
    cameras.objects.link(camera)
    camera.location = Vector(centre) + (depth or max(55, width * 1.2)) * d
    camera.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    m = s.timeline_markers.new(label, frame=frame)
    m.camera = camera
    return camera


def frame_view(k, frame):
    c = models[k]
    a, e = views[k]
    az, el = radians(a), radians(e)
    d = Vector((sin(az) * cos(el), -cos(az) * cos(el), sin(el)))
    q = (-d).to_track_quat("-Z", "Y")
    xyz = list(zip(*[q.inverted() @ v for v in pts(c)]))
    centre = q @ Vector([(max(t) + min(t)) * 0.5 for t in xyz])
    w = max((max(t) - min(t)) * r for t, r in zip(xyz, (1, 16 / 9)))
    r = entries[k]
    r["frame"] = frame
    r["parts"] = len(c.objects)
    r["bounds"] = [[round(op(t), 4) for t in zip(*pts(c))] for op in (min, max)]
    c["Frame"] = frame
    view(c.name, centre, a, e, w * 1.25, frame)
    print("Camera", k, frame, round(w * 1.25, 1), flush=True)


for num, k in enumerate(sorted(models)):
    frame_view(k, 13001 + 72 * num)
frame = 13001 + len(models) * 72
for title, centre, az, el, w in [
    ("Gonia • harbour", (2319, -4019, 5), -19, 27, 235),
    ("Lakki • market district", (2748, -3847, 9), -26, 42, 145),
    ("Leros • island", (93, -1870, 35), 0, 64, 28300),
]:
    view(title, centre, az, el, w, frame, depth=14000 if w > 10000 else None)
    frame += 72
s.frame_end = frame - 1
s.frame_set(s.frame_end + 1 - 3 * 72)
s["Guide"] += " Gonia, market and whole island at final three stops."
for screen in D.screens:
    for area in screen.areas:
        for panel in area.spaces:
            if panel.type == "FILE_BROWSER" and panel.params:
                panel.params.directory = b"/" * 128
                panel.params.directory = b"//"
        if area.type == "VIEW_3D":
            p = area.spaces.active
            p.clip_end = 42000
            p.shading.color_type = "MATERIAL"
            p.shading.show_cavity = True
            p.overlay.show_overlays = False
            p.region_3d.view_perspective = "CAMERA"
            p.region_3d.view_location = Vector((2675, -3701, 6))
            p.region_3d.view_distance = 43
for _ in range(4):
    D.orphans_purge(do_recursive=True)
for lib in list(D.libraries):
    assert not any(
        item.library == lib
        for item in [*D.meshes, *D.collections, *D.materials, *D.objects]
    )
    D.libraries.remove(lib)
print(
    "Links",
    list(D.libraries),
    list(D.texts),
    list(D.sounds),
    list(bpy.utils.blend_paths(absolute=False, packed=True))[:3],
    flush=True,
)
assert not D.libraries and not D.texts and not D.sounds
assert not bpy.utils.blend_paths(absolute=False, packed=True)
report = {
    "type": "FeatureCollection",
    "name": "Leros • island register",
    "attribution": s["Credit"],
    "sources": "https://github.com/ConFrantzeskos/Portolago-Leros/tree/main/data/island",
    "terms": "https://www.openstreetmap.org/copyright • https://cdla.dev/permissive-2-0/ • https://creativecommons.org/licenses/by-sa/4.0/",
    "grid": s["Grid"],
    "features": [],
}
for k in sorted(entries):
    r = entries[k]
    report["features"].append(
        dict(
            type="Feature",
            id=k,
            geometry=dict(type="Point", coordinates=coordinates(r["x"], r["y"])),
            properties=r,
        )
    )
(OUT.parent / "island.geojson").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n"
)
print("Saving", OUT, len(s.objects), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
