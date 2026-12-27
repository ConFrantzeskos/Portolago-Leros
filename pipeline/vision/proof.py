"""The bare town laid over an old photograph, seen from where the photographer stood.

    <Blender's python> proof.py town.blend out/ [source ...] [times=2]

Every source in canon/frame.toml that has a camera and a picture can be asked for by name; without a name all of them are drawn. For each it writes
<source>-grey.png (the model in clay), <source>-lines.png (its edges alone, black on white) and <source>-over.jpg (the edges in red on the photograph).
The camera is never fitted here. If the lines miss, the model or the camera is wrong, and the points held back say which (standards/verified.md).

Before anything is drawn the camera is proved: points of the ground go through Blender's lens and through the formula, and have to meet to 0.05 pixel."""
import os
import subprocess
import sys
from math import cos, radians, sin
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

import canon

HERE = Path(__file__).resolve().parent
CREASE, STEP = 0.90, 0.012          # an edge is a turn of the surface by more than 26 degrees, or a jump in depth of more than 1.2 %


def axes(c):
    """Forward, right and up of a camera: azimuth clockwise from north, down below the level, roll turning the right hand up. All in degrees."""
    a, d, r = (radians(c[k]) for k in ("azimuth", "down", "roll"))
    f = np.array([sin(a) * cos(d), cos(a) * cos(d), -sin(d)])
    right = np.cross(f, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, f)
    return f, right * cos(r) + up * sin(r), up * cos(r) - right * sin(r)


def seen(c, points):
    """Where points of the grid (east, north, up) fall in the photograph. The middle of the first pixel is 0, 0."""
    f, right, up = axes(c)
    d = np.asarray(points, float) - (c["east"], c["north"], c["height"])
    z = d @ f
    return np.column_stack([c["centre"][0] + c["focal"] * (d @ right) / z, c["centre"][1] - c.get("stretch", 1.0) * c["focal"] * (d @ up) / z])


def stand(scene, c, wide, high, times):
    """Blender's camera in the photographer's place."""
    f, right, up = axes(c)
    data = bpy.data.cameras.new("Proof")
    eye = bpy.data.objects.new("Proof", data)
    scene.collection.objects.link(eye)
    eye.matrix_world = Matrix.Translation((c["east"], c["north"], c["height"])) @ Matrix(np.column_stack([right, up, -f]).tolist()).to_4x4()
    s, r = c.get("stretch", 1.0), scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = wide * times, high * times, 100
    r.pixel_aspect_x, r.pixel_aspect_y = max(s, 1.0), max(1 / s, 1.0)
    data.sensor_fit, data.sensor_width, data.lens = "HORIZONTAL", 36.0, 36.0 * c["focal"] / wide
    data.shift_x = 0.5 - (c["centre"][0] + 0.5) / wide
    data.shift_y = (c["centre"][1] + 0.5 - high / 2) / s / wide
    data.clip_start, data.clip_end = 1.0, 9000.0
    scene.camera = eye
    return eye


def proved(scene, eye, c, wide, high):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    f, right, up = axes(c)
    at = np.array([c["east"], c["north"], c["height"]])
    points = [at + f * d + right * d * x * wide / c["focal"] + up * d * y * high / c["focal"] for d in (40.0, 300.0) for x in (-0.4, 0.1, 0.4) for y in (-0.4, 0.2)]
    ours, worst = seen(c, points), 0.0
    for p, q in zip(points, ours):
        v = world_to_camera_view(scene, eye, Vector(p))
        worst = max(worst, abs(v.x * wide - 0.5 - q[0]), abs((1 - v.y) * high - 0.5 - q[1]))
    return worst


def edges(depth, normal):
    """The lines a draughtsman would draw: outlines and creases."""
    e = np.zeros(depth.shape, bool)
    z = np.minimum(depth, 6000.0)
    for a in (0, 1):
        one, two = [slice(None)] * 2, [slice(None)] * 2
        one[a], two[a] = slice(None, -1), slice(1, None)
        one, two = tuple(one), tuple(two)
        near = np.minimum(z[one], z[two])
        e[one] |= (np.abs(z[one] - z[two]) > STEP * near) | (((normal[one] * normal[two]).sum(-1) < CREASE) & (near < 5000))
    return e


