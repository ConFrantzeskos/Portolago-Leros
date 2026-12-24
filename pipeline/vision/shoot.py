"""Photograph a saved town. Keeps one Blender open and works through a list of jobs.

"$BLENDER" -b town.blend --python-exit-code 1 -P shoot.py -- jobs.txt out_folder [wait]

Each line of jobs.txt is one still: site:view width samples [key=value ...]
Keys override the view: hour, day, sky, stops, warmth, lens, fstop, at=x,y,z, to=x,y,z, name.
A line "shot name" renders the key pictures of that shot from shots.json beside jobs.txt, with depth, for reel.py.
A picture that already exists is not made again. With "wait", new lines are picked up until one says "stop".
"""

import json
import os
import sys
import time
from math import radians
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

import light
from develop import develop


def device(scene):
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("METAL", "OPTIX", "CUDA", "HIP"):
        try:
            p.compute_device_type = kind
        except TypeError:
            continue
        p.get_devices()
        if any(d.type == kind for d in p.devices):
            for d in p.devices:
                d.use = d.type == kind
            if kind == "METAL":
                p.kernel_optimization_level = os.environ.get("KERNELS", "INTERSECT")
            scene.cycles.device = "GPU"
            return kind
    return "CPU"


def quality(scene, width, samples, high=None):
    r, c = scene.render, scene.cycles
    r.engine, r.fps = "CYCLES", 24
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, high or width * 9 // 16, 100
    r.use_persistent_data, r.use_motion_blur = True, False
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, 0.01
    c.use_denoising, c.denoiser, c.denoising_input_passes = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 10, 6, 4, 6, 24
    c.sample_clamp_direct, c.sample_clamp_indirect = 0, 20
    c.caustics_reflective = c.caustics_refractive = False
    c.use_light_tree = True
    if hasattr(c, "denoising_use_gpu"):
        c.denoising_use_gpu = c.device == "GPU"
    r.image_settings.file_format, r.image_settings.color_depth, r.image_settings.exr_codec = "OPEN_EXR", "16", "ZIP"


def read(path):
    """Load a linear picture, top row first."""
    im = bpy.data.images.load(str(path))
    im.colorspace_settings.name = "Linear Rec.709"
    w, h = im.size
    a = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, -1)[::-1, :, :3].copy()
    bpy.data.images.remove(im)
    return a


def camera(scene):
    o = bpy.data.objects.get("Eye")
    if not o:
        o = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
        scene.collection.objects.link(o)
        o.data.sensor_width, o.data.clip_start, o.data.clip_end = 36, 0.03, 60000
    scene.camera = o
    return o


def aim(o, m, at, to, lens, fstop=8.0, level=False):
    """Point the camera from one sheet position to another. level keeps upright lines upright, as a shift lens does."""
    a, b = m @ Vector(at), m @ Vector(to)
    d = b - a
    o.location, o.data.lens = a, lens
    if level:
        flat = Vector((d.x, d.y, 0))
        o.rotation_euler = flat.to_track_quat("-Z", "Y").to_euler()
        o.data.shift_y = max(-0.5, min(0.5, d.z / flat.length * lens / 36))
    else:
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        o.data.shift_y = 0
    o.data.dof.use_dof, o.data.dof.focus_distance, o.data.dof.aperture_fstop = fstop > 0, max(0.3, d.length), max(0.5, fstop)


def value(text):
    if "," in text:
        return tuple(float(x) for x in text.split(","))
    try:
        return float(text)
    except ValueError:
        return text


def still(scene, sites, line, out):
    what, width, samples, *extra = line.split()
    key, view = what.split(":")
    # Pictures are metered as they are developed, so a view's own exposure is not used.
    spec = {k: v for k, v in sites[key]["views"].get(view, {}).items() if k != "stops"}
    spec.update({k: value(v) for k, v in (e.split("=", 1) for e in extra)})
    name = spec.get("name", f"{key}-{view}")
    done = out / f"{name}.png"
    if done.exists():
        return
    quality(scene, int(width), int(samples))
    light.light(scene, spec.get("day", light.DAY), spec.get("hour", 16.25), spec.get("sky", "blue"))
    show(key, spec.get("name", ""))
    lamps(scene, spec.get("lamps", 0.0))
    aim(camera(scene), Matrix(sites[key]["matrix"]), spec["at"], spec["to"], spec.get("lens", 35), spec.get("fstop", 8), spec.get("level", abs(spec["to"][2] - spec["at"][2]) < 6))
    scene.frame_set(int(spec.get("frame", 1)))
    raw = out / f"{name}.exr"
    scene.render.filepath = str(raw)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    Image.fromarray(develop(read(raw), spec.get("stops"), spec.get("warmth", 0.0), trim=spec.get("trim", 0.0))).save(done.with_suffix(".part"), "PNG")
    os.replace(done.with_suffix(".part"), done)
    print(f"DONE {name} {time.time() - t:.0f} s", flush=True)


def lamps(scene, on):
    """Switch every lamp whose object carries a "glow" value, in watts."""
    for o in scene.objects:
        if o.type == "LIGHT" and "glow" in o:
            o.data.energy = o["glow"] * on
    for m in bpy.data.materials:
        if "glow" in m:
            next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = m["glow"] * on


