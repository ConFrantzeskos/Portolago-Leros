"""Render check views. Usage: python look.py module[:site] out_dir samples width view[,view...] [hour] [stops]

A building module gives SITES, VIEWS and build(site). See school.py. The ground
here is a plain gravel plot at level 0. setting.py puts the building in the town.
"""

import sys
import time
from pathlib import Path as File

sys.path.insert(0, str(File(__file__).resolve().parent))
import bpy
import light
import numpy as np
from mathutils import Vector
from PIL import Image

from develop import develop


def ground(mats, M, Body, group, model, key):
    """A plain setting for check views: gravel to the horizon, or the module's own ground()."""
    if hasattr(model, "ground"):
        return model.ground(mats, M, Body, group, key)
    from shapely.geometry import box
    mats.setdefault("gravel", M.surface("Forecourt gravel", "stadium_limestone_gravel_floor", "c9bb9d"))
    mats["check ground"] = M.surface("Check ground", "sandy_gravel", "b3a07c")
    b = Body("Check ground", group)
    b.slab(box(-400, -400, 400, 400), -0.5, -0.02, "check ground")
    b.make(mats)


def finish(raw, stops, **how):
    """Develop a linear render into a photograph beside it."""
    im = bpy.data.images.load(str(raw))
    w, h = im.size
    a = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    Image.fromarray(develop(a.reshape(h, w, -1)[::-1], stops, **how)).save(raw.with_suffix(".png"))


def main():
    name, _, key = sys.argv[1].partition(":")
    out, samples, width, views = File(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import materials as M
    from kit import Body
    t = time.time()
    model = __import__(name)
    key = key or next(iter(model.SITES))
    group, mats, objects = model.build(key)
    print("BUILT", round(time.time() - t, 1), "s", {o.name: len(o.data.polygons) for o in objects}, flush=True)
    ground(mats, M, Body, group, model, key)
    s = bpy.context.scene
    light.setup(s)
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    s.collection.objects.link(cam)
    s.camera, cam.data.clip_end, cam.data.clip_start = cam, 4000, 0.02
    r = s.render
    r.engine, r.resolution_x, r.resolution_y = "CYCLES", width, width * 9 // 16
    c = s.cycles
    c.samples, c.use_denoising, c.max_bounces, c.use_adaptive_sampling = samples, True, 8, True
    c.adaptive_threshold, c.transparent_max_bounces, c.sample_clamp_indirect = 0.05, 16, 20
    r.use_persistent_data, r.image_settings.file_format = True, "OPEN_EXR"
    every = {k: v for k, v in model.VIEWS.items() if v.get("site", key) == key}
    for v in (every if views == "all" else views.split(",")):
        spec = every[v]
        hour = float(sys.argv[6]) if len(sys.argv) > 6 else spec.get("hour", 16.25)
        stops = float(sys.argv[7]) if len(sys.argv) > 7 else spec.get("stops", -0.2)
        light.light(s, spec.get("day", light.DAY), hour, spec.get("sky", "blue"), turn=model.SITES[key]["turn"])
        cam.location, cam.data.lens = spec["at"], spec.get("lens", 35)
        cam.rotation_euler = (Vector(spec["to"]) - Vector(spec["at"])).to_track_quat("-Z", "Y").to_euler()
        raw = out / f"{key}-{v}.exr"
        r.filepath = str(raw)
        t = time.time()
        bpy.ops.render.render(write_still=True)
        finish(raw, stops, warmth=spec.get("warmth", 0.0))
        print("VIEW", v, round(time.time() - t, 1), "s", flush=True)


if __name__ == "__main__":
    main()
