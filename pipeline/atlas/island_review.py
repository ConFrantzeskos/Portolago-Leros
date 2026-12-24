"""Reopen a built island, compare it with the register and optionally render views."""

import bpy, sys, json, math
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import cos, sin, radians

s = bpy.context.scene
D = bpy.data
args = sys.argv[sys.argv.index("--") + 1 :]
report = Path(args[0])
entries = {r["id"]: r["properties"] for r in json.loads(report.read_text())["features"]}
cameras = {m.frame: m for m in s.timeline_markers}
assert len(cameras) == 56 and s.frame_end == 15952 and s.render.fps == 24, (
    len(cameras),
    s.frame_end,
)
assert len(D.scenes) == 1 and len(D.cameras) == 42
assert not D.libraries and not D.sounds and not D.texts and not D.movieclips
assert not bpy.utils.blend_paths(absolute=False, packed=True)
assert not any(o.animation_data and o.animation_data.drivers for o in s.objects)
layers = s.view_layers[0].layer_collection.children
assert sum(c.exclude for c in layers) == 2
assert all(c.exclude == c.name.startswith(("E |", "F |")) for c in layers)
assert len([o for o in s.objects if o.name.startswith("Local roads ")]) == 973
assert s.objects["Lakki | 15-stop tour"].animation_data is not None
assert D.objects["Terrain display 00001"].data.vertices and "Microsoft CDLA" in s
lookup = {c["Site key"]: c for c in D.collections if "Site key" in c}
assert set(entries) == set(lookup), (
    set(entries) - set(lookup),
    set(lookup) - set(entries),
)
view = bpy.context.view_layer
terrain = BVHTree.FromObject(
    D.objects["Terrain display 00001"], bpy.context.evaluated_depsgraph_get()
)
frames = {}
for frame, m in sorted(cameras.items()):
    s.frame_set(frame)
    assert s.camera == m.camera or (
        frame <= 12961 and s.camera.name == "Lakki | 15-stop tour"
    ), (frame, s.camera)
    if frame <= 12961 or frame >= 15737:
        continue
    k = m.name.split("  ")[0]
    c = lookup[k]
    r = entries[k]
    assert len(c.objects) == r["parts"] and r["frame"] == frame == c["Frame"]
    assert all(
        o.name in view.objects
        and not o.hide_render
        and o.type == "MESH"
        and len(o.data.polygons)
        for o in c.objects
    )
    points = [o.matrix_world @ Vector(v) for o in c.objects for v in o.bound_box]
    assert all(math.isfinite(n) for p in points for n in p)
    uv = [world_to_camera_view(s, s.camera, p) for p in points]
    margin = min(min(p.x, p.y, 1 - p.x, 1 - p.y) for p in uv)
    assert margin > 0.025 and min(v.z for v in uv) > 0, (k, margin)
    bounds = [[round(fn(v), 4) for v in zip(*points)] for fn in (min, max)]
    assert all(
        abs(u - v) < 0.003 for a, b in zip(bounds, r["bounds"]) for u, v in zip(a, b)
    ), (k, bounds, r["bounds"])
    ground = terrain.ray_cast((r["x"], r["y"], 500), (0, 0, -1), 600)[0]
    assert ground and abs(ground.z - r["grade"]) < 0.35, (k, ground, r["grade"])
    frames[k] = frame
    print(k, frame, round(margin, 4), round(ground.z - r["grade"], 3), flush=True)
assert len(frames) == 38
print(
    "Verified",
    len(frames),
    "architectural stops,",
    len(entries),
    "records,",
    len(s.objects),
    "objects",
    flush=True,
)
if len(args) > 1:
    out = Path(args[1]).resolve()
    out.mkdir(exist_ok=True, parents=True)
    width = int(args[2])
    s.render.resolution_x = width
    s.render.resolution_y = round(width * 9 / 16)
    s.render.resolution_percentage = 100
    s.render.engine = "CYCLES"
    s.cycles.samples = 4 if width < 1000 else 12
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    s.cycles.use_adaptive_sampling = True
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.83, 0.93, 1, 1)
    bg.inputs[1].default_value = 0.52
    sun = D.objects.new("Late light", D.lights.new(name="Late light", type="SUN"))
    s.collection.objects.link(sun)
    sun.data.energy = 3.7
    sun.data.angle = 0.064
    sun.data.color = (1, 0.905, 0.775)
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = 0.03
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 94
    # Neutral plaster for general context so the surveyed forms remain legible.
    for mat in D.materials:
        if mat.name.startswith("Town finish"):
            mat.use_nodes = False
            code = {"Town finish 001": "3b8992", "Town finish 002": "dcc7a6"}.get(
                mat.name, "dfd4bd"
            )
            mat.diffuse_color = tuple((v / 255) ** 2.2 for v in bytes.fromhex(code)) + (
                1,
            )
            mat.roughness = 0.88
    for col, colour in [
        ("11 South roads", "aa9988"),
        ("13 Town streets", "ae9985"),
        ("19 Local roads", "a7998c"),
    ]:
        for o in D.collections[col].objects:
            for m in o.data.materials:
                if m:
                    m.diffuse_color = tuple(
                        (v / 255) ** 2.2 for v in bytes.fromhex(colour)
                    ) + (1,)
    shots = {
        "gonia": 15737,
        "centre": 15809,
        "square": frames["P1"],
        "lepida": frames["F2"],
        "island": 15881,
    }
    for name in args[3:] or list(shots)[:4]:
        s.frame_set(shots[name] if name in shots else frames[name])
        cam = s.camera
        if name == "square":
            cam.data.ortho_scale = 39.5
        if name == "lepida":
            cam.data.ortho_scale = 47
        ray = cam.matrix_world.to_quaternion() @ Vector((-0.84, 0.73, 0.51))
        sun.rotation_euler = ray.to_track_quat("Z", "Y").to_euler()
        s.render.filepath = str(out / ("leros-" + name + ".jpg"))
        bpy.ops.render.render(write_still=True)
