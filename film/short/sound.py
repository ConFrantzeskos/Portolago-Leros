"""The rooms and the makers of every sound in the film, 48 kHz stereo.

Python 3.10 or later and NumPy. Every sound is made here from numbers: no samples, no recordings.
score.py decides what is heard and when. Levels are the RMS of each sound on its own, before the master.
"""

import tempfile
import time
import wave
import zlib

import numpy as np

FS = 48000
TAU = 2 * np.pi


# Small tools


def seeded(name):
    return np.random.default_rng([668122, zlib.crc32(name.encode())])


def clock(seconds):
    return np.arange(round(seconds * FS)) / FS


def db(x):
    return 10 ** (np.asarray(x) / 20)


def ramp(x):
    v = np.clip(x, 0, 1)
    return v * v * (3 - 2 * v)


def drift(t, pace, rng):
    """A slow random curve about zero, with `pace` turning points a second."""
    x = np.asarray(t) * pace + rng.uniform()
    bank = rng.standard_normal(int(np.max(x)) + 3)
    i = x.astype(int)
    f = ramp(x - i)
    return bank[i] * (1 - f) + bank[i + 1] * f


def quick(n):
    """The next length that the FFT handles fast."""
    best = 2 ** int(np.ceil(np.log2(n)))
    for a in (3, 5, 9, 15):
        m = a * 2 ** max(0, int(np.ceil(np.log2(n / a))))
        if n <= m < best:
            best = m
    return best


