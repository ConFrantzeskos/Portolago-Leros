"""The sound of the raid, heard from where the camera stands.

    python raidsound.py <folder> [shot ...]         one 48 kHz stereo file for each shot, on the picture's own clock

Nothing here is recorded. The paths of the aircraft, the falls of the bombs and the places of the ships come from pipeline/vision/raidplan.py,
and every sound sets out from its own place and arrives when it has crossed the bay: 343 metres in a second. Engines therefore rise and fall
as they pass, and a column of water stands up in silence before it is heard. The far hill answers.

What the witnesses heard, in their order: engines, close and sudden, and no alarm. Bombs in the water. The steam of Intrepid, "a hideous
whistling". Light guns. A crack before the great explosion. Then fire on the water. There is no siren, no music and no voice.
"""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "pipeline" / "vision")]
import raidplan as R
import sound as s
from sound import FS, TAU, clock, drift, highpass, lowpass, ramp, seeded

C = 343.0
HILLS = [(2700.0, -5420.0, 0.30), (3240.0, -4700.0, 0.20), (2050.0, -4120.0, 0.16)]        # slopes that answer, and how strongly
BEFORE = 14.0                                                                             # what set out this long before a shot can still arrive in it


def heard(make, where, ear, look, start, seconds, loud=1.0, near=60.0, dull=1.0, late=0.0):
    """A sound that leaves a moving place and reaches the ear.

    make(t) gives its pressure at `near` metres for its own times t (raid seconds). where(t) gives its place. Air dulls it with distance."""
    n = round(seconds * FS)
    own = start - BEFORE + np.arange(round((seconds + BEFORE) * FS / 64) + 2) * 64 / FS
    far = np.linalg.norm(where(own) - ear, axis=1) + late * C
    arrive = own + far / C
    good = np.concatenate([[True], np.diff(arrive) > 1e-6])
    t = start + np.arange(n) / FS
    left = np.interp(t, arrive[good], own[good])                                          # when what is heard now set out
    d = np.interp(left, own, far)
    x = make(left) * near / np.maximum(d, near * 0.25)
    # The air and the ground take the treble: three copies, each duller, mixed by distance.
    a, b, c = x, lowpass(x, 2600, 2), lowpass(x, 700, 2)
    q = np.clip(np.log2(np.maximum(d, 40.0) / 40.0) / 4.6 * dull, 0, 1)
    y = np.where(q < 0.5, a * (1 - 2 * q) + b * 2 * q, b * (2 - 2 * q) + c * (2 * q - 1))
    p = where(left[:: 480]) - ear
    side = np.interp(np.arange(n), np.arange(len(p)) * 480, (p[:, 0] * look[1] - p[:, 1] * look[0]) / np.maximum(np.linalg.norm(p[:, :2], axis=1), 1.0))
    side = np.clip(side * 0.8, -0.8, 0.8)
    return loud * np.stack([y * np.sqrt(0.5 - 0.5 * side), y * np.sqrt(0.5 + 0.5 * side)]).astype("f")


def still(p):
    p = np.asarray(p, float)
    return lambda t: np.broadcast_to(p, (len(t), 3))


def noise(name, seconds, low, high):
    x = seeded(name).standard_normal(round(seconds * FS)).astype("f")
    return highpass(lowpass(x, high, 2), low, 2)


def at_times(x, begin):
    """A made sound laid on raid time from the moment `begin`."""
    def f(t):
        i = (t - begin) * FS
        k = np.clip(i.astype(int), 0, len(x) - 2)
        v = x[k] + (x[k + 1] - x[k]) * (i - k)
        return np.where((i >= 0) & (i < len(x) - 1), v, 0.0)

    return f


