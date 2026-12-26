"""The raid of Sunday 26 September 1943, on one clock.

"$BLENDER" -b -P raid.py -- <town.blend> <folder> [shot ...] [width=1920 samples=96 step=1 clouds=<folder>]

T = 0 is the first bomb in the water: just after nine by the island's clock, shortly before ten by the Greek ship's, 9.0 by the sun.

On record: two destroyers at buoys near the middle of the bay, Intrepid some 200 to 370 m east of Vasilissa Olga. No alarm. Aircraft in from
the open sea over Cape Katsouni, along the bay, diving from about 1,500 m and letting go at 300 to 400 m. Intrepid hit abaft the funnels by one
bomb, with a scream of steam. In the third wave Vasilissa Olga hit behind the after funnel. A magazine went up, the stern came away, and some
thirteen minutes after the first bombs her bow stood up and sank. Sources: docs in film/site/review and the archive list.
Inferred: the exact berths, the headings (the bombing came from her port side, so she lay head to a north-west wind), the angle of the dive,
where each near miss fell, the number of columns, the shape of the smoke. No emblem, number or unit is shown, and no person.
"""

import sys
from functools import cache
from math import atan2, cos, exp, pi, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import numpy as np
from mathutils import Matrix, Vector

import bombers
import destroyers
import volumes

DAY, HOUR, SEA = "1943-09-26", 9.0, -0.4
OLGA, INTREPID = (2440.0, -4720.0), (2690.0, -4700.0)                # near the middle of the bay
HEAD = 135.0                                                         # both bows to the north-west, as an angle from the grid's x axis
WIND = -45.0                                                         # and the smoke goes the other way
COURSE = 30.0                                                        # the aircraft fly up the bay, bearing 060
THIRD = 420.0                                                        # the third wave
BOW = 780.0                                                          # when the bow goes
G = 9.81

# Where each stick of the first wave falls: seconds, metres ahead of the ship's middle and to port, which ship. None = the hit on Intrepid.
FIRST = [(0.0, 62, 34, "olga"), (1.9, -20, 58, "olga"), (4.4, -9, 0, "intrepid"), (6.0, 14, -46, "olga"), (8.3, 70, 52, "intrepid"), (10.1, -66, 26, "olga"), (12.6, 38, -72, "olga"), (14.9, -58, -44, "intrepid")]
LAST = [(-7.5, 58, 48, "olga"), (-4.9, 24, -52, "olga"), (-2.2, -6, 41, "olga"), (0.0, -26, 0, "olga"), (3.4, -64, 66, "olga")]


def berth(ship):
    return Matrix.Translation((*(OLGA if ship == "olga" else INTREPID), SEA)) @ Matrix.Rotation(radians(HEAD), 4, "Z")


@cache
def dive(angle=52.0, high=1500.0, release=350.0, turn=0.0, away=None):
    """One aircraft's path in its own plane: rows of time, metres along, height, climb angle, bank, heading. Time 0 and place 0 are where its bomb strikes.

    turn = degrees a second to the left once it is climbing. It pulls out at about four g."""
    dt, v, s, y, z, g, h, bank = 1 / 120, 112.0, 0.0, 0.0, high, 0.0, 0.0, 0.0
    rows, t, phase, drop = [], 0.0, 0, None
    while t < 60:
        if phase == 0 and t > 14:
            phase = 1
        if phase == 1:                                                # over the top and down
            g = max(g - radians(11.5) * dt * min(1, (t - 14) / 0.8), -radians(angle))
        if phase == 1 and z < release and drop is None:
            drop, phase = (t, s, z, v * cos(g), v * sin(g)), 2
            pulled = t
        if phase == 2:
            rate = 3.6 * G / v * min(1, (t - pulled) / 0.7)
            g = min(g + rate * dt, radians(9))
            if g > radians(-6):
                phase = 3
        if phase == 3:
            g = min(g + radians(4) * dt, radians(9))
            bank += (radians(38 if turn > 0 else -38 if turn < 0 else 0) - bank) * dt * 1.4
            h += radians(turn) * dt * min(1, abs(bank) / radians(38) if turn else 0)
        v += (-G * sin(g) * 0.55 - (v - 112) * 0.012) * dt
        s, y, z, t = s + v * cos(g) * cos(h) * dt, y + v * cos(g) * sin(h) * dt, z + v * sin(g) * dt, t + dt
        rows.append((t, s, y, z, g, bank, h))
    t0, s0, z0, vs, vz = drop
    fall = (vz + sqrt(vz * vz + 2 * G * z0)) / G                      # the bomb, without drag: it falls for two seconds or so
    a = np.array(rows)
    a[:, 0] -= t0 + fall
    a[:, 1] -= s0 + vs * fall
    bomb = np.array([(k - fall, s0 + vs * k - s0 - vs * fall, 0.0, z0 + vz * k - G * k * k / 2, atan2(vz - G * k, vs), 0.0, 0.0) for k in np.linspace(0, fall, 40)])
    return a, bomb


