"""Make a wide sheet of masonry out of a small scanned one.

A scanned wall is about two metres square, and on a long wall its repeat shows at once. Here patches of the scan are laid over one
another and cut apart along the line where they already agree, which in a wall runs mostly through the mortar. (Image quilting, Efros
and Freeman, 2001.) The result is four metres square, holds no patch twice in the same company, and closes on itself at all four edges.

python quilt.py work/vision/assets          makes WIDE from the scans that fetch.py brought
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
# new name: the scan, metres across the scan, metres across the new sheet, metres of a patch, metres of overlap
WIDE = {"wide_rubble": ("old_stone_wall", 2.0, 4.0, 0.80, 0.30), "wide_incerta": ("rock_wall_13", 2.0, 4.0, 0.80, 0.26)}
SMALL = 128                                                          # pixels to the metre for the choosing and the cutting


def read(path, size=None):
    im = Image.open(path)
    if size:
        im = im.convert("F") if im.mode.startswith(("I", "F")) else im
        im = im.resize((size, size), Image.BOX)
    a = np.asarray(im).astype(np.float32)
    return a[..., None] if a.ndim == 2 else a[..., :3]


def cheapest(err):
    """The cheapest way down through a strip of errors, as one column for each row."""
    h, w = err.shape
    total = err.copy()
    for y in range(1, h):
        up = np.pad(total[y - 1], 1, constant_values=np.inf)
        total[y] += np.minimum(np.minimum(up[:-2], up[1:-1]), up[2:])
    x = np.empty(h, int)
    x[-1] = total[-1].argmin()
    for y in range(h - 2, -1, -1):
        lo = max(0, x[y + 1] - 1)
        x[y] = lo + total[y, lo:x[y + 1] + 2].argmin()
    return x


def plan(src, across, size, patch, over, seed):
    """Which part of the scan each patch takes, mirrored or not, and its mask, worked out small. src is periodic."""
    rng, n = np.random.default_rng(seed), src.shape[0]
    count = round(size / (patch - over))
    step = size // count
    w = step + over
    canvas, filled = np.zeros((size, size, src.shape[2]), np.float32), np.zeros((size, size), bool)
    both = [src, src[:, ::-1]]
    F = [(np.fft.rfft2(s, axes=(0, 1)), np.fft.rfft2((s**2).sum(2))) for s in both]
    near = lambda a, b, reach: np.exp(-(((np.arange(n) - a + n // 2) % n - n // 2)[:, None] ** 2 + ((np.arange(n) - b + n // 2) % n - n // 2)[None] ** 2) / (2 * (reach * n) ** 2))
    steps = []
    for j in range(count):
        for i in range(count):
            y, x = j * step, i * step
            ys, xs = np.arange(y, y + w) % size, np.arange(x, x + w) % size
            old, have = canvas[np.ix_(ys, xs)], filled[np.ix_(ys, xs)]
            if have.any():
                pad, m = np.zeros((n, n, src.shape[2]), np.float32), np.zeros((n, n), np.float32)
                pad[:w, :w], m[:w, :w] = old * have[..., None], have
                every = []
                for m_, (f, f2) in enumerate(F):
                    cross = np.fft.irfft2((f * np.conj(np.fft.rfft2(pad, axes=(0, 1)))).sum(2), s=(n, n))
                    err = np.fft.irfft2(f2 * np.conj(np.fft.rfft2(m)), s=(n, n)) - 2 * cross + (old[have] ** 2).sum()
                    err, mean = err / have.sum() + 1e-6, max(err.mean() / have.sum(), 1e-6)
                    for y0, x0, a0, b0, flip, _ in steps:
                        if flip == m_:                                # not the scan simply going on, which would repeat it, nor the same stones again close by
                            err += 3.0 * mean * near((a0 + y - y0) % n, (b0 + x - x0) % n, 0.05)
                        if max(abs((y - y0 + size // 2) % size - size // 2), abs((x - x0 + size // 2) % size - size // 2)) <= 3 * step:
                            err += 0.8 * mean * near(a0, b0 if flip == m_ else n - w - b0, 0.12)
                    every.append(err)
                every = np.stack(every)
                good = np.argwhere(every <= every.min() * 1.05)
                flip, a, b = good[rng.integers(len(good))]
            else:
                flip, a, b = 0, *rng.integers(n, size=2)
            new = both[flip][np.ix_((np.arange(w) + a) % n, (np.arange(w) + b) % n)]
            diff, keep = ((new - old) ** 2).sum(2), np.ones((w, w), bool)
            across_, down = np.arange(w)[None], np.arange(w)[:, None]
            if have[w // 2, 0]:
                keep &= across_ >= cheapest(diff[:, :over])[:, None]
            if have[w // 2, -1]:
                keep &= across_ < (w - over + cheapest(diff[:, -over:]))[:, None]
            if have[0, w // 2]:
                keep &= down >= cheapest(diff[:over].T)[None]
            if have[-1, w // 2]:
                keep &= down < (w - over + cheapest(diff[-over:].T))[None]
            keep |= ~have
            canvas[np.ix_(ys, xs)] = np.where(keep[..., None], new, old)
            filled[np.ix_(ys, xs)] = True
            steps.append((y, x, a, b, flip, keep))
    return steps, w


def wide(root, name):
    scan, across, size, patch, over = WIDE[name]
    files = {k: next((root / scan).glob(k + ".*")) for k in ("diff", "rough", "disp")}
    n = round(across * SMALL)
    look = np.concatenate([read(files["diff"], n), read(files["disp"], n)], 2)
    look = (look - look.mean((0, 1))) / look.std((0, 1)) * np.array([0.6, 0.6, 0.6, 1.6], np.float32)
    steps, w = plan(look, across, round(size * SMALL), round(patch * SMALL), round(over * SMALL), seed=len(name))
    (root / name).mkdir(exist_ok=True)
    for key, path in files.items():
        big = read(path)
        k = big.shape[0] // n
        out = np.zeros((round(size * SMALL) * k,) * 2 + big.shape[2:], np.float32)
        for y, x, a, b, flip, keep in steps:
            soft = np.asarray(Image.fromarray(keep.astype(np.float32), "F").resize((w * k, w * k), Image.BILINEAR))[..., None]
            soft = np.clip((soft - 0.5) * 2.0 + 0.5, 0, 1)
            ys, xs = np.ix_(np.arange(y * k, (y + w) * k) % out.shape[0], np.arange(x * k, (x + w) * k) % out.shape[1])
            new = (big[:, ::-1] if flip else big)[np.ix_((np.arange(w * k) + a * k) % big.shape[0], (np.arange(w * k) + b * k) % big.shape[1])]
            out[ys, xs] += (new - out[ys, xs]) * soft
        deep = np.asarray(Image.open(path)).dtype != np.uint8
        flat = out[..., 0] if out.shape[2] == 1 else out
        im = Image.fromarray(flat.round().clip(0, 65535 if deep else 255).astype(np.uint16 if deep else np.uint8))
        for old in (root / name).glob(key + ".*"):
            old.unlink()
        im.save(root / name / (f"{key}.png" if deep else f"{key}.jpg"), **({} if deep else dict(quality=94, subsampling=0)))
    print("WIDE", name, out.shape[0], "pixels,", len(steps), "patches", flush=True)


def main(root, names=()):
    for name in names or WIDE:
        if len(list((root / name).glob("*.*"))) < 3:
            wide(root, name)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2:])
