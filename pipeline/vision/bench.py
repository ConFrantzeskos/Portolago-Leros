"""The workbench for a shell: build one building alone, lay it over a photograph, look at it in grey, find a photographer, unroll a wall.

With Blender 4.5's Python. `pip install bpy==4.5.18 numpy==1.26.4 shapely pillow scipy` on Python 3.11 gives one without Blender itself, on Linux, Mac and Windows:

    bench.py build  <key> <out.blend>                                one building in the town's frame, half a minute. Keys: querini, hotel, villa-03, club ... as in SITES
    bench.py twins  <key> <folder>                                   the same building twice, A and B, one of them moved, turned or stretched a little: can you tell which? The answer is in <folder>/key.json
    bench.py over   <blend[,blend]> <camera> <out.jpg> [times=4] [crop=x0,y0,x1,y1]      the print beside the same print with the model's edges in red
    bench.py beside <blend> <camera> <out.png> [crop=...] [times=2]   the print over the model in clay, from the photographer's place
    bench.py clay   <blend> <out.png> <e,n,up> <e,n,up> [lens=30]     clay, from one point of the grid to another

With any Python that has numpy, scipy and Pillow:

    bench.py prints [fetch]                                           every camera we have, and whether its print lies here. fetch gets the missing ones by their links
    bench.py fit    <ties.json> [out.json]                            finds a photographer from points read in a print
    bench.py draw   <lines.json> <camera> <out.jpg> [times=4] [crop=...]   a proposal in thin lines on a print, before anything is built. {"what it is": [[e, n, height], ...], ...}
    bench.py strip  <camera[,camera]> <e,n> <e,n> <z0> <z1> <out.png> [scale=40] [out=0]   an upright wall unrolled to scale from several prints, heights above the sea

Surfaces that aren't on your machine are left plain grey; `python pipeline/vision/fetch.py work/vision/assets` brings the scans, which only finished pictures need.
Prints are never in this repository. PORTOLAGO_PRINTS names the folder they lie in (the archive's folder `Builder`, or an empty one for `fetch`). The cameras are canon/cameras.json,
solved by the builder from named points; what a photograph is and where it comes from stands in the library under its id. **Nothing made here goes into the repository
unless its print is one of film/site/archive/.** How the work goes from start to finish: standards/shell.md."""
import hashlib
import json
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CAMERAS = HERE / "canon/cameras.json"
KEYS = ("east", "north", "height", "azimuth", "down", "roll", "focal")
Image.MAX_IMAGE_PIXELS = None


def cameras():
    return json.loads(CAMERAS.read_text())


def camera(name):
    """One of ours by its name, or <file.json>[:name] for one that you have just solved."""
    if ".json" in name:
        f, _, k = name.partition(":")
        d = json.loads(Path(f).read_text())
        return d[k] if k else d if "east" in d else next(iter(d.values()))
    return cameras()[name]


def where(c):
    """The original print of a camera on this machine, or None."""
    if c.get("print"):
        return next((p for p in (ROOT / c["print"], Path(c["print"])) if p.exists()), None)
    for folder in filter(None, os.environ.get("PORTOLAGO_PRINTS", "").split(os.pathsep)):
        for p in (Path(folder) / c["file"], Path(folder) / Path(c["file"]).name):
            if p.exists():
                return p
    return None


def picture(c):
    """The print as its camera knows it: cut and scaled from the original by the six figures of `cut` (camera pixel = cut x original pixel)."""
    p = where(c)
    if p is None:
        sys.exit(f"This print isn't here: {c.get('file') or c.get('print')}. Set PORTOLAGO_PRINTS, or run bench.py prints fetch. Its link: {c.get('link')}")
    im = Image.open(p).convert("RGB")
    if "cut" in c:
        a, b, u, d, e, v = c["cut"]
        k = a * e - b * d
        im = im.transform(tuple(c["size"]), Image.AFFINE, (e / k, -b / k, (b * v - e * u) / k, -d / k, a / k, (d * u - a * v) / k), Image.BICUBIC)
    return im


