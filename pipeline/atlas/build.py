"""Build the Portolago atlas in Blender 4.5 background mode."""

import csv, gzip, json, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from math import radians, degrees, atan2, sin, cos

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import civic, club, forms as f
from grid import utm

OUT = (
    Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    if "--" in sys.argv
    else ROOT / "work" / "Portolago_Atlas.blend"
)
if OUT.exists():
    raise FileExistsError("Choose a new destination for this study")
OUT.parent.mkdir(exist_ok=True, parents=True)
data = ROOT / "data" / "atlas"
reg = json.loads((data / "registration.json").read_text())
lib = json.loads(gzip.decompress((data / "components.json.gz").read_bytes()))
bpy.ops.wm.read_factory_settings(use_empty=True)
D = bpy.data
s = bpy.context.scene
s.name = "Portolago | architectural studies"
s.unit_settings.system = "METRIC"
s.world = D.worlds.new("Aegean light")
s.world.color = (0.56, 0.66, 0.78)
s.render.engine = "BLENDER_WORKBENCH"
s.render.resolution_x = 1600
s.render.resolution_y = 1000
s.render.resolution_percentage = 100
s.render.filepath = "//Frames/Atlas_"
s.render.fps = 24
s.display.shading.light = "STUDIO"
s.display.shading.studio_light = "paint.sl"
s.display.shading.color_type = "MATERIAL"
s.display.shading.show_cavity = True
s.display.shading.cavity_type = "WORLD"
s.display.shading.show_shadows = False
s.display.shading.show_specular_highlight = False
s.display.shading.background_type = "WORLD"
s.display.shading.show_object_outline = False
s["Source"] = (
    "See data/atlas and docs/sites.csv. Original creative work CC BY-SA 4.0, geographic data retain their terms."
)
s["Grid"] = (
    "Local metres east and north from UTM 35N E484248.950103 N4113389.371344. Level diagram, no height datum."
)
s["Attribution"] = (
    "© OpenStreetMap contributors (ODbL 1.0) and Microsoft Global ML Building Footprints (CDLA Permissive 2.0)"
)
s["Limits"] = (
    "Historical design studies in a modern street plan. X1 to X4 shown separately. Model extents are approximate."
)
s["Guide"] = (
    "Camera view • jump through timeline markers to visit each site. Switch off the Context collection for clear silhouettes."
)
objects = {}
swatches = {
    "plaster": "f8eed9",
    "trim": "fff9ed",
    "wood": "794739",
    "glass": "244354",
    "shadow": "122632",
    "metal": "285356",
    "terracotta": "c87a5f",
    "tile": "b85336",
    "ochre": "d2a668",
    "stone": "cbb898",
    "roof": "e0d5be",
    "ground": "e9ddc4",
    "road": "bda788",
    "sea": "64999e",
    "context": "dac9af",
    "blue": "719caa",
    "paving": "ded0b6",
    "green": "657f66",
}
mats = {}
for key, code in swatches.items():
    m = D.materials.new("Portolago • " + key)
    m.diffuse_color = tuple((i / 255) ** 2.2 for i in bytes.fromhex(code)) + (1,)
    m.roughness = 0.84
    mats[key] = m


def collection(label):
    c = D.collections.new(label)
    s.collection.children.link(c)
    return c


def mesh(c, label, vs, fs, mat):
    name = c.name[:2] + " • " + label
    m = D.meshes.new(name)
    m.from_pydata(vs, [], fs)
    m.update()
    if m.validate(verbose=False):
        print("Check input loop", label, flush=True)
    m.materials.append(mats[mat])
    o = D.objects.new(name, m)
    c.objects.link(o)
    return o


def flush(c):
    for (label, mat), (vs, fs) in f.parts.items():
        if fs:
            mesh(c, label, vs, fs, mat)
    f.parts.clear()


