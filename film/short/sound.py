"""Pleasant and Smiling: the whole soundtrack, 5:54, 48 kHz, 24-bit stereo.

    python sound.py out.wav            the film without a spoken voice
    python sound.py out.wav --stems    also out-music.wav, out-nature.wav and out-effects.wav, which add up to it
    python sound.py out.wav --part 50 70    only the cues that touch those seconds, for tuning

Python 3.10 or later and NumPy. Every sound is made here from numbers: no samples, no fonts, no recordings.
The cue sheet is sound.md. Levels there are the RMS of each part on its own, before the master.
"""

import sys
import time
import wave
import zlib

import numpy as np

FS = 48000
LENGTH = 354.0
TAU = 2 * np.pi
PROMISE = [("A4", 0.0, 1.5), ("D5", 1.5, 0.5), ("C5", 2.0, 2.0), ("G4", 4.0, 3.0)]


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


def hertz(note):
    if not isinstance(note, str):
        return float(note)
    step = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[note[0]]
    n = (int(note[-1]) + 1) * 12 + step + note.count("#") - note.count("b")
    return 440 * 2 ** ((n - 69) / 12)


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


def felt(rng, note, loud=1.0, hold=2.0):
    """A felt piano, after `struck` in score.py: half the hammer noise, a 20 ms attack, and an aftersound."""
    f = hertz(note) * rng.uniform(0.99935, 1.00065)
    sustain = (220 / f) ** 0.37
    t = clock(hold + 0.9)
    y = np.zeros(len(t))
    where = rng.uniform(0.135, 0.185)
    stretch = (0.000065 + 0.000044 * (f / 500) ** 1.5) * rng.uniform(0.8, 1.1)
    for h in range(1, 19):
        if f * h > 9000:
            break
        g = np.sin(np.pi * where * h) / np.sin(np.pi * where) * h**-2.0 * rng.uniform(0.8, 1.05)
        g *= np.exp(-((f * (h - 1) / (3300 + 1500 * min(loud, 1.2))) ** 1.5)) * -np.expm1(-((h * f / 100) ** 2))
        rate = 0.8 / sustain + (h - 1) ** 1.2 * 0.6
        tune = f * h * np.sqrt(1 + stretch * h * h)
        start = rng.uniform(-0.28, 0.28)
        beat = rng.uniform(0.09, 0.27) * h * (f / 350) ** 0.55 if h < 7 else 0
        s = 0.70 * np.sin(TAU * tune * t + start)
        s += 0.19 * np.sin(TAU * (tune + beat) * t + start + 0.18) + 0.11 * np.sin(TAU * (tune - 0.79 * beat) * t + start - 0.09)
        y += g * s * (0.7 * np.exp(-rate * t) + 0.3 * np.exp(-0.34 * rate * t))
    # The hammer and the board behind it.
    m = 9600
    ti = t[:m]
    knock = lowpass(rng.standard_normal(m, dtype="f"), 420, 1) * 0.055
    for reson in (92, 148, 192, 237, 409, 552, 620, 718):
        knock = knock + rng.uniform(0.008, 0.02) * np.sin(TAU * reson * ti + rng.uniform(0, TAU))
    y[:m] += knock * np.exp(-ti * 40) * ramp(ti / 0.004)
    # The damper coming down.
    i = int((hold + 0.03) * FS)
    hush = lowpass(rng.standard_normal(7200, dtype="f"), 500, 1) * np.hanning(7200) * 0.008
    y *= ramp(t / 0.02) * ramp((hold + 0.9 - t) / 0.9)
    y[i : i + 7200] += hush[: len(y) - i]
    return (y * loud * rng.uniform(0.95, 1.05)).astype("f")


def piano(seconds, notes, rng, room=None, wet=1.0):
    """notes are (time, name, loudness, hold). The low notes lie to the left, as for the player."""
    bed = Bed(seconds)
    for when, note, loud, hold in notes:
        side = np.clip((np.log2(hertz(note) / 260)) * 0.22 + rng.uniform(-0.05, 0.05), -0.5, 0.5)
        bed.put(when, felt(rng, note, loud, hold), side)
    halo = np.stack([fold(x, open_strings()[c]) for c, x in enumerate(bed.dry)])
    halo *= np.std(bed.dry) / np.std(halo) * db(-19)
    bed.dry += halo
    bed.send += halo
    return bed.heard(hall() if room is None else room, wet)


def open_strings():
    """The other strings of the piano, which answer when the pedal is down."""
    if "strings" not in ROOMS:
        rng = seeded("open strings")
        t = clock(5.0)
        h = np.zeros((2, len(t)), "f")
        for k in range(33, 86):
            f = 440 * 2 ** ((k - 69) / 12)
            for part, g in ((1, 1.0), (2, 0.5), (3, 0.25)):
                y = np.exp(-t * (0.9 + 0.0016 * f * part)) * np.sin(
                    TAU * f * part * rng.uniform(0.9994, 1.0006) * t + rng.uniform(0, TAU)
                )
                side = np.clip((k - 60) * 0.02, -0.5, 0.5)
                h += (g * np.sqrt(0.5 + 0.5 * side * np.array([[-1], [1]])) * y).astype("f")
        ROOMS["strings"] = h * ramp(t / 0.03).astype("f") * ramp((5 - t) / 0.5).astype("f")
    return ROOMS["strings"]


def hall():
    return chamber("hall", (16, 24, 9), 2.3, away=6, bright=0.5, level=-12)


def tall_hall():
    return chamber("tall hall", (18, 34, 13), 3.5, away=8, bright=0.5, level=-8)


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


def wood(kind):
    """The box of a string instrument, as a short ring."""
    if "wood " + kind not in ROOMS:
        rng = seeded("wood " + kind)
        t = clock(0.09)
        low = {"cello": 1.0, "viola": 1.9, "violin": 2.7}[kind]
        y = np.zeros(len(t))
        for f, a in [(98, 1.0), (175, 1.1), (220, 0.8), (310, 0.7), (440, 0.7), (640, 0.5), (900, 0.35)]:
            y += a * np.exp(-t * f * low * 0.13) * np.sin(TAU * f * low * t + rng.uniform(0, 0.6))
        for f in rng.uniform(300, 4200, 34):
            y += (
                rng.uniform(0.1, 0.4)
                * np.exp(-t * (60 + f * 0.07))
                * np.sin(TAU * f * t + rng.uniform(0, TAU))
                * (500 / f) ** 0.3
            )
        y = y / np.sqrt(np.sum(y**2)) * 0.75
        y[0] += 0.65
        ROOMS["wood " + kind] = (y * ramp((0.09 - t) / 0.02)).astype("f")
    return ROOMS["wood " + kind]


def bows(bed, rng, note, start, end, loud=1.0, seat=0.0, rise=2.0, fall=2.0):
    """Several players on one line, each with a bow, a hand and a pitch of their own."""
    f = hertz(note)
    kind = "cello" if f < 170 else ("viola" if f < 300 else "violin")
    players, spread = (3, 2.5) if f < 130 else ((4, 3) if f < 200 else (5, 5))
    total = end - start
    left, right = np.zeros(round((total + 0.5) * FS)), np.zeros(round((total + 0.5) * FS))
    for k in range(players):
        a = abs(rng.normal(0, 0.14)) if k else 0
        t = clock(total - a + rng.uniform(-0.15, 0.3) * (fall > 0.7))
        sec = len(t) / FS
        cents = rng.uniform(-spread, spread) + 2.2 * drift(t, 0.6, rng) + 1.1 * drift(t, 6, rng)
        shake = ramp((t - rng.uniform(0.6, 1.8)) / 1.5) * (0.7 + 0.35 * drift(t, 0.5, rng))
        speed = np.cumsum(rng.uniform(4.3, 5.7) * (1 + 0.06 * drift(t, 1.5, rng))) / FS
        cents = cents + rng.uniform(4, 9) * shake * np.sin(TAU * speed + rng.uniform(0, TAU))
        step = f * 2 ** (cents / 1200) / FS
        y = saw(np.cumsum(step) + rng.uniform(), step)
        breath = lowpass(rng.standard_normal(len(t), dtype="f"), 3000, 1) - lowpass(
            rng.standard_normal(len(t), dtype="f"), 700, 1
        )
        y = y + 0.05 * breath * (0.6 + 0.4 * y * y)
        press = 1 + 0.07 * drift(t, 5, rng) + 0.10 * drift(t, 0.8, rng)
        press *= ramp(t / (rise * rng.uniform(0.85, 1.1))) * ramp((sec - t) / (fall * rng.uniform(0.85, 1.05)))
        y = y * press / np.sqrt(players)
        i = round(a * FS)
        side = np.clip(seat + 0.55 * (k / max(players - 1, 1) - 0.5) + rng.uniform(-0.05, 0.05), -0.9, 0.9)
        m = min(len(y), len(left) - i)
        left[i : i + m] += np.sqrt(0.5 - 0.5 * side) * y[:m]
        right[i : i + m] += np.sqrt(0.5 + 0.5 * side) * y[:m]
    x = fold(np.stack([left, right]).astype("f"), wood(kind))
    # Bowed far from the bridge: little treble.
    x = tone(x, [(25, -30), (55, -3), (90, 0), (420, 0), (900, -5), (1800, -15), (3600, -30), (8000, -54)])
    bed.put(start, x * np.sqrt(2), 0, loud * (180 / f) ** 0.12)