def show(*names):
    """Some buildings and lights belong to one shot or one site alone. Hide them everywhere else."""
    for c in bpy.data.collections:
        if "only" in c:
            c.hide_render = not set(c["only"].split()) & set(names)


def moving(scene, sites, name, spec, out):
    """Render all of a shot's key pictures."""
    while not moving_one(scene, sites, name, spec, out):
        pass


def moving_one(scene, sites, name, spec, out):
    """Render the next of a shot's key pictures and record how far away each pixel is. True once all are done."""
    folder = out / name
    if (folder / "keys.json").exists():
        return True
    folder.mkdir(parents=True, exist_ok=True)
    width, high = spec.get("size", [1920, 1080])
    quality(scene, width, spec.get("samples", 64), high)
    show(name, spec.get("place", ""))
    light.light(scene, spec.get("day", light.DAY), spec["hour"], spec.get("sky", "blue"), sun=spec.get("sun", 1.0))
    lamps(scene, spec.get("lamps", 0.0))
    n = spec.get("count", 5)
    times = [spec["seconds"] * i / (n - 1) for i in range(n)] if n > 1 else [0.0]
    cams, o = [camera_row(spec, t) for t in times], camera(scene)
    # Each key reaches a little past the frame, so that nothing is missing at the edges between keys.
    wide = 1.05
    for c in cams:
        c[12], c[13] = c[12] / wide, c[13] / wide
    layer = scene.view_layers[0]
    layer.use_pass_z = True
    # Panes of glass count as surfaces, so reflections stay on the glass.
    layer.pass_alpha_threshold = 0.02
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    src, end = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("CompositorNodeComposite")
    tree.links.new(src.outputs["Depth"], end.inputs[0])
    r, cy = scene.render, scene.cycles
    t0 = time.time()
    for i, (t, c) in enumerate(zip(times, cams)):
        done = folder / f"{i:02d}.npz"
        if done.exists():
            continue
        o.matrix_world = Matrix(((c[0], c[3], c[6], c[9]), (c[1], c[4], c[7], c[10]), (c[2], c[5], c[8], c[11]), (0, 0, 0, 1)))
        o.data.lens, o.data.shift_x, o.data.shift_y, o.data.dof.use_dof = c[12] * 36, 0, c[13], False
        scene.frame_set(1 + round(t * 24))
        light_file, deep_file = folder / f"c{i:02d}.exr", folder / f"z{i:02d}.exr"
        quality(scene, round(width * wide / 2) * 2, spec.get("samples", 64), round(high * wide / 2) * 2)
        scene.use_nodes, r.filter_size, r.filepath = False, 1.5, str(light_file)
        bpy.ops.render.render(write_still=True)
        # Distance is taken at twice the size with one ray through the middle of each pixel, so outlines are crisp.
        scene.use_nodes, r.resolution_percentage, r.filepath = True, 200, str(deep_file)
        cy.samples, cy.use_denoising, cy.max_bounces, cy.filter_width, r.image_settings.color_depth = 1, False, 0, 0.01, "32"
        bpy.ops.render.render(write_still=True)
        cy.filter_width = 1.5
        np.savez(folder / f"{i:02d}.part.npz", rgb=read(light_file).astype(np.float16), z=np.minimum(read(deep_file)[..., 0], 60000).astype(np.float16))
        os.replace(folder / f"{i:02d}.part.npz", done)
        light_file.unlink()
        deep_file.unlink()
        scene.use_nodes = False
        if not all((folder / f"{k:02d}.npz").exists() for k in range(n)):
            return False
    scene.use_nodes = False
    o = next(o for o in scene.objects if o.name.startswith("Sun") and o.type == "LIGHT")
    way = o.matrix_world.to_3x3() @ Vector((0, 0, 1))
    note = dict(name=name, times=times, cams=[list(map(float, c)) for c in cams], size=[width, high],
                sun_way=list(way), sun_light=[o.data.energy * x for x in o.data.color], daylight=min(1.0, max(0.0, way.z * 4)))
    (folder / "keys.json").write_text(json.dumps(note))
    Image.fromarray(develop(np.load(folder / f"{n // 2:02d}.npz")["rgb"], spec.get("stops"), spec.get("warmth", 0.0), trim=spec["trim"] if isinstance(spec.get("trim"), float) else 0.0)).save(out / f"{name}.jpg", quality=93)
    print(f"DONE {name} {n} keys {time.time() - t0:.0f} s", flush=True)
    return True


def camera_row(spec, t):
    from reel import camera as row
    return row(spec, t)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    jobs, out, wait = Path(a[0]), Path(a[1]).resolve(), "wait" in a[2:]
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    sites = json.loads(scene["sites"])
    print("DEVICE", device(scene), "SITES", {k: [*v["views"]] for k, v in sites.items()}, flush=True)
    seen = 0
    while True:
        lines = [x.strip() for x in jobs.read_text().splitlines() if x.strip() and not x.startswith("#")]
        for line in lines[seen:]:
            seen += 1
            if line == "stop":
                return
            try:
                if line.startswith("shot "):
                    name = line.split()[1]
                    moving(scene, sites, name, json.loads(jobs.with_name("shots.json").read_text())[name], out)
                    continue
                still(scene, sites, line, out)
            except Exception as e:
                print("FAILED", line, repr(e), flush=True)
        if not wait:
            return
        time.sleep(2)


if __name__ == "__main__":
    main()