def engine(name):
    """Two twelve-cylinder engines a little out of step, their airscrews louder than their exhausts. Harder in the dive."""
    r = seeded(name)
    spin = [r.uniform(20.6, 21.4), r.uniform(20.6, 21.4)]
    ph = r.uniform(0, TAU, (2, 16))
    grain = noise(name + " air", 40.0, 120, 3800)

    def f(t):
        out = np.zeros(len(t))
        for k in range(2):
            w = spin[k] * (1 + 0.004 * drift(t + 100, 0.5, seeded(f"{name} {k}")))
            turn = np.cumsum(np.gradient(t) * w) + spin[k] * t[0]
            for h in range(1, 15):
                out += np.cos(TAU * 3 * h * turn + ph[k, h]) * h**-0.75 * 0.30                # three blades
            for h in (1, 2, 3, 4):
                out += np.cos(TAU * 6 * 1.62 * h * turn + ph[k, h] * 2) * h**-0.6 * 0.22        # six bangs a turn on each bank, behind the gear
        i = np.mod((t * FS).astype(np.int64), len(grain))
        return out + grain[i] * (0.55 + 0.25 * np.sin(TAU * 3 * spin[0] * t))

    return f


def splash(k, size):
    """A bomb in the water: a blow through the ground, a dull burst, then a hiss as the column falls back like rain."""
    r = seeded(f"splash {k}")
    t = clock(9.0)
    thump = np.sin(TAU * (31 * t + 26 * (1 - np.exp(-t * 9)) / 9)) * np.exp(-t * 5.5) * 2.6
    burst = noise(f"burst {k}", 9.0, 40, 900) * (np.exp(-t * 6.5) * 2.6 + np.exp(-t * 1.9) * 0.55) * ramp(t / 0.006)
    late = r.uniform(3.0, 3.6)
    rain = noise(f"rain {k}", 9.0, 500, 7500) * (0.05 * ramp(t / 1.2) + 0.30 * ramp((t - 1.5) / 2.0)) * np.exp(-np.maximum(t - late, 0) / 1.1)
    return (thump + burst + rain) * size


