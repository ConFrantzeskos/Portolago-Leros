"""Photograph a saved town. Keeps one Blender open and works through a list of jobs.

"$BLENDER" -b town.blend --python-exit-code 1 -P shoot.py -- jobs.txt out_folder [wait]

Each line of jobs.txt is one still: site:view width samples [key=value ...]
Keys override the view: hour, day, sky, stops, warmth, lens, fstop, at=x,y,z, to=x,y,z, name.
A line "shot name" renders the key pictures of that shot from shots.json beside jobs.txt, with depth, for reel.py.
A picture that already exists is not made again. With "wait", new lines are picked up until one says "stop".
"""

import json
import os
import re
import sys
import time

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

import light
import streets
sys.path.append(str(Path(__file__).resolve().parents[1]))
from engine import gpu_queue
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


def quality(scene, width, samples, high=None, stops=0.0):
    r, c = scene.render, scene.cycles
    # Setting the engine, even to what it already is, makes Blender rebuild the whole scene.
    if r.engine != "CYCLES":
        r.engine = "CYCLES"
    r.fps = 24
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, high or width * 9 // 16, 100
    r.use_persistent_data, r.use_motion_blur = True, False
    # A pixel stops when its noise falls below the threshold. Left alone, that would cut the finest settings short, so it tightens with them.
    # The test sees the picture before it is developed. In the dark the noise it allows grows with the square root of the brightening,
    # so a room that will be opened by some stops gets a threshold that much finer.
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, 0.01 * min(1, (128 / samples) ** 0.5) * 2 ** (-max(0, stops) / 2)
    c.use_denoising, c.denoiser, c.denoising_input_passes = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    # Pale rooms are lit by light that has bounced many times. The final pictures follow it further.
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = (16, 12, 6, 10, 32) if samples >= 512 else (10, 6, 4, 6, 24)
    c.sample_clamp_direct, c.sample_clamp_indirect = 0, 20
    c.caustics_reflective = c.caustics_refractive = False
    c.use_light_tree = True
    # The noise remover runs on the processor. Its makers mended "corrupted output on Apple M5 Pro/Max GPUs using Metal" only in
    # version 2.5.0, and this Blender carries 2.3.3.
    if hasattr(c, "denoising_use_gpu"):
        c.denoising_use_gpu = False
    r.image_settings.file_format, r.image_settings.color_depth, r.image_settings.exr_codec = "OPEN_EXR", "16", "ZIP"


def read(path):
    """Load a linear picture, top row first. One picture slot is used again and again,
    because adding or removing one makes Blender rebuild the whole scene before the next render."""
    im = bpy.data.images.get("Reader")
    if im is None:
        im = bpy.data.images.load(str(path))
        im.name, im.use_fake_user = "Reader", True
        im.colorspace_settings.name = "Linear Rec.709"
    else:
        im.filepath = str(path)
        im.reload()
    w, h = im.size
    a = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, -1)[::-1, :, :3].copy()


def camera(scene):
    o = bpy.data.objects.get("Eye")
    if not o:
        o = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
        scene.collection.objects.link(o)
        o.data.sensor_width, o.data.clip_start, o.data.clip_end = 36, 0.03, 60000
    # Choosing the camera again, even the same one, makes Blender rebuild the whole scene.
    if scene.camera != o:
        scene.camera = o
    return o


