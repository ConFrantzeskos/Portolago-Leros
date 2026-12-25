"""Portolago: the music and the sounds of the film, 48 kHz, 24-bit stereo.

    python score.py out.wav            everything
    python score.py out.wav --stems    also out-music.wav, out-nature.wav and out-effects.wav
    python score.py out.wav --part 50 70    only those seconds, for tuning

Times are given from the start of a shot, so the sound follows the cut in pipeline/vision/lago.py. The instruments
are those of sound.py, with a mandolin, an accordion, a clarinet, plucked strings and a skin drum made here.

One tune runs through the film. It is first a slow piano, then an Italian waltz for the evening walk, and at the
end, in the school court, the same notes counted in seven, which makes them a Greek dance.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pipeline/vision"))

import lago  # noqa: E402
import sound as s  # noqa: E402
from sound import FS, TAU, Bed, chamber, clock, distance, drift, hall, hertz, lowpass, nearby, ramp, seeded, within  # noqa: E402

AT, LONG = {}, {}
_now = 0.0
for _spec in lago.FILM:
    if _spec.get("under"):
        continue
    _join = _spec.get("join", 0)
    _now -= 0 if _join == "dip" else _join
    AT[_spec["shot"]], LONG[_spec["shot"]] = _now, _spec["seconds"]
    _now += _spec["seconds"]
END = _now  # of the pictures
LENGTH = END + 10.0


def at(shot, seconds=0.0):
    return AT[f"lago-{shot:02d}"] + seconds


SILENCE = at(30, 0.62), at(30, 2.4)  # after the siren: the only silence in the film


# The tune: two halves of eight bars in three-four. Notes and beats, one list to a bar, and the chord under each bar.
TUNE = [
    [("A4", 2), ("F4", 1)], [("D5", 2), ("A4", 1)], [("Bb4", 1), ("A4", 1), ("G4", 1)], [("Bb4", 2), ("D5", 1)],
    [("C#5", 2), ("A4", 1)], [("E5", 1), ("D5", 1), ("C#5", 1)], [("D5", 3)], [("A4", 1), ("Bb4", 1), ("B4", 1)],
    [("C5", 2), ("A4", 1)], [("F5", 2), ("C5", 1)], [("E5", 1), ("D5", 1), ("C5", 1)], [("Bb4", 2), ("C5", 1)],
    [("D5", 2), ("F5", 1)], [("E5", 1), ("D5", 1), ("Bb4", 1)], [("A4", 2), ("C#5", 1)], [("D5", 3)],
]  # fmt: skip
CHORDS = ["Dm", "Dm", "Gm", "Gm", "A7", "A7", "Dm", "A7", "F", "F", "C7", "C7", "Bb", "Gm", "A7", "Dm"]
SPELL = {  # bass, fifth in the bass, and the notes above
    "Dm": ("D2", "A2", "F3 A3 D4"), "Gm": ("G2", "D3", "G3 Bb3 D4"), "A7": ("A2", "E2", "G3 A3 C#4"), "F": ("F2", "C3", "F3 A3 C4"),
    "C7": ("C3", "G2", "E3 G3 Bb3"), "Bb": ("Bb2", "F2", "F3 Bb3 D4"), "D": ("D2", "A2", "F#3 A3 D4"),
}  # fmt: skip


# Instruments ------------------------------------------------------------------------------------------------


def pluck(rng, note, loud=1.0, hold=1.5, bright=0.5, place=0.18, body=((110, 0.5, 0.05), (205, 0.7, 0.045), (390, 0.35, 0.03))):
    """A plucked string over a small wooden box. bright runs from a gut bass to a wire mandolin."""
    f = hertz(note) * rng.uniform(0.9992, 1.0008)
    t = clock(hold + 0.35)
    y = np.zeros(len(t))
    for h in range(1, 28):
        if f * h > 11000:
            break
        g = abs(np.sin(np.pi * h * place)) / h ** (2.05 - bright) * rng.uniform(0.85, 1.1)
        fall = 1.1 + 0.0016 * f + (h - 1) ** 1.25 * (0.95 - 0.55 * bright) + 0.10 * h
        y += g * np.sin(TAU * f * h * np.sqrt(1 + (0.00004 + 0.00006 * bright) * h * h) * t + rng.uniform(-0.3, 0.3)) * np.exp(-fall * t)
    m = 4800
    snap = rng.standard_normal(m, dtype="f") * np.exp(-np.arange(m) / FS / 0.003)
    y[:m] += 0.10 * bright * lowpass(snap, 5200, 1)
    for f0, g, tail in body:
        y[:m] += 0.05 * g * np.sin(TAU * f0 * t[:m]) * np.exp(-t[:m] / tail)
    return (y * loud * ramp(t / 0.0012) * ramp((hold + 0.35 - t) / 0.35)).astype("f")


def tremolo(rng, note, seconds, loud=1.0):
    """A mandolin holds a note by striking its pair of strings a dozen times a second."""
    out = np.zeros(round((seconds + 0.6) * FS), "f")
    t, k = 0.0, 0
    while t < seconds - 0.03:
        swell = loud * (0.62 + 0.38 * np.sin(np.pi * min(1, (t + 0.08) / seconds) ** 0.8)) * rng.uniform(0.82, 1.1) * (1.0 if k % 2 == 0 else 0.86)
        for cents in (-3.0, 2.4):
            y = pluck(rng, hertz(note) * 2 ** (cents / 1200), swell * 0.6, 0.5, 0.85, 0.13, ((290, 0.4, 0.03), (520, 0.5, 0.02)))
            i = round(t * FS)
            m = min(len(y), len(out) - i)
            out[i : i + m] += y[:m]
        t += rng.normal(1 / 12.5, 0.004) if seconds > 0.35 else 1.0
        k += 1
    return out


def reeds(rng, note, seconds, loud=1.0, wet=5.0, dull=2600):
    """An accordion: two free reeds to each note, a few cents apart, so that they beat; the bellows never quite even."""
    f, t = hertz(note), clock(seconds + 0.12)
    push = ramp(t / 0.055) * ramp((seconds + 0.12 - t) / 0.12) * (1 + 0.07 * drift(t, 1.3, rng) + 0.05 * drift(t, 5, rng))
    y = np.zeros(len(t))
    for cents, g in ((0, 1.0), (wet, 0.8)):
        step = f * 2 ** ((cents + 0.8 * drift(t, 0.7, rng)) / 1200) / FS
        phase = np.cumsum(step) + rng.uniform()
        for h in range(1, int(min(24, 9000 / f)) + 1):
            y += g * np.cos(TAU * h * phase + 0.4 * h) * h**-1.05 * (1.25 if h in (2, 3) else 1.0)
    return (lowpass((y * push).astype("f"), dull, 1) * loud * 0.32).astype("f")


def clarinet(rng, note, seconds, loud=1.0, slide=None, grace=None):
    """A clarinet: odd partials, breath, a vibrato that arrives late, and if asked a slide or a quick turn into the note."""
    f, t = hertz(note), clock(seconds + 0.09)
    cents = 1.6 * drift(t, 0.8, rng) + 14 * ramp((t - 0.35) / 0.5) * np.sin(TAU * np.cumsum(5.1 * (1 + 0.05 * drift(t, 1.2, rng))) / FS)
    if slide:
        cents = cents - slide * 100 * (1 - ramp(t / 0.11))
    if grace:
        cents = cents + np.where((t > 0.05) & (t < 0.12), grace * 100.0, 0.0)
        cents = np.convolve(np.pad(cents, 240, mode="edge"), np.ones(481) / 481, "valid")
    phase = np.cumsum(f * 2 ** (cents / 1200)) / FS
    air = ramp(t / 0.035) * ramp((seconds + 0.09 - t) / 0.08) * (1 + 0.06 * drift(t, 2, rng)) * (0.8 + 0.2 * np.sin(np.pi * np.clip(t / max(seconds, 0.1), 0, 1)))
    y = np.zeros(len(t))
    for h in range(1, 19):
        if f * h > 9500:
            break
        g = (h**-1.25 if h % 2 else 0.16 * h**-0.8) * np.exp(-((f * h / 3900) ** 2) * 0.8)
        y += g * np.sin(TAU * h * phase + 0.2 * h) * air ** (1 + 0.12 * h)
    breath = lowpass(rng.standard_normal(len(t), dtype="f"), 2600, 1) * 0.012 * air
    return ((y + breath) * loud * 0.6).astype("f")


def drum(rng, loud=1.0, low=True):
    """A skin drum struck by hand: a bending low note, or the dry tap of the rim."""
    t = clock(0.5 if low else 0.16)
    if low:
        y = np.sin(TAU * np.cumsum(78 + 34 * np.exp(-t / 0.03)) / FS) * np.exp(-t / 0.14) + 0.35 * np.sin(TAU * 168 * t) * np.exp(-t / 0.06)
    else:
        y = 0.5 * np.sin(TAU * 410 * t) * np.exp(-t / 0.02) + 0.35 * np.sin(TAU * 910 * t) * np.exp(-t / 0.012)
    skin = lowpass(rng.standard_normal(len(t), dtype="f"), 1600 if low else 5000, 1) * np.exp(-t / 0.012) * 0.5
    return ((y + skin) * loud * ramp(t / 0.001) * ramp((t[-1] - t) / 0.03)).astype("f")


# The tune, three ways ---------------------------------------------------------------------------------------


def slowly(first, bars, pace, chords=True, octave=0):
    """The tune for the piano, one player, as (time, note, loudness, hold) from the first beat. pace is seconds a beat."""
    out, t = [], 0.0
    up = lambda n: n if not octave else n[:-1] + str(int(n[-1]) + octave)
    for b in range(first, first + bars):
        for k, (note, beats) in enumerate(TUNE[b]):
            out.append((t + 0.0, up(note), 0.95 if k == 0 else 0.78, beats * pace + 0.5))
            if chords and k == 0:
                low, fifth, above = SPELL[CHORDS[b]]
                out.append((t + 0.02, low if (b - first) % 2 == 0 else fifth, 0.62, 3 * pace + 0.6))
                out += [(t + pace + 0.02 * i, n, 0.34, 2 * pace) for i, n in enumerate(above.split()[:2])]
                out.append((t + 2 * pace + 0.01, above.split()[2], 0.30, pace))
            t += beats * pace
    return out


def waltz(seconds, rng, first=0, bars=16, pace=0.40, lead="mandolin", band=1.0, room=None):
    """The evening walk: mandolin or accordion on the tune, accordion chords after the beat, a plucked bass before it."""
    bed, t = Bed(seconds), 0.12
    for b in range(first, first + bars):
        low, fifth, above = SPELL[CHORDS[b % 16]]
        lilt = [0, pace * 0.97, pace * 2.02]
        bed.put(t, pluck(rng, low if b % 2 == 0 else fifth, 0.95 * band, 0.62, 0.12, 0.28, ((68, 1.0, 0.08), (112, 0.8, 0.06))), -0.12)
        for beat in (1, 2):
            for i, n in enumerate(above.split()):
                bed.put(t + lilt[beat] + 0.006 * i, reeds(rng, n, pace * 0.52, 0.17 * band, 6), 0.34)
        x = 0.0
        for note, beats in TUNE[b % 16]:
            hold = beats * pace
            when = t + x + rng.normal(0, 0.006)
            if lead == "mandolin":
                bed.put(when, tremolo(rng, note, hold * 0.98, 0.9), -0.25)
            else:
                bed.put(when, reeds(rng, note, hold * 0.95, 0.42, 9, 3400), 0.05)
            x += hold
        t += 3 * pace
    return bed.heard(room or hall(), 0.7)


def syrtos(seconds, rng, pace=0.158, rounds=(0, 16), start=0.1):
    """The same notes in seven, long, short, short: clarinet, plucked strings and a drum. The last time through it turns to the major."""
    bed, t, b = Bed(seconds), start, rounds[0]
    lengths = {(2, 1): [(0, 5), (5, 2)], (1, 1, 1): [(0, 3), (3, 2), (5, 2)], (3,): [(0, 7)]}
    sharp = lambda n, major: n.replace("F", "F#").replace("Bb", "B") if major else n
    while b < rounds[1] and t < seconds - 0.4:
        major = b >= 24
        name = CHORDS[b % 16]
        if major:
            name = {"Dm": "D", "F": "D", "Bb": "D"}.get(name, name)
        low, fifth, above = SPELL[name]
        full = min(1.0, 0.45 + 0.09 * (b - rounds[0]))
        for eighth, g in ((0, 1.0), (3, 0.6), (5, 0.7)):
            bed.put(t + eighth * pace + rng.normal(0, 0.004), drum(rng, 0.62 * g * full, eighth == 0 or (eighth == 5 and b % 2 == 1)), 0.1)
            bed.put(t + eighth * pace, pluck(rng, low if eighth == 0 else fifth, 0.6 * g * full, 0.5, 0.25, 0.22), -0.3)
        for eighth in (1.5, 3, 4, 5, 6):
            for i, n in enumerate(above.split()):
                bed.put(t + eighth * pace + 0.009 * i, pluck(rng, n, 0.30 * full * (1.15 if eighth in (3, 5) else 0.8), 0.34, 0.72, 0.15), 0.28)
        beats = tuple(x for _, x in TUNE[b % 16])
        for k, ((note, _), (when, long)) in enumerate(zip(TUNE[b % 16], lengths[beats])):
            y = clarinet(rng, sharp(note, major), long * pace * 0.97, 0.62, slide=1 if k == 0 and b % 4 == 0 else None, grace=2 if long >= 5 and b % 2 else None)
            bed.put(t + when * pace + rng.normal(0, 0.005), y, -0.05)
        t += 7 * pace
        b += 1
    return bed.heard(s.court(), 0.6)


# The score ----------------------------------------------------------------------------------------------------


def score():
    cue = s.cue

    def play(name, start, items, level, end=None, room=None, after=None, edge=(0.01, 0.8)):
        """Piano. items are timed from start."""
        end = end or start + max(t + h for t, _, _, h in items) + 1.5

        def make(rng):
            x = s.piano(end - start, [(max(0, t + rng.normal(0, 0.011)), n, g, h) for t, n, g, h in items], rng, room() if room else None, 1.0)
            return after(x) if after else x

        cue(name, "music", start, end, make, level, edge)

    def draw(name, start, end, lines, level, edge=(0.3, 0.8)):
        """Strings. lines are (note, from, to, loudness), timed from start."""
        cue(name, "music", start, end, lambda rng: s.strings(end - start, lines, rng), level, edge)

    def air(name, start, end, make, level, edge=(0.5, 0.5)):
        cue(name, "nature", start, end, lambda rng: make(end - start, rng), level, edge)

    def do(name, start, end, make, level, edge=(0.02, 0.2)):
        cue(name, "effects", start, end, make, level, edge)

    def steps(name, shot, t0, t1, level, pan=(0.0, 0.0), floor="tile", room=None, near=(1.0, 1.0), pace=104, weight=0.8):
        """Someone walking through a shot."""

        def make(rng):
            bed = Bed(t1 - t0 + 0.6)
            s.walk(bed, rng, 0.15, t1 - t0, pan, pace, floor, weight, 1.0, near)
            return bed.dry + within(bed.dry, room()) if room else nearby(bed.dry, 7, 0.35, 0.2)

        do(name, at(shot, t0), at(shot, t1 + 0.6), make, level)

    loggia = lambda: chamber("loggia", (3.4, 24, 4.2), 0.9, away=3, bright=0.5, level=-4)
    corridor = lambda: chamber("corridor", (2.6, 30, 4), 1.7, away=5, bright=0.45, level=-1)

    # Before: water, reeds, one line of the tune
    air("the bay before light", 0, at(4, 9), lambda n, r: s.surf(n, r, 0.8), [(0, -40), (at(2), -41), (at(2, 3), -50), (at(3, 6), -52), (at(4, 1), -40), (at(4, 8), -44), (at(4, 9), -60)], (0.5, 0.8))
    cue("low D", "music", 1.0, at(5, 2), lambda r: s.drone(at(5, 2) - 1.0, [("D2", 1.0), ("A2", 0.6)], r), [(1, -80), (5, -45), (at(4, 2), -40), (at(4, 8), -46), (at(5, 2), -80)], (2, 2))
    play("the first notes", 3.6, [(0, "A4", 0.8, 3.4), (1.9, "F4", 0.62, 2.2), (2.9, "D5", 0.85, 4.4)], -31)
    air("reeds", at(2) - 1, at(3, 1.5), lambda n, r: s.grass(n, r) * 0.7 + s.eucalyptus(n, r, 0.35, 0.5), [(at(2) - 1, -62), (at(2, 1.5), -39), (at(3, 0), -42), (at(3, 1.5), -70)], (0.6, 0.8))
    air("water among the reeds", at(2) - 0.5, at(3, 0.8), lambda n, r: s.slipway(n, r), -44, (0.8, 0.8))
    air("eucalyptus", at(3) - 0.8, at(4, 2), lambda n, r: s.eucalyptus(n, r, 1.0), [(at(3) - 0.8, -64), (at(3, 1), -38), (at(3, 6.5), -39), (at(4, 2), -72)], (0.6, 0.9))
    play("the tune, alone", at(3, 0.6), slowly(0, 5, 0.92, chords=False), [(at(3), -29), (at(5), -29)], end=at(4, 8.4))
    draw("under the title", at(4, 0.6), at(5, 1), [("D3", 0, 8.6, 0.9), ("A3", 0.4, 8.6, 0.8), ("F4", 1.4, 8.2, 0.5)], [(at(4), -38), (at(4, 4), -31), (at(4, 8), -36), (at(5, 1), -60)], (1.5, 1.2))

    # Ambition
    air("slipway at Lepida", at(5), at(6, 0.4), lambda n, r: s.surf(n, r, 0.6), -43, (0.5, 0.5))

    def flying(rng):
        """An inline engine of about a thousand horsepower going over: the beat of its airscrew, falling in pitch as it passes."""
        n = LONG["lago-05"] + 5.0
        t = clock(n)
        close = 6.8  # seconds in, when it is nearest
        along = (t - close) * 27.0
        away = np.sqrt(along**2 + 26.0**2)
        speed = along * 27.0 / away
        f = 27.3 * (1 + 0.004 * drift(t, 0.5, rng)) * 340 / (340 + speed)
        phase = np.cumsum(f) / FS
        y = np.zeros(len(t))
        for h in range(1, 60):
            y += np.cos(TAU * h * 3 * phase + rng.uniform(0, TAU)) * h**-0.72 * np.exp(-h * 82 / 2100) * (1 + 0.3 * drift(t, 6, rng))
            y += 0.35 * np.cos(TAU * h * 1.0 * phase + rng.uniform(0, TAU)) * h**-0.9
        wash = lowpass(rng.standard_normal(len(t), dtype="f"), 900, 1) * (0.7 + 0.3 * np.cos(TAU * 3 * phase))
        y = (y / np.std(y) + 0.9 * wash / np.std(wash)) * (26.0 / away) ** 1.05
        far = lowpass(y.astype("f"), 420, 1)
        k = np.clip(26.0 / away * 1.3, 0, 1) ** 1.2
        y = far * (1 - k) + y * k
        pan = np.clip(-along / 90, -0.8, 0.8) * -1
        return np.stack([y * np.sqrt(0.5 - 0.5 * pan), y * np.sqrt(0.5 + 0.5 * pan)]).astype("f")

    do("flying boat", at(5), at(6, 5), flying, [(at(5), -34), (at(5, 6.8), -24), (at(6, 1), -33), (at(6, 5), -58)], (0.6, 1.5))
    air("water going by", at(6), at(7, 0.5), lambda n, r: s.surf(n, r, 1.1, 0.5, (2.4, 3.8)), [(at(6), -36), (at(6, 8), -36), (at(6, 13), -50), (at(7, 0.5), -60)], (0.3, 0.5))
    air("wind over the water", at(6), at(7, 11), lambda n, r: s.wind(n, r, 0.15, 0.4), [(at(6), -46), (at(6, 9), -40), (at(6, 14), -44), (at(7, 11), -52)], (0.4, 0.6))
    play("promise", at(6, 0.4), slowly(8, 8, 0.70), [(at(6), -30), (at(6, 8), -25), (at(7, 6), -29)], end=at(7, 10.4))
    draw("the town rises", at(6, 0.4), at(7, 9.5), [("F3", 0, 4.4, 0.8), ("A3", 0, 4.4, 0.7), ("C4", 0.2, 8.6, 0.8), ("G3", 4.2, 8.6, 0.7), ("E4", 4.4, 8.4, 0.6), ("Bb3", 8.4, 12.8, 0.8), ("D4", 8.4, 12.8, 0.8), ("F4", 8.6, 10.8, 0.7), ("A3", 12.6, 14.9, 0.8), ("C#4", 12.6, 14.9, 0.7), ("D3", 14.7, 22, 0.9), ("A3", 14.9, 22, 0.8), ("F4", 14.9, 21.5, 0.6)], [(at(6), -40), (at(6, 7), -29), (at(6, 13), -26), (at(7, 5), -33), (at(7, 9.5), -50)], (1.0, 1.5))
    do("ranks of boots", at(7, 0.3), at(7, 10.8), lambda r: distance(s.boots(10.5, r, 112), 55, r), -41, (0.6, 0.8))

    # The island itself, under everything: far water and moving air, so that no cut ever falls into a hole
    air("the island", at(7), at(26, 1.5), lambda n, r: s.tone(s.surf(n, r, 0.5, 0.3, (3.5, 7.0)), [(60, 0), (700, 0), (2500, -9), (9000, -24)]) + 1.4 * s.wind(n, r, 0.0, 0.35), -47, (3.0, 1.5))
    air("the island, later", at(30, 2.4), at(42, 1), lambda n, r: s.tone(s.surf(n, r, 0.5, 0.3, (3.5, 7.0)), [(60, 0), (700, 0), (2500, -9), (9000, -24)]) + 1.4 * s.wind(n, r, 0.0, 0.35), -47, (2.0, 1.5))

    # The town
    air("morning", at(8) - 0.5, at(12, 8), lambda n, r: s.wind(n, r, 0.08, 0.3), -52, (0.8, 0.5))
    steps("her steps in the loggia", 8, 0.6, 9.4, -30, (-0.05, 0.05), "tile", loggia, (1.0, 0.75), 108, 0.6)
    play("a dance from upstairs", at(8, 0.8), slowly(0, 16, 0.52), [(at(8), -36), (at(9, 5), -38), (at(10, 6), -46)], end=at(10, 8), after=lambda x: lowpass(x, 1500, 1))
    do("billiards", at(8, 5.6), at(8, 9.2), lambda r: _balls(3.6, r, loggia()), -41)
    air("the quay by the square", at(9), at(10), lambda n, r: s.surf(n, r, 0.3), -48, (0.3, 0.3))
    do("a small car goes by", at(9, 0.2), at(10, 0.8), lambda r: _car(7.6, r, 3.4, 9.0), [(at(9), -44), (at(9, 3.4), -33), (at(10, 0.8), -50)], (0.5, 0.5))
    steps("two officers", 9, 0.4, 6.8, -40, (-0.4, 0.1), "tile", None, (1, 1), 112, 1.0)
    steps("her steps in the street", 10, 0.3, 12.6, -31, (0.1, 0.0), "tile", lambda: chamber("street", (11, 60, 9), 0.6, away=5, bright=0.6, level=-9), (1, 0.8), 108, 0.6)
    steps("sailors in the street", 10, 0.8, 9.0, -38, (-0.3, 0.5), "tile", None, (0.5, 1.0), 116, 1.0)
    do("a shutter goes up", at(10, 2.0), at(10, 6.0), lambda r: nearby(_one(4.0, 0.3, s.shutter(r, True), 0.4), 11, 0.4, 0.4), -38)
    do("work going on", at(10, 1), at(12, 7), lambda r: s.building(at(12, 7) - at(10, 1), r), [(at(10, 1), -58), (at(10, 5), -50), (at(12, 6), -52), (at(12, 7), -66)], (0.8, 0.8))
    air("swifts over the street", at(10, 6), at(12, 3), lambda n, r: s.swifts(n, r, [(2.1, 3, 1), (8.8, 2, -1)], close=40), -45, (0.1, 0.4))
    do("clock", at(12, 0.0), at(12, 8.0), lambda r: _clock(8.0, r), -36, (0.1, 0.6))
    ring = lambda: s.market_ring()
    cue("waltz, from a wireless in the market", "music", at(13) - 0.2, at(14, 6.8), lambda r: within(lowpass(waltz(at(14, 6.8) - at(13) + 0.2, r, 0, 15, 0.42, "accordion"), 2300, 1), ring()) * 1.4 + 0.4 * lowpass(waltz(at(14, 6.8) - at(13) + 0.2, seeded("again"), 0, 15, 0.42, "accordion"), 1800, 1), [(at(13) - 0.2, -50), (at(13, 4), -33), (at(14, 3), -31), (at(14, 6.8), -44)], (1.2, 0.3))
    steps("her steps in the ring", 13, 0.2, 11.8, -30, (0.05, -0.05), "tile", ring, (1, 0.9), 108, 0.6)
    air("swifts in the ring", at(13, 2), at(14, 7), lambda n, r: s.swifts(n, r, [(1.9, 3, 1), (7.2, 3, -1), (12.0, 3, 1)], ring(), 0.8, 15), -41, (0.1, 0.3))
    steps("sailors in the ring", 14, 0.1, 6.6, -33, (-0.5, 0.4), "tile", ring, (1, 1), 114, 1.0)
    do("children running", at(15, 0.4), at(15, 10.8), lambda r: s.running(10.4, r, [(0.2, 9.8, -0.5, 0.5, 208, 0.5, 1.0), (0.9, 10.0, 0.4, -0.5, 216, 0.4, 0.9), (1.6, 9.5, 0.0, 0.3, 200, 0.4, 0.8)], s.court()), -33)
    play("school", at(15, 0.8), slowly(8, 4, 0.72, chords=False, octave=1), -33, end=at(16, 1.5), room=s.court)
    air("swifts over the court", at(15, 5), at(15, 11), lambda n, r: s.swifts(n, r, [(2.6, 4, 1)], s.court(), 0.6, 20), -41, (0.1, 0.3))
    air("afternoon", at(15), at(19, 6), lambda n, r: s.wind(n, r, 0.1, 0.3), -52, (0.5, 0.4))
    steps("boots on the square", 16, 0.3, 7.6, -35, (-0.2, 0.5), "tile", None, (0.7, 1.0), 110, 1.3)
    cue("brass and pomp, far off", "music", at(16, 0.2), at(17, 0.6), lambda r: s.metal(8.4, [("D3", 0.4, 7.2, 2.2, -0.2), ("A3", 2.0, 7.4, 2.4, 0.2)], r), -40, (0.4, 0.8))
    air("garden leaves", at(17), at(19, 0.5), lambda n, r: s.eucalyptus(n, r, 0.8, 0.45), -40, (0.4, 0.6))
    play("houses", at(17, 0.4), slowly(0, 8, 0.66), -31, end=at(19, 5.0))
    do("pigeons", at(17, 1.6), at(18, 5), lambda r: _two(9.0, s.pigeon(r), 0.4, 0.5, s.pigeon(r), 5.6, 0.3), -45)
    do("kitchen tap and a clock", at(19, 0.1), at(19, 5.9), lambda r: _kitchen(5.8, r), -42, (0.2, 0.2))

    # The evening walk
    do("the watch goes ashore", at(20, 0.4), at(21, 1.0), lambda r: nearby(s.boots(at(21, 1.0) - at(20, 0.4), r, 116), 20, 0.4, 0.2), [(at(20), -44), (at(20, 6), -32), (at(20, 11), -36), (at(21, 1), -60)], (0.5, 0.8))
    air("air over the parade ground", at(20), at(21, 6), lambda n, r: s.wind(n, r, 0.1, 0.3), -50, (0.4, 0.5))
    cue("one mandolin", "music", at(21, 0.4), at(22, 1.4), lambda r: _mandolin(at(22, 1.4) - at(21, 0.4), r, 7, 1), -36, (0.1, 0.6))
    evening = at(24, 1.5) - at(22, 0.0)
    cue("the evening waltz", "music", at(22, 0.0), at(24, 1.5), lambda r: waltz(evening, r, 0, int(evening / 1.17), 0.39), [(at(22), -34), (at(22, 4), -25), (at(23, 5), -25), (at(24, 1.5), -42)], (0.3, 1.4))
    draw("the evening waltz, strings", at(22, 9.0), at(24, 0.6), [("D4", 0, 4.6, 0.7), ("A3", 0, 4.6, 0.7), ("D4", 4.6, 7.0, 0.8), ("Bb3", 4.6, 7.0, 0.7), ("C#4", 7.0, 9.4, 0.7), ("A3", 7.0, 9.4, 0.7), ("F4", 9.4, 14.6, 0.7), ("A3", 9.4, 14.6, 0.7)], [(at(22, 9), -44), (at(22, 14), -31), (at(23, 5), -31), (at(24, 0.6), -50)], (1.0, 1.2))
    air("evening quay", at(22), at(24, 0.6), lambda n, r: s.surf(n, r, 0.8), -41, (0.6, 0.6))
    do("many feet", at(22, 0.2), at(23, 0.4), lambda r: _crowd(at(23, 0.4) - at(22, 0.2), r, 9), -36, (1.0, 0.8))
    air("swifts, last light", at(22, 2), at(23, 5), lambda n, r: s.swifts(n, r, [(3.0, 3, 1), (11.0, 3, -1), (17.5, 2, 1)], close=45), -44, (0.2, 0.5))
    do("the projector", at(24, 0.4), at(25, 1.0), lambda r: distance(s.projector(at(25, 1.0) - at(24, 0.4), r), 18, r), -41, (0.8, 0.8))
    do("feet on the cinema steps", at(24, 0.2), at(24, 8.6), lambda r: _crowd(8.4, r, 5), -39, (0.4, 0.8))
    cue("serenade", "music", at(24, 5.0), at(26, 0.6), lambda r: distance(_mandolin(at(26, 0.6) - at(24, 5.0), r, 8, 8, 0.55), 26, r), [(at(24, 5), -48), (at(25, 1), -34), (at(25, 6), -36), (at(26, 0.6), -60)], (0.6, 0.8))
    air("night air", at(24), at(25, 7), lambda n, r: s.wind(n, r, 0.05, 0.2), -52, (0.5, 0.2))

    # War. From here there is no beat until the dance.
    air("wind round the church", at(26, 0.2), at(27, 2), lambda n, r: s.wind(n, r, 1.0, 0.55), [(at(26), -50), (at(26, 3), -40), (at(27, 2), -58)], (0.6, 0.8))
    cue("low E", "music", at(26, 0.4), at(28, 0.5), lambda r: s.drone(at(28, 0.5) - at(26, 0.4), [("E1", 1.0), ("E2", 0.9)], r), [(at(26), -60), (at(26, 4), -36), (at(27, 3), -44), (at(28, 0.5), -70)], (2, 1))
    do("bombers a long way up", at(26, 0.6), at(27, 0.5), lambda r: _raid(at(27, 0.5) - at(26, 0.6), r), [(at(26, 0.6), -54), (at(26, 5), -36), (at(27, 0.5), -48)], (1.5, 1.2))
    air("evening, the empty square", at(27), at(28), lambda n, r: s.surf(n, r, 0.5), -44, (0.8, 0.2))
    do("bells over the hill", at(27, 0.8), at(28, 3.0), lambda r: _bells(at(28, 3.0) - at(27, 0.8), r), [(at(27, 0.8), -44), (at(27, 4), -31), (at(27, 8.8), -34), (at(28, 3.0), -60)], (0.3, 1.6))
    steps("two armies in the ring", 28, 0.1, 7.8, -33, (-0.5, 0.4), "tile", ring, (1, 1), 118, 1.5)
    steps("two armies in the ring, others", 28, 0.5, 7.6, -37, (0.5, -0.3), "tile", ring, (1, 0.7), 111, 1.3)
    air("wind in the ring", at(28), at(29), lambda n, r: s.wind(n, r, 0.8, 0.5), -44, (0.3, 0.3))
    air("quay, a fine morning", at(29), at(31), lambda n, r: s.surf(n, r, 1.0, 0.5, (2.6, 4.2)), [(at(29), -36), (at(29, 7), -36), (at(30, 1), -44), (at(31), -44)], (0.3, 0.3))
    play("basil", at(29, 0.8), [(0, "A4", 0.7, 2.2), (1.5, "F4", 0.55, 1.4), (2.3, "D5", 0.75, 3.0), (4.4, "A4", 0.5, 3.0)], -31, end=at(30, 1.0))
    do("siren", at(29, 7.0), at(30, 0.6), lambda r: distance(s.siren(at(30, 0.6) - at(29, 7.0), r), 130, r), -36, (0.4, 0.02))
    do("one halyard", at(30, 2.6), at(30, 9.0), lambda r: s.halyards(6.4, r, [(0.5, 2, 1.0), (4.1, 1, 0.7)], 0.985, 0.25, 22), -38, (0.01, 0.6))
    steps("a nurse", 31, 0.3, 8.6, -33, (0, 0), "tile", corridor, (1.0, 0.45), 112, 0.6)
    air("corridor", at(31), at(32, 0.6), lambda n, r: lowpass(s.wind(n, r, 0.0, 0.25), 260, 1), -50, (0.3, 0.6))
    cue("ward", "music", at(31, 0.6), at(33), lambda r: s.metal(at(33) - at(31, 0.6), [("E4", 0.4, 6.5, 2.4, 0.2), ("F4", 5.0, 11.5, 3.0, -0.2), ("B3", 9.5, 16.0, 3.0, 0.1)], r), -38, (0.5, 1.2))
    do("engines beyond the hill", at(32), at(33, 2), lambda r: _raid(at(33, 2) - at(32), r), [(at(32), -50), (at(32, 5), -34), (at(33, 2), -60)], (1.2, 1.5))
    air("dawn wind", at(32), at(34), lambda n, r: s.wind(n, r, 0.6, 0.5), -42, (0.6, 0.4))
    do("the halyard and the flag", at(33, 0.4), at(34), lambda r: _flag(at(34) - at(33, 0.4), r), [(at(33, 0.4), -40), (at(33, 3), -31), (at(34), -36)], (0.3, 0.2))
    draw("coming down", at(33, 0.8), at(34, 0.5), [("A3", 0.2, 7.6, 0.8), ("C4", 1.2, 7.6, 0.7), ("E4", 2.6, 7.4, 0.55), ("D3", 4.6, 8.0, 0.7)], -33, (1.2, 0.6))
    do("the third army", at(34, 0.0), at(35, 0.2), lambda r: within(s.boots(at(35, 0.2) - at(34), r, 112), ring()) + 0.5 * nearby(s.boots(at(35, 0.2) - at(34), seeded("third"), 112), 9, 0.4, 0.0), [(at(34), -42), (at(34, 3), -31), (at(34, 6.5), -33), (at(35, 0.2), -60)], (0.3, 0.8))
    cue("a reed", "music", at(35, 0.6), at(36, 3.4), lambda r: s.reed(at(36, 3.4) - at(35, 0.6), [("D4", 0.2, 2.2, 0.8), ("F4", 2.3, 3.6, 0.95), ("E4", 3.7, 5.2, 0.9), ("A3", 5.4, 9.6, 0.8)], r), -33, (0.05, 0.8))
    air("a lane, late", at(35), at(36, 0.5), lambda n, r: s.pines(n, r, 0.5), -43, (0.6, 0.6))
    air("where the wing was", at(36), at(37), lambda n, r: s.wind(n, r, 0.9, 0.5), [(at(36), -46), (at(36, 6), -39), (at(37), -48)], (0.6, 0.4))
    do("a tile falls", at(36, 5.0), at(36, 7.5), lambda r: nearby(_one(2.5, 0.6, s.roof_tile(r), 0.2), 20, 0.4, 0.3), -40)

    # After
    air("the ring again", at(37), at(38, 0.6), lambda n, r: s.swifts(n, r, [(1.8, 3, 1), (5.6, 3, -1)], ring(), 0.8, 14), -39, (0.2, 0.5))
    do("a child in the ring", at(37, 0.6), at(37, 7.8), lambda r: s.running(7.2, r, [(0.2, 6.6, 0.5, -0.6, 206, 0.6, 1.0), (0.9, 6.9, 0.6, -0.4, 212, 0.5, 0.9)], ring()), -34)
    play("Lakki", at(37, 0.5), [(0, "F3", 0.5, 6), (0.03, "C5", 0.9, 1.9), (1.5, "A4", 0.7, 1.0), (2.2, "F5", 0.95, 2.4), (3.7, "C5", 0.7, 2.6), (4.0, "A3", 0.4, 2.5)], -28, end=at(38, 1.2))
    air("barracks", at(38), at(39), lambda n, r: lowpass(s.wind(n, r, 0.1, 0.4), 340, 1), -46, (0.6, 0.6))
    do("a door", at(38, 6.4), at(38, 9.4), lambda r: within(_one(3.0, 0.2, s.door(r, 1.2), 0.1), corridor()), -40)
    cue("the barracks", "music", at(38, 0.8), at(39, 1.0), lambda r: s.metal(at(39, 1.0) - at(38, 0.8), [("D4", 0.4, 6.0, 3.0, 0.2), ("D#4", 4.2, 9.6, 3.0, -0.2)], r), -39, (0.6, 1.0))
    play("a school on paper", at(39, 0.6), slowly(8, 4, 0.74), -30, end=at(40, 1.0))
    air("cicadas far off, leaves", at(39), at(40, 0.5), lambda n, r: s.eucalyptus(n, r, 0.6, 0.45), -43, (0.6, 0.6))
    air("the square at dusk", at(40), at(41, 0.3), lambda n, r: s.surf(n, r, 0.5), -44, (0.6, 0.5))
    do("the projector again", at(40, 0.4), at(41), lambda r: distance(s.projector(at(41) - at(40, 0.4), r), 14, r), -40, (0.8, 0.6))
    cue("the waltz, from the hotel", "music", at(40, 0.2), at(41, 0.4), lambda r: lowpass(waltz(at(41, 0.4) - at(40, 0.2), r, 12, 7, 0.42), 2600, 1), -33, (0.5, 1.0))
    dance = at(42, 4.0) - at(41, 0.2)
    cue("the dance", "music", at(41, 0.2), at(42, 4.0), lambda r: syrtos(dance, r, 0.150, (0, int((dance - 1.0) / (7 * 0.150)))), [(at(41, 0.2), -30), (at(41, 5), -23), (at(41, 13), -25), (at(42, 1), -33), (at(42, 4), -60)], (0.02, 2.0))
    do("dancing feet", at(41, 0.2), at(42), lambda r: within(_crowd(at(42) - at(41, 0.2), r, 10, 132), s.court()), [(at(41, 0.2), -35), (at(41, 6), -40), (at(42), -60)], (0.3, 1.5))
    air("the bay at night", at(42) - 1.0, END + 6, lambda n, r: s.surf(n, r, 0.9), [(at(42) - 1, -52), (at(42, 2), -38), (END, -41), (END + 6, -70)], (0.8, 2.0))
    play("home", at(42, 3.0), slowly(12, 4, 1.02), [(at(42), -30), (END, -30), (END + 7, -34)], end=END + 8.5)
    draw("home, strings", at(42, 3.0), END + 6, [("Bb3", 0, 3.2, 0.7), ("D4", 0, 3.2, 0.6), ("G3", 3.0, 6.3, 0.7), ("Bb3", 3.0, 6.3, 0.6), ("A3", 6.1, 9.3, 0.7), ("E4", 6.1, 9.3, 0.5), ("D3", 9.2, 14, 0.9), ("A3", 9.2, 14, 0.8), ("F#4", 9.6, 13.6, 0.55)], [(at(42, 3), -42), (END, -34), (END + 6, -56)], (1.5, 2.5))


# Small scenes -------------------------------------------------------------------------------------------------


def _one(seconds, when, x, pan):
    bed = Bed(seconds)
    bed.put(when, x, pan)
    return bed.dry


def _two(seconds, a, ta, pa, b, tb, pb):
    bed = Bed(seconds)
    bed.put(ta, a, pa)
    bed.put(tb, b, pb)
    return nearby(bed.dry, 14, 0.4, 0.2)


def _balls(seconds, rng, room):
    bed = Bed(seconds)
    for when, g in ((0.3, 1.0), (1.05, 0.6), (2.4, 0.45)):
        bed.put(when, s.ball(rng), 0.5, g)
    return lowpass(within(bed.dry, room), 2400, 1)


def _clock(seconds, rng):
    bed = Bed(seconds)
    for k in range(int(seconds)):
        bed.put(k + 0.2, s.tick(rng, k % 2 == 1, 0.8), 0.0, rng.uniform(0.86, 1.08))
    return bed.dry + 0.6 * within(bed.dry, chamber("tower", (4, 4, 5), 0.8, away=1.5, bright=0.6, level=-4))


def _kitchen(seconds, rng):
    bed = Bed(seconds)
    for k in range(int(seconds) + 1):
        bed.put(k * 1.0 + 0.1, lowpass(s.tick(rng, k % 2 == 1, 0.2), 1800, 1), 0.4, 0.5)
    t = 0.7
    while t < seconds - 0.3:
        n = 2600
        x = np.sin(TAU * np.cumsum(np.linspace(900, 1500, n)) / FS) * np.exp(-np.arange(n) / FS / 0.012)
        bed.put(t, x.astype("f"), -0.3, rng.uniform(0.6, 1.0))
        t += rng.uniform(1.5, 1.9)
    return bed.dry + within(bed.dry, s.passage())


def _car(seconds, rng, close, metres):
    """A small four-cylinder car in second gear."""
    t = clock(seconds)
    along = (t - close) * 8.5
    away = np.sqrt(along**2 + metres**2)
    f = 41 * (1 + 0.02 * drift(t, 0.6, rng)) * 340 / (340 + along * 8.5 / away)
    phase = np.cumsum(f) / FS
    y = np.zeros(len(t))
    for h in range(1, 40):
        y += np.cos(TAU * h * phase * (0.5 if h % 3 == 0 else 1.0) + rng.uniform(0, TAU)) * h**-0.8 * np.exp(-h * 41 / 900) * (1 + 0.35 * drift(t, 9, rng))
    tyres = lowpass(rng.standard_normal(len(t), dtype="f"), 1400, 1)
    y = (y / np.std(y) + 0.7 * tyres / np.std(tyres)) * metres / away
    pan = np.clip(along / 25, -0.8, 0.8) * -1
    return np.stack([y * np.sqrt(0.5 - 0.5 * pan), y * np.sqrt(0.5 + 0.5 * pan)]).astype("f")


def _crowd(seconds, rng, people, pace=106):
    """Several people walking, none in step, some in heels."""
    bed = Bed(seconds)
    for k in range(people):
        a = rng.uniform(-0.8, 0.8)
        s.walk(bed, rng, rng.uniform(0, 0.8), seconds - 0.3, (a, np.clip(a + rng.uniform(-0.6, 0.6), -0.9, 0.9)), pace * rng.uniform(0.9, 1.1), "tile", rng.uniform(0.6, 1.2), rng.uniform(0.4, 1.0))
    return nearby(bed.dry, 12, 0.35, 0.1)


def _mandolin(seconds, rng, first, bars, pace=0.5):
    bed, t = Bed(seconds), 0.2
    for b in range(first, first + bars):
        if t > seconds - 1:
            break
        for note, beats in TUNE[b % 16]:
            bed.put(t, tremolo(rng, note, beats * pace * 0.97, 0.9), -0.2)
            t += beats * pace
        low, fifth, above = SPELL[CHORDS[b % 16]]
        for i, n in enumerate([low, *above.split()]):
            bed.put(t - 3 * pace + 0.03 * i, pluck(rng, n, 0.42, 1.2, 0.35), 0.25)
    return bed.heard(hall(), 0.7)


def _raid(seconds, rng):
    """Many engines a long way up, all a little out with one another."""
    t = clock(seconds)
    out = np.zeros((2, len(t)))
    for _ in range(9):
        f = rng.uniform(46, 54) * (1 + 0.006 * drift(t, 0.3, rng))
        phase, side = np.cumsum(f) / FS, rng.uniform(-0.7, 0.7)
        y = sum(np.cos(TAU * h * phase + rng.uniform(0, TAU)) * h**-0.9 for h in range(1, 9)) * (1 + 0.3 * drift(t, 0.4, rng))
        out += y * np.array([[np.sqrt(0.5 - 0.5 * side)], [np.sqrt(0.5 + 0.5 * side)]])
    return lowpass(out.astype("f"), 330, 2)


def _bells(seconds, rng):
    """Two small village bells from over the hill, rung by hand, neither quite in time."""
    bed = Bed(seconds)
    for f0, gap, pan, g in ((523, 0.92, -0.35, 1.0), (622, 0.71, 0.4, 0.8)):
        t = rng.uniform(0, 0.4)
        while t < seconds - 0.3:
            n = round(2.6 * FS)
            ti = np.arange(n) / FS
            y = sum(a * np.exp(-6.9 * ti / fall) * np.sin(TAU * f0 * r * ti + rng.uniform(0, TAU)) for r, a, fall in ((0.5, 0.5, 5), (1, 1.0, 3.2), (1.19, 0.6, 2.6), (1.5, 0.3, 2), (2.0, 0.7, 1.7), (2.74, 0.3, 1.0), (3.76, 0.15, 0.6)))
            bed.put(t, (y * ramp(ti / 0.002) * ramp((2.6 - ti) / 0.4)).astype("f"), pan, g * rng.uniform(0.7, 1.05))
            t += gap * rng.uniform(0.93, 1.09)
    return distance(bed.dry, 420, rng) + 0.5 * within(lowpass(bed.dry, 1500, 1), chamber("valley", (120, 260, 90), 2.8, away=60, bright=0.35, level=-2))


def _flag(seconds, rng):
    """Bunting cracking in the wind, slower as it comes down, and the rope against the mast."""
    t, out = clock(seconds), np.zeros(round(seconds * FS), "f")
    when = 0.2
    while when < seconds - 0.4:
        slow = 1 + 1.4 * ramp((when - 3.0) / 4.0)
        n = round(rng.uniform(0.05, 0.12) * FS)
        x = rng.standard_normal(n, dtype="f") * np.exp(-np.arange(n) / FS / rng.uniform(0.012, 0.03)) * ramp(np.arange(n) / FS / 0.004)
        i = round(when * FS)
        out[i : i + n] += (x * rng.uniform(0.4, 1.0) / slow)[: len(out) - i]
        when += rng.uniform(0.09, 0.22) * slow
    cloth = lowpass(out, 1500, 1) - lowpass(out, 160, 1)
    taps = s.halyards(seconds, rng, [(0.7, 3, 0.8), (3.1, 2, 0.7), (5.2, 4, 1.0), (7.4, 2, 0.6)], 1.02, 0.15, 12)
    m = min(len(t), taps.shape[1])
    return np.stack([cloth, np.roll(cloth, 60)])[:, :m] * 1.0 + 0.5 * taps[:, :m] / (np.std(taps) + 1e-9) * np.std(cloth)


def main(words):
    if not words or words[0].startswith("-"):
        sys.exit(__doc__)
    s.CUES.clear()
    score()
    path = words[0]
    part = "--part" in words
    low, high = (float(words[words.index("--part") + 1]), float(words[words.index("--part") + 2])) if part else (0.0, LENGTH)
    stems = s.render(LENGTH, low, high)
    n = round(LENGTH * FS)
    power, blocks = 0.0, np.zeros(-(-n // 480), "f")
    for i, j in s.pieces(n):
        mix = sum(x[:, i:j] for x in stems.values())
        power += np.sum(mix.astype("d") ** 2)
        blocks[i // 480 : -(-j // 480)] = np.pad(np.abs(mix).max(0), (0, -(j - i) % 480)).reshape(-1, 480).max(1)
    lift = 1.7 if part else 0.055 / np.sqrt(power / (2 * n))
    keep = s.hold_back((blocks * lift, n), 0.55) * np.ones(n, "f") * np.float32(lift)
    a, b = (round(t * FS) for t in SILENCE)
    m = round(0.006 * FS)
    keep[a:b] = 0
    keep[a - m : a] *= ramp(np.arange(m, 0, -1) / m).astype("f")
    keep[b : b + 24000] *= ramp(np.arange(24000) / 24000).astype("f")
    first, last = round(low * FS), round(high * FS)
    names = list(stems) if "--stems" in words else []
    for k, name in enumerate(["", *names]):
        x = stems[name] if name else next(iter(stems.values()))
        out = np.memmap(s.tempfile.TemporaryFile(), "f4", "w+", shape=x.shape)
        for i, j in s.pieces(n):
            out[:, i:j] = (x[:, i:j] if name else sum(y[:, i:j] for y in stems.values())) * keep[i:j]
        s.save(path if not name else path.removesuffix(".wav") + f"-{name}.wav", out[:, first:last], 1 + k)
        if not name:
            rms, peak = s.loudness(out[:, first:last])
            print(f"{(last - first) / FS:.2f} s, RMS {rms:.1f} dBFS, peak {peak:.1f} dBFS, raised {20 * np.log10(lift):.1f} dB")


if __name__ == "__main__":
    main(sys.argv[1:])