def studied(src, shift=(0, 0, 0)):
    for b in lib[src]:
        name = b["name"]
        if name.startswith("Cinema front entrance support"):
            x, y = [sum(v) / len(v) for v in list(zip(*b["pts"]))[:2]]
            f.cyl("Entrance shafts", x, y, 0.48, 0.184, 4.58, "stone")
            continue
        a = b["mats"][0].split(" | ")[-1]
        mat = {
            "frame": "trim",
            "pane": "glass",
            "opening": "glass",
            "dark_metal": "metal",
            "pale_blue_edge": "blue",
            "floor": "paving",
            "floor_stone": "stone",
            "interior": "shadow",
            "historical_canonica": "plaster",
            "pale_joinery": "trim",
            "pale_trim": "trim",
            "blue_observed": "blue",
            "red_vault_observed": "tile",
            "rail": "metal",
            "cream": "plaster",
        }.get(a, a if a in mats else "plaster")
        if src == "Poseidonio" and mat == "trim":
            mat = "ochre"
        vs = [tuple(t - l for t, l in zip(pt, shift)) for pt in b["pts"]]
        if src == "Church" and name == "Belfry lintel":
            # End the lintel at the two uprights. Avoid coincident outer faces.
            vs = [(max(-1.43, min(1.43, x)), y, z) for x, y, z in vs]
        f.emit(name.split(" | ", 1)[-1] if src == "Civic" else name, vs, b["fs"], mat)


def market(c):
    with D.libraries.load(str(ROOT / "blender" / "Market.blend"), link=False) as (a, b):
        b.scenes = list(a.scenes)
    src = b.scenes[0]
    window = bpy.context.window
    window.scene = src
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    originals = [
        o
        for o in bpy.context.visible_objects
        if o.type == "MESH" and not o.hide_render and max(o.dimensions) < 200
    ]
    colors = {}
    for o in originals:
        e = o.evaluated_get(dg)
        m = D.meshes.new_from_object(e, preserve_all_data_layers=False, depsgraph=dg)
        m.transform(e.matrix_world.copy())
        for i, old in enumerate(m.materials):
            if old not in colors:
                mat = D.materials.new("Market • " + (old.name if old else "stone"))
                mat.diffuse_color = (
                    old.diffuse_color[:] if old else mats["stone"].diffuse_color[:]
                )
                colors[old] = mat
            m.materials[i] = colors[old]
        obj = D.objects.new("16 • " + o.name, m)
        c.objects.link(obj)
    window.scene = s
    for scene in b.scenes:
        D.scenes.remove(scene)


camgroup = collection("Views | 28 plates")


def camera(c, text, az, elev, wide=None):
    pts = [o.matrix_world @ Vector(p) for o in c.objects for p in o.bound_box]
    a = radians(az)
    e = radians(elev)
    d = Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))
    rot = (-d).to_track_quat("-Z", "Y")
    xyz = list(zip(*[rot.inverted() @ p for p in pts]))
    ctr = rot @ Vector([(min(p) + max(p)) / 2 for p in xyz])
    w = max((max(p) - min(p)) * q for p, q in zip(xyz, (1, 1.6)))
    cd = D.cameras.new(text)
    cd.type = "ORTHO"
    cd.ortho_scale = w * (wide or 1.18)
    cd.clip_end = 2500
    o = D.objects.new("View " + text, cd)
    camgroup.objects.link(o)
    o.rotation_euler = rot.to_euler()
    o.location = ctr + max(130, w * 2) * d
    marker = s.timeline_markers.new(text, frame=len(s.timeline_markers) * 72 + 1)
    marker.camera = o
    return o


def add(key, name, xy, angle, make, pages, level, az=-32, elev=26):
    label = key + "  " + name
    c = collection(label)
    objects[key] = c
    c["PDF pages"] = pages
    c["Evidence"] = level
    c["Position"] = (
        "Drawing board only"
        if key.startswith("X")
        else "Approximate, see the atlas site register"
    )
    c["Angle from east"] = angle
    c["Origin"] = list(map(float, xy))
    if key == "16":
        market(c)
    else:
        make()
    flush(c)
    bpy.context.view_layer.update()
    x, y = xy
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(radians(angle), 4, "Z")
    for o in c.objects:
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    camera(c, label, angle + az, elev)
    print(label, len(c.objects), flush=True)


