"""Take the pictures of the places elsewhere on Leros.

    bl/bin/python pipeline/vision/isole/make.py all out                      every place, at the settings for a first look
    bl/bin/python pipeline/vision/isole/make.py dogana out wide=2400 samples=1024

Each place is a module here with a function scene() that builds it and returns its Stage and its views:
name -> dict(at, to, lens, hour, day, sky, ...), in the place's own axes. Pictures are 4 to 3 unless a view gives its own shape. The light is kept in <name>.npz and
the finished picture beside it, <name>.jpg.
"""

import importlib
import sys
import time
from pathlib import Path

import stage  # noqa: F401 (puts the folder above this one on the path)
import bpy
import numpy as np
from mathutils import Matrix

PLACES = ["carabinieri", "dogana", "lepida", "sangiorgio", "mercato", "merikia", "parteni", "centrale", "cimitero", "ascolto", "cazzuni"]


def take(name, out, wide=1200, samples=64, only=None, threads=0, shape=0.75, view=None, part=None):
    import light
    import shoot
    import veil
    t = time.time()
    s, views = importlib.import_module(name).scene(**({"view": only} if only else {}))
    if only and only not in views:
        sys.exit(f"{name} has no view called {only}. It has: {', '.join(views)}")
    scene = s.scene
    shoot.device(scene)
    if threads:
        scene.render.threads_mode, scene.render.threads = "FIXED", threads
    print("BUILT", name, round(time.time() - t), "s", flush=True)
    if not scene.world or "folder" not in scene.world:
        light.setup(scene)
    print("AIR before", veil.wrap(), "materials", flush=True)
    for key, v in views.items():
        if only and key != only:
            continue
        shoot.quality(scene, wide, samples, round(wide * v.get("shape", shape)))
        s.look(v.get("day", light.DAY), v["hour"], v.get("sky", "blue"), sun=v.get("sun", 1.0), air=v.get("air", 1.0))
        o = shoot.camera(scene)
        shoot.aim(o, Matrix(), v["at"], v["to"], v["lens"], v.get("fstop", 9.0), v.get("level", True))
        o.data.shift_x = v.get("shift", 0.0)
        file = out / f"{name}{'' if key == 'main' else '-' + key}"
        r = scene.render
        r.use_border = r.use_crop_to_border = bool(part)
        if part:                                             # a piece of the picture for a close look: left, top, right, bottom as shares of it
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = part[0], part[2], 1 - part[3], 1 - part[1]
            file = file.with_name(file.name + "-part")
        scene.render.filepath = str(file) + ".exr"
        bpy.ops.render.render(write_still=True)
        a = shoot.read(scene.render.filepath)
        Path(scene.render.filepath).unlink()
        np.savez_compressed(str(file) + ".npz", rgb=a.astype(np.float16))
        develop(a, v, str(file) + ".jpg")
        print("TOOK", file.name, round(time.time() - t), "s, black", f"{100 * float((a.max(2) <= 0).mean()):.3f} %", flush=True)


def develop(a, v, path):
    import develop as d
    from PIL import Image
    Image.fromarray(d.develop(a.astype(np.float32), None, v.get("warmth", 0.0), trim=v.get("trim", 0.0), colour=v.get("colour", 0.95))).save(path, quality=95, subsampling=0)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = Path(a[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    more = {k: (v if k == "only" else [float(q) for q in v.split(",")] if k == "part" else float(v) if k == "shape" else int(v)) for k, v in (x.split("=") for x in a[2:])}
    for name in PLACES if a[0] == "all" else a[0].split(","):
        take(name, out, **more)