def flight(row, target, course):
    """World matrix from one row of a path."""
    _, s, y, z, g, bank, h = row
    turn = Matrix.Rotation(radians(course), 4, "Z")
    return Matrix.Translation((*target, SEA)) @ turn @ Matrix.Translation((s, y, z)) @ Matrix.Rotation(h, 4, "Z") @ Matrix.Rotation(-g, 4, "Y") @ Matrix.Rotation(-bank, 4, "X")


def strikes():
    """Every bomb: when, where in the grid, and what it does."""
    out = []
    r = np.random.default_rng(1943)
    for base, wave in ((0.0, FIRST), (THIRD, LAST)):
        for n, (t, ahead, port, ship) in enumerate(wave):
            p = berth(ship) @ Vector((ahead, port, 0))
            hit = port == 0
            side = Vector((cos(radians(COURSE + 90)), sin(radians(COURSE + 90)), 0))
            course = COURSE + r.uniform(-7, 7)
            out.append(dict(t=base + t, at=(p.x, p.y), ship=ship, hit=hit, course=course, turn=r.choice([0, 0, 3.5, -4.0]), angle=r.uniform(48, 56), size=r.uniform(0.85, 1.2)))
            if not hit:                                               # the second bomb of the pair
                q = p + side * r.uniform(-14, 14) + Vector((cos(radians(course)), sin(radians(course)), 0)) * r.uniform(16, 26)
                out.append(dict(t=base + t + 0.16, at=(q.x, q.y), ship=ship, hit=False, course=None, size=r.uniform(0.8, 1.1)))
    return out


def lying(T):
    """How the two parts of Vasilissa Olga lie after the magazine: (pitch, list, depth) of the fore part, then of the after part, in degrees and metres.

    On record: the stern went at once, the fore part listed to starboard, stood on its broken end and was gone about thirteen minutes after the
    first bombs. The curve between those moments is inferred."""
    k = T - THIRD
    ease = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(max((x - a) / (b - a), 0.0), 1.0))
    settle = 1 - exp(-max(k, 0) / 55.0)
    rock = 2.2 * exp(-max(k, 0) / 9.0) * sin(2 * pi * max(k, 0) / 6.5)
    late = T - BOW
    fore = (5.5 * settle + 52 * ease(-26, 4, late) + 24 * ease(4, 15, late), 13 * settle + rock + 9 * ease(-60, -8, late), 1.3 * settle + 3.0 * ease(-26, 4, late) + 62 * ease(3, 21, late) ** 1.35)
    aft = (24 * ease(0, 26, k) + rock * 0.5, 30 * ease(2, 24, k), 0.6 * ease(0, 3, k) + 30 * ease(5, 44, k))
    return fore, aft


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
    """Everything that moves in the raid, put into a scene. at(T) sets it to a moment; frames(start) sets keys so that things blur as they move."""

    def __init__(self, scene, clouds, fps=24):
        self.scene, self.clouds, self.fps = scene, Path(clouds), fps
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
        self.cloud("smoke", "oil", THIRD + 60, tuple(p))

    def at(self, T):
        """Set the scene to a moment of the raid. Things that are not there yet are hidden."""
        for o, s, path in self.planes:
            k = T - s["t"]
            on = path[0, 0] < k < path[-1, 0]
            o.hide_render = o.hide_viewport = not on
            if on:
                o.matrix_world = flight([np.interp(k, path[:, 0], path[:, c]) for c in range(7)], s["at"], s["course"])
        for o, s, path, lead in self.bombs:
            k = T - s["t"]
            on = path[0, 0] < k < 0
            o.hide_render = o.hide_viewport = not on
            if on:
                o.matrix_world = flight([np.interp(k, path[:, 0], path[:, c]) for c in range(7)], s["at"], lead)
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
            o.data.filepath = str(volumes.write(files[k]))


