"""Turn linear renders into photographs: lens, sensor and print. Needs numpy only.

A renderer records light perfectly, which is what gives it away. A camera does
not: glass spreads a little light, corners fall off, bright edges bleed red,
the darkest tones carry grain and the brightest ease into white. Each effect
here is small enough that nobody should notice it, only miss it.
"""

import numpy as np

try:
    from numba import njit
except ImportError:
    njit = None

LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)


def blur(a, sigma):
    """Gaussian blur, reflecting at the edges. Large blurs work on a smaller copy."""
    if sigma < 0.2:
        return a
    if sigma > 4:
        k = max(2, int(sigma // 3))
        h, w = a.shape[:2]
        p = np.pad(a, ((0, -h % k), (0, -w % k), (0, 0)), "edge")
        small = p.reshape(p.shape[0] // k, k, p.shape[1] // k, k, -1).mean((1, 3))
        return enlarge(blur(small, sigma / k), k)[:h, :w]
    r = int(3 * sigma + 1)
    g = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    g = (g / g.sum()).astype(np.float32)
    for axis in (0, 1):
        p = np.pad(a, [(r, r) if i == axis else (0, 0) for i in range(3)], "reflect" if a.shape[axis] > r else "edge")
        a = sum(w * np.take(p, range(i, i + a.shape[axis]), axis) for i, w in enumerate(g))
    return a


def enlarge(a, k):
    h, w = a.shape[:2]
    at = lambda n: np.clip((np.arange(n * k) + 0.5) / k - 0.5, 0, n - 1)
    for axis, n in ((0, h), (1, w)):
        x = at(n)
        i = np.minimum(x.astype(int), max(n - 2, 0))
        f = (x - i).astype(np.float32).reshape([-1 if d == axis else 1 for d in range(3)])
        a = np.take(a, i, axis) * (1 - f) + np.take(a, np.minimum(i + 1, n - 1), axis) * f
    return a


def sample(a, x, y):
    """Read an image between its pixels."""
    h, w = a.shape[:2]
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    f, g = (x - i).astype(np.float32), (y - j).astype(np.float32)
    return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g


if njit:
    # The same as sample(), about ten times faster.
    @njit(cache=True, fastmath=True)
    def sample(a, x, y):
        h, w = a.shape
        out = np.empty_like(a)
        for q in range(h):
            for p in range(w):
                u, v = min(max(x[q, p], 0), w - 1.001), min(max(y[q, p], 0), h - 1.001)
                i, j = int(u), int(v)
                f, g = u - i, v - j
                out[q, p] = (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g
        return out


def lens(a, bend=-0.012, fringe=0.00035, fall=0.32, glare=0.012, bleed=0.006):
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy, half = (w - 1) / 2, (h - 1) / 2, np.hypot(w, h) / 2
    u, v = (x - cx) / half, (y - cy) / half
    r2 = u * u + v * v
    out = np.empty_like(a)
    for c, k in enumerate((1 + fringe, 1.0, 1 - fringe)):
        s = (1 + bend * (r2 - 1)) * (1 + (k - 1) * r2) / (1 + abs(bend) * 0.0)
        s = s / max(1.0, float(s[0, 0]))
        out[..., c] = sample(a[..., c], cx + (x - cx) * s, cy + (y - cy) * s)
    unit = w / 1920
    # Light scattered in the glass, then red light scattered in the film base.
    wide = 0.5 * blur(out, 9 * unit) + 0.3 * blur(out, 40 * unit) + 0.2 * blur(out, 160 * unit)
    out = out * (1 - glare) + wide * glare
    hot = np.clip(out - 1.6, 0, 12)
    out += blur(hot, 5.5 * unit) * np.array([1.0, 0.32, 0.08], np.float32) * bleed * 10
    return out * (1 - fall * r2[..., None] * (1 - 0.35 * r2[..., None]))


def tone(a, contrast=1.12, colour=1.0, black=0.0008):
    """A film curve: a gentle toe, a straight middle and a long shoulder."""
    y = (a @ LUM)[..., None]
    # Very bright colours lose their colour, as they do on film and to the eye.
    pale = np.clip(np.log2(np.maximum(y, 1e-6) / 1.1) / 5, 0, 1) ** 1.2
    a = np.maximum(y + (a - y) * colour * (1 - 0.75 * pale), 0)
    mix = np.array([[0.93, 0.05, 0.02], [0.03, 0.94, 0.03], [0.02, 0.07, 0.91]], np.float32)
    a = a @ mix.T
    g = 1.34 * contrast
    x = np.maximum(a, 0) ** g
    mid = 0.18 ** g
    # Passes through grey card to grey card, and reaches white about four stops above.
    s = mid * (1 / 0.18 - 1 / 1.04)
    out = 1.04 * x / (x + s * 1.04)
    out = out * (1 - black) + black
    back = np.linalg.inv(mix).astype(np.float32)
    soft = 0.72
    return np.clip(out * (1 - soft) + (out @ back.T) * soft, 0, 1)


def meter(a, bright=0.71, contrast=1.12, share=0.97, shade=0.055, open_up=0.8):
    """Exposure in stops that puts the brightest broad surface just below white, as a photographer would.

    Tiny highlights are ignored. Where most of the picture is in shade against a bright sky or window, the
    lens opens part of the way for the shade and lets the light behind it burn out a little."""
    y = np.sort((a[::4, ::4, :3] @ LUM).ravel())
    top = float(y[int(share * (len(y) - 1))])
    g, mid = 1.34 * contrast, 0.18 ** (1.34 * contrast)
    s = mid * (1 / 0.18 - 1 / 1.04)
    x = (bright * s * 1.04 / (1.04 - bright)) ** (1 / g)
    stops = np.log2(x / max(top, 1e-6))
    # The darker third of the picture, measured at that exposure.
    low = float(np.exp(np.log(np.maximum(y[: int(0.75 * len(y))], 1e-6)).mean())) * 2.0 ** stops
    stops += open_up * float(np.clip(np.log2(shade / max(low, 1e-6)), 0.0, 4.5))
    return float(np.clip(stops, -3.0, 8.0))


def encode(a):
    return np.where(a <= 0.0031308, 12.92 * a, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - 0.055)


def grain(v, seed, amount=0.0062):
    """Fine, slightly soft grain, strongest in the lower mid-tones."""
    rnd = np.random.default_rng(seed)
    h, w = v.shape[:2]
    size = 0.42 * w / 1920 + 0.10
    one = blur(rnd.standard_normal((h, w, 1), np.float32), size)
    each = blur(rnd.standard_normal((h, w, 3), np.float32), size)
    n = 0.8 * one / one.std() + 0.45 * each / each.std()
    y = (v @ LUM)[..., None]
    return v + n * amount * (0.35 + 1.5 * np.sqrt(np.clip(y, 0, 1)) * np.clip(1 - y, 0, 1))


def develop(a, exposure=None, warmth=0.0, seed=0, contrast=1.12, colour=0.95, trim=0.0, **glass):
    """Take a linear picture, top row first, to 8-bit sRGB. With no exposure given, meter the picture itself."""
    a = np.maximum(a[..., :3].astype(np.float32), 0)
    if exposure is None:
        exposure = meter(a, contrast=contrast) + trim
    a = a * 2.0 ** exposure
    if warmth:
        a = a * np.array([1 + 0.06 * warmth, 1.0, 1 - 0.10 * warmth], np.float32)
    v = encode(tone(lens(a, **glass), contrast, colour)).astype(np.float32)
    # Set against 114 photographs of sunlit buildings: deeper blacks, and the edge a camera puts on fine detail.
    v = v - 0.10 * (1 - v) ** 2
    unit = v.shape[1] / 960
    v = v + 0.55 * np.clip(v - blur(v, 0.7 * max(1.0, 0.8 * unit)), -0.09, 0.09)
    return (np.clip(grain(v, seed), 0, 1) * 255 + 0.5).astype(np.uint8)