def dress(plane):
    """One material for the whole town: clay, or one that shines with the direction of its surface or with its distance from the eye."""
    m = bpy.data.materials.new(f"Proof {plane}")
    m.use_nodes = True
    t = m.node_tree
    if plane == "clay":
        next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.55, 0.55, 0.53, 1)
        return m
    m.cycles.emission_sampling = "NONE"         # it shines only for the eye: as a lamp every triangle of the town would be listed, and that takes 14 GB
    shine, end = t.nodes.new("ShaderNodeEmission"), next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    source = t.nodes.new("ShaderNodeNewGeometry").outputs["True Normal"] if plane == "normal" else t.nodes.new("ShaderNodeCameraData").outputs["View Z Depth"]
    if plane == "normal":                       # light can't be less than nothing: the direction is halved and moved up
        half = t.nodes.new("ShaderNodeVectorMath")
        half.operation, half.inputs[1].default_value, half.inputs[2].default_value = "MULTIPLY_ADD", (0.5,) * 3, (0.5,) * 3
        t.links.new(source, half.inputs[0])
        source = half.outputs[0]
    t.links.new(source, shine.inputs["Color"])
    t.links.new(shine.outputs[0], end.inputs["Surface"])
    return m


def lighten(scene, c, wide, high):
    """Leave out what the photograph can't show: whatever lies outside its frame, and things smaller than six of its pixels. A town with all its rooms
    needs more memory than most machines have."""
    f, right, up = axes(c)
    at, kept, gone = np.array([c["east"], c["north"], c["height"]]), 0, 0
    slope_x, slope_y = 0.75 * wide / c["focal"], 0.75 * high / c["focal"]                  # half as much again on every side, for a lens off its centre
    for o in list(scene.objects):
        if o.type == "MESH" and o.data.polygons:
            b = np.array([o.matrix_world @ Vector(q) for q in o.bound_box]) - at
            z, x, y = b @ f, b @ right, b @ up
            near = max(z.min(), 1.0)
            outside = z.max() < 1 or (z.min() > 1 and ((x > slope_x * z).all() or (x < -slope_x * z).all() or (y > slope_y * z).all() or (y < -slope_y * z).all()))
            if not outside and np.linalg.norm(b.max(0) - b.min(0)) * c["focal"] / near >= 6:
                kept += 1
                continue
        elif o.type not in ("CURVE", "FONT", "MESH", "SURFACE"):
            continue
        bpy.data.objects.remove(o, do_unlink=True)
        gone += 1
    bpy.data.orphans_purge(do_recursive=True)
    for m in bpy.data.meshes:
        m.materials.clear()
        for layers in (m.uv_layers, m.color_attributes):
            while layers:
                layers.remove(layers[0])
    bpy.data.orphans_purge(do_recursive=True)
    print(f"{kept} things can be seen from here, {gone} left out, {sum(len(m.polygons) for m in bpy.data.meshes) / 1e6:.1f} million faces", flush=True)


