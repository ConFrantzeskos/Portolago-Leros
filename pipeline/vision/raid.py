"""The raid of Sunday 26 September 1943, on one clock.

"$BLENDER" -b -P raid.py -- <town.blend> <folder> [shot ...] [width=1920 samples=96 step=1 clouds=<folder> ffmpeg=<path>]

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
import volumes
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

    def __init__(self, scene, clouds, fps=24, blur=False):
        self.scene, self.clouds, self.fps, self.blur = scene, Path(clouds), fps, blur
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
        self.volumes = []

    def put(self, o, at=None):
        self.group.objects.link(o)
        if at is not None:
            o.matrix_world = at
        return o

    def cloud(self, name, kind, start, at, turn=WIND, size=1.0, thick=1.0, shift=0):
        """A run of pictures that begins at raid time start. Only clouds within the shot are loaded."""
        self.volumes.append(dict(name=name, kind=kind, start=start, at=at, turn=turn, size=size, thick=thick, shift=shift, object=None, file=None))

    def load(self):
        for n, s in enumerate(self.strikes):
            if not s["hit"]:
                self.cloud(f"column{n % 4}", "column", s["t"], (*s["at"], SEA), turn=WIND, size=s["size"])
        p = berth("intrepid") @ Vector((-11.0, 0.5, 0))
        self.cloud("steam", "steam", FIRST[2][0], tuple(p))
        p = berth("olga") @ Vector((-26.0, 0.0, 0))
        self.cloud("blast", "oil", THIRD, tuple(p))
        for ahead, port, name, size, late in ((-31.0, 3.5, "column1", 1.15, 0.05), (-19.0, -4.5, "column3", 0.8, 0.09), (-40.0, -2.0, "column2", 0.9, 0.14)):       # the water it flings up round her stern
            self.cloud(name, "column", THIRD + late, tuple(berth("olga") @ Vector((ahead, port, 0))), size=size)
        self.cloud("pall", "oil", BOW, tuple(p))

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
        for v in self.volumes:
            self.follow(v, T)

    def follow(self, v, T):
        folder = self.clouds / v["name"]
        files = v["file"] if v["file"] is not None else sorted(folder.glob("[0-9]*.npz"))
        v["file"] = files
        k = int(round((T - v["start"]) * self.fps)) + v["shift"]
        on = 0 <= k < len(files)
        if v["object"] is None:
            if not on:
                return
            d = bpy.data.volumes.new(v["name"])
            d.materials.append(volumes.substance(v["kind"], v["thick"]))
            v["object"] = self.put(bpy.data.objects.new("Cloud • " + v["name"], d), Matrix.Translation(v["at"]) @ Matrix.Rotation(radians(v["turn"]), 4, "Z") @ Matrix.Scale(v["size"], 4))
        o = v["object"]
        o.hide_render = o.hide_viewport = not on
        if on:
            now = volumes.write(files[k])
            o.data.filepath = str(now)
            if v.get("last") not in (None, now):                      # a run of these would fill the disk
                v["last"].unlink(missing_ok=True)
            v["last"] = now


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
    volumes.ready(s)
    light.light(s, DAY, HOUR, "blue")
    raid = Raid(s, o["clouds"], blur=True)
    raid.load()
    cam = shoot.camera(s)
    for q in SHOTS:
        if names and q["shot"] not in names:
            continue
        folder = Path(out) / q["shot"]
        folder.mkdir(parents=True, exist_ok=True)
        for f in range(0, int(q["seconds"] * 24), int(o["step"])):
            path = folder / f"{f:04d}.exr"
            if path.exists():
                continue
            raid.at(q["start"] + f / 24)
            s.frame_set(0)
            at, to, lens = row(q, f / 24)
            shoot.aim(cam, Matrix.Identity(4), at, to, lens, 8, abs(to[2] - at[2]) < 60)
            s.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
        print("RAID", q["shot"], flush=True)
        if int(o["step"]) == 1:
            clip(folder, q, Path(out) / f"{q['shot']}.mp4", o["ffmpeg"])
            for part in lago.FILM:                                    # and the piece of it that the short film uses
                if part.get("of") == q["shot"]:
                    clip(folder, {**q, **{k: part[k] for k in ("shot", "seconds")}}, Path(out) / f"{part['shot']}.mp4", o["ffmpeg"], part["skip"])


if __name__ == "__main__" and "--" in sys.argv:
    main(sys.argv[sys.argv.index("--") + 1:])
