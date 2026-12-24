"""Render check views. Usage: python look.py school out_dir samples width view[,view...]"""

import sys
import time
from math import cos, radians, sin
from pathlib import Path as File

sys.path.insert(0, str(File(__file__).resolve().parent))
import bpy
import light
import numpy as np
from PIL import Image

from develop import develop
from mathutils import Vector
from shapely.geometry import box

SHEET = dict(school=-102.67)
VIEWS = dict(
    sea=((84, 1, 2.2), (52, 15.5, 4.6), 28), street=((66, -17, 1.75), (43, 10, 4.4), 26),
    portico=((51.0, -0.4, 1.7), (51.0, 12, 2.9), 24), court=((49.9, 26.45, 2.1), (58, 26.45, 2.7), 17),
    fan=((58.6, 9.6, 1.65), (53.3, 17.2, 0.7), 28), close=((50.6, 1.2, 1.6), (47.6, 5.2, 2.6), 45), ring=((60.3, 21.2, 2.25), (60.2, 30.5, 2.1), 20), yard=((20, 40, 1.7), (37, 19, 4.5), 24),
    air=((92, -28, 34), (42, 16, 2), 32), row=((8, -9, 1.7), (30, 6, 3.4), 24), oratory=((42.10, 7.75, 7.05), (42.10, 1.0, 7.30), 20), chairs=((44.8, 7.6, 7.1), (40.6, 2.6, 6.6), 20), hall=((48.9, 17.3, 2.35), (41.6, 11.0, 2.3), 20), stair=((42.6, 14.9, 2.35), (43.6, 9.0, 3.3), 20), door=((40.0, 11.9, 7.1), (40.6, 2.0, 7.0), 24))


def ground(mats, M, Body, group):
    mats.update(gravel=M.surface("Forecourt gravel", "stadium_limestone_gravel_floor", "c9bb9d"),
                road=M.ground("Road", "8b8579", "767065", 110, height=0.004), sea=M.water(),
                land=M.ground("Dry ground", "a08e66", "7d7a4c", 9, 0.06, 0.05), pave=M.tiles("Pavement", "c9bfa9", "beb39c", 0.4, 0.75))
    b = Body("Ground", group)
    b.slab(box(-14, -3.2, 74, 48), -0.4, 0, "gravel")
    b.slab(box(-300, -6.2, 77, -3.2), -0.4, 0.02, "pave")
    b.slab(box(74, -3.2, 77, 300), -0.4, 0.02, "pave")
    b.slab(box(-300, -15, 86, -6.2), -0.4, -0.12, "road")
    b.slab(box(77, -6.2, 86, 300), -0.4, -0.12, "road")
    b.slab(box(-300, -19, 90, -15), -0.4, 0.02, "pave")
    b.slab(box(86, -19, 90, 300), -2.4, 0.02, "pave")
    b.slab(box(-300, 48, 74, 300), -0.4, -0.02, "land")
    b.slab(box(-300, -300, 90, -19), -0.4, -0.02, "land")
    b.slab(box(90, -900, 1500, 900), -2.6, -1.5, "sea")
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
    name, out, samples, width, views = sys.argv[1], File(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import materials as M
    from kit import Body
    t = time.time()
    model = __import__(name)
    group, mats, objects = model.build()
    print("BUILT", round(time.time() - t, 1), "s", {o.name: len(o.data.polygons) for o in objects}, flush=True)
    ground(mats, M, Body, group)
    s = bpy.context.scene
    light.setup(s)
    # The sheets' x axis points along bearing 192.67 on the ground, so turn the sun to match.
    light.light(s, hour=float(sys.argv[6]) if len(sys.argv) > 6 else 16.25, turn=SHEET.get(name, 0))
    stops = float(sys.argv[7]) if len(sys.argv) > 7 else -0.2
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.clip_end = 4000
    r = s.render
    r.engine, r.resolution_x, r.resolution_y = "CYCLES", width, width * 9 // 16
    c = s.cycles
    c.samples, c.use_denoising, c.max_bounces, c.use_adaptive_sampling = samples, True, 6, True
    c.adaptive_threshold, c.transparent_max_bounces = 0.05, 16
    r.use_persistent_data, r.image_settings.file_format = True, "OPEN_EXR"
    for v in views.split(","):
        at, to, lens = VIEWS[v]
        cam.location, cam.data.lens = at, lens
        cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        raw = out / f"{name}-{v}.exr"
        r.filepath = str(raw)
        t = time.time()
        bpy.ops.render.render(write_still=True)
        finish(raw, stops)
        print("VIEW", v, round(time.time() - t, 1), "s", flush=True)


main()
