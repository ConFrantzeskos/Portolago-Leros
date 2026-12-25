"""Soundtracks for the walk-through films of single buildings, with the instruments of sound.py.

    python walks.py out.wav seconds key

seconds is any length from 15 to 150. key is one of the places below: it picks the seed, the mode and the
natural sound. The music is a quiet variation on the promise. It has no beat, and it closes on an open
fifth, because the promise is only completed once, in the film. The bell, the chant and D major stay there.
"""

import sys
import time

import numpy as np

import sound as S

MODES = {  # steps of the scale, and the roots the harmony moves between
    "dorian": ((0, 2, 3, 5, 7, 9, 10), (0, 3, 6, 2)),
    "lydian": ((0, 2, 4, 6, 7, 9, 11), (0, 1, 5, 2)),
    "aeolian": ((0, 2, 3, 5, 7, 8, 10), (0, 5, 3, 6)),
    "phrygian": ((0, 1, 3, 5, 7, 8, 10), (0, 1, 6, 3)),
    "mixolydian": ((0, 2, 4, 5, 7, 9, 10), (0, 6, 3, 1)),
}
# tonic (MIDI), mode, breadth (1 is as in the film), natural sound with its level, and what else happens there
PLACES = {
    "school": dict(
        tonic=62, mode="dorian", slow=1.0, air=[("wind", -50), ("leaves", -45)], swifts=(-45, "court"), steps=(-39, "court")
    ),
    "townhall": dict(
        tonic=60, mode="lydian", slow=1.15, air=[("surf", -43), ("wind", -46)], halyard=(-45, 0.96), steps=(-42, "stone")
    ),
    "cinema": dict(tonic=55, mode="dorian", slow=1.1, air=[("indoors", -55)], projector=-41, steps=(-38, "cinema")),
    "hotel": dict(
        tonic=58,
        mode="lydian",
        slow=1.0,
        air=[("surf", -42), ("wind", -51)],
        halyard=(-44, 1.09),
        once="balls",
        steps=(-41, "loggia"),
    ),
    "church": dict(tonic=57, mode="aeolian", slow=1.25, air=[("pines", -41), ("wind", -48)], steps=(-41, "stone")),
    "customs": dict(tonic=60, mode="mixolydian", slow=1.0, air=[("surf", -40)], halyard=(-42, 0.93)),
    "barracks": dict(tonic=57, mode="aeolian", slow=1.3, air=[("wind", -43), ("surf", -47)], steps=(-41, "passage")),
    "villas": dict(tonic=58, mode="mixolydian", slow=1.0, air=[("leaves", -42), ("pines", -47)], once="shutter"),
    "palazzine": dict(
        tonic=55, mode="mixolydian", slow=1.05, air=[("leaves", -43), ("wind", -51)], once="door", steps=(-41, "stairs")
    ),
    "workers": dict(
        tonic=62, mode="aeolian", slow=1.1, air=[("surf", -41), ("wind", -50)], once="tile", steps=(-40, "bare room")
    ),
    "hospital": dict(tonic=64, mode="phrygian", slow=1.4, air=[("indoors", -54), ("pines", -51)], steps=(-38, "corridor")),
    "regina": dict(tonic=57, mode="dorian", slow=1.25, air=[("wind", -41)], halyard=(-47, 1.03)),
    "gonia": dict(tonic=62, mode="phrygian", slow=1.2, air=[("leaves", -42), ("surf", -48)]),
    "market": dict(tonic=53, mode="lydian", slow=1.0, air=[("wind", -50)], swifts=(-43, "ring"), steps=(-39, "ring"), tick=-43),
    "club": dict(tonic=62, mode="dorian", slow=1.1, air=[("surf", -38), ("wind", -52)], once="shutter"),
    "querini": dict(tonic=60, mode="mixolydian", slow=1.0, air=[("leaves", -47), ("surf", -49)], swifts=(-46, "court"), once="shutter", steps=(-41, "stone")),
    "balilla": dict(tonic=57, mode="lydian", slow=1.15, air=[("leaves", -43), ("wind", -50)], halyard=(-46, 1.0)),
    "ginnasio": dict(tonic=64, mode="lydian", slow=1.15, air=[("wind", -44), ("leaves", -46)], swifts=(-47, "court")),
    "airmen": dict(tonic=59, mode="dorian", slow=1.2, air=[("wind", -42), ("surf", -48)]),
}
CELL = [(4, 1.5), (7, 0.5), (6, 2.0), (3, 3.0)]  # the promise, as steps of the scale


def room(name):
    if name in ("ring", "court", "passage"):
        return {"ring": S.market_ring, "court": S.court, "passage": S.passage}[name]()
    size, tail, away, level = {
        "cinema": ((13, 26, 8), 1.1, 4, -3), "stairs": ((2.8, 6, 11), 1.3, 3, -3), "corridor": ((2.6, 38, 3.5), 2.2, 2.2, -4),
        "bare room": ((4, 5, 3), 0.9, 2.5, -3), "loggia": ((3.2, 30, 4), 0.8, 2.5, -8), "billiard room": ((7, 9, 4), 0.9, 4, -2),
    }[name]  # fmt: skip
    return S.chamber("walk " + name, size, tail, away=away, bright=0.5, level=level)