def aim(o, m, at, to, lens, fstop=8.0, level=False, slide=0.0):
    """Point the camera from one sheet position to another. level keeps upright lines upright, as a shift lens does.
    slide moves the picture sideways by that share of its width, for an old photograph that is only part of its negative."""
    a, b = m @ Vector(at), m @ Vector(to)
    d = b - a
    o.location, o.data.lens, o.data.shift_x = a, lens, slide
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
    # shape: height over width, for a picture that has to lie over an old print.
    quality(scene, int(width), int(samples), round(int(width) * spec["shape"] / 2) * 2 if "shape" in spec else None)
    light.light(scene, spec.get("day", light.DAY), spec.get("hour", 16.25), spec.get("sky", "blue"), air=spec.get("air", 1.0))
    show(key, spec.get("name", ""))
    lamps(scene, spec.get("lamps", 0.0))
    streets.wet(spec.get("wet", 0.0))
    aim(camera(scene), Matrix(sites[key]["matrix"]), spec["at"], spec["to"], spec.get("lens", 35), spec.get("fstop", 8), spec.get("level", abs(spec["to"][2] - spec["at"][2]) < 6), spec.get("slide", 0.0))
    scene.frame_set(int(spec.get("frame", 1)))
    raw = out / f"{name}.exr"
    scene.render.filepath = str(raw)
    t = time.time()
    with gpu_queue.turn("blender"):              # one program on the chip at a time; the next has its turn after this picture
        bpy.ops.render.render(write_still=True)
    Image.fromarray(develop(read(raw), spec.get("stops"), spec.get("warmth", 0.0), trim=spec.get("trim", 0.0))).save(done.with_suffix(".part"), "PNG")
    os.replace(done.with_suffix(".part"), done)
    print(f"DONE {name} {time.time() - t:.0f} s", flush=True)


def lamps(scene, on):
    """Switch every lamp whose object carries a "glow" value, in watts."""
    for o in scene.objects:
        if o.type == "LIGHT" and "glow" in o and o.data.energy != o["glow"] * on:
            o.data.energy = o["glow"] * on
    for m in bpy.data.materials:
        if "glow" in m:
            strength = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
            if abs(strength.default_value - m["glow"] * on) > 1e-6:
                strength.default_value = m["glow"] * on


HOME = {}           # the spot that stands at the middle of the world while a picture is drawn


def draw(scene):
    """Draw with the camera near the middle of the world, and put everything back.

    The town lies 4.6 km from the middle of its map. There a renderer's numbers go in steps of a quarter of a millimetre, and light comes
    through the edges of fine cloth as a lattice of white lines, or breaks up where two faces nearly meet. Near the middle the steps are
    a thousandth of that. Found and cured by the renderer on the M5."""
    bpy.context.view_layer.update()                                   # what was built or moved a moment ago still says it stands at the middle
    o = scene.camera
    at = o.matrix_world.translation.copy()
    if "at" not in HOME or (HOME["at"] - at).length > 150:            # stay where we are for neighbours, so that the town need not be laid out again
        HOME["at"] = Vector((round(at.x), round(at.y), 0.0))
    here = HOME["at"]
    # The few materials that go by the place on the map are told it
    for tree in [m.node_tree for m in bpy.data.materials if m.use_nodes and m.node_tree] + list(bpy.data.node_groups):
        if tree.bl_idname != "ShaderNodeTree":
            continue
        for n in [n for n in tree.nodes if n.bl_idname == "ShaderNodeNewGeometry" and n.outputs["Position"].is_linked]:
            for link in list(n.outputs["Position"].links):
                if link.to_node.name.startswith("On the map"):
                    link.to_node.inputs[1].default_value = here
                    continue
                add, to = tree.nodes.new("ShaderNodeVectorMath"), link.to_socket
                add.name, add.operation = "On the map", "ADD"
                add.inputs[1].default_value = here
                tree.links.new(n.outputs["Position"], add.inputs[0])
                tree.links.new(add.outputs[0], to)
    was = [(q, q.matrix_world.copy()) for q in scene.objects if q.parent is None]
    back = Matrix.Translation(-here)
    try:
        for q, m in was:
            q.matrix_world = back @ m
        with gpu_queue.turn("blender"):              # one program on the chip at a time; the next has its turn after this picture
            bpy.ops.render.render(write_still=True)
    finally:
        for q, m in was:
            q.matrix_world = m


FLYING = {}         # shot: the flags whose still cloth is out of the way while its key pictures are taken


def show(*names):
    """Some buildings and lights belong to one shot or one site alone. Hide them everywhere else."""
    for c in bpy.data.collections:
        if "only" in c:
            hide = not set(c["only"].split()) & set(names)
            if c.hide_render != hide:
                c.hide_render = hide
        elif "not" in c:             # and some belong everywhere but in a few shots, such as holiday flags in the years after
            c.hide_render = bool(set(c["not"].split()) & set(names))
    away = set().union(*(FLYING.get(n, ()) for n in names))
    for o in bpy.data.collections["Dressed"].objects if "Dressed" in bpy.data.collections else ():
        if "flies" in o and o.hide_render != (o["flies"] in away):
            o.hide_render = o["flies"] in away


