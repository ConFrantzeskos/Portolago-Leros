"""Check a freshly opened atlas. Optionally render the plates."""

from pathlib import Path
import sys, json, math
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

s = bpy.context.scene
D = bpy.data
view = {c.name[:2]: c for c in s.collection.children if c.name[0] in "012X"}
assert len(view) == 28 and len(s.timeline_markers) == 28
assert not D.libraries and not D.texts and not D.sounds and not D.movieclips
assert not [i for i in D.images if i.source not in ("VIEWER", "GENERATED")]
assert not any(o.animation_data and o.animation_data.drivers for o in s.objects)
paths = set(bpy.utils.blend_paths(absolute=False, packed=True))
assert not paths and len(D.scenes) == 1 and len(D.cameras) == 28
assert len(view["16"].objects) == 416
out = {}
for m in sorted(s.timeline_markers, key=lambda m: m.frame):
    k = m.name[:2]
    s.frame_set(m.frame)
    assert s.camera == m.camera, (m.name, s.camera)
    c = view[k]
    pts = [o.matrix_world @ Vector(p) for o in c.objects for p in o.bound_box]
    xy = [world_to_camera_view(s, s.camera, p) for p in pts]
    border = min(min(p.x, p.y, 1 - p.x, 1 - p.y) for p in xy)
    bounds = [[round(fn(x), 4) for x in zip(*pts)] for fn in [min, max]]
    out[k] = dict(
        name=c.name,
        frame=m.frame,
        parts=len(c.objects),
        bounds=bounds,
        screen_margin=round(border, 5),
    )
    print(k, out[k], flush=True)
    assert border > 0.015
    assert all(math.isfinite(v) for p in pts for v in p)
    assert all(o.type == "MESH" and o.data.polygons for o in c.objects)
    assert not any(o.hide_render for o in c.objects)
    assert abs(bounds[0][2]) < 0.5 and 2 < bounds[1][2] < 28
assert len(view["03"].objects) == 476
shafts = next(o for o in view["17"].objects if "Entrance shafts" in o.name)
assert len(shafts.data.vertices) == 256
for i in (0, 128):
    ring = [v.co for v in list(shafts.data.vertices)[i : i + 64]]
    cx, cy, *_ = map(lambda seq: sum(seq) / 64, zip(*ring))
    assert max(abs(math.hypot(x - cx, y - cy) - 0.184) for x, y, z in ring) < 0.00001
step = next(o for o in view["17"].objects if "shallow entrance step 3" in o.name)
canopy = next(o for o in view["17"].objects if "separate curved entry canopy" in o.name)


def z_bounds(o):
    z = [(o.matrix_world @ v.co).z for v in o.data.vertices]
    return min(z), max(z)


bottom, top = z_bounds(shafts)
assert abs(bottom - z_bounds(step)[1]) < 1e-5 and abs(top - z_bounds(canopy)[0]) < 1e-5
print("ATLAS CHECKED", len(D.meshes), len(D.cameras), flush=True)
if "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1 :]
    path = Path(args[0]).resolve()
    path.mkdir(parents=True, exist_ok=True)
    (path / "views.json").write_text(json.dumps(out, indent=2) + "\n")
    s.render.resolution_percentage = int(args[1]) if len(args) > 1 else 100
    s.render.engine = "CYCLES"
    s.cycles.samples = 16
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    s.cycles.diffuse_bounces = 2
    s.world.use_nodes = True
    sky = s.world.node_tree.nodes["Background"]
    sky.inputs[0].default_value = (0.82, 0.91, 1, 1)
    sky.inputs[1].default_value = 0.73
    key = D.lights.new(name="Key", type="SUN")
    key.energy = 3.5
    key.angle = 0.071
    key.color = (1, 0.919, 0.805)
    sun = D.objects.new("Key", key)
    s.collection.objects.link(sun)
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = 0.21
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 95

    for c in s.collection.children:
        if c.name.startswith("Context"):
            c.hide_render = True
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(2600, -3800, -0.004))
    paper = bpy.context.object
    page = D.materials.new("Paper")
    page.diffuse_color = (0.67, 0.72, 0.71, 1)
    paper.data.materials.append(page)
    for k in args[2:] or list(view):
        for n, c in view.items():
            c.hide_render = n != k
        s.frame_set(out[k]["frame"])
        ray = s.camera.matrix_world.to_quaternion() @ Vector((-0.75, 0.68, 0.52))
        sun.rotation_euler = ray.to_track_quat("Z", "Y").to_euler()
        s.render.filepath = str(path / f"{k}.jpg")
        bpy.ops.render.render(write_still=True)