def hit(k):
    """A bomb that goes into a ship: shorter, harder, with plate ringing after it."""
    t = clock(5.0)
    r = seeded(f"hit {k}")
    x = np.sin(TAU * (44 * t + 40 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 6) * 2.4
    x += noise(f"hit {k}", 5.0, 60, 3200) * (np.exp(-t * 15) * 3.2 + np.exp(-t * 2.4) * 0.5) * ramp(t / 0.002)
    for f in r.uniform(140, 1900, 26):
        x += np.sin(TAU * f * t + r.uniform(0, TAU)) * np.exp(-t * r.uniform(1.8, 7)) * 0.11
    return x


def magazine():
    """The crack as she parts, then the explosion, then what it threw coming down."""
    t = clock(14.0)
    crack = noise("crack", 14.0, 700, 9000) * (np.exp(-t * 60) * 5.0 + np.exp(-np.maximum(t - 0.05, 0) * 34) * (t > 0.05) * 3.0)
    k = np.maximum(t - 0.42, 0)
    on = t > 0.42
    boom = np.sin(TAU * (19 * k + 34 * (1 - np.exp(-k * 5)) / 5)) * np.exp(-k * 1.7) * 5.2 * on
    roar = noise("roar", 14.0, 24, 620) * (np.exp(-k * 1.25) * 5.0 + 0.55 * np.exp(-k * 0.28)) * ramp(k / 0.012)
    fall = np.zeros(len(t))
    r = seeded("what fell")
    for a, v in zip(r.uniform(3.0, 11.0, 70), r.uniform(0.1, 0.55, 70)):
        i = round(a * FS)
        q = clock(0.6)
        w = np.sin(TAU * r.uniform(60, 240) * q) * np.exp(-q * 14) * v
        fall[i : i + len(q)] += w[: len(fall) - i]
    return crack + boom + roar + fall


def screaming():
    """Steam at twenty atmospheres through a torn pipe: a rush, and over it notes that crack and waver."""
    long = 60.0
    t = clock(long)
    r = seeded("steam")
    x = noise("steam rush", long, 300, 11000) * 0.85 + noise("steam low", long, 60, 400) * 0.5
    for f, a in ((1130, 0.34), (1690, 0.42), (2270, 0.26), (3410, 0.16), (2840, 0.12)):
        w = f * (1 + 0.012 * drift(t, 2.2, r) + 0.006 * drift(t, 13.0, r))
        x += np.sin(TAU * np.cumsum(w) / FS) * a * np.clip(0.75 + 0.45 * drift(t, 3.0, r), 0, 1.4)
    return (x * (0.9 + 0.16 * drift(t, 1.6, r)) * ramp(t / 0.35)).astype("f")


def guns(name, begin, seconds, rate=7.5):
    """Twenty-millimetre guns in short bursts."""
    r = seeded(name)
    x = np.zeros(round(seconds * FS))
    a = 0.0
    while a < seconds - 1:
        for _ in range(r.integers(4, 12)):
            i = round(a * FS)
            q = clock(0.09)
            w = noise(f"{name} {i}", 0.09, 180, 5200) * np.exp(-q * 62) * 1.3 + np.sin(TAU * 130 * q) * np.exp(-q * 45)
            x[i : i + len(q)] += w[: len(x) - i] * r.uniform(0.8, 1.1)
            a += 1 / rate
            if a > seconds - 0.2:
                break
        a += r.uniform(0.35, 1.6)
    return at_times(x, begin)


def fire(seconds):
    """Oil alight on the water: a low unsteady roar."""
    t = clock(seconds)
    r = seeded("fire")
    return noise("fire", seconds, 28, 420) * np.clip(0.8 + 0.5 * drift(t, 3.4, r) + 0.25 * drift(t, 11, r), 0.1, 2) + noise("fire top", seconds, 900, 5000) * 0.07


def going():
    """The fore part stands and slides under: plates groan as the weight comes on them, air is driven out, water closes."""
    long = 34.0
    t = clock(long)                                                                       # it begins eighteen seconds before R.BOW
    r = seeded("going")
    x = np.zeros(len(t))
    for a, n, f, k in ((3.0, 2.6, 74, 0.8), (8.4, 3.4, 61, 1.0), (13.0, 2.2, 96, 0.7), (16.2, 4.6, 52, 1.3), (21.0, 3.0, 43, 1.0)):
        q = np.clip((t - a) / n, 0, 1)
        w = f * (1 + 0.16 * np.sin(np.pi * q) + 0.03 * drift(t, 9, r))
        p = np.cumsum(w) / FS
        x += sum(np.sin(TAU * p * h + h) / h**0.8 for h in (1, 2, 3, 5, 8)) * np.sin(np.pi * q) ** 0.7 * k * np.clip(0.6 + 0.6 * drift(t, 24, r), 0, 1.6) * 0.5
    air_ = ramp((t - 21.0) / 5.0) * np.exp(-np.maximum(t - 30.0, 0) / 1.4)
    x += noise("air", long, 70, 1500) * air_ * (1 + 0.5 * drift(t, 8, r)) * 1.5
    x += noise("closing", long, 40, 5000) * ramp((t - 28.5) / 1.8) * np.exp(-np.maximum(t - 30.5, 0) / 1.6) * 0.8
    return x


def shot(q):
    """The whole bed of one shot."""
    seconds, start = float(q["seconds"]), q["start"]
    place, aim, _ = R.row(q, seconds / 2)
    ear = np.array(place, float)
    look = np.array(aim, float)[:2] - ear[:2]
    look /= np.linalg.norm(look)
    n = round(seconds * FS)
    out = np.zeros((2, n), "f")
    grid = lambda p, z=2.0: np.array([p[0], p[1], z])

    def add(make, where, loud, near=60.0, dull=1.0, answer=0.0):
        nonlocal out
        out += heard(make, where, ear, look, start, seconds, loud, near, dull)
        for hx, hy, k in HILLS if answer else ():
            slope = np.array([hx, hy, 45.0])
            via = where(np.array([start + seconds / 2]))[0]
            out += heard(make, still(slope), ear, look, start, seconds, loud * k * answer, near, 1.6, late=np.linalg.norm(slope - via) / C)

    shore = 0.35 if ear[2] > 2.8 else 0.0
    if shore:
        out += s.surf(seconds, seeded(q["shot"] + " quay"), near=0.8, lap=0.4)[:, :n] * 0.030
    else:
        out += s.surf(seconds, seeded(q["shot"] + " water"), near=0.5, lap=0.55)[:, :n] * 0.022
    out += s.wind(seconds, seeded(q["shot"] + " wind"), tonal=0.1)[:, :n] * 0.010
    end = start + seconds
    for k, b in enumerate(R.strikes()):
        if b["course"] is not None:
            rows = R.dive(round(b["angle"], 1), turn=float(b["turn"]))[0]
            if b["t"] + rows[0, 0] < end and b["t"] + rows[-1, 0] > start - BEFORE:
                pts = np.array([R.path(v, b["at"], b["course"]) for v in rows[::12]])
                T = rows[::12, 0] + b["t"]
                add(engine(f"aircraft {k}"), lambda t, T=T, pts=pts: np.stack([np.interp(t, T, pts[:, c]) for c in range(3)], 1), 0.105, 90.0, 1.0)
        if start - BEFORE < b["t"] < end:
            if not b["hit"]:
                add(at_times(splash(k, b["size"]), b["t"]), still(grid(b["at"])), 1.7, 60.0, 0.9, answer=0.8)
            elif b["ship"] == "intrepid":
                add(at_times(hit(k), b["t"]), still(grid(b["at"], 5.0)), 2.2, 60.0, 0.9, answer=1.0)
    burst = R.FIRST[2][0]
    if burst - 1 < end and start < burst + 55:
        add(at_times(screaming(), burst + 0.1), still((*R.spot("intrepid", -11.0, 0.5), 8.0)), 0.34, 60.0, 0.75, answer=0.35)
    for wave, lag in ((0.0, 9.0), (R.THIRD - 30.0, 0.0)):
        if start - BEFORE < wave + lag + 34 and end > wave + lag:
            add(guns(f"guns {wave}", wave + lag, 34.0), still((*R.spot("olga", -2.0, 0.0), 8.0)), 0.13, 60.0, 0.9, answer=0.5)
    if end > R.THIRD and start < R.THIRD + 900:
        if start - BEFORE < R.THIRD:
            add(at_times(magazine(), R.THIRD), still((*R.spot("olga", -26.0, 0.0), 4.0)), 3.4, 60.0, 0.8, answer=0.8)
        lit = max(R.THIRD + 0.8, start - BEFORE)
        add(at_times(fire(end - lit + 1), lit), still((*R.spot("olga", -26.0, 0.0), 6.0)), 0.30, 60.0, 0.9)
    if end > R.BOW - 18 and start < R.BOW + 16:
        add(at_times(going(), R.BOW - 18.0), still((*R.spot("olga", 6.0, 0.0), 6.0)), 0.75, 60.0, 0.6, answer=0.3)
    return out


def keep(path, x):
    """24-bit file. The loudest moment of the raid is allowed to be loud: each shot is only eased where it would clip."""
    peak = np.abs(x).max()
    y = np.tanh(x / 0.9) * 0.9 if peak > 0.85 else x
    s.save(path, y)
    return peak


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for q in R.SHOTS:
        if len(sys.argv) > 2 and q["shot"] not in sys.argv[2:]:
            continue
        x = shot(q)
        edge = round(0.04 * FS)
        x[:, :edge] *= ramp(np.arange(edge) / edge)
        x[:, -edge:] *= ramp(np.arange(edge) / edge)[::-1]
        print(q["shot"], "peak", round(20 * np.log10(keep(folder / f"{q['shot']}.wav", x) + 1e-9), 1), "dB, mean", round(20 * np.log10(np.sqrt((x**2).mean()) + 1e-9), 1), "dB", flush=True)
