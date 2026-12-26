"""Which settings draw a picture fastest without anyone seeing the difference.

    bl/bin/python -B repo/pipeline/vision/trial.py town/<town>.blend out/trial villa-03:an-bath villa-03:an-living villa-03:an-porch [width=1280] [best=8192]

Each view is drawn once with very many samples and nothing taken away, which is the truth, and then with each of the settings
in RUNS. All are developed at the truth's own exposure and compared as printed. Per view: a table in trial.md, the prints, and a
sheet of the same crops from every run, in an order that trial.md gives away only at its end.

The first two runs are one picture whose noise is removed once on the graphics chip and once on the processor. If they differ by
more than a shade, finished pictures that had their noise removed on the chip need a second look.
"""
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "alive")]

import bpy
import numpy as np
from PIL import Image

import json

import develop
import farm
import shoot

# name, samples, share of the usual threshold, stops used for it, then anything else to set
RUNS = [("noise removed on the chip", 256, 1, False, dict(denoising_use_gpu=True)), ("noise removed on the processor", 256, 1, False, {}),
        ("as before today", 1024, 1, False, {}), ("threshold by the exposure", 1024, 1, True, {}), ("the same, threshold doubled", 1024, 2, True, {}),
        ("the same, threshold four times", 1024, 4, True, {}), ("512 samples by the exposure", 512, 1, True, {}),
        ("8 diffuse bounces", 1024, 1, True, dict(diffuse_bounces=8)), ("no clamp", 1024, 1, True, dict(sample_clamp_indirect=0)),
        ("window portal", 1024, 1, True, dict(portal=True)), ("full kernels", 1024, 1, True, dict(kernels="FULL"))]
# Openings that the sky shines through: middle, half width, half height, and the way the light goes, on the building's own sheet.
PORTALS = {"villa-03-an-bath": [((14.34, 10.72, 2.34), 0.40, 0.40, (0, -1, 0))]}


def draw(scene, name, to):
    scene.render.filepath, scene.render.filter_size = str(to), 1.5
    t = time.time()
    bpy.ops.render.render(write_still=True)
    return shoot.read(to), time.time() - t