for i, r in enumerate(reg["officers"]["sites"]):
    t = r["type"]
    fn = (lambda: studied("INCIS", (13, 10.5, 0))) if t == "A" else (lambda: f.villa(t))
    add(
        "0" + str(i + 1),
        "Villa " + t,
        r["mapped_xy"],
        103.613 if t == "A" else -76.387,
        fn,
        "260–261",
        (
            "Type A architectural plan and elevations"
            if t == "A"
            else "Site plan and inferred elevations"
        ),
        -34 if i != 1 else 31,
        32,
    )
for i, r in enumerate(reg["nco"]["sites"]):
    t = ["1", "3", "1.3", "3", "1", "1"][i]
    dx, dy = r["plan_outward_xy"]
    add(
        "%02d" % (i + 5),
        "Palazzina " + t + " • " + r["sheet_position"],
        r["mapped_xy"],
        degrees(atan2(dx, -dy)),
        lambda: f.apartments(t),
        "262–263",
        (
            "Site plan, type study. Street orientation disputed at 09."
            if i == 4
            else "Site plan, family interpretation from Types 1.3 and 3"
        ),
        [34, -32, -145, 143, -49, 9][i],
        [23, 23, 26, 27, 23, 16][i],
    )
for i, r in enumerate(reg["workers"]["sites"]):
    dx, dy = r["plan_outward_xy"]
    add(
        str(i + 11),
        "Case operaie • " + r["sheet_position"],
        r["mapped_xy"],
        degrees(atan2(dx, -dy)),
        lambda: f.worker([0, 1, 0, 2, 2][i]),
        "259",
        "Site plan and side photograph. Variant distribution inferred.",
        [-44, 30, 143, -14, -130][i],
        [25, 20, 27, 17, 25][i],
    )
add(
    "16",
    "Mercato di Portolago",
    (2733.4266, -3842.8369),
    10.54,
    None,
    "284–285",
    "Separate market study, mixed periods",
    -37,
    38,
)
add(
    "17",
    "Cinema Teatro • Albergo Roma",
    (2748, -3896),
    191.8,
    lambda: studied("Cinema", (0, 0, -0.2)),
    "252–253, 276–277",
    "Original plan and elevations, provisional scaling",
    146,
    26,
)
add(
    "18",
    "Scuola elementare",
    (2932, -3963),
    0,
    lambda: studied("School", (2932, -3963, 1.427)),
    "295–296",
    "Elevation, photographs and provisional court",
    26,
    33,
)
add(
    "19",
    "San Francesco • Agios Nikolaos",
    (2853.66153, -3781.38311),
    30.067,
    lambda: studied("Church", (0, 0, 0.02)),
    "272–273",
    "Original plan and elevations, provisional annex",
    -29,
    19,
)
add(
    "20",
    "Ospedale della Marina",
    (2222.865, -3719.658),
    28.4,
    civic.hospital,
    "288",
    "Court interpretation with postwar evidence",
    -32,
    35,
)
add(
    "21",
    "Caserma Marinai • Poseidonio",
    (2363.2, -4035.5),
    5.96,
    lambda: studied("Poseidonio", (0, 6.69, -0.1)),
    "267, 269",
    "Upper plan and elevation, provisional scale, incomplete rear",
    -22,
    19,
)
add(
    "22",
    "Municipio • Civic corner",
    (2675, -3898.9),
    0,
    lambda: studied("Civic", (2675, -3898.9, 3.50174)),
    "287, 291",
    "Surviving component without the lost wing",
    52,
    24,
)
add(
    "23",
    "Dogana • Capitaneria di porto",
    (2873.1, -3936.7),
    -11.45,
    f.customs,
    "279",
    "Developed elevation. Rear, depth and corner angle inferred.",
    -29,
    23,
)
add(
    "24",
    "Caserma Regina",
    (2576.214, -3606.221),
    101.8408,
    civic.regina,
    "268, 270",
    "Principal range only, elevation study",
    -28,
    20,
)
for i, (name, fn) in enumerate(
    [
        ("Villino • project", f.proposal),
        ("Casa Lulludi", lambda: f.shops("Lulludi")),
        ("Casa Pampafinco", lambda: f.shops("Pampafinco")),
        ("Villa Apostolidi • Circolo degli ufficiali", club.villa),
    ]
):
    add(
        "X" + str(i + 1),
        name,
        (2380 + 50 * i, -3275),
        0,
        fn,
        ["263", "299", "299", "278"][i],
        (
            "Lost villa, side elevation with proposed wing"
            if i == 3
            else "Unplaced project, no assigned map address"
        ),
        -21 if i == 3 else -29,
        16 if i == 3 else 23,
    )