INDOORS = re.compile(r"^(Interior|Barracks interior|Customs interior|Furniture and fittings|Lamps, chairs|Lost • Second storey interior|Wardrobe • )| • Shop • ")
BUILT = re.compile(r"as designed • |Mercato di Portolago|^Wardrobe")


def unseen(scene, spec):
    """The names of what a shot cannot show, so that it need not be held in memory: buildings far off and out of the frame, and
    rooms too far away to be looked into. The land, the streets and the planting always stay."""
    store = bpy.app.driver_namespace.setdefault("boxes", {})
    rows = [np.array(camera_row(spec, t), float) for t in np.linspace(0, spec.get("seconds", 1), 13)]
    out, lit = set(), spec.get("lamps", 0.0) > 0
    for group in bpy.data.collections:
        if not BUILT.search(group.name):
            continue
        for o in group.all_objects:
            if o.type != "MESH" or o.name in out:
                continue
            if o.name not in store:
                b = np.array([o.matrix_world @ Vector(q) for q in o.bound_box])
                store[o.name] = b.min(0), b.max(0)
            lo, hi = store[o.name]
            middle, radius, near, seen = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2, 1e9, False
            for c in rows:
                near = min(near, np.linalg.norm(np.maximum(0, np.maximum(lo - c[9:12], c[9:12] - hi))))
                d = middle - c[9:12]
                x, y, z = d @ c[0:3], d @ c[3:6], -(d @ c[6:9])
                tx = (0.55 + abs(spec.get("slide", 0.0))) / c[12]
                ty = 0.55 / c[12] * 9 / 16 + abs(c[13]) / c[12]
                seen = seen or (z > -radius and (abs(x) - tx * z) / np.hypot(1, tx) < radius and (abs(y) - ty * z) / np.hypot(1, ty) < radius)
            if INDOORS.search(o.name):
                gone = near > (400 if lit else 70) or (near > 40 and not seen)
            else:
                gone = near > 120 and not seen
            if gone:
                out.add(o.name)
    return out


def forget(scene, specs):
    """For tests on a small machine: throw away for good, from memory only, what none of these shots can show."""
    names = set.intersection(*(unseen(scene, s) for s in specs)) if specs else set()
    bpy.data.batch_remove([scene.objects[n] for n in names if n in scene.objects])
    for _ in range(4):
        bpy.data.orphans_purge(do_recursive=True)
    return len(names)


def leave_out(scene, spec):
    """Hide what the shot cannot show and bring back what the last one hid."""
    before, now = bpy.app.driver_namespace.setdefault("unseen", set()), unseen(scene, spec)
    for name in before - now:
        if name in scene.objects:
            scene.objects[name].hide_render = False
    out = {name for name in now if name in before or not scene.objects[name].hide_render}
    for name in out - before:
        scene.objects[name].hide_render = True
    bpy.app.driver_namespace["unseen"] = out
    return out


def passes(scene, folder):
    """Save the distance of each pixel beside every picture. Nothing in this set-up changes between renders,
    because any change to it makes Blender rebuild the whole scene. Returns the file that is written."""
    layer = scene.view_layers[0]
    # Panes of glass count as surfaces, so reflections stay on the glass.
    if not layer.use_pass_z:
        layer.use_pass_z, layer.use_pass_material_index, layer.pass_alpha_threshold = True, True, 0.02
    if not (scene.use_nodes and scene.node_tree and "Distance" in scene.node_tree.nodes):
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        src, end, far = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("CompositorNodeComposite"), tree.nodes.new("CompositorNodeOutputFile")
        far.name, far.base_path = "Distance", str(folder)
        far.format.file_format, far.format.color_mode, far.format.color_depth, far.format.exr_codec = "OPEN_EXR", "RGB", "32", "ZIP"
        far.file_slots[0].path = "distance"
        tree.links.new(src.outputs["Image"], end.inputs[0])
        # Distance in red. In green, the kind of thing the wind moves, from the number its material carries.
        both = tree.nodes.new("CompositorNodeCombineColor")
        tree.links.new(src.outputs["Depth"], both.inputs[0])
        tree.links.new(src.outputs["IndexMA"], both.inputs[1])
        tree.links.new(both.outputs[0], far.inputs[0])
    return lambda: max(Path(scene.node_tree.nodes["Distance"].base_path).glob("distance*.exr"), key=lambda f: f.stat().st_mtime)


