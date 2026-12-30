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
TOE = 0.05      # how gently the darkest tones reach black
GRAIN = 0.0026  # how strong the grain is; its size and mixture are in specks()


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


def inside(s, x, y):
    """How far to draw the bent picture in so that no edge of the frame looks past the edge of the picture."""
    return max(1.0, float((s[-1] * abs(y[-1])).max() / abs(y[-1, 0])), float((s[:, -1] * abs(x[:, -1])).max() / abs(x[0, -1])))


def lens(a, bend=-0.012, fringe=0.00035, fall=0.32, glare=0.012, bleed=0.006):
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy, half = (w - 1) / 2, (h - 1) / 2, np.hypot(w, h) / 2
    u, v = (x - cx) / half, (y - cy) / half
    r2 = u * u + v * v
    out = np.empty_like(a)
    for c, k in enumerate((1 + fringe, 1.0, 1 - fringe)):
        s = (1 + bend * (r2 - 1)) * (1 + (k - 1) * r2)
        s = s / inside(s, x - cx, y - cy)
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


def box(a, r):
    """The mean of a flat picture over a square of 2 r + 1 points."""
    for k in (0, 1):
        n = a.shape[k]
        q = min(r, n - 1)
        c = np.pad(a, [(q + 1, q) if i == k else (0, 0) for i in (0, 1)], mode="edge").astype(np.float64).cumsum(k)
        a = ((np.take(c, range(2 * q + 1, 2 * q + 1 + n), k) - np.take(c, range(n), k)) / (2 * q + 1)).astype(np.float32)
    return a


