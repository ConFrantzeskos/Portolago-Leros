"""The raid of Sunday 26 September 1943, on one clock.

"$BLENDER" -b -P raid.py -- <town.blend> <folder> [shot ...] [width=1920 samples=96 step=1 at=<seconds,…> clouds=<folder> ffmpeg=<path>]
"$BLENDER" -b -P raid.py -- join <folder> <shot> [clouds=<folder>] [without=blast] [with=<film or folder>] [how=alpha|key|over] [key=0,1,0] [matte=<white on black>] [first=0] [last=<inclusive>] [to=<folder>]
"$BLENDER" -b -P raid.py -- pack <folder> <shot> [clouds=<folder>]

The first takes the plates: bay, ships and aircraft with the clouds' shadow, reflection and firelight. The clouds themselves are a layer, laid over
each plate as it is done (layers.py). join lays them again without new plates, and can put an explosion made elsewhere in the place of ours.
pack writes what the maker of such an explosion needs: see film/site/review/explosion.md.

T = 0 is the first bomb in the water: just after nine by the island's clock, shortly before ten by the Greek ship's, 9.0 by the sun.

On record: two destroyers at buoys near the middle of the bay, Intrepid some 200 to 370 m east of Vasilissa Olga. No alarm. Aircraft in from
the open sea over Cape Katsouni, along the bay, diving from about 1,500 m and letting go at 300 to 400 m. Intrepid hit abaft the funnels by one
bomb, with a scream of steam. In the third wave Vasilissa Olga hit behind the after funnel. A magazine went up, the stern came away, and some
thirteen minutes after the first bombs her bow stood up and sank. Sources: docs in film/site/review and the archive list.
Inferred: the exact berths, the headings (the bombing came from her port side, so she lay head to a north-west wind), the angle of the dive,
where each near miss fell, the number of columns, the shape of the smoke. No emblem, number or unit is shown, and no person.
"""

import shutil
import sys
from math import cos, exp, pi, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import numpy as np
from mathutils import Matrix, Vector

import bombers
import destroyers
import layers
from raidplan import BOW, DAY, FIRST, HEAD, HOUR, INTREPID, OLGA, SEA, SHOTS, THIRD, WIND, dive, lying, row, strikes


def berth(ship):
    return Matrix.Translation((*(OLGA if ship == "olga" else INTREPID), SEA)) @ Matrix.Rotation(radians(HEAD), 4, "Z")


def flight(row, target, course):
    """World matrix from one row of a path."""
    _, s, y, z, g, bank, h = row
    turn = Matrix.Rotation(radians(course), 4, "Z")
    return Matrix.Translation((*target, SEA)) @ turn @ Matrix.Translation((s, y, z)) @ Matrix.Rotation(h, 4, "Z") @ Matrix.Rotation(-g, 4, "Y") @ Matrix.Rotation(-bank, 4, "X")


# ---------------------------------------------------------------- things that move