def lighter(town, name, spec, out, times):
    """The town as this photograph could see it, with the eye, the sun and the sky in place, saved as a small file of its own."""
    from PIL import Image
    bpy.ops.wm.open_mainfile(filepath=str(town), load_ui=False)
    scene, c = bpy.context.scene, spec["camera"]
    wide, high = Image.open(HERE.parents[1] / spec["picture"]).size
    miss = proved(scene, stand(scene, c, wide, high, times), c, wide, high)
    print(f"{name}: lens and formula meet to {miss:.3f} pixel", flush=True)
    if miss > 0.05:
        return False
    lighten(scene, c, wide, high)
    r = scene.render
    r.engine, r.use_compositing, r.use_sequencer = "CYCLES", False, False
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = "OPEN_EXR", "RGB", "32"
    cy = scene.cycles
    cy.use_denoising, cy.use_adaptive_sampling, cy.max_bounces, cy.pixel_filter_type, cy.filter_width = False, False, 1, "BOX", 0.01
    scene.world = bpy.data.worlds.new("Proof sky")
    scene.world.use_nodes = True
    lamp = bpy.data.objects.new("Proof sun", bpy.data.lights.new("Proof sun", "SUN"))
    lamp.data.energy, lamp.rotation_euler = 2.5, (radians(50), 0, radians(spec.get("sun", 60)))
    scene.collection.objects.link(lamp)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{name}.blend"), copy=True)
    return True


PLANES = {"clay": (16, (0.8, 0.85, 0.9, 1)), "normal": (1, (0, 0, 0, 1)), "depth": (1, (9e3, 9e3, 9e3, 1))}


def plane(name, which, out):
    bpy.ops.wm.open_mainfile(filepath=str(out / f"{name}.blend"), load_ui=False)
    scene = bpy.context.scene
    scene.cycles.samples, ground = PLANES[which]
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = ground
    bpy.context.view_layer.material_override = dress(which)
    scene.render.filepath = str(out / f"{name}-{which}.exr")
    bpy.ops.render.render(write_still=True)
    return True


def alone(*words):
    """Each step in a process of its own: a town drawn twice in one process holds the memory of both."""
    return subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "step", *map(str, words)]).returncode == 0


def draw(town, name, spec, out, times):
    from PIL import Image
    if not (alone("lighter", town, name, out, times) and all(alone(k, town, name, out, times) for k in PLANES)):
        return False
    photo = Image.open(HERE.parents[1] / spec["picture"]).convert("RGB")
    wide, high = photo.size
    planes = {k: read(out / f"{name}-{k}.exr") for k in PLANES}
    grey = np.clip(planes["clay"], 0, 1) ** (1 / 2.2)
    line = edges(planes["depth"][..., 0], planes["normal"] * 2 - 1)
    Image.fromarray((grey * 255).astype(np.uint8)).save(out / f"{name}-grey.png")
    Image.fromarray(np.where(line, 0, 255).astype(np.uint8)).save(out / f"{name}-lines.png")
    big = np.asarray(photo.resize((wide * times, high * times), Image.BICUBIC)).copy()
    big[line] = (235, 40, 30)
    Image.fromarray(big).save(out / f"{name}-over.jpg", quality=92)
    for k in PLANES:
        (out / f"{name}-{k}.exr").unlink()
    (out / f"{name}.blend").unlink()
    print(f"{name}: drawn", flush=True)
    return True


def read(path):
    """A picture of numbers as it is, the first row at the top."""
    im = bpy.data.images.load(str(path), check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    wide, high = im.size
    a = np.empty(wide * high * im.channels, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(high, wide, -1)[::-1, :, :3]
    bpy.data.images.remove(im)
    return a


if __name__ == "__main__":
    words = [w for w in sys.argv[1:] if "=" not in w and w != "--"]
    have = {k: v for k, v in canon.layer("frame")["sources"].items() if v.get("camera") and v.get("picture")}
    if words[0] == "step":
        _, which, town, name, out, times = words
        done = lighter(town, name, have[name], Path(out), int(times)) if which == "lighter" else plane(name, which, Path(out))
        sys.stdout.flush()
        os._exit(0 if done else 1)
    times = int(dict(w.split("=") for w in sys.argv[1:] if "=" in w).get("times", 2))
    town, out = Path(words[0]).resolve(), Path(words[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    unknown = [w for w in words[2:] if w not in have]
    if unknown:
        sys.exit(f"no camera for {', '.join(unknown)}. There are: {', '.join(have)}")
    good = [draw(town, k, have[k], out, times) for k in words[2:] or have]
    sys.stdout.flush()
    os._exit(0 if all(good) else 1)