# ---------------------------------------------------------------- the shots

# start = raid time at the first picture. Cameras stand in the grid. The town file is needed for all of them.
SHOTS = [
    dict(shot="raid-01", start=-900.0, seconds=11, keys=[(0, (2806.0, -3951.5, 3.2), (2566.0, -4720.0, 9.0), 40)], text=[(1.2, 6.2, "Sunday, 26 September 1943."), (6.6, 10.6, "The feast of Saint John the Theologian.")]),
    dict(shot="raid-02", start=-840.0, seconds=11, keys=[(0, (2474.0, -4662.0, 0.9), (2446.0, -4716.0, 5.0), 32), (11, (2461.0, -4649.0, 0.9), (2433.0, -4703.0, 5.0), 32)], text=[(1.0, 10.0, "Two destroyers had come in at seven, the Greek Vasilissa Olga and the British Intrepid.")]),
    dict(shot="raid-03", start=-13.0, seconds=9, keys=[(0, (2806.0, -3951.5, 3.2), (1560.0, -5180.0, 1330.0), 135)], text=[(3.5, 8.0, "Nobody sounded an alarm.")]),
    dict(shot="raid-04", start=-4.0, seconds=14, keys=[(0, (2806.0, -3951.5, 3.2), (2566.0, -4720.0, 40.0), 50)]),
    dict(shot="raid-05", start=6.4, seconds=8, keys=[(0, (2716.0, -4585.0, 2.4), (2686.0, -4700.0, 15.0), 35)], text=[(1.5, 7.5, "One bomb opened Intrepid’s boiler room. Her steam could be heard all over the bay.")]),
    dict(shot="raid-06", start=THIRD - 5.0, seconds=13, keys=[(0, (2806.0, -3951.5, 3.2), (2566.0, -4720.0, 40.0), 50)]),
    dict(shot="raid-07", start=BOW, seconds=12, keys=[(0, (2412.0, -4290.0, 3.4), (2448.0, -4712.0, 14.0), 100)], text=[(1.5, 10.5, "Her bow stood up out of the water, and went.")]),
]


def row(spec, t):
    """Camera place, aim and lens at a second of the shot."""
    k = spec["keys"]
    if len(k) == 1:
        return k[0][1], k[0][2], k[0][3]
    T = [q[0] for q in k]
    mix = lambda i: tuple(float(np.interp(t, T, [q[i][c] for q in k])) for c in range(3))
    return mix(1), mix(2), float(np.interp(t, T, [q[3] for q in k]))


def main(argv):
    import light
    import shoot

    blend, out, *rest = argv
    names = [a for a in rest if "=" not in a]
    o = {**dict(width=1920, samples=96, step=1, clouds=str(Path(out) / "clouds")), **dict(a.split("=", 1) for a in rest if "=" in a)}
    bpy.ops.wm.open_mainfile(filepath=blend)
    s = bpy.context.scene
    shoot.device(s)
    shoot.quality(s, int(o["width"]), int(o["samples"]))
    volumes.ready(s)
    light.light(s, DAY, HOUR, "blue")
    raid = Raid(s, o["clouds"])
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
            at, to, lens = row(q, f / 24)
            shoot.aim(cam, Matrix.Identity(4), at, to, lens, 8, abs(to[2] - at[2]) < 60)
            s.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
        print("RAID", q["shot"], flush=True)


if __name__ == "__main__" and "--" in sys.argv:
    main(sys.argv[sys.argv.index("--") + 1:])