def strings(seconds, lines, rng, room=None, wet=1.7):
    """lines are (note, start, end, loudness) and, if wanted, (rise, fall)."""
    bed = Bed(seconds)
    order = sorted({hertz(x[0]) for x in lines})
    for note, start, end, loud, *edge in lines:
        rise, fall = edge or (2.0, 2.0)
        place = order.index(hertz(note)) / max(1, len(order) - 1)
        seat = 0.42 - 0.84 * place if len(order) > 1 else 0.0
        bows(bed, rng, note, start, end, loud, seat, rise, fall)
    return bed.heard(hall() if room is None else room, wet)


def metal(seconds, notes, rng, room=None):
    """A bar of metal drawn with a bow. notes are (note, start, end, rise, pan)."""
    bed = Bed(seconds)
    for note, start, end, rise, pan in notes:
        t = clock(end - start + 2.5)
        bow = ramp(t / rise) * np.exp(-np.maximum(t - (end - start), 0) / 0.55)
        y = np.zeros(len(t))
        for ratio, g in ((1, 1.0), (2.76, 0.30), (5.40, 0.13), (8.93, 0.045)):
            f = hertz(note) * ratio
            own = (0.68 + 0.46 * drift(t, rng.uniform(0.2, 0.7), rng)) * (1 + 0.07 * drift(t, 23, rng))
            own = np.clip(own, 0.12, 2) * bow ** (1 + 0.35 * np.log2(ratio))
            split = rng.uniform(0.15, 0.45)
            s = np.sin(TAU * f * t + rng.uniform(0, TAU)) + 0.4 * np.sin(TAU * (f + split) * t + rng.uniform(0, TAU))
            hair = lowpass(rng.standard_normal((2, len(t)), dtype="f"), 14 + f * 0.012, 2)
            hair /= np.std(hair)
            s = s + 0.05 * (hair[0] * np.sin(TAU * f * t) + hair[1] * np.cos(TAU * f * t))
            y += g * own * s
        rosin = burst(rng, len(t) / FS, 900, 3800, 0.01, 1e9)
        y += 0.02 * rosin / np.std(rosin) * bow * (0.7 + 0.3 * drift(t, 4, rng))
        bed.put(start, (y * ramp((t[-1] - t) / 0.4)).astype("f"), pan)
    return bed.heard(tall_hall() if room is None else room, 1.1)


def drone(seconds, notes, rng):
    """Two low notes and their octaves, each a little out with itself, and some air."""
    t = clock(seconds)
    out = np.zeros((2, len(t)))
    for note, g in notes:
        for octave, w in ((1, 1.0), (2, 0.42), (3, 0.10), (4, 0.05)):
            f = hertz(note) * octave
            for sign, part in ((-1, 0.72), (1, 0.28)):
                y = np.sin(TAU * (f + sign * rng.uniform(0.05, 0.15)) * t + rng.uniform(0, 0.8))
                lean = 0.1 * octave * drift(t, 0.09, rng)
                swell = part * g * w * (1 + 0.14 * drift(t, 0.13, rng))
                out += y * swell * np.stack([1 - lean, 1 + lean])
    air = weather(seconds, rng, lambda t, lf: hump(lf, 150, 0.8), common=0.4)
    return (out + air / np.std(air) * np.std(out) * db(-24)).astype("f")


BELL = [  # Hz, loudness, seconds to fall 60 dB, split in Hz
    (220, 0.80, 14, 0.4), (440, 0.64, 9, 0), (528, 0.70, 8, 0.7), (660, 0.26, 5, 0),
    (880, 0.80, 5, 0), (1330, 0.42, 3, 0), (1790, 0.26, 2, 0), (2400, 0.16, 1.2, 0),
]  # fmt: skip


def bell(seconds, rng):
    """The bell of St Nicholas. It is heard once."""
    t = clock(seconds)

    def cast(t, start):
        out = np.zeros((2, len(t)))
        for k, (f, g, fall, split) in enumerate(BELL):
            for c in range(2):
                a = start[k] + 0.2 * c * np.sin(3.7 * k)
                s = np.sin(TAU * (f - split / 2) * t + a)
                if split:
                    s = 0.66 * s + 0.34 * np.sin(TAU * (f + split / 2) * t + a + 0.5)
                out[c] += g * (1 + 0.10 * (1 if (c + k) % 2 else -1)) * 10 ** (-3 * t / fall) * s
        return out

    # Of many ways the partials could start, take the one with the fullest sound for its peak.
    tries = rng.uniform(0, TAU, (120, len(BELL)))
    out = cast(t, min(tries, key=lambda a: np.max(np.abs(cast(t[:12000], a)))))
    out *= ramp(t / 0.0025)
    clap = tone(rng.standard_normal(4800, dtype="f"), [(500, -40), (2000, 0), (5000, 0), (12000, -30)])
    m = np.arange(4800) / FS
    out[:, :4800] += 0.55 * clap * ramp(m / 0.0006) * np.exp(-np.maximum(m - 0.004, 0) / 0.0022)
    # The church wall and the houses round the square.
    n = int(1.4 * FS)
    ti = np.arange(n) / FS
    h = lowpass(rng.standard_normal((2, n), dtype="f"), 1300, 2) * np.exp(-ti / 0.17) * ramp((ti - 0.03) / 0.12)
    h *= 0.055 / np.sqrt(np.sum(h**2, axis=1, keepdims=True))
    return (out + fold(out, h)).astype("f") * ramp((seconds - t) / 1.0)


def reed(seconds, notes, rng, room=None):
    """Something like a mouth organ, played softly. notes are (note, start, end, loudness)."""
    n = round(seconds * FS)
    y, hiss = np.zeros(n), np.zeros(n)
    for note, start, end, loud in notes:
        t = clock(end - start)
        sec = len(t) / FS
        breath = ramp(t / rng.uniform(0.09, 0.14)) * ramp((sec - t) / rng.uniform(0.16, 0.24))
        breath *= 0.86 + 0.14 * np.sin(np.pi * t / sec) + 0.05 * drift(t, 5, rng)
        waver = 1 + 0.06 * np.sin(TAU * np.cumsum(4.4 + 0.3 * drift(t, 1, rng)) / FS) * ramp((t - 0.45) / 0.5)
        bend = -25 * np.exp(-t / 0.028) - 5 * (1 - breath) + 1.5 * drift(t, 3, rng)
        s = np.zeros(len(t))
        for cents, side in ((-1.5, 0.30), (1.5, 0.27)):
            step = hertz(note) * 2 ** ((bend + cents) / 1200) / FS
            p = np.cumsum(step) + rng.uniform()
            s += saw(p, step) - saw(p + side, step)
        i = round(start * FS)
        m = min(len(t), n - i)
        dull = lowpass(s, 1100, 1)
        s = dull + (s - dull) * breath**1.5 * 0.8
        y[i : i + m] += (loud * breath * waver * s)[:m]
        hiss[i : i + m] += (loud * np.sqrt(breath))[:m]
    y = tone(y.astype("f"), [(60, -40), (170, -8), (300, 0), (900, 0), (1700, 2), (2500, -5), (5000, -24), (10000, -48)])
    air = tone(rng.standard_normal(n, dtype="f"), [(200, -30), (900, 0), (3000, 0), (9000, -18)]) * lowpass(hiss, 12, 1)
    y += air / np.std(air) * np.std(y) * db(-26)
    bed = Bed(seconds)
    bed.put(0, y, 0.12)
    return bed.heard(chamber("store", (14, 40, 7), 1.9, away=5, bright=0.45, level=-7) if room is None else room, 1.0)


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


