"""Work through every picture of the film and of the buildings on one fast machine, and build each clip as its pictures are finished.

BL farm.py town.blend out [what ...] [samples=64] [reel=PATH_TO_REEL_PYTHON] [limit=N] [scale=1.0] [dense=1]

BL is the Python that holds bpy. what is any of: test photos film alive walks views stills, or the names of single shots, or views as <site>:<view>
(villa-03:an-* takes every view that starts so); all of the first, in that order, when left out. Run it from anywhere. It can be stopped at any moment and started again: whatever is finished is kept.

It draws nothing but `test` until the ground and the places are locked (canon.py). trial=1 lets it draw on open layers, for a picture that nobody will show.

scale=2 makes everything twice as wide, clips included, for a master in 4K.
dense=2 puts one more key picture between every two, for cleaner motion, at twice the time. Choose it before a shot is begun. moves.DENSE names the shots that always have it.

out/test       a few developed pictures and one full key picture, with times; look at these before the long run
out/keys       key pictures; out/keys/clips/<shot>.mp4 are the finished clips
photos are the pictures the page asks for, the best of each building first; they go to out/stills and out/views.

out/views      stills from the buildings' own cameras; out/stills a few from old shots that the page uses
out/review     one sheet of frames for each clip, to be looked at
out/farm.log   what was done, with the seconds each took
"""

import json
import os
import subprocess
import sys
import time
import traceback
from fnmatch import fnmatch
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "film" / "site")]
sys.path.append(str(HERE / "alive"))
import canon
import develop
import lago
import light
import lightcheck
import moves
import pictures
import shoot

# Shots with something alive in them are finished by alive/. The first three are made from nothing else. Beside these, every moving shot in
# which one of the town's flags can be seen is found by alive/flags.py and finished the same way.
SCENES, LAYERS = ("lago-02", "lago-29", "lago-35", "lago-43"), ("lago-05", "lago-06", "lago-09", "lago-18", "lago-33")
STILLS = ("film-13@3.5", "film-14@5.0", "film-35@4.0", "film-21@4.0", "film-34@4.0", "film-33@10.0", "film-18@1.0")
INSIDE = ("living", "lobby", "corridor", "stair", "hall", "foyer", "salone", "restaurant", "nave", "inside", "kitchen", "court", "loggia")
TEST = ("lago-26@0", "lago-06@8", "lago-14@2", "lago-24@0", "lago-27@4", "cinema-5-hall@2", "querini-1-street@3")


def left_out(scene, sites, name):
    """The objects that lago.WITHOUT takes out of a shot, by the start of their names; "@site" is all that stands on that site."""
    out = []
    for p in lago.WITHOUT.get(name, ()):
        if p[0] != "@":
            out += [o for o in scene.objects if o.name.startswith(p)]
            continue
        back = np.linalg.inv(np.array(sites[p[1:]]["matrix"]))
        for o in scene.objects:
            if o.type == "MESH":
                c = np.array([np.array(o.matrix_world) @ np.array([*b, 1.0]) for b in o.bound_box])
                q = (back @ c.T).T[:, :2]
                if (q.min(0) > (-4, -4)).all() and (q.max(0) < (46, 24)).all() and np.ptp(c[:, 2]) > 0.3:
                    out.append(o)
    return out


def stage(scene, sites):
    """Let shoot.show leave out what a shot must not have, and bring it back for the next."""
    plain, gone = shoot.show, []

    def show(*names):
        plain(*names)
        while gone:
            gone.pop().hide_render = False
        for o in left_out(scene, sites, names[0]) if names else ():
            if not o.hide_render:
                o.hide_render = True
                gone.append(o)
        if gone:
            print("WITHOUT", names[0], len(gone), "things", flush=True)

    shoot.show = show