def held(a, middle=None):
    """How far each point of a picture lies above or below its surroundings' middle, in stops, and that middle. It follows the edges of things and never crosses them.
    Worked out on a quarter of the points, which changes nothing that can be seen and takes a tenth of the time."""
    l = np.log2(np.maximum(a @ LUM.astype(np.float32), 1e-5))
    h, w = l.shape
    q = 4 if w >= 900 else 1
    p = np.pad(l, ((0, -h % q), (0, -w % q)), "edge")
    few = p.reshape(p.shape[0] // q, q, p.shape[1] // q, q).mean((1, 3)) if q > 1 else p
    r = max(2, round(few.shape[1] / 28))
    mean = box(few, r)
    spread = box(few * few, r) - mean * mean
    k = spread / (spread + 0.35)
    both = np.stack([box(k, r), box(mean - k * mean, r)], -1)
    both = enlarge(both, q)[:h, :w] if q > 1 else both
    base = both[..., 0] * l + both[..., 1]
    middle = float(np.median(base[::4, ::4])) if middle is None else middle
    return base - middle, middle


def reading(a, hold=0.35, share=0.8, white=0.58, middle=0.20):
    """What a room by day needs from the printer: six numbers. The balance of red, green and blue, how far the window is held back, the middle that it is held from, and
    the exposure in stops. A film takes readings along the way and glides from one to the next, so that nothing jumps or flickers."""
    a = np.maximum(a[..., :3].astype(np.float32), 0)
    lum = LUM.astype(np.float32)
    y = a[::4, ::4] @ lum
    lo, hi = np.percentile(y, (60, 95))
    pale = a[::4, ::4][(y >= lo) & (y <= hi)]
    walls = pale[pale[:, 0] > pale[:, 2]]                                                  # neither the sky in the window nor a blue cloth in the sun is the colour of the wall
    wall = np.maximum((walls if len(walls) > 0.05 * len(pale) else pale).mean(0), 1e-6)
    warm = float(np.clip(wall[0] / wall[2] / 1.35, 0.8, 2.8)) ** share                     # a cream wall in white light gives 1.35 and 1.04
    green = float(np.clip(wall[1] / np.sqrt(wall[0] * wall[2]) / 1.04, 0.85, 1.2)) ** share
    gain = np.array([warm ** -0.5, 1 / green, warm ** 0.5], np.float32)
    gain = gain / (gain @ lum)
    a = a * gain
    base, mid = held(a)
    a = a * np.exp2(-hold * (np.maximum(base, 0) + 0.55 * np.minimum(base, 0)))[..., None]
    y = np.sort((a[::4, ::4] @ lum).ravel())
    n = len(y)
    here = float(np.exp(np.log(np.maximum(y[n // 4: 3 * n // 4], 1e-6)).mean()))
    dim = float(np.clip(here / 0.02, 0.05, 1.0)) ** 0.2
    # The palest broad surface goes just under white, and the middle of the room is never left in the dark for it.
    stops = np.clip(white / max(float(y[int(0.95 * n)]), 1e-6), middle * dim / here, 2.4 * middle / here)
    return np.array([*np.log2(gain), hold, mid, np.log2(stops)], np.float32)


def room(a, read=None):
    """A room by day, printed as an architectural photographer prints it. Give the light as rendered; it comes back exposed, for develop(a, 0.0).

    The balance is set on the walls, so that sun on a terracotta floor does not turn a cream room orange; a fifth of the warmth is left. The exposure is for the room,
    a little lower where there is little light to see by. The window and the patches of sun are held back and the corners opened by the share hold, along the edges
    of things and never across them, which is what two exposures laid over each other do. Found against genuine photographs of rooms: standards/light.md.
    read is a reading() to go by in place of the picture's own."""
    read = reading(a) if read is None else read
    a = np.maximum(a[..., :3].astype(np.float32), 0) * np.exp2(read[:3]).astype(np.float32)
    if read[3] > 1e-3:
        base, _ = held(a, float(read[4]))
        a = a * np.exp2(-float(read[3]) * (np.maximum(base, 0) + 0.55 * np.minimum(base, 0)))[..., None]
    return a * np.float32(2.0 ** float(read[5]))


def encode(a):
    return np.where(a <= 0.0031308, 12.92 * a, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - 0.055)


def grain(v, seed, amount=GRAIN):
    """Soft, faint grain, strongest in the lower mid-tones. Its size and strength were matched to 114 photographs."""
    rnd = np.random.default_rng(seed)
    h, w = v.shape[:2]
    size = 1.6 * w / 1920 + 0.10
    one = blur(rnd.standard_normal((h, w, 1), np.float32), size)
    each = blur(rnd.standard_normal((h, w, 3), np.float32), size)
    n = 0.8 * one / one.std() + 0.38 * each / each.std()
    y = (v @ LUM)[..., None]
    return v + n * amount * (0.35 + 1.5 * np.sqrt(np.clip(y, 0, 1)) * np.clip(1 - y, 0, 1))


MAPS, NOISE = {}, {}


def maps(h, w, bend=-0.012, fringe=0.00035, fall=0.32):
    """Where each colour of each pixel comes from in the picture behind the lens, and how much light the corner loses."""
    if (h, w, bend, fringe, fall) not in MAPS:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy, half = (w - 1) / 2, (h - 1) / 2, np.hypot(w, h) / 2
        r2 = ((x - cx) / half) ** 2 + ((y - cy) / half) ** 2
        at = np.empty((h, w, 6), np.float32)
        for c, k in enumerate((1 + fringe, 1.0, 1 - fringe)):
            s = (1 + bend * (r2 - 1)) * (1 + (k - 1) * r2)
            s = s / inside(s, x - cx, y - cy)
            at[..., 2 * c] = np.clip(cx + (x - cx) * s, 0, w - 1.001)
            at[..., 2 * c + 1] = np.clip(cy + (y - cy) * s, 0, h - 1.001)
        MAPS.clear()
        MAPS[h, w, bend, fringe, fall] = at, (1 - fall * r2 * (1 - 0.35 * r2)).astype(np.float32)
    return MAPS[h, w, bend, fringe, fall]


def specks(h, w):
    """A sheet of grain larger than the frame. Each frame takes its own piece of it, turned its own way."""
    if (h, w) not in NOISE:
        rnd, size = np.random.default_rng(1), 1.6 * w / 1920 + 0.10
        big = (h + h // 2, w + w // 3)
        one, each = (blur(rnd.standard_normal((*big, k), np.float32), size) for k in (1, 3))
        NOISE.clear()
        NOISE[h, w] = (0.8 * one / one.std() + 0.38 * each / each.std()).astype(np.float32)
    return NOISE[h, w]


def curves(contrast, black=0.0008):
    """The film curve and the screen curve as tables, read by square root so that the dark end is fine enough."""
    x = (np.linspace(0, 12, 12001) ** 2) ** (1.34 * contrast)
    mid = 0.18 ** (1.34 * contrast)
    s = mid * (1 / 0.18 - 1 / 1.04)
    film = 1.04 * x / (x + s * 1.04) * (1 - black) + black
    return film.astype(np.float32), encode(np.linspace(0, 1, 4097) ** 2).astype(np.float32)


if njit:
    @njit(cache=True, fastmath=True)
    def glass_pass(a, at, gain, k):
        """Bend and tint through the lens. Also a small copy, and a small copy of the light that is too bright for the film."""
        h, w = a.shape[:2]
        out = np.empty((h, w, 3), np.float32)
        sh, sw = (h + k - 1) // k, (w + k - 1) // k
        small, hot, n = np.zeros((sh, sw, 3), np.float32), np.zeros((sh, sw, 3), np.float32), np.zeros((sh, sw, 1), np.float32)
        for y in range(h):
            for x in range(w):
                n[y // k, x // k, 0] += 1
                for c in range(3):
                    u, v = at[y, x, 2 * c], at[y, x, 2 * c + 1]
                    i, j = int(u), int(v)
                    f, g = u - i, v - j
                    q = ((a[j, i, c] * (1 - f) + a[j, i + 1, c] * f) * (1 - g) + (a[j + 1, i, c] * (1 - f) + a[j + 1, i + 1, c] * f) * g) * gain[c]
                    q = max(q, np.float32(0))
                    out[y, x, c] = q
                    small[y // k, x // k, c] += q
                    hot[y // k, x // k, c] += min(max(q - np.float32(1.6), np.float32(0)), np.float32(12))
        return out, small / n, hot / n

    @njit(cache=True, fastmath=True)
    def soften(low, j, jj, i, ii, f, g, c):
        return (low[j, i, c] * (1 - f) + low[j, ii, c] * f) * (1 - g) + (low[jj, i, c] * (1 - f) + low[jj, ii, c] * f) * g

    @njit(cache=True, fastmath=True)
    def table(values, x, scale):
        t = np.sqrt(np.float32(x)) * np.float32(scale)
        p = int(t)
        return values[p] + (values[p + 1] - values[p]) * (t - np.float32(p))

    @njit(cache=True, fastmath=True)
    def edge(v, soft):
        return v + np.float32(0.55) * min(max(v - soft, np.float32(-0.09)), np.float32(0.09))

    @njit(cache=True, fastmath=True)
    def print_pass(a, low, k, dim, keep, film, screen, colour, soft):
        """Add the scattered light, darken the corners, then the film curve and the screen curve."""
        h, w = a.shape[:2]
        sh, sw = low.shape[:2]
        out = np.empty((h, w, 3), np.float32)
        for y in range(h):
            v = min(max((y + 0.5) / k - 0.5, 0.0), sh - 1.0)
            j = min(int(v), max(sh - 2, 0))
            g = np.float32(v - j)
            jj = min(j + 1, sh - 1)
            for x in range(w):
                u = min(max((x + 0.5) / k - 0.5, 0.0), sw - 1.0)
                i = min(int(u), max(sw - 2, 0))
                f = np.float32(u - i)
                ii = min(i + 1, sw - 1)
                m = dim[y, x]
                r = (soften(low, j, jj, i, ii, f, g, 0) + a[y, x, 0] * keep) * m
                e = (soften(low, j, jj, i, ii, f, g, 1) + a[y, x, 1] * keep) * m
                b = (soften(low, j, jj, i, ii, f, g, 2) + a[y, x, 2] * keep) * m
                l = np.float32(0.2126) * r + np.float32(0.7152) * e + np.float32(0.0722) * b
                q = colour
                if l > 1.1:
                    q = colour * (1 - np.float32(0.75) * min(np.log2(l / 1.1) / 5, 1.0) ** 1.2)
                r, e, b = max(l + (r - l) * q, 0), max(l + (e - l) * q, 0), max(l + (b - l) * q, 0)
                r, e, b = 0.93 * r + 0.05 * e + 0.02 * b, 0.03 * r + 0.94 * e + 0.03 * b, 0.02 * r + 0.07 * e + 0.91 * b
                r, e, b = table(film, min(r, 143.9), 1000), table(film, min(e, 143.9), 1000), table(film, min(b, 143.9), 1000)
                for c in range(3):
                    s = (r if c == 0 else e if c == 1 else b) * (1 - soft[c, 3]) + soft[c, 0] * r + soft[c, 1] * e + soft[c, 2] * b
                    s = table(screen, min(max(s, 0.0), 0.9999), 4096)
                    s = s - np.float32(0.10) * (1 - s) ** 2
                    out[y, x, c] = np.float32(0.5) * (s + np.sqrt(s * s + np.float32(TOE * TOE)))
        return out

    @njit(cache=True, fastmath=True)
    def across(v, y, g, pad, ring):
        w, n = v.shape[1], len(g) // 2
        for x in range(-n, w + n):
            q = -x if x < 0 else 2 * w - 2 - x if x >= w else x
            for c in range(3):
                pad[x + n, c] = v[y, q, c]
        row = ring[y % (2 * n + 1)]
        row[:] = 0
        for i in range(2 * n + 1):
            for x in range(w):
                for c in range(3):
                    row[x, c] += g[i] * pad[x + i, c]

    @njit(cache=True, fastmath=True)
    def finish_pass(v, g, noise, oy, ox, flip, turn, amount):
        """The edge a camera puts on fine detail, then grain, then 8 bits."""
        h, w = v.shape[:2]
        n = len(g) // 2
        out = np.empty((h, w, 3), np.uint8)
        ring = np.empty((2 * n + 1, w, 3), np.float32)
        line, pad = np.empty((w, 3), np.float32), np.empty((w + 2 * n, 3), np.float32)

        for y in range(min(n + 1, h)):
            across(v, y, g, pad, ring)
        for y in range(h):
            if y > 0 and y + n < h:
                across(v, y + n, g, pad, ring)
            line[:] = 0
            for i in range(2 * n + 1):
                q = y + i - n
                q = -q if q < 0 else 2 * h - 2 - q if q >= h else q
                row = ring[q % (2 * n + 1)]
                for x in range(w):
                    for c in range(3):
                        line[x, c] += g[i] * row[x, c]
            sy = oy + (h - 1 - y if flip else y)
            for x in range(w):
                sx = ox + (w - 1 - x if turn else x)
                r, e, b = edge(v[y, x, 0], line[x, 0]), edge(v[y, x, 1], line[x, 1]), edge(v[y, x, 2], line[x, 2])
                l = min(max(np.float32(0.2126) * r + np.float32(0.7152) * e + np.float32(0.0722) * b, np.float32(0)), np.float32(1))
                k = amount * (np.float32(0.35) + np.float32(1.5) * np.sqrt(l) * (1 - l))
                out[y, x, 0] = int(min(max(r + noise[sy, sx, 0] * k, 0.0), 1.0) * 255 + 0.5)
                out[y, x, 1] = int(min(max(e + noise[sy, sx, 1] * k, 0.0), 1.0) * 255 + 0.5)
                out[y, x, 2] = int(min(max(b + noise[sy, sx, 2] * k, 0.0), 1.0) * 255 + 0.5)
        return out


def quick(a, exposure, warmth, seed, contrast, colour, amount=GRAIN, glare=0.012, bleed=0.006):
    """All the steps of develop() in three passes, for moving pictures."""
    h, w = a.shape[:2]
    at, dim = maps(h, w)
    unit = w / 1920
    k = max(1, round(3 * unit))
    gain = np.float32(2.0 ** exposure) * np.array([1 + 0.06 * warmth, 1.0, 1 - 0.10 * warmth], np.float32)
    a, small, hot = glass_pass(np.ascontiguousarray(a[..., :3], np.float32), at, gain, k)
    wide = 0.5 * blur(small, 9 * unit / k) + 0.3 * blur(small, 40 * unit / k) + 0.2 * blur(small, 160 * unit / k)
    low = wide * glare + blur(hot, 5.5 * unit / k) * np.array([1.0, 0.32, 0.08], np.float32) * bleed * 10
    film, screen = curves(contrast)
    mix = np.array([[0.93, 0.05, 0.02], [0.03, 0.94, 0.03], [0.02, 0.07, 0.91]])
    part = 0.72
    soft = np.concatenate([part * np.linalg.inv(mix), np.full((3, 1), part)], 1).astype(np.float32)
    v = print_pass(a, low.astype(np.float32), k, dim, np.float32(1 - glare), film, screen, np.float32(colour), soft)
    sigma = 0.7 * max(1.0, 0.8 * w / 960)
    n = int(3 * sigma + 1)
    g = np.exp(-0.5 * (np.arange(-n, n + 1) / sigma) ** 2)
    noise, rnd = specks(h, w), np.random.default_rng(seed + 7)
    oy, ox = int(rnd.integers(noise.shape[0] - h)), int(rnd.integers(noise.shape[1] - w))
    return finish_pass(v, (g / g.sum()).astype(np.float32), noise, oy, ox, bool(rnd.integers(2)), bool(rnd.integers(2)), np.float32(amount))


def develop(a, exposure=None, warmth=0.0, seed=0, contrast=1.12, colour=0.95, trim=0.0, **glass):
    """Take a linear picture, top row first, to 8-bit sRGB. With no exposure given, meter the picture itself."""
    a = np.maximum(a[..., :3].astype(np.float32), 0)
    if exposure is None:
        exposure = meter(a, contrast=contrast) + trim
    if njit and not glass:
        return quick(a, exposure, warmth, seed, contrast, colour)
    a = a * 2.0 ** exposure
    if warmth:
        a = a * np.array([1 + 0.06 * warmth, 1.0, 1 - 0.10 * warmth], np.float32)
    v = encode(tone(lens(a, **glass), contrast, colour)).astype(np.float32)
    # Set against 114 photographs of sunlit buildings: deeper blacks, and the edge a camera puts on fine detail.
    v = v - 0.10 * (1 - v) ** 2
    v = 0.5 * (v + np.sqrt(v * v + TOE * TOE))
    unit = v.shape[1] / 960
    v = v + 0.55 * np.clip(v - blur(v, 0.7 * max(1.0, 0.8 * unit)), -0.09, 0.09)
    return (np.clip(grain(v, seed), 0, 1) * 255 + 0.5).astype(np.uint8)
