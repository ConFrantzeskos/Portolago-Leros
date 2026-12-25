"""Hand shots of the film to whoever adds the people.

    python plates.py shots.json keys out [shot ...] [probes=folder]

Every picture of the film is empty of people. For each shot whose clip is finished this writes a folder with

    plate.mp4      the shot as it stands in the film, without its words
    marks.jpg      its first frame, with a post 1.75 m tall wherever the script would have somebody stand or walk
    shot.json      the camera frame by frame, the sun, and each figure's path in metres
    camera.chan    the same camera for programs that read a .chan file, with y up
    far_NN.tif     how far away everything is, in metres, for each picture that was rendered in full
    light.hdr      the light of the place as a picture all the way round, without the sun, if probes= is given

and beside them open_in_blender.py, which sets one shot up in Blender: camera, plate, sun, light and posts.
"""

import json
import shutil
import sys
from math import atan, atan2, asin, degrees
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import lago
import reel
import survey

FPS, TALL, PACE = 24, 1.75, 1.3
ROLES = {"she": "woman, the film's thread", "girl": "girl of about eight", "boy": "boy of about eight", "wife": "woman", "evening": "woman, evening dress", "officer": "naval officer", "sailor": "sailor",
         "soldier": "soldier", "airman": "airman", "carabiniere": "carabiniere", "priest": "Franciscan priest", "waiter": "waiter", "worker": "workman", "man": "man in a suit"}


def frames(shot):
    """The camera of every frame: axes, position, lens over sensor width, and shift."""
    n = round(shot["seconds"] * FPS)
    return [reel.camera(shot, shot["seconds"] * f / max(1, n - 1)) for f in range(n)]


def ground(keys, x, y, guess, span=0.7):
    """The height of the ground at a place, read from the distances in the rendered pictures."""
    best = None
    for c, z in keys:
        h, w = z.shape
        for g in guess + np.linspace(-span, span, 71):
            u, v, d = reel.pixel(c, w, h, x, y, g)
            if d < 0.1 or not (1 < u < w - 2 and 1 < v < h - 2):
                continue
            miss, most = abs(float(z[int(v + 0.5), int(u + 0.5)]) - d), 0.02 + 0.006 * d
            if miss < most and (best is None or miss / most + abs(g - guess) / 2 < best[0]):
                best = miss / most + abs(g - guess) / 2, g
    return guess if best is None else float(best[1])


def people(spec, shot, keys):
    """Where each figure would be, second by second, in metres on the town's grid."""
    m, out = np.array(shot["matrix"], float), []
    def put(p):
        x, y, _ = survey.true(spec["site"], (float(p[0]), float(p[1]), 1.0))
        return m[:2, :2] @ np.array([x, y]) + m[:2, 3]
    for who in lago.CAST.get(spec["shot"], []):
        if "who" not in who:
            continue
        path = np.array([put(p) for p in who["path"]])
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]) if len(path) > 1 else np.zeros(1)
        steps = []
        for t in range(int(shot["seconds"]) + 1):
            s = min(PACE * t, far[-1])
            x, y = (np.interp(s, far, path[:, k]) for k in (0, 1))
            ahead = [np.interp(min(s + 0.5, far[-1]), far, path[:, k]) for k in (0, 1)]
            back = [np.interp(max(s - 0.5, 0), far, path[:, k]) for k in (0, 1)]
            turn = degrees(atan2(ahead[1] - back[1], ahead[0] - back[0])) if far[-1] else float(who.get("face", 0)) + degrees(atan2(m[1, 0], m[0, 0]))
            steps.append([t, round(x, 3), round(y, 3), round(ground(keys, x, y, spec.get("floor", 1.62)), 3), round(turn, 1)])
        kind = who["who"].split("_")[0]
        out.append(dict(who=ROLES.get(kind, kind), note="stands" if who.get("hold") or not far[-1] else "walks", steps=steps))
    return out


def chan(cams, path):
    """frame, position and rotation in degrees (turned about z, then x, then y), and the upright angle of view."""
    lines = []
    for f, c in enumerate(cams):
        right, up, back = (np.array([v[0], v[2], -v[1]]) for v in (c[0:3], c[3:6], c[6:9]))
        x, y, z = c[9], c[11], -c[10]
        r = np.stack([right, up, back], 1)
        rx = asin(np.clip(-r[1, 2], -1, 1))
        ry, rz = atan2(r[0, 2], r[2, 2]), atan2(r[1, 0], r[1, 1])
        lines.append(" ".join(f"{v:.6f}" for v in (f + 1, x, y, z, degrees(rx), degrees(ry), degrees(rz), degrees(2 * atan(9 / 16 / 2 / c[12])))).replace(".000000", "", 1))
    path.write_text("\n".join(lines) + "\n")