def ensign(kind, wide=2.6):
    """A flag as a sheet, with its picture painted in. shape(t) bends it in the wind."""
    n, m = 40, 24
    w, h = 720, 432
    a = np.ones((h, w, 3), np.float32) * np.array([0.80, 0.78, 0.72], np.float32)
    y, x = np.mgrid[0:h, 0:w]
    y, x = (y + 0.5) / h, (x + 0.5) / w
    if kind == "greece":                                              # the ensign of the royal navy: nine stripes, the cross and the crown
        blue = np.array([0.055, 0.17, 0.46], np.float32)
        a[(np.floor(y * 9) % 2) == 0] = blue
        c, d = 5 / 9 * h / w, 5 / 9
        q = (x < c) & (y < d)
        a[q] = blue
        a[q & ((np.abs(x - c / 2) < c * 0.1) | (np.abs(y - d / 2) < d * 0.1))] = (0.80, 0.78, 0.72)
        r = np.hypot((x - c / 2) * w, (y - d / 2) * h) / h
        a[(r < 0.045) & (y < d / 2 + 0.02)] = (0.62, 0.42, 0.07)
    else:                                                             # the white ensign
        red, blue = np.array([0.55, 0.02, 0.03], np.float32), np.array([0.02, 0.04, 0.18], np.float32)
        u, v = x / 0.5, y / 0.5
        q = (u < 1) & (v < 1)
        a[(np.abs(x - 0.5) < 0.035) | (np.abs(y - 0.5) < 0.058)] = red
        a[q] = blue
        k, j = (u - 0.5) * 2, (v - 0.5) * 2
        diag = np.minimum(np.abs(k - j), np.abs(k + j))
        a[q & (diag < 0.22)] = (0.80, 0.78, 0.72)
        a[q & (diag < 0.08)] = red
        a[q & ((np.abs(k) < 0.17) | (np.abs(j) < 0.30))] = (0.80, 0.78, 0.72)
        a[q & ((np.abs(k) < 0.10) | (np.abs(j) < 0.18))] = red
    img = bpy.data.images.new("Ensign " + kind, w, h, float_buffer=True)
    img.colorspace_settings.name = "Linear Rec.709"
    img.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], 2)[::-1].ravel())
    img.pack()
    me = bpy.data.meshes.new("Ensign " + kind)
    me.from_pydata([(0, 0, 0)] * (n * m), [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)])
    uv = me.uv_layers.new(name="uv")
    for loop in me.loops:
        j, i = divmod(loop.vertex_index, n)
        uv.data[loop.index].uv = (i / (n - 1), 1 - j / (m - 1))
    mat = bpy.data.materials.new("Ensign " + kind)
    mat.use_nodes = True
    t = mat.node_tree
    b = t.nodes["Principled BSDF"]
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = img
    t.links.new(tex.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Transmission Weight"].default_value = 0.0
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("Ensign " + kind, me)
    tall = wide * h / w

    def shape(time):
        s, z = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m))
        wave = 0.20 * wide * s**0.8 * np.sin(2 * pi * (s * 1.25 - time * 0.95) + z * 0.9) + 0.07 * wide * s * np.sin(2 * pi * (s * 2.6 - time * 1.7) + z * 2.4)
        p = np.stack([s * wide * 0.93, wave, -z * tall - 0.16 * wide * s**2 - 0.03 * wide * s * np.sin(2 * pi * (s - time * 0.8))], -1)
        me.vertices.foreach_set("co", p.reshape(-1, 3).astype(np.float32).ravel())
        me.update()

    shape(0.0)
    return o, shape


def foam():
    """White water where something has fallen or burnt: a ragged sheet that thins with age. The object's own colour carries the age."""
    import materials as M
    t = M.Tree("Foam")
    s = t.shader((0.80, 0.84, 0.86, 1), 0.9)
    at = t.place()
    info = t.add("ShaderNodeObjectInfo")
    d = t.add("ShaderNodeVectorMath", operation="LENGTH")
    t.links.new(at.outputs[0] if hasattr(at, "outputs") else at, d.inputs[0])
    n = t.noise(at, 0.55, 7, 0.68)
    age = t.add("ShaderNodeSeparateColor")
    t.links.new(info.outputs["Color"], age.inputs[0])
    m = t.add("ShaderNodeMath", operation="SUBTRACT")
    t.links.new(n.outputs[0], m.inputs[0])
    t.links.new(age.outputs[0], m.inputs[1])                         # red = the noise below this shows no foam
    r = t.add("ShaderNodeMapRange")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.0, 0.07
    t.links.new(m.outputs[0], r.inputs["Value"])
    e = t.add("ShaderNodeMapRange")                                   # soft towards the rim, whose radius is 1 in the object's own size
    e.interpolation_type = "SMOOTHSTEP"
    e.inputs["From Min"].default_value, e.inputs["From Max"].default_value = 1.0, 0.55
    g = t.add("ShaderNodeTexCoord")
    l = t.add("ShaderNodeVectorMath", operation="LENGTH")
    t.links.new(g.outputs["Object"], l.inputs[0])
    t.links.new(l.outputs["Value"], e.inputs["Value"])
    k = t.add("ShaderNodeMath", operation="MULTIPLY")
    t.links.new(r.outputs[0], k.inputs[0])
    t.links.new(e.outputs[0], k.inputs[1])
    t.links.new(k.outputs[0], s.inputs["Alpha"])
    return t.mat


