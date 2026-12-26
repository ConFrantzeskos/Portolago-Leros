"""Lay things over a finished picture one at a time, each with its own strength, and prove that the building underneath has not moved.

Draw a picture with a mask for each kind of thing in it (Blender's Python):

    BL overlay.py draw town.blend out/trial walk:lago-13@4 width=1920 samples=256 "columns=market_column|Court •" "palms=Palm . of the court"

writes plate.png, depth.npy (metres from the eye) and masks/<name>.png, soft at the edges. A name is followed by a pattern for the names of the
objects. lago's shots are walk:<shot>@<second>, a building's own cameras <site>:<view>.

Put layers on the plate (any Python with Pillow and numpy):

    python overlay.py join plate.png finished.png table.png=0.9 people.png=1.0,behind=masks/columns.png far.png=0.8,beyond=14

Each layer is a picture with transparency, as large as the plate. behind= names a mask of what stands before it, beyond= hides it wherever
the scene is nearer than so many metres, add=1 adds its light instead of covering, which is what a glow does.

Ask whether the building is still the same:

    python overlay.py check plate.png finished.png [where=people.png]

Only what lies outside where= is judged. It fails if an edge of the plate has moved by more than a pixel, or if broad light or colour has
changed by more than 2 per cent.
"""

import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LIGHT = np.array([0.2126, 0.7152, 0.0722], np.float32)


def load(path):
    im = Image.open(path)
    a = np.asarray(im.convert("RGBA"), np.float32) / 255
    return a[..., :3], a[..., 3]


def linear(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def shown(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def join(plate, to, layers):
    base, _ = load(plate)
    out = linear(base)
    depth = None
    for text in layers:
        path, rest = text.split("=", 1) if "=" in text else (text, "1")
        strength, *more = rest.split(",")
        how = dict(m.split("=", 1) for m in more)
        ink, cover = load(path)
        if ink.shape != out.shape:
            sys.exit(f"{path} is {ink.shape[1]} x {ink.shape[0]}, the plate {out.shape[1]} x {out.shape[0]}: draw it again at the plate's size, never stretched")
        cover = cover * float(strength)
        if "behind" in how:
            cover *= 1 - np.asarray(Image.open(how["behind"]).convert("L"), np.float32) / 255
        if "beyond" in how:
            depth = np.load(Path(plate).parent / "depth.npy") if depth is None else depth
            cover *= depth >= float(how["beyond"])
        c = cover[..., None]
        out = out + linear(ink) * c if how.get("add") == "1" else out * (1 - c) + linear(ink) * c
    # Where nothing has been laid, the plate comes through to the last bit.
    end = np.round(shown(out) * 255).astype(np.uint8)
    same = np.abs(out - linear(base)).max(-1) < 1e-6
    end[same] = np.asarray(Image.open(plate).convert("RGB"))[same]
    Image.fromarray(end).save(to)


def blur(a, r):
    """Three box means are close to a round one."""
    for _ in range(3):
        for axis in (0, 1):
            pad = [(0, 0)] * a.ndim
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, mode="edge"), axis, dtype=np.float64)
            n = a.shape[axis]
            a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis) - np.take(c, range(n), axis)) / (2 * r + 1)
    return a


def slopes(g):
    y, x = np.gradient(g)
    return np.hypot(x, y)


