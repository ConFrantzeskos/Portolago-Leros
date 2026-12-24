"""Render the shots saved in a scene. Needs only Blender, so any computer can take a share.

"$BLENDER" -b scene.blend --python-exit-code 1 -P pipeline/vision/render.py -- list
... -- bench
... -- still SHOT SECONDS out.png [width] [samples]
... -- shot SHOT out_folder [first last]

A finished frame is never drawn twice, so a stopped shot carries on where it left off.
"""

import json
import os
import platform
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy

from light import light

FPS = 24


def device(scene):
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("METAL", "OPTIX", "CUDA", "HIP"):
        try:
            p.compute_device_type = kind
        except TypeError:
            continue
        p.get_devices()
        found = [d for d in p.devices if d.type == kind]
        if found:
            for d in p.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            return kind, [d.name for d in found]
    return "CPU", [platform.processor() or platform.machine()]


def quality(scene, width=1920, samples=96):
    r, c = scene.render, scene.cycles
    r.engine, r.fps = "CYCLES", FPS
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, width * 9 // 16, 100
    r.use_persistent_data = True
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, 0.02
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 8, 4, 3, 6
    c.transparent_max_bounces = 24
    c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive = 6, False, False
    r.use_motion_blur, r.motion_blur_shutter = True, 0.4
    if hasattr(c, "denoising_use_gpu"):
        c.denoising_use_gpu = c.device == "GPU"


def choose(scene, name):
    shots = {o["shot"]: o for o in scene.objects if o.type == "CAMERA" and "shot" in o}
    if name not in shots:
        raise SystemExit(f"No shot called {name}. Choose from {', '.join(sorted(shots))}")
    cam = shots[name]
    scene.camera = cam
    light(scene, **json.loads(cam["light"]))
    return cam, int(cam["first"]), int(cam["last"])


def draw(scene, frame, target):
    target = Path(target).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name("part-" + target.name)
    scene.frame_set(frame)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    scene.render.filepath = str(part)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(part, target)
    return time.time() - t


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    scene = bpy.context.scene
    names = sorted(o["shot"] for o in scene.objects if o.type == "CAMERA" and "shot" in o)
    if a[0] == "list":
        for n in names:
            _, first, last = choose(scene, n)
            print(f"SHOT {n}: {last - first + 1} frames, {(last - first + 1) / FPS:.1f} s")
        return
    print("DEVICE", *device(scene), flush=True)
    quality(scene)
    if a[0] == "bench":
        for n in names:
            _, first, last = choose(scene, n)
            draw(scene, (first + last) // 2, f"work/vision/bench/{n}-warm.png")
            t = draw(scene, (first + last) // 2 + 1, f"work/vision/bench/{n}.png")
            print(f"BENCH {n}: {t:.1f} s a frame, {t * (last - first + 1) / 3600:.1f} h for the shot", flush=True)
    elif a[0] == "still":
        cam, first, last = choose(scene, a[1])
        width, samples = (int(x) for x in (a[4:6] + ["1920", "96"][len(a[4:6]):]))
        quality(scene, width, samples)
        print(f"STILL {a[1]} {draw(scene, min(last, first + round(float(a[2]) * FPS)), a[3]):.1f} s")
    elif a[0] == "shot":
        cam, first, last = choose(scene, a[1])
        lo, hi = (int(x) for x in a[3:5]) if len(a) > 3 else (first, last)
        for f in range(max(first, lo), min(last, hi) + 1):
            target = Path(a[2]) / a[1] / f"{f - first:05d}.png"
            if not target.exists():
                print(f"FRAME {f - first} of {last - first}: {draw(scene, f, target):.1f} s", flush=True)
    else:
        raise SystemExit(__doc__)


main()