def compose(seconds, place, rng):
    """Phrases of uneven length, each a turn of the same four notes, with a breath between them."""
    scale, roots = MODES[place["mode"]]
    slow = place["slow"]

    def pitch(step, octave=0):
        k = place["tonic"] + 12 * (octave + step // 7) + scale[step % 7]
        while k < 33:  # nothing below A1
            k += 12
        return 440 * 2 ** ((k - 69) / 12)

    enter = min(2.2, 0.09 * seconds)
    close = seconds - min(9.5, 0.45 * seconds)  # where the last phrase begins
    count = max(0, round((close - enter) / (10.5 * slow)))
    edges = np.linspace(enter, close, count + 1)
    edges[1:-1] += rng.uniform(-0.7, 0.7, max(0, count - 1))
    path = []  # the harmony never goes round in the same circle
    while len(path) < count:
        path += [r for r in rng.permutation(roots) if not path or r != path[-1]][: rng.integers(2, 4)]
    if path[:1] == [0]:
        path = path[1:] + [roots[1]]
    piano, bows, bass, last = [], [], [], None
    for p, start in enumerate(edges):
        final = p == count
        room_left = (seconds - 1.0 if final else edges[p + 1]) - start
        root = 0 if final or p == 0 else path[p - 1]
        chord = {root % 7, (root + 2) % 7, (root + 4) % 7}
        arc = 0.78 + 0.26 * np.sin(np.pi * min(1, (p + 0.6) / (count + 0.8)))
        if final:
            cell = [(4, 1.5), (3, 0.8), (1, 1.7), (0, 4.0)]
        elif p == 0:
            cell = CELL
        else:  # the same shape, moved to where its long notes meet the harmony
            shifts = [s for s in (-3, -2, -1, 0, 1, 2) if s != last]
            fit = [sum(d for n, d in CELL if (n + s) % 7 in chord) + rng.uniform(0, 1.5) - 0.3 * abs(s) for s in shifts]
            last = shifts[int(np.argmax(fit))]
            cell = [(n + last, d) for n, d in CELL]
            turn = rng.integers(4)
            if turn == 1:
                cell = cell[:3]  # broken off
            elif turn == 2:
                cell = [cell[0], (cell[1][0], 0.9), cell[2], (cell[2][0] - 1, 0.8), cell[3]]
            elif turn == 3:
                cell = [(cell[0][0], 2.2), cell[2], cell[3]]
        unit = min(1.22 * slow, (room_left - (4.2 if final else 1.6)) / sum(d for _, d in cell[: -1 if final else None]))
        unit = float(np.clip(unit, 0.5, 1.5))
        t = start + (0.0 if p == 0 else 0.35)
        for k, (step, d) in enumerate(cell):
            long = d * unit * np.exp(rng.normal(0, 0.055))
            hold = seconds - t if final and k == len(cell) - 1 else min(long + rng.uniform(0.1, 0.5), room_left)
            piano.append((t, pitch(step), arc * (0.95, 0.74, 0.86, 0.8, 0.78)[k] * rng.uniform(0.93, 1.05), max(hold, 0.6)))
            if final and k == len(cell) - 1:
                bass.append((t + 0.04, pitch(0, -2), 0.5, seconds - t))
                bass.append((t + 0.33, pitch(4, -2), 0.3, seconds - t))
            t += long
        # Under it: a low note, and one or two between the notes of the tune.
        if not final or count == 0:
            bass.append((start + (0.05 if p else 0.02), pitch(root, -2 if root < 4 else -3), 0.52 * arc, min(5.5, room_left)))
        for _ in range(rng.integers(1, 3) if not final else 0):
            step = root + [4, 7, 9][rng.integers(3)]
            bass.append((start + rng.uniform(0.35, 0.8) * room_left, pitch(step, -1 if step - root < 9 else -2), 0.27 * arc, 2.6))
        # Strings come in under the second phrase, rest once in a long piece, and stay to the end.
        rests = count >= 4 and p == (count + 1) // 2
        if (p > 0 or count == 0) and not rests:
            a, b = start - 0.6 + 1.6 * (count == 0), (seconds if final else edges[p + 1] + 1.5)
            voices = (
                [(0, -2), (4, -2), (7, -2)]
                if final
                else [(root, -2), (root + 4, -2), (root + 9, -2), (root + 13, -2)][: 3 + (p % 2)]
            )
            for k, (step, octave) in enumerate(voices):
                f = pitch(step, octave)
                f = f * 2 if f < 70 else f
                bows.append((f, a + 0.35 * k, b - (0 if final else 0.2 * k), (0.6, 0.75, 0.68, 0.52)[k]))
    return piano + bass, bows


def surroundings(seconds, place, key):
    """Yields (name, sound, level) for everything that is not music."""
    makers = {
        "wind": lambda r: S.wind(seconds, r, 0.5, 0.45),
        "surf": lambda r: S.surf(seconds, r, 0.8),
        "pines": lambda r: S.pines(seconds, r, 0.55),
        "leaves": lambda r: S.eucalyptus(seconds, r, 0.7, 0.5),
        "indoors": lambda r: S.lowpass(S.wind(seconds, r, 0.0, 0.25), 240, 1),
    }
    for name, level in place["air"]:
        yield name, makers[name](S.seeded(f"walk {key} {name}")), level
    r = S.seeded(f"walk {key} things")
    if "swifts" in place:
        level, where = place["swifts"]
        passes, t = [], r.uniform(2.5, 5)
        while t < seconds - 2.5:
            passes.append((t, int(r.integers(1, 4)), int(r.choice([-1, 1]))))
            t += r.uniform(6, 17)
        yield "swifts", S.swifts(seconds, r, passes, room(where), 0.7, 30), level
    if "halyard" in place:
        level, scale = place["halyard"]
        groups, t = [], r.uniform(1.5, 4)
        while t < seconds - 2:
            groups.append((t, int(r.integers(2, 4)), r.uniform(0.5, 1)))
            t += r.uniform(3.5, 12)
        yield "halyard", S.halyards(seconds, r, groups, scale, r.choice([-0.45, 0.45]), 12), level
    if "steps" in place:
        level, where = place["steps"]
        bed, t = S.Bed(seconds), r.uniform(1.2, 2.2)
        while t < seconds - 3.5:
            end = min(t + r.uniform(5, 13), seconds - 2.6)
            a, b = np.sort(r.uniform(-0.45, 0.45, 2))[:: r.choice([-1, 1])]
            S.walk(
                bed,
                r,
                t,
                end,
                (a, b),
                r.uniform(88, 97),
                "stone" if where == "stone" else "tile",
                1.0,
                1.0,
                (r.uniform(0.7, 1), r.uniform(0.6, 1)),
            )
            t = end + r.uniform(3.5, 9)
        yield "steps", S.nearby(bed.dry, 7, 0.4, 0.3) if where == "stone" else bed.heard(room(where), 0.9), level
    if "projector" in place:
        x = S.tone(S.projector(seconds, r), [(90, 0), (400, 0), (900, -9), (2000, -24), (6000, -50)])
        yield "projector", x + 1.2 * S.within(x, room("cinema")), place["projector"]
    if "tick" in place:
        bed = S.Bed(seconds)
        for k in range(int(seconds / 2)):
            bed.put(2 * k + 0.8, S.tick(r, k % 2 == 1, 0.3), -0.3, r.uniform(0.86, 1.08))
        x = S.lowpass(bed.dry, 2600, 1)
        yield "tick", x + S.within(x, room("ring")), place["tick"]
    if "once" in place:
        bed = S.Bed(seconds)
        when = seconds * r.uniform(0.42, 0.6)
        if place["once"] == "shutter":
            bed.put(when, S.shutter(r, True), 0.35)
            yield "shutter", S.nearby(bed.dry, 11, 0.4, -0.4), -41
        elif place["once"] == "door":
            bed.put(when, S.door(r, 0.95), -0.2)
            yield "door", bed.heard(room("stairs")), -41
        elif place["once"] == "balls":
            bed.put(when, S.ball(r), 0.3)
            yield "balls", bed.heard(room("billiard room")), -42
        elif place["once"] == "tile":
            bed.put(when, S.roof_tile(r), 0.3)
            yield "tile", bed.heard(room("bare room")), -41


def make(seconds, key, report=print):
    place, score = PLACES[key], S.seeded("walk " + key)
    n = round(seconds * S.FS)
    mix = np.zeros((2, n), "f")
    notes, lines = compose(seconds, place, score)
    parts = [("piano", S.piano(seconds, notes, score), -31), ("strings", S.strings(seconds, lines, score), -37)]
    parts += surroundings(seconds, place, key)
    for name, x, level in parts:
        if np.max(np.abs(x)) == 0:
            continue
        x = S.settle(x[:, :n], name, 0, level, (0.01, 0.01) if name in ("piano", "strings", "tick") else (0.9, 0.01))
        report(f"{name:10s} {S.active(x):6.1f} dBFS, peak {20 * np.log10(np.max(np.abs(x))):6.1f}")
        mix[:, : x.shape[1]] += x
    mix *= S.LIFT
    mix *= S.hold_back(mix, 0.33)
    s = np.arange(n) / S.FS
    return (mix * S.ramp((seconds - s) / 2.0)).astype("f")


def main(words):
    if len(words) != 3 or words[2] not in PLACES or not 15 <= float(words[1]) <= 150:
        sys.exit(__doc__ + "\nplaces: " + ", ".join(PLACES))
    began = time.time()
    x = make(float(words[1]), words[2])
    S.save(words[0], x, S.zlib.crc32(words[2].encode()))
    rms, peak = S.loudness(x)
    print(f"{words[2]}: {x.shape[1] / S.FS:.3f} s, RMS {rms:.1f} dBFS, peak {peak:.1f} dBFS, made in {time.time() - began:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