c = collection("Context | modern shoreline and streets")
c["Source"] = "© OpenStreetMap contributors, openstreetmap.org/copyright • ODbL 1.0"


def layer(name):
    return json.loads((ROOT / "data/island" / name).read_text())["features"]


coast = [utm(*p) for p in layer("osm/leros.geojson")[0]["geometry"]["coordinates"][0]][
    :-1
]
f.poly("Leros • flat datum", coast, -0.4, 0.398, "ground")
f.box("Sea", 2600, -3900, -0.72, 2000, 1200, 0.20, "sea")
for r in layer("osm/roads.geojson"):
    pts = [utm(*p) for p in r["geometry"]["coordinates"]]
    for a, b in zip(pts, pts[1:]):
        if all(2040 < x < 3150 and -4100 < y < -3500 for x, y in [a, b]):
            f.wall(
                "Streets • indicative width",
                a,
                b,
                -0.001,
                (
                    3.8
                    if r["properties"]["highway"]
                    in (
                        "primary",
                        "secondary",
                        "residential",
                        "tertiary",
                        "unclassified",
                    )
                    else 1.7
                ),
                0.0009,
                "road",
            )
f.box("Unplaced • study table", 2455, -3275, -0.22, 208, 41, 0.22, "paving")
flush(c)
c = collection("Context | footprints for comparison")
c["Source"] = (
    "Microsoft CDLA Permissive 2.0 • buildings on the site map with no attribution"
)
with (ROOT / "docs/sites.csv").open() as file:
    other = {int(r["source_line"]) for r in csv.DictReader(file) if not r["map_key"]}
for r in layer("microsoft/footprints.geojson"):
    if r["properties"]["source_line"] in other:
        pts = [utm(*p) for p in r["geometry"]["coordinates"][0]][:-1]
        f.band("Unattributed outlines", pts + pts[:1], 0.001, 0.26, 0.005, "context")
flush(c)
s.frame_end = 72 * len(s.timeline_markers)
s.frame_start = 1
s.camera = s.timeline_markers[0].camera
s.frame_set(1)
s.view_settings.view_transform = "Standard"
s.render.image_settings.file_format = "PNG"
for screen in D.screens:
    for area in screen.areas:
        for panel in area.spaces:
            if panel.type == "FILE_BROWSER" and panel.params:
                # Clear any previous home directory from the fixed-length field.
                panel.params.directory = b"/" * 128
                panel.params.directory = b"//"
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.clip_end = 4000
            space.shading.color_type = "MATERIAL"
            space.shading.show_cavity = True
            space.overlay.show_overlays = False
            space.region_3d.view_perspective = "CAMERA"
            space.region_3d.view_location = Vector((2675, -3701, 0))
            space.region_3d.view_distance = 37
for _ in range(4):
    D.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)