def seen(c, points):
    """Where points of the grid (east, north, height above the sea) fall in the picture. The middle of the first pixel is 0, 0."""
    a, d, r = (np.radians(c[k]) for k in ("azimuth", "down", "roll"))
    f = np.array([np.sin(a) * np.cos(d), np.cos(a) * np.cos(d), -np.sin(d)])
    right = np.cross(f, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, f)
    right, up = right * np.cos(r) + up * np.sin(r), up * np.cos(r) - right * np.sin(r)
    q = np.asarray(points, float) - (c["east"], c["north"], c["height"])
    z = q @ f
    return np.column_stack([c["centre"][0] + c["focal"] * (q @ right) / z, c["centre"][1] - c.get("stretch", 1.0) * c["focal"] * (q @ up) / z])


# With Blender --------------------------------------------------------------------

def leave():
    sys.stdout.flush()
    os._exit(0)          # Blender as a module often crashes on its way out, after the work is done


class Surfaces:
    """The scanned surfaces, with a plain grey sheet for each that isn't on this machine: a shell is judged by its shape. fetch.py brings the real ones, for finished pictures."""
    def __init__(self, at):
        self.at, self.blank = Path(at), Path(tempfile.gettempdir()) / "bench-blank.png"

    def __truediv__(self, name):
        there = self.at / name
        return there if there.exists() else Surfaces(there)

    def exists(self):
        return True

    def glob(self, pattern):
        if not self.blank.exists():
            Image.new("RGB", (8, 8), (150, 150, 150)).save(self.blank)
        return iter([self.blank])


def build(key, out, fault=None):
    import importlib

    import bpy
    from math import radians
    from mathutils import Matrix, Vector

    import survey
    import materials
    if not isinstance(materials.ASSETS, Surfaces):          # twins builds twice
        materials.ASSETS = Surfaces(materials.ASSETS)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if key == "market":
        sys.exit("The Mercato is built by town.py alone.")
    for name in ("querini", "hotel", "cinema", "townhall", "customs", "church", "school", "hospital", "regina", "ranges", "barracks", "villas", "palazzine", "workers", "gonia", "unbuilt"):
        if f'"{key}"' in (HERE / f"{name}.py").read_text() or key.startswith({"palazzine": "palazzina", "workers": "workers", "villas": "villa"}.get(name, "\0")):
            model = importlib.import_module(name)
            if key in model.SITES:
                break
    else:
        sys.exit(f"No building is called {key}.")
    model.build(key)
    if key in survey.FIT:
        survey.refit(key, set(bpy.data.objects))
    p = model.SITES[key]
    turn = Matrix.Rotation(radians(p["turn"]), 4, "Z")
    s = turn @ Vector((*p["sheet"], 0))
    m = Matrix.Translation(Vector((*p["grid"], p["level"])) - Vector((s.x, s.y, 0))) @ turn
    for o in bpy.data.objects:
        if o.parent is None:
            o.matrix_world = (fault(p) if fault else Matrix()) @ m @ o.matrix_world
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=False)
    print("SAVED", out, len(bpy.data.objects), "objects")


def twins(key, folder):
    """A judge's own test. One fault of a size that has to be found: 0.4 m along or across, 1.5 degrees, or 5 per cent too tall."""
    import random
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    false, kind = random.choice("AB"), random.choice(("east", "north", "turn", "tall"))
    way = random.choice((-1, 1))

    def fault(p):
        from mathutils import Matrix
        there = Matrix.Translation((*p["grid"], p["level"]))
        what = {"east": Matrix.Translation((0.4 * way, 0, 0)), "north": Matrix.Translation((0, 0.4 * way, 0)), "turn": Matrix.Rotation(np.radians(1.5 * way), 4, "Z"),
                "tall": Matrix.Diagonal((1, 1, 1 + 0.05 * way, 1))}[kind]
        return there @ what @ there.inverted()
    for name in "AB":
        build(key, folder / f"{name}.blend", fault if name == false else None)
    (folder / "key.json").write_text(json.dumps({"false": false, "how": kind, "way": way}))


def load(blend):
    import bpy

    import proof
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend), load_ui=False)
    s = bpy.context.scene
    for o in list(s.objects):
        if any(w in o.name for w in proof.GROWS) and "Terrace" not in o.name or o.type in ("LIGHT", "CAMERA") or "Context" in o.name:
            bpy.data.objects.remove(o, do_unlink=True)
    r = s.render
    r.engine, r.use_compositing, r.use_sequencer, r.resolution_percentage = "CYCLES", False, False, 100
    return bpy, proof, s