def place(scene, spec, t):
    """Set the scene, the light and the camera for one picture."""
    if scene.render.engine != "CYCLES":             # before the passes: only Cycles knows them all
        scene.render.engine = "CYCLES"
    shoot.show(spec["name"], spec["place"])
    light.light(scene, spec.get("day", light.DAY), spec["hour"], spec.get("sky", "blue"), sun=spec.get("sun", 1.0), air=spec.get("air", 1.0))
    shoot.lamps(scene, spec.get("lamps", 0.0))
    shoot.streets.wet(spec.get("wet", 0.0))
    c, o = shoot.camera_row(spec, t), shoot.camera(scene)
    o.matrix_world = Matrix(((c[0], c[3], c[6], c[9]), (c[1], c[4], c[7], c[10]), (c[2], c[5], c[8], c[11]), (0, 0, 0, 1)))
    o.data.lens, o.data.shift_x, o.data.shift_y = c[12] * 36, spec.get("slide", 0.0), c[13]
    shoot.focus(o, spec)
    scene.frame_set(1 + round(t * 24))


def glimpse(scene, spec, folder):
    """How many stops the finished picture will be opened by, from a small quick one."""
    shape = spec.get("shape") or 9 / 16
    shoot.quality(scene, 480, 16, round(480 * shape / 2) * 2)
    scene.cycles.use_denoising = False
    exr = folder / "glimpse.exr"
    scene.render.filepath = str(exr)
    shoot.draw(scene)
    a = shoot.read(exr)
    exr.unlink()
    spec["seen"] = lightcheck.kind(a, spec)
    trim = spec.get("trim", 0.0)
    return develop.meter(a) + (trim[0] if isinstance(trim, list) else trim)


ROOMS = 0           # rooms=512 on the command line: at least so many samples for a room, whatever the rest gets


def one(scene, spec, t, width, samples, to):
    """One picture, saved as light in .npz. shape is height over width, for one that has to lie over an old print."""
    place(scene, spec, t)
    far = shoot.passes(scene, to.parent)
    stops = glimpse(scene, spec, to.parent) if samples >= 256 else 0.0
    if spec.get("seen") == "room":
        samples = max(samples, ROOMS)
    shoot.quality(scene, width, samples, round(width * spec["shape"] / 2) * 2 if spec.get("shape") else None, stops)
    exr = to.with_suffix(".exr")
    scene.render.filepath, scene.render.filter_size = str(exr), 1.5
    shoot.draw(scene)
    a = shoot.read(exr)
    exr.unlink()
    far().unlink(missing_ok=True)
    shoot.whole(a, f"{spec['name']}@{t}", to.parent.parent)
    np.savez_compressed(to.with_suffix(".npz"), rgb=a.astype(np.float16))
    return a


def develop_to(a, spec, path):
    if lightcheck.kind(a, spec) == "room":               # the exposure and the balance are the room's own, and trim, which served the old meter, is left alone
        Image.fromarray(develop.develop(develop.room(a), 0.0, colour=spec.get("colour", 0.95))).save(path)
        return
    trim = spec.get("trim", 0.0)
    im = develop.develop(a.astype(np.float32), None, spec.get("warmth", 0.0), trim=trim[0] if isinstance(trim, list) else trim, colour=spec.get("colour", 0.95))
    Image.fromarray(im).save(path)