def hdr(path, a):
    """Save linear light, top row first, as a plain Radiance picture."""
    a = np.maximum(a.astype(np.float64), 0)
    m, e = np.frexp(a.max(2))
    k = np.where(a.max(2) > 1e-32, m * 256 / np.maximum(a.max(2), 1e-32), 0)
    out = np.concatenate([(a * k[..., None]).astype(np.uint8), np.where(k > 0, e + 128, 0).astype(np.uint8)[..., None]], 2)
    path.write_bytes(f"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {a.shape[0]} +X {a.shape[1]}\n".encode() + out.tobytes())


def first(clip):
    import imageio_ffmpeg
    r = imageio_ffmpeg.read_frames(str(clip))
    w, h = next(r)["size"]
    return Image.fromarray(np.frombuffer(next(r), np.uint8).reshape(h, w, 3).copy())


def marks(im, cam, figures):
    """Draw a post at every step of every figure, so that size can be judged against the building."""
    d, (w, h) = ImageDraw.Draw(im), im.size
    font = ImageFont.load_default(size=max(12, w // 80))
    for i, who in enumerate(figures):
        colour = [(255, 80, 60), (70, 200, 255), (255, 210, 60), (150, 255, 110), (240, 130, 255)][i % 5]
        feet = []
        for t, x, y, z, _ in who["steps"]:
            a, b = reel.pixel(cam, w, h, x, y, z), reel.pixel(cam, w, h, x, y, z + TALL)
            if a[2] < 0.3:
                continue
            feet.append(a[:2])
            d.line([a[:2], b[:2]], fill=colour, width=3 if t == 0 else 1)
            if t == 0:
                d.text((b[0] + 4, b[1] - w // 80), f"{i + 1} {who['who']}", fill=colour, font=font, stroke_width=2, stroke_fill=(0, 0, 0))
        if len(feet) > 1:
            d.line(feet, fill=colour, width=2)
    return im


OPEN = '''"""Set one shot up in Blender, ready for people: blender -P open_in_blender.py -- lago-10

The camera is keyed on every frame and the plate stands behind it. The sun and the light all round are those of the shot.
Each post is 1.75 m tall and moves as that figure would. Figures should stand on the ground at the foot of their post.
"""
import json, sys
from math import radians
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
name = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sorted(p.parent.name for p in here.glob("*/shot.json"))[0]
shot = json.loads((here / name / "shot.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.fps, s.render.resolution_x, s.render.resolution_y = shot["fps"], *shot["size"]
s.frame_start, s.frame_end = 1, len(shot["camera"])
home = Vector(shot["camera"][0]["matrix"][i][3] for i in range(3))   # everything is moved near the origin, where numbers are finest
c = bpy.data.cameras.new("Camera"); cam = bpy.data.objects.new("Camera", c); s.collection.objects.link(cam); s.camera = cam
c.sensor_width, cam.rotation_mode, c.clip_end = 36, "QUATERNION", 20000
for f, k in enumerate(shot["camera"], 1):
    m = Matrix(k["matrix"]); m.translation -= home; cam.matrix_world = m
    c.lens, c.shift_y = k["lens"], k["shift"]
    for o, p in ((cam, "location"), (cam, "rotation_quaternion"), (c, "lens"), (c, "shift_y")): o.keyframe_insert(p, frame=f)
clip = bpy.data.movieclips.load(str(here / name / "plate.mp4")); c.show_background_images = True
b = c.background_images.new(); b.source, b.clip, b.alpha = "MOVIE_CLIP", clip, 1.0
way = Vector(shot["sun"]["towards"]); q = max(shot["sun"]["light"]) or 1.0
l = bpy.data.lights.new("Sun", "SUN"); l.energy, l.color, l.angle = q, [v / q for v in shot["sun"]["light"]], radians(0.53)
o = bpy.data.objects.new("Sun", l); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = way.to_track_quat("Z", "Y"); s.collection.objects.link(o)
ball = here / name / "light.hdr"
w = bpy.data.worlds.new("Light"); s.world = w; w.use_nodes = True
if ball.exists():
    e = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(ball)); w.node_tree.links.new(e.outputs[0], w.node_tree.nodes["Background"].inputs[0])
for i, who in enumerate(shot["people"], 1):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=1.75); p = bpy.context.object; p.name = f"{i} {who['who']}"; p.display_type = "WIRE"
    for t, x, y, z, turn in who["steps"]:
        p.location, p.rotation_euler = Vector((x, y, z + 0.875)) - home, (0, 0, radians(turn))
        p.keyframe_insert("location", frame=1 + t * shot["fps"]); p.keyframe_insert("rotation_euler", frame=1 + t * shot["fps"])
print("READY", name, len(shot["camera"]), "frames", len(shot["people"]), "figures")
'''

README = """# Plates for adding people

Each folder is one shot of the film "Portolago". Every picture is empty of people, and each folder holds what is needed to put them in so that they stand on the ground, keep their size and take the right light.

| File | What it holds |
| --- | --- |
| `plate.mp4` | The shot, 1920 × 1080, 24 frames a second, graded as in the film and with its grain. No words, no sound |
| `marks.jpg` | The first frame with posts 1.75 m tall where the script would have somebody. The thick post is where a figure starts |
| `shot.json` | The camera of every frame, the sun, and each figure's place second by second. Metres, z up, on one grid for the whole town |
| `camera.chan` | The same camera for Nuke, After Effects scripts and the like, with y up. It can't hold lens shift: where `shot.json` gives a shift other than 0, use that instead |
| `far_00.tif` … | How far everything is from the camera in metres along its line of sight, as 32-bit numbers, at the times `shot.json` gives under `far`. Use it to put a column in front of a figure |
| `light.hdr` | The light all round, without the sun, at the place where the figures would stand. Only for some shots |

`blender -P open_in_blender.py -- lago-10` sets a shot up.

Things to know:

* The plate is seen through a slightly bent lens. A point at distance r from the middle, where the corner is 1, was taken from r × (1 − 0.012 × (r² − 1)), drawn in so that no edge is empty. At most it moves a few pixels.
* The paths are suggestions at 1.3 m a second. The figures, their ranks and their clothes are invented: no photograph shows these people.
* The garrison was Italian until September 1943. British and Italian troops held the island together until 16 November 1943, German troops until May 1945.
"""


def main():
    words = [a for a in sys.argv[1:] if "=" not in a]
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    path, keys, out = (Path(a) for a in words[:3])
    out.mkdir(parents=True, exist_ok=True)
    (out / "open_in_blender.py").write_text(OPEN)
    (out / "README.md").write_text(README)
    for spec in lago.FILM:
        name = spec["shot"]
        clip = keys / "clips" / f"{name}.mp4"
        if words[3:] and name not in words[3:] or not clip.exists() or not (keys / name / "keys.json").exists():
            continue
        shot, to = reel.load(path, keys, name), out / name
        to.mkdir(exist_ok=True)
        cams, seen = frames(shot), []
        for i, c in enumerate(shot["cams"]):
            z = np.load(keys / name / f"{i:02d}.npz")["z"].astype(np.float32)
            seen.append((np.array(c), z))
            Image.fromarray(z[::z.shape[0] // 1080 or 1, ::z.shape[1] // 1920 or 1]).save(to / f"far_{i:02d}.tif", compression="tiff_deflate")
        figures = people(spec, shot, seen)
        note = dict(shot=name, fps=FPS, size=[1920, 1080], sensor_mm=36, day=shot.get("day"), hour=shot.get("hour"), hour_is="sun time",
                    sun=dict(towards=shot.get("sun_way", [0, 0, 1]), light=shot.get("sun_light", [0, 0, 0])),
                    far=[dict(file=f"far_{i:02d}.tif", second=t, matrix=square(c), lens=36 * c[12], shift=c[13]) for i, (t, c) in enumerate(zip(shot["times"], shot["cams"]))],
                    people=figures, camera=[dict(matrix=square(c), lens=round(36 * c[12], 5), shift=round(c[13], 6)) for c in cams])
        (to / "shot.json").write_text(json.dumps(note))
        chan(cams, to / "camera.chan")
        shutil.copy2(clip, to / "plate.mp4")
        marks(first(clip), cams[0], figures).save(to / "marks.jpg", quality=92)
        ball = Path(opts.get("probes", "")) / f"{name}.ball.npz"
        if opts.get("probes") and ball.exists():
            d = np.load(ball)
            a = d["rgb"].astype(np.float32)
            sky = d["z"] > 30000 if "z" in d.files else np.zeros(a.shape[:2], bool)
            grey = (a @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
            # The film's camera sees the sky brighter and stronger than it lights things.
            hdr(to / "light.hdr", np.where(sky[..., None], np.maximum(grey + (a - grey) * (0.68 / 0.72), 0) / 1.70, a))
        print("PLATE", name, len(cams), "frames", len(figures), "figures", flush=True)


def square(c):
    """A camera as a 4 by 4 matrix from its own axes to the town's grid."""
    return [[round(float(c[k]), 7), round(float(c[3 + k]), 7), round(float(c[6 + k]), 7), round(float(c[9 + k]), 4)] for k in range(3)] + [[0, 0, 0, 1]]


if __name__ == "__main__":
    main()