def over(blends, name, out, times=4, crop=None):
    import bpy          # before mathutils, which only comes with it
    from mathutils import Vector
    c = camera(name)
    im = picture(c)
    w, h = im.size
    x0, y0, x1, y1 = crop or (0, 0, w, h)
    depth = normal = middle = None
    for blend in blends.split(","):
        _, proof, s = load(blend)
        if middle is None:
            b = np.array([o.matrix_world @ v for o in s.objects if o.type == "MESH" for v in map(Vector, o.bound_box)])
            middle = (b.min(0) + b.max(0)) / 2
        r, y = s.render, s.cycles
        y.use_denoising = y.use_adaptive_sampling = False
        y.max_bounces, y.pixel_filter_type, y.filter_width, y.samples = 1, "BOX", 0.01, 1
        r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = "OPEN_EXR", "RGB", "32"
        s.world = bpy.data.worlds.new("w")
        s.world.use_nodes = True
        proof.proved(s, proof.stand(s, c, w, h, times), c, w, h)
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / w, x1 / w, 1 - y1 / h, 1 - y0 / h
        got = {}
        for k in ("normal", "depth"):
            s.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1) if k == "normal" else (9e3, 9e3, 9e3, 1)
            bpy.context.view_layer.material_override = proof.dress(k)
            r.filepath = os.path.abspath(out) + f".{k}.exr"
            bpy.ops.render.render(write_still=True)
            i = bpy.data.images.load(r.filepath)
            x = np.empty(i.size[0] * i.size[1] * 4, np.float32)
            i.pixels.foreach_get(x)
            got[k] = x.reshape(i.size[1], i.size[0], 4)[::-1, :, :3]
            os.remove(r.filepath)
        d, n = got["depth"][..., 0], got["normal"] * 2 - 1
        if depth is None:
            depth, normal = d.copy(), n.copy()
        else:
            near = d < depth
            depth[near], normal[near] = d[near], n[near]
    a = im.crop((x0, y0, x1, y1)).resize((depth.shape[1], depth.shape[0]), Image.BICUBIC)
    b = np.asarray(a).copy()
    b[proof.edges(depth, normal)] = (230, 20, 20)
    b = Image.fromarray(b)
    wide = a.width > 1.3 * a.height
    page = Image.new("RGB", (a.width, a.height * 2 + 8) if wide else (a.width * 2 + 8, a.height))
    page.paste(a, (0, 0))
    page.paste(b, (0, a.height + 8) if wide else (a.width + 8, 0))
    page.save(out, quality=88)
    print("WRITTEN", out, page.size)
    a = seen(c, [middle, *(middle + np.eye(3))])
    print("One metre at the middle of the building, in pixels of this sheet:", *(f"{k} {np.hypot(*(q - a[0])) * times:.0f}" for k, q in zip(("east", "north", "up"), a[1:])))


def grey(bpy, s, bounces=2):
    y = s.cycles
    y.samples, y.use_denoising, y.max_bounces = 24, False, bounces
    for m in bpy.data.materials:
        m.cycles.emission_sampling = "NONE"
    m = bpy.data.materials.new("clay")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.62, 0.62, 0.62, 1), 1
    bpy.context.view_layer.material_override = m
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle = 3.2, 0.009
    o = bpy.data.objects.new("sun", sun)
    s.collection.objects.link(o)
    o.rotation_euler = (np.radians(42), 0, np.radians(60))
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.82, 1, 1)
    s.view_settings.view_transform, s.view_settings.exposure = "Standard", -0.6
    s.render.image_settings.file_format = "PNG"


def beside(blend, name, out, times=2, crop=None):
    c = camera(name)
    im = picture(c)
    w, h = im.size
    bpy, proof, s = load(blend)
    proof.stand(s, c, w, h, times)
    x0, y0, x1, y1 = crop or (0, 0, w, h)
    r = s.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / w, x1 / w, 1 - y1 / h, 1 - y0 / h
    grey(bpy, s)
    r.filepath = os.path.abspath(out) + ".clay.png"
    bpy.ops.render.render(write_still=True)
    b = Image.open(r.filepath).convert("RGB")
    a = im.crop((x0, y0, x1, y1)).resize(b.size, Image.BICUBIC)
    page = Image.new("RGB", (b.width, b.height * 2 + 8))
    page.paste(a, (0, 0))
    page.paste(b, (0, b.height + 8))
    page.save(out)
    os.remove(r.filepath)
    print("WRITTEN", out, page.size)