class Clips:
    """Builds clips beside the renderer, one at a time, on the processor."""

    def __init__(self, out, python, scale=1.0):
        self.out, self.python, self.queue, self.run, self.name, self.bad, self.live = out, python, [], None, None, [], set()
        # A picture twice as wide needs four times the memory, so fewer are drawn at once.
        self.width, self.jobs = round(1920 * scale / 32) * 32, max(1, int(max(2, min(6, os.cpu_count() // 3)) / max(1, scale) ** 1.5))
        tools = out / "tools"
        tools.mkdir(exist_ok=True)
        if not (tools / "ffmpeg").exists():
            real = subprocess.run([python, "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"], capture_output=True, text=True, check=True).stdout.strip()
            (tools / "ffmpeg").symlink_to(real)
        self.env = dict(os.environ, PATH=f"{tools}:{os.environ['PATH']}")

    def add(self, name, live=False):
        """live is a shot with something moving to be laid in."""
        self.live |= {name} if live else set()
        if not (self.out / "keys/clips" / f"{name}.mp4").exists() and name not in self.queue and name != self.name:
            self.queue.append(name)

    def sheet(self, name):
        """A sheet of frames to look at."""
        clip, to = self.out / "keys/clips" / f"{name}.mp4", self.out / "review" / f"{name}.jpg"
        if clip.exists() and not (to.exists() and to.stat().st_mtime > clip.stat().st_mtime):
            to.parent.mkdir(exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", "fps=1.5,scale=800:-1,tile=3x5", "-frames:v", "1", "-q:v", "3", str(to)], env=self.env)

    def step(self):
        if self.run and self.run.poll() is None:
            return
        if self.run:
            clip = self.out / "keys/clips" / f"{self.name}.mp4"
            note(self.out, f"CLIP {self.name} {'built' if clip.exists() else 'FAILED, see clips.log'} {time.time() - self.t:.0f} s")
            if not clip.exists():
                self.bad.append(self.name)
            self.sheet(self.name)
            self.run = self.name = None
        if self.queue:
            self.name, self.t = self.queue.pop(0), time.time()
            with open(self.out / "clips.log", "a") as log:
                what = [str(HERE / "alive/live.py")] if self.name in self.live else [str(HERE / "reel.py"), str(self.out / "shots.json"), str(self.out / "keys")]
                self.run = subprocess.Popen([self.python, *what, self.name, f"size={self.width}", f"jobs={self.jobs}"], stdout=log, stderr=log, env=self.env)

    def finish(self):
        while self.queue or self.run:
            self.step()
            time.sleep(2)


def note(out, text):
    print(text, flush=True)
    with open(out / "farm.log", "a") as f:
        f.write(time.strftime("%H:%M:%S ") + text + "\n")


class Orders:
    """New orders end the queue at the next finished picture, not at the end of the night. Asked every ten minutes; without a network it carries on."""
    PAGES, BRANCH = ("film/site/review/briefs/m5.md", "PLAN.md"), "claude/eloquent-lamport-3ip2o5"

    def __init__(self, out, on=True):
        self.out, self.on, self.at, self.had = out, on, time.time(), self.read("HEAD")

    def read(self, where):
        got = subprocess.run(["git", "rev-parse", *(f"{where}:{p}" for p in self.PAGES)], cwd=HERE, capture_output=True, text=True)
        return got.stdout if got.returncode == 0 else None

    def new(self):
        if not self.on or time.time() - self.at < 600:
            return False
        self.at = time.time()
        try:
            if subprocess.run(["git", "fetch", "-q", "origin", self.BRANCH], cwd=HERE, capture_output=True, timeout=60).returncode:
                return False
        except (subprocess.TimeoutExpired, OSError):
            return False
        now = self.read("FETCH_HEAD")
        if self.had and now and now != self.had:
            note(self.out, "NEW ORDERS: pull, read PLAN.md and briefs/m5.md, then start the queue that they ask for")
            self.on = False
            return True
        return False


def checked(png, a, spec):
    """One line on a finished picture's light and colour, held against genuine photographs of the same hour (lightcheck.py, standards/light.md)."""
    which = lightcheck.kind(a, spec)
    back, n, miss = lightcheck.judge(lightcheck.load(png), which)
    return f"LIGHT {'BACK  ' if back else 'passes'} {png.stem} as {which}, {len(miss)} of {n} outside" + "".join(f"; {'* ' if q[4] else ''}{q[0]} {q[1]:.2f} ({q[2]:.2f} to {q[3]:.2f})" for q in miss)


def view(sites, key, name):
    q = dict(sites[key]["views"][name])
    level = q.get("level", abs(q["to"][2] - q["at"][2]) < 6)
    return dict(name=f"{key}-{name}", place=key, matrix=sites[key]["matrix"], keys=[(0, tuple(q["at"]), tuple(q["to"]), q.get("lens", 35))], seconds=1, hour=q.get("hour", 16.25), day=q.get("day", light.DAY),
                sky=q.get("sky", "blue"), lamps=q.get("lamps", 0.0), level=level, slide=q.get("slide", 0.0), shape=q.get("shape"), trim=q.get("trim", 0.0), sun=q.get("sun", 1.0), warmth=q.get("warmth", 0.0), focus=q.get("focus"), roof=q.get("roof", False))


def jobs(words, table, sites, samples):
    """(kind, name, second, width, samples) in order of worth."""
    known = ("test", "photos", "film", "alive", "walks", "views", "stills")
    for word in words or known:
        if word == "test":
            for x in TEST:
                name, _, t = x.partition("@")
                yield "test", name, float(t), 1280, samples
            yield "timed", "lago-14", None, 2400, samples
        elif word == "photos":
            for _, source, which in pictures.wanted(sites):
                if source in sites:
                    yield "view", f"{source}:{which}", 0.0, 1920, samples
                elif source in table:
                    yield "still", source, which, 1920, samples
        elif word == "film":
            for s in lago.FILM:
                n = s["shot"]
                if n in table and n not in SCENES and "of" not in s:            # a shot "of" the raid is cut from raid.py's pictures
                    yield "key", n, None, 2400 if table[n]["count"] == 1 else 2240, samples
        elif word == "alive":
            yield "alive", "", None, 1920, samples
        elif word == "walks":
            # The first walk of every building, then the second of each, and so on.
            for i in range(max(map(len, moves.WALKS.values()))):
                for names in moves.WALKS.values():
                    if i < len(names):
                        yield "key", names[i], None, 2016, samples * (3 if any(w in names[i] for w in INSIDE) else 2) // 2
        elif word == "views":
            most = max(len(s["views"]) for s in sites.values())
            for i in range(most):
                for key, s in sites.items():
                    if i < len(s["views"]):
                        yield "view", f"{key}:{list(s['views'])[i]}", 0.0, 1920, samples
        elif word == "stills":
            for x in STILLS:
                name, _, t = x.partition("@")
                yield "still", name, float(t), 1920, samples
        elif ":" in word:                           # <site>:<view>, where * stands for anything: villa-03:an-*
            key, _, like = word.partition(":")
            found = [v for v in sites.get(key, {}).get("views", ()) if fnmatch(v, like)]
            for v in found:
                yield "view", f"{key}:{v}", 0.0, 1920, samples
            if not found:
                print("NOT KNOWN", word, flush=True)
        elif word in table:
            # What is alive in a shot is laid in afterwards, and the first three have no key pictures at all.
            if word not in SCENES:
                yield "key", word, None, 2400 if table[word]["count"] == 1 else 2240, samples
            if word in SCENES:
                yield "alive", word, None, 1920, samples
        else:
            print("NOT KNOWN", word, flush=True)


def main():
    words = [a for a in sys.argv[1:] if "=" not in a]
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    if words[2:] != ["test"] and "trial" not in opts:
        canon.require("places")
    town, out = Path(words[0]).resolve(), Path(words[1]).resolve()
    global ROOMS
    ROOMS = int(opts.get("rooms", 0))
    out.mkdir(parents=True, exist_ok=True)
    python = opts.get("reel") or str(town.parents[1] / "reelenv/bin/python")
    bpy.ops.wm.open_mainfile(filepath=str(town))
    scene = bpy.context.scene
    sites = json.loads(scene["sites"])
    table = moves.table(sites)
    (out / "shots.json").write_text(json.dumps(table, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)))
    note(out, f"DEVICE {shoot.device(scene)}, {len(table)} shots")
    # Which town each picture comes from: pack.py passes over what was drawn from a town older than a correction, however late it was drawn.
    with open(out / "towns.csv", "a") as f:
        f.write(f"{time.time():.0f},{scene.get('model', town.stat().st_mtime):.0f},{town.name}\n")
    if opts.get("tex"):                          # a test on a small machine: no picture on a surface larger than this
        scene.render.use_simplify, scene.cycles.texture_limit_render = True, opts["tex"]
    stage(scene, sites)
    if opts.get("tex") and all(w in table for w in words[2:]):
        note(out, f"LEFT OUT {shoot.forget(scene, [table[w] for w in words[2:]])} pieces that these shots never show")
    os.environ["PORTOLAGO_OUT"] = str(out)      # before anything of alive/ is read
    import flags
    import probes
    flags.find(table, json.loads(scene.get("flags", "[]")))
    clips, made, failed = Clips(out, python, float(opts.get("scale", 1))), 0, []
    orders, halted = Orders(out, opts.get("orders") != "off"), False

    def moves_in(name, width, samples):
        """Draw what moves in a shot, by the town's own light at that spot. The clip follows, on the processor."""
        t0 = time.time()
        shoot.FLYING[name] = flags.hidden(name)
        try:
            probes.make(scene, samples, lambda text: note(out, text), name or None)
        finally:
            shoot.FLYING.clear()
        make = [sys.executable, str(HERE / "alive/make.py"), str(out), *([name, "clip=0"] if name else []), f"reel={python}", f"samples={samples}", f"w={width}"]
        good = subprocess.run(make, env=clips.env).returncode == 0
        note(out, f"alive {name} {time.time() - t0:.0f} s{'' if good else ', FAILED, see alive.log'}")
        return good

    later = Path(words[0]).with_name("not-yet.txt")                   # beside the town: names, with stars, of pictures not to be drawn for now
    later = later.read_text().split() if later.exists() else []
    for kind, name, t, width, samples in jobs(words[2:], table, sites, int(opts.get("samples", 64))):
        if any(fnmatch(str(name).replace(":", "-"), v) for v in later):
            continue
        clips.step()
        if halted or orders.new():
            break
        t0, width = time.time(), round(width * float(opts.get("scale", 1)) / 32) * 32
        try:
            if kind == "key":
                spec = dict(table[name], size=[width, width * 9 // 16], samples=samples)
                if not spec.get("times"):
                    spec["count"] = (spec["count"] - 1) * max(int(opts.get("dense", 1)), moves.DENSE.get(name, 1)) + 1
                fresh = not (out / "keys" / name / "keys.json").exists()
                shoot.FLYING[name] = flags.hidden(name)
                try:
                    while not shoot.moving_one(scene, sites, name, spec, out / "keys"):
                        clips.step()
                        if orders.new():
                            halted = True
                            break
                finally:
                    shoot.FLYING.clear()
                if halted:
                    break
                if (flags.left(name) or name in LAYERS) and not (out / "keys/clips" / f"{name}.mp4").exists():
                    if moves_in(name, round(1920 * float(opts.get("scale", 1))), samples):
                        clips.add(name, True)
                    else:
                        failed.append(f"alive {name}")
                else:
                    clips.add(name)
                if not fresh:
                    continue
                note(out, f"{name} {spec['count']} pictures {time.time() - t0:.0f} s")
            elif kind == "alive":
                failed += [] if moves_in(name, width, samples) else [f"alive {name}".strip()]
                if name:
                    clips.add(name, True)
                else:
                    for n in SCENES + LAYERS:
                        clips.sheet(n)
            elif kind == "timed":
                spec = dict(table[name], size=[width, width * 9 // 16], samples=samples, count=1)
                shoot.moving_one(scene, sites, name, spec, out / "test")
                note(out, f"FULL SIZE {name} {time.time() - t0:.0f} s")
            else:
                spec = view(sites, *name.split(":")) if kind == "view" else table[name]
                folder = out / {"view": "views", "still": "stills", "test": "test"}[kind]
                folder.mkdir(exist_ok=True)
                to = folder / (spec["name"] if kind == "view" else f"{name}@{t}")
                fresh = not Path(f"{to}.npz").exists()
                if fresh:
                    one(scene, spec, t, width, samples, folder / "now")
                    os.replace(folder / "now.npz", f"{to}.npz")
                # A run stopped between the light and the print leaves the light alone, so each is looked for by itself.
                if kind == "view" and (fresh or not Path(f"{to}.json").exists()):
                    Path(f"{to}.json").write_text(json.dumps({k: spec[k] for k in ("trim", "day", "hour", "sky", "warmth", "roof") if k in spec}))
                if fresh or not Path(f"{to}.png").exists():
                    develop_to(np.load(f"{to}.npz")["rgb"], spec, folder / "now.png")
                    os.replace(folder / "now.png", f"{to}.png")
                if not fresh:
                    continue
                note(out, f"{kind} {name} {width} wide {time.time() - t0:.0f} s{' as a room' if spec.get('seen') == 'room' else ''}")
                note(out, checked(Path(f"{to}.png"), np.load(f"{to}.npz")["rgb"], spec))
            made += 1
        except shoot.Lost:
            note(out, f"LOST {kind} {name}: part of the town went black. Start again")
            if clips.run:
                clips.run.wait()
            raise
        except Exception as e:
            note(out, f"FAILED {kind} {name} {e!r}")
            failed.append(f"{kind} {name}")
            traceback.print_exc()
        if made >= int(opts.get("limit", 10 ** 9)):
            break
    clips.finish()
    failed += [f"clip {n}" for n in clips.bad]
    note(out, f"DONE, BUT {len(failed)} FAILED: {', '.join(failed)}" if failed else "ALL DONE")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
