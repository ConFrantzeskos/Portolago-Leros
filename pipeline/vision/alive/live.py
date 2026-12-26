"""Clips that hold more than a rebuilt key: moving things laid over the town, the still-lifes, the marsh.

live.py shot [size=1920] [jobs=1] [frames=a,b,c]   writes OUT/keys/clips/SHOT.mp4, or with frames, pictures live_SHOT_f.png"""

import sys
import json
import os
import subprocess
from place import HERE, OUT, scene as cast  # first: it says where the others are
import numpy as np
import cv2
from pathlib import Path
from PIL import Image
import lago
import reel
from develop import develop, meter

K = OUT / "keys"
FPS = 24
cv2.setNumThreads(2)


class Still:
    """A close picture rendered every few frames; the ones between are carried along the way things move from one to the next."""

    def __init__(self, what):
        self.f = {int(p.stem): p for p in sorted((OUT / "still_life" / what).glob("*.npz"))}
        self.n = sorted(self.f)
        self.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.at = None

    def get(self, k):
        return np.load(self.f[k])["rgb"].astype(np.float32)

    def pair(self, i):
        if self.at != i:
            a, b = self.get(self.n[i]), self.get(self.n[i + 1])
            g = [(np.clip(x @ np.array([0.21, 0.72, 0.07], np.float32) / (np.percentile(x, 97) + 1e-6), 0, 1) ** 0.45 * 255).astype(np.uint8) for x in (a, b)]
            self.at, self.now = i, (a, b, self.dis.calc(g[0], g[1], None), self.dis.calc(g[1], g[0], None))
        return self.now

    def frame(self, f):
        i = int(np.clip(np.searchsorted(self.n, f, "right") - 1, 0, len(self.n) - 2))
        u = float(np.clip((f - self.n[i]) / (self.n[i + 1] - self.n[i]), 0, 1))
        if u < 0.001 or u > 0.999:
            return self.get(self.n[i + round(u)])
        a, b, ab, ba = self.pair(i)
        h, w = a.shape[:2]
        x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        go = lambda p, q, k: cv2.remap(p, x - q[..., 0] * k, y - q[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return np.clip(go(a, ab, u) * (1 - u) + go(b, ba, 1 - u) * u, 0, None)


def source(name, W):
    """The shot's own spec, its exposure at both ends, and a function giving each frame."""
    sh = json.loads((OUT / "shots.json").read_text())[name]
    total = max(1, round(sh["seconds"] * FPS) - 1)
    H = W * 9 // 16
    size = lambda a: a if a.shape[1] == W else cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC if a.shape[1] < W else cv2.INTER_AREA).clip(0)
    trim = sh.get("trim", 0.0)
    trim = trim if isinstance(trim, list) else [trim, trim]
    scene = next((s.get("scene") for s in lago.FILM if s["shot"] == name), None)
    if name == "lago-02":
        import marshcut

        m = marshcut.Marsh()
        get = lambda f: m.frame(f / FPS, W, H, sh["seconds"])
    elif scene:
        q = Still(scene)
        get = lambda f: size(q.frame(f))
    else:
        import compose

        sh = reel.load(OUT / "shots.json", K, name)
        st = compose.Stage(name) if cast(name)["cast"] else None
        e = reel.expose(K, sh)

        def get(f):
            t = sh["seconds"] * f / total
            out, z = reel.rebuild(K, sh, t, W, deep=True)
            return st.frame(np.ascontiguousarray(out.astype(np.float32)), z, reel.camera(sh, t), f) if st else out

        return sh, total, e, get
    e = float(np.mean([meter(get(f)) for f in (0, total // 2, total)]))
    return sh, total, (e + trim[0], e + trim[1]), get


def ready(name, W):
    """Each helper reads the shot once and then prints any frame it is asked for."""
    global show
    cv2.setNumThreads(2)
    sh, total, (a, b), get = source(name, W)
    show = lambda f: develop(get(f), a + (b - a) * f / total, sh.get("warmth", 0.0), seed=f, colour=sh.get("colour", 0.95))
    return total


def frame(f):
    return show(f).tobytes()


if __name__ == "__main__":
    av = [x for x in sys.argv[1:] if "=" not in x]
    opt = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x)
    name = av[0]
    W = int(opt.get("size", 1920))
    total, jobs = ready(name, W), int(opt.get("jobs", 1))
    if "frames" in opt:
        for f in map(int, opt["frames"].split(",")):
            Image.fromarray(show(f)).save(OUT / f"live_{name}_{f:04d}.png")
        sys.exit()
    (K / "clips").mkdir(parents=True, exist_ok=True)
    part = K / "clips" / f"{name}.live.part.mp4"
    p = subprocess.Popen(
        [
            reel.FFMPEG,
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{W}x{W * 9 // 16}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "10",
            "-pix_fmt",
            "yuv420p",
            "-threads",
            "2",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            str(part),
        ],
        stdin=subprocess.PIPE,
    )
    if jobs > 1:
        import multiprocessing

        with multiprocessing.get_context("spawn").Pool(jobs, ready, (name, W)) as pool:
            for x in pool.imap(frame, range(total + 1), chunksize=6):
                p.stdin.write(x)
    else:
        for f in range(total + 1):
            p.stdin.write(frame(f))
    p.stdin.close()
    if p.wait():
        raise SystemExit("encoding failed")
    os.replace(part, K / "clips" / f"{name}.mp4")
    print("CLIP", name, total + 1, "frames", flush=True)