def portals(scene, spec):
    from mathutils import Matrix, Vector
    m, made = Matrix(spec["matrix"]), []
    for at, w, h, way in PORTALS.get(spec["name"], ()):
        o = bpy.data.objects.new("Portal", bpy.data.lights.new("Portal", "AREA"))
        o.data.shape, o.data.size, o.data.size_y, o.data.cycles.is_portal = "RECTANGLE", 2 * w, 2 * h, True
        o.matrix_world = Matrix.Translation(m @ Vector(at)) @ (m.to_3x3() @ Vector(way)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        scene.collection.objects.link(o)
        made.append(o)
    return made


def main():
    words = [a for a in sys.argv[1:] if "=" not in a]
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    out, width, best = Path(words[1]).resolve(), int(opts.get("width", 1280)), int(opts.get("best", 8192))
    out.mkdir(parents=True, exist_ok=True)
    os.environ["PORTOLAGO_OUT"] = str(out)
    bpy.ops.wm.open_mainfile(filepath=str(Path(words[0]).resolve()))
    scene = bpy.context.scene
    sites, chip, c = json.loads(scene["sites"]), shoot.device(scene), scene.cycles
    farm.stage(scene, sites)
    if opts.get("tex"):
        scene.render.use_simplify, c.texture_limit_render = True, opts["tex"]
    lines = [f"# Settings tried on {chip}, {width} wide\n", "Seconds are for drawing alone. Error is the mean difference from the truth as printed, in steps of 255. Worst is the same for the worst tenth of the picture's squares.\n"]
    for word in words[2:]:
        spec = farm.view(sites, *word.split(":"))
        name, high = spec["name"], round(width * (spec.get("shape") or 9 / 16) / 2) * 2
        farm.place(scene, spec, 0.0)
        scene.use_nodes = False
        stops = farm.glimpse(scene, spec, out)          # also gets the chip ready, so that no run pays for it
        shoot.quality(scene, width, best, high)
        c.use_adaptive_sampling, c.use_denoising, c.sample_clamp_indirect, c.seed = False, False, 0, 77
        truth, t = draw(scene, name, out / "now.exr")
        trim = spec["trim"] if isinstance(spec["trim"], float) else 0.0
        exposure = develop.meter(truth) + trim
        show = lambda a: develop.develop(a, exposure, spec["warmth"], colour=spec.get("colour", 0.95))
        prints, rows = [show(truth)], []
        Image.fromarray(prints[0]).save(out / f"{name}-truth.png")
        lines += [f"\n## {name}\n", f"The truth: {best} samples, {t:.0f} s. The print is opened by {stops:.1f} stops.\n", "| Run | Seconds | Error | Worst |", "|---|---|---|---|"]
        for i, (label, samples, share, by, more) in enumerate(RUNS):
            if more.get("portal") and name not in PORTALS:
                continue
            samples = max(8, samples * best // 8192)
            shoot.quality(scene, width, samples, high, stops if by else 0.0)
            c.adaptive_threshold *= share
            c.seed = 5
            extra, more = [], dict(more)
            if more.pop("portal", None):
                extra = portals(scene, spec)
            kernels = more.pop("kernels", None)
            if kernels and chip == "METAL":
                bpy.context.preferences.addons["cycles"].preferences.kernel_optimization_level = kernels
                scene.render.resolution_percentage = 10
                draw(scene, name, out / "now.exr")
                time.sleep(60)                          # the finer kernels are made while the first picture is drawn
                scene.render.resolution_percentage = 100
            for k, v in more.items():
                setattr(c, k, v)
            a, t = draw(scene, name, out / "now.exr")
            for o in extra:
                bpy.data.objects.remove(o)
            p = show(a)
            d = np.abs(p.astype(np.float32) - prints[0]).mean(-1)
            h, w = d.shape[0] // 32 * 32, d.shape[1] // 32 * 32
            squares = np.sort(d[:h, :w].reshape(h // 32, 32, w // 32, 32).mean((1, 3)).ravel())
            rows.append((label, t, float(d.mean()), float(squares[-len(squares) // 10:].mean())))
            lines.append(f"| {label} | {t:.0f} | {d.mean():.2f} | {rows[-1][3]:.2f} |")
            print(lines[-1], flush=True)
            Image.fromarray(p).save(out / f"{name}-{i:02d}.png")
            prints.append(p)
        if chip != "CPU" and len(prints) > 2:
            d = np.abs(prints[1].astype(np.float32) - prints[2]).max(-1)
            lines.append(f"\nChip against processor: {d.mean():.2f} on average, {np.percentile(d, 99.9):.0f} for one point in a thousand, {d.max():.0f} at most.")
        # The four squares where the runs differ most, side by side, shuffled.
        size, spread = 200, np.std([p.astype(np.float32).mean(-1) for p in prints], 0)
        spots = []
        for _ in range(4):
            h, w = spread.shape[0] // 40, spread.shape[1] // 40
            y, x = divmod(int(np.argmax(spread[:h * 40, :w * 40].reshape(h, 40, w, 40).mean((1, 3)))), w)
            y, x = min(max(0, y * 40 - 80), spread.shape[0] - size), min(max(0, x * 40 - 80), spread.shape[1] - size)
            spots.append((x, y))
            spread[max(0, y - 40):y + size + 40, max(0, x - 40):x + size + 40] = 0
        order = np.random.default_rng(len(name)).permutation(len(prints))
        sheet = Image.new("RGB", (len(spots) * (size * 2 + 8), len(prints) * (size * 2 + 8)))
        for r, k in enumerate(order):
            for q, (x, y) in enumerate(spots):
                sheet.paste(Image.fromarray(prints[k][y:y + size, x:x + size]).resize((size * 2, size * 2), Image.NEAREST), (q * (size * 2 + 8), r * (size * 2 + 8)))
        sheet.save(out / f"{name}-crops.png")
        names = ["the truth"] + [r[0] for r in rows]
        lines.append(f"\nRows of `{name}-crops.png`, from the top: " + "; ".join(names[k] for k in order) + ".")
        (out / "trial.md").write_text("\n".join(lines) + "\n")
    (out / "now.exr").unlink(missing_ok=True)
    print("TRIAL OVER", flush=True)
    os._exit(0)


if __name__ == "__main__":
    main()
