"""Build and inspect the historical overlay in the same local grid as the atlas."""

import sys
import csv
import json
from pathlib import Path
from math import sin, cos, radians, dist
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forms as f
from align import sites, ROOT, DATA, utm, compare
from drawings import palette

D = bpy.data


def municipal():
    """Two-storey hypothesis. The aerial looks towards a deep portico on the piazza."""
    f.box("Platform", 0, 0, 0, 17, 19.8, 0.31, "stone")
    f.box("Recessed ground floor", -1.55, 0, 0.31, 13.9, 19.6, 3.38, "plaster")
    f.box("Lower fascia", 0, 0, 3.69, 17, 19.8, 0.28, "trim")
    f.box("Upper range", 0, 0, 3.97, 16.92, 19.72, 3.43, "plaster")
    f.box("Flat roof", 0, 0, 7.40, 17, 19.8, 0.17, "trim")
    for y in [-9.44, -4.72, 0, 4.72, 9.44]:
        f.box("Piazza piers", 7.94, y, 0.31, 1.12, 0.84, 3.38, "plaster")
    # Two isolated lights flank a central group, as read from the aerial.
    for y in [-8, -2.2, 0, 2.2, 8]:
        f.light(8.46, y, 4.71, 1.32, 1.94, 2, 90)
    for y in [-7.08, -2.36, 2.36, 7.08]:
        f.light(5.4, y, 0.31, 2.7, 2.79, 4, 90, True)
    # Projecting balcony on the return, interpreted from the period street view.
    f.box("Seaward balcony", 4.92, -10.36, 3.82, 5.02, 1.18, 0.21, "stone")
    f.light(4.92, -9.86, 4.03, 3.16, 2.85, 4)
    f.light(4.92, -9.8, 0.31, 3.16, 3.04, 4, 0, True)
    for z in [4.28, 4.56, 4.86]:
        f.band(
            "Balcony rail",
            [(2.5, -9.86), (2.5, -10.86), (7.32, -10.86), (7.32, -9.86)],
            z,
            0.053,
            0.054,
            "metal",
        )
    for x in [2.5, 3.7, 4.91, 6.11, 7.32]:
        f.cyl("Rail posts", x, -10.86, 4.03, 0.034, 0.86, "metal")


def append(name, keys):
    with D.libraries.load(str(ROOT / "blender" / name), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.split("  ")[0] in keys]
    assert len(dst.collections) == len(keys)
    # Copy the local meshes to exclude Blender's weak append-source paths.
    groups = {}
    for original in dst.collections:
        title = original.name
        original.name = "Temporary"
        c = D.collections.new(title)
        for key in original.keys():
            c[key] = original[key]
        for ob in original.objects:
            me = D.meshes.new(ob.data.name)
            me.from_pydata(
                [tuple(v.co) for v in ob.data.vertices],
                [],
                [list(poly.vertices) for poly in ob.data.polygons],
            )
            me.update()
            mat = ob.data.materials[0]
            key = mat.name.split(" • ")[-1].split(".")[0]
            me.materials.append(
                D.materials.get("Site • " + key) or D.materials["Site • plaster"]
            )
            new = D.objects.new(ob.name, me)
            new.location = ob.location
            new.rotation_euler = ob.rotation_euler
            new.scale = ob.scale
            c.objects.link(new)
        groups[title.split("  ")[0]] = c
    return groups


def collect(name):
    c = D.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def flush(c):
    for (key, mat), (vs, fs) in f.parts.items():
        mesh = D.meshes.new(key)
        mesh.from_pydata(vs, [], fs)
        mesh.update()
        assert not mesh.validate(), key
        mesh.materials.append(D.materials["Site • " + mat])
        c.objects.link(D.objects.new(key, mesh))
    f.parts.clear()


def place(group, site, origin):
    def shift(x, y):
        return Matrix.Translation((x, y, 0))

    origin = [-x - y for x, y in zip(origin, site["pivot"])]
    M = (
        shift(*site["xy"])
        @ Matrix.Rotation(radians(site["angle"]), 4, "Z")
        @ Matrix.Scale(site["scale"], 4)
        @ shift(*origin)
    )
    for ob in group.objects:
        ob.matrix_world = M @ ob.matrix_world
    for k in list(group.keys()):
        del group[k]


