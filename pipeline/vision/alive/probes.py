"""The town's own light at a few places, taken inside the finished town, for lighting and backing what is made outside it.

A ball is everything seen round one point, with distances. A sun map is the distance from the sun to whatever it strikes first, so that
a car can drive into a building's shadow. farm.py calls make() with the town open.
"""

from place import HERE, OUT

import json
import re
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

import lago
import light
import shoot

# Before the town: no buildings, streets, lamps or planting, and neither eucalyptus nor the palms of the streets, which came with the Italians.
LATER = re.compile(r"Red gum|Street|Grove|[Gg]arden|Avenue|Life •|Lamp|Phoenix|^Palm \d|Hedge|Boat|Set •|Lost|Unbuilt")

# Name, where from, hour, sky, pixels round the horizon, the part of the picture wanted, and the shot whose rules on what is shown apply.
PLACES = [
    ("marsh", (2960, -4330, 2.2), 6.3, "clear low", 2048, None, "marsh"),
    ("marshfar", (2960, -4330, 2.2), 6.3, "clear low", 8192, (0.42, 0.66, 0.456, 0.622), "marsh"),
    ("basil", (2752, -3943.2, 2.3), 8.4, "blue", 2048, None, "lago-29"),
    ("loaf", (2716, -3940.8, 2.6), 16.8, "clear", 2048, None, "lago-35"),
]


def before(scene):
    """Hide everything that came with the town, and return it."""
    names = {o.name for c in bpy.data.collections if shoot.BUILT.search(c.name) for o in c.all_objects}
    names |= {o.name for o in scene.objects if LATER.search(o.name)}
    out = [scene.objects[n] for n in names if not scene.objects[n].hide_render]
    for o in out:
        o.hide_render = True
    return out


def moving():
    """A ball in the middle of each moving thing's way, and a sun map wide enough for all of it."""
    for f in sorted((HERE / "scenes").glob("lago-??.json")):
        name = f.stem
        spec = next(s for s in lago.FILM if s["shot"] == name)
        flag = HERE / "scenes" / f"{name}.flag.json"
        way = np.array(json.loads(flag.read_text())["path"] if flag.exists() else [k[1:3] for c in json.loads(f.read_text())["cast"] for k in c["track"]], float)
        middle, span = np.median(way, 0), max(20.0, float(np.ptp(way, 0).max()) + 16)
        floor = spec.get("floor", 1.62)
        yield "ball", name, (*middle, floor + 1.45), spec, 384, None
        if spec.get("sky") not in ("dusk", "first"):
            yield "sun", name, (*((way.max(0) + way.min(0)) / 2), floor), spec, min(3600, int(span / 0.02)), span


def ball(scene, out, at, n, box):
    r, o = scene.render, shoot.camera(scene)
    # Longitude runs clockwise from -x, as in light.py.
    o.data.type = "PANO"
    lens = o.data if hasattr(o.data, "panorama_type") else o.data.cycles
    lens.panorama_type = "EQUIRECTANGULAR"
    o.matrix_world = Matrix.Translation(at) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    r.resolution_x, r.resolution_y = n, n // 2
    if box:
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box
        r.use_border = r.use_crop_to_border = True
    far = shoot.passes(scene, out.parent)
    bpy.ops.render.render(write_still=True)
    r.use_border = r.use_crop_to_border = False
    a, f = shoot.read(r.filepath), far()
    z = shoot.read(f)[..., 0]
    f.unlink()
    return dict(rgb=a.astype(np.float32), z=z.astype(np.float32), at=at)


def sunward(scene, out, at, n, span, turn):
    r, c, o = scene.render, scene.cycles, shoot.camera(scene)
    o.data.type, o.data.ortho_scale = "ORTHO", span
    m = turn.to_4x4()
    m.translation = Vector(at) + turn @ Vector((0, 0, 1)) * 400
    o.matrix_world = m
    r.resolution_x = r.resolution_y = n
    keep = c.direct_light_sampling_type, c.filter_width, c.max_bounces, c.use_denoising, r.image_settings.color_depth
    c.samples, c.use_denoising, c.max_bounces, c.filter_width, c.direct_light_sampling_type = 1, False, 0, 0.01, "FORWARD_PATH_TRACING"
    r.image_settings.color_depth = "32"
    far = shoot.passes(scene, out.parent)
    bpy.ops.render.render(write_still=True)
    f = far()
    z = shoot.read(f)[..., 0]
    f.unlink()
    c.direct_light_sampling_type, c.filter_width, c.max_bounces, c.use_denoising, r.image_settings.color_depth = keep
    return dict(z=z.astype(np.float32), way=np.array(m), span=span)


def make(scene, samples=64, say=print):
    folder = OUT / "probes"
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [("ball", name, at, dict(shot=show, hour=hour, sky=sky), n, box) for name, at, hour, sky, n, box, show in PLACES] + list(moving())
    for kind, name, at, spec, n, more in jobs:
        out = folder / f"{name}.{kind}.npz"
        if out.exists():
            continue
        t0, gone = time.time(), []
        try:
            shoot.quality(scene, 512, samples)
            shoot.show(spec["shot"], "grid")
            if spec["shot"] == "marsh":
                gone = before(scene)
            light.light(scene, spec.get("day", "1938-04-21"), spec["hour"], spec.get("sky", "blue"), sun=1.0)
            shoot.lamps(scene, 0.0)
            shoot.streets.wet(0.0)
            o = shoot.camera(scene)
            o.data.shift_x = o.data.shift_y = 0
            o.data.dof.use_dof = False
            sun = next(x for x in scene.objects if x.name.startswith("Sun") and x.type == "LIGHT")
            bpy.context.view_layer.update()
            turn = sun.matrix_world.to_3x3().normalized()
            scene.render.filepath = str(folder / "p.exr")
            if kind == "ball":
                note = ball(scene, out, at, n, more) | dict(sun_way=list(turn @ Vector((0, 0, 1))), sun_light=[sun.data.energy * x for x in sun.data.color])
            else:
                note = sunward(scene, out, at, n, more, turn)
            np.savez_compressed(out, **note)
            (folder / "p.exr").unlink(missing_ok=True)
            say(f"probe {name} {kind} {time.time() - t0:.0f} s")
        finally:
            shoot.camera(scene).data.type = "PERSP"
            for x in gone:
                x.hide_render = False
