"""Photograph a saved town. Keeps one Blender open and works through a list of jobs.

"$BLENDER" -b town.blend --python-exit-code 1 -P shoot.py -- jobs.txt out_folder [wait]

Each line of jobs.txt is one still: site:view width samples [key=value ...]
Keys override the view: hour, day, sky, stops, warmth, lens, fstop, at=x,y,z, to=x,y,z, name.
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
    spec = dict(sites[key]["views"].get(view, {}))
    spec.update({k: value(v) for k, v in (e.split("=", 1) for e in extra)})
    name = spec.get("name", f"{key}-{view}")
    done = out / f"{name}.png"
    if done.exists():
        return
    quality(scene, int(width), int(samples))
    light.light(scene, spec.get("day", light.DAY), spec.get("hour", 16.25), spec.get("sky", "blue"))
    aim(camera(scene), Matrix(sites[key]["matrix"]), spec["at"], spec["to"], spec.get("lens", 35), spec.get("fstop", 8), spec.get("level", abs(spec["to"][2] - spec["at"][2]) < 6))
    scene.frame_set(int(spec.get("frame", 1)))
    raw = out / f"{name}.exr"
    scene.render.filepath = str(raw)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    Image.fromarray(develop(read(raw), spec.get("stops"), spec.get("warmth", 0.0), trim=spec.get("trim", 0.0))).save(done.with_suffix(".part"), "PNG")
    os.replace(done.with_suffix(".part"), done)
    print(f"DONE {name} {time.time() - t:.0f} s", flush=True)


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
                still(scene, sites, line, out)
            except Exception as e:
                print("FAILED", line, repr(e), flush=True)
        if not wait:
            return
        time.sleep(2)


if __name__ == "__main__":
    main()