def movement(seconds, rng):
    """The works behind the dial: a chain, a train of wheels, a slow arm."""
    out = weather(seconds, rng, lambda t, lf: 0.02 * hump(lf, 700, 0.6) + 0.012 * hump(lf, 2600, 0.5), common=0.5)
    when = np.sort(rng.uniform(0, seconds, int(26 * seconds)))
    n = len(when)
    pings(
        out,
        when,
        0.05 * rng.pareto(2.5, n).clip(0, 2.5),
        rng.uniform(1800, 5200, n),
        rng.uniform(0.002, 0.008, n),
        rng.uniform(-0.3, 0.4, n),
        rng,
    )
    return out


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


def roller(rng, size=1.0):
    """A steel shutter going up: slats that speed up and then slow, over a rumble, and a stop."""
    seconds = rng.uniform(0.85, 1.2)
    k = int(rng.integers(25, 41))
    s = np.linspace(0, 1, k)
    when = 0.05 + seconds * (0.5 - np.arcsin(1 - 2 * s) / np.pi) + rng.normal(0, 0.005, k)
    bed = Bed(seconds + 1.0)
    base = rng.uniform(0.88, 1.14) * size
    hit = rng.uniform(0.25, 1.0, k) * (0.45 + 0.55 * np.sin(np.pi * s))
    for f, a, r in [
        (290, 0.8, 0.011),
        (520, 1.0, 0.009),
        (930, 0.9, 0.007),
        (1650, 0.8, 0.005),
        (2900, 0.6, 0.003),
        (4700, 0.3, 0.002),
    ]:
        for late, part in ((0.0, 1.0), (rng.uniform(0.006, 0.011), 0.5)):
            pitch = f * base * np.exp(rng.normal(0, 0.09, k))
            pings(
                bed.dry,
                when + late + rng.uniform(0, 0.002, k),
                a * part * hit * rng.uniform(0.5, 1.1, k),
                pitch,
                r * rng.uniform(0.6, 1.3, k),
                0.0,
                rng,
                rough=0.4,
            )
    t = clock(seconds + 1.0)
    speed = np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** 0.7
    low = tone(rng.standard_normal(len(t), dtype="f"), [(40, -20), (90, 0), (220, 0), (700, -18), (1400, -36)])
    bed.put(0, low / np.std(low) * speed * (1 + 0.5 * drift(t, 24, rng)), 0, 0.16)
    stop = body(
        rng,
        [(96, 1.4, 0.05), (187, 0.9, 0.04), (455 * base, 0.7, 0.035), (980 * base, 0.45, 0.025), (1930 * base, 0.25, 0.015)],
        0.5,
        0.0009,
    )
    bed.put(seconds, stop, 0, 1.3)
    return bed.dry, seconds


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


def engine(seconds, rng):
    """A ship's engine idling in the bay, and the window that hums with it."""
    when, _ = rate_walk(seconds, rng, 5, 0.012, 0.8)
    k = len(when)
    out = np.zeros((2, round(seconds * FS)), "f")
    each = np.array([1.0, 0.82, 0.93, 0.74, 0.88, 0.8])[np.arange(k) % 6] * rng.uniform(0.88, 1.08, k)
    for f, a, r in ((45, 1.0, 0.085), (90, 0.75, 0.06), (134, 0.34, 0.045), (181, 0.22, 0.035), (268, 0.12, 0.022)):
        pings(out, when, a * each, f * rng.uniform(0.985, 1.015, k), r, -0.15, rng, attack=0.008)
    pulse = gusts(seconds, rng, 0.25, 0.9, 0.2)
    at = np.zeros(round(seconds * FS))
    at[(when * FS).astype(int)] = each
    n = round(0.2 * FS)
    env = fold(at, ramp(np.arange(n) / FS / 0.02) * np.exp(-np.arange(n) / FS / 0.05))
    out += 0.45 * weather(seconds, rng, lambda t, lf: pulse(t) * hump(lf, 170, 0.8), frame=2048, common=0.7) * (0.12 + env)
    t = clock(seconds)
    pane = np.zeros(len(t))
    for f, a in ((163.4, 1.0), (245.9, 0.5), (326.3, 0.35), (411.7, 0.2)):
        pane += a * np.sin(TAU * f * t + rng.uniform(0, TAU)) * (0.6 + 0.4 * drift(t, 0.6, rng))
    out += (0.045 * pane * (0.35 + env) * np.array([[0.7], [1.0]])).astype("f")
    late = scatter(rng, seconds, lambda s: 14 * np.interp(s, t[::480], np.maximum(env[::480], 0)) ** 1.5, 20)
    pings(out, late, 0.05 * rng.uniform(0.2, 1, len(late)), rng.uniform(1100, 2100, len(late)), 0.004, 0.35, rng)
    return lowpass(out, 520, 1)


def generator(seconds, rng):
    """A diesel set on the far shore."""
    t = clock(seconds)
    turn = np.cumsum(25 * (1 + 0.003 * drift(t, 0.6, rng))) / FS
    y = sum(
        a * (1 + 0.25 * drift(t, 1.3, rng)) * np.sin(TAU * h * turn + h * h)
        for h, a in ((2, 0.5), (4, 1.0), (6, 0.45), (8, 0.5), (10, 0.2), (12, 0.25), (16, 0.12))
    )
    y = y * (1 + 0.25 * np.sin(TAU * turn))
    haze = gusts(seconds, rng, 0.35, 1.0, 0.3)
    n = weather(seconds, rng, lambda s, lf: hump(lf, 260, 0.7), common=0.8)
    return np.stack([0.45 * y, y]).astype("f") * haze(t).astype("f") + 0.5 * n * np.array([[0.45], [1.0]], "f")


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


VOWELS = {
    "a": (690, 1180, 2550),
    "e": (480, 1720, 2480),
    "i": (310, 2150, 2850),
    "o": (460, 860, 2480),
    "u": (340, 760, 2350),
    "n": (250, 1100, 2300),
}