def clay(blend, out, eye, to, lens=30.0):
    bpy, _, s = load(blend)
    from mathutils import Vector
    grey(bpy, s, 3)
    k = bpy.data.cameras.new("c")
    o = bpy.data.objects.new("c", k)
    s.collection.objects.link(o)
    s.camera, k.lens, k.clip_end = o, lens, 2000
    o.location = eye
    o.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y, s.render.filepath = 1400, 840, os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    print("WRITTEN", out)


# Without Blender -----------------------------------------------------------------

def prints(fetch=False):
    for k, c in cameras().items():
        p = where(c)
        if p is None and fetch and c.get("link"):
            to = Path(os.environ["PORTOLAGO_PRINTS"].split(os.pathsep)[0]) / c["file"]
            try:
                data = urllib.request.urlopen(urllib.request.Request(c["link"], headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
                to.parent.mkdir(parents=True, exist_ok=True)
                to.write_bytes(data)
                if Image.open(to).size != tuple(c["of"]):
                    to.unlink()
                    print(f"{k:24} the link gives another picture than ours: not kept. Take it from the archive's folder Builder")
                    continue
                p = to
                if hashlib.sha256(data).hexdigest() != c["sha256"]:
                    print(f"{k:24} same size as ours, other bytes: kept")
            except Exception as e:
                print(f"{k:24} not fetched: {e}")
                continue
        print(f"{k:24} {'here   ' if p else 'missing'} {c['shows']}")


def fit(file, out=None):
    """ties.json: {"picture": [width, height], "start": {the seven figures, roughly}, "focal": [value, margin] if known, "ties": [{"at": [x, y], "is": [east, north, height], "what": "...", "held": true}]}.

    A print is often a cut from a larger one, and then its optical middle isn't its own middle: "cropped": true sets it free, and wants eight ties or more.
    x or y may be null when only one of them can be read. Points marked `held` take no part in the fit: they are the test. Read a tie in the print, never from an overlay: a tie that
    was predicted proves nothing. Ties lie near and far, left and right, high and low, and on walls that run two ways."""
    from scipy.optimize import least_squares
    d = json.loads(Path(file).read_text())
    w, h = d["picture"]
    P = np.array([t["is"] for t in d["ties"]], float)
    Q = np.array([[np.nan if v is None else v for v in t["at"]] for t in d["ties"]], float)
    use = np.array([not t.get("held") for t in d["ties"]])
    x0 = np.array([d["start"][k] for k in KEYS] + [w / 2 - 0.5, h / 2 - 0.5], float)
    free = 9 if d.get("cropped") else 7
    unit = np.array([1, 1, 0.3, 2, 2, 1, x0[6] / 20, w / 20, w / 20])[:free]
    make = lambda x: dict(zip(KEYS, map(float, x)), centre=[float(v) for v in np.r_[x, x0[len(x):]][7:9]])

    def off(x, which):
        e = np.nan_to_num((seen(make(x), P[which]) - Q[which]).ravel())
        e = np.sign(e) * np.sqrt(2 * (np.sqrt(1 + (e / 1.5) ** 2) - 1))
        e = np.r_[e, [(x[6] - d["focal"][0]) / d["focal"][1]]] if d.get("focal") else e
        return np.r_[e, (x[7:] - x0[7:]) / (w / 6)] if len(x) > 7 else e
    tries = [least_squares(off, x0[:free] + j[:free], x_scale=unit, args=(use,)) for j in np.array([[0] * 9, [6, 0, 0, 5] + [0] * 5, [-6, 0, 0, -5] + [0] * 5, [0, 6, 0, 0, 3] + [0] * 4, [0, -6, 0, 0, -3] + [0] * 4], float)]
    best = min(tries, key=lambda r: r.cost)
    c = make(best.x)
    print("cost of the five starts:", *(f"{r.cost:.1f}" for r in tries), "(they should agree)")
    print({k: round(c[k], 2) for k in KEYS}, "optical middle", [round(v) for v in c["centre"]])
    for t, e in zip(d["ties"], seen(c, P) - Q):
        print(f"  {'HELD' if t.get('held') else '    '} {t.get('what', '')[:60]:60} {e[0]:+6.1f} {e[1]:+6.1f} px")
    if out:
        Path(out).write_text(json.dumps({Path(file).stem: c | {"size": [w, h]}}, indent=1))


def draw(file, name, out, times=4, crop=None):
    c = camera(name)
    im = picture(c)
    x0, y0, x1, y1 = crop or (0, 0, *im.size)
    a = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * times, (y1 - y0) * times), Image.BICUBIC)
    d = ImageDraw.Draw(a)
    for what, line in json.loads(Path(file).read_text()).items():
        q = [((x + 0.5 - x0) * times, (y + 0.5 - y0) * times) for x, y in seen(c, line)]
        d.line(q, fill=(230, 20, 20), width=1)
        d.text((q[0][0] + 4, q[0][1] - 12), what, fill=(0, 90, 255))
    a.save(out, quality=90)
    print("WRITTEN", out, a.size)