def check(plate, made, where=None):
    a, b = load(plate)[0], load(made)[0]
    if a.shape != b.shape:
        sys.exit("The two pictures are not of one size.")
    free = np.ones(a.shape[:2], bool)
    if where:
        free = blur(load(where)[1], 4) < 0.02
    la, lb = linear(a), linear(b)
    near = blur(free.astype(np.float32), 8)
    wide = [blur(x * free[..., None], 8) / np.maximum(near, 0.05)[..., None] for x in (la, lb)]
    off = np.abs(wide[0] - wide[1]).max(-1) / np.maximum(wide[0].max(-1), 0.02)
    judged = free & (near > 0.5)
    tone = float(np.percentile(off[judged], 99))
    # How far each tile full of edges has to be pushed to lie on the plate again, to a tenth of a pixel or so.
    ga, gb, size, moves = slopes(shown(la @ LIGHT)), slopes(shown(lb @ LIGHT)), 64, []
    window = np.outer(np.hanning(size), np.hanning(size))
    for y in range(0, a.shape[0] - size + 1, size // 2):
        for x in range(0, a.shape[1] - size + 1, size // 2):
            s = slice(y, y + size), slice(x, x + size)
            p, q = ga[s], gb[s]
            if free[s].mean() < 0.98 or np.percentile(p, 95) < 0.04:
                continue
            f = np.fft.fft2((p - p.mean()) * window) * np.conj(np.fft.fft2((q - q.mean()) * window))
            peak = np.fft.fftshift(np.fft.ifft2(f).real)[size // 2 - 6:size // 2 + 7, size // 2 - 6:size // 2 + 7]
            j, i = np.unravel_index(peak.argmax(), peak.shape)
            sub = []
            for line, k in ((peak[:, i], j), (peak[j], i)):
                if 0 < k < 12:
                    lo, mid, hi = line[k - 1:k + 2]
                    sub.append(k - 6 + 0.5 * (lo - hi) / min(lo - 2 * mid + hi, -1e-12))
                else:
                    sub.append(k - 6.0)
            alike = float((p * q).sum() / max(1e-9, np.sqrt((p * p).sum() * (q * q).sum())))
            moves.append((float(np.hypot(*sub)), alike, x + size // 2, y + size // 2))
    if not moves:
        sys.exit("Too little of the building is left to judge.")
    moves.sort(reverse=True)
    far = np.array([m[0] for m in moves])
    share = float((far > 1).mean())
    good = tone <= 0.02 and share <= 0.01
    print(f"{'PASS' if good else 'FAIL'}  light and colour {tone:.1%} apart (2.0% allowed)  edges: {len(moves)} tiles, half within {np.median(far):.2f} px, {share:.1%} moved by more than 1 px (1.0% allowed)")
    for m in moves[:5]:
        if m[0] > 1:
            print(f"   moved {m[0]:.1f} px, {m[1]:.0%} alike, near x {m[2]} y {m[3]}")
    return good


def draw(town, folder, what, width, samples, groups):
    """The plate, its depth and its masks, from one render of the town."""
    import bpy

    sys.path[:0] = [str(Path(__file__).resolve().parent)]
    import farm
    import moves
    import shoot

    folder = Path(folder).resolve()
    (folder / "masks").mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(Path(town).resolve()))
    s = bpy.context.scene
    sites = json.loads(s["sites"])
    shoot.device(s)
    farm.stage(s, sites)
    if what.startswith("walk:"):
        name, t = what[5:].split("@")
        spec, t = moves.table(sites)[name], float(t)
    else:
        spec, t = farm.view(sites, *what.split(":")), 0.0
    farm.place(s, spec, t)
    layer = s.view_layers[0]
    layer.use_pass_z, layer.pass_alpha_threshold = True, 0.02
    layer.use_pass_cryptomatte_object, layer.pass_cryptomatte_depth = True, 6
    s.use_nodes = True
    tree = s.node_tree
    tree.nodes.clear()
    src, end = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("CompositorNodeComposite")
    tree.links.new(src.outputs["Image"], end.inputs[0])

    def file(name, socket, depth):
        f = tree.nodes.new("CompositorNodeOutputFile")
        f.base_path = str(folder / "masks")
        f.format.file_format, f.format.color_mode, f.format.color_depth = "OPEN_EXR", "RGB", depth
        f.file_slots[0].path = name + "_"
        tree.links.new(socket, f.inputs[0])

    file("depth", src.outputs["Depth"], "32")
    for g in groups:
        name, pattern = g.split("=", 1)
        found = [o for o in s.objects if re.search(pattern, o.name) and not o.hide_render]
        print("MASK", name, len(found), "objects", flush=True)
        if not found:
            sys.exit(f"Nothing in this picture is called {pattern}")
        m = tree.nodes.new("CompositorNodeCryptomatteV2")
        m.source, m.scene, m.layer_name = "RENDER", s, layer.name + ".CryptoObject"
        for o in found:                       # the list of names is parted by commas, so a name may not hold one
            o.name = o.name.replace(",", ";")
        m.matte_id = ",".join(o.name for o in found)
        tree.links.new(src.outputs["Image"], m.inputs["Image"])
        file(name, m.outputs["Matte"], "16")
    s.render.filter_size = 1.5
    shoot.quality(s, width, samples, round(width * spec["shape"] / 2) * 2 if spec.get("shape") else None)
    s.render.filepath = str(folder / "plate.exr")
    bpy.ops.render.render(write_still=True)
    farm.develop_to(shoot.read(folder / "plate.exr"), spec, folder / "plate.png")
    for f in sorted((folder / "masks").glob("*_*.exr")):
        name = f.stem.rsplit("_", 1)[0]
        a = shoot.read(f)[..., 0]
        if name == "depth":
            np.save(folder / "depth.npy", a.astype(np.float32))
        else:
            Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)).save(folder / "masks" / f"{name}.png")
            print(f"MASK {name} covers {a.mean():.1%} of the picture{'' if a.max() > 0 else ': it is nowhere to be seen from here'}", flush=True)
        f.unlink()
    print("DRAWN", folder, flush=True)


if __name__ == "__main__":
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if not words or words[0] not in ("draw", "join", "check"):
        sys.exit(__doc__)
    if words[0] == "join":
        join(words[1], words[2], words[3:])
    elif words[0] == "check":
        w = next((x[6:] for x in words[3:] if x.startswith("where=")), None)
        sys.exit(0 if check(words[1], words[2], w) else 1)
    else:
        size = {k: int(v) for k, v in (x.split("=", 1) for x in words[4:] if x.startswith(("width=", "samples=")))}
        draw(words[1], words[2], words[3], size.get("width", 1920), size.get("samples", 256), [x for x in words[4:] if not x.startswith(("width=", "samples="))])
        sys.stdout.flush()
        import os
        os._exit(0)
