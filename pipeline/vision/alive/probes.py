"""The town's own light at a few places, taken inside the finished town, for lighting and backing what is made outside it.

A ball is everything seen round one point, with distances. A sun map is the distance from the sun to whatever it strikes first, so that
a car can drive into a building's shadow. farm.py calls make() with the town open.
"""

from place import HERE, OUT, scene as cast

import json
import re
import time
from math import cos, radians, sin

import bpy
import numpy as np
from mathutils import Matrix, Vector

import lago
import light
import shoot

# Before the town: no buildings, streets, lamps or planting, and neither eucalyptus nor the palms of the streets, which came with the Italians.
LATER = re.compile(r"Red gum|Young gum|Street|Grove|[Gg]arden|Avenue|Life •|Lamp|Phoenix|^Palm \d|Hedge|Boat|Set •|Lost|Unbuilt")

# Name, where from, hour, sky, pixels round the horizon, the part of the picture wanted, and the shot whose rules on what is shown, and whose day, apply.
PLACES = [
    ("marsh", (2960, -4330, 2.2), 6.3, "clear low", 2048, None, "marsh"),
    ("marshfar", (2960, -4330, 2.2), 6.3, "clear low", 8192, (0.42, 0.66, 0.456, 0.622), "marsh"),
    ("basil", (2752, -3943.2, 2.3), 8.4, "blue", 2048, None, "lago-29"),
    ("cement", (2742, -3862, 2.1), 7.7, "clear", 4096, None, "before"),  # where the ring of the market will stand
    ("loaf", (2716, -3940.8, 2.6), 15.2, "clear", 2048, None, "lago-35"),
]
# The shot each of these places belongs to, so that a shot taken again by name finds its background too.
FOR = {"marsh": "lago-02", "marshfar": "lago-02", "basil": "lago-29", "loaf": "lago-35", "cement": "lago-43"}


def before(scene):
    """Hide everything that came with the town, and return it."""
    names = {o.name for c in bpy.data.collections if shoot.BUILT.search(c.name) for o in c.all_objects}
    names |= {o.name for o in scene.objects if LATER.search(o.name) or "since" in o or o.name.startswith("Dress •")}
    out = [scene.objects[n] for n in names if not scene.objects[n].hide_render]
    for o in out:
        o.hide_render = True
    return out


def moving(only=None):
    """A ball in the middle of each moving thing's way, or by the flag that looms largest, and a sun map wide enough for all of it."""
    table = json.loads((OUT / "shots.json").read_text())
    for name in [only] if only else sorted(f.stem for f in (HERE / "scenes").glob("lago-??.json")):
        note, flag = cast(name), HERE / "scenes" / f"{name}.flag.json"
        spec = table[name] | next((s for s in lago.FILM if s["shot"] == name), {}) | dict(shot=name)
        hung = [note["flags"][c["clip"]] | dict(big=c["big"]) for c in note["cast"] if c.get("clip") in note["flags"]]
        aloft = json.loads(flag.read_text()) if flag.exists() else None
        way = [k[1:3] for c in note["cast"] for k in c.get("track", [])] + (aloft["path"] if aloft else [])
        if not way + hung:
            continue
        floor = spec.get("floor", 1.62)
        # A flag hauled down from a roof is lit up there, and its shadow falls there.
        if aloft and aloft["ground"] > floor + 3:
            floor = aloft["ground"]
        middle = (*np.median(np.array(way, float), 0), floor + (0.6 * aloft["mast"] if aloft and floor == aloft["ground"] else 1.45)) if way else None
        way = np.array(way + [f["path"][0] for f in hung], float)
        if middle is None:
            f = max(hung, key=lambda f: f["big"])
            out = 0.6 * f["mast"] * sin(radians(f["lean"])) + 0.5
            middle = (f["path"][0][0] + out * sin(f["turn"]), f["path"][0][1] - out * cos(f["turn"]), f["ground"] + 0.6 * f["mast"])
            floor = min(f["ground"] for f in hung)
        span = max(20.0, float(np.ptp(way, 0).max()) + 16)
        yield "ball", name, middle, spec, 384, None
        if light.sun_at(spec.get("day", "1938-04-21"), spec["hour"])[0] > 0.5 and spec.get("sky") != "dusk":
            yield "sun", name, (*((way.max(0) + way.min(0)) / 2), floor), spec, min(3600, int(span / 0.02)), span


def flat(seen):
    """What light.seen() did, as one row: the colour kept, the strength, and the coast's air in red, green and blue."""
    return (*seen[:2], *seen[2])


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


def make(scene, samples=64, say=print, only=None):
    """All of them, or the ones of a single shot."""
    folder = OUT / "probes"
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [("ball", name, at, dict(shot=show, hour=hour, sky=sky, day=next((s["day"] for s in lago.FILM if s["shot"] == show and "day" in s), "1938-04-21")), n, box) for name, at, hour, sky, n, box, show in PLACES if not only or FOR.get(name) == only] + list(moving(only))
    for kind, name, at, spec, n, more in jobs:
        out = folder / f"{name}.{kind}.npz"
        if out.exists():
            continue
        t0, gone = time.time(), []
        try:
            shoot.quality(scene, 512, samples)
            shoot.show(spec["shot"], spec.get("place", "grid"))
            if spec["shot"] in ("marsh", "before"):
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
                note = ball(scene, out, at, n, more) | dict(sun_way=list(turn @ Vector((0, 0, 1))), sun_light=[sun.data.energy * x for x in sun.data.color],
                                                              seen=flat(light.seen(light.sun_at(spec.get("day", "1938-04-21"), spec["hour"])[0], spec.get("sky", "blue"))))
            else:
                note = sunward(scene, out, at, n, more, turn)
            np.savez_compressed(out, **note)
            (folder / "p.exr").unlink(missing_ok=True)
            say(f"probe {name} {kind} {time.time() - t0:.0f} s")
        finally:
            shoot.camera(scene).data.type = "PERSP"
            for x in gone:
                x.hide_render = False