def strip(names, a, b, z0, z1, out, scale=40.0, stands=0.0):
    a, b = np.array(a), np.array(b)
    long = np.hypot(*(b - a))
    u = (b - a) / long
    n = np.array([u[1], -u[0]])
    S, Z = np.meshgrid(np.arange(0, long, 1 / scale), np.arange(z1, z0, -1 / scale))
    rows = []
    for name in names.split(","):
        c = camera(name)
        im = np.asarray(picture(c)).astype(float)
        q = seen(c, np.c_[a[0] + u[0] * S.ravel() + n[0] * stands, a[1] + u[1] * S.ravel() + n[1] * stands, Z.ravel()])
        x, y = q[:, 0], q[:, 1]
        ok = (x > 0) & (y > 0) & (x < im.shape[1] - 2) & (y < im.shape[0] - 2)
        x, y = np.clip(x, 0, im.shape[1] - 2), np.clip(y, 0, im.shape[0] - 2)
        i, j = x.astype(int), y.astype(int)
        p, q = (x - i)[:, None], (y - j)[:, None]
        v = (1 - q) * ((1 - p) * im[j, i] + p * im[j, i + 1]) + q * ((1 - p) * im[j + 1, i] + p * im[j + 1, i + 1])
        v[~ok] = 0
        if ok.any():
            lo, hi = np.percentile(v[ok], [1, 99])
            v = np.clip((v - lo) / (hi - lo + 1e-6), 0, 1) * 255
        r = Image.fromarray(v.reshape(*S.shape, 3).astype(np.uint8))
        d = ImageDraw.Draw(r)
        for m in range(int(long) + 1):
            d.line([(m * scale, 0), (m * scale, 16 if m % 5 == 0 else 8)], fill=(255, 0, 0))
        for m in range(int(np.ceil(z0)), int(z1) + 1):
            d.line([(0, (z1 - m) * scale), (12, (z1 - m) * scale)], fill=(0, 180, 0))
            d.text((14, (z1 - m) * scale - 6), str(m), fill=(0, 160, 0))
        d.text((60, 12), name, fill=(0, 90, 255))
        rows.append(r)
    page = Image.new("RGB", (rows[0].width, sum(r.height + 6 for r in rows)))
    for k, r in enumerate(rows):
        page.paste(r, (0, k * (r.height + 6)))
    page.save(out)
    print("WRITTEN", out, page.size)


if __name__ == "__main__":
    a = [v for v in sys.argv[1:] if "=" not in v]
    o = dict(v.split("=", 1) for v in sys.argv[1:] if "=" in v)
    sys.argv = sys.argv[:1]
    sys.path.insert(0, str(HERE))
    point = lambda v: tuple(float(x) for x in v.split(","))
    crop = tuple(int(v) for v in o["crop"].split(",")) if "crop" in o else None
    if not a or a[0] not in ("build", "twins", "over", "beside", "clay", "prints", "fit", "draw", "strip"):
        sys.exit(__doc__)
    if a[0] == "build":
        build(a[1], a[2])
    elif a[0] == "twins":
        twins(a[1], a[2])
    elif a[0] == "over":
        over(a[1], a[2], a[3], int(o.get("times", 4)), crop)
    elif a[0] == "beside":
        beside(a[1], a[2], a[3], int(o.get("times", 2)), crop)
    elif a[0] == "clay":
        clay(a[1], a[2], point(a[3]), point(a[4]), float(o.get("lens", 30)))
    elif a[0] == "prints":
        prints("fetch" in a)
    elif a[0] == "fit":
        fit(*a[1:3])
    elif a[0] == "draw":
        draw(a[1], a[2], a[3], int(o.get("times", 4)), crop)
    else:
        strip(a[1], point(a[2]), point(a[3]), float(a[4]), float(a[5]), a[6], float(o.get("scale", 40)), float(o.get("out", 0)))
    if a[0] in ("build", "twins", "over", "beside", "clay"):
        leave()
