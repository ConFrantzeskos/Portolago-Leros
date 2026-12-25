"""One stage for rival versions of the same thing: same ground, same sun, same lenses, same print.

BL stage.py subject entry.py out [w=1280] [samples=64] [threads=6] [view ...]

subject is stone, cement or gum. entry.py must have build(), which returns a list of objects that are not linked to any scene yet.
It draws on the processor, so that it can run beside the long render on the graphics chip. See README.md for what each subject must measure.
"""

import importlib.util
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]
import light
import materials as M
import shoot
from develop import develop

# Where the camera stands, what it looks at, its lens in millimetres, and the hour on 21 April 1938.
VIEWS = {
    "stone": {"far": ((-6.5, -9.5, 1.65), (0.4, 0.0, 2.6), 35, 15.3), "near": ((-1.9, -2.2, 1.65), (-0.2, 0.0, 1.7), 40, 15.3), "raking": ((-3.6, -1.0, 1.60), (0.6, 0.0, 1.5), 50, 11.8)},
    "cement": {"street": ((-7.0, -4.2, 1.65), (3.0, 0.4, 0.2), 32, 10.5), "kerb": ((-1.6, -1.9, 1.10), (0.6, 0.3, 0.05), 40, 10.5), "low": ((-5.5, -2.4, 1.50), (4.0, 0.2, 0.3), 40, 17.3)},
    "gum": {"far": ((-9.0, -12.0, 1.65), (0.0, 0.0, 3.1), 35, 10.5), "crown": ((-3.4, -4.4, 1.65), (0.0, 0.0, 4.3), 45, 10.5), "trunk": ((-1.5, -1.9, 1.55), (0.0, 0.0, 1.2), 45, 10.5)},
}


def plane(name, corners, mat):
    m = bpy.data.meshes.new(name)
    m.from_pydata(corners, [], [(0, 1, 2, 3)])
    m.materials.append(mat)
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)


def main():
    words, opts = [a for a in sys.argv[1:] if "=" not in a], dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    subject, entry, out = words[0], Path(words[1]).resolve(), Path(words[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    earth = M.surface("Stage ground", "plastered_wall_04", "a99b82", 0.6, 0.4, 0.004)
    low = -0.02 if subject != "cement" else -0.05
    plane("Stage ground", [(-70, -70, low), (70, -70, low), (70, 70, low), (-70, 70, low)], earth)
    if subject == "cement":
        wall = M.plaster("Stage wall", "ece4d3")
        plane("Stage wall", [(-14, 2.6, -0.1), (14, 2.6, -0.1), (14, 2.6, 5.0), (-14, 2.6, 5.0)], wall)
    spec = importlib.util.spec_from_file_location("entry", entry)
    maker, t = importlib.util.module_from_spec(spec), time.time()
    spec.loader.exec_module(maker)
    made = maker.build()
    for o in made:
        scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    box = np.array([o.matrix_world @ Vector(c) for o in made if o.type == "MESH" for c in o.bound_box])
    note = dict(faces=sum(len(o.data.polygons) for o in made if o.type == "MESH"), built=round(time.time() - t, 1), low=box.min(0).round(3).tolist(), high=box.max(0).round(3).tolist(), seconds={})
    light.setup(scene)
    lens = bpy.data.cameras.new("Stage camera")
    eye = bpy.data.objects.new("Stage camera", lens)
    scene.collection.objects.link(eye)
    scene.camera = eye
    r, width = scene.render, int(opts.get("w", 1280))
    r.engine, scene.cycles.device = "CYCLES", "CPU"
    r.resolution_x, r.resolution_y = width, width * 9 // 16
    scene.cycles.samples, scene.cycles.use_denoising = int(opts.get("samples", 64)), True
    r.threads_mode, r.threads = "FIXED", int(opts.get("threads", 6))
    r.image_settings.file_format, r.image_settings.color_mode = "OPEN_EXR", "RGB"
    for name in words[3:] or VIEWS[subject]:
        at, to, mm, hour = VIEWS[subject][name]
        light.light(scene, "1938-04-21", hour, "clear")
        eye.location, lens.lens = at, mm
        eye.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        t, exr = time.time(), out / f"{subject}-{name}.exr"
        r.filepath = str(exr)
        bpy.ops.render.render(write_still=True)
        Image.fromarray(develop(shoot.read(exr).astype(np.float32))).save(exr.with_suffix(".png"))
        exr.unlink()
        note["seconds"][name] = round(time.time() - t)
        print("STAGED", subject, name, note["seconds"][name], "s", flush=True)
    (out / f"{subject}.json").write_text(json.dumps(note, indent=1))
    print(json.dumps(note), flush=True)


if __name__ == "__main__":
    main()