def sung(seconds, rng, line, loud=1.0):
    """One singing voice. line is (time, Hz, vowel, strength); a strength of 0 is a breath."""
    t = clock(seconds)
    slow = t[::96]
    when = np.array([x[0] for x in line] + [seconds + 1])
    at = np.clip(np.searchsorted(when, slow, side="right") - 1, 0, len(line) - 1)
    pitch = np.log2(np.array([x[1] for x in line]))[at]
    force = np.array([x[3] for x in line], float)[at]
    forms = np.array([VOWELS[x[2]] for x in line], float)[at].T

    def smooth(x, ms):
        m = int(ms / 2) | 1
        w = np.hanning(m + 2)[1:-1]
        return np.convolve(np.pad(x, m // 2, mode="edge"), w / w.sum(), "valid")

    since = slow - when[at]
    lasts = (when[1:] - when[:-1])[at]
    for k, x in enumerate(line):  # a light touch of the throat between syllables
        if k and x[2] != line[k - 1][2]:
            force = force * (1 - 0.72 * np.exp(-(((slow - x[0]) / 0.032) ** 2)))
            near = np.exp(-(((slow - x[0]) / 0.045) ** 2))
            forms = forms * (1 - near) + np.array(VOWELS["n"])[:, None] * near
    pitch = smooth(pitch, 95) + (0.35 * drift(slow, 9, rng) + 0.7 * drift(slow, 1.5, rng)) * 12 / 1200
    depth = ramp((since - 0.28) / 0.5) * ramp((lasts - 0.45) / 0.3)
    pitch = pitch + smooth(depth, 120) * 26 / 1200 * np.sin(TAU * np.cumsum(5.1 + 0.3 * drift(slow, 1, rng)) * 0.002)
    force = smooth(force, 70) * (1 + 0.09 * drift(slow, 4, rng))
    forms = np.array([smooth(f, 80) for f in forms])
    f0 = 2 ** np.interp(t, slow, pitch)
    phase = TAU * np.cumsum(f0 * (1 + 0.004 * drift(t, 160, rng))) / FS
    slowf = 2**pitch
    y = np.zeros(len(t))
    for h in range(1, 26):
        f = h * slowf
        g = sum(a / np.sqrt(1 + ((f - forms[i]) / b) ** 2) for i, (a, b) in enumerate(((1.0, 55), (0.5, 70), (0.28, 95))))
        g = (g + 0.05) * h**-0.75 * np.where(f < 3600, 1, 0) * (0.4 + 0.6 * force) ** (0.12 * h)
        y += np.interp(t, slow, g * force) * np.sin(h * phase + 0.35 * h * h)
    y *= 1 + 0.08 * drift(t, 110, rng)
    breath = tone(rng.standard_normal(len(t), dtype="f"), [(300, -20), (900, 0), (2600, 0), (6000, -20)])
    y += 0.02 * breath * np.interp(t, slow, 0.3 + force)
    return (loud * y).astype("f")


# The first mode on D, with its own steps: 10, 8, 12, 12 parts of the 72 in an octave.
MODE = {k: 146.83 * 2 ** (v / 72) for k, v in {"C": -12, "D": 0, "E": 10, "F": 18, "G": 30, "A": 42}.items()}


def wireless(seconds, rng, sings, found):
    """A wireless in the next room. It is tuned, finds a station, and a liturgy comes through."""
    t = clock(seconds)
    chant = [
        ("D", 0.62, "e", 0.7), ("D", 0.41, "u", 0.7), ("E", 0.47, "o", 0.8), ("F", 0.36, "i", 0.9), ("G", 0.33, "i", 0.95), ("F", 0.58, "i", 0.85),
        ("E", 0.52, "e", 0.8), ("D", 1.24, "e", 0.75), ("D", 0.42, "e", 0.0), ("F", 0.44, "a", 0.85), ("G", 0.49, "i", 0.9), ("A", 1.13, "o", 1.0),
        ("G", 0.29, "o", 0.9), ("A", 0.31, "o", 0.95), ("G", 0.66, "e", 0.9), ("F", 0.51, "u", 0.8), ("E", 0.42, "u", 0.8), ("F", 0.38, "a", 0.85),
        ("E", 0.61, "a", 0.75), ("D", 1.31, "i", 0.7), ("D", 0.39, "i", 0.0), ("C", 0.47, "o", 0.75), ("D", 0.52, "a", 0.8), ("E", 1.4, "a", 0.85),
    ]  # fmt: skip
    line, at = [(0, MODE["D"], "e", 0.0)], sings
    for step, long, vowel, force in chant:
        line.append((at, MODE[step], vowel, force))
        at += long
    voice = sung(seconds, rng, line)
    held = np.zeros(len(t), "f")
    for k in range(3):  # the held note
        a = sings - 2 + 0.1 * k  # already sounding when the station is found
        low = MODE["D"] * 2 ** (rng.uniform(-5, 5) / 1200)
        held += sung(
            seconds, rng, [(0, low, "u", 0.0), (a, low, "e" if k else "o", 0.6), (a + rng.uniform(6.6, 8), low, "o", 0.55)], 0.21
        )
    church = chamber("church", (11, 18, 9), 2.6, away=5, bright=0.4, level=-3)
    x = voice + held
    x = x + within(x, church).mean(0)
    x = x / np.sqrt(np.mean(x[int((sings + 0.5) * FS) : int((sings + 9) * FS)] ** 2))
    # Before the station is found: hiss, whistles that slide through zero, and other people's speech.
    away = np.interp(t, [0, 1.2, 2.1, 3.2, 3.9, 4.9, found, seconds], [1, 0.85, 1, 0.6, 0.9, 0.5, 0.0, 0.0])
    static = tone(rng.standard_normal(len(t), dtype="f"), [(150, -20), (600, 0), (2500, 0), (6000, -30)])
    static *= (1 + 0.35 * drift(t, 3, rng)) * (0.10 + 1.5 * away)
    crack = np.zeros((2, len(t)), "f")
    when = scatter(rng, seconds, lambda s: 3 + 16 * np.interp(s, t[::480], away[::480]), 20)
    pings(crack, when, rng.pareto(2.2, len(when)).clip(0, 3) * 0.4, rng.uniform(500, 2200, len(when)), 0.0012, 0, rng, rough=1)
    knob = np.interp(
        t,
        [0, 0.5, 1.5, 2.4, 3.1, 3.6, 4.6, found - 0.15, found + 0.35, seconds],
        [2.9, 2.3, 0.4, -1.5, -2.6, 1.9, 1.1, 0.25, 0.0, 0.0],
    )
    beat = 1000 * knob + 25 * drift(t, 2, rng) * away
    whistle = (
        np.sin(TAU * np.cumsum(beat) / FS) * np.exp(-((beat / 1900) ** 2)) * np.minimum(1, np.abs(beat) / 90) * ramp(away * 6)
    )
    talk = sung(
        seconds,
        rng,
        [
            (0.1 + 0.19 * k, 118 * 2 ** rng.uniform(-0.15, 0.25), "aeiou"[rng.integers(5)], rng.uniform(0, 1) ** 0.5)
            for k in range(20)
        ],
    )
    talk *= np.exp(-(((beat + 700) / 420) ** 2)) * ramp((3.4 - t) / 0.3)
    fade = 1 + 0.16 * drift(t, 0.5, rng) + 0.08 * drift(t, 2.3, rng)
    tuned = ramp((t - found + 0.5) / 0.7)
    y = 0.5 * static + 0.9 * crack[0] + 0.55 * whistle + 1.6 * talk + 1.15 * x * tuned * fade
    y = np.tanh(0.8 * y)
    y = tone(y.astype("f"), [(70, -40), (300, -3), (480, 0), (900, 0), (3000, -3), (6000, -40)])
    hum = sum(a * np.sin(TAU * 100 * h * t + h) for h, a in ((1, 0.045), (2, 0.02), (3, 0.012)))
    y = (y + hum) * ramp(t / 0.03)
    bed = Bed(seconds)
    bed.put(0, y.astype("f"), 0.18)
    x = bed.heard(chamber("next room", (4, 5, 3.2), 0.7, away=2, bright=0.5, level=0))
    return lowpass(x, 600, 2)


def siren(seconds, rng):
    t = clock(seconds)
    f = 180 * (480 / 180) ** (t / 6) * (1 + 0.002 * drift(t, 4, rng))
    step = f / FS
    y = 0.6 * saw(np.cumsum(step), step) + 0.4 * saw(np.cumsum(step * 1.0043) + 0.3, step)
    y = lowpass(y, 1200, 2) * ramp((t + 0.05) / 1.3) ** 1.4
    x = np.stack([0.8 * y, y]).astype("f")
    return tone(distance(x, 400, rng), [(100, 0), (700, 0), (1400, -12), (5000, -40)])


# The film

CUES = []


def cue(name, stem, start, end, make, level, edge=(0.03, 0.03)):
    """level is one figure in dBFS, or points (film second, dBFS) for a part that changes."""
    CUES.append((name, stem, start, end, make, level, edge))


def notes(start, items):
    return [(t - start, n, g, h) for t, n, g, h in items]


def score_music():
    def play(name, start, end, items, level, room=None, wet=1.0, after=None, edge=(0.01, 0.4)):
        def make(rng):
            loose = [(t - start + rng.normal(0, 0.009), n, g, h) for t, n, g, h in items]
            x = piano(end - start, loose, rng, room() if room else None, wet)
            return after(x) if after else x

        cue(name, "music", start, end, make, level, edge)

    def draw(name, start, end, lines, level, edge=(0.01, 0.05)):
        cue(
            name,
            "music",
            start,
            end,
            lambda rng: strings(end - start, [(n, a - start, b - start, *r) for n, a, b, *r in lines], rng),
            level,
            edge,
        )

    # 0:21 to 0:52. D without a third.
    play("first notes", 21.9, 32, [(22, "D3", 0.95, 5.5), (24, "A4", 0.8, 5.0)], -30)
    cue(
        "drone in D",
        "music",
        21,
        57,
        lambda rng: drone(36, [("D2", 1.0), ("A2", 0.62)], rng),
        [(21, -80), (23, -56), (27, -42), (51, -42), (57, -70)],
        (1.5, 2.0),
    )
    play(
        "one to a bar",
        29.9,
        53.9,
        [(30, "A3", 0.9, 3.6), (34, "C4", 0.8, 3.6), (38, "B3", 0.85, 3.6), (42, "D4", 0.85, 3.7), (46, "E4", 0.8, 4.6)],
        -34,
    )
    # 0:54. The promise.
    play(
        "the promise",
        53.9,
        64,
        [(54, "A4", 1.0, 1.55), (55.5, "D5", 0.78, 0.62), (56, "C5", 0.92, 2.1), (58, "G4", 0.86, 3.5)],
        -26,
    )
    draw("under the promise", 55.9, 65, [("D3", 56, 63.6, 1.0), ("A3", 56.3, 63.8, 0.8), ("F4", 56.7, 63.4, 0.62)], -34)
    # 1:02. One chord to a bar.
    bars = [
        ("D2", "A2 F3", "A3", "D4"), ("F2", "C3", "A3 B3", "E4"), ("C2", "G2 E3", "D4", "G3"), ("G2", "D3", "B3 D4", "A4"),
        ("D2 A2", "F3", "A3", "D4"), ("F2", "C3 A3", "E4", "B3"), ("C2 G2", "E3", "G3", "D4"),
    ]  # fmt: skip
    swell = [0.72, 0.8, 0.86, 1.0, 0.9, 0.86, 0.74]
    items = []
    for b, bar in enumerate(bars):
        for beat, group in enumerate(bar):
            for k, note in enumerate(group.split()):
                at = 62 + 4 * b + beat
                hold = min(3.9 - beat, 90 - at - 0.35)
                items.append((at + 0.022 * k, note, swell[b] * (0.62, 0.42, 0.5, 0.58)[beat] * (1 - 0.18 * k), max(hold, 0.8)))
    play("quiet crotchets", 61.9, 91.5, items, -28, edge=(0.01, 0.6))
    tops = [
        ("D4", 62, 66.6),
        ("E4", 65.4, 70.6),
        ("D4", 69.4, 74.6),
        ("A4", 73.4, 78.4),
        ("D4", 77.2, 82.6),
        ("E4", 81.4, 86.6),
        ("D4", 85.4, 90.4),
    ]
    draw("the top note", 61.9, 91, [(n, a, b, 0.62 if n == "A4" else 0.9) for n, a, b in tops], -34, (0.01, 0.2))
    # 1:31. The soldier's note, planted.
    cue("the note A", "music", 90.6, 100, lambda rng: metal(9.4, [("A3", 0.4, 5.6, 2.2, 0.15)], rng), -38, (0.05, 0.8))
    # 1:37. The street, thinning.
    items = [
        (98, "F2", 0.62, 3.8), (98.02, "C3", 0.45, 3.7), (99, "A3", 0.46, 2.8), (100, "B3", 0.5, 1.9), (101, "E4", 0.56, 3.5),
        (102, "F2", 0.52, 3.8), (103, "A3", 0.4, 2.8), (105, "E4", 0.48, 3.4), (106, "C3", 0.42, 3.8), (108, "B3", 0.4, 3.0), (109, "E4", 0.3, 2.6),
    ]  # fmt: skip
    play("shops", 97.8, 112.5, items, -30)
    # 1:50. The fullest chord. The bows change one at a time.
    full = [("F2", 0.8, 0.0), ("C3", 0.85, 0.15), ("A3", 0.75, 0.3), ("E4", 0.6, 0.5), ("G4", 0.45, 0.8), ("B4", 0.34, 1.1)]
    lines = []
    for k, (n, g, wait) in enumerate(full):
        turn = 117.2 + 1.15 * ((k * 5) % 6) * 0.8
        lines += [(n, 109.8 + wait, turn + 1.0, g), (n, turn - 1.0, 127.4 - 0.25 * k, g * 0.92)]
    draw("the fullest chord", 109.5, 128, lines, -27, (0.05, 0.2))
    play("broken off, market", 119.9, 126.2, [(120, "A4", 1.0, 1.55), (121.5, "D5", 0.78, 0.62), (122, "C5", 0.9, 1.9)], -29)
    # 2:07. A dance, from another floor.
    dance = []
    for start in (128, 136):
        for at, n, g, h in [
            (0, "D2", 0.62, 1.6), (1, "F3", 0.32, 0.7), (1.02, "C4", 0.32, 0.7), (2, "A2", 0.5, 1.4), (3, "F3", 0.3, 0.7), (3.02, "C4", 0.3, 0.7),
            (4, "G2", 0.6, 1.6), (5, "F3", 0.32, 0.7), (5.02, "B3", 0.32, 0.7), (6, "D3", 0.46, 1.4), (7, "F3", 0.3, 0.7), (7.02, "B3", 0.3, 0.6),
            (0.5, "E4", 0.52, 0.7), (1.34, "F4", 0.5, 0.5), (1.67, "E4", 0.42, 0.4), (2, "C4", 0.6, 1.7), (4, "D4", 0.58, 1.1), (5.34, "E4", 0.42, 0.5), (5.67, "F4", 0.46, 0.4), (6, "D4", 0.56, 1.5),
        ]:  # fmt: skip
            if start + at < 140.4:
                dance.append((start + at, n, g * (0.94 if start > 130 else 1), h))
    floor_above = lambda: chamber("floor above", (7, 9, 3.3), 1.1, away=5, bright=0.4, level=2)
    play("a dance on another floor", 127.9, 141.2, dance, -32, floor_above, 1.6, lambda x: lowpass(x, 1800, 2), (0.01, 0.25))
    # 2:29. The school court.
    play(
        "broken off, school",
        149.9,
        158.4,
        [
            (150, "D3", 0.55, 4.6),
            (150.03, "A2", 0.34, 4.4),
            (150, "A4", 0.95, 1.55),
            (151.5, "D5", 0.74, 0.62),
            (152, "C5", 0.86, 2.0),
        ],
        -30,
        edge=(0.01, 0.5),
    )
    # 3:15. No beat from here on.
    cue(
        "drone in E",
        "music",
        195,
        228,
        lambda rng: drone(33, [("E1", 0.55), ("E2", 1.0)], rng),
        [(195, -80), (197, -50), (200, -36), (220, -37), (224, -46), (228, -80)],
        (1.5, 1.0),
    )
    cue("the note B", "music", 200.6, 211, lambda rng: metal(10.4, [("B3", 0.4, 6.4, 2.7, -0.2)], rng), -38, (0.05, 0.8))
    draw(
        "the open door",
        209.6,
        220.8,
        [("E3", 210, 219.6, 1.0), ("B3", 210.7, 219.3, 0.75), ("F4", 212.1, 218.2, 0.5)],
        -36,
        (0.01, 0.6),
    )
    # 3:49.5. The bell.
    cue("bell", "music", 229.5, 245.5, lambda rng: bell(16, rng), "bell", (0, 1.0))
    draw(
        "out of the bell",
        234.8,
        247,
        [("A3", 235, 245.6, 1.0, 4.0, 2.4), ("C4", 235.9, 246.1, 0.8, 4.0, 2.8), ("E4", 236.8, 244.9, 0.6, 4.0, 2.2)],
        -38,
        (0.01, 0.4),
    )
    play("two notes", 244.6, 255.4, [(245.3, "E4", 0.9, 4.4), (250.25, "C4", 0.85, 3.6)], -32, edge=(0.01, 0.7))
    # 4:14. The reed.
    tune = [("D4", 0.0, 0.93, 0.8), ("F4", 0.98, 1.78, 0.92), ("E4", 1.83, 2.96, 0.86), ("A3", 3.13, 4.36, 0.72),
            ("D4", 4.93, 5.75, 0.74), ("F4", 5.79, 6.77, 0.84), ("E4", 6.83, 7.76, 0.76), ("A3", 7.98, 9.45, 0.6)]  # fmt: skip
    cue(
        "reed",
        "music",
        253.9,
        265.4,
        lambda rng: reed(11.5, [(n, a + 0.3, b + 0.3, g) for n, a, b, g in tune], rng),
        -32,
        (0.02, 0.8),
    )
    cue(
        "the notes E and F",
        "music",
        263.2,
        274,
        lambda rng: metal(10.8, [("E4", 0.4, 5.9, 2.0, -0.3), ("F4", 3.9, 9.0, 1.8, 0.3)], rng),
        -34,
        (0.05, 0.9),
    )
    # 4:34. The promise, complete.
    items = [
        (274.55, "D3", 0.52, 5.2), (274.6, "A4", 1.0, 2.2), (276.62, "D5", 0.82, 1.0), (277.44, "C#5", 0.95, 2.7), (277.5, "A2", 0.5, 5.2), (278.63, "E3", 0.36, 4.0),
        (280.02, "G4", 0.9, 3.05), (281.19, "A3", 0.34, 1.9), (283.0, "F#4", 0.84, 3.6), (283.05, "D2", 0.46, 3.6), (283.32, "A2", 0.32, 3.4), (284.71, "D3", 0.26, 1.9),
    ]  # fmt: skip
    play("the promise, complete", 274.02, 287.25, items, -26, tall_hall, 1.0, None, (0.01, 0.25))
    # 4:55. Evening.
    slow_bow = [("D2", 1.0), ("A2", 0.85), ("G3", 0.7), ("B3", 0.6), ("D4", 0.5)]
    next_bow = [("D2", 1.0), ("A2", 0.85), ("F3", 0.7), ("A3", 0.6), ("E4", 0.46)]
    lines = [(n, 295.1 + 0.12 * k, 303.2 + 0.1 * k, g) for k, (n, g) in enumerate(slow_bow)]
    lines += [(n, 302.0 + 0.17 * k, 314.6 - 0.2 * k, g) for k, (n, g) in enumerate(next_bow)]
    draw("slow bows", 294.9, 315.6, lines, -30, (0.01, 0.4))
    play(
        "above the bows",
        297,
        314.4,
        [(297.9, "B4", 0.7, 2.6), (300.74, "A4", 0.8, 3.4), (305.05, "E4", 0.72, 2.9), (308.41, "D4", 0.76, 4.4)],
        -32,
        edge=(0.01, 0.8),
    )
    lines = [
        ("D3", 313.4, 321.2, 1.0),
        ("A3", 313.7, 322.4, 0.8),
        ("C4", 314.3, 319.6, 0.55),
        ("D3", 319.8, 328.3, 0.95),
        ("B3", 320.6, 328.0, 0.62),
    ]
    draw("down to two", 313.2, 329, lines, -34, (0.01, 0.3))
    draw(
        "the last bows",
        336.8,
        351,
        [("D3", 337, 344.4, 1.0), ("D3", 342.9, 350.2, 0.95, 1.6, 3.2), ("A3", 337.4, 346.3, 0.8)],
        -34,
        (0.01, 0.3),
    )
    play(
        "three notes",
        340.6,
        350.9,
        [(341.0, "A4", 0.86, 2.2), (343.08, "D5", 0.68, 1.1), (343.96, "C5", 0.78, 4.4)],
        -34,
        edge=(0.01, 1.4),
    )


def score_nature():
    def air(name, start, end, make, level, edge=(0.4, 0.4)):
        cue(name, "nature", start, end, lambda rng: make(end - start, rng), level, edge)

    air("first surf", 0, 31, lambda s, r: surf(s, r, 0.9), [(0, -38), (12, -38), (14, -44), (30, -45), (31, -60)], (0.02, 0.8))
    air(
        "eucalyptus at dawn",
        11.6,
        24.5,
        lambda s, r: eucalyptus(s, r, 1.0),
        [(11.6, -62), (13.5, -40), (20.5, -41), (24.5, -70)],
        (0.4, 1.0),
    )
    air("pines behind", 11.6, 25, pines, [(11.6, -66), (15, -47), (20.5, -48), (25, -72)], (0.4, 1.0))
    air("slipway", 29.9, 40.3, slipway, -41, (0.25, 0.3))
    air("dry grass", 39.8, 52.4, grass, -45, (0.4, 0.5))
    air("air, morning", 39.8, 90.2, lambda s, r: wind(s, r, 0.1, 0.3), [(40, -56), (52, -52), (89, -52), (90.2, -60)], (0.8, 0.3))
    air("quay by the customs house", 61.8, 71.4, lambda s, r: surf(s, r, 0.45), -46, (0.3, 0.4))
    air("first swifts", 52.3, 62.3, lambda s, r: swifts(s, r, [(2.6, 3, 1), (7.2, 2, -1)], close=60), -46, (0.05, 0.4))
    air("leaves close", 81.85, 90.15, lambda s, r: eucalyptus(s, r, 1.15, 0.5), -36, (0.12, 0.12))
    air("swifts over the roofs", 82.2, 90.1, lambda s, r: swifts(s, r, [(4.1, 4, 1)], close=26), -42, (0.05, 0.2))
    air("wind on stone", 89.95, 97.2, lambda s, r: wind(s, r, 0.9), -41, (0.12, 0.3))
    air("air, noon", 96.9, 141, lambda s, r: wind(s, r, 0.1, 0.3), [(97, -52), (117, -54), (141, -53)], (0.4, 0.08))
    ring = lambda: market_ring()
    air(
        "swifts in the ring",
        117.05,
        127.4,
        lambda s, r: swifts(s, r, [(1.7, 3, 1), (5.6, 4, -1), (8.4, 2, 1)], ring(), 0.8, 13),
        -38,
        (0.05, 0.5),
    )
    air("quay by the hotel", 126.9, 141, lambda s, r: surf(s, r, 0.35), -47, (0.4, 0.08))
    air(
        "swifts over the school",
        149,
        158,
        lambda s, r: swifts(s, r, [(2.2, 3, -1), (6.9, 2, 1)], court(), 0.6, 24),
        -42,
        (0.05, 0.08),
    )
    air("air, school", 148.95, 158, lambda s, r: wind(s, r, 0.1, 0.3), -51, (0.1, 0.06))
    air("air inside the flat", 157.95, 178, lambda s, r: lowpass(wind(s, r, 0.0, 0.2), 200, 1), -57, (0.1, 0.005))
    air(
        "wind and no clock",
        182.02,
        229.0 - 0.5,
        lambda s, r: wind(s, r, 1.0, 0.55),
        [
            (182, -72),
            (185, -56),
            (187.5, -44),
            (206, -44),
            (208, -52),
            (221.5, -49),
            (223, -43),
            (227.3, -44),
            (228.1, -58),
            (228.5, -90),
        ],
        (0.3, 0.25),
    )
    air(
        "surf through the door",
        206.95,
        215.6,
        lambda s, r: tone(surf(s, r, 0.8), [(60, 0), (900, 0), (2500, -7), (9000, -20)]),
        -40,
        (0.5, 0.7),
    )
    air("pines by the church", 214.7, 222.6, lambda s, r: pines(s, r, 0.55), -39, (0.6, 0.9))
    air("eucalyptus at Gonia", 252.9, 263.3, lambda s, r: eucalyptus(s, r, 0.45, 0.5), -46, (0.4, 0.5))
    air("air in the corridor", 262.9, 274.0, lambda s, r: lowpass(wind(s, r, 0.0, 0.25), 260, 1), -56, (0.4, 0.3))
    air("surf by the landing", 287.0, 295.5, lambda s, r: surf(s, r, 1.2, 0.5, (2.6, 3.9)), -32, (0.03, 0.8))
    air(
        "air, evening",
        294.7,
        328.2,
        lambda s, r: wind(s, r, 0.15, 0.3),
        [(295, -53), (313, -52), (315, -56), (328, -56)],
        (0.8, 0.4),
    )
    air("last swifts", 306.2, 314.2, lambda s, r: swifts(s, r, [(2.0, 2, 1), (5.4, 1, -1)], close=75), -47, (0.05, 0.6))
    air(
        "wind in the ring",
        313.7,
        323.2,
        lambda s, r: (lambda x: x + 1.2 * within(x, ring()))(wind(s, r, 1.0, 0.5)),
        -42,
        (0.6, 0.2),
    )
    air(
        "surf at night",
        327.8,
        351.0,
        lambda s, r: surf(s, r, 0.85),
        [(328, -38), (337, -38), (338.5, -40), (347, -41), (350, -52), (351, -75)],
        (0.3, 0.8),
    )


def market_ring():
    return chamber("market ring", (15, 15, 9), 1.6, away=5, bright=0.6, level=-3, flutter=(0.047, 0.74))


def court():
    return chamber("court", (17, 19, 8), 0.9, away=6, bright=0.6, level=-7, flutter=(0.052, 0.6))


def passage():
    return chamber("passage", (1.6, 8, 3.2), 1.2, away=2.5, bright=0.5, level=-1)


def score_effects():
    # The market clock, every two seconds until 2:56. Where it is heard from changes.
    places = [  # until, level, pan, metres, room, low-pass
        (52, -46, -0.85, 260, None, None), (90, -45, -0.55, 160, None, None), (97, -43, -0.5, 130, None, None), (110, -44, -0.45, 90, None, None),
        (117, -34, 0.0, 0, "tower", None), (127, -38, -0.1, 10, "ring", None), (141, -45, -0.6, 120, None, None), (149, -44, -0.5, 20, "hall", 420),
        (158, -44, 0.55, 130, None, None), (178, -42, -0.35, 5, "flat", 430),
    ]  # fmt: skip
    begin = 0
    for until, level, pan, metres, room, dull in places:

        def make(rng, begin=begin, until=until, pan=pan, metres=metres, room=room, dull=dull):
            start = max(begin - 0.05, 0)  # a little early, so that no filter cuts into the first tick
            seconds = min(until + 1.2, 177.9) - start
            bed = Bed(seconds)
            for k in range(-(-begin // 2), 89):
                if 2 * k < until:
                    bed.put(2 * k - start, tick(rng, k % 2 == 1, 1.0 if metres == 0 else 0.3), pan, rng.uniform(0.86, 1.08))
            x = bed.dry
            if room == "tower":
                x = x + db(-40) * 14 * movement(seconds, rng) * np.max(np.abs(x))
                x = x + 0.6 * within(x, chamber("tower", (4, 4, 5), 0.8, away=1.5, bright=0.6, level=-4))
            elif room == "ring":
                x = lowpass(x, 3000, 1) + within(x, market_ring())
            elif room == "hall":
                x = x + within(x, chamber("cinema", (13, 26, 8), 1.1, away=9, bright=0.4, level=-1))
            elif room == "flat":
                x = x + within(x, passage())
            else:
                x = nearby(distance(x, metres, rng), 16, 0.3, 0.3)
            return lowpass(x, dull, 2) if dull else x

        cue(f"tick to {until}", "effects", max(begin - 0.05, 0), min(until + 1.2, 177.9), make, level, (0, 0.1))
        begin = until + until % 2

    def last_ticks(rng):
        bed = Bed(2.6)
        for k, at in enumerate((0.1, 2.1)):
            bed.put(at, tick(rng, k == 1, 0.5), 0.0, 1 - 0.08 * k)
        return lowpass(bed.dry, 5000, 1)

    cue("two ticks", "effects", 351.4, 354.0, last_ticks, -34, (0.0, 0.05))

    # The mast at Lepida, the customs flagpole, the quay in front of the hotel, and one alone.
    cue(
        "halyard at Lepida",
        "effects",
        30.4,
        41,
        lambda r: halyards(10.6, r, [(1.1, 2, 0.8), (4.73, 3, 1.0), (8.05, 2, 0.6)], 1.0, 0.45, 25),
        -42,
    )
    cue(
        "halyard, customs",
        "effects",
        62.2,
        73,
        lambda r: halyards(10.8, r, [(0.9, 3, 0.9), (4.55, 2, 0.7), (6.8, 2, 1.0)], 0.93, -0.35, 7),
        -41,
    )
    cue(
        "halyards by the hotel",
        "effects",
        127.6,
        141,
        lambda r: distance(halyards(13.4, r, [(1.4, 2, 0.8), (5.5, 3, 1.0), (11.2, 2, 0.7)], 1.09, 0.6, 14), 60, r),
        -45,
        (0.01, 0.08),
    )
    cue("one halyard", "effects", 182.3, 187, lambda r: halyards(4.7, r, [(0.55, 2, 1.0)], 0.985, 0.25, 22), -38, (0.01, 0.6))

    cue("hammer and saw", "effects", 42, 90, lambda r: building(48, r), [(42, -58), (46, -50), (88, -50), (90, -52)], (0.8, 0.1))
    cue(
        "hammer and saw, end",
        "effects",
        97,
        109.6,
        lambda r: building(12.6, r),
        [(97, -50), (105, -51), (109.6, -58)],
        (0.2, 0.8),
    )

    def upstairs(rng):
        bed = Bed(4)
        bed.put(0.35, shutter(rng, True), 0.35)
        return nearby(bed.dry, 11, 0.4, -0.4)

    cue("a shutter opens", "effects", 71.4, 75.4, upstairs, -38)

    def doors(rng):
        bed = Bed(7.5)
        for at, pan, weight, loud in (
            (0.5, -0.3, 1.0, 1.0),
            (1.62, 0.25, 0.85, 0.7),
            (2.41, -0.1, 1.15, 0.85),
            (4.13, 0.4, 0.9, 0.5),
        ):
            bed.put(at, tone(door(rng, weight), [(80, 0), (600, 0), (3000, -6 / loud)]), pan, loud)
        return bed.heard(chamber("stairs", (2.8, 6, 11), 1.3, away=4, bright=0.5, level=-1))

    cue("four doors", "effects", 76, 83.5, doors, -37, (0.01, 0.5))

    def street(rng):
        bed = Bed(15)
        for k in range(10):
            y, long = roller(rng, 1 - 0.012 * k)
            y = tone(y, [(300, 0), (1200, -0.5 * k), (6000, -2.2 * k)])
            when = 1.2 + 1.2 * k + (rng.uniform(-0.05, 0.05) if k else 0) - long
            bed.put(when, y, -0.35 + 0.115 * k, db(-2 * k) * rng.uniform(0.94, 1.06))
        return nearby(bed.dry, 5, 0.42, -0.3)

    cue("ten shutters", "effects", 96.8, 111.8, street, -35, (0.01, 0.5))

    def pavement(rng):
        bed = Bed(13)
        walk(bed, rng, 0.35, 12.3, (-0.1, 0.12), 96, "tile")
        return nearby(bed.dry, 3, 0.45, -0.4)

    cue("steps by the shops", "effects", 97.1, 110.1, pavement, -40)

    def terrazzo(rng):
        bed = Bed(11.5)
        walk(bed, rng, 0.4, 9.6, (0.2, -0.2), 92, "tile")
        return bed.heard(market_ring(), 1.1)

    cue("steps in the ring", "effects", 117, 128.5, terrazzo, -39, (0.03, 0.8))

    def billiards(rng):
        bed = Bed(4.5)
        bed.put(0.35, ball(rng), 0.3)
        return bed.heard(chamber("billiard room", (7, 9, 4), 0.9, away=4, bright=0.55, level=-3))

    cue("billiard balls", "effects", 134.9, 139.4, billiards, -40, (0.02, 0.4))

    def loose(rng):
        bed = Bed(3)
        bed.put(0.3, shutter(rng, False), -0.45)
        return nearby(bed.dry, 8, 0.35, 0.5)

    cue("a shutter knocks", "effects", 130.0, 133.0, loose, -42)

    def booth(rng):
        x = tone(projector(8.15, rng), [(90, 0), (400, 0), (900, -9), (2000, -24), (6000, -50)])
        return x + 1.2 * within(x, chamber("cinema", (13, 26, 8), 1.1, away=9, bright=0.4, level=-1))

    cue("projector behind a wall", "effects", 140.95, 149.1, booth, -34, (0.08, 0.1))

    def crossing(rng):
        bed = Bed(8)
        walk(bed, rng, 0.45, 6.02, (-0.7, 0.35), 96, "tile", 1.0, 1.0, (0.55, 1.0))
        return bed.heard(court(), 0.9)

    cue("steps cross the court", "effects", 149, 157, crossing, -37, (0.03, 0.4))

    cue(
        "wireless",
        "effects",
        159.0,
        178.0,
        lambda r: wireless(19.0, r, 7.05, 6.4),
        [(159, -40), (164, -39), (166, -36), (178, -36)],
        (0.02, 0.004),
    )
    cue("siren", "effects", 176.5, 178.0, lambda r: siren(1.5, r), [(176.5, -44), (177.3, -34), (178, -30)], (0.02, 0.004))

    def bare_room(rng):
        bed = Bed(3)
        bed.put(0.2, roof_tile(rng), 0.3)
        return bed.heard(chamber("bare room", (4, 5, 3), 0.9, away=2.5, bright=0.6, level=-2))

    cue("a roof tile", "effects", 210.85, 213.85, bare_room, -37)

    def to_church(rng):
        bed = Bed(7.2)
        walk(bed, rng, 0.3, 5.85, (0.35, 0.05), 88, "stone")
        return nearby(bed.dry, 8, 0.35, 0.2)

    cue("steps to the church", "effects", 215.1, 222.3, to_church, -41, (0.03, 0.4))

    def barracks(rng):
        x = boots(9.0, rng)
        x = lowpass(x + within(x, chamber("yard", (30, 60, 12), 1.5, away=12, bright=0.4, level=-6)), 700, 2)
        return tone(x, [(60, -8), (140, 0), (500, 0), (900, -4)])

    cue("boots in step", "effects", 235.85, 244.85, barracks, [(236, -54), (238.5, -42), (243, -42), (244.8, -60)], (0.4, 0.5))
    cue("ship's engine", "effects", 243.8, 253.3, lambda r: engine(9.5, r), -40, (0.35, 0.4))

    def corridor(rng):
        bed = Bed(11)
        walk(bed, rng, 0.35, 8.95, (0.0, 0.0), 96, "tile")
        return bed.heard(chamber("corridor", (2.6, 38, 3.5), 2.2, away=2.2, bright=0.5, level=-4))

    cue("steps in the corridor", "effects", 263.0, 274.0, corridor, -38, (0.03, 0.35))

    def children(rng):
        runs = [
            (0.35, 3.6, -0.8, 0.5, 202, 0.5, 1.0), (1.3, 4.7, -0.6, 0.7, 214, 0.4, 0.8), (4.1, 6.1, 0.6, -0.5, 196, 1.0, 0.7),
            (5.35, 9.2, 0.8, -0.7, 208, 0.7, 0.35), (6.7, 10.1, 0.3, -0.8, 219, 0.7, 0.3), (8.5, 10.6, -0.2, 0.6, 199, 0.45, 0.2),
        ]  # fmt: skip
        return running(12, rng, runs, court())

    cue("children running", "effects", 295, 307, children, -38, (0.05, 0.8))

    def evening(rng):
        bed = Bed(3)
        bed.put(0.3, shutter(rng, False), 0.4)
        return nearby(bed.dry, 13, 0.4, -0.4)

    cue("a shutter closes", "effects", 309.2, 312.2, evening, -40)

    def ledge(rng):
        bed = Bed(4)
        bed.put(0.3, pigeon(rng), 0)
        return bed.heard(market_ring(), 1.2)

    cue("a pigeon", "effects", 317.3, 321.3, ledge, -44, (0.02, 0.4))

    cue("projector, open", "effects", 322.95, 328.15, lambda r: projector(5.2, r), -30, (0.05, 0.12))
    cue(
        "generator",
        "effects",
        327.6,
        338.5,
        lambda r: generator(10.9, r),
        [(327.6, -62), (330, -50), (336, -50), (338.5, -64)],
        (0.6, 0.9),
    )

    def across(rng):
        bed = Bed(3)
        bed.put(0.25, shutter(rng, False), -0.3)
        return distance(bed.dry, 200, rng)

    cue("one shutter at night", "effects", 342.75, 345.75, across, -42)


SILENCE = [(178.0, 182.0), (228.5, 229.5)]
STEMS = ("music", "nature", "effects")


def hold_back(x, top):
    """The gain that turns the few highest peaks down, smoothly and ahead of time, without bending the wave."""
    peak = np.abs(x).max(0)
    if peak.max() <= top:
        return np.float32(1)
    m = 480
    blocks = np.pad(peak, (0, -len(peak) % m)).reshape(-1, m).max(1)
    wide = np.pad(blocks, 2, mode="edge")
    wide = np.max([wide[k : k + len(blocks)] for k in range(5)], axis=0)
    g = np.minimum(1, top / np.maximum(wide, 1e-9))
    g = np.convolve(np.pad(g, 1, mode="edge"), [0.25, 0.5, 0.25], "valid")
    return np.interp(np.arange(len(peak)), (np.arange(len(g)) + 0.5) * m, g).astype("f")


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


def render(low=0.0, high=LENGTH, report=print, only=None):
    """Every cue that touches the seconds from low to high, each made by itself and laid in its place."""
    CUES.clear()
    score_music(), score_nature(), score_effects()
    n = round(LENGTH * FS)
    stems = {s: np.zeros((2, n), "f") for s in (*STEMS, "bell")}
    levels = {}
    for name, stem, start, end, make, level, edge in CUES:
        if end <= low or start >= high or (only and name not in only):
            continue
        began = time.time()
        x = make(seeded(name))
        size = min(round((end - start) * FS), x.shape[1])
        x = settle(x[:, :size], name, start, level, edge)
        i = round(start * FS)
        size = min(size, n - i)
        stems["bell" if name == "bell" else stem][:, i : i + size] += x[:, :size]
        levels[name] = (stem, start, end, active(x), 20 * np.log10(np.max(np.abs(x)) + 1e-12))
        report(
            f"{int(start // 60)}:{start % 60:05.2f}  {name:26s} {levels[name][3]:6.1f} dBFS, peak {levels[name][4]:6.1f}  ({time.time() - began:.1f} s)",
            flush=True,
        )
    return stems, levels


def master(stems, target=0.045, strike=0.5, lift=None):
    """The chain of score.py at a quieter setting: level, gentle saturation, and silence where it is written."""
    n = stems["music"].shape[1]
    chime = stems.pop("bell") * (strike * (1 - (strike / 0.8) ** 4) ** -0.25)
    if lift is None:
        mix = sum(stems.values())
        rest = target**2 * 2 * n - np.sum(chime.astype("d") ** 2)
        lift = float(np.sqrt(rest / np.sum(mix.astype("d") ** 2)))
    mix = sum(stems.values()) * np.float32(lift)
    ease = np.float32(lift) * hold_back(mix, 0.33)  # the bell stays the loudest moment
    stems = {k: v * ease for k, v in stems.items()}
    stems["music"] += chime
    keep = np.ones(n, "f")
    for start, end in SILENCE:
        i, j, m = round(start * FS), round(end * FS), round(0.006 * FS)
        keep[i:j] = 0
        keep[i - m : i] *= ramp(np.arange(m, 0, -1) / m).astype("f")
    # Straight while it is quiet, and bending gently towards 0.8.
    bend = (1 + (np.abs(sum(stems.values())) / 0.8) ** 4) ** -0.25 * keep
    return {k: v * bend for k, v in stems.items()}, lift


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
    return 20 * np.log10(np.sqrt(np.mean(x.astype("d") ** 2)) + 1e-12), 20 * np.log10(np.max(np.abs(x)) + 1e-12)


def main(words):
    if not words or words[0].startswith("-"):
        sys.exit(__doc__)
    began, path = time.time(), words[0]
    if "--part" in words:
        k = words.index("--part")
        low, high = float(words[k + 1]), float(words[k + 2])
        stems, _ = master(render(low, high)[0], lift=LIFT)
        stems = {k: v[:, round(low * FS) : round(high * FS)] for k, v in stems.items()}
    else:
        stems, lift = master(render()[0])
        print(f"Master: everything but the bell raised by {20 * np.log10(lift):.1f} dB")
    mix = sum(stems.values())
    save(path, mix)
    if "--stems" in words:
        for k, name in enumerate(STEMS):
            save(path.removesuffix(".wav") + f"-{name}.wav", stems[name], 2 + k)
    rms, peak = loudness(mix)
    print(f"{mix.shape[1] / FS:.3f} s, RMS {rms:.1f} dBFS, peak {peak:.1f} dBFS, made in {time.time() - began:.0f} s")


LIFT = 1.55  # what the master comes to over the whole film, for tuning a part by itself

if __name__ == "__main__":
    main(sys.argv[1:])