def base():
    def layer(path):
        return json.loads((ROOT / "data/island" / path).read_text())["features"]

    ctx = collect("Coast and roads • OSM • modern")
    coast = [
        utm(*p)
        for p in layer("osm/leros.geojson")[0]["geometry"]["coordinates"][0][:-1]
    ]
    f.poly("Leros • flat ground", coast, -0.45, 0.38, "land")
    f.box("Sea", 2680, -3970, -0.58, 1600, 1100, 0.1, "water")
    for road_index, way in enumerate(layer("osm/roads.geojson")):
        line = [utm(*p) for p in way["geometry"]["coordinates"]]
        for a, b in zip(line, line[1:]):
            if (
                all(2190 < x < 3200 and -4200 < y < -3450 for x, y in (a, b))
                and dist(a, b) > 0.05
            ):
                f.wall(
                    "Road centre lines",
                    a,
                    b,
                    -0.068,
                    2.8,
                    0.005 + 0.00075 * (road_index % 19),
                    "road",
                )
    flush(ctx)
    c = collect("Comparison • modern outlines • Microsoft")
    with (ROOT / "docs/sites.csv").open() as h:
        keep = {int(r["source_line"]) for r in csv.DictReader(h)}
    for b in layer("microsoft/footprints.geojson"):
        if b["properties"]["source_line"] in keep:
            loop = [utm(*p) for p in b["geometry"]["coordinates"][0]]
            f.band("Modern outlines", loop, -0.045, 0.46, 0.015, "plan")
    flush(c)