MOVES = ((r"Date palm (leaflets|dead|ribs|stalks)|Palm Leaf|Palm Phoenix • (blue|fresh|frond|rachis|straw|weathered|young|shadow|dates)", 1), (r"Gum leaf|_leaves|_branches|_twigs|^searsia|^wild_rooibos|^shrub_|[Hh]edge leaf", 2),
         (r"^Meadow|^grass_|^dandelion|^weed_|^nettle|^flower_|[Ff]lower|Geranium leaf", 3), (r"awning canvas", 4), (r"^Boat ", 5), (r"^Gum (bark|limb|twig)", 6))


class Lost(SystemExit):
    """The graphics chip has lost part of the town. Only a new process brings it back, so this ends the run, and farm.py is started again."""


def whole(a, name, folder):
    """In a long run on a Mac short of memory the hills turned perfectly black and stayed so for every picture after. Of 19 such pictures the
    worst had 2.3 per cent of black points and six had 0.01 to 0.09. The most in a sound one was 0.004, in the gap under a floor.
    The first time, end the process. In a new one a little black is taken as real, and more than 0.1 per cent is a failure."""
    share = float((a[..., :3].max(-1) <= 0).mean())
    if share > 6e-5:
        note = Path(folder) / "lost.json"
        seen = json.loads(note.read_text()) if note.exists() else {}
        seen[name] = seen.get(name, 0) + 1
        note.write_text(json.dumps(seen))
        print(f"LOST {name} {100 * share:.3f}% of it is black, time {seen[name]}", flush=True)
        if seen[name] < 2:
            raise Lost(75)
        if share > 0.001:
            raise RuntimeError(f"{100 * share:.2f}% of {name} is perfectly black in a new process too")
    return a


