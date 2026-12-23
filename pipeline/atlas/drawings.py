"""Build or reopen the companion volume. See README.md for both commands."""

import sys
import json
import math
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forms as f
import ginnasio
import balilla
import temenia
import lepida

# Each camera has its own number. D1 and D2 look at one building.
models = [
    (
        "D1",
        "Ginnasio, Portolago",
        ginnasio.school,
        "Unbuilt, 1938 • pp. 256–257 • upper plan inferred",
        -28,
        23,
    ),
    ("D2", "Ginnasio, garden", None, "Opposite view of D1", 148, 34),
    (
        "D3",
        "Casa del Balilla",
        balilla.build,
        "Built 1933, since demolished • p. 232 • inferred depth",
        32,
        12,
    ),
    (
        "D4",
        "Lepida • Casa per ufficiali",
        lepida.officers,
        "Early unrealised scheme • p. 229 • nominal scale",
        -13,
        7,
    ),
    (
        "D5",
        "Lepida • Palazzina del comando",
        lepida.command,
        "Early unrealised scheme • p. 229 • nominal scale",
        12,
        7,
    ),
    (
        "D6",
        "Temenia • Portale",
        temenia.gate,
        "Cemetery entrance, 1936 • pp. 248–249 • truncated wings",
        -24,
        18,
    ),
    (
        "D7",
        "Temenia • Cappella",
        temenia.chapel,
        "Chapel as drawn • p. 249 • simplified altar fittings",
        13,
        5,
    ),
    (
        "D8",
        "Lakki • Palazzina",
        ginnasio.balcony,
        "Photographic study • Leros Island, Palazzina • position unknown • elevation only",
        -16,
        10,
    ),
    (
        "D9",
        "Casa del Balilla • rear",
        None,
        "D3 • Aerial, Aslanidi fig. 6.6, date disputed",
        170,
        21,
    ),
]
palette = {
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
    "paving": "ded0b6",
    "green": "657f66",
}
D = bpy.data
series = "Drawings"
notes = "Martinoli and Perotti (1999), Lero. See data/atlas/drawings.md for evidence, attribution and limits."
title_text = "Portolago • from the drawings"
repeat = {"D2": "D1", "D9": "D3"}


def points(c):
    return [
        ob.matrix_world @ Vector(corner) for ob in c.objects for corner in ob.bound_box
    ]