class Raid:
    """Everything that moves in the raid, put into a scene. at(T) sets it to a moment. With blur, what flies or falls is keyed from that moment to the next
    picture, so that the shutter sees it move."""

    def __init__(self, scene, fps=24, blur=False):
        self.scene, self.fps, self.blur = scene, fps, blur
        if blur:                                                      # half a picture's time, from the moment itself
            bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
            scene.render.use_motion_blur, scene.render.motion_blur_shutter, scene.render.motion_blur_position = True, 0.5, "START"
            scene.frame_set(0)
        self.group = bpy.data.collections.new("Raid")
        scene.collection.children.link(self.group)
        put = self.put
        self.ships = {}
        for k in ("olga", "intrepid"):
            self.ships[k] = [put(o, berth(k)) for o in destroyers.build(k)]
        self.parts = []
        for (a, b), hinge, way in zip(destroyers.broken("olga"), (-9.0, -35.0), (-1, 1)):
            put(a)
            put(b)
            self.parts.append((a, b, hinge, way))
        self.flags = []
        for k, ship in (("greece", "olga"), ("britain", "intrepid")):
            o, shape = ensign(k)
            put(o, berth(ship) @ Matrix.Translation((destroyers.STERN + 0.6, 0.0, 6.4)) @ Matrix.Rotation(radians(180 + 8), 4, "Z"))
            self.flags.append((o, shape, 0.37 * len(self.flags), ship))
        self.strikes = strikes()
        self.planes, self.bombs, self.spots = [], [], []
        first = bombers.junkers(brakes=True, loaded=True)
        first = first[0] if isinstance(first, (list, tuple)) else first
        shell = bombers.bomb()
        shell = shell[0] if isinstance(shell, (list, tuple)) else shell
        sheet = bpy.data.meshes.new("Foam")
        ring = [(cos(2 * pi * k / 48), sin(2 * pi * k / 48), 0) for k in range(48)]
        sheet.from_pydata(ring, [], [tuple(range(48))])
        sheet.materials.append(foam())
        for n, s in enumerate(self.strikes):
            if s["course"] is not None:
                o = put(bpy.data.objects.new(f"Aircraft {n}", first.data))
                self.planes.append((o, s, dive(round(s["angle"], 1), turn=float(s["turn"]))[0]))
            o = put(bpy.data.objects.new(f"Bomb {n}", shell.data))
            lead = s["course"] if s["course"] is not None else self.strikes[n - 1]["course"]
            self.bombs.append((o, s, dive(52.0)[1], lead))
            if not s["hit"]:
                o = put(bpy.data.objects.new(f"Foam {n}", sheet))
                o.visible_shadow = False
                self.spots.append((o, s))

    def put(self, o, at=None):
        self.group.objects.link(o)
        if at is not None:
            o.matrix_world = at
        return o

    def fly(self, o, path, k, at, course):
        """Put a thing on its path at its own second k, and with blur give it a key there and one at the next picture."""
        place = lambda k: flight([np.interp(k, path[:, 0], path[:, c]) for c in range(7)], at, course)
        if not self.blur:
            o.matrix_world = place(k)
            return
        o.rotation_mode, last = "QUATERNION", None
        for frame in (0, 1):
            where, turn, _ = place(k + frame / self.fps).decompose()
            if last is not None:
                turn.make_compatible(last)
            o.location, o.rotation_quaternion, last = where, turn, turn
            o.keyframe_insert("location", frame=frame)
            o.keyframe_insert("rotation_quaternion", frame=frame)

    def at(self, T):
        """Set the scene to a moment of the raid. Things that are not there yet are hidden."""
        for o, s, path in self.planes:
            k = T - s["t"]
            on = path[0, 0] < k < path[-1, 0]
            o.hide_render = o.hide_viewport = not on
            if on:
                self.fly(o, path, k, s["at"], s["course"])
        for o, s, path, lead in self.bombs:
            k = T - s["t"]
            on = path[0, 0] < k < 0
            o.hide_render = o.hide_viewport = not on
            if on:
                self.fly(o, path, k, s["at"], lead)
        for o, s in self.spots:
            k = T - s["t"]
            on = 0.1 < k < 150
            o.hide_render = o.hide_viewport = not on
            if on:
                r = 5.0 + 15.0 * (1 - exp(-k / 2.2)) + 0.14 * k
                o.matrix_world = Matrix.Translation((*s["at"], SEA + 0.05)) @ Matrix.Diagonal((r, r, 1, 1))
                o.color = (0.24 + 0.36 * (1 - exp(-k / 26.0)), 0, 0, 1)
        torn = T > THIRD + 0.25
        for o in self.ships["olga"]:
            o.hide_render = o.hide_viewport = torn
        for (a, b, hinge, way), (pitch, lean, deep) in zip(self.parts, lying(T)):
            for o in (a, b):
                o.hide_render = o.hide_viewport = not torn
            H = Matrix.Translation((hinge, 0, -1.0))
            a.matrix_world = berth("olga") @ Matrix.Translation((0, 0, -deep)) @ H @ Matrix.Rotation(radians(way * pitch), 4, "Y") @ Matrix.Rotation(radians(lean), 4, "X") @ H.inverted()
        for o, shape, late, ship in self.flags:
            shape(T + late)
            o.hide_render = o.hide_viewport = torn and ship == "olga"

    def things(self, lens):
        """How far off each ship, aircraft, bomb and flag in sight is, by name: whatever a cloud may stand behind."""
        out = {}
        for o in self.group.objects:
            if o.type == "MESH" and not o.hide_render and not o.name.startswith("Foam"):
                out[o.name] = float((np.array(o.matrix_world.translation) - lens.at) @ lens.ahead)
        return out