def tone(x, points):
    """Reshapes the spectrum. points are (Hz, dB), joined by straight lines over octaves."""
    n = x.shape[-1]
    m = quick(n + FS // 8)
    f = np.log2(np.maximum(np.fft.rfftfreq(m, 1 / FS), 1))
    px, py = np.log2([p[0] for p in points]), [p[1] for p in points]
    g = np.interp(f, px, py)
    # Past either end the last line goes on falling.
    g += np.minimum(0, (f - px[-1]) * (py[-1] - py[-2]) / (px[-1] - px[-2])) * (f > px[-1])
    g += np.minimum(0, (f - px[0]) * (py[1] - py[0]) / (px[1] - px[0])) * (f < px[0])
    g = db(g).astype("f")
    return np.fft.irfft(np.fft.rfft(x, m) * g, m)[..., :n].astype("f")


def lowpass(x, f, order=2):
    n = x.shape[-1]
    m = quick(n + FS // 8)
    h = 1 / np.sqrt(1 + (np.fft.rfftfreq(m, 1 / FS) / f) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(x, m) * h.astype("f"), m)[..., :n].astype("f")


def highpass(x, f, order=2):
    n = x.shape[-1]
    m = quick(n + FS // 4)
    w = (np.fft.rfftfreq(m, 1 / FS) / f) ** order
    return np.fft.irfft(np.fft.rfft(x, m) * (w / np.sqrt(1 + w * w)).astype("f"), m)[..., :n].astype("f")


def fold(x, h, n=None):
    """Convolution, cut to n samples."""
    n = n or x.shape[-1]
    m = quick(x.shape[-1] + h.shape[-1])
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[..., :n].astype("f")


def hump(lf, centre, octaves):
    return np.exp(-0.5 * ((lf - np.log2(centre)) / octaves) ** 2)


def weather(seconds, rng, gain, frame=2048, common=0.45, lag=0.0):
    """Stereo noise whose spectrum moves. gain(t, lf) is the amplitude at time t and log2 frequency lf.
    It may give a pair, left and right; otherwise the right follows the left by `lag` seconds."""
    hop, n = frame // 2, round(seconds * FS)
    k = n // hop + 2
    f = np.fft.rfftfreq(frame, 1 / FS)
    lf = np.log2(np.maximum(f, 10))[None, :]
    window = np.sin(np.pi * (np.arange(frame) + 0.5) / frame).astype("f")
    out = np.zeros((2, k + 1, hop), "f")
    size = np.sqrt(frame / 2)
    for a in range(0, k, 256):
        b = min(k, a + 256)
        t = (np.arange(a, b) * hop / FS)[:, None]
        both = rng.standard_normal((2, b - a, len(f)), dtype="f")
        pair = gain(t, lf)
        pair = pair if isinstance(pair, tuple) else (pair, gain(np.maximum(t - lag, 0), lf) if lag else pair)
        for c in range(2):
            own = rng.standard_normal((2, b - a, len(f)), dtype="f")
            mix = np.sqrt(common) * both + np.sqrt(1 - common) * own
            g = np.broadcast_to(pair[c], (b - a, len(f))).astype("f")
            y = np.fft.irfft((mix[0] + 1j * mix[1]) * g * size, frame).astype("f") * window
            out[c, a:b] += y[:, :hop]
            out[c, a + 1 : b + 1] += y[:, hop:]
    return out.reshape(2, -1)[:, hop // 2 : hop // 2 + n]


def pings(out, when, loud, pitch, ring, pan, rng, rise=0.0, attack=0.0002, rough=0.0):
    """Adds many small damped tones at once, each with its own pitch, ring (time to 1/e) and place."""
    when, loud, pitch, ring, pan, rise = np.broadcast_arrays(when, loud, pitch, ring, pan, rise)
    order = np.argsort(ring, kind="stable")
    n = out.shape[1]
    for a in range(0, len(order), 200):
        i = order[a : a + 200]
        size = int(7 * ring[i].max() * FS) + 16
        t = np.arange(size) / FS
        r = ring[i, None]
        y = np.exp(-t / r) * np.sin(TAU * pitch[i, None] * t * (1 + 0.5 * rise[i, None] * t))
        if rough:
            y += rough * np.exp(-1.6 * t / r) * np.sin(TAU * 1.73 * np.minimum(pitch[i, None], 11000) * t + 1)
        y *= loud[i, None] * -np.expm1(-t / attack)
        at = (np.round(when[i] * FS).astype(int)[:, None] + np.arange(size)).ravel()
        ok = (at >= 0) & (at < n)
        for c, side in enumerate((-1, 1)):
            np.add.at(out[c], at[ok], (y * np.sqrt(0.5 + 0.5 * side * pan[i, None])).ravel()[ok].astype("f"))


def scatter(rng, seconds, rate, most):
    """Random moments whose density follows rate(t), up to `most` a second."""
    t = np.sort(rng.uniform(0, seconds, rng.poisson(most * seconds)))
    return t[rng.uniform(0, most, len(t)) < rate(t)]


def body(rng, modes, seconds=0.5, contact=0.0006, vary=0.06, level=0.25):
    """One knock on a solid thing. modes are (Hz, amplitude, ring). A soft contact hides the high modes.
    Things that are struck in a different place each time also show weaker modes between the main ones."""
    t = clock(seconds)
    y = np.zeros(len(t))
    more = []
    if vary > 0.03:
        more = [
            (f * rng.uniform(0.72, 1.4), a * rng.uniform(0.15, 0.4), r * rng.uniform(0.4, 0.9))
            for f, a, r in modes
            for _ in range(3)
        ]
    for f, a, r in [*modes, *more]:
        f = f * (1 + rng.uniform(-vary, vary))
        x = f * contact
        force = abs(np.cos(np.pi * x) / (1 - 4 * x * x)) if abs(x - 0.5) > 1e-3 else np.pi / 4
        y += a * force * (1 + rng.uniform(-level, level)) * np.exp(-t / (r * rng.uniform(0.85, 1.15))) * np.sin(TAU * f * t)
    return (y * ramp(t / max(contact, 0.0002)) * ramp((seconds - t) / 0.02)).astype("f")


def burst(rng, seconds, low, high, rise, fall):
    """A puff of noise between two pitches."""
    t = clock(seconds)
    y = rng.standard_normal(len(t), dtype="f")
    y = tone(y, [(low / 4, -36), (low, 0), (high, 0), (high * 4, -36)])
    return (y * ramp(t / rise) * np.exp(-np.maximum(t - rise, 0) / fall) * ramp((seconds - t) / 0.01)).astype("f")


class Bed:
    """A stretch of time to place sounds in: what is heard directly, and what is sent to the room."""

    def __init__(self, seconds):
        self.seconds, self.n = seconds, round(seconds * FS)
        self.dry = np.zeros((2, self.n), "f")
        self.send = np.zeros((2, self.n), "f")

    def put(self, when, y, pan=0.0, loud=1.0, room=1.0):
        i = round(when * FS)
        a, b = max(0, -i), min(y.shape[-1], self.n - i)
        if b <= a:
            return
        for c, side in enumerate((-1, 1)):
            part = (y if y.ndim == 1 else y[c])[a:b]
            g = loud * np.sqrt(0.5 + 0.5 * side * np.clip(pan, -1, 1))
            g = g if np.ndim(g) == 0 else g[a:b]
            self.dry[c, i + a : i + b] += g * part
            self.send[c, i + a : i + b] += g * room * part

    def heard(self, room=None, wet=1.0):
        return self.dry if room is None else self.dry + wet * within(self.send, room)


ROOMS = {}


def chamber(name, size, tail, away=3.0, bright=0.55, level=-3.0, flutter=None, seat=(0.37, 0.41, 0.45)):
    """A room without the direct sound: mirror images of the walls first, then a dense tail.
    tail is the time to fall 60 dB; level is the strength of the room beside the direct sound, in dB."""
    if name in ROOMS:
        return ROOMS[name]
    rng = seeded("room " + name)
    n = round(FS * (tail * 1.1 + 0.1))
    size = np.array(size, float)
    ear = size * np.array(seat)
    if size[2] > 2:
        ear[2] = 1.6
    span = np.minimum(size * 0.55, away)
    source = np.clip(ear + span * np.array([0.35, 0.93, 0.05]), 0.25, size - 0.25)
    direct = np.linalg.norm(source - ear)
    volume, surface = np.prod(size), 2 * (size[0] * size[1] + size[1] * size[2] + size[0] * size[2])
    soak = np.clip(0.161 * volume / (surface * tail), 0.01, 0.6)
    turn = np.arange(-4, 5)
    grid = np.array(np.meshgrid(turn, turn, turn, [0, 1], [0, 1], [0, 1], indexing="ij")).reshape(6, -1)
    spot = (1 - 2 * grid[3:]) * source[:, None] + 2 * grid[:3] * size[:, None] - ear[:, None]
    bounce = np.abs(grid[:3] - grid[3:]).sum(0) + np.abs(grid[:3]).sum(0)
    far = np.linalg.norm(spot, axis=0)
    late = (far - direct) / 343
    keep = (bounce > 0) & (late < 0.085)
    early = np.zeros((4, 2, n), "f")
    for d, b, l, x in zip(far[keep], bounce[keep], late[keep], (spot[0] / far)[keep]):
        for c, side in enumerate((-1, 1)):
            at = (l + 0.0003 * (1 - side * x)) * FS
            i, w = int(at), at % 1
            g = direct / d * (1 - soak) ** (b / 2) * np.sqrt(0.5 + 0.42 * side * x)
            g *= rng.choice([1, 1, -1]) * rng.uniform(0.7, 1.1)
            early[min(b, 4) - 1, c, i : i + 2] += g * np.array([1 - w, w])
    h = sum(lowpass(early[k], 9000 / (1 + 0.9 * k), 1) for k in range(4))
    mix = 0.045
    grow = lambda t: ramp((t - 0.012) / (mix * 1.6))

    def decay(t, lf):
        time60 = (
            1.08
            * tail
            * np.interp(lf, np.log2([60, 200, 800, 2500, 8000, 16000]), [1.05, 1.1, 1, 0.5 + bright / 2, bright, bright / 2])
        )
        colour = np.interp(lf, np.log2([40, 120, 1500, 6000, 16000]), [0.3, 1, 1, 0.5, 0.12])
        return colour * grow(t) * 10 ** (-3 * t / time60)

    late_part = weather(n / FS, rng, decay, frame=512, common=0.12)
    late_part *= np.sqrt(16 * np.pi * direct**2 * tail / (0.161 * volume) / np.sum(late_part**2, axis=1, keepdims=True) / 2)
    h = h + late_part
    if flutter:
        gap, keep_on = flutter
        for k in range(1, int(tail * 0.8 / gap)):
            i = int((gap * k + rng.uniform(-0.0012, 0.0012)) * FS)
            m = min(n - i, 90 + 60 * k)
            grain = rng.standard_normal((2, m)) * np.hanning(m) / np.sqrt(m)
            h[:, i : i + m] += 0.8 * keep_on**k * grain
    low = lowpass(h.mean(0), 170) * 1.35  # the bass stays in the middle, so that mono loses nothing
    h = highpass(highpass(h, 170) + low, 45) * ramp((n - np.arange(n)) / (0.1 * n))
    ROOMS[name] = (h * db(level) / np.sqrt(np.mean(np.sum(h.astype("d") ** 2, axis=1)))).astype("f")
    return ROOMS[name]


def within(x, room):
    """x as heard in a room, reflections only."""
    if x.ndim == 1:
        x = np.stack([x, x])
    return fold(np.stack([0.72 * x[0] + 0.28 * x[1], 0.72 * x[1] + 0.28 * x[0]]), room)


def nearby(x, metres=9.0, keep=0.32, side=0.4):
    """Out of doors: one early reflection from the nearest wall."""
    d = int(2 * metres / 343 * FS)
    back = lowpass(x, 3200, 1)
    y = x.copy()
    y[0, d:] += keep * (1 - side) * back[0, :-d]
    y[1, d + 19 :] += keep * (1 + side) * back[1, : -d - 19]
    return y


def distance(x, metres, rng):
    """Far away: the air takes the treble, and the ground and hills blur the edges."""
    y = lowpass(x, max(500, 9000 * (60 / (60 + metres)) ** 1.1), 1)
    n = int(0.35 * FS)
    t = np.arange(n) / FS
    h = rng.standard_normal((2, n)) * np.exp(-t / 0.05) * (0.012 + 0.05 * ramp((t - 0.05) / 0.1)) * min(1, metres / 200)
    return y + fold(y, lowpass(h, 1800, 1))


def active(x):
    """RMS over the 50 ms blocks where the part is really sounding, in dBFS."""
    m = FS // 20
    n = x.shape[-1] // m
    if n < 1:
        return 10 * np.log10(np.mean(x.astype("d") ** 2) + 1e-20)
    p = np.mean(x[..., : n * m].reshape(-1, n, m).astype("d") ** 2, axis=(0, 2))
    p = p[p > np.percentile(p, 95) * 0.01] if p.max() > 0 else p
    return 10 * np.log10(np.mean(p) + 1e-20)


# Instruments


def saw(phase, step):
    """A sawtooth with its corner rounded, so that it does not alias."""
    p = phase % 1
    y = 2 * p - 1
    a, b = p < step, p > 1 - step
    x = p[a] / step[a]
    y[a] -= x + x - x * x - 1
    x = (p[b] - 1) / step[b]
    y[b] -= x * x + x + x + 1
    return y


# Wind, leaves and water


def gusts(seconds, rng, slow=0.14, quick_=0.8, depth=0.5, flap=0.1):
    """How hard the wind blows: about 1, always above 0."""
    t = np.arange(int(seconds * 100) + 200) / 100
    g = np.exp(
        depth
        * (0.9 * drift(t, slow, rng) + 0.28 * drift(t, quick_, rng) + flap * drift(t, 3.1, rng) + 0.6 * flap * drift(t, 7.3, rng))
    )
    return lambda s: np.interp(s, t, g / np.mean(g))


def wind(seconds, rng, tonal=0.5, depth=0.45):
    """Wind on stone: a low rush, and edges that nearly find a pitch."""
    u = gusts(seconds, rng, 0.16, 0.7, depth)
    slip = gusts(seconds, rng, 0.3, 1.1, 0.2)

    def gain(t, lf):
        v = u(t)
        g = v**1.4 * hump(lf, 210, 1.0) + 0.5 * v**2 * hump(lf, 480 * v**0.5, 0.55) + 0.07 * v**2.4 * hump(lf, 2300, 1.2)
        g = g + tonal * np.maximum(v - 0.75, 0) * hump(lf, 610 * v**0.35 * slip(t), 0.045)
        g = g + 0.6 * tonal * np.maximum(v - 0.9, 0) * hump(lf, 935 * v**0.3 * slip(t) ** 0.7, 0.035)
        return g * ramp((lf - 5.6) / 1.4)

    return weather(seconds, rng, gain, frame=4096, common=0.3, lag=0.22)


def eucalyptus(seconds, rng, near=1.0, depth=0.55):
    """Long dry leaves that hang and knock: noise, and thousands of clicks that follow the gusts.
    Two trees, one to each side, do not catch the wind together."""
    u = gusts(seconds, rng, 0.22, 1.0, depth, 0.28)
    w = gusts(seconds, rng, 0.31, 1.3, 0.45 * depth, 0.28)
    trees = lambda t: (u(t), u(np.maximum(t - 0.4, 0)) * w(t))

    def gain(t, lf):
        return tuple(
            0.50 * v * hump(lf, 1500, 0.9)
            + 0.42 * v**1.7 * hump(lf, 3300 * v**0.2, 0.7)
            + 0.2 * v**1.2 * hump(lf, 420, 0.8)
            + 0.08 * v**2 * hump(lf, 7000, 0.5)
            for v in trees(t)
        )

    out = weather(seconds, rng, gain, frame=1024, common=0.15)
    most = 2400 * near
    for side in (0, 1):
        when = scatter(rng, seconds, lambda t: np.minimum(most, 230 * near * trees(t)[side] ** 2.6), most)
        n = len(when)
        loud = np.minimum(rng.pareto(2.4, n) * 0.4 + 0.1, 2.4) * trees(when)[side] ** 0.6 * (0.35 + 0.6 * near)
        pitch = np.exp(rng.normal(np.log(2900), 0.42, n))
        pan = (2 * side - 1) * rng.uniform(-0.1, 0.95, n)
        pings(out, when, loud, pitch, rng.uniform(0.0004, 0.0013, n), pan, rng, rough=0.6)
    return out


def grass(seconds, rng):
    u = gusts(seconds, rng, 0.3, 1.3, 0.5)
    out = weather(
        seconds, rng, lambda t, lf: u(t) ** 1.5 * hump(lf, 4200, 0.7) + 0.35 * u(t) * hump(lf, 900, 1.0), common=0.25, lag=0.1
    )
    when = scatter(rng, seconds, lambda t: np.minimum(900, 160 * u(t) ** 2.5), 900)
    n = len(when)
    pings(
        out,
        when,
        0.35 * np.minimum(rng.pareto(3, n) * 0.4, 1.5),
        rng.uniform(3000, 8000, n),
        0.0005,
        rng.uniform(-0.9, 0.9, n),
        rng,
        rough=0.7,
    )
    return out


def pines(seconds, rng, depth=0.6):
    """Smoother than leaves: a sigh that rises in pitch as the wind does."""
    u = gusts(seconds, rng, 0.13, 0.4, depth)

    def gain(t, lf):
        v = u(t)
        g = v**1.6 * hump(lf, 820 * v**0.4, 0.55) + 0.45 * v**1.8 * hump(lf, 1650 * v**0.3, 0.45)
        return g + 0.25 * v * hump(lf, 330, 0.7) + 0.04 * v**2 * hump(lf, 4200, 0.8)

    return weather(seconds, rng, gain, frame=4096, common=0.25, lag=0.35)


def bubbles(out, when, loud, rng, low=500, high=3800, pan=None):
    """Air caught in water. Each bubble rings at the pitch of its size, and small ones ring higher and shorter."""
    n = len(when)
    pitch = np.exp(rng.uniform(np.log(low), np.log(high), n))
    size = 3.0 / pitch  # metres
    ring = 1 / (0.13 / size + 0.0072 * size**-1.5) * rng.uniform(0.8, 2.2, n)
    rise = rng.uniform(0, 0.10, n) ** 1.5 * 3 / ring
    pan = rng.uniform(-0.8, 0.8, n) if pan is None else pan
    pings(out, when, loud * (low / pitch) ** 0.55, pitch, ring, pan, rng, rise=np.minimum(rise, 40), attack=0.0007)


def surf(seconds, rng, near=1.0, lap=0.35, gap=(3.0, 6.0)):
    """The bay against a stone quay. Each wave runs along the wall as a string of small splashes that fall in
    pitch, over a low thump, and leaves foam, drips and moving water behind it."""
    splash, waves, t = [], [], rng.uniform(0.15, 1.2)
    while t < seconds + 1:
        size, long = np.exp(rng.normal(0, 0.38)), rng.uniform(0.9, 1.6)
        waves.append((t, size, long, rng.uniform(-0.5, 0.5)))
        first, last = np.sort(rng.uniform(-0.9, 0.9, 2))[:: rng.choice([-1, 1])]
        top, s = rng.uniform(1700, 3000), 0.0
        while s < 1.25 * long:
            u = s / long
            strength = size * ramp((u + 0.05) / 0.36) * np.exp(-1.9 * max(u - 0.2, 0)) * np.exp(rng.normal(0, 0.42))
            centre = max(top * (500 / top) ** (s / 1.2) * np.exp(rng.normal(0, 0.22)), 330)
            pan = np.clip(first + (last - first) * u + rng.normal(0, 0.15), -0.95, 0.95)
            splash.append((t + s, strength, centre, rng.uniform(0.6, 1.0), rng.uniform(0.03, 0.11), rng.uniform(0.09, 0.30), pan))
            s += rng.gamma(2.2, 0.045)
        t += rng.uniform(*gap) if rng.uniform() < 0.85 else gap[1] + rng.uniform(0, 1.2)
        if rng.uniform() < 0.4:  # a small one between
            at = t - rng.uniform(0.8, 1.8)
            for _ in range(rng.integers(2, 5)):
                splash.append(
                    (at, 0.35 * size * rng.uniform(0.4, 1), rng.uniform(500, 1300), 0.8, 0.06, 0.16, rng.uniform(-0.9, 0.9))
                )
                at += rng.gamma(2, 0.07)
    small = gusts(seconds, rng, 1.3, 2.9, 0.55)
    other = gusts(seconds, rng, 1.1, 2.6, 0.55)
    sway = gusts(seconds, rng, 0.2, 0.7, 0.3)
    start = np.array([x[0] for x in splash])

    def gain(t, lf):
        tilt = 2 ** (-0.38 * (lf - 9))  # water is duller than plain noise
        rest = (0.10 * sway(t) * hump(lf, 230, 0.9)) ** 2 + (0.022 * near * hump(lf, 2400, 1.0)) ** 2
        sides = [rest + (lap * 0.28 * m(t) * hump(lf, 560 * m(t) ** 0.3, 0.55)) ** 2 for m in (small, other)]
        for i in np.flatnonzero((start < t[-1, 0] + 0.1) & (start > t[0, 0] - 3)):
            at, strength, centre, wide, rise, fall, pan = splash[i]
            s = t - at
            shape = np.exp(-np.maximum(s - rise, 0) / fall) * ramp(s / rise)
            p = (0.8 * strength * shape * hump(lf, centre, wide)) ** 2 + (0.25 * strength * hump(lf, 400, 0.6)) ** 2 * ramp(
                s / 0.3
            ) * np.exp(-np.maximum(s, 0) / 0.5)
            sides[0] = sides[0] + (0.5 - 0.5 * pan) * p
            sides[1] = sides[1] + (0.5 + 0.5 * pan) * p
        return tuple(np.sqrt(x) * tilt for x in sides)

    out = weather(seconds, rng, gain, frame=1024, common=0.2)
    bed = Bed(seconds)
    bed.dry = out
    for at, size, long, pan in waves:
        for _ in range(rng.integers(1, 4)):
            when = at + rng.uniform(0, 0.45 * long)
            thump = burst(rng, 0.6, 60, 120, rng.uniform(0.03, 0.07), rng.uniform(0.07, 0.14))
            bed.put(
                when,
                thump / np.std(thump),
                pan + rng.uniform(-0.3, 0.3),
                0.13 * size**1.2 * (0.5 + 0.5 * near) * rng.uniform(0.3, 1),
            )
            slap = burst(rng, 0.25, 180, 700, rng.uniform(0.008, 0.02), rng.uniform(0.02, 0.05))
            bed.put(
                when + rng.uniform(0, 0.03),
                slap / np.std(slap),
                pan + rng.uniform(-0.3, 0.3),
                0.05 * size**1.3 * near * rng.uniform(0.2, 1),
            )
        k = rng.poisson(110 * near * size)
        when = at + 0.05 + rng.gamma(1.8, 0.34 * long, k)
        bubbles(out, when, 0.42 * near * size * rng.pareto(3, k).clip(0, 2), rng, 420, 4200)
        k = rng.poisson(520 * near * size)  # foam, which goes out bubble by bubble
        when = at + 0.12 + rng.gamma(1.5, 0.45 * long, k)
        pings(
            out,
            when,
            0.06 * near * rng.pareto(2.6, k).clip(0, 1.4),
            rng.uniform(1900, 6200, k),
            0.0008,
            rng.uniform(-0.9, 0.9, k),
            rng,
            attack=0.0004,
            rough=0.4,
        )
        k = rng.poisson(5 * near)
        when = at + rng.uniform(0.9, 3.4, k)
        bubbles(out, when, 0.9 * near * rng.uniform(0.12, 0.7, k), rng, 700, 2300)
        pings(out, when - 0.006, 0.07 * near, rng.uniform(2400, 5200, k), 0.0013, rng.uniform(-0.7, 0.7, k), rng, attack=0.0006)
    # Water in the joints of the wall.
    when = scatter(rng, seconds, lambda t: np.minimum(60, 9 * small(t) ** 2.2), 60)
    bubbles(out, when, 0.36 * lap * rng.pareto(3, len(when)).clip(0, 2), rng, 380, 1700)
    return out


def slipway(seconds, rng):
    """Water moving about under a concrete ramp."""
    out = surf(seconds, rng, near=0.5, lap=1.1, gap=(2.2, 4.4))
    when = scatter(rng, seconds, lambda t: 7 + 0 * t, 7)
    bubbles(out, when, rng.uniform(0.2, 0.7, len(when)), rng, 260, 900)
    return out + 0.5 * within(out, chamber("slip", (5, 9, 2.2), 0.7, away=3, bright=0.4, level=-3))


# Birds


def cry(rng, high, metres, speed, closest, bearing):
    """One scream of a swift: a buzz that falls, broken about a hundred times a second, heard in passing."""
    seconds = rng.uniform(0.4, 0.9)
    t = clock(seconds)
    s = t / seconds
    along = metres + speed * t
    away = np.hypot(along, closest)
    shift = 1 / (1 + speed * along / away / 343)
    beat = np.cumsum(rng.uniform(88, 116) * (1 + 0.05 * drift(t, 7, rng)) * (1 - 0.10 * s)) / FS
    i, w = beat.astype(int), beat % 1
    each = rng.normal(0, 1, (3, i[-1] + 2))
    top, foot = high * rng.uniform(6600, 7200), high * rng.uniform(4300, 4900)
    fall = np.clip((s - 0.05) / 0.95, 0, 1) ** rng.uniform(0.9, 2.4)
    centre = top - rng.uniform(0.5, 1.05) * (top - foot) * (0.75 * fall + 0.25 * ramp(s)) - 1500 * (1 - ramp(t / 0.05))
    centre = centre + 110 * each[0][i] + rng.uniform(900, 1500) * (0.45 - w) + 60 * drift(t, 420, rng)
    phase = TAU * np.cumsum(centre * shift) / FS
    y = np.sin(phase) + 0.08 * np.sin(phase / 2 + 0.4) + 0.04 * np.sin(1.5 * phase + 1)
    pulse = 0.12 + ramp(w / 0.16) * ramp((0.93 - w) / 0.4) * (1 + 0.22 * each[1][i])
    pulse *= 1 + 0.2 * drift(t, 900, rng)
    shape = ramp(t / 0.05) * ramp((seconds - t) / rng.uniform(0.08, 0.2)) * (0.75 + 0.25 * np.sin(np.pi * s))
    y = y * pulse * shape * closest / away
    y = tone(y.astype("f"), [(1500, -14), (3000, 0), (5000, -0.02 * away.min()), (9000, -4 - 0.1 * away.min())])
    return y, bearing * along / away


def swifts(seconds, rng, passes, room=None, wet=1.0, close=22.0):
    """Screaming parties. passes are (time of nearest approach, birds, direction)."""
    bed = Bed(seconds)
    for middle, birds, bearing in passes:
        speed = rng.uniform(11, 16)
        for _ in range(birds):
            high, lead, side = rng.uniform(0.9, 1.1), rng.normal(0, 0.35), close * rng.uniform(0.8, 1.7)
            t = middle + lead + rng.uniform(-1.9, -0.9)
            for _ in range(rng.integers(2, 5)):
                y, pan = cry(rng, high, (t - middle - lead) * speed, speed, side, bearing)
                bed.put(t, y, 0.85 * pan, rng.uniform(0.6, 1.0))
                t += len(y) / FS + rng.gamma(2, 0.16)
    x = bed.heard(room, wet)
    if room is None:
        x = nearby(x, 14, 0.25, rng.uniform(-0.5, 0.5))
        x = distance(x, 6 * close, rng) if close > 40 else x
    return x


# Things and people


def tick(rng, tock=False, near=0.0):
    """One beat of the tower clock: two impacts 12 ms apart."""
    s = 0.95 if tock else 1.0
    modes = [(310 * s, 1.0, 0.020), (740 * s, 0.62, 0.015), (1900 * s, 0.30 + 0.2 * near, 0.010), (165 * s, 0.35, 0.024)]
    y = np.zeros(round(0.4 * FS), "f")
    for at, g in ((0, 1.0), (0.012 * rng.uniform(0.95, 1.05), rng.uniform(0.62, 0.8))):
        k = body(rng, modes, 0.3, 0.0004, 0.012, 0.12)
        i = round(at * FS)
        y[i : i + len(k)] += g * k
        c = burst(rng, 0.05, 500, 3500, 0.0008, 0.004)
        y[i : i + len(c)] += 0.12 * g * c
    return y


def halyard(rng, taps, scale=1.0):
    """A wire against a steel mast, two or three times."""
    y = np.zeros(round(3.0 * FS), "f")
    t, g = 0.0, 1.0
    f = np.array([820, 2260, 4430]) * scale
    for _ in range(taps):
        modes = [(f[0], 1.0, 0.075), (f[0] * 1.006, 0.5, 0.09), (f[1], 0.55, 0.055), (f[2], 0.22, 0.03), (f[0] * 0.36, 0.3, 0.03)]
        k = body(rng, modes, 0.6, rng.uniform(0.00012, 0.0003), 0.0012, 0.35)
        i = round(t * FS)
        y[i : i + len(k)] += g * k
        c = burst(rng, 0.02, 2500, 7000, 0.0004, 0.0015)
        y[i : i + len(c)] += 0.12 * g * c
        t += rng.uniform(0.17, 0.62)
        g = rng.uniform(0.35, 1.0)
    return y


def halyards(seconds, rng, groups, scale=1.0, pan=0.3, metres=9.0):
    bed = Bed(seconds)
    for when, taps, loud in groups:
        bed.put(when, halyard(rng, taps, scale * rng.uniform(0.998, 1.002)), pan + rng.uniform(-0.08, 0.08), loud)
    return nearby(bed.dry, metres, 0.3, -np.sign(pan) * 0.5)


def footstep(rng, floor="tile", weight=1.0):
    """Heel, then sole. No two are alike."""
    y = np.zeros(round(0.42 * FS), "f")
    low = 180 / weight**0.3
    if floor == "stone":
        modes, bright, grit = [(low * 0.8, 1.0, 0.016), (low * 1.9, 0.4, 0.010)], 0.35, 0.5
    else:
        modes, bright, grit = (
            [(low, 1.0, 0.017), (low * 1.75, 0.45, 0.012), (low * 5.2, 0.16, 0.007), (low * 9.1, 0.07, 0.004)],
            1.0,
            0.3,
        )
    k = body(rng, modes, 0.2, 0.0011, 0.14, 0.35)
    y[: len(k)] += weight * k
    c = burst(rng, 0.03, 1300, 4200, 0.0009, rng.uniform(0.0018, 0.0035))
    y[: len(c)] += 0.20 * bright * rng.uniform(0.6, 1.3) * c
    i = round(rng.uniform(0.075, 0.125) * FS)
    s = burst(rng, 0.16, 350, 2300, rng.uniform(0.010, 0.022), rng.uniform(0.018, 0.035))
    y[i : i + len(s)] += 0.085 * rng.uniform(0.6, 1.4) * s
    k = body(rng, [(low * 1.35, 0.35, 0.013), (low * 3.4, 0.12, 0.006)], 0.12, 0.0016, 0.15, 0.4)
    y[i : i + len(k)] += k * rng.uniform(0.5, 1.1) * weight
    if rng.uniform() < grit:
        i = round(rng.uniform(0.02, 0.2) * FS)
        s = burst(rng, 0.09, 1500, 5000, 0.02, 0.018)
        y[i : i + len(s)] += 0.035 * s
    return y


def walk(bed, rng, start, end, pan=(0.0, 0.0), pace=96, floor="tile", weight=1.0, loud=1.0, near=(1.0, 1.0)):
    """Footsteps from start to end, going from one side to the other."""
    t, k = start, 0
    while t <= end:
        s = (t - start) / max(end - start, 0.1)
        g = loud * rng.uniform(0.74, 1.1) * (1.0 if k % 2 else 0.9) * (near[0] + (near[1] - near[0]) * s)
        if t + 60 / pace > end:
            g *= 0.6  # the last step only closes the stride
        bed.put(
            t,
            footstep(rng, floor, weight * (1.05 if k % 2 else 0.97)),
            pan[0] + (pan[1] - pan[0]) * s + (0.04 if k % 2 else -0.04),
            g,
        )
        t += 60 / pace * (1 + rng.normal(0, 0.022)) + (0.008 if k % 2 else -0.008)
        k += 1


def running(seconds, rng, runs, room):
    """Children's feet, light and quick. No voices. runs are (start, end, pan from, pan to, pace, near, far)."""
    bed = Bed(seconds)
    for start, end, a, b, pace, near, far in runs:
        t, k, high = start, 0, rng.uniform(1.15, 1.6)
        while t < end:
            s = (t - start) / (end - start)
            y = body(
                rng, [(230 * high, 1.0, 0.012), (520 * high, 0.45, 0.008), (1250 * high, 0.2, 0.005)], 0.12, 0.0012, 0.16, 0.4
            )
            c = burst(rng, 0.07, 700, 3600, 0.003, rng.uniform(0.007, 0.016))
            y[: len(c)] += 0.17 * rng.uniform(0.5, 1.4) * c
            g = near + (far - near) * s
            bed.put(t, y, a + (b - a) * s, g * rng.uniform(0.6, 1.1), 1 / max(g, 0.3) ** 0.5)
            t += 60 / pace * (1 + rng.normal(0, 0.05)) + (0.012 if k % 2 else -0.012)
            k += 1
        if rng.uniform() < 0.7:  # a sandal skids
            bed.put(t, burst(rng, 0.2, 900, 3800, 0.03, 0.04), b, 0.10 * far)
    return bed.heard(room, 0.8)


def shutter(rng, opens=True):
    """A wooden shutter on an upper floor: bolt, hinge, and the wall."""
    bed = Bed(2.6)
    leaf = [(205, 1.0, 0.022), (338, 0.8, 0.018), (560, 0.5, 0.012), (905, 0.35, 0.009), (1480, 0.2, 0.006)]
    iron = [(1720, 0.8, 0.018), (2950, 0.6, 0.014), (4700, 0.3, 0.009)]
    if opens:
        bed.put(0.0, body(rng, iron, 0.2, 0.0002), 0, 0.30)
        bed.put(0.11, body(rng, iron + leaf[2:], 0.2, 0.0003), 0, 0.35)
        # The hinge sticks and slips.
        t = clock(0.62)
        rate = np.cumsum(38 + 34 * np.sin(np.pi * t / 0.62) + 5 * drift(t, 9, rng)) / FS
        edge = np.flatnonzero(np.diff(np.floor(rate)))
        m = len(edge)
        for f, r in ((690, 0.004), (1130, 0.003), (1810, 0.002)):
            pings(bed.dry, 0.28 + edge / FS, 0.045 * rng.uniform(0.3, 1, m), f * rng.uniform(0.97, 1.03, m), r, 0, rng)
        bed.put(1.02, body(rng, leaf, 0.4, 0.0012), 0, 1.0)
        bed.put(1.17, body(rng, leaf, 0.4, 0.0016), 0, 0.42)
        bed.put(1.29, body(rng, leaf[1:] + iron[:1], 0.3, 0.0012), 0, 0.16)
    else:
        bed.put(0.0, body(rng, leaf, 0.4, 0.0011), -0.05, 0.55)
        bed.put(0.21, body(rng, leaf, 0.4, 0.0009), 0.05, 1.0)
        bed.put(0.245, body(rng, leaf[1:], 0.3, 0.0013), 0, 0.4)
        bed.put(0.62, body(rng, iron, 0.2, 0.0002), 0, 0.22)
        bed.put(0.74, body(rng, iron + leaf[3:], 0.2, 0.0003), 0, 0.3)
    return bed.dry


def door(rng, weight=1.0):
    bed = Bed(1.2)
    leaf = [(74, 1.0, 0.045), (121, 0.9, 0.04), (172, 0.6, 0.03), (263, 0.4, 0.022), (410, 0.22, 0.014), (790, 0.1, 0.008)]
    leaf = [(f / weight**0.4, a, r) for f, a, r in leaf]
    bed.put(0.0, body(rng, leaf, 0.6, 0.0022, 0.08), 0, weight)
    bed.put(0.0, burst(rng, 0.2, 90, 420, 0.004, 0.03), 0, 0.16 * weight)
    for at, g in ((-0.012, 0.10), (0.031, 0.17)):
        bed.put(0.02 + at, body(rng, [(1350, 1, 0.007), (2380, 0.8, 0.006), (3700, 0.4, 0.004)], 0.1, 0.0003, 0.12), 0, g)
    return bed.dry


def building(seconds, rng):
    """A hammer and a saw on the far side of the town."""
    bed = Bed(seconds)
    t = rng.uniform(0.3, 0.8)
    while t < seconds - 0.6:
        if rng.uniform() < 0.68:
            gap, near, side = rng.uniform(0.40, 0.56), rng.uniform(0.7, 1.1), rng.choice([-0.55, -0.4, 0.15])
            for _ in range(rng.integers(4, 9)):
                y = body(
                    rng, [(345, 1, 0.014), (540, 0.9, 0.012), (830, 0.8, 0.009), (1900, 0.5, 0.006)], 0.2, 0.0005, 0.045, 0.6
                )
                bed.put(t, body(rng, [(110, 0.6, 0.02)], 0.2, vary=0.15) + y, side, rng.uniform(0.6, 1.1) * near)
                t += gap * (1 + rng.normal(0, 0.06))
        else:
            side = rng.uniform(-0.3, 0.3)
            for k in range(rng.integers(5, 10)):
                push = k % 2 == 0
                d = rng.uniform(0.26, 0.34) if push else rng.uniform(0.20, 0.27)
                y = burst(rng, d + 0.05, 420 if push else 560, 1500, 0.07, d * 0.6)
                bed.put(t, y * (1 + 0.5 * np.sign(np.sin(TAU * 61 * clock(d + 0.05)))), side, 0.075 if push else 0.05)
                t += d + rng.uniform(0.02, 0.05)
        t += rng.uniform(0.9, 2.6)
    x = bed.dry
    for late, g in ((0.29, 0.3), (0.51, 0.17)):
        i = int(late * FS)
        x[:, i:] += g * x[::-1, :-i].copy()
    return lowpass(distance(x, 300, rng), 900, 2)


def rate_walk(seconds, rng, rate, wobble, pace=1.2):
    """The moments of a wheel that turns `rate` times a second, not quite evenly."""
    t = clock(seconds)
    turns = np.cumsum(rate * (1 + wobble * drift(t, pace, rng))) / FS
    return np.flatnonzero(np.diff(np.floor(turns))) / FS, turns


def projector(seconds, rng):
    """Claw, shutter and motor of a 35 mm machine."""
    out = np.zeros((2, round(seconds * FS)), "f")
    when, turns = rate_walk(seconds, rng, 24, 0.006)
    k = len(when)
    when = when + rng.normal(0, 0.0006, k)
    slow = 1 + 0.18 * drift(when, 1.7, rng)
    for f, a, r, late in (
        (640, 0.8, 0.0035, 0),
        (1420, 1, 0.0026, 0),
        (2650, 0.8, 0.0018, 0.0004),
        (4900, 0.4, 0.0012, 0.0004),
        (980, 0.5, 0.003, 0.0135),
        (2100, 0.45, 0.002, 0.0138),
    ):
        pings(out, when + late, a * slow * rng.uniform(0.6, 1.1, k), f * rng.uniform(0.94, 1.06, k), r, 0.05, rng, rough=0.5)
    t = clock(seconds)
    flap = 0.5 + 0.5 * np.sin(TAU * 2 * turns + 0.6)
    whirr = weather(seconds, rng, lambda t, lf: hump(lf, 900, 1.0) + 0.5 * hump(lf, 4200, 0.6), frame=1024, common=0.6)
    out += 0.30 * whirr * (0.45 + flap**2 * 0.8) * (1 + 0.12 * drift(t, 6, rng))
    hum = np.cumsum(100 * (1 + 0.004 * drift(t, 0.7, rng))) / FS
    for h, a in ((1, 0.05), (2, 0.034), (3, 0.02), (4.13, 0.016), (6.2, 0.01)):
        out += (a * (1 + 0.2 * drift(t, 2, rng)) * np.sin(TAU * hum * h + h)).astype("f")
    return out


def ball(rng):
    """Two billiard balls: one touches the other, and both roll away."""
    y = np.zeros(round(2.2 * FS), "f")
    t = clock(2.2)
    roll = lowpass(rng.standard_normal(len(t), dtype="f"), 260, 2) - lowpass(rng.standard_normal(len(t), dtype="f"), 70, 2)
    hit = round(0.75 * FS)
    y += (
        0.05
        * roll
        / np.std(roll)
        * (ramp(t / 0.3) * ramp((0.75 - t) / 0.02) + 0.45 * ramp((t - 0.76) / 0.05) * np.exp(-np.maximum(t - 0.76, 0) / 0.5))
    )
    k = body(rng, [(2650, 1.0, 0.0011), (4300, 0.9, 0.0009), (7100, 0.5, 0.0007), (1350, 0.5, 0.0016)], 0.05, 0.00022, 0.02)
    y[hit : hit + len(k)] += 1.6 * k
    k = body(rng, [(140, 0.35, 0.02), (290, 0.18, 0.014)], 0.15, 0.002)
    y[hit : hit + len(k)] += 0.35 * k
    k = body(rng, [(96, 1, 0.035), (170, 0.5, 0.02)], 0.3, 0.006)
    i = hit + round(0.86 * FS)
    y[i : i + len(k)] += 0.35 * k  # a cushion
    return y


def roof_tile(rng):
    """A clay tile set down on a tiled floor."""
    bed = Bed(1.2)
    clay = [(870, 0.9, 0.020), (1430, 1.0, 0.017), (2310, 0.8, 0.012), (3650, 0.45, 0.007), (310, 0.6, 0.012)]
    bed.put(0.0, body(rng, clay, 0.3, 0.0004, 0.01), 0, 1.0)
    bed.put(0.064, body(rng, clay, 0.3, 0.0006, 0.01), 0, 0.55)
    bed.put(0.10, burst(rng, 0.3, 900, 3600, 0.05, 0.05), 0, 0.06)
    for at, g in ((0.31, 0.16), (0.36, 0.09), (0.395, 0.05)):
        bed.put(at, body(rng, clay, 0.2, 0.0006, 0.012), 0, g)
    return bed.dry


def boots(seconds, rng, pace=112):
    """Forty pairs of boots on gravel, in step, behind two walls."""
    beats = np.arange(0.15, seconds, 60 / pace)
    beats = beats + rng.normal(0, 0.006, len(beats))
    out = np.zeros((2, round(seconds * FS)), "f")
    who = rng.normal(0, 0.011, 40)
    for k, b in enumerate(beats):
        when = b + np.clip(who + rng.normal(0, 0.006, 40), -0.02, 0.02) + 0.02
        pan = rng.uniform(-0.45, 0.45, 40)
        for f, a, r in ((95, 1.0, 0.026), (165, 0.7, 0.018), (290, 0.4, 0.012), (520, 0.3, 0.008)):
            pings(
                out,
                when,
                a * rng.uniform(0.3, 1.1, 40) * (1.06 if k % 2 else 0.94),
                f * rng.uniform(0.8, 1.25, 40),
                r,
                pan,
                rng,
                attack=0.002,
            )
        when = b + rng.gamma(2, 0.026, 260)
        pings(
            out,
            when,
            0.34 * rng.uniform(0.1, 1, 260),
            rng.uniform(350, 1900, 260),
            0.003,
            rng.uniform(-0.6, 0.6, 260),
            rng,
            rough=1.0,
        )
    return out


def pigeon(rng):
    """One bird leaves a ledge."""
    bed = Bed(2.6)
    t, k = 0.05, 0
    while t < 1.9:
        y = burst(rng, 0.11, 450, 3000, 0.018, 0.022)
        bed.put(t, y, -0.1 + 0.25 * t, 0.5 * np.exp(-t / 0.9))
        if k < 5:
            bed.put(t + 0.012, burst(rng, 0.03, 900, 4200, 0.0006, 0.003), -0.1 + 0.25 * t, 0.55 * np.exp(-t / 0.5))
        t += rng.uniform(0.098, 0.122) + 0.012 * t
        k += 1
    return bed.dry


def sawing(seconds, rng, last):
    """A handsaw going through a plank, by the reviewer: one moving blade, whose last cutting stroke ends `last` seconds in."""
    bed = Bed(seconds)
    end, cutting = last, True
    while end > 0.32:
        d = rng.uniform(0.31, 0.40) if cutting else rng.uniform(0.24, 0.31)
        start = max(0.0, end - d)
        x = clock(end - start)
        speed = np.sin(np.pi * x / (end - start)).clip(0, 1) ** 0.65
        rate = rng.uniform(112, 136) if cutting else rng.uniform(145, 165)
        rough = rng.standard_normal(len(x), dtype="f")
        # A tooth catches in the cut. Only the wood keeps ringing on the return.
        teeth = (0.5 + 0.5 * np.sin(np.cumsum(speed * rate) * TAU / FS)) ** 3
        blade = tone(rough, [(110, -35), (400, -9), (1150, 0), (3100, -1), (7900, -25)])
        plank = tone(rough, [(90, -40), (240, -6), (325, 4), (415, -8), (620, -5), (940, -34)])
        y = (blade * (0.16 + 1.4 * teeth) + 0.55 * plank) * speed ** (1.05 if cutting else 1.6)
        bed.put(start, y.astype("f"), 0.25, 0.11 if cutting else 0.054)
        end = start - rng.uniform(0.008, 0.026)
        cutting = not cutting
    return bed.dry


# The film

CUES = []


def cue(name, stem, start, end, make, level, edge=(0.03, 0.03)):
    """level is one figure in dBFS, or points (film second, dBFS) for a part that changes.

    Times come from the cut. When shots change places a cue can end before it starts, or its level can run backwards: say so here."""
    if not 0 <= start < end:
        raise ValueError(f"{name}: starts at {start:.2f} s and ends at {end:.2f} s")
    if isinstance(level, list) and any(b[0] <= a[0] for a, b in zip(level, level[1:])):
        raise ValueError(f"{name}: its level runs backwards, at {[round(p[0], 2) for p in level]} s")
    CUES.append((name, stem, start, end, make, level, edge))


def market_ring():
    return chamber("market ring", (15, 15, 9), 1.6, away=5, bright=0.6, level=-3, flutter=(0.047, 0.74))


def court():
    return chamber("court", (17, 19, 8), 0.9, away=6, bright=0.6, level=-7, flutter=(0.052, 0.6))


def passage():
    return chamber("passage", (1.6, 8, 3.2), 1.2, away=2.5, bright=0.5, level=-1)


STEMS = ("nature", "effects")


PIECE = 480 * 1000  # samples worked on at a time


def pieces(n):
    return ((i, min(i + PIECE, n)) for i in range(0, n, PIECE))


def hold_back(peaks, top):
    """The gain that turns the few highest peaks down, smoothly and ahead of time, without bending the wave.
    peaks is the sound itself, or its highest value in every 480 samples and its length."""
    m = 480
    if isinstance(peaks, tuple):
        blocks, n = peaks
    else:
        n = peaks.shape[1]
        peak = np.abs(peaks).max(0)
        blocks = np.pad(peak, (0, -n % m)).reshape(-1, m).max(1)
    if blocks.max() <= top:
        return np.float32(1)
    wide = np.pad(blocks, 2, mode="edge")
    wide = np.max([wide[k : k + len(blocks)] for k in range(5)], axis=0)
    g = np.minimum(1, top / np.maximum(wide, 1e-9))
    g = np.convolve(np.pad(g, 1, mode="edge"), [0.25, 0.5, 0.25], "valid")
    return np.interp(np.arange(n), (np.arange(len(g)) + 0.5) * m, g).astype("f")


def settle(x, name, start, level, edge):
    """Takes out what lies below hearing, brings the part to its level, and closes its ends."""
    n = x.shape[-1]
    if name == "bell":  # the master sets it by its peak
        x = x / np.max(np.abs(x))
    else:
        x = highpass(x, 28 if name == "drone in E" else 38, 3)
        x = x * db(-active(x))
        t = start + np.arange(n) / FS
        x = x * db(np.interp(t, *zip(*level)) if isinstance(level, list) else level).astype("f")
        usual = max(p[1] for p in level) if isinstance(level, list) else level
        x = x * hold_back(x, db(min(-12.5, usual + 19)))  # nothing comes near the bell
    s = np.arange(n) / FS
    return (x * ramp(s / max(edge[0], 1e-6)) * ramp((n / FS - s) / max(edge[1], 1e-6))).astype("f")


def render(length, low=0.0, high=1e9, report=print):
    """Every cue that touches the seconds from low to high, each made by itself and laid in its place."""
    n = round(length * FS)
    store = tempfile.TemporaryFile()  # on disk, so that a long film does not need gigabytes of memory
    store.truncate(len(STEMS) * 2 * n * 4)
    whole = np.memmap(store, "f4", "r+", shape=(len(STEMS), 2, n))
    stems = dict(zip(STEMS, whole))
    for name, stem, start, end, make, level, edge in CUES:
        if end <= low or start >= high:
            continue
        began = time.time()
        x = make(seeded(name))
        size = min(round((end - start) * FS), x.shape[1])
        x = settle(x[:, :size], name, start, level, edge)
        i = round(start * FS)
        size = min(size, n - i)
        stems[stem][:, i : i + size] += x[:, :size]
        report(f"{int(start // 60)}:{start % 60:05.2f}  {name:34s} {active(x):6.1f} dBFS  ({time.time() - began:.1f} s)", flush=True)
    return stems


def save(path, x, seed=1):
    """24-bit, with triangular dither except where there is nothing at all."""
    rng = np.random.default_rng(seed)
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 3, FS, x.shape[1], "NONE", "not compressed"))
        for i in range(0, x.shape[1], FS):
            a = x[:, i : i + FS].T.astype("d")
            noise = (rng.random(a.shape) - rng.random(a.shape)) * (a != 0)
            data = np.rint(a * (2**23 - 1) + noise).clip(-(2**23), 2**23 - 1).astype("<i4", order="C")
            f.writeframes(data.view("u1").reshape(-1, 4)[:, :3].tobytes())


def loudness(x):
    """RMS and peak in dBFS."""
    total = sum(np.sum(x[:, i:j].astype("d") ** 2) for i, j in pieces(x.shape[1]))
    peak = max(np.max(np.abs(x[:, i:j])) for i, j in pieces(x.shape[1]))
    return 10 * np.log10(total / x.size + 1e-24), 20 * np.log10(peak + 1e-12)