def build(path):
    if path.exists():
        raise FileExistsError(path)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.name = "Portolago • Four historical sites"
    s["Grid"] = (
        "East and north in metres from E484248.950103 N4113389.371344 • UTM 35N • no vertical datum"
    )
    s["Guide"] = (
        "1 overview • 97 officers’ club • 193 seaward wing • 289 TEMI site • 385 Casa del Balilla. Rings indicate search areas."
    )
    s["Caution"] = (
        "Hypotheses only. Site positions, periods and heights differ. See data/atlas/drawings.md and alignment.json."
    )
    s["Credit"] = (
        "Original work CC BY-SA 4.0 • ConFrantzeskos and contributors. © OpenStreetMap contributors ODbL 1.0 and Microsoft CDLA Permissive 2.0."
    )
    s.world = D.worlds.new("Day")
    s.world.color = (0.8, 0.82, 0.86)
    s.unit_settings.system = "METRIC"
    s.render.engine = "BLENDER_WORKBENCH"
    s.render.resolution_x = 1600
    s.render.resolution_y = 1000
    s.render.resolution_percentage = 100
    s.render.filepath = "//Frames/Portolago_"
    s.render.fps = 24
    s.frame_end = 480
    s.display.shading.color_type = "MATERIAL"
    s.display.shading.show_cavity = True
    s.display.shading.show_specular_highlight = False
    s.display.shading.show_object_outline = False
    s.view_settings.view_transform = "Standard"
    for name, code in {
        **palette,
        "water": "598792",
        "land": "efe7d7",
        "road": "d2bda0",
        "plan": "948976",
        "war": "ac452e",
        "post": "087470",
    }.items():
        mat = D.materials.new("Site • " + name)
        mat.diffuse_color = tuple((v / 255) ** 2.2 for v in bytes.fromhex(code)) + (1,)
    base()
    groups = append("Portolago_Atlas.blend", ["X4", "22", "23", "17", "16"])
    groups.update(append("Portolago_Drawings.blend", ["D3"]))
    for c in groups.values():
        s.collection.children.link(c)
    groups["22W"] = collect("22W  Municipio • proposed extent")
    municipal()
    flush(groups["22W"])
    groups["T"] = collect("T  TEMI • location only")
    bpy.context.view_layer.update()
    for site in sites():
        key = site["key"]
        c = groups[key]
        if key != "T":
            place(c, site, {"X4": [2530, -3275], "22W": [0, 0], "D3": [300, 0]}[key])
        c["Hypothesis"] = site["evidence"]
        c["Source"] = site["source"]
        c["Anchor"] = site["xy"]
        c["Status"] = site["event"]
        c["Model scale"] = site["scale"] or 0.0
        x, y = site["xy"]
        r = site["radius_m"]
        for i in range(32):
            f.band(
                key + " • search area",
                f.arc(x, y, r, i * 11.25, i * 11.25 + 7.4, 3),
                0.012,
                0.58,
                0.018,
                "post" if key == "D3" else "war",
            )
        flush(c if key == "T" else collect("Ring • " + key))
    cams = collect("Cameras")
    for i, (name, x, y, z, az, el, width) in enumerate(
        [
            ("Bay • four possible sites", 2678, -3940, 0, 0, 76, 560),
            ("X4 • club and landing", 2482, -4036, 4, 71, 33, 83),
            ("22W • seaward wing and Municipio", 2673, -3905, 3.7, 54, 36, 75),
            ("T • TEMI search area and market", 2751, -3844, 1, 12, 55, 143),
            ("D3 • from the east", 2875, -3915, 2, 80, 30, 78),
        ]
    ):
        a, b = map(radians, (az, el))
        v = Vector((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))
        lens = D.cameras.new(name)
        lens.type = "ORTHO"
        lens.ortho_scale = width
        lens.clip_end = 1600
        cam = D.objects.new(name, lens)
        cam.location = Vector((x, y, z)) + 550 * v
        cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
        cams.objects.link(cam)
        marker = s.timeline_markers.new(name, frame=i * 96 + 1)
        marker.camera = cam
    s.camera = s.timeline_markers[0].camera
    s.frame_set(1)
    for screen in D.screens:
        for area in screen.areas:
            for panel in area.spaces:
                if panel.type == "FILE_BROWSER" and panel.params:
                    panel.params.directory = b"/" * 256
                    panel.params.directory = b"//"
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.clip_end = 4000
                space.shading.color_type = "MATERIAL"
                space.shading.show_cavity = True
                space.overlay.show_overlays = False
                space.region_3d.view_perspective = "CAMERA"
                space.region_3d.view_location = (2678, -3940, 0)
                space.region_3d.view_distance = 285
    for coll in [D.collections, D.meshes, D.objects, D.materials]:
        for block in coll:
            block.use_fake_user = False
    for _ in range(4):
        D.orphans_purge(do_recursive=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


def check(out):
    s = bpy.context.scene
    assert (
        len(D.scenes) == 1
        and len(s.timeline_markers) == 5
        and len(D.cameras) == 5
        and s.frame_end == 480
    )
    assert (
        not D.texts
        and not D.libraries
        and not bpy.utils.blend_paths(absolute=False, packed=True)
    )
    assert not any(o.animation_data and o.animation_data.drivers for o in s.objects)
    assert compare() == json.loads((DATA / "alignment.json").read_text())
    for site in sites():
        k = site["key"]
        c = next(c for c in s.collection.children if c.name.startswith(k + "  "))
        points = [ob.matrix_world @ Vector(p) for ob in c.objects for p in ob.bound_box]
        bounds = [(round(min(t), 3), round(max(t), 3)) for t in zip(*points)]
        for axis, mid in zip(bounds, site["xy"]):
            assert axis[0] < mid < axis[1], (k, mid, bounds)
        assert (bounds[2][1] < 0.1) == (k == "T")
        for ob in c.objects:
            assert ob.type == "MESH" and not ob.data.validate() and ob.data.polygons
            assert min(p.area for p in ob.data.polygons) > 1e-10
        print(k, len(c.objects), bounds, flush=True)
    if out:
        out.mkdir(exist_ok=True, parents=True)
        s.render.engine = "CYCLES"
        s.cycles.samples = 4
        s.cycles.max_bounces = 2
        s.cycles.use_denoising = True
        s.render.resolution_percentage = 42
        s.world.use_nodes = True
        sun = D.objects.new("Sun", D.lights.new("Sun", "SUN"))
        s.collection.objects.link(sun)
        sun.rotation_euler = (0.35, -0.56, 0.19)
        sun.data.energy = 2.7
        s.view_settings.view_transform = "AgX"
        s.view_settings.look = "AgX - Medium High Contrast"
        s.render.image_settings.file_format = "JPEG"
    for m in sorted(s.timeline_markers, key=lambda m: m.frame):
        s.frame_set(m.frame)
        assert s.camera == m.camera
        if out:
            s.render.filepath = str(out / f"view-{m.frame}.jpg")
            bpy.ops.render.render(write_still=True)
    print("SITE CHECKS PASSED", len(s.objects))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    if args[0] == "build":
        build(Path(args[1]).resolve())
    elif args[0] == "check":
        check(Path(args[1]).resolve() if len(args) > 1 else None)
    else:
        raise ValueError("Use build FILE or check [FOLDER]")