# ---------------------------------------------------------------- the clouds

def clouds_of():
    """Every cloud of the raid: what it is called, its folder of pictures, its substance, when it begins, where its source is, how large it is."""
    out = [dict(what="water", name=f"column{n % 4}", kind="column", start=s["t"], at=(*s["at"], SEA), size=s["size"]) for n, s in enumerate(strikes()) if not s["hit"]]
    stands = lambda ship, ahead, port: tuple(berth(ship) @ Vector((ahead, port, 0)))
    out.append(dict(what="steam", name="steam", kind="steam", start=FIRST[2][0], at=stands("intrepid", -11.0, 0.5), size=1.0))
    out.append(dict(what="blast", name="blast", kind="oil", start=THIRD, at=stands("olga", -26.0, 0.0), size=1.0))
    for ahead, port, name, size, late in ((-33.0, 5.5, "column1", 0.70, 0.05), (-17.0, -5.5, "column3", 0.50, 0.09), (-42.0, -3.0, "column2", 0.60, 0.14)):       # the water it flings up round her stern
        out.append(dict(what="blast", name=name, kind="column", start=THIRD + late, at=stands("olga", ahead, port), size=size))
    out.append(dict(what="pall", name="pall", kind="oil", start=BOW, at=stands("olga", -26.0, 0.0), size=1.0))
    return out


def sky(folder, T, without=(), fps=24):
    """The clouds that hang over the bay at raid time T."""
    out = []
    for v in clouds_of():
        k = int(round((T - v["start"]) * fps))
        f = Path(folder) / v["name"] / f"{k:04d}.npz"
        if k >= 0 and v["what"] not in without and f.exists():
            out.append(layers.Cloud(f, v["kind"], v["at"], WIND, v["size"], name=v["what"]))
    return [c for c in out if not c.empty]