def mark(materials):
    """Number the materials that move in the wind. Do it before the first picture."""
    for m in materials:
        m.pass_index = next((k for pattern, k in MOVES if re.search(pattern, m.name)), 0)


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
    light.light(scene, spec.get("day", light.DAY), spec["hour"], spec.get("sky", "blue"), sun=spec.get("sun", 1.0), air=spec.get("air", 1.0))
    lamps(scene, spec.get("lamps", 0.0))
    streets.wet(spec.get("wet", 0.0))
    n = len(spec["times"]) if spec.get("times") else spec.get("count", 5)
    times = spec.get("times") or ([spec["seconds"] * i / (n - 1) for i in range(n)] if n > 1 else [0.0])
    cams, o = [camera_row(spec, t) for t in times], camera(scene)
    # Each key reaches a little past the frame, so that nothing is missing at the edges between keys.
    wide = 1.05
    for c in cams:
        c[12], c[13] = c[12] / wide, c[13] / wide
    distance = passes(scene, out)
    r, cy = scene.render, scene.cycles
    t0 = time.time()
    for i, (t, c) in enumerate(zip(times, cams)):
        done = folder / f"{i:02d}.npz"
        if done.exists():
            continue
        o.matrix_world = Matrix(((c[0], c[3], c[6], c[9]), (c[1], c[4], c[7], c[10]), (c[2], c[5], c[8], c[11]), (0, 0, 0, 1)))
        o.data.lens, o.data.shift_x, o.data.shift_y = c[12] * 36, spec.get("slide", 0.0) / wide, c[13]
        focus(o, spec)
        scene.frame_set(1 + round(t * 24))
        light_file, deep_file = folder / f"c{i:02d}.exr", folder / f"z{i:02d}.exr"
        quality(scene, round(width * wide / 2) * 2, spec.get("samples", 64), round(high * wide / 2) * 2)
        r.filter_size = 1.5
        # A picture finished before a stop is kept, and only its distances are taken again.
        if not light_file.exists():
            r.filepath = str(light_file.with_suffix(".part.exr"))
            draw(scene)
            whole(read(light_file.with_suffix(".part.exr")), f"{name} {i:02d}", out)
            os.replace(light_file.with_suffix(".part.exr"), light_file)
        focus(o, {})
        # Distance is taken at twice the size with one ray through the middle of each pixel, so outlines are crisp.
        r.resolution_percentage, r.filepath = 200, str(deep_file)
        cy.samples, cy.use_denoising, cy.max_bounces, cy.filter_width, r.image_settings.color_depth = 1, False, 0, 0.01, "32"
        # Only the distance matters here, so no ray need look for a light.
        how, cy.direct_light_sampling_type = cy.direct_light_sampling_type, "FORWARD_PATH_TRACING"
        # Two halves, lower then upper: a whole sheet at once needs more memory than the town leaves free.
        halves, far, r.use_border, r.use_crop_to_border, r.border_min_x, r.border_max_x = [], [], True, True, 0, 1
        for low in (0.0, 0.5):
            r.border_min_y, r.border_max_y = low, low + 0.5
            draw(scene)
            far.append(distance())
            halves.append(read(far[-1]))
        r.use_border = r.use_crop_to_border = False
        cy.filter_width, cy.direct_light_sampling_type = 1.5, how
        both = np.concatenate(halves[::-1])
        assert both.shape[:2] == (2 * round(high * wide / 2) * 2, 2 * round(width * wide / 2) * 2), both.shape
        np.savez(folder / f"{i:02d}.part.npz", rgb=read(light_file).astype(np.float16), z=np.minimum(both[..., 0], 60000).astype(np.float16), kind=np.round(both[..., 1]).astype(np.uint8))
        os.replace(folder / f"{i:02d}.part.npz", done)
        light_file.unlink()
        deep_file.unlink()
        for f in set(far):
            f.unlink()
        if not all((folder / f"{k:02d}.npz").exists() for k in range(n)):
            return False
    o = next(o for o in scene.objects if o.name.startswith("Sun") and o.type == "LIGHT")
    way = o.matrix_world.to_3x3() @ Vector((0, 0, 1))
    note = dict(name=name, times=times, cams=[list(map(float, c)) for c in cams], size=[width, high],
                sun_way=list(way), sun_light=[o.data.energy * x for x in o.data.color], daylight=min(1.0, max(0.0, way.z * 4)))
    (folder / "keys.json").write_text(json.dumps(note))
    Image.fromarray(develop(np.load(folder / f"{n // 2:02d}.npz")["rgb"], spec.get("stops"), spec.get("warmth", 0.0), trim=spec["trim"] if isinstance(spec.get("trim"), float) else 0.0)).save(out / f"{name}.jpg", quality=93)
    print(f"DONE {name} {n} keys {time.time() - t0:.0f} s", flush=True)
    return True


def focus(o, spec):
    """Everything is sharp unless a shot asks for an aperture, as (f-number, metres to what is sharp)."""
    d = o.data.dof
    d.use_dof = bool(spec.get("focus"))
    if d.use_dof:
        d.aperture_fstop, d.focus_distance, d.aperture_blades, d.aperture_ratio = float(spec["focus"][0]), float(spec["focus"][1]), 9, 1.0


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
    seen, failed = 0, 0
    while True:
        lines = [x.strip() for x in jobs.read_text().splitlines() if x.strip() and not x.startswith("#")]
        for line in lines[seen:]:
            seen += 1
            if line == "stop":
                return failed
            try:
                if line.startswith("shot "):
                    name = line.split()[1]
                    moving(scene, sites, name, json.loads(jobs.with_name("shots.json").read_text())[name], out)
                    continue
                still(scene, sites, line, out)
            except Exception as e:
                failed += 1
                print("FAILED", line, repr(e), flush=True)
        if not wait:
            return failed
        time.sleep(2)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