def build(path):
    if path.exists():
        raise FileExistsError(path)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = title_text
    scene["Reading"] = notes
    scene["Layout"] = (
        "The centres are for display only. Choose a camera marker to change view."
    )
    scene["Licence"] = "Original model CC BY-SA 4.0 • ConFrantzeskos and contributors"
    scene.unit_settings.system = "METRIC"
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.filepath = f"//Frames/{series}_"
    scene.frame_end = len(models) * 96
    scene.world = D.worlds.new("Gallery")
    scene.world.color = (0.74, 0.78, 0.81)
    scene.display.shading.background_type = "WORLD"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.display.shading.show_object_outline = False
    scene.display.shading.show_specular_highlight = False
    scene.view_settings.view_transform = "Standard"
    for name, code in palette.items():
        mat = D.materials.new(name)
        mat.diffuse_color = tuple((x / 255) ** 2.2 for x in bytes.fromhex(code)) + (1,)
        mat.roughness = 0.83
    cams = D.collections.new("Cameras")
    scene.collection.children.link(cams)
    for i, (number, title, fn, source, az, el) in enumerate(models):
        label = number + "  " + title
        if fn:
            group = D.collections.new(label)
            scene.collection.children.link(group)
            group["Evidence"] = source
            fn()
            for (key, colour), (vs, fs) in f.parts.items():
                name = number + " • " + key
                me = D.meshes.new(name)
                me.from_pydata(vs, [], fs)
                me.update()
                assert not me.validate(), name
                me.materials.append(D.materials[colour])
                o = D.objects.new(name, me)
                o.location = (150 * i, 0, 0)
                group.objects.link(o)
            f.parts.clear()
            bpy.context.view_layer.update()
        else:
            group = next(
                c
                for c in scene.collection.children
                if c.name.startswith(repeat[number])
            )
        a, e = map(math.radians, (az, el))
        ray = Vector(
            (math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
        )
        q = (-ray).to_track_quat("-Z", "Y")
        axes = list(zip(*(q.inverted() @ v for v in points(group))))
        mid = q @ Vector([(min(ax) + max(ax)) / 2 for ax in axes])
        lens = D.cameras.new(label)
        lens.type = "ORTHO"
        lens.ortho_scale = (
            max((max(ax) - min(ax)) * ratio for ax, ratio in zip(axes, (1, 1.6))) * 1.15
        )
        lens.clip_end = 129
        cam = D.objects.new(label, lens)
        cam.location = mid + 72 * ray
        cam.rotation_euler = q.to_euler()
        cams.objects.link(cam)
        mark = scene.timeline_markers.new(label, frame=1 + 96 * i)
        mark.camera = cam
        if i == 0:
            scene.camera = cam
    scene.frame_set(1)
    for screen in D.screens:
        for area in screen.areas:
            for panel in area.spaces:
                if panel.type == "FILE_BROWSER" and panel.params:
                    panel.params.directory = b"/" * 256
                    panel.params.directory = b"//"
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.color_type = "MATERIAL"
                space.shading.show_cavity = True
                space.clip_end = 2500
                space.overlay.show_overlays = False
                space.region_3d.view_perspective = "CAMERA"
    D.orphans_purge(do_recursive=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


def review(folder=None, pct=100):
    scene = bpy.context.scene
    assert not bpy.utils.blend_paths(absolute=False, packed=True)
    assert len(D.scenes) == 1 and len(D.cameras) == len(models) == len(
        scene.timeline_markers
    )
    assert not D.libraries and not D.texts and not D.sounds and not D.movieclips
    assert not any(
        ob.animation_data and ob.animation_data.drivers for ob in scene.objects
    )
    groups = {
        c.name[:2]: c
        for c in scene.collection.children
        if c.name.startswith(models[0][0][0])
    }
    assert set(groups) == {row[0] for row in models if row[2]}
    assert scene.frame_end == len(models) * 96 and scene.render.fps == 24
    for c in groups.values():
        for ob in c.objects:
            assert ob.type == "MESH" and ob.data.polygons and not ob.hide_render
            assert not ob.data.validate(), ob.name
            assert min(face.area for face in ob.data.polygons) > 1e-10, ob.name
    if folder:
        folder.mkdir(parents=True, exist_ok=True)
        scene.render.resolution_percentage = pct
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 16 if pct == 100 else 4
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 3
        scene.world.use_nodes = True
        bg = scene.world.node_tree.nodes["Background"]
        bg.inputs[0].default_value = (0.82, 0.91, 1, 1)
        bg.inputs[1].default_value = 0.53
        sun = D.objects.new("Key", D.lights.new(name="Key", type="SUN"))
        scene.collection.objects.link(sun)
        sun.data.energy = 3.5
        sun.data.angle = 0.071
        sun.data.color = (1, 0.919, 0.805)
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0.08
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 95
        bpy.ops.mesh.primitive_plane_add(size=10000, location=(500, 0, -0.003))
        paper = D.materials.new("Paper")
        paper.diffuse_color = (0.67, 0.72, 0.71, 1)
        bpy.context.object.data.materials.append(paper)
    result = {}
    for i, m in enumerate(sorted(scene.timeline_markers, key=lambda k: k.frame)):
        k = m.name[:2]
        assert k == models[i][0] and m.frame == i * 96 + 1
        scene.frame_set(m.frame)
        assert scene.camera == m.camera
        c = groups[repeat.get(k, k)]
        vs = points(c)
        xy = [world_to_camera_view(scene, scene.camera, p) for p in vs]
        border = min(min(p.x, p.y, 1 - p.x, 1 - p.y) for p in xy)
        assert border > 0.035 and all(0.1 < p.z < 129 for p in xy)
        dims = [round(max(ax) - min(ax), 4) for ax in zip(*vs)]
        assert abs(min(p.z for p in vs)) < 0.01
        assert all(0.05 < u < 65 for u in dims)
        result[k] = dict(
            study=c.name,
            frame=m.frame,
            parts=len(c.objects),
            size=dims,
            margin=round(border, 5),
        )
        print(k, result[k], flush=True)
        if folder:
            # A low orthographic view can begin below the paper in the
            # foreground. Move the render camera back along its own axis.
            if series == "Field" and k in ("F5", "F6"):
                scene.camera.location += (
                    scene.camera.rotation_euler.to_quaternion() @ Vector((0, 0, 400))
                )
            scene.camera.data.clip_end = 2000
            for coll in groups.values():
                coll.hide_render = coll != c
            ray = scene.camera.matrix_world.to_quaternion() @ Vector(
                (-0.75, 0.68, 0.52)
            )
            sun.rotation_euler = ray.to_track_quat("Z", "Y").to_euler()
            scene.render.filepath = str(folder / f"study-{k}.jpg")
            bpy.ops.render.render(write_still=True)
    if folder:
        (folder / f"{series.lower()}.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        )
    print(series.upper(), "CHECKED", len(groups), len(result), flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if not args or args[0] not in ("build", "review"):
        raise SystemExit("Specify build FILE or review [FOLDER [PERCENT]]")
    if args[0] == "build":
        build(Path(args[1]).resolve())
    else:
        review(
            Path(args[1]).resolve() if len(args) > 1 else None,
            int(args[2]) if len(args) > 2 else 100,
        )


if __name__ == "__main__":
    main()