def clip(folder, q, out, tool="ffmpeg", skip=0.0):
    """Join a shot's pictures at one exposure, as the rest of the film is joined. skip = seconds left off its beginning."""
    import subprocess

    import develop
    import shoot

    wanted = [folder / f"{f:04d}.exr" for f in range(round(skip * 24), round((skip + q["seconds"]) * 24))]
    files = [f for f in wanted if f.exists()]
    if len(files) < len(wanted):
        print("NOT YET", q["shot"], len(files), "of", len(wanted), "pictures", flush=True)
        return
    metered = [develop.meter(shoot.read(str(files[i]))) for i in (0, len(files) // 3, 2 * len(files) // 3, len(files) - 1)]
    stops = float(np.median(metered)) + q.get("trim", 0.0)            # the flash itself must not darken the shot
    first = shoot.read(str(files[0]))
    pipe = subprocess.Popen([tool, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{first.shape[1]}x{first.shape[0]}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out)], stdin=subprocess.PIPE)
    for f, path in enumerate(files):
        pipe.stdin.write(develop.develop(shoot.read(str(path)), stops, q.get("warmth", 0.0), seed=f, colour=q.get("colour", 0.95)).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise RuntimeError(f"encoding failed for {out}")
    print("CLIP", out, round(stops, 2), "stops", flush=True)


def main(argv):
    import lago
    import light
    import shoot

    blend, out, *rest = argv
    names = [a for a in rest if "=" not in a]
    o = {**dict(width=1920, samples=96, step=1, clouds=str(Path(out) / "clouds"), ffmpeg=shutil.which("ffmpeg") or "ffmpeg"), **dict(a.split("=", 1) for a in rest if "=" in a)}
    bpy.ops.wm.open_mainfile(filepath=blend)
    s = bpy.context.scene
    shoot.device(s)
    shoot.quality(s, int(o["width"]), int(o["samples"]))
    light.light(s, DAY, HOUR, "blue", air=0.0)                    # layers.py lays the air in, between the clouds
    raid, touch, cam = Raid(s, blur=True), layers.Touch(s, SEA), shoot.camera(s)
    for q in SHOTS:
        if names and q["shot"] not in names:
            continue
        shoot.show(q["shot"], "lago-30")                                 # the bay as on that day: no holiday flags of 1938, the hangars in war paint
        folder = Path(out) / q["shot"]
        for part in ("plate", "deep"):
            (folder / part).mkdir(parents=True, exist_ok=True)
        last = layers.passes(s, folder / "deep")
        for f in [round(float(k) * 24) for k in o["at"].split(",")] if "at" in o else range(0, int(q["seconds"] * 24), int(o["step"])):
            path = folder / f"{f:04d}.exr"
            if path.exists():
                continue
            T = q["start"] + f / 24
            raid.at(T)
            s.frame_set(0)
            at, to, lens = row(q, f / 24)
            shoot.aim(cam, Matrix.Identity(4), at, to, lens, 8, abs(to[2] - at[2]) < 60)
            bpy.context.view_layer.update()
            eye, clouds = layers.Lens(cam), sky(o["clouds"], T)
            touch.at(clouds, eye)
            plate = folder / "plate" / f"{f:04d}.exr"
            s.render.filepath = str(plate)
            bpy.ops.render.render(write_still=True)          # not shoot.draw: the aircraft move between frames for the blur, and would jump back
            z, mattes = last()
            deep = layers.Deep(z, mattes, raid.things(eye))
            deep.save(folder / "deep" / f"{f:04d}.npz", eye)
            layers.write(path, layers.over(shoot.read(str(plate)), deep, eye, clouds, seed=f)[0])
        print("RAID", q["shot"], flush=True)
        if int(o["step"]) == 1 and "at" not in o:
            clip(folder, q, Path(out) / f"{q['shot']}.mp4", o["ffmpeg"])
            for part in lago.FILM:                                    # and the piece of it that the short film uses
                if part.get("of") == q["shot"]:
                    clip(folder, {**q, **{k: part[k] for k in ("shot", "seconds")}}, Path(out) / f"{part['shot']}.mp4", o["ffmpeg"], part["skip"])


# ---------------------------------------------------------------- the clouds again, or another maker's

FRONT = 8.0                                                           # a fire amidships hides what stands less than so many metres before its source


def film(path, w, h, tool, first, last, alpha=False):
    """Return decoded RGBA bytes, indexed from first. Validate before emitting a single joined plate."""
    import json
    import re
    import subprocess
    import tempfile

    def size(width, height):
        if width < w or height < h or width*h != height*w:
            raise ValueError(f"{path}: expected at least {w}x{h} at the same aspect")

    path = Path(path)
    count = last - first + 1
    if path.is_dir():
        from PIL import Image

        files = {}
        for p in path.iterdir():
            if p.suffix.lower() not in (".png", ".tif", ".tiff", ".jpg", ".jpeg", ".webp"):
                continue
            number = re.search(r"(\d+)$", p.stem)
            if not number or int(number[1]) in files:
                raise ValueError(f"Missing or duplicate frame number at {p}")
            files[int(number[1])] = p
        # A return may use its own zero or the shot clock. Apply the offset once.
        base = min(files, default=-1)
        if base not in (0, first) or sorted(files) != list(range(base, base + count)):
            raise ValueError(f"{path}: expected {count} consecutive frames starting at 0 or {first}")

        def read(index):
            with Image.open(files[index + base]) as im:
                size(*im.size)
                if alpha and 'A' not in im.getbands() and 'transparency' not in im.info:
                    raise ValueError(f"{im.filename} needs straight alpha")
                return np.asarray(im.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS))

        for i in range(count):
            read(i)                                                   # force the decoder through the last pixel
        return read

    # Decode a movie once to a temporary file. Never stretch time or discard a failed decoder's exit code.
    probe = Path(tool).with_name("ffprobe")
    if not probe.is_file():
        probe = shutil.which("ffprobe") or "ffprobe"
    info = subprocess.check_output([str(probe), "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json", str(path)])
    stream = json.loads(info)["streams"][0]
    size(stream["width"], stream["height"])
    if stream["avg_frame_rate"] != "24/1" or stream["r_frame_rate"] != "24/1":
        raise ValueError(f"{path}: expected 24 fps")
    if alpha and not stream["pix_fmt"].startswith(("rgba", "bgra", "argb", "abgr", "yuva", "gbrap", "ya", "ayuv")):
        raise ValueError(f"{path}: expected a movie with alpha")
    with tempfile.TemporaryFile() as raw:
        subprocess.run([tool, "-v", "error", "-xerror", "-i", str(path), "-map", "0:v:0", "-vf", f"scale={w}:{h}:flags=lanczos",
                        "-fps_mode", "passthrough", "-frames:v", str(count + 1), "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=raw, check=True)
        if raw.tell() != w * h * 4 * count:
            raise ValueError(f"{path}: expected exactly {count} frames")
        decoded = np.memmap(raw, dtype=np.uint8, mode="r", shape=(count, h, w, 4))
    return decoded.__getitem__


def delivery(o, q, w, h):
    """Last is inclusive. A shorter return needs an explicit end on the shot clock."""
    total = round(q["seconds"] * 24)
    first, last = int(o["first"]), int(o.get("last", total - 1))
    if not 0 <= first <= last < total or o["how"] not in ("alpha", "key", "over"):
        raise ValueError("Invalid return range or compositing mode")
    if q["shot"] == "raid-06" and first not in (0, 120) and "last" not in o:
        raise ValueError("Use first=0 for the whole shot, first=120 from impact, or specify both ends")
    if "matte" in o and o["how"] != "key":
        raise ValueError("A separate white-on-black matte goes with how=key")
    read = film(o["with"], w, h, o["ffmpeg"], first, last, o["how"] == "alpha")
    mask = film(o["matte"], w, h, o["ffmpeg"], first, last) if "matte" in o else None

    def frame(f):
        if not first <= f <= last:
            return None, None
        i = f - first
        return read(i).astype(np.float32) / 255, mask(i)[..., 0].astype(np.float32) / 255 if mask else None

    return frame


def taken(folder, name):
    """A shot's plates that are done, with its row in the plan."""
    q = next(v for v in SHOTS if v["shot"] == name)
    return q, sorted((Path(folder) / name / "plate").glob("*.exr"))


def printed(q, files):
    """The exposure at which a shot is printed, as clip() finds it."""
    import develop
    import shoot

    return float(np.median([develop.meter(shoot.read(str(files[i]))) for i in (0, len(files) // 3, 2 * len(files) // 3, len(files) - 1)])) + q.get("trim", 0.0)


def join(argv):
    import develop
    import shoot

    folder, name, *rest = argv
    o = {**dict(clouds=str(Path(folder) / "clouds"), without="", how="alpha", key="0,1,0", first=0, to=str(Path(folder) / (name + "-joined")), ffmpeg=shutil.which("ffmpeg") or "ffmpeg"), **dict(a.split("=", 1) for a in rest)}
    q, plates = taken(folder, name)
    out, without = Path(o["to"]), set(filter(None, o["without"].split(",")))
    other = None
    if "with" in o:
        if not plates:
            raise ValueError("No plates for " + name)
        h, w = shoot.read(str(plates[0])).shape[:2]
        other, stops = delivery(o, q, w, h), printed(q, [Path(folder) / name / p.name for p in plates])
        back, key = layers.curve(stops, q.get("warmth", 0.0), q.get("colour", 0.95)), [float(v) for v in o["key"].split(",")]
        off = next(v["at"] for v in clouds_of() if v["name"] == "blast")
    out.mkdir(parents=True, exist_ok=True)
    for p in plates:
        f = int(p.stem)
        plate, deep = shoot.read(str(p)), layers.Deep(path=p.parent.parent / "deep" / f"{p.stem}.npz")
        a, matte = other(f) if other else (None, None)
        clouds = sky(o["clouds"], q["start"] + f / 24, without if a is None else without | {"blast"})
        if a is None:
            picture = layers.over(plate, deep, deep.lens, clouds, seed=f)[0]
        else:
            shown = develop.develop(layers.over(plate, deep, deep.lens, clouds, seed=f)[0], stops, q.get("warmth", 0.0), seed=f, colour=q.get("colour", 0.95)) / 255 if o["how"] == "over" else None
            light, cover = layers.theirs(a, o["how"], key, back, shown, matte)
            picture = layers.between(plate, deep, deep.lens, clouds, light, cover, float((np.array(off) - deep.lens.at) @ deep.lens.ahead) - FRONT, seed=f, whole=o["how"] == "over")
        layers.write(out / p.name, picture)
    print("JOINED", name, len(plates), "pictures", flush=True)
    if len(plates) == int(q["seconds"] * 24):
        clip(out, q, Path(str(out) + ".mp4"), o["ffmpeg"])


def pack(argv):
    """For another maker: the shot without its explosion, with it, what stands before it, and the numbers."""
    import json

    import develop
    import shoot
    from PIL import Image

    folder, name, *rest = argv
    o = {**dict(clouds=str(Path(folder) / "clouds"), to=str(Path(folder) / "for others" / name)), **dict(a.split("=", 1) for a in rest)}
    q, plates = taken(folder, name)
    out, stops = Path(o["to"]), printed(q, [Path(folder) / name / p.name for p in plates])
    look = lambda a, f: develop.develop(a, stops, q.get("warmth", 0.0), seed=f, colour=q.get("colour", 0.95))
    source = next(v["at"] for v in clouds_of() if v["name"] == "blast")
    rows = []
    for part in ("plate", "ours", "front"):
        (out / part).mkdir(parents=True, exist_ok=True)
    for p in plates:
        f = int(p.stem)
        T = q["start"] + f / 24
        plate, deep = shoot.read(str(p)), layers.Deep(path=p.parent.parent / "deep" / f"{p.stem}.npz")
        h, w = plate.shape[:2]
        off = float((np.array(source) - deep.lens.at) @ deep.lens.ahead) - FRONT
        bare = layers.over(plate, deep, deep.lens, sky(o["clouds"], T, {"blast"}), seed=f)[0]
        front = deep.mine * (deep.near < off) + (1 - deep.mine) * (deep.far < off)
        Image.fromarray(look(bare, f)).save(out / "plate" / f"{p.stem}.png")
        Image.fromarray(look(shoot.read(str(Path(folder) / name / p.name)), f)).save(out / "ours" / f"{p.stem}.png")
        Image.fromarray((np.clip(front, 0, 1) * 255).astype(np.uint8)).save(out / "front" / f"{p.stem}.png")
        x, y, size = deep.lens.spot(source, w, h)
        sun = np.array(source) + layers.cloudlight.towards() * 100
        sx, sy, _ = deep.lens.spot(sun, w, h)
        rows.append(dict(picture=f, seconds_after_the_magazine=round(T - THIRD, 3), foot_of_the_explosion=[round(x, 1), round(y, 1)], pixels_to_the_metre=round(size, 3), sun_comes_from=[round(float(sx - x), 1), round(float(sy - y), 1)], camera=deep.lens.saved))
    (out / "numbers.json").write_text(json.dumps(dict(shot=name, size=[w, h], pictures_a_second=24, begins_at_picture=round((THIRD - q["start"]) * 24), pictures=rows), indent=1))
    print("PACKED", name, len(plates), "pictures", flush=True)


if __name__ == "__main__" and "--" in sys.argv:
    given = sys.argv[sys.argv.index("--") + 1:]
    {"join": join, "pack": pack}.get(given[0], lambda a: main(given))(given[1:])
